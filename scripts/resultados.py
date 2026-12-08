"""Lectura de los resultados de RS MINERVE en texto (.dst): un bloque por serie con su nombre y luego
líneas «dd.MM.yyyy HH:mm:ss<TAB>valor». Las unidades son las internas del programa (SI: m/s, m³/s)."""
from pathlib import Path

import pandas as pd


def leer_dst(ruta):
    series, nombre, fechas, valores = {}, None, [], []
    with open(Path(ruta), encoding="utf-8-sig") as fh:
        for linea in fh:
            linea = linea.rstrip("\r\n")
            if not linea:
                continue
            if "\t" not in linea:
                if nombre is not None:
                    series[nombre] = pd.Series(valores, index=pd.to_datetime(fechas, format="%d.%m.%Y %H:%M:%S"))
                nombre, fechas, valores = linea, [], []
            else:
                f, v = linea.split("\t", 1)
                fechas.append(f)
                valores.append(float(v))
    if nombre is not None:
        series[nombre] = pd.Series(valores, index=pd.to_datetime(fechas, format="%d.%m.%Y %H:%M:%S"))
    return series
