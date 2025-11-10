
---
title: "Proyecto: Ingesta y modelado de datos — Estaciones (Open Data)"
tags: ["UT1","RA1","docs","estaciones"]
version: "1.0.0"
owner: "equipo-alumno"
status: "draft"   # draft | published
---

# 1. Objetivo
Este documento describe el diseño, implementación y resultados del pipeline de ingestión y limpieza del dataset “Estaciones” (open data sin API).
El propósito es consolidar la información de disponibilidad de estaciones públicas a partir de dumps JSON periódicos, limpiarla, almacenarla en formato Parquet particionado, y generar un reporte semanal con indicadores clave de operatividad y disponibilidad.

# 2. Alcance
 **Cubre:** 
    - Ingesta desde ficheros estaciones_YYYYMMDD.json ubicados en data/drops/.
    - Limpieza y validación de los campos: id, barrio, estado, slots_libres.
    - Generación de dataset clean_estaciones y particionado por fecha (YYYY-MM-DD).
    - Creación de un reporte en Markdown con métricas de disponibilidad por barrio.

 **No Cubre:** 
    - Extracción vía API ni web scraping.
    - Geolocalización o coordenadas de estaciones.
    - Análisis de demanda o mantenimiento predictivo.
    - Dashboard interactivo (solo reporte estático).

# 3. Decisiones / Reglas
- **Modo de ingestión:** batch semanal.
- **Incrementalidad:** por fecha_extraccion (derivada del nombre del archivo).
- **Idempotencia:** garantizada por deduplicación (id, _fecha_extraccion), política “último gana” por _ingest_ts.
- **Validaciones:**
    - estado ∈ {OPERATIVA, MANTENIMIENTO, CERRADA}
    - slots_libres ≥ 0
    - Campos obligatorios sin nulos (id, barrio, estado, slots_libres).
    - **Estructura de salida:** 
        output/parquet/ → particionado por fecha.
        output/quality/ → quarantine (estaciones_invalidas.csv).
        output/reporte.md → resumen ejecutivo.

# 4. Procedimiento / Pasos
   - **Ejecución rápida:**  
    - **OS win:** En el directorio del proyecto(**OS Mac/Linux ->** reemplazar .venv\Scripts\activate  por source .venv/bin/activate):

```bash
    python -m venv .venv
    .venv\Scripts\activate  
    pip install -r project/requirements.txt
    python project/ingest/get_data.py
    python project/ingest/run.py
    python project/tools/copy_report_to_site.py
    cd site
    npm install
    npx quartz build --serve 
```


# 5. Evidencias
  - Conteos de registros válidos e inválidos.
  - Fragmentos de salida del reporte (reporte.md).
  - Capturas del entorno local (VS Code, terminal).

# 6. Resultados
  - Se logró la carga y limpieza de 2 dumps con más de 10 registros cada uno.
  - Las métricas generadas incluyen:
    - **Disponibilidad media global:** ~8.5 slots/libres.
    - **% Estaciones operativas:** >80%
    - **% en mantenimiento:** ~10%
  - El reporte Markdown consolida la información semanal y señala outliers (estaciones con 0 slots o fuera de servicio).

# 7. Lecciones aprendidas
  - El pipeline es robusto ante datos inconsistentes y fácil de reejecutar.
  - Se podría mejorar la automatización con detección de nuevos dumps y alertas por calidad.
  - Añadir un control de versiones del esquema y pruebas automáticas de limpieza aportaría trazabilidad.

# 8. Próximos pasos
  - Incorporar batch_id real (hash del dump) para auditoría.
  - Automatizar ejecución con cron o GitHub Actions.
  - Añadir vistas oro (disponibilidad_media_barrio, estado_resumen).
  - Desplegar un dashboard simple.
