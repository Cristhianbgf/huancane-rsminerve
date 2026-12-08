"""Genera el modelo de RS MINERVE (model/huancane_<estructura>.rsm) sin usar la interfaz.

El archivo .rsm es XML. La estructura sigue los ejemplos oficiales del manual de usuario (CREALP,
«Example 4.rsm»). Los nombres de entradas, salidas y parámetros de GR4J se leyeron de la clase
RSMinerve.RS.HydroObjects.GR4J y los de HBV del ejemplo oficial «Example 2.rsm». La estructura (GR4J o
HBV) se elige con la variable HUANCANE_ESTRUCTURA; parámetros, rangos y unidades en estructuras.py.

Topología (paso diario; M = GR4J o HBV):
    VS_SC1 -> M_SC1 --.
                      J_B ------.
    VS_SC2 -> M_SC2 --'          J_A ------.
    VS_SC3 -> M_SC3 ------------'           J_Salida -> Comparador <- Qobs (Puente Huancané)
    VS_SC4 -> M_SC4 -----------------------'
Sin tramos de río: con paso diario el tiempo de viaje entre confluencias (horas) queda dentro del tránsito
propio de cada modelo.
"""
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

import sys

import geopandas as gpd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estructuras  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
INICIO, FIN = "01.01.1981 00:00:00", "31.12.2020 00:00:00"
# Calibración: se simula desde 1981 y el comparador descarta como calentamiento hasta el 31-ago-1990.
CALIB_FIN = "31.08.2010 00:00:00"
CALENTAMIENTO_DIAS = 3530  # 01-ene-1981 a 01-sep-1990
# Función objetivo: KGE sobre caudales (crecidas y volumen) y Nash sobre el logaritmo (estiaje), con igual
# peso, porque la disponibilidad al 75 % depende de los caudales medios y bajos.
PESOS_OBJETIVO = {"Kling-GuptaEfficiency": 0.5, "Nash-ln": 0.5}


def nuevo_guid():
    return str(uuid.uuid4())


def sub(padre, tag, texto=None):
    e = ET.SubElement(padre, tag)
    if texto is not None:
        e.text = str(texto)
    return e


def parametros(padre, tag, pares):
    cont = sub(padre, tag)
    for nombre, valor in pares:
        p = sub(cont, "Parameter")
        sub(p, "Name", nombre)
        sub(p, "Value", valor)
    return cont


class Modelo:
    def __init__(self, nombre):
        # Formato que escribe RS MINERVE 2.9.1.0 al guardar (SaveModelAs sobre «Example 4.rsm»).
        self.raiz = ET.Element("RSM", {"version": "2.9"})
        self.objetos = sub(self.raiz, "Objects")
        self.colecciones = {}
        self.guid = nuevo_guid()
        self.enlaces_por_objeto = {}
        self.nodos = {}
        self.links = []
        self.nombre = nombre

    def coleccion(self, tag):
        if tag not in self.colecciones:
            self.colecciones[tag] = sub(self.objetos, tag)
        return self.colecciones[tag]

    def objeto(self, coleccion, tag, descripcion, x, y):
        e = sub(self.coleccion(coleccion), tag)
        sub(e, "Description", descripcion)
        g = nuevo_guid()
        sub(e, "Guid", g)
        sub(e, "ParentGuid", self.guid)
        sub(e, "X", x)
        sub(e, "Y", y)
        sub(e, "Zone", 1)
        self.nodos[descripcion] = (e, g)
        return e

    def enlazar(self, origen, destino, pares):
        """pares: lista de (target, source, tipo)."""
        g = nuevo_guid()
        self.links.append((g, self.nodos[origen][1], self.nodos[destino][1], pares))
        self.enlaces_por_objeto.setdefault(origen, {"up": [], "down": []})["down"].append(g)
        self.enlaces_por_objeto.setdefault(destino, {"up": [], "down": []})["up"].append(g)

    def cerrar(self):
        for nombre, (e, _) in self.nodos.items():
            enl = self.enlaces_por_objeto.get(nombre, {"up": [], "down": []})
            for tag, clave in (("UpLinks", "up"), ("DownLinks", "down")):
                cont = sub(e, tag)
                for g in enl[clave]:
                    sub(cont, "LinkGuid", g)
        m = sub(self.coleccion("Models"), "Model")
        sub(m, "Description", self.nombre)
        sub(m, "Guid", self.guid)
        sub(m, "X", 50)
        sub(m, "Y", 50)
        sub(m, "Zone", 1)
        sub(m, "UpLinks")
        sub(m, "DownLinks")
        ds = sub(m, "DisplaySettings")
        for k, v in (("XMin", 0), ("YMin", 0), ("Scale", 1), ("Rotation", 0)):
            sub(ds, k, v)
        links = sub(m, "Links")
        for g, up, down, pares in self.links:
            l = sub(links, "Link")
            sub(l, "Guid", g)
            sub(l, "UpObjectGuid", up)
            sub(l, "DownObjectGuid", down)
            udl = sub(l, "UpDownDataLinks")
            for target, source, tipo in pares:
                d = sub(udl, "DataLink")
                sub(d, "Target", target)
                sub(d, "Source", source)
                sub(d, "Type", tipo)
            sub(l, "DownUpDataLinks")


def calibrador(padre, guid_comparador, est, nombre_calib):
    """Configuración de calibración con la estructura del calibrador de RS MINERVE («Example 4.rsm»).

    Un solo juego de parámetros para las cuatro subcuencas (DIFFERENTZONES=False): con una sola
    estación de aforo, parámetros distintos por subcuenca no son identificables. Los parámetros sin
    rango en estructuras.py quedan fijos en su valor inicial.
    """
    cfg = sub(sub(padre, "Calibrations"), "CONFIGURATIONCALIBRATION")
    sub(cfg, "NAME", nombre_calib)
    sub(cfg, "ORDER", 1)
    sub(sub(cfg, "OBJECTSTYPE"), "ITEM", est["tipo"])
    sub(sub(cfg, "SELECTEDZONES"), "ITEM", 1)
    pars = sub(cfg, "PARAMETERS")
    orden = ["A"] + list(est["inicial"])
    sub(pars, "NUMPARAM", len(orden))
    rangos = est["rangos"]
    filas = [(k, True, *rangos[k], True, False) if k in rangos else (k, False, "-", "-", False, True)
             for k in orden]
    for nombre, sel, lo, hi, aleatorio, del_modelo in filas:
        p = sub(pars, "PARAMETER")
        for k, v in (("ISSELECTED", sel), ("MODEL", est["tipo"]), ("NAME", nombre), ("MIN", lo), ("MAX", hi),
                     ("RANDOM", aleatorio), ("FROMMODEL", del_modelo), ("INITIALVALUE", "-"),
                     ("DIFFERENTZONES", False)):
            sub(p, k, v)
    sub(sub(cfg, "COMPARATOR"), "Guid", guid_comparador)
    pesos = sub(cfg, "WEIGHTSOF")
    for k in ("Nash", "Nash-ln", "PearsonCorrelationCoeff", "Kling-GuptaEfficiency", "BiasScore", "RRMSE",
              "RelativeVolumeBias", "NormalizedPeakError"):
        sub(pesos, k, PESOS_OBJETIVO.get(k, 0))
    alg = sub(cfg, "CALIBRATORALGORITHM")
    sub(alg, "NAME", "SCE-UA")
    sce = sub(alg, "SCEUAPARAMETERS")
    for k, v in (("MAXITER", 5000), ("SUBGROUPS", 4), ("KSTOP", 10), ("PCENTO", 0.01), ("PEPS", 0.001),
                 ("SEED", 20261207)):
        sub(sce, k, v)
    tiempos = sub(cfg, "TIMES")
    for k, v in (("START", INICIO), ("END", CALIB_FIN), ("SIMULATIONTS", 86400), ("SIMTIMETYPE", "Seconds"),
                 ("RECORDINGTS", 86400), ("RECTIMETYPE", "Seconds")):
        sub(tiempos, k, v)


def main():
    est, rutas = estructuras.actual(), estructuras.rutas()
    sc = gpd.read_file(RAIZ / "data" / "processed" / "subcuencas.gpkg", layer="subcuencas")
    pts = sc.geometry.representative_point()
    m = Modelo("Huancane")

    pos = {"SC1": (100, 100), "SC2": (300, 100), "SC3": (500, 250), "SC4": (100, 400)}
    for k, s in sc.iterrows():
        px, py = pos[s.id]
        vs = m.objeto("Stations", "Station", f"VS_{s.id}", px, py)
        parametros(vs, "Parameters", [
            ("X", round(pts.iloc[k].x)), ("Y", round(pts.iloc[k].y)), ("Z", round(s.elev_media_m)),
            ("Search Radius", 1000), ("No. min. of stations", 1), ("Gradient P", 0), ("Gradient T", 0),
            ("Gradient ETP", 0), ("Coeff P", 1), ("Coeff T", 0), ("Coeff ETP", 1)])
        parametros(vs, "Outputs", [("P", 0), ("T", 0), ("ETP", 0)])
        nombre = f"{est['tipo']}_{s.id}"
        hm = m.objeto(est["coleccion"], est["tipo"], nombre, px, py + 60)
        parametros(hm, "Parameters", [("A", round(s.area_km2 * 1e6))] + list(est["inicial"].items()))
        parametros(hm, "InitialStates", list(est["estados"].items()))
        parametros(hm, "Inputs", [(k, 0) for k, _, _ in est["entradas"]])
        parametros(hm, "Outputs", [(k, 0) for k in est["salidas"]])
        m.enlazar(f"VS_{s.id}", nombre, est["entradas"])

    for nombre, (x, y) in (("J_B", (200, 200)), ("J_A", (300, 320)), ("J_Salida", (200, 500))):
        j = m.objeto("Junctions", "Junction", nombre, x, y)
        parametros(j, "Inputs", [("QUp", 0)])
        parametros(j, "Outputs", [("QDown", 0)])
    q = [("QUp", "Qtot", "Flow")]
    t = est["tipo"]
    m.enlazar(f"{t}_SC1", "J_B", q)
    m.enlazar(f"{t}_SC2", "J_B", q)
    m.enlazar("J_B", "J_A", [("QUp", "QDown", "Flow")])
    m.enlazar(f"{t}_SC3", "J_A", q)
    m.enlazar("J_A", "J_Salida", [("QUp", "QDown", "Flow")])
    m.enlazar(f"{t}_SC4", "J_Salida", q)

    src = m.objeto("Sources", "Source", "Qobs_PuenteHuancane", 400, 560)
    src.insert(0, ET.Element("SensorName"))
    src[0].text = "Puente_Huancane * Qobs"
    salidas = sub(src, "Outputs")
    p = sub(salidas, "Parameter")
    for k, v in (("Name", "QReference"), ("Type", "Flow"), ("Unit", "m3/s"), ("Position", "EveryWhere"), ("Value", 0)):
        sub(p, k, v)
    comp = m.objeto("Comparators", "Comparator", "Comp_PuenteHuancane", 300, 600)
    parametros(comp, "Parameters", [("Reference threshold", 0.5), ("Simulation threshold", 0.5),
                                    ("Warm up period", CALENTAMIENTO_DIAS)])
    parametros(comp, "Inputs", [("QReference", 0), ("QSimulation", 0)])
    m.enlazar("J_Salida", "Comp_PuenteHuancane", [("QSimulation", "QDown", "Flow")])
    m.enlazar("Qobs_PuenteHuancane", "Comp_PuenteHuancane", [("QReference", "QReference", "Flow")])
    m.cerrar()
    sub(comp, "Category", "Flow")

    solver = sub(m.raiz, "Solver")
    for k, v in (("DateStart", INICIO), ("DateEnd", FIN), ("CustomDtUnit", "Seconds"), ("dt", 86400),
                 ("CustomDtSaveUnit", "Seconds"), ("dtSave", 86400)):
        sub(solver, k, v)
    sub(solver, "DataSources")
    calibrador(sub(sub(m.raiz, "Modules"), "Calibrator"), m.nodos["Comp_PuenteHuancane"][1], est,
               rutas["calibracion"])
    ajustes = sub(m.raiz, "Settings")
    for k, v in (("SpatialInterpolationMethod", "Thiessen"), ("Latitude", -15.1), ("Longitude", -69.8),
                 ("ETPMethod", "Database"), ("DefaultETP", 0), ("AverageOverRecordingTimeStep", "True")):
        sub(ajustes, k, v)
    unidades = sub(ajustes, "Units")
    for k, v in (("Precipitation", "MillimetersPerHour"), ("ETP", "MillimetersPerHour"),
                 ("Temperature", "DegreeCelsius"), ("Flow", "CubicMetersPerSecond"), ("Volume", "CubicMeters"),
                 ("Surface", "SquaredMeters"), ("Length", "Meters"), ("Height", "Meters"),
                 ("PrecipitationHeight", "Millimeters"), ("SnowDepth", "Meters"),
                 ("Altitude", "MetersAboveSeaLevel"), ("CumulativePrecipitation", "Millimeters"),
                 ("Diameter", "Millimeters"), ("Power", "Kilowatt"), ("Energy", "Kilowatthour"),
                 ("SpecificFlow", "MetersPerSecond"), ("Width", "Meters"), ("Currency", "EUR"),
                 ("AltitudinalGradient", "PerMeter"), ("WaterLevelVariation", "MetersPerHour"),
                 ("FlowVariation", "CubicMetersPerSecondPerHour"), ("Roughness", "Millimeters"),
                 ("Time", "Seconds"), ("IntensityGradient", "MetersPerSecondGradient")):
        sub(unidades, k, v)

    destino = rutas["modelo"]
    destino.parent.mkdir(exist_ok=True)
    ET.indent(m.raiz)
    ET.ElementTree(m.raiz).write(destino, encoding="utf-8", xml_declaration=True)
    print("Modelo escrito en", destino)


if __name__ == "__main__":
    main()
