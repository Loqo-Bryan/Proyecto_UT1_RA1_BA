# Lecciones aprendidas

## Qué salió bien
- Se logró una ingesta completa y automática desde dumps JSON sin depender de API.
- El pipeline es idempotente y tolerante a múltiples ejecuciones (no duplica registros).
- El modelo Parquet particionado por fecha facilita consultas y reportes históricos.
- Se implementó una validación de dominios y valores robusta para detectar registros inválidos.
- El reporte Markdown se genera de forma autocontenida, con métricas legibles para análisis semanal.

## Qué mejorar
- Incorporar un batch_id real (hash del archivo o timestamp consolidado) para mejorar trazabilidad.
- Automatizar la detección de dumps nuevos (en lugar de ejecución manual).
- Añadir una alerta temprana si el % de estaciones en cuarentena supera un umbral (>5%).
- Evaluar incluir coordenadas geográficas (si están disponibles) para análisis espacial de cobertura.
- Implementar tests unitarios de limpieza para garantizar consistencia de los dominios (estado, slots_libres).

## Siguientes pasos
- Extender el pipeline para históricos mensuales (particiones YYYY/MM).
- Crear vistas oro adicionales: estaciones_operativas_diarias, barrio_disponibilidad_mensual
- Publicar métricas en un dashboard simple.

## Apéndice (evidencias)
- Capturas de `Actions` (build Quartz)

