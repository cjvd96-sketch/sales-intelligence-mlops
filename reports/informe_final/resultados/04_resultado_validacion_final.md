# Resultado de auditoría final — informe v1.2.1

Fecha: 6 de diciembre de 2026, zona America/La_Paz. La auditoría utilizó el prompt `04_prompt_validacion_final.md`, los cinco prompts documentales, Word y generador v1.2.0, fuentes y validaciones anteriores, inventario de capturas, código y evidencias originales. Las fuentes y hashes se registran en `fuentes_informe_v1.2.1.json`; los resultados automatizados, en `validacion_informe_v1.2.1.json`.

## Correcciones realizadas

Se generó `documentos/Informe_Cientifico_Final_v1.2.1.docx` conservando las versiones previas y el contenido de los 17 capítulos. Se reemplazaron los nueve diagramas por diseños versionados en `diagramas/v1.2.1/`. La arquitectura distingue cuatro capas y señala que el modelo se carga al iniciar FastAPI; las predicciones posteriores utilizan el modelo en memoria. Se agregaron nombres legibles de modelos, formato numérico español y cuatro decimales en las métricas de las tablas, encabezados de tabla repetibles, y propiedades de unión de figuras con sus pies. Se revisó la fórmula del sesgo contra `monitoring/monitoring_functions.py`: el denominador es la suma de valores absolutos reales. El documento incorpora campos SEQ y TOC actualizables. La bibliografía se ordenó alfabéticamente, con sangría francesa y cursivas en títulos seleccionados; se añadió la cita de Streamlit y se conservó la lista completa de autores de LightGBM.

Se verificó contra las fuentes que 101.040 registros seleccionados más 240 fechas incorporadas producen 101.280 filas; al excluir 240 fechas sin observación y 1.680 registros iniciales sin historia quedan 99.360 elegibles. La comparación con CSV, JSON y XML conserva Champion V2, 19 alertas, 54 pruebas sin fallos y 6,082 s. El WAPE de test y monitoreo y las métricas de infraestructura se contrastaron con las evidencias identificadas en el documento. No se ejecutaron de nuevo las pruebas históricas ni se modificaron servicios o modelo.

## Matriz de cumplimiento

| Requerimiento | Evidencia consultada | Validación realizada | Resultado | Observación | Estado |
|---|---|---|---|---|---|
| Estructura de capítulos | Word v1.2.1 | Conteo de títulos y búsqueda de sección duplicada | 17 capítulos; sin sección complementaria duplicada | No equivale a revisión editorial completa | CUMPLE |
| Dataset y particiones | Métricas 09, 18 y 22; esquema | Contraste de conteos y aritmética | 101.040 → 101.280 → 99.360; 42 predictores | Disponibilidad temporal depende de supuestos | CUMPLE |
| Champion y desempeño | Manifiesto; métricas 26, 28, 29 y 56 | Comparación de valores y versión | Champion V2; test y monitoreo conservados | Evaluación retrospectiva | CUMPLE |
| Métricas y fórmula de sesgo | Funciones de monitoreo; notebook de entrenamiento | Contraste de fórmulas | Bias y WAPE usan suma de valores absolutos reales como denominador | La interpretación debe mantener los supuestos y denominadores | CUMPLE |
| Alertas y política | `summary.json` y `motor_alertas.csv` de ejecución corregida | Contraste de conteos y decisión | 19 alertas, 11 críticas, 8 advertencias; intensificar monitoreo | No se ejecuta reentrenamiento automático | CUMPLE |
| Infraestructura | Evidencias Docker y Kubernetes; métricas 35–40 | Contraste con resultados históricos | Balanceo y resiliencia documentados | Entorno local, escalamiento manual, sin garantía futura | CUMPLE |
| Pruebas automatizadas | `75_pruebas_integrales.xml` | Lectura de atributos y grupos de prueba | 54 exitosas, 0 fallos, 6,082 s | No es suite independiente de Streamlit | CUMPLE |
| Tablas y precisión | DOCX y CSV | Conteo de encabezados y búsqueda de valores | 20 tablas con encabezado repetible; WAPE a cuatro decimales | La legibilidad y unión real con fuentes requieren renderizado | CUMPLE PARCIALMENTE |
| Figuras y capturas | DOCX, capturas y figuras originales | Conteo y comparación de hashes incrustados | 29 imágenes diferentes, sin duplicados | Nueve figuras estadísticas, nueve diagramas y 11 capturas | CUMPLE PARCIALMENTE |
| Diagramas y arquitectura | Código FastAPI, loader, K8s, monitoreo y diagramas versionados | Contraste conceptual; revisión visual del diagrama principal | Nueve diagramas regenerados; carga inicial separada de inferencia | Los otros diagramas y su escala en Word no se revisaron en todas las páginas | CUMPLE PARCIALMENTE |
| Índices y paginación | XML Word | Conteo de tres campos TOC, 29 SEQ de figura y 20 SEQ de tabla | Campos configurados | No se pudieron actualizar ni comprobar números de página | PENDIENTE DE REVISIÓN HUMANA |
| Bibliografía | 13 referencias y fuentes web | Revisión de orden, autores, caracteres y fuentes accesibles | 13 referencias en orden; metadatos principales contrastados | ACM no accesible para Gama y Kaufman en esta sesión; Kaggle sin texto legible; revisar APA y enlaces | CUMPLE PARCIALMENTE |
| Redacción y rigor | 17 capítulos y evidencia primaria | Revisión de afirmaciones principales y búsquedas automáticas | Mantiene límites de causalidad, retrospectividad y entorno local | Búsquedas no demuestran ausencia de toda contradicción | PENDIENTE DE REVISIÓN HUMANA |
| Reproducibilidad | Generador, diagramas y salida separada | Comparación de XML y hashes de imágenes | XML e imágenes idénticos en el mismo entorno | No se probó un entorno limpio | CUMPLE PARCIALMENTE |
| Uso de IA | Declaración en el documento; prompts | Inspección de la declaración | Distingue asistencia documental y evidencias empíricas | Revisión humana definitiva no afirmada | CUMPLE |
| Revisión visual completa | Herramientas locales | Se comprobó disponibilidad; Word automatizado había dejado de responder y no se halló LibreOffice en rutas habituales | Sin renderizado completo ni número de páginas | Revisar todas las páginas manualmente | PENDIENTE DE REVISIÓN HUMANA |
| Integridad de fuentes | Historial Git y hashes documentales anteriores | Comparación de 123 archivos con hashes existentes | 123/123 coinciden; Git no muestra cambios versionados | No cubre todos los archivos no versionados | CUMPLE PARCIALMENTE |
| Privacidad y exclusiones | Inventario de cierre | Búsqueda limitada de patrones y tamaños, sin publicar valores | Sin coincidencias en archivos de texto examinados | No inspecciona todos los binarios ni garantiza ausencia de secretos | PENDIENTE DE REVISIÓN HUMANA |
| Entrenamiento y despliegue | Restricciones del encargo | No se ejecutaron acciones de entrenamiento ni despliegue | Sin cambios intencionales de servicios o modelo | No se ejecutaron pruebas destructivas | NO APLICABLE |

## Exclusiones recomendadas para un futuro commit documental

No se modificó `.gitignore`. Antes de preparar un commit, excluir o no seleccionar:

```gitignore
reports/informe_final/scripts/deps/
reports/informe_final/scripts/playwright_env/
**/__pycache__/
*.py[cod]
~$*
*.tmp
```

En esta copia, `scripts/deps/` contiene 436 archivos y 12.247.283 bytes de python-docx, lxml y dependencias; `scripts/playwright_env/` contiene 636 archivos y 103.329.640 bytes de Playwright, su driver y dependencias. `scripts/__pycache__/` contiene bytecode generado. También revisar antes de seleccionar los `resultados/reproduccion_*.docx`, `resultados/Informe_v*_prevalidacion*.docx`, `resultados/Informe_v1.2.1_revision_*.docx`, `fuentes_reproduccion_*.json`, `validacion_reproduccion_*.json`, hojas de contacto y scripts de verificación duplicados: son artefactos de trabajo, no necesariamente parte de la entrega documental. Preservar el Word definitivo, versiones previas, scripts de generación y auditoría, nueve diagramas versionados, fuentes, validaciones, capturas seleccionadas y prompts según la política de documentación.

La búsqueda limitada no encontró archivos mayores de 20 MiB fuera de las dependencias, archivos temporales o bloqueos visibles ni coincidencias de patrones básicos de claves privadas en los textos examinados. Esto no constituye una revisión completa de credenciales, binarios o capturas. Los perfiles de navegador, entornos virtuales, descargas de Chromium/Playwright y cachés se deben excluir si aparecen; no se eliminaron archivos.

## Actividades manuales pendientes

1. Abrir el documento en Word, usar Ctrl+A y F9 para actualizar los índices, confirmar la paginación y guardar una copia revisada según la política documental.
2. Exportar a PDF y revisar todas las páginas: separación de figuras y fuentes, tablas, anchos, cabeceras, páginas vacías, diagramas e índices. La estructura XML no demuestra por sí sola cómo paginará Word.
3. Revisar referencias APA 7, especialmente Gama y Kaufman en sus fuentes ACM y la página de Kaggle; confirmar correspondencia cita–referencia y cursivas.
4. Realizar la revisión académica, metodológica, comercial y de privacidad de contenido y capturas. No se asignó calificación institucional.
5. Reproducir en un entorno limpio si se requiere una validación independiente y seleccionar explícitamente los archivos a incorporar a Git.

Estado: documento v1.2.1 generado y verificado estructuralmente, preparado para revisión humana; no se afirma que la revisión visual, bibliográfica o académica definitiva haya concluido.
