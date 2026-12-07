# Automatización de inicio y cierre

Estos scripts inician o detienen de forma selectiva Sales Intelligence MLOps en Windows. No cambian el código de la aplicación, el modelo, los manifiestos ni la política de monitoreo. No configuran inicio automático de Windows.

## Inicio mediante doble clic

1. Haga doble clic en `INICIAR_PROYECTO.bat` en la raíz del repositorio.
2. Espere a que se comprueben el entorno `sales_mlops`, Docker Desktop, MLflow, Kubernetes, el Champion V2 y Streamlit. El programa abre `http://localhost:8501` cuando Streamlit responde.
3. Si no hay un túnel existente para Streamlit, inicia un túnel rápido, busca su URL en los logs, intenta comprobarla por HTTPS y copiarla al portapapeles. Comparta únicamente esa URL HTTPS con el profesor cuando la verificación termine correctamente.

El enlace `trycloudflare.com` es temporal y puede cambiar cada vez que se inicia un túnel nuevo. El túnel rápido no incluye autenticación por defecto: cualquier persona con el enlace puede intentar acceder a la plataforma. Compártalo solo con quien corresponda y cierre el túnel administrado cuando deje de necesitarlo. El túnel se dirige exclusivamente a `127.0.0.1:8501`; el script no publica directamente MLflow ni FastAPI. MLflow conserva la configuración del proyecto con `--host 0.0.0.0`, por lo que su exposición en la red local depende de la configuración y el firewall del equipo.

### Si ya hay servicios activos

No se crean duplicados cuando MLflow o Streamlit responden. Si hay un `cloudflared` externo que apunta a `127.0.0.1:8501`, tampoco se inicia otro ni se detiene el existente. Si su URL no está registrada por esta automatización, el script no puede recuperarla de forma fiable: revise la consola donde se inició ese túnel. En ese caso no declara disponibilidad pública comprobada. Un enlace proporcionado manualmente puede responder por HTTPS, pero el script tampoco puede demostrar que corresponda a ese proceso externo:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/iniciar_proyecto.ps1 -ExistingPublicUrl "https://SU-ENLACE.trycloudflare.com"
```

El programa muestra esa limitación y devuelve estado incompleto en vez de afirmar que el enlace está asociado al proyecto. Después de reiniciar Windows, si ya no existe el túnel externo, el inicio normal podrá crear y administrar uno nuevo.

## Detención mediante doble clic

Haga doble clic en `DETENER_PROYECTO.bat`. Se intentan detener, en orden, el túnel, Streamlit y MLflow **solo si fueron iniciados por esta automatización**. Se verifica PID, instante de creación, ejecutable, raíz de proyecto y comando; los descendientes de un proceso propio también se verifican antes de detenerlos. Un proceso previo o cuya identidad no pueda comprobarse permanece activo. Si un túnel administrado se detiene, su enlace deja de funcionar. Docker Desktop, Kubernetes, pods, imágenes, datos y modelos no se detienen ni eliminan por defecto.

## Diagnóstico y registros

Desde la raíz:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/iniciar_proyecto.ps1 -SoloDiagnostico
```

El diagnóstico no inicia ni detiene servicios ni abre el navegador. Consulta Docker, Kubernetes y los endpoints locales; detecta el túnel existente. Los tiempos máximos de espera del inicio pueden ajustarse con `-DockerTimeoutSeconds`, `-KubernetesTimeoutSeconds`, `-ServiceTimeoutSeconds` y `-TunnelTimeoutSeconds`.

`runtime/` contiene logs, estado, bloqueo contra ejecuciones simultáneas, registros de PID administrados y, cuando corresponde, la URL temporal. La carpeta está ignorada por Git. No comparta sus logs sin revisarlos: pueden contener rutas locales y el enlace público. Si un registro previo existe pero su PID sigue activo y no se puede verificar la identidad, el inicio se detiene por seguridad; revise el proceso y el registro antes de intervenir manualmente.

Si Docker o Kubernetes no responden, espere a que Docker Desktop termine de iniciar y compruebe que Kubernetes está habilitado. Si faltan el deployment, service, imagen o tres pods listos, el script informa el error y no aplica manifiestos: esa recuperación requiere autorización específica. Si falta la base `mlflow.db`, los artefactos originales, los Parquet o la evidencia de monitoreo, restáurelos antes de iniciar; el script no crea una base vacía ni reentrena. Un puerto 5000 u 8501 ocupado por otro proceso bloquea el inicio del servicio correspondiente. Ante errores Cloudflare o 429, revise `runtime/cloudflared.stderr.log` y espere antes de reintentar; no hay reintentos ilimitados.

## Validación realizada y pendiente

Se verificaron la sintaxis PowerShell, rutas BAT, resolución de URL, rechazo de identidades ajenas y bloqueo de operaciones simultáneas. El diagnóstico confirmó servicios y Champion V2 existentes sin reiniciarlos. Una prueba creó y detuvo exclusivamente un proceso auxiliar temporal, no un servicio de la plataforma. Las pruebas reales posteriores se describen al final de este documento.

## Primera prueba real de arranque en frío y corrección

El 6 de diciembre de 2026, tras reiniciar Windows y ejecutar el BAT sin iniciar servicios manualmente, se verificaron Conda, Python y los artefactos, pero el inicio terminó al consultar Docker: la tubería `dockerDesktopLinuxEngine` no existía todavía. El registro `runtime/inicio.log` muestra el error y un resumen parcial con todos los servicios en NO. La causa en el script fue que la primera llamada nativa a Docker escribía en stderr mientras `$ErrorActionPreference` era `Stop`; PowerShell interrumpió la ejecución antes de comprobar `$LASTEXITCODE` y llegar a la rama de inicio y espera. La falta de la tubería indica que el motor no estaba disponible; por sí sola no demuestra si la ventana de Docker Desktop estaba abierta.

La corrección comprueba el motor con `docker info`, trata el fallo de conexión como esperado durante la espera y comprueba su código de salida. Si la aplicación no está ejecutándose, busca el ejecutable en PATH y rutas habituales de usuario y Program Files y la inicia; si ya está abierta, espera sin duplicarla. La espera informa el progreso y tiene un máximo configurable de 1 a 300 segundos (300 por defecto). Las consultas de Kubernetes también toleran errores nativos transitorios y muestran progreso mientras esperan los recursos existentes. La secuencia posterior conserva MLflow, Kubernetes/API, Streamlit y Cloudflare.

Ejemplo de límite diferente: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/iniciar_proyecto.ps1 -DockerTimeoutSeconds 240`. `-SoloDiagnostico` no inicia Docker ni espera su arranque.

La prueba en frío descrita falló con la versión anterior. La corrección requiere una nueva prueba real después de reiniciar Windows para confirmar el inicio completo y el enlace público; no debe considerarse validada de extremo a extremo hasta entonces.

## Segunda prueba en frío y recuperación de Kubernetes

El 6 de diciembre de 2026 Docker y MLflow arrancaron, pero el intento agotó 180 segundos esperando Kubernetes. El log mostró 3/3 y después 0/3 sin registrar la condición incumplida. Tras el reinicio, los eventos muestran recreación de sandbox y fallos transitorios de startup probe por conexión rechazada; posteriormente nodo Ready, deployment 3/3, tres pods Running/Ready, service NodePort 8000:30080 e imagen local presentes. /health y /model-info confirmaron Champion V2. Estos eventos prueban recuperación transitoria, no una caída posterior de las tres réplicas.

La causa verificable del diagnóstico incorrecto es que la función anterior descartaba stderr y devolvía null ante error o JSON inválido, y el bucle convertía una consulta fallida de pods en 0. Tampoco explicaba cuál de las demás condiciones impedía aceptar 3/3; los registros disponibles no permiten identificar esa condición concreta ni demostrar el motivo de las lecturas posteriores. No se atribuye una causa específica no registrada.

La nueva comprobación registra errores y códigos, distingue réplicas desconocidas, consulta nodo, deployment, service y pods como JSON, valida generation observada, réplicas deseadas/listas/disponibles, selector y puertos, imagen del deployment e imagen local, y exige dos lecturas satisfactorias. El límite configurable `-KubernetesTimeoutSeconds` admite 1 a 600 segundos (600 por defecto). Sigue primero MLflow y después Kubernetes/API, Streamlit y Cloudflare; no aplica manifiestos. Cada consulta individual puede prolongar ligeramente el plazo total por su propio timeout.

Validación real: diagnóstico con dos lecturas 3/3, API y Champion correctos; detectó Streamlit detenido sin iniciarlo. La reanudación normal reutilizó MLflow, confirmó las dos lecturas, arrancó Streamlit y un túnel administrado y terminó con todos los estados OK y HTTPS comprobado. En ese momento quedaban pendientes estas pruebas; los resultados posteriores se describen al final. No se reinició Windows ni se modificaron recursos Kubernetes durante esta corrección.

Una segunda ejecución de diagnóstico confirmó que MLflow y Streamlit ya respondían y conservó el túnel administrado; los hashes de los tres registros de proceso fueron iguales antes y después. El resumen volvió a indicar todos los componentes OK.

## Validación final del 6 de diciembre de 2026

Los registros locales muestran la detención selectiva iniciada a las 23:36:28: Cloudflare a las 23:36:29, Streamlit a las 23:36:30 y MLflow a las 23:36:32. El registro indica que Docker Desktop y Kubernetes permanecieron activos y no registra eliminación de recursos o artefactos.

Tras el reinicio de Windows comunicado por el usuario, el arranque registró 0/3 pods listos a las 23:42:22, 1/3 a las 23:42:34 y 3/3 a las 23:43:00. A las 23:43:05 confirmó una segunda lectura 3/3, API y Champion V2. A las 23:43:24 registró la comprobación de la plataforma y el enlace público, su copia al portapapeles y el resumen completo OK. El reinicio de Windows procede del relato del usuario; el log confirma la secuencia de arranque. La URL temporal y los registros permanecen en `runtime/`, excluido de Git.

Se simularon sin afectar servicios: fallo y recuperación del motor Docker; error de kubectl, JSON inválido y recuperación; dos fallos HTTPS seguidos de éxito; y respuesta 429 con interrupción en el primer intento. También pasaron las pruebas existentes de identidad, URL y bloqueo. Una primera ejecución del simulador HTTP falló por la firma del sustituto; se corrigió y la ejecución posterior pasó. Las simulaciones ejercitan funciones aisladas con respuestas sustituidas: no prueban fallos reales de red, Docker o Kubernetes ni todo el flujo bajo fallo.