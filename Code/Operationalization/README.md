# Code/Operationalization — Sistema end-to-end y despliegue

`U5_SIES_Pipeline_EndToEnd.ipynb` es el notebook principal: Ingesta → Silver → Gold (modelo estrella) → Dashboard, en una sola ejecución.

## Google Colab
1. *Archivo → Subir notebook* y *Entorno de ejecución → Ejecutar todas*.
2. Se monta Drive y se crea `MyDrive/BigData_unidad5/` (raw, processed, gold, salidas). Los meses ya descargados (incluidos los de `BigData_unidad3/raw`) no se vuelven a bajar.
3. El dashboard queda activo en la sección 9.

## Databricks (Free / Community Edition)
1. *Catalog → workspace → default → Create volume* `sies`; dentro, carpeta `raw/` con los 24 CSV mensuales (`emergencias_AAAAMM.csv`, se toman de `BigData_unidad5/raw/` en Drive).
2. *Workspace → Import → File* → este notebook. Conectar el cómputo (serverless o clúster) y *Run all*.
3. El entorno se detecta solo; Gold se escribe en **Delta Lake**. En serverless, `persist()` no está disponible: el log lo registra como `WARNING` y el pipeline continúa.
4. Captura de la ejecución exitosa (celda de resumen de la sección 7) → `Docs/Evidencias/databricks_ejecucion.png`.

## Monitoreo
- `salidas/pipeline_sies_u5.log` (texto) y `salidas/pipeline_sies_u5.jsonl` (JSON Lines, una línea por evento con `run_id`, etapa y nivel).
- `salidas/metricas/`: resumen de ejecución, tiempos por etapa, reglas de calidad, integridad de Gold, planes físicos.
