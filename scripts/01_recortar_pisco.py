"""Recorta PISCOp v3.0 (lluvia diaria) y PISCOt v1.2 (Tmax y Tmin diarias) a la cuenca del río Huancané.

Fuentes (Figshare, SENAMHI):
- PISCOp v3.0 diaria, 1981-2025: artículo 32411886, archivo PISCOp_d.nc
  (MD5 fa890d7f8f863e199a172118c1ec4847).
- PISCOt v1.2 diaria, 1981-2020: https://ndownloader.figshare.com/files/40343707 (Tmax)
  y https://ndownloader.figshare.com/files/40343728 (Tmin).

Uso:
    python scripts/01_recortar_pisco.py RUTA_PISCOp_d.nc RUTA_tmax.nc RUTA_tmin.nc
Salidas: data/interim/piscop_huancane.nc (lluvia) y data/interim/piscot_huancane.nc (Tmax y Tmin)
"""
import sys
from pathlib import Path

import pandas as pd
import xarray as xr

RAIZ = Path(__file__).resolve().parents[1]
# Límites de la cuenca (CAMELS-PE PE_210201) con 0,25° de margen.
LON_MIN, LON_MAX = -70.40, -69.05
LAT_MIN, LAT_MAX = -15.60, -14.25


def recortar(da):
    return da.sel(longitude=slice(LON_MIN, LON_MAX), latitude=slice(LAT_MAX, LAT_MIN))


def main(ruta_p, ruta_tx, ruta_tn):
    p = xr.open_dataset(ruta_p)["precipitation"]
    # Z1 es el número de día desde 1981-01-01 (1 = primer día).
    p = p.assign_coords(Z1=pd.Timestamp("1981-01-01") + pd.to_timedelta(p["Z1"].values - 1, unit="D"))
    p = recortar(p.rename(Z1="time")).rename("prec")

    tx = recortar(xr.open_dataset(ruta_tx)["tmax"])
    tn = recortar(xr.open_dataset(ruta_tn)["tmin"])

    ds = xr.Dataset({"prec": p.load()})
    ds_t = xr.Dataset({"tmax": tx.load(), "tmin": tn.load()})
    ds.attrs["fuente"] = "PISCOp v3.0 diaria (SENAMHI, Figshare 32411886)"
    ds_t.attrs["fuente"] = "PISCOt v1.2 diaria (SENAMHI, Figshare 40343707 y 40343728)"

    salida = RAIZ / "data" / "interim"
    salida.mkdir(parents=True, exist_ok=True)
    ds.to_netcdf(salida / "piscop_huancane.nc")
    ds_t.to_netcdf(salida / "piscot_huancane.nc")
    print("prec:", dict(ds.sizes), str(ds.time.values[0])[:10], str(ds.time.values[-1])[:10])
    print("temp:", dict(ds_t.sizes), str(ds_t.time.values[0])[:10], str(ds_t.time.values[-1])[:10])


if __name__ == "__main__":
    main(*sys.argv[1:4])
