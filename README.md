# Sales Intelligence MLOps

## Predicción de ventas y monitoreo inteligente de desviaciones comerciales

Proyecto académico de Machine Learning Operations (MLOps), orientado a la implementación de una arquitectura integral para la predicción de ventas, el despliegue reproducible de modelos y la detección temprana de cambios en el comportamiento comercial.

La solución integra Machine Learning, Business Intelligence, monitoreo predictivo, servicios REST, contenerización y orquestación de contenedores.

## 1. Objetivo general

Desarrollar una solución predictiva de ventas que permita anticipar desviaciones comerciales, garantizar la trazabilidad de los modelos, monitorear su desempeño y detectar cambios en las distribuciones de datos.

## 2. Objetivos específicos

- Implementar un pipeline reproducible de preparación de datos.
- Comparar modelos de Machine Learning mediante métricas predictivas.
- Gestionar experimentos y versiones de modelos mediante MLflow.
- Desplegar un servicio de inferencia mediante FastAPI y Docker.
- Implementar balanceo de carga, autorrecuperación y escalamiento mediante Kubernetes.
- Detectar Data Drift y posibles señales de Concept Drift.
- Implementar un motor integrado de alertas comerciales.
- Establecer una política controlada de evaluación de reentrenamiento.
- Desarrollar una plataforma interactiva de inteligencia comercial.

## 3. Dataset

Fuente: Corporación Favorita - Store Sales Time Series Forecasting.

https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data

Características del dataset original:

| Indicador | Valor |
|---|---:|
| Registros | 3.000.888 |
| Sucursales | 54 |
| Familias de productos | 33 |
| Series comerciales | 1.782 |
| Fecha inicial | 2013-01-01 |
| Fecha final | 2017-08-15 |

Alcance seleccionado para el modelado:

| Indicador | Valor |
|---|---:|
| Sucursales | 10 |
| Familias de productos | 6 |
| Series comerciales | 60 |
| Predictores | 42 |
| Registros procesados | 99.360 |

La selección de sucursales y familias se realizó utilizando exclusivamente información del periodo de entrenamiento.

## 4. Partición temporal de datos

| Conjunto | Registros | Periodo |
|---|---:|---|
| Entrenamiento | 85.740 | Enero 2013 - Diciembre 2016 |
| Validación | 7.200 | Enero - Abril 2017 |
| Test | 3.660 | Mayo - Junio 2017 |
| Monitoreo | 2.760 | Julio - Agosto 2017 |

Se utilizaron particiones cronológicas y variables históricas para reducir el riesgo de Data Leakage.

## 5. Modelos evaluados

- Baseline de ventas históricas.
- Random Forest.
- XGBoost.
- LightGBM.

La selección del modelo Champion consideró el desempeño predictivo, el tiempo de entrenamiento y la eficiencia del artefacto generado.

### Modelo seleccionado

- Algoritmo: Random Forest.
- Modelo registrado: sales_forecast_model.
- Versión: 2.
- Alias: champion.
- Predictores: 42.
- Training Run ID: 00016d1f1da7435a89744852b998a031.

## 6. Resultados predictivos

### Evaluación independiente sobre Test

| Métrica | Resultado |
|---|---:|
| WAPE | 10,4767% |
| MAE | 482,3081 |
| RMSE | 923,4379 |
| R² | 0,9412 |
| Bias | -0,4312% |

### Evaluación sobre el periodo de monitoreo

| Métrica | Resultado |
|---|---:|
| WAPE | 8,0215% |
| MAE | 356,8853 |
| RMSE | 580,7128 |
| R² | 0,9741 |
| Bias | 2,4203% |

El desempeño corresponde a evaluaciones retrospectivas sobre los periodos históricos seleccionados.

## 7. Arquitectura MLOps

```mermaid
flowchart TD
    A[Dataset histórico] --> B[Preparación y Feature Engineering]
    B --> C[Entrenamiento y evaluación]
    C --> D[MLflow Tracking]
    D --> E[MLflow Model Registry]
    E --> F[FastAPI]
    F --> G[Docker]
    G --> H[Kubernetes Deployment]
    I[Streamlit] --> J[Kubernetes Service]
    J --> H
    K[Datos de monitoreo] --> L[Motor de monitoreo]
    E --> L
    L --> M[Data Drift y Concept Drift]
    M --> N[Motor de alertas]
    N --> O[Política de reentrenamiento]
    N --> I
    L --> D
```

## 8. Tecnologías implementadas

- Python 3.11.
- Pandas.
- NumPy.
- Scikit-learn.
- XGBoost.
- LightGBM.
- SciPy.
- MLflow.
- FastAPI.
- Docker.
- Kubernetes.
- Streamlit.
- Plotly.
- Pytest.
- Git.

## 9. API de inferencia

| Método | Endpoint | Funcionalidad |
|---|---|---|
| GET | / | Información del servicio |
| GET | /health | Estado de salud |
| GET | /model-info | Trazabilidad del modelo |
| GET | /schema | Esquema de predictores |
| POST | /predict | Predicción individual |
| POST | /predict/batch | Predicción múltiple |

Documentación Swagger:

http://127.0.0.1:30080/docs

## 10. Despliegue en Kubernetes

Configuración del entorno local:

- Contexto: docker-desktop.
- Namespace: sales-intelligence.
- Deployment: sales-intelligence-api.
- Service: sales-intelligence-service.
- Tipo de Service: NodePort.
- Puerto externo: 30080.
- Puerto interno: 8000.
- Réplicas configuradas: 3.
- Imagen Docker: sales-intelligence-api:1.0.0.

### Pruebas históricas de infraestructura

| Indicador | Resultado |
|---|---:|
| Solicitudes de balanceo | 100 |
| Solicitudes exitosas | 100 |
| Latencia promedio | 152,62 ms |
| Latencia mediana | 90,36 ms |
| Latencia P95 | 450,93 ms |
| Solicitudes por segundo | 6,52 |
| Tiempo de autorrecuperación | 41,55 s |
| Solicitudes exitosas durante recuperación | 32/32 |
| Escalamiento ascendente | 3 a 5 réplicas |
| Tiempo de Scale Up | 41,63 s |
| Escalamiento descendente | 5 a 3 réplicas |
| Tiempo de Scale Down | 4,76 s |
| Solicitudes exitosas durante escalamiento | 28/28 |

Los resultados corresponden a pruebas controladas en un entorno local.

## 11. Monitoreo del modelo

El sistema incorpora:

- Population Stability Index (PSI).
- Análisis de drift general y estacional.
- Evaluación del desempeño predictivo.
- Seguimiento mediante ventanas móviles.
- Detección de desviaciones por sucursal.
- Detección de desviaciones por familia.
- Detección de desviaciones por serie comercial.
- Persistencia temporal de alertas.
- Clasificación de variables según su naturaleza comercial.
- Simulación de escenarios de degradación.
- Registro de experimentos de monitoreo en MLflow.

### Política de reentrenamiento

El sistema no ejecuta reentrenamientos automáticos.

Las decisiones operativas contemplan:

- Mantener modelo.
- Intensificar monitoreo.
- Evaluar reentrenamiento.
- Validar datos.

La evaluación de un nuevo modelo requiere validación independiente y aprobación antes de su promoción.

Las variables temporales, como year y time_index, se interpretan considerando los cambios esperados asociados al avance cronológico.

Los resultados actualizados del monitoreo se encuentran en:

docs/evidencias/automated_monitoring_latest.json

## 12. Plataforma Sales Intelligence MLOps

La aplicación Streamlit integra siete módulos:

1. Resumen ejecutivo.
2. Análisis de ventas.
3. Predicción de ventas.
4. Data Drift.
5. Concept Drift.
6. Alertas comerciales.
7. Infraestructura MLOps.

Funcionalidades principales:

- Indicadores ejecutivos.
- Filtros comerciales interactivos.
- Visualizaciones históricas.
- Predicciones mediante API REST.
- Simulación promocional.
- Análisis de sensibilidad.
- Importancia de predictores.
- Monitoreo predictivo.
- Alertas y recomendaciones operativas.
- Seguimiento de servicios y réplicas.
- Descarga de evidencias.

La simulación promocional representa sensibilidad predictiva del modelo y no una estimación causal del impacto de las promociones.

## 13. Estructura de componentes

```text
sales-intelligence-mlops/
├── data/
├── docs/
│   └── evidencias/
├── frontend/
│   ├── components/
│   ├── views/
│   ├── app.py
│   └── requirements.txt
├── monitoring/
│   ├── export_functions.py
│   ├── monitoring_functions.py
│   ├── monitoring_policy.json
│   └── run_monitoring.py
├── notebooks/
├── reports/
│   ├── figures/
│   ├── metrics/
│   └── monitoring/
├── src/
├── tests/
├── Dockerfile
├── feature_schema.json
├── model_manifest.json
├── requirements-api.txt
├── requirements.txt
└── README.md
```

## 14. Instalación y ejecución

### Requisitos

- Python 3.11.
- Docker Desktop.
- Kubernetes habilitado.
- kubectl.
- Datos y artefactos del modelo previamente generados.

### Instalar dependencias

```bash
pip install -r requirements.txt
pip install -r requirements-api.txt
pip install -r frontend/requirements.txt
```

### Iniciar MLflow

```bash
mlflow server --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlartifacts --host 0.0.0.0 --port 5000 --allowed-hosts "localhost:*,127.0.0.1:*,host.docker.internal:*"
```

Interfaz:

http://127.0.0.1:5000

### Construir imagen Docker

```bash
docker build -t sales-intelligence-api:1.0.0 .
```

La construcción requiere los artefactos y configuraciones del modelo correspondientes al proyecto.

### Verificar Kubernetes

```bash
kubectl --context docker-desktop get all -n sales-intelligence
```

### Ejecutar monitoreo

```bash
python -m monitoring.run_monitoring
```

### Ejecutar Streamlit

```bash
cd frontend
python -m streamlit run app.py
```

Interfaz:

http://localhost:8501

## 15. Pruebas automatizadas

```bash
python -m pytest tests/test_api.py tests/test_monitoring.py -v
```

Las pruebas comprenden:

- Disponibilidad de la API.
- Validación del esquema de entrada.
- Consistencia de predicciones.
- Manejo de errores.
- Cálculo de PSI.
- Evaluación de desempeño predictivo.
- Umbrales de alertas.
- Política de reentrenamiento.
- Equivalencia entre notebook y monitoreo automatizado.
- Validación de archivos generados.

Las evidencias de las pruebas integrales se encuentran en:

reports/metrics/75_pruebas_integrales.xml

## 16. Evidencias y reproducibilidad

El proyecto conserva evidencias mediante:

- Archivos CSV.
- Archivos JSON.
- Resultados XML de pruebas.
- Figuras estadísticas.
- Notebooks.
- Historial de experimentos MLflow.
- Identificadores de versiones del modelo.
- Historial de commits Git.

Los datasets originales, entornos virtuales, modelos binarios y almacenamiento local de MLflow están excluidos del repositorio mediante .gitignore.

Por tanto, una copia del repositorio requiere recuperar o regenerar los datos y artefactos correspondientes antes de ejecutar el sistema completo.

## 17. Limitaciones

- Se trabaja con un subconjunto de sucursales y familias.
- Los datos corresponden a un periodo histórico.
- Las evaluaciones no representan ventas futuras observadas en producción real.
- La infraestructura fue validada en un entorno local Docker Desktop.
- El escalamiento evaluado es manual y no corresponde a una implementación HPA.
- Las simulaciones promocionales no demuestran causalidad.
- El monitoreo requiere valores reales para evaluar el desempeño predictivo.
- El reentrenamiento requiere aprobación y evaluación independiente.

## 18. Estado del proyecto

Arquitectura MLOps implementada y en proceso de cierre técnico y documentación final.

## 19. Finalidad académica

Proyecto final de MLOps orientado a demostrar la integración del ciclo de vida de Machine Learning con procesos de inteligencia comercial, observabilidad, reproducibilidad y gobierno de modelos.

## Inicio y detención automatizados en Windows

Con Docker Desktop, Kubernetes, Conda y los artefactos locales del proyecto preparados, ejecute `INICIAR_PROYECTO.bat` con doble clic. La automatización comprueba los servicios, espera las tres réplicas y abre Streamlit; cuando crea un túnel administrado, comprueba su enlace temporal y trata de copiarlo al portapapeles. El túnel rápido no tiene autenticación por defecto.

Ejecute `DETENER_PROYECTO.bat` para detener selectivamente Cloudflare, Streamlit y MLflow iniciados por la automatización y cuya identidad pueda comprobarse. Docker Desktop y Kubernetes permanecen activos. Los registros y enlaces temporales están en `runtime/`, excluido de Git. Consulte [la guía de automatización](scripts/README_automatizacion.md) para requisitos, diagnóstico y limitaciones.