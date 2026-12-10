# SIES Bogotá — Sistema end-to-end de analítica de emergencias de salud (Línea 123)

Proyecto final del curso **Herramientas de Big Data** · Maestría en Inteligencia Artificial · Universidad de La Sabana
Docente: Hugo Franco · **Grupo 2:** María Paula Useche Carvajal · Néstor Camilo Cruz Rico · José Figueredo Amortegui Criollo · Juan Camilo Blanco Pinzón · William Mauricio Torres Ríos

Pipeline de Big Data, **orquestado con Prefect**, que **ingiere 24 meses** de llamadas de emergencias de salud de la Línea 123 (portal de Datos Abiertos de Bogotá), los **procesa con PySpark optimizado** (arquitectura Medallion: Bronze → Silver → Gold) y **alimenta un dashboard interactivo** (Plotly + ipywidgets) para la toma de decisiones del Centro Regulador de Urgencias. El mismo notebook se ejecuta en **Google Colab** y en **Databricks**.

---

## Enlaces

| Recurso | Enlace |
|---|---|
| Repositorio | https://github.com/witorres08/Usabana_EFIN-2026-6_G02 |
| Notebook principal end-to-end (Colab) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1_84MuFbgFaphjjVZtAFqT6sk_G8RrjG6) |
| Notebook de benchmark y escalabilidad (Colab) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1MHGwFQt9TvmwIyUEZv9vc7xbC8CjdlN1) |
| Reporte técnico (PDF) | `Docs/Project/Unidad 5   Proyecto Final SIES Bogota - Reporte Tecnico.pdf` |
| Dashboard ejecutivo | `Docs/Dashboard/SIES_Dashboard_Ejecutivo.html` |

---

## Arquitectura

Marco de trabajo **TDSP** (Team Data Science Process) con arquitectura **Medallion** sobre Parquet / Delta Lake:

```mermaid
flowchart LR
    A[Portal Datos Abiertos<br/>API CKAN · 24 CSV mensuales] -->|ingesta batch idempotente| B[(Bronze / Raw<br/>CSV originales + MD5)]
    B -->|PySpark · proyección · broadcast joins<br/>18 reglas · control de esquema| C[(Silver / Processed<br/>Parquet Snappy · year/month)]
    B -.->|esquema inválido| R[_rechazados]
    C -.->|reglas críticas| Q[_cuarentena]
    C -->|persist + broadcast| D[(Gold / Curated<br/>modelo estrella + agregados<br/>Parquet · Delta en Databricks)]
    D -->|Arrow → pandas| E[Dashboard interactivo<br/>8 vistas · 3 filtros]
    L[Capa transversal: logs JSON Lines · métricas por etapa · control de esquema] -.- B & C & D
```

| Capa | Carpeta TDSP | Formato | Partición |
|---|---|---|---|
| Bronze (Raw) | `Data/Raw` | CSV original sin modificar + `_manifest.csv` (MD5) | `year=AAAA/month=MM` (mes publicado) |
| Silver (Processed) | `Data/Processed` | Parquet Snappy | `year/month` |
| Gold (Curated) | `Data/Modeling` | Modelo estrella (`fact_incidente` + 5 dimensiones) y agregados; Parquet o Delta | `year/month` en hechos y tablas grandes |

## Estructura del repositorio (plantilla TDSP)

```
├── README.md · requirements.txt
├── Code/
│   ├── DataPrep/            README: funciones de ingesta y preparación (Bronze → Silver)
│   ├── Model/               U5_Benchmark_Optimizacion.ipynb (experimentos de optimización y escalabilidad)
│   └── Operationalization/  U5_SIES_Pipeline_EndToEnd.ipynb (notebook principal end-to-end), generador del dashboard ejecutivo y guía de despliegue
├── Data/                    Raw · Processed · Modeling (salida de la ejecución de referencia; se regeneran) + localidades_bogota.geojson
└── Docs/
    ├── Project/             Charter.md · Reporte final del proyecto
    ├── DataReport/          Data_Dictionary.md · DQR (reporte de calidad) · métricas y logs de la ejecución
    ├── Model/               Modelo_Estrella.md (modelo de datos analítico)
    ├── Dashboard/           SIES_Dashboard_Ejecutivo.html (dashboard ejecutivo autocontenido)
    └── Evidencias/          capturas de la ejecución en Google Colab
```

## Instrucciones de despliegue

### Opción 1 · Google Colab (ejecución completa recomendada)

1. Abrir `Code/Operationalization/U5_SIES_Pipeline_EndToEnd.ipynb` en Colab (*Archivo → Subir notebook*).
2. *Entorno de ejecución → Ejecutar todas*. La primera celda instala `pyspark==3.5.1`, `prefect`, `plotly`, `ipywidgets`, `beautifulsoup4` y `psutil`, y monta Google Drive. Prefect corre con un servidor temporal dentro de la sesión (no requiere cuenta ni infraestructura).
3. El pipeline crea `MyDrive/BigData_unidad5/` y descarga los 24 meses del portal. Si ya existen meses descargados en la Unidad 3 (`MyDrive/BigData_unidad3/raw`), los reutiliza.
4. Al terminar, el dashboard queda activo en la sección 9 (filtros de fechas, localidad y tipos de emergencia). Processed, Gold, métricas y log quedan en Drive.
5. Ejecutar después `Code/Model/U5_Benchmark_Optimizacion.ipynb` (usa la capa Processed del paso anterior).

### Opción 2 · Databricks (opcional, prueba de portabilidad)

1. **Datos:** en *Catalog* crear un volumen `workspace.default.sies` y, dentro, la carpeta `raw/`. Subir los 24 CSV mensuales (`emergencias_AAAAMM.csv`, se obtienen de la ejecución en Colab en `BigData_unidad5/raw/`) directamente a `raw/` — el pipeline los ubica en su partición. Si el clúster tiene salida a internet, este paso es opcional: la ingesta los descarga del portal.
2. **Notebook:** *Workspace → Import → File* y seleccionar `U5_SIES_Pipeline_EndToEnd.ipynb`.
3. Conectar el cómputo (*serverless* o un clúster) y ejecutar *Run all*. El entorno se detecta solo (`DATABRICKS_RUNTIME_VERSION`); para usar otro volumen, definir la variable `SIES_BASE`.
4. Gold se escribe en **Delta Lake** (transacciones ACID). En cómputo *serverless* algunas funciones no están disponibles (`persist()`, cambiar ciertas configuraciones de Spark): el pipeline lo registra en el log como `WARNING` y continúa.

### Opción 3 · Local

```bash
pip install -r requirements.txt        # requiere Java 11 o 17 para PySpark 3.5
jupyter lab Code/Operationalization/U5_SIES_Pipeline_EndToEnd.ipynb
```
Variables opcionales: `SIES_BASE` (carpeta de datos), `SIES_TRABAJO` (carpeta de trabajo), `SIES_MESES` (por defecto 24).

## Dashboard ejecutivo

`Docs/Dashboard/SIES_Dashboard_Ejecutivo.html` es un archivo autocontenido (se abre en cualquier navegador, sin servidor ni internet) con 5 KPI, 5 gráficos y 3 filtros (localidad, periodo y tipo de emergencia) sobre los 24 meses, más los 6 hallazgos clave con su recomendación. Se regenera desde la capa Gold con:

```bash
python Code/Operationalization/generar_dashboard_ejecutivo.py <ruta Gold>/dashboard_base Docs/Dashboard/SIES_Dashboard_Ejecutivo.html
```

## Justificación técnica de las optimizaciones

| Optimización | Implementación | Por qué |
|---|---|---|
| **Broadcast join** | `df.join(F.broadcast(cat_codigos), ...)` y `F.broadcast(cat_localidades)` | Los catálogos (23 tipos de incidente, 20 localidades) pesan KB, muy por debajo del límite de 200 MB. Se copian a cada ejecutor y el cruce se hace sin barajar (*shuffle*) la tabla de hechos. El plan físico muestra `BroadcastHashJoin` y ningún `SortMergeJoin`. |
| **Particionamiento en memoria** | `spark.sql.shuffle.partitions = 3 × núcleos` (6 en Colab) calculado al arrancar | Regla de 2–3 × núcleos de la guía: suficientes tareas para ocupar todos los núcleos y absorber desbalance, sin el costo fijo de 200 tareas diminutas (valor por defecto). El barrido del benchmark lo confirma. No se agrega un `repartition()` extra: el *shuffle* de `dropDuplicates` ya deja los datos en N particiones. |
| **Particionamiento en disco** | `partitionBy("year", "month")` en Silver y Gold | Poda de particiones (`PartitionFilters`) en consultas por periodo. Se descartó `year/month/localidad`: en la Unidad 3 produjo archivos de ≈11 KB y consultas 2,3 × más lentas. |
| **Caché** | `persist(StorageLevel.MEMORY_AND_DISK)` sólo en el DataFrame tipado de Silver (3 usos) y en Processed proyectado para Gold (5 tablas); `unpersist()` al terminar | Evita recalcular lectura + tipado + joins en cada acción. No se cachean DataFrames de un solo uso. `MEMORY_AND_DISK` derrama a disco en vez de fallar si falta RAM. |
| **Proyección de columnas** | `select()` de las 10 columnas del esquema al leer Raw, y de 14 columnas para el dashboard | Parquet es columnar: Spark sólo lee los bloques de las columnas pedidas (`ReadSchema` del plan). Menos datos en el paso Spark → pandas. |
| **Formato** | Parquet + Snappy | ≈4× menos espacio que CSV y lectura con tipos y estadísticas (medido en la Unidad 3). |
| **AQE** | `spark.sql.adaptive.enabled = true` | Reajusta en ejecución el número de particiones del *shuffle* y puede convertir joins a broadcast. |
| **Modelo estrella** | `fact_incidente` + `dim_fecha`, `dim_hora`, `dim_localidad`, `dim_tipo_incidente`, `dim_prioridad`; el dashboard consume `dashboard_base` (hechos ⋈ dimensiones por broadcast) | Dimensiones pequeñas y llaves enteras: filtros y cruces baratos; integridad referencial verificada (0 llaves huérfanas) |
| **Ingesta idempotente** | MD5 en el manifiesto; meses existentes no se descargan; Silver y Gold se sobrescriben completos | Re‑ejecutar no duplica datos |
| **Observabilidad** | Logs en texto y JSON Lines (`run_id`, etapa, nivel), métricas por etapa, control de esquema a la entrada y a la salida | Trazabilidad y diagnóstico (p. ej. los formatos de fecha de jul/ago‑2025 se detectaron por el log) |
| **Orquestación (Prefect 3)** | `@flow` principal `sies-pipeline-end-to-end` con el *subflow* `sies-etl-medallion` y `@task` por etapa (`retries=1`); estados Pending → Running → Completed/Failed/Retrying en `estados_prefect.csv` | Reintentos y trazabilidad de estados por tarea; el subflow se puede reutilizar para recargas parciales |
| **Robustez** | Decorador `@etapa` (`try/except`, 3 reintentos con espera exponencial, *time tracker*), excepciones de dominio, cuarentena con umbral del 5 %, archivos con esquema inválido a `_rechazados` | El pipeline no se detiene por un mes defectuoso ni por fallos transitorios de red, y deja trazabilidad en el log y en `salidas/metricas/`. |

## Resultados

Ejecución en Google Colab (2 núcleos, ~12 GB de RAM) — cifras completas en el reporte final y en `Docs/DataReport/salidas/`.

| Métrica | Valor |
|---|---|
| Periodo procesado | 24 meses: nov‑2024 a oct‑2026 (24/24 archivos, 0 excluidos) |
| Registros leídos → válidos | 243.924 → 242.410 (integridad Bronze → Silver 99,7 %; reconciliación Silver → Gold 100 %) |
| Calidad | 18 reglas: 11 aprobadas, 7 con observaciones dentro de tolerancia, 0 fallidas |
| Duración del pipeline (Prefect) | 196 s: ingesta 38 s · Silver 137 s · Gold 21 s |
| Memoria pico | 4.865 MB (37,5 % de la RAM de Colab), sin errores de memoria |
| Almacenamiento | CSV 25,7 MB → Parquet Snappy 6,0 MB (−77 %) |
| Consultas KPI sobre Gold | mediana 798 ms |
| **Pipeline base vs optimizado** (1,9 M registros) | **−64 % tiempo** (42,0 → 15,0 s) · **−95 % shuffle** (66 → 3,3 MB) · memoria +7,5 % (caché) |
| Broadcast vs sort-merge join (3,9 M) | 2,9× más rápido (1 intercambio de *shuffle* frente a 3) |
| Particiones | óptimo medido en 6 = 3 × núcleos; con 200 (por defecto) 3,5× más lento |
| Caché | 2,4× más rápido con derivado costoso; 0,35× con derivado barato (por eso sólo se cachea lo reutilizado y costoso) |
| Proyección de columnas | 2,7× más rápido |
| Escalabilidad (×1 a ×16 = 384 meses equivalentes) | Spark: 1,85 s fijo + 1,03 s/millón (R² 0,96); capacidad en RAM de Colab: pandas ≈ 44 M, Polars ≈ 57 M registros; Spark no tiene ese techo (derrama a disco y escala a clúster) |

Detalle de calidad en [`Docs/DataReport/DQR.md`](Docs/DataReport/DQR.md).

## Evidencia de ejecución en Google Colab

| Evidencia | Captura |
|---|---|
| Flujo Prefect completado (estados de las tareas) | ![Prefect](Docs/Evidencias/colab_prefect_estados.png) |
| Observabilidad: 24/24 meses, integridad y reconciliación | ![Observabilidad](Docs/Evidencias/colab_observabilidad.png) |
| Dashboard interactivo con filtros | ![Dashboard](Docs/Evidencias/colab_dashboard.png) |
| Benchmark pipeline base vs optimizado | ![Benchmark](Docs/Evidencias/colab_benchmark.png) |

*Portabilidad (opcional):* el mismo notebook se probó en Databricks; ver `Code/Operationalization/README.md`.

## Fuente de datos

[Llamadas de urgencias y emergencias que ingresan a través de la Línea 123](https://datosabiertos.bogota.gov.co/dataset/llamadas-de-urgencias-y-emergencias-que-ingresan-a-traves-de-la-linea-123) — Secretaría Distrital de Salud, portal de Datos Abiertos de Bogotá. Límites de localidades: repositorio público `decolector/bta-geodata` (datos oficiales de localidades de Bogotá).
