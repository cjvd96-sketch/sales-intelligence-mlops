# Resultado de automatización de inicio y cierre

Fecha de validación: 6 de diciembre de 2026, America/La_Paz. Prompt: `reports/informe_final/prompts/06_prompt_automatizacion_inicio_cierre.md`.

## Archivos y configuración

Se crearon `INICIAR_PROYECTO.bat`, `DETENER_PROYECTO.bat`, `scripts/iniciar_proyecto.ps1`, `scripts/detener_proyecto.ps1`, `scripts/comun_proyecto.ps1`, `scripts/probar_automatizacion.ps1`, `scripts/probar_proceso_aislado.ps1` y `scripts/README_automatizacion.md`. Se agregó `/runtime/` a `.gitignore` para excluir estado, logs y enlaces locales. No se modificaron el código de la aplicación, el modelo, los manifiestos Kubernetes ni el informe.

Se verificaron las ubicaciones reales de Conda y Python `sales_mlops` (Python 3.11.18), Docker Desktop y sus binarios en la instalación local de usuario, y `cloudflared.exe` en Program Files (x86). El inicio utiliza rutas relativas para el proyecto y búsqueda de ejecutables con alternativas; añade los directorios del entorno Conda solo a su proceso. MLflow usa la base `sqlite:///mlflow.db` y `./mlartifacts` desde la raíz, el host y los allowed-hosts existentes. Streamlit se ejecuta desde `frontend/` para conservar su configuración original. Kubernetes se consulta con `--context docker-desktop` sin cambiar el contexto global.

## Validaciones realizadas

- Análisis sintáctico PowerShell: cinco scripts sin errores.
- Diagnóstico real en modo `-SoloDiagnostico`: Docker, MLflow, registro Champion V2, Kubernetes con tres pods Running/Ready, API en 30080 y Streamlit en 8501 respondieron.
- Validación de existencia de la base SQLite, descriptor y artefacto del Champion, cuatro Parquet procesados, configuración y predicciones del monitoreo.
- MLflow existente, Streamlit existente y túnel existente fueron detectados sin iniciar duplicados. La API identificó `sales_forecast_model`, versión 2, alias `champion` y el run esperado.
- Pruebas no destructivas de extracción de URL, rechazo de dominio con sufijo ajeno, validación de PID/fecha/ejecutable/comando, rechazo de raíz incorrecta y bloqueo contra operaciones simultáneas.
- Un proceso auxiliar temporal fue creado, identificado y detenido para comprobar el ciclo de vida selectivo. No era MLflow, Streamlit ni Cloudflare.
- Comprobación de que `runtime/estado.json` queda ignorado por Git; endpoints originales siguieron respondiendo después de las pruebas.

## Utilización y limitaciones

Para el inicio use doble clic en `INICIAR_PROYECTO.bat`; para detener únicamente servicios iniciados por la automatización, doble clic en `DETENER_PROYECTO.bat`. El enlace público temporal se muestra y copia cuando un túnel administrado nuevo anuncia una URL y esta responde; compártalo con el profesor solo después de la comprobación. El enlace cambia al reiniciar el túnel y el túnel rápido no incluye autenticación por defecto.

Durante la implementación ya existía un proceso cloudflared externo apuntando a Streamlit. No fue detenido ni reemplazado. Su URL no pudo recuperarse de forma fiable desde los registros de la automatización; el usuario puede consultarla en la consola original. Un enlace externo proporcionado por parámetro puede comprobarse por HTTPS, pero su asociación con el proceso no se demuestra y el estado se mantiene incompleto. Ningún servicio preexistente será detenido por el BAT de cierre.

En esa etapa quedaban pendientes las pruebas completas; sus resultados posteriores figuran al final. No se probaron fallos reales de red ni respuesta 429; el manejo está implementado con límites, pero no se afirma validación integral de esos escenarios. El diagnóstico HTTP de Streamlit comprueba su endpoint de salud y no prueba por sí solo la identidad del contenido de una instancia preexistente.

No se detuvieron ni reiniciaron los servicios existentes, no se reentrenó el modelo, no se aplicaron manifiestos ni se hicieron commits o push. Las pruebas y archivos locales de ejecución están bajo `runtime/`, ignorado por Git.

## Primera prueba real en frío y corrección posterior

Prompt: `reports/informe_final/prompts/07_prompt_correccion_arranque_frio.md`. El 6 de diciembre de 2026, después de reiniciar Windows, el BAT detectó el entorno y los artefactos, pero terminó en la primera consulta a Docker con la tubería del motor Linux inexistente y resumen parcial en NO. Con `ErrorActionPreference=Stop`, el stderr del comando nativo provocó una excepción antes de evaluar su código de salida y ejecutar la rama que inicia Docker Desktop. El registro demuestra que el motor no respondía, no el estado de la ventana de la aplicación.

Se corrigió la consulta para tolerar errores esperados y evaluar el código de `docker info`, iniciar la aplicación si no está abierta y esperar el motor hasta 300 segundos configurables, con progreso. También se toleran errores transitorios de kubectl durante la espera de los recursos y se informa el progreso. No se reinstalaron componentes ni se eliminaron recursos o artefactos. La nueva prueba real desde frío y la verificación integral del túnel quedan pendientes; la prueba fallida no demuestra que la corrección funcione de extremo a extremo.

Validación de la corrección: análisis sintáctico de `iniciar_proyecto.ps1` con el parser de PowerShell, sin errores. Se ejecutó la función de comprobación del motor con un comando simulado que escribió en stderr y devolvió 1, y luego con salida correcta y código 0: ambos resultados se reconocieron sin interrumpir PowerShell. Una primera simulación con `cmd.exe` directamente no fue válida porque devolvió 0; se sustituyó por comandos simulados con códigos explícitos. No se ejecutó el BAT ni se reinició Windows durante esta corrección.

## Segunda prueba real en frío y corrección de recuperación

Prompt: `reports/informe_final/prompts/08_prompt_correccion_recuperacion_kubernetes.md`. El 6 de diciembre Docker y MLflow arrancaron automáticamente, pero Kubernetes no fue declarado disponible al agotarse 180 segundos; se registró 3/3 seguido de 0/3 sin identificar la condición fallida.

Consultas reales con contexto docker-desktop: nodo Ready, deployment 3/3 actualizado y disponible, tres pods Running/Ready (un reinicio cada uno), service NodePort 8000:30080, imagen sales-intelligence-api:1.0.0 presente. Eventos: SandboxChanged y fallos temporales de startup probe por conexión rechazada durante la recuperación, seguidos de arranque. FastAPI /health respondió healthy y /model-info confirmó Champion V2 y run 00016d1f1da7435a89744852b998a031. No se observó falla actual que justificara intervenir en los pods.

El código anterior descartaba stderr y errores de kubectl, devolvía null ante consulta fallida o JSON inválido y presentaba esa ausencia como 0 pods; además el mensaje 3/3 no identificaba la condición adicional fallida. La evidencia demuestra este defecto de observabilidad e interpretación, pero no permite determinar retrospectivamente si el 0 posterior fue un error de consulta o un cambio real, ni cuál de las condiciones faltaba cuando se vio 3/3.

Se verifica cada recurso, generation observada, réplicas deseadas/listas/disponibles, imagen local y del deployment, nombre, selector y puertos del service, nodo Ready y pods. Los errores conservan código y stderr, y el estado de réplicas desconocido no se presenta como cero. Se exigen dos comprobaciones consecutivas y se permite configurar 1–600 segundos (600 por defecto). Se mantiene el orden MLflow, Kubernetes/API, Streamlit y Cloudflare.

Validación: dos lecturas reales consecutivas 3/3 y API correcta; el diagnóstico se detuvo al encontrar Streamlit inactivo sin iniciarlo. A continuación el inicio normal reutilizó MLflow y arrancó Streamlit y Cloudflare, con HTTPS comprobado y resumen final completo OK. En ese momento quedaban pendientes estas pruebas; sus resultados posteriores figuran al final. No se eliminaron recursos, aplicaron manifiestos, alteraron modelos ni reinició Windows.

Una segunda ejecución diagnóstica reutilizó MLflow y Streamlit y conservó el túnel administrado; los hashes de los registros de MLflow, Streamlit y cloudflared coincidieron antes y después, con resumen completo OK.

## Validación final del 6 de diciembre de 2026

Los registros locales muestran la detención selectiva iniciada a las 23:36:28: Cloudflare a las 23:36:29, Streamlit a las 23:36:30 y MLflow a las 23:36:32. El registro indica que Docker Desktop y Kubernetes permanecieron activos y no registra eliminación de recursos o artefactos.

Tras el reinicio de Windows comunicado por el usuario, el arranque registró 0/3 pods listos a las 23:42:22, 1/3 a las 23:42:34 y 3/3 a las 23:43:00. A las 23:43:05 confirmó una segunda lectura 3/3, API y Champion V2. A las 23:43:24 registró la comprobación de la plataforma y el enlace público, su copia al portapapeles y el resumen completo OK. El reinicio de Windows procede del relato del usuario; el log confirma la secuencia de arranque. La URL temporal y los registros permanecen en `runtime/`, excluido de Git.

Se simularon sin afectar servicios: fallo y recuperación del motor Docker; error de kubectl, JSON inválido y recuperación; dos fallos HTTPS seguidos de éxito; y respuesta 429 con interrupción en el primer intento. También pasaron las pruebas existentes de identidad, URL y bloqueo. Una primera ejecución del simulador HTTP falló por la firma del sustituto; se corrigió y la ejecución posterior pasó. Las simulaciones ejercitan funciones aisladas con respuestas sustituidas: no prueban fallos reales de red, Docker o Kubernetes ni todo el flujo bajo fallo.