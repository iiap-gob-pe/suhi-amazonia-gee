# Revisión externa del enfoque y de la escritura (Codex, gpt-6.1-sol)

Revisión pedida el 2026-11-30 a una sesión de Codex sobre
`ENFOQUE_articulo_raet.md`, `METODOLOGIA_articulo_diurno.md`,
`MANUSCRITO_RAET_v5_universo31.md` y `estado_del_arte/BIBLIOGRAFIA.md`. La
respuesta íntegra está en el directorio efímero de la sesión; aquí queda lo
accionable, separado en lo que verifiqué contra los archivos y lo que queda por
comprobar o por decidir.

La primera corrida falló porque el sandbox de Codex no monta la unidad `X:` ni
alcanza la ruta UNC del NAS: para repetirla hay que copiar los documentos a
disco local y lanzarlo desde allí.

---

## 1. La objeción de fondo: «depende más» no está demostrado

La afirmación que se adoptó en `ENFOQUE_articulo_raet.md` —que la SUHI depende
más de contra qué y a qué escala se mide que del crecimiento de la ciudad—
compara cosas que no están medidas sobre la misma variable respuesta. El R² de
0,001 describe una asociación entre el crecimiento del área y la pendiente de la
SUHI entre ciudades; no cuantifica la contribución relativa de las decisiones de
medición. Sostener la jerarquía exigiría evaluar ambas contribuciones sobre la
misma respuesta, con periodos y ciudades comparables y con incertidumbre
declarada.

El panel no rescata la comparación, y por una razón que no estaba en el
documento: la temperatura forestal forma parte de la propia respuesta, porque la
SUHI es la diferencia entre los dos dominios. Introducirla como predictor crea
una vinculación algebraica que hay que tratar explícitamente, de modo que el
cociente entre 0,105 y 0,264 no es una comparación limpia entre dos causas
externas.

Hay además un problema conceptual anterior: la expansión del área caliente y el
aumento de su intensidad mediana son fenómenos distintos. Una ciudad puede
duplicar su superficie impermeable conservando la distribución de temperaturas
sobre ella, con lo que crecería la extensión del calentamiento y la SUHI mediana
no se movería. El resultado cuestiona que el crecimiento relativo del área
ordene las tendencias de intensidad entre ciudades; no refuta que la expansión
transforme el ambiente térmico. El propio 3.8 ofrece el mecanismo de dilución
por incorporación de periferias más frías, de modo que el predictor altera
también la composición del dominio donde se calcula la respuesta.

**Reformulación propuesta y aceptada como más defendible:** en estas ciudades la
evolución de la SUHI diurna no permite deducir por sí sola la evolución térmica
urbana, porque la referencia forestal también se calienta y el crecimiento
relativo del área impermeable no ordena las tendencias observadas entre
ciudades. Tingo María, con descenso de la SUHI mientras ambos términos se
calientan, es la demostración concreta, y enseña más que un R² casi nulo.

## 2. La distinción que faltaba: cobertura estable no es temperatura estable

Una cobertura puede ser estable y su temperatura aumentar. La estabilidad de
cobertura es una propiedad de la selección de píxeles; la estabilidad térmica es
otra, y el manuscrito las intercambia en introducción, discusión y conclusiones
al escribir que «el bosque usado como control no es estable». Un bosque que
responde al calentamiento regional puede ser una referencia perfectamente
pertinente para medir contraste urbano: su calentamiento no invalida el
indicador, sino que es lo que permite separar el cambio común del diferencial.

Por la misma razón, «la SUHI subestima el calentamiento urbano absoluto» (4.2)
está mal planteado: la SUHI estima otra magnitud, y solo cabe hablar de
subestimación si alguien usa el contraste como estimador del calentamiento
absoluto. El posible sesgo por incluir superficies agropecuarias en una
referencia llamada forestal es un problema distinto y real.

---

## 3. Errores verificados contra los archivos

Los comprobé uno por uno; la línea es del manuscrito salvo donde se indica.

En la **línea 816** la identidad aritmética es falsa: «una superficie que se
calienta +1,07 °C/década aparece como +0,65 si se mide contra un bosque que se
calienta +0,32» da 0,75, no 0,65. No implica un error de cálculo, porque las
pendientes de Sen y las medianas entre ciudades no son aditivas; implica que
esas cifras agregadas no pueden presentarse como una descomposición aritmética.

En la **línea 619**, 2013, 2014 y 2016 no son «tres años contiguos».

En la **línea 642** la explicación instrumental es inválida con nuestra propia
cadena: se atribuye el salto a que TIRS tiene dos bandas térmicas frente a la
única de ETM+, pero `suhi_gee/landsat.py:23` usa `ST_B10`, es decir recuperación
monocanal de una sola banda, igual que ETM+. Hay que retirar el mecanismo o
demostrarlo con la implementación real, y hablar de discontinuidad coincidente
con la transición, de origen pendiente de confirmar.

En la **línea 889**, la limitación de 4.4 describe el panel como análisis de doce
ciudades, en contradicción con 3.3, que lo da sobre 31 ciudades y 278
observaciones.

En la **línea 896** se afirma que una referencia anual con el mismo producto «no
está disponible para 1985-2015». Es incorrecto tal como está escrito: MapBiomas
C4 cubre 1985-2025 y contempla clases forestales —el numerador del propio
trabajo es MapBiomas desde 1985—. Lo que falta es el producto derivado, no la
serie fuente.

En la **línea 753** el bosque estricto se reporta sobre «treinta y dos ciudades»,
que excede el universo de 31 amazónicas y obliga a declarar qué controles
entraron. `ENFOQUE_articulo_raet.md` lo convirtió además en «32 ciudades-año»,
que es una unidad muestral distinta: hay que decidir cuál es.

En la **línea 513**, Chachapoyas con +6,84 °C queda dentro del rango amazónico y
contradice la frase anterior sobre los tres controles.

**Stewart (2011) y Liu et al. (2023) no están en la lista de referencias.** Son
los dos interlocutores centrales del enfoque nuevo y el manuscrito no los cita;
la bibliografía reunida y la argumentación escrita están desconectadas.

## 4. El hallazgo más grave, que ninguna de las dos revisiones había formulado

Los dos interlocutores principales del enfoque están tras muro de pago y **no se
han leído**. En `estado_del_arte/_reporte_descarga.json`, la entrada
`liu_he2023_referencia_no_urbana_siete_metodos` figura como `no_disponible`, sin
lista de autores, y Stewart (2011) está marcado «sin PDF abierto». La cita «Liu
y He (2023)» se construyó a partir del propio nombre de clave del archivo, y
Codex señala que la referencia tiene cinco autores, de modo que correspondería
«Liu et al.»; no es verificable con lo que hay en disco.

No se puede fundar el enfoque de un artículo en dos trabajos que no se han
leído, y menos cuando uno de ellos hace sobre 281 ciudades chinas y siete
delimitaciones lo que aquí se presenta como aportación. Conseguir ambos por la
vía institucional es condición previa a reescribir la introducción y la
discusión, y conviene asumir que su lectura puede obligar a precisar qué añade
una referencia forestal amazónica, porque descubrir que la referencia importa ya
no es novedad.

---

## 5. Afirmaciones que hay que rebajar

«Ausencia de relación y no una relación débil» (3.3) es demasiado fuerte: con
r = −0,026 y n = 31, el intervalo de Fisher al 95 % va de −0,38 a +0,33
suponiendo ciudades independientes, y no incorpora el error de las pendientes
estimadas ni el del crecimiento cartografiado.

El reparto del 69 % común y el 31 % diferencial no está en el manuscrito con
definición, procedimiento e incertidumbre, de modo que no puede ser pieza
central por figurar en el documento editorial.

Las correlaciones de 0,883 y 0,878 son correlaciones **entre ciudades de sus
pendientes**, como 2.9 declara correctamente, y no demuestran sincronía temporal
dentro de cada ciudad ni identifican un forzamiento compartido.

La resolución térmica nativa de Landsat no es de 30 m: es de 120 m en TM, 60 m
en ETM+ y 100 m en TIRS, remuestreada a 30 m. Hay que hablar de **rejilla** de
30 m y declarar el soporte térmico original, lo que afecta al recuento de
soportes independientes, a la mezcla de bordes y a la interpretación de las
ciudades pequeñas.

De la noche no cabe decir que «lo que se publica no es una magnitud sino la
ausencia de una»: hay magnitud estimada y el contraste de rangos signados da
p = 0,022, mientras la prueba de signos con p = 0,238 no demuestra ausencia ni
equivalencia. La conclusión disponible es que el contraste nocturno es **pequeño
y heterogéneo** entre las dieciocho ciudades a 1 km.

El percentil 95 describe la cola espacial cálida del dominio observado y no
identifica exposición de población: no hay localización de habitantes,
permanencia, temperatura del aire ni carga térmica personal. La limitación de
4.4 no corrige la inferencia que ya aparece en 3.6.

El calentamiento forestal no acredita degradación (H3 en 4.1): puede reflejar
condiciones climáticas cambiantes. O se mide alteración forestal, o se retira la
explicación y los resultados térmicos siguen siendo útiles.

En 3.1, no detectar mejoras superiores al 10 % con ocho intervenciones no
autoriza a concluir que el diseño del compuesto no admite reducción adicional de
la varianza. En 2.4, obtener un bloque mínimo empírico de veinte años no
justifica presentar la década como escala detectable mediante «de ahí». La
segunda era instrumental dura trece años, por debajo del propio criterio de
veinte, y la Tabla 3 incluye Nauta con nueve años útiles: «1985-2025» describe
la extensión del archivo, no los años observados por ciudad.

## 6. Lo que exige medir algo nuevo

**Persistencia histórica de la referencia.** Comprobar coincidencia forestal con
la clasificación de 2020 y estimar tendencias en 2016-2025 no verifica bosque
persistente en 1985-2015: puede haber regeneración, cambios anteriores, errores
de clasificación o selección de supervivientes forestales recientes. Hace falta
un análisis de persistencia dentro de la referencia de Dynamic World usando la
serie anual de MapBiomas, y recalcular el indicador con una referencia fija
respaldada por la serie larga, comparándola con la original a igualdad de
escenas y reglas. No conviene sustituir el bosque fijo por bosque anual, porque
introduce otro cambio de composición.

**Aislamiento del efecto de escala.** El contraste Landsat-MODIS mezcla
resolución, hora de paso, frecuencia, fechas despejadas y soporte espacial, de
modo que atribuir toda la reducción a dilución espacial excede el diseño. El
camino es degradar las mismas escenas Landsat a soporte kilométrico y recalcular
ambos dominios, y comparar además con Terra por separado para reducir la
confusión horaria. Las +2,28 °C de las dieciocho no son comparables con el rango
Landsat de las treinta y una. Las ocho ciudades sin referencia admisible son un
resultado sobre nuestra máscara, rejilla y umbral, y no prueban que la SUHI sea
indefinible a 1 km con cualquier referencia. El barrido de umbrales debe mostrar
cambios en estimaciones e incertidumbre y no solo en el número de ciudades
admitidas; y los «diez kilómetros cuadrados contiguos» no se deducen del
criterio de cinco celdas al 50 %.

**Atribución del salto de 2013.** Una tendencia exactamente lineal no produce
necesariamente un escalón significativo en cualquier corte, de modo que ante
perfiles amplios hay que examinar curvatura, cambios de pendiente, estructura
residual y episodios climáticos compartidos; la anchura del perfil es un
diagnóstico útil pero no un criterio validado de atribución instrumental. Las
ciudades no son treinta réplicas independientes, porque comparten escenas,
anomalías climáticas y errores de procesamiento, así que la coincidencia de
signo no distingue por sí sola instrumento de clima. Lo que sostendría la
atribución es contrastar adquisiciones Landsat solapadas con máscaras y
condiciones comparables.

**Equivalencia entre clase 24 e impermeabilidad.** El producto llama a esa clase
«infraestructura urbana», no fracción impermeable medida, y el filtro del 50 %
garantiza mayoría de la clase cartográfica y no mayoría de suelo impermeable.
Faltan además valores reproducibles para el anillo de transición, la selección
forestal y la comparabilidad topográfica.

**El contraste del crecimiento está tomado sobre la serie completa**, que el
propio manuscrito declara afectada por una discontinuidad. Que el salto sea
común no basta, porque su efecto sobre las pendientes puede variar con las
fechas observadas en cada ciudad: hay que repetirlo por era o con una respuesta
que trate la transición explícitamente. Y el panel necesita ecuación, selección
de las 278 observaciones, efectos de ciudad y año, estandarización y tratamiento
de la dependencia.

---

## 7. Sobre el título y la escritura

El título vigente tiene 27 palabras y 159 caracteres, y pesa por arquitectura
más que por longitud: la cadena de complementos con «de» obliga a reconstruir
qué depende de qué antes de llegar al lugar y al periodo. «Dependencia» no es la
palabra más precisa, porque la dependencia respecto de la referencia está
incorporada en cualquier diferencia; lo publicable es su sensibilidad
cuantificada o el comportamiento de los dos términos. Omite además «urbana» y
«diurna», dos descriptores más informativos para la indexación que escribir
«treinta y una» en palabras.

La alternativa recomendada es **«Isla de calor superficial urbana diurna y
calentamiento de la referencia forestal en la Amazonía peruana, 1985-2025»**,
que nombra el fenómeno y el resultado que mejor puede sostener el argumento sin
adjudicar una importancia comparativa no demostrada. Las otras dos consideradas
son «Sensibilidad de la isla de calor superficial urbana diurna a la referencia
forestal y la escala espacial en la Amazonía peruana», que exigiría una
evaluación de sensibilidad más completa, y «Isla de calor superficial urbana
diurna frente a bosque en 31 ciudades de la Amazonía peruana, 1985-2025», más
prudente y menos expresiva.

Sobre la escritura, el problema dominante no es de registro sino que demasiadas
frases convierten una observación limitada en conclusión general mediante un
conector, y que hay historia del procesamiento presentada como argumento
científico: el párrafo de 3.3 sobre lo ocurrido al pasar de doce a treinta y una
ciudades debe salir, porque «el coeficiente no se refina sino que desaparece» y
«el sentido habitual de una ampliación de muestra es el contrario» no son
argumentos estadísticos —ampliar una muestra no tiene dirección habitual
respecto de la confirmación de una hipótesis— y la historia de las versiones
pertenece al registro del proyecto. En 4.1, los párrafos H1 a H4 se enumeran sin
construir una comparación simétrica: H1 tiene una regresión, H2 correlaciones y
cocientes, H3 una interpretación sin medición de degradación y H4 no se
contrasta, de modo que su presentación consecutiva aparenta una selección entre
hipótesis cuyas pruebas no son equivalentes. La pasiva refleja estorba allí
donde oculta decisiones: «se aplica congelado bajo el supuesto» (2.2) presenta
como propiedad del producto lo que es una decisión de los autores.

El resumen debe abrir por el problema de interpretación y formular el objetivo
antes de anunciar un resultado, en esta línea: la evolución de la SUHI diurna
depende de los cambios térmicos del dominio urbano y de la superficie de
referencia; el estudio examina ambos términos en 31 ciudades de la Amazonía
peruana con Landsat 1985-2025 y usa MODIS 2000-2021 para contrastar a escala
kilométrica. Después la magnitud diurna, las tendencias por era y el
calentamiento de la referencia; la falta de asociación con la expansión como
resultado delimitado; y la noche como frase final sobre heterogeneidad del signo
a 1 km.
