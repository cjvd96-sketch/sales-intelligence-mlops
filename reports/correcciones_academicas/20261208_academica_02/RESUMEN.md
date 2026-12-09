# Resumen de validación académica

Ejecución aislada sobre archivos históricos; las simulaciones no representan sucesos comerciales reales. El procedimiento, resultados y limitaciones se detallan en `reports/informe_final/documentos/Adenda_academica_v1.2.1.md`.

- Semilla 42; 85.740 registros de entrenamiento divididos en dos muestras disjuntas de 42.870 cada una. Por estrato de año, mes, día semanal, tienda y familia la diferencia máxima es una observación; 180 estratos están presentes en una sola muestra.
- Control disjunto: 42 variables NORMAL por PSI. También se observaron 11 de 22 KS y 4 de 20 chi-cuadrado evaluables con p < 0,05, sin corrección por multiplicidad.
- Intervención sintética `ceil(onpromotion * 3)` en 22.207 registros: PSI de promociones 1,048756, CRITICO; 41 predictores restantes NORMAL por PSI.
- Concept Drift simulado: WAPE agregado 6,8116 % control, 17,8221 % moderado y 50,9356 % severo. Primera persistencia de tres días el 2017-07-19; racha máxima 30 días.
- Once pruebas nuevas aprobadas; 14 advertencias de obsolescencia de Matplotlib/pyparsing. El XML fue generado en la ejecución inicial 01 y se copió sin cambios aquí; ambas ejecuciones usaron las mismas funciones de cálculo y datos.
- La política recomienda evaluar reentrenamiento ante estado global crítico o persistencia; ante problemas de calidad prevalece validar datos. No se realizó entrenamiento.
- La comparación de hashes contiene ocho archivos protegidos coincidentes. `mlflow.db` estaba ocupada por otro proceso y no pudo ser hasheada; no se accedió a su registro para esta validación.
