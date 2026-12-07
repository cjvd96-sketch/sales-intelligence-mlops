import json

import numpy as np
import pandas as pd
import streamlit as st

from pathlib import Path


# ==================================================
# 1. RUTAS DEL PROYECTO
# ==================================================

ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data"

PROCESSED_PATH = DATA_PATH / "processed"

METRICS_PATH = ROOT / "reports" / "metrics"

FIGURES_PATH = ROOT / "reports" / "figures"

MONITORING_PATH = ROOT / "reports" / "monitoring"

EVIDENCE_PATH = ROOT / "docs" / "evidencias"


# ==================================================
# 2. FUNCIONES GENERALES DE CARGA
# ==================================================

def validate_file(path):

    path = Path(path)

    if not path.is_file():

        raise FileNotFoundError(
            f"Archivo no disponible: {path}"
        )

    return path


@st.cache_data(show_spinner=False)
def _read_csv(path, modified_time):

    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def _read_parquet(path, modified_time):

    return pd.read_parquet(path)


@st.cache_data(show_spinner=False)
def _read_json(path, modified_time):

    return json.loads(
        Path(path).read_text(
            encoding="utf-8-sig"
        )
    )


def load_csv(path):

    path = validate_file(path)

    return _read_csv(
        str(path),
        path.stat().st_mtime_ns
    )


def load_parquet(path):

    path = validate_file(path)

    return _read_parquet(
        str(path),
        path.stat().st_mtime_ns
    )


def load_json(path):

    path = validate_file(path)

    return _read_json(
        str(path),
        path.stat().st_mtime_ns
    )


# ==================================================
# 3. METRICAS Y EVIDENCIAS
# ==================================================

def load_metric(filename):

    return load_csv(
        METRICS_PATH / filename
    )


def load_evidence(filename):

    return load_json(
        EVIDENCE_PATH / filename
    )


def load_feature_schema():

    return load_json(
        ROOT / "feature_schema.json"
    )


def load_model_manifest():

    return load_json(
        ROOT / "model_manifest.json"
    )


def load_monitoring_policy():

    return load_json(
        ROOT / "monitoring" /
        "monitoring_policy.json"
    )


# ==================================================
# 4. RESULTADOS DEL MONITOREO
# ==================================================

def load_monitoring_summary():

    return load_evidence(
        "automated_monitoring_latest.json"
    )


def get_monitoring_directory():

    resumen = load_monitoring_summary()

    execution_id = resumen["execution_id"]

    directorio = (
        MONITORING_PATH / execution_id
    ).resolve()

    if directorio.parent != MONITORING_PATH.resolve():

        raise ValueError(
            "Identificador de ejecucion no valido"
        )

    if not directorio.is_dir():

        raise FileNotFoundError(
            f"No existe la ejecucion: {directorio}"
        )

    return directorio


def load_monitoring_table(filename):

    directorio = get_monitoring_directory()

    return load_csv(
        directorio / filename
    )


def load_monitoring_predictions():

    directorio = get_monitoring_directory()

    datos = load_parquet(
        directorio / "predicciones.parquet"
    )

    datos["date"] = pd.to_datetime(
        datos["date"]
    )

    return datos


# ==================================================
# 5. DATOS HISTORICOS
# ==================================================

def load_historical_sales():

    datasets = []

    archivos = {
        "train.parquet": "Entrenamiento",
        "validation.parquet": "Validacion",
        "test.parquet": "Prueba final",
        "monitoring.parquet": "Monitoreo"
    }

    for filename, periodo in archivos.items():

        datos = load_parquet(
            PROCESSED_PATH / filename
        )

        columnas = [
            "date",
            "store_nbr",
            "family",
            "sales",
            "onpromotion"
        ]

        datos = datos[columnas].copy()

        datos["Periodo"] = periodo

        datasets.append(datos)

    historico = pd.concat(
        datasets,
        ignore_index=True
    )

    historico["date"] = pd.to_datetime(
        historico["date"]
    )

    historico["Anio"] = (
        historico["date"].dt.year
    )

    historico["Mes"] = (
        historico["date"].dt.month
    )

    historico["Anio_Mes"] = (
        historico["date"]
        .dt.to_period("M")
        .astype(str)
    )

    return historico.sort_values(
        ["date", "store_nbr", "family"]
    ).reset_index(drop=True)


def load_processed_dataset(periodo):

    archivos = {
        "train": "train.parquet",
        "validation": "validation.parquet",
        "test": "test.parquet",
        "monitoring": "monitoring.parquet"
    }

    if periodo not in archivos:

        raise ValueError(
            f"Periodo no valido: {periodo}"
        )

    datos = load_parquet(
        PROCESSED_PATH / archivos[periodo]
    )

    datos["date"] = pd.to_datetime(
        datos["date"]
    )

    return datos


# ==================================================
# 6. FILTROS COMERCIALES
# ==================================================

def filter_sales(
    datos,
    start_date=None,
    end_date=None,
    stores=None,
    families=None
):

    resultado = datos.copy()

    if start_date is not None:

        resultado = resultado[
            resultado["date"] >=
            pd.Timestamp(start_date)
        ]

    if end_date is not None:

        resultado = resultado[
            resultado["date"] <=
            pd.Timestamp(end_date)
        ]

    if stores is not None:

        resultado = resultado[
            resultado["store_nbr"].isin(stores)
        ]

    if families is not None:

        resultado = resultado[
            resultado["family"].isin(families)
        ]

    return resultado.copy()


# ==================================================
# 7. INDICADORES PREDICTIVOS DINAMICOS
# ==================================================

def calculate_prediction_metrics(datos):

    if datos.empty:

        return {
            "registros": 0,
            "ventas_reales": 0.0,
            "ventas_predichas": 0.0,
            "wape": np.nan,
            "mae": np.nan,
            "rmse": np.nan,
            "r2": np.nan,
            "sesgo_pct": np.nan,
            "cumplimiento_pct": np.nan
        }

    real = datos["sales"].to_numpy(
        dtype=float
    )

    pred = datos["predicted_sales"].to_numpy(
        dtype=float
    )

    error = pred - real

    total_real = float(real.sum())

    total_pred = float(pred.sum())

    denominador_wape = float(
        np.abs(real).sum()
    )

    ss_res = np.square(error).sum()

    ss_tot = np.square(
        real - real.mean()
    ).sum()

    return {

        "registros": len(datos),

        "ventas_reales": total_real,

        "ventas_predichas": total_pred,

        "wape": (
            float(
                np.abs(error).sum()
                / denominador_wape * 100
            )
            if denominador_wape > 0
            else np.nan
        ),

        "mae": float(
            np.abs(error).mean()
        ),

        "rmse": float(
            np.sqrt(
                np.square(error).mean()
            )
        ),

        "r2": (
            float(1 - ss_res / ss_tot)
            if len(real) >= 2 and ss_tot > 0
            else np.nan
        ),

        "sesgo_pct": (
            float(
                error.sum() / total_real * 100
            )
            if total_real > 0
            else np.nan
        ),

        "cumplimiento_pct": (
            float(
                total_real / total_pred * 100
            )
            if total_pred > 0
            else np.nan
        )
    }


# ==================================================
# 8. EXPORTACION DE INFORMACION
# ==================================================

def dataframe_to_csv(datos):

    return datos.to_csv(
        index=False,
        sep=";",
        decimal=","
    ).encode("utf-8-sig")


# ==================================================
# 9. ACTUALIZACION DE CACHE
# ==================================================

def refresh_data():

    st.cache_data.clear()