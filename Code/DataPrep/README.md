# Code/DataPrep — Ingesta y preparación (Bronze → Silver)

La preparación de datos vive en el notebook principal (`Code/Operationalization/U5_SIES_Pipeline_EndToEnd.ipynb`) para que el sistema se ejecute de punta a punta en un solo paso, en Colab y en Databricks. Sus funciones son modulares:

| Sección del notebook | Función | Qué hace |
|---|---|---|
| 3 | `normalizar_columnas`, `decodificar`, catálogos, `ALIAS_TIPO` | Normaliza encabezados, codificación (UTF-8 / CP1252 / CP850 / Mac Roman) y nombres de tipo de incidente |
| 4 | `recursos_portal`, `descargar_mes`, `validar_encabezado`, `ingesta_bronze` | Ingesta batch idempotente de 24 meses (API CKAN → scraping → `raw/`), MD5, rechazo de esquemas inválidos |
| 5 | `leer_bronze`, `tipar`, `construir_silver` | Proyección, tipado (31 formatos de fecha + serial Excel), deduplicación, broadcast joins, 18 reglas de calidad, cuarentena, exclusión de archivos con fechas no reconocidas, control de esquema de salida |
