"""Balance hídrico medio anual por subcuenca con el modelo calibrado (años hidrológicos sep-1990 a ago-2020).

P (PISCOp v3.0), ETP (Hargreaves ajustada a PISCOeo_pm), ETR y escorrentía Q simuladas por RS MINERVE.
El cierre del balance, P − ETR − Q, es el cambio de almacenamiento del modelo en el periodo (debe ser
pequeño frente a P).

Estructura según HUANCANE_ESTRUCTURA (estructuras.py).
Entradas: data/processed/series_subcuencas.csv, results/<e>/caudales_simulados.csv
Salida: results/<e>/balance_hidrico.csv
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estructuras  # noqa: E402

RUTAS = estructuras.rutas()
RAIZ = Path(__file__).resolve().parents[1]
INICIO, FIN = "1990-09-01", "2020-08-31"
N_ANIOS = 30
AREAS = {"SC1": 929.5, "SC2": 907.7, "SC3": 1105.6, "SC4": 567.1}


def main():
    s = pd.read_csv(RAIZ / "data" / "processed" / "series_subcuencas.csv", parse_dates=["fecha"])
    s = s[(s.fecha >= INICIO) & (s.fecha <= FIN)]
    sim = pd.read_csv(RUTAS["resultados"] / "caudales_simulados.csv", parse_dates=["fecha"],
                      index_col="fecha").loc[INICIO:FIN]
    filas = []
    for sc, area in AREAS.items():
        x = s[s.subcuenca == sc]
        q_mm = sim[f"Q_{sc}"].sum() * 86400 / (area * 1e6) * 1000
        fila = {"subcuenca": sc, "area_km2": area,
                "P_mm": x.P.sum() / N_ANIOS, "ETP_mm": x.ETP.sum() / N_ANIOS,
                "ETR_mm": sim[f"ETR_{sc}_mm_d"].sum() / N_ANIOS, "Q_mm": q_mm / N_ANIOS}
        filas.append(fila)
    t = pd.DataFrame(filas)
    tot = {"subcuenca": "Cuenca", "area_km2": t.area_km2.sum()}
    for k in ("P_mm", "ETP_mm", "ETR_mm", "Q_mm"):
        tot[k] = (t[k] * t.area_km2).sum() / t.area_km2.sum()
    t = pd.concat([t, pd.DataFrame([tot])], ignore_index=True)
    t["dS_mm"] = t.P_mm - t.ETR_mm - t.Q_mm
    t["Q_P"] = t.Q_mm / t.P_mm
    t["ETR_ETP"] = t.ETR_mm / t.ETP_mm
    t.to_csv(RUTAS["resultados"] / "balance_hidrico.csv", index=False, float_format="%.3f")
    print(t.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
