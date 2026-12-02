# Qué es una «ciudad amazónica»: propuesta de definición operativa

**Estado:** la definición está **fijada y ejecutada** (§6), con fuentes oficiales y
script reproducible: [build_universo_ciudades.py](build_universo_ciudades.py).
Lo que queda abierto es una decisión tuya, en §5.4. Ningún resultado térmico
publicado cambia por esto.
**Fecha:** 17 de noviembre de 2026.
**Motivo:** el criterio C1 vigente («Selva Baja <400 m o Selva Alta 400–1000 m que
drena a la cuenca amazónica, con bosque amazónico como cobertura dominante en el
buffer de 10 km») mezcla tres familias de criterios en una línea, no cita ninguna
fuente, y no está acompañado de la lista de candidatas descartadas. Es la pregunta
más fácil de hacer en revisión y ahora mismo no tiene respuesta documentada.

---

## 1. El problema, en concreto

Tres cosas que no se sostienen tal como están:

1. **C1 no es reproducible.** «Bosque amazónico como cobertura dominante» no tiene
   umbral, y «Selva Baja / Selva Alta» remite a una clasificación que no se cita.
   Dos personas aplicando C1 no obtienen el mismo conjunto.
2. **C3 se declara y no se ejecuta.** El criterio de mancha impermeable contigua
   ≥ 1 km² nunca se calculó sobre un universo de candidatas; solo sobre las quince
   ya elegidas. Es lo que probablemente excluye a Nauta, Requena, Caballococha o
   Atalaya, pero eso es una conjetura, no un resultado.
3. **No existe lista de exclusión.** Un `grep` del repositorio no encuentra ni una
   mención de Juanjuí, Pichanaqui, Contamana, Soritor, Atalaya, Oxapampa, Nauta,
   Requena, Aguaytía ni Caballococha. Juanjuí y Pichanaqui son estrictamente
   amazónicas y del mismo tamaño que Nueva Cajamarca, Satipo, Rioja o Tocache, que
   sí están dentro. Por población no hay nada que las distinga.

4. **Una de las quince incumple C1 y está contada como si lo cumpliera.** La
   Merced tiene una elevación mediana de AOI de **1 464 m**, por encima del techo
   de 1 000 m del propio C1, y figura entre las doce «que cumplen estrictamente
   C1». Chachapoyas está excluida por lo mismo. El detalle, y la propuesta para
   resolverlo, en §3.1.

Y una quinta, que descubrí comprobando este punto y ya está corregida: el
manuscrito citaba **MapBiomas Amazonía (RAISG)** cuando `config.py` usa
`projects/mapbiomas-public/assets/peru/collection4`, que es **MapBiomas Perú**, el
producto nacional. La diferencia es justamente la que importa aquí: el producto
nacional no impone ningún límite amazónico, y por eso Chachapoyas y Jaén pudieron
procesarse sin que nada se quejara. Si se hubiera usado el producto de la Amazonía,
el límite de RAISG habría recortado el universo por sí solo.

---

## 2. Qué ofrece la literatura: cuatro familias de criterios

No existe una definición única y canónica de «Amazonía», y eso **no** es una
debilidad que haya que esconder: es un hecho declarado por las propias fuentes de
referencia, que publican límites alternativos a propósito.

### 2.1 Hidrográfico — la cuenca

El criterio más antiguo y el más fácil de calcular: pertenecer a la cuenca de
drenaje del Amazonas. **Eva y Huber (2005)**, el informe que el Tratado de
Cooperación Amazónica encargó al Joint Research Centre de la Comisión Europea, lo
toma como una de sus dos bases y lo combina con el biogeográfico.

Para el Perú tiene un defecto fatal en nuestro caso: **la cuenca amazónica peruana
incluye los Andes enteros**, puna y nevados incluidos, porque el Marañón y el
Huallaga nacen allí. Jaén, Bagua Grande y Chachapoyas están **dentro** de la cuenca
amazónica. Usado solo, este criterio no excluye a ninguno de nuestros tres
controles negativos. Sirve como condición necesaria, nunca como suficiente.

**Dentro del criterio hidrográfico, la fuente a usar es Venticinque et al. (2021)**,
*Pan-Amazon Basins*, y no HydroSHEDS genérico. Es la actualización del marco de
Venticinque et al. (2016) y aporta tres cosas que nos sirven: está construida
sobre el **MERIT DEM** (Yamazaki et al., 2019), que mejora la delineación donde el
terreno es muy plano o se inunda —es decir, en toda la llanura de Loreto y Ucayali—;
da **doce niveles anidados** (BL1–BL12, frente a siete en la versión de 2016), con
142 572 cuencas en el nivel más fino; y cubre el bioma amazónico entero más
Orinoco, Guayanas, Tocantins y las cuencas costeras.

Esa última parte es también su límite para nuestro propósito: **su extensión es más
amplia que la Amazonía**, porque su objetivo es la conservación de ecosistemas
acuáticos a escala panamazónica, no delimitar la Amazonía. Es una **partición
hidrográfica**, no una delimitación regional.

Y por eso mismo nos resuelve un problema estadístico que no tiene nada que ver con
la selección de ciudades. Los niveles anidados dan una **unidad espacial citable
para agregar**, y nuestras quince ciudades **no son quince puntos independientes**:
Moyobamba, Rioja, Nueva Cajamarca y Tarapoto están las cuatro en el sistema
Mayo-Huallaga, y Jaén y Bagua Grande comparten el Marañón medio. El artículo
calcula una correlación entre ciudades de las pendientes de Sen con **n = 15** y
aplica Benjamini-Hochberg **sobre quince pruebas**: las dos cosas suponen
independencia que la geografía no concede. Asignar a cada ciudad su código de
cuenca en un nivel intermedio (BL6–BL8, por determinar) permite declarar el **n
efectivo**, o agrupar por cuenca, en lugar de suponerlo. No he comprobado cuánto
cambia; sí que el supuesto está ahí sin declararse.

**Las dos, no una.** Venticinque et al. (2021) y Eva y Huber (2005) no compiten:
contestan preguntas distintas. «¿En qué cuenca está esta ciudad, y con qué otras la
comparte?» la contesta Venticinque, mejor que nadie y con doce niveles. «¿Es este
lugar Amazonía, y es núcleo o periferia?» la contesta Eva y Huber, y Venticinque no
la contesta en absoluto —de hecho su extensión incluye el Orinoco y las Guayanas—.
Sustituir una por la otra deja un hueco en cualquiera de los dos sentidos.

### 2.2 Biogeográfico y ecológico — el bioma y la ecorregión

El que más se ajusta a lo que el SUHI realmente mide, porque nuestro estimador
depende de que exista **bosque húmedo tropical** como referencia.

- **Eva y Huber (2005)** definen una **Amazonía *sensu stricto*** —el núcleo—
  limitada al norte por la divisoria de la cuenca, **al oeste por la curva de nivel
  de 700 m**, y al sur y sureste por el bioma de selva húmeda de tierras bajas tal
  como era antes de su explotación. Alrededor sitúan cuatro subregiones
  periféricas, una de ellas **«Andes»**. Esta estructura núcleo + periferia es,
  para nuestro problema, el hallazgo más útil de toda la búsqueda: da una forma
  citable de conservar las ciudades de Selva Alta **declarándolas periferia** en
  lugar de fundirlas con las de tierra baja.
- **RAISG** no usa un criterio único, sino uno distinto por país: límites del bioma
  en Colombia y Venezuela, **la cuenca en Ecuador, Perú y Bolivia**, y la Amazonía
  legal en Brasil. En su ampliación de 2017 añadió 622 334 km² e incorporó puna,
  páramo, bosque andino y **bosque seco interandino**. Es decir: bajo el límite
  RAISG, Jaén y Bagua Grande **sí** son amazónicas. Eso no invalida nuestro
  tratamiento como control negativo, pero obliga a decir con qué definición se
  trabaja, porque con otra la respuesta cambia.
- **Olson et al. (2001)** y su actualización **Dinerstein et al. (2017)** dan el
  corte más limpio y, encima, está disponible como ráster global. Las ecorregiones
  relevantes son *Southwest Amazon moist forests*, *Ucayali moist forests*, *Napo
  moist forests* e *Iquitos várzea* (bioma de bosque húmedo tropical), frente a
  **Marañón dry forests**, que pertenece al bioma de **bosque seco** tropical, y a
  *Peruvian Yungas*, que es bosque húmedo pero de ladera andina y que las propias
  fuentes describen como **zona de transición** con las dos primeras.

El bioma de la ecorregión separa exactamente lo que necesitamos separar: Jaén y
Bagua Grande caen en bosque **seco**, no húmedo, y por eso su referencia natural no
es bosque y su SUHI se desploma. Deja de ser una rareza y pasa a ser una
consecuencia esperada.

### 2.3 Climático — Köppen-Geiger

El criterio que cierra el argumento físico, porque el SUHI es una medida térmica y
el régimen de lluvia y temperatura es lo que determina si existe bosque húmedo.

La clasificación de **Köppen-Geiger** exige, para el grupo A (tropical), que el mes
más frío tenga una media **≥ 18 °C**, y subdivide por la precipitación del mes más
seco: **Af** si ≥ 60 mm, **Am** si está por debajo pero ≥ 100 − P/25 (con P la
precipitación anual en mm), y **Aw/As** por debajo de eso. El grupo **B** (árido)
se asigna cuando la precipitación anual queda bajo un umbral que depende de la
temperatura media y del reparto estacional.

**Beck et al. (2018)** publican el mapa Köppen-Geiger global **a 1 km**, derivado de
un conjunto de cuatro climatologías corregidas topográficamente, con mapas de
confianza asociados, en GeoTIFF y de acceso libre. Es exactamente la resolución que
nuestros AOI necesitan, y además es contemporáneo de la serie.

**Hipótesis —y hay que calcularla, no darla por buena—:** un filtro de «grupo A,
subtipo Af o Am» debería excluir los tres controles por tres razones distintas:

| Ciudad | Por qué fallaría | Grupo esperado |
|---|---|---|
| Chachapoyas (2 444 m) | mes más frío por debajo de 18 °C | C (templado de altura) |
| Jaén | precipitación anual insuficiente para su temperatura | B (semiárido) |
| Bagua Grande | ídem, más acusado | B (semiárido) |

Si eso se confirma, es un resultado publicable por sí mismo: **el criterio
climático reproduce, sin verlo, el mismo corte que hizo el estimador térmico**. El
control negativo dejaría de ser una elección del autor y pasaría a ser una
predicción verificada.

### 2.4 Político-administrativo — descartar como definición

Existe una «Amazonía legal» peruana de uso tributario y administrativo. Es
deliberadamente amplia y no tiene contenido ecológico ni climático. **Propongo
mencionarla solo para excluirla explícitamente**, porque es lo que haría un lector
que conozca el país.

### 2.5 Y la otra mitad del término: qué es «ciudad»

El informe actual usa la aglomeración urbana contigua del Censo 2017 del INEI con
umbral de 20 000 habitantes. Es defendible, pero es **nacional**, y un revisor
internacional pedirá comparabilidad.

El estándar existe: el **Grado de Urbanización (DEGURBA)**, desarrollado por la
Comisión Europea, FAO, ONU-Hábitat, OCDE y Banco Mundial, y **avalado por la
Comisión de Estadística de la ONU en marzo de 2020**. Clasifica celdas de 1 km²
por densidad, contigüidad y población total: un **centro urbano** es un conglomerado
contiguo de celdas con **≥ 1 500 hab/km²** y **≥ 50 000 habitantes** en total.
Sus implementaciones globales son GHS-SMOD y la GHS-UCDB.

Aquí hay un conflicto que conviene ver antes de que lo vea un revisor: con el
umbral de 50 000 del centro urbano DEGURBA, **nueve de nuestras quince no serían
«ciudad»**, sino *town* o *semi-dense area*. Mi recomendación no es adoptar
DEGURBA como filtro —nos quedaríamos sin estudio— sino **reportar la clase DEGURBA
de cada asentamiento junto a su población censal**, y decir que el estudio cubre
«ciudades y pueblos» en terminología DEGURBA. Es más honesto y además es el
argumento: estas son precisamente las ciudades intermedias y pequeñas que la
literatura de islas de calor no ha mirado.

Para el encuadre temático, **Browder y Godfrey (1997)** es la referencia obligada
sobre urbanización amazónica —proponen el modelo de «urbanización
desarticulada»— y una de las fuentes consultadas clasifica por tamaño con un corte
en 20 000 habitantes entre ciudad pequeña y mediana, que respalda nuestro umbral
C2.

---

## 3. Propuesta

Una definición de **cuatro filtros, en cascada y todos computables**, cada uno con
su fuente y su umbral explícito. Cada candidata recibe un sello por filtro, y la
tabla completa —incluidas las rechazadas— se publica.

| # | Filtro | Umbral | Fuente | Dato |
|---|---|---|---|---|
| **A1** | Cuenca | el AOI drena al Amazonas, con su código de cuenca anidado registrado | Eva y Huber 2005; Venticinque et al. 2021 | Pan-Amazon Basins (MERIT DEM) |
| **A2** | Bioma de la ecorregión | *Tropical & Subtropical Moist Broadleaf Forests* en ≥ 50 % del buffer de 10 km | Olson et al. 2001; Dinerstein et al. 2017 | RESOLVE Ecoregions 2017 |
| **A3** | Clima | Köppen grupo **A**, subtipo **Af** o **Am**, con confianza declarada | Köppen-Geiger; Beck et al. 2018 | mapa a 1 km |
| **A4** | Asentamiento | mancha impermeable contigua ≥ 1 km² **y** población ≥ 20 000 | C2/C3 actuales; DEGURBA 2021 | MapBiomas Perú C4 + censo + GHS-SMOD |

Y **una estratificación**, que es la parte que realmente mejora el artículo:

- **Núcleo** (*Amazonia sensu stricto* de Eva y Huber): pasa A1–A4 **y** está por
  **debajo de 700 m**.
- **Periferia andina** (subregión «Andes» de Eva y Huber): pasa A1–A4 pero está
  **sobre 700 m**.
- **Control negativo**: pasa A1 y A4 pero **falla A2 o A3**. Aquí caen los tres
  actuales, ya no por decisión del autor sino por el criterio.

Esto sustituye la tripartición actual «12 + 2 + 1», que está descrita en prosa, por
una que se deriva de datos y se puede auditar.

### 3.1 La consecuencia incómoda de la cota de 700 m

Eva y Huber ponen el límite occidental del núcleo en **700 m**; el C1 del proyecto
usa 400 m (Selva Baja) y 1 000 m (Selva Alta). No es lo mismo, y con la cota de
700 m **varias ciudades de Selva Alta que hoy se promedian con las de tierra baja
pasan a ser periferia**. Las altitudes medianas de AOI que el proyecto ya tiene
calculadas (`reporte_calidad.json`, campo `elevacion_aoi_mediana_m`) dicen cuáles:

| Ciudad | Elev. mediana AOI (m) | Núcleo (<700 m) | C1 vigente |
|---|---:|:--:|---|
| Iquitos | 103 | sí | Selva Baja |
| Yurimaguas | 150 | sí | Selva Baja |
| Pucallpa | 152 | sí | Selva Baja |
| Puerto Maldonado | 203 | sí | Selva Baja |
| Tarapoto | 516 | sí | Selva Alta |
| Tocache | 532 | sí | Selva Alta |
| Bagua Grande | 808 | **no** | Selva Alta |
| Rioja | 836 | **no** | Selva Alta |
| Nueva Cajamarca | 855 | **no** | Selva Alta |
| Tingo María | 924 | **no** | Selva Alta |
| Moyobamba | 948 | **no** | Selva Alta |
| Satipo | 956 | **no** | Selva Alta |
| Jaén | 1 000 | **no** | Selva Alta (justo en el borde) |
| La Merced | **1 464** | **no** | **fuera de C1** |
| Chachapoyas | 2 444 | **no** | **fuera de C1** |

Dos cosas saltan de aquí, y ninguna estaba vista:

**La Merced incumple el C1 vigente y está contada entre las doce.** Su AOI tiene
una elevación mediana de 1 464 m, por encima del techo de 1 000 m que C1 fija para
Selva Alta. El informe la lista como una de las «12 ciudades amazónicas que cumplen
estrictamente C1». No lo cumple. Chachapoyas está declarada fuera por la misma
razón y La Merced no, con la misma medida y el mismo umbral.

**Y el criterio no dice sobre qué se mide la altitud.** La Merced como núcleo
urbano está en torno a 750 m; su AOI con buffer de 10 km da 1 464 m, porque el
buffer se come la ladera. Jaén sale exactamente en 1 000 m, es decir, justo en el
umbral, donde el redondeo decide. Un criterio altitudinal sin decir si se aplica al
casco urbano, a la mediana del AOI o a la del bosque de referencia **no es un
criterio**, y esta es la discrepancia que lo demuestra: con una elección La Merced
entra y con la otra no.

Propongo medir la altitud sobre el **casco urbano impermeable**, no sobre el AOI,
porque es la superficie cuya temperatura se compara, y declarar aparte la del
bosque de referencia —que es la que ya se usa para corregir los umbrales físicos de
LST, y para eso la mediana del AOI es la correcta.

Con la cota de 700 m aplicada al AOI, el núcleo quedaría en **seis** ciudades
(Iquitos, Yurimaguas, Pucallpa, Puerto Maldonado, Tarapoto, Tocache) y la periferia
andina en seis (Rioja, Nueva Cajamarca, Tingo María, Moyobamba, Satipo, La Merced).
Medido sobre el casco urbano el reparto será otro, y por eso hay que fijar la regla
antes de calcularlo, no después de ver el resultado.

Esto **no** cambia ningún SUHI: cambia qué ciudades entran en qué promedio. Y es
exactamente el tipo de decisión que el artículo ya defiende que hay que declarar
antes de agregar —el mismo argumento de la unidad de análisis, aplicado al eje que
se nos quedó fuera: **el eje biogeográfico**.

### 3.2 Qué hace falta ejecutar

Un script, `build_universo_ciudades.py`, que no toca ningún cálculo existente:

1. Partir de los centros poblados urbanos ≥ 20 000 del censo (todos los del
   dominio, no los quince).
2. Aplicar A1–A4 y registrar el resultado de **cada** filtro por candidata.
3. Escribir `universo_ciudades_criterios.csv` con incluidas y excluidas y el motivo.
4. Asignar núcleo / periferia / control y escribir la tabla del artículo.

Todo está en el catálogo de Earth Engine que ya usamos (HydroSHEDS, RESOLVE
Ecoregions, GHS-SMOD y GHS-POP, MapBiomas Perú C4) salvo el ráster de Köppen de
Beck et al., que se descarga una vez de figshare y se sube como asset. No hace
falta reprocesar ninguna serie térmica.

Coste de la decisión: si alguna candidata **pasa los cuatro filtros**, hay que
elegir entre procesarla o declarar el conjunto como **muestra razonada** en lugar de
censo completo. Lo segundo es legítimo y barato; lo primero es más fuerte. Esa
elección es del autor, no mía.

---

## 4. Referencias

Marcadas según lo que pude comprobar en línea el 17 de noviembre de 2026. Las de
la segunda tabla hay que verificar antes de citarlas en el manuscrito: las conozco
pero no las confirmé en esta sesión, y no voy a dar por buena una cita que no he
visto.

### Comprobadas

Beck, H.E., Zimmermann, N.E., McVicar, T.R., Vergopolan, N., Berg, A., Wood, E.F.
2018. Present and future Köppen-Geiger climate classification maps at 1-km
resolution. *Scientific Data* 5, 180214. https://doi.org/10.1038/sdata.2018.214

Browder, J.O., Godfrey, B.J. 1997. *Rainforest Cities: Urbanization, Development,
and Globalization of the Brazilian Amazon*. Columbia University Press.

Dijkstra, L., Florczyk, A.J., Freire, S., Kemper, T., Melchiorri, M., Pesaresi, M.,
Schiavina, M. 2021. Applying the Degree of Urbanisation to the globe: a new
harmonised definition reveals a different picture of global urbanisation. *Journal
of Urban Economics* 125, 103312.

Eurostat, Comisión Europea, FAO, OCDE, ONU-Hábitat, Banco Mundial 2021. *Applying
the Degree of Urbanisation: a methodological manual to define cities, towns and
rural areas for international comparisons*. Oficina de Publicaciones de la Unión
Europea.

Eva, H.D., Huber, O. (eds.) 2005. *A proposal for defining the geographical
boundaries of Amazonia*. EUR 21808-EN. Joint Research Centre, Comisión Europea.

MapBiomas 2026. Colección 4 de los mapas anuales de cobertura y uso del suelo del
Perú. *MapBiomas Perú*. https://peru.mapbiomas.org

Olson, D.M., Dinerstein, E., Wikramanayake, E.D., et al. 2001. Terrestrial
ecoregions of the world: a new map of life on Earth. *BioScience* 51, 933–938.

RAISG. *Amazonía bajo presión*. Red Amazónica de Información Socioambiental
Georreferenciada. https://www.amazoniasocioambiental.org

Venticinque, E., Forsberg, B., Barthem, R., Petry, P., Hess, L., Mercado, A.,
Cañas, C., Montoya, M., Durigan, C., Goulding, M. 2016. An explicit GIS-based river
basin framework for aquatic ecosystem conservation in the Amazon. *Earth System
Science Data* 8, 651–661. https://doi.org/10.5194/essd-8-651-2016

Venticinque, E., Forsberg, B., Barthem, R., Goulding, M. 2021. *Pan-Amazon Basins:
a spatial framework for the conservation of aquatic ecosystems in the
Amazon-Orinoco-Guianas region*. KNB. https://doi.org/10.5063/BG2MDZ
(Nota: el catálogo de KNB expone también un registro con DOI 10.5063/CF9NHB. La
cita de arriba es la que recomiendan los autores en aguasamazonicas.org; hay que
comprobar en el repositorio cuál es la versión vigente antes de enviar.)

### Por verificar antes de citar

| Referencia | Para qué | Qué hay que confirmar |
|---|---|---|
| Brack Egg, A. 1986. Ecorregiones del Perú | respaldo nacional de A2 | año, publicación y si MINAM la actualizó |
| Pulgar Vidal, J. 1941. Ocho regiones naturales del Perú | origen de «Selva Baja / Selva Alta» | edición citable |
| MINAM. Mapa Nacional de Ecosistemas del Perú | alternativa nacional a A2 | versión vigente y escala |
| Dinerstein, E., et al. 2017 | actualización de Olson | volumen y páginas en *BioScience* |
| Yamazaki, D., et al. 2019 (MERIT DEM) | base topográfica de Venticinque et al. 2021 | volumen y páginas |
| Lehner, B., Grill, G. 2013 | HydroSHEDS, solo si Pan-Amazon Basins no cubre algún AOI | cita correcta del producto |
| Kottek, M., et al. 2006; Peel, M.C., et al. 2007 | umbrales de Köppen | los valores exactos de los umbrales A/B |
| Ley 27037, Amazonía legal del Perú | para excluirla explícitamente | año y vigencia |
| Padoch, C., et al. 2008; Tritsch, I., Le Tourneau, F.-M. 2016 | urbanización amazónica | si siguen siendo la referencia actual |

---

## 5. La definición fijada, y lo que sale al ejecutarla

**Definición.** Es ciudad o pueblo amazónico el centro poblado cuyo punto cae
dentro de una de las dos ecorregiones del **Dominio Amazónico** del mapa oficial
del MINAM: **Bosque Tropical Amazónico** (Selva Baja) o **Selva Alta (Yungas)**.

Es un criterio de **polígono, no de altitud**, y por eso disuelve el problema de
§3.1: un polígono no obliga a decidir si la cota se mide sobre el casco urbano,
sobre la mediana del AOI o sobre el bosque de referencia.

Y la condición de «ciudad o pueblo» no la pone un umbral inventado aquí, sino la
**categoría que el propio IGN asigna** a cada centro poblado: CIUDAD, VILLA o
PUEBLO. El umbral poblacional C2 se sigue reportando aparte.

### 5.1 Las dos fuentes oficiales

| Papel | Fuente | Capa | Detalle |
|---|---|---|---|
| **Filtro** | MINAM, *Ecorregiones del Perú* | `TEM_BIOLO_ECORREGIONES_FINAL` | 11 ecorregiones, EPSG:32718, base biogeográfica de Brack (1976, 1986) |
| **Universo** | IGN, *Centros Poblados* 1:100 000 | `CCPP_IGN100K` | 136 587 puntos, EPSG:4326, con categoría oficial |
| **Cruce** | MINAM-DGOT, *Propuesta Técnica de Límites Amazónicos* | `Limite-Amazonica` | polígono único, 78 234 292 ha |

Las ecorregiones son la misma base biogeográfica que el MINAM declara en la
memoria descriptiva del **Mapa Nacional de Ecosistemas del Perú (2019)**, lo que
encadena la definición a un documento oficial vigente.

**Una fuente descartada, y por qué.** La capa `geonode:centro_poblado` de
`sdmr.inei.gob.pe` trae `POBCENSADA`, que sería ideal, pero solo cubre **5 964
puntos de cinco departamentos andinos** (Apurímac, Ayacucho, Cusco, Huancavelica
y Junín): es un subconjunto, no el padrón nacional, y con ella el universo
saldría truncado sin avisar. El script lo comprueba y aborta si se intenta.
El coste de usar el IGN en su lugar es que **no trae población**; por eso el
universo se define por categoría y el umbral C2 queda como capa aparte.

### 5.2 El universo

Selva Baja ocupa 595 338 km² en 6 polígonos y Selva Alta 208 077 km² en 1.
Dentro caen **31 234 centros poblados**, el 22,9 % del padrón nacional. De ellos,
**821 son ciudad, villa o pueblo**:

| Categoría IGN | Selva Alta | Selva Baja | Total |
|---|---:|---:|---:|
| Ciudad | 39 | 21 | **60** |
| Villa | 17 | 14 | **31** |
| Pueblo | 528 | 202 | **730** |
| **Total** | **584** | **237** | **821** |

Por departamento, las ciudades y pueblos se reparten sobre todo en Huánuco (148),
Cajamarca (105), San Martín (168), Amazonas (81), Loreto (76), Cusco (54) y
Ucayali (29).

La lista completa está en `universo_ciudades_y_pueblos.csv`, y los 31 234 puntos
con su categoría en `universo_ciudades_ecorregion.csv`.

**Comprobación cruzada con el límite amazónico de la DGOT.** De los 20 011 puntos
que caen dentro de ese límite, **18 390 (91,9 %) caen también en las dos
ecorregiones**: las dos fuentes oficiales concuerdan casi por completo en lo que
el límite incluye. Al revés el acuerdo es del 58,9 %, porque la Selva Alta trepa
por la vertiente andina más allá de donde la DGOT corta el «bosque amazónico». La
asimetría es informativa, no un error: dice que **nuestra definición es la más
amplia de las dos**, y conviene declararlo así.

### 5.3 Dónde cae cada una de las quince

De las quince del estudio, **catorce quedan dentro** y una fuera:

| Ciudad | Ecorregión oficial | Veredicto | km al borde |
|---|---|---|---:|
| Iquitos | Bosque Tropical Amazónico | Selva Baja | 147,5 |
| Pucallpa | Bosque Tropical Amazónico | Selva Baja | 71,7 |
| Yurimaguas | Bosque Tropical Amazónico | Selva Baja | 41,7 |
| Tingo María | Selva Alta (Yungas) | Selva Alta | 22,3 |
| Tarapoto | Selva Alta (Yungas) | Selva Alta | 19,9 |
| Chachapoyas | Selva Alta (Yungas) | **Selva Alta** | 19,1 |
| La Merced | Selva Alta (Yungas) | **Selva Alta** | 15,1 |
| Puerto Maldonado | Bosque Tropical Amazónico | Selva Baja | 11,6 |
| **Bagua Grande** | **Bosque Seco Ecuatorial** | **FUERA** | 6,5 |
| **Jaén** | Selva Alta (Yungas) | **Selva Alta** | **6,2** |
| Rioja | Bosque Tropical Amazónico | Selva Baja | 5,8 |
| Satipo | Bosque Tropical Amazónico | Selva Baja | 4,0 |
| Tocache | Bosque Tropical Amazónico | Selva Baja | 2,1 |
| Moyobamba | Bosque Tropical Amazónico | Selva Baja | 1,2 |
| Nueva Cajamarca | Bosque Tropical Amazónico | Selva Baja | 0,7 |

Tres cosas que esto resuelve, y una que abre.

**Resuelve La Merced.** Está en Selva Alta (Yungas), a 15,1 km del borde, sin
discusión. La contradicción de §3.1 —incumplía su propio C1 por altitud y se
contaba dentro— desaparece sola al pasar de una cota a un polígono. Era
exactamente lo que había que ganar con el cambio.

**Corrige la región natural de cinco ciudades.** Rioja, Moyobamba, Nueva
Cajamarca, Satipo y Tocache figuran como **Selva Alta** en la tabla del informe y
el mapa oficial las sitúa en **Bosque Tropical Amazónico (Selva Baja)**. Las cinco
están a menos de 6 km de la costura entre las dos, así que la etiqueta Alta/Baja
no es robusta para ninguna; su pertenencia al dominio amazónico, en cambio, no
está en duda. Conclusión práctica: **sirve para incluir, no para estratificar**.
Si se quiere la partición núcleo/periferia de §3, hay que apoyarla en otra cosa.

**Confirma la exclusión de Bagua Grande**, y por el motivo correcto: Bosque Seco
Ecuatorial. Su SUHI de 2,50 °C deja de ser una rareza y pasa a ser lo que se
espera de una ciudad cuya referencia natural no es bosque húmedo.

### 5.4 Lo que abre, y que tienes que decidir

**Con esta definición, Jaén y Chachapoyas son ciudades amazónicas.** Las dos caen
en Selva Alta (Yungas) según el mapa oficial. Hoy las tratamos como controles
negativos, y el criterio que acabas de fijar dice que no lo son.

No son el mismo caso, y la distancia al borde lo separa:

- **Jaén está a 6,2 km del Bosque Seco Ecuatorial, y Bagua Grande a 6,5 km de la
  Selva Alta.** Es decir: las dos ciudades del valle del Marañón están a la misma
  distancia de la misma frontera, a lado y lado, y el mapa a 1:100 000 las separa
  por un margen que su propia precisión no garantiza. Físicamente se comportan
  igual: son las dos SUHI más bajas de las quince, 0,69 y 2,50 °C. **Tratarlas
  distinto porque una cae 6 km a un lado de una línea sería un artefacto de
  delineación, no un resultado.**
- **Chachapoyas sí está dentro con holgura**, 19,1 km, y su vecina es la Puna, no
  el bosque seco. Pero está a 2 444 m, y es una de las tres que a 1 km se quedan
  sin ninguna celda de bosque de referencia. Su SUHI de 6,69 °C, además, es
  **alta**, no baja: a diferencia de Jaén, Chachapoyas sí se comporta como una
  isla de calor.

Las tres salidas posibles, con lo que cuesta cada una:

1. **Seguir la definición al pie de la letra**: quince ciudades, catorce
   amazónicas, un control negativo (Bagua Grande). Es lo más limpio y lo más
   fácil de defender, pero mete a Jaén en los promedios aunque su referencia sea
   casi bosque seco, y tira el poder de contraste que daban tres controles.
2. **Añadir el filtro climático A3** (Köppen) sobre la definición de ecorregión.
   Es la opción que recomiendo: si Jaén sale grupo B (semiárido) como predije en
   §2.3, quedaría excluido por clima aunque la ecorregión lo incluya, y los dos
   casos del Marañón volverían a tratarse igual, que es lo que exige su física.
   Chachapoyas, a 2 444 m, saldría grupo C y también quedaría fuera. Cuesta una
   capa más y un día de trabajo.
3. **Declarar una zona de transición**: toda ciudad a menos de 10 km del borde de
   su ecorregión se reporta aparte. Es honesto y barato, pero deja la decisión
   abierta en lugar de cerrarla.

### 5.5 Cómo se reproduce

```
python build_universo_ciudades.py \
    --ecorregiones  N53_ECORREGIONES.zip \
    --centros       CCPP_0.zip \
    --limite-amazonico LIMITE-AMAZONICO.zip \
    --salida        <dir>
```

Salidas: `universo_ciudades_ecorregion.csv` (31 234),
`universo_ciudades_y_pueblos.csv` (821), `universo_ciudades_resumen.csv`,
`universo_ciudades_las15.csv`, `universo_ciudades_las15_robustez.csv` y
`fig_universo_ciudades.{png,tif}`.

---

## 6. Lo que esto cambia en el manuscrito de RAET

Nada de los resultados. Sí tres cosas del texto:

1. **§2.1** pasaría de describir el conjunto en prosa a derivarlo de A1–A4 con la
   estratificación núcleo / periferia / control.
2. **Una tabla nueva** con el universo de candidatas y el motivo de exclusión de
   cada una: la respuesta a la pregunta que hoy no tiene respuesta.
3. **El argumento gana un eje.** El artículo sostiene que hay que declarar la unidad
   de análisis antes de agregar, y enumera tres ejes: hora de paso, resolución y
   bloque temporal. El cuarto es el **dominio biogeográfico**, y el propio proyecto
   lo estaba aplicando sin declararlo. Que los controles negativos fallen el filtro
   climático **por tres razones distintas** sería la verificación del eje nuevo.
