# Surface urban heat islands in fifteen Amazonian cities: trends and methodological sensitivity

# Islas de calor superficial en quince ciudades amazónicas: tendencias y sensibilidad metodológica

**Autoría y afiliaciones:** [Completar en el archivo de portada separado; retirar de la versión anónima].

## Highlights

- La SUHI diurna aumentó en las dos eras Landsat, con medianas de 0,55 y 0,60 °C por década.
- La expansión del área impermeable mostró escasa relación con la tendencia entre ciudades.
- La temperatura superficial urbana y la del bosque aumentaron de forma correlacionada.
- La resolución de 1 km produjo un contraste diurno menor que la resolución de 30 m.
- El cambio de nivel de 2013 y la deriva orbital requieren reglas explícitas de comparación.

## Resumen

Comparar la isla de calor superficial urbana (SUHI) entre sensores exige definir hora, resolución y periodo de agregación. Se analizó la temperatura del suelo impermeable y de la referencia natural en quince ciudades peruanas (1985–2025). Se emplearon Landsat, ASTER, ECOSTRESS, MODIS, VIIRS y Sentinel-3 SLSTR; las tendencias se calcularon por separado para las eras Landsat 5/7 y 8/9. La SUHI diurna multianual varió de 0,69 a 8,34 °C entre ciudades. La pendiente mediana fue de 0,55 °C por década en 1985–2012 y 0,60 °C por década en 2013–2025; las pendientes fueron positivas en 12 y 13 de las 15 ciudades, respectivamente. El crecimiento del área impermeable explicó el 11,5 % de la variación entre ciudades. Las pendientes de temperatura urbana y de referencia estuvieron correlacionadas (r = 0,781 y 0,825). En la comparación pareada, la SUHI diurna fue de 5,68 °C a 30 m y de 2,48 °C a 1 km. Se observó un cambio de nivel de aproximadamente 1,02 °C coincidente con la transición Landsat 7–8; su componente instrumental no pudo aislarse. Los resultados muestran que la SUHI describe un contraste entre superficies y que las comparaciones temporales y entre sensores deben declarar explícitamente sus unidades de análisis.

**Palabras clave:** Amazonía; bosque de referencia; Landsat; resolución espacial; temperatura superficial; tendencia temporal.

## Abstract

Comparing surface urban heat islands (SUHI) across sensors requires explicit observation time, spatial resolution and temporal aggregation. We analysed land surface temperature over impervious surfaces and a natural reference in fifteen Peruvian Amazon cities from 1985 to 2025. Landsat, ASTER, ECOSTRESS, MODIS, VIIRS and Sentinel-3 SLSTR were used; trends were estimated separately for Landsat 5/7 and 8/9 eras. Multiannual daytime SUHI ranged from 0.69 to 8.34 °C across cities. The median trend was 0.55 °C per decade in 1985–2012 and 0.60 °C per decade in 2013–2025; positive trends occurred in 12 and 13 of the 15 cities, respectively. Impervious-area growth explained 11.5% of between-city variation in the trend. Urban and reference temperature trends were correlated (r = 0.781 and 0.825). In a paired comparison, daytime SUHI was 5.68 °C at 30 m and 2.48 °C at 1 km. An approximately 1.02 °C level change coincided with the Landsat 7–8 transition; its instrumental component could not be isolated. SUHI therefore describes a contrast between surfaces, and temporal or cross-sensor comparisons require explicitly defined units of analysis.

**Keywords:** Amazon; forest reference; Landsat; land surface temperature; spatial resolution; temporal trend.

## 1. Introducción

La isla de calor superficial urbana (SUHI) es la diferencia de temperatura de la superficie terrestre (LST) entre la ciudad y una referencia no urbana. Su magnitud depende de la cobertura, la hora de observación y la resolución del sensor (Oke, 1982; Voogt y Oke, 2003; Weng, 2009). La investigación comparativa ha documentado esa sensibilidad en ciudades de diversas regiones, pero las ciudades intermedias de la Amazonía cuentan con menos series de largo plazo y menos comparaciones entre sensores (Peng et al., 2012; Schwarz et al., 2011; Zhou et al., 2019).

En la Amazonía, el bosque circundante proporciona una referencia espacial, aunque su propia temperatura puede cambiar. Por ello, una variación de SUHI no equivale necesariamente a una variación de la temperatura urbana absoluta. La definición del dominio urbano y de la referencia afecta también el estimador (Chakraborty y Lee, 2019). El objetivo de este estudio fue describir la SUHI diurna y nocturna en quince ciudades entre 1985 y 2025, evaluar sus tendencias y examinar cómo la hora, la resolución, la instrumentación y las reglas de procesamiento condicionan la comparación. Se analizaron por separado la LST impermeable y la LST de referencia; además, se exploró la relación entre la tendencia de SUHI y los cambios de cobertura. El estudio es observacional y no atribuye causalmente las tendencias a un mecanismo único.

## 2. Materiales y métodos

### 2.1. Ciudades, coberturas y datos

Se incluyeron quince ciudades de la Amazonía peruana y zonas de transición. Doce tienen una referencia forestal relativamente homologable; Chachapoyas, Bagua Grande y Jaén se conservaron como controles de sensibilidad porque su entorno natural difiere del bosque húmedo. Sus niveles de SUHI se presentan separados de los doce casos principales, pero se incorporan a las medianas de tendencias entre ciudades; se repitió el cálculo sin ellas. La lista, subregión y cantidad de años utilizables figuran en la Tabla 1.

Se utilizaron Landsat 5/7/8/9, ASTER, ECOSTRESS (Fisher et al., 2020), MODIS, VIIRS y Sentinel-3 SLSTR. Los datos se procesaron en Google Earth Engine y, para las descargas dirigidas, en el flujo local documentado en el código (Gorelick et al., 2017). La LST Landsat siguió el procedimiento de Ermida et al. (2020). La cobertura se obtuvo de MapBiomas Amazonía, colección 4, para la serie histórica y de Dynamic World para el periodo reciente (MapBiomas Amazonía, s. f.; Brown et al., 2022). El producto SLSTR L2 LST se consultó mediante Copernicus Data Space Ecosystem (ESA, s. f.). La Tabla S1 resume ventanas, resoluciones y soporte temporal de cada sensor.

### 2.2. Indicador, máscaras y controles

La SUHI se calculó para cada observación o compuesto como la mediana de LST en la máscara impermeable menos la mediana de LST en la máscara de referencia. Se emplearon máscaras fijas para seguir el mismo dominio espacial a lo largo del tiempo. La referencia forestal se seleccionó fuera de la zona de transición urbana y dentro de bandas comparables de altitud y pendiente. Se aplicaron filtros de nube, límites físicos de LST y mínimos de escenas y píxeles. Los detalles operativos de las reglas de comparación se resumen en la Tabla S2. En el paso de 30 m a 1 km se exigió que la clase cubriera al menos el 50 % de cada celda; una clasificación por presencia de cualquier píxel se evaluó solo como análisis de sensibilidad.

### 2.3. Tendencias y comparación entre sensores

Las pendientes se estimaron con Sen y su significación con Mann–Kendall (Sen, 1968; Mann, 1945). Para evitar interpretar una discontinuidad de nivel como tendencia, las pendientes de LST urbana y forestal se calcularon por separado para 1985–2012 (Landsat 5/7) y 2013–2025 (Landsat 8/9). Se informó la mediana de las pendientes por ciudad. Los signos positivos y la significación estadística se reportaron por separado; se calcularon valores *p* mediante la correlación de Kendall entre año y SUHI anual y se ajustaron por Benjamini y Hochberg (1995) para las quince ciudades. Se muestran los umbrales de descubrimientos falsos del 5 % y del 10 % y los valores individuales en la Tabla S7. La comparación entre sensores se organizó por ventana horaria, resolución y tramo temporal. La ecuación de detectabilidad del análisis original, que supone errores temporales independientes, produjo bloques mínimos de 17,7 años para Landsat y 7,4 para MODIS; se consideró un diagnóstico de precisión, no una validación formal de cada contraste decenal. Las curvas por década se utilizaron para visualización; la inferencia se basó en las series anuales y en las pendientes por era.

### 2.4. Análisis de cobertura, cambio de nivel y órbita

Se comparó entre ciudades la pendiente de SUHI con el factor de crecimiento del área impermeable, sus cambios decenales y el cambio del área forestal (Tabla S3). Para la transición de 2013 se compararon las medianas de LST de 2005–2012 y 2013–2020 y se examinó si la diferencia persistía en la SUHI. Esta comparación detecta un cambio de nivel, pero no separa por sí sola efectos instrumentales, climáticos o de composición de escenas. Se restringió el compuesto nocturno de Terra a la ventana de hora de paso relativamente estable anterior a la deriva iniciada en 2020, que afecta tanto a MODIS como a ASTER (NASA, s. f.). Se evaluó además el efecto de clasificar las celdas gruesas por presencia o por fracción de área (Tabla S4).

## 3. Resultados

### 3.1. Intensidad y tendencia diurna

La SUHI diurna multianual a 30 m osciló entre 0,69 °C en Jaén y 8,34 °C en Pucallpa (Tabla 1). Entre las doce ciudades con referencia forestal homologable, el rango fue de 4,56 a 8,34 °C. Puerto Maldonado, Yurimaguas e Iquitos presentaron 7,48, 7,19 y 6,88 °C, respectivamente. Los tres controles conservaron niveles distintos de los del conjunto forestal, por lo que no se usaron para resumir el nivel principal.

La mediana de las pendientes de SUHI fue de +0,55 °C por década en 1985–2012 y +0,60 °C por década en 2013–2025 (Tabla 2; Figura 2). Hubo pendientes positivas en 12 de 15 ciudades en la primera era y en 13 de 15 en la segunda. En la serie completa de MapBiomas, once ciudades tuvieron una tendencia significativa con *q* < 0,05 y trece con *q* < 0,10, tras ajustar las quince pruebas por Benjamini–Hochberg (Tabla S7). Al excluir los tres controles, las medianas de pendiente fueron +0,54 y +0,65 °C por década, respectivamente. La segunda era abarca trece años y su estimación es más sensible a los años extremos.

### 3.2. Cobertura y tendencias de las dos superficies

El área impermeable aumentó entre 1,6 y 5,4 veces según la ciudad. Entre las quince ciudades, el factor de crecimiento explicó el 11,5 % de la variación de la pendiente de SUHI (R² = 0,115; Figura 4). Los modelos simples con cambio decenal de área impermeable, cambio decenal de bosque y deforestación acumulada dieron R² de 0,000, 0,027 y 0,027, respectivamente (Tabla S3). Estos resultados describen la capacidad explicativa de los indicadores y modelos probados; no excluyen otros atributos urbanos.

Las pendientes de LST impermeable y de referencia fueron positivas en mediana dentro de ambas eras (Tabla 2; Figura 2). La correlación entre las pendientes de ambas superficies calculadas por ciudad fue r = 0,781 en 1985–2012 y r = 0,825 en 2013–2025 (n = 15). Al limitarse a las doce ciudades con referencia forestal homologable, los coeficientes fueron 0,822 y 0,686. El cociente mediano por ciudad entre la pendiente impermeable y la del bosque fue 1,47 y 1,91 en cada era. Es un cociente descriptivo, cuya interpretación es sensible a pendientes forestales próximas a cero. Tingo María ilustra la diferencia entre SUHI y calentamiento absoluto: en la primera era, sus pendientes fueron +0,33 °C por década sobre impermeable y +0,73 °C por década en la referencia, mientras su SUHI disminuyó.

### 3.3. Sensibilidad a la instrumentación y las reglas de procesamiento

Entre 2005–2012 y 2013–2020, la LST mediana de la referencia fue aproximadamente 1,02 °C mayor y la SUHI cambió 0,02 °C (Figura 3). La diferencia de nivel coincide con la transición Landsat 7–8, pero no identifica la fracción atribuible al instrumento. Por ello, las pendientes de cada superficie se presentan por era. El problema de luz parásita en Landsat 8 y su corrección están documentados por Gerace y Montanaro (2017), pero esa referencia no cuantifica el cambio observado en estas ciudades.

La deriva de hora de paso de Terra posterior a 2020 afectó a los compuestos de MODIS y ASTER. En el inventario inicial, 36 % de las noches ASTER utilizables procedía de los años de deriva y la hora nocturna de observación cambió de 22:38 a 21:17; el compuesto restringido evita combinar esos horarios como una sola climatología. A 1 km, el criterio de presencia clasificaba 522 celdas de Bagua Grande como bosque frente a 56 con el umbral de 50 % de área; la mediana de SUHI diurna de MODIS cambió de 3,16 a 2,48 °C (Tabla S4). Tras restringir la ventana horaria y corregir la agregación de máscaras, el factor de ruido observado fue 3,64 frente a 3,54 esperado por el modelo de muestreo utilizado; la proximidad es compatible con ese modelo, sin demostrar que sea la única fuente de variación.

### 3.4. Contraste entre horas y resoluciones

En el subconjunto pareado de ciudades y años, la SUHI diurna mediana fue de 5,68 °C a 30 m y 2,48 °C a 1 km (Figura 5; Tabla S6). Por tanto, estos valores describen escalas espaciales distintas y no son estimaciones intercambiables. El desfase entre las ventanas diurnas V1 y V2 a 1 km varió entre +1,6 °C en Iquitos y −0,9 °C en Tocache. En la noche, los valores centrales fueron menores, entre aproximadamente +0,2 y +0,6 °C a 30–90 m y entre +0,3 y +0,4 °C a 1 km. La Tabla S5 ofrece las estimaciones SLSTR por ciudad, el número de observaciones y su error típico. En las once ciudades con ASTER y SLSTR, el contraste reportado fue z = +0,90; la ausencia de significación no constituye una prueba de equivalencia entre productos.

## 4. Discusión

Los datos muestran tendencias positivas de SUHI en la mayoría de las ciudades analizadas, pero la magnitud depende de la definición espacial y temporal del estimador. Esta dependencia coincide con estudios de SUHI que documentan cambios al modificar la extensión urbana, la referencia y la resolución (Schwarz et al., 2011; Chakraborty y Lee, 2019). La comparación pareada de 30 m y 1 km es especialmente relevante para ciudades intermedias: el píxel grueso mezcla superficies impermeables y vegetadas y suaviza el contraste espacial. Su diferencia cuantifica sensibilidad de escala en este conjunto, no un sesgo universal aplicable a otros lugares o productos.

El aumento de la LST de la referencia muestra que el bosque no debe tratarse como una línea de base térmica invariable. Los cambios de cobertura forestal pueden modificar el balance de energía y la relación entre LST y temperatura del aire, como señalan Alkama y Cescatti (2016) y Mildrexler et al. (2011). En este análisis, la correlación entre pendientes urbanas y forestales es compatible con influencias regionales compartidas, pero no identifica su mecanismo ni permite atribuir una proporción del calentamiento a la urbanización. Del mismo modo, el R² bajo de la expansión impermeable limita esa explicación simple, sin descartar densificación, materiales o pérdida de vegetación interna, variables que no se midieron de modo suficiente.

El cambio de nivel coincidente con 2013 merece verificación adicional con observaciones Landsat 7 y 8 coincidentes o un procedimiento de intercalibración independiente. Separar las eras limita la confusión de las pendientes de LST, pero no corrige el salto. La deriva de Terra y la definición de máscaras a 1 km sí pudieron tratarse mediante reglas de procesamiento explícitas. Estas pruebas recomiendan conservar la procedencia de cada observación, publicar el código de selección y declarar por separado las series que difieren en hora o resolución.

Las limitaciones principales son el carácter observacional, la duración de trece años de la segunda era, la variación de soporte espacial entre sensores y la escasez de noches utilizables en algunos productos finos. Las incertidumbres de las estimaciones agregadas no se reducen necesariamente al error típico por pasada cuando existen autocorrelación y errores compartidos. El patrón nocturno requiere más observaciones pareadas antes de afirmar equivalencia entre sensores. Ninguna LST se interpreta aquí como temperatura del aire o exposición humana directa.

## 5. Conclusiones

1. La SUHI diurna presentó pendientes medianas positivas de +0,55 y +0,60 °C por década en las dos eras Landsat; la mayoría de las ciudades mostró pendientes positivas.
2. El factor de crecimiento del área impermeable explicó el 11,5 % de la variación entre ciudades de la pendiente de SUHI en el modelo evaluado. Las pendientes urbanas y de referencia estuvieron correlacionadas, por lo que la SUHI debe interpretarse como contraste y no como temperatura urbana absoluta.
3. La resolución, la hora de observación, el cambio de nivel de 2013, la deriva de Terra y la definición de máscaras condicionaron las comparaciones. La atribución del cambio de 2013 al instrumento y la equivalencia de productos nocturnos requieren pruebas específicas.

## Agradecimientos

[Completar con apoyos que no constituyan autoría. Retirar de la versión anónima si identifica al equipo.]

## Financiación

[Completar institución financiadora, proyecto y código; incluir la información completa en el archivo separado de autoría y después de la revisión ciega.]

## Contribuciones de los autores

[Completar roles CRediT de cada autor antes del envío.]

## Conflictos de interés

[Declarar conflictos o indicar que no existen, previa confirmación de todos los autores.]

## Declaración de uso de IA

[Los autores deben describir y aprobar el uso real de herramientas de IA en la redacción o edición.]

## Disponibilidad de datos y código

Los productos satelitales y de cobertura utilizados son públicos. [Añadir DOI del repositorio con los scripts, tablas derivadas, metadatos de versiones y reglas de exclusión antes del envío.]

## Referencias

Alkama, R., Cescatti, A. 2016. Biophysical climate impacts of recent changes in
global forest cover. *Science*, 351(6273), 600-604.
https://doi.org/10.1126/science.aac8083

Benjamini, Y., Hochberg, Y. 1995. Controlling the false discovery rate: a practical
and powerful approach to multiple testing. *Journal of the Royal Statistical Society:
Series B*, 57(1), 289-300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

Brown, C.F., Brumby, S.P., Guzder-Williams, B., Birch, T., Hyde, S.B., Mazzariello,
J., Czerwinski, W., Pasquarella, V.J., Haertel, R., Ilyushchenko, S., Schwehr, K.,
Weisse, M., Stolle, F., Hanson, C., Guinan, O., Moore, R., Tait, A.M. 2022. Dynamic
World, Near real-time global 10 m land use land cover mapping. *Scientific Data*, 9,
251. https://doi.org/10.1038/s41597-022-01307-4

Chakraborty, T., Lee, X. 2019. A simplified urban-extent algorithm to characterize
surface urban heat islands on a global scale and examine vegetation control on their
spatiotemporal variability. *International Journal of Applied Earth Observation and
Geoinformation*, 74, 269-280. https://doi.org/10.1016/j.jag.2018.09.015

Ermida, S.L., Soares, P., Mantas, V., Göttsche, F.-M., Trigo, I.F. 2020. Google Earth
Engine open-source code for land surface temperature estimation from the Landsat
series. *Remote Sensing*, 12(9), 1471. https://doi.org/10.3390/rs12091471

ESA. s. f. Sentinel-3 SLSTR Level-2 Land Surface Temperature. *Copernicus Data Space Ecosystem*. Consultado el 17 de noviembre de 2026. https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/S3SLSTRL2.html

Fisher, J. B., Lee, B., Purdy, A. J., Halverson, G. H., Dohlen, M. B., Cawse-Nicholson, K., Wang, A., Anderson, R. G., Aragon, B., Arain, M. A., Baldocchi, D. D., Baker, J. M., Barral, H., Bernacchi, C. J., Bernhofer, C., Biraud, S. C., Bohrer, G., Brunsell, N., Cappelaere, B., ... Hook, S. 2020. ECOSTRESS: NASA's next generation mission to measure evapotranspiration from the International Space Station. *Water Resources Research*, 56, e2019WR026058. https://doi.org/10.1029/2019WR026058

Gerace, A., Montanaro, M. 2017. Derivation and validation of the stray light
correction algorithm for the thermal infrared sensor onboard Landsat 8. *Remote
Sensing of Environment*, 191, 246-257. https://doi.org/10.1016/j.rse.2017.01.029

Gorelick, N., Hancher, M., Dixon, M., Ilyushchenko, S., Thau, D., Moore, R. 2017.
Google Earth Engine: planetary-scale geospatial analysis for everyone. *Remote
Sensing of Environment*, 202, 18-27. https://doi.org/10.1016/j.rse.2017.06.031

Mann, H.B. 1945. Nonparametric tests against trend. *Econometrica*, 13(3), 245-259.
https://doi.org/10.2307/1907187

MapBiomas Amazonía. s. f. Colección 4: mapas de cobertura y uso de la tierra. *MapBiomas Amazonía*. Consultado el 17 de noviembre de 2026. https://amazonia.mapbiomas.org/descargas/mapas-de-cobertura-y-uso/

Mildrexler, D.J., Zhao, M., Running, S.W. 2011. A global comparison between station
air temperatures and MODIS land surface temperatures reveals the cooling role of
forests. *Journal of Geophysical Research: Biogeosciences*, 116, G03025.
https://doi.org/10.1029/2010JG001486

NASA. s. f. Terra's new orbit. *Terra: The EOS Flagship*. Consultado el 17 de noviembre de 2026. https://terra.nasa.gov/about/terras-orbit-changes

Oke, T.R. 1982. The energetic basis of the urban heat island. *Quarterly Journal of
the Royal Meteorological Society*, 108(455), 1-24.
https://doi.org/10.1002/qj.49710845502

Peng, S., Piao, S., Ciais, P., Friedlingstein, P., Ottle, C., Bréon, F.-M., Nan, H.,
Zhou, L., Myneni, R.B. 2012. Surface urban heat island across 419 global big cities.
*Environmental Science & Technology*, 46(2), 696-703.
https://doi.org/10.1021/es2030438

Schwarz, N., Lautenbach, S., Seppelt, R. 2011. Exploring indicators for quantifying
surface urban heat islands of European cities with MODIS land surface temperatures.
*Remote Sensing of Environment*, 115(12), 3175-3186.
https://doi.org/10.1016/j.rse.2011.07.003

Sen, P.K. 1968. Estimates of the regression coefficient based on Kendall's tau.
*Journal of the American Statistical Association*, 63(324), 1379-1389.
https://doi.org/10.1080/01621459.1968.10480934

Voogt, J.A., Oke, T.R. 2003. Thermal remote sensing of urban climates. *Remote
Sensing of Environment*, 86(3), 370-384.
https://doi.org/10.1016/S0034-4257(03)00079-8

Weng, Q. 2009. Thermal infrared remote sensing for urban climate and environmental
studies: methods, applications, and trends. *ISPRS Journal of Photogrammetry and
Remote Sensing*, 64(4), 335-344. https://doi.org/10.1016/j.isprsjprs.2009.03.007

Zhou, D., Xiao, J., Bonafoni, S., Berger, C., Deilami, K., Zhou, Y., Frolking, S.,
Yao, R., Qiao, Z., Sobrino, J.A. 2019. Satellite remote sensing of surface urban heat
islands: progress, challenges, and perspectives. *Remote Sensing*, 11(1), 48.
https://doi.org/10.3390/rs11010048

## Figuras

\newpage

**Figura 1. Ventana horaria, resolución espacial y cadencia de los seis sensores térmicos utilizados. El tamaño del símbolo representa la frecuencia de observación.**

![](figuras/fig1.png){width=14cm}

\newpage

**Figura 2. Pendientes de Sen de la LST sobre superficie impermeable y referencia natural por ciudad y era Landsat. La correlación entre pendientes se calculó entre ciudades, no entre observaciones temporales.**

![](figuras/fig2.png){width=14cm}

\newpage

**Figura 3. Series de LST de la referencia y SUHI en las doce ciudades con referencia forestal homologable. El cambio de nivel observado alrededor de 2013 coincide con el cambio de sensor; la figura no atribuye causalmente su origen.**

![](figuras/fig3.png){width=14cm}

\newpage

**Figura 4. Pendiente de SUHI y factor de crecimiento del área impermeable por ciudad (n = 15). La asociación lineal simple tuvo R² = 0,115.**

![](figuras/fig4.png){width=14cm}

\newpage

**Figura 5. SUHI por ciudad, sensor, ventana horaria y clase de resolución. La cobertura temporal y las diferencias de escala se indican para evitar interpretar valores de sensores distintos como mediciones idénticas.**

![](figuras/fig5.png){width=14cm}

## Tablas

**Tabla 1.** SUHI diurna multianual 1985–2025 (serie MapBiomas, Landsat 30 m), LST
del bosque de referencia y número de años publicables por ciudad. Las tres últimas
son controles negativos: su referencia natural no es bosque húmedo.

| Ciudad | Subregión | SUHI (°C) | LST bosque ref. (°C) | n años |
|---|---|---:|---:|---:|
| Pucallpa | llanura | 8,34 | 30,66 | 36 |
| Puerto Maldonado | selva sur | 7,48 | 30,20 | 40 |
| Yurimaguas | llanura | 7,19 | 31,29 | 34 |
| Iquitos | llanura | 6,88 | 32,50 | 29 |
| La Merced | selva alta central | 6,79 | 26,44 | 41 |
| Satipo | selva alta central | 5,69 | 27,13 | 38 |
| Tarapoto | selva alta norte | 5,55 | 30,43 | 37 |
| Tingo María | selva alta central | 5,24 | 27,62 | 39 |
| Moyobamba | selva alta norte | 4,97 | 27,48 | 28 |
| Rioja | selva alta norte | 4,76 | 27,42 | 27 |
| Tocache | selva alta norte | 4,61 | 28,01 | 38 |
| Nueva Cajamarca | selva alta norte | 4,56 | 27,09 | 28 |
| Chachapoyas | andina (control) | 6,69 | 23,70 | 22 |
| Bagua Grande | valle seco (control) | 2,50 | 36,32 | 24 |
| Jaén | valle seco (control) | 0,69 | 36,76 | 28 |

**Tabla 2.** Descomposición de la tendencia diurna por era instrumental del registro
Landsat. Todas las cifras son pendientes de Sen y todos los agregados son **medianas
sobre las quince ciudades** (2.8). «Bosque / impermeable» es el cociente de las
medianas; «amplificación» es la mediana de los cocientes por ciudad; «acoplamiento»
es la correlación de Pearson entre ciudades de sus dos pendientes (n = 15).

| | L5/L7 (1985–2012) | L8/L9 (2013–2025) |
|---|---:|---:|
| LST impermeable | +1,36 °C/década | +1,26 °C/década |
| LST bosque de referencia | +0,84 | +0,34 |
| **SUHI** | **+0,55** | **+0,60** |
| Bosque / impermeable | 61 % | 27 % |
| Amplificación (impermeable/bosque) | 1,47 | 1,91 |
| Acoplamiento impermeable–bosque | r = 0,781 | r = 0,825 |
| Ciudades con SUHI al alza | 12 / 15 | 13 / 15 |
| *Idem, solo las 12 homologables* | *+0,54* | *+0,65* |
