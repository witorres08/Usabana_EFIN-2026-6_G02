# Data Quality Report (DQR) — SIES Bogotá, 24 meses

Ejecución de referencia: Google Colab · `run_id 20261210_172421_a84bce` · periodo **nov‑2024 a oct‑2026** · orquestada con Prefect (todas las tareas *Completed*). Fuente de las cifras: `Docs/DataReport/salidas/metricas/`.

## 1. Volúmenes por capa (auditoría Bronze → Silver → Gold)

| Capa | Registros | Comentario |
|---|---|---|
| Bronze (24 CSV, 25,7 MB) | 243.924 | 24 de 24 archivos aceptados; MD5 en `manifiesto_raw.csv` |
| Duplicados exactos eliminados | 724 | 0,30 % |
| Únicos | 243.200 | |
| Silver válidos (Parquet, 6,0 MB) | **242.410** | **99,7 % de los únicos** (integridad Bronze → Silver) |
| Cuarentena | 790 | 0,32 %, con motivo por registro |
| Archivos excluidos | 0 | |
| Gold `fact_incidente` / `dashboard_base` | 242.410 / 242.410 | **Reconciliación Silver → Gold: 100 %** (8 de 8 verificaciones OK) |

Conteo: 243.924 = 724 + 242.410 + 790 + 0 ✔

## 2. Reglas de calidad (18)

| Resultado | Reglas |
|---|---|
| Aprobadas sin errores | 11 |
| Aprobadas con observaciones (dentro de tolerancia) | 7: duplicados (0,30 %), fecha no convertible `SIN_D` (0,06 %), fecha fuera de periodo (5), minutos fuera de 0–1.440 (9), localidad fuera de catálogo (0,27 %), prioridad no estándar (5: "Alto"/"Bajo"), tipo fuera de catálogo (29, `#N/D`) |
| Fallidas | 0 |

## 3. Hallazgos de la fuente (portal de Datos Abiertos)

| Hallazgo | Meses | Tratamiento |
|---|---|---|
| Codificación distinta por mes: CP850 (19), UTF‑8 (4), Mac Roman (1), Windows‑1252 (1) | todos | Detección por vocabulario y copia de trabajo UTF‑8; Bronze no se modifica |
| Formatos de fecha anómalos: `2025-07 13 00:01:46` y `202508-11 00:00:44` | jul‑2025, ago‑2025 | Formatos agregados al parser (31 formatos + serial Excel); detectados por el diagnóstico del log |
| Tipo de incidente con la descripción en vez del código (`INCONSCIENTE / PARO CARDIORESPIRATORIO`) | nov‑2024 | 19 alias descripción → código |
| Códigos nuevos: `RIÑA`, `ACCTRA`, `SOLICITUD DE APOYO` | 2024–2025 | Incorporados al catálogo |
| Fecha `SIN_D` | nov‑2024, dic‑2024 (136) | Cuarentena |
| Prioridad numérica 1–4 | mar‑2026 | Mapeo 1 = Crítica … 4 = Baja |
| **Posible error de localidad**: Tunjuelito registra 1 incidente en jun‑2025 (media 284/mes) y Teusaquillo 587 (media 314, z = 4,05) | jun‑2025 | Se conserva y se reporta; recomendación: validar con la Secretaría de Salud |
| Dato de recepción incompleto: sólo 50,7 % de los incidentes (46,7 % de los críticos) | todos | Se conserva; limita los indicadores de oportunidad |

## 4. Controles de observabilidad

| Control | Mecanismo | Estado |
|---|---|---|
| Auditoría de volúmenes | Log JSON Lines con conteo por capa (`pipeline_sies_u5.jsonl`) | Validado |
| Cuarentena | `processed/_cuarentena` con motivo | Validado |
| Control de esquema | Encabezados a la entrada; contrato de 17 columnas a la salida | Validado |
| Memoria | Muestreo cada 0,2 s: pico 4.865 MB (37,5 % de 12,7 GB) | Estable, sin OOM |
