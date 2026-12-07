# Segunda prueba real de arranque en frío

Realizamos la segunda prueba real de arranque en frío después de reiniciar Windows. La corrección anterior fue exitosa: Docker Desktop y MLflow se iniciaron automáticamente. Sin embargo, la automatización falló durante la verificación de Kubernetes.

El registro muestra:

```text
23:26:04 [INFO] Kubernetes aun no esta listo: 0/3 pods listos.
23:26:22 [INFO] Kubernetes aun no esta listo: 3/3 pods listos.
23:26:27 [INFO] Kubernetes aun no esta listo: 0/3 pods listos.
23:26:32 [INFO] Kubernetes aun no esta listo: 0/3 pods listos.
23:26:36 [ERROR] Kubernetes no dispone de deployment, service, imagen y tres pods listos. No se aplicaran manifiestos automaticamente.
```

Resumen parcial: Docker=OK, Kubernetes=NO, replicas=0, MLflow=OK, API=NO, modelo=NO, Streamlit=NO, Cloudflare=NO.

## 1. Diagnóstico

Revisa runtime/inicio.log y scripts/iniciar_proyecto.ps1. Ejecuta las consultas necesarias, utilizando explícitamente el contexto docker-desktop:

- kubectl --context docker-desktop get nodes -o wide
- kubectl --context docker-desktop -n sales-intelligence get deployments
- kubectl --context docker-desktop -n sales-intelligence get pods -o wide
- kubectl --context docker-desktop -n sales-intelligence get services
- kubectl --context docker-desktop -n sales-intelligence get events --sort-by=.metadata.creationTimestamp
- kubectl --context docker-desktop -n sales-intelligence describe deployment sales-intelligence-api
- docker image inspect sales-intelligence-api:1.0.0

Revisa los logs de los pods si corresponde. Verifica también los endpoints /health y /model-info de FastAPI. Determina por qué el script llegó a detectar 3/3 pods listos, pero no declaró Kubernetes disponible y posteriormente volvió a reportar 0/3. Diferencia entre una falla real de Kubernetes y un error de interpretación de las respuestas por parte del script.

## 2. Corrección de la automatización

Una vez identificada la causa raíz:

- Verificar individualmente cada condición de disponibilidad.
- Mostrar el estado del nodo, deployment, service, imagen y pods.
- No utilizar un valor de 0 réplicas para representar errores de consulta.
- Capturar correctamente los códigos de salida y stderr de kubectl.
- Utilizar respuestas JSON de Kubernetes cuando corresponda.
- Verificar observedGeneration, readyReplicas y availableReplicas del deployment.
- Comprobar que las tres réplicas estén disponibles.
- Verificar el nombre, selector y puertos del service.
- Gestionar errores transitorios durante la recuperación de Kubernetes.
- Implementar un tiempo máximo configurable de espera de hasta 600 segundos para Kubernetes.
- Verificar la estabilidad mediante comprobaciones consecutivas.
- Mostrar exactamente qué condición está impidiendo continuar.
- Conservar el orden correcto de inicio de MLflow y recuperación de FastAPI.
- Continuar con Streamlit y Cloudflare únicamente cuando se cumplan las condiciones necesarias.

No limitarse a incrementar el tiempo de espera. Identificar y corregir la causa raíz.

## 3. Validaciones

Aprovecha que Docker Desktop y MLflow actualmente están funcionando para realizar comprobaciones reales de Kubernetes y FastAPI. Prueba la lógica corregida de verificación sin detener los servicios existentes. Comprueba también que la automatización pueda retomar un inicio incompleto sin duplicar procesos ni perder el registro de los procesos administrados.

## 4. Restricciones

- No reinstalar Docker Desktop ni Kubernetes.
- No eliminar pods, deployments, services, namespaces ni imágenes.
- No aplicar manifiestos sin autorización.
- No reentrenar el modelo.
- No modificar FastAPI ni Streamlit.
- No modificar el modelo Champion V2.
- No eliminar datos ni artefactos.
- No realizar commits ni push.
- No reiniciar Windows.

## 5. Trazabilidad

Guardar este prompt en reports/informe_final/prompts/08_prompt_correccion_recuperacion_kubernetes.md. Actualizar scripts/README_automatizacion.md y reports/informe_final/resultados/06_resultado_automatizacion_inicio_cierre.md. Documentar la segunda prueba de arranque, los resultados reales del diagnóstico, la causa raíz, las correcciones realizadas y las validaciones pendientes. El objetivo final sigue siendo iniciar toda la plataforma mediante un único doble clic en INICIAR_PROYECTO.bat.
