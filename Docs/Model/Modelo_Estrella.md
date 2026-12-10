# Modelo de datos analítico (capa Gold) — reporte de modelo

En este proyecto el "modelo" de TDSP es el **modelo de datos analítico** que alimenta el dashboard (no hay un modelo predictivo en producción).

## Esquema estrella

```mermaid
erDiagram
    fact_incidente }o--|| dim_fecha : fecha_id
    fact_incidente }o--|| dim_hora : hora
    fact_incidente }o--|| dim_localidad : localidad_id
    fact_incidente }o--|| dim_tipo_incidente : codigo_incidente
    fact_incidente }o--|| dim_prioridad : prioridad
    fact_incidente {
        string numero_incidente
        int fecha_id
        timestamp fecha_inicio
        int hora
        int localidad_id
        string codigo_incidente
        string prioridad
        double minutos_a_recepcion
        double edad_anios
        string genero
    }
    dim_fecha { int fecha_id date fecha int year int trimestre int month int dia int dia_semana string nombre_dia boolean es_fin_semana }
    dim_hora { int hora string turno string franja }
    dim_localidad { int localidad_id string localidad }
    dim_tipo_incidente { string codigo_incidente string descripcion_incidente string categoria }
    dim_prioridad { string prioridad int orden_prioridad }
```

| Tabla | Granularidad | Partición | Validación |
|---|---|---|---|
| `fact_incidente` | 1 fila por incidente válido | `year/month` | filas = Processed; 0 llaves huérfanas (fecha, localidad, tipo) |
| `dim_fecha` | 1 fila por día del periodo | — | calendario completo |
| `dim_hora` | 24 filas | — | — |
| `dim_localidad` | 20 filas | — | catálogo oficial |
| `dim_tipo_incidente` | 1 fila por código (+ "Sin catálogo") | — | todos los códigos de los hechos tienen fila |
| `dim_prioridad` | 4 filas | — | — |

## Tablas de consumo
| Tabla | Uso | Validación |
|---|---|---|
| `dashboard_base` | Vista desnormalizada (hechos ⋈ dimensiones por broadcast) que carga el dashboard | filas = Processed |
| `temporal_dia_hora` | Tendencia y heatmap | suma de incidentes = Processed |
| `localidad_mes` | Mapa y ranking mensual | suma = Processed |
| `eficiencia_prioridad_turno` | Mediana y p90 de minutos a recepción | — |
| `cubo_dashboard` | Pre‑agregación para filtros rápidos | suma = Processed |

**Formato:** Parquet + Snappy (Colab) o Delta Lake (Databricks).
