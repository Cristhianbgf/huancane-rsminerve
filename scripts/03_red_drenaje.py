"""Red de drenaje y cuenca hasta Puente Huancané; lista de confluencias principales.

Usa pyflwdir (llenado de depresiones por priority-flood y direcciones D8).
Entrada: data/interim/dem_utm19s_30m.tif
Salidas: data/interim/upa_km2.tif (área drenada) y data/interim/cuenca.tif
Uso: python scripts/03_red_drenaje.py [rama_min_km2]
"""
import sys
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import AREA_CAMELS_KM2, INT, cargar_flujo, salida_estacion  # noqa: E402

RAMA_MIN_KM2 = float(sys.argv[1]) if len(sys.argv) > 1 else 250.0


def main():
    flw, perfil = cargar_flujo()
    upa = flw.upstream_area(unit="km2")
    idx_sal, dist = salida_estacion(upa, perfil["transform"])
    cuenca = flw.basins(idxs=np.array([idx_sal])) > 0
    area = upa.flat[idx_sal]
    print(f"Salida a {dist:.0f} m de la estación. Área {area:.1f} km² frente a "
          f"{AREA_CAMELS_KM2} km² de CAMELS-PE ({100 * (area / AREA_CAMELS_KM2 - 1):+.1f} %)")

    p = perfil.copy()
    p.update(dtype="float32", nodata=-9999.0, compress="deflate")
    with rasterio.open(INT / "upa_km2.tif", "w", **p) as dst:
        dst.write(np.where(upa < 0, -9999.0, upa).astype("float32"), 1)
    p.update(dtype="uint8", nodata=0)
    with rasterio.open(INT / "cuenca.tif", "w", **p) as dst:
        dst.write(cuenca.astype("uint8"), 1)

    # Confluencias: celdas de la cuenca que reciben dos o más ramas >= RAMA_MIN_KM2.
    ds = flw.idxs_ds
    plano_upa = upa.ravel()
    ramas = np.nonzero((plano_upa >= RAMA_MIN_KM2) & cuenca.ravel())[0]
    ramas = ramas[ds[ramas] != ramas]
    n_entr = np.bincount(ds[ramas], minlength=plano_upa.size)
    conf = np.nonzero((n_entr >= 2) & cuenca.ravel())[0]
    a_ll = Transformer.from_crs(32719, 4326, always_xy=True)
    print(f"\nConfluencias con ramas >= {RAMA_MIN_KM2:.0f} km²:")
    for i in sorted(conf, key=lambda k: -plano_upa[k]):
        entr = sorted(plano_upa[ramas[ds[ramas] == i]], reverse=True)
        r, c = divmod(int(i), upa.shape[1])
        lon, lat = a_ll.transform(*(perfil["transform"] * (c + 0.5, r + 0.5)))
        print(f"  lat {lat:.4f} lon {lon:.4f} | aguas abajo {plano_upa[i]:7.1f} km² | ramas "
              + ", ".join(f"{e:.0f}" for e in entr))


if __name__ == "__main__":
    main()
