# Cuarenta años de isla de calor superficial en quince ciudades amazónicas: el aumento es real, la expansión urbana no lo explica, y la referencia forestal no es estable

## Forty years of surface urban heat island in fifteen Amazonian cities: the increase is real, urban expansion does not explain it, and the forest reference is not stable

**Rodolfo Cárdenas V.**¹

¹ Instituto de Investigaciones de la Amazonía Peruana (IIAP)

---

## Resumen

La isla de calor superficial urbana (SUHI) diurna aumenta a razón de
**+0.55 y +0.60 °C por década** según la era instrumental, en quince ciudades de la Amazonía peruana. La cifra se
sostiene sobre el argumento más exigente disponible: **se replica en las dos eras
instrumentales del registro Landsat** —L5/L7 (1985–2012) y L8/L9 (2013–2025)—,
con sensores distintos y periodos distintos, y al alza en 12 de 15 y 13 de 15
ciudades respectivamente.

La explicación intuitiva —las ciudades crecen, luego el contraste aumenta— **no
resiste el contraste con los datos**: el crecimiento del área impermeable explica
el **12 %** de la varianza entre ciudades, y el cambio decenal de cobertura menos
del **1 %**, pese a que estas ciudades multiplicaron su superficie impermeable
entre 1.6 y 5.4 veces en el periodo.

Lo que sí ocurre es que **las dos superficies se calientan y lo hacen acopladas**
(r = 0.781 y 0.825 **dentro de cada era instrumental**, no solo en el conjunto). La
superficie impermeable se calienta a +1.36 y +1.26 °C/década en cada era, y el
bosque de referencia a +0.84 y +0.34. El SUHI crece porque la superficie
impermeable **amplifica** un forzamiento compartido, con un factor que pasa de
1.47 a 1.91 entre eras.

De ahí se sigue la conclusión con más alcance: **el bosque que se usa como control
no es estable**, de modo que el SUHI mide contraste y no calentamiento. El caso
extremo es **Tingo María en la era L5/L7**: su bosque se calienta más rápido que
su superficie impermeable (+0.73 frente a +0.33 °C/década), de modo que su **SUHI
desciende mientras ambas superficies se calientan**. Un lector que solo mirase el
SUHI concluiría que la ciudad está mejorando. En la era siguiente el patrón se
invierte y su SUHI queda plano, lo que refuerza el argumento: **el signo del
indicador depende de cuál de los dos términos se mueva más deprisa**, no del
estado de la ciudad.

Estas afirmaciones exigieron establecer primero la **unidad de análisis** —hora de
paso, resolución y tramo temporal— sobre seis sensores térmicos. Hacerlo expuso
**tres artefactos que se interpretaban como propiedades físicas**, entre ellos un
escalón instrumental de **+1.02 °C** en el cambio Landsat 7→8 que el SUHI cancela
(+0.02 °C) pero que invalida cualquier tendencia de los términos por separado
ajustada sobre la serie completa.

**Palabras clave:** isla de calor superficial urbana; Amazonía; referencia
forestal; escalón instrumental; amplificación térmica; unidad de análisis.

---

## Abstract

Daytime surface urban heat island (SUHI) intensity increases at **+0.55 and +0.60 °C per
decade** across fifteen Peruvian Amazon cities. The figure rests on the most
demanding available argument: it **replicates across the two instrumental eras**
of the Landsat record — L5/L7 (1985–2012) and L8/L9
(2013–2025) — with different sensors and different periods.

The intuitive explanation — cities expand, contrast grows — **fails against the
data**: impervious-area growth explains **12 %** of between-city variance and
decadal cover change under **1 %**, even though these cities multiplied their
impervious surface by 1.6–5.4× over the period.

What does happen is that **both surfaces warm, and do so coupled** (r = 0.781 and 0.825
*within* each instrumental era). SUHI grows because the impervious surface
**amplifies** a shared forcing, by a factor rising from 1.47 to 1.91 between eras.

Hence the widest-reaching conclusion: **the forest used as control is not
stable**, so SUHI measures contrast, not warming. In Tingo María during the
L5/L7 era, where forest warmed faster than the city, **SUHI declined while both
surfaces warmed**.

Establishing the **unit of analysis** first exposed **three artefacts previously
read as physics**, including a **+1.02 °C** instrumental step at the Landsat 7→8
transition which SUHI cancels (+0.02 °C) but which invalidates any full-series
trend of the separate terms.

---

## 1. Introducción

### 1.1 Un vacío de régimen, no solo geográfico

Las ciudades amazónicas están ausentes de la literatura de isla de calor,
dominada por regiones templadas y megaciudades. El vacío no es solo de cobertura:
es de **régimen**. El contraste entre una superficie impermeable y un dosel
amazónico con evapotranspiración casi saturada es el más extremo posible, y
produce magnitudes —hasta **+8.35 °C** en Pucallpa— sin equivalente templado.

Ese régimen convierte al bosque circundante en una referencia aparentemente ideal:
extensa, homogénea y estable. **Este trabajo muestra que la estabilidad es falsa**,
y que su caída cambia lo que el indicador significa.

### 1.2 Las preguntas

1. ¿Ha cambiado el SUHI en cuatro décadas, y cuánto?
2. ¿Lo explica la expansión urbana, que es la hipótesis por defecto?
3. Si no, ¿qué lo explica?

### 1.3 Por qué hay que definir la unidad de análisis antes

Una tendencia de ~+0.6 °C/década sobre un indicador cuyo ruido interanual es de
1.16 °C solo es creíble si se ha establecido a qué escala temporal el indicador es
interpretable, y si se ha comprobado que la serie no arrastra escalones
instrumentales. Ese es el papel de §2.3 y §3.4: no son preámbulo, son la condición
de legitimidad de todo lo demás.

---

## 2. Materiales y métodos

### 2.1 Área de estudio

Quince ciudades que cubren las subregiones fisiográficas amazónicas peruanas:
llanura (Iquitos, Pucallpa, Yurimaguas), selva sur (Puerto Maldonado), selva alta
(Tarapoto, Moyobamba, Rioja, Nueva Cajamarca, Tocache, Tingo María, Satipo, La
Merced), valles secos interandinos (Jaén, Bagua Grande) y una ciudad de altura
(Chachapoyas, ~2 444 m). Las cuatro últimas se conservan como **controles
negativos**: su referencia natural no es bosque húmedo y no se promedia con las
demás.

### 2.2 El indicador y su descomposición

> SUHI = mediana(LST | impermeable) − mediana(LST | bosque de referencia)

sobre máscaras **fijas**, con la referencia restringida a bosque estable fuera de
un anillo de transición, en banda altitudinal y de pendiente comparables.

La clave analítica es que **el indicador se descompone en sus dos términos y cada
uno se sigue por separado**. Un mismo aumento del SUHI es compatible con procesos
opuestos —la ciudad se calienta, o el bosque se enfría— y el agregado no los
distingue.

### 2.3 La unidad de análisis

Tres ejes fijan qué se mide: **hora** de paso, **resolución** y **tramo temporal**.
Sobre seis sensores (Landsat 30 m, ASTER 90 m, ECOSTRESS 70 m, MODIS y VIIRS
1 km, Sentinel-3 SLSTR 1 km) medimos la sensibilidad del estimador a cada uno.

El resultado que gobierna el trabajo: **el estimador es ciego a qué escenas y qué
píxeles entran en el compuesto, y sensible a la hora y a la resolución**. Ocho
intervenciones sobre la composición del compuesto no redujeron el ruido por encima
del ~10 % detectable; en cambio, pasar de 30 m a 1 km reduce el SUHI diurno de
**+5.68 a +2.48 °C**.

La unidad de lectura se deriva de

> B_mín = ( σ·√2 / |τ| )^(2/3)

con σ el ruido interanual y τ la tendencia. Para Landsat da ~18 años (barrido
empírico: 20). **La década es la escala de presentación y la significación se toma
de la serie completa.**

### 2.4 Control de calidad y verificación de reglas

Cascada en cuatro niveles con umbrales ajustados por altitud, y —como práctica
explícita— **verificación de que cada regla metodológica declarada tiene código
que la ejecuta**. Los tres artefactos de §3.4 se encontraron así.

---

## 3. Resultados

### 3.1 El SUHI aumenta, y la cifra se replica entre eras instrumentales

| | L5/L7 (1985–2012) | L8/L9 (2013–2025) |
|---|---:|---:|
| LST impermeable | +1.36 °C/década | +1.26 °C/década |
| LST bosque de referencia | +0.84 | +0.34 |
| **SUHI** | **+0.55** | **+0.60** |
| Bosque / impermeable | 61 % | 27 % |
| Amplificación | 1.47 | 1.91 |
| Acoplamiento imperm–bosque | r = 0.781 | r = 0.825 |
| SUHI al alza | 12 / 15 | 13 / 15 |

**La tendencia del SUHI concuerda en las dos eras** —+0.55 y +0.60 °C/década—
medida con sensores distintos sobre periodos distintos. La segunda era tiene
solo 13 años y su pendiente es menos estable, así que la coincidencia no debe
leerse como igualdad exacta sino como **replicación**. La tendencia de Mann-Kendall sobre la serie
completa es significativa (p < 0.05) en **11 de 15** ciudades.

Reportamos deliberadamente el resultado **por era** y no como ajuste único de 41
años: §3.4 muestra que ese ajuste está contaminado para los términos por separado.

### 3.2 La expansión urbana no lo explica

| Hipótesis contrastada | R² |
|---|---:|
| Crecimiento del área impermeable (factor 1985→2025) | **0.124** |
| Cambio decenal del área impermeable | 0.007 |
| Cambio decenal del área de bosque | 0.011 |
| Deforestación acumulada | 0.011 |

Las ciudades multiplicaron su superficie impermeable entre **1.6 y 5.4 veces**, y
ese crecimiento **no ordena** las tendencias del SUHI: Chachapoyas creció 5.4× y
La Merced 1.6×, y ambas están entre las de mayor aumento.

### 3.3 Las dos superficies se calientan, acopladas

El acoplamiento entre el calentamiento de ambas superficies es **r = 0.781 y 0.825
dentro de cada era instrumental**, no solo en el conjunto. Esa precisión importa: un
acoplamiento medido sobre la serie completa podría ser un artefacto del escalón
compartido de §3.4; medido **dentro** de cada era, no puede serlo.

El SUHI es, por tanto, **el residuo diferencial de dos señales grandes y
correlacionadas**, no la diferencia entre una ciudad que se calienta y un bosque
que no.

### 3.4 Tres artefactos que se leían como física

**(i) Un escalón instrumental de +1.02 °C en 2013.** Comparando 2005–2012 con
2013–2020:

| Serie | Escalón |
|---|---:|
| LST del bosque | **+1.02 °C** |
| LST del impermeable | ~+1.0 °C |
| **SUHI** | **+0.02 °C** |

El SUHI, por ser una diferencia entre superficies medidas en la misma escena, lo
cancela. Los términos por separado, no. **Cualquier tendencia de LST_impermeable o
LST_bosque ajustada sobre 1985–2025 está inflada y no es física.** Una versión
previa de este análisis cifraba el calentamiento del bosque en +0.70 °C/década
sobre la serie completa; corregido por eras, es +0.84 y +0.34.

**(ii) La deriva orbital alcanzaba a dos sensores, no a uno.** Terra agotó su
combustible y su hora de paso deriva desde 2022. El protocolo lo declaraba para
MODIS, pero **ASTER va a bordo del mismo satélite**: su noche pasa de las 22:38 a
las 21:17, y el **36 %** de las noches usables de su compuesto climatológico
procedía de años derivados.

**(iii) Agregación por presencia en lugar de fracción de área.** El criterio
declarado para llevar máscaras de 30 m a la rejilla de 1 km era la fracción de área
cubierta; el código ejecutaba presencia. En Bagua Grande, 522 celdas de «bosque»
donde la fracción al 50 % da 56.

Corregidos (ii) y (iii), el ruido interanual coincide con la predicción del
muestreo puro: factor observado **3.62** frente a **3.46**. El «suelo de ruido»
que el protocolo atribuía a variabilidad física era la suma de dos artefactos.

### 3.5 El patrón multisensor

| | Día | Noche |
|---|---:|---:|
| SUHI a 30 m | **+5.68 °C** | — |
| SUHI a 1 km | +2.48 °C | +0.30 a +0.40 °C |
| Concordancia entre sensores | baja (depende de escala) | **±0.15 °C entre 4 sensores** |

**La SUHI amazónica es esencialmente diurna** (factor ~15 entre fases), **la
medida nocturna es robusta y la diurna depende de la escala**. Físicamente: de
noche el contraste es suave y extenso, de día se concentra en el núcleo
impermeable y una celda de 1 km lo diluye.

---

## 4. Discusión

### 4.1 Cuatro hipótesis

**H1 · Expansión urbana.** La explicación por defecto y la que peor rinde:
R² = 0.124. **No se sostiene como explicación principal.**

**H2 · Amplificación diferencial de un forzamiento compartido.** Las dos
superficies se calientan acopladas dentro de cada era, y el SUHI es el residuo. La
superficie impermeable, sin capacidad evaporativa, amplifica por 1.47 (era 1) y
1.91 (era 2). **Sobrevive**, y el aumento de la amplificación entre eras es un
resultado nuevo que merece seguimiento —aunque la segunda era tiene solo 13 años.

**H3 · Degradación del bosque de referencia.** Si fuera el proceso dominante el
SUHI **disminuiría**, no aumentaría. Eso es exactamente lo que ocurre en Tingo
María durante la era L5/L7. H3 no explica el aumento general pero **sí las
excepciones**, y explica por qué el signo del indicador no basta para juzgar a
una ciudad.

**H4 · Cambios no medidos dentro de la huella urbana** —densificación, materiales
de techo, pérdida de arbolado interno—: procesos invisibles a una métrica de área.
La varianza no explicada es compatible, pero **este trabajo no la puede
contrastar**. Es la vía que señalamos.

### 4.2 La implicación que trasciende el indicador

El SUHI se calcula contra una referencia supuestamente estable, y en la Amazonía
esa suposición falla:

1. **El SUHI subestima el calentamiento urbano absoluto.** Una superficie que se
   calienta +1.4 °C/década aparece como +0.5 si se mide contra un bosque que
   también se calienta.
2. **Una reducción del SUHI no es necesariamente buena noticia**: puede significar
   que la referencia se degrada más rápido que la ciudad.
3. **Para adaptación, el SUHI es insuficiente solo.** Hay que reportar los dos
   términos por separado, **y por era instrumental**.

### 4.3 Reglas declaradas y no implementadas

Los tres artefactos comparten forma: una regla escrita en la documentación y
ausente del código, produciendo un resultado que se leía como propiedad del
fenómeno. Los tres se encontraron **al comprobar que la regla se cumplía**, no al
inspeccionar resultados.

Proponemos tratar esa verificación como control de calidad con el mismo estatuto
que el enmascarado de nubes: **para cada regla declarada, la prueba de que existe
el código que la ejecuta.** Y una regla general derivada del artefacto (i): **todo
estadístico de nivel debe declarar su era instrumental; los de diferencia pueden
cruzarla.**

### 4.4 Limitaciones

- La LST no es temperatura del aire ni un índice de estrés térmico.
- La atribución es correlacional.
- La segunda era instrumental tiene solo 13 años; el aumento de la amplificación
  debe confirmarse con más registro.
- El escalón de 2013 está medido pero **no corregido**: se evita, analizando por
  eras, en lugar de aplicar un ajuste de intercalibración.
- Tres ciudades carecen de referencia a 1 km.

---

## 5. Conclusiones

1. El SUHI diurno aumenta **+0.55 y +0.60 °C/década** según la era, y la cifra
   **se replica en las dos
   eras instrumentales** del registro Landsat, que es el argumento más exigente
   disponible.

2. **La expansión urbana no lo explica** (R² = 0.124), pese a crecimientos de 1.6
   a 5.4 veces del área impermeable.

3. **Las dos superficies se calientan acopladas** (r = 0.781 y 0.825 dentro de cada era).
   El SUHI es el residuo diferencial, y la superficie impermeable amplifica el
   forzamiento compartido por 1.47–1.91.

4. **El bosque de referencia no es estable.** El SUHI mide contraste, no
   calentamiento, y puede descender mientras ambas superficies se calientan.

5. Hacer explícita la unidad de análisis expuso **tres artefactos leídos como
   física**, entre ellos un escalón instrumental de +1.02 °C que el SUHI cancela y
   que invalida las tendencias de los términos sobre la serie completa.

---

## Disponibilidad de datos y código

Todo el procesamiento es reproducible. Las dos vías de cálculo de la agregación a
1 km —local y server-side en Earth Engine— están implementadas y documentadas.

## Agradecimientos

Al Instituto de Investigaciones de la Amazonía Peruana.
