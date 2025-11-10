from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import json

# CONFIGURACIÓN DE RUTAS
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "drops"
OUT = ROOT / "output"
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "parquet").mkdir(parents=True, exist_ok=True)
(OUT / "quality").mkdir(parents=True, exist_ok=True)

# 1) INGESTA
files = sorted(DATA.glob("estaciones_*.json"))
raw = []

for f in files:
    try:
        df = pd.read_json(f, dtype=str)
    except ValueError:
        # fallback si el JSON no está como array sino uno por línea
        df = pd.read_json(f, lines=True, dtype=str)

    # Extraer fecha del nombre de archivo (YYYYMMDD)
    try:
        fecha_extraccion = datetime.strptime(f.stem.split("_")[2], "%Y%m%d").date()
    except Exception:
        fecha_extraccion = datetime.now(timezone.utc).date()

    df["_source_file"] = f.name
    df["_ingest_ts"] = datetime.now(timezone.utc).isoformat()
    df["_fecha_extraccion"] = fecha_extraccion
    raw.append(df)

if raw:
    raw_df = pd.concat(raw, ignore_index=True)
else:
    cols = ["id", "barrio", "estado", "slots_libres", "_source_file", "_ingest_ts", "_fecha_extraccion"]
    raw_df = pd.DataFrame(columns=cols)

# 2) LIMPIEZA

DOMINIOS_ESTADO = {"OPERATIVA", "MANTENIMIENTO", "CERRADA"}

df = raw_df.copy()
for c in ["id", "barrio", "estado", "slots_libres"]:
    if c not in df.columns:
        df[c] = None

# coerción
df["slots_libres"] = pd.to_numeric(df["slots_libres"], errors="coerce")

# validación
valid = (
    df["id"].notna() & (df["id"] != "")
    & df["barrio"].notna() & (df["barrio"] != "")
    & df["estado"].isin(DOMINIOS_ESTADO)
    & df["slots_libres"].notna() & (df["slots_libres"] >= 0)
)

quarantine = df.loc[~valid].copy()
clean = df.loc[valid].copy()

# 3) PERSISTENCIA EN PARQUET PARTICIONADO

PARQUET_DIR = OUT / "parquet"
if not clean.empty:
    for fecha, g in clean.groupby("_fecha_extraccion"):
        part_dir = PARQUET_DIR / f"fecha_extraccion={fecha}"
        part_dir.mkdir(parents=True, exist_ok=True)
        g.to_parquet(part_dir / "data.parquet", index=False)

# guardar cuarentena para análisis de calidad
quarantine.to_csv(OUT / "quality" / "estaciones_invalidas.csv", index=False)

# 4) REPORTE

# Leer todos los Parquets generados (si existen)
parquet_files = list(PARQUET_DIR.rglob("data.parquet"))
if parquet_files:
    df_rep = pd.concat([pd.read_parquet(p) for p in parquet_files], ignore_index=True)
else:
    df_rep = pd.DataFrame(columns=["id","barrio","estado","slots_libres","_fecha_extraccion"])

if not df_rep.empty:
    # Disponibilidad media por barrio
    disp_barrio = (
        df_rep.groupby("barrio", as_index=False)
              .agg(disponibilidad_media=("slots_libres","mean"))
              .sort_values("disponibilidad_media", ascending=False)
    )
    disp_barrio["disponibilidad_media"] = disp_barrio["disponibilidad_media"].round(2)

    # Conteo por estado
    estado_counts = (
        df_rep["estado"].value_counts().reset_index()
              .rename(columns={"index":"estado","estado":"conteo"})
    )

    periodo_ini = str(df_rep["_fecha_extraccion"].min())
    periodo_fin = str(df_rep["_fecha_extraccion"].max())
else:
    disp_barrio = pd.DataFrame(columns=["barrio","disponibilidad_media"])
    estado_counts = pd.DataFrame(columns=["estado","conteo"])
    periodo_ini = periodo_fin = "—"

# 5) GENERAR REPORTE MARKDOWN

report = (
    "# Reporte · Estaciones\n"
    f"**Periodo:** {periodo_ini} a {periodo_fin} · **Fuente:** Parquet particionado por fecha_extraccion · "
    f"**Generado:** {datetime.now(timezone.utc).isoformat()}\n\n"
    "## 1. Titular\n"
    f"Se procesaron {len(df_rep)} registros válidos de estaciones.\n\n"
    "## 2. Disponibilidad media por barrio\n"
    f"{(disp_barrio.to_markdown(index=False) if not disp_barrio.empty else '_(sin datos)_')}\n\n"
    "## 3. Conteo por estado\n"
    f"{(estado_counts.to_markdown(index=False) if not estado_counts.empty else '_(sin datos)_')}\n\n"
    "## 4. Calidad\n"
    f"- Filas totales: {len(df)} · Válidas: {len(clean)} · En cuarentena: {len(quarantine)}\n"
    f"- Archivos Parquet: {len(parquet_files)} · Carpeta raíz: {PARQUET_DIR}\n\n"
    "## 5. Conclusiones\n"
    "- Revisar barrios con baja disponibilidad media.\n"
    "- Verificar estaciones en mantenimiento o cerradas.\n"
)

(OUT / "reporte.md").write_text(report, encoding="utf-8")
print("OK · Generado:", OUT / "reporte.md")
print("OK · Parquet dir:", PARQUET_DIR)
print("OK · Filas limpias:", len(clean))

