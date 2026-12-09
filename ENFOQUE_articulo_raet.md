# Enfoque del artículo: qué afirmación lo ordena y por qué esa y no otra

Documento de decisión editorial, no de método. Acompaña a
`METODOLOGIA_articulo_diurno.md`, que fija qué sensores entran, y responde la
pregunta que esa variante deja abierta: con Landsat y MODIS, treinta
ciudades y cuarenta y un años de serie, qué tipo de artículo conviene escribir.

Fecha: 2026-11-30. Decide el título y el orden de los resultados de
`MANUSCRITO_RAET_v5_universo30.md`.

---

## 1. Por qué la pregunta del enfoque no es de estilo

Un conjunto de resultados admite varios artículos, y el que se escribe queda
determinado por la afirmación que se pone en el centro, porque esa afirmación
decide qué resultados son evidencia, cuáles son contexto y cuáles son
advertencias metodológicas. El trabajo tiene en este momento seis resultados
sólidos y de naturaleza heterogénea: una isla de calor diurna grande y presente
en todas las ciudades, una refutación de la hipótesis de la expansión urbana,
una descomposición que muestra que el bosque de referencia también se calienta,
un análisis de sensibilidad de la definición de esa referencia, una dependencia
de escala que llega a ser de existencia y no solo de magnitud, y dos artefactos
instrumentales documentados. Los seis son publicables; no los seis pueden ser el
titular.

El riesgo de no decidir es concreto y ya se manifestó: el título anterior
enumeraba tres aportaciones unidas por un punto y coma —definición de la unidad
de análisis, descomposición del indicador y detección de artefactos
instrumentales—, y una enumeración no es un argumento. Un lector no puede
reconstruir de ella qué se afirma sobre las ciudades amazónicas, y un revisor la
lee como señal de que el trabajo no sabe cuál es su resultado. Hay además un
problema de caducidad: la tercera aportación del título se apoyaba en parte en
sensores que la variante metodológica retira, y uno de los tres artefactos
anunciados resultó no serlo, porque la deriva orbital de Terra y Aqua se
compensa en el compuesto de dos plataformas.

---

## 2. Los cuatro enfoques posibles, con su respaldo en el corpus

### 2.1. El enfoque metodológico-instrumental

Es el del manuscrito actual. La afirmación central sería que la unidad de
análisis debe declararse explícitamente y que, cuando se declara, aparecen
artefactos que se venían interpretando como señal física. Tiene a su favor que
*Revista de Teledetección* es una revista de método y acoge bien ese registro, y
que el artefacto principal —la discontinuidad de −0,30 °C en la SUHI coincidente
con la transición Landsat 7→8, con el mismo signo en veintitrés de treinta
ciudades y p = 0,005— es un resultado genuino y contraintuitivo, porque invierte
la regla heredada de que los estadísticos de diferencia son inmunes a los
cambios de sensor.

En contra tiene tres cosas. La primera es que el aparato de los tres ejes de la
unidad de análisis se construyó para seis sensores y cuatro ventanas horarias;
con dos sensores queda sobredimensionado, y un revisor señalará con razón que
declarar hora, resolución y tramo de agregación para Landsat y MODIS no exige un
marco. La segunda es que de los tres artefactos anunciados quedan dos, y el que
cae lo hace precisamente por la verificación que el propio trabajo introdujo. La
tercera, y la decisiva, es que un artículo cuyo resultado principal es
metodológico no dice nada sobre la Amazonía, y la Amazonía es el único lugar
donde estos datos existen.

### 2.2. El enfoque regional descriptivo

La afirmación sería que se dispone de la primera reconstrucción multidécada y
multiciudad de la isla de calor superficial para la Amazonía peruana. El corpus
respalda el hueco: Zhou et al. (2019) y las revisiones tropicales recientes
documentan que la evidencia proviene de zonas templadas y megaciudades, y el
único antecedente peruano directo, Ángeles Suazo et al. (2019), es de una sola
ciudad —Iquitos— medida a 0,05°, unos 5,6 km.

El problema es de densidad del género. La primera evaluación de la isla de calor
de una región con Landsat es, en 2026, el formato más frecuente de la
literatura, y el propio corpus contiene decenas de ejemplares. La novedad
descansaría entonces solo en la geografía, lo que basta para que el artículo sea
aceptado y no basta para que sea citado. Y desperdicia los resultados fuertes,
que no son descriptivos sino de refutación y de sensibilidad.

### 2.3. El enfoque de la referencia

La afirmación sería que en la Amazonía la referencia contra la que se mide la
isla de calor no es inerte: se calienta, y ese calentamiento decide qué significa
el indicador. Es el enfoque mejor respaldado por el corpus, y conviene notar
cuánto. La carpeta temática de la referencia es la más poblada de las ocho, con
veinticuatro entradas, y contiene las dos críticas más citadas en este punto:
Stewart (2011), que al revisar unos ciento noventa estudios documenta que
«rural» se usa sin definición física reproducible, y Liu y He (2023), que sobre
doscientas ochenta y una ciudades chinas muestran que la elección de referencia
altera la magnitud y hasta el signo de la tendencia. Ese último trabajo compara
siete métodos de delimitación, de modo que existe un precedente de formato y una
comparación obligada y evidente.

La evidencia en mano es inusualmente completa para esta pregunta. El bosque de
referencia se calienta: las pendientes forestales son positivas en mediana y la
conclusión sobrevive a restringir la referencia a píxeles de cobertura
persistente. Las dos superficies se calientan acopladas entre ciudades, con
correlaciones de 0,918 y 0,864 dentro de cada era instrumental. Y el análisis de
sensibilidad de la propia definición está hecho.

**Retirado el 2026-12-08.** Este apartado conservaba dos cantidades que dejaron
de ser resultados por no estar identificadas por el diseño: el reparto de
sesenta y nueve a treinta y uno entre el término común y el diferencial del
cambio decenal, y el factor de 1,5 a 1,7 con que la superficie impermeable
amplificaría el forzamiento compartido. La correlación entre pendientes es
compatible con variación térmica compartida y con errores de observación
comunes, y no identifica ni un forzamiento ni una amplificación física. La cifra
de +0,77 °C por década sobre treinta y dos ciudades-año procedía además de un
universo que ya no existe.

### 2.4. El enfoque de la escala

La afirmación sería que una literatura construida a un kilómetro no puede ver
las ciudades tropicales de tamaño medio. La evidencia es nítida: de las treinta y
una ciudades amazónicas, trece no alcanzan el mínimo de celdas en el dominio
urbano y ocho tienen cero celdas de bosque a un kilómetro, de modo que la
dependencia de escala no es solo de magnitud sino de existencia del indicador. Y
donde el indicador existe, la magnitud cambia de régimen: la mediana de la SUHI
diurna de MODIS es de +2,28 °C frente al rango de +3,25 a +8,36 °C de Landsat.
Este enfoque tiene la virtud de hacer que MODIS sea una pieza portante y no
decorativa.

Su límite es que argumenta más sobre los instrumentos ajenos que sobre la
Amazonía, y que parte de la evidencia es recuento geométrico de celdas, que un
revisor puede leer como consecuencia obvia del tamaño del píxel. Funciona mejor
como segundo eje que como columna.

---

## 3. El enfoque que se adopta

**Reformulado por el autor el 2026-12-08, tras la revisión v6.** Hasta esa fecha
se adoptaba la referencia y la escala como los dos ejes de una sola afirmación:
que lo que mide la isla de calor superficial de una ciudad amazónica depende
*más* de contra qué y a qué escala se la mide que del crecimiento de la propia
ciudad. Esa formulación no estaba estimada. Compara magnitudes obtenidas de
productos distintos con una asociación entre ciudades, y convierte esa
yuxtaposición en una jerarquía causal; ordenar los tres términos en una misma
escala exigiría estimarlos con una incertidumbre común, que este diseño no da.

Se adoptan en su lugar **dos resultados medidos, sin jerarquía entre ellos ni
frente al crecimiento urbano**: que la referencia forestal no es un termómetro
invariante, de modo que el indicador describe un contraste entre dos superficies
que cambian, y que la magnitud reportada depende del soporte de observación. El
segundo eje se enuncia como soporte y no como resolución, porque los dos
productos diurnos difieren a la vez en rejilla, periodo, máscaras y agregación,
y el contraste no aisla la rejilla. El resultado sobre la expansión urbana
—R² = 0,004— se conserva como lo que es, un resultado negativo sobre esa
métrica, y no como el término vencido de una comparación.

El orden de los resultados se sigue de ahí. Primero la base descriptiva, que
conserva el valor regional del enfoque 2.2 sin pedirle que sostenga el artículo:
la isla de calor diurna existe y es grande en las treinta ciudades, de
+3,93 a +8,42 °C. Segundo, el cierre de la hipótesis convencional: la expansión
del área impermeable, de 1,5 a 9,6 veces, da un R² de 0,004 frente a la
tendencia entre ciudades, y el modelo de panel de doscientas sesenta y nueve
observaciones da un coeficiente de 0,112 frente a 0,277 del término forestal con
un R² de 0,115 que no permite atribución. Tercero, el primer eje, que no explica
el fracaso de la hipótesis sino que acota lo que el indicador mide: el bosque de
referencia también se calienta, y sus pendientes se correlacionan con las urbanas
entre ciudades (r = 0,918 y 0,864), de modo que la SUHI describe un contraste y
no el calentamiento de una de las dos superficies. El reparto común frente
a diferencial que antes ocupaba este lugar se retiró como resultado el
2026-12-02 por no estar identificado por el diseño.
Cuarto, el análisis de sensibilidad de la definición de la referencia, que es la
respuesta directa a Stewart y a Liu y He. Quinto, el segundo eje: el soporte de
observación, con las dieciocho ciudades que resuelven el kilómetro, las siete sin
bosque resoluble y la diferencia de magnitud entre los dos productos diurnos,
+5,12 frente a +2,29 °C, que difieren también en periodo, máscaras y agregación
y por tanto no aislan la rejilla. Sexto, la fase nocturna, que desde el 2 de diciembre tiene cobertura
completa y sección propia: un nivel pequeño y positivo —+0,24 °C de mediana con
ECOSTRESS, el cinco por ciento del diurno— que no guarda proporción con el
diurno entre ciudades (r = +0,27) y cuyo agregado es interpretable mientras su
ordenamiento entre ciudades no lo es. Séptimo y último, en método y no en resultados, los dos artefactos
instrumentales que quedan, presentados como las condiciones que hacen creíbles
los cinco anteriores y no como aportación independiente.

La cola cálida intraurbana —el percentil 95 supera a la mediana en 4,1 °C en la
ciudad típica y en 9,5 °C en Iquitos— encuentra su sitio natural en este orden
como tercer eje menor de la misma afirmación, porque es la dependencia del
indicador respecto del estadístico de agregación elegido, igual que los otros
dos lo son respecto de la referencia y de la resolución.

---

## 4. El título

El título queda sin subtítulo. **Decidido por el autor el 2026-12-08:** se adopta
en castellano «Referencia forestal y soporte de observación en la isla de calor
de treinta ciudades amazónicas», y en inglés «Forest reference and observational
support in the surface heat island of thirty Amazonian cities».

Nombra los dos ejes de la reformulación de 3 y la muestra, y no nombra la fase,
omisión deliberada: el artículo deja de ser solo diurno, porque los productos
nocturnos finos de ECOSTRESS y ASTER se bajaron para las treinta ciudades el 2 de
diciembre y la noche pasa a ser un resultado con sección propia, de modo que
anunciar «diurna» describiría mal lo que el artículo contiene.

**Lo que sustituye y por qué.** El título adoptado el 2026-12-02 era «Isla de
calor superficial urbana en treinta ciudades de la Amazonía peruana medida contra
un bosque de referencia que también se calienta, 1985-2025», con su equivalente
inglés. Tenía veintitrés palabras en castellano y dieciséis en inglés, sobre el
máximo de quince de la guía de la revista, que el guion de envío no comprobaba
—verificado el 2026-12-07—. Y nombraba un solo eje, el de la referencia, cuando
el artículo se ordena ya por dos. Con el periodo dentro no caben a la vez las
treinta ciudades y los dos ejes; se eligió conservar los ejes, de modo que el
rango 1985-2025 queda declarado en el resumen y en el método y no en el título.

Tres decisiones de redacción dentro del propio título merecen quedar escritas,
porque las tres podrían deshacerse por descuido. Se escribe «medida contra» y no
«usando como referencia», porque el gerundio deja la frase sin sujeto gramatical
claro. Se escribe «que también se calienta» y no «que sufre un aumento de
temperatura», que es más largo y atribuye padecimiento al bosque, cuando el texto
declara expresamente que un calentamiento no demuestra degradación. Y se escribe
«un bosque de referencia» y no «el bosque circundante», porque la referencia de
este trabajo no es el bosque de alrededor sino el que queda dentro de un dominio
con banda altitudinal y exclusión del borde urbano, resuelto año a año.

Esta sección proponía el 30 de noviembre «Dependencia de la isla de calor
superficial de la referencia forestal y de la escala de observación en treinta
ciudades de la Amazonía peruana, 1985-2025», que también se descarta, y por
razones que la revisión externa formuló mejor que el propio documento. La primera
es de arquitectura y no de longitud: la cadena de complementos con «de» obliga al
lector a reconstruir qué depende de qué antes de llegar al lugar y al periodo. La
segunda es de precisión: la dependencia respecto de la referencia está
incorporada en cualquier diferencia entre superficies, de modo que anunciarla no
distingue este trabajo; lo publicable es su sensibilidad cuantificada y el
comportamiento de los dos términos. La tercera es de indexación: omitía «urbana»,
que es un descriptor más informativo que escribir el tamaño del universo en
palabras —aunque el título adoptado lo escribe, porque el número de ciudades es
lo único que acota la muestra cuando no se nombra ni la fase ni la referencia—.

Se consideraron y se descartan tres variantes, que quedan registradas por si la
revista pide acortar. La primera, «Isla de calor superficial frente a bosque
estable en treinta ciudades de la Amazonía peruana, 1985-2025», es más
breve y nombra la referencia, pero pierde el eje de la escala y vuelve al
registro descriptivo del enfoque 2.2. La segunda, «Cuatro décadas de isla de
calor superficial en ciudades de la Amazonía peruana medida contra bosque
estable a 30 m y 1 km», conserva los dos ejes de forma concreta pero sustituye
la afirmación por la instrumentación. La tercera, en forma de oración —«La
referencia forestal y la escala de observación determinan la isla de calor
superficial medida en las ciudades amazónicas»—, es la más clara de todas y la
menos acorde con el estilo de la revista.

Las palabras clave se ajustan en consecuencia: «unidad de análisis» sale y entra
«escala de observación», mientras «referencia forestal» pasa al primer lugar de
las tres sustantivas.

---

## 5. Qué queda pendiente de este cambio

El título, la línea de cita y las palabras clave ya están aplicados sobre
`MANUSCRITO_RAET_v5_universo30.md`, igual que la sección nocturna propia (3.8),
sus cifras en el resumen, el abstract y los *highlights*, y la separación de la
escala diurna en 3.7. El recorte de alcance que especificaba el apartado 7 de
`METODOLOGIA_articulo_diurno.md` quedó descartado al cerrarse la laguna de
descarga, de modo que ya no condiciona esta pasada.

Lo que sigue pendiente en el resumen es su apertura: debe dejar de abrir por la
subrepresentación tropical —que es contexto y pertenece a la introducción— y
abrir por la afirmación del apartado 3.

La introducción necesita un párrafo nuevo que plantee la pregunta en los
términos del enfoque adoptado, y la discusión necesita que su primer apartado
sea la comparación explícita con Liu y He (2023), que es ahora el interlocutor
principal del artículo y no una cita de apoyo.
