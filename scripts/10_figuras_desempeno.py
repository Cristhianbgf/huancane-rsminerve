"""Figuras de desempeño del modelo calibrado: hidrograma diario, caudal mensual y curvas de duración.

Estructura según HUANCANE_ESTRUCTURA (estructuras.py).
Entrada: results/<e>/caudales_simulados.csv (de 09_evaluar.py)
Salidas en figures/<e>/: hidrograma_diario.png, caudal_mensual.png, curva_duracion.png
"""
import sys
from pathlib import Path

import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilo  # noqa: E402
import estructuras  # noqa: E402
from estilo import C_OBS, C_SIM  # noqa: E402

RUTAS = estructuras.rutas()
FIG = RUTAS["figuras"]
PERIODOS = {"Calibración": ("1990-09-01", "2010-08-31"), "Validación": ("2010-09-01", "2020-08-31")}
CORTE = pd.Timestamp("2010-09-01")


def marcar_periodos(ax):
    """Línea entre calibración y validación y nombres de los periodos arriba, dentro del panel."""
    ax.axvline(CORTE, color="0.45", ls="--", lw=0.7)
    for texto, fecha in (("Calibración", "2002-09-01"), ("Validación", "2015-09-01")):
        ax.annotate(texto, xy=(pd.Timestamp(fecha), 1), xycoords=("data", "axes fraction"), xytext=(0, -4),
                    textcoords="offset points", ha="center", va="top", fontsize=7, color="0.3")


def main():
    FIG.mkdir(exist_ok=True)
    d = pd.read_csv(RUTAS["resultados"] / "caudales_simulados.csv", parse_dates=["fecha"], index_col="fecha")
    d = d.loc["1990-09-01":"2020-08-31"]

    # Hidrograma diario
    fig = estilo.figura(6.0)
    ax = fig.add_subplot()
    ax.plot(d.index, d.Q_obs, color=C_OBS, lw=0.45, label="Observado")
    ax.plot(d.index, d.Q_salida, color=C_SIM, lw=0.45, alpha=0.85, label="Simulado")
    marcar_periodos(ax)
    ax.set_ylabel("Caudal diario (m³/s)")
    ax.set_xlim(pd.Timestamp("1990-09-01"), pd.Timestamp("2020-08-31"))
    ax.set_ylim(0, d[["Q_obs", "Q_salida"]].max().max() * 1.18)
    ax.legend(loc="upper left", ncols=2, bbox_to_anchor=(0, 0.93))
    estilo.guardar(fig, FIG / "hidrograma_diario.png")

    # Caudal medio mensual y dispersión
    v = d[["Q_obs", "Q_salida"]].dropna()
    g = v.groupby(v.index.to_period("M"))
    m = g.mean()[g.size() >= 25]
    m.index = m.index.to_timestamp()
    fig = estilo.figura(6.2)
    a1, a2 = fig.subplots(1, 2, width_ratios=[2.4, 1])
    a1.plot(m.index, m.Q_obs, color=C_OBS, lw=0.8, label="Observado")
    a1.plot(m.index, m.Q_salida, color=C_SIM, lw=0.8, label="Simulado")
    marcar_periodos(a1)
    a1.set_ylabel("Caudal medio mensual (m³/s)")
    a1.set_xlim(pd.Timestamp("1990-09-01"), pd.Timestamp("2020-08-31"))
    a1.set_ylim(0, m.max().max() * 1.15)
    a1.legend(loc="upper left", ncols=2, bbox_to_anchor=(0, 0.93))
    for nombre, (ini, fin), mk, color in (("Calibración", PERIODOS["Calibración"], "o", C_SIM),
                                          ("Validación", PERIODOS["Validación"], "^", "#e66101")):
        t = m.loc[ini:fin]
        a2.scatter(t.Q_obs, t.Q_salida, s=7, marker=mk, color=color, label=nombre, alpha=0.75, lw=0)
    lim = [0, max(m.max()) * 1.05]
    a2.plot(lim, lim, color="0.4", lw=0.7)
    a2.set_xlim(lim)
    a2.set_ylim(lim)
    a2.set_xlabel("Observado (m³/s)")
    a2.set_ylabel("Simulado (m³/s)")
    a2.legend(loc="upper left", handletextpad=0.2)
    estilo.rotular([a1, a2])
    estilo.guardar(fig, FIG / "caudal_mensual.png")

    # Curvas de duración
    fig = estilo.figura(6.5)
    axs = fig.subplots(1, 2, sharey=True)
    for ax, (nombre, (ini, fin)) in zip(axs, PERIODOS.items()):
        t = v.loc[ini:fin]
        p = np.arange(1, len(t) + 1) / (len(t) + 1) * 100
        ax.semilogy(p, np.sort(t.Q_obs.values)[::-1], color=C_OBS, label="Observado")
        ax.semilogy(p, np.sort(t.Q_salida.values)[::-1], color=C_SIM, label="Simulado")
        ax.set_xlabel("Tiempo igualado o superado (%)")
        ax.set_xlim(0, 100)
        ax.grid(alpha=0.3, which="both", lw=0.4)
        estilo.eje_log_plano(ax.yaxis)
    axs[0].set_ylabel("Caudal diario (m³/s)")
    axs[0].legend(loc="upper right")
    estilo.rotular(axs, ["(a) Calibración, 1990-2010", "(b) Validación, 2010-2020"])
    estilo.guardar(fig, FIG / "curva_duracion.png")
    print("Figuras en", FIG)


if __name__ == "__main__":
    main()
