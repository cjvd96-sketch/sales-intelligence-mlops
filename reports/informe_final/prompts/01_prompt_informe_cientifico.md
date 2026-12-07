# GENERACIÓN DEL INFORME CIENTÍFICO FINAL
# SALES INTELLIGENCE MLOPS — V1.0.0

## 1. Rol y objetivo

Actúa como un especialista senior en Machine Learning, MLOps, Business Intelligence, ingeniería de datos, arquitectura de software, estadística aplicada y redacción científica de nivel posgrado.

Tu objetivo es generar un informe científico final en formato Word que documente integralmente el proyecto Sales Intelligence MLOps, utilizando los archivos, resultados, experimentos, evidencias y componentes reales disponibles en el repositorio abierto en Visual Studio Code.

El documento debe demostrar dominio técnico, rigor metodológico, capacidad de interpretación estadística y aplicabilidad empresarial.

No debes limitarte a redactar un esquema o una propuesta. Debes ejecutar efectivamente la generación del documento Word y validar el resultado.

## 2. Restricciones obligatorias

- No modificar el código fuente existente.
- No modificar los notebooks existentes.
- No reentrenar ningún modelo.
- No modificar el modelo Champion registrado en MLflow.
- No modificar la política de monitoreo.
- No reiniciar los servicios.
- No modificar Kubernetes ni Docker.
- No ejecutar pruebas destructivas.
- No eliminar evidencias históricas.
- No realizar commits ni push.
- No modificar la etiqueta v1.0.0.
- No inventar resultados, métricas, referencias bibliográficas ni evidencias.
- No alterar los archivos originales del proyecto.
- No exponer credenciales, tokens ni información privada.
- No sobrescribir informes anteriores.
- Crear los nuevos archivos exclusivamente dentro de reports/informe_final/.
- Conservar intacto el presente archivo de instrucciones.

## 3. Inspección integral del proyecto

Antes de redactar el informe, analiza los siguientes archivos y carpetas:

- README.md.
- config.json.
- feature_schema.json.
- model_manifest.json.
- requirements.txt.
- requirements-api.txt.
- Dockerfile.
- .dockerignore.
- Todos los notebooks del proyecto.
- src/.
- monitoring/.
- frontend/.
- k8s/.
- tests/.
- docs/evidencias/.
- reports/metrics/.
- reports/figures/.
- reports/monitoring/.
- Historial de commits Git.
- Registro de experimentos MLflow.
- Versiones del modelo registrado.
- Configuraciones de Streamlit.
- Política de monitoreo y reentrenamiento.

Identifica las fuentes originales de cada resultado.

Si existe una skill local especializada en generación de informes científicos en Word, inspecciónala y utilízala cuando corresponda.

Si alguna fuente no está disponible, documentar expresamente dicha limitación.

## 4. Identificación de la versión definitiva

Contrastar los siguientes datos con los archivos originales:

- Proyecto: Sales Intelligence MLOps.
- Versión del software: v1.0.0.
- Commit final: 40cf74e.
- Rama: main.
- Número de commits hasta la versión definitiva: 11.
- Modelo seleccionado: Random Forest.
- Modelo registrado: sales_forecast_model.
- Versión del modelo: 2.
- Alias: champion.
- Training Run ID: 00016d1f1da7435a89744852b998a031.
- Ejecución final de monitoreo: 20261207T003010360971Z.
- Monitoring Run ID: a2506930ad9643c49007c9998596c3ad.

Diferenciar claramente el versionamiento del software, el versionamiento del modelo predictivo y el versionamiento del informe científico.

## 5. Resultados técnicos que deben verificarse

### 5.1. Dataset original

- Fuente: Corporación Favorita — Store Sales Time Series Forecasting.
- Plataforma: Kaggle.
- Registros originales: 3.000.888.
- Sucursales originales: 54.
- Familias de productos: 33.
- Series comerciales originales: 1.782.
- Fecha inicial: 1 de enero de 2013.
- Fecha final: 15 de agosto de 2017.
- Registros con ventas iguales a cero: 939.130.
- Participación de registros con ventas iguales a cero: aproximadamente 31,30%.

Verificar la calidad de datos, duplicados, valores negativos, continuidad temporal y tratamiento de registros.

### 5.2. Alcance del modelo

- Sucursales seleccionadas: 10.
- Familias seleccionadas: 6.
- Series comerciales: 60.
- Predictores: 42.
- Registros procesados: 99.360.
- Entrenamiento: 85.740 registros.
- Validación: 7.200 registros.
- Test: 3.660 registros.
- Monitoreo: 2.760 registros.

Explicar por qué la selección comercial se realizó utilizando exclusivamente información del periodo de entrenamiento.

### 5.3. Experimentación

Analizar los modelos evaluados:

- Baseline de ventas históricas.
- Random Forest.
- XGBoost.
- LightGBM.

Recuperar los resultados originales de cada experimento y construir tablas comparativas.

Justificar la selección del Champion considerando:

- WAPE.
- MAE.
- RMSE.
- R².
- Bias.
- Tiempo de entrenamiento.
- Tamaño del artefacto.
- Eficiencia técnica.
- Viabilidad de despliegue.

Explicar por qué el modelo seleccionado no necesariamente corresponde al de menor error absoluto en validación, sino al mejor equilibrio entre desempeño y eficiencia técnica.

### 5.4. Evaluación independiente del Champion

Verificar los siguientes resultados:

- WAPE: 10,4767%.
- MAE: 482,3081.
- RMSE: 923,4379.
- R²: 0,9412.
- Bias: -0,4312%.

Interpretar los resultados globales y por familia de productos.

### 5.5. Monitoreo predictivo

Verificar:

- Periodo: 1 de julio al 15 de agosto de 2017.
- WAPE: 8,0215%.
- MAE: 356,8853.
- RMSE: 580,7128.
- R²: 0,9741.
- Bias: 2,4203%.
- Variación relativa del WAPE: -23,4345%.
- Estado predictivo: NORMAL.

Diferenciar la reducción observada del error entre periodos históricos de una mejora causal atribuible al sistema.

### 5.6. Motor integrado de alertas

Utilizar exclusivamente los resultados definitivos del monitoreo corregido:

- Alertas integradas: 19.
- Alertas críticas: 11.
- Advertencias: 8.
- Variables con drift comercial crítico: 8.
- Problemas de calidad: 0.
- Máximo de días críticos consecutivos: 2.
- Decisión: INTENSIFICAR MONITOREO.
- Reentrenamiento automático: No.

Explicar la corrección metodológica de time_index.

Inicialmente esta variable estaba clasificada como Otros, generando una alerta comercial crítica. Posteriormente fue clasificada como Temporal, debido a que su distribución cambia naturalmente con el avance cronológico.

Documentar la comparación anterior y posterior:

- Alertas integradas: 20 a 19.
- Alertas críticas: 12 a 11.
- Drift comercial crítico: 9 a 8.
- Advertencias: se mantienen en 8.

Aclarar que no se modificó el modelo predictivo ni el PSI calculado y que las variables temporales deben continuar siendo objeto de seguimiento.

### 5.7. Infraestructura MLOps

Verificar las evidencias originales de Docker y Kubernetes.

Resultados esperados:

- Tres réplicas FastAPI disponibles.
- Solicitudes de balanceo: 100.
- Solicitudes exitosas: 100.
- Solicitudes fallidas: 0.
- Distribución entre pods: 29, 40 y 31.
- Latencia promedio: 152,62 ms.
- Latencia mediana: 90,36 ms.
- Latencia P95: 450,93 ms.
- Latencia máxima: 1.583,09 ms.
- Solicitudes por segundo: 6,52.
- Tiempo de autorrecuperación: 41,55 segundos.
- Solicitudes exitosas durante autorrecuperación: 32/32.
- Escalamiento ascendente: 3 a 5 réplicas.
- Tiempo de Scale Up: 41,63 segundos.
- Escalamiento descendente: 5 a 3 réplicas.
- Tiempo de Scale Down: 4,76 segundos.
- Solicitudes exitosas durante escalamiento: 28/28.

Aclarar que corresponden a pruebas controladas en un entorno local Docker Desktop y que el escalamiento es manual, no HPA.

### 5.8. Pruebas automatizadas

Consultar reports/metrics/75_pruebas_integrales.xml.

Resultados definitivos:

- Pruebas ejecutadas: 54.
- Pruebas exitosas: 54.
- Pruebas fallidas: 0.
- Pruebas de FastAPI: 15.
- Pruebas de monitoreo: 39.
- Tiempo de ejecución registrado: 6,07 segundos.

Explicar los escenarios evaluados y la relevancia de cada grupo de pruebas.

No presentar estas pruebas como una suite automatizada independiente de Streamlit.

Documentar que la interfaz Streamlit fue sometida a validaciones visuales y funcionales durante su desarrollo.

## 6. Estructura académica del informe

Desarrollar los siguientes contenidos, agrupándolos en capítulos coherentes y evitando redundancias.

### Sección preliminar

- Portada académica.
- Índice general.
- Índice de figuras.
- Índice de tablas.
- Resumen ejecutivo.
- Abstract en inglés.
- Palabras clave en español e inglés.

### Capítulo 1. Introducción y planteamiento del problema

- Contextualización empresarial.
- Problemática.
- Justificación técnica.
- Justificación comercial.
- Objetivo general.
- Objetivos específicos.
- Alcance del proyecto.
- Limitaciones iniciales.

### Capítulo 2. Marco teórico

- Machine Learning aplicado a ventas.
- Predicción de series temporales.
- Business Intelligence.
- MLOps.
- Random Forest.
- XGBoost.
- LightGBM.
- Experimentación y versionamiento.
- Data Leakage.
- Data Drift.
- Concept Drift.
- Population Stability Index.
- Observabilidad.
- Contenerización.
- Orquestación.
- Resiliencia.
- Gobierno de modelos.

### Capítulo 3. Metodología y arquitectura

- Metodología efectivamente aplicada.
- Ciclo de vida del proyecto.
- Arquitectura integral.
- Flujo de datos.
- Pipeline de entrenamiento.
- Pipeline de inferencia.
- Pipeline de monitoreo.
- Componentes tecnológicos.
- Trazabilidad y reproducibilidad.

### Capítulo 4. Análisis exploratorio de datos

- Descripción del dataset.
- Calidad de datos.
- Análisis de valores nulos.
- Duplicados y registros atípicos.
- Evolución histórica de ventas.
- Estacionalidad mensual.
- Patrones semanales.
- Ranking de sucursales.
- Ranking de familias.
- Análisis Pareto.
- Comportamiento promocional.
- Distribución de ventas.
- Selección del alcance comercial.

### Capítulo 5. Ingeniería de características

- Preparación y transformación de datos.
- Integración de información complementaria.
- Variables temporales.
- Variables categóricas.
- Variables promocionales.
- Feriados.
- Variables lag.
- Ventanas móviles.
- Tratamiento de registros sin historia.
- Continuidad de series.
- Prevención de Data Leakage.
- Validaciones temporales.
- Particiones de entrenamiento, validación, test y monitoreo.

### Capítulo 6. Entrenamiento y experimentación

- Baseline.
- Modelos evaluados.
- Hiperparámetros.
- Métricas de evaluación.
- Comparación de experimentos.
- Evaluación técnica de finalistas.
- Selección del Champion.
- Evaluación independiente.
- Resultados por familia.
- Ventas reales frente a predicciones.
- Interpretación comercial.

### Capítulo 7. MLflow y gobierno de modelos

- Experiment Tracking.
- Parámetros.
- Métricas.
- Artefactos.
- Model Registry.
- Versionamiento.
- Alias Champion y Challenger.
- Identificadores de entrenamiento.
- Trazabilidad.
- Registro de ejecuciones de monitoreo.

### Capítulo 8. Desarrollo del servicio de inferencia

- Arquitectura FastAPI.
- Esquema de entrada.
- Validación de datos.
- Endpoints.
- Predicción individual.
- Predicción batch.
- Manejo de errores.
- Identificación de instancia.
- Swagger.
- Carga y versionamiento del modelo.

### Capítulo 9. Docker y Kubernetes

- Dockerfile.
- Construcción de imágenes.
- Dependencias.
- Contenedores.
- Deployment.
- Namespace.
- Service.
- NodePort.
- Pods.
- Réplicas.
- Arquitectura de inferencia.
- Configuración del entorno local.

### Capítulo 10. Rendimiento y resiliencia

- Balanceo de carga.
- Distribución de solicitudes.
- Latencia promedio.
- Mediana.
- Percentil 95.
- Latencia máxima.
- Throughput.
- Autorrecuperación.
- Escalamiento ascendente.
- Escalamiento descendente.
- Interpretación de los resultados.
- Limitaciones de las pruebas.

### Capítulo 11. Monitoreo inteligente

- Perfil de referencia.
- Calidad de datos.
- Cálculo de PSI.
- Data Drift general.
- Data Drift estacional.
- Clasificación comercial de variables.
- Simulación de cambios promocionales.
- Evaluación de desempeño predictivo.
- Concept Drift.
- Ventanas móviles.
- Persistencia temporal.
- Simulaciones de degradación.
- Comparación entre escenarios reales y simulados.

### Capítulo 12. Motor de alertas y reentrenamiento

- Alertas por sucursal.
- Alertas por familia.
- Alertas por serie comercial.
- Alertas temporales.
- Clasificación de severidad.
- Motor integrado.
- Priorización comercial.
- Política de reentrenamiento.
- Decisiones operativas.
- Corrección metodológica de time_index.
- Automatización del monitoreo.
- Evidencias y trazabilidad MLflow.

### Capítulo 13. Plataforma de inteligencia comercial

Documentar las siete páginas de Streamlit:

1. Resumen ejecutivo.
2. Análisis de ventas.
3. Predicción de ventas.
4. Data Drift.
5. Concept Drift.
6. Alertas comerciales.
7. Infraestructura MLOps.

Para cada módulo explicar:

- Objetivo.
- Fuente de información.
- Indicadores.
- Visualizaciones.
- Interactividad.
- Interpretación técnica.
- Interpretación comercial.
- Decisiones que permite apoyar.

Incluir también:

- Diseño Executive Blue Premium.
- Explicabilidad del modelo.
- Importancia de predictores.
- Simulación promocional.
- Curva de sensibilidad.
- Descarga de evidencias.
- Consultas dinámicas de infraestructura.
- Diferenciación entre estado actual y resultados históricos.

### Capítulo 14. Pruebas y validación

- Estrategia de pruebas.
- Pruebas unitarias.
- Pruebas de integración.
- Validación de FastAPI.
- Validación de monitoreo.
- Equivalencia entre notebook y script automatizado.
- Validación visual y funcional de Streamlit.
- Resultados de las 54 pruebas.
- Compatibilidad de dependencias.
- Validación de sintaxis.

### Capítulo 15. Reproducibilidad y versionamiento

- Estructura del repositorio.
- Versiones tecnológicas.
- Gestión de dependencias.
- Historial de commits.
- Etiqueta v1.0.0.
- Evidencias generadas.
- Identificadores MLflow.
- Instrucciones de ejecución.
- Limitaciones de reproducibilidad.
- Uso de inteligencia artificial generativa para documentación.

### Capítulo 16. Discusión de resultados

- Desempeño predictivo.
- Comparación de modelos.
- Eficiencia técnica.
- Interpretación de las desviaciones.
- Relevancia comercial de las alertas.
- Beneficios potenciales para inteligencia comercial.
- Fortalezas de la arquitectura.
- Limitaciones del sistema.
- Aplicabilidad empresarial.
- Riesgos y oportunidades de mejora.

### Capítulo 17. Conclusiones y recomendaciones

- Conclusiones por objetivo específico.
- Conclusión general.
- Recomendaciones técnicas.
- Recomendaciones comerciales.
- Recomendaciones metodológicas.
- Trabajos futuros.

### Sección final

- Referencias bibliográficas.
- Glosario técnico.
- Anexos.
- Inventario de evidencias.
- Matriz de trazabilidad.
- Declaración del uso de inteligencia artificial generativa.

## 7. Rigor científico y metodológico

El informe debe:

- Explicar las fórmulas matemáticas de WAPE, MAE, RMSE, R², Bias y PSI.
- Explicar el significado estadístico y comercial de cada indicador.
- Utilizar las fórmulas efectivamente implementadas en el código.
- Justificar la selección del Champion considerando desempeño y eficiencia.
- Explicar las particiones cronológicas.
- Analizar los mecanismos de prevención de Data Leakage.
- Diferenciar Data Drift de Concept Drift.
- Aclarar que la degradación predictiva no demuestra por sí sola un cambio en la relación condicional entre predictores y variable objetivo.
- Diferenciar criticidad estadística y relevancia comercial.
- Diferenciar observaciones históricas, simulaciones y propuestas futuras.
- Aclarar que las simulaciones promocionales no demuestran causalidad.
- No inventar ahorros económicos, ROI ni beneficios comerciales materializados.
- No presentar la infraestructura local como producción empresarial real.
- No presentar las pruebas realizadas como garantías de disponibilidad futura.
- No presentar el escalamiento manual como autoescalamiento HPA.
- No afirmar que el proyecto posee reentrenamiento automático.
- Identificar las limitaciones de generalización.
- Explicar el carácter retrospectivo de los datos evaluados.
- Documentar las decisiones metodológicas relevantes.
- Evitar afirmaciones sin respaldo empírico.

Incorporar citas y referencias bibliográficas reales, verificables y pertinentes en formato APA 7.

Priorizar artículos científicos, documentación oficial y fuentes académicas.

No inventar autores, títulos, DOI, años ni enlaces.

## 8. Figuras, tablas y diagramas

Inspeccionar las 29 figuras originales ubicadas en reports/figures/.

Inspeccionar los 75 archivos numerados de métricas y pruebas ubicados en reports/metrics/.

Seleccionar las evidencias pertinentes y distribuirlas en sus capítulos correspondientes.

Cada figura y tabla debe incluir:

- Numeración correlativa.
- Título descriptivo.
- Fuente original.
- Unidades de medida cuando corresponda.
- Interpretación técnica.
- Interpretación comercial cuando corresponda.

Generar diagramas originales de alta calidad para:

- Arquitectura integral MLOps.
- Ciclo de vida del modelo.
- Pipeline de entrenamiento.
- Flujo de inferencia.
- Arquitectura Kubernetes.
- Flujo de monitoreo.
- Motor integrado de alertas.
- Política de reentrenamiento.
- Arquitectura de Streamlit.

Los diagramas conceptuales deben identificarse como tales y no presentarse como evidencias empíricas.

No insertar figuras repetidas ni gráficas innecesarias.

## 9. Capturas reales de Streamlit

Si los servicios se encuentran activos, utilizar las herramientas disponibles de automatización de navegador para obtener capturas reales de las siete páginas de Streamlit.

URL esperada:

http://localhost:8501

También podrán consultarse, cuando estén disponibles:

- MLflow: http://127.0.0.1:5000
- Swagger: http://127.0.0.1:30080/docs

La obtención de capturas debe realizarse sin alterar el código fuente ni reiniciar los servicios.

No modificar configuraciones del despliegue.

Priorizar capturas con resolución adecuada, títulos completos y visualizaciones legibles.

No incluir información sensible.

Guardar todas las capturas generadas dentro de reports/informe_final/capturas/.

Si no es posible obtener capturas reales automáticamente, documentar dicha limitación y utilizar las evidencias disponibles.

No fabricar capturas de pantalla.

## 10. Diseño profesional del documento Word

Aplicar un estilo científico y académico inspirado en el diseño Executive Blue Premium de la plataforma.

Características:

- Formato A4.
- Márgenes académicos uniformes.
- Portada profesional.
- Azul marino y azul corporativo.
- Fondo blanco.
- Tipografía académica legible.
- Jerarquía consistente de títulos.
- Encabezados y pies de página.
- Numeración de páginas.
- Índice actualizable.
- Tablas profesionales.
- Figuras de alta resolución.
- Espaciado uniforme.
- Saltos de página apropiados.
- Referencias bibliográficas APA 7.
- Redacción formal.
- Sin emojis.
- Sin páginas vacías innecesarias.
- Sin tablas fuera de márgenes.
- Sin figuras cortadas.

La extensión debe responder a la profundidad del proyecto, aproximadamente entre 40 y 60 páginas si el contenido lo justifica.

No agregar contenido repetitivo para alcanzar una extensión arbitraria.

Si los datos institucionales no están disponibles, dejar campos editables para:

- Universidad.
- Programa académico.
- Asignatura.
- Docente.
- Estudiante.
- Fecha de presentación.

No inventar estos datos.

## 11. Estructura de archivos y trazabilidad

Utilizar exclusivamente la estructura existente:

reports/informe_final/

### Carpeta prompts/

Conservar intacto:

- 01_prompt_informe_cientifico.md

Esta carpeta permitirá documentar futuras instrucciones de revisión.

### Carpeta documentos/

Generar:

- Informe_Cientifico_Final_v1.0.0.docx

No sobrescribir informes anteriores.

### Carpeta scripts/

Generar:

- generar_informe_final.py

El script debe permitir reproducir el documento utilizando las fuentes originales.

Si se necesitan dependencias adicionales para la generación, documentarlas en un archivo de requisitos separado dentro de esta misma carpeta. No modificar los requisitos originales del proyecto.

### Carpeta resultados/

Generar:

- 01_resultado_generacion.md
- fuentes_informe.json
- validacion_informe.json

El archivo 01_resultado_generacion.md debe contener:

- Fecha y hora de generación.
- Prompt utilizado.
- Herramientas utilizadas.
- Fuentes consultadas.
- Decisiones adoptadas.
- Metodología de generación.
- Resultados obtenidos.
- Archivos generados.
- Validaciones realizadas.
- Problemas encontrados.
- Limitaciones.
- Estado final de la generación.

El archivo fuentes_informe.json debe identificar las fuentes de información utilizadas en cada capítulo, tabla, figura y resultado relevante.

El archivo validacion_informe.json debe registrar las comprobaciones realizadas y sus resultados, distinguiendo verificaciones exitosas, pendientes y no aplicables.

### Carpeta capturas/

Almacenar las capturas reales obtenidas automáticamente.

Si no se obtienen capturas, documentarlo.

### README del informe

Crear:

reports/informe_final/README.md

Debe contener:

- Objetivo del informe.
- Versión del software documentada.
- Versión del modelo.
- Versión del informe.
- Prompt utilizado.
- Herramientas de inteligencia artificial utilizadas.
- Fuentes originales.
- Procedimiento de generación.
- Estructura de carpetas.
- Archivos resultantes.
- Validaciones realizadas.
- Instrucciones de reproducción.
- Limitaciones del proceso.
- Política de versionamiento documental.

## 12. Declaración de uso de inteligencia artificial

Incorporar una sección que documente transparentemente la participación de inteligencia artificial generativa en la elaboración del informe.

Diferenciar:

- Desarrollo técnico del proyecto.
- Resultados empíricos obtenidos.
- Asistencia de inteligencia artificial.
- Generación de documentación.
- Verificación automatizada.
- Revisión humana.

Indicar que los prompts utilizados se conservan dentro de reports/informe_final/prompts/.

No afirmar que se realizó una revisión humana definitiva si todavía no se ha efectuado.

## 13. Validación final del documento

Antes de finalizar, verificar:

- El documento Word existe y puede abrirse correctamente.
- Las imágenes están incrustadas.
- Las tablas son legibles.
- Las figuras tienen títulos y fuentes.
- Las métricas coinciden con los archivos originales.
- El monitoreo utilizado corresponde a la ejecución corregida de 19 alertas.
- El modelo documentado corresponde al Champion V2.
- Los resultados de infraestructura coinciden con las evidencias originales.
- Las pruebas documentadas corresponden a 54 pruebas exitosas.
- Los resultados históricos no se confunden con mediciones actuales.
- Las referencias bibliográficas son verificables.
- La redacción es coherente y formal.
- No se modificaron los archivos originales.
- No se reentrenó el modelo.
- No se alteró Kubernetes ni Docker.
- No se realizaron commits ni push.
- El script de generación permite reproducir el documento.

Si las herramientas disponibles lo permiten, renderizar el documento y revisar visualmente todas las páginas.

Si alguna validación no puede realizarse, documentar expresamente el motivo.

## 14. Entrega definitiva

Ejecutar efectivamente la generación del documento.

Al finalizar, proporcionar un resumen indicando:

- Ruta absoluta del informe Word.
- Número de páginas, si puede comprobarse.
- Número de capítulos.
- Número de tablas.
- Número de figuras.
- Número de diagramas originales.
- Número de capturas reales de Streamlit.
- Número de referencias bibliográficas.
- Número de fuentes originales consultadas.
- Resultados de las validaciones.
- Limitaciones identificadas.
- Archivos nuevos generados.
- Estado final del proyecto.

El informe deberá constituir una documentación científica sólida, verificable, reproducible y profesional del proyecto Sales Intelligence MLOps.

Priorizar la calidad científica, la profundidad técnica, la interpretación empresarial y la integridad de las evidencias por encima de la extensión del documento.