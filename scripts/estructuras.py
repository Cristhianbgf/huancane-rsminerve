"""Estructuras de modelo hidrológico de RS MINERVE que se comparan (GR4J y HBV) y rutas de cada una.

La estructura se elige con la variable de entorno HUANCANE_ESTRUCTURA (gr4j o hbv; por defecto la elegida
en el PLAN). Unidades tal como las guarda RS MINERVE en el .rsm y en el calibrador, comprobadas con
SaveParametersAs y SaveInitialConditionsAs:
- GR4J: X1 y X3 en mm, X2 en mm/d, X4 en d; estados SIni y RIni en mm.
- HBV: CFMax en mm/°C/d, TT, TTInt y TTSM en °C, FC, PWP y SUMax en mm, Kr, Ku, Kl y Kperc en 1/d;
  estados HsnowIni, HumIni, SUIni y SLIni en m, WHIni adimensional.
"""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
POR_DEFECTO = "hbv"

ESTRUCTURAS = {
    "gr4j": {
        "tipo": "GR4J",
        "coleccion": "GR4Js",
        # Medianas de Perrin et al. (2003); se calibran X1, X3 y X4.
        "inicial": {"X1": 350.0, "X2": 0.0, "X3": 90.0, "X4": 1.7},
        "estados": {"SIni": 150.0, "RIni": 40.0},
        "entradas": [("P", "P", "Precipitation"), ("ETP", "ETP", "ETP")],
        "salidas": ["Qtot", "Qr", "Qd", "ETR"],
        # X2 fijo en 0: RS MINERVE guarda los parámetros en SI redondeados a 7 decimales y X2 en m/s solo
        # puede valer 0 o ±1e-7 m/s (±8,6 mm/d); en la primera calibración quedó en 0 en 1 156 de 1 179
        # iteraciones. Se asume cuenca sin intercambio con el exterior.
        "rangos": {"X1": (10.0, 2000.0), "X3": (10.0, 1000.0), "X4": (0.5, 5.0)},
    },
    "hbv": {
        "tipo": "HBV",
        "coleccion": "HBVs",
        "inicial": {"CFMax": 3.0, "CFR": 0.05, "CWH": 0.1, "TT": 0.0, "TTInt": 2.0, "TTSM": 0.0,
                    "Beta": 2.0, "FC": 200.0, "PWP": 150.0, "SUMax": 20.0,
                    "Kr": 0.3, "Ku": 0.1, "Kl": 0.02, "Kperc": 0.1},
        "estados": {"HsnowIni": 0.0, "WHIni": 0.0, "HumIni": 0.1, "SUIni": 0.005, "SLIni": 0.05},
        "entradas": [("P", "P", "Precipitation"), ("T", "T", "Temperature"), ("ETP", "ETP", "ETP")],
        "salidas": ["Qtot", "Qr", "Qu", "Ql", "ETR"],
        # PWP es una fracción de FC (manual técnico, ec. 8.77: ETR = ETP·Hum/(PWP·FC)), pero el programa la
        # muestra como «mm», es decir, fracción × 1000: 150 equivale a 0,15.
        # Nieve fija en valores habituales: con un solo aforo no es identificable y la temperatura media
        # diaria de las subcuencas no baja de 0,88 °C en 1981–2020.
        "rangos": {"Beta": (1.0, 6.0), "FC": (50.0, 1000.0), "PWP": (20.0, 1000.0), "SUMax": (1.0, 500.0),
                   "Kr": (0.05, 1.0), "Ku": (0.005, 0.5), "Kl": (0.0005, 0.2), "Kperc": (0.001, 1.0)},
    },
}


def nombre():
    e = os.environ.get("HUANCANE_ESTRUCTURA", POR_DEFECTO).lower()
    if e not in ESTRUCTURAS:
        raise SystemExit(f"Estructura desconocida: {e}. Opciones: {', '.join(ESTRUCTURAS)}")
    return e


def actual():
    return ESTRUCTURAS[nombre()]


def rutas(e=None):
    e = e or nombre()
    res, fig = RAIZ / "results" / e, RAIZ / "figures" / e
    res.mkdir(parents=True, exist_ok=True)
    fig.mkdir(parents=True, exist_ok=True)
    return {
        "modelo": RAIZ / "model" / f"huancane_{e}.rsm",
        "calibrado": RAIZ / "model" / f"huancane_{e}_calibrado.rsm",
        "parametros": RAIZ / "model" / f"parametros_{e}.txt",
        "datos": RAIZ / "model" / "datos_rsminerve.csv",
        "resultados": res,
        "figuras": fig,
        "calibracion": f"{ESTRUCTURAS[e]['tipo']}_Huancane",
    }
