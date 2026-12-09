# Oferta y disponibilidad hídrica del río Huancané con RS MINERVE

**Oferta y disponibilidad hídrica superficial del río Huancané hasta la estación Puente Huancané (Puno, Perú, 3 510 km²), con un modelo HBV semidistribuido en RS MINERVE calibrado y validado con caudales diarios de 1990 a 2020. El río entrega 552 hm³/año en promedio, y en estiaje su caudal al 75 % de persistencia baja a 2,1–3,4 m³/s. Esa oferta cubre la demanda registrada por la ANA en todos los meses. Lo que queda para nuevos usos depende del caudal ecológico. Con el 15 % del caudal medio que toma de referencia la norma vigente quedan 240,7 hm³/año, casi todo de enero a abril, y de 0,7 a 1,8 m³/s en estiaje, y con un criterio de caudal bajo como el Q95 no queda agua en estiaje.**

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
| Oferta hídrica | Caudal medio y Q75 mensual actuales (con los usos de aguas arriba), volumen anual, en siete puntos | 552 hm³/año medio y 444 hm³ en el año al 75 % en Puente Huancané; Q75 de 2,1 a 3,4 m³/s de junio a noviembre |
| Disponibilidad (balance oferta–demanda) | Q75 natural frente a las demandas de la ANA (2010) y el caudal ecológico, con tres criterios | Con el 15 % del caudal medio (referencia de la R.J. 267-2019-ANA), sin déficit en la estación, 240,7 hm³/año libres (86 % de enero a abril) y garantía de 97 % o más. Con el 5 % que usó la ANA en 2010, 297,6 hm³/año. Con el Q95 diario, déficit de 14,1 hm³/año de junio a noviembre y garantía de 17 % a 43 % |
| Contraste del Q75 | Q75 simulado frente al observado con intervalo del 90 % por remuestreo | **7 de 12 meses dentro (4 de 6 en estiaje); no alcanza la meta de 10.** Una corrección mensual no pasó su validación cruzada y no se aplica |

*Q75 mensual en Puente Huancané (m³/s)*

| Set | Oct | Nov | Dic | Ene | Feb | Mar | Abr | May | Jun | Jul | Ago |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2,19 | 2,13 | 2,17 | 5,35 | 17,57 | 44,48 | 31,93 | 14,27 | 4,54 | 3,39 | 2,84 | 2,48 |

![Q75 simulado en Puente Huancané y en las subcuencas](figures/hbv/disponibilidad_q75.png)

La oferta al 75 % cubre la demanda actual (35,9 hm³/año, casi toda de riego) en todos los meses. El caudal ecológico lo aprueba la Autoridad Administrativa del Agua, y para el balance se usaron tres criterios. Con el 15 % del caudal medio mensual, que los lineamientos vigentes (R.J. 267-2019-ANA, anexo I) toman de referencia, quedan de 0,7 a 1,8 m³/s libres de junio a noviembre en Puente Huancané. Con el Q95 diario, un criterio de caudal bajo más exigente, no queda agua para nuevos usos en estiaje y la parte atendida de la demanda baja a entre 31 % y 60 %. La memoria de cálculo trae el método, la naturalización del caudal, la sensibilidad al retorno del riego y al error del modelo en estiaje, y la comparación mes a mes con el estudio de la ANA.

![Balance oferta–demanda en Puente Huancané y garantía mensual](figures/hbv/balance_oferta_demanda.png)

## Hasta dónde confiar en los resultados

- El volumen anual y el coeficiente de escorrentía están respaldados por la validación y por el cierre del balance.
- El caudal de cada mes tiene sesgos. El modelo queda por debajo del observado en octubre, noviembre, abril y mayo (de −21 % a −35 % en el caudal medio) y por encima en febrero. El Q75 de febrero sale 46 % alto.
- En estiaje (junio a noviembre) el error del Q75 va de −30 % a +27 %. Corregirlo no cambia el signo del balance en ningún mes. Con el Q95 cambia el tamaño del déficit, sobre todo en noviembre.
- Las subcuencas no tienen aforo. Su error se supone del mismo orden que el de la estación.
- Las demandas son las del estudio de la ANA de 2010 y no incluyen usos informales ni el crecimiento posterior, ni se contrastaron con los derechos vigentes del RADA. La fracción del riego que vuelve al río es un supuesto.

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
| Temperatura diaria | PISCOt v1.2 (Huerta et al., 2022), [doi:10.6084/m9.figshare.c.5959863.v3](https://doi.org/10.6084/m9.figshare.c.5959863.v3) | Sin licencia declarada en Figshare |
| ETP de referencia | PISCOeo_pm v1.0 (Huerta et al., 2022), en CAMELS-PE | CC BY 4.0 |
| Elevación | Copernicus GLO-30 (bucket público `copernicus-dem-30m`) | Licencia Copernicus DEM (ver atribución abajo) |
| Demandas agrícola y poblacional | MINAG-ANA-DCPRH (2010), *Estudio hidrológico de las cuencas Huancané y Suches*, cuadros 9.52, 9.66 y 10.6, transcritos en `data/` | Documento público del Estado peruano, citado con su fuente |
| Límites, capitales de distrito y red vial (solo el mapa) | INEI 2023, MTC 2024 e INGEMMET, versiones de GEO GPS Perú | Uso con atribución, sin licencia explícita; solo se publica la figura derivada |

La delimitación y el mapa se hicieron con Copernicus DEM. Atribución exigida por su licencia: «produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved».

Los datos crudos no van en el repositorio, y tampoco las series de lluvia y temperatura promediadas por subcuenca, porque PISCO no declara licencia. `scripts/05_series_subcuencas.py` las rehace (`data/processed/series_subcuencas.csv` y `model/datos_rsminerve.csv`) a partir de PISCO y CAMELS-PE. Sí van las subcuencas, los modelos de RS MINERVE con sus parámetros calibrados y todos los resultados.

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

# Modelo, calibración (unos 15 minutos), evaluación, figuras y oferta hídrica
scripts/correr_estructura.sh hbv     # incluye la oferta hídrica y el balance oferta–demanda
scripts/correr_estructura.sh gr4j
python scripts/12_comparar_estructuras.py
python scripts/13_control_calidad.py
python scripts/14_mapa.py --departamentos RUTA --provincias RUTA --distritos RUTA \
    --poblados RUTA --vias RUTA --paises RUTA
HUANCANE_ESTRUCTURA=hbv python scripts/15_balance_hidrico.py
```

## Estructura

```
data/             demandas de la ANA (2010) transcritas a CSV
data/processed/   subcuencas (gpkg) y factor mensual de la ETP
model/            modelos de RS MINERVE (.rsm) y parámetros calibrados
scripts/          cadena completa, del recorte de PISCO al balance oferta–demanda
results/          métricas, contraste del Q75, balance hídrico, oferta hídrica y balance oferta–demanda (gr4j/ y hbv/)
figures/          mapa, control de calidad y desempeño de cada estructura
docs/             memoria de cálculo
```

## Licencia

Código bajo licencia MIT (`LICENSE`). Los datos derivados conservan la licencia de su fuente; cítense CAMELS-PE, PISCO, Copernicus, INEI, MTC e INGEMMET al usarlos.
