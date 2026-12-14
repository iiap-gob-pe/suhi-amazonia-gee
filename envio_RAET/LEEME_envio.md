# Envío a Revista de Teledetección (RAET): paquete, requisitos y lo que falta

Revista: **Revista de Teledetección** (AET / Universitat Politècnica de València).
Plataforma de envío: <https://polipapers.upv.es/index.php/raet>. No hay cargos de
envío ni de procesamiento.

Los requisitos que se recogen aquí se comprobaron contra la guía de la revista y
contra su política de autoría en diciembre de 2026, en
<https://polipapers.upv.es/index.php/raet/Guidelines> y en las páginas de política
editorial de PoliPapers. Conviene releerlos antes de enviar, porque la revista los
ha cambiado al menos una vez durante la preparación de este manuscrito.

## Qué contiene el paquete

El fichero que se sube como manuscrito principal es
`MANUSCRITO_RAET_anonimizado.docx`, porque el artículo va a revisión ciega.
`MANUSCRITO_RAET_completo.docx` es la versión con autoría, para el expediente
propio y para la fase de aceptación. Los dos `.md` son el texto de origen del que
salen ambos. En `figuras_TIFF_300ppp/` están las ocho figuras como ficheros
gráficos aparte, en TIFF a 300 puntos por pulgada, que la guía pide además de
incrustadas.

La fuente editable es `../MANUSCRITO_RAET_v5.md`. El paquete se
reconstruye con `python build_envio_raet.py`, que exige haber corrido antes
`python fig_articulo_raet.py` para generar las figuras en `figuras_articulo/`.
El constructor comprueba por sí mismo los límites de la plantilla y avisa si
alguno queda fuera de rango, de modo que su salida es la verificación, no este
documento.

## Los límites de la plantilla

Son cuatro y están verificados: el título admite como máximo quince palabras, el
resumen tiene objetivo de doscientas palabras y máximo de doscientas cincuenta,
las palabras clave van de cuatro a seis, y los highlights de tres a seis. Estos
valores corrigen los que arrastraba este paquete en noviembre, que daban trescientas
palabras de resumen y un mínimo de cinco palabras clave y no existían en la guía.
El límite global es de veinticinco páginas A4 con todo incluido, y ese sí hay que
comprobarlo abriendo el `.docx` en Word, porque depende de la maquetación final.

## Qué pide la revista sobre autoría, y qué no

Conviene decir primero lo que **no** pide, porque la versión anterior de este
documento lo daba por exigido: la revista **no requiere ORCID** en ninguna parte
del proceso, ni fija un número máximo de autores. Tampoco pide declaración de
conflictos de interés ni de consentimiento informado como secciones del artículo;
ambas quedan delegadas en la declaración ética general de PoliPapers.

Lo que sí exige es lo siguiente. El manuscrito lleva los nombres de los autores,
sus filiaciones y la dirección postal y el correo electrónico del autor de
correspondencia, aunque la guía lo redacta como recomendación y no como
obligación. Esos datos de identificación van además en los metadatos del envío en
OJS, y no en el fichero anonimizado. La declaración **CRediT es obligatoria**, y
con ella el acuerdo expreso de todos los autores sobre el orden de firma y la
autorización al autor de correspondencia para actuar en nombre de todos. La
financiación se declara **por autor**, con el nombre de la entidad, el número
identificador del fondo y el papel que tuvo la entidad financiadora en el trabajo,
y si no hubo financiación hay que declararlo explícitamente; va tanto en los
metadatos como en la última sección antes de las referencias. El depósito de datos
no es obligatorio pero sí está recomendado, en un repositorio FAIR y con DOI, bajo
una sección titulada «Disponibilidad de los datos depositados». El uso de
herramientas de inteligencia artificial debe declararse, y una herramienta de
inteligencia artificial no puede figurar como autora. Por último, en la fase de
aceptación hay que firmar la cesión de derechos, con la firma de todos los autores;
la plantilla está en
<https://polipapers.upv.es/public/journals/27/assignment_rights_RAET.docx>.

## Lo que solo pueden poner los autores

Quedan siete cosas que no se pueden generar desde el código. Los nombres, las
filiaciones y la dirección y el correo del autor de correspondencia. El reparto
CRediT por autor, para el que hay una propuesta ya redactada en el manuscrito que
conviene revisar. La financiación de cada autor, con entidad, número de fondo y
papel de la entidad, o la declaración explícita de que no hubo. El DOI del
repositorio donde se depositen los datos y el código. La revisión de la
declaración de uso de inteligencia artificial, que está redactada y declara la
herramienta y el uso, para ajustarla a lo que los autores quieran declarar. Las dos
referencias marcadas en el texto, la cita canónica de MapBiomas Amazonía y la del
producto Sentinel-3 SLSTR L2 LST, que van como referencia web y conviene sustituir
si existe publicación canónica. Y la cesión de derechos firmada, ya en aceptación.

Hay además una decisión de formato pendiente: los `.docx` llevan los pies de
figura pero no las imágenes dentro del cuerpo. Puede insertarse cada figura en su
posición en Word, o dejar los pies al final y subir los TIFF como ficheros de
figura, que es lo que la guía pide. Vale la pena confirmar con la revista cuál
prefiere antes de maquetar.

## Trazabilidad de las cifras

Todas las cifras del manuscrito se generan desde las salidas del proyecto y no hay
ninguna calculada a mano. La fuente única es `cifras_manuscrito.json`, que produce
`build_cifras_manuscrito.py` sobre las series anuales de las ciudades, y de ahí
salen tanto el texto como la Tabla 3 y las ocho figuras. El universo medido es de
veintinueve ciudades amazónicas. Jaén, Bagua Grande y Chachapoyas quedan fuera de
todo análisis, tabla, figura e informe por no ser amazónicas; Quillabamba queda
fuera por falta de soporte en la referencia forestal; y Nauta, que sí tiene serie
en disco, no conserva ningún año que pase el control de calidad, de modo que la
serie homogénea existe para treinta ciudades y los agregados publicables se
acotan a las veintinueve que dejan algún año útil.

La reproducibilidad del conjunto la comprueba `audita_reproducibilidad.py`, que
verifica los productos declarados, los productos por ciudad, las figuras y el
entorno, con suma de verificación por fichero. El paquete ligero de publicación lo
construye `build_paquete_publicacion.py`, que deja el código de la cadena, los
productos agregados, las series por ciudad, las figuras y un manifiesto con la
suma SHA-256 de cada fichero, reproducible desde Google Earth Engine con dos
variables de entorno.
