# AUTOMATIZACIÓN DEL INICIO Y CIERRE DE SALES INTELLIGENCE MLOPS

## 1. Objetivo

Implementar un mecanismo automatizado de inicio y detención de la plataforma Sales Intelligence MLOps en Windows.

El usuario debe poder encender su computadora y ejecutar un archivo mediante doble clic para habilitar la plataforma pública, sin tener que recordar los comandos manuales.

## 2. Entorno actual

Verificar las configuraciones reales del equipo y del repositorio.

- Sistema operativo: Windows.
- Entorno de desarrollo: Visual Studio Code.
- Terminal: PowerShell.
- Entorno Conda: sales_mlops.
- Python: 3.11.18.
- Docker Desktop.
- Kubernetes.
- Contexto Kubernetes: docker-desktop.
- Namespace: sales-intelligence.
- Deployment: sales-intelligence-api.
- Service: sales-intelligence-service.
- Réplicas esperadas: 3.
- Imagen Docker: sales-intelligence-api:1.0.0.
- Modelo: sales_forecast_model.
- Versión del modelo: 2.
- Alias: champion.
- MLflow: http://127.0.0.1:5000.
- FastAPI: http://127.0.0.1:30080.
- Streamlit: http://localhost:8501.
- Cloudflare Tunnel instalado mediante winget.

Verificar la ubicación efectiva de los ejecutables, el entorno Conda y los comandos utilizados anteriormente.

No asumir rutas que no hayan sido comprobadas.

## 3. Archivos que deben generarse

En la raíz del repositorio:

- INICIAR_PROYECTO.bat
- DETENER_PROYECTO.bat

Dentro de scripts/:

- iniciar_proyecto.ps1
- detener_proyecto.ps1
- README.md, o documentación específica sin sobrescribir documentación existente.

Los archivos BAT deben ejecutar los scripts PowerShell correspondientes mediante doble clic.

Utilizar rutas relativas a la raíz del repositorio cuando sea posible.

## 4. Automatización del inicio

Implementar la siguiente secuencia:

### Etapa 1. Verificaciones iniciales

- Identificar la raíz del proyecto.
- Localizar Conda y el entorno sales_mlops.
- Verificar Python.
- Verificar Docker Desktop.
- Verificar kubectl.
- Verificar cloudflared.
- Verificar la existencia de los datos y artefactos necesarios.
- Detectar servicios que ya estén funcionando.
- Evitar procesos duplicados.

### Etapa 2. Docker Desktop

- Iniciar Docker Desktop si no está ejecutándose.
- Comprobar que el motor Docker responda.
- Esperar mediante verificaciones periódicas con un límite de tiempo configurable.
- Mostrar errores comprensibles si Docker no está disponible.

### Etapa 3. MLflow

Iniciar el servidor utilizando la configuración existente del proyecto.

Conservar:

- Base SQLite original.
- Artefactos originales.
- Configuración de acceso requerida por Kubernetes.
- Puerto 5000.
- Modelo Champion V2.

No crear una nueva base de datos por ejecutar MLflow desde un directorio incorrecto.

Verificar que el servicio responda correctamente.

### Etapa 4. Kubernetes

- Utilizar explícitamente el contexto docker-desktop.
- Verificar que Kubernetes esté disponible.
- Verificar el namespace sales-intelligence.
- Verificar el Deployment y Service existentes.
- Comprobar las tres réplicas disponibles.
- Verificar que los pods estén Running y Ready.
- Consultar el endpoint /health.
- Consultar el endpoint /model-info.
- Confirmar que el modelo disponible corresponde a la versión 2.

No cambiar automáticamente el contexto global de Kubernetes.

No eliminar pods, namespaces, deployments ni imágenes.

Si faltan recursos, informar el problema. Solo recuperar recursos mediante manifiestos originales cuando sea necesario y con autorización expresa del usuario.

### Etapa 5. Streamlit

- Iniciar Streamlit utilizando el entorno sales_mlops.
- Utilizar las configuraciones originales del frontend.
- Mantener el puerto 8501.
- Evitar instancias duplicadas.
- Verificar el estado HTTP de la aplicación.
- Abrir el navegador local cuando el servicio esté operativo.

### Etapa 6. Cloudflare Tunnel

Ejecutar el equivalente a:

cloudflared tunnel --url http://127.0.0.1:8501

- Capturar la salida del proceso.
- Identificar dinámicamente la URL HTTPS trycloudflare.com.
- Verificar la disponibilidad del túnel.
- Mostrar claramente el enlace generado.
- Copiar el enlace al portapapeles cuando sea posible.
- Guardar la URL en un archivo local de ejecución.
- Informar que el enlace cambia al reiniciar el túnel.
- Gestionar errores de conectividad y códigos 429 sin realizar reintentos ilimitados.

Exponer exclusivamente Streamlit.

No publicar directamente MLflow, FastAPI ni Kubernetes.

No desactivar mecanismos de seguridad de Streamlit.

Advertir que el túnel rápido es temporal y no dispone de autenticación por defecto.

### Etapa 7. Resultado final

Mostrar un resumen de disponibilidad:

- Docker Desktop.
- Kubernetes.
- MLflow.
- FastAPI.
- Modelo Champion V2.
- Réplicas disponibles.
- Streamlit.
- Cloudflare.
- URL local.
- URL pública.

No indicar que la plataforma está disponible si alguna comprobación necesaria ha fallado.

## 5. Automatización de la detención

El archivo DETENER_PROYECTO.bat debe permitir detener ordenadamente los servicios iniciados por nuestra automatización.

Orden recomendado:

1. Cloudflare Tunnel.
2. Streamlit.
3. MLflow.

Registrar los identificadores de procesos iniciados y comprobar su identidad antes de detenerlos.

No utilizar taskkill global contra todos los procesos Python, Docker o PowerShell.

No detener procesos ajenos al proyecto.

Si un servicio ya estaba ejecutándose antes del inicio automatizado, no detenerlo automáticamente.

No eliminar contenedores, pods, deployments, imágenes, datos ni artefactos.

No detener Docker Desktop ni Kubernetes por defecto, porque podrían estar siendo utilizados por otros proyectos.

Informar que el enlace público dejará de estar disponible después de detener Cloudflare.

## 6. Registros locales

Crear una carpeta runtime/ para almacenar:

- Logs de inicio.
- Logs de detención.
- Identificadores de procesos administrados.
- Estado de los servicios.
- URL pública de la sesión.
- Fecha y hora de ejecución.

Agregar /runtime/ al archivo .gitignore.

No subir enlaces temporales, logs locales ni información privada a GitHub.

## 7. Seguridad y restricciones

- No reentrenar modelos.
- No reprocesar los datasets.
- No modificar el código del frontend.
- No modificar el código de FastAPI.
- No alterar la política de monitoreo.
- No modificar las versiones registradas en MLflow.
- No sobrescribir el informe científico.
- No reconstruir imágenes Docker innecesariamente.
- No modificar etiquetas existentes de Git.
- No configurar el inicio automático con Windows.
- No modificar permanentemente las políticas de seguridad de PowerShell.
- No exponer credenciales.
- No realizar commits ni push.

## 8. Validación

Comprobar:

- Sintaxis de los scripts PowerShell.
- Rutas de los archivos BAT.
- Detección de los ejecutables.
- Detección de servicios existentes.
- Prevención de procesos duplicados.
- Manejo de errores.
- Identificación del entorno Conda.
- Verificación de FastAPI y Champion V2.
- Extracción del enlace de Cloudflare.
- Seguridad del procedimiento de detención.

Actualmente los servicios pueden encontrarse activos.

No detenerlos ni reiniciar el equipo para probar los scripts sin autorización.

Diferenciar las comprobaciones efectivamente realizadas de aquellas pendientes de una prueba completa después de reiniciar Windows.

## 9. Documentación

Guardar el resultado de la implementación en:

reports/informe_final/resultados/06_resultado_automatizacion_inicio_cierre.md

Documentar:

- Archivos generados.
- Configuraciones utilizadas.
- Procedimiento de inicio.
- Procedimiento de detención.
- Validaciones realizadas.
- Limitaciones.
- Manejo de errores.
- Instrucciones para compartir el nuevo enlace público con el profesor.

## 10. Entrega

Crear efectivamente los archivos BAT y PowerShell.

No limitarse a presentar recomendaciones o ejemplos.

El objetivo final es que el usuario pueda habilitar la plataforma Sales Intelligence MLOps mediante doble clic, sin volver a ejecutar manualmente todos los comandos utilizados durante el desarrollo.

Conservar intacta la versión técnica original v1.0.0 y el informe científico v1.2.1.