"""Mapa de ubicación de la cuenca del río Huancané (Puno, Perú), en formato de lámina.

Qué hace
    Arma una lámina en WGS 84 / UTM zona 19 Sur con el mapa principal a la izquierda y, a la derecha,
    dos mapas de ubicación (límite departamental y límite provincial) y la leyenda. El mapa principal
    lleva relieve sombreado, las cuatro subcuencas del modelo, la red de drenaje, el lago Titicaca, los
    límites provinciales y distritales, la red vial nacional, las capitales de distrito, la estación
    Puente Huancané y las confluencias A y B. Los tres mapas llevan grilla rotulada en los cuatro lados
    (UTM 19S el principal y el de Puno, grados el del Perú), flecha o rosa del norte y barra de escala sin recuadro.
    El sistema de coordenadas y las fuentes van en el título de la figura en la memoria de cálculo.

Insumos del proyecto
    - data/processed/subcuencas.gpkg, capas "subcuencas" y "rios" (scripts 03 y 04).
    - data/interim/dem_utm19s_30m.tif (Copernicus GLO-30) y data/interim/upa_km2.tif (script 03). La red
      de drenaje fuera de la cuenca y el contorno del lago Titicaca (cota 3808 m del DEM) salen de ellos.
    - Estación Puente Huancané (CAMELS-PE), constantes de scripts/comun.py.

Insumos externos (rutas por argumento; no se copian al proyecto)
    --departamentos, --provincias, --distritos   límites INEI 2023
    --poblados                                   centros poblados INEI (capitales de distrito)
    --vias                                       red vial nacional MTC 2024
    --paises                                     países de América del Sur

Salida
    figures/mapa_ubicacion.png (16 cm de ancho, 300 dpi). Escala 1:1 000 000 a ese tamaño.
"""
import argparse
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import rasterio  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, Patch, Polygon, Rectangle, Wedge  # noqa: E402
from pyproj import Transformer  # noqa: E402
from rasterio.enums import Resampling  # noqa: E402
from rasterio.features import shapes  # noqa: E402
from scipy import ndimage  # noqa: E402
from shapely.geometry import LineString, box, shape  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import LAT_EST, LON_EST, RAIZ  # noqa: E402
from estilo import DPI, coma  # noqa: E402

GPKG = RAIZ / "data" / "processed" / "subcuencas.gpkg"
DEM = RAIZ / "data" / "interim" / "dem_utm19s_30m.tif"
UPA = RAIZ / "data" / "interim" / "upa_km2.tif"
SALIDA = RAIZ / "figures" / "mapa_ubicacion.png"
UTM = "EPSG:32719"

# Marco del mapa principal (m, UTM 19S): 99 km x 110 km, que a 9,9 cm de ancho da 1:1 000 000.
X0, X1 = 372750, 471750
Y0, Y1 = 8294700, 8404700
ESCALA = 1_000_000
PASO_CUADRICULA = 20_000
COTA_LAGO = 3808.5            # m; el DEM pone la superficie del Titicaca en 3808 m
RIO_FUERA_KM2 = 40.0           # área drenada mínima de los ríos dibujados fuera de la cuenca
FACTOR_DEM = 4                 # 30 m x 4 = 120 m para el relieve sombreado

CONFLUENCIAS = {"A": (-15.0477, -69.7926), "B": (-14.9110, -69.8632)}  # (lat, lon)
COLORES = {"SC1": "#E69F00", "SC2": "#009E73", "SC3": "#CC79A7", "SC4": "#7B6CD9"}
AZUL, AZUL_LAGO, ROJO, VIA = "#1f6fb4", "#bfe3f5", "#d7191c", "#8b1a1a"

# Disposición de la lámina en cm (ancho total 16 cm).
CM = 1 / 2.54
ANCHO, ALTO = 16.0, 12.25
MAPA = (0.75, 0.62, 9.9, 11.0)       # x, y, ancho, alto del mapa principal
COLUMNA_X, COLUMNA_W = 11.35, 4.5     # columna derecha
GRILLA = "#2b2b2b"


def halo(ancho=1.6, color="white"):
    return [pe.withStroke(linewidth=ancho, foreground=color)]


def ejes_cm(fig, x, y, w, h):
    """Ejes ubicados en cm desde la esquina inferior izquierda de la figura."""
    return fig.add_axes([x / ANCHO, y / ALTO, w / ANCHO, h / ALTO])


def relieve_sombreado():
    """Relieve sombreado del DEM (azimut 315, altitud 45) a 120 m, recortado al marco."""
    with rasterio.open(DEM) as src:
        alto, ancho = src.height // FACTOR_DEM, src.width // FACTOR_DEM
        z = src.read(1, out_shape=(alto, ancho), resampling=Resampling.average).astype("float64")
        t = src.transform * src.transform.scale(src.width / ancho, src.height / alto)
    z[z <= 0] = np.nan
    dy, dx = np.gradient(z * 2.0, abs(t.e), t.a)
    pend = np.arctan(np.hypot(dx, dy))
    asp = np.arctan2(dy, -dx)
    az, alt = np.radians(315.0), np.radians(45.0)
    hs = np.sin(alt) * np.cos(pend) + np.cos(alt) * np.sin(pend) * np.cos(az - asp + np.pi / 2)
    ext = (t.c, t.c + t.a * z.shape[1], t.f + t.e * z.shape[0], t.f)
    return np.clip(hs, 0, 1), ext


def lago_titicaca():
    """Contorno del lago: la mayor mancha continua del DEM a la cota del lago, suavizada."""
    with rasterio.open(DEM) as src:
        z = src.read(1, out_shape=(src.height // 2, src.width // 2), resampling=Resampling.nearest)
        t = src.transform * src.transform.scale(2, 2)
    agua = (z > 0) & (z <= COTA_LAGO)
    etiquetas, n = ndimage.label(agua)
    if n == 0:
        return None
    mayor = np.argmax(np.bincount(etiquetas.ravel())[1:]) + 1
    mascara = ndimage.binary_opening(etiquetas == mayor, iterations=2)
    geom = unary_union([shape(g) for g, v in shapes(mascara.astype("uint8"), mask=mascara, transform=t) if v])
    return geom.buffer(120).buffer(-120).simplify(60)


def rios_fuera(lago, cuenca):
    """Red de drenaje fuera de la cuenca, desde el área drenada del script 03 (cauces >= RIO_FUERA_KM2).

    En las pampas planas el llenado de depresiones deja zonas sin pendiente y las direcciones D8 las cruzan
    en línea recta: esos tramos no son cauces reales. Se excluyen las celdas con relieve local (máximo menos
    mínimo en una ventana de 5 x 5) de 0,5 m o menos, y los tramos que quedan con menos de 1 km.
    """
    from comun import cargar_flujo
    flw, _perfil = cargar_flujo()
    with rasterio.open(UPA) as src:
        upa = src.read(1)
    with rasterio.open(DEM) as src:
        z = src.read(1).astype("float32")
        inversa = ~src.transform
    plano = (ndimage.maximum_filter(z, size=5) - ndimage.minimum_filter(z, size=5)) <= 0.5
    tramos = gpd.GeoDataFrame.from_features(flw.streams(mask=upa >= RIO_FUERA_KM2, uparea=upa), crs=UTM)
    tramos = tramos[tramos.intersects(box(X0, Y0, X1, Y1))]
    piezas = []
    for _, f in tramos.iterrows():
        xy = np.asarray(f.geometry.coords)
        col, fil = inversa * (xy[:, 0], xy[:, 1])
        fil = np.clip(np.floor(fil).astype(int), 0, z.shape[0] - 1)
        col = np.clip(np.floor(col).astype(int), 0, z.shape[1] - 1)
        valido = ~plano[fil, col]
        # Trozos continuos de vértices fuera de zonas planas.
        cortes = np.flatnonzero(np.diff(np.r_[0, valido.astype(int), 0]))
        for i, j in zip(cortes[::2], cortes[1::2]):
            if j - i >= 2:
                piezas.append({"uparea": f.uparea, "geometry": LineString(xy[i:j])})
    rios = gpd.GeoDataFrame(piezas, crs=UTM)
    rios = rios[rios.length >= 1000]
    if lago is not None:
        rios = rios[~rios.within(lago.buffer(200))]
        rios["geometry"] = rios.geometry.difference(lago)
    rios["geometry"] = rios.geometry.difference(cuenca)
    return rios[~rios.is_empty]


def rosa_vientos(fig, cx, cy, r):
    """Rosa de los vientos: estrella de ocho puntas en mitades negra y blanca,
    anillo negro con una línea blanca discontinua, marcas pequeñas por fuera y letras N, S, E, W en Times.
    Centrada en (cx, cy) cm, con r el largo de la punta norte en cm. El interior del anillo va en blanco para
    que la estrella se lea sobre el relieve."""
    ax = ejes_cm(fig, cx - r * 1.4, cy - r * 1.4, 2.8 * r, 2.8 * r)
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.4, 1.4)
    ax.set_aspect("equal")
    ax.axis("off")
    k = r / 0.6
    ax.add_patch(Circle((0, 0), 0.86, facecolor="white", edgecolor="none", alpha=0.9, zorder=1))
    ax.add_patch(Wedge((0, 0), 0.86, 0, 360, width=0.1, facecolor="black", edgecolor="none", zorder=2))
    ax.add_patch(Circle((0, 0), 0.81, fill=False, edgecolor="white", lw=0.45 * k, ls=(0, (6, 2)), zorder=3))
    ax.add_patch(Circle((0, 0), 0.72, fill=False, edgecolor="black", lw=0.35 * k, zorder=3))
    for ang in np.arange(22.5, 360, 45):
        th = np.radians(90 - ang)
        u, v = np.cos(th), np.sin(th)
        base, punta = 0.9, 0.97
        ax.add_patch(Polygon([(base * u - 0.025 * v, base * v + 0.025 * u), (punta * u, punta * v),
                              (base * u + 0.025 * v, base * v - 0.025 * u)], closed=True, facecolor="white",
                             edgecolor="black", lw=0.25 * k, zorder=3))
    puntas = [(a, 0.7, 0.17) for a in (45, 135, 225, 315)] + [(a, 1.0, 0.2) for a in (0, 90, 180, 270)]
    for ang, largo, ancho in puntas:
        th = np.radians(90 - ang)
        tip = (largo * np.cos(th), largo * np.sin(th))
        izq = (ancho * np.cos(th + np.pi / 4), ancho * np.sin(th + np.pi / 4))
        der = (ancho * np.cos(th - np.pi / 4), ancho * np.sin(th - np.pi / 4))
        ax.add_patch(Polygon([(0, 0), izq, tip], closed=True, facecolor="white", edgecolor="black",
                             lw=0.35 * k, zorder=4, path_effects=halo(1.2 * k)))
        ax.add_patch(Polygon([(0, 0), der, tip], closed=True, facecolor="black", edgecolor="black",
                             lw=0.35 * k, zorder=4))
    for txt, (x, y) in {"N": (0, 1.2), "S": (0, -1.2), "E": (1.2, 0), "W": (-1.2, 0)}.items():
        ax.text(x, y, txt, ha="center", va="center", fontsize=8 * k, color="black",
                fontfamily="Times New Roman", path_effects=halo(1.6 * k), zorder=5)
    return ax


def barra(ax, x0, y0, cortes_km, unidad, alto, texto_escala, fs=5.5):
    """Barra de segmentos alternados sin recuadro: números y escala con contorno blanco.

    unidad: metros del eje por km (1000 en UTM; en grados, 1 / km por grado). alto en unidades del eje.
    """
    for i, (a, b) in enumerate(zip(cortes_km[:-1], cortes_km[1:])):
        ax.add_patch(Rectangle((x0 + a * unidad, y0), (b - a) * unidad, alto,
                               facecolor="black" if i % 2 == 0 else "white", edgecolor="black", lw=0.5, zorder=21,
                               path_effects=halo(1.4)))
    for c in cortes_km:
        ax.text(x0 + c * unidad, y0 - 0.6 * alto, f"{c:g}".replace(".", ","), ha="center", va="top", fontsize=fs,
                zorder=21, path_effects=halo(1.3))
    ax.text(x0 + cortes_km[-1] * unidad + 0.9 * alto, y0 + alto / 2, "km", ha="left", va="center", fontsize=fs,
            zorder=21, path_effects=halo(1.3))
    ax.text(x0, y0 + 1.7 * alto, texto_escala, ha="left", va="bottom",
            fontsize=fs + 1.5, zorder=21, path_effects=halo(1.6))


def escala_texto(n):
    return "1:" + f"{n:,}".replace(",", " ")


def barra_escala(ax, x0, y0):
    """Barra del mapa principal (0-5-10-20 km) con la escala numérica encima."""
    barra(ax, x0, y0, [0, 5, 10, 20], 1000, 900, escala_texto(ESCALA))


def cuadricula_utm(ax):
    """Líneas UTM cada 20 km, oscuras para que contrasten con el relieve, y coordenadas en los cuatro lados."""
    xs = np.arange(np.ceil(X0 / PASO_CUADRICULA), np.floor(X1 / PASO_CUADRICULA) + 1) * PASO_CUADRICULA
    ys = np.arange(np.ceil(Y0 / PASO_CUADRICULA), np.floor(Y1 / PASO_CUADRICULA) + 1) * PASO_CUADRICULA
    for x in xs:
        ax.axvline(x, color=GRILLA, lw=0.35, alpha=0.7, zorder=6)
    for y in ys:
        ax.axhline(y, color=GRILLA, lw=0.35, alpha=0.7, zorder=6)
    ax.set_xticks(xs)
    ax.set_yticks(ys)
    ax.set_xticklabels([f"{int(x)}" for x in xs])
    ax.set_yticklabels([f"{int(y)}" for y in ys])
    ax.tick_params(axis="both", which="both", labelsize=5.5, length=2.5, width=0.5, direction="out", pad=1.5,
                   top=True, right=True, labeltop=True, labelright=True)
    plt.setp(ax.get_yticklabels(), rotation=90, va="center")


def texto_mixto(t):
    """El archivo de centros poblados mezcla cp1252 y UTF-8: se prueba UTF-8 sobre los bytes cp1252."""
    try:
        return t.encode("cp1252").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return t


def nombre_poblado(t):
    """Nombre en tipo título con tildes y artículos en minúscula."""
    n = texto_mixto(t).title()
    for a, b in ((" De ", " de "), ("Huancane", "Huancané"), ("San Jose", "San José"), ("Saman", "Samán")):
        n = n.replace(a, b)
    return n


# Posición del rótulo de cada capital respecto del punto (dx, dy en m, alineación horizontal y vertical).
ROTULO_POBLADO = {
    "Huayrapata": (-1100, 900, "right", "bottom"),
    "Ayrampuni": (-1100, 900, "right", "bottom"),
    "Samán": (-1100, 900, "right", "bottom"),
    "Moho": (-1100, 900, "right", "bottom"),
    "Vilque Chico": (1100, -900, "left", "top"),
    "Quilcapuncu": (1100, -900, "left", "top"),
    "Putina": (1300, 700, "left", "bottom"),
}


def capitales(ruta, marco_ll):
    cp = gpd.read_file(ruta, bbox=marco_ll, encoding="cp1252")
    cp = cp[(cp.TIPO == "Urbano") & (cp.COD_CCPP == "0001")].to_crs(UTM)
    cp["nombre"] = cp.NOMB_CCPP.map(nombre_poblado)
    return cp[cp.within(box(X0, Y0, X1, Y1).buffer(-4000))]  # sin rótulos pegados al marco


A_UTM = Transformer.from_crs(4326, 32719, always_xy=True)


def sin_choque(ax, rotulos, ocupado=()):
    """Coloca los rótulos en orden de prioridad y omite los que se montarían sobre uno ya puesto."""
    render = ax.figure.canvas.get_renderer()
    puestos = list(ocupado)
    for texto, x, y, kw in rotulos:
        t = ax.text(x, y, texto, ha="center", va="center", zorder=7, **kw)
        caja = t.get_window_extent(render).expanded(1.05, 1.1)
        if any(caja.overlaps(c) for c in puestos):
            t.remove()
        else:
            puestos.append(caja)


def grados(v, eje):
    """Rótulo en grados enteros, p. ej. 76°O o 12°S."""
    hemi = ("O" if v < 0 else "E") if eje == "x" else ("S" if v < 0 else "N")
    return f"{abs(v):g}°{hemi}"


def mapa_ubicacion(fig, caja, dibujar, lims, paso, corte_km, rotulo, nombres, rotulos_area=(), geografico=False):
    """Mapa de ubicación con grilla rotulada en los cuatro lados, rótulo del nivel arriba a la derecha,
    flecha del norte arriba a la izquierda y barra de escala abajo a la izquierda.

    Criterio de las normas cartográficas del SERNANP, que siguen al IGN (R.J. 112-2006-IGN), para mapas de
    áreas muy grandes como el del Perú entero, coordenadas geográficas (geografico=True, lims y paso en
    grados); para áreas grandes y medianas como un departamento, UTM en la zona que cubre la mayor parte
    del área (lims y paso en metros, UTM 19S). nombres lleva posiciones en grados (lon, lat); rotulos_area
    va en el sistema del mapa.
    """
    x, y, w, h = caja
    ax = ejes_cm(fig, x, y, w, h)
    ax.set_facecolor("#dcebf5")
    dibujar(ax)
    ax.set_xlim(lims[0], lims[2])
    ax.set_ylim(lims[1], lims[3])
    lat_c = 0.5 * (lims[1] + lims[3])
    ax.set_aspect(1 / np.cos(np.radians(lat_c)) if geografico else "equal", adjustable="datalim")
    ax.apply_aspect()
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    km_unidad = 111.32 * np.cos(np.radians(0.5 * (y0 + y1))) if geografico else 0.001

    xs = np.arange(np.ceil(x0 / paso) * paso, x1, paso)
    ys = np.arange(np.ceil(y0 / paso) * paso, y1, paso)
    for v in xs:
        ax.axvline(v, color=GRILLA, lw=0.3, alpha=0.6, zorder=6)
    for v in ys:
        ax.axhline(v, color=GRILLA, lw=0.3, alpha=0.6, zorder=6)
    ax.set_xticks(xs, [grados(v, "x") if geografico else f"{int(v)}" for v in xs])
    ax.set_yticks(ys, [grados(v, "y") if geografico else f"{int(v)}" for v in ys])
    ax.tick_params(labelsize=4.0, length=1.8, width=0.4, pad=1, direction="out", top=True, right=True,
                   labeltop=True, labelright=True)
    plt.setp(ax.get_yticklabels(), rotation=90, va="center")
    for sp in ax.spines.values():
        sp.set_linewidth(0.6)

    for texto, lon, lat, kw in nombres:
        ax.text(*((lon, lat) if geografico else A_UTM.transform(lon, lat)), texto, ha="center", va="center", path_effects=halo(1.0), zorder=7, **kw)
    rosa = rosa_vientos(fig, x + 0.5, y + h - 0.52, 0.3)
    sin_choque(ax, rotulos_area, [rosa.get_window_extent()])
    ax.text(0.97, 0.965, rotulo, transform=ax.transAxes, ha="right", va="top", fontsize=5.2, fontweight="bold",
            path_effects=halo(1.4), zorder=8)

    # Escala numérica redondeada según el tamaño impreso del mapa.
    escala = (x1 - x0) * km_unidad * 1e5 / w
    orden = 10 ** np.floor(np.log10(escala) - 0.3)
    escala = int(round(escala / orden) * orden)
    barra(ax, x0 + 0.07 * (x1 - x0), y0 + 0.06 * (y1 - y0), [0, corte_km / 2, corte_km],
          1 / km_unidad, 0.018 * (y1 - y0), escala_texto(escala), fs=4.3)
    return ax


def nombre_dep(t):
    return {"APURIMAC": "APURÍMAC", "HUANUCO": "HUÁNUCO", "JUNIN": "JUNÍN", "SAN MARTIN": "SAN MARTÍN",
            "MADRE DE DIOS": "MADRE\nDE DIOS", "LA LIBERTAD": "LA\nLIBERTAD"}.get(t, t)


def mapa_peru(fig, paises, deps, caja):
    paises, deps = paises.to_crs(4326), deps.to_crs(4326)

    def dibujar(ax):
        paises.plot(ax=ax, facecolor="#eeeeee", edgecolor="#9a9a9a", lw=0.3)
        deps.plot(ax=ax, facecolor="white", edgecolor="#6e6e6e", lw=0.25)
        deps[deps.DEPARTAMEN == "PUNO"].plot(ax=ax, facecolor="#c8c8c8", edgecolor=ROJO, lw=0.9, zorder=3)
        deps.dissolve().boundary.plot(ax=ax, color="black", lw=0.5, zorder=4)
    orden = deps.assign(prio=(deps.DEPARTAMEN != "PUNO"), area=deps.to_crs(UTM).area).sort_values(
        ["prio", "area"], ascending=[True, False])
    rotulos = []
    for _, f in orden.iterrows():
        if f.DEPARTAMEN == "CALLAO":
            continue
        q = f.geometry.representative_point()
        es_puno = f.DEPARTAMEN == "PUNO"
        rotulos.append((nombre_dep(f.DEPARTAMEN), q.x, q.y,
                        {"fontsize": 3.4 if es_puno else 2.9, "linespacing": 0.85, "color": ROJO if es_puno else "#333333",
                         "fontweight": "bold" if es_puno else "normal", "path_effects": halo(0.8)}))
    nombres = [("Ecuador", -78.0, -2.6, {"fontsize": 3.6, "color": "#555555"}),
               ("Colombia", -71.8, -1.2, {"fontsize": 3.6, "color": "#555555"}),
               ("Brasil", -69.3, -8.5, {"fontsize": 3.6, "color": "#555555"}),
               ("Bolivia", -66.5, -16.2, {"fontsize": 3.6, "color": "#555555"}),
               ("Chile", -69.4, -18.9, {"fontsize": 3.6, "color": "#555555"}),
               ("Océano\nPacífico", -80.6, -12.5, {"fontsize": 3.8, "style": "italic", "color": "#2f6d99"})]
    return mapa_ubicacion(fig, caja, dibujar, (-82.0, -19.5, -67.5, 0.2), 4, 400, "LÍMITE DEPARTAMENTAL",
                          nombres, rotulos, geografico=True)


def mapa_puno(fig, provs, paises, cuenca, caja):
    paises, provs = paises.to_crs(UTM), provs.to_crs(UTM)
    puno = provs[provs.DEPARTAMEN == "PUNO"]

    def dibujar(ax):
        paises.plot(ax=ax, facecolor="#eeeeee", edgecolor="#9a9a9a", lw=0.3)
        provs.plot(ax=ax, facecolor="#f6f6f6", edgecolor="#9a9a9a", lw=0.25)
        puno.plot(ax=ax, facecolor="white", edgecolor="#6e6e6e", lw=0.3)
        puno.dissolve().boundary.plot(ax=ax, color="black", lw=0.6, zorder=4)
        gpd.GeoSeries([cuenca], crs=UTM).plot(ax=ax, facecolor="#c8c8c8", edgecolor=ROJO, lw=0.9, zorder=5)
    rotulos = []
    orden = puno.assign(prio=~puno.PROVINCIA.isin(["HUANCANE", "SAN ANTONIO DE PUTINA", "AZANGARO", "MOHO"]),
                        area=puno.area).sort_values(["prio", "area"], ascending=[True, False])
    for _, f in orden.iterrows():
        resto = f.geometry.difference(cuenca.buffer(3000))
        q = (max(getattr(resto, "geoms", [resto]), key=lambda g: g.area) if not resto.is_empty
             else f.geometry).representative_point()
        nombre = {"HUANCANE": "HUANCANÉ", "AZANGARO": "AZÁNGARO", "SAN ANTONIO DE PUTINA": "S. A. DE\nPUTINA",
                  "SAN ROMAN": "SAN\nROMÁN", "EL COLLAO": "EL\nCOLLAO"}.get(f.PROVINCIA, f.PROVINCIA)
        rotulos.append((nombre, q.x, q.y, {"fontsize": 3.2, "linespacing": 0.85, "color": "#333333",
                                           "path_effects": halo(0.8)}))
    b = puno.total_bounds
    nombres = [("Bolivia", -68.75, -16.95, {"fontsize": 3.8, "color": "#555555"}),
               ("Lago\nTiticaca", -69.35, -16.0, {"fontsize": 3.6, "style": "italic", "color": "#2f6d99",
                                                    "linespacing": 0.9})]
    return mapa_ubicacion(fig, caja, dibujar, (b[0] - 15_000, b[1] - 15_000, b[2] + 15_000, b[3] + 15_000),
                          100_000, 100, "LÍMITE PROVINCIAL", nombres, rotulos)


def leyenda(fig, caja):
    ax = ejes_cm(fig, *caja)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_linewidth(0.6)
    manos = [
        Patch(facecolor="none", edgecolor=ROJO, lw=1.1, label="Cuenca"),
        Patch(facecolor="#d9cbe8", edgecolor="#555555", lw=0.4, label="Subcuenca"),
        Line2D([], [], color=AZUL, lw=0.9, label="Río y quebrada"),
        Patch(facecolor=AZUL_LAGO, edgecolor=AZUL, lw=0.4, label="Lago"),
        Line2D([], [], color=VIA, lw=0.9, label="Red vial nacional"),
        Line2D([], [], color="#555555", lw=0.8, label="Límite provincial"),
        Line2D([], [], color="#555555", lw=0.5, ls=(0, (3, 2)), label="Límite distrital"),
        Line2D([], [], marker="o", color="black", ls="none", ms=2.6, label="Capital de distrito"),
        Line2D([], [], marker="^", color="black", ls="none", ms=4.5, label="Estación de aforo"),
        Line2D([], [], marker="o", color=ROJO, mec="white", mew=0.4, ls="none", ms=3.5, label="Confluencia"),
    ]
    ax.legend(handles=manos, loc="upper left", ncols=2, fontsize=5.3, frameon=False, title="Leyenda",
              title_fontproperties={"weight": "bold", "size": 6.5}, borderaxespad=0.3, labelspacing=0.45,
              handlelength=1.6, handleheight=0.8, handletextpad=0.4, columnspacing=0.8, alignment="left")


def main(a):
    a_utm = Transformer.from_crs(4326, 32719, always_xy=True)
    sub = gpd.read_file(GPKG, layer="subcuencas").to_crs(UTM)
    rios = gpd.read_file(GPKG, layer="rios").to_crs(UTM)
    cuenca = sub.geometry.union_all()
    marco = box(X0, Y0, X1, Y1)
    marco_ll = tuple(gpd.GeoSeries([marco], crs=UTM).to_crs(4326).total_bounds)

    deps = gpd.read_file(a.departamentos).to_crs(4326)
    provs = gpd.read_file(a.provincias).to_crs(4326)
    dists = gpd.read_file(a.distritos, bbox=marco_ll).to_crs(UTM)
    vias = gpd.read_file(a.vias).to_crs(UTM)
    vias = vias[vias.intersects(marco)]
    paises = gpd.read_file(a.paises).to_crs(4326)
    paises = paises[paises.NOMBRE != "Perú"] if "NOMBRE" in paises else paises
    caps = capitales(a.poblados, marco_ll)

    lago = lago_titicaca()
    fuera = rios_fuera(lago, cuenca)
    hs, ext = relieve_sombreado()

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.linewidth": 0.8})
    fig = plt.figure(figsize=(ANCHO * CM, ALTO * CM), dpi=DPI)
    ax = ejes_cm(fig, *MAPA)

    ax.imshow(hs, extent=ext, origin="upper", cmap="Greys_r", vmin=-0.25, vmax=1.25, interpolation="bilinear",
              zorder=0)
    if lago is not None:
        gpd.GeoSeries([lago], crs=UTM).plot(ax=ax, facecolor=AZUL_LAGO, edgecolor=AZUL, lw=0.4, zorder=1)
    for _, f in sub.iterrows():
        gpd.GeoSeries([f.geometry], crs=UTM).plot(ax=ax, facecolor=COLORES[f["id"]], edgecolor="none", alpha=0.30,
                                                  zorder=1.2)
    sub.boundary.plot(ax=ax, color="#4d4d4d", lw=0.45, zorder=3)
    dists.boundary.plot(ax=ax, color="#555555", lw=0.35, ls=(0, (3, 2)), zorder=2.6)
    provs.to_crs(UTM).boundary.plot(ax=ax, color="#555555", lw=0.8, zorder=2.7)
    fuera.plot(ax=ax, color=AZUL, lw=0.3 + 0.5 * np.sqrt(fuera.uparea / fuera.uparea.max()), zorder=2.8)
    rios = rios.sort_values("uparea")
    rios.plot(ax=ax, color=AZUL, lw=0.25 + 1.45 * np.sqrt(rios.uparea / rios.uparea.max()), zorder=4,
              capstyle="round")
    gpd.GeoSeries([cuenca], crs=UTM).boundary.plot(ax=ax, color=ROJO, lw=1.2, zorder=5)
    vias.plot(ax=ax, color=VIA, lw=0.7, zorder=5.5)

    # Capitales de distrito; las de provincia en negrita.
    for _, c in caps.iterrows():
        negrita = c.NOMB_CCPP in ("HUANCANE", "PUTINA")
        dx, dy, ha, va = ROTULO_POBLADO.get(c.nombre, (1100, 900, "left", "bottom"))
        ax.plot(c.geometry.x, c.geometry.y, "o", color="black", ms=2.3 if not negrita else 3, zorder=8)
        ax.text(c.geometry.x + dx, c.geometry.y + dy, c.nombre, fontsize=5.5 if not negrita else 6.3,
                style="italic", fontweight="bold" if negrita else "normal", ha=ha, va=va,
                path_effects=halo(1.4), zorder=8)

    # Subcuencas: nombre y área.
    for _, f in sub.iterrows():
        p = f.geometry.representative_point()
        dx, dy = {"SC4": (-3000, 4500), "SC2": (6000, 9000), "SC3": (3000, -2000)}.get(f["id"], (0, 0))
        ax.text(p.x + dx, p.y + dy, f"{f['id']}\n{coma(f['area_km2'])} km²", ha="center", va="center", fontsize=6.5,
                fontweight="bold", color="#1a1a1a", linespacing=1.0, path_effects=halo(1.8), zorder=9)

    # Estación y confluencias.
    xe, ye = a_utm.transform(LON_EST, LAT_EST)
    ax.plot(xe, ye, "^", color="black", ms=5, mec="white", mew=0.5, zorder=10)
    ax.text(xe - 1500, ye - 1300, "Puente\nHuancané", fontsize=5.8, ha="right", va="top", linespacing=0.95,
            path_effects=halo(1.6), zorder=10)
    for nombre, (lat, lon) in CONFLUENCIAS.items():
        x, y = a_utm.transform(lon, lat)
        ax.plot(x, y, "o", color=ROJO, ms=3.4, mec="white", mew=0.4, zorder=10)
        ax.text(x - 1400, y + 900, f"Conf. {nombre}", fontsize=5.5, ha="right", va="bottom", path_effects=halo(1.4),
                zorder=10)

    # Río Huancané, al oeste del tramo principal entre la confluencia A y la estación, siguiendo su rumbo.
    ya = a_utm.transform(CONFLUENCIAS["A"][1], CONFLUENCIAS["A"][0])[1]
    tramo = rios[(rios.uparea > 0.6 * rios.uparea.max())].geometry.union_all().intersection(
        box(X0, ye + 1500, X1, ya - 1500))
    puntos = np.array([c for g in getattr(tramo, "geoms", [tramo]) for c in g.coords])
    arriba_p, abajo_p = puntos[np.argmax(puntos[:, 1])], puntos[np.argmin(puntos[:, 1])]
    giro = np.degrees(np.arctan2(arriba_p[1] - abajo_p[1], arriba_p[0] - abajo_p[0])) - 180
    centro = tramo.centroid
    ax.text(centro.x - 2600, centro.y, "Río Huancané", fontsize=6, style="italic", color=AZUL, rotation=giro,
            ha="center", va="center", rotation_mode="anchor", path_effects=halo(1.4), zorder=10)
    if lago is not None:
        visible = lago.intersection(marco)
        if not visible.is_empty:
            q = visible.representative_point()
            ax.text(q.x, q.y, "LAGO\nTITICACA", fontsize=6.5, style="italic", color=AZUL, ha="center", va="center",
                    fontweight="bold", linespacing=1.0, path_effects=halo(1.4), zorder=10)

    ax.set_xlim(X0, X1)
    ax.set_ylim(Y0, Y1)
    ax.set_aspect("equal")
    cuadricula_utm(ax)
    barra_escala(ax, X0 + 2_800, Y0 + 3_800)

    # Doble marco: el borde de los ejes y otro por fuera de las coordenadas.
    x, y, w, h = MAPA
    fig.add_artist(Rectangle(((x - 0.55) / ANCHO, (y - 0.5) / ALTO), (w + 1.1) / ANCHO, (h + 1.0) / ALTO,
                             transform=fig.transFigure, fill=False, lw=0.9, edgecolor="black"))
    rosa_vientos(fig, x + w - 1.0, y + h - 1.0, 0.62)

    # Columna derecha: Perú, Puno y leyenda, alineados con el marco exterior.
    arriba, abajo = y + h + 0.5, y - 0.5
    alto_leyenda, margen_x, margen_y = 2.05, 0.3, 0.27
    alto_mapa = (arriba - abajo - alto_leyenda - 2 * 0.12 - 4 * margen_y) / 2
    caja1 = (COLUMNA_X + margen_x, arriba - margen_y - alto_mapa, COLUMNA_W - 2 * margen_x, alto_mapa)
    caja2 = (caja1[0], caja1[1] - 2 * margen_y - 0.12 - alto_mapa, caja1[2], alto_mapa)
    mapa_peru(fig, paises, deps, caja1)
    mapa_puno(fig, provs, paises, cuenca, caja2)
    leyenda(fig, (COLUMNA_X, abajo, COLUMNA_W, caja2[1] - margen_y - 0.12 - abajo))
    for eje in fig.axes:  # geopandas pone nombres de ejes según el sistema de coordenadas
        eje.set_xlabel("")
        eje.set_ylabel("")

    SALIDA.parent.mkdir(exist_ok=True)
    fig.savefig(SALIDA, dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"Figura guardada en {SALIDA}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for nombre in ("departamentos", "provincias", "distritos", "poblados", "vias", "paises"):
        p.add_argument(f"--{nombre}", required=True, type=Path)
    main(p.parse_args())
