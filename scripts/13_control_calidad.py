"""Control de calidad de los datos del estudio de disponibilidad hídrica del río Huancané.

Qué hace: para los años hidrológicos septiembre-agosto de 1988/89 a 2019/20 evalúa el caudal
observado en Puente Huancané frente a la lluvia de cuenca.
  1. Por año hidrológico: días con caudal, completitud, lluvia de cuenca (media de las 4 subcuencas
     ponderada por área), caudal anual en mm (solo con >= 330 días con dato) y coeficiente Q/P.
  2. Tramos sin dato de 30 días seguidos o más.
  3. Curva de doble masa (lluvia vs caudal acumulados, años con >= 330 días): pendiente de la recta
     ajustada en la primera y en la segunda mitad de los años y su cociente.
El caudal anual en mm es: media de los días observados x días del año x 86400 / área / 1000.

Insumos: model/datos_rsminerve.csv (última columna = caudal diario observado, m3/s),
         data/processed/series_subcuencas.csv (lluvia diaria por subcuenca, mm/d).
Salidas: results/control_calidad_anual.csv, results/vacios_caudal.csv, figures/control_calidad.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
AREAS = {"SC1": 929.5, "SC2": 907.7, "SC3": 1105.6, "SC4": 567.1}  # km2
AREA_EST = 3549.968          # km2, área de la estación (CAMELS-PE)
MIN_DIAS = 330               # días con dato para considerar completo un año hidrológico
MIN_VACIO = 30               # días seguidos para reportar un vacío
AÑO_INI, AÑO_FIN = 1988, 2019  # año de inicio (septiembre) del primer y último año hidrológico
MESES = ["sep", "oct", "nov", "dic", "ene", "feb", "mar", "abr", "may", "jun", "jul", "ago"]


def coma(x, d=2):
    """Número con coma decimal para los textos de la figura y de la pantalla."""
    return f"{x:.{d}f}".replace(".", ",")


def leer_obs():
    d = pd.read_csv(RAIZ / "model" / "datos_rsminerve.csv", skiprows=list(range(1, 8)), index_col=0,
                    na_values=["NA"])
    d.index = pd.to_datetime(d.index, format="%d.%m.%Y %H:%M:%S")
    return d.iloc[:, -1].astype(float)


def leer_lluvia():
    s = pd.read_csv(RAIZ / "data" / "processed" / "series_subcuencas.csv", parse_dates=["fecha"])
    p = s.pivot(index="fecha", columns="subcuenca", values="P")[list(AREAS)]
    w = pd.Series(AREAS) / sum(AREAS.values())
    return (p * w).sum(axis=1, min_count=len(AREAS))


def vacios(q):
    """Tramos de días consecutivos sin dato, con longitud >= MIN_VACIO."""
    nan = q.isna().to_numpy()
    filas, i = [], 0
    while i < len(nan):
        if nan[i]:
            j = i
            while j + 1 < len(nan) and nan[j + 1]:
                j += 1
            if j - i + 1 >= MIN_VACIO:
                filas.append({"inicio": q.index[i].date(), "fin": q.index[j].date(), "dias": j - i + 1})
            i = j + 1
        else:
            i += 1
    return pd.DataFrame(filas, columns=["inicio", "fin", "dias"])


def main():
    ini, fin = pd.Timestamp(AÑO_INI, 9, 1), pd.Timestamp(AÑO_FIN + 1, 8, 31)
    dias = pd.date_range(ini, fin, freq="D")
    q = leer_obs().reindex(dias)            # fechas ausentes cuentan como vacío
    p = leer_lluvia().reindex(dias)
    if p.isna().any():
        raise SystemExit("La lluvia de cuenca tiene días sin dato en el periodo.")
    ah = np.where(dias.month >= 9, dias.year, dias.year - 1)  # año de inicio del año hidrológico

    filas = []
    for a in range(AÑO_INI, AÑO_FIN + 1):
        m = ah == a
        n_dias, n_obs = int(m.sum()), int(q[m].notna().sum())
        fila = {"año_hidrologico": f"{a}/{str(a + 1)[2:]}", "dias_anio": n_dias, "dias_con_caudal": n_obs,
                "completitud_pct": 100 * n_obs / n_dias, "P_mm": p[m].sum(),
                "Q_medio_m3s": q[m].mean(), "Q_mm": np.nan, "Q_sobre_P": np.nan}
        if n_obs >= MIN_DIAS:
            fila["Q_mm"] = fila["Q_medio_m3s"] * n_dias * 86400 / (AREA_EST * 1e6) * 1000
            fila["Q_sobre_P"] = fila["Q_mm"] / fila["P_mm"]
        filas.append(fila)
    anual = pd.DataFrame(filas)
    anual["completo"] = anual.dias_con_caudal >= MIN_DIAS
    anual.to_csv(RAIZ / "results" / "control_calidad_anual.csv", index=False, float_format="%.4f")

    vac = vacios(q)
    vac.to_csv(RAIZ / "results" / "vacios_caudal.csv", index=False)

    # Doble masa con los años completos
    c = anual[anual.completo].reset_index(drop=True)
    xp, yq = c.P_mm.cumsum().to_numpy(), c.Q_mm.cumsum().to_numpy()
    mitad = len(c) // 2
    pend1 = np.polyfit(xp[:mitad], yq[:mitad], 1)
    pend2 = np.polyfit(xp[mitad:], yq[mitad:], 1)
    cociente = pend2[0] / pend1[0]

    # Completitud mensual (fracción de días con dato), años x meses sep-ago
    mes_idx = (dias.month - 9) % 12
    comp = pd.DataFrame({"a": ah, "m": mes_idx, "ok": q.notna().to_numpy()}).groupby(["a", "m"]).ok.mean()
    mat = comp.unstack().reindex(columns=range(12)).to_numpy()

    # Figura
    plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.6, "font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(17 / 2.54, 16 / 2.54), dpi=200, layout="constrained")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])
    a1 = fig.add_subplot(gs[0, 0])
    a2 = fig.add_subplot(gs[0, 1])
    a3 = fig.add_subplot(gs[1, :])

    im = a1.imshow(mat, aspect="auto", cmap="YlGnBu", vmin=0, vmax=1, interpolation="nearest")
    a1.set_xticks(range(12), MESES, fontsize=7)
    años = list(range(AÑO_INI, AÑO_FIN + 1))
    a1.set_yticks(range(0, len(años), 3), [f"{a}/{str(a + 1)[2:]}" for a in años[::3]], fontsize=7)
    a1.set_xlabel("Mes (año hidrológico)")
    a1.set_ylabel("Año hidrológico")
    cb = fig.colorbar(im, ax=a1, fraction=0.05, pad=0.03)
    cb.set_label("Fracción de días con dato", fontsize=7)
    cb.ax.tick_params(labelsize=7)
    cb.set_ticks([0, 0.5, 1])
    cb.set_ticklabels(["0", "0,5", "1"])

    a2.plot(xp, yq, "o", ms=3, color="0.25", label="Años completos")
    for coef, sl, col, et in ((pend1, slice(0, mitad), "#c0392b", "1.ª mitad"),
                              (pend2, slice(mitad, None), "#1f6fb4", "2.ª mitad")):
        xs = np.array([xp[sl].min(), xp[sl].max()])
        a2.plot(xs, np.polyval(coef, xs), "-", lw=1.4, color=col, label=f"{et}, pendiente {coma(coef[0], 3)}")
    a2.set_xlabel("Lluvia acumulada (mm)")
    a2.set_ylabel("Caudal acumulado (mm)")
    a2.legend(frameon=False, fontsize=7, loc="upper left")
    a2.ticklabel_format(style="plain")

    x = np.arange(len(anual))
    a3.bar(x, anual.Q_sobre_P.fillna(0), color="#1f6fb4", width=0.7)
    for i in np.where(~anual.completo)[0]:
        a3.text(i, 0.005, "incompleto", rotation=90, ha="center", va="bottom", fontsize=6, color="0.35")
    media = anual.Q_sobre_P.mean()
    a3.axhline(media, color="#c0392b", lw=1, ls="--", label=f"Media = {coma(media)}")
    a3.set_xticks(x, anual.año_hidrologico, rotation=60, ha="right", fontsize=7)
    a3.set_xlabel("Año hidrológico (septiembre-agosto)")
    a3.set_ylabel("Coeficiente de escorrentía Q/P (-)")
    a3.legend(frameon=False, fontsize=7, loc="upper right")
    a3.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: coma(v, 2)))

    for ax, t in ((a1, "(a)"), (a2, "(b)"), (a3, "(c)")):
        ax.text(-0.02, 1.03, t, transform=ax.transAxes, fontsize=9, fontweight="bold",
                va="bottom", ha="right")
    fig.savefig(RAIZ / "figures" / "control_calidad.png", dpi=200)
    plt.close(fig)

    # Resumen en pantalla
    tot_obs, tot_dias = int(q.notna().sum()), len(q)
    qp = anual.Q_sobre_P.dropna()
    print(f"Años hidrológicos completos (>= {MIN_DIAS} días): {int(anual.completo.sum())} de {len(anual)}")
    print(f"Completitud del caudal en el periodo: {coma(100 * tot_obs / tot_dias, 1)} % ({tot_obs} de {tot_dias} días)")
    print(f"Q/P anual: mínimo {coma(qp.min())}, máximo {coma(qp.max())}, media {coma(qp.mean())}")
    print(f"Caudal medio observado: {coma(q.mean(), 1)} m3/s")
    if len(vac):
        v = vac.loc[vac.dias.idxmax()]
        print(f"Vacíos de >= {MIN_VACIO} días: {len(vac)}; el más largo: {v.inicio} a {v.fin} ({v.dias} días)")
    else:
        print(f"Sin vacíos de >= {MIN_VACIO} días")
    print(f"Doble masa: pendiente 1.ª mitad {coma(pend1[0], 3)}, 2.ª mitad {coma(pend2[0], 3)}, "
          f"cociente {coma(cociente, 3)}")


if __name__ == "__main__":
    main()
