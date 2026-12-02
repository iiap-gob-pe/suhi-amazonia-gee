# De dónde sale cada umbral de los criterios de selección

**Fecha:** 2026-11-18 · **Deriva:** `analisis_umbrales_criterios.py`, sobre los
datos del propio proyecto · **Salidas:** `data/umbrales/`

---

## 1. El problema que este documento resuelve

El protocolo decía que el universo se define con «criterios técnicos
explícitos, no discrecionales». Lo primero era verdad —los criterios estaban
escritos— pero lo segundo no: **los valores eran convenciones heredadas**.
Nadie podía decir por qué 20 000 habitantes y no 15 000, ni por qué ~1 km² y
no 5 km². Un revisor con ganas lo tumbaría en una línea.

Aquí cada umbral se deriva de una cantidad medida, o se declara explícitamente
como decisión de política cuando la física no lo fija. Donde la medición
contradice el valor heredado, se dice.

## 2. La tolerancia, que es la única elección libre

Todo umbral de precisión necesita un listón. Usar uno inventado trasladaría la
arbitrariedad un escalón más abajo, así que se usa **una cantidad ya medida en
el proyecto**: el ruido interanual del SUHI de la serie Landsat,

> **σ_interanual = 1,16 °C** (mediana de las 15 ciudades,
> `ruido_landsat_modis.csv`, columna `landsat_ruido_C`)

Exigir a un criterio de selección que garantice un error menor que el ruido con
el que ya convivimos sería pedirle al dato más precisión de la que tiene. Este
es el único número elegido, y está medido, no supuesto.

---

## 3. C1 — Dominio amazónico

**Valor: el punto cae dentro del polígono de la región natural Selva.**

No es un umbral numérico, así que no hay nada que derivar: es una pertenencia a
un polígono oficial. Lo que sí hay que justificar es **la elección de la
cartografía**, y está en §2 de la metodología y en `data/LEEME.md`. En resumen:

- Sustituye a las bandas de altitud (<400 m / 400–1 000 m) porque aquéllas no
  declaraban sobre qué superficie se medía la cota, y La Merced (1 464 m de
  mediana del AOI) incumplía su propio criterio mientras se contaba dentro.
- Las dos cartografías oficiales disponibles no coinciden en el piedemonte:
  821 candidatos caen en ecorregión amazónica del MINAM y 471 en la región
  natural Selva (456 comunes). Se usa la región natural y se declara.

**Fuente:** GEOPERÚ (PCM–SGTD, IDE PERÚ), capa `peru_regiones_`, REG0305.

---

## 4. C2 — Consolidación urbana

> **Este criterio era el C3 y pasó a ser el C2 el 2026-11-18.** El orden no es
> cosmético: la mancha urbana contigua **define** la aglomeración, y la
> aglomeración es el recinto sobre el que se suma la población censada del C3.
> Evaluar el umbral poblacional antes que la mancha obligaría a decidir sobre
> qué recinto se cuenta la población sin tener todavía el recinto.

**Valor heredado: mancha contigua ≥ ~1 km². Valor derivado: ≥ 0,49 km² para
Landsat. El umbral heredado es correcto y conservador.**

### 4.1 El argumento que manda: píxeles mixtos

Una mancha urbana pequeña no tiene interior: todos sus píxeles térmicos son
mezcla de ciudad y entorno, y la mediana urbana queda sesgada hacia el entorno.
Una mancha compacta de lado *L* píxeles pierde el anillo exterior por mezcla
espectral y conserva (L−2)² píxeles puros. Pedir que **al menos la mitad del
área sea interior puro** exige L ≥ 7, porque (5/7)² = 51 %.

De ahí sale el área mínima, que **depende solo de la resolución del sensor
térmico**:

| Sensor | Resolución térmica | Área mínima (L ≥ 7) |
|---|---:|---:|
| Landsat TIRS/TM/ETM+, nativa | 100 m | **0,49 km²** |
| Landsat remuestreado a la malla óptica | 30 m | 0,04 km² |
| **MODIS / VIIRS** | **1 000 m** | **49 km²** |

El umbral heredado de ~1 km² es **el doble del mínimo** para Landsat a su
resolución térmica nativa: está bien puesto y con margen. **Se mantiene en
1 km²**, ahora derivado y no asumido.

### 4.2 La consecuencia que no estaba vista: MODIS no sirve aquí

Con 49 km² de mancha mínima, **ninguna ciudad amazónica peruana cumple el
requisito para un SUHI basado en MODIS o VIIRS**: de las 161 aglomeraciones
medidas, **cero** alcanzan 49 km². La mayor, Pucallpa, tiene 44,5 km² de mancha
GHSL (76 km² de impermeable según la máscara propia del pipeline, que es más
laxa); Iquitos, 26 km².

Esto explica de forma física algo que el proyecto ya veía en los números: el
SUHI MODIS de Iquitos es 3,38 °C frente a 8,31 °C del Landsat. **No son dos
medidas discrepantes de lo mismo: la de MODIS está diluida por píxeles mixtos
por construcción.** Hay que declararlo así en el manuscrito y no promediar ni
comparar las dos escalas sin esa advertencia.

### 4.3 La lectura más exigente, y por qué no se adopta

Un segundo criterio posible es pedir que la **mediana** de la LST urbana tenga
un error estándar por debajo de la tolerancia. Como la LST está fuertemente
autocorrelacionada, el tamaño efectivo de muestra no es el número de píxeles:
hay que estimar el alcance de decorrelación con un semivariograma (tras quitar
la tendencia de gran escala, o el variograma mide el gradiente térmico de la
ciudad entera y no su textura).

Medido sobre las 15 ciudades en 2020: desviación local 1,85–3,68 °C, alcance de
decorrelación 1,1–8,3 km, y área mínima resultante con mediana de **30,7 km²**
y p90 de **184 km²**. Por esa vara, **solo Pucallpa y Tarapoto** tendrían
mancha suficiente.

No se adopta como criterio de inclusión por dos razones: la mancha no es una
muestra de una población mayor sino la ciudad entera, de modo que el «error
estándar» mide reproducibilidad entre ciudades comparables y no error de
estimación; y aplicarlo dejaría el estudio en dos ciudades. **Sí se reporta
como medida de incertidumbre espacial** del SUHI de cada ciudad, que es su
lugar correcto.

---

## 5. C3 — Umbral poblacional

> **Era el C2 y pasó a ser el C3** por la razón del cuadro anterior. Se mide
> **sobre la aglomeración que delimita C2**, no sobre el centro poblado suelto.

**Valor heredado: ≥ 20 000 hab. Valor derivado: la física pide ≈ 7 500 y la
norma peruana dice 5 001. Se mantiene 20 000, pero cambia su estatus: es un
criterio de alcance, no de validez física, y así hay que declararlo.**

### 5.1 La relación entre población y mancha, medida aquí

Con las 161 aglomeraciones del universo que tienen población censal y mancha
medida:

> **log₁₀(mancha km²) = −3,682 + 0,935 · log₁₀(población)**
> r = 0,939 · sd de residuos = 0,198 dex · n = 161

Es una alometría urbana muy ajustada, con exponente 0,935 (la superficie
construida crece casi proporcionalmente a la población). Permite **convertir el
requisito del sensor en un requisito de población**:

| Requisito de mancha | Población con la que la mancha mediana lo alcanza | Población con la que lo supera el 90 % de las ciudades |
|---|---:|---:|
| 0,49 km² (Landsat térmico) | 4 028 hab. | **7 519 hab.** |
| 1,00 km² (umbral del protocolo) | 8 635 hab. | **16 119 hab.** |
| 49 km² (MODIS) | 553 371 hab. | 1 032 986 hab. |

**El umbral de 20 000 habitantes garantiza C2 con holgura**: a ese tamaño la
mancha mediana es 2,2 km², y con 90 % de confianza supera 1,2 km². Es
coherente, no contradictorio. Pero **no es el mínimo físico**: ése está en
≈7 500 hab.

### 5.2 Lo que dice la norma peruana

El Reglamento de la Ley de Demarcación y Organización Territorial
(**D.S. 019-2003-PCM, Artículo 9**) fija las categorías por población
concentrada:

| Categoría | Población |
|---|---|
| Población dispersa | < 150 |
| Caserío | 151 – 1 000 |
| Pueblo | 1 001 – 2 500 |
| Villa | 2 501 – 5 000 |
| **Ciudad** | **5 001 – 500 000** |
| Metrópoli | > 500 001 |

Legalmente, **«ciudad» en el Perú empieza en 5 001 habitantes**. El umbral de
20 000 es cuatro veces el legal.

Conviene saber además que **las categorías de la capa del IGN están
desactualizadas** respecto del censo: Bajo Pichanaqui figura como PUEBLO y
tiene 20 689 habitantes (legalmente sería ciudad), y al revés hay CIUDADES del
IGN con menos de 1 000 habitantes censados. La categoría del IGN sirve para
acotar el universo de partida; **no sustituye al dato de población**.

### 5.3 Lo que dice la señal térmica

Ajustando el SUHI observado contra la población de la aglomeración en las 12
ciudades amazónicas procesadas:

> **SUHI = −3,27 + 1,96 · log₁₀(población)** · r = 0,653 · n = 12
> **SUHI = 4,35 + 2,10 · log₁₀(mancha km²)** · r = 0,696 · n = 12

La mancha explica la señal algo mejor que la población, lo que es coherente con
que el SUHI sea un fenómeno de superficie. Extrapolando el ajuste poblacional,
el SUHI caería por debajo de 2σ_interanual (2,32 °C) hacia los **≈700
habitantes**: es decir, **la física no exige 20 000 ni de lejos**. Incluso
pueblos pequeños tienen SUHI medible siempre que tengan mancha suficiente.

Esto coincide con la literatura, que describe la dependencia del UHI con el
tamaño como logarítmica o potencial sin umbral inferior: Oke (1973) ajusta la
intensidad a la raíz cuarta de la población, y Zhou et al. (2017) encuentran
que el tamaño de ciudad explica la mayor parte de la varianza del SUHI entre
ciudades europeas.

### 5.4 El anclaje normativo del 20 000, y lo que NO es

Un borrador anterior de este documento decía que 20 000 era el umbral de
«relevancia para la política urbana y de salud». **Eso no tenía fuente y se ha
retirado**: era exactamente el mismo defecto que este documento viene a
corregir. Lo que sí hay, comprobado en el texto oficial, es esto.

**El Sistema Nacional de Centros Poblados (SINCEP)**, Reglamento de
Acondicionamiento Territorial y Desarrollo Urbano Sostenible
(**D.S. 022-2016-VIVIENDA, art. 11**), ordena las ciudades del Perú en rangos
por población:

| Rango | Categoría | Población |
|---|---|---|
| 3.º | Ciudad Mayor Principal | más de 250 000 |
| 4.º | Ciudad Mayor | 100 001 – 250 000 |
| 5.º | Ciudad Intermedia Principal | 50 001 – 100 000 |
| **6.º** | **Ciudad Intermedia** | **20 001 – 50 000** |
| 7.º | Ciudad Menor Principal | 10 001 – 20 000 |
| 8.º | Ciudad Menor | 5 001 – 10 000 |

**20 000 habitantes es exactamente el límite entre «ciudad menor principal» y
«ciudad intermedia»** en el sistema oficial con el que el Estado peruano
organiza su red de ciudades para planificar. Ése es el anclaje del umbral, y es
verificable.

**Lo que el 20 000 NO es, y conviene no afirmarlo:**

- **No es el umbral que activa el instrumento de planificación.** El mismo
  reglamento asigna el **Plan de Desarrollo Urbano (PDU) a las ciudades de más
  de 5 000 habitantes** y el Esquema de Ordenamiento Urbano a los centros
  poblados de hasta 5 000. Si el criterio se alineara con el instrumento de
  planificación —que es el documento donde aterrizaría un hallazgo de isla de
  calor—, **el umbral sería 5 000, no 20 000**. Fuentes que circulan por
  internet sitúan el PDU en 20 001–500 000 habitantes; el texto oficial
  descargado dice 5 000, y es el que vale.
- **No tiene respaldo en normativa de salud.** No se ha encontrado ninguna
  fuente —peruana, de la OMS o de la OPS— que fije 20 000 habitantes como
  umbral de relevancia sanitaria frente al calor. Mientras no aparezca, **el
  argumento de salud no debe usarse** para sostener este número.

### 5.5 ¿Por qué cortar en «ciudad intermedia» y no en «ciudad menor principal»?

Es la pregunta correcta, y **el corte en 20 000 no sobrevive a ella**. El rango
6.º es un límite de tabla: quedarse ahí en vez de en el 7.º sería elegir una
fila, no un argumento. Hay dos criterios que sí distinguen, y los dos apuntan
al mismo sitio, que no es 20 000.

**Primero, lo que el SINCEP dice que cada rango HACE.** El Artículo 10 del
RATDUS, Cuadro N.º 01, asigna a cada rango una función en el sistema de
ciudades, y ahí está la frontera real:

| Rango | Categoría | Población | **Función en el SINCEP** |
|---|---|---|---|
| 3.º–6.º | Mayor Principal … Intermedia | > 20 000 | **Centro Dinamizador** |
| **7.º** | **Ciudad Menor Principal** | **10 001 – 20 000** | **Centro Dinamizador** |
| 8.º | Ciudad Menor | 5 001 – 10 000 | Centro **Secundario** |
| 9.º | Villa | 2 501 – 5 000 | Centro **Secundario** |

La ciudad menor principal **es centro dinamizador**, igual que la intermedia.
El cambio de función ocurre en el **rango 8.º**, a los 10 000 habitantes, donde
el reglamento pasa a describirla como «*un centro secundario que desempeña
funciones de servicios de apoyo a la producción localizada y funciones
complementarias a los centros poblados del distrito al que pertenece*». Es
decir: deja de ser un nodo urbano autónomo. **Funcionalmente, la frontera del
SINCEP está en 10 000, no en 20 000.**

**Segundo, lo que aguanta el sensor.** Con la alometría de §5.1, la mancha
esperada por tamaño de ciudad:

| Población | Mancha mediana | El 90 % supera | ¿Pasa el mínimo Landsat (0,49 km²)? |
|---:|---:|---:|:--|
| 2 500 | 0,31 km² | 0,17 km² | no |
| 5 000 | 0,60 km² | 0,33 km² | **no** |
| 7 500 | 0,88 km² | 0,49 km² | justo |
| **10 000** | **1,15 km²** | **0,64 km²** | **sí** |
| 20 000 | 2,19 km² | 1,22 km² | sí, con holgura |

A los 10 000 habitantes el 90 % de las ciudades supera el mínimo del térmico
Landsat; a los 5 000 **no** (0,33 km², por debajo de 0,49). **Físicamente, la
frontera también está en 10 000.**

Los dos criterios —el funcional del SINCEP y el del sensor— caen en el mismo
punto por razones independientes. Eso es un umbral, no una fila de tabla.

**Y lo que cuesta, medido.** Bajar C3 de 20 001 a 10 001 añade **14
aglomeraciones** al conjunto procesable (de 17 a 31). Las catorce tienen ya
**mancha ≥ 1 km²**, o sea que **ninguna cae por C2**:

Nauta (19 561), Contamana (17 429), Aucayacu (16 929), **Tocache (15 752)**,
Aguaytía (15 587), Mazamari (15 454), Segunda Jerusalén-Azunguillo (14 884),
Soritor (14 310), Atalaya (12 946), Bellavista (12 117), Pichari (12 050),
Lamas (11 165), Villa Rica (11 036) y Oxapampa (10 887).

**Nótese que Tocache está en esa lista.** Con C3 = 20 000 la duodécima ciudad
del estudio queda fuera de su propio protocolo por 4 248 habitantes; con
C3 = 10 001 vuelve a entrar por la puerta, no por excepción.

### 5.6 Qué se decide

**Decisión tomada el 2026-11-18 y ya aplicada en el código: C3 = 10 001
habitantes**, anclado en el rango 7.º del
SINCEP: el estudio cubre **las ciudades que el Estado peruano reconoce como
centros dinamizadores** de su red urbana. Es el rango más bajo que conserva esa
función y el más bajo cuyo tamaño de mancha supera, con 90 % de confianza, el
mínimo que exige el sensor térmico.

Mantener 20 000 es defendible solo como **recorte de alcance explícito** («el
estudio se limita a ciudades intermedias y mayores»), nunca como requisito
técnico, y a costa de dejar fuera a Tocache y a trece ciudades que cumplen
todo lo demás.

**Dónde parar por abajo está igual de fundamentado:** el rango 8.º queda fuera
por las dos vías a la vez —el SINCEP lo degrada a centro secundario y la
mancha no alcanza el mínimo del sensor con 90 % de confianza—, así que **no se
baja a 5 001** aunque sea el umbral legal de «ciudad» y el del PDU.

**De paso, los niveles N1–N3 del protocolo conviene alinearlos al SINCEP:** N1
(≥250 000) coincide con «ciudad mayor principal» y N3 (20 000–50 000) con
«ciudad intermedia», pero N2 (50 000–250 000) junta dos rangos oficiales
—«ciudad intermedia principal» y «ciudad mayor»— sin motivo. Con C3 = 10 001
habría además que añadir un N4 para el rango 7.º.

**Dato citable que apareció de paso:** el RATDUS (art. 11.1) designa
**Iquitos** y **Pucallpa** como **Metrópolis Regionales**, cabeceras del
Macrosistema Norte y del Macrosistema Centro respectivamente. Son las dos
únicas ciudades amazónicas con esa jerarquía.

Como consecuencia se añade una **segunda banda documentada**: las
aglomeraciones de **7 500 a 20 000 habitantes cumplen los requisitos físicos**
(mancha ≥0,49 km² con 90 % de confianza) y quedan registradas como universo
ampliado disponible, sin procesar. En el universo actual son 55 aglomeraciones
con mancha ≥0,49 km² frente a las 36 que superan 1 km².

---

## 6. C4 — Viabilidad del registro satelital

**Valor heredado: ≥ 5 escenas Landsat útiles al año. Valor derivado: 5 es el
suelo correcto; 10 es donde la mejora se agota. Se mantiene 5 para incluir y se
fija 10 para «tratamiento temporal completo».**

El proyecto ya había calculado, para cada ciudad y año, el **sesgo de muestreo
estacional** del SUHI: cuánto se desvía el SUHI anual por el reparto de las
escenas entre meses (`sesgo_muestreo_multiciudad.csv`). Cruzándolo con el número
de escenas Landsat de ese año (488 pares ciudad-año):

| Escenas en el año | Casos | \|sesgo\| medio | \|sesgo\| p90 |
|---|---:|---:|---:|
| 3 – 4 | 58 | 0,362 °C | **0,752 °C** |
| 5 – 6 | 62 | 0,277 °C | **0,584 °C** |
| 7 – 9 | 105 | 0,251 °C | 0,463 °C |
| 10 – 14 | 115 | 0,204 °C | 0,387 °C |
| 15 – 24 | 110 | 0,176 °C | 0,387 °C |
| 25 o más | 38 | 0,107 °C | 0,215 °C |

La lectura es directa:

- Con **menos de 5 escenas** el sesgo p90 supera 0,75 °C, que es **dos tercios
  del ruido interanual**: el muestreo deja de ser despreciable frente al
  fenómeno.
- A partir de **5 escenas** el p90 baja a 0,58 °C, **la mitad de σ_interanual**.
  Ése es el suelo defendible, y coincide con el valor heredado.
- La curva **se aplana en 10–14 escenas** (p90 = 0,387 °C) y ya no mejora hasta
  los 25. Diez escenas es donde está el codo.

Si se midiera solo contra σ_interanual = 1,16 °C, bastarían 3 escenas. Se
rechaza ese criterio por laxo: el sesgo de muestreo es un error **sistemático**
y no debe consumir el presupuesto de error completo del ruido aleatorio. El
listón de medio σ es el que sostiene las 5 escenas.

---

## 7. C5 — Datos térmicos mínimos

**Valor heredado: «muestra suficiente para un diagnóstico defendible», sin
número. Valor derivado: la serie necesita ~48 años para detectar una tendencia,
y solo tenemos 41.**

De `ruido_landsat_modis.csv`, que combina el ruido interanual con la pendiente
de cada ciudad, salen los años necesarios para que la tendencia sea
distinguible del ruido:

> mediana **48 años** · p75 **54 años** · máximo 134 años

La serie disponible es de **42 años (1985–2026)**. Es decir: **para la mayoría
de las ciudades, la tendencia individual no es detectable con la serie
existente**, y eso no se arregla con más criterios de selección.

> *Nota sobre una de esas cifras.* El máximo de 134 años —y cualquier valor
> extremo de esa lista— sale de dividir por una pendiente casi nula, no de una
> carencia de dato: una ciudad cuya tendencia real es ~0 necesita infinitos
> años para que se distinga de 0. Son artefactos del cociente y no deben
> leerse como un diagnóstico de calidad de esa serie.

### 7.1 Las dos constantes, ahora medidas

> **Corrección.** La versión anterior de este apartado suponía
> **σ ≈ 1,17 °C** y años **independientes**. Ambos supuestos eran inexactos.
> Medidos sobre las series del estudio:
>
> | cantidad | supuesto anterior | **medido** |
> |---|---|---|
> | σ interanual del SUHI, sin tendencia | 1,17 °C | **0,86 °C** (mediana entre ciudades) |
> | autocorrelación r₁ de los residuos | 0 (independencia) | **+0,162** |
> | factor de inflación de varianza f = (1+r₁)/(1−r₁) | 1,00 | **1,39** |
>
> Los dos errores van en direcciones opuestas y casi se cancelan: el error
> estándar del nivel con 10 años es σ·√(f/10) = **0,32 °C**, por debajo del
> objetivo de 0,37 °C que se había fijado. **El umbral de 10 años sobrevive,
> pero el argumento que lo sostenía era equivocado**, y queda sustituido por
> este. r₁ se calcula sobre los residuos de Theil-Sen —no sobre la serie
> cruda, que confundiría tendencia con persistencia— y solo entre pares de
> años genuinamente consecutivos.

### 7.2 Lo que se adopta

La consecuencia metodológica es que **C5 debe formularse sobre lo que sí es
defendible** —el nivel multianual del SUHI y los cambios por bloques largos— y
**no sobre tendencias anuales por ciudad**. Queda fijado así:

- **C5a (inclusión):** **≥ 10 años válidos y ≥ 3 en cada década**, para que el
  nivel multianual tenga error estándar ≤ 0,32 °C y no se apoye en un solo
  tramo de la serie. Un año es válido según el criterio de **anomalía fría
  relativa al propio sitio** (§7.5 de la metodología), que sustituyó al umbral
  absoluto de 27 °C: aquel medía altitud y no nube (Spearman −0,96 entre la
  LST del bosque y la tasa de descarte) y cribaba por el nivel absoluto de la
  referencia rural, que es justo lo que la resta urbano−bosque ya cancela sola.
  **Pasan 28 de las 34 ciudades con serie.**
- **C5b (declaración):** las tendencias por ciudad se reportan **con su
  potencia**, y se declara qué análisis admite cada serie. El salto mínimo
  detectable entre dos bloques de k₁ y k₂ años válidos, con α = 0,05 bilateral
  y potencia 0,80, es `Δ = 2,80·σ·√f·√(1/k₁+1/k₂)`. De ahí:

  | Análisis | Requisito | Δ detectable | Ciudades |
  |---|---|---|---|
  | nivel y tendencia larga | ≥10 años, ≥3/década | — | **28** |
  | bloques de 20 años | ≥14 por bloque | ≈1,1 °C | **18** |
  | década a década | ≥8 en las cuatro | ≈1,4 °C | **3** |

  **El análisis década a década por ciudad no es viable, y eso es un
  resultado.** Solo La Merced, Tocache y Puerto Maldonado reúnen 8 años
  válidos en las cuatro décadas, y el cuello de botella es siempre 1985–1994
  (Landsat 5 con cobertura irregular). Pero incluso con la década *completa*
  (10 años) el salto detectable es de **1,27 °C**, mayor que el cambio decenal
  observado (~1,14 °C): una década de Landsat **no tiene potencia** para
  resolver el cambio decenal de una sola ciudad, por limpia que esté. Por eso
  el cambio temporal por ciudad se reporta en **bloques de 20 años** y las
  décadas solo sobre el **conjunto agrupado**, donde Δ cae a ~0,24 °C.
- **C5c (lo que ningún criterio arregla):** la SUHI de este protocolo es de
  **cielo claro**, y el SUHI de cielo claro sobrevalora el de todo tiempo, con
  el exceso máximo **de día, en verano y en regiones húmedas** (Zhou et al.
  2024, *GRL*) —las tres condiciones de este estudio. El nivel reportado es una
  **cota superior** y debe declararse como tal.

---

## 8. C6 — Prioridad por vulnerabilidad

Es un criterio de **ordenamiento**, no de inclusión: no altera el cálculo del
SUHI de ninguna ciudad, solo el orden del cronograma. No necesita umbral
derivado. Se mantiene la clasificación por tamaño (N1 ≥ 250 000, N2
50 000–250 000, N3 20 000–50 000), que es la del propio protocolo, y se declara
como lo que es: una ordenación operativa.

---

## 9. Resumen de lo que cambia

**Lo primero que cambia es el orden.** C2 y C3 están intercambiados respecto
del protocolo original, porque la mancha define la aglomeración sobre la que se
cuenta la población y no al revés:

| | Antes | **Ahora** |
|---|---|---|
| C2 | Umbral poblacional | **Consolidación urbana** |
| C3 | Consolidación urbana | **Umbral poblacional** |

| Criterio | Antes | Ahora | Cambia el valor |
|---|---|---|---|
| C1 | banda de altitud 400/1 000 m | polígono región natural Selva | **sí** |
| **C2** (antes C3) | ≥ ~1 km², sin fundamento | ≥ 1 km², derivado (mínimo Landsat 0,49 km², factor 2 de margen) | no |
| **C3** (antes C2) | ≥ 20 000 hab., sin fundamento | **≥ 10 001 hab.** = rango 7.º del SINCEP, el más bajo que sigue siendo *centro dinamizador* (RATDUS art. 10) y el más bajo cuya mancha supera el mínimo del sensor con 90 % de confianza. Añade 14 ciudades, **entre ellas Tocache** | **sí, aplicado** |
| C4 | ≥ 5 escenas/año | ≥ 5 para incluir, ≥ 10 para tratamiento completo | se añade el segundo nivel |
| C5 | sin número | ≥ 10 años válidos y ≥ 3 por década (anomalía relativa, no 27 °C absolutos); alcance del análisis declarado por ciudad: 28 nivel / 18 bloques de 20 años / 3 década a década | **sí** |
| C6 | ordenamiento | igual, declarado como operativo | no |

Y dos consecuencias que no son umbrales pero salen de aquí:

1. **El SUHI de MODIS/VIIRS en estas ciudades está diluido por construcción.**
   Ninguna alcanza los 49 km² de mancha que exige un sensor de 1 km. Hay que
   decirlo donde se presenten esas cifras.
2. **Las categorías del IGN no son un sustituto de la población.** Sirven para
   acotar el universo de partida; el umbral se aplica con el censo.

---

## 10. Referencias

**Regla del proyecto: nada se cita sin tenerlo descargado.** Todo documento que
sostiene un umbral está en `data/fuentes/`, con su URL, tamaño y hash SHA-256
en `data/fuentes/FUENTES_CITADAS.json`. Se repone con
`baja_fuentes_citadas.py`, que es idempotente. Así la cita se puede comprobar
aunque el portal de origen se caiga o cambie de dirección — que es lo que suele
pasar con los portales del Estado.

| Documento | Dónde está | Qué umbral sostiene |
|---|---|---|
| Ley N.º 27795 | `normativa/` | ley marco de demarcación territorial |
| **D.S. 019-2003-PCM**, art. 9 | `normativa/` | categorías de centro poblado; «ciudad» desde 5 001 (§5.2) |
| **D.S. 022-2016-VIVIENDA (RATDUS)**, arts. 9–11 | `normativa/` | rangos del SINCEP, función de cada rango, PDU desde 5 000, Iquitos y Pucallpa como Metrópolis Regionales (§5.4, §5.5) |
| INEI, Directorio de Centros Poblados 2017, 4 tomos | `inei_directorio_ccpp_2017/` | población censada por centro poblado (C3) y región natural de Pulgar Vidal |
| MINAM, Memoria del Mapa Nacional de Ecosistemas 2019 | `minam/` | base biogeográfica de Brack que respalda la cartografía de C1 |
| Zhou, Rybski & Kropp 2017 | `literatura/` | escalado del SUHI con el tamaño de ciudad (§5.3) |
| GEOPERÚ, regiones naturales | `geoperu_regiones_naturales.zip` | el polígono que ejecuta C1 |
| IGN, CCPP 1:100 000 | `ign_centros_poblados_CCPP_IGN100K.zip` | el universo que se filtra |
| MINAM, ecorregiones y límite amazónico | `minam_*.zip` | atributos y comprobación cruzada |

**Citado y no descargable** (declarado en el manifiesto para que la ausencia
sea deliberada):

- **Oke (1973)**, *Atmospheric Environment* 7(8), 769–779,
  doi 10.1016/0004-6981(73)90140-6 — de pago en Elsevier, sin versión abierta
  localizada. Sigue marcada «por verificar» y no debe entrar en el manuscrito
  hasta leerla.
- **Brack Egg (1986)** — publicación impresa sin copia abierta; su contenido
  llega al proyecto por la memoria del Mapa Nacional de Ecosistemas, que sí
  está descargada.

### Comprobadas en esta sesión

- **Perú. D.S. 019-2003-PCM**, Reglamento de la Ley N.º 27795 de Demarcación y
  Organización Territorial, Artículo 9. Copia en
  `data/fuentes/normativa/DS_019-2003-PCM_reglamento_ley_27795.pdf`
  (texto verificado: las cinco categorías y sus rangos están citados en §5.2).
- **Perú. D.S. 022-2016-VIVIENDA**, Reglamento de Acondicionamiento Territorial
  y Desarrollo Urbano Sostenible (RATDUS), Artículo 11 — rangos del Sistema
  Nacional de Centros Poblados (SINCEP) — y el artículo que asigna el Plan de
  Desarrollo Urbano a ciudades de más de 5 000 habitantes. Copia en
  `data/fuentes/normativa/DS_022-2016-VIVIENDA_RATDUS.pdf` (47 páginas; los dos
  pasajes citados en §5.4 se leyeron del texto).
- **INEI (2018).** *Censos Nacionales 2017: Directorio Nacional de Centros
  Poblados*, 4 tomos. Extraído a `data/censo2017/`: 94 920 de los 94 922
  centros poblados oficiales.
  <https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1541/>
- **GEOPERÚ / PCM-SGTD.** Regiones naturales del Perú, capa `peru_regiones_`
  (REG0305). Copia en `data/fuentes/`.
- **JRC GHSL.** GHS-BUILT-S R2023A, época 2020, 100 m
  (`JRC/GHSL/P2023A/GHS_BUILT_S/2020` en Earth Engine).
- **Datos propios del proyecto:** `ruido_landsat_modis.csv`,
  `sesgo_muestreo_multiciudad.csv`, `inventario_multisensor_multiciudad.csv`,
  `resumen_SUHI_multiciudad_v2.csv`, `areas_aoi.csv` y los ráster anuales de
  LST y máscara impermeable.

### Por verificar antes de citarlas en el manuscrito

Estas aparecen como apoyo conceptual en §5.3 y **no se han leído a texto
completo en esta sesión**; hay que comprobar cita y cifras antes de usarlas:

- **Oke, T. R. (1973).** «City size and the urban heat island». *Atmospheric
  Environment* 7(8), 769–779. — relación potencial con exponente ≈ 1/4.
- **Zhou, B., Rybski, D. & Kropp, J. P. (2017).** «The role of city size and
  urban form in the surface urban heat island». *Scientific Reports* 7, 4791.
  — escalado logarítmico con el tamaño; ≈0,4 °C al duplicar la ciudad.
- Literatura sobre el número mínimo de observaciones para un compuesto anual de
  LST: **no se encontró un valor de referencia publicado**, que es la razón de
  derivar C4 de los datos propios en §6.
