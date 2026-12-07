# Las referencias que el manuscrito necesitaba

Anotado el 1 de diciembre de 2026 tras la revisión externa que las señaló, y
actualizado el 6 de diciembre de 2026. Las dos quedan **resueltas**: Zhang está
leído desde el 5 de diciembre y Liu desde el 6. La tercera cuestión, la escala de
intensidad en grados, se cierra de otro modo: no tiene fuente porque no existía,
y se ha retirado del manuscrito. Está al final.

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

## La escala de intensidad de los 4 °C: no tenía fuente porque no existía

Cerrada el 6 de diciembre de 2026, retirando la frase. El rastreo de su
procedencia da un resultado incómodo: no viene de la literatura sino de nuestro
propio borrador. Hasta el 1 de diciembre el texto afirmaba que «la magnitud de la
SUHI amazónica satura las escalas de intensidad calibradas en ciudades templadas,
cuya clase superior cierra en 4 °C: las treinta y una ciudades caerían en el
mismo intervalo». La revisión externa de ese día no encontró la fuente; lo que
hizo fue corregir la afirmación universal —Lamas, con 3,93 °C, queda por
debajo— y dejar anotado que la procedencia estaba pendiente. De ahí salió la
fórmula «la escala de intensidad citada», que agravaba el problema: el artículo
no citaba ninguna escala en ningún sitio, de modo que la frase remitía a una
referencia inexistente.

Dos búsquedas no dan con ninguna escala en grados cuya clase superior empiece en
4 °C. Lo que hay es de dos tipos. Las cinco clases que circulan con los rótulos
débil, media, fuerte, muy fuerte y la más fuerte son adimensionales: son las del
UTFVI, con los mismos umbrales de la Tabla 1 de Zhang —0,005, 0,010, 0,015,
0,020—, y por tanto no corresponden a ningún intervalo en grados. Las que sí van
en grados no coinciden entre sí ni con el 4: cortes en 3 y 5 K en un esquema de
siete grados, 6 °C sobre la media de la ciudad como óptimo en un trabajo de
Montreal, 3 °C por criterio experto en otro de Indonesia.

La conclusión es que la comparación no era verificable porque no existía el
término con que comparábamos. El manuscrito dice ahora que no adopta ninguna
escala en grados, explica por qué las clases con rótulos de intensidad son las
del UTFVI y declara el único orden que puede declarar, el relativo a esta
muestra, de +3,93 °C en Lamas a +8,42 °C en Pucallpa.

## Liu et al. (2023): leído, y dice más a nuestro favor de lo que suponíamos

Resuelta el 6 de diciembre de 2026. El PDF está en
`02_referencia_rural_vs_natural/liu_he2023_referencia_no_urbana_siete_metodos.pdf`.
La referencia es Liu, Huimin; He, Bao-jie; Gao, Sihang; Zhan, Qingming y Yang,
Chen (2023), «Influence of non-urban reference delineation on trend estimate of
surface urban heat island intensity: A comparison of seven methods», *Remote
Sensing of Environment* 296, artículo 113735.
https://doi.org/10.1016/j.rse.2023.113735

Sus cifras, ahora de primera mano y no por lo que de ellos recogía Liu, Z. et al.
(2024): siete delimitaciones de referencia no urbana sobre 281 ciudades chinas,
con LST MODIS de 1 km reconstruida sin huecos, en verano y a mediodía. La
elección altera significativamente el valor de la SUHI en el 74 % de las ciudades
y la naturaleza misma de la isla, de calor o de frío, en el 8 %; y en las
tendencias, altera la amplitud en el 41 % y la dirección en el 21 %. De los siete
métodos, el suburbio es el peor —produce entre 2,7 y 4,5 veces más descensos
significativos mal estimados que los demás, porque es justo la parte del campo
que la ciudad calienta— y el suburbio exterior es el mejor.

Lo que añade a lo que ya sabíamos de su resumen es el porqué, y el porqué es el
nuestro: la referencia cambia de temperatura por causas propias. Citan que el
reverdecimiento rural explicó el 22,5 % del aumento de la SUHI diurna mundial
entre 2001 y 2017 (Yao et al., 2019) y lo dicen con nuestras palabras: un
aumento de la SUHI puede no venir de un empeoramiento urbano sino de un
enfriamiento mayor del campo. Su recomendación —solo con referencias no urbanas
estables cabe leer la tendencia del indicador como efecto urbano— es exactamente
lo que 3.9 mide en vez de suponer.

Y traen una cautela que nos toca y que no estaba en el manuscrito: la parte de
una referencia que cae dentro de la huella térmica de la ciudad se calienta por
ella. Nuestro bosque de referencia es contiguo a la mancha y no delimitamos esa
huella, de modo que una fracción del calentamiento del denominador podría ser de
origen urbano. El efecto, si existe, reduce la SUHI y su tendencia; no las infla,
y por tanto no explica el contraste que reportamos. Queda escrito en 4.4.

La distinción que hay que mantener sigue siendo la misma: sus siete métodos
cambian la geografía entera de la referencia y nuestras variantes comparten el
dominio geométrico y se diferencian solo en el test de bosque. Por eso medimos
una sensibilidad menor —entre dos y tres décimas de grado en el nivel, con el
signo de la tendencia conservado en veinticuatro a veintiséis de las ciudades
comparables, frente a su 21 % de inversiones— y por eso la contribución no es «la
elección de la referencia condiciona la tendencia», que es su resultado, sino qué
parte de esa sensibilidad procede de congelar la composición de una referencia de
geografía fija. Está en 1.2, en 4.2 y en 4.4 del manuscrito.

El interlocutor abierto sigue siendo útil y se conserva citado: Liu, Z., Ye, R.,
Yang, Q., Hu, T., Liu, Y., Chakraborty, T.C. y Liao, Z. (2024), *Science of the
Total Environment* 951, 175631,
https://doi.org/10.1016/j.scitotenv.2024.175631, que compara doce definiciones
urbanas y rurales sobre 103 ciudades áridas y mide 1,41 °C de dispersión media
diurna entre métodos, con inversión de signo en cerca de la mitad de ellas. El
estado del corpus y las rutas comprobadas están en
`DESCARGAS_rutas_alternativas.md`.
