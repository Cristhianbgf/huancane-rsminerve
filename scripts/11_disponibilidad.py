"""Disponibilidad hídrica: caudal medio mensual, caudal mensual al 75 % de persistencia y volumen anual.

Se calcula con el caudal simulado por el modelo calibrado en los años hidrológicos sep-1990 a ago-2020
(30 años), en la salida de cada subcuenca y en Puente Huancané.

Persistencia: posición de graficación de Weibull, P = m / (n + 1), con los caudales medios mensuales
de cada mes ordenados de mayor a menor; el Q75 es el caudal igualado o superado el 75 % de los años.

Corrección mensual. En Puente Huancané, con los meses aforados (al menos 25 días con
dato), se calculan por mes del año f75 = Q75 obs / Q75 sim y fmed = Q medio obs / Q medio sim. f75 se
aplica al Q75 y fmed al caudal medio y a los volúmenes de cada punto. Validación: los años hidrológicos
se parten en pares e impares; los factores de una mitad se aplican a la otra y el Q75 corregido debe
caer dentro del intervalo del 90 % del observado de esa mitad (remuestreo de años) en al menos 10 de 12
meses, en las dos mitades. La corrección solo se aplica si pasa esa validación; si no, la disponibilidad
es la simulada (factores = 1) y los factores quedan en el archivo como diagnóstico.

Estructura según HUANCANE_ESTRUCTURA (estructuras.py).
Entrada: results/<e>/caudales_simulados.csv (de 09_evaluar.py)
Salidas en results/<e>/: factores_correccion.csv, validacion_correccion.csv, contraste_q75_estacion.csv,
disponibilidad_mensual.csv, volumen_anual.csv; figura figures/<e>/disponibilidad_q75.png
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
RES, FIG = RUTAS["resultados"], RUTAS["figuras"]
INICIO, FIN = "1990-09-01", "2020-08-31"
MIN_DIAS_OBS = 25
N_BOOT = 2000
MIN_MESES_DENTRO = 10
MESES = [9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8]  # año hidrológico
NOMBRE_MES = {1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
              7: "Jul", 8: "Ago", 9: "Set", 10: "Oct", 11: "Nov", 12: "Dic"}
# Puntos de interés: (columnas que se suman, área drenada en km²)
PUNTOS = {
    "SC1": (["Q_SC1"], 929.5),
    "SC2": (["Q_SC2"], 907.7),
    "Confluencia B (SC1+SC2)": (["Q_SC1", "Q_SC2"], 1837.2),
    "SC3": (["Q_SC3"], 1105.6),
    "Confluencia A (SC1+SC2+SC3)": (["Q_SC1", "Q_SC2", "Q_SC3"], 2942.8),
    # SC4 es la intercuenca que llega a la estación: se da su aporte propio
    "SC4 (aporte propio)": (["Q_SC4"], 567.1),
    "Puente Huancané": (["Q_salida"], 3509.9),
}


def persistencia(x, p=0.75):
    """Caudal igualado o superado con probabilidad p (Weibull)."""
    return float(np.quantile(np.asarray(x, float), 1 - p, method="weibull"))


def intervalo(x, rng):
    """Intervalo del 90 % del Q75 por remuestreo de años (incertidumbre de muestreo)."""
    x = np.asarray(x, float)
    boot = [persistencia(rng.choice(x, len(x))) for _ in range(N_BOOT)]
    return np.percentile(boot, [5, 95])


def anio_hidrologico(idx):
    return np.where(idx.month >= 9, idx.year, idx.year - 1)


def factores(m):
    """f75 y fmed por mes del año a partir de meses aforados (columnas Q_obs y Q_salida)."""
    filas = {}
    for mes in MESES:
        x = m[m.index.month == mes]
        filas[mes] = {"f75": persistencia(x.Q_obs) / persistencia(x.Q_salida),
                      "fmed": x.Q_obs.mean() / x.Q_salida.mean(), "n_meses": len(x)}
    return pd.DataFrame.from_dict(filas, orient="index")


def validar(m, rng):
    """Validación cruzada por años pares e impares."""
    paridad = anio_hidrologico(m.index) % 2
    filas = []
    for mitad in (0, 1):
        ajuste, prueba = m[paridad != mitad], m[paridad == mitad]
        f = factores(ajuste)
        for mes in MESES:
            x = prueba[prueba.index.month == mes]
            o, s = persistencia(x.Q_obs), persistencia(x.Q_salida)
            c = s * f.loc[mes, "f75"]
            lo, hi = intervalo(x.Q_obs, rng)
            filas.append({"mitad_prueba": "pares" if mitad == 0 else "impares", "mes": mes, "n_meses": len(x),
                          "Q75_obs": o, "p05": lo, "p95": hi, "Q75_sin_corregir": s, "Q75_corregido": c,
                          "dif_sin_corregir_%": 100 * (s - o) / o, "dif_corregido_%": 100 * (c - o) / o,
                          "dentro_sin_corregir": bool(lo <= s <= hi), "dentro_corregido": bool(lo <= c <= hi)})
    return pd.DataFrame(filas)


def main():
    rng = np.random.default_rng(20261208)
    d = pd.read_csv(RES / "caudales_simulados.csv", parse_dates=["fecha"], index_col="fecha").loc[INICIO:FIN]
    suma = d[["Q_SC1", "Q_SC2", "Q_SC3", "Q_SC4"]].sum(axis=1)
    assert np.allclose(suma, d.Q_salida, atol=1e-3), "Q_salida no es la suma de las subcuencas"

    # Meses aforados en la estación: media observada y simulada sobre los mismos días
    v = d[["Q_obs", "Q_salida"]].dropna()
    g = v.groupby(v.index.to_period("M"))
    m = g.mean()[g.size() >= MIN_DIAS_OBS]
    m.index = m.index.to_timestamp()

    val = validar(m, rng)
    val.to_csv(RES / "validacion_correccion.csv", index=False, float_format="%.3f")
    resumen = val.groupby("mitad_prueba")[["dentro_sin_corregir", "dentro_corregido"]].sum()
    cumple = bool((resumen.dentro_corregido >= MIN_MESES_DENTRO).all())

    f = factores(m)
    f.index.name = "mes"
    f["aplicado"] = cumple
    f.loc[MESES].to_csv(RES / "factores_correccion.csv", float_format="%.3f")
    print("Factores de corrección por mes\n", f.loc[MESES].round(3).to_string())
    if not cumple:
        f[["f75", "fmed"]] = 1.0
    etiqueta = "corregido" if cumple else "simulado"

    con = []
    for mes in MESES:
        x = m[m.index.month == mes]
        o, s = persistencia(x.Q_obs), persistencia(x.Q_salida)
        lo, hi = intervalo(x.Q_obs, rng)
        con.append({"mes": mes, "n_meses": len(x), "Q75_obs_m3s": o, "Q75_obs_p05": lo, "Q75_obs_p95": hi,
                    "Q75_sim_m3s": s, "dif_pct": 100 * (s - o) / o, "dentro_ic90": bool(lo <= s <= hi),
                    "Qmedio_obs_m3s": x.Q_obs.mean(), "Qmedio_sim_m3s": x.Q_salida.mean()})
    con = pd.DataFrame(con)
    con.to_csv(RES / "contraste_q75_estacion.csv", index=False, float_format="%.3f")

    # Disponibilidad por punto, sin corregir y corregida
    mensual = d.resample("MS").mean()
    filas, anual = [], []
    for punto, (cols, area) in PUNTOS.items():
        q = mensual[cols].sum(axis=1)
        for mes in MESES:
            x = q[q.index.month == mes]
            seg = x.index.days_in_month.to_numpy().mean() * 86400
            q75, qm = persistencia(x), x.mean()
            q75c, qmc = q75 * f.loc[mes, "f75"], qm * f.loc[mes, "fmed"]
            filas.append({"punto": punto, "area_km2": area, "mes": mes, "n_anios": len(x),
                          "Q_medio_sim_m3s": qm, "Q75_sim_m3s": q75,
                          "Q_medio_m3s": qmc, "Q75_m3s": q75c,
                          "V_medio_hm3": qmc * seg / 1e6, "V75_hm3": q75c * seg / 1e6})
        # Volumen anual corregido: cada mes de cada año escalado por su fmed
        vm = q * q.index.month.map(f.fmed).to_numpy() * q.index.days_in_month.to_numpy() * 86400 / 1e6
        vol = vm.groupby(anio_hidrologico(vm.index)).sum()
        anual.append({"punto": punto, "area_km2": area, "V_medio_hm3": vol.mean(),
                      "V75_anual_hm3": persistencia(vol), "V_min_hm3": vol.min(), "V_max_hm3": vol.max(),
                      "lamina_mm": vol.mean() / area * 1000})
    disp = pd.DataFrame(filas)
    vol = pd.DataFrame(anual)
    vol["suma_V75_mensual_hm3"] = vol.punto.map(disp.groupby("punto", sort=False).V75_hm3.sum())
    disp.to_csv(RES / "disponibilidad_mensual.csv", index=False, float_format="%.3f")
    vol.to_csv(RES / "volumen_anual.csv", index=False, float_format="%.1f")

    # Figura: estación (observado, simulado y corregido) y Q75 corregido por subcuenca
    etiquetas = [NOMBRE_MES[k] for k in MESES]
    x = np.arange(12)
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={"width_ratios": [1.1, 1]})
    e = disp[disp.punto == "Puente Huancané"]
    axs[0].bar(x, e.Q_medio_m3s, color="#c6dbef", label=f"Caudal medio ({etiqueta})")
    axs[0].bar(x, e.Q75_m3s, width=0.5, color="#1f77b4", label=f"Q75 % ({etiqueta})")
    axs[0].errorbar(x, con.Q75_obs_m3s, yerr=[con.Q75_obs_m3s - con.Q75_obs_p05, con.Q75_obs_p95 - con.Q75_obs_m3s],
                    fmt="o", color="#222222", ms=4, capsize=2, lw=0.8, label="Q75 % observado (IC 90 %)")
    if cumple:
        axs[0].plot(x, e.Q75_sim_m3s, "x", color="#d62728", ms=5, label="Q75 % sin corregir")
    axs[0].set_xticks(x, etiquetas)
    axs[0].set_ylabel("Caudal (m³/s)")
    axs[0].set_title("Puente Huancané", fontsize=10)
    axs[0].legend(frameon=False, fontsize=8)
    for punto, color in zip(["SC1", "SC2", "SC3", "Confluencia B (SC1+SC2)"],
                            ["#6baed6", "#3182bd", "#fd8d3c", "#08519c"]):
        s = disp[disp.punto == punto]
        axs[1].plot(x, s.Q75_m3s, marker="o", ms=3, color=color, label=punto)
    axs[1].set_xticks(x, etiquetas)
    axs[1].set_yscale("log")
    axs[1].set_ylabel(f"Q75 % {etiqueta} (m³/s)")
    axs[1].set_title("Salida de subcuencas (sin aforo)", fontsize=10)
    axs[1].legend(frameon=False, fontsize=8)
    axs[1].grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(FIG / "disponibilidad_q75.png", dpi=150)
    plt.close(fig)

    pd.set_option("display.width", 200)
    print("\nValidación cruzada (meses dentro del IC 90 % de la mitad de prueba)\n", resumen.to_string())
    print(val.round(2).to_string(index=False))
    print(f"\nCriterio de la corrección (>= {MIN_MESES_DENTRO} de 12 meses en ambas mitades):",
          "CUMPLE, se aplica" if cumple else "NO CUMPLE, no se aplica")
    tabla = disp.pivot(index="mes", columns="punto", values="Q75_m3s").loc[MESES, list(PUNTOS)]
    print(f"\nQ75 % mensual {etiqueta} (m3/s)\n", tabla.round(2).to_string())
    print(f"\nVolumen anual {etiqueta} (hm3)\n", vol.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
