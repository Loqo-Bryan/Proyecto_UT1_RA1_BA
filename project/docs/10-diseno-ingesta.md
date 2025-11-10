# Diseño de ingestión

## Resumen
Describe **cómo entran los datos**, la **frecuencia**, y las **garantías** mínimas.

## Fuente
- **Origen:** data/drops/*.json
- **Formato:** JSON (array de objetos o NDJSON)
- **Frecuencia:** semanal (batch consolidado)

## Estrategia
- **Modo:** `batch`
- **Incremental:** basado en fecha_extraccion (derivada del nombre del archivo YYYYMMDD)
- **Particionado:** Parquet particionado por fecha_extraccion=YYYY-MM-DD

## Idempotencia y deduplicación
- **batch_id:** no explícito en este dataset, pero se puede derivar como hash(nombre_archivo + tamaño + mtime)(si se requiere auditoría).
- **clave natural:** (id, _fecha_extraccion) cada estación por día tiene una sola versión válida.
- **Política:** “último gana por `_ingest_ts`”.
- **Consolidación:** se puede reejecutar el batch sin duplicar registros (idempotencia garantizada por dedupe).

## Checkpoints y trazabilidad
- **checkpoints/offset:** No aplica (dataset por dump completo).
- **trazabilidad:** `_source_file`, `_ingest_ts`, `_fecha_extraccion`
- **DLQ/quarantine:** output/quality/estaciones_invalidas.csv --> estado fuera de dominio, slots_libres negativo o nulo, id o barrio vacío/nulo.

## SLA
- **Disponibilidad:** semanal
- **Alertas:** No aplica

## Riesgos / Antipatrones
- **Riesgo de calidad:** dumps con estructuras diferentes o sin campos clave (id, estado, slots_libres).
- **Falta de incrementalidad nativa:** no hay flag de actualización; depende del nombre del archivo.
- **Dependencia temporal:** el fecha_extraccion se infiere del nombre del archivo; si el naming cambia, falla la lógica.

