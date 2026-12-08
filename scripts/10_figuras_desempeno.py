"""Figuras de desempeño del modelo calibrado: hidrograma diario, caudal mensual y curvas de duración.

Estructura según HUANCANE_ESTRUCTURA (estructuras.py).
Entrada: results/<e>/caudales_simulados.csv (de 09_evaluar.py)
Salidas en figures/<e>/: hidrograma_diario.png, caudal_mensual.png, curva_duracion.png
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estructuras  # noqa: E402

RUTAS = estructuras.rutas()
FIG = RUTAS["figuras"]
PERIODOS = {"Calibración": ("1990-09-01", "2010-08-31"), "Validación": ("2010-09-01", "2020-08-31")}
C_OBS, C_SIM = "#222222", "#1f77b4"


def main():
    FIG.mkdir(exist_ok=True)
    d = pd.read_csv(RUTAS["resultados"] / "caudales_simulados.csv", parse_dates=["fecha"], index_col="fecha")
    d = d.loc["1990-09-01":"2020-08-31"]

    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.plot(d.index, d.Q_obs, color=C_OBS, lw=0.6, label="Observado")
    ax.plot(d.index, d.Q_salida, color=C_SIM, lw=0.6, alpha=0.85, label="Simulado")
    ax.axvline(pd.Timestamp("2010-09-01"), color="0.5", ls="--", lw=0.8)
    ax.text(pd.Timestamp("2000-03-01"), ax.get_ylim()[1] * 0.92, "Calibración", ha="center")
    ax.text(pd.Timestamp("2015-09-01"), ax.get_ylim()[1] * 0.92, "Validación", ha="center")
    ax.set_ylabel("Caudal (m³/s)")
    ax.legend(loc="upper left", frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "hidrograma_diario.png", dpi=150)
    plt.close(fig)

    v = d[["Q_obs", "Q_salida"]].dropna()
    g = v.groupby(v.index.to_period("M"))
    m = g.mean()[g.size() >= 25]
    m.index = m.index.to_timestamp()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={"width_ratios": [2.2, 1]})
    a1.plot(m.index, m.Q_obs, color=C_OBS, lw=0.9, label="Observado")
    a1.plot(m.index, m.Q_salida, color=C_SIM, lw=0.9, label="Simulado")
    a1.axvline(pd.Timestamp("2010-09-01"), color="0.5", ls="--", lw=0.8)
    a1.set_ylabel("Caudal medio mensual (m³/s)")
    a1.legend(frameon=False)
    for nombre, (ini, fin), mk in ((*list(PERIODOS.items())[0], "o"), (*list(PERIODOS.items())[1], "^")):
        t = m.loc[ini:fin]
        a2.scatter(t.Q_obs, t.Q_salida, s=12, marker=mk, label=nombre, alpha=0.8)
    lim = [0, max(m.max()) * 1.05]
    a2.plot(lim, lim, color="0.4", lw=0.8)
    a2.set_xlim(lim)
    a2.set_ylim(lim)
    a2.set_xlabel("Observado (m³/s)")
    a2.set_ylabel("Simulado (m³/s)")
    a2.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "caudal_mensual.png", dpi=150)
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, (nombre, (ini, fin)) in zip(axs, PERIODOS.items()):
        t = v.loc[ini:fin]
        p = np.arange(1, len(t) + 1) / (len(t) + 1) * 100
        ax.semilogy(p, np.sort(t.Q_obs.values)[::-1], color=C_OBS, label="Observado")
        ax.semilogy(p, np.sort(t.Q_salida.values)[::-1], color=C_SIM, label="Simulado")
        ax.set_title(nombre)
        ax.set_xlabel("Porcentaje del tiempo igualado o superado (%)")
        ax.grid(alpha=0.3, which="both")
    axs[0].set_ylabel("Caudal diario (m³/s)")
    axs[0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "curva_duracion.png", dpi=150)
    plt.close(fig)
    print("Figuras en", FIG)


if __name__ == "__main__":
    main()
