import os
import socket
import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request

from src.model_loader import cargar_modelo

from src.schemas import (
    PredictionRequest,
    BatchPredictionRequest
)

from src.predict import (
    predecir_individual,
    predecir_lote
)


# Configuracion de registros del servicio

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# Identificacion de la instancia

POD_NAME = os.getenv(
    "POD_NAME",
    socket.gethostname()
)


# Ciclo de vida de la aplicacion

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Iniciando servicio de inferencia.")

    modelo, metadata, schema = cargar_modelo()

    app.state.modelo = modelo
    app.state.metadata = metadata
    app.state.schema = schema
    app.state.ready = True

    logger.info(
        "Servicio disponible. Modelo: %s. Version: %s",
        metadata["model_name"],
        metadata["version"]
    )

    try:
        yield

    finally:

        app.state.ready = False

        logger.info("Servicio de inferencia detenido.")


# Inicializacion de FastAPI

app = FastAPI(
    title="Sales Intelligence MLOps API",
    description=(
        "Servicio de inferencia para la prediccion "
        "diaria de ventas por sucursal y familia."
    ),
    version="1.0.0",
    lifespan=lifespan
)


# Informacion general

@app.get("/")
def inicio():

    return {
        "service": "Sales Intelligence MLOps API",
        "version": "1.0.0",
        "status": "online",
        "pod_name": POD_NAME,
        "documentation": "/docs"
    }


# Estado de disponibilidad

@app.get("/health")
def health(request: Request):

    disponible = getattr(
        request.app.state,
        "ready",
        False
    )

    if not disponible:

        raise HTTPException(
            status_code=503,
            detail="Modelo no disponible."
        )

    return {
        "status": "healthy",
        "model_loaded": True,
        "model_version": (
            request.app.state.metadata["version"]
        ),
        "pod_name": POD_NAME
    }


# Informacion y trazabilidad del modelo

@app.get("/model-info")
def model_info(request: Request):

    return {
        **request.app.state.metadata,
        "pod_name": POD_NAME
    }


# Esquema de caracteristicas

@app.get("/schema")
def feature_schema(request: Request):

    return request.app.state.schema


# Prediccion individual

@app.post("/predict")
def predict(
    payload: PredictionRequest,
    request: Request
):

    try:

        resultado = predecir_individual(
            modelo=request.app.state.modelo,
            registro=payload.features,
            schema=request.app.state.schema,
            metadata=request.app.state.metadata
        )

        resultado["pod_name"] = POD_NAME

        return resultado

    except (ValueError, TypeError, OverflowError) as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except Exception:

        logger.exception("Error durante la inferencia.")

        raise HTTPException(
            status_code=500,
            detail="Error interno de inferencia."
        )


# Prediccion por lotes

@app.post("/predict/batch")
def predict_batch(
    payload: BatchPredictionRequest,
    request: Request
):

    try:

        resultado = predecir_lote(
            modelo=request.app.state.modelo,
            registros=payload.records,
            schema=request.app.state.schema,
            metadata=request.app.state.metadata
        )

        resultado["pod_name"] = POD_NAME

        return resultado

    except (ValueError, TypeError, OverflowError) as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except Exception:

        logger.exception("Error durante la inferencia.")

        raise HTTPException(
            status_code=500,
            detail="Error interno de inferencia."
        )