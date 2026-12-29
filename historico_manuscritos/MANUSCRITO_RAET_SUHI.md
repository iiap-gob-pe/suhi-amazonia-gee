<!--
MANUSCRITO para Revista de Teledetección (AET) — Scopus Q3, acceso abierto sin APC.
Formato: título y resumen bilingües (ES/EN), IMRaD en español, referencias autor-fecha.
Estado: BORRADOR v2 (métrica de recuperación unificada vs Landsat-2020; Tablas S1-S2 integradas).
NOTA autores: verificar/completar DOIs marcados [verificar]; adjuntar figuras y tablas suplementarias.
-->

# Islas de calor superficial urbana diurnas y nocturnas en 15 ciudades de la Amazonía peruana: caracterización multi-sensor con Google Earth Engine

## Diurnal and nocturnal surface urban heat islands in 15 cities of the Peruvian Amazon: a multi-sensor characterization using Google Earth Engine

**Autores:** [Nombre Apellido]¹*, [coautores]
¹ [Institución — p. ej. Instituto de Investigaciones de la Amazonía Peruana (IIAP)]
\* Autor de correspondencia: [correo]

---

## Resumen

Las islas de calor urbanas están bien documentadas en ciudades templadas, pero apenas en la
Amazonía, donde ciudades intermedias se insertan en una matriz de bosque húmedo tropical. Se
cuantificó la isla de calor superficial urbana (SUHI) diurna y nocturna de 15 ciudades de la
Amazonía peruana combinando cinco sensores (Landsat, MODIS, Sentinel-2/AlphaEarth, ECOSTRESS y
ASTER) procesados íntegramente en Google Earth Engine, con descargas dirigidas de LP DAAC para el
térmico fino nocturno. La SUHI diurna resultó intensa y ubicua (+3,6 a +8,1 °C), controlada por el
contraste con la temperatura del bosque de referencia: mayor en las ciudades de llanura y valles
cálidos que en la selva alta. La SUHI nocturna fue débil (~+0,3 a +0,6 °C) pero real y convergente
entre tres sensores independientes, coherente con una firma urbana esencialmente diurna y de
superficie impermeable (la amplitud térmica urbana ~12 °C supera la del bosque ~8 °C). La
resolución fue determinante: frente al SUHI de Landsat, MODIS 1 km recuperó en promedio solo el
~55 % del contraste (subestima ~45 %) por dilución del núcleo, mientras que el downscaling a 10 m
—medido sobre la superficie impermeable, según protocolo— recuperó ~103 % (Sentinel-2 + ambiental,
r = 0,92 vs Landsat multianual) y ~94 % (AlphaEarth) en 15 ciudades; el downscaling estadístico
clásico apenas 43 %. Se recomienda el método basado en Sentinel-2 y covariables ambientales (E7) para el
monitoreo fino operativo —fecha-específico e interpretable— y los embeddings de AlphaEarth (E4)
como base climatológica anual de bajo costo. El flujo, con control de calidad físico y
trazabilidad de escenas, es reproducible y escalable.

**Palabras clave:** isla de calor superficial urbana; temperatura de superficie terrestre;
Google Earth Engine; Amazonía; downscaling; ECOSTRESS; ciclo diurno-nocturno.

## Abstract

Urban heat islands are well documented in temperate cities but scarcely in the Amazon, where
mid-sized cities are embedded in a humid tropical forest matrix. We quantified the diurnal and
nocturnal surface urban heat island (SUHI) of 15 Peruvian Amazon cities by combining five sensors
(Landsat, MODIS, Sentinel-2/AlphaEarth, ECOSTRESS and ASTER) processed entirely in Google Earth
Engine, with targeted LP DAAC downloads for fine nocturnal thermal data. Daytime SUHI was intense
and ubiquitous (+3.6 to +8.1 °C), controlled by the contrast with reference-forest temperature:
stronger in lowland and warm-valley cities than in the high forest. Nighttime SUHI was weak
(~+0.3 to +0.6 °C) but real and convergent across three independent sensors, consistent with an
essentially diurnal, impervious-surface signature (urban thermal amplitude ~12 °C exceeds forest
~8 °C). Resolution was decisive: relative to the Landsat SUHI, MODIS 1 km recovered on average only ~55 %
of the contrast (an ~45 % underestimation) due to core dilution, whereas 10 m downscaling —measured
over the impervious surface, per protocol— recovered ~103 % (Sentinel-2 + environmental, r = 0.92
vs multi-year Landsat) and ~94 % (AlphaEarth) across 15 cities, far outperforming classical
statistical downscaling (43 %). We recommend
the Sentinel-2-plus-environmental method (E7) for operational fine monitoring —date-specific and
interpretable— and AlphaEarth embeddings (E4) as a low-cost annual climatological baseline. The
workflow, with physical quality control and scene traceability, is reproducible and scalable.

**Keywords:** surface urban heat island; land surface temperature; Google Earth Engine; Amazon;
downscaling; ECOSTRESS; diurnal-nocturnal cycle.

---

## 1. Introducción

La isla de calor urbana (UHI) —el exceso de temperatura de las ciudades respecto de su entorno— es
uno de los efectos ambientales más consistentes de la urbanización (Oke, 1982). Su expresión
superficial, la isla de calor superficial urbana (SUHI), se estima con teledetección térmica a
partir de la temperatura de superficie terrestre (LST) y se ha caracterizado globalmente en cientos
de grandes urbes (Peng et al., 2012; Voogt y Oke, 2003; Weng, 2009). Sin embargo, la mayor parte de
la evidencia proviene de metrópolis templadas o de grandes ciudades tropicales; las **ciudades
intermedias de la Amazonía**, insertas en una matriz de bosque húmedo, están notablemente
subrepresentadas.

Este vacío es relevante por dos razones. Primera, el bosque amazónico es un regulador térmico
excepcionalmente eficiente por su alta evapotranspiración, de modo que el contraste ciudad-bosque
—y por tanto la SUHI— puede ser muy elevado aun en ciudades pequeñas. Segunda, la exposición
térmica de su población, en un clima cálido y muy húmedo y con escasa climatización, es un problema
de salud ambiental creciente ante la expansión urbana y las sequías amazónicas más frecuentes
(Marengo et al., 2011).

Caracterizar la SUHI amazónica plantea retos técnicos concretos: (i) el **núcleo urbano es pequeño**
(pocos km²), por lo que los sensores climáticos de 1 km (MODIS, VIIRS) lo diluyen; (ii) la
**nubosidad** es extrema (cobertura válida media ~19 % de día y ~2 % de noche por escena), lo que
exige un control de calidad estricto; y (iii) la **fase nocturna** —físicamente distinta de la
diurna— requiere sensores térmicos que la mayoría de estudios omite. Este trabajo aborda los tres
retos mediante un flujo multi-sensor en Google Earth Engine (Gorelick et al., 2017) complementado
con productos térmicos finos de LP DAAC (ECOSTRESS, ASTER).

Los objetivos son: (1) cuantificar la magnitud **diurna y nocturna** de la SUHI en 15 ciudades
representativas; (2) evaluar el efecto de la **resolución espacial** y de distintos métodos de
downscaling fino sobre el contraste recuperado; y (3) caracterizar el **patrón geográfico** y sus
implicaciones para el monitoreo y la gestión del calor urbano amazónico.

## 2. Materiales y métodos

### 2.1 Área de estudio

Se estudiaron 15 ciudades de la Amazonía peruana agrupadas en cuatro subregiones climáticas que
determinan la estación seca usada para compilar el bosque de referencia: llanura amazónica
(Iquitos, Pucallpa, Yurimaguas), selva sur (Puerto Maldonado), selva alta norte (Jaén, Bagua
Grande, Tarapoto, Moyobamba, Rioja, Nueva Cajamarca, Tocache, Chachapoyas) y selva alta central
(Tingo María, La Merced, Satipo). Cubren un gradiente altitudinal de ~100 m (Iquitos) a ~2450 m
(Chachapoyas). El área de interés (AOI) de cada ciudad se fijó a partir de geometrías validadas
(~40×40 km, EPSG:32718).

### 2.2 Fuentes y procesamiento

Todo el cómputo científico se ejecutó server-side en Google Earth Engine, descargando solo los
productos recortados al AOI. Se emplearon: **Landsat 5–9 C2 L2** (30 m, LST diurna de referencia,
1985–2025), **MODIS MOD/MYD11A1** (1 km, día y noche, 2000–2025), **Sentinel-2 SR** y **AlphaEarth
Embeddings** (10 m, insumos del downscaling diurno fino), y —descargados de LP DAAC con
`earthaccess`— **ECOSTRESS L2T_LSTE** (70 m, noche) y **ASTER AST_08** (90 m, noche histórica). Las
horas de paso condicionan la fase nocturna: MODIS Terra 10:30/22:30 y Aqua 13:30/01:30 (locales);
ASTER de paso fijo ~22:30; ECOSTRESS de **órbita precesante** (ISS), por lo que su "noche" abarca
distintas fases de enfriamiento y se restringió a noche profunda (~22–05 h) para hacerla comparable.
La LST Landsat se derivó con la cadena estándar de escalado y enmascarado por `QA_PIXEL`/`ST_QA`
(Ermida et al., 2020, para el marco de LST en GEE), compuesta por mediana anual.

### 2.3 Máscaras urbano/bosque

La superficie construida (`impermeable_t`) se derivó de Dynamic World (`BUILT>0.3`; Brown et al.,
2022) para 2016–2025 y de MapBiomas (clase urbana) para el periodo histórico, con apertura
morfológica y sin relleno de huecos (medir sobre el polígono relleno subestima el contraste ~0,5 °C).
El **bosque de referencia** se definió como `TREES>0,7`, excluyendo agua, cultivo y suelo, fuera de
un anillo de transición de 500 m, en la banda altitudinal ±150 m de la ciudad y pendiente <15°,
sobre un compuesto de estación seca.

### 2.4 Cálculo de SUHI y UTFVI

La SUHI se calculó, según el protocolo (NASA ARSET; v4.5 §11.1), como la diferencia de medianas de
LST entre la **superficie impermeable del año** (`impermeable_t` = `BUILT>0.3` con apertura
morfológica, **sin rellenar huecos**; numerador principal) y el bosque de referencia
(**SUHI_expansion**). Se reporta además, como diagnóstico de panel espacial fijo, la diferencia
usando la envolvente urbana `urbano_max` (**SUHI_panel**), clave para las tendencias multidecadales
(el error de extensión anual se cancela). El agua queda excluida por construcción. Medir el SUHI
sobre la envolvente rellena en vez de la superficie impermeable subestima el contraste (~1,5–3 °C a
10 m; verificado). El estrés térmico se evaluó con el índice UTFVI (Liu y Zhang,
2011), `UTFVI = (LST_K − LST_media_K)/LST_media_K`, clasificado en seis categorías ecológicas. El
agua se analizó por separado por su comportamiento térmico dual.

### 2.5 Control de calidad físico

Dada la nubosidad, se aplicaron salvaguardas: en el día se descartó todo año con `SUHI ≤ 0` o con
LST de bosque por debajo de un umbral ajustado por altitud (`ref_min = 27 − 6,5·máx(0, elev_km −
0,15)`, piso 12 °C), imprescindible para las ciudades andinas; en la noche, un piso físico de LST de
18 °C (bosque amazónico despejado, por inercia térmica del dosel y alta humedad) más descarte de QA
malo, para evitar que nubes finas frías contaminaran la referencia e inflaran la SUHI.

### 2.6 Downscaling fino y producto nocturno directo

Se compararon métodos de LST fina diurna a 10 m: **E7** (regresión de LST-Landsat sobre bandas
Sentinel-2, índices, covariables ambientales ERA5-Land y topografía) y **E4** (regresión sobre los
embeddings AlphaEarth de 64 dimensiones), frente a MODIS 1 km y a un downscaling estadístico clásico
a 100 m. Dado que el downscaling nocturno tiene escasa habilidad espacial (la LST nocturna la
gobierna la inercia térmica, no la cobertura óptica), la fase nocturna fina se obtuvo por
**medición directa**: compuesto climatológico robusto de ECOSTRESS/ASTER con normalización por
anomalía nocturna, exigencia de cobertura urbana completa y composición por hora coherente. Cada
producto es rastreable a sus escenas mediante inventarios CSV.

## 3. Resultados

### 3.1 SUHI diurna multianual

La SUHI diurna sobre superficie impermeable (Landsat 30 m, media de años publicables) fue intensa en
todas las ciudades (Tabla 1, Figura 1). En el periodo moderno homogéneo (Dynamic World, 2016–2025)
osciló de **+3,6 °C** (Tingo María) a **+8,1 °C** (Iquitos), con media de la llanura amazónica
≈ +7,7 °C. Las mayores correspondieron a la llanura y a los valles cálidos del Marañón (bosque de
referencia >32 °C) y las menores a la selva alta (bosque más fresco). La SUHI creció
significativamente con la temperatura del bosque de referencia (r = 0,78; n = 14; p < 0,01;
Figura 4), indicando un fenómeno de **contraste ciudad-bosque** más que de tamaño urbano. La única
ciudad andina, **Chachapoyas** (~2450 m), es un **outlier** de esa relación: su bosque de referencia
es frío (23,9 °C, bosque de neblina) pero aun así presenta una SUHI alta (+6,1 °C), lo que muestra
que la urbanización genera un contraste marcado incluso en un entorno de bosque frío de altura; se
excluye del ajuste por pertenecer a un régimen altitudinal distinto.

Se reportan **dos series homogéneas** (§2.4, y metodología §4bis.1): Dynamic World (2016–2025,
`BUILT>0.3`, 10 m) y MapBiomas (1985–2024, clase urbana, 30 m). **No son directamente comparables en
términos absolutos** —difieren en sensor, resolución y definición de "urbano"—, por lo que la
diferencia entre columnas refleja la **fuente de máscara, no un cambio temporal**; solo son
comparables las tendencias internas de cada serie (el método A-panel es el puente).

**Tabla 1.** SUHI diurna sobre impermeable por ciudad en las dos series homogéneas (DW 2016–2025 y
MapBiomas 1985–2024; media de años publicables, *n* entre paréntesis), temperatura del bosque de
referencia y SUHI nocturna fina (ECOSTRESS/ASTER, sobre impermeable). *(sd: sin dato por nubosidad
extrema.)*

| Ciudad | Subregión | SUHI día DW (2016–25) | SUHI día MB (1985–24) | Bosque ref. (°C) | Noche ECOSTRESS | Noche ASTER |
|---|---|---:|---:|---:|---:|---:|
| Iquitos | llanura | +8,10 (10) | +6,83 (31) | 33,0 | +0,45 | +0,44 |
| Pucallpa | llanura | +7,90 (10) | +8,36 (33) | 32,1 | +0,55 | +0,79 |
| Yurimaguas | llanura | +7,07 (10) | +7,08 (35) | 31,8 | +0,50 | +0,39 |
| Puerto Maldonado | selva sur | +6,92 (10) | +7,42 (28) | 30,7 | +0,59 | −0,11 |
| Jaén | selva alta N | +6,70 (8) | +7,63 (9) | 32,4 | −0,01 | sd |
| Bagua Grande | selva alta N | +6,23 (7) | +7,91 (23) | 32,7 | +0,65 | +0,93 |
| Chachapoyas | selva alta N | +6,06 (7) | +6,34 (21) | 23,9 | sd | sd |
| La Merced | selva alta C | +5,30 (9) | +6,80 (39) | 26,6 | sd | +0,32 |
| Rioja | selva alta N | +4,84 (7) | +4,71 (26) | 29,2 | +0,16 | +0,40 |
| Tarapoto | selva alta N | +4,76 (9) | +5,48 (37) | 31,8 | +0,41 | +0,64 |
| Moyobamba | selva alta N | +4,64 (7) | +4,91 (29) | 29,2 | +0,71 | +0,47 |
| Nueva Cajamarca | selva alta N | +4,43 (7) | +4,53 (28) | 28,8 | +0,02 | +0,66 |
| Satipo | selva alta C | +4,34 (10) | +5,89 (37) | 28,1 | +0,73 | +1,03 |
| Tocache | selva alta N | +4,22 (10) | +4,37 (35) | 28,8 | +0,50 | +0,71 |
| Tingo María | selva alta C | +3,61 (10) | +5,09 (39) | 28,4 | +0,14 | +0,47 |

### 3.2 Efecto de la resolución y comparación de métodos finos

El efecto de la resolución se evaluó en dos planos. Primero, como **validación del método a escala
igualada** (Iquitos 2020, todos los productos reducidos a 100 m, referencia Landsat +6,94 °C):
**E7** (Sentinel-2 + ambiental) reprodujo el contraste sin sesgo (+7,03 °C; 101 %; RMSE 2,11 °C,
R² 0,49) y **E4** (AlphaEarth) casi lo igualó (+6,28 °C; 91 %; RMSE 2,25 °C, R² 0,46), mientras que
el downscaling estadístico clásico recuperó apenas el 43 % —**menos que MODIS sin descalar**— porque
la regresión biofísica suaviza y diluye el núcleo (Tabla 2, Figura 3).

Segundo, como **recuperación a resolución nativa** frente al SUHI de Landsat **multianual** (30 m) en
las 15 ciudades, midiendo el SUHI sobre la **superficie impermeable** (`impermeable_t`, numerador
principal; §2.4) y con la **mediana multi-año** del producto fino: E7 (10 m) recuperó en promedio el
**103 %** (rango 87–115 %; **r = 0,92** vs Landsat, Figura 8), E4 (10 m) el **94 %** (67–115 %) y
MODIS (1 km) solo el **55 %** (n = 6 ciudades con producto MODIS). Es decir, un
sensor de 1 km **subestima el contraste ~45 %** en estas ciudades de núcleo pequeño: ninguna regresión
reconstruye una temperatura que el sensor grueso nunca captó, y solo las fuentes nativamente finas la
resuelven. *(Los productos finos de Jaén y Chachapoyas en 2020 presentan nube residual —UTFVI de
estrés inflado— y se excluyen de esta lectura; Tabla S1.)*

La comparación de los dos métodos finos **entre sí** fue altamente consistente en las 15 ciudades
(año 2020; Figura 5): r = 0,980, con E4 sistemáticamente ~10 % más conservador (E4/E7 = 90 %;
diferencia media E7 − E4 = +0,44 °C, RMSE 0,51 °C). Ambos ordenan igual las ciudades y difieren solo
en un desplazamiento pequeño y constante, lo que respalda usar E4 (AlphaEarth) como base anual de
bajo costo —un único insumo— y E7 (Sentinel-2 + ambiental) cuando se requiere la máxima recuperación
del núcleo y un producto fecha-específico e interpretable para el monitoreo fino.

**Tabla 2.** Comparación de métodos de LST diurna fina (Iquitos, 2020) **a escala igualada de 100 m**
(validación de que el método fino no introduce sesgo); la recuperación a resolución nativa por ciudad
está en la Tabla S1.

| Método | Resolución | SUHI día | Recupera | RMSE / R² | Resolución temporal |
|---|---|---:|---:|---|---|
| E7 (Sentinel-2 + ambiental) | 10 m | +7,03 | 101 % | 2,11 / 0,49 | fecha-específica (~5 d) |
| E4 (AlphaEarth) | 10 m | +6,28 | 91 % | 2,25 / 0,46 | anual |
| MODIS nativo | 1 km | +4,68 | 68 % | — | diaria (gruesa) |
| Downscaling clásico | 100 m | +2,95 | 43 % | — | — |

### 3.3 SUHI nocturna multi-sensor

La SUHI nocturna fue débil (~+0,3 a +0,6 °C, un orden de magnitud menor que la diurna). Dado el bajo
cociente señal/ruido nocturno y el número limitado de noches limpias por ciudad (Tabla S2: ECOSTRESS
2–28 noches; ASTER 3–16), la evidencia de una isla nocturna **real** no descansa en cada valor
puntual sino en dos hechos robustos: (i) la **convergencia** entre MODIS, ECOSTRESS y ASTER
—sensores, plataformas y algoritmos independientes— allí donde coexisten (Tabla 1, Figura 2), y
(ii) que en ASTER la **mediana de ~80 % de las noches es positiva** por ciudad. Los valores negativos
aislados (Jaén-ECOSTRESS, n = 6; Nueva Cajamarca, n = 2) coinciden con muy pocas noches y deben
leerse como indicativos; en esas ciudades ASTER —con más noches— es positivo. La convergencia
multi-sensor descarta además la circularidad de validar MODIS con MODIS.

### 3.4 Estrés térmico y ciclo día-noche

A 10 m, el estrés UTFVI diurno se concentró en el núcleo impervio compacto (clase "El peor" ~2,3 %
del área en Iquitos), mientras que de noche el patrón se invirtió: la ciudad se asemeja al bosque y
el "estrés" aparente son los **ríos** (agua cálida por inercia; Figura 6). El agua fue lo más frío de día
(−1,1 °C vs bosque) y lo más cálido de noche (+0,4 °C). La amplitud térmica urbana (~12 °C) superó
la del bosque (~8 °C), indicando que la firma urbana amazónica es esencialmente **diurna y de
superficie**. A 1 km el UTFVI casi no detecta estrés, reforzando la necesidad de resolución fina.

### 3.5 Ciudades limitadas por datos

Chachapoyas (~2450 m, hipernubosa) sí rindió SUHI diurna con el umbral de bosque ajustado por
altitud (+6,06 °C DW, 21 años MapBiomas; Tabla 1), pero **carece de producto térmico fino nocturno**:
ninguna noche despejada cubre el núcleo urbano (ECOSTRESS 175→0, ASTER 84→0). La Merced careció de
noches ECOSTRESS de cobertura completa (190→0). Se documentan explícitamente como limitadas por datos
en la fase nocturna, sin forzar productos débiles.

### 3.6 Modulación por ENSO

Sobre la serie histórica (465 registros ciudad-año publicables, 15 ciudades), se evaluó el efecto
de la fase ENSO (índice ONI) mediante anomalías por ciudad y pruebas no paramétricas (Figura 7).
La **LST del bosque de referencia** mostró una correlación positiva y significativa con el ONI
(Spearman ρ = 0,12; p = 0,009): las fases cálidas (El Niño/sequía) calientan el bosque amazónico.
En cambio, la **SUHI** no mostró efecto ENSO significativo (ρ = 0,04; p = 0,34; Kruskal-Wallis
p = 0,22). Interpretación: como ciudad y bosque se calientan conjuntamente durante El Niño, el
**contraste urbano-bosque es robusto a la variabilidad climática interanual**, lo que respalda la
SUHI como métrica estable de urbanización (a diferencia de la temperatura absoluta, sí sensible al
clima regional).

## 4. Discusión

La intensidad diurna (+3,6 a +7,8 °C) sitúa a estas ciudades intermedias entre las SUHI tropicales
más marcadas, coherente con la premisa de contraste con bosque húmedo: el dosel disipa energía por
evapotranspiración y mantiene una referencia fría, de modo que aun núcleos pequeños generan un
contraste elevado, controlado por la temperatura de la matriz (Schwarz et al., 2011; Chakraborty y
Lee, 2019). El resultado más relevante para la teledetección urbana es el efecto de la resolución:
el píxel de 1 km promedia el núcleo con vegetación vecina y ninguna regresión reconstruye una
temperatura que el sensor nunca captó (Peng et al., 2012); solo fuentes nativamente finas la
resuelven. Por ello, los productos globales de 1 km subestiman sistemáticamente la SUHI de ciudades
intermedias amazónicas.

La debilidad nocturna es física, no metodológica: entrenando directamente contra ECOSTRESS con
predictores de inercia térmica, el patrón espacial nocturno permanece casi plano. Esto contrasta con
las megaciudades templadas, donde la UHI nocturna suele dominar por almacenamiento de calor en el
cañón urbano; en la Amazonía la firma es diurna y superficial, con enfriamiento nocturno casi total.
La caracterización nocturna exigió corregir tres artefactos —contaminación por nube fina, cobertura
parcial de escena y mezcla de fases de enfriamiento— y validar con sensores independientes, lo que
la robustece frente a estudios que descansan en un único sensor.

Para el **monitoreo fino operativo** se recomienda E7 (Sentinel-2 + ambiental): recupera mejor el
núcleo, es fecha-específico —permite seguir la evolución intra-anual y estacional del SUHI— e
interpretable, lo que apoya el diagnóstico de causas. E4 (AlphaEarth) ofrece, con un solo insumo,
una base climatológica anual robusta y de bajo costo, ligeramente conservadora. Su uso combinado
—E4 para la base anual/tendencia, E7 para el detalle— resulta óptimo.

**Implicaciones para la gestión.** Que el estrés térmico se concentre en el núcleo impermeable
compacto (UTFVI "El peor" ~2–3 % del área) hace la mitigación **espacialmente focalizable**:
recuperar evapotranspiración en ese núcleo (arbolado viario, parques, techos verdes) y elevar el
albedo de las superficies atacan directamente el mecanismo del contraste. Preservar el **anillo de
bosque periurbano** —cuya frescura fija la referencia— es, a la vez, conservación y adaptación
climática urbana. Los productos a 10 m permiten a los municipios localizar las manzanas más calientes
—imposible con MODIS 1 km— y priorizar y monitorear intervenciones.

## 5. Conclusiones

Toda ciudad amazónica peruana estudiada genera una SUHI diurna intensa (+3,6 a +7,8 °C), gobernada
por el contraste con el bosque, y una SUHI nocturna débil pero real (~+0,4 °C) confirmada por tres
sensores. La resolución es decisiva: frente al SUHI de Landsat, MODIS 1 km recupera solo ~55 %
del contraste (subestima ~45 %), que solo el térmico fino a 10 m recupera (~103 % E7, ~94 % E4),
midiendo el SUHI sobre la superficie impermeable. El bosque circundante actúa como un servicio de
regulación térmica cuantificable, y
su pérdida amplifica el calor urbano, vinculando conservación y adaptación climática. Se entrega un
flujo multi-sensor reproducible en GEE + LP DAAC, con control de calidad físico y trazabilidad, y se
recomienda E7 para el monitoreo fino operativo y E4 como base anual de bajo costo. Trabajo futuro:
validación in situ con temperatura del aire, consolidación de la serie fina multianual y extensión
al conjunto del bioma amazónico.

## Figuras

**Figura 1.** Distribución espacial de la SUHI diurna (Landsat 30 m sobre impermeable, serie DW
2016–2025, °C) en las 15 ciudades de la Amazonía peruana. El color codifica la magnitud.
*(archivo: `figuras_paper/fig1_mapa_suhi_dia.png`)*

**Figura 2.** SUHI diurna (barras, Landsat 30 m, ordenadas y coloreadas por subregión) y SUHI
nocturna multi-sensor (puntos: MODIS 1 km, ECOSTRESS 70 m, ASTER 90 m) por ciudad. Ilustra la
convergencia entre sensores independientes de la señal nocturna débil.
*(archivo: `figuras_paper/fig2_suhi_dia_noche.png`)*

**Figura 3.** Efecto de la resolución y el método sobre la SUHI diurna recuperada (Iquitos 2020,
% respecto de Landsat 30 m). *(archivo: `figuras_paper/fig3_metodos_recuperacion.png`)*

**Figura 4.** Relación entre la SUHI diurna y la temperatura del bosque de referencia (r = 0,78);
color por subregión. *(archivo: `figuras_paper/fig4_suhi_vs_bosque.png`)*

**Figura 5.** Consistencia de los dos métodos finos: SUHI diurna E7 (Sentinel-2) frente a E4
(AlphaEarth) por ciudad (2020), con recta 1:1. Los puntos siguen la 1:1 ligeramente por encima
(E7 recupera algo más del núcleo; r = 0,980, E4/E7 ≈ 90 %).
*(archivo: `figuras_paper/fig5_e4_vs_e7.png`)*

**Figura 6.** Inversión día/noche del patrón térmico en Iquitos: anomalía de LST (respecto de la
mediana del bosque) de día (E7, 10 m) y de noche (ECOSTRESS, 70 m), con el contorno del área urbana.
De día el núcleo urbano es el foco caliente; de noche el patrón se invierte y los ríos (agua cálida
por inercia) son el estrés aparente. *(archivo: `figuras_paper/fig6_inversion_dia_noche_iquitos.png`)*

**Figura 7.** Respuesta térmica a la fase ENSO (El Niño / Neutral / La Niña) en 15 ciudades:
boxplots de anomalía por ciudad de la LST del bosque de referencia y de la SUHI, con el p-valor de
Kruskal-Wallis. *(archivo: `figuras_paper/fig7_enso.png`)*

**Figura 8.** Validación del SUHI fino sobre superficie impermeable: SUHI diurna E7 (10 m, mediana
multi-año) frente a la SUHI Landsat 30 m multianual, con recta 1:1 (r = 0,92). Confirma que el
producto fino, medido sobre `impermeable_t`, reproduce la medición independiente de Landsat.
*(archivo: `figuras_paper/fig8_e7imperm_vs_landsat.png`)*

## Material suplementario

- **Tabla S1.** SUHI diurna por ciudad y método (Landsat multianual media ± sd; Landsat-2020; MODIS;
  E7; E4) y **recuperación de cada producto frente a Landsat-2020**. *(archivo: `tabla_suplementaria`)*
- **Tabla S2.** SUHI nocturna multi-sensor por ciudad con el **número de noches** usadas por sensor.

## Disponibilidad de datos y código

Los scripts de procesamiento en Google Earth Engine y de análisis (Python), los productos derivados
(GeoTIFF de LST, SUHI y UTFVI), las tablas maestras y los inventarios de escenas están disponibles en
[repositorio a indicar / bajo solicitud razonable al autor de correspondencia]. Los datos primarios
son públicos: Landsat y MODIS (USGS/NASA vía GEE), Sentinel-2 y AlphaEarth (ESA/Google vía GEE),
ECOSTRESS y ASTER (NASA LP DAAC).

## Agradecimientos

[Institución, financiamiento, plataformas: Google Earth Engine, NASA LP DAAC, ESA Copernicus.]

## Financiación

[Proyecto/beca; declarar que la revista no aplica cargos de publicación.]

## Referencias

Brown, C.F., Brumby, S.P., Guzder-Williams, B., et al. (2022). Dynamic World, Near real-time global
10 m land use land cover mapping. *Scientific Data*, 9, 251. https://doi.org/10.1038/s41597-022-01307-4

Chakraborty, T., Lee, X. (2019). A simplified urban-extent algorithm to characterize surface urban
heat islands on a global scale and examine vegetation control on their spatiotemporal variability.
*International Journal of Applied Earth Observation and Geoinformation*, 74, 269–280.
https://doi.org/10.1016/j.jag.2018.09.015

Ermida, S.L., Soares, P., Mantas, V., Göttsche, F.-M., Trigo, I.F. (2020). Google Earth Engine
open-source code for land surface temperature estimation from the Landsat series. *Remote Sensing*,
12(9), 1471. https://doi.org/10.3390/rs12091471

Fisher, J.B., Lee, B., Purdy, A.J., et al. (2020). ECOSTRESS: NASA's next generation mission to
measure evapotranspiration from the International Space Station. *Water Resources Research*, 56,
e2019WR026058. https://doi.org/10.1029/2019WR026058

Gorelick, N., Hancher, M., Dixon, M., Ilyushchenko, S., Thau, D., Moore, R. (2017). Google Earth
Engine: Planetary-scale geospatial analysis for everyone. *Remote Sensing of Environment*, 202,
18–27. https://doi.org/10.1016/j.rse.2017.06.031

Liu, L., Zhang, Y. (2011). Urban Heat Island Analysis Using the Landsat TM Data and ASTER Data: A
Case Study in Hong Kong. *Remote Sensing*, 3(7), 1535–1552. https://doi.org/10.3390/rs3071535

Marengo, J.A., Tomasella, J., Alves, L.M., Soares, W.R., Rodriguez, D.A. (2011). The drought of 2010
in the context of historical droughts in the Amazon region. *Geophysical Research Letters*, 38,
L12703. https://doi.org/10.1029/2011GL047436

Oke, T.R. (1982). The energetic basis of the urban heat island. *Quarterly Journal of the Royal
Meteorological Society*, 108(455), 1–24. https://doi.org/10.1002/qj.49710845502

Peng, S., Piao, S., Ciais, P., et al. (2012). Surface urban heat island across 419 global big
cities. *Environmental Science & Technology*, 46(2), 696–703. https://doi.org/10.1021/es2030438

Schwarz, N., Lautenbach, S., Seppelt, R. (2011). Exploring indicators for quantifying surface urban
heat islands of European cities with MODIS land surface temperatures. *Remote Sensing of
Environment*, 115(12), 3175–3186. https://doi.org/10.1016/j.rse.2011.07.003

Voogt, J.A., Oke, T.R. (2003). Thermal remote sensing of urban climates. *Remote Sensing of
Environment*, 86(3), 370–384. https://doi.org/10.1016/S0034-4257(03)00079-8

Weng, Q. (2009). Thermal infrared remote sensing for urban climate and environmental studies:
Methods, applications, and trends. *ISPRS Journal of Photogrammetry and Remote Sensing*, 64(4),
335–344. https://doi.org/10.1016/j.isprsjprs.2009.03.007

<!-- [verificar] AlphaEarth/Satellite Embedding (Google) y MapBiomas Perú (RAISG): añadir cita
oficial y DOI/URL cuando se confirme la referencia canónica. -->
