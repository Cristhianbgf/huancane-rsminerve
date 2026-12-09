"""Balance oferta-demanda mensual en Puente Huancané y en la salida de las cuatro subcuencas.

Completa la oferta hídrica (11_disponibilidad.py) con las demandas de agua de la cuenca.

Demandas. Agrícola (hm3 mensuales, Cuadro 9.52) y poblacional (l/s otorgados, Cuadro 9.66) de MINAG-ANA-DCPRH
(2010), por subcuenca de la ANA. Se asignan a las subcuencas del modelo por coincidencia de área:
SC1 = Muñani; SC2 = Alto Huancané + Pistune; SC3 = Tuyto; SC4 = Medio Alto, Medio, Medio Bajo y Bajo Huancané +
Llache. Puente Huancané recibe la suma de todas (la estación queda al final de las áreas con demanda).
El volumen mensual se pasa a m3/s con los días del mes (febrero de 28,25 días); el caudal poblacional es
l/s / 1000, constante todo el año.

Oferta natural. El caudal simulado está calibrado contra el observado, que ya viene neto de los usos de
aguas arriba. Se naturaliza sumando el consumo neto, con la eficiencia de riego de la fuente (45 %):
Q_nat = Q_sim + 0,45·D_agrícola + D_poblacional, es decir, se supone que las pérdidas de riego (55 %) vuelven al
río antes del punto. Sensibilidad sin retorno: Q_nat = Q_sim + D_agrícola + D_poblacional.

Oferta al 75 %. Para cada punto y mes, persistencia de Weibull (función de 11_disponibilidad.py) de las
30 medias mensuales de Q_nat (años hidrológicos sep-1990 a ago-2020).

Caudal ecológico. La RJ 267-2019-ANA (Anexo I, numeral 4.2) propone métodos hidrológicos; en el de porcentaje
toma como referencia el 15 % del caudal medio mensual. El balance se reporta con tres criterios.
Qeco15 es el 15 % de la media mensual de Q_nat, la referencia de la norma vigente.
Qeco5 es el 5 % de la media mensual de Q_nat, el criterio del estudio ANA 2010 de esta cuenca.
Qeco95 es el caudal diario de Q_nat igualado o superado el 95 % del tiempo en ese mes (30 años juntos), un
índice de caudal bajo más exigente que los porcentajes de la media.

Balance, con cada criterio c. superávit = oferta75 − (D_agrícola + D_poblacional + Qeco_c). Demanda atendida (%) =
100·min(1, max(0, oferta75 − Qeco_c) / D_total). Garantía (%) = proporción de los 30 años en que la media
mensual de Q_nat ≥ D_total + Qeco_c. Disponibilidad para nuevos usos = max(0, superávit): no la hay cuando el
caudal menos los derechos otorgados es menor o igual que el caudal ecológico aprobado (art. 5.2 de la
RJ 267-2019-ANA). Las columnas llevan el sufijo del criterio (_qeco95, _qeco15, _qeco5). En la sensibilidad sin retorno de riego cada criterio
se recalcula con la serie naturalizada sin retorno.

Comparación con la ANA (Cuadro 10.6 de la misma fuente). No es una comparación homogénea: la ANA calcula el
balance en la desembocadura (3 631 km²) y aquí se calcula en la estación (3 510 km²); su oferta al 75 % sale de
1956-2009 y de otro método, y su caudal ecológico es el 5 % del caudal medio histórico.

Estructura según HUANCANE_ESTRUCTURA (estructuras.py).
Entradas: results/<e>/caudales_simulados.csv (de 09_evaluar.py), data/demandas_ana2010.csv,
data/ana2010_balance_cuenca_total.csv
Salidas en results/<e>/: balance_oferta_demanda.csv, balance_anual.csv, comparacion_ana2010.csv;
figura figures/<e>/balance_oferta_demanda.png
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilo  # noqa: E402
import estructuras  # noqa: E402

# La disponibilidad (11) ya define el período, la persistencia y el orden de los meses
_spec = importlib.util.spec_from_file_location("disponibilidad", Path(__file__).resolve().parent / "11_disponibilidad.py")
disp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(disp)
persistencia, INICIO, FIN, MESES = disp.persistencia, disp.INICIO, disp.FIN, disp.MESES

RAIZ = Path(__file__).resolve().parents[1]
RUTAS = estructuras.rutas()
RES, FIG = RUTAS["resultados"], RUTAS["figuras"]

EFICIENCIA_RIEGO = 0.45
DIAS_MES = {1: 31, 2: 28.25, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
# Subcuencas de la ANA que drenan a cada subcuenca del modelo (por área)
MAPEO = {
    "SC1": ["Muñani"],
    "SC2": ["Alto Huancané", "Pistune"],
    "SC3": ["Tuyto"],
    "SC4": ["Medio Alto Huancané", "Medio Huancané", "Medio Bajo Huancané", "Llache", "Bajo Huancané"],
}
# Puntos: (subcuencas del modelo cuyo caudal se suma)
PUNTOS = {"Puente Huancané": ["SC1", "SC2", "SC3", "SC4"], "SC1": ["SC1"], "SC2": ["SC2"], "SC3": ["SC3"],
          "SC4": ["SC4"]}
TOL_DEMANDA_HM3 = 0.1
TOTAL_ANA_HM3 = 35.87
CRITERIOS = ("qeco95", "qeco15", "qeco5")


def demandas():
    """Demanda agrícola y poblacional (m3/s) por subcuenca del modelo y mes calendario."""
    t = pd.read_csv(RAIZ / "data" / "demandas_ana2010.csv", comment="#")
    asignadas = sorted(n for v in MAPEO.values() for n in v)
    assert asignadas == sorted(t.subcuenca_ana.unique()), "subcuenca de la ANA sin asignar"
    seg = t.mes.map(DIAS_MES) * 86400
    t["d_ag"] = t.demanda_agricola_hm3 * 1e6 / seg
    t["d_pob"] = t.demanda_poblacional_ls / 1000
    sc_de = {n: sc for sc, v in MAPEO.items() for n in v}
    t["sc"] = t.subcuenca_ana.map(sc_de)
    return t.groupby(["sc", "mes"])[["d_ag", "d_pob"]].sum()


def main():
    dem = demandas()
    d = pd.read_csv(RES / "caudales_simulados.csv", parse_dates=["fecha"], index_col="fecha").loc[INICIO:FIN]
    mes_d = d.index.month
    segundos = pd.Series(DIAS_MES) * 86400

    filas = []
    for punto, scs in PUNTOS.items():
        d_ag = dem.d_ag.unstack("sc")[scs].sum(axis=1)  # m3/s por mes calendario
        d_pob = dem.d_pob.unstack("sc")[scs].sum(axis=1)
        q_sim = d[[f"Q_{sc}" for sc in scs]].sum(axis=1)
        if punto == "Puente Huancané":
            q_sim = d.Q_salida
        q_nat = q_sim + EFICIENCIA_RIEGO * mes_d.map(d_ag).to_numpy() + mes_d.map(d_pob).to_numpy()
        q_nat_sr = q_sim + mes_d.map(d_ag).to_numpy() + mes_d.map(d_pob).to_numpy()
        m_nat, m_nat_sr = q_nat.resample("MS").mean(), q_nat_sr.resample("MS").mean()
        for mes in MESES:
            x, x_sr = m_nat[m_nat.index.month == mes], m_nat_sr[m_nat_sr.index.month == mes]
            diarios, diarios_sr = q_nat[mes_d == mes], q_nat_sr[mes_d == mes]
            of75, of75_sr = persistencia(x), persistencia(x_sr)
            qeco95 = persistencia(diarios, 0.95)
            qeco15, qeco5 = 0.15 * x.mean(), 0.05 * x.mean()
            # En la sensibilidad sin retorno el caudal ecológico sale de su propia serie naturalizada.
            qeco_sr = {"qeco95": persistencia(diarios_sr, 0.95), "qeco15": 0.15 * x_sr.mean(),
                       "qeco5": 0.05 * x_sr.mean()}
            ag, pob = d_ag[mes], d_pob[mes]
            dt = ag + pob
            fila = {"punto": punto, "mes": mes,
                    "oferta75_m3s": of75, "oferta75_sin_retorno_m3s": of75_sr,
                    "d_agricola_m3s": ag, "d_poblacional_m3s": pob,
                    "qeco95_m3s": qeco95, "qeco15_m3s": qeco15, "qeco5_m3s": qeco5}
            for c, qe in (("qeco95", qeco95), ("qeco15", qeco15), ("qeco5", qeco5)):
                sup = of75 - (dt + qe)
                fila[f"superavit_{c}_m3s"] = sup
                fila[f"superavit_sin_retorno_{c}_m3s"] = of75_sr - (dt + qeco_sr[c])
                fila[f"superavit_{c}_hm3"] = sup * segundos[mes] / 1e6
                fila[f"atendida_{c}_pct"] = 100 * min(1.0, max(0.0, of75 - qe) / dt) if dt > 0 else 100.0
                fila[f"garantia_{c}_pct"] = 100 * float((x >= dt + qe).mean())
            filas.append(fila)
    b = pd.DataFrame(filas)
    b.to_csv(RES / "balance_oferta_demanda.csv", index=False, float_format="%.4f")

    # Totales anuales en hm3, con cada criterio de caudal ecológico
    seg = b.mes.map(segundos) / 1e6
    hm3 = pd.DataFrame({"punto": b.punto, "oferta75_hm3": b.oferta75_m3s * seg,
                        "d_agricola_hm3": b.d_agricola_m3s * seg, "d_poblacional_hm3": b.d_poblacional_m3s * seg})
    dem_hm3 = hm3.d_agricola_hm3 + hm3.d_poblacional_hm3
    for c in CRITERIOS:
        hm3[f"{c}_hm3"] = b[f"{c}_m3s"] * seg
        hm3[f"superavit_{c}_hm3"] = b[f"superavit_{c}_hm3"]
        hm3[f"disponibilidad_nuevos_usos_{c}_hm3"] = b[f"superavit_{c}_hm3"].clip(lower=0)
        hm3[f"deficit_{c}_hm3"] = (-b[f"superavit_{c}_hm3"]).clip(lower=0)
        hm3[f"n_meses_deficit_{c}"] = (b[f"superavit_{c}_m3s"] < 0).astype(int)
        hm3[f"_atendido_{c}"] = b[f"atendida_{c}_pct"] / 100 * dem_hm3
    for c in CRITERIOS:
        hm3[f"superavit_sin_retorno_{c}_hm3"] = b[f"superavit_sin_retorno_{c}_m3s"] * seg
    hm3["demanda_total_hm3"] = dem_hm3
    a = hm3.groupby("punto", sort=False).sum()
    for c in CRITERIOS:
        a[f"atendida_anual_{c}_pct"] = 100 * a[f"_atendido_{c}"] / a.demanda_total_hm3
        a = a.drop(columns=f"_atendido_{c}")
    a.to_csv(RES / "balance_anual.csv", float_format="%.2f")

    # Comparación con el Cuadro 10.6 (cuenca total en la desembocadura), mes 0 = total anual
    p = b[b.punto == "Puente Huancané"].set_index("mes")
    ana = pd.read_csv(RAIZ / "data" / "ana2010_balance_cuenca_total.csv", comment="#", index_col="mes")
    este = pd.DataFrame({"oferta75_este_hm3": p.oferta75_m3s * segundos / 1e6,
                         "uso_este_hm3": (p.d_agricola_m3s + p.d_poblacional_m3s) * segundos / 1e6,
                         "qeco95_este_hm3": p.qeco95_m3s * segundos / 1e6,
                         "qeco15_este_hm3": p.qeco15_m3s * segundos / 1e6,
                         "qeco5_este_hm3": p.qeco5_m3s * segundos / 1e6,
                         "superavit_qeco95_este_hm3": p.superavit_qeco95_hm3,
                         "superavit_qeco15_este_hm3": p.superavit_qeco15_hm3,
                         "superavit_qeco5_este_hm3": p.superavit_qeco5_hm3})
    este.loc[0] = este.sum()
    cmp_ = pd.DataFrame({"oferta75_ana_hm3": ana.oferta75_hm3, "oferta75_este_hm3": este.oferta75_este_hm3,
                         "uso_ana_hm3": ana.uso_consuntivo_hm3, "uso_este_hm3": este.uso_este_hm3,
                         "qeco_ana_hm3": ana.qeco_hm3, "qeco95_este_hm3": este.qeco95_este_hm3,
                         "qeco15_este_hm3": este.qeco15_este_hm3, "qeco5_este_hm3": este.qeco5_este_hm3,
                         "superavit_ana_hm3": ana.superavit_hm3,
                         "superavit_qeco95_este_hm3": este.superavit_qeco95_este_hm3,
                         "superavit_qeco15_este_hm3": este.superavit_qeco15_este_hm3,
                         "superavit_qeco5_este_hm3": este.superavit_qeco5_este_hm3})
    cmp_ = cmp_.loc[MESES + [0]]
    cmp_.index.name = "mes"
    cmp_.to_csv(RES / "comparacion_ana2010.csv", float_format="%.2f")

    # Comprobaciones de cierre
    uso_anual = a.loc["Puente Huancané", "demanda_total_hm3"]
    assert abs(uso_anual - TOTAL_ANA_HM3) <= TOL_DEMANDA_HM3, f"demanda anual {uso_anual:.2f} hm3 no cierra con la fuente"
    pb = b[b.punto == "Puente Huancané"]
    dif = pb.oferta75_sin_retorno_m3s - pb.oferta75_m3s
    margen = dif - 0.0, 0.55 * pb.d_agricola_m3s - dif
    fuera = max(0.0, -min(margen[0].min(), margen[1].min()))
    print(f"Comprobación de cierre en Puente Huancané: demanda anual {uso_anual:.2f} hm3 (fuente {TOTAL_ANA_HM3}); "
          f"oferta75_sin_retorno menos oferta75 entre {dif.min():.3f} y {dif.max():.3f} m3/s, "
          f"desvío máximo fuera de [0; 0,55·D_agrícola] = {fuera:.4f} m3/s")

    figura(b)

    pd.set_option("display.width", 250)
    t = pb.set_index("mes").loc[MESES]
    t = t.assign(d_total_m3s=t.d_agricola_m3s + t.d_poblacional_m3s)
    print("\nPuente Huancané (m3/s)\n", t[["oferta75_m3s", "d_total_m3s", "qeco95_m3s", "qeco15_m3s", "qeco5_m3s",
          "superavit_qeco95_m3s", "garantia_qeco95_pct", "superavit_qeco15_m3s", "garantia_qeco15_pct",
          "superavit_qeco5_m3s", "garantia_qeco5_pct"]].round(2).to_string())
    print("\nBalance anual (hm3)\n", a.round(2).T.to_string())
    for c in CRITERIOS:
        for punto in PUNTOS:
            m = b[(b.punto == punto) & (b[f"superavit_{c}_m3s"] < 0)].mes
            print(f"Meses con déficit con {c} en {punto}:", ", ".join(estilo.MESES[MESES.index(k)] for k in m) or "ninguno")
    print("\nComparación con la ANA (cuenca total en la desembocadura, 1956-2009; aquí Puente Huancané, "
          "3 510 km², 1990-2020, otro método de oferta)\n", cmp_.round(2).to_string())


def leyenda(eje_leyenda, eje, columnas):
    """Leyenda del panel en una franja propia, bajo el eje."""
    eje_leyenda.axis("off")
    h, e = eje.get_legend_handles_labels()
    eje_leyenda.legend(h, e, loc="center", ncols=columnas, columnspacing=0.8, fontsize=6.3, handlelength=1.2,
                       borderaxespad=0)


def figura(b):
    """Dos paneles: balance mensual en Puente Huancané con los tres criterios y garantía por punto."""
    x = np.arange(12)
    fig = estilo.figura(7.6)
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 0.26], width_ratios=[1.2, 1])
    axs = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])]
    p = b[b.punto == "Puente Huancané"].set_index("mes").loc[MESES]
    ag, pob = p.d_agricola_m3s.to_numpy(), p.d_poblacional_m3s.to_numpy()
    d = ag + pob
    axs[0].bar(x, ag, 0.7, color="#fdae6b", label="Demanda agrícola")
    axs[0].bar(x, pob, 0.7, bottom=ag, color="#cb181d", label="Demanda poblacional")
    axs[0].plot(x, d + p.qeco5_m3s, ls="none", marker="_", ms=9, mew=1.6, color="#2ca02c", label="Demanda + Qeco5")
    axs[0].plot(x, d + p.qeco15_m3s, ls="none", marker="s", ms=3, mfc="white", mec="#252525", mew=0.9,
                label="Demanda + Qeco15")
    axs[0].plot(x, d + p.qeco95_m3s, ls="none", marker="D", ms=3.2, mfc="white", mec="#7a3b9a", mew=0.9,
                label="Demanda + Qeco95")
    axs[0].plot(x, p.oferta75_m3s, "-o", color=estilo.C_SIM, ms=3, lw=1.0, label="Oferta al 75 %")
    for k, xi in enumerate(x[(p.superavit_qeco95_m3s < 0).to_numpy()]):
        axs[0].axvspan(xi - 0.5, xi + 0.5, color="#d62728", alpha=0.13, lw=0,
                       label="Oferta menor que demanda + Qeco95" if k == 0 else None)
    # Eje recortado en ymax para que se vean los meses secos; la oferta que lo supera se anota sobre el borde
    ymax = 9.8
    axs[0].set_ylim(0, ymax)
    series = [(p.oferta75_m3s.to_numpy(), estilo.C_SIM), (d + p.qeco15_m3s.to_numpy(), "#252525"),
              (d + p.qeco95_m3s.to_numpy(), "#7a3b9a")]
    for i, xi in enumerate(x):
        fuera = [(v[i], color) for v, color in series if v[i] > ymax]
        for k, (v, color) in enumerate(fuera):
            axs[0].annotate(estilo.coma(v, 1), xy=(xi, ymax), xytext=(0, -1 - 7 * k), textcoords="offset points",
                            ha="center", va="top", fontsize=5.5, color=color)
    estilo.eje_coma(axs[0].yaxis)
    axs[0].grid(alpha=0.3, lw=0.4, axis="y")
    axs[0].set_xticks(x, estilo.MESES)
    axs[0].set_xlim(-0.6, 11.6)
    axs[0].set_ylabel("Caudal (m³/s)")
    leyenda(fig.add_subplot(gs[1, 0]), axs[0], 2)
    axs[1].plot(x, p.garantia_qeco5_pct, "-o", ms=3, lw=1.8, color="#2ca02c", label="Puente Huancané, Qeco5")
    axs[1].plot(x, p.garantia_qeco15_pct, "-s", ms=3, lw=1.8, color="#252525", label="Puente Huancané, Qeco15")
    axs[1].plot(x, p.garantia_qeco95_pct, "-D", ms=3, lw=1.8, color="#7a3b9a", label="Puente Huancané, Qeco95")
    for punto, color in zip(list(PUNTOS)[1:], ["#6baed6", "#3182bd", "#fd8d3c", "#31a354"]):
        s_ = b[b.punto == punto].set_index("mes").loc[MESES]
        axs[1].plot(x, s_.garantia_qeco95_pct, lw=0.7, color=color, label=f"{punto}, Qeco95")
    axs[1].set_xticks(x, estilo.MESES)
    axs[1].set_ylim(-3, 103)
    axs[1].set_ylabel("Garantía (% de los años)")
    axs[1].grid(alpha=0.3, lw=0.4)
    leyenda(fig.add_subplot(gs[1, 1]), axs[1], 2)
    for ax in axs:
        ax.tick_params(axis="x", labelsize=5.5)
    estilo.rotular(axs, ["(a) Puente Huancané", "(b) Garantía mensual"])
    estilo.guardar(fig, FIG / "balance_oferta_demanda.png")


if __name__ == "__main__":
    main()
