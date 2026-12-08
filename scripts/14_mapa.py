"""Mapa de ubicación y subcuencas del río Huancané (Puno, Perú) para la memoria de cálculo.

Qué hace
    Dibuja en coordenadas geográficas (EPSG:4326) el relieve sombreado del DEM, las cuatro subcuencas
    del modelo RS MINERVE, la red de drenaje (grosor según área drenada), la estación Puente Huancané
    y las confluencias A y B. Añade un recuadro de ubicación con el contorno del Perú, rosa de los
    vientos (flecha del norte) y barra de escala.

Insumos
    - data/processed/subcuencas.gpkg, capas "subcuencas" y "rios" (EPSG:32719), generadas por los
      scripts 03 y 04 de este proyecto.
    - data/interim/dem_utm19s_30m.tif, Copernicus GLO-30 (ESA, licencia Copernicus abierta) reproyectado
      a UTM 19S; los ceros del borde se tratan como sin dato.
    - Estación Puente Huancané (CAMELS-PE, PE_210201), constantes de scripts/comun.py.
    - Límites del Perú, nivel ADM2 simplificado de geoBoundaries (CC BY 4.0). Ruta recibida como
      argumento; el archivo no se copia al proyecto.

Salida
    figures/mapa_ubicacion.png (200 dpi, 17 cm de ancho).

Uso
    python scripts/14_mapa.py [ruta_geoboundaries_ADM2.geojson]
"""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from affine import Affine
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter, MultipleLocator
from pyproj import Transformer
from shapely.geometry import Point
from rasterio.enums import Resampling
from rasterio.warp import reproject

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import LAT_EST, LON_EST, RAIZ  # noqa: E402

GPKG = RAIZ / "data" / "processed" / "subcuencas.gpkg"
DEM = RAIZ / "data" / "interim" / "dem_utm19s_30m.tif"
SALIDA = RAIZ / "figures" / "mapa_ubicacion.png"

CONFLUENCIAS = {"A": (-15.0477, -69.7926), "B": (-14.9110, -69.8632)}  # (lat, lon)
COLORES = {"SC1": "#E69F00", "SC2": "#009E73", "SC3": "#CC79A7", "SC4": "#7B6CD9"}
AZUL_RIO = "#08519c"
DESPLAZA_ROTULO = {"SC4": (-0.05, 0.04)}  # evita que el rótulo choque con el de la confluencia A
FACTOR_DEM = 8          # 30 m x 8 = 240 m
MARGEN_GRADOS = 0.06    # marco algo mayor que la cuenca
ANCHO_CM = 17.0
DPI = 200


def coma(valor, decimales=1):
    """Número con coma decimal."""
    return f"{valor:.{decimales}f}".replace(".", ",")


def relieve_sombreado(dem_path, marco):
    """Hillshade del DEM a ~240 m, reproyectado a EPSG:4326 y recortado al marco (lon0, lat0, lon1, lat1)."""
    with rasterio.open(dem_path) as src:
        alto, ancho = src.height // FACTOR_DEM, src.width // FACTOR_DEM
        z = src.read(1, out_shape=(alto, ancho), resampling=Resampling.average).astype("float64")
        transf = src.transform @ src.transform.scale(src.width / ancho, src.height / alto)
        nodata, crs = src.nodata, src.crs
    valido = (z > 0) & (z != nodata)
    z = np.where(valido, z, np.nan)
    # Hillshade clásico (azimut 315, altitud 45) con exageración vertical suave.
    dy, dx = np.gradient(z * 1.5, abs(transf.e), transf.a)
    pend = np.arctan(np.hypot(dx, dy))
    asp = np.arctan2(dy, -dx)
    az, alt = np.radians(315.0), np.radians(45.0)
    hs = np.sin(alt) * np.cos(pend) + np.cos(alt) * np.sin(pend) * np.cos(az - asp + np.pi / 2)
    hs = np.clip(hs, 0, 1)
    hs[~valido] = np.nan

    # Rejilla destino en grados (~0,0022 grados, unos 240 m).
    paso = 0.0022
    lon0, lat0, lon1, lat1 = marco
    n_x, n_y = int(np.ceil((lon1 - lon0) / paso)), int(np.ceil((lat1 - lat0) / paso))
    destino = np.full((n_y, n_x), np.nan, dtype="float32")
    transf_dest = Affine(paso, 0.0, lon0, 0.0, -paso, lat1)
    reproject(
        hs.astype("float32"), destino, src_transform=transf, src_crs=crs,
        dst_transform=transf_dest, dst_crs="EPSG:4326", resampling=Resampling.bilinear,
        src_nodata=np.nan, dst_nodata=np.nan,
    )
    ext = (lon0, lon0 + n_x * paso, lat1 - n_y * paso, lat1)
    return destino, ext


def fmt_lon(x, _pos=None):
    """Longitud oeste en grados y minutos, p. ej. 69°50'O."""
    a = abs(x) + 1e-9
    g, m = int(a), int(round((a - int(a)) * 60))
    if m == 60:
        g, m = g + 1, 0
    return f"{g}°{m:02d}'{'O' if x < 0 else 'E'}"


def fmt_lat(y, _pos=None):
    """Latitud sur en grados y minutos, p. ej. 15°00'S."""
    a = abs(y) + 1e-9
    g, m = int(a), int(round((a - int(a)) * 60))
    if m == 60:
        g, m = g + 1, 0
    return f"{g}°{m:02d}'{'S' if y < 0 else 'N'}"


def halo(ancho=2.0):
    """Contorno blanco para que los rótulos se lean sobre el relieve."""
    return [pe.withStroke(linewidth=ancho, foreground="white")]


def main(ruta_peru):
    sub = gpd.read_file(GPKG, layer="subcuencas").to_crs(4326)
    rios = gpd.read_file(GPKG, layer="rios").to_crs(4326)
    peru = gpd.read_file(ruta_peru).to_crs(4326)
    contorno_peru = peru.geometry.union_all()

    lon_min, lat_min, lon_max, lat_max = sub.total_bounds
    marco = (lon_min - MARGEN_GRADOS, lat_min - MARGEN_GRADOS, lon_max + MARGEN_GRADOS, lat_max + MARGEN_GRADOS)
    hs, ext = relieve_sombreado(DEM, marco)

    lat_c = 0.5 * (marco[1] + marco[3])
    asp_geo = 1.0 / np.cos(np.radians(lat_c))  # corrige la deformación de los grados de longitud
    ancho_in = ANCHO_CM / 2.54
    alto_mapa = (marco[3] - marco[1]) * asp_geo / (marco[2] - marco[0]) * (0.865 * ancho_in)
    fig = plt.figure(figsize=(ancho_in, alto_mapa + 0.45), dpi=DPI)
    ax = fig.add_axes([0.095, 0.045, 0.865, alto_mapa / (alto_mapa + 0.45)])
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7})

    # Relieve en grises claros.
    ax.imshow(hs, extent=ext, origin="upper", cmap="Greys_r", vmin=0.15, vmax=1.05,
              interpolation="bilinear", zorder=0, aspect=asp_geo)

    # Subcuencas: relleno translúcido y borde fino.
    for _, f in sub.iterrows():
        gpd.GeoSeries([f.geometry], crs=4326).plot(
            ax=ax, facecolor=COLORES[f["id"]], edgecolor="#333333", linewidth=0.5, alpha=0.38, zorder=1)
        gpd.GeoSeries([f.geometry], crs=4326).boundary.plot(ax=ax, color="#333333", linewidth=0.5, zorder=3)

    # Red de drenaje: grosor proporcional a la raíz del área drenada.
    rios = rios.sort_values("uparea")
    anchos = 0.25 + 1.75 * np.sqrt(rios["uparea"] / rios["uparea"].max())
    rios.plot(ax=ax, color=AZUL_RIO, linewidth=anchos, zorder=4, capstyle="round")

    # Rótulos de subcuencas.
    for _, f in sub.iterrows():
        p = f.geometry.representative_point()
        dx, dy = DESPLAZA_ROTULO.get(f["id"], (0.0, 0.0))
        ax.text(p.x + dx, p.y + dy, f"{f['id']} ({coma(f['area_km2'])} km²)", ha="center", va="center", fontsize=7,
                fontweight="bold", color="#111111", path_effects=halo(2.2), zorder=7)

    # Estación y confluencias.
    ax.plot(LON_EST, LAT_EST, marker="^", color="black", markersize=6.5, markeredgecolor="white",
            markeredgewidth=0.5, linestyle="none", zorder=8)
    ax.text(LON_EST + 0.02, LAT_EST - 0.012, "Puente Huancané", fontsize=6.5, ha="left", va="top",
            path_effects=halo(), zorder=8)
    for nombre, (lat, lon) in CONFLUENCIAS.items():
        ax.plot(lon, lat, marker="o", color="#d7191c", markersize=3.2, markeredgecolor="white",
                markeredgewidth=0.4, linestyle="none", zorder=8)
        ax.text(lon + 0.015, lat + 0.012, f"Confluencia {nombre}", fontsize=6, ha="left", va="bottom",
                path_effects=halo(), zorder=8)

    # «Río Huancané» junto al cauce principal, un poco aguas arriba de la estación.
    cerca = rios[rios["uparea"] > 0.8 * rios["uparea"].max()].copy()
    est = Point(*Transformer.from_crs(4326, 32719, always_xy=True).transform(LON_EST, LAT_EST))
    cerca["d"] = cerca.to_crs(32719).geometry.distance(est)
    seg = cerca.sort_values("d").iloc[0].geometry
    pt = seg.interpolate(0.5, normalized=True)
    ax.text(pt.x - 0.012, pt.y + 0.03, "Río Huancané", fontsize=6.5, style="italic", color=AZUL_RIO,
            ha="right", va="bottom", path_effects=halo(), zorder=8)

    # Ejes: grados en el marco, sin títulos de ejes.
    ax.set_xlim(marco[0], marco[2])
    ax.set_ylim(marco[1], marco[3])
    ax.set_aspect(asp_geo)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.xaxis.set_major_locator(MultipleLocator(0.25))
    ax.yaxis.set_major_locator(MultipleLocator(0.25))
    ax.xaxis.set_major_formatter(FuncFormatter(fmt_lon))
    ax.yaxis.set_major_formatter(FuncFormatter(fmt_lat))
    ax.tick_params(labelsize=6.5, length=3, width=0.6, direction="out")
    plt.setp(ax.get_yticklabels(), rotation=90, va="center")
    for s in ax.spines.values():
        s.set_linewidth(0.8)

    # Barra de escala de 20 km (la longitud en grados de longitud depende de la latitud).
    km = 20.0
    dlon = km / (111.32 * np.cos(np.radians(lat_c)))
    x0 = marco[0] + 0.03 * (marco[2] - marco[0])
    y0 = marco[1] + 0.05 * (marco[3] - marco[1])
    ax.add_patch(Rectangle((x0 - 0.012, y0 - 0.02), dlon + 0.024, 0.095, facecolor="white", alpha=0.75,
                           edgecolor="none", zorder=9))
    for i in range(2):
        ax.add_patch(Rectangle((x0 + i * dlon / 2, y0), dlon / 2, 0.012, facecolor="black" if i == 0 else "white",
                               edgecolor="black", linewidth=0.6, zorder=10))
    for frac, txt in ((0, "0"), (0.5, "10"), (1, "20 km")):
        ax.text(x0 + frac * dlon, y0 + 0.022, txt, fontsize=6, ha="center", va="bottom", zorder=10)

    # Flecha del norte.
    xn = marco[2] - 0.045 * (marco[2] - marco[0])
    yn = marco[3] - 0.18 * (marco[3] - marco[1])
    ax.annotate("", xy=(xn, yn + 0.14), xytext=(xn, yn), zorder=10,
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.0, mutation_scale=9))
    ax.text(xn, yn + 0.155, "N", fontsize=8, fontweight="bold", ha="center", va="bottom",
            path_effects=halo(), zorder=10)

    # Leyenda compacta.
    manos = [
        Line2D([], [], color=AZUL_RIO, lw=0.6, label="Red de drenaje (grosor según área drenada)"),
        Line2D([], [], marker="^", color="black", linestyle="none", markersize=6, label="Estación de aforo"),
        Line2D([], [], marker="o", color="#d7191c", linestyle="none", markersize=3.5, label="Confluencia"),
    ]
    leyenda = ax.legend(handles=manos, loc="lower right", fontsize=6, frameon=True, framealpha=0.9,
                        edgecolor="#888888", borderpad=0.5, handlelength=1.6, labelspacing=0.4)
    leyenda.set_zorder(11)

    # Recuadro de ubicación con el contorno del Perú.
    ins = fig.add_axes([0.105, 0.73, 0.165, 0.235])
    gpd.GeoSeries([contorno_peru], crs=4326).plot(ax=ins, facecolor="#e6e6e6", edgecolor="#444444", linewidth=0.5)
    ins.add_patch(Rectangle((marco[0], marco[1]), marco[2] - marco[0], marco[3] - marco[1], facecolor="#d7191c",
                            edgecolor="#d7191c", linewidth=0.8, alpha=0.8))
    ins.text(-77.5, -5.5, "Perú", fontsize=7, fontweight="bold", ha="center", va="center", path_effects=halo())
    ins.set_xticks([])
    ins.set_yticks([])
    ins.set_aspect(1.0)
    ins.set_xlabel("")
    ins.set_ylabel("")
    ins.set_facecolor("white")
    for s in ins.spines.values():
        s.set_linewidth(0.8)
    ins.set_zorder(12)

    SALIDA.parent.mkdir(exist_ok=True)
    fig.savefig(SALIDA, dpi=DPI)
    plt.close(fig)
    print(f"Figura guardada en {SALIDA}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Uso: python scripts/14_mapa.py RUTA_geoBoundaries-PER-ADM2_simplified.geojson")
    main(Path(sys.argv[1]))
