# Dos referencias que el manuscrito necesita y todavía no tiene

Anotado el 1 de diciembre de 2026, tras la revisión externa que las señaló. No
son dos huecos del mismo tipo: una es una cita que puede no existir como está
escrita y la otra es el interlocutor del artículo, identificado pero no leído.
Ninguna de las dos se resuelve editando el texto, y las dos están declaradas
como pendientes dentro del manuscrito.

## Zhang et al. (2006): el índice que usamos no es exactamente el que citamos

El manuscrito atribuye a «Zhang, Y., Balzter, H., Liu, B., Chen, Y. 2006.
Analyzing surface urban heat island patterns and their relationship with land
cover» tanto la fórmula del UTFVI como sus seis clases y sus umbrales. Esa
entrada lleva desde su redacción una nota entre corchetes pidiendo completar la
edición exacta, de modo que nunca estuvo verificada.

Al buscarla, la literatura secundaria atribuye el índice a «Zhang et al. (2006)»
de forma unánime pero ninguna fuente consultada reproduce el original, su lista
de autores ni su tabla de umbrales. Y los umbrales publicados no coinciden entre
trabajos: unos cortan en 0,005, 0,010, 0,015 y 0,020, otros en 0 y 0,015, y las
etiquetas de las clases varían —de «excelente» a «peor» en unos casos, de
«ninguno» a «más fuerte» en otros—, con algunos trabajos citando a Liu y Zhang
(2011) en lugar de a Zhang (2006) para la misma clasificación.

Lo decisivo es otra cosa. La formulación habitual del índice es
(Ts − Tmedia)/Tmedia, donde la referencia es **la media del área de estudio**,
mientras que en este trabajo el denominador térmico es **la mediana del bosque de
referencia**. No estamos aplicando el índice de esa fuente sino una adaptación
suya, y los umbrales con que clasificamos no tienen origen rastreable. Hay dos
salidas y hay que elegir una antes de enviar: localizar la fuente primaria y
comprobar su fórmula, su referencia y si sus temperaturas van en kelvin, o
declarar el índice como adaptación propia, citar los umbrales desde una fuente
que exista y renunciar a comparar las clases con las de otros estudios. El
manuscrito ya reporta los porcentajes como descripción y no como condición
ecológica, que es lo que se puede sostener mientras esto siga abierto.

El mismo problema afecta a la escala de intensidad cuya clase superior cierra en
4 °C, que tampoco tiene fuente localizada y de la que depende la observación de
que las treinta y una ciudades caen en el mismo intervalo —Lamas, con 3,93 °C,
quedaría justo por debajo—.

## Liu et al. (2023): identificado, no leído, y mide nuestra misma pregunta

La referencia completa es Liu, H., He, B.-J., Gao, S., Zhan, Q. y Yang, C.
(2023). «Influence of non-urban reference delineation on trend estimate of
surface urban heat island intensity: A comparison of seven methods». *Remote
Sensing of Environment* 296, 113735. https://doi.org/10.1016/j.rse.2023.113735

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

**Lo que sí se resolvió el 1 de diciembre.** Su hallazgo ya no cuelga de un
resumen de editorial: Zehong Liu et al. lo cita y lo resume expresamente —«found
that the magnitude and direction of the SUHII trend were significantly influenced
by the selection of various rural references»—, de modo que la atribución tiene
ahora una fuente revisada de por medio. Ese mismo artículo, abierto y ya en
`02_referencia_rural_vs_natural/`, compara doce definiciones urbanas y rurales
sobre 103 ciudades áridas y mide 1,41 °C de dispersión media diurna entre
métodos, con inversión de signo en cerca de la mitad de las ciudades: sirve de
interlocutor abierto, con cifras legibles, mientras el original no esté. Las
rutas de descarga comprobadas están en `DESCARGAS_rutas_alternativas.md`.
