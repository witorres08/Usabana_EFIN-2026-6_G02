# Project Charter — SIES Bogotá (Línea 123, emergencias de salud)

*Marco de trabajo: Team Data Science Process (TDSP). Curso Herramientas de Big Data, Universidad de La Sabana.*

## 1. Contexto de negocio
El Centro Regulador de Urgencias y Emergencias (CRUE) de Bogotá atiende por la Línea 123 cerca de 10.000 incidentes de salud al mes. La Secretaría Distrital de Salud publica los registros mensuales en el portal de Datos Abiertos. Hoy no existe una vista integrada que permita a los coordinadores ver **cuándo, dónde y qué tipo** de emergencias se concentran, ni cómo se comportan los tiempos de recepción.

## 2. Alcance
- **Incluye:** ingesta automatizada de 24 meses del portal, limpieza y validación de calidad, modelo estrella para análisis, dashboard interactivo con filtros, validación de portabilidad en Databricks, benchmark de rendimiento y escalabilidad.
- **No incluye:** datos personales más allá de los publicados (edad, género), integración con sistemas operativos del CRUE, modelos predictivos en producción (se deja como siguiente fase: pronóstico semanal de demanda).

## 3. Preguntas de negocio y KPIs
| Pregunta | KPI | Vista |
|---|---|---|
| ¿Cuándo se concentra la demanda? | Incidentes por hora × día; % en franja pico | Heatmap, tendencia |
| ¿Dónde se concentra? | Incidentes y participación por localidad | Mapa, Top 5 |
| ¿Qué tipo y con qué severidad? | Mezcla por categoría clínica y prioridad; % críticos | Tipos, sunburst |
| ¿Qué tan oportuna es la atención? | Mediana y p90 de minutos a recepción por prioridad y turno; cobertura del dato | Boxplot de tiempos |

**Criterios de éxito técnico:** procesar 24 meses sin errores de memoria; ≥ 99 % de los registros leídos clasificados (válidos, duplicados, cuarentena o excluidos) con conteos que cuadran; dashboard con ≥ 6 vistas y 3 filtros; ejecución reproducible en Colab y Databricks.

## 4. Equipo (Grupo 2)
| Integrante | Rol |
|---|---|
| María Paula Useche Carvajal | Datos y entorno |
| Néstor Camilo Cruz Rico | Análisis y estrategia |
| José Figueredo Amortegui Criollo | Analítica: alcance, métricas y preguntas |
| Juan Camilo Blanco Pinzón | Limpieza, integración e informe final |
| William Mauricio Torres Ríos | Validación y arquitectura |

## 5. Arquitectura (resumen)
Medallion sobre Parquet/Delta: Ingesta batch idempotente → Bronze (CSV originales + MD5) → Silver (Parquet limpio, `year/month`) → Gold (modelo estrella + agregados) → dashboard Plotly. Capa transversal: logs estructurados (JSON Lines), control de esquema, reglas de calidad y métricas por etapa. Detalle en `README.md` y `Docs/Model/Modelo_Estrella.md`.

## 6. Plan por etapas TDSP
| Etapa TDSP | Unidades del curso | Entregable |
|---|---|---|
| Business Understanding | U01 | Casos de uso y preguntas analíticas; este Charter |
| Data Acquisition & Understanding | U02, U03 | PoC distribuida, pipeline por zonas, reglas de calidad; `Docs/DataReport` |
| Modeling (modelado de datos analíticos) | U04, U05 | Modelo estrella, agregados, insights; `Docs/Model` |
| Deployment | U05 | Notebook end-to-end, dashboard, PoC Databricks, benchmark; `Code/Operationalization` |
| Customer Acceptance | U05 | Reporte final y sustentación ejecutiva (video) |

## 7. Riesgos
| Riesgo | Mitigación |
|---|---|
| Cambios de formato del portal entre meses (codificación, fechas, nombres de tipo) | Detección de codificación, 31 formatos de fecha, alias de tipos, exclusión controlada de archivos no reconocidos |
| Bloqueos de red al portal desde Colab | Reintentos con espera exponencial, reutilización de meses ya descargados, carga manual a `raw/` |
| Funciones no soportadas en Databricks serverless (caché) | Degradación con aviso en el log |
