# Data

Se versiona la salida de la ejecución de referencia en Colab (run `20261210_172421_a84bce`) como evidencia; el notebook principal la regenera de forma idempotente. Estructura equivalente en Drive (`MyDrive/BigData_unidad5`) o en el volumen de Databricks:

| Carpeta TDSP | Capa Medallion | Contenido |
|---|---|---|
| `Raw/` | Bronze | CSV mensuales originales del portal, `year=AAAA/month=MM/`, `_manifest.csv` (MD5), `_rechazados/` |
| `Processed/` | Silver | `emergencias/` Parquet Snappy `year/month`; `_cuarentena/` |
| `Modeling/` | Gold | Modelo estrella (`fact_incidente`, `dim_*`) y agregados (`dashboard_base`, `temporal_dia_hora`, `localidad_mes`, `eficiencia_prioridad_turno`, `cubo_dashboard`) |

`localidades_bogota.geojson`: 20 polígonos de localidades para el mapa (también va embebido en el notebook).
