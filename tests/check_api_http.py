import json
import math
import os

import requests
import pandas as pd

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

TIMEOUT = 60


# Verificacion del estado del servicio

response = requests.get(
    f"{API_URL}/health",
    timeout=TIMEOUT
)

response.raise_for_status()

health = response.json()

assert health["status"] == "healthy"
assert health["model_loaded"] is True

print("ESTADO DEL SERVICIO: PASS")

print(json.dumps(health, indent=4))


# Recuperacion del esquema

response = requests.get(
    f"{API_URL}/schema",
    timeout=TIMEOUT
)

response.raise_for_status()

schema = response.json()

assert len(schema["features"]) == 42

print("\nESQUEMA DE PREDICTORES: PASS")


# Carga de registros de prueba

test_df = pd.read_parquet(
    ROOT / "data" / "processed" / "test.parquet"
)

muestra = test_df.head(5)

registros = json.loads(
    muestra[schema["features"]].to_json(
        orient="records",
        double_precision=15
    )
)


# Prediccion individual

response = requests.post(
    f"{API_URL}/predict",
    json={
        "features": registros[0]
    },
    timeout=TIMEOUT
)

response.raise_for_status()

individual = response.json()

assert individual["status"] == "success"

assert individual["model_version"] == "2"

assert individual["model_alias"] == "champion"

assert individual["prediction"]["predicted_sales"] >= 0

print("\nPREDICCION INDIVIDUAL: PASS")

print(json.dumps(individual, indent=4))


# Prediccion por lotes

response = requests.post(
    f"{API_URL}/predict/batch",
    json={
        "records": registros
    },
    timeout=TIMEOUT
)

response.raise_for_status()

lote = response.json()

assert lote["status"] == "success"

assert lote["total_predictions"] == 5

assert len(lote["predictions"]) == 5

assert lote["model_version"] == individual["model_version"]

assert lote["run_id"] == individual["run_id"]

assert math.isclose(
    individual["prediction"]["predicted_sales"],
    lote["predictions"][0]["predicted_sales"],
    rel_tol=1e-6,
    abs_tol=1e-6
)

print("\nPREDICCION POR LOTES: PASS")

print(json.dumps(lote, indent=4))


# Comparacion de ventas reales y predichas

comparacion = muestra[
    ["date", "store_nbr", "family", "sales"]
].copy()

comparacion["predicted_sales"] = [
    resultado["predicted_sales"]
    for resultado in lote["predictions"]
]

print("\nCOMPARACION DE RESULTADOS")

print(comparacion.to_string(index=False))


# Validacion de entradas incompletas

registro_invalido = registros[0].copy()

registro_invalido.pop("lag_7")

response = requests.post(
    f"{API_URL}/predict",
    json={
        "features": registro_invalido
    },
    timeout=TIMEOUT
)

assert response.status_code == 422

print("\nRECHAZO DE ENTRADA INVALIDA: PASS")

print("HTTP Status:", response.status_code)

print(response.json())


# Resultado general

print("\nTODAS LAS PRUEBAS HTTP: PASS")