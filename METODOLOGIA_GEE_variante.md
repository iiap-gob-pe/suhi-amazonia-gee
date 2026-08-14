# Metodología para la evaluación de islas de calor urbanas superficiales (SUHI) en ciudades amazónicas

**Procesamiento íntegro en Google Earth Engine — Versión 1.0 (2026)**

Marco metodológico operativo, replicable y trazable para cuantificar la isla de
calor urbana superficial (SUHI) **diurna y nocturna** en las ciudades amazónicas
peruanas, usando **todos los satélites térmicos disponibles**: Landsat 5/7/8/9
(día, 30 m, 1984+), MODIS Terra/Aqua (día y noche, 1 km, 2000+), VIIRS (día y
noche, 1 km, 2012+), ECOSTRESS (noche, 70 m, 2018+) y ASTER (noche, 90 m,
2000+). Google Earth Engine (GEE) actúa como **motor de procesamiento en la
nube**: ejecuta la cadena científica completa —selección de escenas, enmascarado
por calidad, escalado radiométrico, composición temporal, cálculo de SUHI y
UTFVI— y a disco solo se descargan los **productos derivados recortados al área
de interés**; ECOSTRESS y ASTER, sin cobertura amazónica operativa en el
catálogo GEE, se integran por la ruta LP DAAC (§10). Se excluyen deliberadamente
los componentes de inteligencia artificial.

---

## 1. Contexto, definición y objetivos

### 1.1. El vacío de conocimiento amazónico

Las ciudades amazónicas son un punto ciego de la literatura internacional sobre
SUHI. La revisión sistemática de trópicos de Lefevre et al. (2025; 156 estudios
PRISMA, 2000–2024) reporta un fuerte sesgo hacia el Norte Global y Asia, con las
ciudades tropicales medianas notablemente subrepresentadas pese a su
vulnerabilidad demográfica. Para la Amazonía peruana la evidencia peer-reviewed
se limita esencialmente a Ángeles Suazo et al. (2019) en Iquitos, con productos
MODIS de 0,05° (~5,5 km) que probablemente subestiman la intensidad real;
Pucallpa, Tarapoto, Puerto Maldonado, Moyobamba, Yurimaguas y el resto del
sistema urbano regional no han sido caracterizados de forma sistemática. La
evidencia de ciudades amazónicas consolidadas (Manaus ~3–4,2 °C; Belém hasta
~10 °C frente al bosque) sugiere contrastes extremos.

### 1.2. Definición rectora de SUHI

Siguiendo a Voogt y Oke (2003) y su operacionalización en NASA ARSET (2022), la
SUHI es la **diferencia de temperatura radiativa de superficie entre superficies
impermeables/construidas y superficies naturales de referencia**. La variable
observada es la temperatura superficial del suelo (LST); el contraste no es
"ciudad administrativa versus todo lo rural", sino "superficie impermeable
versus superficie natural estable". Esta metodología adopta una referencia
natural estricta: **bosque amazónico estable no inundable** (§4.4), por
representar el estado biofísico regional menos transformado y térmicamente
estable. Imhoff et al. (2010) mostraron que la magnitud de la SUHI depende
conjuntamente de la fracción impermeable y del bioma circundante: el entorno de
bosque maximiza el contraste urbano-natural, condición central en la Amazonía.

Drivers diurnos y nocturnos difieren: de día dominan el albedo reducido y el
déficit de evapotranspiración; de noche, la liberación lenta del calor
almacenado en los materiales urbanos. Por ello el análisis separa siempre las
fases día y noche (§8).

La literatura documenta además que la intensidad SUHI estimada **depende
fuertemente del método de cálculo** (Schwarz et al. 2011; Yao et al. 2018; Zhou
et al. 2019: los métodos pueden diferir por un factor de dos e incluso invertir
el signo). Por ello esta metodología calcula simultáneamente varias métricas
SUHI y reporta sus intervalos de variación; **nunca se reporta un valor único**
sin caracterizar la sensibilidad metodológica (§5).

### 1.3. Objetivos

1. Cuantificar la SUHI diurna y nocturna, anual e interanual de largo plazo
   (hasta cuatro décadas donde el registro satelital lo permita) en ciudades
   amazónicas peruanas mediante productos satelitales multisensor armonizados.
2. Mapear la distribución espacial intraurbana de la LST en ambas fases:
   día a 30 m (Landsat) y 1 km (MODIS/VIIRS); noche a 70–90 m
   (ECOSTRESS/ASTER) y 1 km (MODIS/VIIRS).
3. Identificar las coberturas del suelo asociadas a máximos térmicos mediante
   Dynamic World (Brown et al. 2022) a 10 m.
4. Clasificar la degradación ecológica con el índice UTFVI y su esquema de seis
   categorías (§6).
5. Generar productos replicables y auditables, con trazabilidad completa de
   escenas y criterios de calidad explícitos (§7).

## 2. Universo de ciudades y criterios de selección

El universo de "ciudades amazónicas" se define mediante criterios técnicos
explícitos, no discrecionales:

- **C1 — Dominio amazónico (obligatorio):** Selva Baja (<400 m) o Selva Alta
  (400–1000 m) drenando a la cuenca amazónica, con bosque amazónico como
  cobertura dominante en el buffer de 10 km (Dynamic World TREES modal o dominio
  MapBiomas).
- **C2 — Umbral poblacional (obligatorio):** población urbana ≥ 20 000 hab.
  La fuente oficial es el **Censo Nacional 2025** del INEI (Censos Nacionales
  XIII de Población y VIII de Vivienda, ejecutados ago–oct 2025; resultados en
  <https://censos2025.inei.gob.pe/>). Mientras el INEI publica los resultados
  por ciudad/aglomeración urbana (los primeros resultados, may-2026, son
  nacionales y departamentales: 34 157 732 hab., crecimiento medio
  +1,11 %/año desde 2017), se usan provisionalmente las cifras del Censo 2017.
  Niveles jerárquicos: N1 metrópolis regionales (≥ 250 000), N2 intermedias
  (50 000–250 000), N3 menores (20 000–50 000). Los niveles deben re-verificarse
  con el dato 2025 antes del reporte final; un cambio de nivel solo reordena la
  prioridad de ejecución, no altera el cálculo del SUHI.
- **C3 — Consolidación urbana (obligatorio):** mancha contigua de superficies
  impermeables/construidas ≥ ~1 km², de modo que en el buffer de 10 km puedan
  delimitarse el dominio impermeable y una referencia natural de bosque.
- **C4 — Viabilidad del registro satelital (clasificatorio):** ciudades con ≥ 5
  escenas Landsat útiles/año reciben tratamiento temporal completo; las de
  registro pobre, tratamiento reducido.
- **C5 — Disponibilidad mínima de datos térmicos (exclusión técnica):** si tras
  QA por píxel y verificación de cobertura una ciudad no alcanza muestra mínima
  para un diagnóstico SUHI defendible, se registra como "no procesable por
  datos insuficientes" y no se calcula SUHI (evita resultados espurios).
- **C6 — Prioridad por vulnerabilidad (ordenamiento):** densidad poblacional,
  crecimiento de la mancha urbana y exposición al calor ordenan el cronograma.

Universo resultante: **15 entradas** — 14 ciudades amazónicas más un caso andino
de referencia (Chachapoyas, ~2 335 m, fuera de C1; su SUHI se calcula pero no se
promedia con el conjunto amazónico).

| Ciudad | Depto. | Región natural | Pob. urbana*** | Nivel |
|---|---|---|---|---|
| Iquitos | Loreto | Selva Baja | ~470 000 | N1 |
| Pucallpa | Ucayali | Selva Baja | ~330 000 | N1 |
| Tarapoto | San Martín | Selva Alta (transición) | ~180 000 | N2 |
| Puerto Maldonado | Madre de Dios | Selva Baja | ~85 000 | N2 |
| Jaén* | Cajamarca | Valle seco del Marañón | ~77 000 | N2 |
| Yurimaguas | Loreto | Selva Baja | ~70 000 | N2 |
| Tingo María | Huánuco | Selva Alta | ~60 000 | N2 |
| Moyobamba | San Martín | Selva Alta | ~52 000 | N2 |
| Bagua Grande* | Amazonas | Valle seco del Marañón | ~36 000 | N3 |
| Nueva Cajamarca | San Martín | Selva Alta | ~35 000 | N3 |
| Chachapoyas** | Amazonas | Andina (~2 335 m) | ~33 000 | N3 |
| Satipo | Junín | Selva Alta (central) | ~28 000 | N3 |
| Rioja | San Martín | Selva Alta | ~28 000 | N3 |
| La Merced | Junín | Selva Alta | ~25 000 | N3 |
| Tocache | San Martín | Selva Alta | ~25 000 | N3 |

\* Jaén y Bagua Grande se asientan en bosque tropical estacionalmente seco: su
referencia natural no es homologable con el bosque húmedo (§4.4) y su SUHI no se
compara directamente sin análisis de sensibilidad. \** Referencia comparativa
andina, fuera del promedio amazónico. \*** Cifras provisionales de la
aglomeración urbana contigua del Censo 2017; deben reemplazarse por los
resultados por ciudad del **Censo Nacional 2025**
(<https://censos2025.inei.gob.pe/>) en cuanto el INEI los publique a ese nivel,
re-verificando los niveles N1–N3 (C2).

## 3. Arquitectura de procesamiento y fuentes de datos

### 3.1. Principio de diseño: GEE como motor de cómputo

Todo el cómputo científico se ejecuta **server-side en Google Earth Engine** y
solo salen a disco los productos ya procesados y recortados al `AOI_fijo`.
**No se descargan imágenes satelitales crudas.** Se descargan: LST, RGB, falso
color, índices, cobertura Dynamic World, máscaras, LST MODIS día/noche, anomalía
SUHI y UTFVI; más un reporte de trazabilidad y calidad.

Motivación: procesar escenas de ~185×180 km por ciudad y multidecadalmente en
local exigiría del orden de terabytes de disco y semanas de descarga; el cómputo
en la nube elimina ese almacenamiento, acelera la ejecución y mantiene un único
entorno reproducible (la cadena completa queda definida en código versionado
contra colecciones GEE identificadas por su ID y versión). El costo asumido es
la exclusión de los productos que dependen de librerías de aprendizaje
automático inexistentes en GEE, que se declaran fuera de alcance (§14).

### 3.2. Fuentes y su procesamiento en GEE

Se procesan todos los sensores operativos dentro del catálogo GEE:

| Sensor | Colección GEE | Procesamiento server-side | Escala descarga |
|---|---|---|---|
| Landsat 5/7/8/9 C2 L2 | `LANDSAT/L{T05,E07,C08,C09}/C02/T1_L2` | QA_PIXEL + ST_QA, escala LST, índices, RGB, mediana+p90+count anual | 30 m |
| MODIS Terra/Aqua | `MODIS/061/{MOD,MYD}11A1` | QC día/noche, escala 0.02 K, media anual día/noche + amplitud | 1 km |
| VIIRS Suomi-NPP | `NASA/VIIRS/002/VNP21A1{D,N}` | QC, banda LST_1KM, media anual día/noche | 1 km |
| Sentinel-2 SR | `COPERNICUS/S2_SR_HARMONIZED` | QA60+SCL+s2cloudless, mediana anual, NDVI | 10 m |
| Dynamic World | `GOOGLE/DYNAMICWORLD/V1` | mediana anual de 9 probabilidades + label; máscaras | 10 m |

Capas auxiliares: **MapBiomas Perú Colección 3** (máscaras históricas, §9),
**Copernicus DEM GLO-30** (banda altitudinal y pendiente de la referencia),
GHSL/OSM/INEI como validación de la huella urbana.

**Sensores integrados fuera de GEE (ruta LP DAAC):** ECOSTRESS y ASTER carecen
de cobertura amazónica operativa en el catálogo GEE (la colección
`NASA/ECOSTRESS/L2T_LSTE/V2` solo ingiere mosaicos de Los Ángeles; AST_08 no
está en el catálogo estándar). Ese vacío es un artefacto del catálogo, **no**
falta de datos: vía LP DAAC (`earthaccess`, login Earthdata) existen p. ej.
1 887 escenas ECOSTRESS sobre Iquitos 2019–2025, de ellas **957 nocturnas**.
Ambos se descargan con `run_ecostress_lpdaac.py` / `run_aster_lpdaac.py` y se
procesan localmente con las mismas máscaras y reglas de esta metodología (§10);
son la única fuente térmica **fina nocturna** (70–90 m) y por eso su
integración es obligatoria, como excepción justificada al flujo 100 % GEE.

### 3.3. Landsat (Producto 1)

Cadena única para las cuatro misiones (registro térmico desde 1984 con L5 TM;
L7 ETM+ 1999–2024, con SLC-off desde 2003; L8 2013–; L9 2021–), con bits de
QA_PIXEL parametrizados por sensor: nube dilatada (bit 1), nube (3) y sombra (4)
en todas las misiones; cirros (bit 2) solo en L8/9 (el bit no es aplicable en
TM/ETM+). Filtro de incertidumbre térmica `ST_QA·0.01 < 5 K` (criterio
estándar). LST = `ST·0.00341802 + 149.0 − 273.15` (°C), válida en (−5, 70).
Selección de escenas por intersección espacial (`filterBounds` sobre el AOI, sin
codificar path/row: en la franja ecuatorial una ciudad puede caer en el solape
de dos órbitas) y umbral laxo de escena `CLOUD_COVER < 40 %` — el control de
calidad efectivo es por píxel y por cobertura sobre las máscaras (§7), porque el
CLOUD_COVER de una escena de 185×185 km es un proxy pobre de la nubosidad sobre
la ciudad. Índices espectrales con la equivalencia por misión (TM/ETM+ vs OLI:
p. ej. NDVI = (B4−B3)/(B4+B3) en L5/7 y (B5−B4)/(B5+B4) en L8/9). Composición:
**mediana anual** + percentil 90 + banda `count` de observaciones válidas.

### 3.4. MODIS (Producto 2)

MOD11A1/MYD11A1 v6.1 (Terra ~10:30/22:30, Aqua ~13:30/01:30, con deriva orbital
desde 2022). QC diurno: bits 0–1 = 00 (buena calidad) y bits 6–7 ≤ 01 (error
LST ≤ 2 K); QC nocturno relajado a bits 0–1 ≤ 01 (§10). Escala 0,02 K. Día y
noche por separado, Terra+Aqua promediados, compuestos anuales + amplitud
térmica diaria. AOI ampliado a buffer de 20 km (a 1 km de píxel, un anillo de
10 km aporta pocos píxeles de referencia).

### 3.5. Dynamic World y máscaras (Producto 4)

Compuesto anual: mediana temporal de las 9 bandas de probabilidad +
`label_median` por argmax (más estable que la clasificación instantánea). Las
máscaras se construyen en GEE con los umbrales registrados en el
`manifest_delimitacion.json`:

- `urbano_t`: `BUILT > 0.3` (núcleo urbano calibrado para el periurbano
  amazónico, donde vivienda y dosel se mezclan y el umbral estricto 0,5 pierde
  la periferia; el umbral y su validación se reportan en metadatos).
- `urbano_max`: unión temporal de `urbano_t` del periodo.
- `bosque_ref_fijo`: `TREES > 0.7` ∧ `FLOODED < 0.1` ∧ (sin agua/cultivo/suelo/
  built) ∧ fuera del anillo de transición de 500 m ∧ banda altitudinal ±150 m
  respecto de la mediana urbana ∧ pendiente < 15° (Copernicus DEM GLO-30). Se
  compila sobre un **compuesto DW multianual de estación seca** (Iquitos/Loreto:
  jun–sep), donde la clasificación es más limpia y estable; esto solo define qué
  píxeles son bosque de referencia, **no** el periodo de la LST (anual).

El `AOI_fijo` se toma de los GeoPackage por ciudad ya validados
(`aoi_fijo.gpkg`); la clasificación urbano/bosque se ejecuta en la nube para
mantener el flujo íntegramente en GEE.

## 4. AOI y jerarquía de máscaras

### 4.1. AOI_fijo

Para cada ciudad se define un área de interés **fija para todo el periodo**: el
envolvente de la máxima extensión urbana del periodo más un buffer natural de
10 km (20 km para MODIS), que garantiza la captura de bosque de referencia. El
AOI **no cambia por año**: un AOI dinámico mezclaría cambios térmicos reales con
cambios de extensión espacial. Salida raster en el EPSG UTM local de cada ciudad.

### 4.2. Cuatro máscaras anidadas

La intensidad SUHI depende fuertemente de cómo se delimita el dominio urbano y
la referencia natural (Schwarz et al. 2011; Yao et al. 2018; Chakraborty y Lee
2019). Se usan **cuatro máscaras anidadas**, todas en UTM local, con roles
distintos que NO deben intercambiarse:

| Máscara | Definición | Rol en el SUHI |
|---|---|---|
| **`impermeable_t`** | superficie impermeable/construida del año *t* (`BUILT>0.3`), con **solo apertura morfológica** (quita speckle), **SIN rellenar huecos** | **Numerador PRINCIPAL** (SUHI_expansion, Método A/C). Excluye agua por construcción. |
| **`urbano_t`** | polígono urbano funcional continuo, **con huecos rellenos** (parques, patios, cochas, vegetación interna) | **Dominio/envolvente**; NO se usa como numerador del SUHI. Sus coberturas internas se reportan aparte (Método D). |
| **`urbano_max`** | **unión temporal** de los `urbano_t` (o de `impermeable_t`) del periodo, panel fijo | **Panel espacial fijo** (SUHI_panel). Ver uso obligatorio abajo. |
| **`bosque_ref_fijo`** | superficie natural estable: `TREES>0.7 ∧ FLOODED<0.1`, sin agua/cultivo/suelo/minería, fuera del anillo de transición de 500 m–1 km, banda altitudinal ±150 m (selva baja) / ±300 m (selva alta) y pendiente <15° | **Referencia natural** (denominador de todos los métodos). |

**Regla topológica de no-huecos:** `urbano_t` y `urbano_max` son polígonos
cerrados sin anillos interiores. Los huecos de clasificación se rellenan siempre
en la geometría urbana funcional; si el hueco es una cobertura real (parque,
agua urbana, aeropuerto), se conserva como clase interna pero no perfora el
polígono. La exclusión del cálculo SUHI se hace por máscara de clase, no por
agujeros en la geometría.

**Regla de oro:** *la intensidad SUHI principal se calcula sobre `impermeable_t`
frente a `bosque_ref_fijo`*. Medir el SUHI sobre el polígono relleno
(`urbano_t`/`urbano_max`) **subestima** el contraste (~0.5 °C a 30 m; **hasta
~1.7 °C a 10 m**, verificado en Iquitos 2020: +8.46 °C sobre impermeable vs
+6.77 °C sobre urbano_max relleno), porque incorpora píxeles interiores de
vegetación/agua más fríos. El agua se excluye **siempre** (el Método C lo exige
explícitamente). El polígono urbano no se diseña para maximizar la SUHI: se
diseña para representar la región urbana funcional; el numerador físico es la
superficie impermeable.

**Por qué `urbano_max` es imprescindible aunque no sea el numerador:** es un
**panel de píxeles fijo** y por eso cumple funciones que `impermeable_t` no
puede:

1. **Tendencias multidecadales.** En la serie 1985–2025 la extensión impermeable
   anual tiene error de clasificación variable (sobre todo pre-2015, sin
   validación óptica fina). El panel **cancela el error de extensión anual**
   porque es el mismo conjunto de píxeles todos los años → la tendencia del
   SUHI_panel es más robusta que la del SUHI_expansion. Para tendencias se
   **privilegia el panel**.
2. **Puente entre fuentes de máscara.** Es el único estimador comparable a lo
   largo de TODA la serie entre MapBiomas (1985–2024) y Dynamic World
   (2016–2025): un conjunto fijo de píxeles es inmune al salto de definición de
   «urbano» entre fuentes (§9.1). Sin él, unir las dos series crearía un salto
   artificial en 2015→2016.
3. **Diagnóstico de sensibilidad.** Reportar SUHI_expansion y SUHI_panel juntos
   caracteriza la sensibilidad del resultado a la definición del dominio urbano,
   requisito de esta metodología (nunca reportar un valor único).

**Resumen operativo:** estado térmico anual y SUHI fino → `impermeable_t`
(expansion); tendencias y comparación MapBiomas↔DW → `urbano_max` (panel). Se
reportan ambos siempre. Para productos **climatológicos multianuales** (noche
ECOSTRESS/ASTER, §10) el numerador es el **panel impermeable** = unión de los
`impermeable_<año>` del periodo (no la envolvente rellena).

### 4.3. Delimitación operativa (pasos)

1. **Semilla espacial:** centroide urbano INEI/GHSL; el polígono administrativo
   solo ubica la aglomeración, nunca define la SUHI.
2. **Probabilidad impermeable:** capa anual `BUILT` de Dynamic World (o clase
   urbana MapBiomas en el histórico), con GHSL/OSM/INEI y validación visual como
   apoyo; el umbral se calibra por ciudad (techos de palma, sombra de dosel y
   calles sin pavimentar reducen la separabilidad espectral).
3. **Máscara impermeable anual (`impermeable_t`):** binarización + reglas
   topológicas (excluir agua/riberas/minería, remover componentes menores al
   área mínima cartografiable, apertura morfológica). Sin rellenar huecos.
4. **Polígono urbano funcional (`urbano_t`):** relleno de todos los huecos
   internos; las coberturas internas se conservan como clases aparte.
5. **`urbano_max` y `AOI_fijo`:** unión temporal + envolvente con buffer
   natural; si hay grandes ríos o relieve fuerte, el AOI se ajusta como polígono
   y queda registrado en `manifest_delimitacion.json`.
6. **Dominio natural candidato:** dentro del anillo de referencia, excluyendo
   `urbano_max`, un buffer de transición de 500 m–1 km, agua permanente, riberas
   mixtas, zonas inundables, agricultura, pastos, minería, deforestación
   reciente y pendientes/elevaciones no comparables.
7. **`bosque_ref_fijo`:** bosque estable no inundable dentro del candidato
   (§4.4). Si el área válida es < 3× el área urbana o < 500 píxeles válidos, se
   amplía el buffer con la misma fisiografía; si aun así no alcanza, bandera de
   *referencia rural débil* y reporte de sensibilidad.
8. **Control de calidad de polígonos:** lámina de validación por ciudad
   (máscaras sobre imagen óptica reciente) y manifiesto con umbrales,
   operaciones morfológicas y áreas finales.

### 4.4. Justificación de la referencia de bosque estable

La SUHI mide la anomalía térmica atribuible al reemplazo de superficies
naturales por impermeables; la línea base debe ser el estado biofísico regional
menos transformado y térmicamente estable. El bosque amazónico estable tiene
alta evapotranspiración, rugosidad, almacenamiento de humedad y continuidad de
dosel: funciona como referencia del balance energético natural. **No** se usan
como referencia agricultura, pastos, suelos desnudos antrópicos ni periurbano
arbolado: cambian con ciclos de cultivo/quema/humedad, pueden calentarse más que
la ciudad, o ya incorporan techos y compactación; incluirlos sesgaría la SUHI en
cualquier dirección según la estación. Esas coberturas se reportan por separado
(Método D) como diagnósticos térmicos, no como línea base.

Los cortes `TREES > 0.7` y `FLOODED < 0.1` se fijan altos para privilegiar
especificidad sobre exhaustividad (retener solo dosel cerrado no inundable
inequívoco). Al fijar bosque maduro como línea base, la SUHI resultante mide el
contraste contra el bosque circundante —no contra la vegetación que ocuparía el
sitio sin ciudad— y tiende al extremo alto del rango plausible; se asume
deliberadamente por reproducibilidad y comparabilidad entre ciudades.

**Comparabilidad fisiográfica:** banda altitudinal ±150 m (selva baja) / ±300 m
(selva alta/andina) respecto de la elevación mediana urbana y pendiente < 15°
sobre el DEM, para no confundir gradiente topográfico con SUHI.

### 4.5. Referencia natural en ciudades de valle seco (Jaén, Bagua Grande)

Estas dos ciudades se asientan en el **bosque tropical estacionalmente seco del
valle del Marañón**, no en bosque amazónico húmedo. Aplicarles la referencia
húmeda es un error de bioma con consecuencias de primer orden, y así se
diagnostica y se corrige.

**Por qué `TREES > 0.7` no sirve ahí.** El bosque seco es **caducifolio y de dosel
abierto**: Dynamic World reparte su probabilidad entre `trees` y
`shrub_and_scrub`, de modo que un corte de 0.7 sobre `trees` —calibrado para dosel
húmedo cerrado— casi no retiene píxeles. Verificado: la referencia resultante es de
**54,8 ha en Jaén y 499 ha en Bagua Grande**, muy por debajo del mínimo de 3× el
área urbana que exige el Paso 7 de §4.3, y desaparece por completo en la grilla de
1 km (0 y 2 celdas, §10.1).

**Qué mide realmente esa referencia mínima.** No es bosque de fondo: son
remanentes húmedos/ribereños o parcelas irrigadas, anómalamente frías. Su LST
mediana es **~30,8–31,4 °C**, frente a **~36,0–36,4 °C** de la vegetación leñosa
del valle: **5 °C más fría que la línea base regional**. Medir contra ella infla
la SUHI por construcción — es exactamente la sustitución de la referencia natural
por coberturas no representativas que §4.4 prohíbe.

**Regla adoptada.** La referencia natural estable se operacionaliza como
**vegetación leñosa nativa** (bosque y matorral seco):
`trees + shrub_and_scrub > 0.5`, con las **mismas exclusiones canónicas** (agua,
cultivo, suelo desnudo, urbano, minería), la misma banda altitudinal, la misma
pendiente y el mismo anillo de transición. La ciudad queda marcada
`referencia_no_homologable`.

**Análisis de sensibilidad al umbral** (exigido por §4.4; `run_sensibilidad_ref_valle_seco.py`,
media 2018–2024 sobre LST Landsat 30 m):

| Ciudad | Referencia | Área (ha) | LST_ref (°C) | LST_urb (°C) | **SUHI (°C)** |
|---|---|---|---|---|---|
| **Bagua Grande** | húmeda `TREES>0.7` | 499 | 31.41 | 37.02 | **+5.61** |
| | leñosa > 0.4 | 15 727 | 36.44 | 37.02 | +0.58 |
| | **leñosa > 0.5 (adoptada)** | **13 834** | **36.37** | 37.02 | **+0.64** |
| | leñosa > 0.6 | 10 382 | 36.21 | 37.02 | +0.81 |
| **Jaén** | húmeda `TREES>0.7` | 55 | 30.75 | 36.67 | **+5.92** |
| | leñosa > 0.4 | 10 035 | 36.35 | 36.67 | +0.32 |
| | **leñosa > 0.5 (adoptada)** | **9 247** | **36.38** | 36.67 | **+0.29** |
| | leñosa > 0.6 | 7 076 | 36.00 | 36.67 | +0.67 |

La LST de referencia varía **0.23 °C (Bagua Grande) y 0.38 °C (Jaén)** entre los
tres umbrales leñosos: por debajo del disparador de 0.5 °C, de modo que la máscara
es **estable** y no requiere revisión. Se conserva el umbral documentado de 0.5 y
se reporta el rango entre umbrales como incertidumbre de la definición, en vez de
presentar un valor único.

*Alcance de esta tabla:* compara **solo el efecto del umbral**, sobre la máscara
antes de excluir el anillo de transición de 500 m (§4.3, Paso 6) y en la ventana
2018–2024. La serie publicable aplica además esa exclusión —que retira los píxeles
periurbanos más cálidos y por tanto **enfría la referencia y sube el SUHI**— y usa
los años publicables 2016–2025. Valores finales de la serie: **+1.41 °C en Jaén**
(4 años) y **+2.31 °C en Bagua Grande** (6 años), frente a los +6.52 y +6.33 °C
que arrojaba la referencia húmeda sobre esos mismos años. La conclusión no cambia:
la corrección reduce el SUHI a menos de la mitad y elimina un sesgo de ~4–5 °C.

**Interpretación física — una SUHI casi nula aquí es el resultado esperado, no un
fallo.** Imhoff et al. (2010) establecen que la magnitud de la SUHI está
controlada conjuntamente por la fracción impermeable y **el bioma de referencia**.
En un valle seco la vegetación natural evapotranspira poco y se calienta casi
tanto como el pavimento (36,4 vs 37,0 °C en Bagua Grande), así que el contraste
urbano-natural genuino es pequeño; en biomas áridos la literatura documenta
incluso SUHI negativa (efecto oasis). Lo que cambia al corregir la referencia no
es la temperatura de la ciudad —`LST_urb` es la misma— sino **contra qué se la
compara**.

**Consecuencia para el reporte.** La SUHI de Jaén y Bagua Grande **no se promedia
ni se compara directamente** con las ciudades de bosque húmedo, por la misma razón
por la que Chachapoyas se excluye del promedio amazónico (§2): miden contrastes
frente a biomas distintos. Se reportan con su bandera y su rango de sensibilidad.

**Consistencia obligatoria.** La regla debe aplicarse a **todos** los productos de
la ciudad —serie Landsat 30 m, series MODIS/VIIRS de 1 km y productos nocturnos
finos— y no solo a los que se calculan al vuelo en GEE. Las máscaras en disco se
regeneran con `run_rebuild_masks.py` (dirigido, sin re-descargar la LST) y las
series se recomputan en local; convivir con dos definiciones de referencia en la
misma ciudad invalida cualquier comparación interna.

## 5. Cálculo de SUHI (Producto 6)

Unidad temporal: **año calendario** (§8.1). Todo contra `bosque_ref_fijo`. El
numerador **principal** es la superficie impermeable del año, `impermeable_t`
(§4.2), **no** el polígono urbano relleno.

- **Método A** — `mediana(LST|impermeable_t) − mediana(LST|bosque_ref)` =
  **SUHI_expansion** (principal) y `mediana(LST|urbano_max) −
  mediana(LST|bosque_ref)` = **SUHI_panel** (diagnóstico de panel espacial
  fijo). Se reportan **ambas** siempre.
- **Método C** (cuantiles; Flores R. et al. 2016) —
  `P95(LST|impermeable_t) − P50(LST|bosque_ref)`; contraste extremo, no
  estimador robusto de la media urbana; exige enmascarado estricto de agua.
- **Método D** — por clase Dynamic World:
  `mediana(LST|clase) − mediana(LST|bosque_ref)`, vía reductor agrupado por
  `label`. Identifica qué coberturas contribuyen al calentamiento.
- **Método B** (ajuste gaussiano 2D de Streutker 2003) — **no implementado** en
  GEE: requiere un ajuste por mínimos cuadrados no lineal que no es nativo del
  motor; se calcula localmente si se necesita y se marca como tal en el reporte.

Se exporta además el **mapa de anomalía continua**
`LST − mediana(LST|bosque_ref)`, visualización píxel a píxel de la SUHI.

**Reporte requerido:** tabla con los valores por método, año y fase; intervalo
de variación entre métodos (min, max, rango) como diagnóstico de sensibilidad; y
al tabular se señala que C es contraste extremo. Si algún método cambia de signo
o el rango es grande, se discute explícitamente la sensibilidad metodológica.

## 6. UTFVI (Producto 7)

**UTFVI** = `(LST_K − LST_media_K) / LST_media_K`, calculado en Kelvin (Zhang et
al. 2006; Liu y Zhang 2011). La media regional es la del `AOI_fijo`. Se reporta
además el % de estrés (clases 4–6) **dentro de `impermeable_t`** como estrés
térmico urbano real. El UTFVI se calcula en **ambas fases**; en la fase
**nocturna es obligatorio separar el agua** antes de clasificar: los ríos y
cochas, más cálidos que el bosque de noche por inercia térmica, se clasifican
como "estrés" y se malinterpretan como si fueran ciudad (§10.5).

| Clase | Rango UTFVI | Evaluación ecológica |
|---|---|---|
| 1 | < 0 | Excelente |
| 2 | 0 – 0.005 | Buena |
| 3 | 0.005 – 0.010 | Normal |
| 4 | 0.010 – 0.015 | Mala |
| 5 | 0.015 – 0.020 | Peor |
| 6 | > 0.020 | Pésima |

Salidas: GeoTIFF continuo, GeoTIFF de 6 clases y estadística porcentual.

## 7. Control de calidad: cascada de filtros y descarte

Principio rector: la calidad se controla en **cuatro niveles consecutivos** —
escena, píxel, compuesto anual y resultado final — y **toda exclusión queda
registrada con su motivo** (ninguna imagen ni año "desaparece" en silencio).
El control efectivo NO es el filtro de escena sino los niveles píxel y
compuesto: en una escena Landsat de 185×185 km la ciudad ocupa una fracción
mínima, de modo que el `CLOUD_COVER` global es un proxy pobre de la nubosidad
sobre el objetivo (una escena 50 % nubosa puede estar despejada sobre la ciudad
y viceversa).

### 7.1. Nivel escena — cuándo una imagen NO entra a la colección

| Sensor | Se descarta la escena si... | Justificación |
|---|---|---|
| Landsat 5–9 | no es **Tier 1 / Collection 2 Level 2** (Tier 2 tiene degradación radiométrica o geométrica) | calidad orbital |
| Landsat 5–9 | `CLOUD_COVER ≥ 40 %` | umbral **laxo deliberado**: solo elimina escenas globalmente inutilizables; en la Amazonía las escenas parcialmente despejadas aportan los únicos píxeles válidos de una temporada. No se relaja por encima de 40 % en la corrida estándar |
| Landsat 5–9 | su footprint no intersecta el AOI (`filterBounds` sobre el polígono, nunca path/row fijo) | evita perder escenas del solape orbital |
| Sentinel-2 | `CLOUDY_PIXEL_PERCENTAGE ≥ 35 %` | umbral más flexible por la revisita de 5 días |
| MODIS/VIIRS | *(no hay filtro de escena)* — imagen diaria global; todo el control es por píxel (QC) | el compuesto anual con QC absorbe los días nubosos |
| ECOSTRESS | hora de paso fuera de la **noche profunda** (22–05 h local); o **mediana de escena** fuera del rango físico nocturno (20–24 °C en selva baja, **ajustado por altitud**, §7.6) = bruma no detectada por la máscara de nube; o **cobertura del núcleo urbano < 85 %** (una escena que solo roza la ciudad da SUHI no representativo, hasta −2.7 °C) | §10.3 |
| ASTER | nubosidad de metadato ≥ 20 %; y por píxel el modo de nube físico (§10.4) | archivo discontinuo; QA insuficiente por sí solo |

### 7.2. Nivel píxel — cuándo un píxel NO entra al compuesto

**Landsat — QA_PIXEL (bitmask):** se descartan los píxeles con cualquiera de
estos bits activos; el bit de cirros solo existe operativamente en L8/9:

| Bit | Significado | Acción |
|---|---|---|
| 0 | Fill (sin dato) | descartar |
| 1 | Nube dilatada | descartar |
| 2 | Cirro (solo L8/9) | descartar |
| 3 | Nube | descartar |
| 4 | Sombra de nube | descartar |
| 7 | Agua | excluir de las máscaras SUHI (se analiza aparte, §10.5) |

**Landsat — ST_QA:** se descartan los píxeles con incertidumbre térmica
`ST_QA·0.01 ≥ 5 K` (proximidad a nube, baja transmitancia atmosférica o ángulo
de visión extremo). LST fuera del rango físico (−5, 70) °C → descartada.

**MODIS — QC_Day / QC_Night (bitmask):**

| Bits | Significado | Día | Noche |
|---|---|---|---|
| 0–1 | calidad obligatoria | solo `00` (buena) | `00` o `01` (**relajado**: exigir `00` descarta toda la banda nocturna en la Amazonía nubosa) |
| 6–7 | error de LST | `00`/`01` (≤ 2 K) | `00`/`01` (≤ 2 K) |

**Sentinel-2:** máscara combinada QA60 (bits 10–11: nube/cirro) + SCL (clases
3, 8, 9, 10, 11: sombra, nube media/alta, cirro, nieve) + s2cloudless
(probabilidad > 40–60 %).

**ECOSTRESS:** solo calidad Best/Nominal, `cloud = 0`, y compuesto por
**mediana por píxel** (la media es vulnerable a bruma residual, §10.3).

**ASTER:** máscara de nube en dos modos — `qa0` (solo QA=0, limpio pero deja
22–40 % del AOI) o `fisico` (**recomendado**: piso de LST nocturna ≥ 18 °C en
selva baja, **ajustado por altitud** (§7.6) + descarte de clases QA de nube),
porque AST_08 no viene libre de nubes y las nubes finas frías (~11 °C sobre
bosque nocturno) inflan el SUHI vía la referencia (§10.4).

### 7.3. Nivel compuesto anual — mínimos de muestra

- Compuesto Landsat anual: mínimo **3 escenas útiles** en el año y ≥ 2
  observaciones válidas por píxel; la banda `count` se exporta siempre para
  auditar el soporte de cada píxel.
- Compuestos MODIS/VIIRS anuales: el muestreo diario garantiza N grande; se
  reporta la fracción de días válidos (Iquitos: cobertura media por imagen ~19 %
  de día y ~2 % de noche — por eso el compuesto anual es imprescindible).
- Compuestos nocturnos ECOSTRESS/ASTER: solo escenas que superan §7.1,
  compuestas por mediana de **anomalías por noche** (ECOSTRESS) o mediana
  climatológica multianual (ASTER).

### 7.4. Nivel resultado final — cuándo un año NO se reporta

Cascada de decisión por año y ciudad (la bandera queda en
`reporte_calidad.json`):

| Orden | Condición | Bandera | Efecto |
|---|---|---|---|
| 1 | < 3 escenas útiles | `insuficiente_escenas` | el año no produce SUHI |
| 2 | `SUHI_A ≤ 0` **o** LST de bosque < umbral físico | `descartado_fisica` | el año se descarta aunque tenga cobertura (el valor no es físico) |
| 3 | cobertura válida < 60 % en la máscara urbana **o** en la de bosque | `descartado_cobertura` | el año no produce SUHI |
| 4 | cobertura ≥ 60 % en ambas | `valido` | entra a la serie |
| 5 | cobertura ≥ 90 % en ambas | `publicable` | único nivel usado para difusión y tendencias |

La justificación del umbral de cobertura: los huecos por nube dentro de las
máscaras reducen la muestra (inestabilizan mediana y sobre todo el P95 del
Método C) y, si son espacialmente sistemáticos —nube sobre el núcleo urbano
más cálido, o nube fina no detectada que rebaja la LST— **sesgan la SUHI hacia
la subestimación**; un compuesto con la zona urbana muy perforada no es fiable
aunque tenga muchos píxeles válidos en términos absolutos.

### 7.5. Trazabilidad del reporte

Por cada año y ciudad el reporte documenta:

- **Inventario de escenas** usadas: cada producto debe poder rastrearse a las
  escenas que lo componen (fecha, hora, satélite, fracción válida del AOI tras
  QC, usada/excluida y motivo). Landsat: `inventario_escenas.csv` (`scene_id`,
  sensor, fecha, hora UTC `SCENE_CENTER_TIME`, WRS-2 path/row, `CLOUD_COVER`,
  `CLOUD_COVER_LAND`). MODIS: `modis_scene_inventory.csv`
  (`run_modis_inventory.py`; por imagen-día: fecha, Terra/Aqua, hora de paso,
  píxeles válidos día/noche). ECOSTRESS/ASTER: inventario por noche emitido por
  sus procesadores de producto nocturno.
- **Procesamiento de nubes** aplicado por sensor (bits, umbrales, escalas).
- **Cobertura válida** de LST sobre las máscaras urbana y de bosque, y la
  bandera de calidad resultante de la cascada §7.4.
- **Control de plausibilidad física** (`descartado_fisica`): descarta el año si
  `SUHI_A ≤ 0` (la SUHI diurna urbano−bosque es positiva por definición) o si la
  LST de referencia del bosque cae por debajo de un umbral físico. Ambas señales
  delatan nube/sombra residual no filtrada por QA_PIXEL, típica en años con pocas
  escenas de temporada húmeda y `count/píxel = 1` (sin mediana temporal que
  descarte la mirada contaminada). Caso testigo: Iquitos 1990 (5 escenas ene–may,
  LST mediana 21.5 °C, SUHI A = −4.2 °C). Se aplica antes que la cobertura porque
  el valor, aunque "cubierto", no es físico.

  **Umbral de LST de bosque ajustado por altitud.** El umbral de referencia
  (`27 °C`) se calibró para ciudades amazónicas de **tierra baja** (~150 m;
  Iquitos 106 m). En ciudades **andinas / de altura** la LST diurna del bosque
  es genuinamente más fría por el gradiente térmico ambiental (~6.5 °C/km), no
  por nube residual; un umbral fijo de 27 °C descartaba *toda* la serie válida
  (Chachapoyas ~2444 m: 24/24 años con escenas → descartados; La Merced
  ~1464 m: ~26). El umbral se corrige por la elevación mediana del AOI:

  `ref_min(°C) = 27 − 6.5·máx(0, elev_km − 0.15)`, con piso duro de `12 °C`.

  Así el criterio de tierra baja queda intacto (Iquitos → 27 °C) mientras que
  Chachapoyas usa 12.1 °C y La Merced 18.5 °C. El control `SUHI_A > 0` se
  mantiene sin cambio a cualquier altitud, y el piso de 12 °C aún atrapa
  contaminación gruesa (nube/nieve). La elevación y el umbral efectivo por
  ciudad se registran en `reporte_calidad.json →
  criterio_plausibilidad_fisica`. Parámetros en
  `config.ref_lst_min_plausible()`; ver `reflag_fisico.py` para re-clasificar
  una ciudad desde el reporte ya calculado sin re-descargar productos.
  *Limitación:* al bajar el umbral en altura se admite algún año con referencia
  templada que en tierra baja se habría descartado; el guardarraíl `SUHI_A > 0`
  y el piso de 12 °C acotan el riesgo.
- Valores SUHI por método y LST de referencia del bosque.

Formatos: `reporte_calidad.json`, `resumen_anual.csv`, `inventario_escenas.csv`,
`REPORTE.md`.

### 7.6. Corrección por altitud de los umbrales físicos (día y noche)

Todo umbral de LST absoluta usado como criterio de contaminación está calibrado
para **tierra baja amazónica** (~150 m) y debe corregirse por el **gradiente
térmico ambiental** (~6,5 °C/km) antes de aplicarse a ciudades de altura; de lo
contrario descarta dato genuinamente frío como si fuera nube. Se aplica el mismo
desplazamiento a los tres umbrales:

| Umbral | Base (tierra baja) | Ajuste | Piso duro |
|---|---|---|---|
| Referencia de bosque diurna (§7.4) | 27 °C | −6,5 °C/km sobre 150 m | 12 °C |
| Piso de nube nocturno ASTER | 18 °C | ídem | 0 °C |
| Rango de mediana de escena nocturna | 18–28 °C (ASTER) / 20–24 °C (ECOSTRESS) | ídem (se desplaza, conserva el ancho) | 0 °C |

Efecto verificado: con el piso fijo de 18 °C, **Chachapoyas (2444 m) daba
fracción despejada 0,000 en todas las noches** → 0 escenas usables → sin
producto nocturno; con el piso ajustado (3,1 °C) las medianas reales de escena
(9–13 °C) pasan el filtro y la ciudad produce serie nocturna (ECOSTRESS: 0 → 11
noches usables). Igual en La Merced (1464 m). La elevación mediana del AOI se lee
de `reporte_calidad.json` (`config.city_elev_m`), y los umbrales efectivos se
imprimen y registran en cada corrida. El guardarraíl `SUHI_A > 0` y los pisos
duros siguen atrapando contaminación gruesa a cualquier altitud.

**Excepción: valles secos interandinos (Jaén, Bagua Grande).** La corrección
supone el perfil térmico húmedo estándar, que **no** describe un valle en sombra
orográfica: el aire descendente lo hace anómalamente **cálido para su altitud**.
Aplicarles el gradiente desplaza la ventana por debajo de su régimen real y
descarta justamente las noches buenas — verificado en el inventario ECOSTRESS de
Jaén (1000 m): con ventana corregida entraban 4 de 36 escenas, pese a que sus
medianas de escena llegan a 22 °C. Por eso estas ciudades **conservan los
umbrales de tierra baja** (`config.DRY_VALLEY_CITIES`). Son las mismas que ya
llevan `referencia_no_homologable` por su referencia de bosque seco (§4.4). El
criterio general se mantiene: el umbral debe representar el régimen térmico real
de la ciudad, que la altitud explica en la montaña húmeda pero no en el valle
seco. Contraste de control: en las ciudades montanas húmedas la corrección centra
bien la ventana (Moyobamba 28 escenas aceptadas, Tarapoto 27, Chachapoyas 12).

## 8. Unidad temporal y fases

### 8.1. El año calendario como unidad primaria

La unidad de reporte de la SUHI es el **año calendario**, desagregado por fase
día/noche. En el régimen amazónico perhúmedo la nubosidad de la estación
lluviosa deja muy pocas escenas despejadas: un compuesto estacional lluvioso
resulta escaso, con huecos extensos. Al reunir todas las escenas del año, el
número de observaciones por compuesto aumenta sustancialmente (en Iquitos, de
~10–15 por estación a ~25–40 por año), se llenan los huecos y mejora la
cobertura válida sobre las máscaras. La contrapartida —la LST anual promedia
regímenes seco y lluvioso— se asume deliberadamente: la disponibilidad de datos
prima sobre una separación estacional que el propio dato no sostiene. El
análisis estacional sigue siendo reproducible bajo demanda, pero no es el modo
por defecto.

El calendario estacional subregional conserva dos funciones acotadas: definir la
ventana de estación seca de la máscara `bosque_ref_fijo` (§3.5) y habilitar
desagregaciones opcionales:

| Subregión | Ciudades | Seca / menos lluviosa |
|---|---|---|
| Selva baja norte (Loreto) | Iquitos, Yurimaguas | jun–sep (sin seca verdadera) |
| Selva baja central (Ucayali) | Pucallpa | jun–sep |
| Selva alta norte-central | Tarapoto, Moyobamba, Rioja, N. Cajamarca, Tocache, Jaén, Bagua Grande, Chachapoyas | jun–oct |
| Selva central | Satipo, La Merced, Tingo María | jun–oct |
| Selva sur (Madre de Dios) | Puerto Maldonado | may–oct |

### 8.2. Fases día y noche

La desagregación día/noche es obligatoria: obedecen a mecanismos físicos
distintos y pueden diferir en magnitud y signo (de noche el dosel amazónico
retiene calor y la SUHI puede ser negativa). La fase diurna se cubre con Landsat
(30 m) y MODIS/VIIRS día (1 km); la fase nocturna, con MODIS/VIIRS noche (1 km),
ECOSTRESS (70 m) y ASTER (90 m). El detalle multisensor está en §10.

## 9. Máscaras del periodo histórico (1985–2015) — MapBiomas Perú

Dynamic World solo existe desde 2015-06-27. Para la serie histórica L5/L7 la
máscara urbana anual (`urbano_t`) y el `label` de cobertura (método D) se derivan
de **MapBiomas Perú Colección 3** (`projects/mapbiomas-public/assets/peru/
collection3/mapbiomas_peru_collection3_integration_v1`), asset único con una banda
`classification_<año>` por año (1985–2024, 30 m). Clase **24** = infraestructura
urbana; clase **3** = bosque de tierra firme. Usar la máscara urbana actual de
forma retroactiva está prohibido: confundiría expansión urbana con calentamiento
(píxeles hoy urbanos eran bosque en 1990).

**¿Es MapBiomas comparable con Dynamic World?** Solo *parcialmente*. Son productos
distintos: MapBiomas usa Landsat (30 m, clasificador Random Forest por bioma,
anual) y Dynamic World usa Sentinel-2 (10 m, red neuronal por escena,
probabilidad `built`). Difieren en sensor, resolución y **definición de "urbano"**,
por lo que las áreas absolutas y los métodos de *expansión* presentan un salto en
el límite 2015→2016 que **no debe leerse como señal física**. Sí son comparables
las *tendencias internas de cada producto*. Por eso:

- Las **máscaras fijas** (`urbano_max` panel y `bosque_ref_fijo`) se mantienen
  Dynamic World 2016–2025 para toda la serie: el panel es un conjunto **fijo** de
  píxeles y el bosque estable actual fue bosque en el pasado (la deforestación
  amazónica es esencialmente unidireccional). El método **A panel** (píxeles fijos)
  es así homogéneo en 1985–2025 e inmune al cambio de fuente.
- Para una serie **homogénea de expansión** se genera además un análisis **puro
  MapBiomas 1985–2024** (`resumen_anual_mapbiomas.csv`, `reporte_historico_
  mapbiomas.html`), con `urbano_t` = clase 24 de MapBiomas en **todos** los años,
  incluidos 2016–2024. Es la serie multidecadal recomendada para tendencias de
  expansión; el reporte híbrido (DW moderno + MapBiomas histórico) se conserva por
  el mayor detalle espacial de DW (10 m) en el periodo reciente.

### 9.1. REQUISITO — DOS análisis separados por fuente de máscara

Por lo anterior, para cada ciudad se producen y reportan **DOS análisis SUHI
independientes**, NUNCA mezclados en una sola serie de expansión:

| Análisis | Fuente urbana | Sensor | Periodo | Para qué se busca |
|---|---|---|---|---|
| **A. MapBiomas** | clase 24 (RF) | Landsat 30 m | **1985–2024** | **tendencia multidecadal** del SUHI y la urbanización (40 años homogéneos) |
| **B. Dynamic World** | built>0.3 (NN) | Sentinel-2 10 m | **2016–2025** | **estructura urbana FINA reciente** (detalle 10 m del núcleo impermeable) |

**Por qué dos y no una:** MapBiomas y DW tienen **definiciones de "urbano"
distintas** (sensor, resolución, algoritmo) → unirlas crea un **salto artificial
en 2015→2016** que contamina cualquier tendencia de expansión. Separándolas, cada
serie es **internamente homogénea**: MapBiomas cubre el largo plazo (única capaz
de 1985+), DW aporta el detalle fino moderno (pero es demasiado corta para
tendencias). El **método A-panel** (píxeles urbano_max fijos) es el único
comparable a lo largo de TODA la serie 1985–2025 y sirve de puente entre ambos.
Scripts: `build_mapbiomas_series.py` (A) y `build_dw_series.py` (B), seguidos de
`analisis_historico.py --suffix _mapbiomas|_dw`. Multi-ciudad:
`run_todas_ciudades.py --y0 1985 --y1 2015` (histórico) + los builders por ciudad.

### 9.2. Numerador del SUHI = impermeable_t (NO urbano_t rellena)

El SUHI de EXPANSIÓN se mide sobre **impermeable_t** = superficie
impermeable/construida del año (built>0.3 en DW / clase 24 en MapBiomas) con
**solo apertura morfológica** (quita speckle), **SIN rellenar huecos
interiores**. Es el numerador físico de §4.2. Se distingue de **urbano_t** = el
polígono urbano funcional **relleno** (huecos cerrados), que es solo el
*dominio/envolvente*. Medir la SUHI sobre urbano_t rellena mete píxeles
interiores de vegetación/agua más fríos y la **subestima ~0.5 °C** (hasta
~1.7 °C a 10 m). Ambas series (A y B) usan impermeable_t y exportan
`mask_impermeable_<año>.tif`.

*Nota de implementación (2026-07-19):* el cálculo del SUHI **fino**
(`run_suhi_utfvi_fino.py`) usaba `urbano_max` (envolvente rellena) como
numerador principal; se corrigió para usar `impermeable_t` del año como
SUHI_expansion y reportar `urbano_max` solo como SUHI_panel.

### 9.3. Verificación del numerador en la serie almacenada (obligatoria)

Corregir el numerador **en el código** no corrige las series **ya escritas**: si
no se reprocesa, el CSV conserva los valores del numerador viejo mientras el
código dice otra cosa, y nada en el archivo lo delata. Por eso la regla de §4.2
se verifica sobre el dato, no sobre el script.

**Prueba de identificación del numerador.** Para un año con todos los rásters en
disco se recalcula el SUHI con cada máscara candidata y se compara con el valor
almacenado; la coincidencia exacta identifica qué numerador se usó realmente:

| Ciudad (2020) | Guardado | Sobre `impermeable_t` | Sobre `urbano_t` relleno | Veredicto |
|---|---|---|---|---|
| Tarapoto | 3.943 | 4.864 | **3.943** | urbano_t (incumple §4.2) |
| Moyobamba | 4.467 | 4.541 | **4.467** | urbano_t (incumple §4.2) |
| Yurimaguas | 4.126 | 5.024 | **4.126** | urbano_t (incumple §4.2) |

La serie Dynamic World almacenada se había calculado sobre el **polígono urbano
relleno**, no sobre la superficie impermeable — el sesgo que §4.2 predice al
incorporar píxeles interiores de vegetación y agua más fríos.

**Efecto medido tras recomputar las 15 ciudades** (`compara_correccion_numerador.py`,
años publicables pareados): el SUHI diurno sube en **13 de 13** ciudades de bosque
húmedo, con **mediana +0.76 °C** y rango **+0.01 a +1.86 °C** (Satipo +1.86,
Tingo María +1.23, Puerto Maldonado +1.19, Yurimaguas +1.11, Tarapoto +1.10). El
signo es sistemáticamente positivo, como exige la física del sesgo: rellenar el
polígono solo puede añadir píxeles más fríos. Las dos ciudades de valle seco se
mueven en sentido contrario y con mucha más amplitud (**−5.33 °C en Jaén**,
**−4.02 en Bagua Grande**) porque en ellas domina la corrección de la referencia
(§4.5), no la del numerador.

**Corrección aplicada.** `rebuild_dw_series_local.py` recomputa la serie DW de
cada ciudad desde los rásters ya descargados (`LST_landsat_<año>`,
`mask_impermeable_<año>`, `mask_urbano_max`, `mask_bosque_ref_fijo`,
`dw_label_<año>`) usando las mismas funciones locales que la serie MapBiomas, sin
volver a descargar nada. Existe porque `build_dw_series.py` **no recalcula**: solo
filtra los años DW de la serie híbrida, de modo que cualquier cambio de regla
—numerador o referencia— no llega a la serie DW por sí solo.

**Alcance de la corrección.** Quedan corregidas las **tres** series: las dos
requeridas por §9.1 —MapBiomas y Dynamic World— y la **híbrida**
(`resumen_anual.csv`).

**La híbrida se ENSAMBLA, no se recalcula** (`rebuild_hibrido_local.py`). Por
definición es MapBiomas en el tramo histórico (< 2016) y Dynamic World en el
moderno (≥ 2016), así que se construye tomando cada año de su serie fuente ya
corregida, en vez de recalcularla por una tercera vía. La razón es estructural:
un tercer camino de cálculo independiente es precisamente lo que permitió el
desfase de esta sección —el código corregido en un sitio y la serie escrita en
otro—, mientras que el ensamblado es **consistente por construcción** y se puede
verificar con una prueba de igualdad exacta contra las series fuente. Se preservan
los metadatos del reporte de calidad (criterios, elevación mediana del AOI,
procesamiento de nubes) y la trazabilidad de escenas por año; solo se sustituyen
los valores de SUHI y las banderas de calidad.

**Cadena de dependencias (el orden importa).** Un cambio de máscara, numerador o
referencia no afecta a un archivo: afecta a una cadena, y cada eslabón lee del
anterior. El orden de reproceso es: máscaras fijas → serie DW y serie MapBiomas →
serie híbrida (ensamblada) → reportes históricos → **productos finos**
(`run_suhi_utfvi_fino.py`: E7/E4 diurnos y nocturnos, que leen las máscaras del
disco) → tabla maestra → tabla suplementaria → resúmenes multi-ciudad.

*Síntoma de haber saltado el eslabón de los productos finos:* la **recuperación
del SUHI fino frente a Landsat supera el 100 %** de forma imposible, porque el
numerador fino conserva la referencia vieja mientras el denominador ya está
corregido. Verificado: Jaén llegó a marcar 801 % y Bagua Grande 310 %; tras
recomputar los finos, la recuperación de las 15 ciudades queda en **E7 94 %
(rango 62–110 %) y E4 90 % (63–126 %)**, valores físicamente admisibles. Esta
comprobación funciona como test de integridad de toda la cadena: si alguna
recuperación se dispara, hay un eslabón sin rehacer.

**Regla operativa.** Cada vez que cambie la definición del numerador o de la
referencia natural, se ejecuta esta prueba de identificación sobre una ciudad
testigo antes de dar la serie por buena. Una serie cuyo valor coincide con una
máscara distinta de `impermeable_t` se reprocesa, no se publica. El efecto de cada
corrección se registra de forma auditable con `compara_correccion_numerador.py`,
que compara la serie previa (`.bak`) con la recomputada sobre los mismos años
publicables: sin ese registro, una serie corregida es indistinguible de la vieja
en el archivo.

## 10. SUHI diurna y nocturna con todos los satélites disponibles

**Requisito metodológico:** la SUHI y el UTFVI se calculan y reportan **siempre
en ambas fases (día y noche)**, empleando **todos los sensores térmicos
disponibles** para cada fase, y los sensores independientes se corroboran entre
sí (una isla nocturna confirmada por 4 sensores es un hallazgo; la de un solo
sensor, una hipótesis):

| Sensor | Fase | Resolución | Periodo | Rol |
|---|---|---|---|---|
| Landsat 5–9 | día (~10:30) | 30 m | 1985+ | serie multidecadal fina diurna; referencia de validación |
| MODIS Terra/Aqua | día y noche (22:30 / 01:30) | 1 km | 2000+ | serie interanual día/noche + amplitud |
| VIIRS VNP21A1D/N | día y noche (~13:30 / 01:30) | 1 km | 2012+ | corroboración independiente de MODIS |
| ECOSTRESS L2T_LSTE | noche (hora variable) | 70 m | 2018+ | estructura nocturna fina moderna (LP DAAC) |
| ASTER AST_08 | noche (~22:30 fija) | 90 m | 2000+ | único térmico fino nocturno histórico (LP DAAC) |

### 10.1. MODIS día/noche (serie interanual)

MODIS Terra+Aqua (1 km) aporta la fase NOCTURNA que Landsat no puede medir. Se
computa el compuesto anual de LST día y noche (2000–2025), y sobre las máscaras
urbano_max y bosque_ref agregadas a la grilla de 1 km por fracción de área
(urbano ≥50 %, bosque ≥80 %) se obtienen SUHI diurna, SUHI nocturna y la
amplitud térmica diaria. Resultado en Iquitos: SUHI diurna ~3.4–4.7 °C según el
año, nocturna ~0.7–0.9 °C (la ciudad retiene algo de calor de noche pero mucho
menos que el exceso diurno); la amplitud urbana (~10 °C) supera a la del bosque
(~7.5 °C). La serie 2000–2025 (`run_modis_suhi_utfvi_series.py`) muestra SUHI
diurna en ascenso (~+0.27 °C/década) y nocturna estable (~0.9 °C, ruidosa).
Validación cruzada MODIS–Landsat diurna: r≈0.53. **QC nocturno**: bits 0–1 ≤ 01
(no ==00) con error de LST ≤ 2 K; exigir "good quality" descarta toda la banda
nocturna en la Amazonía nubosa (ver `suhi_gee/modis.py`). La separación
Terra/Aqua (`run_modis_horas.py`) verifica que la SUHI nocturna es estable a lo
largo de la noche (22:30: +0.73 °C ≈ 01:30: +0.74 °C en Iquitos 2020) — el
contraste no depende de la hora del sensor.

**Criterio de resolubilidad a 1 km (obligatorio antes de reportar).** Una máscara
puede tener área suficiente a 30 m y aun así **no estar resuelta** en la grilla de
1 km, si el núcleo urbano es pequeño o la referencia natural está fragmentada. Por
eso, antes de calcular la serie se cuenta el soporte de cada máscara en la grilla
del sensor y se aplica:

| Soporte a 1 km | Estado | Qué se reporta |
|---|---|---|
| 0 píxeles en cualquiera de las dos máscaras | `no_resoluble_1km` | **no se reporta SUHI de 1 km**; se declara la limitación y el SUHI se toma de los sensores finos (Landsat día 30 m; ECOSTRESS 70 m / ASTER 90 m noche) |
| 1–9 píxeles | `soporte_debil_1km` | se reporta, marcado como soporte débil (mediana sobre pocas celdas) |
| ≥ 10 píxeles | ok | serie normal |

Verificado en las 15 ciudades. El chequeo reveló que las dos ciudades de valle
seco estaban mal referenciadas: con la referencia de bosque húmedo (`TREES>0.7`)
**Bagua Grande daba 0 celdas de 1 km** (no resoluble) y **Jaén solo 2** (soporte
débil), pese a tener área válida a 30 m. Al aplicar la referencia que les
corresponde —vegetación leñosa nativa, `trees + shrub_and_scrub > 0.5` (§4.4)—
pasan a **522 y 689 celdas** respectivamente: eran resolubles, lo que fallaba era
la definición de la referencia, no el sensor. Esto ilustra el valor del chequeo:
un soporte nulo o mínimo a 1 km es, antes que una limitación del sensor, un
síntoma de que la máscara de referencia no representa el bioma de la ciudad.

El conteo (`n_px_1km`) queda en el JSON de cada serie, de modo que un valor con
soporte débil nunca se confunde con uno robusto.

### 10.2. VIIRS día/noche (corroboración independiente)

VIIRS (`VNP21A1D`/`VNP21A1N`, 1 km, diario, 2012+; `suhi_gee/viirs.py`) es un
sensor distinto de MODIS con algoritmo de LST propio: sirve como **segundo
testigo** de la fase nocturna. Resultado Iquitos 2020: SUHI nocturna VIIRS
+0.67 °C corrobora MODIS +0.73–0.77 °C. En nivel absoluto VIIRS es ~2.6 °C más
cálido (diferencia de algoritmo/emisividad), pero la **diferencia urbano−bosque
coincide**: la isla nocturna no es artefacto de un sensor.

### 10.3. ECOSTRESS nocturno fino (70 m, 2018+)

Vía LP DAAC (`run_ecostress_lpdaac.py` descarga; `run_ecostress_validar.py` y
`run_ecostress_producto_noche.py` componen). Tres reglas obligatorias aprendidas
del dato, sin las cuales el compuesto nocturno es espurio:

1. **Hora coherente.** La órbita de la ISS es precesante: "Night" cubre
   18:00–06:00 local, y el atardecer (18–21 h) aún registra 27–30 °C. Se filtra
   **noche profunda** (22–05 h, `--hour-window`); mezclar fases de enfriamiento
   lava el contraste (verificado: ventana coherente da contraste p05–p95
   ~5.0–5.2 °C vs ~4.0 °C con la ventana amplia).
2. **Anti-nube robusto.** Aunque la nube densa da LST=NaN, escenas "claras" con
   bruma inflan el compuesto por media (r espurio 0.22). Se compone por
   **mediana por píxel** y se descartan escenas con mediana fuera del rango
   físico nocturno (20–24 °C en selva baja, `--scene-med-range`).
3. **Cobertura urbana completa + modo anomalía.** Compositar valores crudos de
   noches con niveles absolutos distintos (medianas 20.4–23.9 °C) crea patrones
   espurios, y las escenas que cubren solo un fragmento del núcleo urbano dan
   SUHI no representativo (hasta −2.7 °C). Se exige cobertura urbana ≥85 %
   (`--min-urban-cov`) y se compone la **anomalía por noche** (cada escena menos
   su mediana espacial), modo por defecto.

Con esas reglas el SUHI nocturno ECOSTRESS de Iquitos es **positivo y
consistente**: +0.36 °C por escena (88 % de noches positivas) y +0.46 °C en el
producto de anomalía (`ECOSTRESS_night_product_70m.tif`).

### 10.4. ASTER nocturno fino histórico (90 m, 2000+)

AST_08 (paso fijo ~22:30; `run_aster_lpdaac.py` + `run_aster_producto_noche.py`)
es el único térmico fino nocturno anterior a 2018. De 223 noches descargadas
sobre Iquitos solo ~16 son usables (nubosidad), pero su **órbita fija** hace que
todas las noches muestreen la misma fase de enfriamiento → el compuesto es
coherente y el contraste ciudad–bosque se ve **más nítido que en ECOSTRESS**
pese a la menor resolución. **Máscara de nube obligatoria** (`--cloud-mode
fisico`, recomendado): AST_08 no viene libre de nubes y las nubes finas frías
(~11 °C sobre bosque nocturno) contaminan la referencia e **inflan** el SUHI; el
modo físico combina un piso de LST nocturna por bioma (≥18 °C en selva baja:
inercia del dosel + rocío ~22–23 °C) con descarte por QA, preservando 53–98 % de
cobertura con bosque limpio. Producto climatológico
(`ASTER_night_product_90m.tif`): SUHI nocturna mediana **+0.43–0.45 °C** (69 %
de noches positivas), consistente con ECOSTRESS y MODIS.

### 10.5. Reglas transversales de la fase nocturna

- **Componer por hora coherente** (nunca mezclar atardecer con madrugada).
- **Máscara de nube con criterio físico por bioma + QA**: en el térmico nocturno
  de paso esporádico las nubes frías inflan el SUHI vía la referencia de bosque.
- **Cobertura urbana completa y normalización por noche** en sensores de paso
  esporádico (ECOSTRESS/ASTER).
- **Separar el agua siempre**: el agua invierte su rol térmico (de día más fría
  que el bosque, 27.5 vs 28.6 °C; de noche más cálida, 21.9 vs 21.5 °C, por
  inercia térmica). Si no se separa, sesga el SUHI y el UTFVI nocturno
  malinterpreta los ríos como estrés urbano (§6).
- **Numerador climatológico**: en los productos nocturnos multianuales el
  numerador es el panel impermeable (unión de `impermeable_<año>`, §4.2).

### 10.6. Cuadro de consistencia multisensor (Iquitos)

| Fase | Sensor | SUHI | Base |
|---|---|---|---|
| Día | Landsat 30 m | +8.3…+8.5 °C (impermeable) | año 2020 |
| Día | VIIRS 1 km (~13:30) | +5.94 °C (media; rango 4.8–6.8) | serie 2012–2025 |
| Día | MODIS 1 km (~10:30) | +4.5…+4.7 °C | serie 2000–2025 |
| Noche | MODIS 1 km | +0.73…+0.90 °C | serie 2000–2025 |
| Noche | VIIRS 1 km | +0.60 °C (media; rango 0.15–1.47) | serie 2012–2025 |
| Noche | ECOSTRESS 70 m | +0.36…+0.46 °C | climatológico 2019–2025 |
| Noche | ASTER 90 m | +0.43…+0.45 °C | climatológico 2000–2025 |

Tres lecturas de este cuadro:

1. **La isla nocturna es real.** ~+0.4–0.9 °C, confirmada por cuatro sensores
   independientes (dos plataformas de 1 km y dos térmicos finos) y estable a lo
   largo de la noche; es un orden de magnitud más débil que la diurna.
2. **La resolución manda de día.** Landsat 30 m (+8.4) vs MODIS 1 km (+4.6): el
   píxel de 1 km promedia el núcleo urbano pequeño con la vegetación vecina y
   subestima el contraste ~45 %. Por eso el SUHI diurno de referencia es el fino.
3. **La hora de paso también manda.** VIIRS (~13:30, cerca del pico térmico) da
   +5.9 °C de día frente a +4.6 °C de MODIS Terra (~10:30) **a la misma
   resolución de 1 km**: la diferencia es de hora, no de sensor. Comparar SUHI
   entre sensores exige declarar la hora de paso. Corolario operativo: la regla
   «1 km < 30 m» solo es diagnóstica **entre sensores de la misma hora** (MODIS
   Terra vs Landsat); aplicarla a VIIRS confunde el efecto de hora con el de
   resolución.

### 10.7. Dónde la SUHI nocturna es robusta y dónde no (15 ciudades)

Consolidando las 15 ciudades por fase y resolución (`resumen_daynight_multiciudad.csv`):

| Grupo | Sensores de 1 km | Sensores finos (70–90 m) |
|---|---|---|
| **Tierra baja (< 400 m)**: Iquitos, Yurimaguas, Pucallpa, Puerto Maldonado | mediana **+0.86 °C**, negativos **0/8** | mediana +0.48 °C, negativos 1/8 |
| **Montaña (≥ 400 m)**: 11 ciudades de selva alta / valle / andina | mediana **+0.07 °C**, negativos **9/22** | mediana +0.25 °C, negativos 6/21 |

Lectura: **la isla de calor nocturna es un resultado sólido en las ciudades
amazónicas de tierra baja** — positiva en los cuatro sensores, sin una sola
excepción. En las ciudades de montaña la señal es débil y dependiente del sensor,
y las **excursiones grandes aparecen justamente en los sensores de 1 km**
(Satipo −2.62 °C con VIIRS y −1.67 con MODIS, frente a +0.23 y +0.19 con
ECOSTRESS y ASTER; La Merced −1.79 vs +0.11). La explicación es topoclimática: en
un valle de montaña la celda de 1 km mezcla la ciudad con el fondo de valle, donde
de noche se acumula aire frío por drenaje catabático, y con laderas de régimen
distinto; el resultado no mide urbanización sino relieve. **Regla:** en ciudades
de montaña la SUHI nocturna se reporta con los sensores finos, y un valor
nocturno de 1 km fuertemente negativo se trata como artefacto topoclimático hasta
que un sensor fino lo confirme.

### 10.8. Downscaling MODIS→100 m — probado y descartado

**Sin IA (validado contra Landsat).** Se prototipó un downscaling estadístico
estilo TsHARP/DisTrad
(regresión lineal LST≈b₀+b₁·NDVI+b₂·NDBI+b₃·Albedo a 1 km, aplicada a los
índices de 30 m + residuo grueso re-agregado; sin ML) y se validó contra la LST
Landsat, en compuesto anual y por **escena diaria**. Hallazgo empírico (Iquitos
2020): el downscaling **no mejora** la LST (reducción de RMSE ≈ +0.08 °C, y
hasta −3 °C peor en algún día; r=0.17–0.60). Razón física: la escena está
dominada por bosque uniforme de NDVI alto donde los índices no discriminan la
LST, y domina un sesgo sistemático MODIS–Landsat de ~−4.4 °C (hora de
paso/emisividad). **Conclusión:** el downscaling lineal no-IA es insuficiente
aquí; **no se justifica** la descarga masiva de MODIS diario.

**Downscaling CON IA — implementado y evaluado, también descartado.** A pedido,
se implementó el downscaling ML: **Gradient Tree Boosting** server-side en GEE
(`ee.Classifier.smileGradientTreeBoost` en modo REGRESSION) entrenado sobre 7
predictores biofísicos (NDVI, NDBI, NDWI, BSI, Albedo, elevación, pendiente)
agregados a 1 km, aplicado a los predictores de 30 m con re-agregación del
residuo grueso (`suhi_gee/downscale.py`). Evaluado anual y por escena diaria:
**tampoco alcanza buen rendimiento** (RMSE ≈ 5.1 °C anual y 2.9–6.6 °C diario,
r≈0.5–0.6). Más decisivo: **no acerca el SUHI a Landsat** (Iquitos 2020: SUHI
día MODIS 1 km +4.7 °C → ML 100 m +3.8 °C, frente a Landsat +8.3 °C). **Causa
física, no del método:** el sesgo MODIS–Landsat NO es uniforme — ~4 °C sobre
bosque pero ~8 °C sobre lo urbano — porque el píxel MODIS de 1 km promedia el
pequeño núcleo urbano caliente con la vegetación vecina; esa temperatura urbana
extrema **nunca fue captada** por MODIS y ningún modelo la reconstruye a partir
de predictores. Productos defendibles: (i) SUHI día Landsat 30 m (serie
multidecadal) y (ii) SUHI día/noche MODIS nativo 1 km — el aporte único de MODIS
es la fase NOCTURNA, no un día descalado. El módulo queda disponible por si se
aplica a ciudades con núcleo urbano de varios km, donde el píxel MODIS sí
resuelve superficie urbana.

## 11. Contextualización climática y drivers

### 11.1. Eventos climáticos / naturales

Para separar la señal urbana de la variabilidad climática, la serie SUHI se
superpone con eventos naturales documentados (`config.CLIMATE_EVENTS`):

- **ENSO** (El Niño / La Niña) según el índice **ONI de NOAA CPC** (umbral
  ±0.5 °C, ≥ 5 trimestres consecutivos), eventos moderados o mayores; bandas
  verticales (rojo El Niño, azul La Niña; opacidad ∝ intensidad ONI).
- **Sequías amazónicas extremas** (2005, 2010, 2016, 2023–24) e **inundaciones
  récord** (2012, 2015, 2021), marcadas con símbolos (▼/▲); fuentes: Marengo,
  Lewis, Espinoza et al.; SENAMHI Perú.
- **Forzamiento volcánico**: erupción del **Pinatubo** (jun 1991), cuyo aerosol
  estratosférico enfrió la superficie en 1991–1993 (★).

Además se calcula una **composición por fase ENSO**: LST del bosque de
referencia y SUHI A medias en años El Niño vs Neutral vs La Niña (solo años
publicables).

**Análisis estadístico ENSO (`build_enso_stats.py`).** Pruebas de significancia
robustas a *n* pequeño y a la heterogeneidad entre ciudades:

1. **Agrupación por anomalías:** cada valor se convierte en anomalía respecto de
   la mediana de su ciudad (años publicables), para agrupar las 15 ciudades
   removiendo el efecto de nivel.
2. **Diferencia entre fases:** **Kruskal-Wallis** sobre las tres fases y
   **Mann-Whitney** para El Niño vs La Niña; se reporta H, p y medianas por fase.
3. **Relación con la intensidad:** **correlación de Spearman** de la anomalía
   frente al ONI (proxy anual), con ρ y p.
4. **Tendencia:** independiente del ENSO, **Mann-Kendall + pendiente de Sen**
   sobre años publicables (`analisis_historico.py`).

Lectura esperada: el ENSO/sequía (fase cálida) **eleva la LST del bosque de
referencia** (el bioma entero se calienta), efecto más fuerte y significativo
sobre la referencia natural que sobre el contraste SUHI; por eso se analizan por
separado numerador (impermeable) y denominador (bosque). Salidas:
`enso_stats.json`, `fig7_enso.png`.

### 11.2. Drivers del SUHI (`build_drivers.py`)

Objetivo: identificar qué variable está directamente relacionada con el aumento
anual del SUHI, separando **urbanización** (expansión impermeable) de **clima**
(temperatura del bosque). Variables por año: `area_imperm_ha` (proxy de
expansión), `ref_bosque_LST` (proxy climático), `anio`. Respuesta =
`SUHI_A_expansion`.

1. **Por ciudad** — Spearman de SUHI frente a cada driver; Mann-Kendall del área
   impermeable y del SUHI vs año.
2. **Global** — anomalías por ciudad (elimina niveles) + **regresión múltiple
   estandarizada** `SUHI ~ area_impermeable + LST_bosque` (β comparables) y
   correlaciones simples, para atribuir la variación a expansión vs clima.

Lectura esperada (coherente con §11.1): el driver directo del aumento del SUHI
debe ser la **expansión de la superficie impermeable** (β del área >> β del
bosque). Salidas: `drivers_stats.json`, `fig9_drivers.png`.

## 12. Descarga de productos (sin Google Drive)

Cada producto se recorta al `AOI_fijo` en la nube y se descarga con
`getDownloadURL` (GeoTIFF), teselando automáticamente si excede el presupuesto
de bytes y mosaiqueando localmente con rasterio. Salida en el EPSG UTM local
(Iquitos: `EPSG:32718`), nodata explícito. Los tamaños son pequeños (LST 30 m ≈
7 MB) porque el recorte al AOI se hace en la nube antes de bajar. No se usa
Google Drive ni `Export.image.toDrive`.

## 13. Consideraciones amazónicas adicionales

- **Nubosidad:** cobertura nubosa típica de 60–85 % del tiempo; es común obtener
  solo 5–10 escenas Landsat útiles por año y ciudad. El compuesto anual (§8.1) y
  el control por cobertura válida (§7) son la respuesta metodológica.
- **Paisajes ribereños:** los grandes ríos y cochas actúan como sumideros
  térmicos; antes del cálculo SUHI se excluyen cauces, cochas y una franja
  ribereña mediante máscara de agua + erosión morfológica, para eliminar píxeles
  mixtos agua-tierra.
- **Minería y disturbio periurbano:** enclaves de superficie expuesta (arena,
  roca) pueden superar la LST urbana; se excluyen de las máscaras urbana y de
  referencia.
- **Interpretación:** parte del contraste bosque–urbano es intrínseco al cambio
  de uso del suelo y no mitigable sin reforestación; no debe leerse todo el
  valor como efecto antropogénico gestionable.

## 14. Alcance: productos generados y exclusiones

**Productos generados (por ciudad y año):**

| # | Producto | Resolución | Contenido |
|---|---|---|---|
| P1 | LST Landsat anual | 30 m | mediana, p90, count; día |
| P2 | LST MODIS anual | 1 km | día, noche, amplitud (2000+); Terra/Aqua por hora |
| P3 | Compuesto óptico | 10–30 m | RGB, falso color, NDVI/NDBI/NDWI |
| P4 | Dynamic World anual | 10 m | 9 probabilidades + label; máscaras (2016+) |
| P5 | Máscaras | 10–30 m | impermeable_t, urbano_t, urbano_max, bosque_ref |
| P6 | SUHI **día y noche** | 30 m – 1 km | métodos A/C/D + anomalía continua, por fase y sensor |
| P7 | UTFVI **día y noche** | 30 m – 1 km | continuo + 6 clases (noche con agua separada) |
| P8 | Series y tendencias | tabla | Mann-Kendall + Sen, ENSO, drivers, ciclo día/noche |
| P9 | Reporte | json/csv/md/pdf | trazabilidad, calidad, figuras |
| P10 | LST VIIRS anual | 1 km | día y noche (2012+); corroboración de MODIS |
| P11 | LST nocturna fina | 70–90 m | ECOSTRESS (2018+) y ASTER climatológico (2000+), vía LP DAAC |

**Fuera de alcance (componentes de IA y afines):** downscaling LST con
XGBoost, reconstrucción de huecos ECOSTRESS con CatBoost/TDI, interpretabilidad
SHAP, Índice de Vulnerabilidad al Calor con datos sociales, y clasificación LCZ
reentrenada. El método B (gaussiano) no es nativo de GEE (§5). El resto de
productos observacionales se genera íntegramente en GEE, con la excepción
justificada de ECOSTRESS/ASTER, que se descargan de LP DAAC y se procesan
localmente con las mismas máscaras y reglas (§10).

## 15. Caso piloto: Iquitos

Ciudad Nivel 1 (Loreto, selva baja), registro Landsat más completo de la
Amazonía peruana. AOI de `…\interim\iquitos\aoi_fijo.gpkg` (UTM 18S, ~40×40 km).
Serie procesada: **1985–2025** (41 años, desde el inicio del registro térmico
Landsat 5), con máscara urbana de Dynamic World (2016+) y MapBiomas Perú C3
(1985–2015). El histórico L5/L7 se activa con `INCLUDE_HISTORIC_L57 = True` en
`config.py` (`HISTORIC_YEAR_START = 1985`). El análisis de tendencias
(`analisis_historico.py`) usa Mann-Kendall + pendiente de Sen sobre años
publicables, con contextualización por eventos climáticos (§11).

## 16. Referencias

- Ángeles Suazo, J. M. et al. (2019). Estimación de Isla de Calor Urbana
  Superficial en el Área Metropolitana de Iquitos/Perú. *Anuário do Instituto de
  Geociências*, 42(1), 135–145.
- Brown, C. F. et al. (2022). Dynamic World, near real-time global 10 m land use
  land cover mapping. *Scientific Data*, 9, 251.
- Chakraborty, T. & Lee, X. (2019). A simplified urban-extent algorithm to
  characterize surface urban heat islands on a global scale. *Int. J. Appl.
  Earth Obs. Geoinf.*, 74, 269–280.
- Flores R., J. L., Pereira Filho, A. J. & Karam, H. A. (2016). Estimation of
  long term low resolution surface urban heat island intensities for tropical
  cities using MODIS remote sensing data. *Urban Climate*, 17, 32–66.
- Imhoff, M. L. et al. (2010). Remote sensing of the urban heat island effect
  across biomes in the continental USA. *RSE*, 114(3), 504–513.
- INEI (2026). Censos Nacionales 2025: XIII de Población, VIII de Vivienda y
  IV de Comunidades Indígenas — primeros resultados. Instituto Nacional de
  Estadística e Informática. <https://censos2025.inei.gob.pe/>.
- INEI (2018). Censos Nacionales 2017: XII de Población y VII de Vivienda —
  resultados definitivos. Instituto Nacional de Estadística e Informática.
- Lefevre, A. et al. (2025). Urban heat island in the tropics: A review of
  advances, challenges, and future directions. *City and Environment
  Interactions*, 28, 100265.
- Liu, L. & Zhang, Y. (2011). Urban heat island analysis using the Landsat TM
  data and ASTER data: A case study in Hong Kong. *Remote Sensing*, 3(7),
  1535–1552.
- Malakar, N. K. et al. (2018). An operational land surface temperature product
  for Landsat thermal data. *IEEE TGRS*, 56(10), 5717–5735.
- MapBiomas Perú (2025). Colección 3 de mapas anuales de cobertura y uso del
  suelo, 1985–2024, 30 m.
- NASA ARSET (2022). Satellite Remote Sensing for Measuring Urban Heat Islands
  and Constructing Heat Vulnerability Indices. NASA Applied Remote Sensing
  Training Program.
- Oke, T. R., Mills, G., Christen, A. & Voogt, J. A. (2017). *Urban Climates*.
  Cambridge University Press.
- Schwarz, N., Lautenbach, S. & Seppelt, R. (2011). Exploring indicators for
  quantifying surface urban heat islands of European cities with MODIS LST.
  *RSE*, 115, 3175–3186.
- Stewart, I. D. & Oke, T. R. (2012). Local Climate Zones for urban temperature
  studies. *BAMS*, 93, 1879–1900.
- Streutker, D. R. (2003). Satellite-measured growth of the urban heat island of
  Houston, Texas. *RSE*, 85, 282–289.
- USGS (2024). Landsat Collection 2 Level-2 Science Product Guide.
- Voogt, J. A. & Oke, T. R. (2003). Thermal remote sensing of urban climates.
  *RSE*, 86(3), 370–384.
- Yao, R. et al. (2018). The influence of different data and method on
  estimating the surface urban heat island intensity. *Ecological Indicators*,
  89, 45–55.
- Zhang, Y. et al. (2006). Land surface temperature retrieval from CBERS-02
  IRMSS thermal infrared data and its applications in quantitative analysis of
  urban heat island effect. *Journal of Remote Sensing*, 10(5), 789–797.
- Zhao, L., Fan, X. & Hong, T. (2025). Urban Heat Island Effect: Remote Sensing
  Monitoring and Assessment. *Atmosphere*, 16(7), 791.
- Zhou, D. et al. (2019). Satellite remote sensing of surface urban heat
  islands: Progress, challenges, and perspectives. *Remote Sensing*, 11(1), 48.
