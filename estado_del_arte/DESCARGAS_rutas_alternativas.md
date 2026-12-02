# Qué falta del corpus, y por qué el diagnóstico anterior era falso

Rehecho el 2 de diciembre de 2026. La versión del 1 de diciembre decía que
cuarenta entradas de la bibliografía estaban sin PDF, que diez de ellas eran de
acceso abierto y que siete se resistían por el filtro antirrobots de las
editoriales. Eso llevó a bajar siete artículos a mano. Los siete ya estaban en el
corpus.

## De dónde venía el error

`BIBLIOGRAFIA.md` se generaba únicamente a partir de `_reporte_descarga.json`,
que registra el resultado de **una** corrida del descargador. La tabla llevaba
sin regenerarse desde el 31 de agosto de 2026, de modo que marcaba «sin PDF
abierto» todo lo que entró después, incluidas las descargas manuales del 30 de
noviembre. La consulta a OpenAlex tomó esa columna como punto de partida y heredó
su desactualización: las cuarenta entradas sin PDF eran en realidad once, y el
recuento correcto —setenta de ochenta y uno— estaba ya escrito en
`PENDIENTES_descarga.md`, que no se leyó antes de medir.

El efecto práctico fue inverso al buscado: de las diez copias abiertas que la
consulta detectó, tres se bajaron automáticamente y siete a mano, y las diez
duplicaban ficheros que el corpus ya tenía bajo nombre descriptivo. Las copias
repetidas se comprobaron leyendo el DOI y el título **dentro** de cada PDF, no
por su nombre: Manoli (2019) resultó ser incluso el mismo fichero byte a byte.
Todas se apartaron en `_duplicados/`, que no forma parte del corpus y puede
borrarse.

## Cómo se evita en adelante

`_indexa_corpus.py` recorre las carpetas temáticas, extrae el DOI del texto de
las tres primeras páginas de cada PDF y escribe `_indice_doi.json`. Ese índice es
la fuente de verdad del estado del corpus, porque describe el disco y no una
corrida. `_generar_bibliografia.py` resuelve ahora la columna PDF en tres pasos:
el DOI leído dentro de los ficheros, la ruta canónica `<categoría>/<clave>.pdf`
si existe, y solo entonces la ausencia. Regenerar la tabla es, por tanto, una
operación de dos órdenes que cualquiera puede repetir:

    python estado_del_arte/_indexa_corpus.py
    python estado_del_arte/_generar_bibliografia.py

El índice cumple además una función de control: detecta copias repetidas del
mismo DOI, que es lo que delató el problema. Catorce PDF no exponen un DOI
legible en sus primeras páginas —actas, metadatos de Naciones Unidas, preprints y
los Oke antiguos— y para esos sigue valiendo la ruta canónica por nombre.

## El estado real

**Ochenta y dos entradas, setenta y una con PDF en disco, once ausentes.** La
entrada ochenta y dos es Liu, Z. et al. (2024), que entró por el repositorio
público del Departamento de Energía de Estados Unidos
(https://www.osti.gov/servlets/purl/2483648), fuera del descargador, y por eso
faltaba en la tabla aunque su PDF estuviera guardado.

Las once ausentes están enumeradas, con prioridad y con el nombre exacto con que
deben guardarse, en `PENDIENTES_descarga.md`. Todas están tras muro de pago; para
ellas no hay ruta automática, sino biblioteca institucional, préstamo
interbibliotecario o petición a los autores. La única que bloquea argumento es
Liu, H. et al. (2023), el interlocutor declarado del artículo.

## Lo que sí aportó la ronda

Dos cosas, ninguna de ellas un PDF que faltara. La primera es Liu, Z. et al.
(2024), que compara doce definiciones de lo urbano y lo rural sobre ciento tres
ciudades áridas, mide 1,41 °C de discrepancia media diurna entre métodos y
registra inversión del signo en cerca de la mitad de las ciudades: es un
interlocutor abierto, revisado y con cifras legibles mientras Liu, H. et al.
(2023) siga inaccesible, y además cita y resume expresamente su hallazgo —«found
that the magnitude and direction of the SUHII trend were significantly influenced
by the selection of various rural references»—, lo que permite atribuirlo con una
fuente revisada de por medio. Ambos trabajos están ya citados en 1.2 y en 4.2 del
manuscrito, que hasta entonces no mencionaba a su propio interlocutor.

La segunda es la ficha de Liu, H. et al. (2023), que estaba en duda porque el
apellido compuesto con que se citaba salió de un nombre de fichero. Verificada
contra Crossref: Liu, Huimin; He, Bao-jie; Gao, Sihang; Zhan, Qingming; Yang,
Chen, *Remote Sensing of Environment* 296, artículo 113735, octubre de 2023.
