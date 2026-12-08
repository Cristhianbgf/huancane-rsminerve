"""Compara GR4J y HBV con los dos criterios de aceptación del PLAN y dice cuál se usa.

1. Métricas mensuales en Puente Huancané, en calibración y validación: NSE > 0,65, |PBIAS| < 15 %,
   KGE > 0,7 (Moriasi et al., 2007).
2. Q75 % mensual simulado dentro del intervalo del 90 % del observado en al menos 10 de 12 meses.

Entre las estructuras que cumplen ambos, se elige la de menor error medio absoluto del Q75 mensual.
Entradas: results/<e>/metricas.csv y results/<e>/contraste_q75_estacion.csv
Salida: results/comparacion_estructuras.csv
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ESTRUCTURAS = ("gr4j", "hbv")
MIN_MESES_Q75 = 10


def main():
    filas = []
    for e in ESTRUCTURAS:
        res = RAIZ / "results" / e
        met = pd.read_csv(res / "metricas.csv")
        con = pd.read_csv(res / "contraste_q75_estacion.csv")
        men = met[met.paso == "mensual"].set_index("periodo")
        fila = {"estructura": e}
        for per, corto in (("calibración", "cal"), ("validación", "val")):
            for k in ("NSE", "KGE", "PBIAS_%"):
                fila[f"{k}_{corto}"] = men.loc[per, k]
        fila["meses_q75_dentro"] = int(con.dentro_ic90.sum())
        fila["error_abs_medio_q75_%"] = con.dif_pct.abs().mean()
        fila["criterio_metricas"] = bool(((men.NSE > 0.65) & (men["PBIAS_%"].abs() < 15) & (men.KGE > 0.7)).all())
        fila["criterio_q75"] = fila["meses_q75_dentro"] >= MIN_MESES_Q75
        filas.append(fila)
    t = pd.DataFrame(filas)
    t["cumple"] = t.criterio_metricas & t.criterio_q75
    t.to_csv(RAIZ / "results" / "comparacion_estructuras.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 200)
    print(t.round(3).to_string(index=False))
    ok = t[t.cumple]
    if ok.empty:
        print("\nNinguna estructura cumple los dos criterios.")
    else:
        print("\nEstructura elegida:", ok.sort_values("error_abs_medio_q75_%").iloc[0].estructura)


if __name__ == "__main__":
    main()
