# AMPLIACIÓN Y PROFUNDIZACIÓN DEL INFORME CIENTÍFICO

## Objetivo

Transformar el informe preliminar Sales Intelligence MLOps en un documento científico completo, riguroso y profesional de nivel posgrado.

El documento inicial contiene 17 capítulos, 5 tablas, 5 figuras y 4 referencias bibliográficas. Su profundidad es insuficiente para documentar integralmente el proyecto.

## Fuentes obligatorias

Consultar:

- prompts/01_prompt_informe_cientifico.md.
- El informe preliminar.
- Los notebooks originales.
- README.md del proyecto.
- Código fuente.
- Evidencias de MLflow.
- Evidencias de Docker.
- Evidencias de Kubernetes.
- Archivos de monitoreo.
- Los 75 archivos numerados de métricas y pruebas.
- Las 29 figuras originales.
- Capturas reales obtenidas de la plataforma.
- Historial Git.
- Resultados y validaciones anteriores.

Inspeccionar las fuentes originales y no limitarse a reutilizar el texto del informe preliminar.

## Profundización científica

Desarrollar cada capítulo con:

- Fundamentación conceptual.
- Metodología aplicada.
- Explicación técnica.
- Resultados empíricos.
- Interpretación estadística.
- Interpretación comercial.
- Justificación de decisiones.
- Limitaciones.
- Fuentes verificables.

Evitar capítulos compuestos únicamente por párrafos introductorios o definiciones generales.

## Tablas

Incorporar tablas suficientes para documentar:

1. Características del dataset.
2. Calidad de datos.
3. Selección de sucursales.
4. Selección de familias.
5. Alcance comercial.
6. Particiones temporales.
7. Clasificación de predictores.
8. Ingeniería de características.
9. Hiperparámetros de modelos.
10. Comparación de modelos.
11. Evaluación técnica de finalistas.
12. Resultados del Champion.
13. Desempeño por familia.
14. Endpoints FastAPI.
15. Configuración Docker.
16. Configuración Kubernetes.
17. Balanceo de carga.
18. Latencias.
19. Autorrecuperación.
20. Escalamiento.
21. Umbrales PSI.
22. Data Drift general y estacional.
23. Comparación del desempeño predictivo.
24. Alertas comerciales.
25. Política de reentrenamiento.
26. Corrección metodológica de time_index.
27. Pruebas automatizadas.
28. Funcionalidades de Streamlit.
29. Versionamiento.
30. Matriz de trazabilidad.

Agrupar tablas cuando sea metodológicamente conveniente. No inventar valores para completar tablas.

## Figuras originales

Inspeccionar las 29 figuras originales.

Incorporar todas las que aporten información relevante y no redundante.

Explicar individualmente sus resultados.

No insertar imágenes únicamente para aumentar la extensión.

## Diagramas técnicos

Generar nueve diagramas originales utilizando Python, Graphviz, SVG u otra herramienta disponible:

1. Arquitectura integral MLOps.
2. Ciclo de vida del modelo.
3. Pipeline de entrenamiento.
4. Flujo de inferencia.
5. Arquitectura Kubernetes.
6. Flujo del monitoreo.
7. Motor integrado de alertas.
8. Política de reentrenamiento.
9. Arquitectura de Streamlit.

Los diagramas deben representar fielmente la arquitectura implementada y distinguir los componentes conceptuales de las evidencias empíricas.

Guardar los diagramas dentro de reports/informe_final/diagramas/.

## Plataforma Streamlit

Documentar detalladamente sus siete módulos.

Incorporar las capturas reales disponibles y explicar:

- Objetivo de cada página.
- Fuentes de información.
- Indicadores.
- Filtros.
- Visualizaciones.
- Interpretación de resultados.
- Decisiones comerciales que permite apoyar.
- Limitaciones.

No fabricar capturas si no están disponibles.

## Marco teórico y referencias

Ampliar el marco teórico utilizando referencias bibliográficas verificables.

Cubrir como mínimo:

- Random Forest.
- XGBoost.
- LightGBM.
- Predicción de series temporales.
- MLOps.
- Data Leakage.
- Data Drift.
- Concept Drift.
- Population Stability Index.
- MLflow.
- FastAPI.
- Docker.
- Kubernetes.
- Streamlit.
- Deuda técnica en sistemas de Machine Learning.
- Explicabilidad y gobierno de modelos.

Utilizar artículos científicos y documentación oficial.

Verificar autores, años, títulos, DOI y URLs.

Aplicar APA 7 tanto en las citas dentro del texto como en la bibliografía.

No incluir referencias que no hayan sido consultadas o que no puedan verificarse.

## Rigor metodológico

Conservar las restricciones científicas del prompt original.

Especialmente:

- No inventar resultados.
- No confundir asociación con causalidad.
- No presentar simulaciones como resultados empresariales reales.
- No presentar infraestructura local como producción empresarial.
- No confundir escalamiento manual con HPA.
- No afirmar que existe reentrenamiento automático.
- Diferenciar Data Drift de evidencia concluyente de Concept Drift.
- Utilizar los resultados definitivos de 19 alertas.
- Utilizar el tiempo registrado en el XML original de las pruebas integrales.
- No presentar las 54 pruebas como pruebas automatizadas del frontend.

## Diseño

Mantener el estilo Executive Blue Premium.

El documento debe tener una presentación académica profesional, con tablas legibles, figuras correctamente distribuidas, encabezados, pies de página, numeración e índices actualizables.

Buscar una profundidad equivalente a un informe de aproximadamente 40 a 60 páginas cuando el contenido lo justifique.

No agregar texto repetitivo para alcanzar una extensión determinada.

## Archivos de salida

Conservar intacto el documento preliminar.

Generar una versión ampliada:

reports/informe_final/documentos/Informe_Cientifico_Final_v1.1.0.docx

Crear o actualizar el script reproducible conservando la versión anterior.

Registrar las modificaciones en:

reports/informe_final/resultados/03_resultado_ampliacion.md

Generar fuentes y validaciones específicas para la nueva versión.

## Restricciones

No modificar el proyecto original.

No reentrenar el modelo.

No modificar los servicios.

No alterar evidencias.

No realizar commits.

## Entrega

Generar efectivamente el documento ampliado.

Comprobar su integridad.

Informar el número de capítulos, tablas, figuras, diagramas, capturas, referencias, fuentes consultadas y páginas cuando sea posible.

Documentar expresamente cualquier requisito que permanezca incumplido.