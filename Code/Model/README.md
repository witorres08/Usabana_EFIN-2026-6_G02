# Code/Model — Modelo de datos y experimentos de optimización

- **Modelo de datos (Gold):** se construye en la sección 6 del notebook principal (`construir_gold`): esquema estrella + agregados. Documentación en `Docs/Model/Modelo_Estrella.md`.
- **Experimentos** (`U5_Benchmark_Optimizacion.ipynb`, se ejecuta después del notebook principal):

| Experimento | Pregunta |
|---|---|
| 1 · Herramientas | ¿Spark, pandas o Polars, según el volumen (×1 a ×16)? |
| 2 · Joins | ¿Cuánto gana un broadcast hash join frente a un sort-merge join? |
| 3 · Particiones | ¿Cuál es el número óptimo de `shuffle.partitions` frente a 2–3 × núcleos? |
| 4 · Caché y proyección | ¿Cuándo compensa `persist()`? ¿Cuánto ahorra leer sólo las columnas necesarias? |
| 5 · Escalabilidad | Costo fijo, costo por millón de registros, capacidad en memoria y puntos de cruce |

Resultados en `Docs/DataReport/metricas/benchmark/` (CSV y PNG) y en el reporte final.
