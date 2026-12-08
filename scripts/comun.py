"""Rutas, constantes y funciones compartidas por los scripts de delimitación."""
from pathlib import Path

import numpy as np
import pyflwdir
import rasterio
from pyproj import Transformer

RAIZ = Path(__file__).resolve().parents[1]
INT = RAIZ / "data" / "interim"
# Estación Puente Huancane (CAMELS-PE PE_210201).
LAT_EST, LON_EST = -15.213, -69.795
AREA_CAMELS_KM2 = 3549.968


def cargar_flujo():
    """Direcciones de flujo D8 con llenado de depresiones (priority-flood) sobre el DEM en UTM 19S."""
    with rasterio.open(INT / "dem_utm19s_30m.tif") as src:
        elv = src.read(1)
        perfil = src.profile
        nodata, transform = src.nodata, src.transform
    # Los ceros del borde vienen de la reproyección: se tratan como sin dato.
    elv = np.where(elv <= 0, nodata, elv).astype("float32")
    flw = pyflwdir.from_dem(data=elv, nodata=nodata, transform=transform, latlon=False, outlets="edge")
    return flw, perfil


def salida_estacion(upa, transform, radio_m=1000.0, tolerancia=0.05):
    """Celda más cercana a la estación cuya área drenada difiere menos de `tolerancia` del área publicada.

    No se usa `flw.snap`, que sigue el flujo aguas abajo y desde la celda de la estación cae en otro cauce.
    """
    x, y = Transformer.from_crs(4326, 32719, always_xy=True).transform(LON_EST, LAT_EST)
    col, fila = ~transform * (x, y)
    n = int(radio_m / transform.a)
    f0, c0 = int(fila) - n, int(col) - n
    ventana = upa[f0:f0 + 2 * n + 1, c0:c0 + 2 * n + 1]
    ff, cc = np.nonzero(np.abs(ventana / AREA_CAMELS_KM2 - 1) < tolerancia)
    if len(ff) == 0:
        raise RuntimeError("Ninguna celda cercana tiene un área drenada parecida a la publicada")
    dist = np.hypot(ff - (fila - f0 - 0.5), cc - (col - c0 - 0.5)) * transform.a
    k = int(np.argmin(dist))
    return int(np.ravel_multi_index((f0 + ff[k], c0 + cc[k]), upa.shape)), float(dist[k])
