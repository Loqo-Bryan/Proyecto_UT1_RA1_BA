# Reglas de limpieza y calidad

## Tipos y formatos
- id: texto (identificador único por estación, formato libre tipo "E001")
- barrio: texto (nombre del barrio, sin nulos ni blancos)
- estado: texto, dominio controlado (OPERATIVA, MANTENIMIENTO, CERRADA)
- slots_libres: entero ≥ 0
- _fecha_extraccion: fecha (YYYY-MM-DD) derivada del nombre del dump
- _ingest_ts: timestamp UTC ISO (YYYY-MM-DDTHH:MM:SSZ)

## Nulos
- Campos obligatorios: (id, barrio, estado, slots_libres)
- Tratamiento: Las filas con nulos o vacíos en cualquiera de los campos obligatorios → **quarantine** con causa, Se registra en output/quality/estaciones_invalidas.csv junto al motivo implícito

## Rangos y dominios
- slots_libres ≥ 0
- estado ∈ {OPERATIVA, MANTENIMIENTO, CERRADA}
- id no vacío
- barrio no vacío

## Deduplicación
- Clave natural: (id, _fecha_extraccion)
- Política: **último gana** por `_ingest_ts`

## Estandarización de texto
- barrio: aplicar strip() y capitalizar si se requiere consistencia ("Centro" vs "centro")
- estado: convertir a mayúsculas antes de validar dominio
- id: strip() y asegurar consistencia de formato (E001, E002, etc.)

## Trazabilidad
- Mantener `_source_file`, `_ingest_ts`, `_fecha_extraccion`

## QA rápida
- **Indicadores automáticos:** % de filas enviadas a quarantine (respecto al total ingerido), Conteos por estado y barrio, Conteos de registros por _fecha_extraccion
- **Validaciones mínimas esperadas:** No más del 5% de registros en cuarentena, todas las fechas de extracción con al menos un registro válido, ningún valor de slots_libres negativo

