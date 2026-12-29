# Heat islands and intraurban hotspots in Amazonian cities using a forest reference and different satellites

# Islas de calor y focos intraurbanos en ciudades amazónicas usando referencia forestal y diferentes satélites

**Autores:** Rodolfo Cárdenas-Vigo¹\*, https://orcid.org/0000-0002-4409-6820; Angela Milagros Nuñez-Satalaya¹, https://orcid.org/0000-0003-1125-4738; Leon Arturo Bendayan-Acosta¹, https://orcid.org/0009-0003-7824-6529; Juan José Palacios-Vega¹, https://orcid.org/0000-0002-0479-5053; Ricardo Zárate-Gómez¹, https://orcid.org/0000-0002-5904-8020; Tony Vizcarra-Bentos¹, https://orcid.org/0000-0002-4673-956X

¹ Instituto de Investigaciones de la Amazonía Peruana (IIAP), Iquitos, Perú

\* Autor de correspondencia: rcardebnasv@iiap.gob.pe

Correos electrónicos: rcardebnasv@iiap.gob.pe (R. Cárdenas-Vigo); mnunez@iiap.gob.pe (A. M. Nuñez-Satalaya); lbendayan@iiap.gob.pe (L. A. Bendayan-Acosta); jpalacios@iiap.gob.pe (J. J. Palacios-Vega); rzarate@iiap.gob.pe (R. Zárate-Gómez); tvizcarra@iiap.gov.pe (T. Vizcarra-Bentos)



## Resultados destacados

- Las medianas diurnas por ciudad van de +3,79 a +8,38 °C; las pendientes medianas son +0,54 y +0,70 °C/década según la era.
- El crecimiento urbano relativo presenta R² < 0,001 frente a la tendencia de la isla de calor entre ciudades.
- Las pendientes urbana y forestal se correlacionan entre ciudades (r = 0,909 y 0,872); las forestales son positivas.
- En once ciudades, los productos a 30 m dan +5,42 °C y a 1 km, +2,95 °C. Dieciocho quedan sin contraste a 1 km.
- El 10,9 % del núcleo urbano supera su mediana anual en 2 °C o más en al menos el 75 % de sus años válidos.



## Resumen

Cuantificamos el contraste urbano-forestal y la recurrencia térmica intraurbana en veintinueve ciudades amazónicas peruanas. Reconstruimos la isla de calor superficial urbana (SUHI) diurna entre 1985 y 2025 como diferencia de medianas de temperatura superficial con Landsat en una rejilla de 30 m y máscaras anuales de MapBiomas Perú colección 4. Retuvimos 994 años-ciudad. Las medianas multianuales de SUHI van de +3,79 a +8,38 °C y las pendientes medianas de Sen son +0,54 y +0,70 °C/década en las eras L5/L7 y L8/L9. El crecimiento relativo del área urbana presenta una asociación lineal cercana a cero con la tendencia entre ciudades (R² < 0,001). Las pendientes urbana y forestal se correlacionan entre ciudades (r = 0,909 y 0,872). Las pendientes forestales medianas son +0,49 y +0,30 °C/década. En once ciudades, los productos diurnos Landsat y MODIS presentan medianas de +5,42 y +2,95 °C. Sus diferencias de rejilla, periodo, máscaras y agregación impiden aislar la resolución. Dieciocho ciudades carecen de celdas suficientes para ese contraste a 1 km. Entre 2013 y 2025, en el núcleo urbano común, el 48,5 % de su superficie supera su mediana anual en al menos 2 °C algún año y el 10,9 % lo hace en al menos el 75 % de sus años válidos. La correlación mediana entre mapas es 0,79 (medianas entre ciudades). Estos resultados documentan la variabilidad de la referencia forestal, la dependencia del contraste respecto del producto satelital y la recurrencia parcial de las anomalías intraurbanas observadas por Landsat.

**Palabras clave:** referencia forestal; temperatura de la superficie terrestre;
productos satelitales; recurrencia intraurbana; teledetección térmica.

## Abstract

We quantified the urban–forest contrast and intraurban thermal recurrence in twenty-nine cities of the Peruvian Amazon. We reconstructed daytime surface urban heat island (SUHI) intensity during 1985–2025 as the difference between urban and forest median land surface temperature using Landsat on a 30 m grid and annual MapBiomas Peru Collection 4 masks, retaining 994 city-years. City-level multiannual SUHI medians range from +3.79 to +8.38 °C, and median Sen slopes are +0.54 and +0.70 °C per decade in the L5/L7 and L8/L9 eras. Relative urban-area growth shows a near-zero linear association with SUHI trends across cities (R² < 0.001). Urban and forest slopes correlate across cities (r = 0.909 and 0.872), and median forest slopes are +0.49 and +0.30 °C per decade. Across eleven cities, daytime Landsat and MODIS products yield medians of +5.42 and +2.95 °C. Differences in grid, period, masks and aggregation preclude isolating resolution. Eighteen cities lack enough cells for this contrast at 1 km. During 2013–2025, 48.5% of the common urban core exceeds its annual median by at least 2 °C in at least one observed year, and 10.9% does so in at least 75% of the valid years for each pixel. Median correlation between maps is 0.79 (across-city medians). These results document forest-reference variability, the dependence of the urban–forest contrast on the satellite product, and the partial recurrence of intraurban anomalies observed by Landsat.

**Keywords:** forest reference; land surface temperature; satellite products;
intraurban recurrence; thermal remote sensing.




## 1. Introducción

La isla de calor urbana es uno de los efectos ambientales más consistentes de la
urbanización (Oke, 1982), y su versión superficial —la SUHI, medida por
teledetección térmica— se ha consolidado como indicador de referencia por su
cobertura global y su trazabilidad (Voogt y Oke, 2003; Weng, 2009). La revisión
de Zhou *et al.* (2019) sobre cuatro décadas de literatura indica que el esfuerzo
se concentra en China, en verano y de día, y que Landsat y MODIS sustentan cerca
del 78 % de las publicaciones. Las ciudades intermedias tropicales, y en
particular las amazónicas, están escasamente representadas.

Ese vacío no es solo geográfico, sino de régimen. El contraste entre la superficie urbana y el dosel amazónico puede ser elevado por sus diferencias de cobertura y evapotranspiración: en este trabajo alcanza una mediana multianual de +8,38 °C en Pucallpa. El mismo
régimen convierte al bosque circundante en una referencia aparentemente ideal
—extensa, homogénea y estable—, y es esa estabilidad la que aquí se somete a
contraste. Mildrexler *et al.* (2011) examinaron el papel de los bosques en la relación entre temperatura superficial y temperatura del aire, y
Alkama y Cescatti (2016) mostraron que los cambios de cobertura forestal generan un
forzamiento biofísico propio; ambos resultados implican que un bosque de
referencia no constituye un termómetro invariante.

### 1.1. Objetivos

Nuestro objetivo es cuantificar la evolución de la SUHI diurna, examinar su asociación con la expansión del área urbana y caracterizar la evolución de sus términos urbano y forestal. Evaluamos también la magnitud y disponibilidad del indicador en distintos productos satelitales.

Los dos resultados que ordenan el contraste urbano-forestal son la variación de la temperatura medida en la referencia forestal y la dependencia de los niveles reportados respecto del producto satelital con que se miden. Comparamos productos que difieren simultáneamente en rejilla, periodo, máscaras y agregación. Examinamos además la distribución térmica dentro de la ciudad y, durante 2013–2025, la recurrencia espacial de excesos relativos a la mediana anual de un núcleo urbano común. Esta medida complementa la SUHI al identificar superficies reiteradamente cálidas respecto de su propio núcleo en las imágenes Landsat empleadas.

La asociación entre crecimiento relativo y tendencia de SUHI se estima entre ciudades. Establecer una jerarquía entre los efectos de la expansión, la referencia y el producto satelital requeriría un diseño que estimara sus contribuciones con incertidumbres comparables.

### 1.2. Justificación de la definición previa de la unidad de análisis

La interpretación de una tendencia del orden de medio grado por década frente a una desviación típica de diferencias interanuales de 1,16 °C en Landsat (2.4) requiere declarar el periodo observado y la sensibilidad a posibles discontinuidades instrumentales. Las comparaciones entre sensores
agravan el problema: Peng *et al.* (2012) y Schwarz *et al.* (2011) documentan que la
magnitud de la SUHI depende de la definición de las máscaras y de la resolución,
y Chakraborty y Lee (2019) que depende del algoritmo de delimitación urbana.
Ninguna de esas sensibilidades constituye un detalle de implementación:
determina la magnitud medida.

La sensibilidad más próxima a la que aquí se examina es la de la superficie de referencia. Liu, Z. *et al.* (2024) comparan doce definiciones de lo urbano y lo rural sobre ciento tres ciudades áridas y miden entre métodos una diferencia media de 1,41 °C de día y 1,09 °C de noche, con inversión del signo del indicador en cerca de la mitad de las ciudades durante el día. Liu, H. *et al.* (2023) contrastan siete delimitaciones de referencia no urbana sobre doscientas ochenta y una ciudades chinas, en verano y de día: la elección altera significativamente el valor del indicador en el 74 % y su naturaleza —isla de calor o de frío— en el 8 %, y afecta la magnitud y la dirección de las tendencias estadísticamente significativas en el 41 % y el 21 % de las ciudades, respectivamente; recomiendan referencias no urbanas estables. Aquí examinamos una cuestión complementaria: cómo cambian niveles y tendencias al restringir la referencia a píxeles de cobertura forestal persistente dentro del entorno de estudio. La geometría constante y la persistencia de clase no garantizan estabilidad térmica.

Examinamos tres diagnósticos para precisar la unidad de análisis: un posible cambio de nivel coincidente con una transición instrumental y dos reglas de procesamiento. La coincidencia temporal, la corrección del procedimiento y la identificación de una señal física requieren evidencias distintas.



## 2. Materiales y métodos

### 2.1. Área de estudio y universo

El universo lo constituyen las ciudades amazónicas peruanas según la definición
adoptada en este trabajo: localidades situadas en la región natural Selva
(clasificación GEOPERÚ) y con categoría urbana reconocida por el Instituto
Geográfico Nacional. De ese universo, veintinueve disponen de observaciones anuales utilizables dentro de 1985–2025 y constituyen la muestra analizada, con entre 26 y 41 años válidos por ciudad y 994 años-ciudad en total, distribuidas en cuatro subregiones: llanura amazónica (Iquitos,
Pucallpa, Yurimaguas, Requena, Contamana, Atalaya, Aguaytía), selva sur
(Puerto Maldonado, Pichari), selva alta norte (Tarapoto, Moyobamba,
Rioja, Nueva Cajamarca, Tocache, Lamas, Juanjuí, Bellavista, Soritor, Segunda
Jerusalén) y selva alta central (Tingo María, Satipo, La Merced, San Ramón,
Pichanaqui, Oxapampa, Villa Rica, Mazamari, Pangoa, Aucayacu). La muestra abarca
desde aglomeraciones de más de 200 000 habitantes hasta localidades de poco más
de 10 000, que es el límite inferior del criterio poblacional.

Una localidad más queda fuera por el tamaño de su referencia y no por su
geografía. Quillabamba cumple los criterios del universo, pero su dominio
forestal de referencia es de 661 a 1248 píxeles de 30 m, y en 30 de sus 37 años útiles queda por debajo del umbral operativo de 1000 píxeles —90 hectáreas— adoptado para este estudio. Según el diagnóstico del tamaño de la referencia, es la única localidad que incumple ese criterio en algún año, y la siguiente referencia más pequeña tiene entre 1858 y 2771 píxeles. Restringir Quillabamba a sus siete años admisibles la dejaría por debajo del mínimo operativo de ocho para estimar tendencias. Por ello la excluimos de los análisis, tablas y figuras. Estos umbrales fijan un tamaño mínimo de referencia, pero no garantizan precisión ni independencia entre píxeles.

Una segunda localidad sale por la cobertura efectiva de sus dominios y tampoco por su geografía. El control de calidad admite un año cuando la menor de las coberturas válidas de los dos dominios alcanza una fracción mínima del área delimitada. Fijamos esa fracción en el 80 %. Nauta presenta una cobertura urbana mediana del 67 %: el tercio ausente corresponde a la clase construida y lo retira el filtro de incertidumbre de la temperatura de superficie, y coincide con píxeles ópticamente más brillantes, compatibles con cubiertas de baja emisividad y una recuperación térmica menos fiable. No se trata de ausencia de pasadas: la mediana es de cinco escenas válidas por píxel urbano y ninguna queda a cero. Con ese umbral, Nauta no conserva ningún año útil y queda fuera de los análisis, tablas y figuras. Respecto del umbral del 60 % empleado en versiones anteriores de este análisis, el cambio retira 43 de 1037 años-ciudad —el 4 %—, repartidos entre veintiuna localidades. Nueve son los de Nauta y la siguiente más afectada, Requena, pierde siete y conserva veintiséis. Ninguna otra ciudad queda por debajo del mínimo operativo. La elección del 80 % no es crítica para la exclusión: la cobertura urbana mediana de Nauta es del 67 % y la siguiente por encima es del 93 %, de modo que cualquier valor entre ambas produce el mismo resultado. Medir una ciudad sobre dos tercios de su superficie no es medirla con menos precisión sino medir otra ciudad.

La comparación diurna multisensor alcanza a once ciudades de la muestra. Exige al menos cinco celdas de 1 km con LST válida por dominio, cada una cubierta en al menos el 50 % por su clase. Diez ciudades —La Merced, Lamas, Mazamari, Oxapampa, Pangoa, Pichanaqui, San Ramón, Satipo, Soritor y Tocache— no conservan ninguna celda forestal con ese criterio; otras ocho —Aguaytía, Aucayacu, Contamana, Juanjuí, Pichari, Tarapoto, Tingo María y Villa Rica— conservan entre una y cuatro celdas en alguno de los dominios. Las once restantes constituyen la muestra del contraste de niveles de 3.1 y 3.7. La pérdida de celdas respecto de versiones anteriores de este análisis no es temporal sino geométrica: relajar la persistencia exigida a la referencia al 95 % o al 80 % de los años multiplica los píxeles de 30 m y no recupera ninguna celda de 1 km, porque en selva alta el bosque está fragmentado y ninguna celda llega a cubrirse al 50 %. Este contraste empareja ciudades, pero no periodos, máscaras ni estadísticos temporales. La comparación de variación interanual de 2.4 utiliza, en cambio, años comunes de Landsat MapBiomas y MODIS. La falta de celdas suficientes a 1 km depende de la rejilla y las máscaras adoptadas; no demuestra ausencia física de bosque fuera de esa definición.

El subconjunto de once ciudades no es una muestra aleatoria del universo: selecciona manchas y referencias que las máscaras resuelven a escala kilométrica. Sus cifras no se extrapolan a las veintinueve. Adoptamos cinco celdas como umbral operativo, sin una evaluación de sensibilidad completa a ese valor o al alineamiento de la rejilla. Reducir el umbral respecto de diez no elimina esa dependencia geométrica.

Los productos nocturnos de 3.8 y la Tabla 8 contabilizan 205 noches ECOSTRESS a 70 m sobre las veintinueve ciudades, con mediana de siete por ciudad y rango de una a dieciséis; dan estimación en veintiocho, porque Iquitos no reúne ninguna noche que cubra entero su dominio. ASTER a 90 m contabiliza 179 noches, con mediana de cinco y rango de tres a doce, y aporta valor en las veintinueve. MODIS y VIIRS presentan estimación nocturna en once ciudades cada uno, bajo sus criterios de celdas mínimas. Ninguna cifra de la serie diurna principal depende de estas muestras.

**Tabla 8.** Niveles agregados de productos diurnos y nocturnos. Los diurnos usan once ciudades comunes pero difieren en periodo, máscaras y agregación (3.7), sin estimar un efecto aislado de resolución. Las medianas nocturnas corresponden a veintiocho ciudades con ECOSTRESS, veintinueve con ASTER y once con MODIS y con VIIRS. Solo el rango de los cuatro sensores usa las diez ciudades comunes; no hay emparejamiento por noche.

| | Día | Noche |
|---|---:|---:|
| SUHI a 30–90 m | +5,42 °C | +0,39 y +0,35 °C en los dos sensores finos |
| SUHI a 1 km | +2,95 °C | +0,26 a +0,47 °C |
| Contraste descriptivo entre sensores | niveles distintos según escala | rango entre medianas: 0,39 °C en las 10 ciudades con los 4 sensores |
| Acuerdo por ciudad entre los dos sensores finos | — | mismo signo en 20 de 28; discrepancia mediana 0,33 °C |

Tres localidades que el procesamiento cubre quedan fuera del universo por no
cumplir el criterio de región natural —Chachapoyas, andina, a 2 444 m; Bagua
Grande y Jaén, valles secos interandinos—. Su referencia natural no es bosque
húmedo, de manera que su SUHI mide el contraste frente a otro bioma y no es la
misma magnitud: no entran en ninguna cifra, tabla ni figura de este trabajo. La
delimitación del universo se argumenta en el material suplementario.

### 2.2. Sensores y procesamiento

Ejecutamos el procesamiento en Google Earth Engine (Gorelick *et al.*, 2017). La implementación utiliza las bandas de temperatura superficial Landsat Collection 2 Level 2, ST_B6 en L5/L7 y ST_B10 en L8/L9, convertidas a kelvin mediante DN·0,00341802 + 149,0 y después a grados Celsius. Aplicamos las máscaras de calidad y calculamos la mediana temporal por píxel de las escenas retenidas en cada año. Obtuvimos las descargas de ECOSTRESS (Fisher *et al.*, 2020) y ASTER de NASA LP DAAC, y Sentinel-3 SLSTR L2 LST del Copernicus Data Space Ecosystem (ESA, 2026). Todas las máscaras de cobertura proceden de MapBiomas Perú colección 4 (MapBiomas, 2026). Las anuales —superficie impermeable, área urbanizada y bosque de referencia— son la clasificación del año correspondiente. Las dos fijas se derivan de esa misma serie: el dominio urbano máximo, que ancla la banda altitudinal y el anillo de exclusión de la referencia, es la unión de las máscaras anuales de área urbanizada e impermeable sobre 1985–2025, y la referencia forestal persistente es la intersección de las máscaras anuales de bosque sobre 2000–2025, es decir los píxeles clasificados como bosque en los veintiséis años.

En la serie principal Landsat–MapBiomas, los dos términos de la ecuación (1) proceden del mismo producto de cobertura y año. El dominio urbano corresponde a la clase 24, infraestructura urbana, utilizada como aproximación a superficie impermeable en una rejilla de 30 m; el forestal comprende las clases 3 y 6, tierra firme e inundable. Esta simetría no se extiende automáticamente a los productos multisensor de 3.7 y 3.8, cuyas máscaras y periodos difieren. Fijamos la geometría del dominio de
referencia para definir un entorno comparable con la ciudad que no cambie con
la cobertura: banda altitudinal de ±150 m respecto de la
elevación mediana del dominio urbano, pendiente inferior a 15° sobre el modelo
de elevación Copernicus GLO-30, y exclusión de una vecindad de la envolvente urbana máxima mediante 17 iteraciones de dilatación con conectividad de cuatro vecinos sobre la rejilla de 30 m. Su alcance medido es de 510 m sobre los ejes y 339 m en la diagonal, por lo que no equivale a una banda euclidiana uniforme de 500 m; la superficie excluida sí es equivalente, 613 celdas frente a las 609 del disco de 500 m. Dentro de ese dominio, cada año aporta
los píxeles que ese año eran bosque.

La referencia anual identifica el bosque clasificado en cada fecha dentro de un dominio geométrico constante. La geometría fija no garantiza una composición estable: la deforestación, la regeneración y los errores de clasificación pueden cambiar los píxeles que contribuyen a la mediana. La coincidencia de producto y año entre los dos dominios establece una definición operativa común, pero no elimina por sí sola los cambios de composición ni los sesgos de clasificación.

Empleamos seis sensores térmicos en cuatro ventanas horarias y rejillas de 30 m a 1 km (Tabla 1), agrupadas en finas y kilométricas para describir los productos. Mantenemos Sentinel-3 como serie paralela, sin fusionarla con ASTER ni MODIS.

**Tabla 1.** Ventana horaria, rejilla, cadencia y agregación. σ es la desviación típica de diferencias entre años consecutivos sobre años comunes de once ciudades hasta 2021 (2.4); combina variación física y muestreo y no determina un bloque mínimo. Las muestras nocturnas finas son agregados de adquisiciones disponibles, sin representatividad climatológica establecida.

| Sensor | Ventana | Rejilla | Cadencia efectiva | σ (°C) | Agregación |
|---|---|---:|---|---:|---:|
| Landsat 5/7/8/9 | V2 (~10:00–10:30) | 30 m | 7–10 años útiles/década | 1,156 | serie anual |
| ASTER | V3 (recorte nocturno 2000–2021) | 90 m | 3–12 noches en ciudades con valor (mediana 5) | — | agregado de noches disponibles |
| ECOSTRESS | V3–V4 (variable) | 70 m | 1–16 noches/ciudad (mediana 7) | — | compuesto de noches disponibles |
| MODIS Terra/Aqua | V2 y V4 (dos horas por fase) | 1 km | nominal diaria; mezcla de plataformas | 0,317 | serie anual |
| VIIRS | V2 y V4 | 1 km | diaria | — | serie anual |
| Sentinel-3 SLSTR | V1 y V3 | 1 km | nominal diaria; celdas por ciudad y fase (Tabla 4) | — | agregado del producto |

### 2.3. Indicador y descomposición

$$\mathrm{SUHI} = \operatorname{mediana}(\mathrm{LST}\mid\text{impermeable}) - \operatorname{mediana}(\mathrm{LST}\mid\text{bosque de referencia})$$

\(1)

La referencia de la serie principal comprende los píxeles clasificados como bosque en el año t dentro del dominio geométrico de 2.2. El dominio urbano también corresponde al año t. Ambos términos combinan variación térmica y cambios de composición espacial. El contraste entre dominios urbanos fijo y anual responde a preguntas distintas y no se evalúa en la serie principal (3.6).

Analizamos por separado los dos términos de la ecuación (1). Un mismo aumento de la SUHI puede proceder de calentamiento urbano, enfriamiento forestal o cambios en ambos dominios. Estimamos las tendencias con la pendiente de Sen (Sen, 1968) y evaluamos su significación con Mann–Kendall (Mann, 1945), modificado según Hamed y Rao (1998). Aplicamos la corrección a los rangos de los residuos tras retirar la tendencia de Sen y truncamos su factor inferiormente en uno. Compactamos la serie y tomamos como retardo la posición entre observaciones válidas; así, tratamos como consecutivos años separados por huecos de calendario. Estimamos por separado las pendientes de la SUHI, de la temperatura urbana y de la forestal, sobre sus propias series anuales, sin derivarlas unas de otras.

Además del nivel mediano reportamos el percentil 95 de la LST del dominio
impermeable frente a la misma referencia forestal, que caracteriza la cola
cálida de la distribución intraurbana, y la clasificación ecológica UTFVI de
Zhang *et al.* (2006). Aplicamos su expresión original, (T − T_media)/T_media
evaluada en kelvin, donde T_media es la media de la LST del área de estudio, y
sus seis clases, implementadas como intervalos [límite inferior, límite superior): < 0; [0; 0,005); [0,005; 0,010); [0,010; 0,015); [0,015; 0,020); y ≥ 0,020. La asignación exacta del cero a la segunda clase sigue el código y no altera la suma de clases 1 a 3. El índice usa la media de los píxeles válidos del área completa y se resume sobre los píxeles urbanos. La unidad no es indiferente: al ser un cociente de temperaturas, el
índice no es invariante al origen de la escala, y la fuente trabaja en kelvin
—sus mapas de LST van rotulados en esa unidad—, mientras que parte de la
literatura posterior lo aplica en grados Celsius, de modo que los umbrales no son
trasladables entre ambas convenciones. Calculamos además una variante con la media restringida al dominio impermeable, siguiendo a Sakretz *et al.* (2026) y Sobrino e Irakulis (2020), sobre los mismos píxeles y años en ambas variantes. Sustituir T_media modifica tanto el centrado del numerador como el denominador; comparamos sus fracciones en 3.10.

### 2.4. Unidad de análisis: tres ejes y una formulación

Definimos la unidad de análisis por la hora de paso, la resolución espacial y el tramo temporal de agregación. Las ventanas horarias nominales de los sensores se indican en la Tabla 1 y deben distinguirse de la hora efectiva de cada escena. La comparación espacial separa las rejillas finas de la de 1 km; en Landsat, una rejilla de 30 m no equivale a resolución térmica nativa de 30 m. Los años válidos constituyen las observaciones de la inferencia de tendencia, mientras que utilizamos los bloques temporales para presentar su evolución. La Figura 1 esquematiza estas ventanas y rejillas.

![](<X:/ISLAS DE CALOR/Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig1_tres_ejes.png>){width=16cm}

**Figura 1.** Esquema de ventanas nominales (V1–V4) y rejillas de los productos empleados. Un sensor puede aparecer en varias ventanas; las posiciones no son horas efectivas de adquisiciones emparejadas. Los símbolos tienen igual tamaño y no representan recuentos. Cadencia y agregación temporal se describen en la Tabla 1. La rejilla Landsat de 30 m no es su resolución térmica nativa.

El tramo de agregación no se deriva de un criterio de detectabilidad. El producto de variación interanual calcula la desviación típica de diferencias entre años de calendario consecutivos, sobre años comunes de once ciudades hasta 2021: 1,156 °C en Landsat y 0,317 °C en MODIS. Combina variación física y de muestreo y no estima por sí solo el error anual ni la incertidumbre de una pendiente. Una longitud mínima detectable exigiría fijar significación y potencia y modelar dependencia temporal, huecos y estimador. Empleamos la década como escala de presentación y los años válidos para la inferencia, sin un mínimo derivado de ese cociente de señal y variación.

### 2.5. Reglas de comparación entre series

La comparación directa requiere compatibilidad de hora, resolución, periodo, máscaras, agregación y calidad (Tabla 2). Un producto grueso no valida por sí solo el fino. Los valores +5,42 °C a 30 m y +2,95 °C a 1 km de once ciudades proceden de resúmenes distintos y no aíslan resolución. Tampoco una diferencia entre ventanas identifica un efecto horario si cambian años, superficies o recuperación de LST. El desfase debe describirse junto con los productos que lo generan, sin aplicar una constante universal.

**Tabla 2.** Alcance de comparaciones entre productos. Coincidir en ventana y rejilla no basta sin periodos, máscaras, calidad y agregación compatibles.

| Situación | ¿Comparable? | Procedimiento |
|---|---|---|
| Misma ventana y rejilla | Condicionada | emparejar años, máscaras, agregación y calidad; acuerdo no prueba equivalencia |
| Misma ventana, distinta resolución | Descriptiva | +5,42 y +2,95 °C comparan productos con diferencias adicionales a rejilla |
| Distinta ventana, misma rejilla | Descriptiva | sin controlar periodo, máscaras y agregación no se aísla la hora |
| Distinta ventana y rejilla | Descriptiva | declarar diferencias de producto; el contraste no valida ambos productos |
| V3 frente a V4 | Descriptiva | rango de 0,39 °C entre medianas de cuatro sensores en diez ciudades; no prueba equivalencia |

En las diez ciudades con valor nocturno de los cuatro sensores, las medianas son +0,22 °C en ECOSTRESS, +0,24 °C en ASTER, +0,12 °C en MODIS y +0,51 °C en VIIRS: el rango es 0,39 °C. En las veintiocho con ECOSTRESS y ASTER, la mediana de discrepancias absolutas es aproximadamente 0,33 °C y el máximo 2,21 °C. Las diferencias combinan hora, periodo, máscara, resolución y procesamiento; la proximidad agregada no demuestra equivalencia ni ausencia de sesgo común.

### 2.6. Agregación de máscaras a la rejilla gruesa

Llevar máscaras de 30 m a celdas de 1 km admite dos criterios: presencia (basta un píxel de la clase) o fracción de área. Adoptamos una cobertura de al menos el 50 % en ambos dominios. Para el contraste con MODIS exigimos cinco celdas con LST válida por dominio. Con cero celdas el dominio no puede medirse, y con una a cuatro las celdas son insuficientes. Implementamos la agregación local por promedio de la máscara binaria sobre la rejilla de destino y mantenemos una vía Earth Engine con reduceResolution. Su equivalencia numérica exige comprobar rejilla, proyección, ponderación y bordes sobre los mismos insumos. Sentinel-3 conserva un criterio propio por pasada: exige hasta tres celdas urbanas y diez forestales, limitado al número de celdas disponibles en cada máscara y con un mínimo de una por dominio. Los niveles obtenidos con menos celdas que el requisito de MODIS se interpretan como estimaciones con pocas celdas.

### 2.7. Control de calidad y verificación de reglas

Además de máscaras de nube y calidad térmica, filtramos escenas por temperatura y contraste espacial, y años por escenas y cobertura. La serie principal exige al menos tres escenas; clasifica como publicable una cobertura mínima del 90 % en ambos dominios y como valido una del 80 %. El control físico descarta también SUHI ≤ 0 °C o temperatura forestal inferior al umbral de su ciudad. Por depender de la respuesta y su referencia, este filtro requiere una sensibilidad específica (4.4). Verificamos qué reglas están implementadas y distinguimos en 3.5 los efectos de procesamiento de la exploración del cambio de nivel de 2013.

### 2.8. Exploración de cambios de nivel

La diferencia entre medianas de ventanas temporales anteriores y posteriores a un corte puede combinar un cambio de nivel, evolución térmica y diferencias de muestreo. Para explorar el cambio de nivel condicionado a una tendencia lineal común a ambos periodos ajustamos por mínimos cuadrados, ciudad por ciudad,

$$\mathrm{LST} = a + b\cdot(\text{año} - \text{corte}) + c\cdot 1\{\text{año} \geq \text{corte}\}$$

\(2)

El coeficiente b describe la tendencia lineal y c el cambio de nivel bajo esos supuestos. Exigimos al menos cinco años válidos a cada lado del corte. Aplicamos el modelo a la temperatura urbana, la forestal y su diferencia. Describimos la coincidencia de signo de c entre ciudades con una prueba de signos bilateral; su interpretación inferencial presupone independencia entre ciudades, que puede incumplirse por la variabilidad regional compartida. La coincidencia de signos no identifica por sí sola un sesgo instrumental ni sustituye la incertidumbre de los coeficientes individuales.

Elegimos el año 2013 por la incorporación de Landsat 8. Repetimos la ecuación (2) con cortes de 2000 a 2020 para describir la sensibilidad a la fecha. Estos ajustes comparten datos y sus contrastes están correlacionados. Reportamos como nominales los valores p del corte propuesto; los demás cortes son exploratorios y no constituyen una prueba confirmatoria conjunta. La Figura 3 muestra los resultados para los distintos cortes.

![](<X:/ISLAS DE CALOR/Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig3_perfil_cortes.png>){width=16cm}

**Figura 3.** Cambio de nivel mediano estimado con la ecuación (2), número de ciudades con coeficiente negativo y valores p nominales de la prueba de signos para los cortes de 2000 a 2020. Se analizan por separado la temperatura urbana, la forestal y la SUHI. En el término forestal, los cortes con coincidencia nominal de signos son 2005, 2006, 2012, 2013 y 2020; en la SUHI, 2007–2009 y 2011–2016. Los cortes alternativos son exploratorios y la anchura del perfil no identifica una causa instrumental.

La anchura del perfil no es un criterio validado para distinguir tendencia y discontinuidad. Una tendencia exactamente lineal queda absorbida por b; la monotonía por sí sola no obliga a producir un coeficiente c del mismo signo. La curvatura, las pendientes distintas entre periodos, los huecos de calendario y los cambios de muestreo pueden producir perfiles amplios o concentrados. Por ello, la proximidad de un cambio de nivel a 2013 se considera compatible con la transición instrumental, sin atribuirle un origen exclusivo.

### 2.9. Agregación entre ciudades y convenciones de cociente

Las cifras agregadas son medianas entre ciudades, salvo indicación expresa. La Tabla 5 exige al menos cinco observaciones válidas a cada lado de 2013 y reúne veintinueve ciudades. La Tabla 6 utiliza las ciudades con al menos ocho observaciones válidas dentro de cada era, de acuerdo con el generador de pendientes: veintinueve en ambas. Los análisis con otros sensores conservan las muestras específicas declaradas en 2.1. Admitimos los años con flag_calidad publicable o valido. Restringir la muestra a publicable cambia su cobertura espacial y temporal, por lo que el criterio debe acompañar a los agregados.

**Tabla 5.** Cambios de nivel observados entre ventanas y coeficientes de la ecuación (2). La columna de ventanas resta las medianas entre ciudades de sus niveles temporales en 2005–2012 y 2013–2020, y combina evolución térmica y posible cambio de nivel. La regresión estima un desplazamiento condicionado a una tendencia lineal común. La prueba de signos es bilateral, nominal y supone independencia entre ciudades con al menos cinco años a cada lado del corte. Los cortes alternativos con p nominal <0,05 son exploratorios; la anchura del perfil no distingue de manera concluyente tendencia y discontinuidad.

| Serie | Ventanas (°C) | Salto en 2013, ec. (2) (°C) | Tendencia, ec. (2) (°C/década) | Signos negativos | *p* | Otros cortes con signo consistente |
|---|---:|---:|---:|---:|---:|---|
| LST impermeable | +1,55 | +0,25 | +0,95 | 13 / 29 | 0,711 | 2007 |
| LST bosque de referencia | +1,86 | +0,80 | +0,41 | 4 / 29 | < 0,001 | 2005, 2006, 2012, 2020 |
| SUHI | −0,28 | −0,42 | +0,53 | 24 / 29 | < 0,001 | 2007, 2008, 2009, 2011, 2012, 2014, 2015, 2016 |

**Tabla 6.** Pendientes de Sen estimadas por separado y agregados por era Landsat. Las pendientes se resumen por su mediana entre veintinueve ciudades en cada era, L5/L7 y L8/L9, con al menos ocho años válidos (2.9). Se incluyen cociente de medianas forestal/urbana, correlación de Pearson entre pendientes y recuentos de signos positivos. Las tres pendientes no son aditivas; el cociente es descriptivo, sin representar contribución ni amplificación física.

| Indicador | L5/L7 (1985–2012) | L8/L9 (2013–2025) |
|---|---:|---:|
| LST impermeable | +1,12 °C/década | +1,17 °C/década |
| LST bosque de referencia | +0,49 | +0,30 |
| SUHI | +0,54 | +0,70 |
| Cociente de medianas de pendientes forestal/urbana (descriptivo) | 44 % | 25 % |
| Acoplamiento impermeable–bosque | r = 0,909 | r = 0,872 |
| Ciudades con tendencia positiva de la SUHI | 25 / 29 | 27 / 29 |

La Tabla 6 reporta el cociente de las medianas de las pendientes forestal y urbana y la correlación de Pearson entre ambas pendientes entre ciudades. El primero es un estadístico descriptivo y no representa una fracción de contribución ni un factor físico de amplificación. No reportamos, en cambio, la mediana de los cocientes por ciudad: una razón de pendientes se vuelve inestable cuando la forestal es cercana a cero o negativa, lo que ocurre en varias ciudades, y no se dispone de una incertidumbre para ella. La correlación compara ciudades, no la evolución temporal dentro de cada una.

### 2.10. Persistencia interanual de los focos intraurbanos

El percentil 95 y el UTFVI resumen la distribución térmica de una superficie en un año. Para examinar su recurrencia espacial definimos, dentro de la era L8/L9 (2013–2025) y sobre los años admitidos en 2.9, un núcleo urbano común. Exigimos al menos ocho años útiles por ciudad y cien celdas de rejilla en el núcleo. Este reúne los píxeles clasificados como infraestructura urbana (clase 24 de MapBiomas) en todos los años útiles y con LST válida en al menos el 75 % de ellos. El exceso intraurbano de un píxel en el año t es su LST menos la mediana de los píxeles válidos del núcleo en ese año. El dominio cartográfico es fijo, aunque los píxeles con LST válida que contribuyen a la mediana pueden variar. Este centrado elimina los desplazamientos aditivos uniformes en el núcleo y evita la incorporación de nuevos píxeles clasificados como urbanos al dominio del cálculo. Restringimos el periodo a Landsat 8 y 9 para reducir diferencias interinstrumentales.

Denominamos foco persistente, en sentido operativo, al píxel del núcleo cuyo exceso alcanza 2 °C en al menos el 75 % de sus años con LST válida. Ambos valores son convencionales. Repetimos el cálculo con umbrales de 1,5, 2 y 3 °C y frecuencias del 60, 75 y 90 %. Los mapas se comparan mediante correlaciones de Pearson sobre píxeles válidos en común, con un mínimo de cien celdas por pareja de años. Calculamos las transiciones de clase solo entre años de calendario consecutivos, sobre celdas válidas en ambas fechas. La referencia exploratoria de azar supone que las posiciones se reasignan independientemente cada año y usa una distribución Poisson-binomial con las proporciones anuales de celdas válidas que exceden 2 °C. Aplicamos a cada píxel la misma regla que a la frecuencia observada: la cola se evalúa sobre sus propios años con LST válida, con las proporciones de esos años y el mínimo de éxitos correspondiente al 75 % de ellos, y se promedia sobre el núcleo agrupando los píxeles por patrón de validez. La referencia conserva la proporción anual de excesos, pero no la estructura espacial de los mapas. La rejilla de 30 m sobremuestrea la resolución térmica nativa de 100 m y los píxeles vecinos están espacialmente correlacionados.

### 2.11. Estratificación altitudinal

Agrupamos las ciudades por la elevación mediana de su área de interés, con corte de 400 m inspirado en la transición entre Omagua y Rupa Rupa de Pulgar Vidal (1941). El estrato superior incluye también elevaciones por encima de los 1000 m. Comparamos seis variables mediante U de Mann–Whitney bilateral (nivel de SUHI, temperatura forestal, brecha intraurbana, pendiente de Sen, años útiles y nivel nocturno ECOSTRESS) y describimos cuántas ciudades pueden medirse a 1 km. Tomamos la ciudad como unidad de comparación y usamos 0,05/6 como umbral nominal de Bonferroni para las seis pruebas. La estratificación es descriptiva y la elevación del área de interés es una aproximación al piso ocupado por la ciudad.



## 3. Resultados

### 3.1. Unidad de análisis de cada serie

La Tabla 1 resume ventana horaria, rejilla, cadencia y agregación de cada sensor. Los ensayos de selección de escenas, nube, meses y mínimos de píxeles no aportan aquí una estimación de potencia que permita declarar un umbral detectable del 10 %. El contraste de niveles en once ciudades produce medianas de +5,42 °C en Landsat y +2,95 °C en MODIS bajo las diferencias de periodo, máscaras y agregación de 2.5. Diez ciudades carecen por completo de celdas mayoritariamente forestales con las máscaras empleadas a 1 km y otras ocho conservan entre una y cuatro celdas en alguno de los dos dominios. La comparación de variación interanual utiliza las mismas ciudades, pero años comunes de MapBiomas y MODIS: sus niveles no son intercambiables con los del resumen multisensor.

Los ensayos de composición no agotan las decisiones de diseño posibles ni permiten separar varianza física y de muestreo.

El cociente agregado de desviaciones interanuales es compatible en orden de magnitud con una diferencia de frecuencia de observación. Con medianas reportadas de 11 observaciones por año en Landsat y 136,5 en MODIS, un modelo ideal de observaciones independientes con igual variabilidad y estimador daría √(136,5/11) = 3,52; la razón de desviaciones agregadas reportadas es 3,65. Esos supuestos no se cumplen necesariamente: cambian resolución, composición temporal y máscaras, y las observaciones pueden estar correlacionadas. La coincidencia aproximada de razones agregadas no identifica error de muestreo puro ni acota su contribución frente a la variación física.

### 3.2. Tendencia de la SUHI por era instrumental

Las medianas multianuales por ciudad sobre los años retenidos de 1985–2025 van de +3,79 °C en Lamas a +8,38 °C en Pucallpa (Tabla 3). Describen la muestra y el filtro adoptados; la magnitud por sí sola no define un régimen amazónico. Delimitamos la muestra por criterio geográfico.

**Tabla 3.** SUHI diurna multianual 1985–2025 (Landsat 30 m; numerador
impermeable y referencia forestal de MapBiomas colección 4, ambos resueltos año
a año según 2.2): nivel mediano, percentil 95 del dominio impermeable, amplitud térmica
intraurbana como mediana de diferencias anuales emparejadas, pendiente de Sen y valores p nominales con Mann–Kendall modificado. El percentil 95 se expresa como exceso sobre la referencia forestal.

| Ciudad | Subregión | n años | SUHI (°C) | *P*₉₅ sobre bosque (°C) | Brecha anual emparejada (°C) | Sen (°C/década) | *p* nominal (MK mod.) |
|---|---|---:|---:|---:|---:|---:|---:|
| Pucallpa | llanura | 37 | 8,38 | 12,77 | 4,51 | +0,44 | 0,003 |
| Yurimaguas | llanura | 36 | 7,57 | 12,68 | 5,13 | +0,83 | < 0,001 |
| Puerto Maldonado | selva sur | 40 | 7,46 | 11,49 | 3,74 | +0,44 | 0,008 |
| Iquitos | llanura | 33 | 6,89 | 16,37 | 9,42 | +0,38 | 0,014 |
| Juanjuí | selva alta norte | 30 | 6,59 | 10,62 | 3,97 | +0,26 | 0,279 |
| San Ramón | selva alta central | 36 | 6,56 | 11,13 | 4,60 | +0,11 | 0,294 |
| La Merced | selva alta central | 41 | 6,46 | 10,97 | 4,60 | +0,18 | 0,229 |
| Aucayacu | selva alta central | 30 | 6,38 | 9,71 | 3,20 | −0,46 | 0,011 |
| Aguaytía | llanura | 32 | 6,15 | 10,05 | 4,00 | 0,00 | 0,987 |
| Tarapoto | selva alta norte | 39 | 5,92 | 10,52 | 4,72 | +0,53 | < 0,001 |
| Bellavista | selva alta norte | 30 | 5,91 | 9,28 | 3,40 | +0,17 | 0,261 |
| Tingo María | selva alta central | 40 | 5,64 | 10,09 | 4,59 | −0,21 | 0,010 |
| Tocache | selva alta norte | 38 | 5,48 | 9,56 | 4,14 | +0,11 | 0,466 |
| Atalaya | llanura | 37 | 5,42 | 9,14 | 3,76 | +0,90 | < 0,001 |
| Pichanaqui | selva alta central | 38 | 5,35 | 9,47 | 4,11 | +0,55 | 0,011 |
| Segunda Jerusalén | selva alta norte | 28 | 5,26 | 9,36 | 4,05 | +0,38 | 0,041 |
| Satipo | selva alta central | 38 | 5,15 | 9,82 | 4,91 | +0,15 | 0,076 |
| Contamana | llanura | 29 | 5,15 | 9,62 | 4,34 | +0,15 | 0,586 |
| Villa Rica | selva alta central | 36 | 5,09 | 8,47 | 3,39 | +0,41 | 0,002 |
| Moyobamba | selva alta norte | 30 | 5,06 | 8,88 | 3,78 | +0,33 | 0,002 |
| Requena | llanura | 26 | 4,93 | 10,07 | 4,95 | +0,13 | 0,427 |
| Rioja | selva alta norte | 28 | 4,91 | 8,96 | 3,91 | +0,28 | 0,026 |
| Mazamari | selva alta central | 38 | 4,80 | 9,67 | 4,89 | −0,03 | 0,687 |
| Oxapampa | selva alta central | 34 | 4,78 | 8,34 | 3,39 | +0,57 | < 0,001 |
| Nueva Cajamarca | selva alta norte | 32 | 4,74 | 8,46 | 3,55 | +0,36 | 0,005 |
| Pangoa | selva alta central | 38 | 4,69 | 9,50 | 4,26 | −0,04 | 0,744 |
| Soritor | selva alta norte | 28 | 4,68 | 8,72 | 3,99 | +0,38 | < 0,001 |
| Pichari | selva sur | 37 | 4,25 | 8,15 | 3,81 | +0,62 | < 0,001 |
| Lamas | selva alta norte | 35 | 3,79 | 7,71 | 4,02 | +0,01 | 0,955 |

Sobre la serie completa, la pendiente mediana es +0,28 °C/década, positiva en 24 de las 29 ciudades. Diecisiete tendencias alcanzan significación nominal al 5 % con Mann–Kendall modificado. Estos contrastes por ciudad no constituyen una prueba conjunta de tendencia regional. Las cinco ciudades sin pendiente positiva son Aucayacu, Tingo María, Pangoa, Mazamari y Aguaytía, esta última con −0,004 °C/década, que redondea a cero en la Tabla 3. En Aucayacu (−0,46 °C/década) y Tingo María (−0,21 °C/década) el descenso es nominalmente significativo y coexiste con pendientes positivas de temperatura urbana y forestal, mayores en el término forestal. Esa evolución del contraste no demuestra enfriamiento urbano ni degradación del bosque.

La Tabla 6 resume las pendientes por era instrumental, y la Figura 2 presenta las de ambas temperaturas por ciudad. La pendiente mediana de SUHI es positiva en las dos eras —+0,54 y +0,70 °C/década, con signo positivo en veinticinco y veintisiete de las veintinueve ciudades—, medidas con sensores distintos sobre periodos distintos. La segunda era comprende solo 13 años y puede ser sensible a pocos años y al muestreo. Ese predominio no demuestra igualdad de tasas, aceleración ni replicación independiente. Reportamos las eras por separado ante la sensibilidad al cambio de nivel de 2013 (3.5).

![](<X:/ISLAS DE CALOR/Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig2_descomposicion_por_era.png>){width=16cm}

**Figura 2.** Pendientes de Sen de las temperaturas urbana y forestal por ciudad y era (1985–2012 y 2013–2025), estimadas por separado con al menos ocho años válidos. Las ausencias se dejan sin barra. Las correlaciones entre pendientes son r = 0,909 y 0,872; las pendientes de SUHI, estimadas sobre su propia serie, se resumen en la Tabla 6.

### 3.3. Contraste de la hipótesis de expansión urbana

Las cuatro hipótesis de cobertura contrastadas están en la Tabla 7, y la Figura 4
presenta la relación con el crecimiento relativo del área urbana.

![](<X:/ISLAS DE CALOR/Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig4_expansion_no_explica.png>){width=16cm}

**Figura 4.** Asociación entre el factor de crecimiento del área urbana (último / primer año disponible) y la pendiente de Sen de SUHI de la serie completa. Cada punto corresponde a una de veintinueve ciudades; se rotulan los extremos de ambos ejes para evitar superposición de nombres. R² < 0,001. La figura utiliza los mismos pares por ciudad que la Tabla 7.

**Tabla 7.** Asociaciones entre métricas de cobertura y pendiente de Sen de SUHI de la serie principal, una observación por ciudad (n = 29). Factor de crecimiento y pérdida acumulada se calculan entre extremos disponibles; cambios decenales de área mediante pendientes de Sen de series anuales, expresadas por década. Los periodos de cobertura y temperatura pueden diferir entre ciudades.

| Hipótesis contrastada | R² | r | n |
|---|---:|---:|---:|
| Pérdida acumulada de bosque | 0,125 | +0,353 | 29 |
| Crecimiento del área impermeable (factor último / primer año disponible de cobertura) | < 0,001 | +0,007 | 29 |
| Cambio decenal del área impermeable | 0,058 | +0,240 | 29 |
| Cambio decenal del área de bosque | 0,066 | −0,257 | 29 |

Las ciudades multiplicaron su superficie impermeable entre 1,5 y 9,6 veces, y ese
crecimiento no ordena las tendencias de la SUHI: la regresión simple de la
pendiente de Sen sobre el factor de crecimiento da R² < 0,001 (r = +0,007, n = 29), una asociación lineal estimada cercana a cero en esta muestra, sin que ello excluya otros efectos de la urbanización. Las otras métricas presentan asociaciones lineales pequeñas, aunque no idénticas: R² = 0,125 para la pérdida acumulada de bosque, 0,058 para el cambio decenal del área urbana y 0,066 para el cambio decenal del área forestal.

El resultado corresponde a la muestra de veintinueve ciudades y a la métrica de crecimiento relativo empleada. No evalúa densificación, materiales, vegetación interna ni otros cambios urbanos, y no debe interpretarse como una refutación general de su influencia térmica.

La asociación se estima entre ciudades, con una observación por ciudad, y no describe variación dentro de cada ciudad. Un contraste intraurbano no sería equivalente: la temperatura forestal forma parte de la definición de la respuesta y comparte con ella información y errores de medida, de modo que sus coeficientes no cuantificarían contribuciones causales comparables.

Los resultados no identifican un mecanismo dominante. La escasa asociación lineal con el área delimita la capacidad explicativa de esa métrica, sin descartar otros efectos urbanos. La distribución intraurbana de 3.10 caracteriza heterogeneidad térmica superficial y no exposición poblacional.

### 3.4. Acoplamiento entre las tendencias de ambas superficies

La correlación entre ciudades de las pendientes de Sen urbana y forestal es r = 0,909 en L5/L7 y r = 0,872 en L8/L9, estimadas dentro de cada era. El patrón es compatible con una evolución térmica compartida. Sin embargo, las observaciones Landsat y los errores de recuperación, atmósfera y muestreo son comunes a ambos términos; la estimación por eras no elimina esas fuentes de asociación. Sin intervalos de incertidumbre para la diferencia entre correlaciones no se establece que el acoplamiento sea igual en ambos periodos.

La SUHI es la diferencia anual entre las dos medianas zonales y su tendencia se estima sobre esa diferencia, sin imponer una identidad entre las tres pendientes de Sen. En Tingo María la pendiente de SUHI de la serie completa es −0,21 °C/década, mientras ambas pendientes térmicas son positivas y la forestal mayor. Esa coexistencia ilustra que un descenso del contraste no equivale a enfriamiento urbano ni permite evaluar por sí solo el estado de la ciudad.

### 3.5. Posibles discontinuidades y efectos de implementación

El primer diagnóstico examina un posible cambio de nivel en 2013, coincidente con la incorporación de Landsat 8. La diferencia entre las medianas agregadas de 2005–2012 y 2013–2020 es +1,55 °C en el término urbano, +1,86 °C en el forestal y −0,28 °C en la SUHI. Estos contrastes no son la mediana de las diferencias por ciudad y no separan un cambio de nivel de la evolución térmica y del muestreo durante el intervalo.

Con la ecuación (2), que separa ambos componentes bajo el supuesto de una tendencia lineal común, se obtienen los coeficientes de la Tabla 5. El término forestal presenta un salto mediano de +0,80 °C en 2013, con el mismo signo en veinticinco de las veintinueve ciudades (p < 0,001), y su perfil de cortes presenta coincidencia nominal de signos en cinco de veintiuna fechas —2005, 2006, 2012, 2013 y 2020—, de modo que el año preespecificado destaca entre sus vecinos sin quedar aislado de ellos. Un perfil así es compatible con un cambio de nivel en 2013, pero también con una evolución temporal que el modelo recoge como salto en varios cortes contiguos, y por sí solo no permite atribuir el coeficiente a la transición instrumental. En la superficie urbana no se detecta una coincidencia de signos en 2013 bajo este modelo: su salto ajustado es de +0,25 °C con trece ciudades de signo negativo sobre veintinueve (p = 0,711), y de los veintiún cortes solo 2007 reúne coincidencia nominal.

En la SUHI, el coeficiente ajustado en 2013 es −0,42 °C, negativo en 24 de las 29 ciudades (p nominal = 0,0005). Con los mismos años y la misma matriz de diseño, los coeficientes por ciudad satisfacen c_SUHI = c_urbana − c_forestal; las medianas entre ciudades no tienen por qué satisfacer esa igualdad. La coincidencia nominal de signos aparece en nueve de los veintiún cortes: 2007, 2008, 2009, 2011, 2012, 2013, 2014, 2015 y 2016. Este perfil amplio muestra sensibilidad a la fecha propuesta y no permite atribuir el coeficiente a una tendencia monótona ni descartar un cambio de nivel. Los perfiles de los tres términos describen la respuesta del modelo, sin establecer una clasificación inequívoca entre tendencia y discontinuidad.

La referencia anual no mantiene fijo el conjunto de píxeles. Por ello, el patrón forestal puede combinar cambios térmicos, cambios de composición y errores de clasificación o recuperación; la ecuación (2) no permite separarlos. La coincidencia con la transición instrumental justifica examinar esa hipótesis, pero no demuestra un sesgo diferencial de emisividad. La corrección de luz parásita del TIRS estudiada por Gerace y Montanaro (2017) no constituye una validación de esa atribución en estas ciudades. La pendiente mediana de la serie completa (+0,28 °C/década) es inferior a las pendientes por era (+0,54 y +0,70); esa relación es compatible con un cambio negativo de nivel, pero no lo identifica de forma exclusiva.

El corte aislado de 2020 en el término forestal, y los extremos del perfil de la
SUHI, son hallazgos exploratorios, no preespecificados y sujetos a veintiún
contrastes. Los empleamos únicamente para describir la sensibilidad al año de corte, sin atribuirles un proceso físico.

El segundo diagnóstico se refiere a la deriva orbital de Terra, que afecta a MODIS Terra y ASTER. La última maniobra de mantenimiento de hora local fue el 27 de febrero de 2020 y el satélite salió de la constelación en 2022 (NASA, 2026). El generador ASTER limita por defecto la muestra nocturna a 2000–2021 para reducir diferencias horarias posteriores. El recorte no garantiza una hora invariable en todo el intervalo ni corrige por sí solo el compuesto MODIS, que combina Terra y Aqua y requiere comprobar horas efectivas y aportes de cada plataforma.

El tercer diagnóstico examina presencia frente a fracción de área al agregar máscaras de 30 m a 1 km. La presencia admite una celda aunque la clase solo ocupe una pequeña parte; la fracción exige el umbral declarado y cambia píxeles de ambos dominios. La implementación vigente usa fracción (2.6). Su efecto sobre SUHI depende de las temperaturas de las celdas urbanas y forestales que entran o salen y no tiene signo universal. Cuantificarlo en esta muestra exige recalcular ambos criterios con iguales años, máscaras y ciudades.

### 3.6. Sensibilidad del indicador a la composición de la referencia

La sensibilidad disponible modifica los píxeles forestales sobre los mismos compuestos y numerador anual. Sin embargo, cada variante recibe un filtro de calidad propio y puede retener años distintos. Las diferencias combinan composición, extensión de la referencia y selección temporal. La Figura 8 resume las diferencias entre variantes.

![](<X:/ISLAS DE CALOR/Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig8_sensibilidad_referencia.png>){width=16cm}

**Figura 8.** Diferencias de nivel y pendiente de SUHI respecto de la referencia anual recalculada, con conjuntos de bosque persistente en todos los años, en al menos el 95 %, y de tierra firme en todos ellos (3.6). Se reutilizan compuestos y numerador anual, pero cada variante recibe su filtro de calidad y puede retener años distintos. El tamaño del símbolo indica la fracción de la referencia que se conserva. La figura describe los resúmenes disponibles sin aislar composición de selección temporal.

El diagnóstico de persistencia parte del dominio geométrico de la referencia —banda altitudinal, pendiente y anillo de exclusión, sin ningún criterio de cobertura—, que es la región donde la referencia anual puede buscar bosque y que ocupa en mediana 2,3 veces el tamaño de esa referencia. Dentro de ese dominio, la mediana entre ciudades de la fracción clasificada como bosque en todos los años disponibles es 12 %, con rango de 2 % a 64 %, y baja al 10 % si se exige bosque de tierra firme. La referencia forestal estable es, por tanto, una fracción menor del espacio donde se la busca. Tomar el dominio entero como referencia, sin ningún criterio de cobertura, baja el nivel mediano de SUHI 0,96 °C en las veintinueve ciudades, sin excepción, y sube la temperatura de referencia 0,89 °C: el criterio de bosque no es un detalle de implementación del indicador. El mosaico agropecuario es la clase de fallo más frecuente en las veintinueve ciudades, con pesos entre el 44 % y el 95 % de los píxeles-año que fallan. La referencia anual selecciona bosque en cada fecha y no garantiza iguales píxeles entre años.

Los conjuntos alternativos retienen píxeles clasificados como bosque en todos los años disponibles, en al menos el 95 %, o exclusivamente como tierra firme en todos ellos, dentro de la máscara de partida. Conservan medianas del 29 % al 41 % del tamaño de la referencia anual. El conjunto del 95 % puede incluir, en una fecha concreta, píxeles clasificados entonces como no forestales y no es necesariamente subconjunto de la referencia anual de ese año. La comparación incorpora restricciones espaciales adicionales a la persistencia.

La referencia persistente en todos los años desplaza el nivel mediano de SUHI +0,24 °C respecto de la referencia anual recalculada, con incremento en veintiocho de veintinueve ciudades con ambos niveles; la diferencia mediana de temperatura forestal es −0,19 °C. El criterio del 95 % da +0,23 °C, con incremento en veintinueve, y tierra firme +0,34 °C sobre veintiocho ciudades con nivel. Las muestras de tendencias coinciden con las de nivel: veintinueve para las dos variantes amplias y veintiocho para tierra firme, porque este generador exige diez años para estimar pendientes. Las diferencias de medianas de SUHI no equivalen al negativo de las diferencias forestales cuando los años retenidos cambian. El ensayo no aísla el efecto térmico de píxeles que cambian de clase.

Las pendientes alternativas correlacionan entre 0,960 y 0,972 con las de la referencia anual recalculada. Las medianas de cambios firmados son +0,026 y +0,025 °C/década para las referencias persistentes amplia y del 95 % y +0,045 para tierra firme; las medianas de valores absolutos son 0,049, 0,047 y 0,058, respectivamente. Entre cuatro y cinco ciudades superan 0,15 °C/década y los máximos rondan 0,20. El signo coincide en veintisiete de veintinueve ciudades para las dos primeras variantes y en veinticinco de veintiocho para tierra firme. Cambia en Mazamari y Pangoa, y además en Requena con tierra firme. Esto describe sensibilidad entre variantes, sin garantizar invariancia de pendientes individuales ni separar composición y selección temporal.

Las variantes comparten clasificador y no detectan un sesgo común de cobertura. Persistencia de clase tampoco garantiza ausencia de degradación o calentamiento. El filtrado separado modifica los años: entre ciudades con pendiente, el número coincide con la línea base en solo dieciocho y diecinueve de veintinueve casos para las variantes amplias y catorce de veintiocho para tierra firme; igual número tampoco garantiza iguales fechas. La línea base anual recalculada no reproduce exactamente todos los niveles y pendientes de la Tabla 3. Sin series anuales y su intersección de años no puede separarse composición de muestreo. Los resúmenes tampoco aportan intervalos para las diferencias.

No reportamos la sensibilidad equivalente de la serie principal a un dominio urbano fijo frente al anual. Esa comparación responde a la evolución de un mismo suelo frente a la ciudad delimitada cada año y exige series pareadas con iguales fechas y calidad. El cociente auxiliar noche/día de 3.8 no sustituye este contraste.

### 3.7. Dependencia de la escala en la fase diurna

El contraste entre fases y clases de resolución está en la Tabla 8, y la Figura 5
lo desglosa por ciudad y sensor.

![](<X:/ISLAS DE CALOR/Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig5_patron_multisensor.png>){width=16cm}

**Figura 5.** Niveles diurnos y nocturnos por ciudad y sensor, agrupados por ventanas y rejillas. Los productos difieren también en periodo, máscaras y agregación: el contraste no aísla resolución ni hora. Los niveles nocturnos son menores en el agregado disponible; el detalle y el número de celdas por ciudad se muestran en la Figura 7.

Sobre las once ciudades con ambas series, la mediana entre ciudades de niveles diurnos es +5,42 °C en Landsat a 30 m y +2,95 °C en MODIS a 1 km. Esas once no son un subconjunto cualquiera: son las de llanura y las de valle amplio, y ninguna de las ciudades de selva alta con referencia fragmentada entra en el contraste. El producto MODIS presenta un nivel mediano menor y, en diez de las veintinueve ciudades, la máscara empleada a 1 km carece de celdas forestales admisibles. La dependencia del producto afecta así tanto a la disponibilidad del indicador como al contraste de niveles entre productos. El primero es la mediana multianual de la serie principal MapBiomas por ciudad, la misma cantidad que resume la Tabla 3. El segundo resume medias temporales MODIS. El emparejamiento es de ciudades, no de observaciones o máscaras, y los dos productos conservan periodos y máscaras distintos. La mezcla de superficies en celdas gruesas es compatible con esa diferencia, pero su contribución no se separa de hora, periodo, cobertura y procesamiento. Presentamos ambos niveles como contraste descriptivo entre productos.

Sentinel-3 SLSTR aporta series de día y noche a 1 km con cadencia nominal diaria (Tabla 4). Compararlo con otros sensores permite describir diferencias a esa rejilla, pero no separar un efecto horario sin emparejar fechas, máscaras, calidad y geometría de observación. Mantenemos ambas fases como series paralelas. Las pocas noches ASTER y su recorte operativo hasta 2021 reducen la muestra de esa comparación.

**Tabla 4.** Resumen disponible Sentinel-3 SLSTR a 1 km para una selección de ciudades y ambas fases. Se reportan celdas, pasadas, SUHI y error típico (SE) del producto. El criterio adaptativo de Sentinel-3 (2.6) permite valores con pocas celdas, como Tarapoto y Tingo María. Estas estimaciones requieren especial cautela. El periodo efectivo por ciudad y fase y el cálculo de SE deben verificarse con registros de entrada. Pasadas no equivalen a observaciones independientes. Los valores no se extrapolan a veintinueve ciudades.

| Ciudad | Celdas urb. / bosque | V1 (día) n | V1 SUHI ± SE (°C) | V3 (noche) n | V3 SUHI ± SE (°C) |
|---|---:|---:|---:|---:|---:|
| Pucallpa | 80 / 399 | 954 | +4,60 ± 0,06 | 1 612 | +0,93 ± 0,02 |
| Yurimaguas | 12 / 206 | 741 | +4,34 ± 0,07 | 1 304 | +0,63 ± 0,02 |
| Puerto Maldonado | 24 / 488 | 932 | +3,79 ± 0,05 | 1 579 | +0,63 ± 0,02 |
| Moyobamba | 18 / 21 | 772 | +3,70 ± 0,06 | 1 102 | +0,17 ± 0,04 |
| Tarapoto | 32 / 1 | 832 | +3,56 ± 0,06 | 1 370 | −0,08 ± 0,03 |
| Rioja | 17 / 24 | 749 | +3,52 ± 0,05 | 1 100 | +0,06 ± 0,04 |
| Nueva Cajamarca | 15 / 20 | 685 | +3,46 ± 0,06 | 1 007 | −0,29 ± 0,05 |
| Iquitos | 69 / 495 | 643 | +2,96 ± 0,06 | 965 | +0,20 ± 0,02 |
| Tingo María | 7 / 2 | 688 | +2,41 ± 0,05 | 957 | +0,14 ± 0,06 |
| La Merced | 5 / 0 | — | no resoluble | — | no resoluble |
| Satipo | 7 / 0 | — | no resoluble | — | no resoluble |
| Tocache | 6 / 0 | — | no resoluble | — | no resoluble |

### 3.8. La isla de calor nocturna

La Figura 7 reúne productos nocturnos de cuatro sensores por ciudad y la Tabla 8 sus agregados. ECOSTRESS aporta estimaciones en veintiocho ciudades y ASTER en las veintinueve, con medianas de siete y cinco noches. Son muestras escasas de adquisiciones despejadas, en periodos y horas diferentes: cubrir todas las ciudades no garantiza representatividad temporal ni climatología. Las series anuales Landsat también presentan huecos, con entre 26 y 41 años válidos por ciudad.

![](<X:/ISLAS DE CALOR/Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig7_isla_nocturna.png>){width=16cm}

**Figura 7.** Productos nocturnos ECOSTRESS a 70 m, ASTER a 90 m, MODIS y VIIRS a 1 km, por ciudad en orden alfabético, con noches contabilizadas de los sensores finos. Una estimación ausente a 1 km puede deberse a celdas insuficientes de máscara o LST (2.6). El panel inferior relaciona el nivel diurno fino Landsat, mediana multianual de la serie principal MapBiomas por ciudad, con el nocturno ECOSTRESS en veintiocho ciudades (r = +0,38). Los productos difieren en fechas y máscaras y no son pares de una misma noche o ciclo diario; la figura no establece un ordenamiento térmico de ciudades.

El nivel nocturno es pequeño y positivo en la ciudad típica. ECOSTRESS da una mediana de +0,39 °C sobre las veintiocho ciudades con producto, positiva en veinte, con valores de −1,07 a +1,28 °C; ASTER da +0,35 °C sobre las veintinueve, positiva en veintisiete, de −0,55 a +1,83 °C. Los sensores de 1 km, allí donde resuelven, quedan en el mismo orden: +0,26 °C en MODIS sobre once ciudades, positiva en seis, y +0,47 °C en VIIRS sobre once, positiva en siete. En las diez ciudades que resuelven los cuatro sensores a la vez, sus medianas caben en 0,39 °C.

En veintiocho ciudades con ECOSTRESS y ASTER, los productos coinciden en signo en veinte y son positivos simultáneamente en diecinueve; la discrepancia absoluta mediana es aproximadamente 0,33 °C y el máximo 2,21 °C. El agregado describe las adquisiciones disponibles, sin intervalos ni garantía de representatividad de todas las noches. La discordancia desaconseja ordenar ciudades por SUHI nocturna. En nueve ciudades con ASTER y Sentinel-3, ASTER es mayor en siete; la diferencia media es +0,19 °C y la desviación típica entre ciudades 0,49 °C. Estas comparaciones no están pareadas por noche ni constituyen pruebas de equivalencia.

Comparar fases exige identificar máscaras y periodos de ambos productos. El cociente auxiliar con dominio impermeable fijo va de 0,03 a 0,18, con mediana aproximada de 0,10 en ocho ciudades. El generador solo lo calcula si el nivel diurno supera 0,5 °C y los sensores nocturnos disponibles coinciden en signo; combina sus dos niveles mediante la mediana cuando ambos existen. Esa selección condiciona el cociente, que no se extrapola a veintinueve ciudades. Fijar el dominio urbano tampoco iguala fechas, resolución ni referencia forestal.

En las veintiocho ciudades con ambos productos, la mediana de niveles del producto diurno fino Landsat es +5,30 °C y la del nocturno ECOSTRESS +0,39 °C. Su razón es aproximadamente 0,074 y la correlación entre valores por ciudad r = +0,38. La cifra diurna es la mediana multianual de la serie principal MapBiomas 1985–2025 por ciudad, sobre veintiséis a cuarenta y un años útiles con mediana de treinta y seis. La mediana de cocientes por ciudad es menor, 0,070, y ninguna de las dos cuantifica atenuación del ciclo diario: los dos productos no comparten fechas ni dominio nocturno. La asociación débil describe esos productos y no demuestra independencia entre fases ni identifica predominio causal de radiación o almacenamiento térmico.

### 3.9. Contraste entre pisos altitudinales: Selva Baja y Selva Alta

La muestra abarca diez ciudades del estrato bajo (103–382 m) y diecinueve del estrato alto (516–2216 m). El corte de 400 m cae en un intervalo vacío de 134 m entre Juanjuí y Tarapoto. Seis ciudades del estrato alto —Oxapampa, Villa Rica, San Ramón, La Merced, Pichari y Pangoa— superan los 1000 m. Esta partición difiere de las subregiones climáticas de 2.1, que fijan el calendario de estación seca; Juanjuí y Bellavista pertenecen a la subregión «selva alta norte» y quedan en el estrato bajo por su elevación.

La mediana del bosque de referencia es 30,30 °C en el estrato bajo y 27,52 °C en el alto (U = 180, p = 0,0001). Las medianas multianuales de SUHI son +6,37 °C (4,93 a 8,38) y +5,09 °C (3,79 a 6,56), respectivamente (U = 157, p = 0,005). Las diferencias entre las medianas de grupo son 2,78 °C en la temperatura forestal y 1,27 °C en SUHI, calculadas antes del redondeo. La brecha percentil 95–mediana urbana presenta medianas de 4,17 y 4,05 °C (U = 109, p = 0,536). Las pendientes medianas de Sen son +0,32 y +0,28 °C/década (U = 116, p = 0,347), con signo positivo en nueve de diez y quince de diecinueve ciudades, y significación nominal en cinco y doce casos. Las longitudes medianas de serie son 32,5 y 36 años, con mínimos de 26 y 28 (U = 70, p = 0,258).

El contraste diurno a 1 km se obtiene en siete de diez ciudades bajas y en cuatro de diecinueve altas. Diez ciudades altas carecen de celdas mayoritariamente forestales en la rejilla empleada. Las medianas de MODIS en las ciudades que resuelven son +2,95 y +2,97 °C. ECOSTRESS da +0,79 y +0,23 °C de noche (U = 130,5, p = 0,029), sobre nueve ciudades bajas y diecinueve altas, con pocas noches y sin emparejamiento temporal entre ciudades.

Con el umbral nominal de Bonferroni de 0,0083, las diferencias de temperatura forestal y nivel de SUHI son las dos que alcanzan significación. Las demás pruebas dejan indeterminada la igualdad entre estratos. La partición combina elevación, latitud, tamaño urbano, fragmentación de la referencia y calendario de estación seca. Los resultados muestran que la posibilidad de medir a 1 km y los niveles térmicos observados varían entre los estratos, lo que debe considerarse al comparar ciudades y aplicar umbrales absolutos de LST.

### 3.10. Heterogeneidad térmica dentro del dominio urbano

Para cada ciudad calculamos la mediana de las diferencias anuales emparejadas entre el percentil 95 y la mediana de la temperatura del dominio urbano, sobre años con ambas medidas válidas. La mediana entre ciudades de esa brecha es 4,05 °C, con un rango de 3,20 °C en Aucayacu a 9,42 °C en Iquitos (Tabla 3). En Iquitos, las medianas multianuales de los excesos del percentil 95 y de la mediana urbana sobre el bosque son 16,37 y 6,89 °C, respectivamente; su resta no sustituye la brecha anual emparejada. Estos estadísticos describen la distribución espacial del compuesto anual, no extremos diarios ni exposición poblacional.

Agregamos el UTFVI como fracción conjunta de superficie urbana en clases 1 a 3: sumamos las fracciones de cada año y después tomamos su mediana temporal. La suma de medianas por clase no sustituye ese cálculo. En los productos publicados, la fracción va del 0,1 % en San Ramón al 38,6 % en Rioja y queda por debajo del 10 % en catorce ciudades. La denominación convencional «no degradada» corresponde a esas clases y no acredita condición ecológica.

La comparación auxiliar de medias de referencia utiliza los 1139 registros ciudad-año de utfvi_urbano_multiciudad.csv de las veintinueve ciudades, sin el filtro de años de la serie principal. Las dos variantes sí comparten entre sí píxeles y años. Con media del área completa, la fracción presenta una mediana entre ciudades del 11,7 % y una desviación típica de 9,67 puntos porcentuales; con media urbana, los valores son 89,9 % y 3,76 puntos. El rango cambia de 0,1–38,8 % a 75,0–94,1 %, y la correlación de Spearman entre variantes es 0,44. Esto describe desplazamiento y menor dispersión entre ciudades al cambiar la referencia; no demuestra por sí solo saturación ni pérdida de toda discriminación.

Centrar en la media urbana no obliga a que la mitad de los píxeles quede por debajo de ella: esa propiedad corresponde a la mediana. Sí sitúa el umbral cero en la media de la mancha y, con estos datos, desplaza una gran fracción a las clases 1 a 3. Enfrentadas al nivel de SUHI y a la brecha intraurbana de la serie principal, una observación por ciudad, la fracción con referencia de área se asocia débilmente con el nivel (ρ = −0,37) y con la brecha (−0,18), mientras que la urbana se asocia débilmente con el nivel (−0,27) y fuertemente con la brecha (−0,86). Estas asociaciones no prueban redundancia ni ausencia de información adicional.

No añadimos una columna UTFVI a la Tabla 3 porque niveles y brechas en grados permiten lectura directa y porque no hemos validado una interpretación ecológica de sus clases. La Figura 6 conserva las fracciones de área de los productos publicados. La comparación auxiliar no las sustituye: su recálculo coincide con la clasificación ráster publicada en una mediana del 99,969 % de los píxeles, con mínimo del 96,063 % en los 1093 registros con control. Una fracción estable por clases puede coexistir con cambios de temperatura dentro de ellas.

![](<X:/ISLAS DE CALOR/Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig6_distribucion_intraurbana.png>){width=16cm}

**Figura 6.** Mediana y percentil 95 urbanos expresados como exceso sobre bosque, y fracción urbana conjunta en clases UTFVI 1 a 3. La brecha es la mediana de diferencias anuales emparejadas entre percentil 95 y mediana urbana, no la resta de niveles multianuales. El UTFVI suma las tres fracciones de cada año antes de tomar su mediana; su denominación convencional no acredita condición ecológica. Niveles y fracciones se leen con sus respectivos filtros de disponibilidad.

No adoptamos ninguna escala de intensidad en grados. Describimos niveles relativos de esta muestra, de +3,79 °C en Lamas a +8,38 °C en Pucallpa, sin validez ecológica o sanitaria absoluta ni conversión de clases UTFVI adimensionales en intervalos de grados.

### 3.11. Persistencia interanual de los focos intraurbanos

Entre años de calendario consecutivos, el cambio absoluto del exceso de una celda del núcleo tiene una mediana de 0,88 °C y un percentil 90 de 2,49 °C en la ciudad mediana (Tabla 9, Figura 9). Entre las transiciones con LST válida en ambos años, el 40,2 % de las celdas inicialmente con exceso de al menos 4 °C conserva ese nivel al año siguiente y el 12,3 % baja de 2 °C. El 65,4 % de las transiciones iniciadas con al menos 2 °C mantiene ese umbral. Estas fracciones se calculan sobre las transiciones acumuladas de cada ciudad y luego se median entre ciudades. El recuento mediano de observaciones válidas por píxel y año es de seis en la ciudad mediana, con valores de tres en Iquitos a catorce en Atalaya y Oxapampa. Las fechas y el número de observaciones pueden variar entre píxeles y años. Los cambios de exceso combinan variación térmica local, cambios en la mediana de referencia interna y diferencias de observación.

![](<X:/ISLAS DE CALOR/Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig9_focos_persistentes.png>){width=16cm}

**Figura 9.** Recurrencia del exceso intraurbano. Arriba, exceso de LST sobre la mediana de las celdas válidas del núcleo urbano común de Aguaytía en dos años consecutivos y frecuencia de años válidos de 2013–2025 con exceso de al menos 2 °C, en una ventana de la mancha conexa mayor del núcleo. Abajo, porcentaje del núcleo de cada ciudad que alcanza ese exceso al menos un año y en al menos el 75 % de sus años válidos (foco persistente). El núcleo reúne los píxeles impermeables en todos los años útiles y con LST válida en al menos el 75 % de ellos. En los mapas anuales el blanco incluye celdas sin LST válida y áreas fuera del núcleo. Aguaytía se muestra como ejemplo.

**Tabla 9.** Recurrencia interanual del exceso intraurbano en el núcleo impermeable común, 2013–2025 (Landsat en rejilla de 30 m, nueve a trece años útiles por ciudad). Cada fila resume un valor por ciudad en las veintinueve. El exceso es la LST del píxel menos la mediana de las celdas válidas del núcleo en el mismo año. Las transiciones se calculan entre años de calendario consecutivos con LST válida en ambas fechas. El desplazamiento del cero es el cambio de la diferencia entre la mediana del núcleo y la del dominio impermeable anual de 2013 a 2025.

| Medida | Mediana | Mínimo | Máximo |
|---|---:|---:|---:|
| Celdas válidas del núcleo con exceso ≥ 2 °C en un año típico (%) | 20,1 | 8,5 (Aucayacu) | 37,3 (Iquitos) |
| Núcleo con exceso ≥ 2 °C al menos un año (%) | 48,5 | 28,0 (Oxapampa) | 57,4 (La Merced) |
| Foco persistente: ≥ 2 °C en al menos el 75 % de sus años válidos (%) | 10,9 | 0,9 (Aucayacu) | 30,8 (Iquitos) |
| Correlación mediana entre mapas anuales, *r* | 0,79 | 0,54 (Bellavista) | 0,88 (Iquitos) |
| Cambio absoluto mediano entre años consecutivos (°C) | 0,88 | 0,48 (Oxapampa) | 1,28 (Iquitos) |
| Percentil 90 de ese cambio (°C) | 2,49 | 1,33 (Oxapampa) | 3,29 (Satipo) |
| Píxeles ≥ 2 °C que siguen ≥ 2 °C al año siguiente (%) | 65,4 | 34,6 (Bellavista) | 86,7 (Iquitos) |
| Píxeles ≥ 4 °C que siguen ≥ 4 °C al año siguiente (%) | 40,2 | 2,3 (Aucayacu) | 80,0 (Iquitos) |
| Píxeles ≥ 4 °C que bajan de 2 °C al año siguiente (%) | 12,3 | 0,3 (Oxapampa) | 59,9 (Aucayacu) |
| Cambio 2013–2025 de la diferencia núcleo menos dominio anual (°C) | +0,71 | −0,17 (Lamas) | +3,21 (Yurimaguas) |



La distribución espacial se repite en parte. La mediana de las correlaciones de Pearson entre parejas de mapas anuales, calculadas sobre las celdas válidas comunes, es 0,79 en la ciudad mediana, con rango de 0,54 en Bellavista a 0,88 en Iquitos. En un año típico, el 20,1 % de las celdas válidas del núcleo supera o iguala 2 °C de exceso, el 48,5 % del núcleo lo hace al menos un año y el 10,9 % del núcleo constituye foco persistente según el criterio de 2.10. La última fracción va del 0,9 % en Aucayacu al 30,8 % en Iquitos, seguida de Puerto Maldonado (20,7 %) y Pichanaqui (19,5 %). Con posiciones reasignadas al azar cada año, sobre los años válidos de cada celda, la fracción esperada no supera el 0,41 % en ninguna ciudad (Iquitos). Esa referencia no conserva la autocorrelación espacial y no constituye una prueba de significación. La recurrencia y la correlación descritas caracterizan los compuestos Landsat sobre el núcleo y el periodo observados.

La fracción depende de su definición. Su mediana entre ciudades va del 20,5 % con 1,5 °C y el 60 % de los años válidos al 1,2 % con 3 °C y el 90 %. Para 2 °C, las medianas son 14,7, 10,9 y 5,9 % con frecuencias de 60, 75 y 90 %, respectivamente. Las correlaciones de Spearman entre el orden de ciudades según la definición adoptada y cada una de las ocho alternativas van de 0,77 a 0,96. Las fracciones cuantifican recurrencia relativa bajo distintos criterios de exceso y frecuencia.

La diferencia entre la mediana del núcleo común y la del dominio impermeable anual aumenta 0,71 °C entre 2013 y 2025 en la ciudad mediana, con signo positivo en 28 de 29 ciudades y rango de −0,17 °C en Lamas a +3,21 °C en Yurimaguas. Es un desplazamiento relativo entre dos referencias internas, calculado por diferencia de extremos. Entre esos dos años, la mediana del núcleo cambia +1,91 °C y la del dominio anual +1,40 °C (medianas entre ciudades, que no se restan entre sí). Es compatible con la incorporación de superficies más frescas y con diferencias de observación entre dominios. Para una misma celda del núcleo, centrar su LST en la mediana urbana anual en vez de la mediana del núcleo añade exactamente esa diferencia de medianas al exceso. La variación de ambas medianas y de la composición de los píxeles válidos requiere un análisis adicional para separar sus aportes.



## 4. Discusión

### 4.1. Contraste de hipótesis explicativas

Las hipótesis H1 a H4 cuentan con evidencias de distinto tipo y alcance. Las examinamos indicando qué análisis informa sobre cada una y qué aspectos quedan sin contrastar. Estos análisis no constituyen pruebas equivalentes ni permiten seleccionar un mecanismo dominante.

La hipótesis de asociación entre expansión urbana y cambio de SUHI (H1) cuenta con un contraste cuantitativo de asociación: la regresión entre ciudades presenta R² < 0,001. La asociación lineal estimada entre crecimiento relativo y tendencia es cercana a cero en esta muestra. No permite ordenar contribuciones causales del área y de la referencia forestal ni refutar otros efectos de la urbanización.

La hipótesis de respuesta diferencial a un forzamiento compartido (H2) cuenta con evidencia correlacional indirecta: las pendientes urbana y forestal se correlacionan entre ciudades dentro de cada era (r = 0,909 y 0,872). El patrón no identifica un forzamiento común ni una amplificación física; también puede reflejar errores de recuperación o muestreo compartidos. La SUHI es una diferencia anual, no una identidad entre pendientes de Sen. La sensibilidad al dominio urbano fijo exigiría las series pareadas que no reportamos para la serie principal (3.6).

La hipótesis de degradación forestal (H3) no dispone de una medición independiente de ese proceso. Un descenso de SUHI puede coexistir con pendientes positivas de ambas temperaturas, como en Aucayacu y Tingo María, sin demostrar degradación. Variabilidad climática, muestreo y composición de referencia siguen siendo explicaciones posibles. La sensibilidad de 3.6 informa sobre niveles y pendientes de SUHI, pero sus resúmenes no aportan pendientes forestales sobre años comunes que permitan descartar la composición como explicación de parte del calentamiento de referencia.

La cuarta hipótesis (H4) contempla cambios no medidos dentro de la huella urbana, como densificación, materiales de cubierta y pérdida de arbolado interno. No disponemos de mediciones y no los contrastamos. Una métrica de área no los describe, y la varianza no explicada no constituye evidencia específica a su favor. Su evaluación requiere medidas temporales de esos atributos con resolución adecuada a cada proceso.

### 4.2. Implicaciones para la interpretación del indicador

La SUHI cuantifica un contraste y no exige que la referencia sea térmicamente constante. Una reducción del contraste puede coexistir con calentamiento de ambas superficies; no demuestra una mejora urbana ni degradación forestal. Las pendientes de Sen se estiman por separado y no deben restarse para asignar aportes porcentuales. Para interpretar el cambio reportamos ambos términos sobre los mismos años y por era instrumental. La heterogeneidad térmica intraurbana añade información sobre la superficie, pero su uso en adaptación requiere temperatura del aire y datos de distribución y actividad de la población.

La recurrencia de 3.11 complementa el contraste urbano-forestal. La mediana anual del núcleo actúa como referencia interna y la resta cancela cualquier desplazamiento aditivo uniforme en ese dominio. Así, la variación del nivel de SUHI y la repetición parcial de las posiciones relativamente cálidas pueden coexistir. La frecuencia multianual caracteriza superficies que reaparecen entre las cálidas de su propio núcleo y ofrece un criterio para seleccionar posiciones que estudiar en campo. La atribución a propiedades físicas concretas requiere observaciones adicionales. La transferencia de esta geografía térmica a otras rejillas, sensores u horas de observación permanece por evaluar.

Los desplazamientos de nivel de 3.6, del orden de dos a tres décimas de grado, son menores que la discrepancia media entre métodos de 1,41 °C diurnos de Liu, Z. *et al.* (2024). Pero difieren biomas, muestras, definiciones y estadísticos: no cabe leer nuestros desplazamientos como una fracción identificada de aquella incertidumbre. Tampoco aislamos únicamente composición, porque los filtros cambian los años válidos.

Liu, H. *et al.* (2023) documentan cambios significativos de magnitud del indicador en el 74 % de sus ciudades y de dirección de tendencias significativas en el 21 %. Nuestra coincidencia de signo de pendiente en veinticinco a veintisiete ciudades según variante no usa el mismo criterio de significación ni denominador de comparación. Su recomendación de referencias estables refuerza la necesidad de evaluar cobertura, evolución térmica y contaminación por huellas urbanas; la persistencia de clase de 3.6 no verifica todas esas condiciones ni convierte la tendencia de SUHI en efecto urbano identificado.

Esto es coherente con la literatura biofísica: si la cobertura forestal modifica
el balance de energía superficial de forma medible a escala global (Alkama y
Cescatti, 2016) y los bosques influyen en la relación entre temperatura superficial y temperatura del aire (Mildrexler *et al.*, 2011), tratar al bosque
como constante es una suposición que debe justificarse y no heredarse.

### 4.3. Correspondencia entre protocolo e implementación

El segundo y el tercer diagnóstico de 3.5 muestran la necesidad de contrastar protocolo e implementación. La existencia de una función no prueba su ejecución sobre los productos publicados: deben verificarse llamadas, parámetros, registros y efectos sobre los mismos insumos. Planteamos incorporar esa trazabilidad al control de calidad, junto con nubes, cobertura y número de celdas.

El diagnóstico de 2013 recuerda que una diferencia entre superficies cancela solo un desplazamiento idéntico en ambos términos, sobre observaciones y productos comparables. No garantiza inmunidad a sesgos diferenciales, cambios de muestreo o composición. El cambio de nivel estimado en la SUHI recomienda examinar la homogeneidad antes de combinar eras; la coincidencia temporal con una transición instrumental no identifica su causa. El perfil de cortes es una herramienta exploratoria de sensibilidad y debe acompañarse de alternativas para la forma temporal y el muestreo, sin convertir su anchura en una regla de atribución.

La comparación de ventanas y la ecuación (2) estiman magnitudes distintas. La primera resume cambios de nivel observados entre periodos; la segunda estima un desplazamiento condicionado a una tendencia lineal común. La discrepancia entre ambas no demuestra por sí sola que una sea un error instrumental ni que la otra recupere el mecanismo físico.

### 4.4. Limitaciones

La LST no es temperatura del aire ni un índice de estrés térmico; no se deducen de ella efectos sobre el confort o la salud.

Las asociaciones son correlacionales y no identifican contribuciones causales.

La segunda era instrumental comprende solo 13 años, por lo que sus pendientes pueden ser más sensibles a pocos años y al muestreo disponible.

Las estimaciones de variación interanual corresponden a once ciudades y años comunes hasta 2021. No describen las veintinueve ni separan señal física y error de medida. No derivamos de ellas un bloque mínimo: exigiría fijar significación y potencia y modelar estimador y dependencia temporal sobre la muestra de aplicación (2.4).

Los agregados están condicionados por la selección de años. El control físico descarta SUHI ≤ 0 °C y temperaturas forestales inferiores al umbral. La positividad retenida no es una comprobación independiente del filtro y no puede asumirse que niveles y tendencias sean insesgados. Falta recalcularlos con control de nubes independiente del signo del contraste. El umbral de 1000 píxeles solo genera un diagnóstico y no excluye automáticamente años; Quillabamba se retira mediante una decisión posterior de muestra (2.1).

El cambio de nivel de 2013 se estima bajo un modelo específico y no se corrige mediante intercalibración. El análisis por eras reduce la exposición a esa transición, pero no elimina otros cambios instrumentales ni demuestra homogeneidad interna. Atribuir o corregir un sesgo diferencial exige comparaciones independientes entre sensores y superficies.

Diez ciudades carecen de celdas forestales admisibles en las máscaras a 1 km empleadas; otras ocho conservan entre una y cuatro celdas en alguno de los dominios y no cumplen el mínimo térmico exigido (2.1).

Los contrastes decenales que cruzan 2013 pueden incorporar el cambio de nivel y requieren identificarse explícitamente.

La referencia forestal queda fuera de una exclusión del borde urbano de unos centenares de metros (2.2), pero no delimitamos la huella térmica de la ciudad ni de ciudades próximas. Liu, H. *et al.* (2023) advierten que una referencia alcanzada por esas huellas puede alterar la tendencia. Si el efecto consiste en elevar la temperatura forestal, manteniendo las demás condiciones, reduce el nivel de SUHI respecto de una referencia equivalente no afectada. El signo del sesgo de tendencia depende, en cambio, de cómo evolucione esa aportación, además de los cambios de producto y muestreo: puede ser negativo o positivo y no está identificado aquí. Por tanto, no podemos afirmar que SUHI o su tendencia sean cotas inferiores del efecto urbano ni excluir contaminación de la referencia como explicación parcial del resultado.

Los focos persistentes de 3.11 se refieren a la clase urbana en todos los años útiles de 2013–2025 y a celdas con suficiente LST válida. La selección puede favorecer zonas urbanas antiguas y bien observadas. En la ciudad mediana, el núcleo representa el 93,6 % de las celdas urbanas de 2013 y el 68,8 % de las de 2025. El umbral de 2 °C y la frecuencia de 75 % son operativos. Los años válidos pueden tener calendarios y números de observaciones diferentes, y los píxeles válidos que contribuyen a la mediana del núcleo varían anualmente. Además, la rejilla de 30 m sobremuestrea la resolución térmica nativa y la dependencia espacial reduce la información independiente. La recurrencia puede recoger propiedades persistentes de la superficie y errores sistemáticos de recuperación, como una emisividad mal asignada. Su estimación está condicionada por el filtro de años de la serie principal, que incluye calidad forestal y signo de SUHI. Falta verificar la sensibilidad a la cobertura de LST, al calendario y número de observaciones, a la rejilla térmica y a una referencia de azar que preserve, además de los patrones de datos válidos, la estructura espacial. Los mapas tampoco se han contrastado con mediciones de campo.

El UTFVI usa kelvin, media del área y umbrales de Zhang *et al.* (2006), con la convención de fronteras de 2.3. La comparación auxiliar de 3.10 muestra desplazamiento de fracciones y menor dispersión entre ciudades al usar media urbana, pero no prueba redundancia completa con SUHI o brecha térmica ni valida condición ecológica. Sakretz *et al.* (2026) documentan variabilidad meteorológica de las clases; nuestros compuestos anuales y medianas temporales reducen dependencia de una sola escena, pero no eliminan sesgo por fechas despejadas ni muestreo estacional desigual.

Las muestras no son intercambiables: veintinueve ciudades y 994 años-ciudad en la serie principal; once en niveles diurnos multisensor y variación interanual, con periodos distintos; veintiocho con ECOSTRESS, veintinueve con ASTER, diez con los cuatro sensores nocturnos y ocho en el cociente condicionado noche/día. Las pocas noches finas describen adquisiciones disponibles, sin demostrar representatividad climatológica ni permitir estimar aquí una tendencia nocturna. Los dominios multisensor difieren de los anuales principales: igualar ciudad o numerador no basta para homologarlos.

El bosque de referencia se resuelve año a año con el mismo producto que el numerador, pero ese producto termina en 2025 mientras el archivo Landsat llega a 2026, de modo que el último año queda fuera de la serie homogénea.

El dominio de referencia admite una banda altitudinal de ±150 m, y dentro de ella el bosque disponible no se reparte de forma simétrica: en las ciudades de selva alta queda ladera arriba, con una elevación mediana entre 33 y 91 m por encima del dominio urbano. Bajo el supuesto ilustrativo de un gradiente de 0,6 °C por cada 100 m, los desniveles indicados equivaldrían a 0,20–0,55 °C, y los 12 m de Iquitos a 0,07 °C. No son estimaciones medidas ni cotas superiores del sesgo de LST: el gradiente térmico del dosel debe evaluarse con observaciones comparables. Tampoco puede suponerse que ampliar la banda a ±300 m duplique el sesgo sin recalcular la distribución de elevaciones y temperaturas.



## 5. Conclusiones

Sobre los años retenidos, las pendientes medianas de Sen de SUHI diurna son +0,54 y +0,70 °C/década en las eras 1985–2012 y 2013–2025, respectivamente. El crecimiento relativo del área urbana presenta una asociación lineal cercana a cero con la tendencia entre ciudades (R² < 0,001), pese a crecimientos de 1,5 a 9,6 veces. Los resultados se circunscriben al filtro de calidad adoptado, a esas eras y a esa métrica de expansión.

Las temperaturas urbana y forestal presentan pendientes medianas positivas en ambas eras. Su correlación entre ciudades alcanza 0,909 y 0,872. En algunas ciudades disminuye la SUHI mientras ambas temperaturas aumentan. Las variantes de referencia desplazan el nivel mediano unas dos a tres décimas de grado y conservan el signo de pendiente en veinticinco a veintisiete ciudades comparables. El cambio de años útiles y los posibles desplazamientos de nivel, como el estimado en 2013, condicionan la interpretación. La evolución de SUHI debe leerse junto a la de ambos términos. Las asociaciones descritas admiten variación térmica, composición variable y errores compartidos.

Los niveles diurnos difieren entre productos Landsat y MODIS (+5,42 y +2,95 °C en once ciudades), y dieciocho ciudades quedan sin contraste a 1 km con el criterio de celdas mínimas aplicado. La disponibilidad a 1 km es de siete de diez ciudades del estrato altitudinal bajo y cuatro de diecinueve del alto. ECOSTRESS presenta una mediana nocturna de +0,39 °C en veintiocho ciudades, con pocas noches y sin emparejamiento con el ciclo diurno. La rejilla, el calendario, las máscaras y la agregación de cada estimación determinan el alcance de las comparaciones.

La brecha anual emparejada entre percentil 95 y mediana urbana alcanza 4,05 °C en la ciudad mediana y 9,42 °C en Iquitos. Entre 2013 y 2025, el 48,5 % del núcleo urbano común supera su mediana anual en al menos 2 °C algún año y el 10,9 % lo hace en al menos el 75 % de sus años válidos. La correlación mediana entre mapas anuales es 0,79 (medianas entre ciudades). La geografía interna de las anomalías superficiales observadas es parcialmente recurrente en las imágenes Landsat. La frecuencia sobre un dominio cartográfico fijo caracteriza esa recurrencia relativa y complementa los niveles y tendencias de SUHI. Su interpretación exige declarar el umbral, los años válidos y la resolución térmica y evaluar su robustez al muestreo. La exposición de la población requiere información adicional.



## Agradecimientos

[Instituto de Investigaciones de la Amazonía Peruana. Plataformas y proveedores
de datos: Google Earth Engine, NASA LP DAAC, ESA Copernicus Data Space
Ecosystem, MapBiomas Perú.]

## Financiación

Investigación financiada con recursos propios del Instituto de Investigaciones de la Amazonía Peruana (IIAP), provenientes de Recursos Ordinarios (RO).

## Contribuciones de los autores

[Conceptualización, metodología, software, análisis formal, curación de datos,
redacción del borrador original, revisión y edición, visualización: autor 1.]

## Conflictos de interés

Los autores declaran que no tienen conflictos de interés.

## Declaración sobre el uso de IA generativa y tecnologías asistidas por IA en el proceso de escritura

Durante la preparación de este trabajo, los autores utilizaron un asistente de código y
redacción basado en un modelo de lenguaje (Claude, Anthropic, y Codex, OpenAI) para la revisión
del código de procesamiento, la verificación de consistencia entre reglas
metodológicas e implementación, y la edición del texto. Tras usar esta
herramienta, los autores revisaron y editaron el contenido según fue necesario y asumen la
responsabilidad plena del contenido de la publicación.

## Disponibilidad de datos y código

Los datos primarios proceden de Landsat y MODIS (USGS/NASA), VIIRS (NOAA/NASA), ECOSTRESS y ASTER (NASA LP DAAC), Sentinel-3 (ESA Copernicus) y MapBiomas Perú. El repositorio debe identificarse antes del envío: [repositorio a indicar]. build_cifras_manuscrito.py reúne estadísticas en cifras_manuscrito.json y audita_manuscrito.py comprueba su presencia en el texto, sin verificar su asociación con variable, muestra o afirmación correctas. build_resumen_daynight_multiciudad.py genera resumen_daynight_multiciudad.csv desde productos por ciudad; fig_articulo_raet.py lo lee para las Figuras 5 y 7 y coordina las nueve figuras y la Tabla 7. build_focos_persistentes.py produce los ráster de frecuencia por ciudad y focos_persistentes_multiciudad.csv, origen de la Tabla 9 y la Figura 9. Los valores +5,30 °C y r = +0,38 de 3.8 proceden de ese resumen, cuyo término diurno es la mediana multianual de la serie principal 1985–2025.

La reproducción desde insumos requiere máscaras, rásteres, inventarios con fechas y horas y productos por ciudad. La sensibilidad necesita suhi_persistente.csv con series y banderas por variante para reconciliar la línea base y emparejar años; la variación interanual necesita ruido_landsat_modis.csv y sus entradas. build_utfvi_urbano.py produce las variantes UTFVI y control de concordancia ráster en utfvi_urbano_multiciudad.csv, cuyos 1139 registros difieren de los 994 años-ciudad válidos de la serie principal. La brecha térmica se agrega desde diferencias anuales emparejadas y el UTFVI desde fracciones conjuntas anuales, sin operar sobre medianas independientes. Código y resúmenes no sustituyen entrega de insumos ni verificación de filtros.



## Referencias

Alkama, R., Cescatti, A. 2016. Biophysical climate impacts of recent changes in
global forest cover. *Science*, 351(6273), 600-604.
https://doi.org/10.1126/science.aac8083

Chakraborty, T., Lee, X. 2019. A simplified urban-extent algorithm to
characterize surface urban heat islands on a global scale and examine vegetation
control on their spatiotemporal variability. *International Journal of Applied
Earth Observation and Geoinformation*, 74, 269-280.
https://doi.org/10.1016/j.jag.2018.09.015

ESA. 2026. Sentinel-3 SLSTR Level-2 Land Surface Temperature. *Copernicus Data Space
Ecosystem*. Consultado el 10 de noviembre de 2026, de
https://dataspace.copernicus.eu

Fisher, J.B., Lee, B., Purdy, A.J., Halverson, G.H., Dohlen, M.B.,
Cawse-Nicholson, K., Wang, A., Anderson, R.G., Aragon, B., Arain, M.A., et al.
2020. ECOSTRESS: NASA's next generation mission to measure evapotranspiration
from the International Space Station. *Water Resources Research*, 56,
e2019WR026058. https://doi.org/10.1029/2019WR026058

Gerace, A., Montanaro, M. 2017. Derivation and validation of the stray light
correction algorithm for the thermal infrared sensor onboard Landsat 8. *Remote
Sensing of Environment*, 191, 246-257. https://doi.org/10.1016/j.rse.2017.01.029

Gorelick, N., Hancher, M., Dixon, M., Ilyushchenko, S., Thau, D., Moore, R. 2017.
Google Earth Engine: planetary-scale geospatial analysis for everyone. *Remote
Sensing of Environment*, 202, 18-27. https://doi.org/10.1016/j.rse.2017.06.031

Hamed, K.H., Rao, A.R. 1998. A modified Mann-Kendall trend test for
autocorrelated data. *Journal of Hydrology*, 204(1-4), 182-196.
https://doi.org/10.1016/S0022-1694(97)00125-X

Liu, H., He, B.-J., Gao, S., Zhan, Q., Yang, C. 2023. Influence of non-urban
reference delineation on trend estimate of surface urban heat island intensity: a
comparison of seven methods. *Remote Sensing of Environment*, 296, 113735.
https://doi.org/10.1016/j.rse.2023.113735

Liu, Z., Ye, R., Yang, Q., Hu, T., Liu, Y., Chakraborty, T.C., Liao, Z. 2024.
Identification of surface urban heat versus cool islands for arid cities depends
on the choice of urban and rural definitions. *Science of the Total Environment*,
951, 175631. https://doi.org/10.1016/j.scitotenv.2024.175631

Mann, H.B. 1945. Nonparametric tests against trend. *Econometrica*, 13(3),
245-259. https://doi.org/10.2307/1907187

MapBiomas. 2026. Colección 4 de los mapas anuales de cobertura y uso del suelo
del Perú. *MapBiomas Perú*. Consultado el 17 de noviembre de 2026, de
https://peru.mapbiomas.org

Mildrexler, D.J., Zhao, M., Running, S.W. 2011. A global comparison between
station air temperatures and MODIS land surface temperatures reveals the cooling
role of forests. *Journal of Geophysical Research: Biogeosciences*, 116, G03025.
https://doi.org/10.1029/2010JG001486

NASA. 2026. Terra orbital drift information. *Terra: the EOS flagship*. Consultado el
10 de noviembre de 2026, de https://terra.nasa.gov/about/terras-orbit-changes

Oke, T.R. 1982. The energetic basis of the urban heat island. *Quarterly Journal
of the Royal Meteorological Society*, 108(455), 1-24.
https://doi.org/10.1002/qj.49710845502

Peng, S., Piao, S., Ciais, P., Friedlingstein, P., Ottle, C., Bréon, F.-M., Nan,
H., Zhou, L., Myneni, R.B. 2012. Surface urban heat island across 419 global big
cities. *Environmental Science & Technology*, 46(2), 696-703.
https://doi.org/10.1021/es2030438

Pulgar Vidal, J. 1941. *Las ocho regiones naturales del Perú*. Boletín del Museo
de Historia Natural "Javier Prado", n.º 17 (número especial). Lima. [Tesis
presentada a la III Asamblea General del Instituto Panamericano de Geografía e
Historia, Lima, 1941; impresa también ese año como folleto por Imp. D. Miranda.
Paginación del Boletín pendiente de verificar sobre el ejemplar.]

Sakretz, D., Koza, M., Kübert-Flock, C., Hoeckner, H., Conrad, C. 2026.
Weather patterns modulate urban thermal field variance index variability:
evidence from long-term Landsat time series for temperate municipalities in
Germany. *PFG – Journal of Photogrammetry, Remote Sensing and Geoinformation
Science*, 94, 515-538. https://doi.org/10.1007/s41064-026-00390-1

Schwarz, N., Lautenbach, S., Seppelt, R. 2011. Exploring indicators for
quantifying surface urban heat islands of European cities with MODIS land
surface temperatures. *Remote Sensing of Environment*, 115(12), 3175-3186.
https://doi.org/10.1016/j.rse.2011.07.003

Sen, P.K. 1968. Estimates of the regression coefficient based on Kendall's tau.
*Journal of the American Statistical Association*, 63(324), 1379-1389.
https://doi.org/10.1080/01621459.1968.10480934

Sobrino, J.A., Irakulis, I. 2020. A methodology for comparing the surface
urban heat island in selected urban agglomerations around the world from
Sentinel-3 SLSTR data. *Remote Sensing*, 12(12), 2052.
https://doi.org/10.3390/rs12122052

Voogt, J.A., Oke, T.R. 2003. Thermal remote sensing of urban climates. *Remote
Sensing of Environment*, 86(3), 370-384.
https://doi.org/10.1016/S0034-4257(03)00079-8

Weng, Q. 2009. Thermal infrared remote sensing for urban climate and
environmental studies: methods, applications, and trends. *ISPRS Journal of
Photogrammetry and Remote Sensing*, 64(4), 335-344.
https://doi.org/10.1016/j.isprsjprs.2009.03.007

Zhang, Y., Yu, T., Gu, X., Zhang, Y., Chen, L., Yu, S., Zhang, W., Li, X.
2006. Land surface temperature retrieval from CBERS-02 IRMSS thermal infrared
data and its applications in quantitative analysis of urban heat island effect.
*Journal of Remote Sensing* (遥感学报), 10(5), 789-797. En chino, con resumen en
inglés; el índice se define en su ecuación (11) y sus seis clases en su Tabla 1.
https://doi.org/10.11834/jrs.200605117

Zhou, D., Xiao, J., Bonafoni, S., Berger, C., Deilami, K., Zhou, Y., Frolking,
S., Yao, R., Qiao, Z., Sobrino, J.A. 2019. Satellite remote sensing of surface
urban heat islands: progress, challenges, and perspectives. *Remote Sensing*,
11(1), 48. https://doi.org/10.3390/rs11010048
