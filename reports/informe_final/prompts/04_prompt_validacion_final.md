# AUDITORÍA Y VALIDACIÓN DEFINITIVA DEL INFORME CIENTÍFICO

## 1. Rol y objetivo

Actúa como evaluador académico de posgrado y especialista senior en Machine Learning, MLOps, Business Intelligence, estadística aplicada, arquitectura de software y documentación científica.

Realiza la auditoría técnica, científica, metodológica y visual del informe:

reports/informe_final/documentos/Informe_Cientifico_Final_v1.2.0.docx

El objetivo es generar la versión documental definitiva v1.2.1 del proyecto Sales Intelligence MLOps.

La versión 1.2.0 ya fue sometida a una revisión externa de su contenido y cuenta con suficiente desarrollo para proceder al cierre.

No es necesario reescribir completamente los capítulos ni aumentar artificialmente la cantidad de palabras o páginas.

Concéntrate en corregir defectos comprobados, mejorar la presentación y garantizar la consistencia científica.

## 2. Fuentes de consulta

Consultar:

- Informe_Cientifico_Final_v1.2.0.docx.
- scripts/generar_informe_v1.2.0.py.
- resultados/05_resultado_consolidacion.md.
- resultados/fuentes_informe_v1.2.0.json.
- resultados/validacion_informe_v1.2.0.json.
- resultados/inventario_capturas.json.
- Los cinco prompts almacenados.
- README documental.
- Evidencias originales del proyecto.
- Notebooks originales.
- Código fuente.
- Política de monitoreo.
- Historial Git.
- Figuras estadísticas originales.
- Capturas reales de Streamlit, MLflow y Swagger.

Utilizar las fuentes originales para resolver cualquier discrepancia.

## 3. Resultados técnicos definitivos

Verificar y conservar los siguientes resultados.

### Dataset

- Registros originales: 3.000.888.
- Sucursales originales: 54.
- Familias originales: 33.
- Series comerciales originales: 1.782.
- Sucursales seleccionadas: 10.
- Familias seleccionadas: 6.
- Series comerciales modeladas: 60.
- Registros inicialmente seleccionados: 101.040.
- Filas del calendario completo: 101.280.
- Registros elegibles para modelado: 99.360.
- Predictores originales: 42.
- Entrenamiento: 85.740 registros.
- Validación: 7.200 registros.
- Test: 3.660 registros.
- Monitoreo: 2.760 registros.

Verificar la explicación metodológica de las diferencias entre registros seleccionados, calendario completo y registros elegibles.

### Modelo Champion

- Algoritmo: Random Forest A.
- Modelo registrado: sales_forecast_model.
- Versión: 2.
- Alias: champion.
- WAPE Test: 10,4767%.
- MAE Test: 482,3081.
- RMSE Test: 923,4379.
- R² Test: 0,9412.
- Bias Test: -0,4312%.

### Monitoreo predictivo

- WAPE: 8,0215%.
- MAE: 356,8853.
- RMSE: 580,7128.
- R²: 0,9741.
- Bias: 2,4203%.
- Variación relativa del WAPE: -23,4345%.
- Estado predictivo: NORMAL.

### Alertas definitivas

- Alertas integradas: 19.
- Alertas críticas: 11.
- Advertencias: 8.
- Variables con drift comercial crítico: 8.
- Problemas de calidad: 0.
- Máximo de días críticos consecutivos: 2.
- Decisión: INTENSIFICAR MONITOREO.
- Reentrenamiento automático: No.

### Infraestructura

- Réplicas: 3.
- Balanceo: 100 de 100 solicitudes exitosas.
- Distribución entre pods: 29, 40 y 31.
- Latencia promedio: 152,62 ms.
- Latencia mediana: 90,36 ms.
- Latencia P95: 450,93 ms.
- Latencia máxima: 1.583,09 ms.
- Throughput observado: 6,52 solicitudes/s.
- Autorrecuperación: 41,55 segundos.
- Solicitudes exitosas durante recuperación: 32/32.
- Escalamiento manual: 3 → 5 → 3.
- Scale Up: 41,63 segundos.
- Scale Down: 4,76 segundos.
- Solicitudes exitosas durante escalamiento: 28/28.

### Pruebas automatizadas

- Pruebas ejecutadas: 54.
- Pruebas exitosas: 54.
- Pruebas fallidas: 0.
- Pruebas FastAPI: 15.
- Pruebas de monitoreo: 39.
- Tiempo registrado en el XML original: 6,082 segundos.

No presentar estas pruebas como una suite automatizada independiente de Streamlit.

### Versionamiento

- Software: v1.0.0.
- Commit técnico definitivo: 40cf74e.
- Commits hasta la versión técnica definitiva: 11.
- Modelo: Champion V2.
- Training Run ID: 00016d1f1da7435a89744852b998a031.
- Ejecución definitiva de monitoreo: 20261207T003010360971Z.
- Monitoring Run ID: a2506930ad9643c49007c9998596c3ad.
- Versión documental definitiva: v1.2.1.

## 4. Correcciones identificadas mediante revisión externa

### 4.1. Presentación de tablas

Corregir:

- Identificadores de modelos divididos en varias líneas.
- Separadores decimales inconsistentes.
- Separadores de miles inconsistentes.
- Cantidades enteras con decimales innecesarios.
- Encabezados poco descriptivos.
- Tablas divididas entre páginas sin repetir encabezados.
- Fuentes separadas de las tablas.
- Columnas con anchos insuficientes.

Utilizar nombres legibles:

- Random Forest A.
- Random Forest B.
- XGBoost A.
- XGBoost B.
- LightGBM A.
- LightGBM B.
- Baseline Lag 7.

Conservar los identificadores originales de los experimentos cuando sean necesarios para la trazabilidad, preferiblemente en una columna independiente o anexo.

Aplicar formato numérico español de manera uniforme, respetando la precisión de las métricas.

### 4.2. Figuras y capturas

Verificar:

- Numeración correlativa.
- Títulos descriptivos.
- Fuentes originales.
- Ausencia de duplicados.
- Resolución.
- Legibilidad.
- Correspondencia entre figura e interpretación.
- Ubicación dentro del capítulo correspondiente.

Mantener cada figura junto a su título y fuente.

Corregir especialmente la separación entre el diagrama de Kubernetes y su título observada en las páginas 13 y 14 de la representación anterior.

El proyecto dispone de 38 capturas reales:

- 31 capturas de Streamlit.
- 7 capturas complementarias de MLflow y Swagger.

La versión actual utiliza 11 capturas.

Conservar las capturas pertinentes y añadir otras únicamente si aportan evidencia relevante que todavía no se encuentra documentada.

No fabricar imágenes ni incorporar capturas redundantes.

### 4.3. Diagramas técnicos

Mejorar la presentación y precisión de los nueve diagramas conceptuales existentes:

1. Arquitectura integral MLOps.
2. Ciclo de vida del modelo.
3. Pipeline de entrenamiento.
4. Flujo de inferencia.
5. Arquitectura Kubernetes.
6. Flujo de monitoreo.
7. Motor integrado de alertas.
8. Política de reentrenamiento.
9. Arquitectura Streamlit.

Evitar diagramas excesivamente simplificados que consistan únicamente en rectángulos horizontales con textos pequeños.

Utilizar una jerarquía visual profesional, agrupaciones por componentes, flechas descriptivas, colores corporativos y textos legibles.

Conservar los diagramas anteriores y almacenar los diagramas corregidos dentro de una carpeta versionada.

### 4.4. Arquitectura integral MLOps

Organizar el diagrama principal en cuatro capas:

**Capa de Machine Learning**

- Dataset Corporación Favorita.
- Preparación de datos.
- Feature Engineering.
- 42 predictores.
- Entrenamiento.
- Evaluación.
- MLflow Tracking.
- MLflow Model Registry.
- Champion V2.

**Capa de despliegue**

- Imagen Docker.
- Kubernetes Deployment.
- Kubernetes Service.
- NodePort 30080.
- Tres pods de FastAPI.
- Sondas de salud.
- Balanceo de carga.

**Capa de monitoreo**

- Datos de referencia.
- Datos de monitoreo.
- Evaluación de calidad.
- Data Drift.
- PSI general y estacional.
- Desempeño predictivo.
- Motor integrado de alertas.
- Política de reentrenamiento.
- Revisión humana.
- Registro de resultados en MLflow.

**Capa de inteligencia comercial**

- Plataforma Streamlit.
- Siete módulos.
- Consultas de predicción.
- Visualización de indicadores.
- Alertas comerciales.
- Infraestructura.
- Apoyo a la toma de decisiones.

Diferenciar gráficamente:

- Flujo de entrenamiento.
- Flujo de registro del modelo.
- Carga del modelo desplegado.
- Solicitudes de inferencia.
- Flujo de monitoreo.
- Flujo de información hacia Streamlit.

Contrastar todas las relaciones con el código y las configuraciones originales.

No representar MLflow como un servicio que necesariamente recibe una solicitud por cada predicción.

Distinguir la carga del modelo al inicializar el servicio de las solicitudes posteriores de inferencia, conforme a la implementación real.

## 5. Auditoría científica y metodológica

Verificar que el documento:

- Explique correctamente WAPE, MAE, RMSE, R², Bias y PSI.
- Utilice las fórmulas realmente implementadas.
- Diferencie errores absolutos, relativos y sesgo.
- Explique las particiones cronológicas.
- Documente la disponibilidad temporal de los predictores.
- Explique los mecanismos de prevención de Data Leakage.
- Justifique la selección de Random Forest A.
- Diferencie validación, test y monitoreo.
- Distinga Data Drift de Concept Drift.
- No afirme que la degradación predictiva demuestra por sí sola Concept Drift.
- Diferencie cambios temporales esperados y alertas comerciales.
- Documente la corrección metodológica de time_index.
- Explique la persistencia de alertas.
- Diferencie métricas históricas y estado actual de infraestructura.
- Distinga simulaciones de resultados observados.
- No atribuya causalidad a la sensibilidad promocional.
- No presente el entorno local como producción empresarial.
- No presente las pruebas como garantías de disponibilidad futura.
- No presente el escalamiento manual como HPA.
- No afirme que existe reentrenamiento automático.
- No invente ahorros, ROI ni beneficios económicos materializados.

Corregir cualquier afirmación que no tenga respaldo en las evidencias originales.

## 6. Auditoría comercial

Verificar que las conclusiones y recomendaciones expliquen adecuadamente:

- Utilidad del pronóstico para planificación comercial.
- Priorización de sucursales.
- Priorización de familias.
- Seguimiento de desviaciones.
- Investigación de alertas.
- Seguimiento promocional.
- Interpretación del WAPE global frente a resultados segmentados.
- Uso de la plataforma Streamlit.
- Responsabilidades potenciales de los analistas.
- Responsabilidades potenciales de los equipos técnicos.
- Criterios para evaluar un futuro reentrenamiento.

Mantener la distinción entre funcionalidades implementadas y propuestas de aplicación empresarial futura.

## 7. Bibliografía y referencias APA 7

Revisar las 13 referencias existentes.

Verificar:

- Autores.
- Año de publicación.
- Título.
- Revista, conferencia, editorial o fuente institucional.
- DOI.
- URL.
- Caracteres especiales.
- Correspondencia entre citas y bibliografía.
- Orden alfabético.
- Cursivas.
- Sangría francesa.

Revisar especialmente las referencias relacionadas con:

- Random Forest.
- XGBoost.
- LightGBM.
- Predicción de series temporales.
- Data Leakage.
- Concept Drift.
- Deuda técnica de Machine Learning.
- MLOps.
- MLflow.
- FastAPI.
- Docker.
- Kubernetes.
- Streamlit.

No inventar referencias ni afirmar que fueron verificadas externamente si no se tuvo acceso a las fuentes.

Documentar cualquier referencia cuya verificación permanezca pendiente.

No aumentar artificialmente la cantidad de referencias bibliográficas.

## 8. Auditoría de redacción

Revisar los 17 capítulos y corregir:

- Errores ortográficos.
- Errores de codificación.
- Redundancias.
- Párrafos repetidos.
- Contradicciones.
- Terminología inconsistente.
- Referencias incorrectas a versiones documentales.
- Afirmaciones sin sustento.
- Conclusiones que excedan la evidencia disponible.

Conservar el contenido científico sustantivo de la versión 1.2.0.

No convertir nuevamente el informe en una síntesis preliminar.

No eliminar contenido metodológico relevante para reducir la extensión.

## 9. Diseño y presentación del Word

Mantener el estilo Executive Blue Premium.

Verificar:

- Formato A4.
- Márgenes uniformes.
- Portada académica.
- Tipografía legible.
- Jerarquía de títulos.
- Subcapítulos.
- Encabezados y pies de página.
- Numeración de páginas.
- Tablas profesionales.
- Figuras legibles.
- Fórmulas matemáticas.
- Diagramas técnicos.
- Espaciados.
- Saltos de página.
- Índice general.
- Índice de figuras.
- Índice de tablas.

Mantener editables los campos institucionales de la portada.

No inventar información de universidad, programa, asignatura, docente, estudiante ni fecha de presentación.

Configurar los índices mediante campos automáticos de Word y verificar su estructura interna.

Si no es posible actualizar los campos mediante automatización, dejar instrucciones claras para actualizarlos manualmente.

## 10. Revisión visual

Evaluar si las herramientas locales disponibles permiten renderizar el Word o exportar una copia PDF de revisión.

Si Microsoft Word mediante automatización no responde, considerar LibreOffice u otra alternativa disponible.

No insistir indefinidamente en herramientas que ya presentaron errores.

Si es posible renderizar el documento, revisar visualmente todas las páginas.

Comprobar:

- Páginas vacías innecesarias.
- Tablas cortadas.
- Imágenes fuera de márgenes.
- Encabezados de tablas.
- Títulos huérfanos.
- Figuras separadas de sus títulos.
- Fuentes separadas de las evidencias.
- Diagramas ilegibles.
- Numeración.
- Índices.
- Encabezados y pies de página.

Si no es posible realizar la revisión visual completa, registrar esta limitación y dejarla como actividad de revisión humana.

No afirmar que se realizó una comprobación que no pudo efectuarse.

## 11. Declaración de uso de inteligencia artificial

Verificar que el informe documente transparentemente:

- Asistencia de ChatGPT.
- Participación de Codex.
- Generación documental asistida.
- Almacenamiento de prompts.
- Registro de resultados.
- Evidencias empíricas originales.
- Validaciones automatizadas.
- Revisión humana pendiente o realizada, según corresponda.

No atribuir a la inteligencia artificial resultados empíricos que provienen de las ejecuciones originales del proyecto.

## 12. Archivos definitivos de salida

Conservar intactas todas las versiones anteriores.

Generar:

reports/informe_final/documentos/Informe_Cientifico_Final_v1.2.1.docx

reports/informe_final/scripts/generar_informe_v1.2.1.py

reports/informe_final/resultados/04_resultado_validacion_final.md

reports/informe_final/resultados/fuentes_informe_v1.2.1.json

reports/informe_final/resultados/validacion_informe_v1.2.1.json

Actualizar:

reports/informe_final/README.md

El script debe permitir reproducir el documento corregido.

Si se generan diagramas adicionales o corregidos, conservarlos en una carpeta identificada por versión.

No sobrescribir las versiones anteriores del documento, los scripts ni los diagramas.

## 13. Matriz de cumplimiento

El archivo 04_resultado_validacion_final.md debe incluir una matriz con las siguientes columnas:

- Requerimiento.
- Evidencia consultada.
- Validación realizada.
- Resultado.
- Observación.
- Estado.

Estados permitidos:

- CUMPLE.
- CUMPLE PARCIALMENTE.
- NO CUMPLE.
- NO APLICABLE.
- PENDIENTE DE REVISIÓN HUMANA.

Incluir una sección de correcciones realizadas y una sección de actividades manuales pendientes.

No asignar una calificación académica definitiva sin una rúbrica institucional.

## 14. Validación de archivos para el cierre documental

Identificar las carpetas de dependencias aisladas instaladas durante la generación del informe, incluyendo python-docx, Playwright y sus dependencias.

Identificar también:

- Archivos temporales.
- Entornos virtuales.
- Cachés.
- Archivos de bloqueo de Word.
- Archivos de navegador.
- Archivos excesivamente grandes.
- Directorios de dependencias descargadas.
- Posibles credenciales o información privada.

Generar una recomendación de exclusiones para Git.

No modificar todavía el archivo .gitignore.

No eliminar dependencias ni archivos existentes.

El objetivo es evitar que el commit documental incorpore cientos de archivos innecesarios.

## 15. Restricciones obligatorias

- No modificar el código fuente original.
- No modificar los notebooks.
- No reentrenar modelos.
- No modificar el Champion.
- No alterar MLflow.
- No reiniciar servicios.
- No modificar Kubernetes.
- No modificar Docker.
- No alterar evidencias originales.
- No modificar archivos versionados del software.
- No eliminar versiones documentales anteriores.
- No realizar commits.
- No realizar push.
- No modificar la etiqueta v1.0.0.
- No inventar resultados ni evidencias.

Crear únicamente archivos relacionados con la auditoría y documentación dentro de reports/informe_final/.

## 16. Entrega definitiva

Ejecutar efectivamente la generación de la versión v1.2.1.

No limitarse a redactar recomendaciones.

Al finalizar, informar:

- Ruta absoluta del documento Word.
- Número de capítulos.
- Número de palabras.
- Número de páginas, si puede comprobarse.
- Número de tablas.
- Número de figuras estadísticas.
- Número de diagramas.
- Número de capturas reales.
- Número de referencias.
- Correcciones realizadas.
- Validaciones exitosas.
- Validaciones pendientes.
- Limitaciones encontradas.
- Archivos generados.
- Carpetas que deben excluirse de Git.
- Actividades que requieren revisión humana.

No generar nuevas versiones adicionales después de la v1.2.1 durante esta ejecución.

Esta auditoría constituye la última etapa de generación documental asistida por inteligencia artificial. El objetivo es dejar un informe académicamente sólido, técnicamente consistente y preparado para la revisión humana y entrega definitiva.