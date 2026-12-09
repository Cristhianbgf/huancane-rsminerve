#!/usr/bin/env bash
# Corre la cadena completa para una estructura: generar, calibrar, evaluar, figuras, disponibilidad y balance oferta–demanda.
# Uso (Git Bash): scripts/correr_estructura.sh hbv   (o gr4j)
# Requiere el entorno conda huancane-rsminerve en CONDA_ENV_DIR y RS MINERVE en RSMINERVE_DIR.
set -euo pipefail
export HUANCANE_ESTRUCTURA="${1:?estructura: gr4j o hbv}"
E="${CONDA_ENV_DIR:-$HOME/anaconda3/envs/huancane-rsminerve}"
RSM="${RSMINERVE_DIR:-/c/herramientas/rsminerve/programa}"
export PATH="$E/Library/bin:$E:$E/Scripts:$PATH" PYTHONIOENCODING=utf-8
export GDAL_DATA="$(cygpath -w "$E/Library/share/gdal")" PROJ_DATA="$(cygpath -w "$E/Library/share/proj")"
P="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RSM"
for s in 06_generar_modelo 08_calibrar 09_evaluar; do
  echo "== $s"; "$E/python.exe" -I "$P/scripts/$s.py" 2>&1 | { grep -vE "^Warning|^\s+en " || true; }
done
cd "$P"
for s in 10_figuras_desempeno 11_disponibilidad 16_balance_oferta_demanda; do
  echo "== $s"; "$E/python.exe" -I "scripts/$s.py"
done
