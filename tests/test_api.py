import os
import json
import math

import pytest
import requests
import pandas as pd

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

TIMEOUT = 60


# Fixtures de configuracion y datos

@pytest.fixture(scope="session")
def schema():

    response = requests.get(
        f"{API_URL}/schema",
        timeout=TIMEOUT
    )

    response.raise_for_status()

    return response.json()


@pytest.fixture(scope="session")
def manifest():

    with open(
        ROOT / "model_manifest.json",
        encoding="utf-8"
    ) as archivo:

        return json.load(archivo)


@pytest.fixture(scope="session")
def registros(schema):

    test_df = pd.read_parquet(
        ROOT / "data" / "processed" / "test.parquet"
    )

    return json.loads(
        test_df.head(5)[schema["features"]].to_json(
            orient="records",
            double_precision=15
        )
    )


# Funciones auxiliares

def solicitud_individual(registro):

    return requests.post(
        f"{API_URL}/predict",
        json={"features": registro},
        timeout=TIMEOUT
    )


def solicitud_lote(registros):

    return requests.post(
        f"{API_URL}/predict/batch",
        json={"records": registros},
        timeout=TIMEOUT
    )


# 1. Disponibilidad del servicio

def test_health():

    response = requests.get(
        f"{API_URL}/health",
        timeout=TIMEOUT
    )

    assert response.status_code == 200

    resultado = response.json()

    assert resultado["status"] == "healthy"
    assert resultado["model_loaded"] is True


# 2. Trazabilidad del modelo

def test_model_info(manifest):

    response = requests.get(
        f"{API_URL}/model-info",
        timeout=TIMEOUT
    )

    assert response.status_code == 200

    resultado = response.json()

    modelo = manifest["model"]

    assert resultado["model_name"] == modelo["registered_name"]
    assert resultado["version"] == modelo["version"]
    assert resultado["alias"] == modelo["alias"]
    assert resultado["run_id"] == modelo["training_run_id"]


# 3. Esquema de caracteristicas

def test_feature_schema(schema):

    assert len(schema["features"]) == 42

    assert len(set(schema["features"])) == 42

    assert "sales" not in schema["features"]


# 4. Prediccion individual

def test_predict_individual(registros):

    response = solicitud_individual(
        registros[0]
    )

    assert response.status_code == 200

    resultado = response.json()

    assert resultado["status"] == "success"

    venta = resultado["prediction"]["predicted_sales"]

    assert math.isfinite(venta)
    assert venta >= 0


# 5. Prediccion por lotes

def test_predict_batch(registros):

    response = solicitud_lote(registros)

    assert response.status_code == 200

    resultado = response.json()

    assert resultado["total_predictions"] == 5
    assert len(resultado["predictions"]) == 5

    for prediccion in resultado["predictions"]:

        venta = prediccion["predicted_sales"]

        assert math.isfinite(venta)
        assert venta >= 0


# 6. Consistencia predictiva

def test_prediction_consistency(registros):

    response_individual = solicitud_individual(
        registros[0]
    )

    response_lote = solicitud_lote(registros)

    assert response_individual.status_code == 200
    assert response_lote.status_code == 200

    individual = response_individual.json()

    lote = response_lote.json()

    pred_individual = (
        individual["prediction"]["predicted_sales"]
    )

    pred_lote = (
        lote["predictions"][0]["predicted_sales"]
    )

    assert math.isclose(
        pred_individual,
        pred_lote,
        rel_tol=1e-6,
        abs_tol=1e-6
    )


# 7. Variable faltante

def test_missing_feature(registros):

    registro = registros[0].copy()

    registro.pop("lag_7")

    response = solicitud_individual(registro)

    assert response.status_code == 422


# 8. Variable adicional

def test_extra_feature(registros):

    registro = registros[0].copy()

    registro["variable_no_autorizada"] = 100

    response = solicitud_individual(registro)

    assert response.status_code == 422


# 9. Sucursal fuera del alcance

def test_invalid_store(registros):

    registro = registros[0].copy()

    registro["store_nbr"] = 9999

    response = solicitud_individual(registro)

    assert response.status_code == 422


# 10. Familia fuera del alcance

def test_invalid_family(registros):

    registro = registros[0].copy()

    registro["family"] = "INVALID_FAMILY"

    response = solicitud_individual(registro)

    assert response.status_code == 422


# 11. Promociones negativas

def test_negative_promotion(registros):

    registro = registros[0].copy()

    registro["onpromotion"] = -10

    response = solicitud_individual(registro)

    assert response.status_code == 422


# 12. Tipo de dato incorrecto

def test_invalid_data_type(registros):

    registro = registros[0].copy()

    registro["lag_7"] = "invalid_value"

    response = solicitud_individual(registro)

    assert response.status_code == 422


# 13. Lote vacio

def test_empty_batch():

    response = solicitud_lote([])

    assert response.status_code == 422


# 14. Indicador binario incorrecto

def test_invalid_binary_feature(registros):

    registro = registros[0].copy()

    registro["is_weekend"] = 5

    response = solicitud_individual(registro)

    assert response.status_code == 422


# 15. Identificacion de la instancia

def test_instance_identification(registros):

    response = solicitud_individual(
        registros[0]
    )

    assert response.status_code == 200

    resultado = response.json()

    assert isinstance(resultado["pod_name"], str)

    assert len(resultado["pod_name"].strip()) > 0