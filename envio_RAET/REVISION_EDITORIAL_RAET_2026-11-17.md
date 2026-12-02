# Revisión editorial del manuscrito RAET — 17 de noviembre de 2026

Archivo revisado: `MANUSCRITO_RAET_completo.md` y versión anonimizada `.docx` de `envio_RAET`.

## Dictamen

**Revisión mayor antes del envío.** El trabajo tiene una estructura científica reconocible y reporta muchas cifras trazables, pero la redacción de Resultados adelanta interpretaciones, varias afirmaciones causales o de certeza exceden las pruebas descritas, y el paquete no cumple aún requisitos formales de la revista.

## Prioridad 1 — requisitos de envío

1. **Extensión:** Word calcula **32 páginas** en el manuscrito anonimizado, que tiene **cero figuras incrustadas**. RAET establece **25 páginas como máximo**. Hay que reducir texto/tablas y verificar la paginación final con las figuras. Considerar material suplementario para la matriz exhaustiva de sensores, reglas y parte de las tablas.
2. **Título:** ambos títulos tienen **22 palabras**. La guía actual recomienda no más de 15 y evitar formulaciones retóricas. Propuesta española: «Isla de calor superficial en quince ciudades amazónicas: efecto de la escala y los cambios instrumentales» (16 palabras; acortar aún más si se sigue el límite estrictamente). Alternativa de 14 palabras: «Escala y cambios instrumentales en la isla de calor superficial de ciudades amazónicas».
3. **Resúmenes:** el español tiene **286 palabras** y el inglés **252** por recuento de tokens separados por espacios. La guía actual indica máximo 250 y también describe un resumen de unas 200 palabras. Apuntar a unas 200 palabras por idioma. El `LEEME_envio.md` usa un máximo de 300, que contradice la guía actual.
4. **Archivos de envío:** la guía actual pide un Word anonimizado sin autores, filiaciones ni financiación y **otro Word separado con título y datos completos de autoría**. El archivo `MANUSCRITO_RAET_completo.docx` es el manuscrito entero con autoría, no una portada separada. Revisar también propiedades y elementos ocultos del anonimizado.
5. **Figuras y datos:** el Word tiene pies de cinco figuras, pero ninguna imagen incrustada. La guía pide figuras legibles y archivos gráficos por separado. El DOI del repositorio de datos y código sigue pendiente, mientras la guía actual lo exige para los datos científicos.

Fuentes editoriales: [Guía actual de RAET](https://polipapers.upv.es/index.php/raet/Guidelines) y [normas de envío](https://polipapers.upv.es/index.php/raet/about/submissions). Son dos páginas de la revista con detalles no idénticos; conviene aplicar el requisito más estricto de la guía actual y confirmar cualquier duda con la revista.

## Prioridad 2 — Resultados y alcance de las inferencias

| Lugar | Hallazgo | Corrección sugerida |
|---|---|---|
| §3.1 | «El estimador es ciego…», «margen de mejora por diseño está agotado» y «el protocolo ya no puede optimizar…» son interpretaciones generales. Las ocho intervenciones y el umbral detectable del 10 % no están detallados en tabla ni suplemento. | Reportar variación, tamaño muestral y prueba de cada intervención; mover la interpretación a Discusión. Cambiar «agotado» por «no se observó una reducción superior al umbral evaluado». |
| §3.2 | «Replicación» entre eras instrumentales sugiere independencia o validación que dos periodos distintos no garantizan. Se mezclan 12/15 y 13/15 tendencias positivas con 11/15 significativas en la serie completa. | Usar «consistencia entre eras» y distinguir explícitamente tendencia positiva de significación estadística. Añadir intervalos de incertidumbre a pendientes y contrastes. |
| §§2.3–2.4 y §3.2 | La fórmula da un bloque mínimo legible de **17,7 años** para Landsat, pero a continuación justifica presentar cambios por **décadas de 10 años**. Además, Métodos menciona control de falsos descubrimientos del 10 % y Resultados informa 11 ciudades con `p < 0,05` sin aclarar si la cifra está corregida. | Distinguir escala de visualización de escala de inferencia y justificar por qué una década es adecuada para la figura; indicar los valores p ajustados y el criterio aplicado a las 11 ciudades. |
| §3.3 | El título «La expansión urbana no lo explica» y «descarte de la hipótesis» son absolutos frente a un R² bajo en modelos observacionales de n = 15 ciudades. | Escribir «El crecimiento del área impermeable mostró escasa capacidad explicativa en los modelos evaluados». Un R² bajo no excluye otros indicadores de urbanización ni interacciones. |
| §3.4 y §4.1 | La correlación entre pendientes de ciudad y bosque (n = 15) describe acoplamiento, pero no identifica un «forzamiento compartido» ni prueba amplificación física. La mediana de cocientes puede ser inestable si alguna pendiente forestal es cercana a cero o negativa. | Presentar la amplificación como **cociente descriptivo de pendientes**; aportar rango/IC, criterio para denominadores pequeños y análisis de sensibilidad. |
| §3.5(i) | Comparar 2005–2012 con 2013–2020 muestra un cambio de nivel coincidente con Landsat 8, pero no aísla un **escalón instrumental de +1,02 °C**. También pueden intervenir tendencia climática, variación de escenas y cambios de composición. La referencia Gerace y Montanaro (2017) documenta luz parásita/corrección, no atribuye este +1,02 °C local. | Hasta disponer de intercalibración o comparación de escenas coincidentes L7–L8, titularlo «cambio de nivel coincidente con la transición instrumental» y quitar «cualquier tendencia… está inflada y no es física». |
| §3.5 cierre y §5 | Se dice «Corregidos (ii) y (iii)» pero también «Tras corregirlos» referido a los tres artefactos; el escalón de 2013 se reconoce **no corregido** en Limitaciones. «El ruido residual es muestreo» es más fuerte que la comparación 3,64 frente a 3,54 sin intervalo. | Mantener «corregidos (ii) y (iii); (i) se trató separando eras» y «el ruido residual fue compatible con la predicción de muestreo». |
| §3.6 | «Contraste no significativo (z = 0,90)» no demuestra que ASTER y SLSTR sean concordantes. | Reportar diferencia e IC y, si se quiere afirmar equivalencia, definir margen y hacer prueba de equivalencia. |

En conjunto, el texto usa demasiadas negritas en Resultados. Reservarlas para subtítulos o cifras de primera lectura. Cada párrafo debería seguir el orden **pregunta → estimación y unidad → incertidumbre/tamaño muestral → figura o tabla**, y dejar las consecuencias operativas en Discusión.

### Ejemplos breves de redacción

- §3.2: «La pendiente mediana de la SUHI diurna fue de +0,55 °C por década en 1985–2012 y de +0,60 °C por década en 2013–2025 (Tabla 6). Las pendientes fueron positivas en 12 y 13 de las 15 ciudades, respectivamente. En la serie completa, 11 ciudades presentaron tendencias significativas según la prueba especificada en Métodos.»
- §3.3: «El factor de crecimiento del área impermeable explicó el 11,5 % de la variación entre ciudades de la pendiente de la SUHI (n = 15; Tabla 7). Los cambios decenales de las áreas impermeable y forestal presentaron R² de 0,000 y 0,027, respectivamente.»
- §3.5(i), con la evidencia descrita: «La LST mediana del bosque fue 1,02 °C mayor en 2013–2020 que en 2005–2012, mientras la SUHI cambió 0,02 °C. Este cambio de nivel coincide con la transición de Landsat 7 a Landsat 8; su componente instrumental requiere una comparación de calibración específica.»

## Prioridad 3 — Bibliografía y citas

1. **Dos referencias no citadas** en el texto: **Liu y Zhang (2011)** y **Marengo et al. (2011)**. Citarlas donde sustenten una afirmación concreta o retirarlas. La revista pide que toda entrada tenga cita y viceversa.
2. **Año inconsistente:** en Métodos se cita **(ESA, 2026)** y **(MapBiomas, 2025)**, pero sus referencias carecen de año. Añadir año verificable de versión/publicación o usar `s. f.` de manera uniforme.
3. **Referencias demasiado genéricas:** ESA enlaza la portada de Copernicus y MapBiomas la portada del proyecto. Dar URL permanente de la colección/producto, versión, organización responsable y fecha de consulta cuando no haya DOI.
4. **Fisher et al. (2020)** aparece con `et al.` en la lista. La lista final debe ajustarse al estilo APA que pide la revista, con la regla correspondiente para publicaciones con más de 20 autores.
5. **NASA, 2026:** comprobar si 2026 es fecha de publicación real de la página sobre la órbita de Terra; si no, usar `s. f.` y la fecha de consulta.
6. Los DOI revisados de Gerace y Montanaro (2017) y Fisher et al. (2020) corresponden a los títulos citados. Una comprobación automática de algunos DOI restantes devolvió errores de red y **no permite calificarlos como incorrectos**; queda una validación bibliográfica completa pendiente.

## Recomendación de secuencia

Resolver primero el alcance de la afirmación del escalón instrumental y la equivalencia ASTER–SLSTR; después reescribir Resultados y resumen; por último, aplicar el formato final, depurar bibliografía, insertar figuras y comprobar que el Word queda en 25 páginas o menos.
