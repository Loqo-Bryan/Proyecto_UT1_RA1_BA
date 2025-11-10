---
title: "Definición de métricas y tablas oro — Estaciones"
owner: "equipo-alumno"
periodicidad: "semanal"
version: "1.0.0"
---

# Modelo de negocio (capa oro)

## Tablas oro
- **clean_estaciones** (fuente): granularidad estación–día
- **disponibilidad_media_barrio** (parquet): granularidad barrio–día
- **estado_resumen** (opcional): distribución de estados por día

## Métricas (KPI)
- **Disponibilidad media por barrio:** Promedio de slots_libres por barrio y fecha_extraccion.
- **% Estaciones operativas:** (nº estaciones con estado = 'OPERATIVA') × 100 / (total estaciones)
- **% Estaciones en mantenimiento:** (nº estaciones con estado = 'MANTENIMIENTO') × 100 / (total estaciones)
- **Variación diaria de disponibilidad:** Δ(slots_libres_avg) respecto al día anterior(variación del promedio de slots_libres).

## Supuestos
- Cada dump representa un snapshot diario de disponibilidad.
- Una estación puede aparecer múltiples veces, pero solo se conserva la versión más reciente (dedupe: “último gana”).
- No hay horarios intra-día; la granularidad mínima es día.
- Los nombres de barrios son consistentes tras normalización (strip, capitalización).

## Consultas base (SQL conceptual)
```sql
    -- Disponibilidad media por barrio y día
    SELECT
    _fecha_extraccion AS fecha,
    barrio,
    AVG(slots_libres) AS slots_libres_promedio,
    COUNT(DISTINCT id) AS estaciones
    FROM clean_estaciones
    GROUP BY _fecha_extraccion, barrio;

    -- Distribución de estados (opcional)
    SELECT
    _fecha_extraccion AS fecha,
    estado,
    COUNT(*) AS estaciones
    FROM clean_estaciones
    GROUP BY _fecha_extraccion, estado
    ORDER BY fecha, estado;
```
