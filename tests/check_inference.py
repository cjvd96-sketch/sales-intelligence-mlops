import json

import pandas as pd
import numpy as np

from pathlib import Path

from src.model_loader import cargar_modelo
from src.predict import (
    predecir_individual,
    predecir_lote
)


ROOT = Path(__file__).resolve().parents[1]


# Recuperacion del modelo

modelo, metadata, schema = cargar_modelo()


# Carga de datos de prueba

test_df = pd.read_parquet(
    ROOT / "data" / "processed" / "test.parquet"
)

muestra = test_df.head(5)


# Conversion de registros a formato JSON

registros = json.loads(
    muestra[schema["features"]].to_json(
        orient="records",
        double_precision=15
    )
)


# Prueba de prediccion individual

resultado_individual = predecir_individual(
    modelo,
    registros[0],
    schema,
    metadata
)

print("\nPREDICCION INDIVIDUAL")

print(
    json.dumps(
        resultado_individual,
        indent=4,
        ensure_ascii=False
    )
)


# Prueba de prediccion por lotes

resultado_lote = predecir_lote(
    modelo,
    registros,
    schema,
    metadata
)

print("\nPREDICCION POR LOTES")

print(
    json.dumps(
        resultado_lote,
        indent=4,
        ensure_ascii=False
    )
)


# Comparacion con el modelo original

predicciones_directas = modelo.predict(
    muestra[schema["features"]]
)

predicciones_servicio = [
    registro["predicted_sales"]
    for registro in resultado_lote["predictions"]
]

np.testing.assert_allclose(
    predicciones_directas,
    predicciones_servicio,
    rtol=1e-6,
    atol=1e-6
)

assert resultado_lote["total_predictions"] == 5

assert resultado_individual["model_version"] == metadata["version"]

assert np.isclose(
    resultado_individual["prediction"]["predicted_sales"],
    predicciones_servicio[0]
)

print("\nCONSISTENCIA PREDICTIVA: PASS")


# Prueba de rechazo de variables faltantes

registro_invalido = registros[0].copy()

registro_invalido.pop("lag_7")

try:

    predecir_individual(
        modelo,
        registro_invalido,
        schema,
        metadata
    )

except ValueError as error:

    print("\nValidacion de entrada:", error)
    print("RECHAZO DE ENTRADA INVALIDA: PASS")

else:

    raise AssertionError(
        "El servicio acepto un registro incompleto."
    )

print("\nTODAS LAS PRUEBAS DE INFERENCIA: PASS")