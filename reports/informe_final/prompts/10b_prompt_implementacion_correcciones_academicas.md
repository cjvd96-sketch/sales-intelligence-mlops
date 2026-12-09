# CORRECCIONES ACADÉMICAS FINALES — ETAPA 2: IMPLEMENTACIÓN Y VALIDACIÓN

Se aprueba el plan de intervención técnica presentado en la etapa anterior.

Procede con la implementación aislada de las correcciones académicas de Data Drift y Concept Drift, respetando las siguientes instrucciones.

## 1. Objetivo

Resolver las brechas identificadas en la auditoría académica mediante pruebas complementarias, evidencia estadística, evidencia gráfica y documentación metodológica.

No ampliar el alcance funcional del proyecto ni modificar su arquitectura.

## 2. Restricciones obligatorias

- No reentrenar modelos.
- No modificar el modelo Champion V2.
- No modificar los registros, versiones ni alias de MLflow.
- No modificar los notebooks existentes.
- No modificar las funciones productivas de monitoreo.
- No modificar `monitoring_policy.json`.
- No modificar el baseline original.
- No modificar los archivos de predicciones originales.
- No sobrescribir resultados históricos.
- No modificar Dockerfile, Docker ni Kubernetes.
- No modificar Streamlit ni su diseño.
- No modificar los scripts existentes de automatización.
- No iniciar servicios.
- No ejecutar notebooks completos.
- No ejecutar `monitoring/run_monitoring.py` como programa principal.
- No sobrescribir ni modificar el informe científico versión 1.2.1.
- No instalar dependencias sin autorización.
- No realizar commits, push ni crear etiquetas Git.

Se autoriza exclusivamente la creación de los nuevos archivos necesarios para las validaciones académicas y sus evidencias.

## 3. Verificación inicial del entorno

Utilizar el entorno Conda existente `sales_mlops`, no `.venv`.

Comprobar la disponibilidad de pandas, pyarrow, scipy, sklearn, matplotlib, pytest y mlflow.

Verificar:

- Estado inicial de Git.
- Existencia y estructura de los archivos de entrada.
- Disponibilidad de los 42 predictores.
- Fechas e identificadores comerciales.
- Integridad de los datos y predicciones.
- Hashes de los archivos originales protegidos.

Si existe un problema de dependencias o archivos indispensables, detener la actividad afectada e informar el impedimento.

## 4. Crear los archivos complementarios

Crear, conforme al plan aprobado:

- `scripts/validar_drift_academico.py`
- `tests/test_drift_academico.py`
- `reports/correcciones_academicas/<identificador_unico>/`
- `reports/informe_final/documentos/Adenda_academica_v1.2.1.md`

Se permite crear archivos auxiliares nuevos únicamente cuando sean necesarios para generar las evidencias solicitadas.

No reutilizar ni sobrescribir directorios de resultados anteriores.

## 5. Data Drift: control e inyección deliberada

Implementar el procedimiento aprobado:

1. Obtener dos muestras disjuntas y representativas de los datos de entrenamiento.
2. Utilizar semilla fija 42.
3. Aplicar una estrategia de estratificación previamente definida.
4. Validar ausencia de solapamiento entre observaciones.
5. Documentar tamaños, cobertura, periodos y composición de las muestras.
6. Evaluar los 42 predictores mediante las funciones existentes.
7. Aplicar una intervención deliberada sobre `onpromotion` en una copia de la muestra.
8. Evaluar nuevamente los 42 predictores.
9. Utilizar los umbrales actuales, sin modificarlos.
10. Conservar los resultados completos.

Mantener el control de identidad existente como evidencia histórica y diferenciarlo del nuevo control con muestras disjuntas.

El objetivo académico es demostrar un escenario verde con datos del mismo origen y un escenario rojo con deriva artificial.

Distinguir claramente:

- Estado normal.
- Advertencia.
- Estado crítico.
- Variables no evaluables.
- Alertas estadísticas secundarias.

Si el control no obtiene el estado verde esperado, no alterar arbitrariamente las muestras, semillas o umbrales para forzar el resultado. Presentar los resultados reales y explicar la causa.

No afirmar cumplimiento completo del requisito de control verde si la evidencia obtenida no lo demuestra.

## 6. Concept Drift: simulación temporal

Utilizar las predicciones existentes de la ejecución corregida de monitoreo.

Antes de ejecutar, definir y documentar la secuencia cronológica de lotes:

- Periodo de control: factor 1,00.
- Periodo de deriva moderada: factor 0,85.
- Periodo de deriva severa: factor 0,70.

Los periodos deben contener suficientes días para evaluar la ventana móvil de siete días y la condición de persistencia.

Implementar:

- Modificación exclusiva de la variable objetivo en una copia de los datos.
- Conservación de las predicciones y variables de entrada originales.
- Recalculación de errores derivados.
- WAPE diario.
- WAPE móvil de siete días.
- Variación relativa respecto al WAPE de referencia.
- Clasificación del estado.
- Racha de días críticos consecutivos.
- Recomendación de actuación según la política vigente.

Reutilizar las funciones existentes, sin duplicar innecesariamente su lógica.

Verificar por separado:

A. Activación por estado global crítico.

B. Activación por persistencia temporal.

C. Prioridad de los problemas de calidad de datos.

D. Ausencia de reentrenamiento automático.

La recomendación de evaluar reentrenamiento debe distinguirse de la ejecución efectiva de un nuevo entrenamiento.

Generar una gráfica temporal que muestre:

- WAPE diario.
- WAPE móvil.
- WAPE de referencia.
- Umbrales de advertencia y criticidad.
- Separación de fases de control, deriva moderada y deriva severa.
- Periodos críticos.
- Momento en que se cumple la condición de persistencia, si corresponde.

Identificar claramente que los resultados corresponden a una simulación sintética sobre datos históricos.

Si la simulación no produce tres días críticos consecutivos, documentar el resultado real. Una prueba sintética determinista complementaria podrá comprobar la lógica de persistencia, siempre que se distinga de la simulación sobre datos históricos.

## 7. Pruebas automatizadas

Crear y ejecutar exclusivamente las nuevas pruebas de `tests/test_drift_academico.py`.

Validar como mínimo:

- Reproducibilidad de la partición.
- Ausencia de solapamiento.
- Conservación de las observaciones.
- Evaluación de los 42 predictores.
- Detección del cambio deliberado en `onpromotion`.
- Conservación de los predictores no intervenidos.
- Conservación de las predicciones originales.
- Modificación sintética correcta de la variable objetivo.
- Cálculo correcto del WAPE diario.
- Cálculo correcto del WAPE móvil.
- Clasificación de degradación.
- Detección integral de Concept Drift mediante inyección del cambio objetivo y evaluación de la secuencia temporal.
- Persistencia de estados críticos.
- Activación de la recomendación por estado global.
- Activación de la recomendación por persistencia.
- Prioridad de los problemas de calidad.
- Ausencia de reentrenamiento automático.

Generar un reporte XML de pytest.

No contabilizar como nuevas pruebas ejecutadas las pruebas históricas.

No modificar las funciones productivas ni debilitar las aserciones para obtener resultados aprobados artificialmente.

## 8. Evidencias

Generar, como mínimo:

- `data_drift_control.csv`
- `data_drift_inyectado.csv`
- `concept_drift_temporal.csv`
- `concept_drift_temporal.png`
- `pruebas.xml`
- `resumen.json`

Generar adicionalmente:

- Una gráfica comparativa de PSI entre control e intervención.
- Una tabla de composición de las muestras.
- Evidencia de las decisiones de la política.
- Registro de procedencia de los datos.
- Comparación de hashes antes y después.
- Resumen legible de la ejecución.

Las gráficas deben tener presentación profesional, etiquetas en español, títulos descriptivos, leyendas y unidades correctas.

No incluir resultados simulados como si fueran acontecimientos comerciales reales.

## 9. Adenda académica

Crear `Adenda_academica_v1.2.1.md`, incorporando:

### 9.1. Control de Data Drift

- Limitación del control de identidad anterior.
- Metodología de partición de muestras.
- Resultados reales del nuevo control.
- Resultados de la intervención.
- Interpretación estadística.
- Limitaciones de dependencia temporal.

### 9.2. Concept Drift temporal

- Metodología de simulación.
- Factores utilizados.
- Periodos definidos.
- Resultados de WAPE diario y móvil.
- Interpretación de la degradación.
- Persistencia y decisiones de la política.
- Resultados de las pruebas automatizadas.

### 9.3. Justificación de los umbrales

Explicar:

- PSI de 0,10 y 0,25 como convenciones habituales de cribado, incluyendo referencias bibliográficas verificables cuando estén disponibles.
- Variación relativa del WAPE de 10 % y 25 % como decisiones operativas del proyecto.
- Variación de nulos de 5 y 10 puntos porcentuales.
- Ventana de siete días.
- Persistencia de tres días críticos consecutivos.
- Limitaciones y necesidad de calibración futura.

No inventar referencias bibliográficas ni afirmar que existe una calibración empírica que no se realizó.

### 9.4. Retraso de etiquetas

Desarrollar explícitamente:

- Disponibilidad tardía de ventas reales.
- Métricas supervisadas que no pueden calcularse sin etiquetas.
- Monitoreo de Data Drift y calidad durante la espera.
- Distribución de predicciones como señal indirecta.
- Registro de fechas, identificadores y versiones del modelo.
- Conciliación posterior con ventas reales.
- Tratamiento de etiquetas tardías, incompletas o corregidas.
- Cobertura de etiquetas.
- Evaluación posterior del desempeño.
- Aplicación de la política de monitoreo.
- Limitaciones para confirmar Concept Drift sin etiquetas.

Distinguir las funcionalidades actualmente implementadas de la estrategia operativa propuesta para una futura implementación productiva.

## 10. Verificación final

Al finalizar:

- Comparar hashes iniciales y finales.
- Revisar `git status --short`.
- Confirmar que únicamente existen los nuevos archivos autorizados y los directorios previamente no rastreados.
- Confirmar que los componentes productivos permanecen intactos.
- Confirmar que no se realizaron entrenamientos.
- Confirmar que no se modificaron servicios.
- Confirmar que no se realizaron commits ni push.

## 11. Formato de respuesta final

Presentar directamente en el chat:

A. Resumen ejecutivo de la implementación.

B. Archivos creados y sus rutas.

C. Resultados reales de Data Drift.

D. Resultados reales de Concept Drift temporal.

E. Resultados de cada prueba automatizada.

F. Evidencias gráficas y estadísticas generadas.

G. Resultados de las decisiones de la política.

H. Contenido incorporado a la adenda.

I. Matriz actualizada de los hallazgos académicos intervenidos.

J. Hallazgos todavía pendientes, si existen.

K. Verificación de integridad del proyecto.

L. Recomendación sobre si las correcciones técnicas satisfacen los requisitos intervenidos.

No declarar resueltos los requisitos sin evidencia suficiente.

No realizar commits ni push.

No intervenir Docker, Kubernetes ni Streamlit en esta etapa.

No generar todavía una nueva versión del informe científico en Word.

Procede con la implementación y ejecución de las validaciones autorizadas.