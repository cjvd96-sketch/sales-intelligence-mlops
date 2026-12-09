# CONSOLIDACIÓN DEL INFORME CIENTÍFICO FINAL — VERSIÓN 1.2.2

Las correcciones académicas de Data Drift, Concept Drift y la validación de inferencia desde Streamlit hacia Kubernetes han concluido satisfactoriamente.

El desarrollo técnico del proyecto `sales-intelligence-mlops` se considera cerrado.

El objetivo de esta etapa es consolidar las nuevas evidencias en una versión definitiva del informe científico, manteniendo la calidad metodológica, documental y visual de la versión 1.2.1.

## 1. Restricciones obligatorias

- No modificar código fuente productivo.
- No modificar notebooks.
- No reentrenar modelos.
- No modificar MLflow, Docker, Kubernetes ni Streamlit.
- No modificar las políticas de monitoreo.
- No sobrescribir resultados históricos.
- No ejecutar nuevamente pruebas técnicas.
- No sobrescribir el informe científico versión 1.2.1.
- No modificar las evidencias originales.
- No instalar dependencias sin autorización.
- No realizar commits, push ni etiquetas Git.
- No inventar resultados, referencias, capturas o métricas.

Se autoriza únicamente la generación de la nueva versión documental, sus archivos auxiliares y la actualización de la documentación de trazabilidad correspondiente.

## 2. Documento base

Utilizar:

`reports/informe_final/documentos/Informe_Cientifico_Final_v1.2.1.docx`

Generar:

`reports/informe_final/documentos/Informe_Cientifico_Final_v1.2.2.docx`

Utilizar las herramientas, scripts y metodología de generación documental empleados en las versiones anteriores.

Conservar:

- Estilo científico profesional.
- Estructura general del informe.
- Diseño visual.
- Portada y datos académicos existentes.
- Encabezados y pies de página.
- Numeración de capítulos.
- Formato de tablas.
- Formato de figuras.
- Referencias bibliográficas.
- Índices automáticos.
- Trazabilidad de resultados.

No reconstruir innecesariamente el documento ni eliminar contenido válido de versiones anteriores.

## 3. Fuentes de las nuevas evidencias

Revisar e incorporar las evidencias existentes en:

`reports/informe_final/documentos/Adenda_academica_v1.2.1.md`

`reports/correcciones_academicas/20261208_academica_02/`

`reports/correcciones_academicas/inferencia_streamlit_kubernetes/`

`reports/correcciones_academicas/20261208_academica_01/`

`scripts/validar_drift_academico.py`

`tests/test_drift_academico.py`

Priorizar la ejecución académica 02 como fuente principal de resultados, identificando correctamente la procedencia del XML de pruebas de la ejecución inicial.

No presentar ambas ejecuciones como pruebas distintas cuando correspondan a las mismas validaciones.

## 4. Actualización del capítulo de Data Drift

Incorporar:

- Explicación del control de identidad original.
- Limitación de comparar un conjunto consigo mismo.
- Nueva metodología de partición disjunta.
- Semilla fija 42.
- Estratificación comercial y temporal.
- Dos muestras de 42.870 observaciones.
- Verificación de ausencia de solapamiento.
- Evaluación de los 42 predictores.
- Resultados del control y la intervención artificial.

Resultados que deben contrastarse con los archivos originales:

| Escenario | Normal | Advertencia | Crítico |
|---|---:|---:|---:|
| Control disjunto | 42 | 0 | 0 |
| Deriva artificial | 41 | 0 | 1 |

PSI de onpromotion:

- Control: 0,002941.
- Intervención: 1,048756.
- Umbral crítico: 0,25.

Incorporar la gráfica comparativa real `psi_comparativo.png`.

Explicar las señales secundarias obtenidas mediante KS y chi-cuadrado, la ausencia de corrección por comparaciones múltiples y la dependencia temporal de las observaciones.

No afirmar que las muestras son estadísticamente independientes únicamente por ser disjuntas.

## 5. Actualización del capítulo de Concept Drift

Incorporar la simulación temporal utilizando predicciones históricas conservadas.

Documentar:

- Periodo de control: 1 al 14 de julio de 2017.
- Deriva moderada: 15 al 29 de julio de 2017.
- Deriva severa: 30 de julio al 15 de agosto de 2017.
- Factores aplicados exclusivamente a la variable objetivo.
- Conservación de las predicciones originales.
- Recalculación de errores.
- WAPE diario y móvil.
- Ventana móvil de siete días.
- Persistencia de estados críticos.

Resultados:

| Escenario | Factor | WAPE |
|---|---:|---:|
| Control | 1,00 | 6,8116 % |
| Moderado | 0,85 | 17,8221 % |
| Severo | 0,70 | 50,9356 % |

Incorporar la gráfica real `concept_drift_temporal.png`.

Documentar:

- Primera ocurrencia de tres días críticos consecutivos: 19 de julio de 2017.
- WAPE móvil observado: 16,5049 %.
- Racha crítica máxima: 30 días.
- Seis primeros días no evaluables por ventana incompleta.

Diferenciar las simulaciones sintéticas de los resultados históricos reales.

## 6. Política de monitoreo y reentrenamiento

Incorporar los resultados de las pruebas complementarias sobre:

- Estado global crítico.
- Persistencia de tres días críticos.
- Prioridad de problemas de calidad.
- Estado normal.
- Ausencia de reentrenamiento automático.

Explicar que EVALUAR REENTRENAMIENTO es una recomendación operativa y no una ejecución automática de entrenamiento.

Mantener los resultados históricos definitivos de 19 alertas y la decisión INTENSIFICAR MONITOREO, diferenciándolos de las nuevas simulaciones.

## 7. Justificación de umbrales

Consolidar la explicación metodológica de:

- PSI de 0,10 y 0,25.
- Variación relativa del WAPE de 10 % y 25 %.
- Variación de nulos de 5 y 10 puntos porcentuales.
- Ventana móvil de siete días.
- Persistencia de tres días críticos consecutivos.

Distinguir convenciones estadísticas de decisiones operativas.

Incorporar las referencias bibliográficas verificables de la adenda, manteniendo el estilo bibliográfico del informe.

No afirmar que existe calibración empírica específica cuando no se ha realizado.

## 8. Retraso de etiquetas

Incorporar una subsección explícita que responda al requisito del docente sobre disponibilidad tardía de etiquetas.

Desarrollar:

- Disponibilidad posterior de las ventas reales.
- Imposibilidad de calcular métricas supervisadas sin etiquetas.
- Monitoreo de Data Drift y calidad de datos mientras se esperan etiquetas.
- Seguimiento de la distribución de predicciones.
- Registro de fechas, claves e identidad del modelo.
- Conciliación posterior de predicciones con ventas reales.
- Cobertura de etiquetas.
- Etiquetas tardías, incompletas o corregidas.
- Evaluación posterior del WAPE.
- Aplicación de la política de monitoreo.

Distinguir claramente las funcionalidades implementadas de la estrategia propuesta para una futura operación productiva.

## 9. Actualización de pruebas automatizadas

Documentar:

- 15 pruebas históricas de API.
- 39 pruebas históricas de monitoreo.
- 11 nuevas pruebas académicas.

Total acumulado: 65 pruebas aprobadas en distintas ejecuciones.

No afirmar que las 65 pruebas se ejecutaron conjuntamente.

Incorporar las nuevas validaciones de Data Drift, Concept Drift, persistencia y política de reentrenamiento.

Registrar las advertencias de obsolescencia de dependencias gráficas sin confundirlas con fallos de pruebas.

## 10. Evidencia real de integración Streamlit y Kubernetes

Incorporar la prueba realizada el 8 de diciembre de 2026 a las 21:36, hora de Bolivia.

Documentar:

- Deployment con tres réplicas disponibles.
- Service sales-intelligence-service.
- NodePort 30080.
- Configuración efectiva de conexión desde Streamlit.
- Predicción realizada mediante la interfaz.
- Fecha histórica evaluada: 15 de agosto de 2017.
- Sucursal 3.
- Familia Bebidas.

Resultados:

- Venta predicha: 7.258,11.
- Venta real histórica: 6.915,00.
- Desviación: 4,96 %.
- Latencia HTTP observada: 781,8 ms.
- Respuesta HTTP 200 OK.
- Pod: sales-intelligence-api-8fb77b844-rr824.
- Modelo: sales_forecast_model.
- Versión 2.
- Alias champion.
- Run: 00016d1f1da7435a89744852b998a031.

Incorporar la captura real `prediccion_trazabilidad.png`.

Explicar la correspondencia temporal entre la interacción en Streamlit y el registro POST /predict del pod.

Documentar que no se capturó el tráfico interno ni se dispuso de un identificador único de solicitud.

No presentar la consulta independiente a /model-info como si fuera la misma petición de predicción.

## 11. Reproducibilidad de Docker

Consolidar la explicación del cumplimiento de los requisitos expresos de contenerización:

- Dockerfile propio.
- Dependencias directas fijadas por versión.
- Versión de MLflow fijada.
- Inicio automático de Uvicorn.
- Funcionamiento dentro del contenedor.
- Inferencia mediante Kubernetes.

Identificar la fijación por digest y el bloqueo completo de dependencias transitivas como mejoras futuras de reproducibilidad estricta.

No modificar Dockerfile.

## 12. Matriz de cumplimiento académico

Incorporar una matriz resumida de cumplimiento de los requisitos del docente, diferenciando:

- Requisitos obligatorios.
- Requisitos respaldados mediante evidencias.
- Puntos adicionales de API e interfaz.
- Limitaciones metodológicas.
- Mejoras futuras no obligatorias.

Identificar las rutas de evidencia correspondientes.

No presentar un porcentaje de cumplimiento como una calificación otorgada por el profesor.

## 13. Actualizar resumen, conclusiones y referencias

Actualizar únicamente las secciones que resulten afectadas por las nuevas evidencias.

Conservar las métricas del modelo Champion V2.

No confundir el desempeño predictivo histórico con los escenarios sintéticos de degradación.

Incorporar las nuevas conclusiones académicas sobre Data Drift, Concept Drift y consumo real de la API.

Actualizar la versión documental a 1.2.2, manteniendo la versión técnica del software cuando corresponda.

## 14. Trazabilidad de IA generativa

Conservar la trazabilidad del proceso de auditoría, planificación, implementación y consolidación documental.

Utilizar la estructura y nomenclatura existentes dentro de:

`reports/informe_final/prompts/`

`reports/informe_final/resultados/`

No sobrescribir los registros anteriores.

No fabricar conversaciones, prompts ni resultados históricos que no estén disponibles.

## 15. Control de calidad documental

Verificar:

- Existencia y legibilidad del DOCX generado.
- Integridad del documento v1.2.1.
- Correcta incorporación de tablas y figuras.
- Numeración consecutiva de tablas y figuras.
- Referencias cruzadas.
- Índice general.
- Índice de figuras.
- Índice de tablas.
- Formato numérico español.
- Ausencia de tablas cortadas.
- Ausencia de imágenes deformadas.
- Ausencia de páginas vacías innecesarias.
- Coherencia de métricas entre capítulos.
- Coherencia de versiones.
- Referencias bibliográficas completas.

Si las herramientas disponibles permiten renderizar el documento, realizar la revisión visual correspondiente.

Identificar las actualizaciones de campos automáticos que deban realizarse manualmente en Microsoft Word.

## 16. Respuesta final

Presentar directamente en el chat:

A. Ruta del nuevo informe científico.

B. Capítulos y subsecciones actualizados.

C. Nuevas tablas incorporadas.

D. Nuevas figuras incorporadas.

E. Resultados de las validaciones documentales.

F. Número de páginas, tablas, figuras y referencias, si son verificables.

G. Matriz resumida de cumplimiento académico.

H. Limitaciones conservadas.

I. Archivos de trazabilidad generados.

J. Verificación de integridad del informe anterior.

K. Estado de Git.

L. Actividades manuales pendientes en Microsoft Word.

No generar todavía el ZIP definitivo de entrega.

No realizar commits, push ni etiquetas Git.

No proponer nuevas funcionalidades técnicas.

Procede exclusivamente con la consolidación documental del informe científico final versión 1.2.2.