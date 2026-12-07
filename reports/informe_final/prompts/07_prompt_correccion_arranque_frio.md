# Prompt: corrección del primer arranque en frío

Primera prueba real tras reiniciar Windows: ejecutar INICIAR_PROYECTO.bat sin iniciar Docker Desktop ni otros servicios. Conda, sales_mlops, Python 3.11.18, archivos y artefactos se detectaron; Docker falló al conectar con dockerDesktopLinuxEngine y el resumen quedó en NO.

Revisar runtime/inicio.log y scripts/iniciar_proyecto.ps1; detectar Docker Desktop cerrado, localizar y ejecutar su aplicación, distinguir aplicación y motor, esperar con docker info y gestionar errores y códigos nativos esperados. Permitir hasta 300 segundos configurables, esperar Kubernetes, continuar MLflow, FastAPI, Streamlit y Cloudflare y mostrar progreso.

No reinstalar Docker o Kubernetes; no eliminar recursos, datos, modelos o artefactos; no reentrenar ni modificar la aplicación; no hacer commits ni push. Actualizar documentación y registrar prueba, causa y corrección; conservar trazabilidad del prompt. Comprobar sintaxis y distinguir pruebas realizadas de pendientes. Objetivo: inicio completo por doble clic después de encender Windows.
