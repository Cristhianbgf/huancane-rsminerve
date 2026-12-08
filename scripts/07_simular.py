"""Simula el modelo de RS MINERVE sin calibrar (parámetros iniciales) y muestra sus indicadores.

Sirve para comprobar que el .rsm generado por 06_generar_modelo.py abre, lee los datos y simula.
Estructura según HUANCANE_ESTRUCTURA (estructuras.py).

Uso: python scripts/07_simular.py [inicio] [fin]   (fechas dd.MM.yyyy HH:mm:ss)
Salidas: results/<e>/simulacion_inicial.dsx (+ .dst) e indicadores de RS MINERVE en pantalla.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estructuras  # noqa: E402
from rsm import INDICADORES, abrir  # noqa: E402


def main(inicio="01.01.1981 00:00:00", fin="31.12.2020 00:00:00"):
    r = estructuras.rutas()
    t = abrir(r["modelo"], r["datos"], inicio, fin)
    t.Simulate()
    for ind in INDICADORES:
        print(f"{ind}: {t.GetIndicatorValue(ind, 'Comp_PuenteHuancane'):.3f}")
    salida = r["resultados"] / "simulacion_inicial.dsx"
    t.SaveFullResultsAs(str(salida), True)
    t.Stop()
    print("Resultados en", salida)


if __name__ == "__main__":
    main(*sys.argv[1:3])
