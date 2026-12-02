# Qué se puede bajar todavía, y por qué lo demás no

Comprobado el 1 de diciembre de 2026 consultando OpenAlex para las cuarenta
entradas de la bibliografía que figuran como **sin PDF abierto**, y después
intentando la descarga por cuantas vías dan los agregadores.

## El resultado en una línea

De las cuarenta, **diez son legalmente de acceso abierto** y treinta están
cerradas de verdad. De esas diez solo tres se pudieron bajar: las otras siete las
sirve el editor con un filtro antirrobots que devuelve 403 a cualquier cliente
automático, aunque el artículo sea gratuito. No es un problema de
disponibilidad sino de agente: **esas siete se abren en un navegador normal en
diez segundos**, y conviene hacerlo a mano en vez de seguir intentándolo por
código.

## Las siete abiertas que hay que bajar a mano

Taylor & Francis y Wiley rechazan la descarga programática; Elsevier devuelve la
página de aterrizaje en lugar del PDF aunque el artículo sea *gold*.

| Artículo | DOI | Dónde |
|---|---|---|
| Magnitude of urban heat islands largely explained by climate and population | 10.1038/s41586-019-1512-9 | repositorio de la ETH (su servidor dio error 500; reintentar) |
| The distinction between canopy and boundary-layer urban heat islands (Oke, 1976) | 10.1080/00046973.1976.9648422 | Taylor & Francis, *bronze* |
| Long-term global trends and influencing factors of surface urban cool and heat islands | 10.1080/17538947.2025.2489731 | Taylor & Francis, *gold* |
| Google Earth Engine: Planetary-scale geospatial analysis for everyone | 10.1016/j.rse.2017.06.031 | Elsevier, *hybrid* |
| Urban heat island in the tropics: A review of advances, challenges and future directions | 10.1016/j.cacint.2025.100265 | Elsevier, *gold*; hay copia en HAL que no respondió |
| The drought of 2010 in the context of historical droughts in the Amazon region | 10.1029/2011GL047436 | Wiley, *bronze*; hay copia en el INPE |
| Analytical study of land surface temperature with NDVI and NDBI | 10.1080/22797254.2018.1474494 | Taylor & Francis, *gold* |

Las dos primeras de esa lista importan para la introducción y la última para el
índice UTFVI. La tercera es, además, la alternativa abierta más próxima a nuestro
interlocutor.

## Las tres que sí entraron

Quedan ya en el corpus: *Reduced Urban Heat Island intensity under warmer
conditions* (IOP), *Agricultural expansion dominates climate changes in
southeastern Amazonia* (IOP) y *Advances on the Global Human Settlement Layer*.
Las dos de IOP pasaron porque IOP sirve el PDF directo sin filtro.

## La cuarta, que resuelve un problema de fondo

Liu, H., He, B.-J., Gao, S., Zhan, Q. y Yang, C. (2023), el interlocutor del
artículo, sigue cerrado: OpenAlex lo confirma sin ninguna localización abierta.
Pero hay una vía indirecta que lo suple en parte y que ya está descargada.

Zehong Liu, Ye, Yang, Hu, Liu, Chakraborty y Liao, *Identification of surface
urban heat versus cool islands for arid cities depends on choice of urban and
rural definitions*, se sirve en texto completo desde el repositorio público del
Departamento de Energía de Estados Unidos
(https://www.osti.gov/servlets/purl/2483648) y está en
`02_referencia_rural_vs_natural/`. Hace lo mismo que nosotros pero en seco:
compara doce métodos de definición urbana y rural sobre 103 ciudades áridas, y
mide que la diferencia absoluta de SUHII entre métodos supera 1 °C en más de la
mitad de las ciudades, con una media anual de 1,41 °C de día y 1,09 °C de noche,
y con **inversión del signo en cerca de la mitad de las ciudades** de día y en
torno al 10 % de noche. Es una referencia abierta, revisada y citable para
sostener que la definición de la referencia condiciona el resultado, y sus
cifras se pueden leer en vez de citarse de un resumen.

Y, lo más útil: cita a Liu et al. (2023) y resume su hallazgo de forma explícita
—«found that the magnitude and direction of the SUHII trend were significantly
influenced by the selection of various rural references»—, lo que permite
atribuirle esa afirmación con una fuente revisada de por medio en lugar de con
un resumen de editorial. No sustituye a leer el original, pero sí permite
escribir la comparación sin inventar nada.

## Lo que queda cerrado de verdad

Treinta entradas, entre ellas Liu et al. (2023). Para esas no hay ruta
automática: biblioteca institucional, préstamo interbibliotecario o petición
directa a los autores, que en el caso de Liu et al. es razonable porque el
artículo es el interlocutor declarado del nuestro. Zhang et al. (2006) es un caso
aparte y peor: no está cerrado sino sin localizar, y lo que falta no es el
acceso sino saber si la referencia existe tal como se cita (véase
`REFERENCIAS_pendientes.md`).
