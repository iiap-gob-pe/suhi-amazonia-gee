# Variante metodológica para el artículo: isla de calor superficial diurna en ciudades amazónicas, con Landsat y MODIS

Documento de alcance, no de protocolo completo. Fija qué entra en el artículo
que se envía a *Revista de Teledetección* y qué queda fuera, con el argumento de
cada decisión y las cifras en que se apoya. El protocolo general sigue siendo
`METODOLOGIA_GEE_variante.md`; esta variante lo recorta, y recortar un protocolo
exige justificar las exclusiones con la misma seriedad que las inclusiones,
porque una exclusión no declarada es indistinguible de un olvido.

Fecha: 2026-11-30. Reemplaza el alcance implícito de
`MANUSCRITO_RAET_v5_universo30.md`, que arrastraba seis sensores térmicos.

---

## 1. El problema que motiva el recorte

El trabajo acumuló seis sensores térmicos, dos fases del día, cuatro ventanas
horarias, tres series paralelas de máscara y una familia de índices derivados.
Cada pieza se añadió por una razón defendible, pero el conjunto dejó de tener un
argumento único: la unidad de análisis multisensor pasó de ser un instrumento
para medir bien la isla de calor a ser el objeto del trabajo. El síntoma es que
las últimas revisiones del manuscrito corrigieron sobre todo artefactos de
productos secundarios —el panel impermeable caduco, la serie nocturna de
ciudades declaradas no resolubles, el filtro de años— y no afirmaciones sobre el
fenómeno.

Hay además un coste de validez que crece con el número de piezas. Cada producto
adicional multiplica las ocasiones de que una cifra quede desfasada respecto de
sus insumos, y la auditoría automática solo detecta lo que alguien pensó en
comprobar. Reducir el alcance no es una renuncia científica: es la forma de que
cada cifra publicada tenga detrás una cadena de insumos que una persona pueda
verificar entera.

La propuesta es por tanto un artículo sobre la **isla de calor superficial
diurna de las ciudades amazónicas peruanas**, medida con Landsat a 30 m como
serie principal y con MODIS a 1 km como contraste de escala y de hora, sin otros
sensores.

---

## 2. Qué dice el estado del arte y qué contribución queda en pie

El corpus de `estado_del_arte/` permite situar el recorte, y conviene hacerlo
antes de decidir, porque la pregunta no es cuántos sensores caben sino qué hueco
llena el trabajo.

La literatura comparable es abrumadoramente de MODIS a 1 km. Imhoff et al.
(2010), Schwarz et al. (2011), Peng et al. (2012), Clinton y Gong (2013), Yao et
al. (2018), Chakraborty y Lee (2019) y Liu y He (2023) trabajan todos a esa
resolución; el antecedente peruano directo, Ángeles Suazo et al. (2019) sobre
Iquitos, usa MODIS a 0,05° —unos 5,6 km—. Esto tiene dos consecuencias para el
diseño. La primera es que incluir MODIS no es un lujo sino la condición para ser
comparable con la literatura: sin esa serie, las cifras del trabajo quedan sin
referencia externa. La segunda es que el aporte de resolución del trabajo es
precisamente Landsat a 30 m, donde la literatura apenas ha medido series
multidécada, y que ese aporte solo es demostrable si las dos resoluciones se
miden sobre las mismas ciudades y los mismos años.

El hueco que el trabajo llena no está, por tanto, en el número de sensores. Está
en tres cosas que el corpus identifica como pendientes. La primera es la
**definición de la referencia**: Stewart (2011), revisando unos 190 estudios,
documenta que «rural» se usa sin definición física reproducible, y Liu y He
(2023) muestran sobre 281 ciudades chinas que la elección de referencia altera la
magnitud y hasta el signo de la tendencia. Medir contra bosque estable, con el
criterio declarado y su análisis de sensibilidad, responde directamente a esa
crítica. La segunda es la **subrepresentación del trópico húmedo**, que señalan
Zhou et al. (2019) y las revisiones tropicales recientes: la evidencia viene de
zonas templadas y megaciudades, y las ciudades amazónicas de tamaño medio están
ausentes. La tercera es la **longitud de la serie**: no existe una serie
multidécada, multiciudad y con referencia homologada por bioma para la Amazonía
peruana.

Ninguna de las tres exige sensores adicionales. Las tres se sostienen con
Landsat y MODIS, y las tres se debilitan si el argumento se reparte entre seis
instrumentos cuyos productos no están completos para todas las ciudades.

---

## 3. La decisión sobre la noche

La pregunta es si incluir la fase nocturna merece la pena. Conviene separarla en
dos, porque tienen respuestas distintas: si merece la pena la noche *a 1 km con
MODIS*, y si la merece la noche *a resolución fina con ASTER, ECOSTRESS o
VIIRS*.

### 3.1. La noche de MODIS entra, y entra como resultado negativo

MODIS entrega la fase nocturna en el mismo producto que la diurna —MOD11A1 y
MYD11A1 tienen banda de día y de noche—, de modo que su coste marginal es nulo:
no hay una descarga adicional que decidir. La pregunta es solo si la señal
aguanta. Medida sobre las dieciocho ciudades amazónicas que resuelven la rejilla
de 1 km con el mínimo de cinco celdas adoptado en 5, y sobre la ventana de hora
estable 2000-2021:

| | nivel mediano | rango | ruido interanual | señal / ruido |
|---|---:|---|---:|---:|
| SUHI diurna, MODIS 1 km | +2,28 °C | +0,78 a +4,74 | 0,228 °C | 10,0 |
| SUHI nocturna, MODIS 1 km | +0,31 °C | −0,36 a +0,72 | 0,194 °C | 1,6 |

La asimetría entre las dos fases es el resultado, y es más nítida de lo que
sugiere la comparación de medianas. La SUHI diurna es positiva en las dieciocho
ciudades sin excepción, lo que da p = 10⁻⁵ en una prueba de signos bilateral. La
nocturna es positiva en doce de dieciocho, que la misma prueba no distingue del
azar (p = 0,238); el contraste de rangos signados sí la declara distinta de cero
(p = 0,022), y la discrepancia entre los dos contrastes informa de la forma de
la distribución: las ciudades con nivel nocturno positivo lo tienen de mayor
magnitud que las negativas, pero el signo no es consistente entre ciudades. En
seis ciudades el nivel nocturno es negativo y en cinco su valor absoluto queda
por debajo de su propio ruido interanual.

La tendencia nocturna no es analizable en ningún caso: con un ruido de 0,19 °C y
pendientes cuya mediana es de +0,03 °C/década, la longitud mínima de bloque
detectable que exige la ecuación del protocolo supera la longitud de la serie.

La decisión que se adopta es incluir la noche **como nivel multianual por
ciudad, con su contraste de consistencia declarado, y no reportar tendencia
nocturna**. Lo que se publica no es una magnitud sino la ausencia de una: a la
resolución de 1 km, la isla de calor superficial nocturna de las ciudades
amazónicas no es consistentemente positiva entre ciudades. Cuatro razones
sostienen la inclusión.

La primera es que el coste es cero y la omisión sería llamativa, porque la fase
nocturna es la primera pregunta que un revisor hace ante un trabajo de isla de
calor, y dejarla sin respuesta cuando el dato está en disco es indefendible.

La segunda es que un resultado negativo bien acotado vale más que una magnitud
pequeña mal defendida. Decir que el nivel nocturno es de +0,31 °C invita a
tratarlo como una medida; decir que es positivo en doce de dieciocho ciudades y
que el signo no es consistente dice lo que los datos sostienen.

La tercera es que el antecedente peruano directo reporta la fase nocturna
—Ángeles Suazo et al. (2019) dan 0,80 °C nocturnos para Iquitos frente a
1,51 °C diurnos—, y este trabajo obtiene 0,70 °C para la misma ciudad a 1 km, de
modo que la comparación es posible y concordante en la única ciudad donde existe
antecedente. Renunciar a ella sería retroceder respecto de lo ya publicado. Pero
conviene notar que Iquitos es una de las ciudades con nivel nocturno alto y
señal-ruido de 5,5, de las mejores del conjunto: generalizar desde ella sería
exactamente el error que el trabajo corrige al pasar de una ciudad a treinta y
una.

La cuarta es que la asimetría sostiene la interpretación física y acota lo que
el indicador permite inferir. Que la isla superficial amazónica sea esencialmente
diurna concuerda con que la SUHI tenga máximo diurno mientras la isla de calor
de aire lo tiene nocturno (Voogt y Oke, 2003), y es relevante para salud porque
la exposición nocturna —la que impide la recuperación térmica— no se deja medir
con este indicador a esta resolución.

### 3.2. La noche de resolución fina sale — REVERTIDO el 2026-12-02

Esta sección queda como registro de una decisión que ya no está en vigor. El
argumento que sigue era correcto en su premisa —los productos finos nocturnos
cubrían doce ciudades de treinta— y esa premisa dejó de ser cierta: el
2026-12-02 se descargaron ASTER y ECOSTRESS para el universo completo, con 250
noches usables en ECOSTRESS y 176 en ASTER. Con la laguna cerrada, el autor
decidió conservar el alcance nocturno y darle sección y figura propias, que son
la 3.8 y la Figura 7 del manuscrito. Lo que sí sobrevive del argumento es la
asimetría de soporte: siete noches por ciudad no sostienen un análisis de
tendencia, de modo que la noche se reporta como nivel y nunca como tendencia.

ASTER, ECOSTRESS, VIIRS y Sentinel-3 se retiran del artículo. El argumento es
acumulativo y conviene exponerlo entero, porque tres de los cuatro habían
producido ya cifras publicables.

Los productos no existen para la mayoría del universo. Ninguna de las
diecinueve ciudades incorporadas al ampliar la muestra tiene un solo año de
ASTER, ECOSTRESS ni VIIRS, de modo que cualquier cifra basada en ellos describe
las doce ciudades originales y no el universo definido. Completarlos exige
descarga de LP DAAC, que es el cuello de botella del proyecto.

Las cifras existentes están además calculadas sobre un numerador caduco. Los
cuatro productos usan el panel impermeable, que se reconstruyó el 2026-11-30
porque el anterior era del 9 de septiembre y sus insumos se regeneraron en
noviembre; en Iquitos el recuento de celdas urbanas de 1 km pasa de 71 a 62. Las
cifras nocturnas finas publicadas hasta ahora, y con ellas la concordancia de
0,27 °C entre cuatro sensores, arrastran el panel antiguo y habría que
recalcularlas antes de defenderlas.

Y lo que aportan es un refinamiento de una señal que ya es marginal. El nivel
nocturno a 1 km es de 0,31 °C con relación señal-ruido de 1,6, y su signo no es
consistente entre ciudades; medirlo mejor con sensores de 70 a 90 m mejora la
resolución espacial de una magnitud que en cinco de dieciocho ciudades no se
distingue de cero y en seis es negativa. El esfuerzo no es proporcional al
rendimiento, y el coste de oportunidad es alto, porque cada uno de esos
productos añade una cadena de insumos que hay que mantener al día.

El recorte tiene un precio que debe declararse y no disimularse: el artículo
pierde el eje de ventana horaria completo —cuatro ventanas pasan a dos, día y
noche de MODIS— y pierde la comprobación de concordancia entre sensores
independientes, que era el argumento más exigente que el registro permitía. Lo
que queda del eje de unidad de análisis es la resolución, que es el contraste
fuerte y medido, y el tramo temporal. Si en revisión se exigiera el eje horario
completo, los productos están descargados para doce ciudades y la ampliación es
una decisión de descarga, no de método.

### 3.3. La deriva orbital de Terra y Aqua, y por qué se conserva la ventana estable

Al quedar MODIS como único sensor grueso y única fuente de la fase nocturna, la
deriva de la hora de paso deja de ser una nota y pasa a ser el riesgo central
del diseño. Medida sobre las 296 037 adquisiciones de
`adquisiciones_multisensor.csv`, la magnitud es la siguiente:

| plataforma | fase | 2000-2021 | 2025 | deriva |
|---|---|---:|---:|---:|
| Terra | día | 10,53 h | 9,34 h | −1,19 h |
| Terra | noche | 22,67 h | 21,49 h | −1,18 h |
| Aqua | día | 13,72 h | 14,88 h | +1,15 h |
| Aqua | noche | 1,59 h | 2,78 h | +1,18 h |

Las dos plataformas derivan en sentidos opuestos y por magnitudes casi
idénticas, y el compuesto anual las promedia: `modis.annual_daynight` construye
la banda diurna como la media de MOD11A1 y MYD11A1. La consecuencia es que la
hora media muestreada apenas se mueve —12,12 h en la ventana estable y 12,11 h
en 2025— mientras la dispersión de horas crece de 3,19 h a 5,54 h. El efecto
esperable es por tanto de segundo orden: no un desplazamiento del muestreo, que
sesgaría el nivel, sino un ensanchamiento de su reparto horario, que actuaría
sobre la varianza.

Esa distinción es contrastable, y se contrastó con la misma maquinaria que la
discontinuidad instrumental de 2013. Un desplazamiento del muestreo produciría
un salto de nivel común a todas las ciudades entre 2000-2021 y 2022-2025; un
ensanchamiento produciría mayor varianza sin salto común. Sobre las dieciocho
ciudades, el salto mediano diurno es de +0,115 °C con cinco de dieciocho
negativos (p = 0,096) y el nocturno de +0,012 °C con nueve de dieciocho
negativos (p = 1,000). No se detecta salto común en ninguna de las dos fases, y
el reparto nocturno de signos es exactamente simétrico. El cociente entre el
ruido del tramo derivado y el del estable tiene mediana de 0,74 en el día y 0,70
en la noche, de modo que tampoco se detecta el aumento de varianza; con cuatro
años frente a veintidós, la lectura prudente es que no se detecta aumento, no
que haya disminución.

Pese a esa evidencia, **se conserva la restricción a la ventana de hora estable
2000-2021 para todas las cifras de MODIS, incluidos los niveles**, y no solo
para las tendencias como permitía el protocolo general. Tres razones lo
justifican y conviene dejarlas escritas, porque la decisión es más conservadora
de lo que los datos exigen.

La primera es que la cancelación es una propiedad del compuesto de dos
plataformas, no del instrumento. Vale mientras el compuesto promedie Terra y
Aqua, y deja de valer el día que una de las dos falte. Terra salió de la
constelación en 2022, de modo que la garantía que sostiene el argumento es
precisamente la que está en vías de desaparecer, y una serie que se extienda en
el futuro heredará el problema sin la compensación.

La segunda es que la ausencia de salto común descarta un artefacto compartido
pero no uno modulado por la geometría de cada ciudad. Tres ciudades muestran
saltos diurnos grandes y del mismo signo —Tarapoto +0,98 °C, Pucallpa +0,85 y
Puerto Maldonado +0,79— que no parecen ruido; con cuatro puntos no se puede
separar un cambio real de superficie de un efecto de deriva dependiente de la
forma de la mancha urbana.

La tercera es el coste, que es bajo: cuatro años de veintiséis, un 15 % de la
serie de MODIS, y ninguno de ellos necesario para el papel que MODIS cumple en
el artículo, que es el contraste de escala y el nivel nocturno, no una serie
temporal. Renunciar a un 15 % de la serie gruesa para no tener que defender un
supuesto de cancelación es un intercambio favorable.

Landsat no está afectado: su hora local de paso es plana entre 9,9 h y 10,2 h en
los cuarenta y un años, de modo que la serie principal del artículo conserva
1985-2025 completo.

---

## 4. El indicador y la unidad de análisis que quedan

La SUHI se define como en el protocolo general, sobre la superficie impermeable
del año y contra bosque estable de referencia, y se sigue descomponiendo en sus
dos términos de nivel, porque esa descomposición es la que sostiene la
conclusión de que el bosque de control no es estable. Se reportan dos
estadísticos de la distribución diurna: la mediana, que caracteriza la ciudad, y
el percentil 95 del dominio impermeable, que caracteriza la exposición a la cola
cálida. Ambos son estadísticos de la misma serie diurna y no añaden insumos.

La unidad de análisis se declara sobre dos ejes en lugar de tres. En
**resolución**, Landsat a 30 m es la serie principal y MODIS a 1 km el
contraste; el paso de una a otra reduce el nivel a algo más de la mitad, que es
un resultado del trabajo y no un detalle. En **tramo temporal**, el bloque
mínimo detectable se obtiene de la ecuación del protocolo con el ruido medido en
cada serie, y la presentación es por década y por era instrumental. El eje de
**hora de paso** queda reducido a la pareja día-noche de MODIS, declarada como
tal.

Las eras instrumentales del registro Landsat —L5/L7 hasta 2012 y L8/L9 desde
2013— se mantienen como marco de estimación obligatorio, porque la
discontinuidad medida en la transición de 2013 afecta a la propia SUHI y no solo
a sus términos de nivel. El contraste de discontinuidad con placebos sobre el
año de corte sigue siendo parte del método.

Sobre los índices derivados, el UTFVI se conserva únicamente como nota
metodológica sobre la saturación del indicador en régimen amazónico, no como
sección de resultados. Está calculado para las treinta ciudades y su valor
es negativo en el sentido útil: muestra que una escala calibrada contra la media
de escena no discrimina cuando la escena es bosque. Esa advertencia cabe en un
párrafo y no justifica una sección.

---

## 5. Universo y muestras declaradas

El universo son las treinta ciudades amazónicas con serie homogénea
1985-2025, más Chachapoyas, Bagua Grande y Jaén como controles externos al
criterio de región natural. La serie diurna de Landsat las cubre a todas, y es
la que sostiene las tendencias, la descomposición, el contraste de la hipótesis
de expansión y la exposición al extremo.

La serie de MODIS no cubre el universo, y la razón es física y no de
disponibilidad: está reconstruida para las treinta y cuatro localidades, pero la
SUHI a 1 km exige que los dos dominios conserven celdas suficientes de ese
tamaño, lo que depende del tamaño de la mancha urbana y de la geometría de la
referencia. Una celda de MODIS cubre cien hectáreas y, al exigirse que al menos
la mitad de su superficie esté cubierta por la máscara de 30 m, las manchas
urbanas pequeñas no generan ninguna celda aunque el dato térmico exista.

El mínimo de celdas por dominio se fijó en cinco, bajándolo desde diez. La
razón es que el valor de diez contradecía la regla escrita del propio protocolo,
que declara marcar como soporte débil a la ciudad con pocas celdas y reservar la
condición de no resoluble para la que tiene cero; con diez, toda ciudad de una a
nueve celdas quedaba anulada en silencio. El barrido de umbrales mide el efecto
de cada opción:

| exigencia | ciudades amazónicas que resuelven |
|---|---:|
| 50 % de cobertura, mínimo 10 celdas | 10 |
| 50 % de cobertura, mínimo 5 celdas (adoptado) | 18 |
| 50 % de cobertura, mínimo 3 celdas | 21 |
| 30 % de cobertura, mínimo 10 celdas | 20 |

Se bajó el mínimo de celdas y no la fracción de cobertura, y la distinción es
deliberada. Reducir el mínimo no altera qué es una celda urbana: sigue siendo
una celda mayoritariamente impermeable, y solo se acepta estimar la mediana con
menos. Reducir la fracción al 30 % redefiniría el indicador, porque una celda
cubierta en un tercio mezcla ciudad y entorno en el mismo píxel y diluye
precisamente el contraste de escala que el artículo mide; sería medirlo con una
regla que ya incorpora parte del efecto.

El reparto resultante, sobre las treinta ciudades amazónicas del universo
—Quillabamba sale de él el 2 de diciembre de 2026 por soporte insuficiente de su
referencia a 30 m, no por su geometría a 1 km—, es el siguiente:

| situación a 1 km | amazónicas |
|---|---:|
| resuelven con cinco celdas o más en ambos dominios | 18 |
| entre una y cuatro celdas en algún dominio | 5 |
| ninguna celda en uno de los dos dominios | 7 |

La restricción se reparte de forma asimétrica entre los dos dominios, y esa
asimetría es informativa. En las ciudades de llanura el dominio que falla es el
urbano, porque su mancha construida no alcanza los diez kilómetros cuadrados
contiguos que exige la cobertura mayoritaria; Aucayacu con cuatro celdas,
Contamana con cuatro y Nauta con cinco son los casos claros. En las de selva
alta falla el forestal, y por el motivo opuesto: La Merced, Mazamari, Pangoa,
Pichanaqui, Satipo, San Ramón y Oxapampa tienen cero celdas de bosque porque la
referencia está fragmentada en laderas y no forma parches de un kilómetro
—Quillabamba era la octava de esta lista y ya no está en el universo—. Tarapoto
es el caso extremo, con cincuenta y una celdas urbanas y solo seis de bosque.

Esas siete ciudades sin referencia forestal a 1 km quedarán fuera de la serie
gruesa con cualquier umbral razonable, y conviene presentarlo como resultado y
no como laguna: la dependencia de escala del indicador no es solo de magnitud
sino de existencia, porque hay ciudades para las que la SUHI a 1 km no está
definida. Es un argumento directo a favor de medir a 30 m en este régimen.

Las dieciocho ciudades que resuelven siguen siendo las de mancha urbana mayor,
de modo que no constituyen una muestra aleatoria del universo: las cifras de
contraste de escala y de ruido describen ese subconjunto, y su extrapolación al
resto es un supuesto que debe declararse junto a la cifra.

---

## 6. Correspondencia con los productos en disco

La variante no necesita ningún producto que no esté ya generado. La serie diurna
homogénea de Landsat existe para las treinta ciudades amazónicas y los
tres controles, con las máscaras impermeables anuales de MapBiomas colección 4 y
la referencia forestal de Dynamic World descrita en el manuscrito; la
descomposición en términos de nivel y los drivers de cobertura están
regenerados bajo la misma colección; y la serie de MODIS día y noche se
reconstruyó para las treinta y cuatro localidades sobre el panel impermeable
corregido.

Los productos nocturnos finos ya no son material de un trabajo posterior
(3.2): ASTER y ECOSTRESS existen para las treinta ciudades desde el 2026-12-02 y
entran en el artículo con sección y figura propias. La pregunta que se dejaba
para después —si la isla de calor nocturna tiene estructura espacial que una
celda de 1 km no resuelve— se responde ahora en parte: los dos sensores finos
coinciden en el signo en diecinueve de veintiocho ciudades y discrepan una
mediana de 0,36 °C, de modo que el agregado es interpretable y el ordenamiento
entre ciudades no lo es con este soporte. Lo que queda para un trabajo posterior
es la estructura intraurbana de esa señal nocturna, que exige más noches por
ciudad que las que ninguno de los dos sensores ofrece hoy.

---

## 7. Lo que el recorte cambia en el manuscrito actual — NO APLICADO

Esta sección describe un recorte que el autor descartó el 2026-12-02 al cerrarse
la laguna de descarga (3.2). Se conserva porque documenta qué dependía de los
sensores nocturnos, y por tanto qué habría que rehacer si alguna vez se
retiraran. Lo que el manuscrito hizo en su lugar fue lo contrario: separar la
escala diurna (3.7) del nivel nocturno (3.8), que pasa a ser resultado propio
con su figura.

Sobre `MANUSCRITO_RAET_v5_universo30.md`, aplicar esta variante implica retirar
la sección de patrón multisensor y su figura, las dos tablas que contienen la
serie paralela de Sentinel-3 y el contraste entre fases y clases de resolución,
y la afirmación de concordancia entre cuatro sensores nocturnos. La sección de
unidad de análisis por sensor se reduce a Landsat y MODIS. El contraste
día-noche sobrevive en forma de un párrafo con el nivel nocturno de MODIS y su
relación señal-ruido, y la Tabla 3 puede incorporar una columna con ese nivel
para las dieciocho ciudades que lo resuelven.

El título, que ya no lleva recuento de ciudades, no necesita cambio; el subtítulo
metodológico sí, porque enumera tres aportaciones y una de ellas —la detección
de artefactos instrumentales— se apoyaba en parte en los sensores retirados. Dos
de los tres artefactos documentados, la discontinuidad de 2013 y la agregación
por presencia en lugar de fracción de área, son de Landsat y de la rejilla
gruesa y sobreviven intactos; el tercero, la deriva orbital conjunta de MODIS y
ASTER, pierde su mitad de ASTER y queda como deriva de MODIS, que sigue siendo
pertinente porque MODIS permanece en el diseño.
