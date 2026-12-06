import os
import json
import logging

from pathlib import Path

import mlflow
import mlflow.sklearn

from mlflow import MlflowClient


logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[1]

# Configuracion del servidor y registro de modelos

TRACKING_URI = os.getenv(
    "MLFLOW_TRACKING_URI",
    "http://127.0.0.1:5000"
)

MODEL_NAME = os.getenv(
    "MODEL_NAME",
    "sales_forecast_model"
)

MODEL_ALIAS = os.getenv(
    "MODEL_ALIAS",
    "champion"
)


def cargar_esquema():

    ruta = ROOT / "feature_schema.json"

    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def cargar_modelo():

    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_registry_uri(TRACKING_URI)

    client = MlflowClient(
        tracking_uri=TRACKING_URI,
        registry_uri=TRACKING_URI
    )

    # Resolucion del alias del modelo

    version = client.get_model_version_by_alias(
        MODEL_NAME,
        MODEL_ALIAS
    )

    if version.status != "READY":
        raise RuntimeError(
            "La version del modelo no esta disponible."
        )

    alias_uri = (
        f"models:/{MODEL_NAME}@{MODEL_ALIAS}"
    )

    version_uri = (
        f"models:/{MODEL_NAME}/{version.version}"
    )

    # Carga de la version resuelta mediante el alias

    logger.info(
        "Cargando modelo %s",
        version_uri
    )

    modelo = mlflow.sklearn.load_model(
        version_uri
    )

    schema = cargar_esquema()

    # Validacion del esquema de entrada

    features_modelo = list(
        modelo.feature_names_in_
    )

    if features_modelo != schema["features"]:
        raise ValueError(
            "El esquema no coincide con las "
            "caracteristicas del modelo."
        )

    # Informacion de trazabilidad

    metadata = {
        "model_name": MODEL_NAME,
        "version": str(version.version),
        "alias": MODEL_ALIAS,
        "run_id": version.run_id,
        "alias_uri": alias_uri,
        "version_uri": version_uri,
        "total_features": len(schema["features"]),
        "schema_version": schema["schema_version"],
        "forecast_horizon_days": (
            schema["forecast_horizon_days"]
        ),
        "status": "READY"
    }

    logger.info(
        "Modelo cargado correctamente. Version: %s",
        version.version
    )

    return modelo, metadata, schema