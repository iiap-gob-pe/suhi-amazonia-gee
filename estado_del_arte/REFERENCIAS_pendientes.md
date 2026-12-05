# Las referencias que el manuscrito necesitaba

Anotado el 1 de diciembre de 2026 tras la revisión externa que las señaló, y
actualizado el 5 de diciembre de 2026. De las dos, la de Zhang queda **resuelta**
y la de Liu sigue abierta. Lo que queda sin fuente es la escala de intensidad,
que es un problema distinto y está al final.

## Zhang et al. (2006): resuelta, y la cautela que llevaba el texto era falsa

La fuente primaria está localizada, descargada y leída. Es Zhang, Y.; Yu, T.;
Gu, X.; Zhang, Y.; Chen, L.; Yu, S.; Zhang, W. y Li, X. (2006), «CBERS-02 IRMSS
热红外数据地表温度反演及其在城市热岛效应定量化分析中的应用» / *Land Surface
Temperature Retrieval from CBERS-02 IRMSS Thermal Infrared Data and Its
Applications in Quantitative Analysis of Urban Heat Island Effect*, 遥感学报 /
*Journal of Remote Sensing* 10(5): 789-797,
https://doi.org/10.11834/jrs.200605117 El PDF está en
`01_conceptos_uhi_suhi/zhang2006_utfvi_cbers02.pdf`; el cuerpo va en chino y en
una codificación antigua que no extrae texto, pero las ecuaciones, las tablas y
los rótulos de las figuras sí se leen.

La entrada que traía el manuscrito —«Zhang, Y., Balzter, H., Liu, B., Chen, Y.
2006. Analyzing surface urban heat island patterns and their relationship with
land cover»— no era este trabajo ni se le parecía: ni los autores, ni el título,
ni la revista. Quedó sustituida entera.

Lo verificado contra el original es lo siguiente. Su ecuación (11) es
HI(T) = (T − T_MEAN)/T_MEAN, donde T es la LST del píxel y T_MEAN la LST media
del área. Su Tabla 1, «Threshold of ecological evaluation index», fija seis
clases en ≤ 0; 0,000-0,005; 0,005-0,010; 0,010-0,015; 0,015-0,020 y ≥ 0,020, que
son exactamente las de `config.UTFVI_CLASSES`. Y sus mapas de LST van rotulados
«单位:K» y recorren de 280 a 350 K, de modo que el índice está calculado en
kelvin —cosa que importa, porque un cociente de temperaturas no es invariante al
origen de la escala y parte de la literatura posterior lo aplica en grados
Celsius—.

Lo decisivo es que la cautela que el manuscrito repetía en cinco sitios decía
algo falso **sobre nuestro propio código**: que aquí el denominador térmico era
la mediana del bosque y no la media del área, y que por eso la clasificación no
era la de esa fuente. `suhi_gee/suhi.py::utfvi` calcula
(LST_K − media del AOI)/media del AOI y clasifica con los umbrales de la Tabla 1.
Es decir que aplicamos el índice de Zhang tal cual, en su unidad y con su
referencia. La mediana del bosque es el denominador de la **SUHI**, no del
UTFVI, y la cautela nació de generalizar lo uno a lo otro.

Lo que sí queda como limitación, y así está escrito ahora en 2.3, en 3.6 y en
4.4, es de contexto y no de procedencia: esas seis clases se fijaron sobre áreas
urbanas templadas, mientras que aquí el área de estudio tiene un fondo forestal
mucho más frío que rebaja la media de referencia y empuja la superficie
impermeable hacia las clases desfavorables. Por eso las fracciones describen la
posición relativa dentro de cada área y no se comparan con las de otros trabajos
ni se leen como condición ecológica.

## La escala de intensidad cuya clase superior cierra en 4 °C: sigue sin fuente

Es independiente del UTFVI y sigue abierta. De ella depende la observación de que
las treinta ciudades caen en el mismo intervalo —Lamas, con 3,93 °C, quedaría
justo por debajo—. El manuscrito ya la cita como «escala de intensidad citada»
con la advertencia de que su procedencia y su aplicabilidad requieren
verificación; mientras no aparezca la fuente, cualquier categorización debe
declararse como orden relativo derivado de esta muestra.

## Liu et al. (2023): identificado, no leído, y mide nuestra misma pregunta

La referencia completa, verificada contra Crossref el 2 de diciembre de 2026, es
Liu, Huimin; He, Bao-jie; Gao, Sihang; Zhan, Qingming y Yang, Chen (2023).
«Influence of non-urban reference delineation on trend estimate of surface urban
heat island intensity: A comparison of seven methods». *Remote Sensing of
Environment* 296, artículo 113735, octubre de 2023.
https://doi.org/10.1016/j.rse.2023.113735 La duda sobre la autoría —el apellido
compuesto con que se citaba salió de un nombre de fichero— queda así resuelta: las
iniciales del manuscrito son correctas.

Está tras el muro de Elsevier, que es lo que bloqueó la descarga del corpus, y
de ella solo se ha leído el resumen. Lo que ese resumen dice obliga a revisar el
encuadre del artículo: contrasta siete maneras de delimitar la referencia no
urbana sobre 281 ciudades chinas, en verano y de día, y encuentra que la
elección no cambia solo la magnitud sino el signo —con las aproximaciones de
anillo urbano y de límite municipal la mayoría de las ciudades sube, y con las
otras la mayoría baja—, además de alterar la naturaleza misma de la isla, de
calor o de frío, en una parte de la muestra.

Eso sitúa nuestro resultado en su lugar correcto, y es más modesto de lo que el
enfoque daba por supuesto. Entre la referencia congelada y la anual, nuestras
pendientes correlacionan 0,902, el recuento de significativas no cambia y solo
cuatro ciudades de treinta cambian de signo, todas con pendientes próximas a
cero. Es decir que medimos una sensibilidad considerablemente **menor** que la
que Liu y colaboradores reportan entre métodos de delimitación, lo cual es
coherente: nuestras dos variantes comparten el dominio geométrico y se
diferencian solo en el test de bosque, mientras que sus siete métodos cambian la
geografía entera de la referencia.

La consecuencia para el artículo es que la contribución no puede formularse como
«la elección de la referencia condiciona la tendencia», que es el resultado de
Liu et al., sino como algo más preciso: qué parte de esa sensibilidad procede de
congelar la composición de la referencia en el tiempo, manteniendo fija su
geografía. Esa distinción no está hecha en el manuscrito y no debe escribirse
desde un resumen. Hace falta el texto completo, por biblioteca institucional o
pidiéndolo a los autores.

**Lo que sí se resolvió.** Su hallazgo ya no cuelga de un resumen de editorial:
Liu, Z. et al. (2024) lo cita y lo resume expresamente —«found that the magnitude
and direction of the SUHII trend were significantly influenced by the selection of
various rural references»—, de modo que la atribución tiene ahora una fuente
revisada de por medio. Ese artículo —Liu, Z., Ye, R., Yang, Q., Hu, T., Liu, Y.,
Chakraborty, T.C. y Liao, Z. (2024), *Science of the Total Environment* 951,
175631, https://doi.org/10.1016/j.scitotenv.2024.175631— está abierto y ya en
`02_referencia_rural_vs_natural/`: compara doce definiciones urbanas y rurales
sobre 103 ciudades áridas y mide 1,41 °C de dispersión media diurna entre
métodos, con inversión de signo en cerca de la mitad de las ciudades. Sirve de
interlocutor abierto, con cifras legibles, mientras el original no esté.

Los dos quedaron citados el 2 de diciembre en 1.2 y en 4.2 del manuscrito, que
hasta entonces no mencionaba a su interlocutor declarado en ningún sitio: la
comparación con su sensibilidad vivía en estas notas y no en el texto. En 4.2 se
sitúa el orden de magnitud —entre dos y tres décimas de grado al cambiar la
composición de un contorno fijo, frente a 1,41 °C al cambiar la geografía de la
referencia— con la advertencia de que no son dos medidas de lo mismo. Lo que
sigue haciendo falta del original es su diseño, para contrastarlo con el de aquí;
eso no se escribe desde un resumen. El estado del corpus y las rutas comprobadas
están en `DESCARGAS_rutas_alternativas.md`.
