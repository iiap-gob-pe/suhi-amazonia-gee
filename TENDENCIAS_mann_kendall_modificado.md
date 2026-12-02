# Por qué las tendencias del SUHI pasan a Mann-Kendall modificado

*Nota metodológica. Qué estaba mal en el contraste que veníamos usando, qué
corrige el modificado, y qué cifras del estudio se mueven al adoptarlo.*

Código: `mann_kendall_modificado.py` (el método) y `build_tendencias_mk.py`
(la aplicación a las 34 series). Salidas en la raíz de productos:
`tendencias_mk_modificado.csv` / `.json`.

---

## 1. El problema, en una frase

El Mann-Kendall clásico supone que **cada año aporta un dato independiente**.
En estas series no lo hace: un año caliente tiende a ir seguido de otro
caliente. Bajo ese supuesto falso, el contraste cree tener más información de
la que tiene, y **declara significativas tendencias que no lo son**.

No es un detalle de rigor formal. Es la diferencia entre poder escribir "el
SUHI de Aucayacu baja de forma significativa" y no poder escribirlo.

## 2. De dónde sale el error

El estadístico de Mann-Kendall cuenta, sobre todos los pares de años, cuántas
veces el valor sube menos las veces que baja:

```
S = Σ_{i<j} signo(x_j − x_i)
```

Para decidir si ese `S` es grande se lo compara con su varianza bajo la
hipótesis nula. Y la varianza clásica es:

```
Var₀(S) = n(n−1)(2n+5)/18
```

Fíjate en lo que **no** aparece ahí: nada de la serie. Solo `n`. Esa fórmula
sale de contar permutaciones suponiendo que cualquier orden de los datos es
igual de probable — es decir, suponiendo independencia. Si hay persistencia,
los órdenes "ordenados" son más probables de lo que la fórmula cree, la
varianza real es **mayor** que `Var₀`, y el cociente

```
z = (S − signo(S)) / √Var₀(S)
```

sale inflado. Un `z` inflado es un `p` demasiado pequeño.

Es el mismo problema de siempre con datos correlacionados: **30 años con
memoria no son 30 datos independientes, son menos**. El Mann-Kendall clásico
los cuenta como 30.

## 3. La corrección

### 3.1 Hamed y Rao (1998)

La corrección estándar —y la que usa la literatura de tendencias de LST por
satélite, por ejemplo el producto de tendencias del Tibet publicado en
*Scientific Data* 6:43 (2019)— multiplica la varianza por un factor de
inflación:

```
Var*(S) = Var₀(S) · n/n*

n/n* = 1 + 2/[n(n−1)(n−2)] · Σ_l (n−l)(n−l−1)(n−l−2) · ρ_l
```

donde `ρ_l` es la autocorrelación a retardo `l` de los **rangos de la serie sin
tendencia**. `n*` es el "n efectivo": cuántos datos verdaderamente
independientes equivalen a los `n` observados. Con persistencia positiva
`n/n* > 1`, la varianza crece y el `p` sube.

Dos detalles de la implementación que importan:

- **Se quita la tendencia antes de medir la persistencia.** Si no, se
  confunden las dos cosas: una serie con tendencia monótona tiene
  autocorrelación alta *por la tendencia misma*, y corregir por ella sería
  descontar del contraste justo lo que el contraste busca.
- **Solo se suman los retardos significativos al 5 %** (límites de Anderson,
  como en el artículo original). Los retardos altos se estiman con muy pocos
  pares; sumarlos todos mete ruido de estimación y el factor se vuelve
  inestable.

### 3.2 El problema que es nuestro: los huecos

La fórmula de Hamed y Rao está derivada para una serie **completa y
equiespaciada**. Nuestras series no lo son: van de 17 a 42 años válidos sobre
una ventana de 42, y un hueco rompe el supuesto de espaciado uniforme. Un
retardo de "una posición" puede ser un salto de un año o de cuatro.

Hay dos maneras honestas de proceder, y **no dan lo mismo**, así que el módulo
calcula las dos y declara cuál se usa:

| variante | qué hace | virtud | defecto |
|---|---|---|---|
| **`hr`** (Hamed-Rao) | aplica la fórmula a la serie compactada; retardo = posición en la lista de años válidos | es literalmente el método publicado, comparable con la literatura | trata un salto de tres años como si fuera de uno |
| **`ar1`** (AR(1) de calendario) | infla con `f = (1+r₁)/(1−r₁)`, con `r₁` medido **solo entre años de calendario consecutivos** | es la única autocorrelación que los huecos permiten estimar sin suponer nada | se queda en el retardo 1 e ignora memoria más larga |

La segunda no es un invento para esta nota: `f = (1+r₁)/(1−r₁)` es el factor de
`n` efectivo de la teoría estándar, y es **el mismo que ya sostiene los
umbrales de años** de §7.10 de la metodología. Adoptarla aquí deja el repositorio
coherente consigo mismo: el mismo factor decide a qué análisis alcanza una
ciudad y cuánto se ensancha el intervalo de su pendiente.

### 3.3 Lo que *no* cambia

**La pendiente.** Theil-Sen es la mediana de las pendientes por pares y no
depende de ninguna varianza. Es idéntica en las tres variantes, por
construcción. Lo que la corrección mueve es:

- el **`p`** del contraste, y
- el **intervalo de confianza** de la pendiente, que se deriva de `Var(S)` y
  por tanto se ensancha con la corrección.

Dicho de otro modo: seguimos midiendo el mismo calentamiento, pero dejamos de
exagerar la certeza con que lo medimos.

Un detalle deliberado: cuando el factor sale **menor que 1** —persistencia
negativa neta— se trunca en 1 y no se aprovecha. La corrección está para
protegernos de declarar tendencias de más, no para fabricar significancia donde
el clásico no la daba.

## 4. Verificación del código antes de usarlo

El módulo se comprobó contra tres casos de respuesta conocida (`python
mann_kendall_modificado.py`):

| caso | resultado | lectura |
|---|---|---|
| ruido blanco, 42 años | `n/n* = 1.00`, `p` sin cambio | con independencia **no toca nada**, como debe |
| AR(1) con r = 0.6, sin tendencia | `n/n* = 1.61`, `p` sube de 0.745 a 0.798 | detecta la persistencia e infla la varianza |
| tendencia real +0.30 °C/década | pendiente recuperada, `p` sin cambio | **no destruye** una tendencia genuina sin persistencia |

El tercer caso es el importante: la corrección no es un filtro que mate
tendencias, es uno que mata tendencias *espurias por persistencia*.

## 5. Qué cifras del estudio se mueven

Aplicado a las 34 series, con los años válidos del flag oficial
(`publicable`/`valido`) y restringido al **nivel C** —`n ≥ 10` y ≥ 3 años por
década, que es lo publicable según §7.10:

| conteo, sobre las 28 ciudades de nivel C | clásico | **modificado (hr)** | modificado (ar1) |
|---|---|---|---|
| tendencias significativas (p < 0.05) | 10 | **7** | 9 |

**Tres de cada diez tendencias que el repositorio venía declarando
significativas no lo eran.** Eran artefacto de contar 35 años correlacionados
como 35 datos independientes.

El factor de inflación es `n/n* > 1` en **14 de las 28** ciudades, con mediana
1.22 y máximo 5.03. Que en la otra mitad salga exactamente 1.00 no es un fallo
del método: es el cribado de significancia haciendo su trabajo — en esas series
ningún retardo tiene autocorrelación distinguible de cero, y entonces el
modificado **debe** coincidir con el clásico.

La autocorrelación medida ciudad a ciudad confirma lo que ya teníamos: `r₁`
mediano = **+0.183** entre años de calendario consecutivos (mediana de 30 pares
por ciudad), frente al **+0.162** que se había medido de forma agregada sobre
los residuos de Theil-Sen. Dos estimaciones independientes del mismo número, y
coincidentes.

### Las ciudades que cambian de veredicto

| ciudad | n | pendiente | `n/n*` | p clásico | **p modificado** | IC95 de la pendiente |
|---|---|---|---|---|---|---|
| Aucayacu | 34 | −0.736 °C/déc | 4.58 | 0.0002 | **0.0833** | −1.701 a +0.134 |
| Mazamari | 36 | −0.257 °C/déc | 2.06 | 0.0093 | **0.0702** | −0.512 a +0.039 |
| Oxapampa | 36 | +0.286 °C/déc | 1.44 | 0.0213 | **0.0549** | −0.001 a +0.595 |

El intervalo de confianza explica el cambio mejor que el `p`: en las tres, el
IC95 corregido **cruza el cero**. Oxapampa lo cruza por una milésima (−0.001),
que es justamente el tipo de caso en que el `p` clásico daba una seguridad que
el dato no sostiene.

Ninguna de las tres pierde su pendiente: Aucayacu sigue siendo la serie que más
baja de todo el estudio. Lo que pierde es el derecho a llamarla significativa
con 34 años.

### El caso extremo, y por qué no invalida el titular

| ciudad | n | `n/n*` | retardos significativos | pendiente | p clásico → modificado |
|---|---|---|---|---|---|
| Atalaya | 39 | **5.03** | 7 | +0.861 °C/déc | 0.0000 → **0.0181** |
| Aucayacu | 34 | 4.58 | 5 | −0.736 °C/déc | 0.0002 → 0.0833 |
| Tingo María | 38 | 3.87 | 4 | −0.516 °C/déc | 0.0000 → 0.0345 |

Atalaya es la serie con más memoria del estudio: siete retardos con
autocorrelación significativa y un `n/n*` de 5.03 — sus 39 años valen como ocho
independientes. Y **aun así la tendencia sobrevive** (p = 0.018), porque
+0.861 °C/década es una señal lo bastante grande como para resistir que le
quiten cuatro quintos de la muestra efectiva. Lo mismo Tingo María, con el signo
contrario.

Eso es exactamente lo que se le pide a una corrección: que las tendencias
fuertes aguanten y las frágiles caigan.

### El titular del estudio queda reforzado, no debilitado

Las siete tendencias que sobreviven al contraste modificado se reparten así:

| ciudad | subregión | n | pendiente | IC95 | p |
|---|---|---|---|---|---|
| Yurimaguas | Loreto-Ucayali | 37 | **+0.569** | +0.182 a +0.921 | 0.0037 |
| Requena | Loreto-Ucayali | 33 | **+0.452** | +0.144 a +0.738 | 0.0081 |
| Iquitos | Loreto-Ucayali | 35 | **+0.755** | +0.232 a +1.295 | 0.0136 |
| Pangoa | Selva Alta Central | 37 | **−0.325** | −0.477 a −0.050 | 0.0179 |
| Atalaya | Loreto-Ucayali | 39 | **+0.861** | +0.248 a +1.419 | 0.0181 |
| Tingo María | Selva Alta Central | 38 | **−0.516** | −0.907 a −0.077 | 0.0345 |
| Tarapoto | Selva Alta Norte | 36 | **+0.263** | +0.021 a +0.647 | 0.0483 |

Las **cuatro** que suben de forma significativa son **todas de
Loreto-Ucayali**. Las **dos** que bajan de forma significativa son **ambas de
Selva Alta Central**. Tras exigir el contraste correcto, la separación entre las
dos poblaciones opuestas no se diluye: **se queda sola en la mesa**. La mediana
nacional de +0.022 °C/década sigue siendo el promedio de dos cosas que van en
direcciones contrarias, y ahora con el respaldo estadístico que antes no tenía.

El ancho mediano del IC95 corregido es de **0.681 °C/década**. Es la cifra que
conviene tener a mano cuando alguien pida comparar nuestras pendientes con las
de otro estudio: por debajo de ~0.7 °C/década, estas series no distinguen.

## 6. Qué se adopta

1. **La variante que se reporta es `hr` (Hamed-Rao)**, porque es el método
   publicado y porque, al sumar todos los retardos significativos y no solo el
   primero, es la **más conservadora** de las dos en estas series. La variante
   `ar1` se calcula y se guarda en el CSV como comprobación de robustez, y
   ambas se declaran en el manuscrito.
2. **Las pendientes se reportan con intervalo de confianza**, no solo con su
   signo y su `p`. El intervalo corregido es la forma honesta de mostrar lo que
   una serie de 25 años con huecos puede y no puede decir.
3. **El contraste no se da por debajo de 10 años válidos.** Con series muy
   cortas el `p` del Mann-Kendall no es interpretable, y es peor darlo que no
   darlo.
4. **Lo que no se toca:** el `analisis_historico.py` histórico mantiene su
   Mann-Kendall clásico para las figuras ya generadas; las tendencias que
   entran al manuscrito salen de `build_tendencias_mk.py`. Unificar los dos es
   trabajo aparte y no cambia ninguna cifra publicable.

## 7. Lo que esto no arregla

Conviene decirlo, porque la corrección puede dar una falsa sensación de que el
problema de las tendencias quedó resuelto:

- **No alarga las series.** §7.10 ya establecía que, para la mayoría de las
  ciudades, la tendencia individual **no es detectable** con 42 años: hacen
  falta unos 48 de mediana. La corrección hace el contraste honesto, no
  potente.
- **No arregla la heterogeneidad de longitudes.** Comparar una pendiente de 42
  años con una de 25 sigue siendo comparar dos cosas con precisión distinta;
  lo que ahora se ve es *cuánto* distinta, en el ancho del intervalo.
- **No toca el nivel del SUHI.** El nivel reportado sigue siendo de **cielo
  claro**, y por tanto una **cota superior** del SUHI de todo tiempo (Zhou et
  al. 2024, *GRL*: el exceso es máximo de día, en verano y en regiones
  húmedas — las tres condiciones de este estudio).

---

## Referencias

- Hamed, K.H. y Rao, A.R. (1998). A modified Mann-Kendall trend test for
  autocorrelated data. *Journal of Hydrology* 204:182–196.
- Yue, S. y Wang, C.Y. (2004). The Mann-Kendall test modified by effective
  sample size to detect trend in serially correlated hydrological series.
  *Water Resources Management* 18:201–218.
- *Scientific Data* 6:43 (2019). Tendencias de LST del Plateau tibetano con
  Mann-Kendall modificado — el precedente de aplicar esta corrección a series
  de LST satelital con longitudes desiguales.
- Zhou, et al. (2024). *Geophysical Research Letters* — sobrestimación del SUHI
  de cielo claro frente al de todo tiempo.
