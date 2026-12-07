import os
import math

import numpy as np
import requests


# ==================================================
# 1. CONFIGURACION
# ==================================================

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:30080"
).rstrip("/")

MLFLOW_URL = os.getenv(
    "MLFLOW_TRACKING_URI",
    "http://127.0.0.1:5000"
).rstrip("/")

TIMEOUT = 30


# ==================================================
# 2. CLIENTE HTTP
# ==================================================

class APIError(Exception):

    pass


def request_api(
    endpoint,
    method="GET",
    payload=None
):

    url = f"{API_URL}/{endpoint.lstrip('/')}"

    try:

        response = requests.request(
            method=method,
            url=url,
            json=payload,
            timeout=TIMEOUT
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as error:

        raise APIError(
            f"No se pudo consultar la API: {error}"
        ) from error

    except ValueError as error:

        raise APIError(
            "La API devolvio una respuesta invalida"
        ) from error


# ==================================================
# 3. ESTADO DE LA API
# ==================================================

def get_health():

    return request_api("health")


def get_model_info():

    return request_api("model-info")


def get_schema():

    return request_api("schema")


def get_api_status():

    try:

        health = get_health()

        model_info = get_model_info()

        disponible = (
            health.get("status") == "healthy"
            and health.get("model_loaded") is True
        )

        return {
            "available": disponible,
            "health": health,
            "model": model_info,
            "error": None
        }

    except APIError as error:

        return {
            "available": False,
            "health": {},
            "model": {},
            "error": str(error)
        }


# ==================================================
# 4. ESTADO DE MLFLOW
# ==================================================

def get_mlflow_status():

    try:

        response = requests.get(
            f"{MLFLOW_URL}/health",
            timeout=5
        )

        return {
            "available": response.status_code == 200,
            "url": MLFLOW_URL,
            "status_code": response.status_code
        }

    except requests.exceptions.RequestException:

        return {
            "available": False,
            "url": MLFLOW_URL,
            "status_code": None
        }


# ==================================================
# 5. PREPARACION DE VARIABLES
# ==================================================

def normalize_value(value):

    if isinstance(value, np.generic):

        value = value.item()

    if isinstance(value, float):

        if not math.isfinite(value):

            raise ValueError(
                "Se detecto un valor numerico no valido"
            )

    return value


# ==================================================
# 6. PREDICCION INDIVIDUAL
# ==================================================

def predict_sales(features):

    payload = {
        "features": {
            key: normalize_value(value)
            for key, value in features.items()
        }
    }

    return request_api(
        endpoint="predict",
        method="POST",
        payload=payload
    )