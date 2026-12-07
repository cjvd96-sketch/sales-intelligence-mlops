# OBTENCIÓN AUTOMATIZADA DE EVIDENCIAS VISUALES

## Objetivo

Obtener capturas reales y de alta resolución de la plataforma Sales Intelligence MLOps v1.0.0 para incorporarlas posteriormente al informe científico.

## Herramientas

Investigar la disponibilidad local de:

- Playwright.
- Chromium.
- Microsoft Edge.
- Google Chrome.
- Selenium.

Priorizar Playwright con un navegador disponible en el equipo.

Si las dependencias no están instaladas, solicitar autorización para instalarlas en un entorno aislado dentro de reports/informe_final/.

No modificar las dependencias originales del proyecto.

## Servicios disponibles

- Streamlit: http://localhost:8501
- MLflow: http://127.0.0.1:5000
- Swagger: http://127.0.0.1:30080/docs

Comprobar disponibilidad antes de realizar las capturas.

## Capturas obligatorias de Streamlit

Obtener evidencias reales de las siguientes páginas:

1. Resumen ejecutivo.
2. Análisis de ventas.
3. Predicción de ventas.
4. Data Drift.
5. Concept Drift.
6. Alertas comerciales.
7. Infraestructura MLOps.

Utilizar una resolución de escritorio de aproximadamente 1920 × 1080 píxeles.

Cuando una página contenga información que exceda la altura de la pantalla, obtener capturas adicionales de las secciones relevantes.

Priorizar legibilidad, calidad visual y contenido completo.

## Evidencias complementarias

Si técnicamente es posible, obtener también capturas de:

- MLflow Experiment Tracking.
- MLflow Model Registry.
- Modelo Champion V2.
- Comparación de experimentos.
- Ejecuciones de monitoreo.
- Documentación Swagger.

## Archivos de salida

Guardar todas las imágenes dentro de:

reports/informe_final/capturas/

Utilizar nombres descriptivos y numerados.

Crear un script reproducible de captura:

reports/informe_final/scripts/capturar_plataforma.py

Crear el registro de ejecución:

reports/informe_final/resultados/02_resultado_capturas.md

Crear un inventario de las capturas generadas:

reports/informe_final/resultados/inventario_capturas.json

## Restricciones

- No modificar el código fuente.
- No reiniciar servicios.
- No modificar el modelo.
- No modificar Kubernetes.
- No ejecutar pruebas destructivas.
- No inventar imágenes.
- No generar capturas ficticias.
- No modificar todavía el informe Word.
- No realizar commits ni push.

Si no es posible automatizar las capturas, documentar las alternativas investigadas, los errores encontrados y la causa concreta de la limitación.

No abandonar la tarea únicamente porque inicialmente no exista una herramienta de automatización instalada. Evaluar las alternativas disponibles y solicitar autorización cuando sea necesario.

## Entrega

Ejecutar efectivamente la captura de evidencias.

Informar cuántas imágenes fueron obtenidas, qué módulos fueron documentados, qué herramientas se utilizaron y qué limitaciones permanecen pendientes.