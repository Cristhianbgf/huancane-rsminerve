# Memoria de cálculo — Oferta y disponibilidad hídrica superficial del río Huancané hasta Puente Huancané

Modelo hidrológico semidistribuido en RS MINERVE 2.9.1.0, paso diario. Periodo de análisis 1990–2020, con 1981–1990 como calentamiento del modelo.

## Resumen

El río Huancané en la estación Puente Huancané (3 510 km²) lleva hoy un caudal medio de 552 hm³/año (569 hm³/año en régimen natural), y el 82 % pasa de enero a abril. En estiaje, de junio a noviembre, el caudal mensual al 75 % de persistencia (Q75) va de 2,1 a 3,4 m³/s. La oferta se estimó con un modelo HBV en RS MINERVE, calibrado y validado con caudales diarios de 1990 a 2020 (NSE diario de 0,80 y 0,78; NSE mensual de 0,86 y 0,85).

La demanda que registró la ANA en 2010 es de 35,9 hm³/año, casi toda de riego, y la oferta al 75 % la cubre en todos los meses. La disponibilidad para nuevos usos depende del caudal ecológico. Con la referencia del 15 % del caudal medio mensual de los lineamientos vigentes de la ANA quedan 240,7 hm³/año, el 86 % de enero a abril, que sin almacenamiento no se puede aprovechar, y de junio a noviembre entre 0,7 y 1,8 m³/s, con una garantía de 97 % o más en Puente Huancané. Con el Q95 diario, un criterio de caudal bajo más exigente, hay déficit de junio a noviembre (14,1 hm³/año) y no quedaría agua para nuevos usos en esos meses.

El modelo reproduce el volumen anual y cae dentro del intervalo del Q75 observado en 4 de los 6 meses de estiaje. Los mayores errores están en noviembre (−30 %) y febrero (+46 %), y las subcuencas no tienen aforo. Las conclusiones y recomendaciones están en la sección 11.

## 1. Objetivo y alcance

Estimar la oferta hídrica superficial del río Huancané en la estación Puente Huancané y en la salida de sus subcuencas, que no tienen aforo. Se entregan el caudal medio mensual, el caudal mensual al 75 % de persistencia (Q75), el volumen anual de la oferta y el balance hídrico medio de cada subcuenca. La disponibilidad para nuevos usos sale del balance entre esa oferta, las demandas y el caudal ecológico.

Dentro del alcance están el control de calidad de los datos, la delimitación de subcuencas, la preparación de forzantes por subcuenca, el modelo en RS MINERVE, su calibración y validación con criterios de ajuste fijados antes de calibrar, el balance hídrico, la oferta hídrica y el balance oferta–demanda con las demandas del estudio de la ANA (2010). Quedan fuera el levantamiento propio de demandas, su actualización con los derechos vigentes del Registro Administrativo de Derechos de Agua (RADA) de la ANA, los escenarios climáticos y la incertidumbre de parámetros.

## 2. Área de estudio

El río Huancané drena hacia el lago Titicaca, en el departamento de Puno. Hasta la estación Puente Huancané (CAMELS-PE `PE_210201`, 15,213° S y 69,795° O) la cuenca tiene 3 550 km² según CAMELS-PE y 3 509,9 km² según la delimitación de este estudio (−1,1 %; el 98,7 % de su superficie coincide con el polígono de CAMELS-PE). No tiene embalses aguas arriba (atributo `reservoir_n` = 0) y está entera en territorio peruano.

Se dividió en cuatro subcuencas a partir de sus dos confluencias principales (figura 1 y tabla 1).

![Figura 1](../figures/mapa_ubicacion.png)

*Figura 1. Ubicación de la cuenca del río Huancané hasta Puente Huancané, con las subcuencas del modelo, la red de drenaje, los límites políticos, la red vial nacional y las capitales de distrito. Mapa principal y mapa de Puno en WGS 84 / UTM zona 19 Sur, el del Perú en coordenadas geográficas WGS 84; el principal a escala 1:1 000 000 a 16 cm de ancho. Fuentes INEI 2023 (límites y capitales de distrito), MTC 2024 (red vial nacional), INGEMMET (países limítrofes), Copernicus GLO-30 (relieve, red de drenaje y lago) y CAMELS-PE (estación).*

*Tabla 1. Subcuencas del modelo.*

| Subcuenca | Descripción | Área (km²) | Cota media (m s. n. m.) | Lluvia media (mm/año) |
|---|---|---|---|---|
| SC1 | Rama noroeste hasta la confluencia B | 929,5 | 4 385 | 741 |
| SC2 | Rama noreste hasta la confluencia B | 907,7 | 4 295 | 823 |
| SC3 | Rama sureste hasta la confluencia A | 1 105,6 | 4 124 | 651 |
| SC4 | Intercuenca de B y A hasta Puente Huancané | 567,1 | 4 017 | 649 |
| Cuenca | | 3 509,9 | | 719 |

Lluvia media de los años hidrológicos 1990/91 a 2019/20.

## 3. Información utilizada

*Tabla 2. Fuentes de datos.*

| Dato | Fuente | Resolución y periodo | Uso |
|---|---|---|---|
| Caudal diario observado | CAMELS-PE v1.0.1 (Llauca et al., 2026), estación `PE_210201` | Diario, sep-1988 a 2020 | Calibración, validación y contraste del Q75 |
| Lluvia diaria | PISCOp v3.0 (Gutierrez y Lavado-Casimiro, 2026) | 0,1°, 1981–2020 | Forzante por subcuenca |
| Temperatura máxima y mínima diarias | PISCOt v1.2 (Huerta et al., 2022) | 0,1°, 1981–2020 | ETP de Hargreaves y temperatura de HBV |
| ETP de referencia | PISCOeo_pm v1.0 (Huerta et al., 2022), variable `pet` de CAMELS-PE | Diario, 1981–2016 | Ajuste mensual de la ETP de Hargreaves |
| Modelo digital de elevación | Copernicus GLO-30 (ESA, 2021) | 30 m | Delimitación y mapa |
| Límites, capitales de distrito y red vial | INEI (2023), MTC (2024), INGEMMET, en las versiones de GEO GPS Perú | — | Mapa de ubicación |
| Demandas de agua agrícola y poblacional | MINAG-ANA-DCPRH (2010), cuadros 9.52 y 9.66 | Mensual por subcuenca, riego de la campaña 2010-2011 y caudales poblacionales otorgados en 2009 | Balance oferta–demanda |

El modelo termina en 2020 porque PISCOt v1.2 llega hasta ese año. El caudal de CAMELS-PE viene en mm/día y se pasa a m³/s con el área de la estación en CAMELS-PE (3 549,968 km²).

## 4. Control de calidad de los datos

El control se hizo por año hidrológico (septiembre a agosto), de 1988/89 a 2019/20 (`scripts/13_control_calidad.py`, figura 2).

- **Completitud.** El caudal tiene dato en el 92,4 % de los días (10 805 de 11 688). Hay 26 años completos de 32, contando como completo un año con al menos 330 días con dato. Los vacíos se concentran en junio–agosto, cuando algunos meses tienen la mitad de los días. Solo dos vacíos superan los 30 días, y el más largo va del 18-mar al 14-jul de 2020 (119 días).
- **Coeficiente de escorrentía.** En los años completos, Q/P anual va de 0,11 (1989/90) a 0,39 (2002/03), con media 0,23. No hay años con Q/P mayor que 1 ni saltos aislados, así que lluvia y caudal son coherentes año a año.
- **Doble masa.** La curva de lluvia acumulada contra caudal acumulado tiene pendiente 0,266 en la primera mitad de los años completos y 0,231 en la segunda (cociente 0,87). El cambio es moderado. Puede venir de la variabilidad climática (la segunda mitad llovió menos, 699 frente a 734 mm/año, y el coeficiente de escorrentía bajó de 0,24 a 0,22) o de cambios en la curva de descarga de la estación. Como el periodo de validación (2010–2020) cae en la segunda mitad, su sesgo de volumen (sección 7) se lee junto con este dato.
- **Caudal medio observado.** 18,2 m³/s (sep-1988 a 2020, días con dato).

![Figura 2](../figures/control_calidad.png)

*Figura 2. Control de calidad. (a) Fracción de días con caudal por mes. (b) Curva de doble masa con rectas ajustadas a cada mitad. (c) Coeficiente de escorrentía anual.*

## 5. Delimitación y forzantes

### 5.1 Subcuencas

El GLO-30 se reproyectó a UTM 19S (30 m). Las direcciones de flujo se calcularon con pyflwdir (Eilander et al., 2021) tras rellenar depresiones (priority-flood). La salida se fijó en la celda más cercana a la estación cuya área drenada difiere menos de 5 % de la publicada, a 166 m de la estación. El ajuste automático de pyflwdir se descartó porque llevaba la salida a otro cauce. Las subcuencas se cortaron en las dos confluencias principales.

### 5.2 Lluvia y temperatura

La lluvia y la temperatura de cada subcuenca son el promedio de las celdas de 0,1° de PISCO, pesado por el área de cada celda dentro de la subcuenca. Este dato por subcuenca entra a RS MINERVE como una estación virtual (`model/datos_rsminerve.csv`).

### 5.3 Evapotranspiración potencial

La ETP diaria se calculó con Hargreaves-Samani (Hargreaves y Samani, 1985; Allen et al., 1998, ec. 52) con la Tmax y Tmin de cada subcuenca. Frente a PISCOeo_pm (Huerta et al., 2022), que usa Penman-Monteith, Hargreaves subestima la ETP en la estación seca y la sobrestima en la lluviosa. Por eso se multiplicó por un factor mensual igual al cociente entre PISCOeo_pm y Hargreaves en el promedio de cuenca de 1981–2016 (tabla 3), el mismo para las cuatro subcuencas. Con este ajuste la ETP media de la cuenca es de 1 161 mm/año en 1990/91–2019/20.

*Tabla 3. Factor mensual de la ETP (Penman-Monteith / Hargreaves).*

| Ene | Feb | Mar | Abr | May | Jun | Jul | Ago | Set | Oct | Nov | Dic |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0,93 | 0,93 | 0,95 | 1,00 | 1,09 | 1,17 | 1,17 | 1,15 | 1,08 | 1,01 | 0,97 | 0,93 |

## 6. Modelo en RS MINERVE

### 6.1 Topología

El modelo (`model/huancane_hbv.rsm`) tiene una estación virtual y un modelo de lluvia–escorrentía por subcuenca. Los cuatro caudales se suman en las confluencias B (SC1 + SC2), A (con SC3) y la salida (con SC4). Allí un comparador los enfrenta al caudal observado. No se incluyeron tramos de río porque, con paso diario, el tiempo de viaje entre confluencias (menos de un día) queda dentro del tránsito de cada subcuenca. El archivo `.rsm` se genera por script (`scripts/06_generar_modelo.py`) y puede abrirse en la interfaz de RS MINERVE.

### 6.2 Estructura del modelo

Se compararon dos estructuras de RS MINERVE con los mismos datos, periodos y función objetivo.

- **GR4J** (Perrin et al., 2003). Cuatro parámetros, con un almacén de producción y uno de tránsito no lineal.
- **HBV** (Bergström, 1995; García Hernández et al., 2020, sección 8.7). Humedad del suelo con evapotranspiración real que depende de la humedad, un embalse superior y uno inferior lineales, y un módulo de nieve.

Las dos cumplen las métricas de ajuste (sección 7). HBV reproduce mejor el Q75 mensual, que es el producto del estudio (4 de 12 meses dentro del intervalo con GR4J y 7 de 12 con HBV), así que **los resultados se dan con HBV**. GR4J queda en el repositorio como comparación (`results/comparacion_estructuras.csv`).

La nieve no pesa en esta cuenca. La temperatura media diaria de las subcuencas no baja de 0,88 °C en 1981–2020, de modo que la precipitación entra como lluvia. Los parámetros de nieve se fijaron en valores habituales (CFMax 3 mm/°C/d, TT 0 °C, TTInt 2 °C, CFR 0,05, CWH 0,1) y no se calibraron.

### 6.3 Calibración

- **Algoritmo.** SCE-UA del calibrador de RS MINERVE (Duan et al., 1992), con semilla fija.
- **Función objetivo.** 0,5 × KGE (Gupta et al., 2009) + 0,5 × Nash del logaritmo del caudal, para pesar crecidas, volumen y estiaje.
- **Parámetros.** Un solo juego para las cuatro subcuencas. Con un solo aforo, parámetros distintos por subcuenca no se pueden identificar.
- **Periodos.** Calentamiento de ene-1981 a ago-1990, calibración de sep-1990 a ago-2010 y validación de sep-2010 a ago-2020.
- **Métricas.** NSE, KGE, PBIAS y r, calculados en Python solo con los días que tienen caudal observado (`scripts/09_evaluar.py`), porque RS MINERVE interpola los vacíos del caudal de referencia. En paso mensual se usan los meses con al menos 25 días observados.

Dos detalles de RS MINERVE 2.9 se comprobaron leyendo los archivos que escribe el programa (`SaveParametersAs`).

1. Los parámetros se guardan en mm, mm/d y 1/d, no en metros como dice la tabla del manual técnico (García Hernández et al., 2020).
2. En HBV, PWP es una fracción de FC (García Hernández et al., 2020, ec. 8.77) que el programa muestra multiplicada por 1 000.

*Tabla 4. Parámetros calibrados de HBV.*

| Parámetro | Significado | Rango de búsqueda | Valor |
|---|---|---|---|
| Beta | Exponente de la recarga del suelo | 1–6 | 5,32 |
| FC | Capacidad máxima del suelo (mm) | 50–1 000 | 279,1 |
| PWP | Fracción de FC sobre la cual ETR = ETP | 0,02–1 | 0,300 |
| SUMax | Umbral del embalse superior (mm) | 1–500 | 22,1 |
| Kr | Descarga rápida sobre SUMax (1/d) | 0,05–1 | 0,521 |
| Ku | Descarga del embalse superior (1/d) | 0,005–0,5 | 0,211 |
| Kperc | Percolación al embalse inferior (1/d) | 0,001–1 | 0,0476 |
| Kl | Descarga del embalse inferior (1/d) | 0,0005–0,2 | 0,00357 |

Los parámetros quedan dentro de sus rangos y ninguno toca un borde. Ku equivale a un tiempo de respuesta de unos 5 días y Kl a unos 280 días, que es el caudal base que sostiene el estiaje.

## 7. Calibración y validación

**Criterio de aceptación**, fijado antes de calibrar. En paso mensual, NSE > 0,65 y |PBIAS| < 15 % (nivel «bueno» de Moriasi et al., 2007) y KGE > 0,7, en calibración y en validación.

*Tabla 5. Desempeño de HBV en Puente Huancané.*

| Periodo | Paso | n | NSE | KGE | PBIAS | r |
|---|---|---|---|---|---|---|
| Calibración (1990–2010) | diario | 6 796 | 0,797 | 0,896 | +0,4 % | 0,897 |
| Calibración (1990–2010) | mensual | 211 | 0,860 | 0,927 | +1,0 % | 0,932 |
| Validación (2010–2020) | diario | 3 323 | 0,784 | 0,832 | −7,8 % | 0,887 |
| Validación (2010–2020) | mensual | 101 | 0,849 | 0,844 | −8,5 % | 0,924 |

El modelo cumple el criterio en los dos periodos. Con GR4J el NSE mensual fue 0,850 en calibración y 0,806 en validación. En validación el modelo subestima el volumen en 8,5 %, en el mismo sentido que el cambio de pendiente de la doble masa (sección 4).

![Figura 3](../figures/hbv/hidrograma_diario.png)

*Figura 3. Caudal diario observado y simulado en Puente Huancané.*

![Figura 4](../figures/hbv/caudal_mensual.png)

*Figura 4. Caudal medio mensual observado y simulado, serie y dispersión.*

![Figura 5](../figures/hbv/curva_duracion.png)

*Figura 5. Curvas de duración del caudal diario en calibración y validación.*

## 8. Balance hídrico

*Tabla 6. Balance hídrico medio anual simulado, años hidrológicos 1990/91 a 2019/20 (`scripts/15_balance_hidrico.py`).*

| Subcuenca | P (mm) | ETP (mm) | ETR (mm) | Q (mm) | ΔS (mm) | Q/P | ETR/ETP |
|---|---|---|---|---|---|---|---|
| SC1 | 741 | 1 145 | 569 | 172 | 0,2 | 0,23 | 0,50 |
| SC2 | 823 | 1 140 | 587 | 237 | −1,1 | 0,29 | 0,51 |
| SC3 | 651 | 1 157 | 544 | 108 | −0,5 | 0,17 | 0,47 |
| SC4 | 649 | 1 227 | 548 | 101 | 0,0 | 0,16 | 0,45 |
| Cuenca | 719 | 1 161 | 562 | 157 | −0,4 | 0,22 | 0,48 |

La evapotranspiración real se lleva el 78 % de la lluvia. La cuenca está limitada por agua, porque la ETR es la mitad de la ETP. El cierre del balance (ΔS) no supera 1,1 mm/año en valor absoluto en ninguna subcuenca. El coeficiente de escorrentía simulado de la cuenca (0,22) coincide con el observado (0,23 en los años completos). SC2, la subcuenca más lluviosa, aporta el 39 % del caudal con el 26 % del área. SC3 y SC4 son las más secas.

## 9. Oferta hídrica y balance oferta–demanda

### 9.1 Método

Para cada mes del año se ordenaron de mayor a menor los 30 caudales medios mensuales simulados (1990/91 a 2019/20), y se tomó el Q75 con la posición de graficación de Weibull, P = m/(n + 1). Los puntos de interés son la salida de SC1, SC2 y SC3, las confluencias B y A, el aporte propio de SC4 (la intercuenca que llega a la estación) y Puente Huancané (`scripts/11_disponibilidad.py`). En este estudio el estiaje va de junio a noviembre, los meses con Q75 observado menor que 4 m³/s (tabla 7).

### 9.2 Contraste del Q75 con el caudal observado

Antes de dar la oferta, el Q75 simulado en Puente Huancané se contrastó con el observado en los meses aforados. Como referencia se usó el intervalo del 90 % del Q75 observado, obtenido por remuestreo de años (2 000 réplicas; Efron y Tibshirani, 1993). Este intervalo mide cuánto variaría el Q75 observado solo por los años que tocó medir. Se fijó como meta que el Q75 simulado cayera dentro del intervalo en al menos 10 de los 12 meses.

*Tabla 7. Q75 mensual observado y simulado en Puente Huancané (m³/s). Ambos se calculan solo con los meses aforados y, en el simulado, con los mismos días observados; por eso el Q75 simulado difiere un poco del de la tabla 9, que usa los 30 años completos.*

| Mes | Meses aforados | Q75 observado | Intervalo 90 % | Q75 simulado | Diferencia | Dentro |
|---|---|---|---|---|---|---|
| Set | 25 | 1,88 | 1,52–2,43 | 2,13 | +14 % | sí |
| Oct | 27 | 2,42 | 2,03–2,83 | 2,15 | −11 % | sí |
| Nov | 29 | 3,14 | 2,49–4,12 | 2,20 | −30 % | no |
| Dic | 30 | 5,61 | 4,86–8,04 | 5,39 | −4 % | sí |
| Ene | 30 | 19,92 | 17,71–26,15 | 17,57 | −12 % | no |
| Feb | 30 | 30,30 | 23,55–35,92 | 44,23 | +46 % | no |
| Mar | 29 | 29,63 | 23,82–33,12 | 31,76 | +7 % | sí |
| Abr | 29 | 14,53 | 11,68–19,33 | 14,02 | −4 % | sí |
| May | 29 | 5,76 | 4,65–7,79 | 4,48 | −22 % | no |
| Jun | 19 | 3,78 | 3,29–4,68 | 3,37 | −11 % | sí |
| Jul | 18 | 2,34 | 1,97–2,70 | 2,93 | +25 % | no |
| Ago | 17 | 1,95 | 1,63–2,71 | 2,48 | +27 % | sí |

HBV cumple en 7 de 12 meses, así que la meta no se alcanzó. Las diferencias más grandes están en noviembre, con el inicio de lluvias más lento que el real, y en febrero. En los diez febreros de menor caudal observado, el modelo da de 1,1 a 2,1 veces el caudal medido. En estiaje (junio a noviembre) el error va de −30 % a +27 %, con 4 de esos 6 meses dentro del intervalo.

Se probó corregir el sesgo con un factor por mes medido en la estación (Q75 observado / Q75 simulado). El factor se validó partiendo los años en pares e impares y aplicando los factores de una mitad a la otra. La meta era que el Q75 corregido cayera dentro del intervalo de la mitad de prueba en al menos 10 de 12 meses, en las dos mitades. Con la corrección cae dentro en 9 meses (años impares) y 6 (años pares); sin ella, en 8 y 9 (`results/hbv/validacion_correccion.csv`). En total la corrección acierta 15 de 24 veces y el modelo sin corregir 17. El sesgo no es estable entre mitades. Cambia de signo en septiembre, marzo y junio (junio −15 % y +42 %) y cambia mucho de tamaño en noviembre (−13 % y −46 %) y mayo (−38 % y −19 %). **La corrección no pasó su validación y la oferta se da sin corregir.**

### 9.3 Oferta hídrica

Las tablas 8 a 10 dan el caudal simulado. Como el modelo se calibró con el caudal observado, que ya descuenta los usos de aguas arriba, estas cifras son el caudal que hoy llega a cada punto. La oferta natural que entra al balance se obtiene en el apartado 9.4.

*Tabla 8. Caudal medio mensual simulado (m³/s), 1990/91 a 2019/20.*

| Punto | Set | Oct | Nov | Dic | Ene | Feb | Mar | Abr | May | Jun | Jul | Ago |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SC1 | 0,78 | 0,81 | 1,08 | 2,76 | 11,42 | 17,90 | 15,53 | 6,29 | 1,97 | 1,18 | 1,01 | 0,90 |
| SC2 | 1,03 | 0,98 | 1,23 | 4,68 | 16,90 | 27,11 | 17,53 | 6,84 | 2,55 | 1,77 | 1,34 | 1,18 |
| Confluencia B | 1,81 | 1,79 | 2,31 | 7,43 | 28,31 | 45,01 | 33,06 | 13,13 | 4,53 | 2,94 | 2,35 | 2,08 |
| SC3 | 0,61 | 0,57 | 0,74 | 1,84 | 5,67 | 13,31 | 13,98 | 4,87 | 1,91 | 1,00 | 0,78 | 0,69 |
| Confluencia A | 2,42 | 2,36 | 3,05 | 9,27 | 33,99 | 58,32 | 47,04 | 18,00 | 6,44 | 3,94 | 3,13 | 2,76 |
| SC4 (aporte propio) | 0,28 | 0,28 | 0,35 | 0,88 | 4,07 | 6,14 | 6,00 | 2,04 | 0,78 | 0,44 | 0,36 | 0,32 |
| Puente Huancané | 2,70 | 2,63 | 3,40 | 10,15 | 38,06 | 64,46 | 53,04 | 20,05 | 7,22 | 4,38 | 3,49 | 3,08 |

*Tabla 9. Caudal mensual al 75 % de persistencia (m³/s).*

| Punto | Set | Oct | Nov | Dic | Ene | Feb | Mar | Abr | May | Jun | Jul | Ago |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SC1 | 0,63 | 0,65 | 0,67 | 1,16 | 5,95 | 11,51 | 9,95 | 4,47 | 1,35 | 1,00 | 0,82 | 0,73 |
| SC2 | 0,88 | 0,81 | 0,87 | 2,00 | 9,29 | 19,12 | 11,05 | 4,41 | 1,66 | 1,28 | 1,11 | 0,99 |
| Confluencia B | 1,53 | 1,49 | 1,52 | 3,81 | 14,65 | 30,18 | 21,85 | 8,89 | 2,91 | 2,34 | 1,97 | 1,75 |
| SC3 | 0,45 | 0,42 | 0,45 | 0,76 | 2,32 | 6,49 | 7,02 | 2,91 | 0,93 | 0,68 | 0,57 | 0,51 |
| Confluencia A | 1,99 | 1,93 | 1,93 | 4,97 | 16,27 | 39,97 | 28,92 | 12,75 | 4,12 | 3,10 | 2,54 | 2,23 |
| SC4 (aporte propio) | 0,19 | 0,20 | 0,20 | 0,38 | 1,22 | 3,55 | 3,26 | 1,45 | 0,41 | 0,30 | 0,24 | 0,23 |
| Puente Huancané | 2,19 | 2,13 | 2,17 | 5,35 | 17,57 | 44,48 | 31,93 | 14,27 | 4,54 | 3,39 | 2,84 | 2,48 |

*Tabla 10. Volumen anual de la oferta (hm³), años hidrológicos 1990/91 a 2019/20. El volumen al 75 % es el del año hidrológico que se supera en el 75 % de los años.*

| Punto | Área (km²) | Volumen medio | Volumen al 75 % | Mínimo | Máximo | Lámina media (mm) |
|---|---|---|---|---|---|---|
| SC1 | 929,5 | 160,0 | 126,5 | 81,8 | 291,6 | 172 |
| SC2 | 907,7 | 215,3 | 179,1 | 125,6 | 344,8 | 237 |
| Confluencia B | 1 837,2 | 375,3 | 309,9 | 207,4 | 607,7 | 204 |
| SC3 | 1 105,6 | 119,4 | 82,3 | 45,3 | 240,7 | 108 |
| Confluencia A | 2 942,8 | 494,7 | 405,1 | 264,8 | 826,4 | 168 |
| SC4 (aporte propio) | 567,1 | 57,1 | 34,3 | 19,0 | 115,7 | 101 |
| Puente Huancané | 3 509,9 | 551,8 | 444,4 | 283,9 | 933,9 | 157 |

![Figura 6](../figures/hbv/disponibilidad_q75.png)

*Figura 6. Izquierda, caudal medio y Q75 mensual simulados en Puente Huancané, con el Q75 observado y su intervalo del 90 %. Derecha, Q75 mensual en la salida de las subcuencas sin aforo (escala logarítmica).*

El régimen es marcadamente estacional. De enero a abril pasa el 82 % del volumen anual. De junio a noviembre el Q75 en Puente Huancané se mantiene entre 2,1 y 3,4 m³/s. Septiembre a noviembre es el periodo crítico, con Q75 de 2,1 a 2,2 m³/s en la estación y de 0,4 a 0,9 m³/s en cada subcuenca de cabecera. En un año al 75 % de persistencia, la cuenca entrega 444 hm³ en Puente Huancané. Esa cifra no es la suma de los Q75 mensuales, que da 345 hm³ (362 hm³ con el caudal naturalizado del apartado 9.4), porque los meses secos de distintos años no caen en un mismo año. El balance oferta–demanda usa los Q75 mensuales, como la ANA (2010).

### 9.4 Balance oferta–demanda

**Demandas.** Se tomaron del estudio hidrológico de la ANA para las cuencas Huancané y Suches (MINAG-ANA-DCPRH, 2010), la más reciente que se encontró con demandas mensuales por subcuenca. La demanda agrícola (cuadro 9.52 de la fuente) sale del plan de cultivo y riego 2010-2011 de la ALA Huancané, con 2 345,6 ha bajo riego y una eficiencia de riego del 45 %. La poblacional (cuadro 9.66) son los caudales otorgados a usuarios no agrarios en 2009, 65,4 l/s en total. Según la fuente suman 35,87 hm³/año, 33,83 agrícolas y 2,04 poblacionales. La fuente no registra demanda pecuaria, industrial ni minera en esta cuenca. Las cifras transcritas están en `data/demandas_ana2010.csv`. Las nueve subcuencas de la ANA se asignaron a las del modelo por su área y por los ríos y distritos que describe la fuente (tabla 11).

*Tabla 11. Subcuencas de la ANA (2010) asignadas a las del modelo y su demanda anual (hm³).*

| Subcuenca del modelo | Subcuencas de la ANA | Área ANA (km²) | Demanda agrícola | Demanda poblacional |
|---|---|---|---|---|
| SC1 (929,5 km²) | Muñani | 889,4 | 13,5 | 0,2 |
| SC2 (907,7 km²) | Alto Huancané y Pistune | 905,2 | 9,0 | 0,2 |
| SC3 (1 105,6 km²) | Tuyto | 1 107,1 | 6,2 | 0,3 |
| SC4 (567,1 km²) | Medio Alto, Medio, Medio Bajo y Bajo Huancané y Llache | 729,4 | 5,2 | 1,3 |
| Puente Huancané | Todas | 3 631,2 | 33,8 | 2,1 |

Aquí la demanda poblacional se pasó a volumen con años de 365,25 días y suma 2,06 hm³, un 1 % más que en la fuente. El área de la ANA en SC4 y en el total es mayor porque llega a la desembocadura en el Titicaca. La fuente ubica la estación al final de las áreas con demanda, así que toda la demanda se cuenta aguas arriba de Puente Huancané.

**Oferta natural.** El caudal observado en Puente Huancané ya viene descontado de los usos de aguas arriba, y el modelo se calibró con él, así que la serie simulada representa el caudal que queda después de esos usos. Para el balance se naturalizó sumándole el consumo neto, es decir la demanda poblacional y el 45 % de la agrícola. El supuesto es que el 55 % que se pierde en el riego vuelve al río antes del punto de balance. Como sensibilidad se repitió el cálculo sin retorno, sumando la demanda entera. La oferta es el Q75 de cada mes de la serie naturalizada, con el método del apartado 9.1.

**Caudal ecológico.** Lo aprueba la Autoridad Administrativa del Agua (R.J. 267-2019-ANA, artículo 8). Para este estudio los lineamientos vigentes sirvieron de guía. Su anexo I, numeral 4.2, pide una serie de caudales de al menos 20 años, que puede venir de un modelo, y entre los métodos que propone está el de porcentaje, que toma como referencia el 15 % del caudal medio mensual y lo ajusta según el régimen hídrico y la importancia ecológica del río. El 15 % es entonces un valor de referencia y no un caudal ecológico aprobado. El balance se da con tres criterios. El principal es esa referencia del 15 %. El segundo es el 5 % del caudal medio mensual, el que usó la ANA en esta cuenca en 2010, y sirve para comparar con ese estudio. El tercero es el caudal diario superado el 95 % del tiempo en cada mes (Q95), un índice de caudal bajo más exigente (Smakhtin, 2001), que se usa como cota conservadora.

**Balance y garantía.** El superávit de cada mes es la oferta al 75 % menos la demanda y el caudal ecológico. La garantía es el porcentaje de los 30 años en que el caudal medio natural del mes cubre la demanda más el caudal ecológico (`scripts/16_balance_oferta_demanda.py`).

*Tabla 12. Balance oferta–demanda en Puente Huancané con HBV (m³/s). Con el 5 % la garantía es del 100 % en todos los meses. En mayo el superávit con el Q95 es de −0,004 m³/s, sin margen, y la figura 7 lo cuenta como mes con déficit.*

| Mes | Oferta natural al 75 % | Demanda | Qeco 15 % | Superávit con 15 % | Garantía con 15 % (%) | Qeco 5 % | Superávit con 5 % | Qeco Q95 | Superávit con Q95 | Garantía con Q95 (%) |
|---|---|---|---|---|---|---|---|---|---|---|
| Set | 2,99 | 1,71 | 0,53 | 0,76 | 97 | 0,18 | 1,11 | 2,45 | −1,17 | 23 |
| Oct | 2,91 | 1,67 | 0,51 | 0,73 | 97 | 0,17 | 1,07 | 2,40 | −1,15 | 17 |
| Nov | 2,87 | 1,47 | 0,62 | 0,78 | 100 | 0,21 | 1,19 | 2,37 | −0,98 | 43 |
| Dic | 5,77 | 0,84 | 1,58 | 3,34 | 100 | 0,53 | 4,40 | 2,47 | 2,45 | 93 |
| Ene | 17,65 | 0,08 | 5,72 | 11,84 | 100 | 1,91 | 15,66 | 7,55 | 10,02 | 100 |
| Feb | 44,62 | 0,22 | 9,69 | 34,71 | 100 | 3,23 | 41,17 | 13,68 | 30,72 | 100 |
| Mar | 32,21 | 0,55 | 8,00 | 23,66 | 100 | 2,67 | 28,99 | 11,77 | 19,89 | 100 |
| Abr | 14,89 | 1,30 | 3,10 | 10,49 | 100 | 1,03 | 12,56 | 5,55 | 8,04 | 97 |
| May | 5,31 | 1,63 | 1,20 | 2,48 | 100 | 0,40 | 3,28 | 3,68 | −0,00 | 77 |
| Jun | 4,12 | 1,54 | 0,77 | 1,81 | 100 | 0,26 | 2,32 | 3,20 | −0,62 | 40 |
| Jul | 3,38 | 1,11 | 0,60 | 1,66 | 100 | 0,20 | 2,07 | 2,74 | −0,47 | 43 |
| Ago | 3,19 | 1,50 | 0,57 | 1,13 | 100 | 0,19 | 1,51 | 2,66 | −0,96 | 30 |

![Figura 7](../figures/hbv/balance_oferta_demanda.png)

*Figura 7. Izquierda, oferta al 75 % en Puente Huancané frente a la demanda agrícola y poblacional, con la demanda más el caudal ecológico según cada criterio. Los meses sombreados tienen déficit con el Q95. Derecha, garantía mensual en Puente Huancané con los tres criterios y en cada subcuenca con el Q95.*

Con la referencia del 15 % hay superávit en todos los meses en Puente Huancané. Quedan 240,7 hm³/año por encima de la demanda y del caudal ecológico, el 86 % de enero a abril, que sin almacenamiento no se puede aprovechar, y de junio a noviembre entre 0,7 y 1,8 m³/s libres para nuevos usos, con el mínimo en octubre. La garantía va del 97 % al 100 % en todos los meses. En las subcuencas de cabecera baja a 87 % en septiembre y octubre en SC1 y a 93 % en octubre en SC3. En SC4 el balance con su aporte propio no es representativo. Según la fuente, la mayor parte de su demanda (Medio Alto, Medio, Medio Bajo y Bajo Huancané, con 2,9 de sus 5,2 hm³ agrícolas y 36 de sus 41 l/s poblacionales) se capta del cauce principal, que ya entra en el balance de Puente Huancané. Solo Llache depende del aporte propio de SC4. Lo mismo vale para SC4 con los otros dos criterios.

Con el 5 % que usó la ANA en 2010 hay superávit en todos los meses y en todos los puntos. En Puente Huancané la demanda y el caudal ecológico se cubren los 30 años. En las subcuencas la garantía baja a 97 % en septiembre y octubre en SC1 y SC3, y a entre 90 % y 97 % de agosto a octubre en SC4. En Puente Huancané quedan 297,6 hm³/año al 75 % por encima de la demanda y del caudal ecológico, con el mínimo en octubre (1,07 m³/s). De junio a noviembre quedan entre 1,1 y 2,3 m³/s libres para nuevos usos.

Con el Q95 el estiaje queda comprometido. De junio a noviembre la oferta al 75 % no alcanza para la demanda más el caudal ecológico, y mayo queda sin margen. El déficit suma 14,1 hm³/año y la garantía baja a entre 17 % y 43 % de junio a noviembre. Pasa lo mismo en las cuatro subcuencas, salvo mayo en SC3 (`results/hbv/balance_oferta_demanda.csv`). Ese Q95 se calcula sobre el régimen natural. En julio, agosto y septiembre (2,4 a 2,7 m³/s) supera el Q75 que hoy pasa por la estación con los usos actuales (1,9 a 2,3 m³/s, tabla 7), y el caudal medido quedó por debajo de él en el 35 % a 40 % de los meses aforados. Con los usos de hoy, ese caudal ecológico ya no se respetaría en uno de cada tres años. La comparación exagera en julio y agosto, porque el modelo sobrestima el Q75 de esos meses en 25 % y 27 % (tabla 7). Si la Autoridad Administrativa del Agua aprobara un caudal ecológico de ese orden, el artículo 5.2 de la R.J. 267-2019-ANA impediría otorgar nuevos derechos de mayo a noviembre.

El supuesto del retorno no cambia el balance con el Q95. Sin retorno, el caudal naturalizado sube lo mismo en la oferta al 75 % que en el Q95, porque la demanda es constante dentro de cada mes. Con los porcentajes del caudal medio sí pesa. Sin retorno el superávit en Puente Huancané sube de 0,4 a 0,9 m³/s de abril a diciembre con el 5 % (de 0,4 a 0,8 m³/s con el 15 %) y menos de 0,3 m³/s de enero a marzo. En Puente Huancané GR4J da los mismos meses con déficit y un déficit anual algo mayor (18,0 hm³ con el Q95 y ninguno con el 15 % ni con el 5 %).

**Sensibilidad al error del Q75 en estiaje.** Se repitió el balance corrigiendo el Q75 de junio a noviembre por su diferencia con el observado (tabla 7). El superávit sigue positivo en todos esos meses, entre 0,5 y 2,2 m³/s con la referencia del 15 % (0,7 a 1,8 m³/s sin corregir) y entre 0,8 y 2,7 m³/s con el 5 % (1,1 a 2,3 m³/s sin corregir). Con el Q95 el déficit se mantiene de junio a noviembre, tanto si el Q95 se corrige con el mismo factor como si se deja fijo. Su tamaño sí depende del error. En noviembre, que el modelo subestima en 30 %, el déficit va de 0,05 a 1,07 m³/s según la variante, frente a 0,98 m³/s sin corregir. Esta corrección sirve solo como prueba de sensibilidad, porque no pasó su validación (apartado 9.2).

La ANA (2010) obtuvo para la cuenca entera, en la desembocadura, una oferta al 75 % de 409,3 hm³ y un superávit de 341,8 hm³, sin meses con déficit. Con el mismo criterio del 5 %, este estudio da 361,9 y 297,6 hm³ en Puente Huancané, también sin déficit (`results/hbv/comparacion_ana2010.csv`). Las cifras no son del todo comparables porque cambian el punto (3 631 frente a 3 510 km²), el periodo (1956–2009 frente a 1990–2020) y el modelo de oferta (Lutz Scholz frente a HBV).

*Tabla 13. Oferta al 75 % y superávit con el criterio del 5 %, ANA (2010) en la desembocadura y este estudio en Puente Huancané (hm³).*

| Mes | Oferta ANA | Oferta este estudio | Superávit ANA | Superávit este estudio |
|---|---|---|---|---|
| Set | 5,86 | 7,75 | 1,00 | 2,87 |
| Oct | 8,92 | 7,80 | 3,76 | 2,88 |
| Nov | 14,83 | 7,43 | 9,80 | 3,08 |
| Dic | 26,22 | 15,44 | 21,54 | 11,77 |
| Ene | 68,19 | 47,26 | 62,80 | 41,93 |
| Feb | 94,66 | 108,90 | 86,77 | 100,49 |
| Mar | 80,70 | 86,27 | 73,21 | 77,65 |
| Abr | 54,74 | 38,60 | 47,03 | 32,56 |
| May | 28,26 | 14,21 | 21,75 | 8,78 |
| Jun | 14,00 | 10,68 | 9,03 | 6,02 |
| Jul | 7,85 | 9,04 | 4,37 | 5,54 |
| Ago | 5,09 | 8,55 | 0,72 | 4,04 |
| Año | 409,32 | 361,94 | 341,78 | 297,60 |

Mes a mes las diferencias son mayores que en el total. Este estudio da menos oferta de octubre a enero y de abril a junio, y más en julio, agosto, septiembre, febrero y marzo. En agosto y septiembre es más optimista que la ANA, con un superávit de 4,0 y 2,9 hm³ frente a 0,7 y 1,0 hm³. Parte de esa diferencia viene del modelo, que sobrestima el Q75 de agosto en 27 % y el de septiembre en 14 %. Con la corrección de la prueba de sensibilidad el superávit de esos meses baja a 2,6 y 2,2 hm³, todavía por encima del de la ANA. Tampoco el estudio de 2010 es una referencia firme en esos meses. Su oferta natural (5,1 y 5,9 hm³) queda en el orden del Q75 que hoy se mide en la estación (5,2 y 4,9 hm³), que ya descuenta los usos y debería quedar por debajo de la oferta natural, aunque los periodos no coinciden.

En resumen, la oferta al 75 % cubre la demanda actual en todos los meses, sola o junto con el caudal ecológico de referencia de la norma (15 %) o con el de la ANA en 2010 (5 %). Con la referencia del 15 % quedan de 0,7 a 1,8 m³/s para nuevos usos en estiaje en Puente Huancané. Con el Q95 la parte atendida de la demanda baja a entre 31 % y 60 % de junio a noviembre y no quedaría agua para nuevos usos. El resultado final depende del caudal ecológico que apruebe la Autoridad Administrativa del Agua.

## 10. Confianza de los resultados

- El volumen anual está respaldado por el desempeño en validación (NSE mensual 0,849, PBIAS −8,5 %), por el cierre del balance y por el coeficiente de escorrentía, igual al observado.
- El caudal medio de cada mes tiene sesgos que el volumen anual no muestra. En los meses aforados, el modelo queda por debajo del observado en octubre (−26 %), noviembre (−35 %), abril (−21 %), mayo (−32 %) y junio (−16 %), y por encima en febrero (+11 %) (`results/hbv/contraste_q75_estacion.csv`). La tabla 8 hereda esos sesgos.
- El Q75 de estiaje (junio a noviembre) tiene errores de −30 % a +27 % en la estación, y el de febrero está sobrestimado en 46 % (tabla 7). Para un uso que dependa de esos meses, como el diseño de una captación, conviene contrastar con aforos puntuales en la subcuenca de interés.
- En las subcuencas sin aforo, el error esperado es del mismo orden que en la estación, porque comparten parámetros y fuente de lluvia. No hay aforos para comprobarlo de forma independiente.
- Los meses de junio a agosto tienen menos años aforados (17 a 19), así que su Q75 observado de referencia es menos preciso.
- La meta del Q75 se fijó después de calibrar GR4J, al ver que cumplía las métricas pero no reproducía el estiaje. HBV se eligió con ese mismo contraste, que incluye los años de calibración, de modo que su 7 de 12 no es una validación independiente.
- La nieve se descartó con la temperatura media de cada subcuenca, sin bandas de elevación ni cobertura de nieve satelital.
- Las demandas son de 2010 y solo cuentan el riego del plan de cultivo y los caudales otorgados a la población. No incluyen usos informales ni el crecimiento desde entonces, y no se contrastaron con los derechos vigentes del RADA. Con demandas actualizadas el superávit probablemente sería menor.
- La fracción de las pérdidas de riego que vuelve al río no se midió. Con el Q95 no cambia el balance. Con el 5 %, pasar de retorno total a nulo sube el superávit en Puente Huancané de 0,4 a 0,9 m³/s de abril a diciembre, y en cada subcuenca de 0,07 a 0,34 m³/s en esos meses y hasta 0,13 m³/s de enero a marzo.
- El balance hereda el error del Q75 de estiaje (−30 % a +27 % en la estación). La prueba de sensibilidad del apartado 9.4 muestra que ese error no cambia el signo del balance en ningún mes. Con el Q95 cambia el tamaño del déficit, sobre todo en noviembre (de 0,05 a 1,07 m³/s).

## 11. Conclusiones y recomendaciones

**Conclusiones**

1. El caudal medio actual del río Huancané en Puente Huancané es de 552 hm³/año (569 hm³/año en régimen natural), con el 82 % de enero a abril. En estiaje (junio a noviembre) el Q75 va de 2,1 a 3,4 m³/s en la estación y de 0,4 a 1,3 m³/s en cada subcuenca de cabecera.
2. La demanda registrada en 2010 (35,9 hm³/año) se cubre en todos los meses con la oferta al 75 %.
3. La disponibilidad para nuevos usos depende del caudal ecológico. Con la referencia del 15 % de la R.J. 267-2019-ANA quedan 240,7 hm³/año en Puente Huancané y de 0,7 a 1,8 m³/s en estiaje, con una garantía de 97 % o más. Con el 5 % de la ANA (2010) quedan 297,6 hm³/año. Con el Q95 hay déficit de junio a noviembre y no queda agua para nuevos usos en esos meses.
4. En agosto y septiembre este estudio da más superávit que la ANA (2010), aun corrigiendo el sesgo del modelo. En noviembre el tamaño del déficit con el Q95 depende del error del modelo en ese mes.

**Recomendaciones**

1. Pedir a la Autoridad Administrativa del Agua Titicaca que apruebe el caudal ecológico del río Huancané antes de comprometer agua de estiaje para nuevos usos, porque de él depende que haya disponibilidad de junio a noviembre.
2. Actualizar las demandas con los derechos vigentes del RADA y con los usos no registrados antes de usar el balance para otorgar derechos.
3. Para diseñar una captación en una subcuenca, aforar en ella al menos un estiaje y contrastar el aforo con el Q75 simulado.
4. No usar el caudal simulado de noviembre ni el de febrero para diseño sin una corrección con datos locales.
5. Revisar con el SENAMHI la curva de descarga de Puente Huancané, por el cambio de pendiente de la doble masa en la segunda mitad del registro (sección 4).

## 12. Reproducción

Se necesita RS MINERVE 2.9.1.0 (versión portátil de CREALP) y el entorno conda de `environment.yml`. `scripts/correr_estructura.sh` toma la carpeta del programa de `RSMINERVE_DIR` y la del entorno de `CONDA_ENV_DIR`. Los datos crudos no van en el repositorio. PISCO se baja de Figshare (artículos en el docstring de `scripts/01_recortar_pisco.py`), CAMELS-PE de Zenodo (https://doi.org/10.5281/zenodo.21195425), el GLO-30 del bucket público `copernicus-dem-30m` y las capas del mapa (límites departamentales, provinciales y distritales del INEI 2023, centros poblados del INEI, red vial nacional del MTC 2024 y países de América del Sur) de GEO GPS Perú.

```bash
python scripts/01_recortar_pisco.py RUTA_PISCOp_d.nc RUTA_tmax.nc RUTA_tmin.nc
python scripts/02_preparar_dem.py
python scripts/03_red_drenaje.py
python scripts/04_subcuencas.py
python scripts/05_series_subcuencas.py RUTA_CAMELS_PE
scripts/correr_estructura.sh hbv     # genera, calibra, evalúa, calcula la oferta hídrica y el balance oferta–demanda
scripts/correr_estructura.sh gr4j    # estructura de comparación
python scripts/12_comparar_estructuras.py
python scripts/13_control_calidad.py
python scripts/14_mapa.py --departamentos RUTA --provincias RUTA --distritos RUTA \
    --poblados RUTA --vias RUTA --paises RUTA
HUANCANE_ESTRUCTURA=hbv python scripts/15_balance_hidrico.py
```

Cada calibración con SCE-UA toma unos 15 minutos en un equipo de escritorio.

## Referencias

- Allen, R. G., Pereira, L. S., Raes, D., y Smith, M. (1998). *Crop evapotranspiration. Guidelines for computing crop water requirements*. FAO Irrigation and Drainage Paper 56. FAO, Roma.
- Autoridad Nacional del Agua (2019). *Lineamientos generales para determinar caudales ecológicos*. Resolución Jefatural N.° 267-2019-ANA. Lima.
- Bergström, S. (1995). The HBV model. En V. P. Singh (ed.), *Computer Models of Watershed Hydrology* (pp. 443–476). Water Resources Publications.
- Duan, Q., Sorooshian, S., y Gupta, V. (1992). Effective and efficient global optimization for conceptual rainfall-runoff models. *Water Resources Research*, 28(4), 1015–1031.
- Efron, B., y Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall, Nueva York.
- Eilander, D., van Verseveld, W., Yamazaki, D., Weerts, A., Winsemius, H. C., y Ward, P. J. (2021). A hydrography upscaling method for scale-invariant parametrization of distributed hydrological models. *Hydrology and Earth System Sciences*, 25, 5287–5313.
- ESA (2021). *Copernicus DEM — Global and European Digital Elevation Model (COP-DEM)*. Agencia Espacial Europea. https://doi.org/10.5270/ESA-c5d3d65
- García Hernández, J., Foehn, A., Fluixá-Sanmartín, J., Roquier, B., Brauchli, T., Paredes Arquiola, J., y De Cesare, G. (2020). *RS MINERVE – Technical manual* v2.25. CREALP, Sion.
- Gupta, H. V., Kling, H., Yilmaz, K. K., y Martinez, G. F. (2009). Decomposition of the mean squared error and NSE performance criteria: Implications for improving hydrological modelling. *Journal of Hydrology*, 377, 80–91.
- Gutierrez, L., y Lavado-Casimiro, W. (2026). High-resolution grids of rainfall for Peru - PISCOp v3.0 dataset [conjunto de datos]. Figshare. https://doi.org/10.6084/m9.figshare.32411886.v2
- Hargreaves, G. H., y Samani, Z. A. (1985). Reference crop evapotranspiration from temperature. *Applied Engineering in Agriculture*, 1(2), 96–99.
- Huerta, A., Aybar, C., Imfeld, N., Correa, K., Felipe-Obando, O., Rau, P., et al. (2022). High-resolution grids of daily air temperature for Peru - the PISCOt v1.2 dataset [colección de conjuntos de datos]. Figshare. https://doi.org/10.6084/m9.figshare.c.5959863.v3 (archivos 40343707 y 40343728, 0,1°).
- Huerta, A., Bonnesoeur, V., Cuadros-Adriazola, J., Gutierrez, L., Ochoa-Tocachi, B. F., Román-Dañobeytia, F., y Lavado-Casimiro, W. (2022). PISCOeo_pm, a reference evapotranspiration gridded database based on FAO Penman-Monteith in Peru. *Scientific Data*, 9, 328.
- INEI (2023). Límites departamentales, provinciales y distritales y centros poblados del Perú [capas vectoriales]. Instituto Nacional de Estadística e Informática, versión de GEO GPS Perú.
- INGEMMET. Países de América del Sur [capa vectorial]. Instituto Geológico, Minero y Metalúrgico, versión de GEO GPS Perú.
- Llauca, H., Montesinos-Caceres, C., Gutierrez-Reynaga, M., y Lavado-Casimiro, W. (2026). CAMELS-PE: Catchment Attributes and Meteorology for Large-sample Studies in Peru (v1.0.1) [conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.21195425
- MINAG-ANA-DCPRH (2010). *Estudio hidrológico de las cuencas Huancané y Suches*. Autoridad Nacional del Agua, Dirección de Conservación y Planeamiento de Recursos Hídricos, Lima. https://sinia.minam.gob.pe/sites/default/files/siar-puno/archivos/public/docs/534.pdf
- Moriasi, D. N., Arnold, J. G., Van Liew, M. W., Bingner, R. L., Harmel, R. D., y Veith, T. L. (2007). Model evaluation guidelines for systematic quantification of accuracy in watershed simulations. *Transactions of the ASABE*, 50(3), 885–900.
- MTC (2024). Red vial nacional [capa vectorial]. Ministerio de Transportes y Comunicaciones, Provías Nacional, versión de GEO GPS Perú.
- Perrin, C., Michel, C., y Andréassian, V. (2003). Improvement of a parsimonious model for streamflow simulation. *Journal of Hydrology*, 279, 275–289.
- Smakhtin, V. U. (2001). Low flow hydrology: a review. *Journal of Hydrology*, 240(3–4), 147–186.
