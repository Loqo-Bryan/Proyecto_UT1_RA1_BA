from pathlib import Path
from datetime import date
import json
import random

# CONFIGURACIÓN DE RUTAS
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "drops"
DATA.mkdir(parents=True, exist_ok=True)

# DOMINIOS Y PARÁMETROS
BARRIOS = { 'madrid' :["Centro", "Salamanca", "Chamberí", "Arganzuela", "Tetuán",
                        "Usera", "Retiro", "Carabanchel", "Chamartín", "Moncloa"],
            'barcelona': ["Eixample", "Gràcia", "Ciutat Vella", "Sants-Montjuïc", 
              "Les Corts", "Sarrià-Sant Gervasi", "Horta-Guinardó", 
              "Nou Barris", "Sant Andreu", "Sant Martí"]
}
ESTADOS_VALIDOS = ["OPERATIVA", "MANTENIMIENTO", "CERRADA"]
ESTADOS_INVALIDOS = ["FUERA_SERVICIO", "", None]

# FUNCIÓN PRINCIPAL 
def generar_estaciones(comunidad, n=12, seed=None, con_invalidos=False):
    """Genera un conjunto de estaciones simuladas"""
    if seed is not None:
        random.seed(seed)

    if comunidad.lower() in BARRIOS:

        estaciones = []
        for i in range(1, n + 1):
            # datos válidos por defecto
            est = {
                "id": f"E{i:03d}",
                "barrio": random.choice(BARRIOS[comunidad]),
                "estado": random.choices(
                    ESTADOS_VALIDOS, weights=[0.8, 0.15, 0.05], k=1
                )[0],
                "slots_libres": random.randint(0, 25),
            }
            estaciones.append(est)

        if con_invalidos:
            # algunos casos erróneos intencionales
            muestras_invalidas = [
                {"id": "E999", "barrio": "Centro", "estado": "FUERA_SERVICIO", "slots_libres": 10},  # estado no válido
                {"id": "E998", "barrio": "Retiro", "estado": "OPERATIVA", "slots_libres": -3},       # valor negativo
                {"id": "", "barrio": "Tetuán", "estado": "OPERATIVA", "slots_libres": 8},            # id vacío
                {"id": "E997", "barrio": "", "estado": "OPERATIVA", "slots_libres": 7},              # barrio vacío
                {"id": "E996", "barrio": "Salamanca", "estado": None, "slots_libres": 12},           # estado nulo
            ]
            estaciones.extend(muestras_invalidas)

        return estaciones
    
    else:

        generar_estaciones(
            'madrid',
            n=12,
            seed=int(d.strftime("%Y%m%d")),
            con_invalidos=True
        )


# GENERAR DOS DUMPS JSON
dias = [date(2025, 11, 7), date(2025, 11, 7), date(2025, 11, 8)]
index = 0

for d in dias:
    comunidad = 'madrid'
    if index == 1:
        comunidad = 'barcelona'

    data = generar_estaciones(
        comunidad,
        n=12,
        seed=int(d.strftime("%Y%m%d")),
        con_invalidos=True
    )
       
    file_path = DATA / f"estaciones_{comunidad}_{d.strftime('%Y%m%d')}.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Archivo generado: {file_path} ({len(data)} registros; incluye datos inválidos)")
    index+=1

print("\nArchivos generados para probar:")
print(" - Validaciones de estado y slots_libres ≥ 0")
print(" - Archivo de cuarentena en /output/quality/")
print(" - Reporte markdown con agregaciones por barrio y estado.")
