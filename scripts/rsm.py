"""Acceso a RS MINERVE desde Python sin registrar el COM: carga RSMinerve.RS.dll con pythonnet.

La carpeta del programa se toma de la variable de entorno RSMINERVE_DIR
(por defecto C:\\herramientas\\rsminerve\\programa).
"""
import os
import sys

import pythonnet

pythonnet.load("netfx")
import clr  # noqa: E402

PROGRAMA = os.environ.get("RSMINERVE_DIR", r"C:\herramientas\rsminerve\programa")
sys.path.append(PROGRAMA)
clr.AddReference("RSMinerve.RS")
from RSMinerve.RS import Task  # noqa: E402

INDICADORES = ("Nash", "Nash-ln", "Kling-Gupta Efficiency", "Relative Volume Bias", "Pearson Correlation Coeff")


def abrir(modelo, datos, inicio, fin):
    """Abre el modelo, carga el dataset y fija el periodo (fechas dd.MM.yyyy HH:mm:ss)."""
    t = Task()
    t.Start(str(modelo), True)
    t.LoadDataset(str(datos))
    t.SetDates(inicio, fin)
    return t
