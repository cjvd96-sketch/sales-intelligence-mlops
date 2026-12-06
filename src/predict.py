import time

import numpy as np

from src.schemas import preparar_dataframe


def predecir_lote(
    modelo,
    registros,
    schema,
    metadata
):

    inicio = time.perf_counter()

    # Validacion y preparacion de datos

    dataframe = preparar_dataframe(
        registros,
        schema
    )

    # Ejecucion del pipeline predictivo

    predicciones = modelo.predict(dataframe)

    predicciones = np.asarray(
        predicciones,
        dtype=float
    )

    # Validaciones de salida

    if len(predicciones) != len(registros):

        raise RuntimeError(
            "La cantidad de predicciones no coincide "
            "con la cantidad de registros recibidos."
        )

    if not np.isfinite(predicciones).all():

        raise RuntimeError(
            "El modelo genero predicciones no finitas."
        )

    # Restriccion comercial

    predicciones = np.maximum(
        predicciones,
        0
    )

    # Tiempo de procesamiento

    tiempo_ms = (
        time.perf_counter() - inicio
    ) * 1000

    # Respuesta del servicio

    resultados = []

    for registro, prediccion in zip(
        registros,
        predicciones
    ):

        resultados.append({
            "store_nbr": int(
                registro["store_nbr"]
            ),
            "family": registro["family"],
            "predicted_sales": float(prediccion)
        })

    return {
        "status": "success",
        "model_name": metadata["model_name"],
        "model_version": metadata["version"],
        "model_alias": metadata["alias"],
        "run_id": metadata["run_id"],
        "forecast_horizon_days": (
            metadata["forecast_horizon_days"]
        ),
        "total_predictions": len(resultados),
        "inference_time_ms": round(tiempo_ms, 4),
        "predictions": resultados
    }


def predecir_individual(
    modelo,
    registro,
    schema,
    metadata
):

    resultado = predecir_lote(
        modelo=modelo,
        registros=[registro],
        schema=schema,
        metadata=metadata
    )

    prediccion = resultado.pop("predictions")[0]

    resultado["prediction"] = prediccion

    return resultado