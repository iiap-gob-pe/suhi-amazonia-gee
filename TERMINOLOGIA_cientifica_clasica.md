# Registro científico clásico: términos y convenciones para el manuscrito

Referencia de trabajo para el manuscrito RAET y para cualquier texto que salga de
este proyecto hacia una revista. No es una guía de estilo general: recoge los
términos que **este** manuscrito usaba en registro narrativo y el equivalente
que la literatura del campo emplea, de modo que la sustitución sea verificable y
no una cuestión de gusto.

La distinción operativa: el registro narrativo **afirma y persuade**; el registro
clásico **describe y deja que el lector concluya**. Donde el texto decía «la
explicación por defecto no se sostiene», el registro clásico dice «la hipótesis
de expansión urbana explica el 11,5 % de la varianza entre ciudades», y la
conclusión la saca quien lee. Se pierde énfasis y se gana lo que una revista
evalúa: que cada afirmación sea comprobable contra una cifra.

---

## 1. Léxico

### 1.1. Los términos propios de este estudio

| Narrativo (lo que había) | Clásico (lo que debe usar) | Por qué |
|---|---|---|
| escalón instrumental | **discontinuidad instrumental**; en inglés *step change* o *level shift* | «Escalón» no es término técnico en español. *Step change* sí lo es en series temporales, y «discontinuidad» es el término que usa la literatura de homogeneización de series climáticas |
| escalón de sensor | **sesgo de intercalibración entre sensores** | Nombra la causa, no la forma de la curva |
| tejido / tejido urbano | **superficie impermeable** (si es la máscara) · **trama urbana** (si es la forma construida) | «Tejido» es urbanismo, no teledetección, y en el manuscrito designaba dos cosas distintas. La máscara es de superficie impermeable: ese es el término del campo (*impervious surface*) |
| tejido sin degradar | **fracción de superficie impermeable en clases no degradadas del UTFVI (clases 1–3)** | Hay que decir contra qué escala, o la cifra no es interpretable |
| «el peor» (clase UTFVI 6) | **clase ecológica más desfavorable** | Zhang et al. (2006) la etiquetan *worst*; en el texto corrido se describe, no se cita la etiqueta |
| brecha | **amplitud térmica intraurbana**, definida como *P*₉₅ − mediana | «Brecha» no dice entre qué; el término clásico lleva la definición incorporada |
| extremo / exposición al extremo | **cola cálida de la distribución intraurbana** · **exposición al percentil 95** | «Extremo» sin cuantil es vago |
| techo (del indicador) | **saturación del indicador** | «Saturación» es el término estándar y distingue el límite de la escala del comportamiento del fenómeno |
| al alza | **con tendencia positiva** | |
| era instrumental | **era instrumental** (aceptable) o **periodo de sensor** | Se mantiene: es transparente y ya se usa en series Landsat |
| controles negativos | **controles negativos** | Término estándar; se mantiene |
| ciudad de referencia no amazónica | **control externo al universo** | Precisa que está fuera del criterio de selección, no solo que es distinta |
| unidad de análisis | **unidad de análisis** | Se mantiene: es el término de diseño experimental y es el eje del trabajo |
| tramo mínimo legible | **longitud mínima de bloque detectable** | «Legible» es metáfora; «detectable» remite a la potencia estadística, que es lo que se calcula |
| suelo de ruido | **varianza residual irreducible** | |
| acoplamiento | **acoplamiento** (y declarar: correlación de Pearson entre ciudades de sus pendientes) | Se mantiene, pero no vale sin la definición al lado |
| amplificación | **factor de amplificación**, definido como mediana de los cocientes por ciudad | |
| artefacto | **artefacto** | Término estándar; se mantiene |

### 1.2. Los verbos y giros

| Narrativo | Clásico |
|---|---|
| no se sostiene | **no se verifica** · **no encuentra apoyo en los datos** · **queda refutada** |
| la explicación por defecto | **la hipótesis convencionalmente invocada** |
| destapó / sacó a la luz | **permitió identificar** · **puso de manifiesto** |
| se leían como física | **se interpretaban como señal física** |
| arrastra (un sesgo) | **incorpora** · **está afectado por** |
| se come (la señal) | **enmascara** |
| no se enteró | *(no tiene equivalente: se elimina)* |
| va antes | **precede** · **es condición previa** |
| es ciego a | **es insensible a** |
| el margen de mejora está agotado | **el diseño del compuesto no admite reducción adicional de la varianza** |
| un lector que solo mirase X concluiría | **la interpretación de X de forma aislada conduce a** |
| la gente no vive en la mediana de su ciudad | **la mediana no representa la exposición de la población** |
| lo que queda es cadencia de satélite | **el único margen restante es la cadencia de adquisición** |
| no es un detalle: fija qué se mide | **no constituye un detalle de implementación: determina la magnitud medida** |
| el argumento más exigente disponible | **la comprobación más estricta que permite el registro** |
| merece seguimiento | **requiere confirmación con registro adicional** |
| la vía que señalamos | **la línea de trabajo que se propone** |

### 1.3. Calibrado de las afirmaciones

El registro clásico distingue tres grados y no los mezcla:

| Lo que se tiene | Lo que se puede escribir | Lo que **no** |
|---|---|---|
| Diferencia medida con intervalo que excluye el cero | «aumenta», «es mayor que» | — |
| Asociación sin diseño causal | «se asocia a», «es compatible con», «no permite descartar» | «explica», «causa», «determina» |
| Hipótesis contrastada y fallida | «no se verifica», «explica el *x* % de la varianza» | «se descarta» sin dar el estadístico |
| Coincidencia entre dos estimaciones independientes | «replicación», «concordancia» | «confirmación», «validación» |
| R² bajo con muchos predictores | «el ajuste no es interpretable con este tamaño de muestra» | presentar coeficientes como «factores de riesgo» |

«Demuestra» y «prueba» no se usan para resultados observacionales. «Significativo»
va siempre con el contraste y el nivel («p = 0,006, prueba de signos bilateral»),
nunca solo.

---

## 2. Convenciones de forma

**Voz.** Impersonal con *se* en métodos y resultados: «se reconstruyó», «se
estimó», «se adoptó». La primera persona del plural se reserva, si acaso, para
las decisiones de diseño en la discusión, y en este manuscrito se elimina por
completo: «proponemos» → «se propone».

**Tiempo verbal.** Métodos y resultados en pretérito (lo que se hizo y lo que se
obtuvo). Discusión y conclusiones en presente para lo que se afirma como
establecido («la SUHI mide contraste, no calentamiento absoluto»). Las
limitaciones, en presente.

**Títulos y encabezados: nominales, no oracionales.** Un encabezado clásico
nombra el contenido; no adelanta la conclusión ni la argumenta.

| Oracional | Nominal |
|---|---|
| …definir la unidad de análisis revela tres artefactos leídos como física | …definición de la unidad de análisis y detección de artefactos instrumentales |
| Las preguntas | Objetivos |
| Por qué la unidad de análisis va antes | Justificación de la definición previa de la unidad de análisis |
| La SUHI aumenta, y la cifra se replica entre eras | Tendencia de la SUHI y replicación entre eras instrumentales |
| La expansión urbana no lo explica | Contraste de la hipótesis de expansión urbana |
| Las dos superficies se calientan, acopladas | Acoplamiento entre las tendencias de ambas superficies |
| Tres artefactos que se leían como física | Artefactos instrumentales y de implementación |
| Cuatro hipótesis | Contraste de hipótesis explicativas |
| La implicación que trasciende el indicador | Implicaciones para la interpretación del indicador |
| Reglas declaradas y no implementadas | Correspondencia entre protocolo e implementación |

El título del artículo, por la misma regla, deja de afirmar y pasa a nombrar: el
periodo entre paréntesis y la enumeración metodológica tras los dos puntos.
Ventaja secundaria: un título sin recuento de ciudades no caduca cuando el
universo se redefine, que es exactamente lo que le pasó a este.

**Énfasis tipográfico.** Fuera del cuerpo del texto. La negrita dispersa por el
párrafo es registro de informe, no de artículo; una revista la retira en
maquetación y entretanto distrae del dato. Se conserva solo en los encabezados y,
si se quiere, en la fila de totales de una tabla.

**Cifras.** Coma decimal; espacio fino como separador de millares (2 444 m);
espacio antes de la unidad (8,36 °C, 11,5 %); «n = 12»; el signo explícito en
las pendientes (+0,55 °C/década). Toda cifra agregada declara sobre cuántas
unidades se calculó y con qué estadístico (mediana o media).

**Lo que se elimina sin sustituto.** Preguntas retóricas; segunda persona;
adjetivos valorativos sobre el propio trabajo («el argumento más fuerte», «lo que
nadie más da»); apartes del tipo «conviene distinguirlos porque»; y las
anécdotas de cómo se encontró un error, que van —si van— en una nota
metodológica, no en el cuerpo.

---

## 3. Lo que no hay que convertir

Tres rasgos del texto parecen informales y son correctos; cambiarlos lo
empeoraría:

1. **Nombrar la magnitud antes del número.** «La SUHI diurna multianual va de
   +4,57 a +8,36 °C» es preferible a «se obtuvieron valores de SUHI». El sujeto
   es la magnitud física, no el investigador.
2. **Declarar el estadístico junto al agregado.** «Medianas sobre las doce
   ciudades» no es verbosidad: es lo que hace reproducible la cifra.
3. **Separar lo medido de lo interpretado en frases distintas.** El manuscrito ya
   lo hace, y es el rasgo que más lo acerca al registro clásico.

---

## 4. Estado de aplicación

Aplicado en `historico_manuscritos/MANUSCRITO_RAET_v4_clasico.md`: encabezados nominales, título
nominal con el periodo, impersonal con *se* en todo el texto, negrita retirada
del cuerpo, léxico de la tabla 1.1 sustituido y afirmaciones recalibradas según
1.3. Las cifras de ese manuscrito no se teclean: salen de
`build_cifras_manuscrito.py` → `cifras_manuscrito.json`.
