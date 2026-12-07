# Documentación científica de Sales Intelligence MLOps

Esta carpeta documenta el software v1.0.0 (commit 40cf74e) y el modelo `sales_forecast_model`, Champion versión 2. El informe y el software se versionan de forma independiente. Las versiones documentales conservadas son: preliminar 1.0.0, ampliada 1.1.0 y consolidada 1.2.0. Los prompts originales se encuentran en `prompts/`.

## Archivos

- `documentos/Informe_Cientifico_Final_v1.0.0.docx`, `Informe_Cientifico_Final_v1.1.0.docx` e `Informe_Cientifico_Final_v1.2.0.docx`.
- `scripts/generar_informe_v1.2.0.py`: generador de la versión consolidada; los generadores anteriores se conservan.
- `contenido/`: bloques intermedios empleados en el ensamblaje; el generador final contiene el texto consolidado y es el punto de entrada de reproducción.
- `capturas/`: evidencias reales, con inventario y procedimiento en `resultados/inventario_capturas.json` y `02_resultado_capturas.md`.
- `diagramas/`: nueve diagramas conceptuales basados en el proyecto.
- `resultados/05_resultado_consolidacion.md`, `fuentes_informe_v1.2.0.json` y `validacion_informe_v1.2.0.json`: procedencia y estado de validación.

## Reproducción

Se requiere Python 3.11, python-docx 1.2.0 y las fuentes originales, figuras, diagramas y capturas de esta copia del proyecto. Desde la raíz, ejecutar `python reports/informe_final/scripts/generar_informe_v1.2.0.py`. El script no sobrescribe el documento existente: preservar o mover previamente esa versión si se desea generar otra copia. El script utiliza la dependencia aislada de `scripts/deps/` cuando está disponible; puede instalarse por separado con `python -m pip install -r reports/informe_final/scripts/requirements-informe.txt`. En este equipo los permisos heredados de esa instalación requirieron ejecutar el generador fuera del sandbox. La generación del documento no reentrena modelos ni inicia servicios.

Los índices y campos de figura y tabla deben actualizarse en Word con Ctrl+A y F9 y comprobarse visualmente. Se verificó integridad del paquete, unicidad de imágenes, capítulos y resultados principales, y se reprodujo un XML de documento idéntico en una salida separada usando el entorno local. No se ha reproducido en entorno limpio ni renderizado y revisado visualmente página por página. La revisión académica humana, la comprobación completa de referencias y la aprobación final siguen pendientes.

La elaboración documental fue asistida por Codex (OpenAI); los resultados empíricos proceden de las fuentes originales. Nuevas revisiones deben conservar las versiones previas, registrar cambios y actualizar su identificador documental.

## Auditoría final v1.2.1

La versión auditada es `documentos/Informe_Cientifico_Final_v1.2.1.docx`. Se conservan v1.0.0, v1.1.0 y v1.2.0. El generador es `scripts/generar_informe_v1.2.1.py` y crea los diagramas conceptuales versionados con `scripts/generar_diagramas_v1.2.1.py`; utiliza las fuentes, figuras y capturas originales disponibles en esta copia. Las dependencias documentales se enumeran en `scripts/requirements-informe-v1.2.1.txt`. Para reproducir, instalar esas dependencias en un entorno aislado y ejecutar el generador desde la raíz; no sobrescribe el Word ya existente. El script regenera los diagramas de la propia versión 1.2.1 y conserva los anteriores.

La matriz de cumplimiento, limitaciones y tareas manuales está en `resultados/04_resultado_validacion_final.md`; las fuentes, validación e inventario de exclusiones están en los JSON específicos v1.2.1. El XML y las imágenes se reprodujeron en el entorno local; los índices no han sido actualizados y no se ha revisado visualmente el documento página por página. La revisión académica y de privacidad sigue pendiente.

Para el eventual commit documental no incluir `scripts/deps/`, `scripts/playwright_env/`, `__pycache__/`, archivos de bloqueo o temporales, ni seleccionar automáticamente las copias de reproducción o revisión. Consultar el inventario de cierre antes de elegir archivos. No se modificó `.gitignore`.
