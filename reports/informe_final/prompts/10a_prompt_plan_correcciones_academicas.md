# CORRECCIONES ACADÉMICAS FINALES — ETAPA 1: PLAN DE INTERVENCIÓN

Como resultado de la auditoría académica del proyecto `sales-intelligence-mlops`, se identificaron 54 requisitos evaluados, de los cuales 46 cumplen, 7 cumplen parcialmente y 1 no cumple.

El proyecto está funcional y publicado en GitHub. No se autoriza reconstruir ni ampliar innecesariamente su arquitectura.

El objetivo es resolver exclusivamente las brechas académicas obligatorias identificadas en la auditoría.

## 1. Restricciones

En esta primera etapa:

- Trabajar en modo de solo lectura.
- No modificar ni crear archivos.
- No ejecutar entrenamientos.
- No ejecutar notebooks completos.
- No modificar el modelo Champion V2 ni su alias.
- No modificar el Model Registry.
- No modificar los resultados históricos existentes.
- No modificar Dockerfile, Docker ni Kubernetes.
- No modificar Streamlit ni su diseño.
- No iniciar servicios.
- No realizar commits ni push.
- No sobrescribir el informe científico versión 1.2.1.
- No implementar mejoras ajenas a la consigna académica.

## 2. Corrección A: control independiente de Data Drift

La auditoría identificó que el control existente utiliza:

`evaluar_data_drift(monitoring_df, monitoring_df, "Control")`

Esto compara exactamente las mismas observaciones.

Inspeccionar la función existente, el baseline de entrenamiento y los archivos disponibles.

Proponer una prueba reproducible que:

- Utilice dos muestras disjuntas y representativas procedentes del conjunto de entrenamiento.
- Utilice una semilla fija.
- Respete la composición comercial y temporal de los datos.
- Evalúe los 42 predictores mediante las funciones existentes.
- Compruebe el comportamiento del detector ante datos del mismo origen.
- Utilice los umbrales actuales.
- No modifique el baseline original de monitoreo.
- No manipule las muestras ni cambie los umbrales únicamente para forzar un resultado verde.
- Conserve los resultados observados y explique cualquier alerta inesperada.

Proponer también un escenario de deriva artificial sobre una de las muestras para comprobar el comportamiento rojo del detector.

Identificar los archivos, funciones, pruebas y evidencias necesarios.

## 3. Corrección B: Concept Drift sobre lotes sucesivos

Actualmente existen simulaciones agregadas de Concept Drift mediante factores de modificación de ventas de 0,85 y 0,70.

Proponer una prueba que:

- Utilice datos y predicciones existentes.
- Mantenga las variables de entrada y predicciones sin modificaciones.
- Modifique sintéticamente la variable objetivo en lotes sucesivos.
- Incluya un periodo inicial de control sin modificaciones.
- Incluya periodos posteriores con deriva moderada y severa.
- Calcule el WAPE por lote y mediante la ventana temporal configurada.
- Utilice las funciones y políticas de monitoreo existentes.
- Demuestre la detección de degradación sostenida.
- Compruebe el comportamiento de la recomendación de reentrenamiento de acuerdo con los criterios reales de `monitoring_policy.json`.
- Distinga la activación por estado global crítico de la activación por persistencia temporal.
- Genere una evidencia gráfica de la evolución temporal.
- No active ningún reentrenamiento real.
- No sobrescriba los resultados del monitoreo histórico definitivo.

Proponer una prueba automatizada integral que valide el comportamiento esperado de la simulación, reutilizando las funciones productivas existentes.

## 4. Corrección C: justificación de umbrales

Identificar los umbrales vigentes de PSI, variación relativa del WAPE, calidad de datos y persistencia temporal.

Proponer una justificación metodológica que distinga:

- Convenciones estadísticas.
- Umbrales operativos definidos para el proyecto.
- Parámetros que requieren calibración futura.

No afirmar que un umbral tiene respaldo empírico si no existe evidencia.

No modificar los valores configurados.

## 5. Corrección D: retraso de etiquetas

Identificar dónde debería incorporarse una discusión explícita sobre:

- Retraso entre la generación de una predicción y la disponibilidad de las ventas reales.
- Imposibilidad de calcular métricas supervisadas antes de recibir las etiquetas.
- Monitoreo de Data Drift y calidad de datos mientras se esperan las etiquetas.
- Seguimiento de la distribución de predicciones.
- Registro de identificadores, fechas y versiones del modelo.
- Conciliación posterior de predicciones con ventas reales.
- Evaluación de WAPE y degradación predictiva una vez disponibles las etiquetas.
- Gestión de etiquetas incompletas o tardías.
- Limitaciones de las señales indirectas para confirmar Concept Drift.

Esta corrección es documental. No implementar nuevos servicios de almacenamiento o conciliación.

## 6. Formato de respuesta

Presentar directamente en el chat:

A. Diagnóstico técnico de las brechas.

B. Archivos existentes que pueden reutilizarse.

C. Archivos nuevos que sería necesario crear.

D. Archivos existentes que sería indispensable modificar.

E. Pruebas propuestas y criterios de aceptación.

F. Comandos que posteriormente serían necesarios.

G. Riesgos de alterar componentes actualmente funcionales.

H. Evidencias esperadas para demostrar cumplimiento académico.

I. Confirmación de que no se realizaron modificaciones durante esta etapa.

Priorizar una implementación aislada mediante scripts complementarios y nuevas evidencias, evitando modificar notebooks, funciones productivas o resultados existentes salvo necesidad técnicamente justificada.

Las observaciones sobre reproducibilidad estricta de Docker y evidencia de inferencia desde Streamlit se tratarán por separado. No intervenir esos componentes en esta etapa.

No ejecutar todavía las correcciones. Presentar únicamente el plan técnico para aprobación.