# Revisión aplicada del manuscrito RAET — v 6

Fecha: 7 de diciembre de 2026. Revisión de la copia local solicitada en PETICION_revision_v6.md. Se conserva el nombre del manuscrito; no se ha intervenido en la unidad de red ni se han sustituido sus datos.

## Alcance y resultado de la comprobación

Se registran 97 sustituciones aplicadas: 85 en documentos/MANUSCRITO_RAET_v5_universo30.md y 12 correcciones de los generadores de Figuras 1, 2, 4 y 7 en codigo/fig_articulo_raet.py para hacer coherentes los gráficos con sus pies y muestras. Cada entrada reproduce literalmente el texto de entrada y su sustitución. Las líneas originales remiten a la copia recibida; se añade la línea final para localizar el resultado. La copia íntegra anterior y la evidencia de cálculo quedan en .revision_v6/. No se introducen listas o tablas nuevas para sustituir argumentos en el artículo ni se propone reintroducir la referencia forestal histórica. Las anotaciones de redacción sobre Figuras 1 y 2 se han aplicado también al código; la Figura 4 ya usa el mismo universo de treinta que su tabla, y la Figura 7 conserva orden alfabético.

La comprobación numérica no se ha limitado a buscar valores en el cuerpo. Se recalcularon las treinta filas de nivel, percentil 95, brecha emparejada, pendiente de Sen y p de Mann–Kendall desde series/. Los 1036 años-ciudad y todos esos valores coinciden con el JSON. Se reprodujeron las pendientes por era y sus correlaciones desde la descomposición, y los coeficientes de los cortes 2000–2020 mediante mínimos cuadrados. La identidad lineal de coeficientes OLS con igual matriz es correcta y no equivale a una identidad entre pendientes de Sen. Los R² de cobertura se pueden comprobar desde los vectores por ciudad del JSON; la construcción original de las áreas no puede rehacerse sin sus insumos.

Se verificaron los agregados nocturnos, sus muestras, signos, coincidencias, discrepancias, cocientes y correlación desde resumen_daynight_multiciudad.csv. También se recalcularon las dos variantes UTFVI desde sus 1179 filas y, por separado, tras intersectar los 1036 años-ciudad válidos; se comprobaron los conteos y diferencias de persistencia. Este alcance es reproducción desde series o resúmenes, no validación de recuperación radiométrica ni reproducción desde escenas originales. Los datos que faltan se detallan como pendientes.

El resumen y el abstract revisados transmiten las mismas afirmaciones y mantienen el enfoque de referencia y soporte de observación. Se retira la jerarquía «depende más […] que del crecimiento» porque no existe una comparación común que la estime. Quedan en 235 y 224 palabras, respectivamente, bajo el máximo 250 de las [directrices RAET](https://polipapers.upv.es/index.php/raet/Guidelines).

## Respuestas a las comprobaciones expresamente solicitadas

El universo principal sí es de treinta ciudades y la Tabla 3 no contiene Quillabamba, Jaén, Bagua Grande ni Chachapoyas. Varios CSV conservan 31 ciudades, por lo que deben filtrarse por el universo canónico; esto no demuestra por sí solo que una figura incorpore la fila excluida. El generador principal filtra con config.ciudades_estudio(). Los CSV de persistencia y UTFVI ya contienen las treinta ciudades. No se han borrado filas históricas.

Las cuatro cantidades retiradas no funcionan como resultados cuantificados en el manuscrito final: no hay factor físico de amplificación, longitud mínima de bloque derivada, reparto 69/31 ni identidad entre pendientes de Sen. El JSON y cifras_manuscrito.txt siguen calculando amplificaciones 1,65/1,63 y bloques 13,9/5,6 años; ENFOQUE_articulo_raet.md conserva afirmaciones históricas obsoletas en 2.3. No se deben copiar al manuscrito. El cociente forestal/urbano de 46 % y 18 % en Tabla 6 se mantiene identificado como descriptivo, sin interpretación de contribución. Se corrigieron formulaciones residuales que podían volver a sugerir aditividad de Sen o invariancia por la sensibilidad.

La sospecha de dos CSV sin generador o lector no describe la sección 3.8 actual. build_resumen_daynight_multiciudad.py escribe el resumen disponible; fig_articulo_raet.py lo lee en fig5 y fig7, y audita_manuscrito.py también lo lee. Sus fuentes son JSON/CSV por ciudad. build_noche_anual.py genera series nocturnas anuales diferentes y no es el origen del resumen climatológico. Por tanto, los niveles y recuentos de 3.8 sí se reproducen desde el CSV entregado. No se puede reproducir su obtención desde adquisiciones porque faltan productos por ciudad, máscaras e inventarios.

El problema temporal que subsiste tampoco es exactamente «ocho años frente a treinta y ocho a cuarenta»: la columna diurna usada actualmente en 3.8 contiene entre 5 y 10 años publicables por ciudad, mediana 9 y 259 registros sumados, de la serie reciente DW. No usa los 1036 años-ciudad MapBiomas de la serie principal. Los dos niveles agregados +4,78/+0,24 y r=0,270773 son calculables, pero su interpretación como atenuación física del 5 % no está identificada. El cociente auxiliar 0,05–0,16 (mediana 0,095,n 10) fija el dominio urbano pero selecciona por señal>0,5 y concordancia de signo, sin igualar todos los demás soportes. Tampoco son reproducibles desde el paquete las afirmaciones de representatividad climatológica, estabilidad del ordenamiento o mecanismo físico dominante. Se han corregido en el texto.

Las cifras UTFVI originales sí corresponden al CSV sin filtro de calidad: 11,795/89,845325 %, desviaciones 9,95443/3,79675 puntos y rho=-0,553726/-0,880756. Pero un rho moderado no demuestra redundancia y centrar en la media no coloca por necesidad la mitad de píxeles debajo. Sobre 1036 filas válidas, rho urbano-nivel es-0,31079 y urbano-brecha-0,86563. Se mantiene la retirada de la columna de Tabla 3 por claridad y falta de validación ecológica, no como resultado de información adicional nula. El código usa media de área y kelvin, conforme a la fuente primaria; la variante urbana cambia numerador y denominador de la fórmula.

No aparece la comparación con una clase superior iniciada en 4 °C. Se retira además una afirmación sin respaldo sobre cortes 3–6 °C y cinco clases que podía perpetuar la confusión entre escalas en grados y las seis clases UTFVI. El 4 °C de SCENE_CONTRAST_MIN_C en config.py es otro concepto: un filtro espacial de escena, no una escala de intensidad; no se ha confundido con aquella comparación.

La defensa sobre la huella térmica era incorrecta para tendencias. Con soportes constantes, un aporte forestal urbano positivo reduce el nivel respecto de un contrafactual no afectado. No determina el signo del sesgo temporal. Por ejemplo, si la aportación a la referencia pasa de 1,0 a 0,2 °C, aun manteniendo constante el contraste contrafactual, la SUHI observada aumenta 0,8 °C. Ese contraejemplo basta para refutar «reduce […] su tendencia, no las infla». Sen no permite resolverlo restando pendientes independientes. El artículo ahora deja ese signo sin identificar.

## Cambios aplicados

### 001. Destacado limitado a medianas de muestra

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 15. Línea final: 15.

Texto anterior literal:

> - La SUHI diurna amazónica va de +3,93 a +8,42 °C y aumenta +0,43 y +0,81 °C por década según la era.

Sustitución aplicada:

> - Las medianas diurnas por ciudad van de +3,93 a +8,42 °C; las pendientes medianas son +0,43 y +0,81 °C/década según la era.

Motivo: La tendencia mediana de los años retenidos no es un aumento uniforme de toda la Amazonía.

### 002. Contraste y calentamiento

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 17. Línea final: 17.

Texto anterior literal:

> - El bosque de referencia también se calienta: la SUHI mide contraste, no calentamiento.

Sustitución aplicada:

> - El bosque de referencia también se calienta: la SUHI por sí sola no describe el calentamiento urbano.

Motivo: El contraste puede cambiar con el calentamiento diferencial; no son magnitudes excluyentes.

### 003. La comparación multisensor no aísla resolución

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 18. Línea final: 18.

Texto anterior literal:

> - La rejilla cambia la magnitud del indicador: +5,12 °C a 30 m frente a +2,29 °C a 1 km en las mismas ciudades.

Sustitución aplicada:

> - Los productos diurnos difieren: +5,12 °C a 30 m y +2,29 °C a 1 km en dieciocho ciudades, con distinto soporte.

Motivo: El generador compara la serie DW reciente con MODIS de otro periodo, otras máscaras y agregación. Los números son reproducibles, la atribución exclusiva a rejilla no.

### 004. Alcance nocturno en los destacados

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 19. Línea final: 19.

Texto anterior literal:

> - De noche el contraste cae a +0,24 °C y no guarda proporción con el diurno (r = +0,27).

Sustitución aplicada:

> - ECOSTRESS presenta una mediana nocturna de +0,24 °C; su asociación con el producto diurno reciente es débil (r = +0,27).

Motivo: La correlación no utiliza la serie principal ni observaciones pareadas por fecha.

### 005. Resumen: afirmación central sin jerarquía causal

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 25. Línea final: 25.

Texto anterior literal:

> Lo que mide la isla de calor superficial urbana (SUHI) de una ciudad amazónica depende más de contra qué superficie y a qué escala se mide que del crecimiento de la ciudad. Reconstruimos la SUHI diurna de treinta ciudades amazónicas peruanas entre 1985 y 2025 con Landsat a 30 m y MODIS a 1 km como contraste de escala, definida como la diferencia de medianas entre el dominio impermeable y el bosque de referencia, ambos de MapBiomas Perú colección 4 resueltos año a año dentro de un dominio geométrico fijo; retuvimos 1036 años-ciudad. La SUHI mediana multianual va de +3,93 a +8,42 °C y las pendientes medianas de Sen son +0,43 y +0,81 °C/década en las eras L5/L7 y L8/L9, sin que su diferencia demuestre aceleración. El crecimiento relativo del área urbana presentó R² = 0,004 frente a la tendencia entre ciudades. La razón es que el bosque de referencia también se calienta: sus pendientes van acopladas a las urbanas en cada era (r = 0,918 y 0,864), de modo que el indicador mide contraste y no calentamiento, y un modelo con corte en 2013 estima un cambio de nivel forestal mediano de +0,93 °C cuya causa el diseño no identifica. La escala altera la magnitud antes que el signo: +5,12 °C a 30 m frente a +2,29 °C a 1 km en las dieciocho ciudades que resuelven ambas. La cola cálida intraurbana supera la mediana en 4,09 °C en la ciudad típica y 9,45 °C en Iquitos. De noche, con ECOSTRESS a 70 m, la SUHI mediana es +0,24 °C, el cinco por ciento de la diurna, y apenas guarda proporción con ella entre ciudades (r = +0,27). La SUHI debe interpretarse como contraste entre superficies, acompañada de sus dos términos y de su soporte espacial y temporal.

Sustitución aplicada:

> Interpretar la isla de calor superficial urbana (SUHI) amazónica requiere caracterizar la referencia forestal y el soporte de observación, además del crecimiento urbano. Reconstruimos la SUHI diurna de treinta ciudades peruanas entre 1985 y 2025 con Landsat en una rejilla de 30 m, como diferencia de medianas entre dominios urbano y forestal delimitados anualmente con MapBiomas Perú colección 4 dentro de una geometría fija; retuvimos 1036 años-ciudad. Las medianas multianuales por ciudad van de +3,93 a +8,42 °C; las pendientes medianas de Sen son +0,43 y +0,81 °C/década en las eras L5/L7 y L8/L9, sin demostrar aceleración. El crecimiento relativo del área urbana presentó R² = 0,004 frente a la tendencia entre ciudades, sin identificar la causa de esa escasa asociación. Las pendientes urbana y forestal correlacionan entre ciudades (r = 0,918 y 0,864); las medianas forestales son positivas. Un modelo con corte en 2013 estima un cambio de nivel forestal mediano de +0,93 °C, sin identificar su causa. En dieciocho ciudades, los productos diurnos Landsat y MODIS presentan medianas de +5,12 y +2,29 °C, pero difieren también en periodo, máscaras y agregación, sin aislar resolución. La brecha anual emparejada entre percentil 95 y mediana urbana alcanza 4,09 °C en la ciudad mediana y 9,45 °C en Iquitos. ECOSTRESS presenta una mediana nocturna de +0,24 °C, con pocas noches y sin coincidencia temporal diurna. La SUHI debe acompañarse de sus dos términos y sus soportes.

Motivo: No existe un análisis común de importancia que justifique «depende más» ni atribución que sostenga «La razón es». Se mantiene el eje de ENFOQUE§3, acotado a evidencia. Se distinguen las muestras y se retira el 5 % no homologado del resumen. Se ajusta además al máximo de 250 palabras de las directrices RAET vigentes: https://polipapers.upv.es/index.php/raet/Guidelines .

### 006. Abstract equivalente al resumen revisado

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 33. Línea final: 33.

Texto anterior literal:

> What the surface urban heat island (SUHI) of an Amazonian city measures depends more on the surface and the scale against which it is measured than on the growth of the city. Daytime SUHI was reconstructed for thirty Peruvian Amazon cities between 1985 and 2025 using Landsat at 30 m and MODIS at 1 km as a scale contrast, defined as the difference of medians between the impervious domain and the forest reference, both from MapBiomas Peru Collection 4 resolved annually within a fixed geometric domain; screening retained 1,036 city-year observations. Multiannual median SUHI ranges from +3.93 to +8.42 °C and median Sen slopes are +0.43 and +0.81 °C per decade in the L5/L7 and L8/L9 eras, their difference not demonstrating acceleration. Relative urban-area growth yielded R² = 0.004 against SUHI trend across cities. The reason is that the forest reference also warms: its slopes are coupled to the urban ones in each era (r = 0.918 and 0.864), so the indicator measures contrast rather than warming, and a model with a 2013 cut estimates a median forest level change of +0.93 °C whose cause the design does not identify. Scale alters magnitude before sign: +5.12 °C at 30 m against +2.29 °C at 1 km in the eighteen cities that resolve both. The intraurban warm tail exceeds the median by 4.09 °C in the typical city and 9.45 °C in Iquitos. At night, with ECOSTRESS at 70 m, median SUHI is +0.24 °C, five per cent of the daytime value, and barely proportional to it across cities (r = +0.27). SUHI should be interpreted as a contrast between surfaces, accompanied by both terms and their spatial and temporal support.

Sustitución aplicada:

> Interpreting Amazonian surface urban heat island (SUHI) requires characterizing the forest reference and observational support, alongside urban growth. We reconstructed daytime SUHI for thirty Peruvian cities during 1985–2025 using Landsat on a 30 m grid, as the difference in median temperatures between urban and forest domains delineated annually with MapBiomas Peru Collection 4 within a fixed geometry; screening retained 1,036 city-year observations. City-level multiannual medians range from +3.93 to +8.42 °C; median Sen slopes are +0.43 and +0.81 °C per decade in the L5/L7 and L8/L9 eras, without demonstrating acceleration. Relative urban-area growth yielded R² = 0.004 against SUHI trend across cities, without identifying the cause of this weak association. Urban and forest slopes correlate across cities (r = 0.918 and 0.864); median forest slopes are positive. A model with a 2013 cut estimates a median forest level change of +0.93 °C, without identifying its cause. Across eighteen cities, daytime Landsat and MODIS products have medians of +5.12 and +2.29 °C, but also differ in period, masks and aggregation, without isolating resolution. The paired annual gap between urban 95th percentile and median reaches 4.09 °C for the median city and 9.45 °C for Iquitos. ECOSTRESS yields a nighttime median of +0.24 °C, based on few nights and without temporal matching to daytime observations. SUHI should be accompanied by both terms and their observational support.

Motivo: Mismas afirmaciones, cifras y cautelas que en castellano; se eliminan también «depends more» y «The reason is». Se aplica el mismo máximo de 250 palabras y se comprueba equivalencia con el resumen.

### 007. Qué representa el ruido y dónde se define

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 72. Línea final: 72.

Texto anterior literal:

> La interpretación de una tendencia del orden de medio grado por década frente a un ruido interanual que en Landsat medimos en 1,14 °C (2.1) requiere declarar el soporte temporal y la sensibilidad a posibles discontinuidades instrumentales. Las comparaciones entre sensores

Sustitución aplicada:

> La interpretación de una tendencia del orden de medio grado por década frente a una desviación típica de diferencias interanuales de 1,14 °C en Landsat (2.4) requiere declarar el soporte temporal y la sensibilidad a posibles discontinuidades instrumentales. Las comparaciones entre sensores

Motivo: build_ruido_landsat_modis.py calcula sd de diferencias entre años consecutivos; no error anual independiente. La remisión correcta es 2.4.

### 008. Referencia, persistencia y estabilidad no equivalen

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 79–93. Línea final: 79.

Texto anterior literal:

> La sensibilidad más próxima a la que aquí se examina es la del denominador. Liu,
> Z. et al. (2024) comparan doce definiciones de lo urbano y lo rural sobre ciento
> tres ciudades áridas y miden entre métodos una diferencia media de 1,41 °C de día
> y 1,09 °C de noche, con inversión del signo del indicador en cerca de la mitad de
> las ciudades durante el día. Liu, H. et al. (2023) contrastan siete
> delimitaciones de referencia no urbana sobre doscientas ochenta y una ciudades
> chinas, en verano y de día: la elección altera el valor del indicador en el 74 %
> de ellas y la naturaleza misma de la isla —de calor o de frío— en el 8 %, y
> afecta la magnitud de las tendencias significativas en el 41 % de las ciudades y
> su dirección en el 21 %; su recomendación es emplear referencias no urbanas
> estables. Esos trabajos varían la geografía
> entera de la referencia. La pregunta de este trabajo es más estrecha y no está
> respondida por ellos: cuánto depende el indicador de la composición de una
> referencia cuya geografía permanece fija, que es el caso de un bosque de contorno
> estable cuya clase cambia año a año.

Sustitución aplicada:

> La sensibilidad más próxima a la que aquí se examina es la de la superficie de referencia. Liu, Z. et al. (2024) comparan doce definiciones de lo urbano y lo rural sobre ciento tres ciudades áridas y miden entre métodos una diferencia media de 1,41 °C de día y 1,09 °C de noche, con inversión del signo del indicador en cerca de la mitad de las ciudades durante el día. Liu, H. et al. (2023) contrastan siete delimitaciones de referencia no urbana sobre doscientas ochenta y una ciudades chinas, en verano y de día: la elección altera significativamente el valor del indicador en el 74 % y su naturaleza —isla de calor o de frío— en el 8 %, y afecta la magnitud y la dirección de las tendencias estadísticamente significativas en el 41 % y el 21 % de las ciudades, respectivamente; recomiendan referencias no urbanas estables. Aquí examinamos una cuestión complementaria: cómo cambian niveles y tendencias al restringir la referencia a píxeles de cobertura forestal persistente dentro del entorno de estudio. La geometría constante y la persistencia de clase no garantizan estabilidad térmica.

Motivo: La SUHI resta una referencia, no tiene denominador. La sensibilidad tampoco mantiene todos los años. Las cifras de Liu H están respaldadas por [su artículo](https://www.sciencedirect.com/science/article/pii/S0034425723002869/pdf); las de Liu Z por [la ficha de PNNL](https://www.pnnl.gov/publications/identification-surface-urban-heat-versus-cool-islands-arid-cities-depends-choice-urban).

### 009. Tres diagnósticos con distinto alcance

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 95–98. Línea final: 81.

Texto anterior literal:

> Sostenemos, a partir de tres casos, que definir la unidad de análisis no es un
> preámbulo metodológico sino una condición de validez. Examinamos la transición
> instrumental y la aplicación de dos reglas de procesamiento, cuyos efectos deben
> distinguirse de la señal física.

Sustitución aplicada:

> Examinamos tres diagnósticos para precisar la unidad de análisis: un posible cambio de nivel coincidente con una transición instrumental y dos reglas de procesamiento. La coincidencia temporal, la corrección del procedimiento y la identificación de una señal física requieren evidencias distintas.

Motivo: Un corte de regresión no identifica un artefacto instrumental; solo dos diagnósticos son reglas de implementación.

### 010. Concordancia del tamaño muestral

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 109. Línea final: 92.

Texto anterior literal:

> Geográfico Nacional. De ese universo, treinta disponen de observaciones anuales utilizables dentro de 1985–2025 y constituyen la muestra analizada, con entre 9 y 41 años válidos por ciudad y 1036 años-ciudad en total, repartidas en cuatro subregiones: llanura amazónica (Iquitos,

Sustitución aplicada:

> Geográfico Nacional. De ese universo, treinta disponen de observaciones anuales utilizables dentro de 1985–2025 y constituyen la muestra analizada, con entre 9 y 41 años válidos por ciudad y 1036 años-ciudad en total, distribuidas en cuatro subregiones: llanura amazónica (Iquitos,

Motivo: Las distribuidas son las treinta ciudades, no los años-ciudad. El total 1036 se ha recalculado.

### 011. Umbral forestal como decisión operativa

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 120–127. Línea final: 103.

Texto anterior literal:

> forestal de referencia es de 661 a 1248 píxeles de 30 m, y en 30 de sus 37 años
> útiles queda por debajo del mínimo de 1000 píxeles —90 hectáreas— exigido para
> estimar una mediana zonal; es la única del universo que lo incumple en algún año,
> y la siguiente más pequeña tiene entre 1858 y 2771. Restringirla a sus siete años
> admisibles la dejaría por debajo del mínimo de ocho años con que se estiman las
> tendencias. Mantenerla habría supuesto reportar en la misma tabla una mediana
> calculada sobre menos de un kilómetro cuadrado junto a ciudades con cientos de
> miles de píxeles, por lo que la excluimos de todo análisis, tabla y figura.

Sustitución aplicada:

> forestal de referencia es de 661 a 1248 píxeles de 30 m, y en 30 de sus 37 años útiles queda por debajo del umbral operativo de 1000 píxeles —90 hectáreas— adoptado para este estudio. Según el diagnóstico de soporte, es la única localidad que incumple ese criterio en algún año, y la siguiente referencia más pequeña tiene entre 1858 y 2771 píxeles. Restringir Quillabamba a sus siete años admisibles la dejaría por debajo del mínimo operativo de ocho para estimar tendencias. Por ello la excluimos de los análisis, tablas y figuras. Estos umbrales uniforman el soporte cartográfico, pero no garantizan precisión ni independencia entre píxeles.

Motivo: 1000 píxeles no son un requisito estadístico universal de la mediana. La serie excluida y bosque_ref_anual.json no se adjuntan: sus conteos quedan como diagnóstico declarado, pendiente de verificación.

### 012. Separar niveles multisensor de variación interanual

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 129–142. Línea final: 105.

Texto anterior literal:

> Un análisis de este trabajo no alcanza a las treinta, y la razón no es la
> disponibilidad del dato sino la resolución. Reconstruimos la serie térmica de MODIS a 1 km
> para las treinta y cuatro localidades procesadas, pero la SUHI a esa
> resolución exige que el dominio impermeable y el forestal conserven cada uno al
> menos cinco celdas de 1 km cubiertas en más del 50 % por su clase, y eso depende
> del tamaño de la mancha urbana y de la geometría de la referencia. Siete
> localidades —La Merced, Mazamari, Oxapampa, Pangoa, Pichanaqui, San Ramón y
> Satipo, todas de selva alta central— no conservan ninguna celda forestal y
> quedan declaradas no resolubles a 1 km; otras cinco —Aucayacu, Contamana, Lamas,
> Pichari y Villa Rica— conservan entre una y cuatro celdas en alguno de los dos
> dominios y las clasificamos como de soporte débil. Las dieciocho restantes resuelven
> ambas series a su resolución nativa y constituyen la muestra de la comparación
> pareada Landsat–MODIS de la sección 3.1 y de las estimaciones de ruido de 2.4.
> Es una restricción física del indicador a 1 km, no una laguna de descarga.

Sustitución aplicada:

> La comparación diurna multisensor alcanza a dieciocho ciudades de la muestra. Exige al menos cinco celdas de 1 km con LST válida por dominio, cada una cubierta en al menos el 50 % por su clase. Siete ciudades —La Merced, Mazamari, Oxapampa, Pangoa, Pichanaqui, San Ramón y Satipo— no conservan ninguna celda forestal con ese criterio; otras cinco —Aucayacu, Contamana, Lamas, Pichari y Villa Rica— conservan entre una y cuatro celdas en alguno de los dominios. Las dieciocho restantes constituyen la muestra del contraste de niveles de 3.1 y 3.7. Este contraste empareja ciudades, pero no periodos, máscaras ni estadísticos temporales. La comparación de variación interanual de 2.4 utiliza, en cambio, años comunes de Landsat MapBiomas y MODIS. La falta de soporte a 1 km depende de la rejilla y las máscaras adoptadas; no demuestra ausencia física de bosque fuera de esa definición.

Motivo: Se retiran las 34 localidades de procesamiento de la descripción de la muestra. >=50 % sigue rejilla.py. Los niveles DW y el ruido MapBiomas tienen distinta procedencia.

### 013. Cinco celdas no elimina dependencia de alineamiento

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 144–150. Línea final: 107.

Texto anterior literal:

> Esa distinción tiene una consecuencia práctica que conviene declarar: el
> subconjunto de dieciocho ciudades no es una muestra aleatoria del universo, sino
> el de manchas urbanas con referencia forestal extensa a escala kilométrica, de
> modo que las cifras de ruido describen ese subconjunto y su extrapolación al
> resto es un supuesto. Adoptamos el umbral de cinco celdas porque endurecerlo a
> diez descartaba ciudades por una celda de diferencia según el alineamiento de la
> rejilla, que es un artefacto del remuestreo y no una propiedad de la ciudad.

Sustitución aplicada:

> El subconjunto de dieciocho ciudades no es una muestra aleatoria del universo: selecciona manchas y referencias que las máscaras resuelven a escala kilométrica. Sus cifras no se extrapolan a las treinta. Adoptamos cinco celdas como umbral operativo, sin una evaluación de sensibilidad completa a ese valor o al alineamiento de la rejilla. Reducir el umbral respecto de diez no elimina esa dependencia geométrica.

Motivo: La justificación original no demuestra que cinco sea estable a alineamiento ni que diez sea solo un artefacto.

### 014. Noches contabilizadas frente a ciudades con estimación

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 152–158. Línea final: 109.

Texto anterior literal:

> Calculamos la serie nocturna de la sección 3.8 y de la Tabla 8 sobre el universo
> completo. ECOSTRESS a 70 m cubre las treinta ciudades con 250 noches usables
> —mediana de siete por ciudad, entre tres y veintidós— y ASTER a 90 m rinde valor
> en veintiocho con 176 noches, mediana de cinco. Los dos sensores de 1 km no
> alcanzan esa cobertura por una razón física y no de descarga: MODIS resuelve
> dieciocho ciudades y VIIRS ocho, las que superan el umbral de celdas de 2.6.
> Ninguna cifra diurna depende de estas muestras.

Sustitución aplicada:

> Los productos nocturnos de 3.8 y la Tabla 8 cubren las treinta ciudades con ECOSTRESS a 70 m: 250 noches contabilizadas, con mediana de siete por ciudad y rango de tres a veintidós. ASTER a 90 m aporta valor en veintiocho ciudades; su inventario resumido contabiliza 176 noches sobre las treinta y 173 en las veintiocho con estimación, con mediana de cinco. La Merced registra tres noches pero carece de SUHI, y Tingo María registra cero. MODIS presenta estimación nocturna en dieciocho ciudades y VIIRS en ocho bajo sus criterios de soporte. Ninguna cifra de la serie diurna principal depende de estas muestras.

Motivo: 176 es correcto para 30 filas, pero no para las 28 ciudades con SUHI ASTER: allí suman 173. Se verifican por separado numerador y población del recuento.

### 015. La LST ejecutada es USGS Collection 2

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 169–175. Línea final: 120.

Texto anterior literal:

> Ejecutamos el procesamiento en Google Earth Engine (Gorelick et al., 2017), con
> la LST de Landsat derivada según Ermida et al. (2020). Obtuvimos las descargas dirigidas
> de ECOSTRESS (Fisher et al., 2020) y ASTER de NASA LP DAAC, y
> Sentinel-3 SLSTR L2 LST del Copernicus Data Space Ecosystem (ESA, 2026). Las
> máscaras de cobertura provienen de Dynamic World (Brown et al., 2022) para la
> década reciente y de la colección 4 de MapBiomas Perú para la serie larga
> (MapBiomas, 2026).

Sustitución aplicada:

> Ejecutamos el procesamiento en Google Earth Engine (Gorelick et al., 2017). La implementación utiliza las bandas de temperatura superficial Landsat Collection 2 Level 2, ST_B6 en L5/L7 y ST_B10 en L8/L9, convertidas a kelvin mediante DN·0,00341802 + 149,0 y después a grados Celsius. Aplicamos las máscaras de calidad y calculamos la mediana temporal por píxel de las escenas retenidas en cada año. Obtuvimos las descargas de ECOSTRESS (Fisher et al., 2020) y ASTER de NASA LP DAAC, y Sentinel-3 SLSTR L2 LST del Copernicus Data Space Ecosystem (ESA, 2026). Las máscaras provienen de Dynamic World (Brown et al., 2022) para análisis recientes y de MapBiomas Perú colección 4 para la serie principal (MapBiomas, 2026).

Motivo: suhi_gee/landsat.py::_process escala ST_B6/ST_B10; no ejecuta recuperación Ermida(2020). Se incorpora la agregación temporal por píxel, necesaria para interpretar el indicador. Verificación: [USGS](https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature). No se amplía la bibliografía cerrada.

### 016. Simetría de máscaras solo en la serie principal

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 177–178. Línea final: 122.

Texto anterior literal:

> Los dos términos de la ecuación (1) proceden del mismo producto y del mismo
> año, y esa simetría es deliberada. El término urbano corresponde a la clase 24 de MapBiomas colección 4, infraestructura urbana, resuelta año a año en una rejilla de 30 m y utilizada aquí como aproximación a la superficie impermeable, y el término forestal comprende las clases 3 y 6 de esa misma colección, tierra firme e inundable, en el año que se está midiendo. Fijamos la geometría del dominio de

Sustitución aplicada:

> En la serie principal Landsat–MapBiomas, los dos términos de la ecuación (1) proceden del mismo producto de cobertura y año. El dominio urbano corresponde a la clase 24, infraestructura urbana, utilizada como aproximación a superficie impermeable en una rejilla de 30 m; el forestal comprende las clases 3 y 6, tierra firme e inundable. Esta simetría no se extiende automáticamente a los productos multisensor de 3.7 y 3.8, cuyas máscaras y periodos difieren. Fijamos la geometría del dominio de

Motivo: Los guiones nocturnos y rejilla.py no usan las máscaras anuales MapBiomas principales. Se evita extender la homogeneidad a todo el artículo.

### 017. Rejillas y agrupaciones de presentación

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 187–189. Línea final: 131.

Texto anterior literal:

> Empleamos seis sensores térmicos que, en conjunto, cubren cuatro ventanas
> horarias y dos clases de resolución (Tabla 1). Mantenemos la serie de Sentinel-3
> paralela: no la fusionamos con ASTER ni con MODIS en ningún punto del análisis.

Sustitución aplicada:

> Empleamos seis sensores térmicos en cuatro ventanas horarias y rejillas de 30 m a 1 km (Tabla 1), agrupadas en finas y kilométricas para describir los productos. Mantenemos Sentinel-3 como serie paralela, sin fusionarla con ASTER ni MODIS.

Motivo: Dos grupos de presentación no equivalen a dos resoluciones nativas.

### 018. Dominio urbano fijo: remisión correcta

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 195. Línea final: 137.

Texto anterior literal:

> La referencia comprende los píxeles clasificados como bosque en el año t dentro del dominio geométrico definido en 2.2. El dominio urbano también corresponde al año t y acompaña a la expansión de la clase cartografiada. Ambos términos combinan variación térmica y posibles cambios de composición espacial. El contraste con un dominio urbano fijo responde a una pregunta distinta de la evolución de la ciudad delimitada cada año y no lo reportamos (3.8).

Sustitución aplicada:

> La referencia de la serie principal comprende los píxeles clasificados como bosque en el año t dentro del dominio geométrico de 2.2. El dominio urbano también corresponde al año t. Ambos términos combinan variación térmica y cambios de composición espacial. El contraste entre dominios urbanos fijo y anual responde a preguntas distintas y no se evalúa en la serie principal (3.9).

Motivo: La ausencia de esta sensibilidad se explica en 3.9, no 3.8. El cociente nocturno sí contiene un dominio fijo auxiliar; se acota la ausencia a la serie principal.

### 019. Fronteras UTFVI efectivamente implementadas

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 204–207. Línea final: 146.

Texto anterior literal:

> sus seis clases tal como las fija su Tabla 1 (≤ 0; 0–0,005; 0,005–0,010;
> 0,010–0,015; 0,015–0,020; ≥ 0,020). El índice se calcula sobre el área completa,
> que es la referencia que define esa fuente, y lo tabulamos restringido al dominio
> impermeable. La unidad no es indiferente: al ser un cociente de temperaturas, el

Sustitución aplicada:

> sus seis clases, implementadas como intervalos [límite inferior, límite superior): < 0; [0; 0,005); [0,005; 0,010); [0,010; 0,015); [0,015; 0,020); y ≥ 0,020. La asignación exacta del cero a la segunda clase sigue el código y no altera la suma de clases 1 a 3. El índice usa la media de los píxeles válidos del área completa y se resume sobre los píxeles urbanos. La unidad no es indiferente: al ser un cociente de temperaturas, el

Motivo: La fuente escribe<=0, mientras config.py/suhi.py usa>=lo y<hi: cero cae en clase 2. Se declara esa convención sin afirmar igualdad literal de fronteras. Fórmula, media del área y kelvin están respaldados por [Zhang, ecuación 11 y Tabla 1](https://www.ygxb.ac.cn/en/article/doi/10.11834/jrs.200605117/).

### 020. El cambio de media modifica toda la expresión

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 211–215. Línea final: 150.

Texto anterior literal:

> trasladables entre ambas convenciones. Calculamos además una segunda variante en
> que la media de referencia se restringe al dominio impermeable, siguiendo a
> Sakretz et al. (2026) y a Sobrino e Irakulis (2020), sobre los mismos píxeles y
> los mismos años, de manera que entre ambas solo cambia el denominador; la
> comparamos en 3.6.

Sustitución aplicada:

> trasladables entre ambas convenciones. Calculamos además una variante con la media restringida al dominio impermeable, siguiendo a Sakretz et al. (2026) y Sobrino e Irakulis (2020), sobre los mismos píxeles y años en ambas variantes. Sustituir T_media modifica tanto el centrado del numerador como el denominador; comparamos sus fracciones en 3.6.

Motivo: En(T-M)/M no cambia solo el denominador: cambia tambiénT-M. La igualdad de años entre variantes del CSV no implica igualdad con la selección de la serie principal.

### 021. Variación interanual no equivale a error anual

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 221–230. Línea final: 156.

Texto anterior literal:

> El tramo de agregación no se deriva aquí de un criterio de detectabilidad. Una
> longitud mínima de bloque exigiría fijar un nivel de significación y una potencia
> y estimar el ruido sobre la misma muestra en que se aplica, y lo que el producto
> de ruido ofrece son estimaciones de σ para las dieciocho ciudades que resuelven
> las dos escalas (1,14 °C en Landsat y 0,30 °C en MODIS, 2.1), no para las treinta
> en que se estiman las tendencias. Cualquier umbral obtenido igualando ruido y
> señal acumulada describiría una relación señal/ruido de uno sobre ese
> subconjunto, no una longitud detectable, y además no se traslada de medias a
> medianas. Por ello empleamos la década solo como escala de presentación y basamos la
> inferencia en los años válidos de cada ciudad, sin un mínimo derivado.

Sustitución aplicada:

> El tramo de agregación no se deriva de un criterio de detectabilidad. El producto de variación interanual calcula la desviación típica de diferencias entre años de calendario consecutivos, sobre años comunes de dieciocho ciudades hasta 2021: 1,14 °C en Landsat y 0,30 °C en MODIS. Combina variación física y de muestreo y no estima por sí solo el error anual ni la incertidumbre de una pendiente. Una longitud mínima detectable exigiría fijar significación y potencia y modelar dependencia temporal, huecos y estimador. Empleamos la década como escala de presentación y los años válidos para la inferencia, sin un mínimo derivado de ese cociente de señal y variación.

Motivo: build_ruido_landsat_modis.py::ruido calcula sd(diff),ddof=1,pares de calendario. No separa variación física ni divide por raíz 2. Se mantiene retirada la longitud mínima como resultado.

### 022. Comparaciones necesitan más que hora y rejilla

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 234–241. Línea final: 160.

Texto anterior literal:

> Definida la unidad de cada serie, la comparación es directa solo si los tres ejes
> coinciden (Tabla 2). Dos reglas requieren énfasis por ser las que se incumplen
> con más frecuencia. Primera: dos resoluciones distintas no se corroboran
> mutuamente. El valor grueso no valida el fino, porque mide otra magnitud —la
> SUHI diurna mediana es +5,12 °C a 30 m y +2,29 °C a 1 km sobre las dieciocho
> ciudades que resuelven ambas series—. Segunda: el desfase horario se mide,
> no se supone; entre V1 y V2 a 1 km varía de +1,6 °C en Iquitos a −0,9 °C en
> Tocache, de modo que no admite corrección por una constante.

Sustitución aplicada:

> La comparación directa requiere compatibilidad de hora, resolución, periodo, máscaras, agregación y calidad (Tabla 2). Un producto grueso no valida por sí solo el fino. Los valores +5,12 °C a 30 m y +2,29 °C a 1 km de dieciocho ciudades proceden de resúmenes distintos y no aíslan resolución. Tampoco una diferencia entre ventanas identifica un efecto horario si cambian años, superficies o recuperación de LST. El desfase debe describirse con su soporte, sin aplicar una constante universal.

Motivo: MODIS mezcla Terra/Aqua y el contraste con Landsat cambia periodos y máscaras. El rango+1,6/-0,9 no es un efecto horario aislado comprobable con un producto pareado del paquete; queda pendiente su recálculo.

### 023. Convergencia nocturna con su muestra

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 243–249. Línea final: 162.

Texto anterior literal:

> En el contraste entre noche temprana y noche profunda, las medianas de los cuatro
> sensores nocturnos abarcan 0,19 °C (+0,44 a +0,63 °C) sobre las siete ciudades
> que los resuelven todos, pese a sus diferencias de hora y resolución. Esa
> proximidad es de las medianas y no de las ciudades: en las veintiocho que tienen
> ECOSTRESS y ASTER a la vez, la discrepancia mediana entre ambos es de 0,36 °C y
> llega a 1,10 °C, del mismo orden que la señal que miden. La convergencia agregada
> es descriptiva y no demuestra equivalencia entre sensores.

Sustitución aplicada:

> En las siete ciudades con valor nocturno de los cuatro sensores, las medianas son +0,46 °C en ECOSTRESS, +0,44 °C en ASTER, +0,55 °C en MODIS y +0,63 °C en VIIRS: el rango es 0,19 °C. En las veintiocho con ECOSTRESS y ASTER, la mediana de discrepancias absolutas es aproximadamente 0,36 °C y el máximo 1,10 °C. Las diferencias combinan hora, periodo, máscara, resolución y procesamiento; la proximidad agregada no demuestra equivalencia ni ausencia de sesgo común.

Motivo: Los cuatro niveles se reproducen desde el CSV. La mediana absoluta es 0,365 sobre valores ya redondeados; se evita falsa precisión. Acuerdo entre medianas no demuestra exactitud.

### 024. Soporte térmico y equivalencia de vías de agregación

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 255–259. Línea final: 168.

Texto anterior literal:

> mínima de la celda). Adoptamos la fracción, con umbral del 50 % tanto para el
> dominio impermeable como para la referencia forestal. Declaramos no resoluble un dominio que no conserva ninguna celda de 1 km con la fracción requerida y clasificamos como de soporte débil los dominios con entre 1 y 4 celdas, por debajo del mínimo de cinco que exigimos para estimar una mediana zonal a esta resolución. Implementamos el criterio por dos vías equivalentes y documentadas
> —local, sobre los compuestos descargados, y del lado del servidor en Earth
> Engine mediante `reduceResolution`— para que el resultado sea reproducible en
> cualquiera de las dos plataformas.

Sustitución aplicada:

> mínima de la celda). Adoptamos al menos el 50 % en ambos dominios. Un dominio sin celdas que lo cumplan es no resoluble; entre una y cuatro tiene soporte débil. La estimación requiere cinco celdas con LST válida por dominio. Implementamos la agregación local por promedio de la máscara binaria sobre la rejilla de destino y mantenemos una vía Earth Engine con reduceResolution. Su equivalencia numérica exige comprobar rejilla, proyección, ponderación y bordes sobre los mismos insumos.

Motivo: Se distingue número de celdas de máscara y número con LST válida. Las dos vías existen, pero el paquete no demuestra su equivalencia numérica.

### 025. Explicitar selección dependiente de la respuesta

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 263–266. Línea final: 172.

Texto anterior literal:

> Al control de calidad físico habitual (máscaras de nube, umbrales de LST por
> bioma ajustados por altitud, mínimos de píxeles y de escenas) añadimos un
> control que este trabajo propone elevar a práctica explícita: para cada regla
> declarada en el protocolo, la prueba de que existe el código que la ejecuta. La sección 3.5 distingue los efectos de dos reglas de procesamiento de la exploración estadística de un posible cambio de nivel en 2013.

Sustitución aplicada:

> Además de máscaras de nube y calidad térmica, filtramos escenas por temperatura y contraste espacial, y años por escenas y cobertura. La serie principal exige al menos tres escenas; clasifica como publicable una cobertura mínima del 90 % en ambos dominios y como valido una del 60 %. El control físico descarta también SUHI ≤ 0 °C o temperatura forestal inferior al umbral de su ciudad. Por depender de la respuesta y su referencia, este filtro requiere una sensibilidad específica (4.4). Verificamos qué reglas están implementadas y distinguimos en 3.5 los efectos de procesamiento de la exploración del cambio de nivel de 2013.

Motivo: report.py::quality_flag y config.py fijan esos mínimos y descartan por signo. La positividad retenida no es evidencia independiente del cribado.

### 026. Título metodológico sin atribución instrumental

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 268. Línea final: 174.

Texto anterior literal:

> ### 2.8. Detección de discontinuidades instrumentales

Sustitución aplicada:

> ### 2.8. Exploración de cambios de nivel

Motivo: La ecuación 2 no identifica un salto instrumental; el título adelantaba una atribución negada en el método.

### 027. Retirar potencia del diez por ciento no documentada

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 292–301. Línea final: 198.

Texto anterior literal:

> La Tabla 1 resume, por sensor, la ventana horaria nominal, la rejilla de representación, la cadencia y la forma de agregación. Las intervenciones ensayadas sobre la composición del compuesto no mostraron una reducción de ruido superior al umbral reportado para este diseño; ello no demuestra insensibilidad general a la selección de escenas o píxeles. Ocho intervenciones distintas
> sobre la composición del compuesto —selección de escenas, criterios de nube,
> ventanas de meses, mínimos de píxeles— no redujeron el ruido por encima del
> ~10 % detectable con este diseño. El paso de 30 m a 1 km, en cambio, reduce el
> nivel a menos de la mitad: sobre las dieciocho ciudades que resuelven ambas
> escalas, la SUHI diurna mediana es +5,12 °C a 30 m y +2,29 °C a 1 km. Siete
> ciudades no conservan ninguna celda de 1 km mayoritariamente forestal, de modo
> que a esa resolución carecen de referencia natural (2.1). Calculamos las cifras de ruido de
> este apartado sobre esas mismas dieciocho ciudades, que es la
> condición que impone el carácter pareado de la comparación.

Sustitución aplicada:

> La Tabla 1 resume ventana horaria, rejilla, cadencia y agregación de cada sensor. Los ensayos de selección de escenas, nube, meses y mínimos de píxeles no aportan aquí una estimación de potencia que permita declarar un umbral detectable del 10 %. El contraste de niveles en dieciocho ciudades produce medianas de +5,12 °C en Landsat y +2,29 °C en MODIS bajo las diferencias de periodo, máscaras y agregación de 2.5. Siete ciudades carecen de celdas mayoritariamente forestales con las máscaras empleadas a 1 km. La comparación de variación interanual utiliza las mismas ciudades, pero años comunes de MapBiomas y MODIS: sus niveles no son intercambiables con los del resumen multisensor.

Motivo: No se adjuntan resultados ni cálculo de potencia para ocho intervenciones o~10 % detectable. Se separan las dos comparaciones que el texto confundía.

### 028. Ensayos sin evidencia de ausencia de efecto

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 303. Línea final: 200.

Texto anterior literal:

> Los ensayos reportados no identificaron una reducción adicional de la varianza por las intervenciones consideradas. La cadencia de adquisición y la resolución condicionan el muestreo, pero estos ensayos no agotan las posibles decisiones de diseño.

Sustitución aplicada:

> Los ensayos de composición no agotan las decisiones de diseño posibles ni permiten separar varianza física y de muestreo.

Motivo: Sin resultados e incertidumbres no se puede afirmar un efecto nulo sobre la varianza.

### 029. El muestreo es una hipótesis, no una explicación identificada

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 305–318. Línea final: 202.

Texto anterior literal:

> El cociente entre el ruido interanual de las dos series es del orden que predice
> el muestreo puro, pero el contraste no admite una lectura más fina. Landsat
> aporta una mediana de 10,5 observaciones por año y MODIS 129,8; si el ruido
> fuese únicamente error de muestreo, el cociente de los ruidos debería ser
> √(129,8/10,5) = 3,52, y el cociente de las medianas observadas es 3,87, un 10 %
> por encima. Esa comparación de medianas, sin embargo, oculta la dispersión que
> importa: calculada ciudad por ciudad, la desviación respecto de la predicción va
> de −67 % en Juanjuí a +68 % en Nueva Cajamarca, con mediana de +19 % y signo
> positivo en once de las dieciocho ciudades. El acuerdo entre dos medianas tomadas por separado no
> constituye por tanto evidencia de que el error de muestreo agote el ruido
> interanual; lo que el contraste establece es el orden de magnitud, y no permite
> descartar una contribución de variabilidad física o de composición del compuesto
> por encima del muestreo. La magnitud de esa contribución queda sin acotar con
> este registro.

Sustitución aplicada:

> El cociente agregado de desviaciones interanuales es compatible en orden de magnitud con una diferencia de frecuencia de observación. Con medianas reportadas de 10,5 observaciones por año en Landsat y 129,8 en MODIS, un modelo ideal de observaciones independientes con igual variabilidad y estimador daría √(129,8/10,5) = 3,52; la razón de desviaciones agregadas reportadas es 3,87. Esos supuestos no se cumplen necesariamente: cambian resolución, composición temporal y máscaras, y las observaciones pueden estar correlacionadas. La coincidencia aproximada de razones agregadas no identifica error de muestreo puro ni acota su contribución frente a la variación física.

Motivo: Se retiran extremos por ciudad(-67,+68,+19 %,11/18) no verificables sin ruido_landsat_modis.csv. Las cifras agregadas se conservan como reportadas, no como validación de error puro; quedan pendientes sus insumos.

### 030. El rango corresponde a años retenidos

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 322–326. Línea final: 206.

Texto anterior literal:

> La SUHI diurna multianual (1985–2025) va de +3,93 °C en Lamas a +8,42 °C en
> Pucallpa en las treinta ciudades amazónicas (Tabla 3). El rango se solapa
> con el que dan localidades de otros biomas, de modo que la magnitud del contraste
> no identifica por sí sola un régimen amazónico: por eso delimitamos el universo
> por criterio geográfico y no por el valor del indicador.

Sustitución aplicada:

> Las medianas multianuales por ciudad sobre los años retenidos de 1985–2025 van de +3,93 °C en Lamas a +8,42 °C en Pucallpa (Tabla 3). Describen la muestra y el filtro adoptados; la magnitud por sí sola no define un régimen amazónico. Delimitamos la muestra por criterio geográfico.

Motivo: Se retira la comparación empírica con localidades de otros biomas excluidas de toda fila de contraste y se hace visible el filtro de signo.

### 031. Resultados: distinguir Tabla 6 de Figura 2

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 330–334. Línea final: 210.

Texto anterior literal:

> La descomposición por era instrumental está en la Tabla 6 y la Figura 2 la
> presenta ciudad por ciudad. La tendencia de la SUHI es positiva en las dos eras
> —+0,43 y +0,81 °C/década, con pendiente positiva en 26 y 28 de las veintinueve y
> treinta ciudades de cada era— medida con sensores distintos sobre periodos
> distintos. La segunda era comprende solo 13 años, por lo que su pendiente puede ser sensible a pocos años y al muestreo disponible. El predominio de pendientes positivas en ambas eras no demuestra igualdad de tasas, aceleración ni replicación independiente. Las reportamos por separado ante la sensibilidad a un posible cambio de nivel en 2013 (3.5).

Sustitución aplicada:

> La Tabla 6 resume las pendientes por era instrumental, y la Figura 2 presenta las de ambas temperaturas por ciudad. La pendiente mediana de SUHI es positiva en las dos eras —+0,43 y +0,81 °C/década, con signo positivo en veintiséis de veintinueve y veintiocho de treinta ciudades—, medidas con sensores distintos sobre periodos distintos. La segunda era comprende solo 13 años y puede ser sensible a pocos años y al muestreo. Ese predominio no demuestra igualdad de tasas, aceleración ni replicación independiente. Reportamos las eras por separado ante la sensibilidad al cambio de nivel de 2013 (3.5).

Motivo: Se evita atribuir a Figura 2 una tercera serie que no dibuja; se mantienen recuentos y cautela sobre la segunda era.

### 032. El panel usa DW reciente y carece de matriz en el paquete

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 347–354. Línea final: 223.

Texto anterior literal:

> Un modelo de panel de área impermeable y temperatura del bosque sobre las 269
> observaciones ciudad-año de las treinta ciudades alcanza R² = 0,115, con
> coeficientes estandarizados de 0,112 para el área impermeable y 0,277 para el
> término forestal. Las correlaciones de Spearman sobre el panel son del mismo
> orden: ρ = 0,279 con el área y ρ = 0,311 con la temperatura del bosque, ambas con p < 10⁻⁴ bajo el contraste reportado; su interpretación requiere considerar la dependencia temporal y entre ciudades. Por ciudad
> el signo no es consistente: la correlación entre SUHI y área impermeable va de
> ρ = −0,45 en San Ramón a ρ = +0,86 en Segunda Jerusalén, y es significativa al
> 5 % en cuatro de las treinta.

Sustitución aplicada:

> Un análisis auxiliar de la serie Dynamic World reciente (2016–2025), con anomalías respecto de la media de cada ciudad y estandarización global, reporta 269 observaciones de treinta ciudades, R² = 0,115 y coeficientes de 0,112 para área y 0,277 para temperatura forestal. Reporta ρ = 0,279 y 0,311, respectivamente, y correlaciones por ciudad entre SUHI y área de −0,45 a +0,86, nominalmente significativas en cuatro ciudades. No utiliza los 1036 registros de la serie principal MapBiomas; su matriz y salida por ciudad deben acompañar a esas cifras para permitir verificarlas.

Motivo: build_drivers.py lee resumen_anual_dw.csv y áreas de máscaras anuales, elimina medias por ciudad y estandariza globalmente. Faltan matriz y drivers_stats.json: n,betas y p no se han recalculado. Se retiran p<10^-4 como evidencia reproducida.

### 033. Diferencia anual sin identidad de pendientes Sen

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 364–370. Línea final: 233.

Texto anterior literal:

> La SUHI es, por tanto, el residuo diferencial de dos señales grandes y
> correlacionadas, y no la diferencia entre una ciudad que se calienta y un bosque
> que no. El caso extremo es Tingo María, cuya SUHI desciende sobre la serie
> completa (−0,20 °C/década) mientras ambas superficies se calientan, porque su
> bosque de referencia lo hace más deprisa que su superficie impermeable. La
> interpretación del indicador de forma aislada conduciría a concluir que la ciudad
> mejora. El signo de la tendencia de la diferencia anual describe el cambio del contraste y no basta para evaluar el estado de la ciudad.

Sustitución aplicada:

> La SUHI es la diferencia anual entre las dos medianas zonales y su tendencia se estima sobre esa diferencia, sin imponer una identidad entre las tres pendientes de Sen. En Tingo María la pendiente de SUHI de la serie completa es −0,20 °C/década, mientras ambas pendientes térmicas son positivas y la forestal mayor. Esa coexistencia ilustra que un descenso del contraste no equivale a enfriamiento urbano ni permite evaluar por sí solo el estado de la ciudad.

Motivo: La coexistencia se verifica; el «porque» original sugiere causalidad o aditividad de pendientes Sen que no está identificada.

### 034. Recortar Terra no equivale a corregir ambos sensores

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 392–399. Línea final: 255.

Texto anterior literal:

> El segundo diagnóstico se refiere a la deriva orbital de Terra y afecta a sus dos sensores. Terra realizó su última
> maniobra de mantenimiento de hora local el 27 de febrero de 2020 y desde entonces
> su cruce deriva hacia horas más tempranas, con salida de la constelación en 2022
> (NASA, 2026). El protocolo declaraba la deriva para MODIS, pero ASTER va a bordo
> del mismo satélite: su hora de paso nocturna pasa de las 22:38 a las 21:17, y el
> 36 % de las noches usables de su compuesto climatológico procedía de años
> derivados. Restringir la composición a la ventana de hora estable (2000–2021)
> corrige ambos productos simultáneamente.

Sustitución aplicada:

> El segundo diagnóstico se refiere a la deriva orbital de Terra, que afecta a MODIS Terra y ASTER. La última maniobra de mantenimiento de hora local fue el 27 de febrero de 2020 y el satélite salió de la constelación en 2022 (NASA, 2026). El generador ASTER limita por defecto la muestra nocturna a 2000–2021 para reducir diferencias horarias posteriores. El recorte no garantiza una hora invariable en todo el intervalo ni corrige por sí solo el compuesto MODIS, que combina Terra y Aqua y requiere comprobar horas efectivas y aportes de cada plataforma.

Motivo: NASA confirma inicio de deriva 2020:2000–2021 no es literalmente estable. Se retiran horas extremas y 36 % sin inventario. El código MODIS mezcla plataformas. [NASA](https://modis.gsfc.nasa.gov/news/individual.php?news_id=100378).

### 035. El efecto del criterio de máscara no tiene signo universal

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 401–411. Línea final: 257.

Texto anterior literal:

> El tercer diagnóstico examina la agregación por presencia frente a la fracción de área. El criterio
> declarado para llevar máscaras de 30 m a la rejilla de 1 km era la fracción de
> área cubierta; el código ejecutaba presencia, de modo que basta un píxel de 30 m
> para dar por forestal una celda de 1 km. En la comparación reportada, el cambio agregado tiene una dirección definida: al exigir fracción, la SUHI diurna mediana de MODIS descendió de
> 3,16 a 2,48 °C, porque el nivel estaba inflado por una referencia que incluía
> celdas no forestales. Esa comparación se midió sobre la muestra disponible cuando
> se corrigió la regla, anterior a la incorporación de las últimas ciudades, y por
> tanto no es pareada con el contraste de escala de 3.1; lo que establece es el
> signo y el orden de magnitud del sesgo, no su valor en el universo actual. El sesgo es mayor donde la referencia es un mosaico y menor
> donde el bosque es continuo, que es también el orden en que las ciudades pierden
> celdas resolubles a 1 km.

Sustitución aplicada:

> El tercer diagnóstico examina presencia frente a fracción de área al agregar máscaras de 30 m a 1 km. La presencia admite una celda aunque la clase solo ocupe una pequeña parte; la fracción exige el umbral declarado y cambia píxeles de ambos dominios. La implementación vigente usa fracción (2.6). Su efecto sobre SUHI depende de las temperaturas de las celdas urbanas y forestales que entran o salen y no tiene signo universal. Cuantificarlo en esta muestra exige recalcular ambos criterios con iguales años, máscaras y ciudades.

Motivo: Se retira 3,16->2,48, comparación histórica sin insumos y con otra muestra. El efecto no se atribuye exclusivamente al bosque, pues cambian ambos dominios.

### 036. UTFVI: cifras verificadas y argumento corregido

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 417–428. Línea final: 263.

Texto anterior literal:

> Agregamos la clasificación UTFVI aplicada al mismo dominio como fracción
> conjunta: para cada año sumamos la superficie urbana en las clases 1 a 3 sobre
> el mismo denominador —las seis clases son exhaustivas— y solo después tomamos la
> mediana entre años, porque la suma de las medianas de cada clase no equivale a
> la mediana de su suma. Así calculada, la fracción no degradada va del 0,1 %
> en San Ramón al 38,8 % en Rioja, y queda por debajo del 10 % en trece de
> las treinta ciudades. El índice, su referencia térmica y sus umbrales proceden de Zhang et al. (2006) y los aplicamos sin alterarlos, de modo que la clasificación sí es la de esa fuente. Lo que no se traslada con ella es su contexto: las clases se fijaron sobre áreas urbanas templadas, mientras que aquí el área de estudio tiene un fondo forestal muy frío que rebaja la media de referencia. Medimos cuánto pesa esa diferencia con la variante de 2.3, que restringe la media al dominio impermeable. El cambio no corrige la saturación: la invierte. La fracción no degradada pasa de una mediana entre ciudades del 11,8 %, con desviación de 9,95 puntos, a una del 89,8 % con desviación de 3,80, y su rango se encoge de 0,1-38,8 % a 75,0-94,1 %, sin que ninguna ciudad quede ya por debajo del 10 %. Las dos ordenaciones apenas coinciden, con un coeficiente de rangos de 0,32. Es un efecto de construcción: al centrar el índice en la propia mancha, la mitad de sus píxeles queda por debajo de su media y cae en la clase más benigna, de modo que la variante urbana discrimina entre ciudades menos que la del área completa, no más. Ninguna de las dos aporta información nueva. La del área completa ordena las ciudades casi como el nivel de la SUHI y es insensible a la amplitud intraurbana (coeficientes de rangos −0,55 y −0,10), mientras que la urbana hace lo contrario (−0,22 y −0,88): el índice reexpresa en una escala ordinal y adimensional dos cantidades que ya reportamos en grados. Reportamos por eso los porcentajes como descripción, en la variante del área completa que es la de la fuente, sin compararlos con los de otros trabajos ni leerlos como condición ecológica, y sin que demuestren que la referencia sea la más fría posible. Hay dos cuestiones de presentación que conviene mantener. La primera es que debe publicarse la fracción no
> degradada y no la clase dominante, que no discrimina entre ciudades; sus valores
> por ciudad quedan en la Figura 6 y en los datos de reproducibilidad, y no se
> duplican como columna de la Tabla 3, porque ordenarían las ciudades casi como su
> columna de SUHI. La segunda
> es que donde la clase más desfavorable ya supera la mitad del dominio, una tendencia plana puede coexistir con cambios dentro de las clases; por sí sola no demuestra saturación ni estabilización térmica.

Sustitución aplicada:

> Agregamos el UTFVI como fracción conjunta de superficie urbana en clases 1 a 3: sumamos las fracciones de cada año y después tomamos su mediana temporal. La suma de medianas por clase no sustituye ese cálculo. En los productos publicados, la fracción va del 0,1 % en San Ramón al 38,8 % en Rioja y queda por debajo del 10 % en trece ciudades. La denominación convencional «no degradada» corresponde a esas clases y no acredita condición ecológica.
> 
> La comparación auxiliar de medias de referencia utiliza los 1179 registros ciudad-año de utfvi_urbano_multiciudad.csv, sin el filtro de años de la serie principal. Las dos variantes sí comparten entre sí píxeles y años. Con media del área completa, la fracción presenta una mediana entre ciudades del 11,8 % y una desviación típica de 9,95 puntos porcentuales; con media urbana, los valores son 89,8 % y 3,80 puntos. El rango cambia de 0,1–38,8 % a 75,0–94,1 %, y la correlación de Spearman entre variantes es 0,32. Esto describe desplazamiento y menor dispersión entre ciudades al cambiar la referencia; no demuestra por sí solo saturación ni pérdida de toda discriminación.
> 
> Centrar en la media urbana no obliga a que la mitad de los píxeles quede por debajo de ella: esa propiedad corresponde a la mediana. Sí sitúa el umbral cero en la media de la mancha y, con estos datos, desplaza una gran fracción a las clases 1 a 3. La fracción con referencia de área se asocia moderadamente con el nivel de SUHI (ρ = −0,55) y débilmente con la brecha intraurbana (−0,10); la urbana se asocia débilmente con el nivel (−0,22) y fuertemente con la brecha (−0,88). Estas asociaciones no prueban redundancia ni ausencia de información adicional. Restringidas ambas variantes a los 1036 años-ciudad de la serie principal, las asociaciones son −0,55 y −0,10 para la variante de área y −0,31 y −0,87 para la urbana.
> 
> No añadimos una columna UTFVI a la Tabla 3 porque niveles y brechas en grados permiten lectura directa y porque no hemos validado una interpretación ecológica de sus clases. La Figura 6 conserva las fracciones de área de los productos publicados. La comparación auxiliar no las sustituye: su recálculo coincide con la clasificación ráster publicada en una mediana del 99,969 % de los píxeles, con mínimo del 96,063 % en los 1128 registros con control. Una fracción estable por clases puede coexistir con cambios de temperatura dentro de ellas.

Motivo: Se reproducen 11,795/89,845325 %,sd poblacionales 9,95443/3,79675 y todos los rho citados. Pero 1179 filas no son 1036 válidas: el filtro común cambia rho urbano-nivel a-0,31079. Rho=-0,55 no es casi identidad y ninguna correlación prueba redundancia. Se corrige la falsa propiedad de la media y la concordancia ráster imperfecta. Se sostiene retirar la columna por legibilidad y falta de validación ecológica, no por información nula demostrada.

### 037. Eliminar generalización sin fuente sobre escalas

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 430. Línea final: 271.

Texto anterior literal:

> No adoptamos ninguna escala de intensidad en grados. Las que circulan en esta literatura no son comparables entre sí —sus cortes van de 3 a 6 °C según el trabajo— y las cinco clases que suelen presentarse como débil a muy fuerte son en realidad las del UTFVI, adimensionales y con los mismos umbrales de su Tabla 1, de modo que no corresponden a ningún intervalo en grados. El único ordenamiento que declaramos es relativo a esta muestra, de +3,93 °C en Lamas a +8,42 °C en Pucallpa, sin validez ecológica o sanitaria absoluta.

Sustitución aplicada:

> No adoptamos ninguna escala de intensidad en grados. Describimos niveles relativos de esta muestra, de +3,93 °C en Lamas a +8,42 °C en Pucallpa, sin validez ecológica o sanitaria absoluta ni conversión de clases UTFVI adimensionales en intervalos de grados.

Motivo: No queda el corte espurio 4 °C, pero los cortes 3–6 y «cinco clases» introducen otra generalización sin fuente y contradicen las seis clases. No se incorpora ninguna escala nueva.

### 038. La diferencia multisensor no estima dilución

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 437–442. Línea final: 278.

Texto anterior literal:

> De día el nivel del indicador depende de la escala a la que se observe. Sobre las
> dieciocho ciudades que resuelven ambas series, la SUHI mediana es +5,12 °C a 30 m
> y +2,29 °C a 1 km: la celda gruesa diluye a algo menos de la mitad un contraste
> que se concentra en el núcleo impermeable. Las dos series no se corroboran
> mutuamente porque no miden la misma magnitud, y por eso ninguna cifra de una
> sustituye a la otra en este trabajo.

Sustitución aplicada:

> Sobre las dieciocho ciudades con ambas series, la mediana entre ciudades de niveles diurnos es +5,12 °C en Landsat a 30 m y +2,29 °C en MODIS a 1 km. El primero resume por ciudad la media de años publicables de la serie reciente Dynamic World; el segundo resume medias temporales MODIS. El emparejamiento es de ciudades, no de observaciones o máscaras, y la agregación difiere de la mediana multianual de la Tabla 3. La mezcla de superficies en celdas gruesas es compatible con esa diferencia, pero su contribución no se separa de hora, periodo, cobertura y procesamiento. Presentamos ambos niveles como contraste descriptivo entre productos.

Motivo: _landsat_day y _serie_mean de build_resumen_daynight_multiciudad.py confirman procedencia. Se retira «la celda gruesa diluye a la mitad» como efecto identificado.

### 039. Sentinel-3 no separa efecto horario automáticamente

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 444–449. Línea final: 280.

Texto anterior literal:

> Sentinel-3 SLSTR aporta dos combinaciones que ningún otro sensor ofrece
> simultáneamente (Tabla 4): la ventana V3 con cadencia diaria —ASTER proporciona
> unas pocas noches usables por década y además se cierra en 2021 por la deriva de
> Terra— y la ventana V1 a 1 km, que junto a MODIS a ~13 h permite separar el
> efecto de la hora del de la resolución. Mantenemos ambas como series paralelas
> sin fusionarlas.

Sustitución aplicada:

> Sentinel-3 SLSTR aporta series de día y noche a 1 km con cadencia nominal diaria (Tabla 4). Compararlo con otros sensores permite describir diferencias a esa rejilla, pero no separar un efecto horario sin emparejar fechas, máscaras, calidad y geometría de observación. Mantenemos ambas fases como series paralelas. Las pocas noches ASTER y su recorte operativo hasta 2021 reducen el soporte de esa comparación.

Motivo: Igual rejilla no controla otras dimensiones. MODIS mezcla plataformas y no representa simplemente~13 h. Los valores de Tabla 4 carecen de producto fuente adjunto y quedan pendientes de verificación.

### 040. Cobertura espacial no garantiza climatología

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 453–458. Línea final: 284.

Texto anterior literal:

> La Figura 7 reúne la SUHI nocturna de los cuatro sensores por ciudad, y la Tabla
> 8 sus niveles agregados. Con el universo completo cubierto, la noche deja de ser
> un contraste entre sensores en unas pocas ciudades y pasa a ser una medida
> propia, aunque con un soporte temporal muy inferior al diurno: ECOSTRESS
> promedia siete noches por ciudad y ASTER cinco, frente a las series anuales
> continuas de Landsat.

Sustitución aplicada:

> La Figura 7 reúne productos nocturnos de cuatro sensores por ciudad y la Tabla 8 sus agregados. ECOSTRESS aporta estimaciones en treinta ciudades y ASTER en veintiocho, con medianas de siete y cinco noches. Son muestras escasas de adquisiciones despejadas, en periodos y horas diferentes: cubrir todas las ciudades no garantiza representatividad temporal ni climatología. Las series anuales Landsat también presentan huecos, con entre 9 y 41 años válidos por ciudad.

Motivo: «Promedia» confundía media y mediana; «continuas» contradecía el número de años. Cubrir ciudades no asegura noches representativas.

### 041. Desacuerdo nocturno y comparación ASTER–Sentinel-3

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 468–477. Línea final: 294.

Texto anterior literal:

> Esa coincidencia agregada no se traslada a la ciudad. En las veintiocho que
> tienen ECOSTRESS y ASTER, ambos coinciden en el signo en diecinueve y son
> positivos a la vez en diecisiete; la discrepancia mediana entre los dos es de
> 0,36 °C y alcanza 1,10 °C, magnitud comparable al propio nivel que estiman. El
> resultado que sostenemos es por tanto el del agregado, y no el ordenamiento de
> ciudades por su SUHI nocturna, que con este soporte no es estable entre sensores.
> El contraste nocturno entre ASTER y Sentinel-3, en las nueve ciudades con ambos
> valores, tampoco es significativo: ASTER queda +0,18 °C por encima de media, con
> una desviación típica entre ciudades de 0,39 °C y z = +1,37, y es el mayor en
> siete de las nueve. Esta falta de detección no demuestra equivalencia.

Sustitución aplicada:

> En veintiocho ciudades con ECOSTRESS y ASTER, los productos coinciden en signo en diecinueve y son positivos simultáneamente en diecisiete; la discrepancia absoluta mediana es aproximadamente 0,36 °C y el máximo 1,10 °C. El agregado describe las adquisiciones disponibles, sin intervalos ni garantía de representatividad de todas las noches. La discordancia desaconseja ordenar ciudades por SUHI nocturna. En nueve ciudades con ASTER y Sentinel-3, ASTER es mayor en siete; la diferencia media es +0,18 °C y la desviación típica entre ciudades 0,39 °C. Estas comparaciones no están pareadas por noche ni constituyen pruebas de equivalencia.

Motivo: Los recuentos y diferencias se reproducen desde el CSV. z=1,37 supone normal para nueve diferencias con varianza estimada y dependencia no evaluada; se conserva descripción, no prueba de ausencia de diferencia.

### 042. Cociente noche/día condicionado y producto diurno correcto

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 479–489. Línea final: 296.

Texto anterior literal:

> La comparación entre fases exige fijar el numerador, porque de día y de noche los
> dominios impermeables difieren (2.5). Con el numerador fijo, el cociente
> noche/día va de 0,05 a 0,16 con mediana de 0,10 en las diez ciudades que
> conservan el par homogéneo. En las mismas treinta ciudades, la mediana diurna a
> 30 m es +4,78 °C frente a +0,24 °C de ECOSTRESS, un cinco por ciento, y la
> correlación entre ambas fases a través de las ciudades es débil (r = +0,27): la
> ciudad con más SUHI de día no es la que más tiene de noche. La SUHI amazónica es,
> en esta muestra, un fenómeno diurno con un residuo nocturno positivo pero no
> proporcional, lo que es compatible con que de día domine el calentamiento
> radiativo del núcleo impermeable y de noche el almacenamiento térmico, que
> depende de otras propiedades de la superficie.

Sustitución aplicada:

> Comparar fases exige identificar máscaras y periodos de ambos productos. El cociente auxiliar con dominio impermeable fijo va de 0,05 a 0,16, con mediana aproximada de 0,10 en diez ciudades. El generador solo lo calcula si el nivel diurno supera 0,5 °C y los sensores nocturnos disponibles coinciden en signo; combina sus dos niveles mediante la mediana cuando ambos existen. Esa selección condiciona el cociente, que no se extrapola a treinta ciudades. Fijar el dominio urbano tampoco iguala fechas, resolución ni referencia forestal.
> 
> En treinta ciudades, la mediana de niveles del producto diurno reciente Landsat es +4,78 °C y la del nocturno ECOSTRESS +0,24 °C; su razón es aproximadamente 0,05 y la correlación entre valores por ciudad r = +0,27. La cifra diurna resume entre cinco y diez años publicables por ciudad de la serie reciente Dynamic World, no la principal MapBiomas de 1985–2025. Esa razón de medianas no es la mediana de cocientes por ciudad ni cuantifica atenuación del ciclo diario: mezcla periodos y dominios. La asociación débil describe esos productos y no demuestra independencia entre fases ni identifica predominio causal de radiación o almacenamiento térmico.

Motivo: n_landsat=5–10,mediana 9,suma 259: distinto de 1036 años-ciudad. El CSV sí es generado y leído; no se confirma el antiguo reproche de dos CSV huérfanos en la 3.8 actual. Mediana de diez ratios=0,095; la selección depende de señal y signos. Se retiran atribución física y comparación entre máximos de ciudades.

### 043. Persistencia: geografía de partida y años realmente usados

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 493–506. Línea final: 302.

Texto anterior literal:

> Definimos la referencia por un dominio geométrico fijo y un test de cobertura
> anual (2.2), de modo que su geografía no cambia pero su composición sí. Conviene
> por tanto medir cuánto de lo que reportamos depende de esa composición, y obtenemos la
> medida manteniendo constantes el numerador, las escenas y los años, y
> variando únicamente el conjunto de píxeles que hace de denominador.
> 
> El dominio no es forestal de manera uniforme a lo largo del registro. Solo el
> 35 % de su superficie está clasificada como bosque en todos los años disponibles
> —con un rango entre ciudades del 4 % al 75 %—, y la cobertura que ocupa el resto
> en los años en que no es bosque es, en las treinta ciudades, mayoritaria y
> sistemáticamente mosaico agropecuario. La referencia anual excluye esos píxeles
> del año en que no son bosque y los readmite cuando vuelven a serlo, lo que
> mantiene la coherencia con el numerador pero hace que el conjunto no sea el
> mismo de un año a otro.

Sustitución aplicada:

> La sensibilidad disponible modifica los píxeles forestales sobre los mismos compuestos y numerador anual. Sin embargo, cada variante recibe un filtro de calidad propio y puede retener años distintos. Las diferencias combinan composición, soporte espacial y selección temporal.
> 
> El diagnóstico de persistencia usa una máscara fija de partida distinta del dominio geométrico completo de la referencia anual. Dentro de esa máscara, la mediana entre ciudades de la fracción clasificada como bosque en todos los años disponibles es 35 %, con rango de 4 % a 75 %. Estos porcentajes no estiman persistencia de todo el dominio de 2.2. El mosaico agropecuario es la clase de fallo más frecuente, sin ser mayoritaria en todas las ciudades. La referencia anual selecciona bosque en cada fecha y no garantiza iguales píxeles entre años.

Motivo: persistencia() lee mask_bosque_ref_fijo.tif; build_bosque_ref_anual.py reconstruye geometría sin ese testDW. El 35 % no pertenece a toda la geometría anual. En Pucallpa fallo_mosaico=0,48113: más frecuente pero no mayoritario. No se propone reintroducir la referencia histórica; se señala el alcance del diagnóstico que aún depende de ella.

### 044. Persistencia del 95 % no es subconjunto forestal en cada año

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 508–514. Línea final: 306.

Texto anterior literal:

> Contrastamos por ello tres denominadores alternativos construidos con el mismo
> producto y restringidos a píxeles persistentes: los que son bosque en todos los
> años del registro, los que lo son en al menos el 95 % de ellos, y los que además
> pertenecen exclusivamente a la clase de tierra firme. Los tres son subconjuntos
> de la referencia anual y conservan entre el 29 % y el 45 % de su tamaño mediano,
> de modo que la comparación cambia composición y soporte a la vez: el aumento de
> homogeneidad se paga con una pérdida de muestra que ninguno de los tres evita.

Sustitución aplicada:

> Los conjuntos alternativos retienen píxeles clasificados como bosque en todos los años disponibles, en al menos el 95 %, o exclusivamente como tierra firme en todos ellos, dentro de la máscara de partida. Conservan medianas del 29 % al 45 % del tamaño de la referencia anual. El conjunto del 95 % puede incluir, en una fecha concreta, píxeles clasificados entonces como no forestales y no es necesariamente subconjunto de la referencia anual de ese año. La comparación incorpora restricciones espaciales adicionales a la persistencia.

Motivo: El código no intersecta pers_p 95 con bosque anual. pers_c 3 es tierra firme en todos los años, no 95 % más tierra firme. Las tres nacen de otra máscara de partida.

### 045. Niveles con su población correcta

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 516–526. Línea final: 308.

Texto anterior literal:

> El nivel del indicador depende de esa elección en una magnitud del orden de dos
> a tres décimas de grado, y en un sentido definido. Con el subconjunto persistente
> la SUHI mediana sube +0,23 °C respecto de la referencia anual, con el mismo
> signo en veintiocho de las veintinueve ciudades comparables, porque la referencia
> persistente es 0,18 °C más fría. Exigir el 95 % de persistencia da +0,23 °C, en
> las veintinueve, y restringir además a tierra firme da +0,32 °C sobre las
> veintiocho que conservan soporte suficiente. La
> dirección es la esperable si los píxeles que entran y salen de la clase forestal
> son en promedio más cálidos que el bosque que permanece, pero la magnitud
> también incorpora el cambio de soporte, y con estos datos ambos efectos no se
> separan.

Sustitución aplicada:

> La referencia persistente en todos los años desplaza el nivel mediano de SUHI +0,22 °C respecto de la referencia anual recalculada, con incremento en veintiocho de treinta ciudades con ambos niveles; la diferencia mediana de temperatura forestal es −0,18 °C. El criterio del 95 % da +0,22 °C y tierra firme +0,32 °C sobre veintinueve ciudades con nivel. Las muestras de tendencias son menores: veintinueve para las dos variantes amplias y veintiocho para tierra firme, porque este generador exige diez años para estimar pendientes. Las diferencias de medianas de SUHI no equivalen al negativo de las diferencias forestales cuando los años retenidos cambian. El ensayo no aísla el efecto térmico de píxeles que cambian de clase.

Motivo: El original usa para niveles las muestras de tendencias 29/28 y desplaza las medianas. En todos los niveles disponibles: n 30/30/29; d_nivel=0,22135/0,21535/0,3171; n positivos = 28/29/23. Restringir a ciudades con pendientes da 0,2256/0,2256/0,3192: cifras válidas con otra población. Nauta tiene nivel pero no pendiente bajo min_n = 10.

### 046. Cambio firmado no es magnitud ni cota de sensibilidad

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 528–539. Línea final: 310.

Texto anterior literal:

> La tendencia es considerablemente menos sensible que el nivel, sin ser inmune.
> Las pendientes de Sen estimadas con la referencia anual y con cada subconjunto
> correlacionan entre 0,936 y 0,949 a lo largo de las ciudades, el cambio mediano
> por ciudad no llega a cinco centésimas de grado por década, y el signo coincide
> en veinticuatro a veintiséis de las veintiocho o veintinueve ciudades comparables.
> Los desacuerdos se concentran donde cabría esperarlos: de seis a siete ciudades
> superan una décima y media de grado por década de diferencia, y los cambios de
> signo ocurren en ciudades cuya pendiente es próxima a cero con cualquiera de los
> denominadores. Lo que esta comparación sostiene es, por tanto, que el orden de
> magnitud y el signo predominante de las tendencias no son un producto de la
> definición del denominador, y que las pendientes individuales de las ciudades con
> contraste débil no deben leerse como resultados firmes.

Sustitución aplicada:

> Las pendientes alternativas correlacionan entre 0,936 y 0,949 con las de la referencia anual recalculada. Las medianas de cambios firmados son +0,015 °C/década para las referencias persistentes amplia y del 95 % y +0,048 para tierra firme; las medianas de valores absolutos son 0,048, 0,048 y 0,057, respectivamente. Entre seis y siete ciudades superan 0,15 °C/década y los máximos rondan 0,31. El signo coincide en veintiséis de veintinueve ciudades para las dos primeras variantes y en veinticuatro de veintiocho para tierra firme. Cambia en Lamas, Mazamari y Pangoa, y además en Requena con tierra firme. Esto describe sensibilidad entre variantes, sin garantizar invariancia de pendientes individuales ni separar composición y selección temporal.

Motivo: «Menos de cinco centésimas» era mediana firmada, no absoluta:0,057 en tierra firme y máximos~0,31. Mazamari y Pangoa pasan a+0,18/+0,20, no pendientes próximas a cero en ambas referencias. Se explicitan n,signos y valores absolutos.

### 047. La sensibilidad no mantiene años ni reproduce toda la línea base

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 541–548. Línea final: 312.

Texto anterior literal:

> Tres límites de esta sensibilidad deben declararse. El primero es que los cuatro
> denominadores proceden del mismo clasificador, de modo que un sesgo común a todas
> sus clases no se detecta por esta vía y exigiría un producto de cobertura
> independiente. El segundo es que persistencia es un criterio de cobertura y no de
> estado: un píxel clasificado como bosque todos los años puede haberse degradado
> sin cambiar de clase, y en ese caso ninguno de los subconjuntos lo excluye. El
> tercero es que estas comparaciones no llevan intervalos de incertidumbre, así que
> describen la dispersión entre denominadores sin contrastarla formalmente.

Sustitución aplicada:

> Las variantes comparten clasificador y no detectan un sesgo común de cobertura. Persistencia de clase tampoco garantiza ausencia de degradación o calentamiento. El filtrado separado modifica los años: entre ciudades con pendiente, el número coincide con la línea base en solo dieciocho de veintinueve casos para las variantes amplias y catorce de veintiocho para tierra firme; igual número tampoco garantiza iguales fechas. La línea base anual recalculada no reproduce exactamente todos los niveles y pendientes de la Tabla 3. Sin series anuales y su intersección de años no puede separarse composición de muestreo. Los resúmenes tampoco aportan intervalos para las diferencias.

Motivo: El agregador filtra flag_k por separado. Lamas usa 31 años frente a 38 principales; Soritor 25 frente a 29. Faltan suhi_persistente.csv y razones de la discrepancia de línea base. Declarar mismos años, como el original, era falso.

### 048. Ausencia del numerador fijo acotada a la serie principal

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 550–555. Línea final: 314.

Texto anterior literal:

> No reportamos aquí el contraste equivalente sobre el numerador —la serie calculada con un dominio
> urbano fijo en lugar del dominio del año *t*—. Responde a una
> pregunta distinta, la evolución térmica de un mismo suelo frente a la de la
> ciudad delimitada cada año, y exige la serie anual pareada de ambos dominios
> sobre los mismos años y criterios de calidad, que queda fuera del alcance de
> este trabajo.

Sustitución aplicada:

> No reportamos la sensibilidad equivalente de la serie principal a un dominio urbano fijo frente al anual. Esa comparación responde a la evolución de un mismo suelo frente a la ciudad delimitada cada año y exige series pareadas con iguales fechas y calidad. El cociente auxiliar noche/día de 3.8 no sustituye este contraste.

Motivo: En 3.8 sí existen columnas de numerador fijo para diez cocientes; la ausencia absoluta original era contradictoria.

### 049. H 2 sin amplificación identificada ni remisión antigua

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 567. Línea final: 326.

Texto anterior literal:

> La hipótesis de amplificación diferencial de un forzamiento compartido (H2) cuenta con evidencia correlacional indirecta: las pendientes urbana y forestal están correlacionadas entre ciudades dentro de cada era —r = 0,918 y 0,864— y la SUHI es el residuo de esas dos señales. El patrón es compatible con la hipótesis, pero no identifica un forzamiento compartido ni permite cuantificar esa amplificación. Un cociente de pendientes no la identifica, porque su valor depende de una pendiente forestal que en varias ciudades es cercana a cero, carece de incertidumbre estimada y sería compatible con diferencias de evolución térmica, de muestreo o de composición de la referencia; por eso no lo reportamos como resultado. La sensibilidad al dominio urbano exigiría la serie anual pareada de un dominio fijo, que no reportamos (3.8).

Sustitución aplicada:

> La hipótesis de respuesta diferencial a un forzamiento compartido (H2) cuenta con evidencia correlacional indirecta: las pendientes urbana y forestal se correlacionan entre ciudades dentro de cada era (r = 0,918 y 0,864). El patrón no identifica un forzamiento común ni una amplificación física; también puede reflejar errores de recuperación o muestreo compartidos. La SUHI es una diferencia anual, no una identidad entre pendientes de Sen. La sensibilidad al dominio urbano fijo exigiría las series pareadas que no reportamos para la serie principal (3.9).

Motivo: No se restaura la amplificación retirada. La ausencia de dominio urbano fijo se explica en 3.9, no 3.8.

### 050. La sensibilidad no descarta composición como explicación del calentamiento

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 569. Línea final: 328.

Texto anterior literal:

> La hipótesis de degradación del bosque de referencia (H3) no cuenta con una medición independiente de degradación. La evidencia disponible es térmica y de sensibilidad a la composición de la referencia, y no constituye un contraste de esa hipótesis. Un calentamiento forestal mayor que el urbano puede reducir el contraste, como ocurre en las pendientes estimadas de Aucayacu y Tingo María. Sin embargo, el calentamiento no demuestra degradación ecológica: también puede reflejar variabilidad climática, muestreo o composición de la referencia. La sensibilidad de 3.8 muestra además que el calentamiento del denominador no es un artefacto de los píxeles que entran y salen de la clase forestal: persiste al restringir la referencia a los píxeles persistentes y a la tierra firme.

Sustitución aplicada:

> La hipótesis de degradación forestal (H3) no dispone de una medición independiente de ese proceso. Un descenso de SUHI puede coexistir con pendientes positivas de ambas temperaturas, como en Aucayacu y Tingo María, sin demostrar degradación. Variabilidad climática, muestreo y composición de referencia siguen siendo explicaciones posibles. La sensibilidad de 3.9 informa sobre niveles y pendientes de SUHI, pero sus resúmenes no aportan pendientes forestales sobre años comunes que permitan descartar la composición como explicación de parte del calentamiento de referencia.

Motivo: El CSV de sensibilidad contiene nivel forestal, no pendiente forestal, y cambia años válidos. No prueba que el calentamiento no sea un artefacto de composición. Se corrige además 3.8->3.9.

### 051. La resolución necesaria para H 4 depende del atributo

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 571. Línea final: 330.

Texto anterior literal:

> La cuarta hipótesis (H4) contempla cambios no medidos dentro de la huella urbana, como densificación, materiales de cubierta y pérdida de arbolado interno. No disponemos de mediciones de esos procesos y no los contrastamos. Una métrica de área no los describe, y la varianza no explicada no constituye evidencia específica a su favor. Planteamos su contraste como línea de trabajo que exige resolución sub-decamétrica.

Sustitución aplicada:

> La cuarta hipótesis (H4) contempla cambios no medidos dentro de la huella urbana, como densificación, materiales de cubierta y pérdida de arbolado interno. No disponemos de mediciones y no los contrastamos. Una métrica de área no los describe, y la varianza no explicada no constituye evidencia específica a su favor. Su evaluación requiere medidas temporales de esos atributos con resolución adecuada a cada proceso.

Motivo: El trabajo no establece que todo atributo requiera resolución subdecamétrica; puede medirse por otras fuentes o a escala agregada.

### 052. Comparación con Liu sin fracción ni estabilidad causal

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 577–593. Línea final: 336.

Texto anterior literal:

> La sensibilidad medida aquí es menor que la que reporta la literatura al variar
> la delimitación de la referencia, y la diferencia tiene una lectura. Liu, Z. et
> al. (2024) obtienen entre doce definiciones de lo urbano y lo rural una
> discrepancia media de 1,41 °C y una inversión del signo en cerca de la mitad de
> sus ciudades, mientras que los cuatro denominadores contrastados en 3.9 mueven el
> nivel entre dos y tres décimas de grado y conservan el signo de la tendencia en
> veinticuatro a veintiséis de las ciudades comparables. La comparación no opone
> dos medidas de lo mismo: allí cambia la geografía de la referencia y aquí solo su
> composición dentro de un contorno fijo. Lo que ese contraste sitúa es el orden de
> magnitud del término que este trabajo aísla, que es una fracción del que se
> obtiene al redefinir qué superficie hace de referencia. Liu, H. et al. (2023) lo
> cifran por el otro lado: cambiar la delimitación invierte la dirección de la
> tendencia significativa en el 21 % de sus ciudades, mientras que aquí, con el
> contorno fijo, el signo se conserva en veinticuatro a veintiséis de las
> comparables. Su conclusión —que solo con una referencia estable cabe leer la
> tendencia del indicador como efecto urbano— es la que obliga a medir esa
> estabilidad en vez de suponerla, y es lo que hace 3.9.

Sustitución aplicada:

> Los desplazamientos de nivel de 3.9, del orden de dos a tres décimas de grado, son menores que la discrepancia media entre métodos de 1,41 °C diurnos de Liu, Z. et al. (2024). Pero difieren biomas, muestras, definiciones y estadísticos: no cabe leer nuestros desplazamientos como una fracción identificada de aquella incertidumbre. Tampoco aislamos únicamente composición, porque los filtros cambian los años válidos.
> 
> Liu, H. et al. (2023) documentan cambios significativos de magnitud del indicador en el 74 % de sus ciudades y de dirección de tendencias significativas en el 21 %. Nuestra coincidencia de signo en veinticuatro a veintiséis ciudades según variante no usa el mismo criterio de significación ni denominador de comparación. Su recomendación de referencias estables refuerza la necesidad de evaluar cobertura, evolución térmica y contaminación por huellas urbanas; la persistencia de clase de 3.9 no verifica todas esas condiciones ni convierte la tendencia de SUHI en efecto urbano identificado.

Motivo: No son magnitudes anidadas ni parámetros del mismo experimento. El 21 % de Liu refiere tendencias significativas; aquí se cuentan todas las pendientes. Estabilidad de clase no es estabilidad térmica ni basta para atribución. Se mantienen cifras de primera mano.

### 053. Código existente no demuestra regla ejecutada

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 602–607. Línea final: 347.

Texto anterior literal:

> El segundo y el tercer diagnóstico de 3.5 comparten una característica: una regla escrita en la
> documentación y ausente del código, produciendo un resultado que interpretábamos
> como propiedad del fenómeno. Identificamos ambos al verificar la aplicación de
> las reglas, no al inspeccionar resultados. Planteamos tratar esa verificación como
> control de calidad con el mismo estatuto que el enmascarado de nubes: para cada
> regla declarada, la prueba de que existe el código que la ejecuta.

Sustitución aplicada:

> El segundo y el tercer diagnóstico de 3.5 muestran la necesidad de contrastar protocolo e implementación. La existencia de una función no prueba su ejecución sobre los productos publicados: deben verificarse llamadas, parámetros, registros y efectos sobre los mismos insumos. Planteamos incorporar esa trazabilidad al control de calidad, junto con nubes, cobertura y soporte.

Motivo: «Existe el código» era insuficiente, especialmente ante productos antiguos y máscaras distintas. El paquete tampoco demuestra la historia de detección sin mirar resultados.

### 054. Variación interanual sin extremos no verificables

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 621–626. Línea final: 361.

Texto anterior literal:

> Las estimaciones de ruido describen las dieciocho ciudades que resuelven las dos
> escalas y no el universo de treinta, de modo que ni σ ni la desviación entre
> ciudades respecto de la predicción del muestreo —de −67 % a +68 %— deben
> extrapolarse al resto. De ese ruido no se deriva aquí ninguna longitud mínima de
> bloque: hacerlo exigiría fijar significación y potencia y estimarlo sobre la
> misma muestra en que se aplicara (2.4).

Sustitución aplicada:

> Las estimaciones de variación interanual corresponden a dieciocho ciudades y años comunes hasta 2021. No describen las treinta ni separan señal física y error de medida. No derivamos de ellas un bloque mínimo: exigiría fijar significación y potencia y modelar estimador y dependencia temporal sobre la muestra de aplicación (2.4).

Motivo: Se retiran extremos individuales de un producto no incluido y se conserva la cautela sobre la cantidad retirada.

### 055. Selección de signo limita positividad y tendencias

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 628. Línea final: 363.

Texto anterior literal:

> Los agregados dependen del criterio de selección de años. Admitimos los estados publicable y valido, pero el control físico también descarta valores según umbrales de SUHI y de temperatura forestal. Una SUHI positiva no es una necesidad de la definición, y esa selección requiere una sensibilidad independiente del resultado. El umbral de 1000 píxeles del generador de referencia solo registra los años de soporte insuficiente y no los excluye por sí mismo; decidimos excluir Quillabamba del universo (2.1) al comprobar que ese registro afectaba a casi todos sus años y no a un episodio.

Sustitución aplicada:

> Los agregados están condicionados por la selección de años. El control físico descarta SUHI ≤ 0 °C y temperaturas forestales inferiores al umbral. La positividad retenida no es una comprobación independiente del filtro y no puede asumirse que niveles y tendencias sean insesgados. Falta recalcularlos con control de nubes independiente del signo del contraste. El umbral de 1000 píxeles solo genera un diagnóstico y no excluye automáticamente años; Quillabamba se retira mediante una decisión posterior de muestra (2.1).

Motivo: config.py y report.py rechazan el signo no positivo. Las filas descartadas no siempre conservan SUHI: se requieren insumos, no puede repararse la selección solo con redacción.

### 056. Resolubilidad como propiedad de las máscaras

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 632. Línea final: 367.

Texto anterior literal:

> Siete ciudades carecen de referencia forestal a 1 km y no tienen valor en las series gruesas; otras cinco lo tienen con menos de cinco celdas en alguno de los dos dominios (2.1).

Sustitución aplicada:

> Siete ciudades carecen de celdas forestales admisibles en las máscaras a 1 km empleadas; otras cinco conservan entre una y cuatro celdas en alguno de los dominios y no cumplen el mínimo térmico exigido (2.1).

Motivo: Las cinco ciudades no necesariamente tienen valor de SUHI aunque sí celdas. El resumen actual las deja sin estimación; no debe afirmarse que tienen un valor válido con menos de cinco.

### 057. La huella urbana no garantiza sesgo conservador de tendencia

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 636. Línea final: 371.

Texto anterior literal:

> La referencia forestal es contigua a la mancha urbana, y Liu, H. et al. (2023) advierten que la parte de una referencia situada dentro de la huella térmica de la ciudad puede calentarse por ella y sesgar la tendencia estimada. No delimitamos esa huella ni excluimos su alcance, de modo que una fracción del calentamiento del denominador podría ser de origen urbano. El efecto, si existe, reduce la SUHI y su tendencia, no las infla, y por tanto no explica el contraste que reportamos.

Sustitución aplicada:

> La referencia forestal queda fuera de una exclusión del borde urbano de unos centenares de metros (2.2), pero no delimitamos la huella térmica de la ciudad ni de ciudades próximas. Liu, H. et al. (2023) advierten que una referencia alcanzada por esas huellas puede alterar la tendencia. Si el efecto consiste en elevar la temperatura forestal, manteniendo las demás condiciones, reduce el nivel de SUHI respecto de una referencia equivalente no afectada. El signo del sesgo de tendencia depende, en cambio, de cómo evolucione esa aportación, además de los cambios de soporte y muestreo: puede ser negativo o positivo y no está identificado aquí. Por tanto, no podemos afirmar que SUHI o su tendencia sean cotas inferiores del efecto urbano ni excluir contaminación de la referencia como explicación parcial del resultado.

Motivo: Una aportación positiva en cada fecha no implica que crezca con el tiempo: si disminuye, el contraste puede aumentar aun sin mayor calentamiento urbano. Sen tampoco es aditivo. La defensa original solo era válida para un nivel contrafactual con soportes constantes, no para tendencias.

### 058. Límite UTFVI sin redundancia ni inmunidad meteorológica

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 638. Línea final: 373.

Texto anterior literal:

> Corregimos la agregación anual del UTFVI a fracciones conjuntas y verificamos su fórmula y sus umbrales contra la fuente primaria, que los fija en su ecuación (11) y en su Tabla 1. La limitación que queda tampoco es de procedencia: medida en 3.6 contra la variante de referencia urbana, resulta que el índice satura en un extremo de la escala con la media del área completa y en el otro con la media urbana, y que cada variante reexpresa en forma ordinal una cantidad que el artículo ya reporta en grados —el nivel de la SUHI y la amplitud intraurbana, respectivamente—. Las fracciones describen la posición relativa dentro de cada área, no deben leerse como condición ecológica ni compararse con las de otros trabajos, y no añaden capacidad de ordenar estas ciudades. Conviene además recordar que las distribuciones del UTFVI de escenas sueltas dependen del tiempo atmosférico de los días de adquisición (Sakretz et al., 2026); nuestras fracciones salen de compuestos anuales agregados después por la mediana entre años, que es la precaución que ese trabajo reclama.

Sustitución aplicada:

> El UTFVI usa kelvin, media del área y umbrales de Zhang et al. (2006), con la convención de fronteras de 2.3. La comparación auxiliar de 3.6 muestra desplazamiento de fracciones y menor dispersión entre ciudades al usar media urbana, pero no prueba redundancia completa con SUHI o brecha térmica ni valida condición ecológica. Sakretz et al. (2026) documentan variabilidad meteorológica de las clases; nuestros compuestos anuales y medianas temporales reducen dependencia de una sola escena, pero no eliminan sesgo por fechas despejadas ni muestreo estacional desigual.

Motivo: Se sustituye identidad implícita por asociaciones medidas. [Sakretz](https://link.springer.com/article/10.1007/s41064-026-00390-1) recomienda evaluar representatividad y resúmenes temporales; no garantiza que mediana de compuestos anuales baste. Esta paráfrasis no convierte su propuesta en validación del método propio.

### 059. Muestras distintas y noche sin representatividad demostrada

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 640–644. Línea final: 375.

Texto anterior literal:

> Las treinta ciudades tienen cobertura temporal desigual dentro de 1985–2025. Cada análisis declara su muestra y los criterios que la fijan: treinta ciudades en las tendencias diurnas, dieciocho en todo lo que exige resolver también 1 km, treinta en el nivel nocturno de ECOSTRESS pero solo siete en el contraste entre los cuatro sensores nocturnos y diez en el cociente noche/día, y treinta ciudades con 269 observaciones en el panel de 3.3. Las muestras no son intercambiables y ninguna cifra de una se traslada a otra. La
> asimetría es además temporal: el resultado nocturno es una climatología de unas
> pocas noches por ciudad —siete en ECOSTRESS, cinco en ASTER— y no admite el
> análisis de tendencia que sí sostiene la serie anual diurna, de modo que nada
> decimos sobre si la isla de calor nocturna amazónica cambia con el tiempo.

Sustitución aplicada:

> Las muestras no son intercambiables: treinta ciudades y 1036 años-ciudad en la serie principal; dieciocho en niveles diurnos multisensor y variación interanual, con soportes temporales distintos; treinta con ECOSTRESS, veintiocho con ASTER, siete con los cuatro sensores nocturnos y diez en el cociente condicionado noche/día. El panel reciente reporta 269 observaciones cuya matriz no se adjunta a los resúmenes. Las pocas noches finas describen adquisiciones disponibles, sin demostrar representatividad climatológica ni permitir estimar aquí una tendencia nocturna. Los dominios multisensor difieren de los anuales principales: igualar ciudad o numerador no basta para homologarlos.

Motivo: Se incorpora ASTER 28 y se retira climatología como garantía. Mismo n 18 no implica mismo periodo y máscaras. Se declara la falta de matriz del panel.

### 060. Conclusión de tendencias condicionada al filtro

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 654. Línea final: 385.

Texto anterior literal:

> Las medianas de las pendientes de Sen de la SUHI diurna son +0,43 °C/década en 1985–2012 y +0,81 °C/década en 2013–2025, con predominio de pendientes positivas en ambas eras. La diferente longitud de los periodos y la incertidumbre de las pendientes impiden interpretar esa diferencia como una aceleración demostrada.

Sustitución aplicada:

> Sobre los años retenidos, las pendientes medianas de Sen de SUHI diurna son +0,43 °C/década en 1985–2012 y +0,81 °C/década en 2013–2025, con predominio de pendientes positivas. El control dependiente del signo del contraste requiere una sensibilidad antes de generalizar niveles y tendencias al registro completo. La diferencia entre eras no demuestra aceleración.

Motivo: El resultado se reproduce; la limitación de selección debe acompañar también a las conclusiones.

### 061. El acoplamiento no identifica amplificación física

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 658. Línea final: 389.

Texto anterior literal:

> Las pendientes urbana y forestal están correlacionadas entre ciudades dentro de cada era (r = 0,918 y 0,864), de modo que el indicador es el residuo de dos señales que evolucionan juntas. Ese acoplamiento no se traduce aquí en un factor de amplificación: su cuantificación exigiría una pendiente forestal estable y una incertidumbre que este diseño no proporciona.

Sustitución aplicada:

> Las pendientes urbana y forestal se correlacionan entre ciudades en cada era (r = 0,918 y 0,864), y las medianas forestales son positivas. La asociación puede incluir variación térmica y errores compartidos; no identifica un forzamiento común ni un factor físico de amplificación.

Motivo: Una pendiente forestal estable no resolvería por sí sola la identificación causal. Se conserva solo lo que se estima.

### 062. La sensibilidad mediana no garantiza signos invariantes

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 660. Línea final: 391.

Texto anterior literal:

> La SUHI mide contraste y puede descender mientras ambas superficies se calientan. La sensibilidad de 3.9 sitúa el efecto de la composición del denominador en dos a tres décimas de grado sobre el nivel y por debajo de cinco centésimas por década sobre la tendencia, de modo que ni el nivel ni el signo que se reportan son un producto de esa elección.

Sustitución aplicada:

> La SUHI puede descender mientras ambas superficies se calientan. Las variantes de referencia de 3.9 desplazan el nivel mediano unas dos a tres décimas de grado y conservan el signo de pendiente en veinticuatro a veintiséis ciudades comparables. Hay cambios individuales de hasta aproximadamente 0,31 °C/década y cambios de años válidos; los ensayos no demuestran independencia de la tendencia respecto de la composición de referencia.

Motivo: La mediana firmada<0,05 no acota casos individuales ni prueba que nivel y signo no dependan de la referencia.

### 063. Conclusión nocturna limitada a productos observados

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 664. Línea final: 395.

Texto anterior literal:

> La SUHI nocturna de las treinta ciudades, medida con ECOSTRESS a 70 m, tiene una mediana de +0,24 °C, positiva en veintiuna. Es el cinco por ciento del nivel diurno y su correlación con él entre ciudades es débil (r = +0,27), de modo que la fase nocturna constituye un resultado propio y no una atenuación del diurno. Las medianas de los cuatro sensores nocturnos caben en 0,19 °C, pero por ciudad los dos sensores finos coinciden en el signo solo en diecinueve de veintiocho: sostenemos el agregado y no el ordenamiento entre ciudades. El soporte temporal nocturno —siete noches por ciudad— no admite análisis de tendencia.

Sustitución aplicada:

> ECOSTRESS presenta una mediana nocturna de +0,24 °C en treinta ciudades, positiva en veintiuna. En siete ciudades con los cuatro sensores, sus medianas abarcan 0,19 °C; ECOSTRESS y ASTER coinciden en signo en diecinueve de veintiocho con ambos. Las diferencias de máscara, periodo y muestreo impiden leer la razón con el nivel diurno reciente como atenuación cuantificada del ciclo diario. Las pocas noches tampoco establecen representatividad climatológica, tendencias nocturnas ni un ordenamiento estable de ciudades.

Motivo: Razón 5 % y r 0,27 quedan explicados en 3.8, sin elevarlos a propiedad general de la noche amazónica ni mecanismo identificado. El rango 0,19 se acota a siete ciudades.

### 064. Conclusión UTFVI sin degradación inferida

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 666. Línea final: 397.

Texto anterior literal:

> La brecha anual emparejada entre el percentil 95 y la mediana urbana alcanza 4,09 °C en la ciudad típica y 9,45 °C en Iquitos. Describe heterogeneidad térmica superficial, sin equivaler a exposición poblacional. La fracción UTFVI no degradada, calculada con la fórmula y los umbrales de su fuente primaria, queda por debajo del 10 % en trece ciudades; esa saturación depende del fondo forestal que rebaja la media de referencia y no equivale a una condición ecológica.

Sustitución aplicada:

> La brecha anual emparejada entre percentil 95 y mediana urbana alcanza 4,09 °C en la ciudad mediana y 9,45 °C en Iquitos. Describe heterogeneidad superficial, sin equivaler a exposición poblacional. La fracción urbana conjunta en clases UTFVI 1 a 3 queda por debajo del 10 % en trece ciudades con media de referencia del área completa. Su dependencia de esa media limita la lectura entre ciudades y no acredita degradación ecológica.

Motivo: Se retira saturación como diagnóstico demostrado y atribución exclusiva al fondo forestal; se nombran las clases medidas.

### 065. Trazabilidad y archivos necesarios para reproducir

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 700–705. Línea final: 431.

Texto anterior literal:

> Los datos primarios son públicos: Landsat y MODIS (USGS/NASA), VIIRS (NOAA/NASA),
> ECOSTRESS y ASTER (NASA LP DAAC), Sentinel-3 SLSTR (ESA Copernicus), Dynamic
> World (Google/WRI) y MapBiomas Perú. Los scripts de procesamiento y análisis, los
> productos derivados y los inventarios de escenas están disponibles en
> [repositorio a indicar]. El generador `build_cifras_manuscrito.py` reúne estadísticas de los productos en `cifras_manuscrito.json`, del que `audita_manuscrito.py` verifica que el texto no se haya descolgado; las cifras nocturnas se verifican contra `resumen_daynight_multiciudad.csv`, que es su fuente propia. Las ocho figuras y la Tabla 7 las produce `fig_articulo_raet.py` en una sola orden, siempre sobre esos mismos productos. Las dos variantes de referencia del UTFVI que se comparan en 3.6 las mide `build_utfvi_urbano.py` sobre los rásteres anuales de LST y de dominio impermeable, y deja en `utfvi_urbano_multiciudad.csv` una columna de control con la fracción de píxeles en que su recálculo de la variante del área completa coincide con el ráster publicado. La reproducción completa requiere además los insumos anuales y los guiones de cada análisis. La brecha entre percentil 95 y mediana se agrega sobre diferencias anuales emparejadas y la fracción UTFVI sobre fracciones conjuntas anuales, ambas desde los productos anuales y no desde resúmenes por clase; los contrastes de referencia requieren los datos y verificaciones señalados en 3.9. La concordancia de cifras aisladas con el JSON no verifica por sí sola el contexto ni la interpretación de cada afirmación. Las dos vías de cálculo de la agregación a 1 km —local y del lado del
> servidor en Earth Engine— están implementadas y documentadas.

Sustitución aplicada:

> Los datos primarios proceden de Landsat y MODIS (USGS/NASA), VIIRS (NOAA/NASA), ECOSTRESS y ASTER (NASA LP DAAC), Sentinel-3 (ESA Copernicus), Dynamic World (Google/WRI) y MapBiomas Perú. El repositorio debe identificarse antes del envío: [repositorio a indicar]. build_cifras_manuscrito.py reúne estadísticas en cifras_manuscrito.json y audita_manuscrito.py comprueba su presencia en el texto, sin verificar su asociación con variable, muestra o afirmación correctas. build_resumen_daynight_multiciudad.py genera resumen_daynight_multiciudad.csv desde productos por ciudad; fig_articulo_raet.py lo lee para las Figuras 5 y 7 y coordina las ocho figuras y la Tabla 7. Los valores +4,78 °C y r = +0,27 de 3.8 proceden de ese resumen reciente, no de la serie principal 1985–2025.
> 
> La reproducción desde insumos requiere máscaras, rásteres, inventarios con fechas y horas y productos por ciudad. La sensibilidad necesita suhi_persistente.csv con series y banderas por variante para reconciliar la línea base y emparejar años; el panel necesita las observaciones de área y SUHI que generaron drivers_stats.json; la variación interanual necesita ruido_landsat_modis.csv y sus entradas. build_utfvi_urbano.py produce las variantes UTFVI y control de concordancia ráster en utfvi_urbano_multiciudad.csv, cuyos 1179 registros difieren de los 1036 años-ciudad válidos de la serie principal. La brecha térmica se agrega desde diferencias anuales emparejadas y el UTFVI desde fracciones conjuntas anuales, sin operar sobre medianas independientes. Código y resúmenes no sustituyen entrega de insumos ni verificación de filtros.

Motivo: La 3.8 actual sí depende de un CSV generado y leído. Faltan JSON,inventarios,rásteres por ciudad para reproducir desde adquisiciones; no se declara ese nivel de reproducción completado. Se documentan archivos concretos sin seguir rutasX. Ocho guiones de figuras no equivalen a ocho imágenes validadas.

### 066. Bibliografía sin referencia FDR no usada

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 715–718. El fragmento se elimina.

Texto anterior literal:

> Benjamini, Y., Hochberg, Y. 1995. Controlling the false discovery rate: a
> practical and powerful approach to multiple testing. *Journal of the Royal
> Statistical Society: Series B*, 57(1), 289-300.
> https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

Sustitución aplicada:

> (Eliminado; sin texto sustituto.)

Motivo: El artículo reporta significación nominal y no aplica Benjamini–Hochberg; se elimina la entrada huérfana sin introducir fuentes.

### 067. Bibliografía sin algoritmo de LST no ejecutado

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 732–734. El fragmento se elimina.

Texto anterior literal:

> Ermida, S.L., Soares, P., Mantas, V., Göttsche, F.-M., Trigo, I.F. 2020. Google
> Earth Engine open-source code for land surface temperature estimation from the
> Landsat series. *Remote Sensing*, 12(9), 1471. https://doi.org/10.3390/rs12091471

Sustitución aplicada:

> (Eliminado; sin texto sustituto.)

Motivo: Corregida 2.2, Ermida(2020) queda sin cita y no corresponde a la recuperación realmente usada. Se elimina sin modificar el procesamiento ni ampliar referencias.

### 068. Año bibliográfico ESA

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 736. Línea final: 459.

Texto anterior literal:

> ESA. Sentinel-3 SLSTR Level-2 Land Surface Temperature. *Copernicus Data Space

Sustitución aplicada:

> ESA. 2026. Sentinel-3 SLSTR Level-2 Land Surface Temperature. *Copernicus Data Space

Motivo: Concordancia con ESA(2026); se conserva fecha de consulta.

### 069. Año bibliográfico NASA

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 780. Línea final: 503.

Texto anterior literal:

> NASA. Terra orbital drift information. *Terra: the EOS flagship*. Consultado el

Sustitución aplicada:

> NASA. 2026. Terra orbital drift information. *Terra: the EOS flagship*. Consultado el

Motivo: Concordancia con NASA(2026); se conserva fecha de consulta.

### 070. Figura 1: cadencia no es tramo de agregación

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 837–842. Línea final: 560.

Texto anterior literal:

> **Figura 1.** Los tres ejes de la unidad de análisis y la cobertura de los seis
> sensores térmicos. Cada sensor se sitúa por su ventana horaria (V1–V4, eje
> horizontal), su resolución espacial (eje vertical, escala logarítmica) y su
> cadencia (tamaño del símbolo). El área sombreada marca las combinaciones no
> disponibles: no existe sensor con cadencia diaria y resolución de 30 m, que es el
> intercambio que el protocolo no puede optimizar.

Sustitución aplicada:

> **Figura 1.** Esquema de ventanas nominales (V1–V4) y rejillas de los productos empleados. Un sensor puede aparecer en varias ventanas; las posiciones no son horas efectivas de adquisiciones emparejadas. Los símbolos tienen igual tamaño y no representan recuentos. Cadencia y agregación temporal se describen en la Tabla 1. La rejilla Landsat de 30 m no es su resolución térmica nativa.

Motivo: El pie llamaba tercer eje a la cadencia cuando el método define tramo de agregación. Se acota ausencia de sensores a los empleados. Tras inspeccionar el generador se corrige también la figura: sus cadencias eran constantes sin fuente y su eje omitía V4. El pie ahora coincide con el esquema revisado.

### 071. Figura 2: el pie corresponde a las dos series dibujadas

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 844. Línea final: 562.

Texto anterior literal:

> **Figura 2.** Pendientes de Sen de la temperatura urbana, la forestal y la SUHI por ciudad y era instrumental (1985–2012 y 2013–2025). Las correlaciones entre ciudades de las pendientes urbana y forestal son r = 0,918 y 0,864. Las tres pendientes se estiman por separado, cada una sobre su propia serie anual.

Sustitución aplicada:

> **Figura 2.** Pendientes de Sen de las temperaturas urbana y forestal por ciudad y era (1985–2012 y 2013–2025), estimadas por separado con al menos ocho años válidos. Las ausencias se dejan sin barra. Las correlaciones entre pendientes son r = 0,918 y 0,864; las pendientes de SUHI, estimadas sobre su propia serie, se resumen en la Tabla 6.

Motivo: El generador no dibuja SUHI, aunque el pie original la anunciaba. Se corrige el pie en lugar de inventar una tercera serie; se ajustan también mínimo de años y tratamiento de ausencias en el código.

### 072. Figura 4: fuente y criterio de rótulos explícitos

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 848–851. Línea final: 566.

Texto anterior literal:

> **Figura 4.** Asociación entre crecimiento relativo del área urbana y tendencia de la SUHI. Pendiente
> de Sen de la SUHI (°C/década, serie completa) frente al factor de crecimiento del
> área impermeable, una ciudad por punto. R² = 0,004 sobre las treinta
> ciudades amazónicas.

Sustitución aplicada:

> **Figura 4.** Asociación entre el factor de crecimiento del área urbana (último / primer año disponible) y la pendiente de Sen de SUHI de la serie completa. Cada punto corresponde a una de treinta ciudades; se rotulan los extremos de ambos ejes para evitar superposición de nombres. R² = 0,004. La figura utiliza los mismos pares por ciudad que la Tabla 7.

Motivo: El generador corregido usa los mismos treinta pares del JSON que Tabla 7, incluido Nauta, y no atribuye 1985 como extremo inicial universal. El pie declara el rotulado parcial; no se eliminan observaciones.

### 073. Figura 5 sin efecto de escala aislado

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 853–857. Línea final: 568.

Texto anterior literal:

> **Figura 5.** Patrón multisensor día–noche. SUHI por ciudad y sensor, separando
> las cuatro ventanas horarias y las dos clases de resolución. De día el valor
> depende de la resolución y las series de 30 m y 1 km no se corroboran entre sí;
> de noche todos los sensores quedan en el mismo orden de magnitud, muy por debajo
> del nivel diurno. El detalle nocturno está en la Figura 7.

Sustitución aplicada:

> **Figura 5.** Niveles diurnos y nocturnos por ciudad y sensor, agrupados por ventanas y rejillas. Los productos difieren también en periodo, máscaras y agregación: el contraste no aísla resolución ni hora. Los niveles nocturnos son menores en el agregado disponible; el detalle y soporte por ciudad se muestran en la Figura 7.

Motivo: El pie no debe restaurar atribuciones a resolución que se retiran del cuerpo.

### 074. Figura 6: clases medidas, no condición ecológica

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 859–862. Línea final: 570.

Texto anterior literal:

> **Figura 6.** Distribución intraurbana de la LST frente a la referencia forestal.
> Para cada ciudad, mediana y percentil 95 del dominio impermeable expresados como
> exceso sobre el bosque de referencia, y fracción del dominio en clases UTFVI no
> degradadas. La amplitud se calcula como mediana de las diferencias anuales emparejadas entre percentil 95 y mediana urbana; no se obtiene restando sus niveles multianuales. La fracción UTFVI se agrega como mediana de las fracciones conjuntas anuales.

Sustitución aplicada:

> **Figura 6.** Mediana y percentil 95 urbanos expresados como exceso sobre bosque, y fracción urbana conjunta en clases UTFVI 1 a 3. La brecha es la mediana de diferencias anuales emparejadas entre percentil 95 y mediana urbana, no la resta de niveles multianuales. El UTFVI suma las tres fracciones de cada año antes de tomar su mediana; su denominación convencional no acredita condición ecológica. Niveles y fracciones se leen con sus respectivos filtros de disponibilidad.

Motivo: Se mantiene agregado correcto y se evita implicar igualdad de muestra con la variante auxiliar 1179 o degradación medida.

### 075. Figura 7 sin ordenamiento térmico de ciudades

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 864–869. Línea final: 572.

Texto anterior literal:

> **Figura 7.** Isla de calor nocturna (3.8). Para cada ciudad, SUHI nocturna de
> ECOSTRESS a 70 m, ASTER a 90 m, MODIS y VIIRS a 1 km, ordenadas por el valor de
> ECOSTRESS, con el número de noches usables de cada sensor fino. Las ciudades sin
> barra de 1 km no resuelven la rejilla gruesa (2.6). El panel inferior enfrenta la
> SUHI diurna a 30 m con la nocturna de ECOSTRESS en las mismas treinta ciudades.
> Las barras de distintos sensores no son medidas pareadas de la misma noche.

Sustitución aplicada:

> **Figura 7.** Productos nocturnos ECOSTRESS a 70 m, ASTER a 90 m, MODIS y VIIRS a 1 km, por ciudad en orden alfabético, con noches contabilizadas de los sensores finos. Una estimación ausente a 1 km puede deberse a soporte insuficiente de máscara o LST (2.6). El panel inferior relaciona el nivel diurno reciente Landsat–Dynamic World, media de cinco a diez años publicables por ciudad, con el nocturno ECOSTRESS en treinta ciudades (r = +0,27). Los productos difieren en fechas y máscaras y no son pares de una misma noche o ciclo diario; la figura no establece un ordenamiento térmico de ciudades.

Motivo: El pie y el generador ordenaban por ECOSTRESS pese a negar fiabilidad de ese orden. Se cambia también el generador a orden alfabético y título descriptivo. Se corrige la palabra barras: SUHI son símbolos; barras son conteos.

### 076. Figura 8 sin años emparejados inexistentes

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 871–877. Línea final: 574.

Texto anterior literal:

> **Figura 8.** Sensibilidad del indicador a la composición de la referencia
> (3.9). Para cada ciudad, diferencia respecto de la referencia anual del nivel
> mediano de la SUHI y de la pendiente de Sen, con tres denominadores
> alternativos restringidos a píxeles persistentes: bosque en todos los años, en
> al menos el 95 % de ellos, y además exclusivamente de tierra firme. El
> numerador, las escenas y los años son los mismos en los cuatro casos. El eje de
> tamaño indica qué fracción de la referencia anual conserva cada subconjunto.

Sustitución aplicada:

> **Figura 8.** Diferencias de nivel y pendiente de SUHI respecto de la referencia anual recalculada, con conjuntos de bosque persistente en todos los años, en al menos el 95 %, y de tierra firme en todos ellos (3.9). Se reutilizan compuestos y numerador anual, pero cada variante recibe su filtro de calidad y puede retener años distintos. El tamaño del símbolo indica soporte espacial conservado. La figura describe los resúmenes disponibles sin aislar composición de selección temporal.

Motivo: El pie prometía mismos años, refutado por conteos y código. pers_c 3 usa todos los años, no 95 % más tierra firme.

### 077. Tabla 1: sigma y representatividad

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 883. Línea final: 580.

Texto anterior literal:

> **Tabla 1.** Ventana horaria nominal, rejilla de representación, cadencia efectiva y forma de agregación por sensor. La columna σ es el ruido interanual estimado sobre las dieciocho ciudades que resuelven las dos escalas (2.1) y no se traduce aquí en una longitud mínima de bloque; la agregación declarada es la que cada serie admite por su cadencia.

Sustitución aplicada:

> **Tabla 1.** Ventana horaria, rejilla, cadencia y agregación. σ es la desviación típica de diferencias entre años consecutivos sobre años comunes de dieciocho ciudades hasta 2021 (2.4); combina variación física y muestreo y no determina un bloque mínimo. Las muestras nocturnas finas son agregados de adquisiciones disponibles, sin representatividad climatológica establecida.

Motivo: Se corrige el significado de sigma en la tabla y se distingue de incertidumbre de recuperación LST.

### 078. Tabla 1: ventana operativa y producto efectivo

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 888–890. Línea final: 585.

Texto anterior literal:

> | ASTER | V3 (~21:17–22:38) | 90 m | 3–12 noches/ciudad (mediana 5); cierra en 2021 | — | climatología |
> | ECOSTRESS | V3–V4 (variable) | 70 m | 3–22 noches/ciudad (mediana 7) | — | climatología |
> | MODIS Terra/Aqua | V2 y V4 | 1 km | diaria (hasta 2021 estable) | 0,295 | serie anual |

Sustitución aplicada:

> | ASTER | V3 (recorte nocturno 2000–2021) | 90 m | 3–12 noches en ciudades con valor (mediana 5) | — | agregado de noches disponibles |
> | ECOSTRESS | V3–V4 (variable) | 70 m | 3–22 noches/ciudad (mediana 7) | — | compuesto de noches disponibles |
> | MODIS Terra/Aqua | V2 y V4 (dos horas por fase) | 1 km | nominal diaria; mezcla de plataformas | 0,295 | serie anual |

Motivo: Se retiran horas extremas no auditables sin inventarios y garantía de estabilidad MODIS hasta 2021. ASTER usa mediana de SUHI por noche; ECOSTRESS contraste del compuesto robusto.

### 079. Tabla 1: totales no son cadencia

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 892. Línea final: 589.

Texto anterior literal:

> | Sentinel-3 SLSTR | V1 (~09 h) y V3 (~21–22 h) | 1 km | diaria (510–1 625 pasadas útiles) | — | quinquenio |

Sustitución aplicada:

> | Sentinel-3 SLSTR | V1 y V3 | 1 km | nominal diaria; soporte por ciudad y fase (Tabla 4) | — | agregado del producto |

Motivo: 510–1625 son totales de pasadas, no cadencia efectiva. Quinquenio contradice Tabla 4(2016–2025); el producto fuente no se adjunta para verificar intervalo exacto.

### 080. Tabla 2: condiciones de comparación

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 894–895. Línea final: 591.

Texto anterior literal:

> **Tabla 2.** Reglas de comparación entre series. La comparación es directa solo si
> coinciden los tres ejes de la unidad de análisis.

Sustitución aplicada:

> **Tabla 2.** Alcance de comparaciones entre productos. Coincidir en ventana y rejilla no basta sin periodos, máscaras, calidad y agregación compatibles.

Motivo: La comparación no depende solo de los tres ejes, como reconoce ya el contenido.

### 081. Tabla 2: describir no equivale a validar

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 899–903. Línea final: 595.

Texto anterior literal:

> | Misma ventana, misma clase de resolución | Sí, directamente | la comparación requiere además años, máscaras y condiciones de muestreo compatibles; el acuerdo no demuestra equivalencia |
> | Misma ventana, distinta resolución | No en nivel | declarar ambas por separado; el valor grueso no corrobora el fino (+5,12 a 30 m frente a +2,29 a 1 km) |
> | Distinta ventana, misma resolución | Solo con desfase declarado | medir el desfase, no suponerlo: entre V1 y V2 va de +1,6 °C a −0,9 °C según la ciudad |
> | Distinta ventana y distinta resolución | No | no se comparan |
> | V3 frente a V4 | Contraste descriptivo | las medianas reportadas abarcan 0,25 °C; esto no constituye una prueba de equivalencia |

Sustitución aplicada:

> | Misma ventana y rejilla | Condicionada | emparejar años, máscaras, agregación y calidad; acuerdo no prueba equivalencia |
> | Misma ventana, distinta resolución | Descriptiva | +5,12 y +2,29 °C comparan productos con diferencias adicionales a rejilla |
> | Distinta ventana, misma rejilla | Descriptiva | sin controlar otros soportes no se aísla la hora |
> | Distinta ventana y rejilla | Descriptiva | declarar diferencias de soporte; el contraste no valida ambos productos |
> | V3 frente a V4 | Descriptiva | rango de 0,19 °C entre medianas de cuatro sensores en siete ciudades; no prueba equivalencia |

Motivo: «No se comparan» contradice las comparaciones centrales. Se distingue contraste descriptivo de validación y se corrige 0,25->0,19 conforme al CSV actual.

### 082. Tabla 4: muestra y SE pendientes de trazabilidad

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 944–946. Línea final: 640.

Texto anterior literal:

> **Tabla 4.** Serie paralela de Sentinel-3 SLSTR (1 km, 2016–2025): celdas de 1 km
> por dominio, pasadas usables, SUHI y error típico por fase. Las ciudades sin
> celdas forestales de 1 km no son resolubles a esta resolución.

Sustitución aplicada:

> **Tabla 4.** Resumen disponible Sentinel-3 SLSTR a 1 km para una selección de ciudades y ambas fases. Se reportan celdas, pasadas, SUHI y error típico (SE) del producto. El periodo efectivo por ciudad y fase y el cálculo de SE deben verificarse con registros de entrada; pasadas no equivalen a observaciones independientes. Los valores no se extrapolan a treinta ciudades.

Motivo: Faltan S3_SLSTR_product.json y series. El periodo 2016–2025 y la incertidumbre no se verifican desde la tabla; se declaran pendientes sin inventar otras cifras.

### 083. Tabla 6: pendientes y agregados no aditivos

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 971–975. Línea final: 665.

Texto anterior literal:

> **Tabla 6.** Descomposición de la tendencia diurna por era instrumental del
> registro Landsat. Todas las cifras son pendientes de Sen y todos los agregados
> son medianas sobre las ciudades amazónicas con al menos ocho años válidos en la era (2.9), que son veintinueve en L5/L7 y treinta en L8/L9. El cociente de
> medianas es descriptivo y no un factor de amplificación; el acoplamiento es la correlación de
> Pearson entre ciudades de sus dos pendientes.

Sustitución aplicada:

> **Tabla 6.** Pendientes de Sen estimadas por separado y agregados por era Landsat. Las pendientes se resumen por su mediana entre veintinueve ciudades en L5/L7 y treinta en L8/L9, con al menos ocho años válidos (2.9). Se incluyen cociente de medianas forestal/urbana, correlación de Pearson entre pendientes y recuentos de signos positivos. Las tres pendientes no son aditivas; el cociente es descriptivo, sin representar contribución ni amplificación física.

Motivo: No todas las cifras son pendientes: hay r,porcentajes y conteos. El cociente 46/18 se verifica pero no se presenta como reparto 69/31 ni amplificación.

### 084. Tabla 7: extremos de cobertura y pendientes son cálculos distintos

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 986–993. Línea final: 676.

Texto anterior literal:

> **Tabla 7.** Hipótesis de cobertura contrastadas frente a la tendencia de la SUHI
> entre ciudades. La variable dependiente es la pendiente de Sen de la SUHI sobre
> la serie completa; los predictores se calculan entre el primer y el último año
> disponibles de cada ciudad. R² de la regresión simple sobre las treinta
> ciudades amazónicas. El modelo de panel de área impermeable y temperatura del
> bosque sobre las 269 observaciones ciudad-año alcanza R² = 0,115, con
> coeficientes estandarizados de 0,112 y 0,277; mide la asociación DENTRO de cada
> ciudad y no entre ciudades, que es lo que contrasta esta tabla.

Sustitución aplicada:

> **Tabla 7.** Asociaciones entre métricas de cobertura y pendiente de Sen de SUHI de la serie principal, una observación por ciudad (n = 30). Factor de crecimiento y pérdida acumulada se calculan entre extremos disponibles; cambios decenales de área mediante pendientes de Sen de series anuales, expresadas por década. Los periodos de cobertura y temperatura pueden diferir entre ciudades. El panel auxiliar de 3.3 usa anomalías de la serie reciente Dynamic World y no es el análisis de esta tabla.

Motivo: build_cifras_manuscrito.py usa factor primer/último y sen_urb/sen_bos de series de área. No todos los predictores usan solo extremos. El panelDW no es la regresión entre ciudades de la serie larga.

### 085. Tabla 8: emparejamiento solo por ciudad

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 1002–1006. Línea final: 685.

Texto anterior literal:

> **Tabla 8.** Contraste entre fases y clases de resolución. La comparación diurna
> 30 m frente a 1 km es pareada sobre las dieciocho ciudades que resuelven ambas
> escalas (2.1); las cifras nocturnas son las medianas de cada sensor sobre su
> propia muestra —treinta ciudades en ECOSTRESS, veintiocho en ASTER, dieciocho en
> MODIS y ocho en VIIRS— y no son pareadas entre sí.

Sustitución aplicada:

> **Tabla 8.** Niveles agregados de productos diurnos y nocturnos. Los diurnos usan dieciocho ciudades comunes pero difieren en periodo, máscaras y agregación (3.7), sin estimar un efecto aislado de resolución. Las medianas nocturnas corresponden a treinta ciudades con ECOSTRESS, veintiocho con ASTER, dieciocho con MODIS y ocho con VIIRS. Solo el rango de los cuatro sensores usa las siete ciudades comunes; no hay emparejamiento por noche.

Motivo: Se evita que «pareada» se interprete como mismas observaciones y soportes.

### 086. Figura 2: mínimo de años coherente con Tabla 6

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 150. Línea final: 150.

Texto anterior literal:

> def pendientes_por_era(ser, idx, min_anios=6):

Sustitución aplicada:

> def pendientes_por_era(ser, idx, min_anios=8):

Motivo: Seis años en el generador contradecía el mínimo operativo de ocho del estimador tabulado. Se unifica sin cambiar las pendientes numéricas de la muestra actual.

### 087. Figura 1: ventanas coherentes y cadencias sin procedencia explícita

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 165. Línea final: 165.

Texto anterior literal:

> def fig1():
>     """Los tres ejes de la unidad de analisis y lo que no existe."""
>     fig, ax = plt.subplots(figsize=(8.4, 5.2))
>     # (etiqueta, hora central, resolucion m, pasadas utiles/decada, color)
>     S = [("Landsat 5/7/8/9", 10.2, 30, 85, "#2980b9"),
>          ("ECOSTRESS", 23.0, 70, 90, "#8e44ad"),
>          ("ASTER", 22.0, 90, 60, "#d35400"),
>          ("MODIS Terra/Aqua", 13.2, 1000, 3000, "#16a085"),
>          ("VIIRS", 13.4, 1000, 3000, "#27ae60"),
>          ("Sentinel-3 SLSTR", 9.3, 1000, 3000, "#c0392b"),
>          ("Sentinel-3 SLSTR ", 21.6, 1000, 3000, "#c0392b")]
> 
>     # region imposible: cadencia alta y resolucion fina a la vez
>     ax.axhspan(20, 150, xmin=0, xmax=1, color="#bdc3c7", alpha=0.22, zorder=0)
>     ax.text(16.6, 55, "sin sensor con cadencia diaria\na esta resolución",
>             fontsize=8.5, color="#5d6d7e", ha="center", style="italic",
>             zorder=1)
> 
>     for etq, h, res, cad, col in S:
>         ax.scatter(h, res, s=18 + cad / 6.0, color=col, alpha=0.78,
>                    edgecolor="white", linewidth=1.1, zorder=3)
>         ax.annotate(etq.strip(), (h, res), xytext=(0, -17 if res > 150 else 13),
>                     textcoords="offset points", ha="center", fontsize=8.2,
>                     color=col, fontweight="semibold", zorder=4)
> 
>     for x0, x1, etq in ((9.0, 10.6, "V1"), (12.8, 13.8, "V2"),
>                         (21.0, 23.6, "V3"), (0.0, 2.0, "V4")):
>         if x1 <= 2.5:
>             continue
>         ax.axvspan(x0, x1, color="#f39c12", alpha=0.08, zorder=0)
>         ax.text((x0 + x1) / 2, 2100, etq, ha="center", fontsize=9.5,
>                 color="#b9770e", fontweight="bold")
> 
>     ax.set_yscale("log")
>     ax.set_ylim(18, 2600)
>     ax.set_xlim(8, 24.5)
>     ax.set_yticks([30, 70, 90, 1000])
>     ax.set_yticklabels(["30 m", "70 m", "90 m", "1 km"])
>     ax.set_xlabel("Hora local de paso")
>     ax.set_ylabel("Resolución espacial")
>     ax.set_title("Los tres ejes de la unidad de análisis\n"
>                  "(el tamaño del símbolo es la cadencia: pasadas útiles por década)",
>                  fontsize=10.5)
>     ax.grid(alpha=0.25, linestyle=":")
>     for s in ("top", "right"):
>         ax.spines[s].set_visible(False)
>     guarda(fig, "fig1_tres_ejes")

Sustitución aplicada:

> def fig1():
>     """Esquema de ventanas nominales y rejillas de representación."""
>     fig, ax = plt.subplots(figsize=(8.4, 5.2))
>     # Ventanas del manuscrito; no son observaciones horarias ni recuentos medidos.
>     datos = [("Landsat", 1, 30, "#2980b9", (0, -20)),
>              ("ECOSTRESS", 2, 70, "#8e44ad", (-20, -20)),
>              ("ECOSTRESS", 3, 70, "#8e44ad", (0, -20)),
>              ("ASTER", 2, 90, "#d35400", (20, 12)),
>              ("MODIS", 1, 1000, "#16a085", (-20, 12)),
>              ("VIIRS", 1, 1000, "#27ae60", (20, -20)),
>              ("MODIS", 3, 1000, "#16a085", (-20, 12)),
>              ("VIIRS", 3, 1000, "#27ae60", (20, -20)),
>              ("Sentinel-3", 0, 1000, "#c0392b", (0, 12)),
>              ("Sentinel-3", 2, 1000, "#c0392b", (0, 12))]
>     for nombre, ventana, rejilla, color, offset in datos:
>         ax.scatter(ventana + offset[0] / 400.0, rejilla, s=60, color=color, edgecolor="white", zorder=3)
>         ax.annotate(nombre, (ventana, rejilla), xytext=offset,
>                     textcoords="offset points", ha="center", fontsize=8.2, color=color)
>     ax.set_yscale("log")
>     ax.set_ylim(18, 2600)
>     ax.set_xlim(-0.45, 3.45)
>     ax.set_xticks(range(4))
>     ax.set_xticklabels(["V1", "V2", "V3", "V4"])
>     ax.set_yticks([30, 70, 90, 1000])
>     ax.set_yticklabels(["30 m", "70 m", "90 m", "1 km"])
>     ax.set_xlabel("Ventana nominal de adquisición")
>     ax.set_ylabel("Rejilla de representación")
>     ax.set_title("Ventanas nominales y rejillas de los productos empleados\n"
>                  "La cadencia y la agregación temporal se describen en la Tabla 1", fontsize=10.5)
>     ax.grid(alpha=0.25, linestyle=":")
>     for lado in ("top", "right"):
>         ax.spines[lado].set_visible(False)
>     guarda(fig, "fig1_tres_ejes")

Motivo: La figura original situaba Landsat dentro de V1 mientras Tabla 1 dice V2, omitía V4 por xlim 8–24, representaba MODIS solo hacia 13 h y asignaba cadencias 85/90/60/3000 literales sin fuente. Se sustituye por un esquema de ventanas y rejillas con símbolos iguales; no necesita inventarios nuevos ni finge datos de cadencia. Tabla 1 conserva la información temporal. Se separan ligeramente símbolos de igual ventana y rejilla para evitar su ocultamiento, sin interpretar ese desplazamiento como hora medida.

### 088. Figura 2: ausencias urbanas no son ceros

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 226. Línea final: 212.

Texto anterior literal:

> vi = [(p_imp[c][k] or 0) * 10 for c in orden]

Sustitución aplicada:

> vi = [p_imp[c][k] * 10 if p_imp[c][k] is not None else np.nan for c in orden]

Motivo: Una pendiente no estimable no debe representarse como pendiente nula, especialmente Nauta en la primera era.

### 089. Figura 2: ausencias forestales no son ceros

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 227. Línea final: 213.

Texto anterior literal:

> vb = [(p_bos[c][k] or 0) * 10 for c in orden]

Sustitución aplicada:

> vb = [p_bos[c][k] * 10 if p_bos[c][k] is not None else np.nan for c in orden]

Motivo: Misma corrección para temperatura forestal; las ausencias permanecen como huecos.

### 090. Figura 2: título descriptivo

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 244. Línea final: 230.

Texto anterior literal:

> fig.suptitle("Las dos superficies se calientan, y lo hacen acopladas\n"
>                  "Pendientes estimadas DENTRO de cada era instrumental",

Sustitución aplicada:

> fig.suptitle("Pendientes urbana y forestal por ciudad\n"
>                  "Estimaciones por era instrumental; las ausencias no son ceros",

Motivo: El título original podía generalizar calentamiento a todas las ciudades pese a pendientes negativas o ausentes.

### 091. Figura 4: mismas treinta ciudades y estimando que Tabla 7

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 323. Línea final: 309.

Texto anterior literal:

>     imp = {}
>     for r in lee("drivers_cobertura_multiciudad.csv"):
>         a, v = f(r["anio"]), f(r["impermeable_ha"])
>         if None not in (a, v):
>             imp.setdefault(r["ciudad"], {})[int(a)] = v
> 
>     xs, ys, et, cl = [], [], [], []
>     for c, por_anio in imp.items():
>         if c not in ser or not por_anio:
>             continue
>         a0, a1 = min(por_anio), max(por_anio)
>         if por_anio[a0] <= 0:
>             continue
>         # Tendencia de la SUHI sobre la SERIE COMPLETA, que es la definicion del
>         # protocolo: por ser una DIFERENCIA, la SUHI si puede cruzar el escalon
>         # instrumental de 2013 (+0.02 C), al contrario que las de nivel (8.8).
>         a = sorted(ser[c])
>         if len(a) < 10:
>             continue
>         s = sen([float(y) for y in a], [ser[c][y][2] for y in a])
>         if s is None:
>             continue
>         xs.append(por_anio[a1] / por_anio[a0])
>         ys.append(s * 10)
>         et.append(NOMBRE[c])
>         cl.append("#7f8c8d" if c in CONTROLES else "#c0392b")
> 
>     xs, ys = np.array(xs), np.array(ys)

Sustitución aplicada:

>     fuente = cifras()["cobertura"]["por_ciudad"]
>     filas = [(c, r) for c, r in sorted(fuente.items())
>              if c in ESTUDIO and r.get("factor_urb") is not None
>              and r.get("sen_suhi") is not None]
>     xs = np.array([r["factor_urb"] for c, r in filas])
>     ys = np.array([r["sen_suhi"] for c, r in filas])
>     et = [NOMBRE[c] for c, r in filas]
>     cl = ["#c0392b"] * len(filas)
> 

Motivo: La figura leía un CSV de áreas ausente del paquete y volvía a estimar pendientes con mínimo diez: excluía Nauta(nueve años), mientras Tabla 7 usa treinta. Ahora consume los vectores por ciudad del JSON que originan R²=0,004, verificados desde sus pares, sin duplicar filtros ni exigir el CSV ausente.

### 092. Figura 4: etiquetas legibles sin ocultar puntos

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 354. Línea final: 321.

Texto anterior literal:

>     for x, y, e in zip(xs, ys, et):
>         ax.annotate(e, (x, y), xytext=(6, 4), textcoords="offset points",
>                     fontsize=8.1, color="#2c3e50")

Sustitución aplicada:

>     # Rotular extremos; las treinta etiquetas se solapaban en el núcleo del gráfico.
>     extremos = {int(np.argmin(xs)), int(np.argmax(xs)),
>                 int(np.argmin(ys)), int(np.argmax(ys))} if len(xs) else set()
>     for i in sorted(extremos):
>         ax.annotate(et[i], (xs[i], ys[i]), xytext=(6, 4), textcoords="offset points",
>                     fontsize=8.1, color="#2c3e50")

Motivo: El render comprobado superponía numerosos nombres. Se rotulan solo extremos de ambos ejes; los treinta puntos y la regresión permanecen idénticos. El pie declara el criterio.

### 093. Figura 4: extremo inicial correcto

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 366. Línea final: 336.

Texto anterior literal:

> Factor de crecimiento del área impermeable (último año / 1985)

Sustitución aplicada:

> Factor de crecimiento del área impermeable (último / primer año disponible)

Motivo: El código tomaba primer año disponible, pero el eje decía 1985: una cifra correcta con definición incorrecta.

### 094. Figura 7 en orden alfabético

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 515. Línea final: 485.

Texto anterior literal:

> base.sort(key=lambda x: -(f(x["noche_ecostress70m"])))

Sustitución aplicada:

> base.sort(key=lambda x: NOMBRE.get(x["ciudad"], x["ciudad"]).casefold())

Motivo: El orden de las estimaciones nocturnas no es estable; se alinea código y pie.

### 095. Figura 7: dispersión legible sin etiquetas superpuestas

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 570. Línea final: 540.

Texto anterior literal:

>     for i in ok:
>         axd.annotate(NOMBRE[base[i]["ciudad"]], (xs[i], ys[i]), xytext=(5, 3),
>                      textcoords="offset points", fontsize=7.4, color="#2c3e50")

Sustitución aplicada:

>     # Las ciudades se identifican en el panel superior; se evita solapar etiquetas.

Motivo: La comprobación visual del render local mostró numerosos nombres superpuestos en el panel inferior. Las treinta ciudades siguen identificadas arriba; se conserva todo punto y la correlación.

### 096. Figura 7 identifica la serie diurna

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 581. Línea final: 549.

Texto anterior literal:

> axd.set_xlabel("SUHI diurna, Landsat 30 m (°C)")

Sustitución aplicada:

> axd.set_xlabel("SUHI diurna reciente, Landsat-Dynamic World 30 m (°C)")

Motivo: El panel usa DW reciente, no la serie principal MapBiomas 1985–2025.

### 097. Figura 7 sin conclusión de rango ni mecanismo

Archivo: `codigo/fig_articulo_raet.py`. Línea original: 586. Línea final: 554.

Texto anterior literal:

> axd.set_title("La noche no es una versión atenuada del día: la ciudad con "
>                   "más SUHI diurna no es la que más tiene de noche",

Sustitución aplicada:

> axd.set_title("Asociación descriptiva entre productos con distinto soporte temporal y espacial",

Motivo: Una correlación débil no prueba ausencia de atenuación ni permite un ranking de ciudades.

## Pendientes que requieren datos o decisiones del autor

Las cautelas textuales de estos puntos ya se aplicaron cuando correspondía. Lo pendiente es la corrección analítica o documental indicada; no se han inventado resultados para cerrarla. Los textos de sustitución siguientes son propuestas condicionadas al recálculo y no forman parte del manuscrito.

### P01. PENDIENTE — Sensibilidad al descarte por signo de SUHI

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 628–628.

Texto anterior literal:

> Los agregados dependen del criterio de selección de años. Admitimos los estados publicable y valido, pero el control físico también descarta valores según umbrales de SUHI y de temperatura forestal. Una SUHI positiva no es una necesidad de la definición, y esa selección requiere una sensibilidad independiente del resultado. El umbral de 1000 píxeles del generador de referencia solo registra los años de soporte insuficiente y no los excluye por sí mismo; decidimos excluir Quillabamba del universo (2.1) al comprobar que ese registro afectaba a casi todos sus años y no a un episodio.

Sustitución analítica propuesta, no aplicada:

> Tras un control de nubes independiente del signo del contraste, el rango de niveles y las pendientes resultan [resultados recalculados], con [comparación e incertidumbre].

Por qué no se aplica y qué falta: Necesita rásteres o valores anuales previos al descarte, escenas retenidas/rechazadas y banderas con motivos. Algunas filas de series/ ya han perdido los valores; no basta reclasificarlas. Debe cuantificarse el cambio en niveles, signos, pendientes e inferencia. Este punto afecta a toda afirmación de positividad y tendencia, no solo a ciudades próximas a cero.

### P02. PENDIENTE — Sensibilidad forestal con años comunes y línea base reconciliada

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 493–548.

Texto anterior literal:

> Definimos la referencia por un dominio geométrico fijo y un test de cobertura
> anual (2.2), de modo que su geografía no cambia pero su composición sí. Conviene
> por tanto medir cuánto de lo que reportamos depende de esa composición, y obtenemos la
> medida manteniendo constantes el numerador, las escenas y los años, y
> variando únicamente el conjunto de píxeles que hace de denominador.
> 
> El dominio no es forestal de manera uniforme a lo largo del registro. Solo el
> 35 % de su superficie está clasificada como bosque en todos los años disponibles
> —con un rango entre ciudades del 4 % al 75 %—, y la cobertura que ocupa el resto
> en los años en que no es bosque es, en las treinta ciudades, mayoritaria y
> sistemáticamente mosaico agropecuario. La referencia anual excluye esos píxeles
> del año en que no son bosque y los readmite cuando vuelven a serlo, lo que
> mantiene la coherencia con el numerador pero hace que el conjunto no sea el
> mismo de un año a otro.
> 
> Contrastamos por ello tres denominadores alternativos construidos con el mismo
> producto y restringidos a píxeles persistentes: los que son bosque en todos los
> años del registro, los que lo son en al menos el 95 % de ellos, y los que además
> pertenecen exclusivamente a la clase de tierra firme. Los tres son subconjuntos
> de la referencia anual y conservan entre el 29 % y el 45 % de su tamaño mediano,
> de modo que la comparación cambia composición y soporte a la vez: el aumento de
> homogeneidad se paga con una pérdida de muestra que ninguno de los tres evita.
> 
> El nivel del indicador depende de esa elección en una magnitud del orden de dos
> a tres décimas de grado, y en un sentido definido. Con el subconjunto persistente
> la SUHI mediana sube +0,23 °C respecto de la referencia anual, con el mismo
> signo en veintiocho de las veintinueve ciudades comparables, porque la referencia
> persistente es 0,18 °C más fría. Exigir el 95 % de persistencia da +0,23 °C, en
> las veintinueve, y restringir además a tierra firme da +0,32 °C sobre las
> veintiocho que conservan soporte suficiente. La
> dirección es la esperable si los píxeles que entran y salen de la clase forestal
> son en promedio más cálidos que el bosque que permanece, pero la magnitud
> también incorpora el cambio de soporte, y con estos datos ambos efectos no se
> separan.
> 
> La tendencia es considerablemente menos sensible que el nivel, sin ser inmune.
> Las pendientes de Sen estimadas con la referencia anual y con cada subconjunto
> correlacionan entre 0,936 y 0,949 a lo largo de las ciudades, el cambio mediano
> por ciudad no llega a cinco centésimas de grado por década, y el signo coincide
> en veinticuatro a veintiséis de las veintiocho o veintinueve ciudades comparables.
> Los desacuerdos se concentran donde cabría esperarlos: de seis a siete ciudades
> superan una décima y media de grado por década de diferencia, y los cambios de
> signo ocurren en ciudades cuya pendiente es próxima a cero con cualquiera de los
> denominadores. Lo que esta comparación sostiene es, por tanto, que el orden de
> magnitud y el signo predominante de las tendencias no son un producto de la
> definición del denominador, y que las pendientes individuales de las ciudades con
> contraste débil no deben leerse como resultados firmes.
> 
> Tres límites de esta sensibilidad deben declararse. El primero es que los cuatro
> denominadores proceden del mismo clasificador, de modo que un sesgo común a todas
> sus clases no se detecta por esta vía y exigiría un producto de cobertura
> independiente. El segundo es que persistencia es un criterio de cobertura y no de
> estado: un píxel clasificado como bosque todos los años puede haberse degradado
> sin cambiar de clase, y en ese caso ninguno de los subconjuntos lo excluye. El
> tercero es que estas comparaciones no llevan intervalos de incertidumbre, así que
> describen la dispersión entre denominadores sin contrastarla formalmente.

Sustitución analítica propuesta, no aplicada:

> Sobre la intersección de fechas válidas, manteniendo compuestos y numerador, la diferencia atribuible a cada selección forestal es [estimación e intervalo].

Por qué no se aplica y qué falta: Necesita suhi_persistente.csv de cada ciudad, flags por variante, máscaras, conteos de escenas y detalle de reconstrucción de cobertura. El resumen filtra cada variante por separado y min_n=10; la principal usa min_n=8. La línea base tampoco reproduce Tabla 3. Hay que reconciliar ambas y después medir diferencia de nivel y pendiente, incluida temperatura forestal. No se propone volver a la referencia histórica.

### P03. PENDIENTE — Persistencia sobre el dominio geométrico declarado

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 499–512.

Texto anterior literal:

> El dominio no es forestal de manera uniforme a lo largo del registro. Solo el
> 35 % de su superficie está clasificada como bosque en todos los años disponibles
> —con un rango entre ciudades del 4 % al 75 %—, y la cobertura que ocupa el resto
> en los años en que no es bosque es, en las treinta ciudades, mayoritaria y
> sistemáticamente mosaico agropecuario. La referencia anual excluye esos píxeles
> del año en que no son bosque y los readmite cuando vuelven a serlo, lo que
> mantiene la coherencia con el numerador pero hace que el conjunto no sea el
> mismo de un año a otro.
> 
> Contrastamos por ello tres denominadores alternativos construidos con el mismo
> producto y restringidos a píxeles persistentes: los que son bosque en todos los
> años del registro, los que lo son en al menos el 95 % de ellos, y los que además
> pertenecen exclusivamente a la clase de tierra firme. Los tres son subconjuntos
> de la referencia anual y conservan entre el 29 % y el 45 % de su tamaño mediano,

Sustitución analítica propuesta, no aplicada:

> Dentro de mask_bosque_ref_dominio.tif, la fracción persistentemente forestal es [mediana y rango], con [soporte por variante].

Por qué no se aplica y qué falta: El 35 % viene de mask_bosque_ref_fijo.tif, no de toda la geometría anual. Hacen falta dominio geométrico, etiquetas MapBiomas anuales y máscaras persistentes recalculadas en ese dominio. Su omisión deja sin justificar la lectura del 35 % como propiedad de toda la referencia; se ha retirado esa lectura, sin recomendar reintroducir el histórico.

### P04. PENDIENTE — Separación del efecto espacial y horario multisensor

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 437–449.

Texto anterior literal:

> De día el nivel del indicador depende de la escala a la que se observe. Sobre las
> dieciocho ciudades que resuelven ambas series, la SUHI mediana es +5,12 °C a 30 m
> y +2,29 °C a 1 km: la celda gruesa diluye a algo menos de la mitad un contraste
> que se concentra en el núcleo impermeable. Las dos series no se corroboran
> mutuamente porque no miden la misma magnitud, y por eso ninguna cifra de una
> sustituye a la otra en este trabajo.
> 
> Sentinel-3 SLSTR aporta dos combinaciones que ningún otro sensor ofrece
> simultáneamente (Tabla 4): la ventana V3 con cadencia diaria —ASTER proporciona
> unas pocas noches usables por década y además se cierra en 2021 por la deriva de
> Terra— y la ventana V1 a 1 km, que junto a MODIS a ~13 h permite separar el
> efecto de la hora del de la resolución. Mantenemos ambas como series paralelas
> sin fusionarlas.

Sustitución analítica propuesta, no aplicada:

> Con iguales fechas, máscaras y estadísticos, agregar la misma LST a ambas rejillas modifica SUHI en [estimación e intervalo]; el contraste de sensores simultáneos produce [resultado].

Por qué no se aplica y qué falta: Necesita rásteres y adquisiciones emparejadas, máscaras equivalentes, rejillas y controles de calidad. El resumen de niveles usa DW reciente y medias MODIS de otro periodo; no identifica dilución espacial ni horario. Un ensayo de agregación del mismo campo térmico es diferente de comparar sensores, y debe distinguirse.

### P05. PENDIENTE — Comparación día/noche homogénea y representativa

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 479–489.

Texto anterior literal:

> La comparación entre fases exige fijar el numerador, porque de día y de noche los
> dominios impermeables difieren (2.5). Con el numerador fijo, el cociente
> noche/día va de 0,05 a 0,16 con mediana de 0,10 en las diez ciudades que
> conservan el par homogéneo. En las mismas treinta ciudades, la mediana diurna a
> 30 m es +4,78 °C frente a +0,24 °C de ECOSTRESS, un cinco por ciento, y la
> correlación entre ambas fases a través de las ciudades es débil (r = +0,27): la
> ciudad con más SUHI de día no es la que más tiene de noche. La SUHI amazónica es,
> en esta muestra, un fenómeno diurno con un residuo nocturno positivo pero no
> proporcional, lo que es compatible con que de día domine el calentamiento
> radiativo del núcleo impermeable y de noche el almacenamiento térmico, que
> depende de otras propiedades de la superficie.

Sustitución analítica propuesta, no aplicada:

> En fechas y dominios comparables, el cociente noche/día es [estimación e intervalo] sobre [n ciudades y adquisiciones], sin selección por el signo del resultado.

Por qué no se aplica y qué falta: Necesita fechas, horas, estaciones, noches por año y por sensor, máscaras y los productos por ciudad que originan el CSV. Para sostener una climatología hace falta evaluar representatividad y variación de la muestra; la mera cobertura de treinta ciudades no basta. Si se conserva selección por señal/signo, debe reportarse como estimando condicionado, no regional. Las cifras descriptivas de 3.8 sí están reproducidas.

### P06. PENDIENTE — Matriz y salida del panel DW reciente

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 347–354.

Texto anterior literal:

> Un modelo de panel de área impermeable y temperatura del bosque sobre las 269
> observaciones ciudad-año de las treinta ciudades alcanza R² = 0,115, con
> coeficientes estandarizados de 0,112 para el área impermeable y 0,277 para el
> término forestal. Las correlaciones de Spearman sobre el panel son del mismo
> orden: ρ = 0,279 con el área y ρ = 0,311 con la temperatura del bosque, ambas con p < 10⁻⁴ bajo el contraste reportado; su interpretación requiere considerar la dependencia temporal y entre ciudades. Por ciudad
> el signo no es consistente: la correlación entre SUHI y área impermeable va de
> ρ = −0,45 en San Ramón a ρ = +0,86 en Segunda Jerusalén, y es significativa al
> 5 % en cuatro de las treinta.

Sustitución analítica propuesta, no aplicada:

> Sobre [matriz pública y n comprobado], las asociaciones internas son [coeficientes e intervalos con dependencia temporal/espacial].

Por qué no se aplica y qué falta: Necesita drivers_stats.json, resumen_anual_dw.csv por ciudad, áreas derivadas de máscaras, fechas, flags y matriz 269×variables. El código muestra centrado y estandarización, pero no permite verificar cifras sin entradas. No atribuir causalmente el coeficiente forestal: la referencia forma parte de la respuesta.

### P07. PENDIENTE — Variación interanual, frecuencias y ensayos de composición

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 292–318.

Texto anterior literal:

> La Tabla 1 resume, por sensor, la ventana horaria nominal, la rejilla de representación, la cadencia y la forma de agregación. Las intervenciones ensayadas sobre la composición del compuesto no mostraron una reducción de ruido superior al umbral reportado para este diseño; ello no demuestra insensibilidad general a la selección de escenas o píxeles. Ocho intervenciones distintas
> sobre la composición del compuesto —selección de escenas, criterios de nube,
> ventanas de meses, mínimos de píxeles— no redujeron el ruido por encima del
> ~10 % detectable con este diseño. El paso de 30 m a 1 km, en cambio, reduce el
> nivel a menos de la mitad: sobre las dieciocho ciudades que resuelven ambas
> escalas, la SUHI diurna mediana es +5,12 °C a 30 m y +2,29 °C a 1 km. Siete
> ciudades no conservan ninguna celda de 1 km mayoritariamente forestal, de modo
> que a esa resolución carecen de referencia natural (2.1). Calculamos las cifras de ruido de
> este apartado sobre esas mismas dieciocho ciudades, que es la
> condición que impone el carácter pareado de la comparación.
> 
> Los ensayos reportados no identificaron una reducción adicional de la varianza por las intervenciones consideradas. La cadencia de adquisición y la resolución condicionan el muestreo, pero estos ensayos no agotan las posibles decisiones de diseño.
> 
> El cociente entre el ruido interanual de las dos series es del orden que predice
> el muestreo puro, pero el contraste no admite una lectura más fina. Landsat
> aporta una mediana de 10,5 observaciones por año y MODIS 129,8; si el ruido
> fuese únicamente error de muestreo, el cociente de los ruidos debería ser
> √(129,8/10,5) = 3,52, y el cociente de las medianas observadas es 3,87, un 10 %
> por encima. Esa comparación de medianas, sin embargo, oculta la dispersión que
> importa: calculada ciudad por ciudad, la desviación respecto de la predicción va
> de −67 % en Juanjuí a +68 % en Nueva Cajamarca, con mediana de +19 % y signo
> positivo en once de las dieciocho ciudades. El acuerdo entre dos medianas tomadas por separado no
> constituye por tanto evidencia de que el error de muestreo agote el ruido
> interanual; lo que el contraste establece es el orden de magnitud, y no permite
> descartar una contribución de variabilidad física o de composición del compuesto
> por encima del muestreo. La magnitud de esa contribución queda sin acotar con
> este registro.

Sustitución analítica propuesta, no aplicada:

> En años comunes y con igual definición de muestreo, la variación de diferencias consecutivas es [valor e intervalo]; los ensayos de composición producen [cambio e incertidumbre].

Por qué no se aplica y qué falta: Necesita ruido_landsat_modis.csv y FUENTES.json, series MODIS y conteos por año, resultados de las ocho intervenciones y un cálculo de potencia si se quiere volver a afirmar detectable 10 %. El JSON conserva sigma agregada pero no frecuencias ni desviaciones por ciudad. Los extremos retirados no pueden reconstruirse de las series Landsat solas.

### P08. PENDIENTE — Tabla 4 y errores típicos Sentinel-3

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 944–959.

Texto anterior literal:

> **Tabla 4.** Serie paralela de Sentinel-3 SLSTR (1 km, 2016–2025): celdas de 1 km
> por dominio, pasadas usables, SUHI y error típico por fase. Las ciudades sin
> celdas forestales de 1 km no son resolubles a esta resolución.
> 
> | Ciudad | Celdas urb. / bosque | V1 (día) n | V1 SUHI ± SE (°C) | V3 (noche) n | V3 SUHI ± SE (°C) |
> |---|---:|---:|---:|---:|---:|
> | Pucallpa | 104 / 833 | 997 | +4,12 ± 0,05 | 1 625 | +0,72 ± 0,02 |
> | Yurimaguas | 13 / 761 | 753 | +3,89 ± 0,06 | 1 308 | +0,69 ± 0,02 |
> | Puerto Maldonado | 33 / 815 | 959 | +3,26 ± 0,05 | 1 607 | +0,40 ± 0,02 |
> | Tarapoto | 51 / 6 | 510 | +3,19 ± 0,07 | 903 | +0,25 ± 0,03 |
> | Moyobamba | 28 / 78 | 939 | +3,11 ± 0,05 | 1 322 | +0,56 ± 0,03 |
> | Nueva Cajamarca | 23 / 58 | 827 | +2,83 ± 0,05 | 1 192 | −0,27 ± 0,04 |
> | Rioja | 28 / 68 | 928 | +2,81 ± 0,04 | 1 314 | +0,13 ± 0,03 |
> | Iquitos | 75 / 1 187 | 646 | +2,78 ± 0,05 | 969 | +0,20 ± 0,02 |
> | Tocache | 10 / 126 | 852 | +2,44 ± 0,04 | 1 319 | +0,29 ± 0,03 |
> | Tingo María | 13 / 18 | 752 | +1,77 ± 0,04 | 1 049 | −0,06 ± 0,05 |

Sustitución analítica propuesta, no aplicada:

> Para el periodo efectivo [fechas] por fase, el nivel y su incertidumbre ajustada por dependencia son [valores reproducidos].

Por qué no se aplica y qué falta: Necesita S3_SLSTR_product.json y S3_SLSTR_inventory.csv por ciudad, fechas de NetCDF y máscara/rejilla. El CSV resumen reproduce nueve pares ASTER–S3 y varios niveles, pero no los conteos de celdas, pasadas y todos los SE de Tabla 4. El periodo 2016–2025 es valor por defecto del descargador, no prueba de cobertura efectiva de cada producto.

### P09. PENDIENTE — Verificar diagnóstico de Quillabamba y elección de soporte

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 118–127.

Texto anterior literal:

> Una localidad más queda fuera por el soporte de su referencia y no por su
> geografía. Quillabamba cumple los criterios del universo, pero su dominio
> forestal de referencia es de 661 a 1248 píxeles de 30 m, y en 30 de sus 37 años
> útiles queda por debajo del mínimo de 1000 píxeles —90 hectáreas— exigido para
> estimar una mediana zonal; es la única del universo que lo incumple en algún año,
> y la siguiente más pequeña tiene entre 1858 y 2771. Restringirla a sus siete años
> admisibles la dejaría por debajo del mínimo de ocho años con que se estiman las
> tendencias. Mantenerla habría supuesto reportar en la misma tabla una mediana
> calculada sobre menos de un kilómetro cuadrado junto a ciudades con cientos de
> miles de píxeles, por lo que la excluimos de todo análisis, tabla y figura.

Sustitución analítica propuesta, no aplicada:

> El diagnóstico anual de soporte documenta [conteos], y la sensibilidad al umbral mantiene [resultado] sobre la muestra comparable.

Por qué no se aplica y qué falta: Necesita bosque_ref_anual.json y la serie excluida, además de una sensibilidad a mínimos de píxeles y celdas. Las treinta series disponibles permiten comprobar su soporte, no el historial excluido de 661–1248 o 30/37 años. Se mantienen esos conteos como diagnóstico declarado, sin certificarlos como recálculo local.

### P10. PENDIENTE — Huella térmica y signo del sesgo de tendencia

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 636–636.

Texto anterior literal:

> La referencia forestal es contigua a la mancha urbana, y Liu, H. et al. (2023) advierten que la parte de una referencia situada dentro de la huella térmica de la ciudad puede calentarse por ella y sesgar la tendencia estimada. No delimitamos esa huella ni excluimos su alcance, de modo que una fracción del calentamiento del denominador podría ser de origen urbano. El efecto, si existe, reduce la SUHI y su tendencia, no las infla, y por tanto no explica el contraste que reportamos.

Sustitución analítica propuesta, no aplicada:

> Una delimitación temporal de las huellas propias y vecinas modifica nivel y tendencia en [estimaciones e incertidumbre], respecto de [referencia comparable].

Por qué no se aplica y qué falta: Necesita análisis espacial-temporal de temperatura y huellas, referencias de comparación y control de cambios de composición. No basta constatar que el bosque se calienta o que la influencia urbana es positiva en cada fecha. No hay datos aquí que permitan recuperar la defensa conservadora original.

### P11. PENDIENTE — Desniveles y sensibilidad topográfica medida

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 648–648.

Texto anterior literal:

> El dominio de referencia admite una banda altitudinal de ±150 m, y dentro de ella el bosque disponible no se reparte de forma simétrica: en las ciudades de selva alta queda ladera arriba, con una elevación mediana entre 33 y 91 m por encima del dominio urbano. Bajo el supuesto ilustrativo de un gradiente de 0,6 °C por cada 100 m, los desniveles indicados equivaldrían a 0,20–0,55 °C, y los 12 m de Iquitos a 0,07 °C. No son estimaciones medidas ni cotas superiores del sesgo de LST: el gradiente térmico del dosel debe evaluarse con observaciones comparables. Tampoco puede suponerse que ampliar la banda a ±300 m duplique el sesgo sin recalcular la distribución de elevaciones y temperaturas.

Sustitución analítica propuesta, no aplicada:

> La comparación sobre igual soporte altitudinal produce [cambio], con [intervalo y muestra].

Por qué no se aplica y qué falta: Los 0,20–0,55 °C ilustrativos son aritméticamente correctos bajo 0,6 °C/100 m, pero los desniveles 33–91 m y 12 m no tienen inventario de elevación adjunto. Se necesitan DEM, máscaras y LST en comparaciones altitudinales/estacionales; no se deben convertir en cotas de sesgo medidas. La cautela del texto ya es adecuada y no se inventa una corrección.

### P12. PENDIENTE — Repositorio, figuras restantes y preparación RAET

Archivo: `documentos/MANUSCRITO_RAET_v5_universo30.md`. Línea original: 703–705.

Texto anterior literal:

> productos derivados y los inventarios de escenas están disponibles en
> [repositorio a indicar]. El generador `build_cifras_manuscrito.py` reúne estadísticas de los productos en `cifras_manuscrito.json`, del que `audita_manuscrito.py` verifica que el texto no se haya descolgado; las cifras nocturnas se verifican contra `resumen_daynight_multiciudad.csv`, que es su fuente propia. Las ocho figuras y la Tabla 7 las produce `fig_articulo_raet.py` en una sola orden, siempre sobre esos mismos productos. Las dos variantes de referencia del UTFVI que se comparan en 3.6 las mide `build_utfvi_urbano.py` sobre los rásteres anuales de LST y de dominio impermeable, y deja en `utfvi_urbano_multiciudad.csv` una columna de control con la fracción de píxeles en que su recálculo de la variante del área completa coincide con el ráster publicado. La reproducción completa requiere además los insumos anuales y los guiones de cada análisis. La brecha entre percentil 95 y mediana se agrega sobre diferencias anuales emparejadas y la fracción UTFVI sobre fracciones conjuntas anuales, ambas desde los productos anuales y no desde resúmenes por clase; los contrastes de referencia requieren los datos y verificaciones señalados en 3.9. La concordancia de cifras aisladas con el JSON no verifica por sí sola el contexto ni la interpretación de cada afirmación. Las dos vías de cálculo de la agregación a 1 km —local y del lado del
> servidor en Earth Engine— están implementadas y documentadas.

Sustitución analítica propuesta, no aplicada:

> Datos y código disponibles en [identificador persistente], con inventarios, metadatos y las figuras y tablas coherentes con esta versión.

Por qué no se aplica y qué falta: Se han regenerado las ocho figuras desde los productos locales y se han corregido inconsistencias de los generadores. Sus insumos originales por adquisición no se adjuntaron; antes de envío hay que cerrar esa trazabilidad y decidir el destino de cifras auxiliares sin fuente completa. Faltan autoría, afiliación, financiación y repositorio reales: no pueden rellenarse por inferencia. RAET pide formato Word o compatible y control de extensión; el Markdown no permite certificar paginación. No se elimina información identificativa ni se prepara un envío externo sin solicitud.

## Validación y límites de la entrega

La copia original y el registro estructurado de sustituciones permiten reconstruir exactamente el manuscrito final y las modificaciones del generador. El auditor local del repositorio termina con cero fallos; ese resultado se complementa con las comprobaciones por variable, ciudad y muestra descritas aquí. .revision_v6/auditar_datos.py deja evidencia_datos.json con los recálculos; verificar_entrega.py coteja las treinta filas de Tabla 3, reconstruye los cambios y comprueba que no haya listas nuevas. Para el módulo Mann–Kendall se usa en el auditor un adaptador de nombre de atributo del SciPy local antiguo (resultado KendalltauResult[0] frente a .statistic), sin cambiar fórmulas, filtros ni el código científico entregado.

El auditor del repositorio necesita un universo local: su configuración original consulta X: y no puede ejecutarse directamente sobre este paquete. La verificación usa un módulo de configuración en memoria con las treinta ciudades del JSON y productos/ como destino, sin seguir la unidad de red. La misma adaptación permite generar las ocho figuras con los datos locales. La Figura 4 corregida consume los treinta pares del JSON; la Figura 2 deja ausencias como huecos y su pie anuncia las dos series realmente dibujadas; la Figura 1 deja de inventar cadencias y no omite V4. Las salidas PNG y TIFF quedan en .revision_v6/figuras/. El generador de Figura 8 requiere, con el Matplotlib local antiguo, un adaptador de nombre de atributo de leyenda; se aplica solo en memoria para la comprobación, sin alterar sus datos. El resultado del auditor y los controles independientes se documentan en .revision_v6/auditor_repositorio.txt y validacion.json. Pasar ese auditor no certifica atribución ni emparejamiento de muestras.

## Juicio final

El manuscrito recibido no sostenía su afirmación central en su formulación fuerte. No demuestra que la referencia y la escala importen más que el crecimiento urbano: compara magnitudes de productos distintos con una asociación entre ciudades y convierte esa yuxtaposición en una jerarquía causal. Tampoco demuestra que una contaminación urbana del bosque reduzca necesariamente la tendencia de SUHI, que el UTFVI no aporte información nueva, o que la sensibilidad a composición mantenga constantes los años y deje el resultado independiente de esa elección. Esas afirmaciones están retiradas o acotadas.

Sí hay un resultado descriptivo defendible: una serie local de treinta ciudades y 1036 observaciones retenidas, medianas diurnas elevadas, pendientes predominantemente positivas por era, calentamiento mediano de la referencia, escasa asociación lineal con el crecimiento relativo empleado y contrastes nocturnos agregados pequeños en las adquisiciones disponibles. Las cifras principales se reproducen desde las series; esa coincidencia no valida sus filtros ni establece causalidad.

La versión corregida expresa lo que esos datos permiten, pero no está lista para enviarse como un análisis cerrado. La selección dependiente del signo, la sensibilidad con años y línea base distintos, el contraste de escala confundido con otras dimensiones y la falta de insumos de varios resultados requieren resolución analítica y documental. Añadir cautelas no convierte esas carencias en pruebas de robustez. Con la entrega actual se sostiene una descripción condicionada a los productos y filtros utilizados; no la explicación causal ni las garantías de invariancia del manuscrito anterior.
