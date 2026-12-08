"""Une las teselas de Copernicus GLO-30, recorta a la cuenca y reproyecta a UTM 19S (30 m).

Entrada: data/raw/dem/Copernicus_DSM_COG_10_*_DEM.tif
  (https://copernicus-dem-30m.s3.amazonaws.com, teselas S15/S16 y W070/W071).
Salida: data/interim/dem_utm19s_30m.tif
"""
from pathlib import Path

import rasterio
from rasterio.merge import merge
from rasterio.warp import Resampling, calculate_default_transform, reproject

RAIZ = Path(__file__).resolve().parents[1]
CRS_UTM = "EPSG:32719"
# Límites de la cuenca (CAMELS-PE PE_210201) con 0,1° de margen.
BBOX = (-70.26, -15.46, -69.19, -14.39)


def main():
    teselas = sorted((RAIZ / "data" / "raw" / "dem").glob("Copernicus_DSM_COG_10_*_DEM.tif"))
    fuentes = [rasterio.open(t) for t in teselas]
    mosaico, transf = merge(fuentes, bounds=BBOX)
    perfil = fuentes[0].profile.copy()
    perfil.update(height=mosaico.shape[1], width=mosaico.shape[2], transform=transf,
                  driver="GTiff", compress="deflate", tiled=True)
    for f in fuentes:
        f.close()

    t_utm, w, h = calculate_default_transform(perfil["crs"], CRS_UTM, perfil["width"],
                                              perfil["height"], *BBOX, resolution=30)
    destino = RAIZ / "data" / "interim" / "dem_utm19s_30m.tif"
    destino.parent.mkdir(parents=True, exist_ok=True)
    perfil_utm = perfil.copy()
    perfil_utm.update(crs=CRS_UTM, transform=t_utm, width=w, height=h, nodata=-9999.0,
                      dtype="float32")
    with rasterio.open(destino, "w", **perfil_utm) as dst:
        reproject(mosaico[0], rasterio.band(dst, 1), src_transform=transf, src_crs=perfil["crs"],
                  dst_transform=t_utm, dst_crs=CRS_UTM, resampling=Resampling.bilinear,
                  dst_nodata=-9999.0)
    print("DEM UTM:", destino.name, w, "x", h, "celdas de 30 m")


if __name__ == "__main__":
    main()
