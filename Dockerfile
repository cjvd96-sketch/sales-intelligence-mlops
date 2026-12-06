# Imagen base de Python
FROM python:3.11.18-slim

# Informacion de la imagen
LABEL description="Sales Intelligence MLOps API"
LABEL version="1.0.0"

# Configuracion del entorno
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MLFLOW_TRACKING_URI=http://host.docker.internal:5000 \
    MODEL_NAME=sales_forecast_model \
    MODEL_ALIAS=champion

# Directorio de trabajo
WORKDIR /app

# Instalacion de dependencias
COPY requirements-api.txt .

RUN python -m pip install --no-cache-dir \
    -r requirements-api.txt \
    && python -m pip check

# Copia del servicio de inferencia
COPY src/ ./src/

# Copia de configuraciones
COPY config.json .
COPY feature_schema.json .
COPY model_manifest.json .

# Usuario sin privilegios administrativos
RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app

USER appuser

# Puerto del servicio
EXPOSE 8000

# Verificacion automatica de disponibilidad
HEALTHCHECK --interval=30s --timeout=10s \
    --start-period=120s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=5)" || exit 1

# Inicio automatico del servicio
CMD ["python", "-m", "uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]