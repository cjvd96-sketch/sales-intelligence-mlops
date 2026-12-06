import os
import json

import numpy as np
import pandas as pd

import requests
import mlflow
import mlflow.sklearn

from pathlib import Path
from datetime import datetime, timezone

from monitoring import monitoring_functions as mf


# ==================================================
# 1. CONFIGURACION
# ==================================================

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data"

PROCESSED_PATH = DATA_PATH / "processed"

BASELINE_PATH = DATA_PATH / "baseline"

OUTPUT_PATH = ROOT / "reports" / "monitoring"

EVIDENCE_PATH = ROOT / "docs" / "evidencias"

MLFLOW_URI = os.getenv(
    "MLFLOW_TRACKING_URI",
    "http://127.0.0.1:5000"
)

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:30080"
).rstrip("/")

EXPERIMENT_NAME = (
    "Sales Intelligence - Monitoring"
)

FEATURES = mf.FEATURES

TARGET = mf.TARGET


# ==================================================
# 2. CARGA DE DATOS
# ==================================================

def cargar_datos():

    baseline = pd.read_parquet(
        BASELINE_PATH / "baseline_train.parquet"
    )

    train = pd.read_parquet(
        PROCESSED_PATH / "train.parquet"
    )

    test = pd.read_parquet(
        PROCESSED_PATH / "test.parquet"
    )

    monitoring = pd.read_parquet(
        PROCESSED_PATH / "monitoring.parquet"
    )

    for dataset in [train, test, monitoring]:

        dataset["date"] = pd.to_datetime(
            dataset["date"]
        )

        assert dataset["date"].notna().all()

        assert dataset[TARGET].notna().all()

        assert np.isfinite(dataset[TARGET]).all()

        assert (dataset[TARGET] >= 0).all()

        assert not dataset.duplicated(
            ["date", "store_nbr", "family"]
        ).any()

    for dataset in [
        baseline, train, test, monitoring
    ]:

        assert set(FEATURES).issubset(
            dataset.columns
        )

    pd.testing.assert_frame_equal(
        baseline[FEATURES].reset_index(drop=True),
        train[FEATURES].reset_index(drop=True),
        check_dtype=False,
        check_exact=True
    )

    assert (
        train["date"].max()
        < test["date"].min()
    )

    assert (
        test["date"].max()
        < monitoring["date"].min()
    )

    assert len(FEATURES) == 42

    print("CARGA Y VALIDACION DE DATOS: PASS")

    return baseline, train, test, monitoring


# ==================================================
# 3. RECUPERACION DEL MODELO
# ==================================================

def recuperar_modelo():

    response = requests.get(
        f"{API_URL}/model-info",
        timeout=30
    )

    response.raise_for_status()

    info = response.json()

    manifest = json.loads(
        (ROOT / "model_manifest.json")
        .read_text(encoding="utf-8")
    )

    assert str(info["version"]) == str(
        manifest["model"]["version"]
    )

    assert info["run_id"] == (
        manifest["model"]["training_run_id"]
    )

    assert info["model_name"] == (
        mf.politica["model_name"]
    )

    assert str(info["version"]) == str(
        mf.politica["model_version"]
    )

    mlflow.set_tracking_uri(MLFLOW_URI)

    mlflow.set_registry_uri(MLFLOW_URI)

    cliente = mlflow.MlflowClient()

    version_registrada = cliente.get_model_version(
        info["model_name"],
        str(info["version"])
    )

    assert version_registrada.run_id == (
        info["run_id"]
    )

    uri = (
        f"models:/{info['model_name']}/"
        f"{info['version']}"
    )

    modelo = mlflow.sklearn.load_model(uri)

    print("Modelo:", info["model_name"])

    print("Version:", info["version"])

    print("RECUPERACION DEL MODELO: PASS")

    return modelo, info


# ==================================================
# 4. REFERENCIA ESTACIONAL
# ==================================================

def construir_referencia_estacional(
    train,
    monitoring
):

    inicio = monitoring["date"].min()

    fin = monitoring["date"].max()

    inicio_md = inicio.month * 100 + inicio.day

    fin_md = fin.month * 100 + fin.day

    mes_dia = (
        train["date"].dt.month * 100
        + train["date"].dt.day
    )

    if inicio_md <= fin_md:

        mascara = mes_dia.between(
            inicio_md, fin_md
        )

    else:

        mascara = (
            (mes_dia >= inicio_md)
            | (mes_dia <= fin_md)
        )

    referencia = train.loc[mascara].copy()

    assert not referencia.empty

    assert (
        referencia["date"].max()
        < monitoring["date"].min()
    )

    return referencia


# ==================================================
# 5. EVALUACION DE DATA DRIFT
# ==================================================

def evaluar_drift(
    baseline,
    train,
    monitoring
):

    referencia_estacional = (
        construir_referencia_estacional(
            train,
            monitoring
        )
    )

    drift_general = mf.evaluar_data_drift(
        baseline,
        monitoring,
        "Monitoreo real"
    )

    drift_estacional = mf.evaluar_data_drift(
        referencia_estacional,
        monitoring,
        "Monitoreo estacional"
    )

    comparacion = drift_general[
        ["Variable", "PSI", "Estado_PSI"]
    ].rename(columns={
        "PSI": "PSI_General",
        "Estado_PSI": "Estado_General"
    })

    comparacion = comparacion.merge(

        drift_estacional[
            ["Variable", "PSI", "Estado_PSI"]
        ].rename(columns={
            "PSI": "PSI_Estacional",
            "Estado_PSI": "Estado_Estacional"
        }),

        on="Variable",

        validate="one_to_one"
    )

    comparacion["Grupo_Comercial"] = (
        comparacion["Variable"]
        .apply(mf.clasificar_variable_comercial)
    )

    comparacion["Diferencia_PSI"] = (
        comparacion["PSI_Estacional"]
        - comparacion["PSI_General"]
    )

    comparacion["Interpretacion"] = (
        comparacion.apply(
            mf.interpretar_drift,
            axis=1
        )
    )

    comparacion = comparacion.sort_values(
        "PSI_Estacional",
        ascending=False
    ).reset_index(drop=True)

    assert len(comparacion) == 42

    print("Predictores evaluados:", len(comparacion))

    print("EVALUACION DATA DRIFT: PASS")

    return (
        drift_general,
        drift_estacional,
        comparacion
    )


# ==================================================
# 6. GENERACION DE PREDICCIONES
# ==================================================

def generar_predicciones(
    modelo,
    dataset,
    periodo
):

    resultado = dataset[
        ["date", "store_nbr", "family", TARGET]
    ].copy()

    predicciones = modelo.predict(
        dataset[FEATURES]
    )

    resultado["predicted_sales"] = np.maximum(
        predicciones, 0
    )

    resultado["error"] = (
        resultado["predicted_sales"]
        - resultado[TARGET]
    )

    resultado["absolute_error"] = (
        resultado["error"].abs()
    )

    resultado["Periodo"] = periodo

    assert np.isfinite(
        resultado["predicted_sales"]
    ).all()

    return resultado


# ==================================================
# 7. EVALUACION POR SEGMENTOS
# ==================================================

def comparar_segmentos(
    referencia,
    actual,
    agrupadores
):

    historico = mf.evaluar_segmentos(
        referencia,
        agrupadores
    )

    monitoreo = mf.evaluar_segmentos(
        actual,
        agrupadores
    )

    historico = historico[
        agrupadores + ["WAPE"]
    ].rename(columns={
        "WAPE": "WAPE_Referencia"
    })

    resultado = monitoreo.merge(
        historico,
        on=agrupadores,
        how="left",
        validate="one_to_one"
    )

    resultado = resultado.rename(columns={
        "WAPE": "WAPE_Monitoreo"
    })

    resultado["Variacion_WAPE_PP"] = (
        resultado["WAPE_Monitoreo"]
        - resultado["WAPE_Referencia"]
    )

    resultado["Degradacion_WAPE_Pct"] = (
        resultado["WAPE_Monitoreo"]
        / resultado["WAPE_Referencia"]
        .replace(0, np.nan)
        - 1
    ) * 100

    resultado["Alerta_Predictiva"] = (
        resultado.apply(
            lambda fila: mf.clasificar_degradacion(
                fila["WAPE_Monitoreo"],
                fila["WAPE_Referencia"]
            ),
            axis=1
        )
    )

    return resultado.sort_values(
        "Degradacion_WAPE_Pct",
        ascending=False
    ).reset_index(drop=True)


# ==================================================
# 8. MONITOREO TEMPORAL
# ==================================================

def evaluar_monitoreo_temporal(
    referencia,
    actual,
    wape_referencia
):

    predicciones = pd.concat(
        [referencia, actual],
        ignore_index=True
    )

    diario = (
        predicciones
        .groupby("date", as_index=False)
        .agg(
            Ventas_Reales=(TARGET, "sum"),
            Ventas_Predichas=(
                "predicted_sales", "sum"
            ),
            Error_Absoluto=(
                "absolute_error", "sum"
            ),
            Error_Neto=("error", "sum")
        )
        .sort_values("date")
        .reset_index(drop=True)
    )

    assert diario["date"].diff().dropna().eq(
        pd.Timedelta(days=1)
    ).all()

    diario["WAPE_Diario"] = (
        diario["Error_Absoluto"]
        / diario["Ventas_Reales"]
        .replace(0, np.nan)
        * 100
    )

    ventana = mf.politica[
        "performance"
    ]["rolling_window_days"]

    diario["WAPE_Movil_7D"] = (
        diario["Error_Absoluto"]
        .rolling(ventana, min_periods=ventana)
        .sum()
        /
        diario["Ventas_Reales"]
        .rolling(ventana, min_periods=ventana)
        .sum()
        .replace(0, np.nan)
        * 100
    )

    diario["Desviacion_Ventas_Pct"] = (
        (
            diario["Ventas_Reales"]
            - diario["Ventas_Predichas"]
        )
        / diario["Ventas_Predichas"]
        .replace(0, np.nan)
        * 100
    )

    diario["Estado_Predictivo"] = (
        diario["WAPE_Movil_7D"].apply(
            lambda valor:
                mf.clasificar_degradacion(
                    valor,
                    wape_referencia
                )
        )
    )

    diario["Periodo"] = np.where(
        diario["date"] >= actual["date"].min(),
        "Monitoreo real",
        "Prueba final"
    )

    persistencia = diario[
        diario["Periodo"] == "Monitoreo real"
    ].copy().reset_index(drop=True)

    persistencia["Es_Critico"] = (
        persistencia["Estado_Predictivo"]
        == "CRITICO"
    ).astype(int)

    cambios = (
        persistencia["Es_Critico"]
        != persistencia["Es_Critico"].shift()
    ) | (
        persistencia["date"].diff()
        != pd.Timedelta(days=1)
    )

    persistencia["Grupo"] = cambios.cumsum()

    persistencia["Dias_Criticos_Consecutivos"] = (
        persistencia.groupby("Grupo")
        .cumcount()
        .add(1)
        * persistencia["Es_Critico"]
    )

    alertas_temporales = persistencia[
        persistencia["Estado_Predictivo"].isin(
            ["ADVERTENCIA", "CRITICO"]
        )
    ].copy()

    return diario, persistencia, alertas_temporales


# ==================================================
# 9. MOTOR INTEGRADO DE ALERTAS
# ==================================================

def generar_alertas(
    comparacion,
    segmentos,
    alertas_temporales,
    estado_global,
    degradacion_global,
    fecha,
    version
):

    alertas = []

    def registrar(
        origen,
        entidad,
        indicador,
        valor,
        estado,
        recomendacion,
        fecha_alerta=fecha
    ):

        if estado == "NORMAL":
            return

        alertas.append({
            "Fecha": fecha_alerta,
            "Origen": origen,
            "Entidad": str(entidad),
            "Indicador": indicador,
            "Valor": valor,
            "Estado": estado,
            "Recomendacion": recomendacion,
            "Version_Modelo": version
        })

    recomendaciones = {
        "ALERTA COMERCIAL":
            "Investigar comportamiento comercial",

        "SEGUIMIENTO":
            "Incrementar frecuencia de monitoreo",

        "REVISION ESTRUCTURAL":
            "Validar composicion comercial",

        "REVISION DE CALENDARIO":
            "Verificar efectos estacionales",

        "REVISION DE CALIDAD":
            "Validar calidad de datos"
    }

    for _, fila in comparacion.iterrows():

        interpretacion = fila["Interpretacion"]

        if interpretacion in [
            "ESTABLE",
            "CAMBIO TEMPORAL"
        ]:
            continue

        registrar(
            "Data Drift",
            fila["Variable"],
            "PSI Estacional",
            fila["PSI_Estacional"],
            fila["Estado_Estacional"],
            recomendaciones.get(
                interpretacion,
                "Realizar revision manual"
            )
        )

    registrar(
        "Desempeno global",
        "Modelo Champion",
        "Degradacion WAPE %",
        degradacion_global,
        estado_global,
        "Investigar deterioro del modelo"
    )

    for _, fila in alertas_temporales.iterrows():

        registrar(
            "Monitoreo temporal",
            "Modelo Champion",
            "WAPE movil 7 dias",
            fila["WAPE_Movil_7D"],
            fila["Estado_Predictivo"],
            "Investigar desviaciones del periodo",
            fila["date"].strftime("%Y-%m-%d")
        )

    for origen, (tabla, columnas) in segmentos.items():

        for _, fila in tabla.iterrows():

            entidad = " | ".join(
                str(fila[columna])
                for columna in columnas
            )

            registrar(
                origen,
                entidad,
                "Degradacion WAPE %",
                fila["Degradacion_WAPE_Pct"],
                fila["Alerta_Predictiva"],
                "Evaluar desempeno del segmento"
            )

            registrar(
                origen,
                entidad,
                "Desviacion comercial %",
                fila["Desviacion_Comercial_Pct"],
                fila["Alerta_Comercial"],
                "Investigar desviacion de ventas"
            )

    resultado = pd.DataFrame(
        alertas,
        columns=[
            "Fecha",
            "Origen",
            "Entidad",
            "Indicador",
            "Valor",
            "Estado",
            "Recomendacion",
            "Version_Modelo"
        ]
    )

    prioridades = {
        "CRITICO": 1,
        "ADVERTENCIA": 2,
        "NO EVALUABLE": 3,
        "NORMAL": 4
    }

    resultado["Prioridad"] = (
        resultado["Estado"].map(prioridades)
    )

    resultado = resultado.sort_values(
        ["Prioridad", "Fecha"],
        ascending=[True, False]
    ).reset_index(drop=True)

    resultado.insert(
        0,
        "Alerta_ID",
        [
            f"ALT-{i + 1:04d}"
            for i in range(len(resultado))
        ]
    )

    return resultado


# ==================================================
# 10. EJECUCION PRINCIPAL
# ==================================================

def main():

    inicio = datetime.now(timezone.utc)

    execution_id = inicio.strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    carpeta_ejecucion = (
        OUTPUT_PATH / execution_id
    )

    carpeta_ejecucion.mkdir(
        parents=True,
        exist_ok=False
    )

    EVIDENCE_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    baseline, train, test, monitoring = (
        cargar_datos()
    )

    modelo, info = recuperar_modelo()

    drift_general, drift_estacional, comparacion = (
        evaluar_drift(
            baseline,
            train,
            monitoring
        )
    )

    pred_test = generar_predicciones(
        modelo,
        test,
        "Prueba final"
    )

    pred_monitoring = generar_predicciones(
        modelo,
        monitoring,
        "Monitoreo real"
    )

    metricas_ref = mf.calcular_metricas_monitoreo(
        pred_test[TARGET],
        pred_test["predicted_sales"]
    )

    metricas_act = mf.calcular_metricas_monitoreo(
        pred_monitoring[TARGET],
        pred_monitoring["predicted_sales"]
    )

    wape_ref = metricas_ref["WAPE"]

    wape_act = metricas_act["WAPE"]

    assert np.isfinite(wape_ref)

    assert wape_ref > 0

    assert np.isclose(
        wape_ref,
        mf.politica["performance"]["reference_wape"]
    )

    degradacion = (
        wape_act / wape_ref - 1
    ) * 100

    estado_global = mf.clasificar_degradacion(
        wape_act,
        wape_ref
    )

    diario, persistencia, alertas_temporales = (
        evaluar_monitoreo_temporal(
            pred_test,
            pred_monitoring,
            wape_ref
        )
    )

    alertas_sucursal = comparar_segmentos(
        pred_test,
        pred_monitoring,
        ["store_nbr"]
    )

    alertas_familia = comparar_segmentos(
        pred_test,
        pred_monitoring,
        ["family"]
    )

    alertas_series = comparar_segmentos(
        pred_test,
        pred_monitoring,
        ["store_nbr", "family"]
    )

    assert len(alertas_sucursal) == 10

    assert len(alertas_familia) == 6

    assert len(alertas_series) == 60

    segmentos = {
        "Sucursal": (
            alertas_sucursal,
            ["store_nbr"]
        ),
        "Familia": (
            alertas_familia,
            ["family"]
        ),
        "Serie comercial": (
            alertas_series,
            ["store_nbr", "family"]
        )
    }

    fecha = monitoring["date"].max().strftime(
        "%Y-%m-%d"
    )

    motor_alertas = generar_alertas(
        comparacion,
        segmentos,
        alertas_temporales,
        estado_global,
        degradacion,
        fecha,
        str(info["version"])
    )

    max_dias_criticos = int(
        persistencia[
            "Dias_Criticos_Consecutivos"
        ].max()
    )

    drift_critico = int(
        (
            comparacion["Interpretacion"]
            == "ALERTA COMERCIAL"
        ).sum()
    )

    problemas_calidad = int(
        (
            motor_alertas["Estado"]
            == "NO EVALUABLE"
        ).sum()
    )

    problemas_calidad += int(
        estado_global == "NO EVALUABLE"
    )

    problemas_calidad += int(
        (
            drift_estacional["Variacion_Nulos_PP"]
            >= mf.NULL_CRITICAL_PP
        ).sum()
    )

    alertas_relevantes = int(
        motor_alertas["Estado"].isin(
            ["ADVERTENCIA", "CRITICO"]
        ).sum()
    )

    decision = mf.decidir_reentrenamiento(
        estado_global=estado_global,
        dias_criticos=max_dias_criticos,
        drift_comercial_critico=drift_critico,
        problemas_calidad=problemas_calidad,
        alertas_relevantes=alertas_relevantes
    )

    resumen = {
        "execution_id": execution_id,
        "monitoring_start":
            monitoring["date"].min().strftime(
                "%Y-%m-%d"
            ),
        "monitoring_end": fecha,
        "model_name": info["model_name"],
        "model_version": str(info["version"]),
        "training_run_id": info["run_id"],
        "reference_records": len(baseline),
        "monitoring_records": len(monitoring),
        "total_features": len(FEATURES),
        "wape_reference": float(wape_ref),
        "wape_monitoring": float(wape_act),
        "wape_degradation_pct": float(degradacion),
        "predictive_status": estado_global,
        "critical_commercial_drift": drift_critico,
        "total_alerts": len(motor_alertas),
        "critical_alerts": int(
            (motor_alertas["Estado"] == "CRITICO")
            .sum()
        ),
        "warning_alerts": int(
            (
                motor_alertas["Estado"]
                == "ADVERTENCIA"
            ).sum()
        ),
        "quality_issues": problemas_calidad,
        "max_consecutive_critical_days":
            max_dias_criticos,
        **decision
    }

    # Exportacion de resultados

    tablas = {
        "data_drift_general": drift_general,
        "data_drift_estacional": drift_estacional,
        "comparacion_drift": comparacion,
        "monitoreo_diario": diario,
        "persistencia_temporal": persistencia,
        "alertas_temporales": alertas_temporales,
        "alertas_sucursal": alertas_sucursal,
        "alertas_familia": alertas_familia,
        "alertas_series": alertas_series,
        "motor_alertas": motor_alertas,
        "resumen_ejecutivo": pd.DataFrame([resumen])
    }

    for nombre, tabla in tablas.items():

        tabla.to_csv(
            carpeta_ejecucion / f"{nombre}.csv",
            index=False,
            encoding="utf-8-sig"
        )

    pred_monitoring.to_parquet(
        carpeta_ejecucion / "predicciones.parquet",
        index=False
    )

    # Registro en MLflow

    mlflow.set_experiment(EXPERIMENT_NAME)

    with mlflow.start_run(
        run_name=f"monitoreo_automatizado_{execution_id}"
    ) as run:

        resumen["mlflow_run_id"] = run.info.run_id

        mlflow.log_params({
            "execution_id": execution_id,
            "model_name": info["model_name"],
            "model_version": str(info["version"]),
            "training_run_id": info["run_id"],
            "monitoring_start":
                resumen["monitoring_start"],
            "monitoring_end": fecha,
            "total_features": len(FEATURES)
        })

        mlflow.log_metrics({

            nombre: float(resumen[nombre])

            for nombre in [
                "wape_reference",
                "wape_monitoring",
                "wape_degradation_pct",
                "critical_commercial_drift",
                "total_alerts",
                "critical_alerts",
                "warning_alerts",
                "quality_issues",
                "max_consecutive_critical_days"
            ]

            if np.isfinite(resumen[nombre])
        })

        mlflow.set_tags({
            "monitoring_type": "historical_replay",
            "execution_mode": "automated",
            "predictive_status": estado_global,
            "operational_decision":
                decision["Decision"],
            "automatic_retraining": "false"
        })

        resumen["execution_seconds"] = (
            datetime.now(timezone.utc) - inicio
        ).total_seconds()

        ruta_resumen = (
            carpeta_ejecucion / "summary.json"
        )

        ruta_resumen.write_text(
            json.dumps(
                resumen,
                indent=4,
                ensure_ascii=False,
                allow_nan=False
            ),
            encoding="utf-8"
        )

        mlflow.log_artifacts(
            str(carpeta_ejecucion),
            artifact_path="monitoring"
        )

    # Verificacion del registro

    cliente = mlflow.MlflowClient()

    run_verificado = cliente.get_run(
        resumen["mlflow_run_id"]
    )

    assert run_verificado.info.status == "FINISHED"

    # Evidencia de ultima ejecucion

    (
        EVIDENCE_PATH /
        "automated_monitoring_latest.json"
    ).write_text(
        json.dumps(
            resumen,
            indent=4,
            ensure_ascii=False,
            allow_nan=False
        ),
        encoding="utf-8"
    )

    print("\nRESUMEN DEL MONITOREO AUTOMATIZADO")

    print(
        json.dumps(
            resumen,
            indent=4,
            ensure_ascii=False
        )
    )

    print("\nResultados:", carpeta_ejecucion)

    print("EXPORTACION DE RESULTADOS: PASS")

    print("REGISTRO EN MLFLOW: PASS")

    print("MONITOREO AUTOMATIZADO: PASS")


if __name__ == "__main__":

    main()