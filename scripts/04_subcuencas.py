"""Cuatro subcuencas del río Huancané y su red de ríos.

Salidas de subcuenca:
- SC1 y SC2: las dos ramas que llegan a la confluencia B (lat -14.9110, lon -69.8632).
- SC3: la rama este que llega a la confluencia A (lat -15.0477, lon -69.7926).
- SC4: intercuenca desde B y A hasta Puente Huancané.
Las confluencias salen de scripts/03_red_drenaje.py (ramas >= 250 km²).

Entrada: data/interim/dem_utm19s_30m.tif
Salidas: data/processed/subcuencas.gpkg (capas «subcuencas» y «rios»)
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.features import shapes
from shapely.geometry import shape
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import AREA_CAMELS_KM2, INT, RAIZ, cargar_flujo, salida_estacion  # noqa: E402

CONF_A = (-15.0477, -69.7926)
CONF_B = (-14.9110, -69.8632)
RAMA_MIN_KM2 = 250.0
RIO_MIN_KM2 = 20.0


def celda(lat, lon, transform, shape_):
    x, y = Transformer.from_crs(4326, 32719, always_xy=True).transform(lon, lat)
    col, fila = ~transform * (x, y)
    return int(np.ravel_multi_index((int(fila), int(col)), shape_))


def entrantes(i, flw, upa):
    """Celdas con área drenada >= RAMA_MIN_KM2 que desaguan en la celda i, de mayor a menor."""
    plano = upa.ravel()
    cand = np.nonzero((flw.idxs_ds == i) & (plano >= RAMA_MIN_KM2))[0]
    cand = cand[cand != i]
    return cand[np.argsort(-plano[cand])]


def main():
    flw, perfil = cargar_flujo()
    upa = flw.upstream_area(unit="km2")
    t, forma = perfil["transform"], upa.shape
    sal, _ = salida_estacion(upa, t)
    a, b = celda(*CONF_A, t, forma), celda(*CONF_B, t, forma)
    ent_a, ent_b = entrantes(a, flw, upa), entrantes(b, flw, upa)
    assert len(ent_a) == 2 and len(ent_b) == 2, "Las confluencias no reciben dos ramas"
    # Orden: SC1, SC2 (ramas de B), SC3 (rama este de A, la menor), SC4 (salida).
    salidas = np.array([ent_b[0], ent_b[1], ent_a[1], sal])
    ids = flw.basins(idxs=salidas, ids=np.arange(1, 5, dtype=np.int32))

    with rasterio.open(INT / "dem_utm19s_30m.tif") as src:
        elv = src.read(1)
    a_ll = Transformer.from_crs(32719, 4326, always_xy=True)
    filas = []
    for k in range(1, 5):
        m = ids == k
        geom = unary_union([shape(g) for g, v in shapes(m.astype("uint8"), mask=m, transform=t) if v == 1])
        r, c = np.unravel_index(salidas[k - 1], forma)
        lon, lat = a_ll.transform(*(t * (c + 0.5, r + 0.5)))
        filas.append({"id": f"SC{k}", "area_km2": round(m.sum() * t.a * t.a / 1e6, 1),
                      "elev_media_m": round(float(elv[m].mean()), 0),
                      "elev_min_m": round(float(elv[m].min()), 0), "elev_max_m": round(float(elv[m].max()), 0),
                      "salida_lat": round(lat, 4), "salida_lon": round(lon, 4), "geometry": geom})
    sub = gpd.GeoDataFrame(filas, crs="EPSG:32719")

    cuenca = ids > 0
    rios = gpd.GeoDataFrame.from_features(
        flw.vectorize(mask=(upa >= RIO_MIN_KM2) & cuenca, uparea=upa), crs="EPSG:32719")

    salida = RAIZ / "data" / "processed" / "subcuencas.gpkg"
    salida.parent.mkdir(parents=True, exist_ok=True)
    sub.to_file(salida, layer="subcuencas", driver="GPKG")
    rios.to_file(salida, layer="rios", driver="GPKG")
    print(sub.drop(columns="geometry").to_string(index=False))
    total = sub.area_km2.sum()
    print(f"Total {total:.1f} km² frente a {AREA_CAMELS_KM2} km² de CAMELS-PE "
          f"({100 * (total / AREA_CAMELS_KM2 - 1):+.1f} %); tramos de río: {len(rios)}")


if __name__ == "__main__":
    main()
