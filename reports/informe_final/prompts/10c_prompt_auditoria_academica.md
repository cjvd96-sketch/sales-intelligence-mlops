# Auditoría académica final — Sales Intelligence MLOps

Actúa como auditor técnico independiente especializado en Machine Learning, MLOps y DevOps.

El proyecto `sales-intelligence-mlops` se encuentra finalizado. Necesito realizar una última auditoría académica antes de su entrega, verificando exclusivamente el cumplimiento de los requisitos establecidos por el docente.

## 1. Restricciones obligatorias

- Trabajar estrictamente en modo de solo lectura.
- No crear, modificar ni eliminar ningún archivo.
- No modificar código, notebooks, configuraciones ni documentación.
- No ejecutar entrenamientos ni notebooks.
- No instalar dependencias.
- No ejecutar nuevamente las pruebas.
- No iniciar ni detener servicios.
- No modificar bases de datos ni registros de MLflow.
- No realizar commits, push ni modificaciones en Git.
- No implementar mejoras ni funcionalidades adicionales.
- Presentar los resultados directamente en el chat de Codex.

## 2. Metodología de auditoría

Inspeccionar el repositorio completo, incluyendo código fuente, notebooks, configuraciones, historial Git, métricas, resultados de pruebas, capturas, documentación e informe científico final.

Contrastar las afirmaciones del informe y README con las evidencias técnicas existentes.

Priorizar las versiones definitivas del proyecto y la ejecución corregida de monitoreo.

No asumir cumplimiento cuando no exista evidencia verificable.

## 3. Consigna académica que debe verificarse

### Fase 1. Modelo, experimentación y trazabilidad con MLflow

Verificar:

- Problema de clasificación o regresión.
- Dataset público con volumen suficiente y más de cuatro variables de entrada.
- Entrenamiento reproducible con semilla fija.
- División train/test documentada.
- Al menos cinco ejecuciones con distintos hiperparámetros, comparables entre sí.
- Seguimiento de experimentos mediante MLflow.
- Registro del modelo con un nombre estable en Model Registry.
- Existencia de más de una versión registrada.
- Identificación de la versión desplegada mediante alias o stage.
- Consumo del modelo mediante la referencia del registro y no mediante una ruta de archivo suelta.
- Trazabilidad entre la versión desplegada y el run exacto que la produjo.
- Identificación de la versión y run en la documentación de arquitectura.
- Evidencias del funcionamiento de la interfaz web de MLflow.
- Disponibilidad de los experimentos para ordenar, filtrar y comparar runs.
- Evidencias del Model Registry y de la versión desplegada.

Identificar específicamente los runs, hiperparámetros y métricas de las configuraciones entrenadas.

### Fase 2. Contenerización con Docker

Verificar:

- Dockerfile propio dentro del repositorio.
- Dependencias fijadas por versión, incluyendo MLflow.
- Imagen reproducible del contenedor.
- Servicio de inferencia ejecutado dentro del contenedor.
- Arranque del servicio sin pasos manuales adicionales dentro del contenedor.
- Peticiones de inferencia exitosas.
- Independencia respecto a las dependencias de Python instaladas en el anfitrión.

### Fase 3. Despliegue en Kubernetes

Verificar las cuatro demostraciones obligatorias:

- Tres o más réplicas simultáneamente en estado Running.
- Distribución de peticiones entre pods diferentes mediante el Service.
- Autorreparación tras eliminar manualmente un pod, manteniendo la continuidad del servicio.
- Escalamiento del número de réplicas y evidencia de su efecto.

Identificar las capturas, scripts, archivos de resultados y métricas que respaldan cada demostración.

### Fase 4. Data Drift

Verificar:

- Baseline construido a partir de datos de entrenamiento.
- Comparación de cada variable de entrada del lote nuevo contra el baseline.
- Aplicación de al menos una prueba o indicador estadístico apropiado por tipo de variable.
- Justificación de los métodos estadísticos seleccionados.
- Umbrales explícitos de alerta.
- Explicación del origen y justificación de los umbrales.
- Escenario de control con datos del mismo origen que el entrenamiento y resultado verde.
- Escenario de deriva artificial deliberadamente inyectada y resultado rojo.
- Pruebas automatizadas que detecten Data Drift.

Diferenciar una alerta roja de monitoreo de una prueba unitaria fallida.

Verificar si el escenario de control utiliza una muestra independiente del mismo origen o las mismas observaciones del baseline, e identificar cualquier limitación relevante.

### Fase 5. Concept Drift

Verificar:

- Simulación explícita de un cambio en la relación entre las variables de entrada y la variable objetivo.
- Evidencia de cómo se modifica dicha relación.
- Medición de la degradación de la métrica principal sobre lotes sucesivos.
- Gráfica temporal de la evolución del desempeño.
- Criterio explícito de reentrenamiento.
- Umbral de degradación y cantidad de lotes consecutivos requeridos para activar la alarma.
- Discusión explícita del problema del retraso de etiquetas en producción.
- Estrategia de monitoreo mientras las etiquetas reales no estén disponibles.
- Pruebas automatizadas que detecten Concept Drift.

No considerar que una degradación de métricas demuestra por sí sola la existencia de Concept Drift.

### Fase 6. Puntos adicionales: API e interfaz

Verificar:

- Existencia de una API funcional de inferencia.
- Despliegue de la API en Kubernetes.
- Existencia de una interfaz web funcional.
- Consumo real de la API desde Streamlit.
- Confirmación de que la interfaz consume el servicio desplegado en Kubernetes y no un proceso FastAPI local independiente.
- Evidencias de predicciones realizadas desde la interfaz.

### Fase 7. Documentación y entrega

Verificar:

- Existencia del repositorio Git.
- Historial de commits como evidencia del desarrollo.
- Documentación de las decisiones de arquitectura.
- Informe científico final.
- Evidencias técnicas de las fases obligatorias.
- Instrucciones de ejecución del proyecto.
- Disponibilidad de los archivos necesarios para preparar el ZIP de documentación y evidencias.

Considerar que el proyecto es individual y que la defensa oral y la preparación del ZIP son actividades posteriores a esta auditoría.

La disponibilidad pública permanente del dashboard, CI/CD, infraestructura en la nube y reentrenamiento automático no son requisitos obligatorios de la consigna. No deben penalizarse como omisiones.

## 4. Formato obligatorio de respuesta

### A. Resumen ejecutivo

Presentar:

- Cantidad de requisitos evaluados.
- Cantidad de requisitos cumplidos.
- Cantidad de requisitos parcialmente cumplidos.
- Cantidad de requisitos incumplidos.
- Cantidad de requisitos no verificables.
- Porcentaje de cumplimiento verificable.
- Dictamen general sobre la preparación del proyecto para su entrega.

### B. Matriz de cumplimiento

Construir una tabla con las siguientes columnas:

| ID | Fase | Requisito del docente | Estado | Evidencia exacta | Hallazgo u observación |

Utilizar exclusivamente los siguientes estados:

- CUMPLE.
- CUMPLE PARCIALMENTE.
- NO CUMPLE.
- NO VERIFICABLE.

Para cada requisito, identificar la evidencia mediante rutas exactas de archivos, funciones, líneas de código, celdas de notebooks, tablas, capítulos del informe, resultados de pruebas o capturas existentes.

No inventar referencias.

### C. Hallazgos

Clasificar los hallazgos en:

1. Críticos: requisitos obligatorios realmente incumplidos.
2. Documentales: requisitos implementados cuya evidencia o explicación es insuficiente.
3. No verificables: requisitos que necesitan una comprobación adicional.
4. Opcionales: mejoras que no afectan el cumplimiento académico.

Diferenciar las omisiones reales de las simples oportunidades de mejora.

### D. Evaluación de los 15 puntos adicionales

Determinar si el proyecto reúne las condiciones técnicas para optar a los puntos adicionales de API e interfaz, sin garantizar la calificación que asignará el docente.

### E. Dictamen final

Seleccionar una de las siguientes conclusiones:

- LISTO PARA ENTREGAR.
- LISTO PARA ENTREGAR CON OBSERVACIONES MENORES.
- REQUIERE CORRECCIONES ANTES DE ENTREGAR.

Justificar el dictamen exclusivamente con evidencias.

Si existen correcciones indispensables, enumerarlas, pero NO ejecutarlas.

Si todos los requisitos obligatorios están cubiertos, recomendar cerrar definitivamente el desarrollo y preparar el archivo ZIP de entrega.

### F. Verificación de integridad

Comprobar mediante operaciones de solo lectura el estado de Git al inicio y al final de la auditoría.

Confirmar que:

- No se modificaron archivos.
- No se crearon archivos.
- No se ejecutaron entrenamientos.
- No se modificaron servicios.
- No se realizaron commits ni push.

Revisar también si existen archivos previamente no rastreados, sin modificarlos ni eliminarlos.

El objetivo es auditar el cumplimiento académico, no continuar desarrollando el proyecto.