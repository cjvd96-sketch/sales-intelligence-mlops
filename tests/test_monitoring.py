import json

import numpy as np
import pandas as pd
import pytest

from pathlib import Path

from monitoring import monitoring_functions as mf

from monitoring.run_monitoring import (
    construir_referencia_estacional
)


ROOT = Path(__file__).resolve().parents[1]


# ==================================================
# 1. VALIDACION DEL ESQUEMA
# ==================================================

def test_total_predictores():

    assert len(mf.FEATURES) == 42

    assert len(set(mf.FEATURES)) == 42


def test_clasificacion_predictores():

    variables = (
        mf.VARIABLES_NUMERICAS
        + mf.VARIABLES_CATEGORICAS
        + mf.VARIABLES_BINARIAS
    )

    assert len(variables) == 42

    assert set(variables) == set(mf.FEATURES)


# ==================================================
# 2. PRUEBAS DE DATA DRIFT
# ==================================================

def test_psi_distribuciones_identicas():

    referencia = pd.Series(
        np.arange(1000)
    )

    psi = mf.calcular_psi_numerico(
        referencia,
        referencia
    )

    assert np.isclose(psi, 0)


def test_psi_cambio_severo():

    rng = np.random.default_rng(42)

    referencia = pd.Series(
        rng.normal(100, 15, 10000)
    )

    actual = pd.Series(
        rng.normal(140, 15, 10000)
    )

    psi = mf.calcular_psi_numerico(
        referencia,
        actual
    )

    assert psi >= mf.PSI_CRITICAL


def test_psi_variable_constante():

    referencia = pd.Series([0] * 1000)

    actual = pd.Series(
        [0] * 700 + [1] * 300
    )

    psi = mf.calcular_psi_numerico(
        referencia,
        actual
    )

    assert psi >= mf.PSI_CRITICAL


def test_psi_categorico_identico():

    referencia = pd.Series(
        ["A", "B", "C"] * 100
    )

    psi = mf.calcular_psi_categorico(
        referencia,
        referencia
    )

    assert np.isclose(psi, 0)


def test_nuevas_categorias():

    referencia = pd.Series(["A", "B"])

    actual = pd.Series(["A", "B", "C"])

    assert mf.nuevas_categorias(
        referencia,
        actual
    ) == ["C"]


@pytest.mark.parametrize(
    "psi, esperado",
    [
        (0.00, "NORMAL"),
        (0.09, "NORMAL"),
        (0.10, "ADVERTENCIA"),
        (0.24, "ADVERTENCIA"),
        (0.25, "CRITICO"),
        (0.50, "CRITICO"),
        (np.nan, "NO EVALUABLE")
    ]
)
def test_umbrales_psi(psi, esperado):

    assert mf.clasificar_psi(
        psi
    ) == esperado


# ==================================================
# 3. PRUEBAS DE DESEMPENO PREDICTIVO
# ==================================================

def test_prediccion_perfecta():

    metricas = mf.calcular_metricas_monitoreo(
        [100, 200, 300],
        [100, 200, 300]
    )

    assert metricas["WAPE"] == 0

    assert metricas["MAE"] == 0

    assert metricas["RMSE"] == 0

    assert metricas["R2"] == 1

    assert metricas["Sesgo_Pct"] == 0


def test_calculo_wape():

    metricas = mf.calcular_metricas_monitoreo(
        [100, 200, 300],
        [90, 220, 270]
    )

    assert np.isclose(
        metricas["WAPE"], 10
    )


def test_sesgo_positivo():

    metricas = mf.calcular_metricas_monitoreo(
        [100, 200, 300],
        [110, 220, 330]
    )

    assert np.isclose(
        metricas["Sesgo_Pct"], 10
    )


@pytest.mark.parametrize(
    "actual, referencia, esperado",
    [
        (8, 10, "NORMAL"),
        (10, 10, "NORMAL"),
        (12, 10, "ADVERTENCIA"),
        (12.5, 10, "CRITICO"),
        (15, 10, "CRITICO"),
        (10, 0, "NO EVALUABLE")
    ]
)
def test_degradacion_predictiva(
    actual,
    referencia,
    esperado
):

    assert mf.clasificar_degradacion(
        actual,
        referencia
    ) == esperado


# ==================================================
# 4. PRUEBAS DE ALERTAS COMERCIALES
# ==================================================

@pytest.mark.parametrize(
    "desviacion, esperado",
    [
        (0, "NORMAL"),
        (9, "NORMAL"),
        (10, "ADVERTENCIA"),
        (-15, "ADVERTENCIA"),
        (20, "CRITICO"),
        (-25, "CRITICO"),
        (np.nan, "NO EVALUABLE")
    ]
)
def test_alertas_comerciales(
    desviacion,
    esperado
):

    assert mf.clasificar_desviacion_comercial(
        desviacion
    ) == esperado


# ==================================================
# 5. POLITICA DE REENTRENAMIENTO
# ==================================================

@pytest.mark.parametrize(
    "estado, dias, drift, calidad, alertas, esperado",
    [
        (
            "NORMAL", 0, 0, 0, 0,
            "MANTENER MODELO"
        ),
        (
            "NORMAL", 0, 3, 0, 3,
            "INTENSIFICAR MONITOREO"
        ),
        (
            "CRITICO", 0, 0, 0, 1,
            "EVALUAR REENTRENAMIENTO"
        ),
        (
            "NORMAL", 3, 0, 0, 3,
            "EVALUAR REENTRENAMIENTO"
        ),
        (
            "CRITICO", 5, 2, 1, 5,
            "VALIDAR DATOS"
        ),
        (
            "NORMAL", 2, 9, 0, 20,
            "INTENSIFICAR MONITOREO"
        )
    ]
)
def test_politica_reentrenamiento(
    estado,
    dias,
    drift,
    calidad,
    alertas,
    esperado
):

    resultado = mf.decidir_reentrenamiento(
        estado,
        dias,
        drift,
        calidad,
        alertas
    )

    assert resultado["Decision"] == esperado

    assert resultado["Reentrenar"] is False


# ==================================================
# 6. VALIDACION TEMPORAL
# ==================================================

def test_referencia_estacional():

    train = pd.DataFrame({
        "date": pd.date_range(
            "2016-01-01",
            "2016-12-31",
            freq="D"
        )
    })

    monitoring = pd.DataFrame({
        "date": pd.date_range(
            "2017-07-01",
            "2017-08-15",
            freq="D"
        )
    })

    resultado = construir_referencia_estacional(
        train,
        monitoring
    )

    assert len(resultado) == 46

    assert resultado["date"].min() == (
        pd.Timestamp("2016-07-01")
    )

    assert resultado["date"].max() == (
        pd.Timestamp("2016-08-15")
    )

    assert (
        resultado["date"].max()
        < monitoring["date"].min()
    )


# ==================================================
# 7. EQUIVALENCIA NOTEBOOK VS SCRIPT
# ==================================================

def test_equivalencia_monitoreo():

    ruta_notebook = (
        ROOT / "reports" / "metrics"
        / "69_decision_reentrenamiento.csv"
    )

    ruta_script = (
        ROOT / "docs" / "evidencias"
        / "automated_monitoring_latest.json"
    )

    notebook = pd.read_csv(
        ruta_notebook
    ).iloc[0]

    script = json.loads(
        ruta_script.read_text(
            encoding="utf-8-sig"
        )
    )

    assert np.isclose(
        notebook["WAPE_Referencia"],
        script["wape_reference"]
    )

    assert np.isclose(
        notebook["WAPE_Monitoreo"],
        script["wape_monitoring"]
    )

    assert notebook["Total_Alertas"] == (
        script["total_alerts"]
    )

    assert notebook["Max_Dias_Criticos"] == (
        script["max_consecutive_critical_days"]
    )

    assert notebook["Drift_Comercial_Critico"] == (
        script["critical_commercial_drift"]
    )

    assert notebook["Estado_Global"] == (
        script["predictive_status"]
    )

    assert notebook["Decision"] == (
        script["Decision"]
    )

    assert str(notebook["Version"]) == (
        str(script["model_version"])
    )

    assert script["Reentrenar"] is False


# ==================================================
# 8. INTEGRIDAD DE ARCHIVOS GENERADOS
# ==================================================

def test_archivos_monitoreo():

    ruta = (
        ROOT / "docs" / "evidencias"
        / "automated_monitoring_latest.json"
    )

    resumen = json.loads(
        ruta.read_text(encoding="utf-8-sig")
    )

    carpeta = (
        ROOT / "reports" / "monitoring"
        / resumen["execution_id"]
    )

    archivos = [
        "data_drift_general.csv",
        "data_drift_estacional.csv",
        "comparacion_drift.csv",
        "monitoreo_diario.csv",
        "persistencia_temporal.csv",
        "alertas_temporales.csv",
        "alertas_sucursal.csv",
        "alertas_familia.csv",
        "alertas_series.csv",
        "motor_alertas.csv",
        "resumen_ejecutivo.csv",
        "predicciones.parquet",
        "summary.json"
    ]

    for archivo in archivos:

        assert (carpeta / archivo).is_file()

        assert (
            carpeta / archivo
        ).stat().st_size > 0