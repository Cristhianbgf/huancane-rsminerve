# Memoria de cálculo — Disponibilidad hídrica superficial del río Huancané hasta Puente Huancané

Modelo hidrológico semidistribuido en RS MINERVE 2.9.1.0, paso diario, periodo 1981–2020.

## 1. Objetivo y alcance

Estimar la oferta hídrica superficial del río Huancané en la estación Puente Huancané y en la salida de sus subcuencas, que no tienen aforo. Se entregan el caudal medio mensual, el caudal mensual al 75 % de persistencia (Q75) y el volumen anual disponible, junto con el balance hídrico medio de cada subcuenca.

Dentro del alcance están el control de calidad de los datos, la delimitación de subcuencas, la preparación de forzantes por subcuenca, el modelo en RS MINERVE, su calibración y validación con criterios de ajuste fijados antes de calibrar, el balance hídrico y la disponibilidad. Quedan fuera las demandas de agua, el balance oferta–demanda, los escenarios climáticos y la incertidumbre de parámetros.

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
| Temperatura máxima y mínima diarias | PISCOt v1.2 (SENAMHI, Figshare) | 0,1°, 1981–2020 | ETP de Hargreaves y temperatura de HBV |
| ETP de referencia | PISCOeo_pm v1.0 (Huerta et al., 2022), variable `pet` de CAMELS-PE | Diario, 1981–2016 | Ajuste mensual de la ETP de Hargreaves |
| Modelo digital de elevación | Copernicus GLO-30 (ESA, 2021) | 30 m | Delimitación y mapa |
| Límites, capitales de distrito y red vial | INEI (2023), MTC (2024), INGEMMET, en las versiones de GEO GPS Perú | — | Mapa de ubicación |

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

## 9. Disponibilidad hídrica

### 9.1 Método

Para cada mes del año se ordenaron de mayor a menor los 30 caudales medios mensuales simulados (1990/91 a 2019/20), y se tomó el Q75 con la posición de graficación de Weibull, P = m/(n + 1). Los puntos de interés son la salida de SC1, SC2 y SC3, las confluencias B y A, el aporte propio de SC4 (la intercuenca que llega a la estación) y Puente Huancané (`scripts/11_disponibilidad.py`).

### 9.2 Contraste del Q75 con el caudal observado

Antes de dar la disponibilidad, el Q75 simulado en Puente Huancané se contrastó con el observado en los meses aforados. Como referencia se usó el intervalo del 90 % del Q75 observado, obtenido por remuestreo de años (2 000 réplicas; Efron y Tibshirani, 1993). Este intervalo mide cuánto variaría el Q75 observado solo por los años que tocó medir. Se fijó como meta que el Q75 simulado cayera dentro del intervalo en al menos 10 de los 12 meses.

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

HBV cumple en 7 de 12 meses, así que la meta no se alcanzó. Las diferencias más grandes están en noviembre, con el inicio de lluvias más lento que el real, y en febrero. En los diez febreros de menor caudal observado, el modelo da de 1,1 a 2,1 veces el caudal medido. En estiaje (junio a octubre) el error queda entre −11 % y +27 %, con 4 de esos 5 meses dentro del intervalo.

Se probó corregir el sesgo con un factor por mes medido en la estación (Q75 observado / Q75 simulado). El factor se validó partiendo los años en pares e impares y aplicando los factores de una mitad a la otra. La meta era que el Q75 corregido cayera dentro del intervalo de la mitad de prueba en al menos 10 de 12 meses, en las dos mitades. Con la corrección cae dentro en 9 meses (años impares) y 6 (años pares); sin ella, en 8 y 9 (`results/hbv/validacion_correccion.csv`). En total la corrección acierta 15 de 24 veces y el modelo sin corregir 17. El sesgo no es estable entre mitades. Cambia de signo en septiembre, marzo y junio (junio −15 % y +42 %) y cambia mucho de tamaño en noviembre (−13 % y −46 %) y mayo (−38 % y −19 %). **La corrección no pasó su validación y la disponibilidad se da sin corregir.**

### 9.3 Resultados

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

*Tabla 10. Volumen anual disponible (hm³), años hidrológicos 1990/91 a 2019/20.*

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

El régimen es marcadamente estacional. De enero a abril pasa el 82 % del volumen anual. De junio a noviembre el Q75 en Puente Huancané se mantiene entre 2,1 y 3,4 m³/s. Septiembre a noviembre es el periodo crítico, con Q75 de 2,1 a 2,2 m³/s en la estación y de 0,4 a 0,9 m³/s en cada subcuenca de cabecera. En un año al 75 % de persistencia, la cuenca entrega 444 hm³ en Puente Huancané.

## 10. Confianza de los resultados

- El volumen anual está respaldado por el desempeño en validación (NSE mensual 0,849, PBIAS −8,5 %), por el cierre del balance y por el coeficiente de escorrentía, igual al observado.
- El caudal medio de cada mes tiene sesgos que el volumen anual no muestra. En los meses aforados, el modelo queda por debajo del observado en octubre (−26 %), noviembre (−35 %), abril (−21 %), mayo (−32 %) y junio (−16 %), y por encima en febrero (+11 %) (`results/hbv/contraste_q75_estacion.csv`). La tabla 8 hereda esos sesgos.
- El Q75 de estiaje (junio a octubre) tiene errores de −11 % a +27 % en la estación. El de noviembre está subestimado en 30 % y el de febrero sobrestimado en 46 % (tabla 7). Para un uso que dependa de esos meses, como el diseño de una captación, conviene contrastar con aforos puntuales en la subcuenca de interés.
- En las subcuencas sin aforo, el error esperado es del mismo orden que en la estación, porque comparten parámetros y fuente de lluvia. No hay aforos para comprobarlo de forma independiente.
- Los meses de junio a agosto tienen menos años aforados (17 a 19), así que su Q75 observado de referencia es menos preciso.
- La meta del Q75 se fijó después de calibrar GR4J, al ver que cumplía las métricas pero no reproducía el estiaje. HBV se eligió con ese mismo contraste, que incluye los años de calibración, de modo que su 7 de 12 no es una validación independiente.
- La nieve se descartó con la temperatura media de cada subcuenca, sin bandas de elevación ni cobertura de nieve satelital.

## 11. Reproducción

Se necesita RS MINERVE 2.9.1.0 (versión portátil de CREALP) y el entorno conda de `environment.yml`. `scripts/correr_estructura.sh` toma la carpeta del programa de `RSMINERVE_DIR` y la del entorno de `CONDA_ENV_DIR`. Los datos crudos no van en el repositorio. PISCO se baja de Figshare (artículos en el docstring de `scripts/01_recortar_pisco.py`), CAMELS-PE de Zenodo (https://doi.org/10.5281/zenodo.21195425), el GLO-30 del bucket público `copernicus-dem-30m` y las capas del mapa (límites departamentales, provinciales y distritales del INEI 2023, centros poblados del INEI, red vial nacional del MTC 2024 y países de América del Sur) de GEO GPS Perú.

```bash
python scripts/01_recortar_pisco.py RUTA_PISCOp_d.nc RUTA_tmax.nc RUTA_tmin.nc
python scripts/02_preparar_dem.py
python scripts/03_red_drenaje.py
python scripts/04_subcuencas.py
python scripts/05_series_subcuencas.py RUTA_CAMELS_PE
scripts/correr_estructura.sh hbv     # genera, calibra, evalúa y calcula la disponibilidad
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
- Bergström, S. (1995). The HBV model. En V. P. Singh (ed.), *Computer Models of Watershed Hydrology* (pp. 443–476). Water Resources Publications.
- Duan, Q., Sorooshian, S., y Gupta, V. (1992). Effective and efficient global optimization for conceptual rainfall-runoff models. *Water Resources Research*, 28(4), 1015–1031.
- Efron, B., y Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall, Nueva York.
- Eilander, D., van Verseveld, W., Yamazaki, D., Weerts, A., Winsemius, H. C., y Ward, P. J. (2021). A hydrography upscaling method for scale-invariant parametrization of distributed hydrological models. *Hydrology and Earth System Sciences*, 25, 5287–5313.
- ESA (2021). *Copernicus DEM — Global and European Digital Elevation Model (COP-DEM)*. Agencia Espacial Europea. https://doi.org/10.5270/ESA-c5d3d65
- García Hernández, J., Foehn, A., Fluixá-Sanmartín, J., Roquier, B., Brauchli, T., Paredes Arquiola, J., y De Cesare, G. (2020). *RS MINERVE – Technical manual* v2.25. CREALP, Sion.
- Gupta, H. V., Kling, H., Yilmaz, K. K., y Martinez, G. F. (2009). Decomposition of the mean squared error and NSE performance criteria: Implications for improving hydrological modelling. *Journal of Hydrology*, 377, 80–91.
- Gutierrez, L., y Lavado-Casimiro, W. (2026). High-resolution grids of rainfall for Peru - PISCOp v3.0 dataset [conjunto de datos]. Figshare. https://doi.org/10.6084/m9.figshare.32411886.v2
- Hargreaves, G. H., y Samani, Z. A. (1985). Reference crop evapotranspiration from temperature. *Applied Engineering in Agriculture*, 1(2), 96–99.
- Huerta, A., Bonnesoeur, V., Cuadros-Adriazola, J., Gutierrez, L., Ochoa-Tocachi, B. F., Román-Dañobeytia, F., y Lavado-Casimiro, W. (2022). PISCOeo_pm, a reference evapotranspiration gridded database based on FAO Penman-Monteith in Peru. *Scientific Data*, 9, 328.
- INEI (2023). Límites departamentales, provinciales y distritales y centros poblados del Perú [capas vectoriales]. Instituto Nacional de Estadística e Informática, versión de GEO GPS Perú.
- INGEMMET. Países de América del Sur [capa vectorial]. Instituto Geológico, Minero y Metalúrgico, versión de GEO GPS Perú.
- Llauca, H., Montesinos-Caceres, C., Gutierrez-Reynaga, M., y Lavado-Casimiro, W. (2026). CAMELS-PE: Catchment Attributes and Meteorology for Large-sample Studies in Peru (v1.0.1) [conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.21195425
- MTC (2024). Red vial nacional [capa vectorial]. Ministerio de Transportes y Comunicaciones, Provías Nacional, versión de GEO GPS Perú.
- Moriasi, D. N., Arnold, J. G., Van Liew, M. W., Bingner, R. L., Harmel, R. D., y Veith, T. L. (2007). Model evaluation guidelines for systematic quantification of accuracy in watershed simulations. *Transactions of the ASABE*, 50(3), 885–900.
- Perrin, C., Michel, C., y Andréassian, V. (2003). Improvement of a parsimonious model for streamflow simulation. *Journal of Hydrology*, 279, 275–289.
- SENAMHI. PISCOt v1.2, temperatura máxima y mínima diaria grillada del Perú, 1981–2020 [conjunto de datos]. Figshare, archivos 40343707 (Tmax) y 40343728 (Tmin). Consultado en diciembre de 2026.
