"""Evalúa el modelo calibrado en calibración (sep-1990 a ago-2010) y validación (sep-2010 a ago-2020).

Las métricas se calculan solo con días que tienen caudal observado (RS MINERVE interpola los vacíos).
Paso mensual: media de los días observados del mes, si hay al menos 25; la simulada sobre los mismos días.
Criterio de aceptación: mensual NSE > 0,65 y |PBIAS| < 15 % (Moriasi et al., 2007, «bueno»)
y KGE > 0,7, en ambos periodos.

Estructura según HUANCANE_ESTRUCTURA (estructuras.py).
Salidas en results/<e>/: metricas.csv, caudales_simulados.csv, simulacion_calibrada.dsx/.dst
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estructuras  # noqa: E402
from resultados import leer_dst  # noqa: E402
from rsm import abrir  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
PERIODOS = {"calibración": ("1990-09-01", "2010-08-31"), "validación": ("2010-09-01", "2020-08-31")}
MIN_DIAS_MES = 25


def metricas(o, s):
    r = np.corrcoef(o, s)[0, 1]
    alfa, beta = s.std() / o.std(), s.mean() / o.mean()
    return {"n": len(o), "NSE": 1 - ((s - o) ** 2).sum() / ((o - o.mean()) ** 2).sum(),
            "KGE": 1 - np.sqrt((r - 1) ** 2 + (alfa - 1) ** 2 + (beta - 1) ** 2),
            "PBIAS_%": 100 * (s - o).sum() / o.sum(), "r": r}


def mensual(o, s):
    df = pd.DataFrame({"o": o, "s": s})
    g = df.groupby(df.index.to_period("M"))
    m = g.mean()[g.size() >= MIN_DIAS_MES]
    return m.o, m.s


def leer_obs():
    d = pd.read_csv(RAIZ / "model" / "datos_rsminerve.csv", skiprows=list(range(1, 8)), index_col=0)
    d.index = pd.to_datetime(d.index, format="%d.%m.%Y %H:%M:%S")
    return d.iloc[:, -1]


def main():
    est, r = estructuras.actual(), estructuras.rutas()
    tp = est["tipo"]
    t = abrir(r["calibrado"], r["datos"], "01.01.1981 00:00:00", "31.12.2020 00:00:00")
    t.Simulate()
    salida = r["resultados"] / "simulacion_calibrada.dsx"
    t.SaveFullResultsAs(str(salida), True)
    t.Stop()
    res = leer_dst(salida.with_suffix(".dst"))

    cols = {"Q_salida": "J_Salida|Junction\\QDown"}
    cols.update({f"Q_{k}": f"{tp}_{k}|{tp}\\Qtot" for k in ("SC1", "SC2", "SC3", "SC4")})
    cols.update({f"ETR_{k}_mm_d": f"{tp}_{k}|{tp}\\ETR" for k in ("SC1", "SC2", "SC3", "SC4")})
    sim = pd.DataFrame({k: res[v] for k, v in cols.items()})
    sim[[c for c in sim if c.startswith("ETR")]] *= 86400 * 1000
    sim["Q_obs"] = leer_obs().reindex(sim.index)
    sim.to_csv(r["resultados"] / "caudales_simulados.csv", float_format="%.4f", index_label="fecha")

    filas = []
    for nombre, (ini, fin) in PERIODOS.items():
        tramo = sim.loc[ini:fin, ["Q_obs", "Q_salida"]].dropna()
        filas.append({"periodo": nombre, "paso": "diario", **metricas(tramo.Q_obs, tramo.Q_salida)})
        filas.append({"periodo": nombre, "paso": "mensual", **metricas(*mensual(tramo.Q_obs, tramo.Q_salida))})
    tabla = pd.DataFrame(filas)
    men = tabla[tabla.paso == "mensual"]
    tabla.to_csv(r["resultados"] / "metricas.csv", index=False, float_format="%.3f")
    print(tabla.round(3).to_string(index=False))
    cumple = ((men.NSE > 0.65) & (men["PBIAS_%"].abs() < 15) & (men.KGE > 0.7)).all()
    print("\nCriterio de aceptación mensual (NSE > 0,65, |PBIAS| < 15 %, KGE > 0,7):",
          "CUMPLE" if cumple else "NO CUMPLE")


if __name__ == "__main__":
    main()
