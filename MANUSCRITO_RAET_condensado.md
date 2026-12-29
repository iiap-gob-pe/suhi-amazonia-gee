# Heat islands and intraurban hotspots in Amazonian cities using a forest reference and different satellites

# Islas de calor y focos intraurbanos en ciudades amazónicas usando referencia forestal y diferentes satélites

**Autores:** Rodolfo Cárdenas-Vigo¹\*, https://orcid.org/0000-0002-4409-6820; Angela Milagros Nuñez-Satalaya¹, https://orcid.org/0000-0003-1125-4738; Leon Arturo Bendayan-Acosta¹, https://orcid.org/0009-0003-7824-6529; Juan José Palacios-Vega¹, https://orcid.org/0000-0002-0479-5053; Ricardo Zárate-Gómez¹, https://orcid.org/0000-0002-5904-8020; Tony Vizcarra-Bentos¹, https://orcid.org/0000-0002-4673-956X

¹ Instituto de Investigaciones de la Amazonía Peruana (IIAP), Iquitos, Perú

\* Autor de correspondencia: rcardebnasv@iiap.gob.pe

Correos electrónicos: rcardebnasv@iiap.gob.pe (R. Cárdenas-Vigo); mnunez@iiap.gob.pe (A. M. Nuñez-Satalaya); lbendayan@iiap.gob.pe (L. A. Bendayan-Acosta); jpalacios@iiap.gob.pe (J. J. Palacios-Vega); rzarate@iiap.gob.pe (R. Zárate-Gómez); tvizcarra@iiap.gov.pe (T. Vizcarra-Bentos)

---

## Resultados destacados

- Las medianas diurnas por ciudad van de +3,79 a +8,38 °C; las pendientes medianas son +0,54 y +0,70 °C/década según la era.
- El crecimiento urbano relativo presenta R² < 0,001 frente a la tendencia de la isla de calor entre ciudades.
- Las pendientes urbana y forestal se correlacionan entre ciudades (r = 0,909 y 0,872); las forestales son positivas.
- En once ciudades, los productos a 30 m dan +5,42 °C y a 1 km, +2,95 °C. Dieciocho quedan sin contraste a 1 km.
- El 10,9 % del núcleo urbano supera su mediana anual en 2 °C o más en al menos el 75 % de sus años válidos.

---

## Resumen

Se cuantifican el contraste urbano-forestal y la recurrencia térmica intraurbana en veintinueve ciudades amazónicas peruanas. La isla de calor superficial urbana (SUHI) diurna de 1985 a 2025 se estima como diferencia entre las medianas urbana y forestal de temperatura superficial con Landsat (30 m) y máscaras anuales de MapBiomas Perú colección 4. Se incluyen 994 años-ciudad. Las medianas multianuales de SUHI van de +3,79 a +8,38 °C. Las pendientes medianas de Sen son +0,54 y +0,70 °C/década en Landsat 5 y 7 y Landsat 8 y 9, respectivamente. La expansión urbana relativa presenta una asociación lineal casi nula con la tendencia entre ciudades (coeficiente de determinación R² < 0,001). Las pendientes urbana y forestal se correlacionan entre ciudades (coeficientes de Pearson r = 0,909 y 0,872). Las medianas forestales son +0,49 y +0,30 °C/década. En once ciudades, Landsat y el espectrorradiómetro de imágenes de resolución moderada (MODIS) dan medianas diurnas de +5,42 y +2,95 °C. Las diferencias de rejilla, periodo, máscaras y agregación impiden aislar la resolución. Dieciocho ciudades carecen de celdas suficientes para ese contraste a 1 km. Entre 2013 y 2025, el 48,5 % del núcleo urbano común supera su mediana anual en al menos 2 °C algún año y el 10,9 % lo hace en al menos el 75 % de sus años válidos. La correlación mediana entre mapas es 0,79 (medianas entre ciudades). Los resultados documentan una referencia forestal variable, un contraste urbano-forestal dependiente del producto y una recurrencia intraurbana parcial en Landsat.

**Palabras clave:** temperatura de la superficie terrestre; Landsat; MapBiomas; teledetección térmica; Amazonía peruana.

## Abstract

Urban–forest temperature contrast and intraurban thermal recurrence are quantified in twenty-nine cities of the Peruvian Amazon. Daytime surface urban heat island (SUHI) intensity for 1985–2025 is estimated from urban and forest land surface temperature medians on a 30 m Landsat grid using annual MapBiomas Peru Collection 4 masks. The analysis includes 994 city-years. Multiannual SUHI medians range from +3.79 to +8.38 °C. Median Sen slopes are +0.54 and +0.70 °C per decade for Landsat 5 and 7 and for Landsat 8 and 9, respectively. Relative urban-area growth shows a near-zero linear association with SUHI trends across cities (coefficient of determination R² < 0.001). Urban and forest slopes correlate across cities (Pearson coefficients r = 0.909 and 0.872). Median forest slopes are +0.49 and +0.30 °C per decade. Across eleven cities, Landsat and the Moderate Resolution Imaging Spectroradiometer (MODIS) yield daytime medians of +5.42 and +2.95 °C. Differences in grid, period, masks and aggregation preclude isolating resolution. Eighteen cities lack enough cells for this contrast at 1 km. During 2013–2025, 48.5% of the common urban core exceeds its annual median by at least 2 °C in at least one year, and 10.9% does so in at least 75% of the valid years for each pixel. Median correlation between maps is 0.79 (across-city medians). The results document a variable forest reference, a product-dependent urban–forest contrast and partial intraurban recurrence in Landsat imagery.

**Keywords:** land surface temperature; Landsat; MapBiomas; thermal remote sensing; Peruvian Amazon.

---


## 1. Introducción

La isla de calor urbana es uno de los efectos ambientales más consistentes de la urbanización (Oke, 1982). Su versión superficial, la SUHI, se estima con teledetección térmica, que aporta cobertura espacial y trazabilidad (Voogt y Oke, 2003; Weng, 2009). La literatura se concentra en China, en verano y de día, con predominio de Landsat y MODIS. Las ciudades intermedias tropicales, en particular las amazónicas, están poco representadas (Zhou *et al.*, 2019).

El contraste entre la superficie urbana y el dosel amazónico puede ser elevado por sus diferencias de cobertura y evapotranspiración. El mismo régimen convierte al bosque circundante en una referencia aparentemente estable. Sin embargo, los bosques influyen en la relación entre la temperatura de superficie y la del aire (Mildrexler *et al.*, 2011), y los cambios de cobertura forestal modifican el balance energético superficial (Alkama y Cescatti, 2016). La referencia forestal puede variar a lo largo del periodo de observación y contribuir a la evolución del contraste medido.

La magnitud de la SUHI depende de las máscaras, la resolución y el algoritmo de delimitación urbana (Schwarz *et al.*, 2011; Peng *et al.*, 2012; Chakraborty y Lee, 2019). Liu, Z. *et al.* (2024) muestran que la definición del dominio modifica el nivel y, en algunos casos, el signo del indicador. Liu, H. *et al.* (2023) documentan cambios en niveles y tendencias al variar la delimitación de la referencia no urbana. Se examina cómo cambian niveles y tendencias al restringir la referencia a píxeles de cobertura forestal persistente dentro del entorno de estudio. La geometría constante y la persistencia de clase ofrecen controles distintos. La estabilidad térmica requiere su propia evaluación.

El objetivo de este estudio es cuantificar la evolución de la SUHI diurna, examinar su asociación con la expansión del área urbana y caracterizar la evolución de sus términos urbano y forestal. También se evalúan la magnitud y disponibilidad del indicador en distintos productos satelitales.

Los dos resultados que ordenan el contraste urbano-forestal son la variación de la temperatura medida en la referencia forestal y la dependencia de los niveles reportados respecto del producto satelital con que se miden. Se comparan productos que difieren simultáneamente en rejilla, periodo, máscaras y agregación. Se examinan además la distribución térmica dentro de la ciudad y, durante 2013–2025, la recurrencia espacial de excesos relativos a la mediana anual de un núcleo urbano común. Esta medida complementa la SUHI al identificar superficies reiteradamente cálidas respecto de su propio núcleo en las imágenes Landsat empleadas.

La asociación con el crecimiento relativo se estima entre ciudades. Estimar contribuciones causales de la expansión, la referencia y el producto requeriría un diseño con incertidumbres comparables para esos efectos. Se examinan un posible cambio de nivel coincidente con una transición instrumental y dos decisiones de procesamiento relacionadas con la hora de paso y la agregación de máscaras.

---

## 2. Materiales y métodos

### 2.1. Área de estudio y selección de la muestra

El universo comprendió las localidades de la región natural Selva, según GEOPERÚ, con categoría urbana reconocida por el Instituto Geográfico Nacional. La muestra comprendió veintinueve ciudades de la llanura amazónica, selva sur, selva alta norte y selva alta central. De 1985 a 2025, cada ciudad aportó entre 26 y 41 años válidos, con 994 años-ciudad en total (Tabla S2). La sección S1 detalla el criterio poblacional, las subregiones y las exclusiones geográficas.

Quillabamba cumplió la definición geográfica, pero su bosque de referencia quedó por debajo de 1 000 píxeles en 30 de sus 37 años útiles. Los siete años admisibles quedaron por debajo del mínimo de ocho para estimar tendencias. El umbral de tamaño activó un diagnóstico. Se excluyó a Quillabamba *a posteriori*. Se excluyó a Nauta por cobertura efectiva insuficiente de LST. Su cobertura urbana mediana fue del 67 % y ningún año alcanzó el mínimo del 80 % en ambos dominios. El filtro de incertidumbre térmica retiró parte de la clase construida pese a la disponibilidad de escenas. Las exclusiones y el efecto del cambio de umbral se documentan en S1.

### 2.2. Procesamiento, dominios e indicadores

Se procesaron en Google Earth Engine (Gorelick *et al.*, 2017) las bandas de temperatura de Landsat Collection 2 Level 2, ST_B6 en L5/L7 y ST_B10 en L8/L9. Se aplicaron las máscaras de calidad y se calculó la mediana temporal por píxel de las escenas retenidas cada año. ECOSTRESS (Fisher *et al.*, 2020) y ASTER se obtuvieron de NASA LP DAAC y Sentinel-3 SLSTR L2 LST, del Copernicus Data Space Ecosystem (ESA, 2026). La sección S2 documenta la conversión radiométrica y la construcción de las máscaras.

Se usaron máscaras de MapBiomas Perú colección 4 (MapBiomas, 2026) del año del compuesto. Se aproximó la superficie impermeable con la clase 24 (infraestructura urbana). El bosque de referencia comprendió las clases 3 y 6, de tierra firme e inundable. Su dominio geométrico se fijó respecto de la envolvente urbana máxima, unión de las máscaras anuales urbanizadas e impermeables de 1985–2025. Sobre Copernicus GLO-30, se admitieron una banda de ±150 m respecto de la elevación mediana urbana y una pendiente inferior a 15°. Se excluyó una vecindad por dilatación de la envolvente urbana (S2). Dentro de ese dominio se seleccionó el bosque clasificado cada año. La referencia persistente se derivó de las máscaras de 2000–2025.

$$\mathrm{SUHI} = \operatorname{mediana}(\mathrm{LST}\mid\text{impermeable}) - \operatorname{mediana}(\mathrm{LST}\mid\text{bosque de referencia})$$

\(1)

La SUHI de la ecuación (1) es la diferencia anual entre las medianas zonales de temperatura de la superficie terrestre (LST). En la serie principal se usaron el mismo año y producto de cobertura en ambos dominios. Cada término puede variar por cambios térmicos y por la composición espacial de la muestra. Deforestación, regeneración y errores de clasificación pueden modificar el conjunto de píxeles incluso con geometría fija. El análisis de sensibilidad se centró en el bosque de referencia y conservó el numerador anual.

Se calculó el percentil 95 como exceso sobre el mismo bosque y se estimó la brecha anual emparejada como mediana temporal de las diferencias entre el percentil 95 y la mediana urbana válidos del mismo año. El índice de varianza del campo térmico urbano (UTFVI) se calculó con la expresión de Zhang *et al.* (2006), (T − T_media)/T_media, en kelvin y con media de los píxeles válidos del área de estudio. Se agregaron las clases 1 a 3 sumando primero sus fracciones por año y calculando después la mediana temporal. La variante con media urbana usó los mismos píxeles y años. Cambiar esa media modifica el centrado del numerador y el denominador. Los intervalos, la convención en el cero y las fuentes de la variante urbana se detallan en S5.

### 2.3. Comparación entre productos y control de calidad

La unidad de análisis combinó hora de paso, rejilla y tramo de agregación. La Tabla 1 y la Figura 1 describen las ventanas nominales y las rejillas. Las horas efectivas dependen de cada adquisición. En Landsat, la rejilla de 30 m sobremuestrea su resolución térmica nativa. Se usaron los años válidos para inferir tendencias y la década para presentar su evolución. Sobre años de calendario consecutivos comunes a Landsat y MODIS para once ciudades hasta 2021, la desviación típica de las diferencias fue de 1,156 °C y 0,317 °C, respectivamente. El diagnóstico reúne variación física y de muestreo. Derivar un periodo mínimo detectable exigiría fijar significación y potencia y modelar la dependencia temporal, los huecos y el estimador (S3).

![](../../Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig1_tres_ejes.png){width=16cm}

**Figura 1.** Ventanas horarias nominales (V1–V4) y rejillas de los productos. Cada símbolo indica una combinación de ventana y rejilla. La Tabla 1 recoge la cadencia y la agregación temporal.

**Tabla 1.** Ventana horaria, rejilla, cadencia y agregación. σ resume las diferencias entre años consecutivos (§2.3).

| Sensor | Ventana | Rejilla | Cadencia efectiva | Desviación típica de las diferencias interanuales, en grados Celsius | Agregación |
|---|---|---:|---|---:|---:|
| Landsat 5/7/8/9 | V2 (~10:00–10:30) | 30 m | 7–10 años útiles/década | 1,156 | serie anual |
| ASTER | V3 (recorte nocturno 2000–2021) | 90 m | 3–12 noches en ciudades con valor (mediana 5) | — | agregado de noches disponibles |
| ECOSTRESS | V3–V4 (variable) | 70 m | 1–16 noches/ciudad (mediana 7) | — | compuesto de noches disponibles |
| MODIS Terra/Aqua | V2 y V4 (dos horas por fase) | 1 km | nominal diaria; mezcla de plataformas | 0,317 | serie anual |
| VIIRS | V2 y V4 | 1 km | diaria | — | serie anual |
| Sentinel-3 SLSTR | V1 y V3 | 1 km | nominal diaria; celdas por ciudad y fase (Tabla S4) | — | agregado del producto |

Una comparación directa requiere compatibilidad de ventana horaria, rejilla, periodo, máscaras, agregación y calidad (Tabla S1). Emparejar ciudades deja abiertas diferencias de observación y tratamiento. Se usaron ciudades con estimación en ambos productos para comparar niveles diurnos y años comunes para el diagnóstico de variación interanual. Se mantuvo Sentinel-3 como serie paralela, con sus propios criterios de admisión y sin fusión con ASTER ni MODIS.

Al agregar máscaras a 1 km, se exigió al menos el 50 % de cobertura de la clase en cada celda. Para MODIS se exigieron al menos cinco celdas con LST válida por dominio. Once ciudades cumplieron ese mínimo. Diez carecieron de celdas forestales admisibles y otras ocho tuvieron de una a cuatro celdas en algún dominio. El criterio de admisión favoreció dominios que las máscaras resuelven a escala kilométrica. En áreas de bosque fragmentado, relajar la persistencia a escala fina puede aumentar el número de píxeles sin recuperar celdas mayoritariamente forestales a 1 km. El listado por ciudad, la geometría y las rutas de agregación se describen en S1 y S3.

El control de calidad aplicó máscaras de nube y térmicas y filtró escenas por temperatura y contraste espacial. En la serie principal se requirieron al menos tres escenas y cobertura de ambos dominios de al menos el 80 % para la categoría válida y el 90 % para la publicable. El control físico también descartó SUHI ≤ 0 °C o LST forestal por debajo del umbral de su ciudad. Se admitieron ambas categorías de calidad. Salvo indicación expresa, se calcularon medianas entre ciudades. El filtrado propio de variantes y productos auxiliares puede cambiar las observaciones admitidas (S2–S4). Restringir el análisis a los años publicables cambiaría la cobertura temporal y espacial de las series. Se verificó qué reglas estaban implementadas y se distinguieron sus efectos del diagnóstico de cambio de nivel.

### 2.4. Tendencias y cambios de nivel

Se estimó por separado la pendiente de Sen (Sen, 1968) de la SUHI y de las temperaturas urbana y forestal sobre sus propias series. Se evaluó la significación con Mann–Kendall (Mann, 1945) modificado según Hamed y Rao (1998). La corrección se aplicó a los rangos de residuos tras retirar la pendiente de Sen, con factor truncado inferiormente en uno. El retardo se contó entre observaciones válidas contiguas en la serie compactada, aun con huecos de calendario. Se requirieron ocho años válidos para estimar pendientes dentro de cada era. La correlación de Pearson entre pendientes se calculó con una observación por ciudad y caracteriza diferencias entre ciudades dentro de cada era. El cociente de medianas forestal/urbana es descriptivo. La razón de pendientes por ciudad sería inestable con denominadores forestales pequeños o negativos, y no se dispone de una estimación de su incertidumbre (S4).

Para explorar un cambio de nivel, se contrastaron las medianas entre ciudades de sus niveles temporales en las ventanas 2005–2012 y 2013–2020. También se ajustó por mínimos cuadrados, ciudad por ciudad, una regresión con pendiente lineal común a ambos periodos y un indicador de nivel.

$$\mathrm{LST} = a + b\cdot(\text{año} - \text{corte}) + c\cdot 1\{\text{año} \geq \text{corte}\}$$

\(2)

El coeficiente b describe la tendencia lineal y c el cambio de nivel bajo ese supuesto. Se ajustó el modelo para cada temperatura y para la SUHI, con al menos cinco años válidos a cada lado. La prueba bilateral de signos de c presupone independencia entre ciudades, que puede incumplirse por variabilidad regional compartida. Se preespecificó 2013 por la incorporación de Landsat 8 y se repitió el ajuste en cortes de 2000 a 2020. Se interpretaron los valores p como nominales. Los cortes alternativos comparten datos y tienen alcance exploratorio. La curvatura, las diferencias de pendiente, los huecos y el muestreo pueden alterar el perfil. Su anchura carece de calibración para distinguir tendencia y discontinuidad (S4).

### 2.5. Recurrencia intraurbana y estratificación altitudinal

Para medir recurrencia dentro de la era L8/L9 (2013–2025), se definió un núcleo urbano común por ciudad con al menos ocho años útiles y cien celdas. Se incluyeron solo los píxeles que pertenecieron a la clase de infraestructura urbana en todos los años útiles y tuvieron LST válida en al menos el 75 % de ellos. El exceso intraurbano es la LST del píxel menos la mediana de los píxeles válidos del núcleo en el mismo año. El dominio cartográfico fijo evita que entren nuevas celdas urbanas y el centrado cancela desplazamientos aditivos uniformes. Las celdas válidas que aportan a esa mediana pueden cambiar.

Se clasificaron como focos persistentes las celdas con un exceso de al menos 2 °C en al menos el 75 % de sus años con LST válida. También se evaluaron umbrales de 1,5, 2 y 3 °C combinados con frecuencias de 60, 75 y 90 %. Se calcularon correlaciones de Pearson sobre un mínimo de cien celdas válidas comunes por par de mapas. Las transiciones se calcularon solo entre años de calendario consecutivos con LST válida en ambos. Para construir la referencia exploratoria de azar, se reasignaron posiciones independientemente cada año y se conservó la proporción anual de excesos. Se aplicó una cola de la distribución de Poisson binomial al patrón de años válidos de cada píxel y se promedió el resultado sobre el núcleo. Esa referencia prescinde de la estructura espacial (S6).

Para la comparación altitudinal se agruparon las ciudades por la elevación mediana del área de interés, con corte de 400 m inspirado en Pulgar Vidal (1941). Se tomó la ciudad como unidad y se aplicó la prueba bilateral de Mann–Whitney a seis variables, con umbral nominal de Bonferroni de 0,05/6. Además, se describió la disponibilidad del contraste a 1 km. Los estratos son descriptivos y difieren de las subregiones empleadas para fijar el calendario de estación seca (S7).

---

## 3. Resultados

### 3.1. Tendencias y acoplamiento por era instrumental

Las medianas multianuales de SUHI por ciudad para los años retenidos de 1985–2025 abarcaron de +3,79 °C en Lamas a +8,38 °C en Pucallpa (Tabla S2). El intervalo describe la muestra delimitada por criterio geográfico y por el filtro de calidad.

Sobre la serie completa, la pendiente mediana fue de +0,28 °C/década, positiva en 24 de las 29 ciudades. Diecisiete tendencias alcanzaron significación nominal al 5 % con Mann–Kendall modificado. Estos contrastes por ciudad no constituyen una prueba conjunta de tendencia regional. Las cinco ciudades sin pendiente positiva fueron Aucayacu, Tingo María, Pangoa, Mazamari y Aguaytía, esta última con −0,004 °C/década, que redondea a cero en la Tabla S2. En Aucayacu (−0,46 °C/década) y Tingo María (−0,21 °C/década) el descenso fue nominalmente significativo y coexistió con pendientes positivas de temperatura urbana y forestal, mayores en el término forestal. Esa evolución del contraste no demuestra enfriamiento urbano ni degradación del bosque.

La Tabla 2 resume las pendientes por era y la Figura 2 presenta las de cada superficie por ciudad. Las medianas de SUHI fueron de +0,54 °C/década en L5/L7 y +0,70 °C/década en L8/L9, con signo positivo en veinticinco y veintisiete de las veintinueve ciudades, respectivamente. En las dos eras también fueron positivas las pendientes medianas de LST urbana (+1,12 y +1,17 °C/década) y forestal (+0,49 y +0,30 °C/década). Cada era comprende sensores y periodos distintos. La más reciente abarca 13 años y puede ser más sensible al muestreo. El predominio de pendientes positivas documenta el signo en ambos periodos y deja abierta la comparación de tasas.

![](../../Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig2_descomposicion_por_era.png){width=16cm}

**Figura 2.** Pendientes de Sen de la temperatura urbana y forestal por ciudad en las eras 1985–2012 y 2013–2025. Las series sin estimación se muestran sin barra.

**Tabla 2.** Medianas de pendientes de Sen, correlaciones de Pearson y recuentos de tendencias por era Landsat. Los cocientes corresponden a las medianas de pendientes.

| Indicador | Landsat 5 y 7, 1985–2012 | Landsat 8 y 9, 2013–2025 |
|---|---:|---:|
| Temperatura de la superficie impermeable | +1,12 °C/década | +1,17 °C/década |
| Temperatura del bosque de referencia | +0,49 | +0,30 |
| Intensidad de la isla de calor superficial urbana | +0,54 | +0,70 |
| Cociente descriptivo entre las medianas de las pendientes forestal y urbana | 44 % | 25 % |
| Acoplamiento impermeable–bosque | r = 0,909 | r = 0,872 |
| Ciudades con tendencia positiva de la isla de calor superficial urbana | 25 / 29 | 27 / 29 |

La correlación entre ciudades de las pendientes de Sen urbana y forestal alcanzó r = 0,909 en L5/L7 y r = 0,872 en L8/L9. El patrón admite una evolución térmica compartida y también efectos comunes de recuperación de LST, atmósfera y muestreo. Las series se estimaron por era y no se dispone de intervalos para comparar esos coeficientes. La pendiente de Sen de la diferencia anual se obtuvo directamente de la serie de SUHI. El descenso del contraste en Aucayacu y Tingo María, pese a las pendientes positivas de ambos términos, ilustra el alcance de esa distinción (S4).

### 3.2. Expansión urbana y cambios de cobertura

La Tabla S3 reúne los contrastes de cobertura y la Figura S1 presenta los pares por ciudad para el crecimiento relativo de la superficie impermeable.

Las ciudades multiplicaron su superficie impermeable entre 1,5 y 9,6 veces, y ese
crecimiento no ordenó las tendencias de la SUHI: la regresión simple de la
pendiente de Sen sobre el factor de crecimiento dio R² < 0,001 (r = +0,007, n = 29), una asociación lineal estimada cercana a cero en esta muestra, sin que ello excluya otros efectos de la urbanización. Las otras métricas presentaron asociaciones lineales pequeñas, con R² = 0,125 para la pérdida acumulada de bosque, 0,058 para el cambio decenal del área urbana y 0,066 para el cambio decenal del área forestal.

La comparación utilizó una observación por ciudad. Las métricas se calcularon sobre los años disponibles de cobertura, que pueden diferir de los de temperatura. El crecimiento relativo describe la extensión, mientras que densificación, materiales y vegetación interna quedan fuera de la métrica. En un contraste intraurbano, la temperatura forestal compartiría información y errores de medición con la variable de respuesta por formar parte de la definición de la SUHI. La asociación estimada para el área circunscribe el alcance de esa métrica.

### 3.3. Cambios de nivel y reglas de implementación

El primer diagnóstico examinó un posible cambio de nivel en 2013, coincidente con la incorporación de Landsat 8. En la Tabla 3, la diferencia entre las medianas agregadas de 2005–2012 y 2013–2020 fue de +1,55 °C en el término urbano, +1,86 °C en el forestal y −0,28 °C en la SUHI. Estos contrastes no son la mediana de las diferencias por ciudad y no separan un cambio de nivel de la evolución térmica y del muestreo durante el intervalo.

**Tabla 3.** Cambios de nivel entre ventanas y estimaciones por regresión para 2013. Los otros cortes se describen en §3.3.

| Serie | Diferencia entre ventanas en grados Celsius | Cambio de nivel en 2013 según la ecuación 2, en grados Celsius | Tendencia según la ecuación 2, en grados Celsius por década | Signos negativos | Valor de probabilidad nominal | Otros cortes con signo consistente |
|---|---:|---:|---:|---:|---:|---|
| Temperatura de la superficie impermeable | +1,55 | +0,25 | +0,95 | 13 / 29 | 0,711 | 2007 |
| Temperatura del bosque de referencia | +1,86 | +0,80 | +0,41 | 4 / 29 | < 0,001 | 2005, 2006, 2012, 2020 |
| Intensidad de la isla de calor superficial urbana | −0,28 | −0,42 | +0,53 | 24 / 29 | < 0,001 | 2007, 2008, 2009, 2011, 2012, 2014, 2015, 2016 |

Con la ecuación (2), que separa ambos componentes bajo el supuesto de una tendencia lineal común, se obtuvieron los coeficientes de la Tabla 3. El término forestal presentó un salto mediano de +0,80 °C en 2013, con el mismo signo en veinticinco de las veintinueve ciudades (p < 0,001), y su perfil de cortes mostró coincidencia nominal de signos en cinco de veintiuna fechas —2005, 2006, 2012, 2013 y 2020—, de modo que el año preespecificado destacó entre sus vecinos, junto con otros cortes próximos. Un perfil así es compatible con un cambio de nivel en 2013, pero también con una evolución temporal que el modelo recoge como salto en varios cortes contiguos, y por sí solo no permite atribuir el coeficiente a la transición instrumental. En la superficie urbana no se detectó una coincidencia de signos en 2013 bajo este modelo: su salto ajustado fue de +0,25 °C con trece ciudades de signo negativo sobre veintinueve (p = 0,711), y de los veintiún cortes solo 2007 reunió coincidencia nominal.

En la SUHI, el coeficiente ajustado en 2013 fue de −0,42 °C, negativo en 24 de las 29 ciudades (p nominal = 0,0005). Con los mismos años y la misma matriz de diseño, los coeficientes por ciudad satisfacen c_SUHI = c_urbana − c_forestal; las medianas entre ciudades no tienen por qué satisfacer esa igualdad. En la Figura 3, la coincidencia nominal de signos aparece en nueve de los veintiún cortes: 2007, 2008, 2009, 2011, 2012, 2013, 2014, 2015 y 2016. Este perfil amplio muestra sensibilidad a la fecha propuesta y no permite atribuir el coeficiente a una tendencia monótona ni descartar un cambio de nivel. Los perfiles de los tres términos describen la respuesta del modelo, sin establecer una clasificación inequívoca entre tendencia y discontinuidad.

![](../../Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig3_perfil_cortes.png){width=16cm}

**Figura 3.** Cambio de nivel mediano, número de ciudades con coeficiente negativo y valores p nominales por fecha de corte (2000–2020), para LST urbana, LST forestal y SUHI.

Con la referencia anual, el perfil forestal puede combinar cambios térmicos, cambios de composición y errores de clasificación o recuperación. La coincidencia con la transición instrumental justifica examinarla como hipótesis. La corrección de luz parásita del TIRS (Gerace y Montanaro, 2017) y el ajuste disponible dejan sin identificar un sesgo diferencial de emisividad en estas ciudades. La pendiente mediana de la serie completa fue inferior a las de cada era, una relación compatible con un cambio negativo de nivel y con otras formas de evolución temporal. Los cortes alternativos, incluido el forestal de 2020, describen sensibilidad a la fecha del ajuste. La pendiente lineal absorbe una evolución exactamente lineal. Una trayectoria monótona con curvatura, cambios de pendiente o muestreo desigual puede producir desplazamientos estimados en varios cortes. Los signos de los cortes alternativos se interpretan a la luz de esa sensibilidad y de la multiplicidad de contrastes (S4).

La deriva orbital de Terra afecta a MODIS Terra y ASTER. El recorte nocturno por defecto de ASTER limitó la muestra a 2000–2021 para reducir diferencias horarias posteriores. Evaluar su efecto exige horas efectivas y, para MODIS, los aportes de Terra y Aqua (S3). Al agregar máscaras a 1 km, la presencia permite celdas con escasa fracción de la clase y el procedimiento vigente selecciona por fracción de área. Las temperaturas en ambos dominios determinan el efecto de esa selección sobre la SUHI. Su magnitud en esta muestra requeriría recalcular los dos criterios con iguales insumos.

### 3.4. Sensibilidad a la referencia forestal

Las variantes reutilizaron compuestos y numerador anual y aplicaron filtros de calidad propios. Sus diferencias pueden combinar composición, extensión y selección temporal. La Figura 4 y S4 comparan niveles y pendientes con la referencia anual recalculada.

![](../../Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig8_sensibilidad_referencia.png){width=16cm}

**Figura 4.** Diferencias de nivel y pendiente de SUHI respecto de la referencia anual recalculada, por criterio de persistencia forestal. El tamaño del símbolo indica la fracción de la referencia conservada.

En el dominio geométrico de referencia, la fracción mediana clasificada como bosque en todos los años fue del 12 % y bajó al 10 % al exigir tierra firme. Usar el dominio entero sin criterio de cobertura redujo el nivel mediano de SUHI en 0,96 °C, con descensos en las veintinueve ciudades, y elevó la LST de referencia 0,89 °C. El contraste depende de qué superficies del entorno entran en la referencia.

Las tres variantes retuvieron bosque en todos los años, en al menos el 95 % o solo de tierra firme en todos ellos. Conservaron medianas del 29 % al 41 % del tamaño de la referencia anual. El criterio del 95 % puede incluir píxeles clasificados como no forestales en fechas concretas. Frente a la línea base anual recalculada, las diferencias medianas de nivel fueron de +0,24, +0,23 y +0,34 °C, respectivamente. Las muestras fueron de veintinueve ciudades con las dos variantes amplias y veintiocho con tierra firme, tanto para niveles como para pendientes. Este generador exige diez años para estimar pendientes. La variante de persistencia completa elevó el nivel en veintiocho ciudades y redujo la temperatura forestal en una mediana de 0,19 °C. La diferencia de nivel de SUHI se estimó sobre los años que superaron el filtro de cada variante.

Las pendientes alternativas mostraron correlaciones de entre 0,960 y 0,972 con las de la línea base anual recalculada. El signo coincidió en veintisiete de veintinueve ciudades en las variantes amplias y en veinticinco de veintiocho en tierra firme. Los cambios de signo se observaron en Mazamari y Pangoa y, con tierra firme, también en Requena. Entre cuatro y cinco ciudades superaron diferencias de 0,15 °C/década. La similitud agregada admite cambios en pendientes individuales.

Las alternativas comparten el clasificador. Para distinguir cambios de composición de selección temporal se necesitan las series anuales y su intersección de años. La línea base recalculada difiere en algunos niveles y pendientes de la Tabla S2, y los resúmenes disponibles carecen de intervalos para las diferencias. La comparación entre dominio impermeable fijo y anual de la serie principal queda pendiente de series emparejadas con iguales fechas y criterios de calidad. El cociente auxiliar noche/día responde a otra comparación (S4).

### 3.5. Comparación entre productos, fases y estratos

La Tabla 4 y la Figura 5 reúnen los niveles por producto. En once ciudades de llanura o de valle amplio, las medianas diurnas fueron de +5,42 °C en Landsat a 30 m y +2,95 °C en MODIS a 1 km. En Landsat se usaron medianas multianuales por ciudad de la Tabla S2. En MODIS se resumieron medias temporales. El emparejamiento corresponde a ciudades con productos definidos para periodos, máscaras y agregaciones distintos. La mezcla de superficies en las celdas gruesas es compatible con el menor nivel de MODIS, aunque su contribución queda confundida con las diferencias de hora, periodo, cobertura y procesamiento. La Tabla S4 aporta Sentinel-3 SLSTR para una selección de ciudades en ambas fases, con un mínimo adaptativo que permite estimaciones con pocas celdas.

![](../../Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig5_patron_multisensor.png){width=16cm}

**Figura 5.** Niveles de SUHI diurnos y nocturnos por ciudad y sensor, agrupados por ventana horaria y rejilla.

**Tabla 4.** Niveles agregados diurnos y nocturnos. Las muestras por producto y la comparación en ciudades comunes se describen en §3.5.

| Indicador | Día | Noche |
|---|---:|---:|
| Isla de calor superficial urbana a escalas de 30 a 90 metros | +5,42 °C | +0,39 y +0,35 °C en los dos sensores finos |
| Isla de calor superficial urbana a un kilómetro | +2,95 °C | +0,26 a +0,47 °C |
| Contraste descriptivo entre sensores | niveles distintos según escala | rango entre medianas: 0,39 °C en las 10 ciudades con los 4 sensores |
| Acuerdo por ciudad entre los dos sensores finos | — | mismo signo en 20 de 28; discrepancia mediana 0,33 °C |

La Figura 6 desglosa por ciudad los resultados nocturnos de la Tabla 4. ECOSTRESS dio una mediana de +0,39 °C en veintiocho ciudades, positiva en veinte, y ASTER de +0,35 °C en veintinueve, positiva en veintisiete. Los recuentos medianos fueron de siete y cinco noches por ciudad, respectivamente. A 1 km, MODIS dio +0,26 °C y VIIRS +0,47 °C, cada uno en once ciudades, con signo positivo en seis y siete, respectivamente. Las medianas de los cuatro sensores abarcaron un rango de 0,39 °C en las diez ciudades con los cuatro productos.

![](../../Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig7_isla_nocturna.png){width=16cm}

**Figura 6.** SUHI nocturna por ciudad para ECOSTRESS, ASTER, MODIS y VIIRS, con recuentos de noches de los sensores finos. El panel inferior relaciona las observaciones diurnas Landsat y nocturnas ECOSTRESS.

En las veintiocho ciudades comunes, ECOSTRESS y ASTER coincidieron en signo en veinte y ambos fueron positivos en diecinueve. La discrepancia absoluta mediana fue de aproximadamente 0,33 °C y la máxima, de 2,21 °C. La coincidencia parcial entre productos limita el ordenamiento nocturno de ciudades. S7 documenta las coberturas, las medianas específicas del subconjunto de diez ciudades con los cuatro productos y el contraste auxiliar ASTER–Sentinel-3. Las comparaciones se basan en adquisiciones con distintos calendarios y horas.

En las veintiocho ciudades con Landsat diurno y ECOSTRESS nocturno, las medianas fueron de +5,30 y +0,39 °C y la correlación entre ciudades fue de r = +0,38. La razón de medianas fue de 0,074 y la mediana de razones por ciudad, de 0,070. Estos valores describen productos con fechas y dominios diferentes y, por tanto, carecen de una interpretación como atenuación del ciclo diario. El cociente auxiliar con dominio urbano fijo se calculó para ocho ciudades que satisficieron condiciones de nivel diurno y signo nocturno. Su mediana aproximada fue de 0,10 (S7).

La muestra incluyó diez ciudades bajas y diecinueve altas, separadas por un intervalo de 134 m en la elevación mediana. La disponibilidad a 1 km fue de siete de diez en el estrato bajo y de cuatro de diecinueve en el alto. Las temperaturas medianas del bosque de referencia fueron de 30,30 y 27,52 °C y las medianas multianuales de SUHI, de +6,37 y +5,09 °C, respectivamente (para SUHI, p = 0,005). Con el umbral nominal de Bonferroni (0,0083), ambos contrastes alcanzaron significación. Las brechas medianas fueron de 4,17 y 4,05 °C (p = 0,536), las pendientes +0,32 y +0,28 °C/década (p = 0,347) y los niveles nocturnos ECOSTRESS +0,79 y +0,23 °C (p = 0,029). Estos contrastes y el de duración de las series dejan indeterminada la igualdad entre estratos. La partición combina elevación, latitud, tamaño urbano, fragmentación y calendario de estación seca (S7).

### 3.6. Heterogeneidad dentro del dominio urbano

Para cada ciudad se calculó la mediana de las diferencias anuales emparejadas entre el percentil 95 y la mediana de la temperatura del dominio urbano, sobre años con ambas medidas válidas. La mediana entre ciudades de esa brecha fue de 4,05 °C, con un rango de 3,20 °C en Aucayacu a 9,42 °C en Iquitos (Tabla S2). En Iquitos, las medianas multianuales de los excesos del percentil 95 y de la mediana urbana sobre el bosque fueron de 16,37 y 6,89 °C, respectivamente; su resta no sustituye la brecha anual emparejada. Estos estadísticos describen la distribución espacial del compuesto anual, no extremos diarios ni exposición poblacional.

En la Figura 7, la fracción urbana en clases UTFVI 1 a 3 va del 0,1 % en San Ramón al 38,6 % en Rioja y queda por debajo del 10 % en catorce ciudades. «No degradada» es una denominación convencional de esas clases. En la comparación auxiliar se utilizaron 1 139 registros ciudad-año de las veintinueve ciudades, con píxeles y años comunes a sus dos variantes y con un filtro distinto del usado en la serie principal (S5).

![](../../Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig6_distribucion_intraurbana.png){width=16cm}

**Figura 7.** Mediana y percentil 95 urbanos como excesos sobre el bosque de referencia y fracción urbana conjunta de las clases UTFVI 1 a 3.

Con la media del área completa, la mediana entre ciudades de la fracción en clases 1 a 3 fue del 11,7 % y la desviación típica, de 9,67 puntos porcentuales. Con la media urbana, los valores fueron de 89,9 % y 3,76 puntos. La correlación de Spearman entre variantes fue de 0,44. La variante de área presentó ρ = −0,37 con el nivel y −0,18 con la brecha. Para la urbana los coeficientes fueron de −0,27 y −0,86, respectivamente. Las correlaciones se calcularon con una observación por ciudad frente al nivel y la brecha de la serie principal. El cambio de referencia desplazó la distribución y redujo la dispersión entre ciudades. Las asociaciones dejan abierta la posibilidad de información adicional en el UTFVI. El índice es adimensional y la interpretación ecológica de sus clases queda pendiente de validación.

### 3.7. Persistencia interanual de los focos intraurbanos

Entre años de calendario consecutivos, el cambio absoluto del exceso de una celda del núcleo presentó una mediana de 0,88 °C y un percentil 90 de 2,49 °C en la ciudad mediana (Tabla 5, Figura 8). Entre las transiciones con LST válida en ambos años, el 40,2 % de las celdas inicialmente con exceso de al menos 4 °C conservó ese nivel al año siguiente y el 12,3 % bajó de 2 °C. El 65,4 % de las transiciones iniciadas con al menos 2 °C mantuvo ese umbral. Estas fracciones se calcularon sobre las transiciones acumuladas de cada ciudad y luego se obtuvo su mediana entre ciudades. El recuento mediano de observaciones válidas por píxel y año fue de seis en la ciudad mediana, con valores de tres en Iquitos a catorce en Atalaya y Oxapampa. Las fechas y el número de observaciones pueden variar entre píxeles y años. Los cambios de exceso combinan variación térmica local, cambios en la mediana de referencia interna y diferencias de observación.

![](../../Data/Data_islas_calor_metdologia_2026_gee/figuras_articulo/fig9_focos_persistentes.png){width=16cm}

**Figura 8.** Aguaytía: exceso térmico en dos años consecutivos y frecuencia de excedencia del umbral de 2 °C en 2013–2025. Abajo, fracciones del núcleo con excedencia al menos una vez y persistente, por ciudad.

**Tabla 5.** Recurrencia interanual del exceso intraurbano en el núcleo impermeable común, 2013–2025. Las veintinueve ciudades aportan de nueve a trece años útiles; cada fila resume un estadístico por ciudad.

| Medida | Mediana | Mínimo | Máximo |
|---|---:|---:|---:|
| Porcentaje de celdas válidas del núcleo con exceso de al menos 2 grados Celsius en un año típico | 20,1 | 8,5 (Aucayacu) | 37,3 (Iquitos) |
| Porcentaje del núcleo con exceso de al menos 2 grados Celsius algún año | 48,5 | 28,0 (Oxapampa) | 57,4 (La Merced) |
| Porcentaje del núcleo con focos persistentes de al menos 2 grados Celsius en el 75 por ciento o más de sus años válidos | 10,9 | 0,9 (Aucayacu) | 30,8 (Iquitos) |
| Correlación mediana de Pearson entre mapas anuales | 0,79 | 0,54 (Bellavista) | 0,88 (Iquitos) |
| Cambio absoluto mediano entre años consecutivos, en grados Celsius | 0,88 | 0,48 (Oxapampa) | 1,28 (Iquitos) |
| Percentil 90 de ese cambio (°C) | 2,49 | 1,33 (Oxapampa) | 3,29 (Satipo) |
| Porcentaje de píxeles con exceso de al menos 2 grados Celsius que mantienen ese umbral al año siguiente | 65,4 | 34,6 (Bellavista) | 86,7 (Iquitos) |
| Porcentaje de píxeles con exceso de al menos 4 grados Celsius que mantienen ese umbral al año siguiente | 40,2 | 2,3 (Aucayacu) | 80,0 (Iquitos) |
| Porcentaje de píxeles con exceso de al menos 4 grados Celsius que bajan de 2 grados Celsius al año siguiente | 12,3 | 0,3 (Oxapampa) | 59,9 (Aucayacu) |
| Cambio de 2013 a 2025 en la diferencia entre núcleo y dominio anual, en grados Celsius | +0,71 | −0,17 (Lamas) | +3,21 (Yurimaguas) |
| Porcentaje del núcleo con focos de al menos 1,5 grados Celsius en el 60 por ciento o más de sus años válidos | 20,5 | — | — |
| Porcentaje del núcleo con focos de al menos 3 grados Celsius en el 90 por ciento o más de sus años válidos | 1,2 | — | — |

---

<!-- archivos_figura: 1=fig1_tres_ejes; 2=fig2_descomposicion_por_era; 3=fig3_perfil_cortes; 4=fig8_sensibilidad_referencia; 5=fig5_patron_multisensor; 6=fig7_isla_nocturna; 7=fig6_distribucion_intraurbana; 8=fig9_focos_persistentes -->

La distribución espacial se repitió en parte. La mediana de las correlaciones de Pearson entre parejas de mapas anuales, calculadas sobre las celdas válidas comunes, fue de 0,79 en la ciudad mediana, con rango de 0,54 en Bellavista a 0,88 en Iquitos. En un año típico, el 20,1 % de las celdas válidas del núcleo alcanzó o superó 2 °C de exceso. El 48,5 % del núcleo lo hizo al menos un año y el 10,9 % constituyó foco persistente según el criterio de §2.5. La última fracción osciló entre el 0,9 % en Aucayacu y el 30,8 % en Iquitos, seguida de Puerto Maldonado (20,7 %) y Pichanaqui (19,5 %). Con posiciones reasignadas al azar cada año, sobre los años válidos de cada celda, la fracción esperada no superó el 0,41 % en ninguna ciudad (Iquitos). Esa referencia no conserva la autocorrelación espacial y no constituye una prueba de significación. La recurrencia y la correlación descritas caracterizan los compuestos Landsat sobre el núcleo y el periodo observados.

La fracción depende de su definición. Su mediana entre ciudades varió del 20,5 % con 1,5 °C y el 60 % de los años válidos al 1,2 % con 3 °C y el 90 %. Para 2 °C, las medianas fueron de 14,7, 10,9 y 5,9 % con frecuencias de 60, 75 y 90 %, respectivamente. Las correlaciones de Spearman entre el orden de ciudades según la definición adoptada y cada una de las ocho alternativas variaron de 0,77 a 0,96. Las fracciones cuantifican recurrencia relativa bajo distintos criterios de exceso y frecuencia.

La diferencia entre la mediana del núcleo común y la del dominio impermeable anual aumentó 0,71 °C entre 2013 y 2025 en la ciudad mediana, con signo positivo en 28 de 29 ciudades y rango de −0,17 °C en Lamas a +3,21 °C en Yurimaguas. Es un desplazamiento relativo entre dos referencias internas, calculado por diferencia de extremos. Entre esos dos años, la mediana del núcleo cambió +1,91 °C y la del dominio anual +1,40 °C (medianas entre ciudades, que no se restan entre sí). Es compatible con la incorporación de superficies más frescas y con diferencias de observación entre dominios. Para una misma celda del núcleo, centrar su LST en la mediana urbana anual en vez de la mediana del núcleo añade exactamente esa diferencia de medianas al exceso. La variación de ambas medianas y de la composición de los píxeles válidos requiere un análisis adicional para separar sus aportes.

La Figura 8 ilustra el patrón en Aguaytía, en una ventana de la mayor mancha conexa del núcleo. El blanco de los mapas anuales comprende tanto áreas fuera del núcleo como celdas sin LST válida. La Tabla 5 muestra el intervalo entre ciudades de los estadísticos de recurrencia. El desplazamiento del cero se interpreta a partir de las diferencias dentro de cada ciudad y sus extremos temporales. La sección S6 documenta los cálculos auxiliares y las limitaciones de la muestra sobre la que se calcula la frecuencia.

---

## 4. Discusión

### 4.1. Alcance de las hipótesis explicativas

Las hipótesis de expansión (H1) y respuesta diferencial ante un forzamiento compartido (H2) cuentan con contrastes de asociación distintos. La regresión entre ciudades acota la capacidad explicativa lineal del crecimiento relativo en esta muestra. Su alcance se limita a esa métrica de extensión. La correlación de pendientes urbana y forestal dentro de cada era es compatible con evolución térmica compartida y con efectos de medición comunes. Para atribuir un forzamiento compartido o repartir contribuciones se necesitan observaciones independientes. Para contrastar dominios urbanos anuales y fijos, habrá que construir series sobre las mismas fechas y aplicar los mismos criterios de calidad.

La hipótesis de degradación forestal (H3) requiere mediciones independientes de ese proceso. El descenso de la SUHI en Aucayacu y Tingo María puede coexistir con calentamiento en ambos dominios. Variabilidad climática, composición de la referencia y muestreo siguen siendo explicaciones posibles. Los ensayos de referencia informan sobre niveles y pendientes de SUHI, pero los resúmenes disponibles carecen de pendientes forestales en años comunes para estimar la parte del calentamiento vinculada a composición.

La cuarta hipótesis (H4) comprende densificación, materiales de cubierta y pérdida de arbolado interno. Su evaluación requiere medir la evolución de esos atributos a escalas acordes con cada proceso. La varianza residual de la métrica de área admite múltiples procesos. El conjunto de análisis delimita hipótesis con grados distintos de observación y deja abierta la atribución de un mecanismo dominante.

### 4.2. Interpretación de la SUHI y de la recurrencia

La SUHI mide la diferencia anual entre dos superficies térmicamente variables. Una reducción del contraste puede coexistir con calentamiento urbano cuando el forestal es mayor. Por ello se interpretan conjuntamente las pendientes de Sen de los dos términos y del indicador. Su estimación por separado preserva la interpretación de cada serie y evita asignar aportes porcentuales a partir de una resta de pendientes.

El contraste entre variantes forestales muestra cómo la selección de referencia modifica el nivel y, en algunas ciudades, el signo de la pendiente. Liu, Z. *et al.* (2024) y Liu, H. *et al.* (2023) ofrecen un contexto para esa sensibilidad. Difieren los biomas, las muestras, las definiciones y los estadísticos, incluida la forma de comparar signos y la significación. La persistencia de clase permite evaluar una condición de estabilidad de cobertura. La evolución térmica de esa superficie y la posible influencia de huellas urbanas requieren comprobaciones específicas (S4 y S8).

Los diagnósticos de implementación importan para interpretar diferencias entre productos. Una regla incorporada al código requiere comprobar llamadas, parámetros, registros y efectos sobre insumos comunes antes de atribuirle un resultado publicado. Para comparar ventanas, el contraste observado reúne evolución térmica y muestreo. Para interpretar el ajuste por corte, el desplazamiento es condicional a una tendencia lineal común. El análisis por eras reduce la exposición a la transición de 2013 y motiva examinar la homogeneidad antes de combinar las series. La SUHI cancela un desplazamiento idéntico en sus dos términos cuando se usan observaciones comparables. Los cambios diferenciales de medición o composición pueden trasladarse al contraste.

La recurrencia complementa el contraste urbano-forestal con una referencia interna. Es posible observar cambios de SUHI junto con repetición parcial de posiciones relativamente cálidas. Una frecuencia multianual elevada señala emplazamientos para estudiar en campo. Atribuirla a materiales, morfología u otras propiedades requiere observaciones adicionales, y su transferencia a otras rejillas, sensores u horas queda por evaluar. Interpretar la heterogeneidad para adaptación requiere temperatura del aire y datos sobre distribución y actividad de la población.

### 4.3. Limitaciones

La LST caracteriza la superficie. Estimar confort, estrés térmico o efectos sanitarios requiere otras mediciones. Los análisis correlacionales tampoco identifican aportes causales. La era reciente es corta y sensible al muestreo. Los contrastes decenales que atraviesan 2013 pueden incorporar un cambio de nivel. Ese cambio se estima con un modelo específico y queda pendiente de intercalibración. La separación por eras deja abierta la homogeneidad interna, y atribuir un sesgo diferencial exige comparaciones independientes entre sensores y superficies.

La selección de años condiciona los niveles y las tendencias. El control físico filtra por la propia respuesta y por la temperatura forestal, de modo que la positividad retenida depende en parte del filtro. Habrá que recalcular la serie con un control de nubes independiente del signo del contraste. El tamaño de referencia activa un diagnóstico y la exclusión de Quillabamba se decidió después. El límite de la serie homogénea es 2025 por disponibilidad de MapBiomas, aunque el archivo Landsat llega a 2026 (S8).

Las muestras dependen del producto y de la pregunta. La variación interanual combina señal física y muestreo en años comunes de once ciudades, sin calibración de detectabilidad para el conjunto. La cobertura y los mínimos a 1 km restringen la representatividad del contraste diurno. Las noches de cielo despejado son escasas y permiten caracterizar las adquisiciones disponibles, con representatividad climatológica y tendencia nocturna indeterminadas. Emparejar ciudades, o incluso el numerador, deja abiertas diferencias en referencia forestal, fechas y agregación (S3 y S7).

La exclusión geométrica del entorno inmediato de la ciudad deja abierta la influencia de su huella térmica y la de ciudades próximas. Si esa influencia eleva la LST forestal con las demás condiciones constantes, reduce el nivel estimado de SUHI frente a una referencia comparable sin esa influencia. El sesgo de tendencia puede tener cualquier signo porque depende de su evolución y del muestreo. La distribución altitudinal asimétrica del bosque dentro de la banda de referencia introduce otra posible diferencia térmica. Los gradientes ilustrativos de S8 carecen de calibración para el dosel. Las estimaciones disponibles de SUHI y tendencia carecen de interpretación como cotas inferiores del efecto urbano.

El núcleo común favorece potencialmente superficies urbanas antiguas y bien observadas. Los mapas dependen del calendario, del número de adquisiciones, del subconjunto anual válido y del filtro de la serie principal, que incluye calidad forestal y signo de SUHI. La dependencia espacial y el sobremuestreo reducen la información independiente. La recurrencia puede incluir errores sistemáticos de recuperación, incluida una emisividad mal asignada. Habrá que evaluar la robustez a cobertura, calendario, rejilla y una referencia de azar espacialmente estructurada, así como el contraste con mediciones de campo (S6 y S8).

El UTFVI depende de la escala térmica en kelvin, la referencia y la convención de clases. La variante urbana cambia las fracciones y su dispersión, con la interpretación ecológica pendiente de validación y sin una prueba de redundancia completa. Las clases presentan sensibilidad meteorológica (Sakretz *et al.*, 2026). Los compuestos anuales reducen la dependencia de una sola escena, aunque persiste la selección por cielos despejados y un posible desequilibrio estacional (S5 y S8).

---

## 5. Conclusiones

Sobre los años retenidos, las pendientes medianas de Sen de SUHI diurna son +0,54 y +0,70 °C/década en las eras 1985–2012 y 2013–2025, respectivamente. El crecimiento relativo del área urbana presenta una asociación lineal cercana a cero con la tendencia entre ciudades (R² < 0,001), pese a crecimientos de 1,5 a 9,6 veces. Los resultados se circunscriben al filtro de calidad adoptado, a esas eras y a esa métrica de expansión.

Las temperaturas urbana y forestal presentan pendientes medianas positivas en ambas eras. Su correlación entre ciudades alcanza 0,909 y 0,872. En algunas ciudades disminuye la SUHI mientras ambas temperaturas aumentan. Las variantes de referencia desplazan el nivel mediano unas dos a tres décimas de grado y conservan el signo de pendiente en veinticinco a veintisiete ciudades comparables. El cambio de años útiles y los posibles desplazamientos de nivel, como el estimado en 2013, condicionan la interpretación. La evolución de SUHI debe leerse junto a la de ambos términos. Las asociaciones descritas admiten variación térmica, composición variable y errores compartidos.

Los niveles diurnos difieren entre productos Landsat y MODIS (+5,42 y +2,95 °C en once ciudades), y dieciocho ciudades quedan sin contraste a 1 km con el criterio de celdas mínimas aplicado. La disponibilidad a 1 km es de siete de diez ciudades del estrato altitudinal bajo y cuatro de diecinueve del alto. ECOSTRESS presenta una mediana nocturna de +0,39 °C en veintiocho ciudades, con pocas noches y sin emparejamiento con el ciclo diurno. La rejilla, el calendario, las máscaras y la agregación de cada estimación determinan el alcance de las comparaciones.

La brecha anual emparejada entre percentil 95 y mediana urbana alcanza 4,05 °C en la ciudad mediana y 9,42 °C en Iquitos. Entre 2013 y 2025, el 48,5 % del núcleo urbano común supera su mediana anual en al menos 2 °C algún año y el 10,9 % lo hace en al menos el 75 % de sus años válidos. La correlación mediana entre mapas anuales es 0,79 (medianas entre ciudades). La geografía interna de las anomalías superficiales observadas es parcialmente recurrente en las imágenes Landsat. La frecuencia sobre un dominio cartográfico fijo caracteriza esa recurrencia relativa y complementa los niveles y tendencias de SUHI. Su interpretación exige declarar el umbral, los años válidos y la resolución térmica y evaluar su robustez al muestreo. Evaluar la exposición de la población requerirá información adicional.

---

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

Los datos primarios proceden de Landsat y MODIS (USGS/NASA), VIIRS (NOAA/NASA), ECOSTRESS y ASTER (NASA LP DAAC), Sentinel-3 (ESA Copernicus) y MapBiomas Perú. El repositorio debe identificarse antes del envío: [repositorio a indicar]. build_cifras_manuscrito.py reúne estadísticas en cifras_manuscrito.json y audita_manuscrito.py comprueba su presencia en el texto, sin verificar su asociación con variable, muestra o afirmación correctas. build_resumen_daynight_multiciudad.py genera resumen_daynight_multiciudad.csv desde productos por ciudad; fig_articulo_raet.py lo lee para las Figuras 5 y 6 y coordina las figuras del artículo y del suplemento y la Tabla S3. build_focos_persistentes.py produce los ráster de frecuencia por ciudad y focos_persistentes_multiciudad.csv, origen de la Tabla 5 y la Figura 8. Los valores +5,30 °C y r = +0,38 de §3.5 proceden de ese resumen, cuyo término diurno es la mediana multianual de la serie principal 1985–2025.

La reproducción desde insumos requiere máscaras, rásteres, inventarios con fechas y horas y productos por ciudad. La sensibilidad necesita suhi_persistente.csv con series y banderas por variante para reconciliar la línea base y emparejar años; la variación interanual necesita ruido_landsat_modis.csv y sus entradas. build_utfvi_urbano.py produce las variantes UTFVI y control de concordancia ráster en utfvi_urbano_multiciudad.csv, cuyos 1 139 registros difieren de los 994 años-ciudad válidos de la serie principal. La brecha térmica se agrega desde diferencias anuales emparejadas y el UTFVI desde fracciones conjuntas anuales, sin operar sobre medianas independientes. Código y resúmenes no sustituyen entrega de insumos ni verificación de filtros.

---

## Abreviaturas y símbolos

| Sigla o símbolo | Significado |
|---|---|
| ASTER | Radiómetro avanzado de emisión y reflexión térmica espacial a bordo de Terra (*Advanced Spaceborne Thermal Emission and Reflection Radiometer*). |
| ECOSTRESS | Experimento de radiometría térmica espacial para el estudio del ecosistema a bordo de la Estación Espacial Internacional (*ECOsystem Spaceborne Thermal Radiometer Experiment on Space Station*). |
| ESA | Agencia Espacial Europea. |
| GEOPERÚ | Plataforma digital de información georreferenciada del Estado peruano. |
| GLO-30 | Modelo digital de elevación global de Copernicus con rejilla de 30 m. |
| H1–H4 | Hipótesis de expansión urbana, respuesta diferencial a un forzamiento compartido, degradación forestal y cambios internos de la ciudad, respectivamente. |
| IA | Inteligencia artificial. |
| L2 | Nivel 2 de procesamiento del producto satelital. |
| L5/L7, L8/L9 | Eras de Landsat 5 y 7 (1985–2012) y de Landsat 8 y 9 (2013–2025), respectivamente. |
| LP DAAC | Centro de Archivo Activo Distribuido de Procesos Terrestres de la NASA. |
| LST | Temperatura de la superficie terrestre (*land surface temperature*). |
| MODIS | Espectrorradiómetro de imágenes de resolución moderada (*Moderate Resolution Imaging Spectroradiometer*). |
| NASA | Administración Nacional de Aeronáutica y del Espacio de Estados Unidos. |
| NOAA | Administración Nacional Oceánica y Atmosférica de Estados Unidos. |
| S1–S8 | Secciones del suplemento. El prefijo S identifica también sus tablas y figuras. |
| Sen | Pendiente de Sen, estimador de tendencia basado en la mediana de las pendientes entre pares de observaciones. |
| SLSTR | Radiómetro de temperatura superficial marina y terrestre de Sentinel-3 (*Sea and Land Surface Temperature Radiometer*). |
| ST_B6, ST_B10 | Bandas de temperatura superficial de Landsat Collection 2 Level 2 para Landsat 5 y 7 y para Landsat 8 y 9, respectivamente. |
| SUHI | Isla de calor superficial urbana (*surface urban heat island*). |
| TIRS | Sensor infrarrojo térmico de Landsat (*Thermal Infrared Sensor*). |
| USGS | Servicio Geológico de Estados Unidos. |
| UTFVI | Índice de varianza del campo térmico urbano (*urban thermal field variance index*). |
| V1–V4 | Ventanas horarias nominales de los productos, descritas en la Figura 1. |
| VIIRS | Conjunto de radiómetros de imágenes en el visible y el infrarrojo (*Visible Infrared Imaging Radiometer Suite*). |
| *a*, *b*, *c* | Nivel de referencia en el corte antes del cambio, pendiente lineal común y cambio de nivel en la ecuación (2), respectivamente. |
| c_SUHI, c_urbana, c_forestal | Coeficientes de cambio de nivel de la SUHI, la temperatura urbana y la forestal, respectivamente. |
| *n* | Número de ciudades en el contraste indicado. |
| *p* | Valor de probabilidad de la prueba estadística indicada, nominal cuando se señala. |
| *r* | Coeficiente de correlación de Pearson. |
| R² | Coeficiente de determinación. |
| *T*, T_media | Temperatura de la superficie terrestre del píxel y media de la temperatura de los píxeles válidos del dominio elegido, respectivamente. |
| *U* | Estadístico de la prueba de Mann–Whitney. |
| ρ | Coeficiente de correlación de Spearman. |
| σ | Desviación típica de las diferencias entre años consecutivos. |
| 1{condición} | Indicador que vale uno cuando se cumple la condición de la ecuación (2) y cero en otro caso. |
| °, °C, °C/década | Grados de ángulo, grados Celsius y grados Celsius por década, respectivamente. |
| m, km | Metro y kilómetro, respectivamente. |
| % | Porcentaje. |
| ±, ~, <, ≤, ≥ | Más o menos, aproximadamente, menor que, menor o igual que y mayor o igual que, respectivamente. |
| § | Remisión a una sección. |
| — | Valor sin estimación o sin aplicación en las tablas. |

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
Cawse-Nicholson, K., Wang, A., Anderson, R.G., Aragon, B., Arain, M.A., *et al.*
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
