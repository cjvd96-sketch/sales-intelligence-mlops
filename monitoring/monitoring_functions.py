import json

import numpy as np
import pandas as pd

from pathlib import Path

from scipy.stats import (
    ks_2samp,
    chi2_contingency,
    wasserstein_distance
)

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


ROOT = Path(__file__).resolve().parents[1]


# Configuracion de caracteristicas

with open(
    ROOT / "feature_schema.json",
    encoding="utf-8"
) as archivo:

    schema = json.load(archivo)


# Politica de monitoreo

with open(
    ROOT / "monitoring" / "monitoring_policy.json",
    encoding="utf-8"
) as archivo:

    politica = json.load(archivo)


FEATURES = schema["features"]

TARGET = schema["target"]

VARIABLES_BINARIAS = list(
    schema["binary_features"]
)

VARIABLES_CATEGORICAS = [
    variable
    for variable in schema["categorical_features"]
    if variable not in VARIABLES_BINARIAS
]

VARIABLES_NUMERICAS = [
    variable
    for variable in FEATURES
    if variable not in VARIABLES_BINARIAS
    and variable not in VARIABLES_CATEGORICAS
]


# Umbrales de Data Drift

PSI_WARNING = politica["data_drift"]["warning"]

PSI_CRITICAL = politica["data_drift"]["critical"]

PSI_BINS = politica["data_drift"]["bins"]

PSI_EPSILON = 1e-6

STATISTICAL_ALPHA = 0.05

NULL_WARNING_PP = (
    politica["data_drift"]["null_warning_pp"]
)

NULL_CRITICAL_PP = (
    politica["data_drift"]["null_critical_pp"]
)


# Umbrales de desempeno predictivo

CONCEPT_WARNING = (
    politica["performance"]["warning_relative_pct"]
)

CONCEPT_CRITICAL = (
    politica["performance"]["critical_relative_pct"]
)

DIAS_CRITICOS_CONSECUTIVOS = (
    politica["performance"]["consecutive_critical_days"]
)


# Umbrales comerciales

COMMERCIAL_WARNING = (
    politica["commercial"]["warning_deviation_pct"]
)

COMMERCIAL_CRITICAL = (
    politica["commercial"]["critical_deviation_pct"]
)

def clasificar_psi(valor):

    if not np.isfinite(valor):
        return "NO EVALUABLE"

    if valor >= PSI_CRITICAL:
        return "CRITICO"

    if valor >= PSI_WARNING:
        return "ADVERTENCIA"

    return "NORMAL"


def calcular_psi(proporcion_ref, proporcion_actual):

    p = np.asarray(
        proporcion_ref,
        dtype=float
    )

    q = np.asarray(
        proporcion_actual,
        dtype=float
    )

    assert len(p) == len(q)

    p = np.maximum(p, PSI_EPSILON)
    q = np.maximum(q, PSI_EPSILON)

    p = p / p.sum()
    q = q / q.sum()

    psi = np.sum(
        (q - p) * np.log(q / p)
    )

    return float(psi)


def calcular_psi_categorico(referencia, actual):

    ref = (
        referencia.astype("string")
        .fillna("__MISSING__")
    )

    act = (
        actual.astype("string")
        .fillna("__MISSING__")
    )

    categorias = sorted(
        set(ref.unique()) |
        set(act.unique())
    )

    p = (
        ref.value_counts(normalize=True)
        .reindex(categorias, fill_value=0)
    )

    q = (
        act.value_counts(normalize=True)
        .reindex(categorias, fill_value=0)
    )

    return calcular_psi(p, q)


def calcular_psi_numerico(referencia, actual):

    ref = pd.to_numeric(
        referencia,
        errors="raise"
    )

    act = pd.to_numeric(
        actual,
        errors="raise"
    )

    ref_validos = ref.dropna()

    act_validos = act.dropna()

    if ref_validos.empty:
        return np.nan

    # Tratamiento de variables constantes

    if ref_validos.nunique() == 1:

        constante = ref_validos.iloc[0]

        p = [
            (ref < constante).sum(),
            (ref == constante).sum(),
            (ref > constante).sum(),
            ref.isna().sum()
        ]

        q = [
            (act < constante).sum(),
            (act == constante).sum(),
            (act > constante).sum(),
            act.isna().sum()
        ]

        return calcular_psi(
            np.array(p) / len(ref),
            np.array(q) / len(act)
        )

    # Intervalos definidos con la referencia

    cuantiles = np.linspace(
        0,
        1,
        PSI_BINS + 1
    )

    cortes = np.unique(
        np.quantile(
            ref_validos,
            cuantiles
        )
    )

    interiores = cortes[1:-1]

    limites = np.concatenate([
        [-np.inf],
        interiores,
        [np.inf]
    ])

    # Alternativa para distribuciones discretas

    if len(limites) <= 2:

        limites = np.array([
            -np.inf,
            ref_validos.min(),
            np.nextafter(
                ref_validos.min(),
                np.inf
            ),
            np.inf
        ])

    conteo_ref = np.histogram(
        ref_validos,
        bins=limites
    )[0]

    conteo_act = np.histogram(
        act_validos,
        bins=limites
    )[0]

    # Incorporacion de nulos como intervalo separado

    conteo_ref = np.append(
        conteo_ref,
        ref.isna().sum()
    )

    conteo_act = np.append(
        conteo_act,
        act.isna().sum()
    )

    p = conteo_ref / len(ref)

    q = conteo_act / len(act)

    return calcular_psi(p, q)


def calcular_ks(referencia, actual):

    ref = pd.to_numeric(
        referencia
    ).dropna()

    act = pd.to_numeric(
        actual
    ).dropna()

    if ref.empty or act.empty:
        return np.nan, np.nan

    resultado = ks_2samp(
        ref,
        act
    )

    return (
        float(resultado.statistic),
        float(resultado.pvalue)
    )


def calcular_wasserstein(referencia, actual):

    ref = pd.to_numeric(
        referencia
    ).dropna()

    act = pd.to_numeric(
        actual
    ).dropna()

    if ref.empty or act.empty:
        return np.nan

    return float(
        wasserstein_distance(
            ref,
            act
        )
    )


def calcular_chi2(referencia, actual):

    ref = (
        referencia.astype("string")
        .fillna("__MISSING__")
    )

    act = (
        actual.astype("string")
        .fillna("__MISSING__")
    )

    categorias = sorted(
        set(ref.unique()) |
        set(act.unique())
    )

    if len(categorias) <= 1:
        return 0.0, 1.0

    frecuencias_ref = (
        ref.value_counts()
        .reindex(categorias, fill_value=0)
    )

    frecuencias_act = (
        act.value_counts()
        .reindex(categorias, fill_value=0)
    )

    tabla = np.array([
        frecuencias_ref.values,
        frecuencias_act.values
    ])

    estadistico, pvalor, _, esperadas = (
        chi2_contingency(
            tabla,
            correction=False
        )
    )

    # Evitar interpretar pruebas con
    # frecuencias esperadas insuficientes

    if (esperadas < 5).any():
        return float(estadistico), np.nan

    return (
        float(estadistico),
        float(pvalor)
    )


def nuevas_categorias(referencia, actual):

    categorias_ref = set(
        referencia.dropna().astype(str)
    )

    categorias_act = set(
        actual.dropna().astype(str)
    )

    return sorted(
        categorias_act - categorias_ref
    )


def evaluar_data_drift(
    referencia,
    actual,
    escenario
):

    resultados = []

    for variable in FEATURES:

        ref = referencia[variable]

        act = actual[variable]

        ks = np.nan
        ks_pvalor = np.nan

        chi2 = np.nan
        chi2_pvalor = np.nan

        wasserstein = np.nan

        categorias_nuevas = []


        # Variables binarias

        if variable in VARIABLES_BINARIAS:

            tipo = "Binaria"

            psi = calcular_psi_categorico(
                ref,
                act
            )

            chi2, chi2_pvalor = calcular_chi2(
                ref,
                act
            )

            categorias_nuevas = nuevas_categorias(
                ref,
                act
            )


        # Variables categoricas

        elif variable in VARIABLES_CATEGORICAS:

            tipo = "Categorica"

            psi = calcular_psi_categorico(
                ref,
                act
            )

            chi2, chi2_pvalor = calcular_chi2(
                ref,
                act
            )

            categorias_nuevas = nuevas_categorias(
                ref,
                act
            )


        # Variables numericas

        else:

            tipo = "Numerica"

            psi = calcular_psi_numerico(
                ref,
                act
            )

            ks, ks_pvalor = calcular_ks(
                ref,
                act
            )

            wasserstein = calcular_wasserstein(
                ref,
                act
            )


        # Evaluacion de valores faltantes

        nulos_ref = ref.isna().mean() * 100

        nulos_act = act.isna().mean() * 100

        variacion_nulos = (
            nulos_act - nulos_ref
        )


        # Consolidacion de indicadores

        resultados.append({
            "Escenario": escenario,
            "Variable": variable,
            "Tipo": tipo,
            "PSI": psi,
            "Estado_PSI": clasificar_psi(psi),
            "KS": ks,
            "KS_P_Valor": ks_pvalor,
            "Chi2": chi2,
            "Chi2_P_Valor": chi2_pvalor,
            "Wasserstein": wasserstein,
            "Nulos_Referencia_Pct": nulos_ref,
            "Nulos_Actual_Pct": nulos_act,
            "Variacion_Nulos_PP": variacion_nulos,
            "Nuevas_Categorias": len(
                categorias_nuevas
            ),
            "Detalle_Nuevas_Categorias": (
                ", ".join(categorias_nuevas)
            ),
            "Unicos_Referencia": ref.nunique(),
            "Unicos_Actual": act.nunique(),
            "Constante_Referencia": (
                ref.nunique() <= 1
            )
        })


    return (
        pd.DataFrame(resultados)
        .sort_values(
            "PSI",
            ascending=False
        )
        .reset_index(drop=True)
    )


def clasificar_variable_comercial(variable):

    estructurales = [
        "store_nbr",
        "family",
        "city",
        "state",
        "store_type",
        "cluster"
    ]

    temporales = [
        "time_index",
        "year",
        "month",
        "quarter",
        "day_of_month",
        "day_of_week",
        "week_of_year",
        "day_of_year",
        "is_weekend",
        "is_month_start",
        "is_month_end",
        "days_in_month"
    ]

    if variable in estructurales:
        return "Estructural"

    if variable == "onpromotion":
        return "Promocional"

    if variable in temporales:
        return "Temporal"

    if variable.startswith((
        "lag_",
        "rolling_",
        "trend_",
        "growth_",
        "cv_"
    )):
        return "Historica"

    if any(
        termino in variable
        for termino in [
            "holiday",
            "event",
            "workday",
            "payday",
            "bridge",
            "christmas"
        ]
    ):
        return "Calendario comercial"

    return "Otros"


def interpretar_drift(fila):

    grupo = fila["Grupo_Comercial"]

    estado = fila["Estado_Estacional"]

    if estado == "NO EVALUABLE":
        return "REVISION DE CALIDAD"

    if estado == "NORMAL":
        return "ESTABLE"

    if grupo == "Temporal":
        return "CAMBIO TEMPORAL"

    if grupo == "Calendario comercial":
        return "REVISION DE CALENDARIO"

    if grupo == "Estructural":
        return "REVISION ESTRUCTURAL"

    if estado == "CRITICO":
        return "ALERTA COMERCIAL"

    if estado == "ADVERTENCIA":
        return "SEGUIMIENTO"

    return "REVISION MANUAL"


def calcular_metricas_monitoreo(
    valores_reales,
    predicciones
):

    y_real = np.asarray(
        valores_reales,
        dtype=float
    )

    y_pred = np.asarray(
        predicciones,
        dtype=float
    )

    assert len(y_real) == len(y_pred)

    assert np.isfinite(y_real).all()

    assert np.isfinite(y_pred).all()

    error = y_pred - y_real

    total_real = np.abs(y_real).sum()

    wape = (
        np.abs(error).sum()
        / total_real * 100
        if total_real > 0
        else np.nan
    )

    sesgo = (
        error.sum()
        / total_real * 100
        if total_real > 0
        else np.nan
    )

    return {
        "Registros": len(y_real),
        "Ventas_Reales": float(y_real.sum()),
        "Ventas_Predichas": float(y_pred.sum()),
        "WAPE": float(wape),
        "MAE": float(
            mean_absolute_error(y_real, y_pred)
        ),
        "RMSE": float(
            np.sqrt(
                mean_squared_error(y_real, y_pred)
            )
        ),
        "R2": float(
            r2_score(y_real, y_pred)
        ) if len(y_real) > 1 else np.nan,
        "Sesgo_Pct": float(sesgo)
    }


def clasificar_degradacion(
    wape_actual,
    wape_referencia
):

    if (
        not np.isfinite(wape_actual)
        or not np.isfinite(wape_referencia)
        or wape_referencia <= 0
    ):
        return "NO EVALUABLE"

    degradacion = (
        wape_actual / wape_referencia - 1
    ) * 100

    if degradacion >= CONCEPT_CRITICAL:
        return "CRITICO"

    if degradacion >= CONCEPT_WARNING:
        return "ADVERTENCIA"

    return "NORMAL"


def clasificar_desviacion_comercial(desviacion):

    if not np.isfinite(desviacion):
        return "NO EVALUABLE"

    magnitud = abs(desviacion)

    if magnitud >= COMMERCIAL_CRITICAL:
        return "CRITICO"

    if magnitud >= COMMERCIAL_WARNING:
        return "ADVERTENCIA"

    return "NORMAL"


def evaluar_segmentos(dataset, agrupadores):

    resultados = []

    for claves, grupo in dataset.groupby(
        agrupadores
    ):

        if not isinstance(claves, tuple):
            claves = (claves,)

        metricas = calcular_metricas_monitoreo(
            grupo[TARGET],
            grupo["predicted_sales"]
        )

        real = metricas["Ventas_Reales"]

        predicho = metricas["Ventas_Predichas"]

        cumplimiento = (
            real / predicho * 100
            if predicho > 0
            else np.nan
        )

        desviacion = (
            (real - predicho) / predicho * 100
            if predicho > 0
            else np.nan
        )

        resultados.append({
            **dict(zip(agrupadores, claves)),
            **metricas,
            "Cumplimiento_Pct": cumplimiento,
            "Desviacion_Volumen": real - predicho,
            "Desviacion_Comercial_Pct": desviacion,
            "Alerta_Comercial":
                clasificar_desviacion_comercial(
                    desviacion
                )
        })

    return pd.DataFrame(resultados)


def decidir_reentrenamiento(
    estado_global,
    dias_criticos,
    drift_comercial_critico,
    problemas_calidad,
    alertas_relevantes
):

    if problemas_calidad > 0:

        return {
            "Decision": "VALIDAR DATOS",
            "Reentrenar": False,
            "Motivo": (
                "Existen problemas de calidad"
                " o indicadores no evaluables"
            )
        }

    if (
        estado_global == "CRITICO"
        or dias_criticos
        >= DIAS_CRITICOS_CONSECUTIVOS
    ):

        return {
            "Decision": "EVALUAR REENTRENAMIENTO",
            "Reentrenar": False,
            "Motivo": (
                "Se detecto deterioro predictivo"
                " critico o persistente"
            )
        }

    if (
        estado_global == "ADVERTENCIA"
        or drift_comercial_critico > 0
        or alertas_relevantes > 0
    ):

        return {
            "Decision": "INTENSIFICAR MONITOREO",
            "Reentrenar": False,
            "Motivo": (
                "Existen desviaciones que"
                " requieren investigacion"
            )
        }

    return {
        "Decision": "MANTENER MODELO",
        "Reentrenar": False,
        "Motivo": (
            "No se identificaron condiciones"
            " que justifiquen una intervencion"
        )
    }


