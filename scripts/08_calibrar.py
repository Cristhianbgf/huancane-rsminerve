"""Calibra el modelo con el calibrador SCE-UA de RS MINERVE (configuración «<TIPO>_Huancane» del .rsm).

Periodo: simulación 1981-01-01 a 2010-08-31; el comparador descarta como calentamiento hasta 1990-08-31.
Estructura según HUANCANE_ESTRUCTURA (estructuras.py).
Salidas: model/huancane_<e>_calibrado.rsm, model/parametros_<e>.txt, results/<e>/calibracion_sceua.txt
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estructuras  # noqa: E402
from rsm import Task  # noqa: E402


def main():
    est, r = estructuras.actual(), estructuras.rutas()
    t = Task()
    t.Start(str(r["modelo"]), False)
    t.LoadDataset(str(r["datos"]))
    t.SetDates("01.01.1981 00:00:00", "31.08.2010 00:00:00")
    t.LoadCalibrationsInModel()
    t.RunCalibration(r["calibracion"], str(r["resultados"] / "calibracion_sceua.log"), False)
    t.ExportCalibrationResults(r["calibracion"], str(r["resultados"] / "calibracion_sceua.txt"))
    t.SaveParametersAs(str(r["parametros"]))
    t.SaveModelAs(str(r["calibrado"]))
    # RS MINERVE escribe la ruta absoluta del modelo en la cabecera; se deja relativa al repositorio
    lineas = r["parametros"].read_text(encoding="utf-8-sig").splitlines()
    lineas = [f"Model: model/{r['modelo'].name}" if x.startswith("Model: ") else x for x in lineas]
    r["parametros"].write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print((r["parametros"]).read_text(encoding="utf-8-sig").split(est["tipo"] + "\tZone")[1].split("Junction")[0])
    t.Stop()


if __name__ == "__main__":
    main()
