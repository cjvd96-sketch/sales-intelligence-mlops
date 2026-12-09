# Ajustes de presentación del informe v1.2.2

Se revisaron las 23 tablas. Se normalizaron directamente con los CSV originales las tablas 1 y 2 (ventas y participación), 5 a 9 (métricas y tiempos), 14 (latencias) y 17 (PSI con seis decimales). Las demás tablas se conservaron al no requerir cambios de formato numérico. No se redondearon identificadores, fechas, versiones ni códigos. Las fuentes CSV no se alteraron.

Se eliminaron las tres instrucciones visibles de actualización, conservando los tres campos automáticos de índice. Se configuraron encabezados repetibles, filas no divisibles, mantenimiento de tablas pequeñas y de imágenes con su título cuando resulte posible; las celdas numéricas se configuraron para evitar saltos de línea. Estas son propiedades de diseño, no una garantía de paginación sin revisión en Word.

La copia anterior se conserva fuera de la carpeta de entrega en `backups/informe_v1.2.2_presentacion_20261208/Informe_Cientifico_Final_v1.2.2_antes.docx`, SHA-256 `b4f25d536d207f10d31b4f6fd03d99f8e529c4a5da41f08ad0b6b2b752772ba7`. El archivo corregido mantiene versión 1.2.2, 23 tablas, 32 figuras y 14 referencias. Las comprobaciones están en `validacion_informe_v1.2.2.json`.

Fuera de las tablas, la comparación textual con el respaldo solo detectó la eliminación de las tres instrucciones visibles. El generador incorpora `formato_presentacion_v1.2.2.py` para reproducir el formato. No se ejecutó Word, COM, pruebas técnicas ni entrenamiento durante estos ajustes.

Quedan pendientes en Microsoft Word la actualización definitiva de los campos, la exportación a PDF y la inspección visual de paginación, tablas, figuras y referencias cruzadas. El metadato de 38 páginas procede del guardado anterior y puede cambiar tras actualizar y repaginar. El archivo temporal de bloqueo dejado en la etapa anterior no pudo eliminarse por permisos.
