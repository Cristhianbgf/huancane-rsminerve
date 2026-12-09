# Disponibilidad hídrica del río Huancané con RS MINERVE

**Estudio de oferta hídrica superficial del río Huancané hasta la estación Puente Huancané (Puno, Perú, 3 510 km²) con un modelo semidistribuido en RS MINERVE. El modelo se arma, calibra y evalúa por script. El repositorio entrega el control de calidad de los datos, la calibración y validación con criterios fijados de antemano, el balance hídrico por subcuenca y el caudal medio y al 75 % de persistencia en siete puntos. Cada resultado dice hasta dónde se puede confiar en él.**

El informe completo es la [memoria de cálculo](docs/memoria_de_calculo.md).

![Cuenca del río Huancané y subcuencas del modelo](figures/mapa_ubicacion.png)

## Resultados

| Componente | Qué hace | Resultado |
|---|---|---|
| Control de calidad | Completitud, vacíos, doble masa y Q/P anual del caudal de Puente Huancané | 92,4 % de días con dato, 26 de 32 años completos, Q/P de 0,11 a 0,39 |
| Subcuencas | Delimitación con pyflwdir sobre Copernicus GLO-30 | 4 subcuencas, 3 509,9 km² (−1,1 % frente a CAMELS-PE) |
| Forzantes | Lluvia y temperatura PISCO por subcuenca, ETP de Hargreaves ajustada a Penman-Monteith | P 719 mm/año, ETP 1 161 mm/año |
| Modelo | GR4J y HBV en RS MINERVE 2.9.1.0, calibrados con SCE-UA | Se usa HBV |
| Calibración (1990–2010) | NSE, KGE y PBIAS mensuales | 0,860 · 0,927 · +1,0 % |
| Validación (2010–2020) | Mismas métricas en años que el modelo no vio | 0,849 · 0,844 · −8,5 % (**cumple** Moriasi et al., 2007) |
| Balance hídrico | P, ETR y Q por subcuenca | ETR 562 mm/año, Q 157 mm/año, cierre menor que 1,1 mm/año |
| Disponibilidad | Caudal medio y Q75 mensual, volumen anual | 552 hm³/año medio y 444 hm³ al 75 % en Puente Huancané; Q75 de 2,1 a 3,4 m³/s de junio a noviembre |
| Contraste del Q75 | Q75 simulado frente al observado con intervalo del 90 % por remuestreo | **7 de 12 meses dentro; no alcanza la meta de 10.** Una corrección mensual no pasó su validación cruzada y no se aplica |

*Q75 mensual en Puente Huancané (m³/s)*

| Set | Oct | Nov | Dic | Ene | Feb | Mar | Abr | May | Jun | Jul | Ago |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2,19 | 2,13 | 2,17 | 5,35 | 17,57 | 44,48 | 31,93 | 14,27 | 4,54 | 3,39 | 2,84 | 2,48 |

![Disponibilidad en Puente Huancané y en las subcuencas](figures/hbv/disponibilidad_q75.png)

## Hasta dónde confiar en los resultados

- El volumen anual y el coeficiente de escorrentía están respaldados por la validación y por el cierre del balance.
- El caudal de cada mes tiene sesgos. El modelo queda por debajo del observado en octubre, noviembre, abril y mayo (de −21 % a −35 % en el caudal medio) y por encima en febrero. El Q75 de noviembre sale 30 % bajo y el de febrero 46 % alto.
- En estiaje (junio a octubre) el error del Q75 va de −11 % a +27 %.
- Las subcuencas no tienen aforo. Su error se supone del mismo orden que el de la estación.

## Cómo se controla RS MINERVE por script

RS MINERVE no trae una API documentada para Python. Aquí se resolvió así.

- **El modelo se escribe como XML.** El `.rsm` de la versión 2.9 es XML con raíz `<RSM version="2.9">`. `scripts/06_generar_modelo.py` arma estaciones virtuales, modelos HBV o GR4J, confluencias, comparador y la configuración del calibrador. El archivo resultante abre en la interfaz.
- **El programa se maneja con pythonnet.** `scripts/rsm.py` carga `RSMinerve.RS.dll` de la versión portátil sin registrar el COM, y usa la clase `Task` para cargar datos, simular, calibrar y exportar.
- **Unidades reales.** El programa guarda los parámetros en mm, mm/d y 1/d, no en metros como dice la tabla del manual técnico. En HBV, PWP es una fracción de FC y se escribe multiplicada por 1 000. Todo se comprobó leyendo los archivos que escribe `SaveParametersAs`.
- **Redondeo.** RS MINERVE guarda los parámetros en SI con 7 decimales. El intercambio X2 de GR4J, que va en m/s, solo puede valer 0 o ±8,6 mm/d, así que se fija en 0.
- **Métricas propias.** El comparador de RS MINERVE interpola los vacíos del caudal observado. Las métricas se calculan en Python solo con los días que tienen dato.

## Datos

| Dato | Fuente | Licencia |
|---|---|---|
| Caudal diario, estación `PE_210201` | CAMELS-PE v1.0.1 (Llauca et al., 2026), [doi:10.5281/zenodo.21195425](https://doi.org/10.5281/zenodo.21195425) | CC BY 4.0 |
| Lluvia diaria | PISCOp v3.0 (Gutierrez y Lavado-Casimiro, 2026), [doi:10.6084/m9.figshare.32411886.v2](https://doi.org/10.6084/m9.figshare.32411886.v2) | Sin licencia declarada en Figshare |
| Temperatura diaria | PISCOt v1.2, SENAMHI (Figshare, archivos 40343707 y 40343728) | Sin verificar |
| ETP de referencia | PISCOeo_pm v1.0 (Huerta et al., 2022), en CAMELS-PE | CC BY 4.0 |
| Elevación | Copernicus GLO-30 (bucket público `copernicus-dem-30m`) | Licencia Copernicus DEM (ver atribución abajo) |
| Límites, capitales de distrito y red vial (solo el mapa) | INEI 2023, MTC 2024 e INGEMMET, versiones de GEO GPS Perú | Uso con atribución, sin licencia explícita; solo se publica la figura derivada |

La delimitación y el mapa se hicieron con Copernicus DEM. Atribución exigida por su licencia: «produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved».

Los datos crudos no van en el repositorio, y tampoco las series de lluvia y temperatura promediadas por subcuenca, porque PISCOp v3.0 no declara licencia. `scripts/05_series_subcuencas.py` las rehace (`data/processed/series_subcuencas.csv` y `model/datos_rsminerve.csv`) a partir de PISCO y CAMELS-PE. Sí van las subcuencas, los modelos de RS MINERVE con sus parámetros calibrados y todos los resultados.

## Reproducir

Se necesita RS MINERVE 2.9.1.0 (versión portátil de [CREALP](https://www.crealp.ch/en/rs-minerve-software/), Windows con .NET Framework 4.6.1) y el entorno conda.

```bash
conda env create -f environment.yml
conda activate huancane-rsminerve
export RSMINERVE_DIR="C:/ruta/a/rsminerve/programa"   # carpeta con RSMinerve.RS.dll
export CONDA_ENV_DIR="$CONDA_PREFIX"

# Desde los datos crudos (PISCO, CAMELS-PE y GLO-30)
python scripts/01_recortar_pisco.py RUTA_PISCOp_d.nc RUTA_tmax.nc RUTA_tmin.nc
python scripts/02_preparar_dem.py
python scripts/03_red_drenaje.py
python scripts/04_subcuencas.py
python scripts/05_series_subcuencas.py RUTA_CAMELS_PE

# Modelo, calibración (unos 15 minutos), evaluación, figuras y disponibilidad
scripts/correr_estructura.sh hbv
scripts/correr_estructura.sh gr4j
python scripts/12_comparar_estructuras.py
python scripts/13_control_calidad.py
python scripts/14_mapa.py --departamentos RUTA --provincias RUTA --distritos RUTA \
    --poblados RUTA --vias RUTA --paises RUTA
HUANCANE_ESTRUCTURA=hbv python scripts/15_balance_hidrico.py
```

## Estructura

```
data/processed/   subcuencas (gpkg) y factor mensual de la ETP
model/            modelos de RS MINERVE (.rsm) y parámetros calibrados
scripts/          cadena completa, del recorte de PISCO a la disponibilidad
results/          métricas, contraste del Q75, balance y disponibilidad (gr4j/ y hbv/)
figures/          mapa, control de calidad y desempeño de cada estructura
docs/             memoria de cálculo
```

## Licencia

Código bajo licencia MIT (`LICENSE`). Los datos derivados conservan la licencia de su fuente; cítense CAMELS-PE, PISCO, Copernicus, INEI, MTC e INGEMMET al usarlos.
