# Evidencia de inferencia Streamlit → Kubernetes

## Procedimiento y resultado

El 8 de diciembre de 2026, entre las 21:36:11 y las 21:36:16 (America/La_Paz, UTC−04), se abrió `http://127.0.0.1:8501` con Playwright y Chrome headless. En la vista «Predicción de ventas» se pulsó **Ejecutar predicción** usando los valores que mostraba la interfaz: conjunto Monitoreo, fecha histórica 15/08/2017, sucursal 3 y familia Bebidas. La interfaz devolvió venta predicha **7.258,11**, venta real histórica **6.915,00**, desviación **4,96 %** y latencia observada **781,8 ms**. Es una evaluación sobre un registro histórico, no una predicción comercial futura.

La captura `prediccion_trazabilidad.png` muestra simultáneamente los valores, la salida de inferencia, la versión 2 y el pod `sales-intelligence-api-8fb77b844-rr824`. La vista obtiene ese identificador del campo `pod_name` de la respuesta de `/predict`, según `frontend/views/forecast.py` y `src/api.py`. El archivo `captura.json` conserva marcas temporales UTC del clic y del resultado.

El log del pod en `log_pod.txt` registra `POST /predict` con respuesta 200 a las **01:36:12,811 UTC**, dentro del intervalo de la interacción registrado por el navegador (01:36:11,854–01:36:16,414 UTC). El nombre del pod mostrado por la propia respuesta y la coincidencia temporal respaldan la atribución. El log no contiene ID de solicitud, cuerpo ni respuesta completos; no se ha inventado un identificador de correlación ni se ha capturado tráfico interno entre Streamlit y la API. La respuesta visible fue obtenida por el clic en la interfaz, no por una llamada de inferencia independiente.

## Servicio y configuración

En `estado_kubernetes.txt` el Deployment aparece 3/3 disponible y los tres pods Running. `endpoints.txt` relaciona el Service con tres IP de pods en el puerto 8000; el Service es NodePort `30080`. El proceso Streamlit activo identificado en `proceso_streamlit.json` era el PID 6120. La consulta al bloque de entorno del proceso `api_url_entorno.json` no encontró `API_URL`; el código de `frontend/components/api_client.py` utiliza entonces `http://127.0.0.1:30080`. Esta observación del entorno y la revisión de la inicialización del cliente respaldan la URL efectiva; no se inspeccionó la variable Python en memoria por separado.

La consulta independiente de solo lectura a `/model-info` se conserva en `model_info_nodeport.json`: `sales_forecast_model`, versión 2, alias `champion`, run de entrenamiento `00016d1f1da7435a89744852b998a031`. Esta consulta confirma identidad del servicio y no se presenta como la respuesta a la interacción de predicción. La interfaz valida que el run de la respuesta de predicción coincide con el de la información actual del modelo.

## Docker

El repositorio contiene `Dockerfile` propio y `requirements-api.txt` con dependencias directas fijadas, incluida `mlflow==3.5.1`. El Dockerfile instala esas dependencias y arranca Uvicorn mediante `CMD`. El Deployment observado utiliza la imagen `sales-intelligence-api:1.0.0`; el funcionamiento se demuestra mediante los pods disponibles y la petición exitosa anterior. La evidencia histórica adicional está en `docs/evidencias/docker_container.txt` y `reports/metrics/34_pruebas_api_docker.xml`. Fijar el digest de la imagen base y bloquear dependencias transitivas son oportunidades para una reproducción más estricta, no requisitos expresos adicionales de la consigna.

No se modificaron componentes productivos, se iniciaron servicios, reentrenaron modelos ni realizaron cambios en MLflow, Kubernetes o Docker. La prueba de inferencia fue autorizada y genera la entrada de acceso normal en el log del pod.
