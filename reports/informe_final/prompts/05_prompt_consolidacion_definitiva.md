# CONSOLIDACIÓN DEFINITIVA DEL INFORME CIENTÍFICO

## 1. Contexto

Se ha realizado una revisión del documento Informe_Cientifico_Final_v1.1.0.docx.

La versión actual presenta:

- 17 capítulos principales.
- Aproximadamente 24 páginas en su representación actual.
- 4.675 palabras de texto en párrafos.
- 21 tablas.
- 26 figuras numeradas.
- 9 diagramas conceptuales.
- 7 capturas reales de Streamlit.
- 13 referencias bibliográficas.

Aunque las métricas principales son consistentes, la profundidad científica y la organización todavía son insuficientes para un informe de posgrado.

El objetivo es consolidar una versión definitiva, no generar otra síntesis preliminar.

## 2. Correcciones obligatorias identificadas en la revisión

### Organización

Eliminar la sección independiente denominada "Desarrollo técnico complementario y trazabilidad empírica".

Integrar todo su contenido dentro de los capítulos originales correspondientes.

No desarrollar dos veces los mismos capítulos.

Los capítulos deben mantener una secuencia lógica y concluir antes de las referencias y anexos.

### Contradicciones

Corregir la afirmación de la página 9 que indica que no se dispone de automatización de navegador para obtener capturas de Streamlit.

Actualmente existen 38 capturas reales obtenidas mediante Playwright y Chrome, distribuidas en 31 capturas de Streamlit y 7 complementarias de MLflow y Swagger.

Consultar el inventario original y explicar el procedimiento realmente utilizado.

### Versionamiento

Corregir las referencias incorrectas a la versión documental 1.0.0.

Distinguir:

- Software: v1.0.0.
- Modelo: Champion V2.
- Informe preliminar: v1.0.0.
- Informe ampliado: v1.1.0.
- Informe consolidado: v1.2.0.

### Figuras duplicadas

Las figuras 5 y 10 de la versión 1.1.0 utilizan el mismo archivo:

reports/figures/24_evolucion_wape_monitoreo.png

Eliminar la duplicación y actualizar la numeración de todas las figuras.

### Formato y ortografía

Corregir:

- Caracteres incorrectos en referencias bibliográficas.
- Nombres de autores con errores de codificación.
- Identificadores de modelos cortados dentro de tablas.
- Inconsistencias entre separadores decimales.
- Cantidades enteras presentadas con decimales innecesarios.
- Títulos separados de sus figuras.
- Fuentes separadas de sus tablas.
- Tablas divididas sin repetir encabezados.
- Índices sin actualizar.

Verificar especialmente las referencias de Hyndman y Athanasopoulos, Gama y colaboradores, y la lista completa de autores de LightGBM.

## 3. Profundización científica

Reescribir y ampliar sustancialmente los 17 capítulos.

Cada capítulo técnico debe desarrollar, cuando corresponda:

1. Fundamento conceptual.
2. Objetivo dentro del proyecto.
3. Metodología aplicada.
4. Implementación efectiva.
5. Resultados originales.
6. Interpretación técnica.
7. Interpretación estadística.
8. Interpretación comercial.
9. Limitaciones.
10. Fuentes verificables.

Evitar definiciones superficiales, párrafos repetidos y afirmaciones genéricas.

Buscar una extensión aproximada de 8.000 a 12.000 palabras de contenido sustantivo si las evidencias lo justifican.

La extensión orientativa del documento es de 40 a 60 páginas, sin agregar contenido artificial para alcanzar esa cantidad.

## 4. Análisis exploratorio

Desarrollar los resultados originales de:

- Calidad de datos.
- Valores nulos.
- Ventas iguales a cero.
- Evolución anual y mensual.
- Estacionalidad.
- Comportamiento semanal.
- Ranking de sucursales.
- Ranking de familias.
- Concentración comercial.
- Análisis Pareto.
- Distribución de ventas.
- Comportamiento promocional.
- Registros extremos.
- Selección del alcance comercial.

Utilizar las figuras originales pertinentes y explicar sus resultados mediante cantidades, porcentajes y comparaciones verificables.

## 5. Ingeniería de características

Explicar detalladamente:

- Variables temporales.
- Variables categóricas.
- Feriados.
- Promociones.
- Variables lag.
- Ventanas móviles.
- Tendencias.
- Crecimientos.
- Variabilidad.
- Continuidad de series.
- Tratamiento de fechas faltantes.
- Registros sin historia suficiente.
- Transformaciones y codificación.

Incorporar fórmulas matemáticas cuando corresponda.

Consultar el código original para verificar las ventanas, rezagos y reglas de desplazamiento temporal.

Explicar la diferencia entre los 101.040 registros inicialmente seleccionados, las 101.280 filas del calendario completo y los 99.360 registros elegibles para modelado.

Documentar las validaciones realizadas para reducir Data Leakage y sus limitaciones operativas.

## 6. Entrenamiento y experimentación

Ampliar:

- Fundamentación de Random Forest, XGBoost y LightGBM.
- Configuración de los experimentos.
- Hiperparámetros.
- Baseline Lag 7.
- Comparación cuantitativa de modelos.
- Evaluación independiente.
- Rendimiento por familia.
- Tiempo de entrenamiento.
- Tamaño de artefactos.
- Tiempo de predicción.
- Selección técnica del Champion.

Calcular comparaciones derivadas únicamente a partir de resultados originales.

Explicar por qué Random Forest A fue seleccionado frente a Random Forest B pese a que B obtuvo un WAPE de validación ligeramente inferior.

Documentar las limitaciones de evaluar sobre una única ventana independiente.

## 7. Arquitectura MLOps

Desarrollar individualmente los componentes:

- MLflow Tracking.
- MLflow Model Registry.
- Champion y Challenger.
- FastAPI.
- Esquema de entrada.
- Validaciones.
- Endpoints.
- Dockerfile.
- Imagen Docker.
- Seguridad del contenedor.
- Kubernetes Deployment.
- Kubernetes Service.
- Pods.
- Réplicas.
- Sondas de salud.
- Recursos.
- Balanceo.
- Autorrecuperación.
- Escalamiento manual.

Incorporar ejemplos reales de solicitudes y respuestas de la API cuando existan en las evidencias.

Incorporar capturas reales de MLflow y Swagger que resulten pertinentes.

Distribuir los nueve diagramas técnicos dentro de los capítulos correspondientes, en lugar de concentrarlos todos al final.

## 8. Monitoreo y Drift

Este componente debe recibir especial atención científica.

Desarrollar:

- Perfil de referencia.
- PSI numérico y categórico.
- Fórmula e interpretación del PSI.
- Umbrales.
- Calidad de datos.
- Data Drift general.
- Data Drift estacional.
- Diferencias entre referencias.
- Clasificación comercial de predictores.
- Interpretación de time_index y year.
- Variables promocionales críticas.
- Variables históricas críticas.
- Simulaciones de Data Drift.
- Evaluación del desempeño.
- Señales de Concept Drift.
- Ventanas móviles.
- Persistencia temporal.
- Simulaciones de degradación.
- Desviaciones por sucursal.
- Desviaciones por familia.
- Desviaciones por serie comercial.

Utilizar tablas, figuras y resultados originales.

Explicar individualmente las principales variables y series críticas.

No limitar el análisis a indicar que existen cambios distributivos.

Mantener la distinción entre señales de degradación predictiva y evidencia concluyente de Concept Drift.

## 9. Motor de alertas y decisiones comerciales

Utilizar exclusivamente los resultados finales corregidos:

- 19 alertas integradas.
- 11 críticas.
- 8 advertencias.
- 8 variables con drift comercial crítico.
- 0 problemas de calidad.
- 2 días críticos consecutivos como máximo.
- Decisión: INTENSIFICAR MONITOREO.
- Reentrenamiento automático: No.

Desarrollar:

- Origen de las alertas.
- Clasificación de severidad.
- Variables prioritarias.
- Familias prioritarias.
- Sucursales prioritarias.
- Series comerciales críticas.
- Recomendaciones operativas.
- Investigación de desviaciones.
- Política de reentrenamiento.
- Aprobación humana.
- Seguimiento y trazabilidad.

Explicar por qué pueden existir alertas comerciales críticas mientras el desempeño predictivo global permanece normal.

Documentar la corrección de time_index y su efecto sobre el motor de alertas.

## 10. Plataforma Streamlit

Desarrollar individualmente las siete páginas.

Para cada página incorporar:

- Objetivo.
- Fuente de información.
- Indicadores principales.
- Fórmulas aplicables.
- Filtros.
- Visualizaciones.
- Funcionalidades.
- Interpretación de resultados observados.
- Ejemplo de decisión comercial.
- Limitaciones.

Utilizar las 38 capturas disponibles como universo de selección.

No limitarse a una captura por página si existen otras evidencias relevantes.

Incorporar especialmente evidencias de:

- Predicción efectiva mediante API.
- Comparación de ventas reales y predichas.
- Simulación promocional.
- Curva de sensibilidad.
- Importancia de predictores.
- Ranking PSI.
- Comparación estacional.
- Mapas de calor.
- Alertas prioritarias.
- Estado individual de pods.
- Trazabilidad del Champion.
- Resultados históricos de infraestructura.

Utilizar anexos para capturas complementarias.

No incorporar imágenes redundantes.

## 11. Aplicabilidad empresarial

Incorporar una discusión desarrollada sobre:

- Planificación comercial.
- Pronóstico de ventas.
- Seguimiento de desviaciones.
- Priorización de sucursales.
- Priorización de familias.
- Gestión de alertas.
- Seguimiento promocional.
- Gobierno de modelos.
- Integración potencial con procesos de Business Intelligence.
- Responsabilidades de analistas comerciales y equipos técnicos.

Proponer un flujo operativo diario de utilización de la plataforma.

Distinguir claramente las propuestas de aplicación empresarial de las funcionalidades ya implementadas.

No inventar ROI, ahorros económicos ni beneficios empresariales materializados.

## 12. Conclusiones

Desarrollar conclusiones individuales para cada objetivo específico.

Cada conclusión debe vincular:

- Objetivo.
- Metodología aplicada.
- Resultado obtenido.
- Evidencia original.
- Implicación.
- Limitación.

Incorporar una conclusión general que sintetice el aporte científico, tecnológico y comercial.

Desarrollar recomendaciones y trabajos futuros por separado.

## 13. Bibliografía

Revisar todas las referencias existentes.

Corregir autores, títulos, años, caracteres especiales, DOI y URLs.

Verificar la correspondencia entre citas dentro del texto y bibliografía final.

Ampliar las referencias cuando sea necesario para respaldar el marco teórico y la metodología.

Priorizar calidad y pertinencia por encima de cantidad.

No inventar referencias.

Aplicar APA 7.

Si una referencia no puede verificarse, señalar la limitación u omitirla.

## 14. Presentación del Word

Mantener el estilo Executive Blue Premium.

Mejorar:

- Portada.
- Jerarquía de capítulos.
- Subcapítulos numerados.
- Tablas.
- Figuras.
- Diagramas.
- Fórmulas.
- Espaciados.
- Encabezados.
- Pies de página.
- Numeración.
- Índices.
- Referencias.

Mantener cada imagen junto a su título y fuente.

Repetir encabezados de tablas cuando continúen en otra página.

Utilizar nombres legibles para los modelos en las tablas.

Garantizar que los diagramas y capturas sean legibles.

No utilizar bloques extensos de información repetitiva.

## 15. Archivos de salida

Conservar todas las versiones anteriores.

Generar:

reports/informe_final/documentos/Informe_Cientifico_Final_v1.2.0.docx

reports/informe_final/scripts/generar_informe_v1.2.0.py

reports/informe_final/resultados/05_resultado_consolidacion.md

reports/informe_final/resultados/fuentes_informe_v1.2.0.json

reports/informe_final/resultados/validacion_informe_v1.2.0.json

Actualizar el README documental para incorporar la nueva versión y su procedimiento de reproducción.

## 16. Estrategia de ejecución

No generar el informe completo mediante una síntesis breve de todos los capítulos.

Dividir internamente la elaboración en bloques:

1. Fundamentación y metodología.
2. Datos y Machine Learning.
3. Arquitectura e infraestructura.
4. Monitoreo y alertas.
5. Plataforma comercial.
6. Discusión, conclusiones y referencias.
7. Consolidación del Word.

Desarrollar cada bloque de forma sustantiva antes de ensamblar el documento final.

Si es necesario, almacenar los textos intermedios dentro de reports/informe_final/contenido/.

Antes de finalizar, comprobar que todos los bloques estén incorporados al Word.

## 17. Restricciones

- No modificar el proyecto original.
- No modificar archivos versionados del software.
- No reentrenar modelos.
- No modificar MLflow.
- No reiniciar servicios.
- No alterar Kubernetes.
- No alterar Docker.
- No modificar evidencias originales.
- No eliminar versiones anteriores.
- No realizar commits ni push.
- No inventar métricas, evidencias ni referencias.

## 18. Entrega y validación

Generar efectivamente el documento Word consolidado.

Verificar:

- Integridad del paquete Word.
- Cantidad de palabras.
- Cantidad de capítulos.
- Cantidad de tablas.
- Cantidad de figuras.
- Ausencia de imágenes duplicadas.
- Coherencia de versiones.
- Exactitud de métricas.
- Uso de las 19 alertas definitivas.
- Uso del Champion V2.
- Uso de las 54 pruebas exitosas y el tiempo de 6,082 segundos registrado en el XML.
- Correspondencia de figuras y fuentes.
- Ausencia de contradicciones.
- Consistencia de conclusiones.
- Referencias bibliográficas.
- Reproducibilidad documental.

Registrar cuáles requisitos se cumplieron y cuáles permanecen pendientes.

Si no es posible renderizar el Word, no afirmar que se realizó una revisión visual completa.

No presentar otra síntesis preliminar como documento terminado.

El resultado debe ser un informe científico de posgrado que represente adecuadamente la profundidad y amplitud del proyecto Sales Intelligence MLOps.