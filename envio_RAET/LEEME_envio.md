# Envío a Revista de Teledetección (RAET) — paquete y lista de verificación

Revista: **Revista de Teledetección** (AET / Universitat Politècnica de València).
Plataforma: https://polipapers.upv.es/index.php/raet
Sin cargos de envío ni de procesamiento (APC).

Guía y plantilla descargadas el **2026-11-16** de:

- Guía: https://polipapers.upv.es/index.php/raet/about/submissions
- Plantilla Word: https://polipapers.upv.es/index.php/raet/libraryFiles/downloadPublic/400

## Qué contiene el paquete

| Fichero | Para qué |
|---|---|
| `MANUSCRITO_RAET_anonimizado.docx` | **el que se sube como manuscrito principal**: la sección va a revisión ciega |
| `MANUSCRITO_RAET_completo.docx` | la versión con autoría, para el expediente y para la fase de aceptación |
| `figuras_TIFF_300ppp/*.tif` | las cinco figuras como ficheros gráficos aparte, que la guía exige además de incrustadas |
| `*.md` | el texto en Markdown, origen de los dos .docx |

Fuente editable: `../MANUSCRITO_RAET_v3_unidad_analisis.md`
Se reconstruye con: `python build_envio_raet.py` (requiere antes
`python fig_raet_unidad_analisis.py` para las figuras).

## Lista de verificación de la revista

| Punto de la lista | Estado |
|---|---|
| No publicado antes ni en evaluación en otra revista | **lo confirma el autor** |
| Fichero en formato Word o compatible | hecho: `.docx` |
| Referencias con dirección web cuando sea posible | hecho: DOI o URL en todas |
| Cumple los requisitos de estilo y bibliografía | hecho, ver abajo |
| Preparado para revisión anónima | hecho: usar el fichero `_anonimizado` |

## Requisitos de formato, uno por uno

| Requisito | Estado |
|---|---|
| Máximo 25 páginas A4 con todo incluido | **verificar al abrir en Word**: el texto son ~18 páginas más 5 figuras y 8 tablas |
| Título en inglés y en español, minúsculas salvo la inicial | hecho |
| Resumen y palabras clave en los dos idiomas | hecho: 286 y 252 palabras (máx. 300) |
| Al menos 5 palabras clave por idioma | hecho: 6 y 6 |
| 3 a 5 highlights de 85 a 125 caracteres | hecho: 5, entre 93 y 99 caracteres |
| Secciones numeradas, negrita 14 pt; subsecciones negrita 12 pt | los estilos `Heading` y `Subheading` de la plantilla ya están aplicados |
| Numeración de línea continua | hecho: `lnNumType` activado en el documento |
| Referencias, tablas y pies de figura al final | hecho |
| Citas en el texto en minúsculas, autor-fecha | hecho |
| Referencias en APA, alfabéticas, sin agrupar, año **sin paréntesis** | hecho |
| Figuras en TIFF a 300 ppp, menos de 10 MB cada una | hecho: 0,36 a 0,51 MB |
| Declaraciones de financiación, contribuciones, conflictos y uso de IA | **plantillas puestas, el autor las completa** |

## Lo que falta y solo puede poner el autor

1. **Autoría**: nombre, ORCID, filiación, dirección y correo de correspondencia.
2. **Financiación**: proyecto o fuente, o la frase de que no hubo financiación externa.
3. **Contribuciones**: reparto de roles (hay una propuesta CRediT ya redactada).
4. **Repositorio de datos y código**: la URL o DOI donde se depositará.
5. **Declaración de uso de IA**: está redactada y declara la herramienta y el uso;
   conviene revisarla y ajustarla a lo que el autor quiera declarar.
6. **Dos referencias marcadas**: la cita canónica de MapBiomas Amazonía y la del
   producto Sentinel-3 SLSTR L2 LST van como referencia web; si existe una
   publicación canónica, sustituirlas.
7. **Las figuras incrustadas**: los .docx llevan los pies de figura pero no las
   imágenes dentro del cuerpo. Hay que insertarlas en Word en su posición, o dejar
   los pies al final y subir los TIFF como ficheros de figura, que es lo que la guía
   pide. Revisar cómo lo prefiere la revista.

## Trazabilidad de las cifras

Todas las cifras del manuscrito salen de las salidas del proyecto y se recalcularon
para este envío. Dos quedaron corregidas respecto de borradores anteriores:

- **R² de la expansión urbana: 0,115**, no 0,124. El 0,124 no estaba en ninguna
  salida del proyecto; venía de un cálculo suelto. El valor reproducible lo genera
  `fig_raet_unidad_analisis.py`, que además escribe
  `tabla7_hipotesis_cobertura.csv`. Las otras tres hipótesis quedan en 0,000, 0,027
  y 0,027 en lugar de 0,007, 0,011 y 0,011. La conclusión no cambia.
- **Las agregaciones son medianas sobre las 15 ciudades**, controles negativos
  incluidos, y las tres convenciones de cociente de la Tabla 6 se calculan de
  maneras distintas. Ahora está declarado en la sección 2.8, porque un revisor lo
  preguntaría.

Reproducido y verificado contra las salidas: tabla de eras (+1,36/+1,26, +0,84/+0,34,
+0,55/+0,60), amplificación (1,47/1,91), acoplamiento (r = 0,781/0,825), SUHI al alza
(12/15 y 13/15), Tingo María por era, y la Tabla 3 completa.
