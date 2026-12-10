# Datos

Los CSV no se versionan en el repositorio: el notebook principal los descarga del portal en cada ejecución (o los toma de `raw/` si ya existen).

- **Fuente:** Secretaría Distrital de Salud — *Llamadas de urgencias y emergencias que ingresan a través de la Línea 123* (portal de Datos Abiertos de Bogotá, API CKAN, conjunto `b99881e0-8750-4fa8-af6c-3f30c9e38708`).
- **Granularidad:** un archivo CSV por mes; un registro por incidente atendido.
- **Particularidades de la fuente** (manejadas por el pipeline): cada mes llega con codificación distinta (UTF-8, Windows-1252, CP850, Mac Roman), separador `;` o `,`, varios formatos de fecha y, en algunos meses, prioridad numérica (1 = Crítica … 4 = Baja).

## Columnas de origen → Processed

| Origen | Processed | Descripción |
|---|---|---|
| NUMERO_INCIDENTE | numero_incidente | Identificador `CRU-XXXXXXXX-AA` |
| FECHA_INICIO_DESPLAZAMIENTO_MOVIL | fecha_inicio, year, month, hora, turno | Inicio del desplazamiento del móvil |
| RECEPCION | fecha_recepcion, minutos_a_recepcion | Recepción del paciente; minutos desde el inicio (0–1.440) |
| CODIGO_LOCALIDAD, LOCALIDAD | codigo_localidad, localidad_std | Localidad estandarizada (20 localidades) |
| EDAD, UNIDAD | edad_anios | Edad en años (meses y días convertidos) |
| GENERO | genero | Género del paciente |
| TIPO_INCIDENTE | codigo_incidente, tipo_incidente, categoria | Código, texto original y categoría clínica (catálogo) |
| PRIORIDAD_FINAL | prioridad | Critica, Alta, Media o Baja |

`localidades_bogota.geojson`: 20 polígonos simplificados (CRS84), `id` = nombre de la localidad sin tildes. El notebook también lo trae embebido por si el archivo no está disponible.
