"""Series diarias por subcuenca (lluvia, temperatura y ETP) y caudal observado, en formato de RS MINERVE.

- Lluvia (PISCOp v3.0) y temperatura (PISCOt v1.2): promedio de las celdas de 0,1° pesado por el área
  de cada celda dentro de la subcuenca.
- ETP: Hargreaves-Samani (FAO-56, ec. 52) por subcuenca, multiplicada por un factor mensual que iguala
  el promedio de cuenca a PISCOeo_pm v1.0 (Penman-Monteith, `pet` de CAMELS-PE) en 1981-2016.
- Caudal observado: CAMELS-PE `flow_obs` (mm/día) pasado a m³/s con el área de CAMELS-PE.

Uso: python scripts/05_series_subcuencas.py RUTA_CAMELS_PE
Salidas: data/processed/series_subcuencas.csv, data/processed/factor_etp.csv,
         model/datos_rsminerve.csv
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import xarray as xr
from shapely.geometry import box

RAIZ = Path(__file__).resolve().parents[1]
INT, PROC = RAIZ / "data" / "interim", RAIZ / "data" / "processed"
GAUGE = "PE_210201"
AREA_CAMELS_KM2 = 3549.968
INICIO, FIN = "1981-01-01", "2020-12-31"


def pesos_celdas(lat, lon, sub_utm):
    """Matriz (subcuenca, celda) con la fracción del área de la subcuenca que cae en cada celda."""
    d = 0.05
    celdas = gpd.GeoDataFrame(
        {"i": np.repeat(np.arange(len(lat)), len(lon)), "j": np.tile(np.arange(len(lon)), len(lat))},
        geometry=[box(x - d, y - d, x + d, y + d) for y in lat for x in lon], crs="EPSG:4326").to_crs(sub_utm.crs)
    pesos = {}
    for _, s in sub_utm.iterrows():
        inter = celdas.intersection(s.geometry).area
        w = np.zeros((len(lat), len(lon)))
        w[celdas.i, celdas.j] = inter / s.geometry.area
        pesos[s.id] = w
    return pesos


def promedio(da, w):
    return (da * xr.DataArray(w, dims=("latitude", "longitude"))).sum(("latitude", "longitude")) / w.sum()


def radiacion_extraterrestre(lat_deg, doy):
    """Ra en mm/día equivalentes (FAO-56, ec. 21, multiplicada por 0,408)."""
    phi = np.deg2rad(lat_deg)
    dr = 1 + 0.033 * np.cos(2 * np.pi * doy / 365)
    dec = 0.409 * np.sin(2 * np.pi * doy / 365 - 1.39)
    ws = np.arccos(-np.tan(phi) * np.tan(dec))
    ra = 24 * 60 / np.pi * 0.0820 * dr * (ws * np.sin(phi) * np.sin(dec) + np.cos(phi) * np.cos(dec) * np.sin(ws))
    return 0.408 * ra


def hargreaves(tmax, tmin, lat_deg, fechas):
    tmed = (tmax + tmin) / 2
    ra = radiacion_extraterrestre(lat_deg, fechas.day_of_year.values)
    return 0.0023 * (tmed + 17.8) * np.sqrt(np.clip(tmax - tmin, 0, None)) * ra


def main(ruta_camels):
    sub = gpd.read_file(PROC / "subcuencas.gpkg", layer="subcuencas")
    cent = sub.geometry.representative_point()
    cent_ll = gpd.GeoSeries(cent, crs=sub.crs).to_crs(4326)
    p = xr.open_dataset(INT / "piscop_huancane.nc")["prec"].sel(time=slice(INICIO, FIN))
    t = xr.open_dataset(INT / "piscot_huancane.nc").sel(time=slice(INICIO, FIN))
    wp = pesos_celdas(p.latitude.values, p.longitude.values, sub)
    wt = pesos_celdas(t.latitude.values, t.longitude.values, sub)
    fechas = pd.DatetimeIndex(p.time.values)

    series, area = {}, dict(zip(sub.id, sub.area_km2))
    for k, s in sub.iterrows():
        for nombre, w in (("P", wp[s.id]), ("T", wt[s.id])):
            print(f"{s.id} pesos {nombre}: suma {w.sum():.3f}, celdas {int((w > 0).sum())}")
        tx = promedio(t["tmax"], wt[s.id]).values
        tn = promedio(t["tmin"], wt[s.id]).values
        series[s.id] = pd.DataFrame({
            "P": promedio(p, wp[s.id]).values, "Tmax": tx, "Tmin": tn, "T": (tx + tn) / 2,
            "ETP_hg": hargreaves(tx, tn, cent_ll.iloc[k].y, fechas)}, index=fechas)

    # Factor mensual de ETP: Penman-Monteith (CAMELS-PE) / Hargreaves, promedio de cuenca 1981-2016.
    cam = pd.read_csv(Path(ruta_camels) / "03_timeseries" / "by_catchment" / f"{GAUGE}.csv",
                      parse_dates=["date"], index_col="date")
    a_tot = sum(area.values())
    hg_cuenca = sum(series[i]["ETP_hg"] * area[i] for i in series) / a_tot
    comun = pd.concat([hg_cuenca.rename("hg"), cam["pet"].rename("pm")], axis=1).loc["1981":"2016"].dropna()
    factor = (comun.groupby(comun.index.month).mean().pipe(lambda m: m["pm"] / m["hg"])).rename("factor")
    factor.index.name = "mes"
    for i in series:
        series[i]["ETP"] = series[i]["ETP_hg"] * factor.reindex(series[i].index.month).values

    q = cam["flow_obs"].loc[INICIO:FIN] * AREA_CAMELS_KM2 * 1000 / 86400  # mm/día -> m³/s

    PROC.mkdir(parents=True, exist_ok=True)
    largo = pd.concat({i: df for i, df in series.items()}, names=["subcuenca", "fecha"]).reset_index()
    largo.to_csv(PROC / "series_subcuencas.csv", index=False, float_format="%.4f")
    factor.round(4).to_csv(PROC / "factor_etp.csv")

    # Formato CSV de RS MINERVE (manual técnico, «Database formats»): una estación por subcuenca
    # en su punto representativo, con P, T y ETP; y la estación de aforo con el caudal observado.
    col, cab = {}, []
    for k, s in sub.iterrows():
        x, y, z = cent.iloc[k].x, cent.iloc[k].y, s.elev_media_m
        for sensor, cat, uni, interp in (("P", "Precipitation", "mm/d", "ConstantAfter"),
                                         ("T", "Temperature", "C", "Linear"),
                                         ("ETP", "ETP", "mm/d", "ConstantAfter")):
            cab.append([f"Est_{s.id}", f"{x:.0f}", f"{y:.0f}", f"{z:.0f}", sensor, cat, uni, interp])
            col[(s.id, sensor)] = series[s.id][sensor].round(3)
    est = gpd.GeoSeries.from_xy([-69.795], [-15.213], crs=4326).to_crs(sub.crs).iloc[0]
    cab.append(["Puente_Huancane", f"{est.x:.0f}", f"{est.y:.0f}", "3819", "Qobs", "Flow", "m3/s", "ConstantAfter"])
    col[("obs", "Q")] = q.round(3)
    datos = pd.DataFrame(col).reindex(fechas)
    etiquetas = ["Station", "X", "Y", "Z", "Sensor", "Category", "Unit", "Interpolation"]
    filas = [[etiquetas[r]] + [c[r] for c in cab] for r in range(len(etiquetas))]
    for f, fila in zip(datos.index, datos.itertuples(index=False)):
        filas.append([f.strftime("%d.%m.%Y %H:%M:%S")] + ["NA" if pd.isna(v) else f"{v:g}" for v in fila])
    (RAIZ / "model").mkdir(exist_ok=True)
    with open(RAIZ / "model" / "datos_rsminerve.csv", "w", encoding="utf-8", newline="") as fh:
        fh.write("\n".join(",".join(r) for r in filas) + "\n")

    # Resumen para revisión.
    anual = {i: df.resample("YE").sum(min_count=360)[["P", "ETP"]].mean() for i, df in series.items()}
    print("\nFactor mensual ETP (PM/HG):", " ".join(f"{m}:{v:.2f}" for m, v in factor.items()))
    for i in series:
        print(f"{i}: P {anual[i]['P']:.0f} mm/año, ETP {anual[i]['ETP']:.0f} mm/año, "
              f"T media {series[i]['T'].mean():.1f} °C")
    p_cuenca = sum(series[i]["P"] * area[i] for i in series) / a_tot
    comp = pd.concat([p_cuenca.rename("v3"), cam["prec"].rename("camels_v21")], axis=1).loc[INICIO:FIN]
    print(f"P media de cuenca: PISCOp v3.0 {comp.v3.resample('YE').sum().mean():.0f} mm/año, "
          f"CAMELS-PE (PISCOp v2.1) {comp.camels_v21.resample('YE').sum().mean():.0f} mm/año; "
          f"correlación diaria {comp.corr().iloc[0, 1]:.2f}")
    print(f"Caudal observado: {q.notna().sum()} días con dato, media {q.mean():.1f} m³/s")


if __name__ == "__main__":
    main(sys.argv[1])
