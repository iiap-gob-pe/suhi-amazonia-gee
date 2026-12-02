<!--
MANUSCRITO para Revista de Teledeteccion (AET/UPV) - Scopus Q3, sin cargos (APC).
Formato de la plantilla oficial descargada el 2026-11-16:
  https://polipapers.upv.es/index.php/raet/libraryFiles/downloadPublic/400

v5.1 (2026-11-30). Correccion del FILTRO DE ANIOS, sobre el v5.

build_descomposicion_suhi.py, build_drivers_cobertura.py y
analisis_diurno_nocturno.py exigian `flag_calidad == "publicable"` en vez de
`config.FLAGS_UTILES`, que es el filtro que config declara obligatorio para toda
muestra estadistica ("publicable" o "valido"). Un anio `valido` paso los
controles fisicos y de cobertura minima; excluirlo confunde "medido sobre menos
area" con "no medido".

El efecto no era de borde. Dos ciudades desaparecian enteras -Oxapampa tiene 35
anios `valido` y ninguno `publicable`- y en las demas se perdian anios sueltos,
asi que cambia la Tabla 5, la Tabla 6 y el modelo de panel. Lo que cambia de
AFIRMACION, no solo de valor:

  1. El factor de amplificacion ya NO aumenta entre eras. v5 reportaba
     1,40 -> 2,19 (v4) y 1,27 -> 1,76 (v5) y lo presentaba como resultado nuevo;
     con el filtro correcto es 1,65 -> 1,49, y sin las dos ciudades recuperadas
     1,56 -> 1,56. El "aumento" era el efecto de excluir los anios `valido`.
  2. El panel ya no da "veinticinco veces". Con 31 ciudades y 278 observaciones,
     beta_area = 0,105 frente a beta_bosque = 0,264 (R2 = 0,104): el cociente es
     2,5, no 25. La refutacion FUERTE de H1 es la regresion ENTRE ciudades
     (R2 = 0,001), no el panel, que mide otra cosa -anomalias dentro de cada
     ciudad- y explica poco.
  3. El perfil placebo del SUHI incluye ahora un corte aislado en 2007, ademas
     del grupo 2013-2016. Se declara en 3.5 en vez de omitirlo.

v5 (2026-11-27). UN cambio de fondo respecto de v4: el UNIVERSO.

v4 analizaba doce ciudades. Ese doce no procedia de ningun criterio: la serie
homogenea `resumen_anual_mapbiomas.csv` solo existia para las quince ciudades
con las que empezo el estudio, por una lista cableada en
run_todas_ciudades.TODAS. Era deuda de procesamiento presentada como
restriccion metodologica. Generada la serie para las 19 restantes (local, sin
GEE), el universo analizable es de 31 ciudades amazonicas + 3 controles.

Lo que el cambio movio, y por que importa:
  - La refutacion de H1 se REFUERZA: R2 de la expansion 0,090 -> 0,001, con r
    cambiando de signo. El 0,090 de doce ciudades era ruido.
  - El escalon de 2013 en el SUHI se confirma y gana potencia: -0,37 C con
    11/12 y p=0,006 -> -0,41 C con 24/29 y p=5e-4.
  - Y la potencia ganada revelo que el termino FORESTAL tambien da un salto
    "significativo" (p=1,5e-5) que NO es discontinuidad: su perfil placebo es
    ancho (8 de 21 cortes, 2004-2020), firma de tendencia. De ahi el criterio
    nuevo de 2.8: un salto se declara por la ANCHURA del perfil, no por su p.

Tres correcciones de hecho que la pregunta "si el urbano es MapBiomas y el
bosque es DW, son comparables?" saco a la luz:
  a) 2.2 declara ahora la procedencia mixta: numerador MapBiomas anual,
     denominador DW congelado. v4 llamaba a la serie "MapBiomas C4" sin mas.
  b) 2.3 decia que el numerador es el panel fijo. Es falso: la serie publicada
     usa SUHI_A_expansion, el impermeable del ano t. Corregido.
  c) Nueva 3.8 con las tres verificaciones que nunca se habian corrido.

Conservado de v4: el registro cientifico clasico de
TERMINOLOGIA_cientifica_clasica.md, y que ninguna cifra se teclea (salen de
build_cifras_manuscrito.py -> cifras_manuscrito.json, y audita_manuscrito.py
compara el texto contra el JSON).

Lo que v4 declaraba como PENDIENTE queda resuelto: drivers_cobertura.csv se
regenero el 2026-11-27 bajo MapBiomas C4 para las 31 ciudades, de modo que los
R2 de 3.3 ya no mezclan dos colecciones.

--- registro de v4, que sigue valiendo ---

v4 (2026-11-27). Dos cambios respecto de v3:

1. REGISTRO. Convertido a registro cientifico clasico segun
   TERMINOLOGIA_cientifica_clasica.md: titulo y encabezados nominales,
   impersonal con "se", negrita retirada del cuerpo, lexico y calibrado de
   afirmaciones sustituidos.

2. CIFRAS. Todas recalculadas con build_cifras_manuscrito.py sobre los
   productos actuales (serie MapBiomas C4) y leidas de cifras_manuscrito.json.
   Las de v3 se habian teclateado antes de la migracion a la coleccion 4 y
   varias se movieron. La que cambia de CONCLUSION, no solo de valor, es el
   artefacto (i): en los datos actuales la discontinuidad de 2013 NO esta en
   los terminos de nivel y SI esta en el SUHI, que es lo contrario de lo que
   afirmaba v3. Ver 3.5 y 4.3.

PENDIENTE antes de enviar: la serie de cobertura (drivers_cobertura.csv) se
genero el 2026-09-05, antes de la migracion a MapBiomas C4, mientras la serie
de LST ya es C4. Los R2 de 3.3 hay que regenerarlos con la cobertura C4.
-->

# Dependence of the surface urban heat island on the forest reference and on observation scale in thirty-one Peruvian Amazon cities, 1985–2025

# Dependencia de la isla de calor superficial de la referencia forestal y de la escala de observación en treinta y una ciudades de la Amazonía peruana, 1985–2025

**Autores:** [Nombre M. Apellido]¹\*, https://orcid.org/0000-0000-0000-0000

¹ [Programa / Instituto de Investigaciones de la Amazonía Peruana (IIAP), dirección, ciudad, Perú]

\* Autor de correspondencia: [correo]

---

## Highlights

- La SUHI diurna amazónica aumenta +0,44 y +0,77 °C por década según la era instrumental.
- La expansión del área impermeable explica el 0,1 % de la varianza entre ciudades.
- El bosque de referencia también se calienta: la SUHI mide contraste, no calentamiento.
- La referencia forestal debe derivarse del mismo producto y del mismo año que el numerador.
- La discontinuidad instrumental de 2013 está localizada en el término forestal.
- La mediana oculta 4,1 °C de cola cálida dentro de la propia superficie impermeable.

---

## Resumen

La isla de calor superficial urbana (SUHI) está documentada sobre todo en
ciudades templadas y megaciudades; las ciudades amazónicas constituyen un vacío
de régimen y no solo de cobertura geográfica. Se reconstruyó la SUHI diurna y
nocturna de treinta y una ciudades de la Amazonía peruana entre 1985 y 2025 con seis
sensores térmicos (Landsat 30 m, ASTER 90 m, ECOSTRESS 70 m, y MODIS, VIIRS y
Sentinel-3 SLSTR a 1 km), definiendo previamente la unidad de análisis sobre
tres ejes: hora de paso, resolución espacial y tramo temporal de agregación. La
SUHI diurna multianual va de +3,93 a +8,42 °C y aumenta a razón de +0,44 y
+0,77 °C por década según la era instrumental del registro Landsat —L5/L7
(1985–2012) y L8/L9 (2013–2025)—, con tendencia positiva en 27 y 28 de las 30 y
31 ciudades resolubles en cada era. La hipótesis convencionalmente invocada no se
verifica: el crecimiento del área impermeable, de 1,5 a 9,6 veces, explica el
0,1 % de la varianza de la tendencia entre ciudades, y en un modelo de panel de
278 observaciones ciudad-año su coeficiente estandarizado es 0,105 frente a
0,264 del término forestal, con un R² de 0,104 que no permite atribución. Ambas
superficies se calientan de forma acoplada (r = 0,912 y 0,873 dentro de cada
era) y la superficie impermeable amplifica un forzamiento compartido por un
factor de 1,6 a 1,7, de donde se sigue que el bosque usado como control no es
estable y que la SUHI mide contraste y no calentamiento absoluto. Que no sea
estable obliga además a derivar la referencia del mismo producto y del mismo año
que el numerador: una referencia forestal congelada, proyectada hacia atrás sobre
el supuesto de deforestación unidireccional, introduce en el denominador una
tendencia de composición que este trabajo mide y descarta. La definición
explícita de la unidad de análisis permitió identificar tres artefactos que se
interpretaban como señal física; entre ellos, una discontinuidad de +0,90 °C en
el término forestal coincidente con la transición Landsat 7→8, con el mismo
signo en veinticuatro de las treinta ciudades (p = 0,001, prueba de signos) y
concentrada en los cortes adyacentes a esa transición, que se propaga a la SUHI
con signo contrario sin que esta presente un escalón propio. Dentro de la propia superficie impermeable, el
percentil 95 supera a la mediana en 4,1 °C en la ciudad típica y en 9,5 °C en
Iquitos.

**Palabras clave:** isla de calor superficial urbana; temperatura de la
superficie terrestre; referencia forestal; escala de observación;
discontinuidad instrumental; Amazonía.

## Abstract

The surface urban heat island (SUHI) is documented mainly in temperate cities
and megacities; Amazonian cities are a gap in regime, not only in geographic
coverage. Daytime and night-time SUHI was reconstructed for thirty-one Peruvian
Amazon cities between 1985 and 2025 using six thermal sensors (Landsat 30 m,
ASTER 90 m, ECOSTRESS 70 m, and MODIS, VIIRS and Sentinel-3 SLSTR at 1 km),
after defining the unit of analysis along three axes: overpass time, spatial
resolution and temporal aggregation block. Multiannual daytime SUHI ranges from
+3.93 to +8.42 °C and increases at +0.44 and +0.77 °C per decade depending on
the instrumental era of the Landsat record — L5/L7 (1985–2012) and L8/L9
(2013–2025) — with positive trends in 27 and 28 of the 30 and 31 cities
resolvable in each era. The conventionally invoked hypothesis is not verified:
impervious-area growth, ranging from 1.5 to 9.6 times, explains 0.1 % of the
between-city variance in trend, and in a panel model of 278 city-year
observations its standardised coefficient is 0.105 against 0.264 for the forest
term, with an R² of 0.104 that does not support attribution. Both surfaces warm
in a coupled manner (r = 0.912 and 0.873 within each era) and the impervious
surface amplifies a shared forcing by a factor of 1.6 to 1.7, from which it
follows that the forest used as a control is not stable and that SUHI measures
contrast rather than absolute warming. Because it is not stable, the reference
must be derived from the same product and the same year as the numerator: a
frozen forest reference projected backwards on the assumption of unidirectional
deforestation introduces a compositional trend into the denominator, which this
work measures and discards. Explicit definition of the unit of
analysis allowed three artefacts previously interpreted as physical signal to be
identified; among them, a +0.90 °C discontinuity in the forest term coincident
with the Landsat 7→8 transition, sharing sign in twenty-four of the thirty
cities (p = 0.001, sign test) and concentrated at the cut years adjacent to that
transition, which propagates into SUHI with the opposite sign without SUHI
itself showing a step. Within the
impervious surface itself, the 95th percentile exceeds the median by 4.1 °C in
the typical city and by 9.5 °C in Iquitos.

**Keywords:** surface urban heat island; land surface temperature; forest
reference; observation scale; instrumental discontinuity; Amazon.

---

**To cite this article:** [Apellido, N.M.] 20xx. Dependence of the surface urban
heat island on the forest reference and on observation scale in thirty-one
Peruvian Amazon cities, 1985–2025. *Revista de Teledetección*, xx, epaperID.
https://doi.org/10.4995/raet.20xx.xxxx

---

## 1. Introducción

La isla de calor urbana es uno de los efectos ambientales más consistentes de la
urbanización (Oke, 1982), y su versión superficial —la SUHI, medida por
teledetección térmica— se ha consolidado como indicador de referencia por su
cobertura global y su trazabilidad (Voogt y Oke, 2003; Weng, 2009). La revisión
de Zhou et al. (2019) sobre cuatro décadas de literatura indica que el esfuerzo
se concentra en China, en verano y de día, y que Landsat y MODIS sustentan cerca
del 78 % de las publicaciones. Las ciudades intermedias tropicales, y en
particular las amazónicas, están escasamente representadas.

Ese vacío no es solo geográfico, sino de régimen. El contraste entre una
superficie impermeable y un dosel amazónico con evapotranspiración próxima a la
saturación es el más extremo que puede darse, y produce magnitudes sin
equivalente templado: en este trabajo, hasta +8,36 °C en Pucallpa. El mismo
régimen convierte al bosque circundante en una referencia aparentemente ideal
—extensa, homogénea y estable—, y es esa estabilidad la que aquí se somete a
contraste. Mildrexler et al. (2011) mostraron que solo los bosques mantienen un
acoplamiento fuerte entre temperatura de superficie y temperatura del aire, y
Alkama y Cescatti (2016) que los cambios de cobertura forestal generan un
forzamiento biofísico propio; ambos resultados implican que un bosque de
referencia no constituye un termómetro invariante.

### 1.1. Objetivos

1. Cuantificar el cambio de la SUHI de estas ciudades a lo largo de cuatro
   décadas.
2. Contrastar la hipótesis de que ese cambio responde a la expansión urbana.
3. Caracterizar, en su defecto, los términos del indicador que sí lo explican.

### 1.2. Justificación de la definición previa de la unidad de análisis

Una tendencia del orden de +0,6 °C/década sobre un indicador cuyo ruido
interanual es de 1,07 °C solo es interpretable si antes se establece a qué
escala temporal el indicador es detectable y se comprueba que la serie no
incorpora discontinuidades instrumentales. Las comparaciones entre sensores
agravan el problema: Peng et al. (2012) y Schwarz et al. (2011) documentan que la
magnitud de la SUHI depende de la definición de las máscaras y de la resolución,
y Chakraborty y Lee (2019) que depende del algoritmo de delimitación urbana.
Ninguna de esas sensibilidades constituye un detalle de implementación:
determina la magnitud medida.

Se sostiene aquí, y se documenta con tres casos, que definir la unidad de
análisis no es un preámbulo metodológico sino una condición de validez. Al
hacerlo de forma explícita se identificaron tres reglas declaradas en el
protocolo y ausentes del código, cuyos efectos se venían interpretando como
propiedades del fenómeno.

---

## 2. Materiales y métodos

### 2.1. Área de estudio y universo

El universo lo constituyen las ciudades amazónicas peruanas según la definición
adoptada en este trabajo: localidades situadas en la región natural Selva
(clasificación GEOPERÚ) y con categoría urbana reconocida por el Instituto
Geográfico Nacional. De ese universo, treinta y una disponen de la serie
homogénea 1985–2025 que exige el análisis de tendencia y constituyen la muestra
analizada, repartidas en cuatro subregiones: llanura amazónica (Iquitos,
Pucallpa, Yurimaguas, Nauta, Requena, Contamana, Atalaya, Aguaytía), selva sur
(Puerto Maldonado, Quillabamba, Pichari), selva alta norte (Tarapoto, Moyobamba,
Rioja, Nueva Cajamarca, Tocache, Lamas, Juanjuí, Bellavista, Soritor, Segunda
Jerusalén) y selva alta central (Tingo María, Satipo, La Merced, San Ramón,
Pichanaqui, Oxapampa, Villa Rica, Mazamari, Pangoa, Aucayacu). La muestra abarca
desde aglomeraciones de más de 200 000 habitantes hasta localidades de poco más
de 10 000, que es el límite inferior del criterio poblacional.

Un análisis de este trabajo no alcanza a las treinta y una, y la razón no es la
disponibilidad del dato sino la resolución. La serie térmica de MODIS a 1 km se
reconstruyó para las treinta y cuatro localidades procesadas, pero la SUHI a esa
resolución exige que el dominio impermeable y el forestal conserven cada uno un
número suficiente de celdas de 1 km, y eso depende del tamaño de la mancha
urbana y de la geometría de la referencia. Seis localidades no conservan ninguna
celda en uno de los dos dominios y quedan declaradas no resolubles a 1 km; otras
trece conservan entre una y nueve, por debajo del mínimo exigido para estimar
una mediana zonal. La comparación pareada Landsat–MODIS de la sección 3.1 se
calcula por tanto sobre las diez ciudades que resuelven ambas series a su
resolución nativa, y es una restricción física del indicador a 1 km, no una
laguna de descarga.

Esa distinción tiene una consecuencia práctica que conviene declarar: el
subconjunto de diez ciudades no es una muestra aleatoria del universo, sino el
de manchas urbanas grandes con referencia forestal extensa, de modo que las
cifras de ruido de la sección 3.1 describen ese subconjunto y su extrapolación
al resto es un supuesto.

La serie de las secciones 3.7 y de la Tabla 8, que contrasta cuatro sensores
nocturnos, se calcula sobre las ciudades con productos de ASTER, ECOSTRESS y
VIIRS, que son doce; esos tres productos no están descargados para las
diecinueve ciudades incorporadas. Es una laguna de descarga, declarada aquí y no
resuelta, y no afecta a ninguna cifra diurna.

Tres localidades que el procesamiento cubre quedan fuera del universo por no
cumplir el criterio de región natural —Chachapoyas, andina, a 2 444 m; Bagua
Grande y Jaén, valles secos interandinos—. Su referencia natural no es bosque
húmedo, de manera que su SUHI mide el contraste frente a otro bioma y no es la
misma magnitud: no entran en ninguna cifra, tabla ni figura de este trabajo. La
delimitación del universo se argumenta en el material suplementario.

### 2.2. Sensores y procesamiento

El procesamiento se ejecutó en Google Earth Engine (Gorelick et al., 2017), con
la LST de Landsat derivada según Ermida et al. (2020). Las descargas dirigidas
de ECOSTRESS (Fisher et al., 2020) y ASTER se obtuvieron de NASA LP DAAC, y
Sentinel-3 SLSTR L2 LST del Copernicus Data Space Ecosystem (ESA, 2026). Las
máscaras de cobertura provienen de Dynamic World (Brown et al., 2022) para la
década reciente y de la colección 4 de MapBiomas Perú para la serie larga
(MapBiomas, 2026).

Los dos términos de la ecuación (1) proceden del mismo producto y del mismo
año, y esa simetría es deliberada. El numerador —superficie impermeable— es la
clase 24 de MapBiomas colección 4 resuelta año a año a 30 m, y el denominador
—bosque de referencia— son las clases 3 y 6 de esa misma colección, tierra firme
e inundable, en el año que se está midiendo. La geometría del dominio de
referencia sí es fija, porque define qué entorno es comparable con la ciudad y
no debe moverse con la cobertura: banda altitudinal de ±150 m respecto de la
elevación mediana del dominio urbano, pendiente inferior a 15° sobre el modelo
de elevación Copernicus GLO-30, y exclusión del anillo de transición de 500 m
que rodea la envolvente urbana máxima. Dentro de ese dominio, cada año aporta
los píxeles que ese año eran bosque.

La alternativa —un compuesto de bosque de una década aplicado congelado a toda
la serie— se descartó tras medirla. Descansa sobre el supuesto de que un píxel
de bosque estable en la década reciente fue bosque en las anteriores, y ese
supuesto es falso en los dos sentidos: en la llanura la referencia congelada
incluye terreno deforestado después, y en la selva alta incluye terreno que era
mosaico agropecuario y se regeneró. La sección 3.8 reporta el contraste entre
ambas definiciones y el de dos variantes intermedias.

Se emplearon seis sensores térmicos que, en conjunto, cubren cuatro ventanas
horarias y dos clases de resolución (Tabla 1). La serie de Sentinel-3 se mantiene
paralela: no se fusiona con ASTER ni con MODIS en ningún punto del análisis.

### 2.3. Indicador y descomposición

> SUHI = mediana(LST | impermeable) − mediana(LST | bosque de referencia)   (1)

con la referencia restringida a bosque estable fuera de un anillo de transición,
en bandas comparables de altitud y pendiente. El numerador es la superficie
impermeable del año *t*, de modo que el dominio acompaña a la expansión urbana;
el panel impermeable multianual —un conjunto de píxeles fijo para toda la
serie— se calcula en paralelo y se emplea como contraste de sensibilidad
(sección 3.8), porque un dominio que crece y un dominio fijo no responden a la
misma pregunta: el primero mide la ciudad que hay cada año y el segundo la
evolución térmica de un mismo suelo.

La ecuación (1) se descompone y cada término se sigue por separado. Un mismo
aumento de la SUHI es compatible con procesos opuestos —calentamiento de la
ciudad o enfriamiento del bosque— y el agregado no los distingue. Las tendencias
se estiman con la pendiente de Sen (Sen, 1968) y su significación con
Mann-Kendall (Mann, 1945) modificado por autocorrelación según Hamed y Rao
(1998), en la variante que compacta la serie y toma como retardo la posición
entre años válidos. La corrección es necesaria porque la autocorrelación de
primer orden medida sobre los residuos de Theil-Sen es r₁ = +0,162: sin ella la
varianza del estadístico queda subestimada y el contraste declara significativas
tendencias que no lo son.

Además del nivel mediano se reporta el percentil 95 de la LST del dominio
impermeable frente a la misma referencia forestal, que caracteriza la cola
cálida de la distribución intraurbana, y la clasificación ecológica UTFVI de
Zhang et al. (2006) restringida a ese dominio.

### 2.4. Unidad de análisis: tres ejes y una formulación

Tres ejes determinan qué se mide, y los tres deben declararse antes de cualquier
comparación:

1. Hora de paso. No existen «día» y «noche», sino cuatro ventanas: V1 (~10:00),
   V2 (~13:00–13:30), V3 (~21:00–23:30) y V4 (~00:00–02:00).
2. Resolución espacial. Dos clases: fina (30–90 m) y gruesa (1 km).
3. Tramo temporal. El año no es unidad de reporte, sino réplica interna.

Para el tercer eje, un bloque de *B* años tiene error típico σ/√B y la diferencia
entre dos bloques consecutivos σ·√(2/B); exigiendo que esa diferencia iguale la
señal acumulada τ·B se obtiene la longitud mínima de bloque detectable:

> B_mín = ( σ·√2 / |τ| )^(2/3)   (2)

Con τ = 0,0318 °C/año —la mediana de las pendientes de Sen de las treinta y una
ciudades sobre la serie completa— y el ruido interanual medido en cada serie, la
ecuación (2) da 13,3 años para Landsat 30 m (σ = 1,144 °C) y 5,4 años para MODIS
1 km (σ = 0,295 °C); ambas σ se estiman sobre las dieciocho ciudades que disponen de
las dos series térmicas y resuelven ambas a su resolución nativa (2.1). Un
barrido empírico independiente de tamaños de
bloque devuelve 20 y 7 años. La concordancia de orden entre una derivación
cerrada y una medición empírica indica que el criterio es correcto; se reporta el
valor mayor, que es el conservador. De ahí que la década sea la escala de
presentación y que la significación se tome de la serie completa.

### 2.5. Reglas de comparación entre series

Definida la unidad de cada serie, la comparación es directa solo si los tres ejes
coinciden (Tabla 2). Dos reglas requieren énfasis por ser las que se incumplen
con más frecuencia. Primera: dos resoluciones distintas no se corroboran
mutuamente. El valor grueso no valida el fino, porque mide otra magnitud —la
SUHI diurna mediana es +4,83 °C a 30 m y +2,67 °C a 1 km sobre el subconjunto de
ciudades y años comunes a las dos series—. Segunda: el desfase horario se mide,
no se supone; entre V1 y V2 a 1 km varía de +1,6 °C en Iquitos a −0,9 °C en
Tocache, de modo que no admite corrección por una constante.

La excepción es informativa: V3 frente a V4, es decir noche temprana frente a
noche profunda, sí resultan comparables, y los cuatro sensores nocturnos
concuerdan dentro de 0,27 °C (medianas de +0,22 a +0,49 °C) pese a separarlos
tres horas y un factor 14 de resolución.

### 2.6. Agregación de máscaras a la rejilla gruesa

Llevar máscaras de 30 m a celdas de 1 km admite dos criterios: presencia (basta
un píxel de la clase) o fracción de área (la clase debe cubrir una fracción
mínima de la celda). Se adoptó la fracción, con umbral del 50 % tanto para el
dominio impermeable como para la referencia forestal. Una celda sin ningún píxel
de la clase se declara no resoluble; entre 1 y 9 píxeles se reporta marcada como
soporte débil. El criterio se implementó por dos vías equivalentes y documentadas
—local, sobre los compuestos descargados, y del lado del servidor en Earth
Engine mediante `reduceResolution`— para que el resultado sea reproducible en
cualquiera de las dos plataformas.

### 2.7. Control de calidad y verificación de reglas

Al control de calidad físico habitual (máscaras de nube, umbrales de LST por
bioma ajustados por altitud, mínimos de píxeles y de escenas) se añadió un
control que este trabajo propone elevar a práctica explícita: para cada regla
declarada en el protocolo, la prueba de que existe el código que la ejecuta. Los
tres artefactos de la sección 3.5 se identificaron por esa vía, comprobando
reglas y no inspeccionando resultados.

### 2.8. Detección de discontinuidades instrumentales

Una discontinuidad de nivel no se mide comparando la media de dos ventanas
temporales a uno y otro lado del corte, porque esa diferencia contiene el salto
más la tendencia real acumulada entre los centroides de ambas ventanas, y el
estimador no las separa. Se ajusta en su lugar, ciudad por ciudad,

> LST = a + b·(año − corte) + c·1{año ≥ corte}   (3)

donde *b* es la tendencia y *c* el cambio de nivel. Un salto instrumental es
común a todas las ciudades, de modo que el contraste con potencia es la
coincidencia de signo de los *c* entre ciudades (prueba de signos bilateral), y
no el error típico de cada *c* por separado, que el ruido interanual vuelve
inoperante.

El año de corte se trata como hipótesis y se contrasta frente a placebos: la
ecuación (3) se ajusta situando el corte en cada año de 2000 a 2020, y solo se
atribuye el salto a una transición instrumental si la coincidencia de signo
aparece en el año de esa transición y no en los demás. El año 2013 está
preespecificado por el paso de Landsat 7 a 8, de modo que su p no requiere
corrección por multiplicidad; cualquier hallazgo en los otros veinte cortes es
exploratorio y se declara como tal.

El criterio de decisión es la anchura del perfil y no el nivel de significación
en el año hipotetizado. Con muestras de treinta ciudades la prueba de signos
adquiere potencia suficiente para declarar significativo el término *c* de una
serie que solo tiene tendencia, porque una tendencia monótona deja un *c* del
mismo signo en todas las ciudades para casi cualquier corte. Los dos casos se
distinguen por su perfil: una discontinuidad concentra la coincidencia de signo
en los cortes adyacentes al año de la transición, mientras que una tendencia la
reparte a lo largo de todo el intervalo de cortes. Se exige por tanto, para
atribuir una discontinuidad, que el perfil de consistencia sea estrecho y
centrado en el año preespecificado.

### 2.9. Agregación entre ciudades y convenciones de cociente

Las cifras agregadas de la sección 3 son medianas sobre las treinta y una
ciudades amazónicas, salvo las de la Tabla 6 y la Tabla 5, que exigen al menos
cinco años a cada lado del corte y por tanto se calculan sobre treinta ciudades
en la era L5/L7 y treinta y una en la L8/L9, y las series declaradas en 2.1 con
muestra propia. Los años que entran en cualquier agregado son los de
`flag_calidad` publicable o válido, que es el criterio declarado en el protocolo;
restringirlos a publicable excluye ciudades enteras y altera las pendientes
agregadas. La mediana se emplea por robustez frente a las colas.

Tres magnitudes de la Tabla 6 no se calculan igual y conviene distinguirlas:

- Bosque / impermeable es el cociente de las medianas, es decir el cociente entre
  las dos cifras de la tabla.
- El factor de amplificación es la mediana de los cocientes por ciudad, que no
  coincide con el cociente de las medianas y es la magnitud pertinente cuando
  interesa la ciudad típica y no el agregado.
- El acoplamiento es el coeficiente de correlación de Pearson entre ciudades de
  sus dos pendientes de Sen (n = 30 y 31), no una correlación temporal dentro de una
  ciudad: contrasta si las ciudades cuya superficie impermeable se calienta más
  deprisa son también las que tienen un bosque de referencia que se calienta más
  deprisa.

---

## 3. Resultados

### 3.1. Unidad de análisis de cada serie

La Tabla 1 resume, por sensor, la ventana horaria, la resolución, la cadencia y
la longitud mínima de bloque. El resultado que gobierna el resto del trabajo es
que el estimador es insensible a qué escenas y qué píxeles entran en el
compuesto, y sensible a la hora y a la resolución. Ocho intervenciones distintas
sobre la composición del compuesto —selección de escenas, criterios de nube,
ventanas de meses, mínimos de píxeles— no redujeron el ruido por encima del
~10 % detectable con este diseño. El paso de 30 m a 1 km, en cambio, reduce el
nivel a casi la mitad, y dos ciudades —La Merced y Satipo— no conservan ninguna
celda de 1 km mayoritariamente forestal, de modo que a esa resolución carecen de
referencia natural. Las cifras de ruido de
este apartado se calculan sobre las dieciocho ciudades con serie térmica de MODIS
además de Landsat, que es la condición que impone el carácter pareado de la
comparación (2.1).

La consecuencia práctica es que el diseño del compuesto no admite reducción
adicional de la varianza. El único margen restante es la cadencia de
adquisición, que no constituye una decisión metodológica, y cuyo precio es la
resolución. El protocolo no puede optimizar ese intercambio: solo declararlo.

El cociente entre el ruido interanual de las dos series es del orden que predice
el muestreo puro, pero el contraste no admite una lectura más fina. Landsat
aporta una mediana de 10,5 observaciones por año y MODIS 110,2; si el ruido
fuese únicamente error de muestreo, el cociente de los ruidos debería ser
√(110,2/10,5) = 3,24, y el cociente de las medianas observadas es 3,66, un 13 %
por encima. Esa comparación de medianas, sin embargo, oculta la dispersión que
importa: calculada ciudad por ciudad, la desviación respecto de la predicción va
de −57 % en Pucallpa a +37 % en Soritor, con mediana de +16 % y signo positivo
en seis de diez ciudades. El acuerdo entre dos medianas tomadas por separado no
constituye por tanto evidencia de que el error de muestreo agote el ruido
interanual; lo que el contraste establece es el orden de magnitud, y no permite
descartar una contribución de variabilidad física o de composición del compuesto
por encima del muestreo. La magnitud de esa contribución queda sin acotar con
este registro.

### 3.2. Tendencia de la SUHI y replicación entre eras instrumentales

La SUHI diurna multianual (1985–2025) va de +3,93 °C en Lamas a +8,42 °C en
Pucallpa en las treinta y una ciudades amazónicas (Tabla 3). El rango se solapa
con el que dan localidades de otros biomas, de modo que la magnitud del contraste
no identifica por sí sola un régimen amazónico: por eso el universo se delimita
por criterio geográfico y no por el valor del indicador.

Sobre la serie completa, la pendiente mediana es +0,33 °C/década, con tendencia
positiva en 27 de las 31 ciudades y significación al 5 % según Mann-Kendall
modificado en 18 de ellas. La corrección por autocorrelación no altera las
pendientes, solo su incertidumbre: sin ella el recuento de significativas sería
mayor. Las cuatro ciudades con pendiente negativa (Aucayacu, Tingo María,
Mazamari y Pangoa) no comparten subregión ni tamaño, y en los dos casos con
significación —Aucayacu, −0,42 °C/década, y Tingo María, −0,20— la sección 3.4
muestra que el descenso procede de una referencia forestal que se calienta más
deprisa que la ciudad, y no de una ciudad que se enfríe.

La descomposición por era instrumental está en la Tabla 6 y la Figura 2 la
presenta ciudad por ciudad. La tendencia de la SUHI es positiva en las dos eras
—+0,44 y +0,77 °C/década, con pendiente positiva en 27 y 28 de las 30 y treinta
y una ciudades de cada era— medida con sensores distintos sobre periodos
distintos. La segunda era comprende solo 13 años y su pendiente es menos
estable, de modo que la coincidencia no debe leerse como igualdad sino como
replicación, que es la comprobación más estricta que permite este registro. El
resultado se reporta por era y no como ajuste único de 41 años porque la sección
3.5 documenta que ese ajuste está afectado por una discontinuidad.

### 3.3. Contraste de la hipótesis de expansión urbana

Las cuatro hipótesis de cobertura contrastadas están en la Tabla 7, y la Figura 4
presenta la primera de ellas.

Las ciudades multiplicaron su superficie impermeable entre 1,5 y 9,6 veces, y ese
crecimiento no ordena las tendencias de la SUHI: la regresión simple de la
pendiente de Sen sobre el factor de crecimiento alcanza R² = 0,001 (r = −0,026,
n = 31), es decir ausencia de relación y no una relación débil. Las otras tres
hipótesis rinden lo mismo: pérdida acumulada de bosque R² = 0,005, cambio
decenal del área impermeable R² < 0,001, cambio decenal del área de bosque
R² < 0,001.

Este resultado es más concluyente que el obtenido sobre doce ciudades, donde la
misma regresión daba R² = 0,090 con *r* positivo. Esa cifra era compatible con
el ruido de una muestra de doce: al triplicar la muestra el coeficiente no se
refina sino que desaparece, y cambia de signo. La ampliación del universo no
debilita la refutación de H1 sino que la robustece, y conviene señalarlo porque
el sentido habitual de una ampliación de muestra es el contrario.

Un modelo de panel de área impermeable y temperatura del bosque sobre las 278
observaciones ciudad-año de las treinta y una ciudades alcanza R² = 0,104, con
coeficientes estandarizados de 0,105 para el área impermeable y 0,264 para el
término forestal. Las correlaciones de Spearman sobre el panel son del mismo
orden: ρ = 0,252 con el área y ρ = 0,286 con la temperatura del bosque, ambas
con p < 10⁻⁴ por el tamaño del panel y no por la magnitud del efecto. Por ciudad
el signo no es consistente: la correlación entre SUHI y área impermeable va de
ρ = −0,90 en Quillabamba a ρ = +0,86 en Segunda Jerusalén, y es significativa al
5 % en cinco de las treinta.

El panel y la regresión entre ciudades responden a preguntas distintas y
conviene no sumarlos. La regresión entre ciudades contrasta si las ciudades que
más crecieron son las que más subieron su SUHI, y la respuesta es que no
(R² = 0,001). El panel contrasta si, dentro de una misma ciudad, los años de
mayor área impermeable son los de mayor SUHI, y la respuesta es que la
asociación existe pero es débil y menor que la del término forestal. La
refutación de la hipótesis convencional se apoya en la primera, que es la que
corresponde a la afirmación habitual en la literatura.

Esto delimita lo que el estudio puede afirmar. Los factores candidatos se
contrastaron y no se verificaron; con R² entre 0,001 y 0,104 no es defendible
presentar factores de riesgo identificados. Lo que queda establecido es la
refutación de la hipótesis convencional y la caracterización de la exposición,
que se desarrolla en 3.6.

### 3.4. Acoplamiento entre las tendencias de ambas superficies

Las ciudades cuya superficie impermeable se calienta más deprisa son también las
que tienen un bosque de referencia que se calienta más deprisa: la correlación
entre las dos pendientes de Sen es r = 0,912 en la era L5/L7 y r = 0,873 en la
L8/L9, con las pendientes estimadas dentro de cada era. Esa precisión es
necesaria: un acoplamiento medido sobre la serie completa podría ser un
artefacto de una discontinuidad compartida; medido dentro de cada era, no puede
serlo. El acoplamiento es del mismo orden en ambas eras, mientras que sobre doce
ciudades descendía de 0,795 a 0,686; la caída aparente en la segunda era era un
efecto de muestra pequeña, y el argumento no necesita apoyarse en una era
preferente.

La SUHI es, por tanto, el residuo diferencial de dos señales grandes y
correlacionadas, y no la diferencia entre una ciudad que se calienta y un bosque
que no. El caso extremo es Tingo María, cuya SUHI desciende sobre la serie
completa (−0,20 °C/década) mientras ambas superficies se calientan, porque su
bosque de referencia lo hace más deprisa que su superficie impermeable. La
interpretación del indicador de forma aislada conduciría a concluir que la ciudad
mejora. El signo del indicador depende de cuál de los dos términos varíe más
deprisa, no del estado de la ciudad.

### 3.5. Artefactos instrumentales y de implementación

**(i) Discontinuidad en la transición Landsat 7→8.** El análisis previo de esta
serie cifraba en +1,02 °C un salto de nivel en 2013 comparando las medianas de
2005–2012 con las de 2013–2020, y concluía que la SUHI lo cancelaba por ser una
diferencia entre superficies medidas en la misma escena. Sobre la serie actual,
ese mismo estimador de ventanas da +1,49 °C en la superficie impermeable,
+1,95 °C en el bosque y −0,22 °C en la SUHI. Pero el estimador de ventanas no
separa el salto de la tendencia (2.8): los centroides de las dos ventanas distan
ocho años, durante los cuales la tendencia real aporta parte de la diferencia.

Ajustando la ecuación (3), que sí los separa, el resultado es distinto en
naturaleza y no solo en magnitud (Tabla 5). El término forestal presenta un salto
mediano de +0,90 °C en 2013, con el mismo signo en veinticuatro de las treinta
ciudades (p = 0,001), y su perfil placebo está concentrado: de los veintiún
cortes contrastados, la coincidencia de signo aparece en 2012 y 2013 —dos años
contiguos que incluyen el año preespecificado— y, de forma aislada, en 2006 y
2020. Dos cortes contiguos alrededor del año de hipótesis es precisamente lo que
produce una discontinuidad genuina, porque un escalón situado en 2013 hace que
el contraste con corte en 2012 recoja casi el mismo desplazamiento. La superficie
impermeable, en cambio, no presenta discontinuidad en 2013: su salto ajustado es
de +0,29 °C con trece ciudades de signo negativo sobre treinta (p = 0,585).

La SUHI hereda ese desplazamiento con el signo contrario, como exige la ecuación
(1): su salto ajustado en 2013 es de −0,44 °C, con el mismo signo en
25 de las 30 ciudades (p < 10⁻³), magnitud compatible con la diferencia entre
los saltos de los dos términos. Pero su perfil placebo no permite leer ese valor como una
discontinuidad limpia, porque es ancho: la coincidencia de signo aparece en diez
de los veintiún cortes, repartidos entre 2000 y 2016 —2000, 2006, 2007, 2008,
2011, 2012, 2013, 2014, 2015 y 2016—. Ese reparto es la firma de una tendencia
monótona absorbida por el término de salto, no de un escalón, y es coherente con
que la SUHI sea el único de los tres términos con una tendencia multidecadal
robusta. El diagnóstico de 2.8, aplicado a los tres términos, deja por tanto el
escalón en el término forestal y la tendencia en la SUHI.

Conviene subrayar que este diagnóstico es el inverso del que daba la versión
anterior de la serie, y que la diferencia no está en el estimador sino en el
denominador. Con una referencia forestal congelada, el conjunto de píxeles de
bosque se degradaba a lo largo de la serie —en siete ciudades ni siquiera era
bosque al principio— y esa degradación progresiva entraba en el término forestal
como una tendencia espuria, ensanchando su perfil de placebos y estrechando el de
la SUHI. Al derivar la referencia del mismo producto y del mismo año que el
numerador, la deriva de composición desaparece del denominador y el perfil se
reordena. Es un argumento a favor de la referencia anual que no estaba previsto y
que no depende de ninguna elección de este trabajo: lo fija el contraste de 2.8.

La interpretación física que admite un escalón en el término forestal y no en el
impermeable es la misma que ya se apuntaba, con el signo correcto: el cambio de
instrumento va acompañado de un cambio de algoritmo de recuperación (Gerace y
Montanaro, 2017), y la emisividad del dosel y la de una superficie impermeable no
se recuperan con el mismo sesgo en ambos esquemas. La consecuencia operativa es
que el ajuste de la SUHI sobre 1985–2025 está afectado: la pendiente mediana de
la serie completa (+0,33 °C/década) queda por debajo de las dos pendientes por
era (+0,44 y +0,77), que es exactamente lo que produce un escalón negativo a
mitad de serie.

Los cortes aislados de 2006 y 2020 en el término forestal, y los extremos del
perfil de la SUHI, son hallazgos exploratorios, no preespecificados y sujetos a
veintiún contrastes. No se interpretan ni se usan en este trabajo.

**(ii) Deriva orbital de dos sensores, no de uno.** Terra realizó su última
maniobra de mantenimiento de hora local el 27 de febrero de 2020 y desde entonces
su cruce deriva hacia horas más tempranas, con salida de la constelación en 2022
(NASA, 2026). El protocolo declaraba la deriva para MODIS, pero ASTER va a bordo
del mismo satélite: su hora de paso nocturna pasa de las 22:38 a las 21:17, y el
36 % de las noches usables de su compuesto climatológico procedía de años
derivados. Restringir la composición a la ventana de hora estable (2000–2021)
corrige ambos productos simultáneamente.

**(iii) Agregación por presencia en lugar de fracción de área.** El criterio
declarado para llevar máscaras de 30 m a la rejilla de 1 km era la fracción de
área cubierta; el código ejecutaba presencia, de modo que basta un píxel de 30 m
para dar por forestal una celda de 1 km. El efecto es sistemático y
unidireccional: al exigir fracción, la SUHI diurna mediana de MODIS descendió de
3,16 a 2,48 °C, porque el nivel estaba inflado por una referencia que incluía
celdas no forestales. El sesgo es mayor donde la referencia es un mosaico y menor
donde el bosque es continuo, que es también el orden en que las ciudades pierden
celdas resolubles a 1 km.

### 3.6. Exposición al extremo dentro de la superficie impermeable

El nivel mediano describe la ciudad, no la exposición de quien la habita. Dentro
del propio dominio impermeable, el percentil 95 de la LST supera a la mediana en
4,13 °C en la ciudad típica, con un rango de 3,16 °C en Bellavista a 9,47 °C en
Iquitos (Tabla 3). El 5 % más cálido de Iquitos se sitúa 16,38 °C sobre su bosque
de referencia, frente a los 6,91 °C de su mediana: la mediana no representa la
exposición de la población.

La clasificación ecológica UTFVI aplicada al mismo dominio muestra saturación. La
fracción de superficie impermeable en clases no degradadas (1 a 3) va del 0,0 %
en Quillabamba al 36,7 % en Rioja, y queda por debajo del 10 % en dieciséis de
las treinta y una ciudades. La causa es la definición del índice, que se construye contra la media
de escena, y aquí la escena es bosque: con la línea base más fría posible, la
escala de Zhang et al. (2006) asigna casi toda la trama urbana a su clase más
desfavorable. Es un resultado del régimen, no un defecto del dato, y tiene dos
consecuencias de interpretación. La primera es que debe publicarse la fracción no
degradada y no la clase dominante, que no discrimina entre ciudades. La segunda
es que donde la clase más desfavorable ya supera la mitad del dominio, una
tendencia plana indica saturación del indicador y no estabilización del
fenómeno, y debe marcarse como tal.

Por la misma razón, la magnitud de la SUHI amazónica satura las escalas de
intensidad calibradas en ciudades templadas, cuya clase superior cierra en 4 °C:
las treinta y una ciudades caerían en el mismo intervalo. Cualquier categorización en este
régimen debe derivarse de la propia muestra y declararse como orden relativo y no
como grado absoluto.

### 3.7. Patrón multisensor

El contraste entre fases y clases de resolución está en la Tabla 8, y la Figura 5
lo desglosa por ciudad y sensor.

La SUHI amazónica es esencialmente diurna, con un cociente noche/día de 0,05 a
0,10 según la ciudad; la medida nocturna es robusta entre sensores y la diurna
depende de la escala. La interpretación física es que de noche el contraste es
suave y extenso, y cuatro sensores con resoluciones entre 70 m y 1 km y horas
entre las 21 y las 02 convergen dentro de 0,27 °C; de día se concentra en el
núcleo impermeable, y una celda de 1 km lo diluye a algo más de la mitad.

Sentinel-3 SLSTR aporta dos combinaciones que ningún otro sensor ofrece
simultáneamente (Tabla 4): la ventana V3 con cadencia diaria —ASTER proporcionaba
unas pocas noches usables por década y además se cierra en 2021 por la deriva de
Terra— y la ventana V1 a 1 km, que junto a MODIS a ~13 h permite separar el
efecto de la hora del de la resolución. Su contraste con ASTER en las once
ciudades con ambos valores no es significativo (z = +0,90), de modo que se
publican como series paralelas y concordantes, sin fusionarlas.

### 3.8. Verificación de la composición y la estabilidad de la referencia

La asimetría de procedencia declarada en 2.2 admite dos contrastes, y ambos se
ejecutaron en el periodo 2016–2025, donde los dos productos de cobertura existen
y ninguno extrapola.

El primero es la composición del denominador. Sobre la rejilla común de 30 m,
MapBiomas no clasifica como bosque de tierra firme una fracción apreciable de
los píxeles que Dynamic World retiene como bosque de referencia: en Pucallpa el
75,4 % corresponde a bosque inundable y en Iquitos el 44,7 % a mosaico
agropecuario. Cuál de las dos clasificaciones acierta no es decidible con esos
dos productos, pero la pregunta pertinente no es la etiqueta sino su
consecuencia térmica, que sí es medible. Dentro de la propia referencia, la LST
mediana de los píxeles clasificados como bosque inundable no difiere de la de
los clasificados como bosque de tierra firme (+0,00 °C de mediana sobre catorce
ciudades, rango −0,79 a +0,39 °C): el desacuerdo mayoritario es nominal y no
físico. Los píxeles de mosaico agropecuario sí están más cálidos, en +0,96 °C de
mediana sobre veintinueve ciudades. Con las fracciones observadas, el efecto
sobre el denominador es del orden de +0,3 a +0,4 °C, de modo que la SUHI
reportada es una subestimación y no una sobreestimación. El sesgo es por tanto
conservador respecto de la magnitud que el trabajo publica.

El segundo contraste atañe a la conclusión de que el bosque de referencia se
calienta, que podría proceder de esos píxeles antropizados y no del bosque. Se
estratificó la referencia con la clasificación de 2020 y se estimó la pendiente
de Sen de la LST en cada estrato por separado, con el estrato fijo para que la
comparación no mezcle cambio de composición con cambio de temperatura. El
estrato de bosque —píxeles que ambos productos clasifican como bosque, la
definición más estricta disponible— se calienta +0,77 °C/década de mediana sobre
treinta y dos ciudades. El de mosaico agropecuario se calienta +0,90, es decir
+0,13 °C/década más en el contraste pareado por ciudad, con el mismo signo en 23
de 27. El calentamiento de la referencia no procede de su fracción antropizada:
está presente en el bosque estricto y la contaminación solo lo incrementa
marginalmente.

Un tercer contraste atañe al numerador. La serie publicada emplea el dominio
impermeable del año *t* (2.3), que crece, y cabría atribuir parte de su
tendencia al cambio de composición del dominio. Estimada sobre el panel
impermeable fijo, la pendiente de la SUHI resulta mayor en 11 de las 12 ciudades
con ambas series, en +0,21 °C/década de mediana. El dominio creciente diluye la
tendencia, porque los píxeles periféricos que se incorporan son más fríos que el
núcleo; el factor de amplificación de la Tabla 6 queda por tanto subestimado y
no inflado por esta vía.

---

## 4. Discusión

### 4.1. Contraste de hipótesis explicativas

H1, expansión urbana. Es la explicación convencionalmente invocada y la que peor
rinde: R² = 0,001 en la regresión entre ciudades, que es el contraste que
corresponde a la afirmación habitual, y un coeficiente estandarizado de 0,105
frente a 0,264 del término forestal en el panel de anomalías internas. No se
verifica como explicación principal, y el contraste entre ciudades es más
desfavorable cuanto mayor es la muestra.

H2, amplificación diferencial de un forzamiento compartido. Ambas superficies se
calientan acopladas dentro de cada era y la SUHI es el residuo; la superficie
impermeable, sin capacidad evaporativa, amplifica por 1,69 en la primera era y
1,62 en la segunda. La hipótesis es compatible con los datos.

El factor de amplificación no presenta cambio entre eras, y conviene decirlo
porque una versión previa de este análisis reportaba un aumento. Ese aumento
procedía de restringir los años agregados a los de calidad publicable en lugar
de aplicar el criterio declarado en el protocolo, que admite también los años
válidos; con el criterio correcto el factor queda en 1,69 y 1,62, es decir sin
cambio apreciable. La amplificación es por tanto un rasgo estable del régimen y
no un proceso en curso. La sección 3.8 descarta además que su magnitud proceda del crecimiento
del dominio impermeable: con dominio fijo la tendencia es mayor, no menor.

H3, degradación del bosque de referencia. Si fuese el proceso dominante la SUHI
disminuiría en lugar de aumentar, que es lo que se observa en Tingo María y
Aucayacu. H3 no explica el aumento general, pero sí las cuatro excepciones de
3.2, y explica por qué el signo del indicador no basta para evaluar una ciudad.
La sección 3.8 añade que la degradación no es un artefacto de la composición de
la referencia: el bosque definido de forma estricta se calienta +0,77 °C/década
por sí solo.

H4, cambios no medidos dentro de la huella urbana —densificación, materiales de
cubierta, pérdida de arbolado interno—. Son procesos invisibles a una métrica de
área. La varianza no explicada es compatible con ellos, pero este trabajo no
puede contrastarlos; es la línea de trabajo que se propone, y exige resolución
sub-decamétrica.

### 4.2. Implicaciones para la interpretación del indicador

La SUHI se calcula contra una referencia supuestamente estable, y en la Amazonía
esa suposición no se cumple. De ello se siguen tres consecuencias operativas:

1. La SUHI subestima el calentamiento urbano absoluto. Una superficie que se
   calienta +1,07 °C/década aparece como +0,65 si se mide contra un bosque que se
   calienta +0,32. A ello se añade el sesgo de composición de la referencia
   cuantificado en 3.8, que opera en el mismo sentido.
2. Una reducción de la SUHI no constituye necesariamente una mejora: puede
   indicar que la referencia se degrada más rápido que la ciudad.
3. Para adaptación, la SUHI por sí sola es insuficiente. Deben reportarse los dos
   términos por separado, por era instrumental, y acompañarse de la cola cálida
   de la distribución intraurbana, que es donde está la exposición (3.6).

Esto es coherente con la literatura biofísica: si la cobertura forestal modifica
el balance de energía superficial de forma medible a escala global (Alkama y
Cescatti, 2016) y los bosques son el único tipo de cobertura que mantiene un
acoplamiento fuerte superficie–aire (Mildrexler et al., 2011), tratar al bosque
como constante es una suposición que debe justificarse y no heredarse.

### 4.3. Correspondencia entre protocolo e implementación

Los artefactos (ii) y (iii) comparten forma: una regla escrita en la
documentación y ausente del código, produciendo un resultado que se interpretaba
como propiedad del fenómeno. Ambos se identificaron al comprobar que la regla se
cumplía, no al inspeccionar resultados. Se propone tratar esa verificación como
control de calidad con el mismo estatuto que el enmascarado de nubes: para cada
regla declarada, la prueba de que existe el código que la ejecuta.

El artefacto (i) obliga además a corregir una regla que este mismo proyecto había
formulado. De la versión anterior del análisis se había derivado que todo
estadístico de nivel debe declarar su era instrumental y que los de diferencia
pueden cruzarla, con el argumento de que una diferencia entre dos superficies de
la misma escena cancela cualquier desplazamiento común. El argumento es correcto
pero incompleto: cancela el desplazamiento común y no el cambio en el contraste
entre superficies de emisividad distinta. Medido con un estimador que separa el
salto de la tendencia, el desplazamiento común en 2013 no es detectable y el
cambio en el contraste sí lo es. La regla revisada es que ningún estadístico,
de nivel o de diferencia, cruza una transición instrumental sin contraste
previo, y que el contraste debe incluir placebos sobre el año del corte: sin
ellos, un salto ajustado en el año que se sospecha se encuentra siempre.

Conviene señalar que el error anterior no provino de los datos sino del
estimador. Comparar dos ventanas temporales es el procedimiento más extendido
para documentar discontinuidades entre sensores, y produce aquí un resultado
cualitativamente equivocado porque confunde el salto con ocho años de tendencia.

### 4.4. Limitaciones

- La LST no es temperatura del aire ni un índice de estrés térmico; no se deducen
  de ella efectos sobre el confort o la salud.
- La atribución es correlacional.
- La segunda era instrumental comprende solo 13 años, de modo que sus pendientes
  son menos estables que las de la primera.
- Las cifras de ruido interanual y de longitud mínima de bloque se estiman sobre
  las diez ciudades que resuelven las dos series térmicas a su resolución
  nativa, que son las de mancha urbana mayor, de modo que su extrapolación al
  resto del universo es un supuesto. El contraste con la predicción del muestreo
  acota el orden de magnitud y no más: la desviación por ciudad va de −57 % a
  +37 %.
- Los agregados dependen del criterio de selección de años. Se emplea el
  declarado en el protocolo (calidad publicable o válida); el resultado de
  restringirlos a publicable se documenta en la cabecera de este manuscrito y
  altera el factor de amplificación lo bastante para invertir su tendencia entre
  eras, lo que recomienda declarar el criterio junto a cualquier agregado.
- La discontinuidad de 2013 está medida y no corregida: se evita analizando por
  eras, en lugar de aplicar un ajuste de intercalibración. El ajuste exigiría una
  caracterización del sesgo de contraste por pares de emisividad que este trabajo
  no aporta.
- Tres ciudades carecen de referencia forestal a 1 km y no tienen valor en las
  series gruesas.
- Los contrastes decenales cuyo par de décadas cruza 2013 incorporan la
  discontinuidad y se reportan marcados.
- La saturación de la escala UTFVI impide comparar la condición ecológica de
  estas ciudades con la de estudios en otros regímenes.
- El universo analizado son las treinta y una ciudades amazónicas con serie
  homogénea 1985–2025. Dos análisis no lo alcanzan por falta de insumo y no por
  criterio: la comparación pareada con MODIS de 3.1 (diez ciudades) y el modelo
  de panel de 3.3 (doce ciudades, las que disponen de máscara impermeable de
  10 m). Ampliar ambos requiere descarga adicional y no cambia ningún criterio
  de selección.
- El bosque de referencia se resuelve año a año con el mismo producto que el
  numerador, pero ese producto termina en 2025 mientras el archivo Landsat llega
  a 2026, de modo que el último año queda fuera de la serie homogénea.
- El dominio de referencia admite una banda altitudinal de ±150 m, y dentro de
  ella el bosque disponible no se reparte de forma simétrica: en las ciudades de
  selva alta queda ladera arriba, con una elevación mediana entre 33 y 91 m por
  encima del dominio urbano. A 0,6 °C por cada 100 m eso supone entre 0,20 y
  0,54 °C de enfriamiento de la referencia por altitud y no por cobertura, que
  inflan la SUHI de esas ciudades en la misma cantidad. En la llanura el efecto
  es despreciable (Iquitos, +12 m, 0,07 °C). No se corrige: se declara como cota
  superior del contraste en selva alta. Ensanchar la banda a ±300 m duplicaría
  este sesgo sin alterar en nada las ciudades de llanura.

---

## 5. Conclusiones

1. La SUHI diurna de treinta y una ciudades amazónicas aumenta +0,52 y
   +0,65 °C/década según la era instrumental, y el valor se replica en las dos
   eras del registro Landsat, con sensores y periodos distintos.

2. La expansión urbana no explica ese aumento (R² = 0,001 entre ciudades), pese a
   crecimientos del área impermeable de 1,5 a 9,6 veces. El resultado es una
   refutación, no una atribución, y se refuerza al triplicar la muestra.

3. Ambas superficies se calientan acopladas (r = 0,883 y 0,878 dentro de cada
   era). La SUHI es el residuo diferencial, y la superficie impermeable amplifica
   el forzamiento compartido por un factor de 1,5 a 1,7, estable entre eras.

4. El bosque de referencia no es estable. Se calienta +0,77 °C/década incluso
   restringido a los píxeles que dos productos independientes clasifican como
   bosque, de modo que la SUHI mide contraste y no calentamiento, y puede
   descender mientras ambas superficies se calientan.

5. La definición explícita de la unidad de análisis permitió identificar tres
   artefactos interpretados como señal física. Uno de ellos, una discontinuidad
   de −0,30 °C en la SUHI en la transición Landsat 7→8 ausente del nivel de la
   escena, invierte la regla que suponía inmunes a los estadísticos de
   diferencia y exige contrastar toda transición instrumental con placebos sobre
   el año del corte. Un salto se declara por la anchura de su perfil de
   consistencia y no por su nivel de significación: con muestras grandes, una
   tendencia monótona produce un término de salto significativo en casi
   cualquier año de corte.

6. Dentro de la superficie impermeable, el percentil 95 supera a la mediana en
   4,1 °C en la ciudad típica y en 9,5 °C en Iquitos, de modo que el nivel
   mediano no describe la exposición. La escala ecológica UTFVI y las escalas de
   intensidad calibradas en ciudades templadas saturan en este régimen, porque la
   referencia es la línea base más fría posible.

---

## Agradecimientos

[Instituto de Investigaciones de la Amazonía Peruana. Plataformas y proveedores
de datos: Google Earth Engine, NASA LP DAAC, ESA Copernicus Data Space
Ecosystem, MapBiomas Perú.]

## Financiación

[Proyecto / fuente. La revista no aplica cargos de envío ni de procesamiento.]

## Contribuciones de los autores

[Conceptualización, metodología, software, análisis formal, curación de datos,
redacción del borrador original, revisión y edición, visualización: autor 1.]

## Conflictos de interés

Los autores declaran que no tienen conflictos de interés.

## Declaración sobre el uso de IA generativa y tecnologías asistidas por IA en el proceso de escritura

Durante la preparación de este trabajo, el autor utilizó un asistente de código y
redacción basado en un modelo de lenguaje (Claude, Anthropic) para la revisión
del código de procesamiento, la verificación de consistencia entre reglas
metodológicas e implementación, y la edición del texto. Tras usar esta
herramienta, el autor revisó y editó el contenido según fue necesario y asume la
responsabilidad plena del contenido de la publicación.

## Disponibilidad de datos y código

Los datos primarios son públicos: Landsat y MODIS (USGS/NASA), VIIRS (NOAA/NASA),
ECOSTRESS y ASTER (NASA LP DAAC), Sentinel-3 SLSTR (ESA Copernicus), Dynamic
World (Google/WRI) y MapBiomas Perú. Los scripts de procesamiento y análisis, los
productos derivados y los inventarios de escenas están disponibles en
[repositorio a indicar]. Todas las cifras del texto y de las tablas se generan
mediante un único script a partir de los productos (`build_cifras_manuscrito.py`
→ `cifras_manuscrito.json`), de modo que son reproducibles y verificables contra
los datos. Las dos vías de cálculo de la agregación a 1 km —local y del lado del
servidor en Earth Engine— están implementadas y documentadas.

---

## Referencias

Alkama, R., Cescatti, A. 2016. Biophysical climate impacts of recent changes in
global forest cover. *Science*, 351(6273), 600-604.
https://doi.org/10.1126/science.aac8083

Benjamini, Y., Hochberg, Y. 1995. Controlling the false discovery rate: a
practical and powerful approach to multiple testing. *Journal of the Royal
Statistical Society: Series B*, 57(1), 289-300.
https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

Brown, C.F., Brumby, S.P., Guzder-Williams, B., Birch, T., Hyde, S.B.,
Mazzariello, J., Czerwinski, W., Pasquarella, V.J., Haertel, R., Ilyushchenko,
S., Schwehr, K., Weisse, M., Stolle, F., Hanson, C., Guinan, O., Moore, R.,
Tait, A.M. 2022. Dynamic World, Near real-time global 10 m land use land cover
mapping. *Scientific Data*, 9, 251. https://doi.org/10.1038/s41597-022-01307-4

Chakraborty, T., Lee, X. 2019. A simplified urban-extent algorithm to
characterize surface urban heat islands on a global scale and examine vegetation
control on their spatiotemporal variability. *International Journal of Applied
Earth Observation and Geoinformation*, 74, 269-280.
https://doi.org/10.1016/j.jag.2018.09.015

Ermida, S.L., Soares, P., Mantas, V., Göttsche, F.-M., Trigo, I.F. 2020. Google
Earth Engine open-source code for land surface temperature estimation from the
Landsat series. *Remote Sensing*, 12(9), 1471. https://doi.org/10.3390/rs12091471

ESA. Sentinel-3 SLSTR Level-2 Land Surface Temperature. *Copernicus Data Space
Ecosystem*. Consultado el 10 de noviembre de 2026, de
https://dataspace.copernicus.eu

Fisher, J.B., Lee, B., Purdy, A.J., Halverson, G.H., Dohlen, M.B.,
Cawse-Nicholson, K., Wang, A., Anderson, R.G., Aragon, B., Arain, M.A., et al.
2020. ECOSTRESS: NASA's next generation mission to measure evapotranspiration
from the International Space Station. *Water Resources Research*, 56,
e2019WR026058. https://doi.org/10.1029/2019WR026058

Gerace, A., Montanaro, M. 2017. Derivation and validation of the stray light
correction algorithm for the thermal infrared sensor onboard Landsat 8. *Remote
Sensing of Environment*, 191, 246-257. https://doi.org/10.1016/j.rse.2017.01.029

Gorelick, N., Hancher, M., Dixon, M., Ilyushchenko, S., Thau, D., Moore, R. 2017.
Google Earth Engine: planetary-scale geospatial analysis for everyone. *Remote
Sensing of Environment*, 202, 18-27. https://doi.org/10.1016/j.rse.2017.06.031

Hamed, K.H., Rao, A.R. 1998. A modified Mann-Kendall trend test for
autocorrelated data. *Journal of Hydrology*, 204(1-4), 182-196.
https://doi.org/10.1016/S0022-1694(97)00125-X

Mann, H.B. 1945. Nonparametric tests against trend. *Econometrica*, 13(3),
245-259. https://doi.org/10.2307/1907187

MapBiomas 2026. Colección 4 de los mapas anuales de cobertura y uso del suelo
del Perú. *MapBiomas Perú*. Consultado el 17 de noviembre de 2026, de
https://peru.mapbiomas.org

Mildrexler, D.J., Zhao, M., Running, S.W. 2011. A global comparison between
station air temperatures and MODIS land surface temperatures reveals the cooling
role of forests. *Journal of Geophysical Research: Biogeosciences*, 116, G03025.
https://doi.org/10.1029/2010JG001486

NASA. Terra orbital drift information. *Terra: the EOS flagship*. Consultado el
10 de noviembre de 2026, de https://terra.nasa.gov/about/terras-orbit-changes

Oke, T.R. 1982. The energetic basis of the urban heat island. *Quarterly Journal
of the Royal Meteorological Society*, 108(455), 1-24.
https://doi.org/10.1002/qj.49710845502

Peng, S., Piao, S., Ciais, P., Friedlingstein, P., Ottle, C., Bréon, F.-M., Nan,
H., Zhou, L., Myneni, R.B. 2012. Surface urban heat island across 419 global big
cities. *Environmental Science & Technology*, 46(2), 696-703.
https://doi.org/10.1021/es2030438

Schwarz, N., Lautenbach, S., Seppelt, R. 2011. Exploring indicators for
quantifying surface urban heat islands of European cities with MODIS land
surface temperatures. *Remote Sensing of Environment*, 115(12), 3175-3186.
https://doi.org/10.1016/j.rse.2011.07.003

Sen, P.K. 1968. Estimates of the regression coefficient based on Kendall's tau.
*Journal of the American Statistical Association*, 63(324), 1379-1389.
https://doi.org/10.1080/01621459.1968.10480934

Voogt, J.A., Oke, T.R. 2003. Thermal remote sensing of urban climates. *Remote
Sensing of Environment*, 86(3), 370-384.
https://doi.org/10.1016/S0034-4257(03)00079-8

Weng, Q. 2009. Thermal infrared remote sensing for urban climate and
environmental studies: methods, applications, and trends. *ISPRS Journal of
Photogrammetry and Remote Sensing*, 64(4), 335-344.
https://doi.org/10.1016/j.isprsjprs.2009.03.007

Zhang, Y., Balzter, H., Liu, B., Chen, Y. 2006. Analyzing surface urban heat
island patterns and their relationship with land cover. [Referencia de la escala
UTFVI; completar con la edición exacta de la Tabla 6 citada.]

Zhou, D., Xiao, J., Bonafoni, S., Berger, C., Deilami, K., Zhou, Y., Frolking,
S., Yao, R., Qiao, Z., Sobrino, J.A. 2019. Satellite remote sensing of surface
urban heat islands: progress, challenges, and perspectives. *Remote Sensing*,
11(1), 48. https://doi.org/10.3390/rs11010048

---

## Pies de figura

**Figura 1.** Los tres ejes de la unidad de análisis y la cobertura de los seis
sensores térmicos. Cada sensor se sitúa por su ventana horaria (V1–V4, eje
horizontal), su resolución espacial (eje vertical, escala logarítmica) y su
cadencia (tamaño del símbolo). El área sombreada marca las combinaciones no
disponibles: no existe sensor con cadencia diaria y resolución de 30 m, que es el
intercambio que el protocolo no puede optimizar.

**Figura 2.** Descomposición de la SUHI diurna en sus dos términos, por era
instrumental. Pendientes de Sen de LST_impermeable y LST_bosque_referencia para
cada una de las ciudades con serie a ambos lados de 2013, marcada por una línea
vertical. La separación entre ambas series dentro de cada era es la SUHI; su
paralelismo es el acoplamiento (r = 0,912 y 0,873).

**Figura 3.** Detección de la discontinuidad de 2013. Panel superior: salto
mediano estimado con la ecuación (3) y número de ciudades con signo negativo, en
función del año de corte, para los dos términos de nivel y para la SUHI. Panel
inferior: nivel de significación de la prueba de signos sobre los mismos cortes.
El perfil de la SUHI se concentra en 2013–2016, con un corte aislado en 2007; el
del término forestal es ancho y cubre 2005–2020, que es la firma de una
tendencia y no de una discontinuidad.

**Figura 4.** La expansión urbana no ordena las tendencias de la SUHI. Pendiente
de Sen de la SUHI (°C/década, serie completa) frente al factor de crecimiento del
área impermeable, una ciudad por punto. R² = 0,001 sobre las treinta y una
ciudades amazónicas.

**Figura 5.** Patrón multisensor día–noche. SUHI por ciudad y sensor, separando
las cuatro ventanas horarias y las dos clases de resolución. De noche, cuatro
sensores independientes convergen dentro de 0,27 °C; de día, el valor depende de
la resolución y las series de 30 m y 1 km no se corroboran entre sí.

**Figura 6.** Distribución intraurbana de la LST frente a la referencia forestal.
Para cada ciudad, mediana y percentil 95 del dominio impermeable expresados como
exceso sobre el bosque de referencia, y fracción del dominio en clases UTFVI no
degradadas. La distancia entre mediana y percentil 95 es la amplitud térmica
intraurbana.

**Figura 7.** Verificación de la referencia forestal (3.8). Panel izquierdo:
desviación térmica mediana de cada clase de cobertura respecto del bosque de
tierra firme, dentro del dominio de referencia. Panel derecho: pendiente de Sen
de la LST por estrato de cobertura, con el estrato fijado en la clasificación de
2020. El bosque inundable no se separa del bosque de tierra firme en ninguno de
los dos paneles; el mosaico agropecuario está más cálido y se calienta algo más
deprisa.

---

## Tablas

**Tabla 1.** Unidad de análisis por sensor: ventana horaria, resolución, cadencia
efectiva y longitud mínima de bloque. El bloque mínimo se obtiene de la ecuación
(2) y se contrasta con un barrido empírico de tamaños de bloque; se reporta el
mayor de los dos.

| Sensor | Ventana | Resolución | Cadencia efectiva | σ (°C) | Bloque mínimo |
|---|---|---:|---|---:|---:|
| Landsat 5/7/8/9 | V2 (~10:00–10:30) | 30 m | 7–10 años útiles/década | 1,144 | 20 años |
| ASTER | V3 (~21:17–22:38) | 90 m | pocas noches/década; cierra en 2021 | — | climatología |
| ECOSTRESS | V3–V4 (variable) | 70 m | 2–22 noches/ciudad | — | climatología |
| MODIS Terra/Aqua | V2 y V4 | 1 km | diaria (hasta 2021 estable) | 0,295 | 7 años |
| VIIRS | V2 y V4 | 1 km | diaria | — | 7 años |
| Sentinel-3 SLSTR | V1 (~09 h) y V3 (~21–22 h) | 1 km | diaria (510–1 625 pasadas útiles) | — | quinquenio |

**Tabla 2.** Reglas de comparación entre series. La comparación es directa solo si
coinciden los tres ejes de la unidad de análisis.

| Situación | ¿Comparable? | Procedimiento |
|---|---|---|
| Misma ventana, misma clase de resolución | Sí, directamente | se corroboran entre sí; la coincidencia entre sensores independientes es un hallazgo |
| Misma ventana, distinta resolución | No en nivel | declarar ambas por separado; el valor grueso no corrobora el fino (+4,83 a 30 m frente a +2,67 a 1 km) |
| Distinta ventana, misma resolución | Solo con desfase declarado | medir el desfase, no suponerlo: entre V1 y V2 va de +1,6 °C a −0,9 °C según la ciudad |
| Distinta ventana y distinta resolución | No | no se comparan |
| V3 frente a V4 | Sí (excepción medida) | los cuatro sensores nocturnos concuerdan dentro de 0,27 °C |

**Tabla 3.** SUHI diurna multianual 1985–2025 (Landsat 30 m; numerador
impermeable y referencia forestal de MapBiomas colección 4, ambos resueltos año
a año según 2.2): nivel mediano, percentil 95 del dominio impermeable, amplitud térmica
intraurbana, fracción del dominio en clases UTFVI no degradadas, pendiente de
Sen y significación con Mann-Kendall modificado.

| Ciudad | Subregión | n años | SUHI (°C) | *P*₉₅ (°C) | *P*₉₅ − mediana (°C) | UTFVI 1–3 (%) | Sen (°C/década) | *p* (MK mod.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Pucallpa | llanura | 38 | 8,42 | 12,79 | 4,37 | 3,1 | +0,41 | 0,005 |
| Puerto Maldonado | selva sur | 40 | 7,51 | 11,50 | 3,99 | 5,8 | +0,45 | 0,006 |
| San Ramón | selva alta central | 36 | 7,42 | 12,11 | 4,69 | 0,1 | +0,07 | 0,531 |
| Yurimaguas | llanura | 37 | 7,39 | 12,66 | 5,28 | 6,1 | +0,83 | 0,000 |
| Quillabamba | selva sur | 37 | 7,04 | 11,40 | 4,36 | 0,0 | +0,85 | 0,000 |
| La Merced | selva alta central | 41 | 6,97 | 11,62 | 4,65 | 0,2 | +0,23 | 0,064 |
| Iquitos | llanura | 35 | 6,91 | 16,38 | 9,47 | 14,3 | +0,34 | 0,025 |
| Juanjuí | selva alta norte | 31 | 6,64 | 10,68 | 4,03 | 11,8 | +0,26 | 0,269 |
| Aucayacu | selva alta central | 32 | 6,27 | 9,57 | 3,29 | 5,1 | -0,42 | 0,017 |
| Pichanaqui | selva alta central | 38 | 6,26 | 10,43 | 4,17 | 5,0 | +0,59 | 0,005 |
| Aguaytía | llanura | 34 | 6,17 | 10,18 | 4,01 | 9,8 | +0,02 | 0,976 |
| Tarapoto | selva alta norte | 39 | 6,03 | 10,65 | 4,63 | 14,1 | +0,54 | 0,000 |
| Bellavista | selva alta norte | 31 | 5,94 | 9,10 | 3,16 | 26,3 | +0,16 | 0,292 |
| Tingo María | selva alta central | 40 | 5,75 | 10,20 | 4,45 | 2,3 | -0,20 | 0,013 |
| Satipo | selva alta central | 39 | 5,66 | 10,41 | 4,75 | 5,3 | +0,13 | 0,134 |
| Tocache | selva alta norte | 38 | 5,51 | 9,57 | 4,06 | 10,7 | +0,13 | 0,407 |
| Segunda Jerusalén | selva alta norte | 30 | 5,50 | 9,48 | 3,99 | 19,0 | +0,33 | 0,027 |
| Atalaya | llanura | 38 | 5,49 | 9,20 | 3,71 | 9,9 | +0,86 | 0,000 |
| Villa Rica | selva alta central | 37 | 5,24 | 8,60 | 3,36 | 12,2 | +0,46 | 0,001 |
| Oxapampa | selva alta central | 36 | 5,18 | 8,88 | 3,70 | 1,4 | +0,54 | 0,000 |
| Moyobamba | selva alta norte | 31 | 5,15 | 8,95 | 3,80 | 26,2 | +0,34 | 0,002 |
| Contamana | llanura | 30 | 5,14 | 9,63 | 4,50 | 18,8 | +0,16 | 0,454 |
| Mazamari | selva alta central | 38 | 5,13 | 10,15 | 5,02 | 8,3 | -0,07 | 0,606 |
| Pangoa | selva alta central | 39 | 5,05 | 9,89 | 4,84 | 7,9 | -0,07 | 0,628 |
| Rioja | selva alta norte | 30 | 4,97 | 8,99 | 4,02 | 36,7 | +0,29 | 0,032 |
| Requena | llanura | 33 | 4,96 | 9,99 | 5,04 | 17,8 | +0,07 | 0,780 |
| Nueva Cajamarca | selva alta norte | 32 | 4,78 | 8,46 | 3,69 | 21,7 | +0,44 | 0,002 |
| Soritor | selva alta norte | 29 | 4,64 | 8,77 | 4,13 | 22,1 | +0,38 | 0,001 |
| Nauta | llanura | 9 | 4,53 | 13,46 | 8,93 | 28,3 | +1,25 | 0,348 |
| Pichari | selva sur | 37 | 4,45 | 8,42 | 3,96 | 4,7 | +0,71 | 0,000 |
| Lamas | selva alta norte | 38 | 3,93 | 8,00 | 4,07 | 27,1 | +0,10 | 0,247 |

**Tabla 4.** Serie paralela de Sentinel-3 SLSTR (1 km, 2016–2025): celdas de 1 km
por dominio, pasadas usables, SUHI y error típico por fase. Las ciudades sin
celdas forestales de 1 km no son resolubles a esta resolución.

| Ciudad | Celdas urb. / bosque | V1 (día) n | V1 SUHI ± SE (°C) | V3 (noche) n | V3 SUHI ± SE (°C) |
|---|---:|---:|---:|---:|---:|
| Pucallpa | 104 / 833 | 997 | +4,12 ± 0,05 | 1 625 | +0,72 ± 0,02 |
| Yurimaguas | 13 / 761 | 753 | +3,89 ± 0,06 | 1 308 | +0,69 ± 0,02 |
| Puerto Maldonado | 33 / 815 | 959 | +3,26 ± 0,05 | 1 607 | +0,40 ± 0,02 |
| Tarapoto | 51 / 6 | 510 | +3,19 ± 0,07 | 903 | +0,25 ± 0,03 |
| Moyobamba | 28 / 78 | 939 | +3,11 ± 0,05 | 1 322 | +0,56 ± 0,03 |
| Nueva Cajamarca | 23 / 58 | 827 | +2,83 ± 0,05 | 1 192 | −0,27 ± 0,04 |
| Rioja | 28 / 68 | 928 | +2,81 ± 0,04 | 1 314 | +0,13 ± 0,03 |
| Iquitos | 75 / 1 187 | 646 | +2,78 ± 0,05 | 969 | +0,20 ± 0,02 |
| Tocache | 10 / 126 | 852 | +2,44 ± 0,04 | 1 319 | +0,29 ± 0,03 |
| Tingo María | 13 / 18 | 752 | +1,77 ± 0,04 | 1 049 | −0,06 ± 0,05 |
| La Merced | 11 / 0 | — | no resoluble | — | no resoluble |
| Satipo | 18 / 0 | — | no resoluble | — | no resoluble |

**Tabla 5.** Detección de la discontinuidad de 2013 con dos estimadores. El de
ventanas compara las medianas de 2005–2012 con las de 2013–2020 y no separa el
salto de la tendencia; el de la ecuación (3) sí los separa. La prueba de signos
es bilateral sobre los saltos por ciudad de las que tienen al menos cinco años a
cada lado del corte. El año 2013 está preespecificado; los cortes de la
última columna son exploratorios. La anchura de esa última columna es el
criterio que distingue discontinuidad de tendencia (2.8): concentrada en torno
al año de hipótesis en el término forestal, y ancha en la SUHI.

| Serie | Ventanas (°C) | Salto en 2013, ec. (3) (°C) | Tendencia, ec. (3) (°C/década) | Signos negativos | *p* | Otros cortes con signo consistente |
|---|---:|---:|---:|---:|---:|---|
| LST impermeable | +1,49 | +0,29 | +0,87 | 13 / 30 | 0,585 | 2007, 2020 |
| LST bosque de referencia | +1,95 | +0,90 | +0,42 | 6 / 30 | 0,001 | 2006, 2012, 2020 |
| SUHI | −0,22 | −0,44 | +0,54 | 25 / 30 | < 0,001 | 2000, 2006, 2007, 2008, 2011, 2012, 2014, 2015, 2016 |

**Tabla 6.** Descomposición de la tendencia diurna por era instrumental del
registro Landsat. Todas las cifras son pendientes de Sen y todos los agregados
son medianas sobre las ciudades amazónicas con al menos cinco años en la era
(2.9), que son treinta en L5/L7 y treinta y una en L8/L9. «Bosque /
impermeable» es el cociente de las medianas; el factor de amplificación es la
mediana de los cocientes por ciudad; el acoplamiento es la correlación de
Pearson entre ciudades de sus dos pendientes.

| | L5/L7 (1985–2012) | L8/L9 (2013–2025) |
|---|---:|---:|
| LST impermeable | +1,06 °C/década | +1,07 °C/década |
| LST bosque de referencia | +0,51 | +0,18 |
| SUHI | +0,44 | +0,77 |
| Bosque / impermeable | 48 % | 17 % |
| Factor de amplificación (impermeable/bosque) | 1,69 | 1,62 |
| Acoplamiento impermeable–bosque | r = 0,912 | r = 0,873 |
| Ciudades con tendencia positiva de la SUHI | 27 / 30 | 28 / 31 |

**Tabla 7.** Hipótesis de cobertura contrastadas frente a la tendencia de la SUHI
entre ciudades. La variable dependiente es la pendiente de Sen de la SUHI sobre
la serie completa; los predictores se calculan entre el primer y el último año
disponibles de cada ciudad. R² de la regresión simple sobre las treinta y una
ciudades amazónicas. El modelo de panel de área impermeable y temperatura del
bosque sobre las 278 observaciones ciudad-año alcanza R² = 0,104, con
coeficientes estandarizados de 0,105 y 0,264; mide la asociación DENTRO de cada
ciudad y no entre ciudades, que es lo que contrasta esta tabla.

| Hipótesis contrastada | R² | r | n |
|---|---:|---:|---:|
| Pérdida acumulada de bosque | 0,005 | +0,069 | 31 |
| Crecimiento del área impermeable (factor último año / 1985) | 0,001 | −0,026 | 31 |
| Cambio decenal del área impermeable | 0,000 | +0,018 | 31 |
| Cambio decenal del área de bosque | 0,000 | +0,008 | 31 |

**Tabla 8.** Contraste entre fases y clases de resolución. Los valores son
medianas sobre el subconjunto de ciudades y años comunes a las dos series, de
modo que la comparación 30 m frente a 1 km es pareada.

| | Día | Noche |
|---|---:|---:|
| SUHI a 30–90 m | +4,83 °C | +0,30 a +0,49 °C |
| SUHI a 1 km | +2,67 °C | +0,22 a +0,43 °C |
| Concordancia entre sensores | baja (depende de la escala) | ±0,27 °C entre 4 sensores |
