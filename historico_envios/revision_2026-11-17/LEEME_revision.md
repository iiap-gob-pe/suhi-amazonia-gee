# Revisión integral del artículo RAET (17-11-2026)

## Archivos principales

- `MANUSCRITO_RAET_anonimizado.docx` y `.pdf`: versión para revisión ciega, 18 páginas PDF, 5 figuras integradas y 2 tablas principales.
- `MANUSCRITO_RAET_revisado.docx` y `.pdf`: versión de trabajo completa, 18 páginas PDF.
- `TABLAS_SUPLEMENTARIAS_RAET.docx`, `.pdf` y `.md`: siete tablas S1–S7 en 3 páginas PDF. Conserva las seis tablas extensas del borrador y añade p/q ajustados por ciudad.
- `PORTADA_AUTORIA_pendiente.docx`: archivo separado para completar y aprobar los datos de los autores.
- `figuras/`: cinco TIFF a 300 ppp, PNG de lectura y CSV de soporte para las figuras.
- `MANUSCRITO_RAET_revisado.md`: fuente editorial; `build_revision_raet.py` y `fig_raet_revision.py`, en la carpeta superior del código, permiten reconstruir el paquete.

## Cambios editoriales y científicos

- Título nuevo, de 12 palabras en español; resumen español de menos de 200 palabras y abstract inglés de 175.
- Resultados reorganizados en cuatro subsecciones y formulados como observaciones, con tablas y figuras identificables.
- El cambio de nivel de 2013 se describe como coincidente con la transición Landsat 7–8; no se atribuye al instrumento sin intercalibración.
- La ausencia de significación entre ASTER y SLSTR no se interpreta como prueba de equivalencia.
- El análisis de tendencia MapBiomas se recalculó desde `descomposicion_suhi_multiciudad.csv`: 11/15 ciudades con q < 0,05 y 13/15 con q < 0,10 por Kendall y Benjamini–Hochberg. Los 15 valores están en la Tabla S7 y en `tabla_S7_kendall_BH.csv`.
- Se corrigieron citas institucionales sin año y se retiraron referencias no citadas.
- Las cinco figuras están insertadas en el Word y en TIFF aparte; se verificó que cada pie comparta página con su imagen.

## Pendiente de los autores antes del envío

Completar y aprobar nombres, ORCID, filiaciones, correo de correspondencia, financiación, contribuciones, conflictos de interés, declaración de IA y DOI del repositorio de datos/código. Confirmar que la selección y el etiquetado de las tres ciudades de control negativo se ajustan a la pregunta definitiva del artículo. El cambio de nivel de 2013 requiere una prueba de intercalibración si se desea atribuirle una causa instrumental.

## Verificación

El PDF anonimizado quedó en 18 páginas frente al límite de 25 de la guía de RAET. El Word anonimizado tiene propiedades de autor vacías, dos tablas y cinco figuras. El suplemento tiene siete tablas. Las 20 referencias retenidas aparecen citadas en el texto.

Guía: https://polipapers.upv.es/index.php/raet/Guidelines
