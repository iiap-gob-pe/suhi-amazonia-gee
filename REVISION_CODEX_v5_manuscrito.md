# Revisión del manuscrito RAET v5

Revisión aplicada el 1 de diciembre de 2026 sobre la copia local. Documento: `documentos/MANUSCRITO_RAET_v5_universo31.md`. Se conservaron las secciones y su orden. Las decisiones que exigirían retirar resultados, cambiar el alcance o reemplazar análisis sin insumos se proponen más abajo; no se ejecutaron. Se mantuvieron sin cambios los archivos de `codigo/`, `productos/` y `series/`, con verificación SHA-256 de los 57 archivos de evidencia. No se utilizó la unidad de red ni se añadieron referencias bibliográficas al manuscrito.

## Juicio de conjunto

El manuscrito contiene resultados descriptivos aprovechables, pero necesita revisión mayor antes de enviarse. Se reproducen el nivel de SUHI, las tendencias por era y la asociación entre pendientes urbana y forestal. Lo que debe cambiar es el estatuto de varias conclusiones: una asociación lineal pequeña no refuta la influencia de la urbanización; un cociente de pendientes no identifica amplificación física; el coeficiente de un cambio de nivel no identifica una causa instrumental. Las correcciones aplicadas conservan esos resultados y distinguen descripción, exploración y atribución.

La tesis de que la definición de la referencia y la escala condicionan la SUHI es defendible. La expresión «tanto como» —al igual que «depende más»— no queda demostrada: no se compararon contribuciones sobre una misma variable respuesta con un diseño y una incertidumbre comunes. El panel, la regresión entre ciudades y la comparación entre sensores no proporcionan esa descomposición. Se ha corregido la lectura causal y comparativa, sin cambiar el título ni la arquitectura del argumento. El contraste de referencia de 3.8 sigue necesitando sustitución o regeneración por decisión del autor.

La referencia anual es una definición operativa razonable: compara el urbano y el bosque clasificados en cada año dentro de una geometría fija. No equivale a seguir el mismo bosque. El recambio de píxeles, los errores de clasificación y los filtros pueden alterar la composición de sus medianas. Por tanto, no se sostiene que la anualidad elimine una deriva de composición ni que la inversión de un perfil estadístico demuestre degradación del conjunto anterior. No propongo reintroducir aquella variante en el artículo. Su historia puede omitirse sin comprometer la reproducción si se documentan íntegramente la definición vigente, la procedencia de las máscaras geométricas y las versiones efectivamente utilizadas. La omisión se vuelve problemática cuando se usa un contraste antiguo para justificar una conclusión vigente: ese es el caso pendiente de 3.8, no una razón para recuperar la variante retirada.

La prosa mejoró con correcciones localizadas, la eliminación del historial interno, el paso de objetivos, limitaciones y conclusiones a párrafos y la conversión de rótulos de informe en exposición. Las tablas se conservaron como soporte numérico. Los resultados nocturnos y la sección 3.8 se mantienen por la excepción expresa del encargo: resolverlos por supresión o sustitución sería una decisión de arquitectura o retirada de resultados.

## La inversión del diagnóstico de 2013

La ecuación (3) identifica un coeficiente condicionado a una tendencia lineal común, no un mecanismo. Si y=a+bt exactamente y la matriz tiene rango completo, mínimos cuadrados devuelve c=0; la monotonía por sí sola no obliga a encontrar un salto. Una tendencia curvada, una perturbación regional, el muestreo estacional o un cambio de composición pueden producir coeficientes concordantes. La independencia entre ciudades que requiere la prueba de signos tampoco está acreditada.

Se reproduce el ajuste de 2013: cambio forestal mediano de +0,89966 °C, positivo en 24/30 ciudades, p nominal=0,00143091; SUHI de −0,43636 °C, negativa en 25/30, p=0,000324914; urbano de +0,28521 °C, con 13/30 negativos, p=0,584665. No encontrar coincidencia de signos urbana no demuestra ausencia de cambio urbano. Los perfiles significativos nominales incluyen cuatro cortes forestales (2006, 2012, 2013 y 2020) y diez de SUHI (2000, 2006–2008, 2011–2016). No existe un umbral de anchura calibrado ni una tasa de falsos positivos que permita llamarlos clasificadores de discontinuidad y tendencia.

Recalculé sensibilidades exploratorias desde los CSV, sin incorporarlas como nuevos resultados confirmatorios al artículo. Al permitir pendientes diferentes antes y después del corte, el coeficiente mediano es +0,88715 °C en bosque y −0,62360 °C en SUHI. Con tendencia cuadrática es +1,03022 y −0,60947 °C. Al añadir día juliano mediano, fracción de escenas de estación seca y número de escenas, pasa a +1,07365 y −0,20297 °C; la SUHI tiene 19/30 negativos, p nominal=0,20049. Son ajustes simultáneos sobre los años válidos, con al menos cinco a cada lado; las covariables no son instrumentos causales y el ajuste no prueba cuál especificación es correcta. La conclusión precisa es que el desplazamiento forestal positivo persiste en estas especificaciones, mientras que la atribución y la consistencia de signos de la SUHI dependen del modelo y del muestreo. La inversión al redefinir la referencia demuestra sensibilidad del diagnóstico; no establece por sí sola la causa de esa sensibilidad.

No hace falta retirar el resultado de 2013 para corregirlo: se conserva como cambio de nivel condicionado y exploratorio. Para sostener una causa instrumental harían falta observaciones coincidentes de sensores, máscaras y condiciones equivalentes, separación de clima y calendario, e incertidumbre con dependencia temporal y espacial. Para validar la anchura harían falta simulaciones con tendencias lineales y no lineales, cambios de nivel conocidos, calendarios reales, dependencia regional y una regla de decisión predefinida. No se ha ejecutado esa validación.

## Recálculos y discrepancias con el encargo

La auditoría propia lee los 31 CSV, restringe a 1985–2025 y a `flag_calidad` publicable/valido, ordena por año y usa diferencias de calendario para Sen. Hay 1073 años-ciudad, entre 9 y 41 por ciudad. Para los dos términos se reconstruyó inicialmente la temperatura urbana como SUHI+bosque y se contrastó con el producto de descomposición; el resultado de ese cotejo figura en la tabla siguiente. No se regeneraron máscaras ni temperaturas.

| Magnitud | Resultado verificado |
|---|---|
| completa: Sen SUHI; n; positivas | 0,33280 °C/década; 31; 27 |
| completa: Sen urbana / forestal; r entre ciudades | 1,16347 / 0,81192 °C/década; 0,89451 |
| L5_L7: Sen SUHI; n; positivas | 0,44455 °C/década; 30; 27 |
| L5_L7: Sen urbana / forestal; r entre ciudades | 1,06219 / 0,50800 °C/década; 0,91172 |
| L8_L9: Sen SUHI; n; positivas | 0,77300 °C/década; 31; 28 |
| L8_L9: Sen urbana / forestal; r entre ciudades | 1,06778 / 0,17694 °C/década; 0,87342 |
| Concordancia con descomposición depositada | 1073 años-ciudad; error máximo 7.11e-15 °C |
| Brecha anual P95−P50, mediana entre ciudades | 4,1065 °C |
| HR / clásico / BH, p o q <0,05 | 18 / 18 / 17 de 31 |

La brecha se recalcula por ciudad como mediana_t[SUHI_C_t−SUHI_A_t], que cancela la misma referencia anual. No es mediana(P95 sobre bosque)−mediana(SUHI). Su mínimo es Aucayacu (3,2435 °C) y el máximo Iquitos (9,4490 °C). Se corrigió la columna completa de Tabla 3 donde cambió el redondeo y sus menciones. Los niveles multianuales de P95 y SUHI permanecen separados.

Las pendientes de Sen no son aditivas. La mediana del error absoluto entre sen(SUHI) y sen(urbana)−sen(forestal) es 0,10342 °C/década en L5/L7 y 0,32699 en L8/L9; los máximos son 0,64455 y 1,43986. En OLS, sobre la misma muestra y matriz, la identidad de los coeficientes sí se cumple hasta error numérico (máximo observado 2,28×10⁻¹⁴ °C). Tampoco es aditiva la mediana entre ciudades. El cociente de las medianas forestal/urbana de la serie completa ronda el 69,8 %, pero no es una contribución explicada: de él no se deduce un reparto común/diferencial 69/31. Ese reparto no aparece literalmente en el cuerpo de esta copia; se corrigieron las interpretaciones de porcentajes y cocientes que sí aparecen, sin inventar un resultado equivalente.

Se reproducen los cocientes descriptivos de Tabla 6: forestal/urbano de medianas, 47,83 % y 16,57 %, y medianas de cocientes urbano/forestal de 1,68887 y 1,62157. Permanecen como estadísticos descriptivos, sin llamarlos amplificación física o estabilidad demostrada entre eras.

El JSON de cifras actual no respalda la Tabla 7 original. Recalculé Pearson usando las pendientes SUHI obtenidas desde los CSV y los predictores por ciudad depositados en `cobertura.por_ciudad` del JSON. Se reproducen:

| Predictor | r | R² | n |
|---|---:|---:|---:|
| crecimiento_area_impermeable | 0,026735 | 0,000715 | 31 |
| cambio_decenal_area_impermeable | 0,079487 | 0,006318 | 31 |
| cambio_decenal_area_bosque | -0,133958 | 0,017945 | 31 |
| perdida_acumulada_de_bosque | 0,210789 | 0,044432 | 31 |

Se corrigieron texto y tabla: el signo del crecimiento relativo es positivo y las otras tres asociaciones ya no son las que figuraban en el manuscrito. Esto es una comprobación de las estadísticas por ciudad depositadas, no una reconstrucción independiente de la cobertura anual: falta `drivers_cobertura.csv`. El factor de crecimiento de 1,5–9,6 coincide con los extremos de ese producto. Un r cercano a cero con n=31 no es una prueba de ausencia de efecto; tampoco permite comparar causas frente al panel o a la definición de la referencia.

Hamed–Rao se recalculó con las funciones entregadas, sin ejecutar sus guiones de generación. Hay 28 factores iguales a uno de 31; los otros son Juanjuí (2,26980), Puerto Maldonado (1,24130) y Requena (1,62044). No se reproduce la descripción de 29 factores de la petición. El producto de tendencias tiene 30 valores p utilizables, pero la serie de Nauta permite calcular uno con las funciones elementales sobre sus nueve años. El recálculo conjunto mantiene 18 significaciones nominales con y sin corrección; Benjamini–Hochberg sobre los 31 valores p deja 17. Este último es una sensibilidad adicional en el informe, no una sustitución silenciosa de la familia de contrastes del artículo, ni una solución a la dependencia espacial. Se corrigió la afirmación falsa de un recuento clásico necesariamente mayor.

Con τ=0,03328 °C/año y los σ depositados (1,1445 y 0,2955 °C), la ecuación (2) da 13,32391 y 5,40248 años. El τ de 0,0318 del manuscrito no era el usado por el JSON. El cálculo solo iguala señal y un error típico bajo supuestos fuertes; no fija una detección con alfa y potencia. El barrido 20/7 se mantiene como resultado reportado pendiente de su insumo, con una formulación cauta.

Quillabamba tiene 37 años útiles y 661–1248 píxeles de referencia, equivalentes a 59,49–112,32 ha de celdas de 30 m; no se reproduce el máximo de 798 de la petición. De los años útiles, 30 quedan por debajo de 1000 píxeles y 7 lo alcanzan. Aplicar ese umbral dejaría solo siete años, por debajo del mínimo de ocho del generador de pendientes. No he excluido la ciudad ni sus años. El número de celdas no equivale al número de observaciones térmicas independientes. Como sensibilidad descriptiva, al omitir la ciudad las pendientes SUHI medianas por era quedan en 0,42597 y 0,80850 °C/década; esta omisión no sustituye una regla de soporte previamente justificada.

## Pendientes conservados: fragmentos, problema y dato necesario

Los siguientes problemas no se resuelven cambiando palabras o escogiendo otra cifra. Cuando falta el recálculo, se conserva la afirmación numérica original y se indica aquí por qué sigue pendiente. Algunas reciben en el manuscrito una cautela de interpretación; eso no las convierte en verificadas.

### P1. Sección 3.8 y Figura 7: sustitución propuesta, no ejecutada

Fragmentos conservados: «en Pucallpa el 75,4 % corresponde a bosque inundable y en Iquitos el 44,7 % a mosaico agropecuario»; «+0,00 °C de mediana sobre catorce ciudades»; «+0,96 °C de mediana sobre veintinueve ciudades»; «+0,3 a +0,4 °C»; «+0,77 °C/década de mediana sobre treinta y dos ciudades»; «+0,13 °C/década […] en 23 de 27»; «mayor en 11 de las 12 ciudades […] +0,21 °C/década».

El bloque no valida la referencia vigente: comienza invocando una asimetría de procedencia que ya no existe en sus clases anuales. Mezcla periodos y muestras; 32 ciudades desbordan el universo de 31 y no se identifica cuáles entrarían. Las fracciones de clases y sus medianas térmicas no permiten calcular mediante ponderación lineal el sesgo de una mediana conjunta. El bosque que se calienta tampoco prueba degradación ecológica. El contraste urbano fijo requiere la serie anual pareada antes de atribuir su diferencia al carácter más frío de los píxeles periféricos.

Los CSV de composición y estratificación citados en la documentación no están en esta copia. Además, `persistencia_efecto_suhi.csv` tiene únicamente orig, pers, pers_p95 y pers_c3: faltan n_anual, nivel_anual, ref_anual, sen_anual y sus diferencias. El código actual sí requiere cinco referencias y usa anual como línea base. No se puede reinterpretar d_sen_pers, calculado frente a orig, como diferencia frente a la anual; tampoco restar pendientes sobre años distintos y llamarlas un contraste emparejado. La tabla agregada de las otras variantes y los 31 CSV anuales vigentes no permiten reconstruir las temperaturas anuales de cada variante.

Propuesta para el autor: sustituir 3.8 y Figura 7 por una sensibilidad reproducible de la referencia vigente frente a los subconjuntos persistentes que se decida conservar, excluyendo la variante histórica retirada del artículo. Para ejecutarla hacen falta las máscaras o los raster térmicos y las series anuales por variante, regenerar el producto con anual como base y emparejar años y criterios de calidad. Informar soporte, diferencia de niveles y pendientes, intervalo de incertidumbre y cambios de signo. No se propone una comparación con la referencia retirada. Esta sustitución retiraría resultados antiguos del artículo, por lo que no se ejecutó. La sección y su pie están conservados y siguen siendo un impedimento de envío.

### P2. UTFVI conjunto y referencia de Zhang

Fragmento conservado: «va del 0,0 % en Quillabamba al 36,7 % en Rioja, y queda por debajo del 10 % en dieciséis de las treinta y una ciudades», junto con todos los porcentajes UTFVI originales de Tabla 3.

El generador suma utfvi_imp_c1, c2 y c3, que son resúmenes marginales por clase. En general, suma de medianas temporales no equivale a mediana de la suma anual. Se necesita f_t=(n1_t+n2_t+n3_t)/n_urbano_valido_t y después mediana_t(f_t), o las fracciones anuales equivalentes con el mismo denominador, máscara y años. Ni las series entregadas ni el CSV de categoría contienen esa información anual. El campo utfvi_deg_frac_med permitiría obtener 1−mediana(f4+f5+f6) si se acreditase que representa exactamente esa unión anual, con clases exhaustivas, igual soporte y mismo filtro; no se entregó su generador y no se ha supuesto esa equivalencia solo por el nombre. No se usaron sumas marginales, ceros ficticios ni ese complemento no verificado como recálculo.

La entrada Zhang et al. (2006) sigue siendo un marcador en el manuscrito y no está resuelta en BIBLIOGRAFIA.md. Hace falta la fuente primaria exacta de fórmula y umbrales y comprobar si la referencia es media de escena, mediana forestal u otra, y si las temperaturas del denominador están en kelvin. No se completaron autores, título ni DOI por conjetura. La interpretación ecológica queda pendiente; se han corregido las afirmaciones universales de saturación. La escala de intensidad con umbral 4 °C también necesita fuente y aplicabilidad; Lamas está por debajo de ese umbral.

### P3. Ruido, MODIS y mínimo espacial

Fragmentos conservados: «Seis localidades […] otras trece […] diez ciudades» en 2.1; «Ocho intervenciones […] ~10 %»; 10,5 y 110,2 observaciones/año; cocientes 3,24 y 3,66; desviaciones −57 % a +37 %, mediana +16 % y 6/10; barrido de 20/7 años. La motivación conserva el ruido reportado de 1,07 °C, sin darlo por estimación universal.

Faltan los CSV anuales MODIS, el archivo de ruido, los listados de elegibilidad y las ocho intervenciones con su barrido. El JSON identifica 18 ciudades para los σ, mientras 2.1 identifica diez para la comparación pareada; las diez no pueden presentarse automáticamente como soporte de esos σ. Seis más trece más diez suman 29, sin aclarar la cobertura de las restantes localidades procesadas. En 4.4 se conservan «Tres ciudades carecen de referencia forestal a 1 km», mientras otros pasajes hablan de dos y de seis con algún dominio vacío. Pueden ser muestras diferentes, pero deben enumerarse.

`config.MIN_PX_1KM=5`, mientras 2.1 presenta diez como mínimo. No he escogido arbitrariamente uno ni cambiado la muestra. Se requiere una tabla de elegibilidad por ciudad, sensor, dominio y periodo; aplicar un único criterio, recalcular ruido y comparaciones pareadas e identificar soporte de 5–9 celdas si se admite. La coincidencia de las operaciones local y servidor exige además comprobar proyección, malla, fracción y tratamiento de nodata; no se valida por que ambas estén descritas.

### P4. Panel y cobertura

Fragmentos numéricos conservados: 278 observaciones, coeficientes 0,105 y 0,264, R²=0,104; Spearman 0,252 y 0,286, p<10⁻⁴; extremos de correlación por ciudad −0,90/+0,86 y significación en cinco de treinta. No se dispone de matriz ni generador del panel; no puede certificarse su transformación dentro de ciudad, calendario efectivo, tratamiento de tendencias ni errores agrupados. El vínculo algebraico entre SUHI y bosque impide leer la diferencia de coeficientes como contribuciones causales. La cifra de treinta requiere identificar su exclusión frente a las 31 ciudades declaradas para el panel.

La Tabla 7 sí se corrigió desde las estadísticas por ciudad disponibles, pero faltan las series de cobertura para reproducir áreas, extremos temporales y pendientes originales. Deben depositarse `drivers_cobertura.csv`, sus versiones y el guion del panel. Las pendientes de SUHI y cobertura pueden tener calendarios diferentes; deben compararse sobre periodos definidos y documentarse la incertidumbre de ambas.

### P5. Resultados nocturnos y otros sensores: decisión de alcance

Fragmentos conservados: seis sensores en 2.2 y Tabla 1; las cifras de Tabla 4; cociente noche/día 0,05–0,10, rango nocturno 0,27 °C y z=0,90 en 3.7; Tabla 8 y Figura 5. Los productos multiciudad son resúmenes, sin series coincidentes e inventarios que permitan rehacer esos contrastes. No son evidencia suficiente para probar equivalencia o separación física de hora y resolución. Se corrigió esa interpretación donde era inequívoca, manteniendo las cifras.

El alcance solicitado es diurno Landsat–MODIS y el cuerpo todavía excede ese alcance. Propuesta no ejecutada: retirar del artículo principal 3.7, Tabla 4, Figura 5 y la parte nocturna de Tabla 8, junto con sus anticipaciones en métodos, y revisar Tabla 1 y Figura 1 para el alcance definitivo. Ello es retirada de resultados y afecta a referencias cruzadas, por lo que corresponde al autor. El resumen y el abstract ya anuncian el alcance solicitado; la persistencia de ese material en el cuerpo debe resolverse antes de enviar.

### P6. Terra, presencia/fracción y otras cifras sin insumo

Se conservan el 36 % de noches de ASTER procedentes de años derivados, el cambio horario 22:38→21:17, los contrastes MODIS 3,16→2,48 °C, el contraste pareado 4,83/2,67 °C y el desfase horario +1,6/−0,9 °C. Se necesitan inventarios de escenas con hora local, series y máscaras de ambas implementaciones, listado pareado de ciudades y años, y criterio temporal homogéneo. Un cambio de umbral de clase afecta los dos términos; el cambio agregado no demuestra que toda la diferencia proceda de la referencia. La deriva comienza en 2020 según el propio texto, mientras el periodo llamado estable termina en 2021: hace falta un criterio explícito de tolerancia horaria, no identificar 2000–2021 como estable por denominación. No se inventaron cifras de reemplazo.

Las elevaciones medianas 33–91 m y 12 m de Iquitos requieren los DEM y máscaras. Solo se verificó su multiplicación bajo el gradiente supuesto de 0,6 °C/100 m: 0,198–0,546 y 0,072 °C. El texto ahora los presenta como escenario ilustrativo y corrige el redondeo a 0,55 °C; no como sesgo medido, cota superior o prueba de que duplicar la banda duplique el efecto.

## Método, figuras y condiciones de envío

La implementación del anillo no es euclidiana: `generate_binary_structure(2,1)` dilatada 17 veces sobre celdas de 30 m forma una vecindad de distancia de rejilla. Su alcance es aproximadamente 510 m sobre ejes y 361 m en diagonal, no 500 m uniformes. Se corrigió la descripción sin cambiar el cálculo. Si el autor desea el anillo euclidiano de 500 m, hay que regenerar máscaras, series y productos; se propone como alternativa metodológica, no se ejecuta. Esas distancias presuponen que la rejilla sea métrica, cuadrada y de 30 m: se requiere verificar sus transformadas.

El generador remuestrea `mask_urbano_max.tif` mediante out_shape y compara dimensiones para MapBiomas; igual tamaño no asegura igual CRS, extensión ni alineación. Deben comprobarse metadatos o reproyectarse explícitamente, si difieren. La envolvente máxima fija, usada para altitud y exclusión, tiene su propia procedencia y periodo; hay que declararlos aunque la selección anual de clases sea MapBiomas. La geometría fija no convierte la referencia en un conjunto persistente.

El control físico de `report.quality_flag` selecciona por SUHI y temperatura forestal. SUHI≤0 no es imposible por definición, así que hacen falta justificación independiente de los umbrales y sensibilidad sin selección por la propia respuesta. Las series descartadas conservan algunos valores, pero no bastan para reconstruir contaminación por nubes ni observaciones faltantes. Tampoco se debe interpretar cada celda de 30 m como observación térmica independiente. Las tendencias por era necesitan intervalos y sensibilidad a muestreo; la diferencia entre las medianas de pendientes no es una prueba de aceleración.

El método debe identificar producto y colección térmica, bandas, escalas, recuperación de emisividad, QA, composición anual, orden de las medianas espacial/temporal, mínimos de cobertura y escenas, tratamiento SLC-off y contribución por plataforma. La afirmación de que la LST sigue Ermida no puede verificarse con el generador térmico ausente. El artículo de [Ermida et al. (2020)](https://www.mdpi.com/2072-4292/12/9/1471), ya citado en la bibliografía entregada, describe SMW; se consultó para comprobar el alcance de esa atribución, sin identificar retrospectivamente el producto que produjo estos CSV. [Gerace y Montanaro (2017)](https://doi.org/10.1016/j.rse.2017.01.029), ya citado en el manuscrito, trata de luz parásita TIRS; su título y la documentación del algoritmo no prueban un sesgo de emisividad en estas ciudades. No se añadió ninguno de esos trabajos como referencia nueva.

No hay archivos de figuras en la copia, solo pies. No se han fabricado gráficos desde resúmenes no pareados. Figuras 2 y 3 tienen pies corregidos y deben regenerarse en coherencia con ellos; Figura 6 necesita la brecha anual emparejada y UTFVI verificado. Figura 7 conserva resultados no reproducibles hasta la decisión sobre 3.8. Figuras 1 y 5 dependen de la decisión de alcance. Figura 4 debe usar los puntos vigentes y el r positivo actual aunque R² siga redondeado en 0,001. Falta un mapa que identifique las 31 ciudades y sus dominios, una tabla de años efectivos y huecos, y n, unidades, máscara, periodo e incertidumbre en cada pie. La presencia de un valor en el JSON no verifica el gráfico.

Zhang continúa pendiente de fuente primaria; GEOPERÚ, el criterio IGN, la leyenda/versiones de MapBiomas y Copernicus GLO-30 necesitan identificación y referencia trazable. La afirmación poblacional de >10 000 habitantes necesita fecha y fuente y una lista de elegibilidad que permita evaluar exhaustividad. No se añadieron fuentes nuevas para cubrir esos huecos sin verificarlas. Los autores deben completar nombres, afiliación, ORCID, correspondencia, financiación y repositorio permanente. La declaración de IA incluye ahora Codex además de la herramienta previamente declarada; el autor debe validar el alcance real de esa declaración.

La página vigente de [envíos de RAET](https://polipapers.upv.es/index.php/raet/about/submissions) no pudo recuperarse durante esta revisión. No se certifican límites de palabras/páginas, formato ni exigencia de highlights, cargos o categoría editorial a partir de normas antiguas. Corresponde cotejar la versión final con la plantilla vigente, numerar líneas, preparar los gráficos y depositar suplemento, máscaras, inventarios, ambiente y guiones importados que faltan en esta copia. La consulta web se limitó a comprobaciones editoriales y fuentes primarias; no cambió los datos del artículo.

El auditor del repositorio busca que determinadas cadenas numéricas aparezcan en algún lugar del texto. Esa comprobación no garantiza que cada afirmación sea correcta: la copia original tenía cifras de conclusiones y pies incompatibles con el cuerpo, y Tabla 7 incompatible con el propio JSON. No debe cambiarse el manuscrito correcto para satisfacer un auditor que espera la brecha antigua o la palabra «amplificación». No se modificó el auditor ni se ejecutaron generadores que reescriben la evidencia.

## Registro de cambios aplicados

Los cambios se enumeran en el orden de aplicación. Los fragmentos son literales y completos, no paráfrasis. Cuando un bloque vuelve a editarse, «anterior» corresponde al estado inmediatamente previo de esa operación. La reproducción secuencial desde la copia inicial devuelve exactamente el manuscrito entregado; no hay cambios de contenido fuera del registro. Las tablas se registran por fila. La conversión final de listas a párrafos se registra también.


### C001. Cabecera de trabajo

**Anterior**

```markdown
<!--
MANUSCRITO para Revista de Teledeteccion (AET/UPV) - Scopus Q3, sin cargos (APC).
Formato de la plantilla oficial descargada el 2026-11-16:
  https://polipapers.upv.es/index.php/raet/libraryFiles/downloadPublic/400

v5.1 (2026-11-30). Correccion del FILTRO DE ANIOS, sobre el v5.

build_descomposicion_suhi.py, build_drivers_cobertura.py y
analisis_diurno_nocturno.py exigian `flag_calidad == "publicable"` en vez de
`config.FLAGS_UTILES`, que es el filtro que config declara obligatorio para toda
muestra estadistica ("publicable" o "valido"). Un anio `valido` paso los
controles fisicos y de cobertura minima; excluirlo confunde "medido sobre menos
area" con "no medido".

El efecto no era de borde. Dos ciudades desaparecian enteras -Oxapampa tiene 35
anios `valido` y ninguno `publicable`- y en las demas se perdian anios sueltos,
asi que cambia la Tabla 5, la Tabla 6 y el modelo de panel. Lo que cambia de
AFIRMACION, no solo de valor:

  1. El factor de amplificacion ya NO aumenta entre eras. v5 reportaba
     1,40 -> 2,19 (v4) y 1,27 -> 1,76 (v5) y lo presentaba como resultado nuevo;
     con el filtro correcto es 1,65 -> 1,49, y sin las dos ciudades recuperadas
     1,56 -> 1,56. El "aumento" era el efecto de excluir los anios `valido`.
  2. El panel ya no da "veinticinco veces". Con 31 ciudades y 278 observaciones,
     beta_area = 0,105 frente a beta_bosque = 0,264 (R2 = 0,104): el cociente es
     2,5, no 25. La refutacion FUERTE de H1 es la regresion ENTRE ciudades
     (R2 = 0,001), no el panel, que mide otra cosa -anomalias dentro de cada
     ciudad- y explica poco.
  3. El perfil placebo del SUHI incluye ahora un corte aislado en 2007, ademas
     del grupo 2013-2016. Se declara en 3.5 en vez de omitirlo.

v5 (2026-11-27). UN cambio de fondo respecto de v4: el UNIVERSO.

v4 analizaba doce ciudades. Ese doce no procedia de ningun criterio: la serie
homogenea `resumen_anual_mapbiomas.csv` solo existia para las quince ciudades
con las que empezo el estudio, por una lista cableada en
run_todas_ciudades.TODAS. Era deuda de procesamiento presentada como
restriccion metodologica. Generada la serie para las 19 restantes (local, sin
GEE), el universo analizable es de 31 ciudades amazonicas + 3 controles.

Lo que el cambio movio, y por que importa:
  - La refutacion de H1 se REFUERZA: R2 de la expansion 0,090 -> 0,001, con r
    cambiando de signo. El 0,090 de doce ciudades era ruido.
  - El escalon de 2013 en el SUHI se confirma y gana potencia: -0,37 C con
    11/12 y p=0,006 -> -0,41 C con 24/29 y p=5e-4.
  - Y la potencia ganada revelo que el termino FORESTAL tambien da un salto
    "significativo" (p=1,5e-5) que NO es discontinuidad: su perfil placebo es
    ancho (8 de 21 cortes, 2004-2020), firma de tendencia. De ahi el criterio
    nuevo de 2.8: un salto se declara por la ANCHURA del perfil, no por su p.

Tres correcciones de hecho que la pregunta "si el urbano es MapBiomas y el
bosque es DW, son comparables?" saco a la luz:
  a) 2.2 declara ahora la procedencia mixta: numerador MapBiomas anual,
     denominador DW congelado. v4 llamaba a la serie "MapBiomas C4" sin mas.
  b) 2.3 decia que el numerador es el panel fijo. Es falso: la serie publicada
     usa SUHI_A_expansion, el impermeable del ano t. Corregido.
  c) Nueva 3.8 con las tres verificaciones que nunca se habian corrido.

Conservado de v4: el registro cientifico clasico de
TERMINOLOGIA_cientifica_clasica.md, y que ninguna cifra se teclea (salen de
build_cifras_manuscrito.py -> cifras_manuscrito.json, y audita_manuscrito.py
compara el texto contra el JSON).

Lo que v4 declaraba como PENDIENTE queda resuelto: drivers_cobertura.csv se
regenero el 2026-11-27 bajo MapBiomas C4 para las 31 ciudades, de modo que los
R2 de 3.3 ya no mezclan dos colecciones.

--- registro de v4, que sigue valiendo ---

v4 (2026-11-27). Dos cambios respecto de v3:

1. REGISTRO. Convertido a registro cientifico clasico segun
   TERMINOLOGIA_cientifica_clasica.md: titulo y encabezados nominales,
   impersonal con "se", negrita retirada del cuerpo, lexico y calibrado de
   afirmaciones sustituidos.

2. CIFRAS. Todas recalculadas con build_cifras_manuscrito.py sobre los
   productos actuales (serie MapBiomas C4) y leidas de cifras_manuscrito.json.
   Las de v3 se habian teclateado antes de la migracion a la coleccion 4 y
   varias se movieron. La que cambia de CONCLUSION, no solo de valor, es el
   artefacto (i): en los datos actuales la discontinuidad de 2013 NO esta en
   los terminos de nivel y SI esta en el SUHI, que es lo contrario de lo que
   afirmaba v3. Ver 3.5 y 4.3.

PENDIENTE antes de enviar: la serie de cobertura (drivers_cobertura.csv) se
genero el 2026-09-05, antes de la migracion a MapBiomas C4, mientras la serie
de LST ya es C4. Los R2 de 3.3 hay que regenerarlos con la cobertura C4.
-->


```

**Nuevo**

```markdown

```

**Por qué.** Se elimina el comentario HTML de historia interna: contiene cifras y definiciones superadas y remite a variantes ajenas al alcance decidido por el autor. No se retira ningún resultado del cuerpo científico.

### C002. Highlight: crecimiento urbano

**Anterior**

```markdown
- La expansión del área impermeable explica el 0,1 % de la varianza entre ciudades.
```

**Nuevo**

```markdown
- El crecimiento relativo del área urbana presenta R² = 0,001 frente a la tendencia de la SUHI entre ciudades.
```

**Por qué.** El R² corresponde a una asociación lineal concreta, no a contribución causal de la urbanización.

### C003. Highlight: referencia anual

**Anterior**

```markdown
- La referencia forestal debe derivarse del mismo producto y del mismo año que el numerador.
```

**Nuevo**

```markdown
- La referencia forestal se define anualmente dentro de un dominio geométrico fijo.
```

**Por qué.** Describe la decisión operativa sin elevarla a obligación universal ni suponer estabilidad de composición.

### C004. Highlight: corte de 2013

**Anterior**

```markdown
- La discontinuidad instrumental de 2013 está localizada en el término forestal.
```

**Nuevo**

```markdown
- El modelo con corte en 2013 estima un cambio forestal de +0,90 °C, sin identificar su causa.
```

**Por qué.** Se reproduce el coeficiente; el ajuste no identifica un origen instrumental.

### C005. Highlight: percentil

**Anterior**

```markdown
- La mediana oculta 4,1 °C de cola cálida dentro de la propia superficie impermeable.
```

**Nuevo**

```markdown
- La brecha anual emparejada entre percentil 95 y mediana urbana alcanza 4,11 °C en la ciudad típica.
```

**Por qué.** Recálculo desde los 31 CSV: mediana entre ciudades de las medianas anuales de P95−P50 = 4,1065 °C.

### C006. Resumen: alcance, atribución e incertidumbre

**Anterior**

```markdown
La isla de calor superficial urbana (SUHI) está documentada sobre todo en
ciudades templadas y megaciudades; las ciudades amazónicas constituyen un vacío
de régimen y no solo de cobertura geográfica. Se reconstruyó la SUHI diurna y
nocturna de treinta y una ciudades de la Amazonía peruana entre 1985 y 2025 con seis
sensores térmicos (Landsat 30 m, ASTER 90 m, ECOSTRESS 70 m, y MODIS, VIIRS y
Sentinel-3 SLSTR a 1 km), definiendo previamente la unidad de análisis sobre
tres ejes: hora de paso, resolución espacial y tramo temporal de agregación. La
SUHI diurna multianual va de +3,93 a +8,42 °C y aumenta a razón de +0,44 y
+0,77 °C por década según la era instrumental del registro Landsat —L5/L7
(1985–2012) y L8/L9 (2013–2025)—, con tendencia positiva en 27 y 28 de las 30 y
31 ciudades resolubles en cada era. La hipótesis convencionalmente invocada no se
verifica: el crecimiento del área impermeable, de 1,5 a 9,6 veces, explica el
0,1 % de la varianza de la tendencia entre ciudades, y en un modelo de panel de
278 observaciones ciudad-año su coeficiente estandarizado es 0,105 frente a
0,264 del término forestal, con un R² de 0,104 que no permite atribución. Ambas
superficies se calientan de forma acoplada (r = 0,912 y 0,873 dentro de cada
era) y la superficie impermeable amplifica un forzamiento compartido por un
factor de 1,6 a 1,7, de donde se sigue que el bosque usado como control no es
estable y que la SUHI mide contraste y no calentamiento absoluto. Que no sea
estable obliga además a derivar la referencia del mismo producto y del mismo año
que el numerador: una referencia forestal congelada, proyectada hacia atrás sobre
el supuesto de deforestación unidireccional, introduce en el denominador una
tendencia de composición que este trabajo mide y descarta. La definición
explícita de la unidad de análisis permitió identificar tres artefactos que se
interpretaban como señal física; entre ellos, una discontinuidad de +0,90 °C en
el término forestal coincidente con la transición Landsat 7→8, con el mismo
signo en veinticuatro de las treinta ciudades (p = 0,001, prueba de signos) y
concentrada en los cortes adyacentes a esa transición, que se propaga a la SUHI
con signo contrario sin que esta presente un escalón propio. Dentro de la propia superficie impermeable, el
percentil 95 supera a la mediana en 4,1 °C en la ciudad típica y en 9,5 °C en
Iquitos.
```

**Nuevo**

```markdown
La isla de calor superficial urbana (SUHI) está documentada sobre todo en ciudades templadas y megaciudades; las ciudades amazónicas están escasamente representadas. Se reconstruyó la SUHI diurna de treinta y una ciudades de la Amazonía peruana entre 1985 y 2025 con Landsat en una rejilla de 30 m y MODIS a 1 km como contraste de escala. La SUHI se definió como la diferencia entre las medianas de temperatura superficial urbana y forestal, con ambos dominios derivados de MapBiomas Perú colección 4 para cada año y la referencia restringida a un dominio geométrico fijo. Se retuvieron 1073 años-ciudad tras los controles de calidad. La SUHI mediana multianual varió de +3,93 a +8,42 °C. Las medianas de las pendientes de Sen fueron +0,44 y +0,77 °C/década en las eras L5/L7 (1985–2012) y L8/L9 (2013–2025), con pendientes positivas en 27 de 30 y 28 de 31 ciudades, respectivamente. Estas diferencias no demuestran una aceleración. El crecimiento relativo del área urbana presentó R² = 0,001 frente a la tendencia de la SUHI entre ciudades, sin que ello permita excluir otros efectos de la urbanización. Las pendientes urbana y forestal estuvieron correlacionadas entre ciudades dentro de cada era (r = 0,912 y 0,873), asociación compatible con factores físicos y errores de observación compartidos. El modelo con corte en 2013 estimó un cambio de nivel forestal mediano de +0,90 °C, positivo en 24 de 30 ciudades (p nominal = 0,0014, prueba de signos); el diseño no identifica su causa instrumental. La mediana entre ciudades de la brecha anual emparejada entre el percentil 95 y la mediana urbana fue 4,11 °C, y en Iquitos alcanzó 9,45 °C. Los resultados requieren interpretar la SUHI como contraste entre superficies y acompañarla de sus dos términos y de su soporte espacial y temporal.
```

**Por qué.** Se corrige el alcance solicitado, se reproducen cifras verificables y se limitan causalidad, amplificación y atribución instrumental. No se anuncian los resultados nocturnos cuya retirada estructural se propone separadamente. Se elimina la historia de la referencia retirada por instrucción expresa.

### C007. Abstract: correspondencia con el resumen

**Anterior**

```markdown
The surface urban heat island (SUHI) is documented mainly in temperate cities
and megacities; Amazonian cities are a gap in regime, not only in geographic
coverage. Daytime and night-time SUHI was reconstructed for thirty-one Peruvian
Amazon cities between 1985 and 2025 using six thermal sensors (Landsat 30 m,
ASTER 90 m, ECOSTRESS 70 m, and MODIS, VIIRS and Sentinel-3 SLSTR at 1 km),
after defining the unit of analysis along three axes: overpass time, spatial
resolution and temporal aggregation block. Multiannual daytime SUHI ranges from
+3.93 to +8.42 °C and increases at +0.44 and +0.77 °C per decade depending on
the instrumental era of the Landsat record — L5/L7 (1985–2012) and L8/L9
(2013–2025) — with positive trends in 27 and 28 of the 30 and 31 cities
resolvable in each era. The conventionally invoked hypothesis is not verified:
impervious-area growth, ranging from 1.5 to 9.6 times, explains 0.1 % of the
between-city variance in trend, and in a panel model of 278 city-year
observations its standardised coefficient is 0.105 against 0.264 for the forest
term, with an R² of 0.104 that does not support attribution. Both surfaces warm
in a coupled manner (r = 0.912 and 0.873 within each era) and the impervious
surface amplifies a shared forcing by a factor of 1.6 to 1.7, from which it
follows that the forest used as a control is not stable and that SUHI measures
contrast rather than absolute warming. Because it is not stable, the reference
must be derived from the same product and the same year as the numerator: a
frozen forest reference projected backwards on the assumption of unidirectional
deforestation introduces a compositional trend into the denominator, which this
work measures and discards. Explicit definition of the unit of
analysis allowed three artefacts previously interpreted as physical signal to be
identified; among them, a +0.90 °C discontinuity in the forest term coincident
with the Landsat 7→8 transition, sharing sign in twenty-four of the thirty
cities (p = 0.001, sign test) and concentrated at the cut years adjacent to that
transition, which propagates into SUHI with the opposite sign without SUHI
itself showing a step. Within the
impervious surface itself, the 95th percentile exceeds the median by 4.1 °C in
the typical city and by 9.5 °C in Iquitos.
```

**Nuevo**

```markdown
The surface urban heat island (SUHI) is documented mainly in temperate cities and megacities; Amazonian cities remain underrepresented. Daytime SUHI was reconstructed for thirty-one Peruvian Amazon cities between 1985 and 2025 using Landsat on a 30 m grid and MODIS at 1 km as a scale contrast. SUHI was defined as the difference between median urban and forest land surface temperatures. Both domains were derived annually from MapBiomas Peru Collection 4, with the forest reference restricted to a fixed geometric domain. Quality screening retained 1,073 city-year observations. Multiannual median SUHI ranged from +3.93 to +8.42 °C. Median Sen slopes were +0.44 and +0.77 °C per decade in the L5/L7 (1985–2012) and L8/L9 (2013–2025) eras, with positive slopes in 27 of 30 and 28 of 31 cities, respectively. These differences do not demonstrate acceleration. Relative urban-area growth yielded R² = 0.001 against SUHI trend across cities, which does not exclude other effects of urbanisation. Urban and forest temperature slopes were correlated across cities within each era (r = 0.912 and 0.873), an association compatible with shared physical factors and observation errors. A model with a 2013 cut estimated a median forest level change of +0.90 °C, positive in 24 of 30 cities (nominal p = 0.0014, sign test); the design does not identify an instrumental cause. Across cities, the median annually paired gap between the urban temperature 95th percentile and median was 4.11 °C, reaching 9.45 °C in Iquitos. SUHI should be interpreted as a contrast between surfaces, accompanied by both terms and their spatial and temporal support.
```

**Por qué.** Traducción del resumen corregido, con el mismo alcance, cifras y cautelas.

### C008. Introducción: régimen y cifra de Pucallpa

**Anterior**

```markdown
El contraste entre una
superficie impermeable y un dosel amazónico con evapotranspiración próxima a la
saturación es el más extremo que puede darse, y produce magnitudes sin
equivalente templado: en este trabajo, hasta +8,36 °C en Pucallpa.
```

**Nuevo**

```markdown
El contraste entre la superficie urbana y el dosel amazónico puede ser elevado por sus diferencias de cobertura y evapotranspiración: en este trabajo alcanza una mediana multianual de +8,42 °C en Pucallpa.
```

**Por qué.** La mediana recalculada es 8,4175 °C. Se retiran superlativos no demostrados y la generalización que contradice el solapamiento entre biomas reconocido en 3.2.

### C009. Introducción: alcance de la literatura

**Anterior**

```markdown
Mildrexler et al. (2011) mostraron que solo los bosques mantienen un
acoplamiento fuerte entre temperatura de superficie y temperatura del aire, y
```

**Nuevo**

```markdown
Mildrexler et al. (2011) examinaron el papel de los bosques en la relación entre temperatura superficial y temperatura del aire, y
```

**Por qué.** La cita no debe convertirse en una exclusividad universal ni en una prueba de invariancia de la referencia local.

### C010. Objetivos en prosa y sin atribución presupuesta

**Anterior**

```markdown
1. Cuantificar el cambio de la SUHI de estas ciudades a lo largo de cuatro
   décadas.
2. Contrastar la hipótesis de que ese cambio responde a la expansión urbana.
3. Caracterizar, en su defecto, los términos del indicador que sí lo explican.
```

**Nuevo**

```markdown
Se pretende cuantificar el cambio de la SUHI a lo largo del periodo estudiado, examinar su asociación con la expansión del área urbana y caracterizar por separado la evolución térmica de los dominios urbano y forestal.
```

**Por qué.** Prosa continua; no se presupone que los términos del indicador identifiquen una explicación causal alternativa.

### C011. Motivación: escala y ruido

**Anterior**

```markdown
Una tendencia del orden de +0,6 °C/década sobre un indicador cuyo ruido
interanual es de 1,07 °C solo es interpretable si antes se establece a qué
escala temporal el indicador es detectable y se comprueba que la serie no
incorpora discontinuidades instrumentales.
```

**Nuevo**

```markdown
La interpretación de las tendencias requiere declarar el ruido interanual, el soporte temporal y la sensibilidad a posibles discontinuidades instrumentales.
```

**Por qué.** Se evita usar una cifra de ruido sin soporte identificable como si fuese universal y presentar una longitud mínima no validada como condición de interpretación.

### C012. Motivación: naturaleza de las verificaciones

**Anterior**

```markdown
Al
hacerlo de forma explícita se identificaron tres reglas declaradas en el
protocolo y ausentes del código, cuyos efectos se venían interpretando como
propiedades del fenómeno.
```

**Nuevo**

```markdown
La revisión permitió examinar la transición instrumental y comprobar la aplicación de dos reglas de procesamiento, cuyos efectos deben distinguirse de la señal física.
```

**Por qué.** El caso (i) es un diagnóstico estadístico exploratorio; solo (ii) y (iii) son reglas de implementación.

### C013. Universo: cobertura temporal incompleta

**Anterior**

```markdown
De ese universo, treinta y una disponen de la serie
homogénea 1985–2025 que exige el análisis de tendencia y constituyen la muestra
analizada,
```

**Nuevo**

```markdown
De ese universo, treinta y una disponen de observaciones anuales utilizables dentro de 1985–2025 y constituyen la muestra analizada, con entre 9 y 41 años válidos por ciudad y 1073 años-ciudad en total,
```

**Por qué.** Los CSV no constituyen 31 series completas de 41 años; Nauta solo tiene nueve observaciones útiles.

### C014. Procesamiento: rejilla y clase urbana

**Anterior**

```markdown
El numerador —superficie impermeable— es la
clase 24 de MapBiomas colección 4 resuelta año a año a 30 m,
```

**Nuevo**

```markdown
El término urbano corresponde a la clase 24 de MapBiomas colección 4, infraestructura urbana, resuelta año a año en una rejilla de 30 m y utilizada aquí como aproximación a la superficie impermeable,
```

**Por qué.** Una clase de infraestructura urbana no equivale a medir físicamente toda la impermeabilización; 30 m describe la rejilla cartográfica.

### C015. Procesamiento: geometría real del anillo

**Anterior**

```markdown
y exclusión del anillo de transición de 500 m
que rodea la envolvente urbana máxima.
```

**Nuevo**

```markdown
y exclusión de una vecindad de la envolvente urbana máxima mediante 17 iteraciones de dilatación con conectividad de cuatro vecinos sobre la rejilla de 30 m. Esta operación aproxima 510 m sobre los ejes y 361 m en diagonal, por lo que no equivale a una banda euclidiana uniforme de 500 m.
```

**Por qué.** build_bosque_ref_anual.py usa generate_binary_structure(2, 1) y round(500/30)=17 iteraciones. Se describe el algoritmo existente sin modificarlo ni regenerar la evidencia.

### C016. Procesamiento: justificación de la referencia vigente

**Anterior**

```markdown
La alternativa —un compuesto de bosque de una década aplicado congelado a toda
la serie— se descartó tras medirla. Descansa sobre el supuesto de que un píxel
de bosque estable en la década reciente fue bosque en las anteriores, y ese
supuesto es falso en los dos sentidos: en la llanura la referencia congelada
incluye terreno deforestado después, y en la selva alta incluye terreno que era
mosaico agropecuario y se regeneró. La sección 3.8 reporta el contraste entre
ambas definiciones y el de dos variantes intermedias.
```

**Nuevo**

```markdown
La referencia anual identifica el bosque clasificado en cada fecha dentro de un dominio geométrico constante. La geometría fija no garantiza una composición estable: la deforestación, la regeneración y los errores de clasificación pueden cambiar los píxeles que contribuyen a la mediana. La coincidencia de producto y año entre los dos dominios establece una definición operativa común, pero no elimina por sí sola los cambios de composición ni los sesgos de clasificación.
```

**Por qué.** Se cumple la instrucción de omitir la variante histórica y se evita deducir estabilidad composicional de la anualidad. El contraste de 3.8 no justifica esa deducción.

### C017. Indicador: dominios anuales y contraste fijo pendiente

**Anterior**

```markdown
con la referencia restringida a bosque estable fuera de un anillo de transición,
en bandas comparables de altitud y pendiente. El numerador es la superficie
impermeable del año *t*, de modo que el dominio acompaña a la expansión urbana;
el panel impermeable multianual —un conjunto de píxeles fijo para toda la
serie— se calcula en paralelo y se emplea como contraste de sensibilidad
(sección 3.8), porque un dominio que crece y un dominio fijo no responden a la
misma pregunta: el primero mide la ciudad que hay cada año y el segundo la
evolución térmica de un mismo suelo.
```

**Nuevo**

```markdown
La referencia comprende los píxeles clasificados como bosque en el año t dentro del dominio geométrico definido en 2.2. El dominio urbano también corresponde al año t y acompaña a la expansión de la clase cartografiada. Ambos términos combinan variación térmica y posibles cambios de composición espacial. El contraste con un dominio urbano fijo de 3.8 responde a una pregunta distinta de la evolución de la ciudad delimitada cada año.
```

**Por qué.** La referencia anual no es bosque persistente. Se conserva el resultado de sensibilidad urbana, cuya comprobación exige insumos ausentes, sin anunciarlo como prueba completada de estabilidad.

### C018. Tendencias: Hamed–Rao e identidad de Sen

**Anterior**

```markdown
La ecuación (1) se descompone y cada término se sigue por separado. Un mismo
aumento de la SUHI es compatible con procesos opuestos —calentamiento de la
ciudad o enfriamiento del bosque— y el agregado no los distingue. Las tendencias
se estiman con la pendiente de Sen (Sen, 1968) y su significación con
Mann-Kendall (Mann, 1945) modificado por autocorrelación según Hamed y Rao
(1998), en la variante que compacta la serie y toma como retardo la posición
entre años válidos. La corrección es necesaria porque la autocorrelación de
primer orden medida sobre los residuos de Theil-Sen es r₁ = +0,162: sin ella la
varianza del estadístico queda subestimada y el contraste declara significativas
tendencias que no lo son.
```

**Nuevo**

```markdown
Los dos términos de la ecuación (1) se analizan por separado. Un mismo aumento de la SUHI puede proceder de calentamiento urbano, enfriamiento forestal o cambios en ambos dominios. Las tendencias se estiman con la pendiente de Sen (Sen, 1968) y su significación con Mann–Kendall (Mann, 1945), modificado según Hamed y Rao (1998). La corrección se aplica a los rangos de los residuos tras retirar la tendencia de Sen y su factor se trunca inferiormente en uno. Se compacta la serie y se toma como retardo la posición entre observaciones válidas; así, años separados por huecos de calendario se tratan como consecutivos. La identidad anual SUHI = LST urbana − LST forestal no implica que sen(SUHI) = sen(urbana) − sen(forestal), porque la mediana de diferencias no es, en general, la diferencia de medianas. Las tres pendientes se estiman por separado.
```

**Por qué.** Se corrige la falsa necesidad demostrada por r1 y se describe el código actual. El recálculo obtiene 18 contrastes nominalmente significativos con y sin HR, no un recuento clásico mayor.

### C019. Unidad de análisis en prosa

**Anterior**

```markdown
Tres ejes determinan qué se mide, y los tres deben declararse antes de cualquier
comparación:

1. Hora de paso. No existen «día» y «noche», sino cuatro ventanas: V1 (~10:00),
   V2 (~13:00–13:30), V3 (~21:00–23:30) y V4 (~00:00–02:00).
2. Resolución espacial. Dos clases: fina (30–90 m) y gruesa (1 km).
3. Tramo temporal. El año no es unidad de reporte, sino réplica interna.
```

**Nuevo**

```markdown
La unidad de análisis se define por la hora de paso, la resolución espacial y el tramo temporal de agregación. Las ventanas horarias nominales de los sensores se indican en la Tabla 1 y deben distinguirse de la hora efectiva de cada escena. La comparación espacial separa las rejillas finas de la de 1 km; en Landsat, una rejilla de 30 m no equivale a resolución térmica nativa de 30 m. Los años válidos constituyen las observaciones de la inferencia de tendencia, mientras que los bloques temporales se utilizan para presentar su evolución.
```

**Por qué.** Se corrige la contradicción V1/V2 con Landsat en Tabla 1 y se distingue rejilla de resolución térmica; el inventario horario efectivo no está entregado.

### C020. Bloque temporal: criterio orientativo

**Anterior**

```markdown
Para el tercer eje, un bloque de *B* años tiene error típico σ/√B y la diferencia
entre dos bloques consecutivos σ·√(2/B); exigiendo que esa diferencia iguale la
señal acumulada τ·B se obtiene la longitud mínima de bloque detectable:

> B_mín = ( σ·√2 / |τ| )^(2/3)   (2)

Con τ = 0,0318 °C/año —la mediana de las pendientes de Sen de las treinta y una
ciudades sobre la serie completa— y el ruido interanual medido en cada serie, la
ecuación (2) da 13,3 años para Landsat 30 m (σ = 1,144 °C) y 5,4 años para MODIS
1 km (σ = 0,295 °C); ambas σ se estiman sobre las dieciocho ciudades que disponen de
las dos series térmicas y resuelven ambas a su resolución nativa (2.1). Un
barrido empírico independiente de tamaños de
bloque devuelve 20 y 7 años. La concordancia de orden entre una derivación
cerrada y una medición empírica indica que el criterio es correcto; se reporta el
valor mayor, que es el conservador. De ahí que la década sea la escala de
presentación y que la significación se tome de la serie completa.
```

**Nuevo**

```markdown
Bajo errores independientes y homocedásticos, con observaciones anuales completas, el error típico de la diferencia entre dos medias de bloques de B años es σ√(2/B). Igualarlo a la señal lineal acumulada |τ|B conduce a una escala orientativa:

> B = ( σ·√2 / |τ| )^(2/3)   (2)

La igualdad corresponde a una relación señal/error típico de uno; no define una longitud mínima detectable con significación y potencia especificadas, y no se traslada automáticamente a medianas. Con τ = 0,03328 °C/año, recalculado como mediana de las pendientes de Sen de las 31 ciudades, y los valores de σ del producto de cifras (1,1445 °C para Landsat y 0,2955 °C para MODIS), se obtienen 13,3 y 5,4 años. El producto identifica dieciocho ciudades para estas estimaciones de ruido, mientras que la comparación de 2.1 usa diez; la selección efectiva debe documentarse antes de extrapolar el criterio. El barrido empírico reporta 20 y 7 años, respectivamente, pero su concordancia de orden con la ecuación no constituye una validación del umbral. La década se emplea como escala de presentación y la inferencia utiliza los años válidos.
```

**Por qué.** τ se reproduce desde las series y la fórmula se recalcula con los σ del JSON. Se conserva el barrido no recalculable como resultado reportado, sin elevarlo a mínimo demostrado; faltan sus datos.

### C021. Agregación: celdas frente a píxeles

**Anterior**

```markdown
Una celda sin ningún píxel
de la clase se declara no resoluble; entre 1 y 9 píxeles se reporta marcada como
soporte débil.
```

**Nuevo**

```markdown
Un dominio que no conserva ninguna celda de 1 km con la fracción requerida se declara no resoluble; los dominios con entre 1 y 9 celdas se señalan como de soporte débil.
```

**Por qué.** La resolubilidad corresponde al número de celdas zonales de 1 km, no al número de píxeles de 30 m dentro de una celda. La discrepancia del mínimo configurado de cinco se deja pendiente.

### C022. Control de calidad: alcance de los diagnósticos

**Anterior**

```markdown
Los
tres artefactos de la sección 3.5 se identificaron por esa vía, comprobando
reglas y no inspeccionando resultados.
```

**Nuevo**

```markdown
La sección 3.5 distingue los efectos de dos reglas de procesamiento de la exploración estadística de un posible cambio de nivel en 2013.
```

**Por qué.** La atribución instrumental no es una consecuencia de una comprobación de reglas.

### C023. Corte: definición del estimador

**Anterior**

```markdown
Una discontinuidad de nivel no se mide comparando la media de dos ventanas
temporales a uno y otro lado del corte, porque esa diferencia contiene el salto
más la tendencia real acumulada entre los centroides de ambas ventanas, y el
estimador no las separa. Se ajusta en su lugar, ciudad por ciudad,

> LST = a + b·(año − corte) + c·1{año ≥ corte}   (3)

donde *b* es la tendencia y *c* el cambio de nivel. Un salto instrumental es
común a todas las ciudades, de modo que el contraste con potencia es la
coincidencia de signo de los *c* entre ciudades (prueba de signos bilateral), y
no el error típico de cada *c* por separado, que el ruido interanual vuelve
inoperante.
```

**Nuevo**

```markdown
La diferencia entre medianas de ventanas temporales anteriores y posteriores a un corte puede combinar un cambio de nivel, evolución térmica y diferencias de muestreo. Para explorar el cambio de nivel condicionado a una tendencia lineal común a ambos periodos se ajusta por mínimos cuadrados, ciudad por ciudad,

> LST = a + b·(año − corte) + c·1{año ≥ corte}   (3)

El coeficiente b describe la tendencia lineal y c el cambio de nivel bajo esos supuestos. Se requieren al menos cinco años válidos a cada lado del corte. El modelo se aplica a la temperatura urbana, la forestal y su diferencia. La coincidencia de signo de c entre ciudades se describe con una prueba de signos bilateral; su interpretación inferencial presupone independencia entre ciudades, que puede incumplirse por la variabilidad regional compartida. La coincidencia de signos no identifica por sí sola un sesgo instrumental ni sustituye la incertidumbre de los coeficientes individuales.
```

**Por qué.** Se explicitan modelo, muestra y supuestos; ni una tendencia regional ni errores compartidos quedan excluidos por una prueba de signos.

### C024. Corte: perfiles exploratorios

**Anterior**

```markdown
El año de corte se trata como hipótesis y se contrasta frente a placebos: la
ecuación (3) se ajusta situando el corte en cada año de 2000 a 2020, y solo se
atribuye el salto a una transición instrumental si la coincidencia de signo
aparece en el año de esa transición y no en los demás. El año 2013 está
preespecificado por el paso de Landsat 7 a 8, de modo que su p no requiere
corrección por multiplicidad; cualquier hallazgo en los otros veinte cortes es
exploratorio y se declara como tal.

El criterio de decisión es la anchura del perfil y no el nivel de significación
en el año hipotetizado. Con muestras de treinta ciudades la prueba de signos
adquiere potencia suficiente para declarar significativo el término *c* de una
serie que solo tiene tendencia, porque una tendencia monótona deja un *c* del
mismo signo en todas las ciudades para casi cualquier corte. Los dos casos se
distinguen por su perfil: una discontinuidad concentra la coincidencia de signo
en los cortes adyacentes al año de la transición, mientras que una tendencia la
reparte a lo largo de todo el intervalo de cortes. Se exige por tanto, para
atribuir una discontinuidad, que el perfil de consistencia sea estrecho y
centrado en el año preespecificado.
```

**Nuevo**

```markdown
El año 2013 se propone por la incorporación de Landsat 8. La ecuación (3) se repite con cortes de 2000 a 2020 para describir la sensibilidad a la fecha. Estos ajustes comparten datos y sus contrastes están correlacionados. Los valores p del corte propuesto se reportan como nominales; los demás cortes son exploratorios y no constituyen una prueba confirmatoria conjunta.

La anchura del perfil no es un criterio validado para distinguir tendencia y discontinuidad. Una tendencia exactamente lineal queda absorbida por b; la monotonía por sí sola no obliga a producir un coeficiente c del mismo signo. La curvatura, las pendientes distintas entre periodos, los huecos de calendario y los cambios de muestreo pueden producir perfiles amplios o concentrados. Por ello, la proximidad de un cambio de nivel a 2013 se considera compatible con la transición instrumental, sin atribuirle un origen exclusivo.
```

**Por qué.** Corrección matemática y calibración de certeza. Se conserva íntegro el análisis de cortes y sus resultados, pero se retira la falsa regla de atribución.

### C025. Agregación: muestras distintas

**Anterior**

```markdown
Las cifras agregadas de la sección 3 son medianas sobre las treinta y una
ciudades amazónicas, salvo las de la Tabla 6 y la Tabla 5, que exigen al menos
cinco años a cada lado del corte y por tanto se calculan sobre treinta ciudades
en la era L5/L7 y treinta y una en la L8/L9, y las series declaradas en 2.1 con
muestra propia. Los años que entran en cualquier agregado son los de
`flag_calidad` publicable o válido, que es el criterio declarado en el protocolo;
restringirlos a publicable excluye ciudades enteras y altera las pendientes
agregadas. La mediana se emplea por robustez frente a las colas.
```

**Nuevo**

```markdown
Las cifras agregadas son medianas entre ciudades, salvo indicación expresa. La Tabla 5 exige al menos cinco observaciones válidas a cada lado de 2013 y reúne treinta ciudades. La Tabla 6 utiliza las ciudades con al menos ocho observaciones válidas dentro de cada era, de acuerdo con el generador de pendientes: treinta en L5/L7 y treinta y una en L8/L9. Los análisis con otros sensores conservan las muestras específicas declaradas en 2.1. Los años admitidos tienen flag_calidad publicable o valido. Restringir la muestra a publicable cambia su cobertura espacial y temporal, por lo que el criterio debe acompañar a los agregados.
```

**Por qué.** La regla de cinco a cada lado solo corresponde a la regresión del corte; sen_decada exige ocho observaciones. Se normaliza el valor literal valido del CSV.

### C026. Cocientes: descripción sin amplificación causal

**Anterior**

```markdown
Tres magnitudes de la Tabla 6 no se calculan igual y conviene distinguirlas:

- Bosque / impermeable es el cociente de las medianas, es decir el cociente entre
  las dos cifras de la tabla.
- El factor de amplificación es la mediana de los cocientes por ciudad, que no
  coincide con el cociente de las medianas y es la magnitud pertinente cuando
  interesa la ciudad típica y no el agregado.
- El acoplamiento es el coeficiente de correlación de Pearson entre ciudades de
  sus dos pendientes de Sen (n = 30 y 31), no una correlación temporal dentro de una
  ciudad: contrasta si las ciudades cuya superficie impermeable se calienta más
  deprisa son también las que tienen un bosque de referencia que se calienta más
  deprisa.

---
```

**Nuevo**

```markdown
En la Tabla 6 se distinguen el cociente de las medianas de las pendientes forestal y urbana, la mediana de los cocientes urbano/forestal por ciudad y la correlación de Pearson entre ambas pendientes entre ciudades. Los dos primeros son estadísticos descriptivos: no representan fracciones de contribución ni factores físicos de amplificación. En particular, los cocientes por ciudad pueden ser inestables si la pendiente forestal es cercana a cero o negativa. La correlación compara ciudades, no la evolución temporal dentro de cada una.

---
```

**Por qué.** Se conserva cada estadístico y se evita convertir cocientes no aditivos en una atribución. Se sustituye la lista por prosa continua.

### C027. Resultados: título de 3.2

**Anterior**

```markdown
### 3.2. Tendencia de la SUHI y replicación entre eras instrumentales
```

**Nuevo**

```markdown
### 3.2. Tendencia de la SUHI por era instrumental
```

**Por qué.** Dos periodos del mismo sistema de observación no constituyen replicaciones independientes.

### C028. Resultados: síntesis de 3.1

**Anterior**

```markdown
El resultado que gobierna el resto del trabajo es
que el estimador es insensible a qué escenas y qué píxeles entran en el
compuesto, y sensible a la hora y a la resolución.
```

**Nuevo**

```markdown
Las intervenciones ensayadas sobre la composición del compuesto no mostraron una reducción de ruido superior al umbral reportado para este diseño; ello no demuestra insensibilidad general a la selección de escenas o píxeles.
```

**Por qué.** Un efecto no detectado no prueba invariancia del estimador; la afirmación original excedía las intervenciones disponibles.

### C029. Resultados: margen de reducción de ruido

**Anterior**

```markdown
La consecuencia práctica es que el diseño del compuesto no admite reducción
adicional de la varianza. El único margen restante es la cadencia de
adquisición, que no constituye una decisión metodológica, y cuyo precio es la
resolución. El protocolo no puede optimizar ese intercambio: solo declararlo.
```

**Nuevo**

```markdown
Los ensayos reportados no identificaron una reducción adicional de la varianza por las intervenciones consideradas. La cadencia de adquisición y la resolución condicionan el muestreo, pero estos ensayos no agotan las posibles decisiones de diseño.
```

**Por qué.** Se limita la conclusión a lo observado sin inventar una estimación de potencia.

### C030. Resultados: significación de tendencias

**Anterior**

```markdown
Sobre la serie completa, la pendiente mediana es +0,33 °C/década, con tendencia
positiva en 27 de las 31 ciudades y significación al 5 % según Mann-Kendall
modificado en 18 de ellas. La corrección por autocorrelación no altera las
pendientes, solo su incertidumbre: sin ella el recuento de significativas sería
mayor. Las cuatro ciudades con pendiente negativa (Aucayacu, Tingo María,
Mazamari y Pangoa) no comparten subregión ni tamaño, y en los dos casos con
significación —Aucayacu, −0,42 °C/década, y Tingo María, −0,20— la sección 3.4
muestra que el descenso procede de una referencia forestal que se calienta más
deprisa que la ciudad, y no de una ciudad que se enfríe.
```

**Nuevo**

```markdown
Sobre la serie completa, la pendiente mediana es +0,33 °C/década, positiva en 27 de las 31 ciudades. Dieciocho tendencias alcanzan significación nominal al 5 % con Mann–Kendall modificado; el recálculo del contraste clásico también produce dieciocho, de modo que la corrección no aumenta aquí el recuento respecto del clásico. Estos contrastes por ciudad no constituyen una prueba conjunta de tendencia regional. Las cuatro ciudades con pendiente negativa son Aucayacu, Tingo María, Mazamari y Pangoa. En Aucayacu (−0,42 °C/década) y Tingo María (−0,20 °C/década) el descenso es nominalmente significativo y coexiste con pendientes positivas de temperatura urbana y forestal, mayores en el término forestal. Esa evolución del contraste no demuestra enfriamiento urbano ni degradación del bosque.
```

**Por qué.** Recalculado sobre los CSV: 18/31 con y sin HR; se verifican por separado los signos de temperatura en ambas ciudades y se evita inferencia ecológica.

### C031. Resultados: comparación entre eras

**Anterior**

```markdown
La segunda era comprende solo 13 años y su pendiente es menos
estable, de modo que la coincidencia no debe leerse como igualdad sino como
replicación, que es la comprobación más estricta que permite este registro. El
resultado se reporta por era y no como ajuste único de 41 años porque la sección
3.5 documenta que ese ajuste está afectado por una discontinuidad.
```

**Nuevo**

```markdown
La segunda era comprende solo 13 años, por lo que su pendiente puede ser sensible a pocos años y al muestreo disponible. El predominio de pendientes positivas en ambas eras no demuestra igualdad de tasas, aceleración ni replicación independiente. Se reportan por separado ante la sensibilidad a un posible cambio de nivel en 2013 (3.5).
```

**Por qué.** Se separa descripción de confirmación y se mantiene el análisis por eras sin afirmar una causa ya establecida.

### C032. Cobertura: remisión a figura

**Anterior**

```markdown
presenta la primera de ellas.
```

**Nuevo**

```markdown
presenta la relación con el crecimiento relativo del área urbana.
```

**Por qué.** La primera fila de Tabla 7 es pérdida de bosque y la Figura 4 representa expansión urbana.

### C033. Cobertura: asociación cercana a cero

**Anterior**

```markdown
es decir ausencia de relación y no una relación débil.
```

**Nuevo**

```markdown
una asociación lineal estimada cercana a cero en esta muestra, sin que ello excluya otros efectos de la urbanización.
```

**Por qué.** R² pequeño no refuta una hipótesis causal general ni relaciones no lineales.

### C034. Cobertura: historia de la muestra

**Anterior**

```markdown
Este resultado es más concluyente que el obtenido sobre doce ciudades, donde la
misma regresión daba R² = 0,090 con *r* positivo. Esa cifra era compatible con
el ruido de una muestra de doce: al triplicar la muestra el coeficiente no se
refina sino que desaparece, y cambia de signo. La ampliación del universo no
debilita la refutación de H1 sino que la robustece, y conviene señalarlo porque
el sentido habitual de una ampliación de muestra es el contrario.
```

**Nuevo**

```markdown
El resultado corresponde a la muestra de treinta y una ciudades y a la métrica de crecimiento relativo empleada. No evalúa densificación, materiales, vegetación interna ni otros cambios urbanos, y no debe interpretarse como una refutación general de su influencia térmica.
```

**Por qué.** Se sustituye el relato interno de muestras previas por el alcance de la estimación vigente; no se retira el resultado R² actual.

### C035. Panel: interpretación de valores p

**Anterior**

```markdown
ambas
con p < 10⁻⁴ por el tamaño del panel y no por la magnitud del efecto.
```

**Nuevo**

```markdown
ambas con p < 10⁻⁴ bajo el contraste reportado; su interpretación requiere considerar la dependencia temporal y entre ciudades.
```

**Por qué.** El valor p depende del tamaño muestral, magnitud y estructura de errores; no puede asignarse exclusivamente al tamaño.

### C036. Panel: no atribución entre predictores

**Anterior**

```markdown
El panel y la regresión entre ciudades responden a preguntas distintas y
conviene no sumarlos. La regresión entre ciudades contrasta si las ciudades que
más crecieron son las que más subieron su SUHI, y la respuesta es que no
(R² = 0,001). El panel contrasta si, dentro de una misma ciudad, los años de
mayor área impermeable son los de mayor SUHI, y la respuesta es que la
asociación existe pero es débil y menor que la del término forestal. La
refutación de la hipótesis convencional se apoya en la primera, que es la que
corresponde a la afirmación habitual en la literatura.

Esto delimita lo que el estudio puede afirmar. Los factores candidatos se
contrastaron y no se verificaron; con R² entre 0,001 y 0,104 no es defendible
presentar factores de riesgo identificados. Lo que queda establecido es la
refutación de la hipótesis convencional y la caracterización de la exposición,
que se desarrolla en 3.6.
```

**Nuevo**

```markdown
El panel y la regresión entre ciudades responden a preguntas distintas. La primera comparación describe la asociación entre el crecimiento relativo y la tendencia de la SUHI entre ciudades; el panel examina variación dentro de cada ciudad bajo las transformaciones utilizadas. Los coeficientes estandarizados del panel no cuantifican contribuciones causales comparables: la temperatura forestal forma parte de la definición de la respuesta y comparte con ella información y errores de medida. La interpretación de sus valores p requiere además una incertidumbre que contemple la dependencia de las observaciones.

Los resultados no identifican un mecanismo dominante. La escasa asociación lineal con el área delimita la capacidad explicativa de esa métrica, sin descartar otros efectos urbanos. La distribución intraurbana de 3.6 caracteriza heterogeneidad térmica superficial y no exposición poblacional.
```

**Por qué.** Se corrige la comparación no identificada entre crecimiento y referencia y se elimina la refutación general; las cifras del panel se conservan por no disponer de su matriz de entrada.

### C037. Acoplamiento: asociación y errores compartidos

**Anterior**

```markdown
Las ciudades cuya superficie impermeable se calienta más deprisa son también las
que tienen un bosque de referencia que se calienta más deprisa: la correlación
entre las dos pendientes de Sen es r = 0,912 en la era L5/L7 y r = 0,873 en la
L8/L9, con las pendientes estimadas dentro de cada era. Esa precisión es
necesaria: un acoplamiento medido sobre la serie completa podría ser un
artefacto de una discontinuidad compartida; medido dentro de cada era, no puede
serlo. El acoplamiento es del mismo orden en ambas eras, mientras que sobre doce
ciudades descendía de 0,795 a 0,686; la caída aparente en la segunda era era un
efecto de muestra pequeña, y el argumento no necesita apoyarse en una era
preferente.
```

**Nuevo**

```markdown
La correlación entre ciudades de las pendientes de Sen urbana y forestal es r = 0,912 en L5/L7 y r = 0,873 en L8/L9, estimadas dentro de cada era. El patrón es compatible con una evolución térmica compartida. Sin embargo, las observaciones Landsat y los errores de recuperación, atmósfera y muestreo son comunes a ambos términos; la estimación por eras no elimina esas fuentes de asociación. Sin intervalos de incertidumbre para la diferencia entre correlaciones no se establece que el acoplamiento sea igual en ambos periodos.
```

**Por qué.** Se reproducen ambas correlaciones y se evita inferir forzamiento físico o estabilidad de parámetros desde valores puntuales.

### C038. Acoplamiento: signo de la tendencia

**Anterior**

```markdown
El signo del indicador depende de cuál de los dos términos varíe más
deprisa, no del estado de la ciudad.
```

**Nuevo**

```markdown
El signo de la tendencia de la diferencia anual describe el cambio del contraste; no basta para evaluar el estado de la ciudad ni se obtiene, en general, restando las pendientes de Sen de sus términos.
```

**Por qué.** Se distingue nivel de SUHI y signo de su tendencia y se respeta la no aditividad de Sen.

### C039. Título de diagnósticos

**Anterior**

```markdown
### 3.5. Artefactos instrumentales y de implementación
```

**Nuevo**

```markdown
### 3.5. Posibles discontinuidades y efectos de implementación
```

**Por qué.** El cambio de nivel de 2013 se conserva como resultado exploratorio, sin causa instrumental demostrada.

### C040. 2013: ventanas y ajuste

**Anterior**

```markdown
**(i) Discontinuidad en la transición Landsat 7→8.** El análisis previo de esta
serie cifraba en +1,02 °C un salto de nivel en 2013 comparando las medianas de
2005–2012 con las de 2013–2020, y concluía que la SUHI lo cancelaba por ser una
diferencia entre superficies medidas en la misma escena. Sobre la serie actual,
ese mismo estimador de ventanas da +1,49 °C en la superficie impermeable,
+1,95 °C en el bosque y −0,22 °C en la SUHI. Pero el estimador de ventanas no
separa el salto de la tendencia (2.8): los centroides de las dos ventanas distan
ocho años, durante los cuales la tendencia real aporta parte de la diferencia.
```

**Nuevo**

```markdown
El primer diagnóstico examina un posible cambio de nivel en 2013, coincidente con la incorporación de Landsat 8. La diferencia entre las medianas agregadas de 2005–2012 y 2013–2020 es +1,49 °C en el término urbano, +1,95 °C en el forestal y −0,22 °C en la SUHI. Estos contrastes no son la mediana de las diferencias por ciudad y no separan un cambio de nivel de la evolución térmica y del muestreo durante el intervalo.
```

**Por qué.** build_cifras_manuscrito.escalon resta dos medianas entre ciudades después de obtener medianas temporales; se aclara su orden y se retira el relato de una cifra histórica ajena al estimador actual.

### C041. 2013: alcance de la separación

**Anterior**

```markdown
Ajustando la ecuación (3), que sí los separa, el resultado es distinto en
naturaleza y no solo en magnitud (Tabla 5).
```

**Nuevo**

```markdown
Con la ecuación (3), que separa ambos componentes bajo el supuesto de una tendencia lineal común, se obtienen los coeficientes de la Tabla 5.
```

**Por qué.** La separación es condicional al modelo y no una identificación causal.

### C042. 2013: interpretación de cortes contiguos

**Anterior**

```markdown
Dos cortes contiguos alrededor del año de hipótesis es precisamente lo que
produce una discontinuidad genuina, porque un escalón situado en 2013 hace que
el contraste con corte en 2012 recoja casi el mismo desplazamiento. La superficie
impermeable, en cambio, no presenta discontinuidad en 2013:
```

**Nuevo**

```markdown
La concentración en cortes próximos a 2013 es compatible con un cambio de nivel, pero no demuestra su causa ni descarta otras formas de evolución temporal. En la superficie urbana no se detecta una coincidencia de signos en 2013 bajo este modelo:
```

**Por qué.** Cortes contiguos no son una firma suficiente ni la falta de significación demuestra ausencia de cambio.

### C043. 2013: SUHI y anchura del perfil

**Anterior**

```markdown
La SUHI hereda ese desplazamiento con el signo contrario, como exige la ecuación
(1): su salto ajustado en 2013 es de −0,44 °C, con el mismo signo en
25 de las 30 ciudades (p < 10⁻³), magnitud compatible con la diferencia entre
los saltos de los dos términos. Pero su perfil placebo no permite leer ese valor como una
discontinuidad limpia, porque es ancho: la coincidencia de signo aparece en diez
de los veintiún cortes, repartidos entre 2000 y 2016 —2000, 2006, 2007, 2008,
2011, 2012, 2013, 2014, 2015 y 2016—. Ese reparto es la firma de una tendencia
monótona absorbida por el término de salto, no de un escalón, y es coherente con
que la SUHI sea el único de los tres términos con una tendencia multidecadal
robusta. El diagnóstico de 2.8, aplicado a los tres términos, deja por tanto el
escalón en el término forestal y la tendencia en la SUHI.
```

**Nuevo**

```markdown
En la SUHI, el coeficiente ajustado en 2013 es −0,44 °C, negativo en 25 de las 30 ciudades (p nominal < 0,001). Con los mismos años y la misma matriz de diseño, los coeficientes por ciudad satisfacen c_SUHI = c_urbana − c_forestal; las medianas entre ciudades no tienen por qué satisfacer esa igualdad. La coincidencia nominal de signos aparece en diez de los veintiún cortes: 2000, 2006, 2007, 2008, 2011, 2012, 2013, 2014, 2015 y 2016. Este perfil amplio muestra sensibilidad a la fecha propuesta y no permite atribuir el coeficiente a una tendencia monótona ni descartar un cambio de nivel. Los perfiles de los tres términos describen la respuesta del modelo, sin establecer una clasificación inequívoca entre tendencia y discontinuidad.
```

**Por qué.** Se preservan magnitudes y recuentos reproducidos. La identidad OLS sí es exacta por ciudad; la clasificación por anchura no está validada.

### C044. 2013: composición anual y atribución física

**Anterior**

```markdown
Conviene subrayar que este diagnóstico es el inverso del que daba la versión
anterior de la serie, y que la diferencia no está en el estimador sino en el
denominador. Con una referencia forestal congelada, el conjunto de píxeles de
bosque se degradaba a lo largo de la serie —en siete ciudades ni siquiera era
bosque al principio— y esa degradación progresiva entraba en el término forestal
como una tendencia espuria, ensanchando su perfil de placebos y estrechando el de
la SUHI. Al derivar la referencia del mismo producto y del mismo año que el
numerador, la deriva de composición desaparece del denominador y el perfil se
reordena. Es un argumento a favor de la referencia anual que no estaba previsto y
que no depende de ninguna elección de este trabajo: lo fija el contraste de 2.8.

La interpretación física que admite un escalón en el término forestal y no en el
impermeable es la misma que ya se apuntaba, con el signo correcto: el cambio de
instrumento va acompañado de un cambio de algoritmo de recuperación (Gerace y
Montanaro, 2017), y la emisividad del dosel y la de una superficie impermeable no
se recuperan con el mismo sesgo en ambos esquemas. La consecuencia operativa es
que el ajuste de la SUHI sobre 1985–2025 está afectado: la pendiente mediana de
la serie completa (+0,33 °C/década) queda por debajo de las dos pendientes por
era (+0,44 y +0,77), que es exactamente lo que produce un escalón negativo a
mitad de serie.
```

**Nuevo**

```markdown
La referencia anual no mantiene fijo el conjunto de píxeles. Por ello, el patrón forestal puede combinar cambios térmicos, cambios de composición y errores de clasificación o recuperación; la ecuación (3) no permite separarlos. La coincidencia con la transición instrumental justifica examinar esa hipótesis, pero no demuestra un sesgo diferencial de emisividad. La corrección de luz parásita del TIRS estudiada por Gerace y Montanaro (2017) no constituye una validación de esa atribución en estas ciudades. La pendiente mediana de la serie completa (+0,33 °C/década) es inferior a las pendientes por era (+0,44 y +0,77); esa relación es compatible con un cambio negativo de nivel, pero no lo identifica de forma exclusiva.
```

**Por qué.** Por instrucción del autor se retira la discusión histórica de la referencia congelada; se conserva el problema de composición vigente. No se confunde una corrección TIRS con demostración de sesgo de emisividad.

### C045. 2013: cortes alternativos

**Anterior**

```markdown
No se interpretan ni se usan en este trabajo.
```

**Nuevo**

```markdown
Se emplean únicamente para describir la sensibilidad al año de corte, sin atribuirles un proceso físico.
```

**Por qué.** Los cortes alternativos sí se usaban en el argumento y deben reconocerse como exploratorios.

### C046. Deriva y agregación en prosa

**Anterior**

```markdown
**(ii) Deriva orbital de dos sensores, no de uno.**
```

**Nuevo**

```markdown
El segundo diagnóstico se refiere a la deriva orbital de Terra y afecta a sus dos sensores.
```

**Por qué.** Se conserva el resultado y su orden, sustituyendo el rótulo de informe por una transición expositiva.

### C047. Agregación en prosa

**Anterior**

```markdown
**(iii) Agregación por presencia en lugar de fracción de área.**
```

**Nuevo**

```markdown
El tercer diagnóstico examina la agregación por presencia frente a la fracción de área.
```

**Por qué.** Mismo contenido y posición en prosa continua.

### C048. Agregación: alcance del efecto

**Anterior**

```markdown
El efecto es sistemático y
unidireccional:
```

**Nuevo**

```markdown
En la comparación reportada, el cambio agregado tiene una dirección definida:
```

**Por qué.** Un contraste agregado no demuestra una propiedad sistemática por ciudad ni universal del algoritmo.

### C049. Título de heterogeneidad

**Anterior**

```markdown
### 3.6. Exposición al extremo dentro de la superficie impermeable
```

**Nuevo**

```markdown
### 3.6. Heterogeneidad térmica dentro del dominio urbano
```

**Por qué.** No hay ponderación por población, actividad ni exposición térmica personal.

### C050. Percentil anual emparejado

**Anterior**

```markdown
El nivel mediano describe la ciudad, no la exposición de quien la habita. Dentro
del propio dominio impermeable, el percentil 95 de la LST supera a la mediana en
4,13 °C en la ciudad típica, con un rango de 3,16 °C en Bellavista a 9,47 °C en
Iquitos (Tabla 3). El 5 % más cálido de Iquitos se sitúa 16,38 °C sobre su bosque
de referencia, frente a los 6,91 °C de su mediana: la mediana no representa la
exposición de la población.
```

**Nuevo**

```markdown
Para cada ciudad se calculó la mediana de las diferencias anuales emparejadas entre el percentil 95 y la mediana de la temperatura del dominio urbano, sobre años con ambas medidas válidas. La mediana entre ciudades de esa brecha es 4,11 °C, con un rango de 3,24 °C en Aucayacu a 9,45 °C en Iquitos (Tabla 3). En Iquitos, las medianas multianuales de los excesos del percentil 95 y de la mediana urbana sobre el bosque son 16,38 y 6,91 °C, respectivamente; su resta no sustituye la brecha anual emparejada. Estos estadísticos describen la distribución espacial del compuesto anual, no extremos diarios ni exposición poblacional.
```

**Por qué.** Recálculo de P95_t−P50_t desde SUHI_C_expansion_C−SUHI_A_expansion_C, con referencia común cancelada. No se resta la mediana multianual de cada término.

### C051. UTFVI: cautela sobre la interpretación

**Anterior**

```markdown
La causa es la definición del índice, que se construye contra la media
de escena, y aquí la escena es bosque: con la línea base más fría posible, la
escala de Zhang et al. (2006) asigna casi toda la trama urbana a su clase más
desfavorable. Es un resultado del régimen, no un defecto del dato, y tiene dos
consecuencias de interpretación.
```

**Nuevo**

```markdown
La interpretación depende de la definición exacta del índice, de su referencia térmica y de sus umbrales, cuya atribución a Zhang et al. (2006) permanece bibliográficamente incompleta. Los resúmenes por clase disponibles no permiten verificar la fracción conjunta anual de las clases 1 a 3. Estos porcentajes requieren ese recálculo antes de fundamentar una interpretación ecológica; no demuestran que la referencia sea la más fría posible. Hay dos cuestiones de presentación que deben revisarse tras verificar el índice.
```

**Por qué.** Se conserva literalmente la frase numérica pendiente, como exige el encargo, y se declara su falta de verificación; no se atribuye una causa sin fórmula e insumos anuales.

### C052. UTFVI: tendencia plana

**Anterior**

```markdown
una
tendencia plana indica saturación del indicador y no estabilización del
fenómeno, y debe marcarse como tal.
```

**Nuevo**

```markdown
una tendencia plana puede coexistir con cambios dentro de las clases; por sí sola no demuestra saturación ni estabilización térmica.
```

**Por qué.** No es una consecuencia necesaria de que una clase ocupe más de la mitad del dominio.

### C053. Escalas de intensidad: umbral y Lamas

**Anterior**

```markdown
las treinta y una ciudades caerían en el mismo intervalo.
```

**Nuevo**

```markdown
no todas las ciudades quedan en ese intervalo: la mediana de Lamas, 3,93 °C, es inferior a 4 °C.
```

**Por qué.** La afirmación universal contradice la Tabla 3. La procedencia bibliográfica de esa escala de 4 °C queda pendiente.

### C054. Escalas de intensidad: orden relativo

**Anterior**

```markdown
Cualquier categorización en este
régimen debe derivarse de la propia muestra y declararse como orden relativo y no
como grado absoluto.
```

**Nuevo**

```markdown
Una categorización derivada de esta muestra debe declararse como orden relativo, sin atribuirle validez ecológica o sanitaria absoluta.
```

**Por qué.** No se deduce que toda categorización posible tenga que derivarse de esta muestra.

### C055. Multisensor: falta de significación no es equivalencia

**Anterior**

```markdown
no es significativo (z = +0,90), de modo que se
publican como series paralelas y concordantes, sin fusionarlas.
```

**Nuevo**

```markdown
no es significativo (z = +0,90); esta falta de detección no demuestra equivalencia, por lo que se mantienen como series paralelas sin fusionarlas.
```

**Por qué.** Se conserva la cifra no recalculable y se corrige su interpretación estadística. La retirada del análisis nocturno se propone, no se ejecuta.

### C056. H1: asociación sin refutación causal

**Anterior**

```markdown
No se
verifica como explicación principal, y el contraste entre ciudades es más
desfavorable cuanto mayor es la muestra.
```

**Nuevo**

```markdown
La asociación lineal estimada entre crecimiento relativo y tendencia es cercana a cero en esta muestra. No permite ordenar contribuciones causales del área y de la referencia forestal ni refutar otros efectos de la urbanización.
```

**Por qué.** La dependencia de la definición y la escala no se ha medido sobre la misma respuesta que el efecto del crecimiento.

### C057. H2: cocientes descriptivos

**Anterior**

```markdown
la superficie
impermeable, sin capacidad evaporativa, amplifica por 1,69 en la primera era y
1,62 en la segunda. La hipótesis es compatible con los datos.
```

**Nuevo**

```markdown
la mediana de los cocientes de pendientes urbana/forestal es 1,69 en la primera era y 1,62 en la segunda. Estos cocientes son compatibles con diferencias de evolución térmica, pero no identifican un factor físico de amplificación ni un forzamiento compartido.
```

**Por qué.** Ambos cocientes se recalculan; una clase urbana no carece necesariamente de evaporación y una razón de pendientes no prueba mecanismo.

### C058. H2: estabilidad entre eras no probada

**Anterior**

```markdown
El factor de amplificación no presenta cambio entre eras, y conviene decirlo
porque una versión previa de este análisis reportaba un aumento. Ese aumento
procedía de restringir los años agregados a los de calidad publicable en lugar
de aplicar el criterio declarado en el protocolo, que admite también los años
válidos; con el criterio correcto el factor queda en 1,69 y 1,62, es decir sin
cambio apreciable. La amplificación es por tanto un rasgo estable del régimen y
no un proceso en curso. La sección 3.8 descarta además que su magnitud proceda del crecimiento
del dominio impermeable: con dominio fijo la tendencia es mayor, no menor.
```

**Nuevo**

```markdown
La proximidad de esos dos cocientes puntuales no demuestra estabilidad entre eras: no se ha estimado la incertidumbre de su diferencia y las pendientes forestales cercanas a cero pueden producir razones inestables. La sensibilidad al dominio urbano requiere comprobar el contraste de 3.8 sobre los mismos años; aun si cambiase la pendiente, ello no identificaría por sí solo un factor de amplificación.
```

**Por qué.** Se conserva el resultado descriptivo 1,69/1,62, pero se limita la inferencia de invariancia y no se usa un contraste no reproducible como prueba cerrada.

### C059. H3: calentamiento forestal no implica degradación

**Anterior**

```markdown
H3, degradación del bosque de referencia. Si fuese el proceso dominante la SUHI
disminuiría en lugar de aumentar, que es lo que se observa en Tingo María y
Aucayacu. H3 no explica el aumento general, pero sí las cuatro excepciones de
3.2, y explica por qué el signo del indicador no basta para evaluar una ciudad.
La sección 3.8 añade que la degradación no es un artefacto de la composición de
la referencia: el bosque definido de forma estricta se calienta +0,77 °C/década
por sí solo.
```

**Nuevo**

```markdown
H3, degradación del bosque de referencia. Un calentamiento forestal mayor que el urbano puede reducir el contraste, como ocurre en las pendientes estimadas de Aucayacu y Tingo María. Sin embargo, el calentamiento no demuestra degradación ecológica: también puede reflejar variabilidad climática, muestreo o composición de la referencia. Los contrastes de 3.8 requieren verificación antes de atribuir el patrón a un proceso concreto.
```

**Por qué.** Se corrige la atribución no medida sin retirar la hipótesis ni los resultados de 3.8, conservados como pendientes.

### C060. Interpretación sin restar pendientes de Sen

**Anterior**

```markdown
La SUHI se calcula contra una referencia supuestamente estable, y en la Amazonía
esa suposición no se cumple. De ello se siguen tres consecuencias operativas:

1. La SUHI subestima el calentamiento urbano absoluto. Una superficie que se
   calienta +1,07 °C/década aparece como +0,65 si se mide contra un bosque que se
   calienta +0,32. A ello se añade el sesgo de composición de la referencia
   cuantificado en 3.8, que opera en el mismo sentido.
2. Una reducción de la SUHI no constituye necesariamente una mejora: puede
   indicar que la referencia se degrada más rápido que la ciudad.
3. Para adaptación, la SUHI por sí sola es insuficiente. Deben reportarse los dos
   términos por separado, por era instrumental, y acompañarse de la cola cálida
   de la distribución intraurbana, que es donde está la exposición (3.6).
```

**Nuevo**

```markdown
La SUHI cuantifica un contraste y no exige que la referencia sea térmicamente constante. Una reducción del contraste puede coexistir con calentamiento de ambas superficies; no demuestra una mejora urbana ni degradación forestal. Las pendientes de Sen se estiman por separado y no deben restarse para asignar aportes porcentuales. Para interpretar el cambio se reportan ambos términos sobre los mismos años y por era instrumental. La heterogeneidad térmica intraurbana añade información sobre la superficie, pero su uso en adaptación requiere temperatura del aire y datos de distribución y actividad de la población.
```

**Por qué.** Se corrige el ejemplo numérico no aditivo (1,07−0,32 no es 0,65), sin introducir un reparto alternativo inventado; la igualdad anual no se traslada a Sen.

### C061. Literatura: relación superficie–aire

**Anterior**

```markdown
los bosques son el único tipo de cobertura que mantiene un
acoplamiento fuerte superficie–aire (Mildrexler et al., 2011),
```

**Nuevo**

```markdown
los bosques influyen en la relación entre temperatura superficial y temperatura del aire (Mildrexler et al., 2011),
```

**Por qué.** Se limita el alcance de la referencia ya citada sin añadir literatura.

### C062. Protocolo: alcance del contraste de 2013

**Anterior**

```markdown
El artefacto (i) obliga además a corregir una regla que este mismo proyecto había
formulado. De la versión anterior del análisis se había derivado que todo
estadístico de nivel debe declarar su era instrumental y que los de diferencia
pueden cruzarla, con el argumento de que una diferencia entre dos superficies de
la misma escena cancela cualquier desplazamiento común. El argumento es correcto
pero incompleto: cancela el desplazamiento común y no el cambio en el contraste
entre superficies de emisividad distinta. Medido con un estimador que separa el
salto de la tendencia, el desplazamiento común en 2013 no es detectable y el
cambio en el contraste sí lo es. La regla revisada es que ningún estadístico,
de nivel o de diferencia, cruza una transición instrumental sin contraste
previo, y que el contraste debe incluir placebos sobre el año del corte: sin
ellos, un salto ajustado en el año que se sospecha se encuentra siempre.

Conviene señalar que el error anterior no provino de los datos sino del
estimador. Comparar dos ventanas temporales es el procedimiento más extendido
para documentar discontinuidades entre sensores, y produce aquí un resultado
cualitativamente equivocado porque confunde el salto con ocho años de tendencia.
```

**Nuevo**

```markdown
El diagnóstico de 2013 recuerda que una diferencia entre superficies cancela solo un desplazamiento idéntico en ambos términos, sobre observaciones y soportes comparables. No garantiza inmunidad a sesgos diferenciales, cambios de muestreo o composición. El cambio de nivel estimado en la SUHI recomienda examinar la homogeneidad antes de combinar eras; la coincidencia temporal con una transición instrumental no identifica su causa. El perfil de cortes es una herramienta exploratoria de sensibilidad y debe acompañarse de alternativas para la forma temporal y el muestreo, sin convertir su anchura en una regla de atribución.

La comparación de ventanas y la ecuación (3) estiman magnitudes distintas. La primera resume cambios de nivel observados entre periodos; la segunda estima un desplazamiento condicionado a una tendencia lineal común. La discrepancia entre ambas no demuestra por sí sola que una sea un error instrumental ni que la otra recupere el mecanismo físico.
```

**Por qué.** Se corrige la conclusión cerrada sin retirar la comparación de estimadores. No se presenta como hecho una universalidad metodológica no documentada.

### C063. Limitaciones: causalidad

**Anterior**

```markdown
- La atribución es correlacional.
```

**Nuevo**

```markdown
- Las asociaciones son correlacionales y no identifican contribuciones causales.
```

**Por qué.** Una atribución causal no se obtiene de los ajustes presentados.

### C064. Limitaciones: filtro y referencia débil

**Anterior**

```markdown
- Los agregados dependen del criterio de selección de años. Se emplea el
  declarado en el protocolo (calidad publicable o válida); el resultado de
  restringirlos a publicable se documenta en la cabecera de este manuscrito y
  altera el factor de amplificación lo bastante para invertir su tendencia entre
  eras, lo que recomienda declarar el criterio junto a cualquier agregado.
```

**Nuevo**

```markdown
- Los agregados dependen del criterio de selección de años. Se admiten los estados publicable y valido, pero el control físico también descarta valores según umbrales de SUHI y de temperatura forestal. Una SUHI positiva no es una necesidad de la definición, y esa selección requiere una sensibilidad independiente del resultado. Quillabamba conserva 37 años útiles con entre 661 y 1248 píxeles forestales, aproximadamente 59,5–112,3 ha de celdas de 30 m; su soporte reducido exige un contraste específico. El umbral de 1000 píxeles del generador de referencia solo registra años de soporte insuficiente, sin excluirlos automáticamente.
```

**Por qué.** Se retira la remisión a cabecera obsoleta y se documentan filtros reales y soporte recalculado, que no coincide con 661–798 de la petición. No se decide excluir la ciudad.

### C065. Limitaciones: discontinuidad condicional

**Anterior**

```markdown
- La discontinuidad de 2013 está medida y no corregida: se evita analizando por
  eras, en lugar de aplicar un ajuste de intercalibración. El ajuste exigiría una
  caracterización del sesgo de contraste por pares de emisividad que este trabajo
  no aporta.
```

**Nuevo**

```markdown
- El cambio de nivel de 2013 se estima bajo un modelo específico y no se corrige mediante intercalibración. El análisis por eras reduce la exposición a esa transición, pero no elimina otros cambios instrumentales ni demuestra homogeneidad interna. Atribuir o corregir un sesgo diferencial exige comparaciones independientes entre sensores y superficies.
```

**Por qué.** Se limita la certeza y se conserva la decisión analítica por eras.

### C066. Limitaciones: muestras de panel y MODIS

**Anterior**

```markdown
- El universo analizado son las treinta y una ciudades amazónicas con serie
  homogénea 1985–2025. Dos análisis no lo alcanzan por falta de insumo y no por
  criterio: la comparación pareada con MODIS de 3.1 (diez ciudades) y el modelo
  de panel de 3.3 (doce ciudades, las que disponen de máscara impermeable de
  10 m). Ampliar ambos requiere descarga adicional y no cambia ningún criterio
  de selección.
```

**Nuevo**

```markdown
- Las treinta y una ciudades tienen cobertura temporal desigual dentro de 1985–2025. La comparación Landsat–MODIS usa una muestra restringida por soporte espacial, mientras que el panel se reporta sobre 31 ciudades y 278 observaciones, según 3.3. Las menciones a diez y dieciocho ciudades en los análisis de ruido requieren conciliar sus criterios de elegibilidad. Los análisis nocturnos residuales tienen otra muestra y requieren una decisión de alcance antes del envío.
```

**Por qué.** Se corrige la contradicción interna doce/31 del panel con la cifra reportada actual, sin fingir haber reproducido la matriz ausente; MODIS no es mera falta de descarga.

### C067. Limitaciones: gradiente altitudinal como escenario

**Anterior**

```markdown
A 0,6 °C por cada 100 m eso supone entre 0,20 y
  0,54 °C de enfriamiento de la referencia por altitud y no por cobertura, que
  inflan la SUHI de esas ciudades en la misma cantidad. En la llanura el efecto
  es despreciable (Iquitos, +12 m, 0,07 °C). No se corrige: se declara como cota
  superior del contraste en selva alta. Ensanchar la banda a ±300 m duplicaría
  este sesgo sin alterar en nada las ciudades de llanura.
```

**Nuevo**

```markdown
Bajo el supuesto ilustrativo de un gradiente de 0,6 °C por cada 100 m, los desniveles indicados equivaldrían a 0,20–0,55 °C, y los 12 m de Iquitos a 0,07 °C. No son estimaciones medidas ni cotas superiores del sesgo de LST: el gradiente térmico del dosel debe evaluarse con observaciones comparables. Tampoco puede suponerse que ampliar la banda a ±300 m duplique el sesgo sin recalcular la distribución de elevaciones y temperaturas.
```

**Por qué.** 33–91 m multiplicados por 0,006 dan 0,198–0,546 °C. Un gradiente atmosférico supuesto no es una corrección validada de temperatura superficial.

### C068. Limitaciones en prosa continua

**Anterior**

```markdown
### 4.4. Limitaciones

- La LST no es temperatura del aire ni un índice de estrés térmico; no se deducen
  de ella efectos sobre el confort o la salud.
- Las asociaciones son correlacionales y no identifican contribuciones causales.
- La segunda era instrumental comprende solo 13 años, de modo que sus pendientes
  son menos estables que las de la primera.
- Las cifras de ruido interanual y de longitud mínima de bloque se estiman sobre
  las diez ciudades que resuelven las dos series térmicas a su resolución
  nativa, que son las de mancha urbana mayor, de modo que su extrapolación al
  resto del universo es un supuesto. El contraste con la predicción del muestreo
  acota el orden de magnitud y no más: la desviación por ciudad va de −57 % a
  +37 %.
- Los agregados dependen del criterio de selección de años. Se admiten los estados publicable y valido, pero el control físico también descarta valores según umbrales de SUHI y de temperatura forestal. Una SUHI positiva no es una necesidad de la definición, y esa selección requiere una sensibilidad independiente del resultado. Quillabamba conserva 37 años útiles con entre 661 y 1248 píxeles forestales, aproximadamente 59,5–112,3 ha de celdas de 30 m; su soporte reducido exige un contraste específico. El umbral de 1000 píxeles del generador de referencia solo registra años de soporte insuficiente, sin excluirlos automáticamente.
- El cambio de nivel de 2013 se estima bajo un modelo específico y no se corrige mediante intercalibración. El análisis por eras reduce la exposición a esa transición, pero no elimina otros cambios instrumentales ni demuestra homogeneidad interna. Atribuir o corregir un sesgo diferencial exige comparaciones independientes entre sensores y superficies.
- Tres ciudades carecen de referencia forestal a 1 km y no tienen valor en las
  series gruesas.
- Los contrastes decenales cuyo par de décadas cruza 2013 incorporan la
  discontinuidad y se reportan marcados.
- La saturación de la escala UTFVI impide comparar la condición ecológica de
  estas ciudades con la de estudios en otros regímenes.
- Las treinta y una ciudades tienen cobertura temporal desigual dentro de 1985–2025. La comparación Landsat–MODIS usa una muestra restringida por soporte espacial, mientras que el panel se reporta sobre 31 ciudades y 278 observaciones, según 3.3. Las menciones a diez y dieciocho ciudades en los análisis de ruido requieren conciliar sus criterios de elegibilidad. Los análisis nocturnos residuales tienen otra muestra y requieren una decisión de alcance antes del envío.
- El bosque de referencia se resuelve año a año con el mismo producto que el
  numerador, pero ese producto termina en 2025 mientras el archivo Landsat llega
  a 2026, de modo que el último año queda fuera de la serie homogénea.
- El dominio de referencia admite una banda altitudinal de ±150 m, y dentro de
  ella el bosque disponible no se reparte de forma simétrica: en las ciudades de
  selva alta queda ladera arriba, con una elevación mediana entre 33 y 91 m por
  encima del dominio urbano. Bajo el supuesto ilustrativo de un gradiente de 0,6 °C por cada 100 m, los desniveles indicados equivaldrían a 0,20–0,55 °C, y los 12 m de Iquitos a 0,07 °C. No son estimaciones medidas ni cotas superiores del sesgo de LST: el gradiente térmico del dosel debe evaluarse con observaciones comparables. Tampoco puede suponerse que ampliar la banda a ±300 m duplique el sesgo sin recalcular la distribución de elevaciones y temperaturas.

---
```

**Nuevo**

```markdown
### 4.4. Limitaciones

La LST no es temperatura del aire ni un índice de estrés térmico; no se deducen de ella efectos sobre el confort o la salud.

Las asociaciones son correlacionales y no identifican contribuciones causales.

La segunda era instrumental comprende solo 13 años, de modo que sus pendientes son menos estables que las de la primera.

Las cifras de ruido interanual y de longitud mínima de bloque se estiman sobre las diez ciudades que resuelven las dos series térmicas a su resolución nativa, que son las de mancha urbana mayor, de modo que su extrapolación al resto del universo es un supuesto. El contraste con la predicción del muestreo acota el orden de magnitud y no más: la desviación por ciudad va de −57 % a +37 %.

Los agregados dependen del criterio de selección de años. Se admiten los estados publicable y valido, pero el control físico también descarta valores según umbrales de SUHI y de temperatura forestal. Una SUHI positiva no es una necesidad de la definición, y esa selección requiere una sensibilidad independiente del resultado. Quillabamba conserva 37 años útiles con entre 661 y 1248 píxeles forestales, aproximadamente 59,5–112,3 ha de celdas de 30 m; su soporte reducido exige un contraste específico. El umbral de 1000 píxeles del generador de referencia solo registra años de soporte insuficiente, sin excluirlos automáticamente.

El cambio de nivel de 2013 se estima bajo un modelo específico y no se corrige mediante intercalibración. El análisis por eras reduce la exposición a esa transición, pero no elimina otros cambios instrumentales ni demuestra homogeneidad interna. Atribuir o corregir un sesgo diferencial exige comparaciones independientes entre sensores y superficies.

Tres ciudades carecen de referencia forestal a 1 km y no tienen valor en las series gruesas.

Los contrastes decenales cuyo par de décadas cruza 2013 incorporan la discontinuidad y se reportan marcados.

La saturación de la escala UTFVI impide comparar la condición ecológica de estas ciudades con la de estudios en otros regímenes.

Las treinta y una ciudades tienen cobertura temporal desigual dentro de 1985–2025. La comparación Landsat–MODIS usa una muestra restringida por soporte espacial, mientras que el panel se reporta sobre 31 ciudades y 278 observaciones, según 3.3. Las menciones a diez y dieciocho ciudades en los análisis de ruido requieren conciliar sus criterios de elegibilidad. Los análisis nocturnos residuales tienen otra muestra y requieren una decisión de alcance antes del envío.

El bosque de referencia se resuelve año a año con el mismo producto que el numerador, pero ese producto termina en 2025 mientras el archivo Landsat llega a 2026, de modo que el último año queda fuera de la serie homogénea.

El dominio de referencia admite una banda altitudinal de ±150 m, y dentro de ella el bosque disponible no se reparte de forma simétrica: en las ciudades de selva alta queda ladera arriba, con una elevación mediana entre 33 y 91 m por encima del dominio urbano. Bajo el supuesto ilustrativo de un gradiente de 0,6 °C por cada 100 m, los desniveles indicados equivaldrían a 0,20–0,55 °C, y los 12 m de Iquitos a 0,07 °C. No son estimaciones medidas ni cotas superiores del sesgo de LST: el gradiente térmico del dosel debe evaluarse con observaciones comparables. Tampoco puede suponerse que ampliar la banda a ±300 m duplique el sesgo sin recalcular la distribución de elevaciones y temperaturas.

---
```

**Por qué.** Cambio solo de formato y conexión de frases: se conserva cada limitación en su orden. Las cifras no recalculables siguen pendientes en el registro.

### C069. Conclusión 1: pendientes actuales

**Anterior**

```markdown
1. La SUHI diurna de treinta y una ciudades amazónicas aumenta +0,52 y
   +0,65 °C/década según la era instrumental, y el valor se replica en las dos
   eras del registro Landsat, con sensores y periodos distintos.
```

**Nuevo**

```markdown
1. Las medianas de las pendientes de Sen de la SUHI diurna son +0,44 °C/década en 1985–2012 y +0,77 °C/década en 2013–2025, con predominio de pendientes positivas en ambas eras. La diferente longitud de los periodos y la incertidumbre de las pendientes impiden interpretar esa diferencia como una aceleración demostrada.
```

**Por qué.** Recálculo por era; se corrigen cifras residuales y se limita la lectura de replicación.

### C070. Conclusión 2: expansión

**Anterior**

```markdown
2. La expansión urbana no explica ese aumento (R² = 0,001 entre ciudades), pese a
   crecimientos del área impermeable de 1,5 a 9,6 veces. El resultado es una
   refutación, no una atribución, y se refuerza al triplicar la muestra.
```

**Nuevo**

```markdown
2. El crecimiento relativo del área urbana presenta una asociación lineal cercana a cero con la tendencia de la SUHI entre ciudades (R² = 0,001), pese a crecimientos de 1,5 a 9,6 veces. Este resultado limita la utilidad de esa métrica y no excluye otros efectos de la urbanización.
```

**Por qué.** Se conserva el resultado de cobertura sin refutar una causa no identificada.

### C071. Conclusión 3: correlaciones y cocientes

**Anterior**

```markdown
3. Ambas superficies se calientan acopladas (r = 0,883 y 0,878 dentro de cada
   era). La SUHI es el residuo diferencial, y la superficie impermeable amplifica
   el forzamiento compartido por un factor de 1,5 a 1,7, estable entre eras.
```

**Nuevo**

```markdown
3. Las pendientes urbana y forestal están correlacionadas entre ciudades dentro de cada era (r = 0,912 y 0,873). La mediana de los cocientes urbano/forestal es 1,69 y 1,62, respectivamente; estos valores descriptivos no identifican un factor físico de amplificación ni demuestran estabilidad entre eras.
```

**Por qué.** Correlaciones y cocientes recalculados. Se corrige la atribución sin retirar los estadísticos.

### C072. Conclusión 4: verificación pendiente

**Anterior**

```markdown
4. El bosque de referencia no es estable. Se calienta +0,77 °C/década incluso
   restringido a los píxeles que dos productos independientes clasifican como
   bosque, de modo que la SUHI mide contraste y no calentamiento, y puede
   descender mientras ambas superficies se calientan.
```

**Nuevo**

```markdown
4. La SUHI mide contraste y puede descender mientras ambas superficies se calientan. El contraste de bosque estricto de 3.8 reporta +0,77 °C/década, pero requiere verificar su procedencia y soporte antes de establecer la estabilidad térmica o de composición de la referencia anual.
```

**Por qué.** Se mantiene la cifra que no puede recalcularse y se explicita su carácter pendiente, en lugar de usarla como conclusión cerrada.

### C073. Conclusión 5: cambio de nivel

**Anterior**

```markdown
5. La definición explícita de la unidad de análisis permitió identificar tres
   artefactos interpretados como señal física. Uno de ellos, una discontinuidad
   de −0,30 °C en la SUHI en la transición Landsat 7→8 ausente del nivel de la
   escena, invierte la regla que suponía inmunes a los estadísticos de
   diferencia y exige contrastar toda transición instrumental con placebos sobre
   el año del corte. Un salto se declara por la anchura de su perfil de
   consistencia y no por su nivel de significación: con muestras grandes, una
   tendencia monótona produce un término de salto significativo en casi
   cualquier año de corte.
```

**Nuevo**

```markdown
5. El modelo con corte en 2013 estima cambios de nivel medianos de +0,90 °C en el término forestal y −0,44 °C en la SUHI. Estos resultados justifican examinar la homogeneidad temporal, pero no identifican una causa instrumental. La anchura del perfil de cortes es exploratoria y no constituye un criterio validado de atribución.
```

**Por qué.** Se sustituyen cifras residuales por los coeficientes reproducidos y se corrige la regla inválida de anchura.

### C074. Conclusión 6: brecha y exposición

**Anterior**

```markdown
6. Dentro de la superficie impermeable, el percentil 95 supera a la mediana en
   4,1 °C en la ciudad típica y en 9,5 °C en Iquitos, de modo que el nivel
   mediano no describe la exposición. La escala ecológica UTFVI y las escalas de
   intensidad calibradas en ciudades templadas saturan en este régimen, porque la
   referencia es la línea base más fría posible.
```

**Nuevo**

```markdown
6. La brecha anual emparejada entre el percentil 95 y la mediana urbana alcanza 4,11 °C en la ciudad típica y 9,45 °C en Iquitos. Describe heterogeneidad térmica superficial, sin equivaler a exposición poblacional. La interpretación ecológica del UTFVI requiere verificar su fórmula, fuente y agregación anual antes de concluir saturación.
```

**Por qué.** Recálculo emparejado y calibración de exposición y condición ecológica; se conserva el resultado de heterogeneidad.

### C075. Conclusiones en prosa continua

**Anterior**

```markdown
## 5. Conclusiones

1. Las medianas de las pendientes de Sen de la SUHI diurna son +0,44 °C/década en 1985–2012 y +0,77 °C/década en 2013–2025, con predominio de pendientes positivas en ambas eras. La diferente longitud de los periodos y la incertidumbre de las pendientes impiden interpretar esa diferencia como una aceleración demostrada.

2. El crecimiento relativo del área urbana presenta una asociación lineal cercana a cero con la tendencia de la SUHI entre ciudades (R² = 0,001), pese a crecimientos de 1,5 a 9,6 veces. Este resultado limita la utilidad de esa métrica y no excluye otros efectos de la urbanización.

3. Las pendientes urbana y forestal están correlacionadas entre ciudades dentro de cada era (r = 0,912 y 0,873). La mediana de los cocientes urbano/forestal es 1,69 y 1,62, respectivamente; estos valores descriptivos no identifican un factor físico de amplificación ni demuestran estabilidad entre eras.

4. La SUHI mide contraste y puede descender mientras ambas superficies se calientan. El contraste de bosque estricto de 3.8 reporta +0,77 °C/década, pero requiere verificar su procedencia y soporte antes de establecer la estabilidad térmica o de composición de la referencia anual.

5. El modelo con corte en 2013 estima cambios de nivel medianos de +0,90 °C en el término forestal y −0,44 °C en la SUHI. Estos resultados justifican examinar la homogeneidad temporal, pero no identifican una causa instrumental. La anchura del perfil de cortes es exploratoria y no constituye un criterio validado de atribución.

6. La brecha anual emparejada entre el percentil 95 y la mediana urbana alcanza 4,11 °C en la ciudad típica y 9,45 °C en Iquitos. Describe heterogeneidad térmica superficial, sin equivaler a exposición poblacional. La interpretación ecológica del UTFVI requiere verificar su fórmula, fuente y agregación anual antes de concluir saturación.

---
```

**Nuevo**

```markdown
## 5. Conclusiones

Las medianas de las pendientes de Sen de la SUHI diurna son +0,44 °C/década en 1985–2012 y +0,77 °C/década en 2013–2025, con predominio de pendientes positivas en ambas eras. La diferente longitud de los periodos y la incertidumbre de las pendientes impiden interpretar esa diferencia como una aceleración demostrada.

El crecimiento relativo del área urbana presenta una asociación lineal cercana a cero con la tendencia de la SUHI entre ciudades (R² = 0,001), pese a crecimientos de 1,5 a 9,6 veces. Este resultado limita la utilidad de esa métrica y no excluye otros efectos de la urbanización.

Las pendientes urbana y forestal están correlacionadas entre ciudades dentro de cada era (r = 0,912 y 0,873). La mediana de los cocientes urbano/forestal es 1,69 y 1,62, respectivamente; estos valores descriptivos no identifican un factor físico de amplificación ni demuestran estabilidad entre eras.

La SUHI mide contraste y puede descender mientras ambas superficies se calientan. El contraste de bosque estricto de 3.8 reporta +0,77 °C/década, pero requiere verificar su procedencia y soporte antes de establecer la estabilidad térmica o de composición de la referencia anual.

El modelo con corte en 2013 estima cambios de nivel medianos de +0,90 °C en el término forestal y −0,44 °C en la SUHI. Estos resultados justifican examinar la homogeneidad temporal, pero no identifican una causa instrumental. La anchura del perfil de cortes es exploratoria y no constituye un criterio validado de atribución.

La brecha anual emparejada entre el percentil 95 y la mediana urbana alcanza 4,11 °C en la ciudad típica y 9,45 °C en Iquitos. Describe heterogeneidad térmica superficial, sin equivaler a exposición poblacional. La interpretación ecológica del UTFVI requiere verificar su fórmula, fuente y agregación anual antes de concluir saturación.

---
```

**Por qué.** Se mantienen seis párrafos y su orden, sin reorganizar el argumento; se suprime únicamente la enumeración.

### C076. Declaración de IA: herramienta utilizada en esta revisión

**Anterior**

```markdown
(Claude, Anthropic)
```

**Nuevo**

```markdown
(Claude, Anthropic, y Codex, OpenAI)
```

**Por qué.** La presente revisión introduce edición y verificación mediante Codex; se preserva la declaración previa del autor sobre Claude.

### C077. Disponibilidad: alcance real de la generación de cifras

**Anterior**

```markdown
Todas las cifras del texto y de las tablas se generan
mediante un único script a partir de los productos (`build_cifras_manuscrito.py`
→ `cifras_manuscrito.json`), de modo que son reproducibles y verificables contra
los datos.
```

**Nuevo**

```markdown
El generador `build_cifras_manuscrito.py` reúne estadísticas de los productos en `cifras_manuscrito.json`. La reproducción completa requiere además los insumos anuales y los guiones de cada análisis. La brecha entre percentil 95 y mediana debe agregarse sobre diferencias anuales emparejadas; la fracción conjunta UTFVI y los contrastes de referencia requieren los datos y verificaciones señalados en 3.6 y 3.8. La concordancia de cifras aisladas con el JSON no verifica por sí sola el contexto ni la interpretación de cada afirmación.
```

**Por qué.** Hay resultados no generados por ese script, insumos ausentes y contradicciones que el auditor por presencia de valores no detecta. No se promete reproducibilidad completa aún no demostrada.

### C078. Pie de Figura 2: pendientes no aditivas

**Anterior**

```markdown
**Figura 2.** Descomposición de la SUHI diurna en sus dos términos, por era
instrumental. Pendientes de Sen de LST_impermeable y LST_bosque_referencia para
cada una de las ciudades con serie a ambos lados de 2013, marcada por una línea
vertical. La separación entre ambas series dentro de cada era es la SUHI; su
paralelismo es el acoplamiento (r = 0,912 y 0,873).
```

**Nuevo**

```markdown
**Figura 2.** Pendientes de Sen de la temperatura urbana, la forestal y la SUHI por ciudad y era instrumental (1985–2012 y 2013–2025). Las correlaciones entre ciudades de las pendientes urbana y forestal son r = 0,912 y 0,873. Las tres pendientes se estiman por separado; la diferencia entre las pendientes de temperatura no equivale necesariamente a la pendiente de la SUHI.
```

**Por qué.** El pie original confundía pendientes con series de nivel y su separación con SUHI; el gráfico deberá adecuarse a esta definición antes del envío.

### C079. Pie de Figura 3: perfil vigente

**Anterior**

```markdown
**Figura 3.** Detección de la discontinuidad de 2013. Panel superior: salto
mediano estimado con la ecuación (3) y número de ciudades con signo negativo, en
función del año de corte, para los dos términos de nivel y para la SUHI. Panel
inferior: nivel de significación de la prueba de signos sobre los mismos cortes.
El perfil de la SUHI se concentra en 2013–2016, con un corte aislado en 2007; el
del término forestal es ancho y cubre 2005–2020, que es la firma de una
tendencia y no de una discontinuidad.
```

**Nuevo**

```markdown
**Figura 3.** Cambio de nivel mediano estimado con la ecuación (3), número de ciudades con coeficiente negativo y valores p nominales de la prueba de signos para los cortes de 2000 a 2020. Se analizan por separado la temperatura urbana, la forestal y la SUHI. En el término forestal, los cortes con coincidencia nominal de signos son 2006, 2012, 2013 y 2020; en la SUHI, 2000, 2006, 2007, 2008, 2011–2016. Los cortes alternativos son exploratorios y la anchura del perfil no identifica una causa instrumental.
```

**Por qué.** El pie describía la versión inversa de los perfiles; se reproduce la lista de cortes con p nominal <0,05 desde las series.

### C080. Pie de Figura 4: interpretación

**Anterior**

```markdown
**Figura 4.** La expansión urbana no ordena las tendencias de la SUHI.
```

**Nuevo**

```markdown
**Figura 4.** Asociación entre crecimiento relativo del área urbana y tendencia de la SUHI.
```

**Por qué.** Rótulo descriptivo y delimitación de la métrica, sin causalidad.

### C081. Pie de Figura 6: amplitud emparejada

**Anterior**

```markdown
La distancia entre mediana y percentil 95 es la amplitud térmica
intraurbana.
```

**Nuevo**

```markdown
La amplitud se calcula como mediana de las diferencias anuales emparejadas entre percentil 95 y mediana urbana; no se obtiene restando sus niveles multianuales. La fracción UTFVI requiere verificación con datos anuales conjuntos.
```

**Por qué.** Se corrige la definición y se marca el componente no verificable sin retirar el resultado ni inventar un gráfico.

### C082. Tabla 1: longitud de bloque

**Anterior**

```markdown
**Tabla 1.** Unidad de análisis por sensor: ventana horaria, resolución, cadencia
efectiva y longitud mínima de bloque. El bloque mínimo se obtiene de la ecuación
(2) y se contrasta con un barrido empírico de tamaños de bloque; se reporta el
mayor de los dos.
```

**Nuevo**

```markdown
**Tabla 1.** Ventana horaria nominal, rejilla de representación, cadencia efectiva y bloque temporal reportado por sensor. Los bloques son orientativos: la ecuación (2) no fija un umbral de detección con significación y potencia determinadas, y el barrido empírico requiere documentar su criterio y sus datos.
```

**Por qué.** Se conserva 20/7 y las demás cifras pendientes, con su alcance real; no se recalculan mínimos sin sus datos.

### C083. Tabla 1: etiquetas

**Anterior**

```markdown
| Sensor | Ventana | Resolución | Cadencia efectiva | σ (°C) | Bloque mínimo |
```

**Nuevo**

```markdown
| Sensor | Ventana | Rejilla | Cadencia efectiva | σ (°C) | Bloque reportado |
```

**Por qué.** Una rejilla de 30 m no es la resolución térmica nativa y los bloques no son mínimos validados.

### C084. Tabla 2: equivalencia entre sensores

**Anterior**

```markdown
se corroboran entre sí; la coincidencia entre sensores independientes es un hallazgo
```

**Nuevo**

```markdown
la comparación requiere además años, máscaras y condiciones de muestreo compatibles; el acuerdo no demuestra equivalencia
```

**Por qué.** Coincidir en tres ejes nominales es necesario, pero no suficiente para validación o equivalencia estadística.

### C085. Tabla 2: noche y acuerdo

**Anterior**

```markdown
| V3 frente a V4 | Sí (excepción medida) | los cuatro sensores nocturnos concuerdan dentro de 0,27 °C |
```

**Nuevo**

```markdown
| V3 frente a V4 | Contraste descriptivo | las medianas reportadas abarcan 0,27 °C; esto no constituye una prueba de equivalencia |
```

**Por qué.** Se conserva el resultado residual de alcance nocturno y se corrige su interpretación.

### C086. Tabla 3: definición de columnas

**Anterior**

```markdown
intraurbana, fracción del dominio en clases UTFVI no degradadas, pendiente de
Sen y significación con Mann-Kendall modificado.
```

**Nuevo**

```markdown
intraurbana como mediana de diferencias anuales emparejadas, fracción del dominio en clases UTFVI 1–3 pendiente de verificación anual conjunta, pendiente de Sen y valores p nominales con Mann–Kendall modificado. El percentil 95 se expresa como exceso sobre la referencia forestal. Quillabamba presenta soporte forestal reducido (4.4).
```

**Por qué.** Se aclaran las magnitudes y su certeza; se conserva la columna UTFVI numérica pendiente por mandato del encargo.

### C087. Tabla 3: título brecha

**Anterior**

```markdown
| Ciudad | Subregión | n años | SUHI (°C) | *P*₉₅ (°C) | *P*₉₅ − mediana (°C) | UTFVI 1–3 (%) | Sen (°C/década) | *p* (MK mod.) |
```

**Nuevo**

```markdown
| Ciudad | Subregión | n años | SUHI (°C) | *P*₉₅ sobre bosque (°C) | Brecha anual emparejada (°C) | UTFVI 1–3 (%)¹ | Sen (°C/década) | *p* nominal (MK mod.) |
```

**Por qué.** Evita leer el percentil como LST absoluta o la brecha como resta de agregados; ¹ identifica los porcentajes pendientes.

### C088. Tabla 3: Pucallpa

**Anterior**

```markdown
| Pucallpa | llanura | 38 | 8,42 | 12,79 | 4,37 | 3,1 | +0,41 | 0,005 |
```

**Nuevo**

```markdown
| Pucallpa | llanura | 38 | 8,42 | 12,79 | 4,53 | 3,1 | +0,41 | 0,005 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C089. Tabla 3: Puerto Maldonado

**Anterior**

```markdown
| Puerto Maldonado | selva sur | 40 | 7,51 | 11,50 | 3,99 | 5,8 | +0,45 | 0,006 |
```

**Nuevo**

```markdown
| Puerto Maldonado | selva sur | 40 | 7,51 | 11,50 | 3,74 | 5,8 | +0,45 | 0,006 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C090. Tabla 3: San Ramón

**Anterior**

```markdown
| San Ramón | selva alta central | 36 | 7,42 | 12,11 | 4,69 | 0,1 | +0,07 | 0,531 |
```

**Nuevo**

```markdown
| San Ramón | selva alta central | 36 | 7,42 | 12,11 | 4,60 | 0,1 | +0,07 | 0,531 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C091. Tabla 3: Yurimaguas

**Anterior**

```markdown
| Yurimaguas | llanura | 37 | 7,39 | 12,66 | 5,28 | 6,1 | +0,83 | 0,000 |
```

**Nuevo**

```markdown
| Yurimaguas | llanura | 37 | 7,39 | 12,66 | 5,18 | 6,1 | +0,83 | < 0,001 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C092. Tabla 3: Quillabamba

**Anterior**

```markdown
| Quillabamba | selva sur | 37 | 7,04 | 11,40 | 4,36 | 0,0 | +0,85 | 0,000 |
```

**Nuevo**

```markdown
| Quillabamba | selva sur | 37 | 7,04 | 11,40 | 4,49 | 0,0 | +0,85 | < 0,001 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C093. Tabla 3: La Merced

**Anterior**

```markdown
| La Merced | selva alta central | 41 | 6,97 | 11,62 | 4,65 | 0,2 | +0,23 | 0,064 |
```

**Nuevo**

```markdown
| La Merced | selva alta central | 41 | 6,97 | 11,62 | 4,60 | 0,2 | +0,23 | 0,064 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C094. Tabla 3: Iquitos

**Anterior**

```markdown
| Iquitos | llanura | 35 | 6,91 | 16,38 | 9,47 | 14,3 | +0,34 | 0,025 |
```

**Nuevo**

```markdown
| Iquitos | llanura | 35 | 6,91 | 16,38 | 9,45 | 14,3 | +0,34 | 0,025 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C095. Tabla 3: Juanjuí

**Anterior**

```markdown
| Juanjuí | selva alta norte | 31 | 6,64 | 10,68 | 4,03 | 11,8 | +0,26 | 0,269 |
```

**Nuevo**

```markdown
| Juanjuí | selva alta norte | 31 | 6,64 | 10,68 | 3,97 | 11,8 | +0,26 | 0,269 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C096. Tabla 3: Aucayacu

**Anterior**

```markdown
| Aucayacu | selva alta central | 32 | 6,27 | 9,57 | 3,29 | 5,1 | -0,42 | 0,017 |
```

**Nuevo**

```markdown
| Aucayacu | selva alta central | 32 | 6,27 | 9,57 | 3,24 | 5,1 | -0,42 | 0,017 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C097. Tabla 3: Pichanaqui

**Anterior**

```markdown
| Pichanaqui | selva alta central | 38 | 6,26 | 10,43 | 4,17 | 5,0 | +0,59 | 0,005 |
```

**Nuevo**

```markdown
| Pichanaqui | selva alta central | 38 | 6,26 | 10,43 | 4,11 | 5,0 | +0,59 | 0,005 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C098. Tabla 3: Tarapoto

**Anterior**

```markdown
| Tarapoto | selva alta norte | 39 | 6,03 | 10,65 | 4,63 | 14,1 | +0,54 | 0,000 |
```

**Nuevo**

```markdown
| Tarapoto | selva alta norte | 39 | 6,03 | 10,65 | 4,72 | 14,1 | +0,54 | < 0,001 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C099. Tabla 3: Bellavista

**Anterior**

```markdown
| Bellavista | selva alta norte | 31 | 5,94 | 9,10 | 3,16 | 26,3 | +0,16 | 0,292 |
```

**Nuevo**

```markdown
| Bellavista | selva alta norte | 31 | 5,94 | 9,10 | 3,49 | 26,3 | +0,16 | 0,292 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C100. Tabla 3: Tingo María

**Anterior**

```markdown
| Tingo María | selva alta central | 40 | 5,75 | 10,20 | 4,45 | 2,3 | -0,20 | 0,013 |
```

**Nuevo**

```markdown
| Tingo María | selva alta central | 40 | 5,75 | 10,20 | 4,59 | 2,3 | -0,20 | 0,013 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C101. Tabla 3: Satipo

**Anterior**

```markdown
| Satipo | selva alta central | 39 | 5,66 | 10,41 | 4,75 | 5,3 | +0,13 | 0,134 |
```

**Nuevo**

```markdown
| Satipo | selva alta central | 39 | 5,66 | 10,41 | 4,97 | 5,3 | +0,13 | 0,134 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C102. Tabla 3: Tocache

**Anterior**

```markdown
| Tocache | selva alta norte | 38 | 5,51 | 9,57 | 4,06 | 10,7 | +0,13 | 0,407 |
```

**Nuevo**

```markdown
| Tocache | selva alta norte | 38 | 5,51 | 9,57 | 4,14 | 10,7 | +0,13 | 0,407 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C103. Tabla 3: Segunda Jerusalén

**Anterior**

```markdown
| Segunda Jerusalén | selva alta norte | 30 | 5,50 | 9,48 | 3,99 | 19,0 | +0,33 | 0,027 |
```

**Nuevo**

```markdown
| Segunda Jerusalén | selva alta norte | 30 | 5,50 | 9,48 | 4,05 | 19,0 | +0,33 | 0,027 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C104. Tabla 3: Atalaya

**Anterior**

```markdown
| Atalaya | llanura | 38 | 5,49 | 9,20 | 3,71 | 9,9 | +0,86 | 0,000 |
```

**Nuevo**

```markdown
| Atalaya | llanura | 38 | 5,49 | 9,20 | 3,76 | 9,9 | +0,86 | < 0,001 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C105. Tabla 3: Villa Rica

**Anterior**

```markdown
| Villa Rica | selva alta central | 37 | 5,24 | 8,60 | 3,36 | 12,2 | +0,46 | 0,001 |
```

**Nuevo**

```markdown
| Villa Rica | selva alta central | 37 | 5,24 | 8,60 | 3,32 | 12,2 | +0,46 | 0,001 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C106. Tabla 3: Oxapampa

**Anterior**

```markdown
| Oxapampa | selva alta central | 36 | 5,18 | 8,88 | 3,70 | 1,4 | +0,54 | 0,000 |
```

**Nuevo**

```markdown
| Oxapampa | selva alta central | 36 | 5,18 | 8,88 | 3,43 | 1,4 | +0,54 | < 0,001 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C107. Tabla 3: Moyobamba

**Anterior**

```markdown
| Moyobamba | selva alta norte | 31 | 5,15 | 8,95 | 3,80 | 26,2 | +0,34 | 0,002 |
```

**Nuevo**

```markdown
| Moyobamba | selva alta norte | 31 | 5,15 | 8,95 | 3,76 | 26,2 | +0,34 | 0,002 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C108. Tabla 3: Contamana

**Anterior**

```markdown
| Contamana | llanura | 30 | 5,14 | 9,63 | 4,50 | 18,8 | +0,16 | 0,454 |
```

**Nuevo**

```markdown
| Contamana | llanura | 30 | 5,14 | 9,63 | 4,37 | 18,8 | +0,16 | 0,454 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C109. Tabla 3: Mazamari

**Anterior**

```markdown
| Mazamari | selva alta central | 38 | 5,13 | 10,15 | 5,02 | 8,3 | -0,07 | 0,606 |
```

**Nuevo**

```markdown
| Mazamari | selva alta central | 38 | 5,13 | 10,15 | 4,89 | 8,3 | -0,07 | 0,606 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C110. Tabla 3: Pangoa

**Anterior**

```markdown
| Pangoa | selva alta central | 39 | 5,05 | 9,89 | 4,84 | 7,9 | -0,07 | 0,628 |
```

**Nuevo**

```markdown
| Pangoa | selva alta central | 39 | 5,05 | 9,89 | 4,29 | 7,9 | -0,07 | 0,628 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C111. Tabla 3: Rioja

**Anterior**

```markdown
| Rioja | selva alta norte | 30 | 4,97 | 8,99 | 4,02 | 36,7 | +0,29 | 0,032 |
```

**Nuevo**

```markdown
| Rioja | selva alta norte | 30 | 4,97 | 8,99 | 3,86 | 36,7 | +0,29 | 0,032 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C112. Tabla 3: Requena

**Anterior**

```markdown
| Requena | llanura | 33 | 4,96 | 9,99 | 5,04 | 17,8 | +0,07 | 0,780 |
```

**Nuevo**

```markdown
| Requena | llanura | 33 | 4,96 | 9,99 | 4,85 | 17,8 | +0,07 | 0,780 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C113. Tabla 3: Nueva Cajamarca

**Anterior**

```markdown
| Nueva Cajamarca | selva alta norte | 32 | 4,78 | 8,46 | 3,69 | 21,7 | +0,44 | 0,002 |
```

**Nuevo**

```markdown
| Nueva Cajamarca | selva alta norte | 32 | 4,78 | 8,46 | 3,55 | 21,7 | +0,44 | 0,002 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C114. Tabla 3: Soritor

**Anterior**

```markdown
| Soritor | selva alta norte | 29 | 4,64 | 8,77 | 4,13 | 22,1 | +0,38 | 0,001 |
```

**Nuevo**

```markdown
| Soritor | selva alta norte | 29 | 4,64 | 8,77 | 3,98 | 22,1 | +0,38 | 0,001 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C115. Tabla 3: Nauta

**Anterior**

```markdown
| Nauta | llanura | 9 | 4,53 | 13,46 | 8,93 | 28,3 | +1,25 | 0,348 |
```

**Nuevo**

```markdown
| Nauta | llanura | 9 | 4,53 | 13,46 | 8,60 | 28,3 | +1,25 | 0,348 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C116. Tabla 3: Pichari

**Anterior**

```markdown
| Pichari | selva sur | 37 | 4,45 | 8,42 | 3,96 | 4,7 | +0,71 | 0,000 |
```

**Nuevo**

```markdown
| Pichari | selva sur | 37 | 4,45 | 8,42 | 3,81 | 4,7 | +0,71 | < 0,001 |
```

**Por qué.** Brecha recalculada como mediana de diferencias anuales emparejadas sobre los años útiles de la ciudad. Si p figuraba como 0,000, se cambia a <0,001: un valor p redondeado a cero no es cero.

### C117. Tabla 3: nota de pendiente UTFVI

**Anterior**

```markdown
**Tabla 4.** Serie paralela
```

**Nuevo**

```markdown
¹ Porcentajes originales conservados como pendientes: la copia no incluye las fracciones o conteos anuales necesarios para verificar la suma conjunta de clases antes de su agregación temporal.

**Tabla 4.** Serie paralela
```

**Por qué.** La instrucción exige conservar las cifras que no puedan recalcularse y anotarlas como pendientes; no se sustituye ausencia de datos por cero.

### C118. Tabla 5: alcance de los estimadores

**Anterior**

```markdown
**Tabla 5.** Detección de la discontinuidad de 2013 con dos estimadores. El de
ventanas compara las medianas de 2005–2012 con las de 2013–2020 y no separa el
salto de la tendencia; el de la ecuación (3) sí los separa. La prueba de signos
es bilateral sobre los saltos por ciudad de las que tienen al menos cinco años a
cada lado del corte. El año 2013 está preespecificado; los cortes de la
última columna son exploratorios. La anchura de esa última columna es el
criterio que distingue discontinuidad de tendencia (2.8): concentrada en torno
al año de hipótesis en el término forestal, y ancha en la SUHI.
```

**Nuevo**

```markdown
**Tabla 5.** Cambios de nivel observados entre ventanas y coeficientes de la ecuación (3). La columna de ventanas resta las medianas entre ciudades de sus niveles temporales en 2005–2012 y 2013–2020, y combina evolución térmica y posible cambio de nivel. La regresión estima un desplazamiento condicionado a una tendencia lineal común. La prueba de signos es bilateral, nominal y supone independencia entre ciudades con al menos cinco años a cada lado del corte. Los cortes alternativos con p nominal <0,05 son exploratorios; la anchura del perfil no distingue de manera concluyente tendencia y discontinuidad.
```

**Por qué.** Se conserva toda la tabla de resultados; se corrigen orden de agregación, condicionalidad y prueba de atribución.

### C119. Tabla 6: cocientes descriptivos

**Anterior**

```markdown
el factor de amplificación es la
mediana de los cocientes por ciudad;
```

**Nuevo**

```markdown
el cociente urbano/forestal es la mediana de los cocientes por ciudad, sin interpretación causal de amplificación;
```

**Por qué.** Se conserva el estadístico con una denominación que no presupone un mecanismo.

### C120. Tabla 6: mínimo de observaciones

**Anterior**

```markdown
con al menos cinco años en la era
(2.9)
```

**Nuevo**

```markdown
con al menos ocho años válidos en la era (2.9)
```

**Por qué.** El generador sen_decada exige ocho años; cinco a cada lado es la regla del modelo de corte.

### C121. Tabla 6: rótulo del cociente

**Anterior**

```markdown
| Factor de amplificación (impermeable/bosque) | 1,69 | 1,62 |
```

**Nuevo**

```markdown
| Mediana de cocientes de pendientes urbana/forestal | 1,69 | 1,62 |
```

**Por qué.** Razones recalculadas y limitadas a estadísticos descriptivos, sin concluir estabilidad entre eras.

### C122. Tabla 6: porcentaje descriptivo

**Anterior**

```markdown
| Bosque / impermeable | 48 % | 17 % |
```

**Nuevo**

```markdown
| Cociente de medianas de pendientes forestal/urbana (descriptivo) | 48 % | 17 % |
```

**Por qué.** Los porcentajes no son contribuciones aditivas a la tendencia SUHI; se mantienen sus valores recalculados.

### C123. Tabla 7: extremos temporales

**Anterior**

```markdown
| Crecimiento del área impermeable (factor último año / 1985) | 0,001 | −0,026 | 31 |
```

**Nuevo**

```markdown
| Crecimiento del área impermeable (factor último / primer año disponible de cobertura) | 0,001 | −0,026 | 31 |
```

**Por qué.** El generador toma los extremos disponibles de cobertura, no impone 1985 a todas las ciudades.

### C124. Introducción: concordancia verbal

**Anterior**

```markdown
Alkama y Cescatti (2016) que los cambios de cobertura forestal generan un
```

**Nuevo**

```markdown
Alkama y Cescatti (2016) mostraron que los cambios de cobertura forestal generan un
```

**Por qué.** Se repone el verbo para que la coordinación con la oración anterior sea gramatical.

### C125. Motivación: conservación de la cifra pendiente

**Anterior**

```markdown
La interpretación de las tendencias requiere declarar el ruido interanual, el soporte temporal y la sensibilidad a posibles discontinuidades instrumentales.
```

**Nuevo**

```markdown
La interpretación de una tendencia del orden de +0,6 °C/década frente a un ruido interanual reportado de 1,07 °C requiere declarar el soporte temporal y la sensibilidad a posibles discontinuidades instrumentales.
```

**Por qué.** Se conservan las cifras originales, cuya estimación de ruido no puede reconstruirse con esta copia, sin restaurar la exigencia de un umbral de detección no validado. La cifra de 1,07 °C queda pendiente en el informe.

### C126. Procesamiento: términos de una diferencia

**Anterior**

```markdown
y el denominador
—bosque de referencia— son las clases 3 y 6 de esa misma colección, tierra firme
e inundable, en el año que se está midiendo.
```

**Nuevo**

```markdown
y el término forestal comprende las clases 3 y 6 de esa misma colección, tierra firme e inundable, en el año que se está midiendo.
```

**Por qué.** La SUHI es una diferencia, no un cociente; se corrigen la denominación de denominador y la concordancia.

### C127. Ruido: bloques orientativos en resultados

**Anterior**

```markdown
La Tabla 1 resume, por sensor, la ventana horaria, la resolución, la cadencia y
la longitud mínima de bloque.
```

**Nuevo**

```markdown
La Tabla 1 resume, por sensor, la ventana horaria nominal, la rejilla de representación, la cadencia y el bloque temporal reportado.
```

**Por qué.** Se hace coherente la descripción con el alcance orientativo de la ecuación (2).

### C128. Comparación nocturna: dispersión sin equivalencia

**Anterior**

```markdown
La excepción es informativa: V3 frente a V4, es decir noche temprana frente a
noche profunda, sí resultan comparables, y los cuatro sensores nocturnos
concuerdan dentro de 0,27 °C (medianas de +0,22 a +0,49 °C) pese a separarlos
tres horas y un factor 14 de resolución.
```

**Nuevo**

```markdown
En el contraste reportado entre noche temprana y noche profunda, las medianas de los cuatro sensores nocturnos abarcan 0,27 °C (+0,22 a +0,49 °C), pese a sus diferencias de hora y resolución. La proximidad de estas medianas es descriptiva y no demuestra equivalencia entre sensores.
```

**Por qué.** Se preservan las cifras no recalculables y se evita que un rango entre medianas se interprete como acuerdo individual o incertidumbre de ±0,27 °C.

### C129. Cobertura: signo de la correlación vigente

**Anterior**

```markdown
R² = 0,001 (r = −0,026,
n = 31)
```

**Nuevo**

```markdown
R² = 0,001 (r = +0,027, n = 31)
```

**Por qué.** Pearson recalculado con las pendientes desde los CSV y los factores por ciudad del JSON: r = 0,02673452; R² = 0,000714735. Los datos de cobertura anuales no están incluidos.

### C130. Cobertura: tres R² actuales

**Anterior**

```markdown
Las otras tres
hipótesis rinden lo mismo: pérdida acumulada de bosque R² = 0,005, cambio
decenal del área impermeable R² < 0,001, cambio decenal del área de bosque
R² < 0,001.
```

**Nuevo**

```markdown
Las otras métricas presentan asociaciones lineales pequeñas, aunque no idénticas: R² = 0,044 para la pérdida acumulada de bosque, 0,006 para el cambio decenal del área urbana y 0,018 para el cambio decenal del área forestal.
```

**Por qué.** Se reproducen los R² con respuesta desde los CSV y predictores por ciudad del JSON actual. Las cifras 0,005 y <0,001 pertenecían a otro estado del análisis.

### C131. Tabla 7: pérdida de bosque

**Anterior**

```markdown
| Pérdida acumulada de bosque | 0,005 | +0,069 | 31 |
```

**Nuevo**

```markdown
| Pérdida acumulada de bosque | 0,044 | +0,211 | 31 |
```

**Por qué.** Recálculo de Pearson: r=0,2107888832 y R²=0,0444319533, consistente con el producto JSON actual.

### C132. Tabla 7: crecimiento relativo

**Anterior**

```markdown
| Crecimiento del área impermeable (factor último / primer año disponible de cobertura) | 0,001 | −0,026 | 31 |
```

**Nuevo**

```markdown
| Crecimiento del área impermeable (factor último / primer año disponible de cobertura) | 0,001 | +0,027 | 31 |
```

**Por qué.** Recálculo de Pearson: r=0,0267345219. Se corrige el signo residual sin cambiar la magnitud redondeada de R².

### C133. Tabla 7: cambio de área urbana

**Anterior**

```markdown
| Cambio decenal del área impermeable | 0,000 | +0,018 | 31 |
```

**Nuevo**

```markdown
| Cambio decenal del área impermeable | 0,006 | +0,079 | 31 |
```

**Por qué.** Recálculo de Pearson: r=0,0794865911 y R²=0,0063181182.

### C134. Tabla 7: cambio de área forestal

**Anterior**

```markdown
| Cambio decenal del área de bosque | 0,000 | +0,008 | 31 |
```

**Nuevo**

```markdown
| Cambio decenal del área de bosque | 0,018 | −0,134 | 31 |
```

**Por qué.** Recálculo de Pearson: r=−0,1339575389 y R²=0,0179446222.

### C135. Discusión: exposición de H1

**Anterior**

```markdown
H1, expansión urbana. Es la explicación convencionalmente invocada y la que peor
rinde: R² = 0,001 en la regresión entre ciudades, que es el contraste que
corresponde a la afirmación habitual, y un coeficiente estandarizado de 0,105
frente a 0,264 del término forestal en el panel de anomalías internas.
```

**Nuevo**

```markdown
La hipótesis de asociación entre expansión urbana y cambio de SUHI (H1) presenta R² = 0,001 en la regresión entre ciudades. En el panel de anomalías internas se reportan coeficientes estandarizados de 0,105 para el área y 0,264 para el término forestal, bajo una respuesta y una escala de comparación distintas.
```

**Por qué.** Se evita el rótulo de informe y el juicio de explicación principal. Se conserva el panel como resultado reportado no reproducido desde su matriz ausente.

### C136. Discusión: exposición de H2

**Anterior**

```markdown
H2, amplificación diferencial de un forzamiento compartido. Ambas superficies se
```

**Nuevo**

```markdown
La hipótesis de amplificación diferencial de un forzamiento compartido (H2) es compatible con el patrón observado. Ambas superficies se
```

**Por qué.** Se conserva la hipótesis como hipótesis y se convierte el rótulo en prosa expositiva.

### C137. Discusión: exposición de H3

**Anterior**

```markdown
H3, degradación del bosque de referencia. Un calentamiento forestal mayor que el urbano
```

**Nuevo**

```markdown
La hipótesis de degradación del bosque de referencia (H3) requiere información independiente. Un calentamiento forestal mayor que el urbano
```

**Por qué.** Se mantiene la hipótesis sin presentarla como un proceso demostrado.

### C138. Discusión: exposición de H4

**Anterior**

```markdown
H4, cambios no medidos dentro de la huella urbana —densificación, materiales de
cubierta, pérdida de arbolado interno—. Son procesos invisibles a una métrica de
área.
```

**Nuevo**

```markdown
La cuarta hipótesis (H4) contempla cambios no medidos dentro de la huella urbana, como densificación, materiales de cubierta y pérdida de arbolado interno. Una métrica de área no describe esos procesos.
```

**Por qué.** Se conserva el contenido y se elimina el rótulo telegráfico.

### C139. Protocolo: remisión a los diagnósticos

**Anterior**

```markdown
Los artefactos (ii) y (iii) comparten forma:
```

**Nuevo**

```markdown
El segundo y el tercer diagnóstico de 3.5 comparten una característica:
```

**Por qué.** Se actualiza la remisión tras la conversión de los rótulos en prosa.

### C140. Limitaciones: incertidumbre de la segunda era

**Anterior**

```markdown
La segunda era instrumental comprende solo 13 años, de modo que sus pendientes son menos estables que las de la primera.
```

**Nuevo**

```markdown
La segunda era instrumental comprende solo 13 años, por lo que sus pendientes pueden ser más sensibles a pocos años y al muestreo disponible.
```

**Por qué.** No se ha estimado una diferencia de incertidumbre que justifique afirmar menor estabilidad como resultado cerrado.

### C141. Limitaciones: ruido y selección no conciliada

**Anterior**

```markdown
Las cifras de ruido interanual y de longitud mínima de bloque se estiman sobre las diez ciudades que resuelven las dos series térmicas a su resolución nativa, que son las de mancha urbana mayor, de modo que su extrapolación al resto del universo es un supuesto.
```

**Nuevo**

```markdown
El subconjunto de diez ciudades descrito en 2.1 corresponde a manchas urbanas mayores, mientras que el producto de ruido usado en 2.4 identifica dieciocho. Sin conciliar las muestras ni validar un umbral de detección, no puede extrapolarse al universo una longitud mínima de bloque.
```

**Por qué.** Se explicita la discrepancia de soporte sin decidir qué subconjunto es correcto con datos no entregados.

### C142. Limitaciones: cruce de eras

**Anterior**

```markdown
Los contrastes decenales cuyo par de décadas cruza 2013 incorporan la discontinuidad y se reportan marcados.
```

**Nuevo**

```markdown
Los contrastes decenales que cruzan 2013 pueden incorporar el cambio de nivel y requieren identificarse explícitamente.
```

**Por qué.** Se evita dar por atribuida la discontinuidad o por comprobado un marcado que esta copia no permite verificar.

### C143. UTFVI: saturación no verificada

**Anterior**

```markdown
La clasificación ecológica UTFVI aplicada al mismo dominio muestra saturación.
```

**Nuevo**

```markdown
La aplicación reportada de la clasificación UTFVI al dominio urbano requiere verificar su agregación antes de concluir saturación.
```

**Por qué.** La columna de porcentajes no contiene la fracción conjunta anual demostrada; se conserva a continuación la frase numérica pendiente.

### C144. Escala de 4 °C: coherencia de la comparación

**Anterior**

```markdown
Por la misma razón, la magnitud de la SUHI amazónica satura las escalas de
intensidad calibradas en ciudades templadas, cuya clase superior cierra en 4 °C:
no todas las ciudades quedan en ese intervalo: la mediana de Lamas, 3,93 °C, es inferior a 4 °C.
```

**Nuevo**

```markdown
En la escala de intensidad citada, cuya clase superior comienza en 4 °C, la mayoría de estas ciudades quedaría en el intervalo superior; Lamas, con 3,93 °C, quedaría por debajo de ese umbral. La procedencia y la aplicabilidad de esa escala requieren verificación.
```

**Por qué.** Se corrige la doble puntuación y la formulación de un umbral abierto, conservando 4 °C como cifra pendiente de fuente y el nivel recalculado de Lamas.

### C145. Limitaciones: alcance ecológico del UTFVI

**Anterior**

```markdown
La saturación de la escala UTFVI impide comparar la condición ecológica de estas ciudades con la de estudios en otros regímenes.
```

**Nuevo**

```markdown
La fórmula, los umbrales y la agregación anual del UTFVI deben verificarse antes de comparar sus clases entre ciudades o atribuirles una condición ecológica.
```

**Por qué.** Se corrige la conclusión de saturación no demostrada sin retirar los porcentajes conservados como pendientes.

### C146. Tabla 8: rango frente a incertidumbre

**Anterior**

```markdown
| Concordancia entre sensores | baja (depende de la escala) | ±0,27 °C entre 4 sensores |
```

**Nuevo**

```markdown
| Contraste descriptivo entre sensores | niveles distintos según escala | rango entre medianas: 0,27 °C en 4 sensores |
```

**Por qué.** 0,49−0,22=0,27 °C es amplitud de un rango reportado, no una incertidumbre bilateral de ±0,27 °C ni una prueba de equivalencia.

### C147. Pie de Figura 5: contraste descriptivo

**Anterior**

```markdown
De noche, cuatro
sensores independientes convergen dentro de 0,27 °C;
```

**Nuevo**

```markdown
De noche, las medianas reportadas de cuatro sensores abarcan 0,27 °C, sin constituir una prueba de equivalencia;
```

**Por qué.** La proximidad de medianas no demuestra concordancia individual ni independencia efectiva de los errores.

## Verificación de la entrega

Se verificaron 147 sustituciones literales, reconstrucción exacta del texto desde el original y ausencia de cambios en los 57 archivos protegidos por el encargo. Tabla 3 conserva 31 filas y nueve columnas de datos; sus valores p no se imprimen como cero. Se mantuvieron el orden de secciones y las decisiones pendientes descritas. El historial de la referencia retirada no permanece en el manuscrito como variante propuesta; las citas antiguas de 3.8 se conservaron solo por la instrucción de no sustituir ni retirar resultados sin evidencia o decisión del autor.

Archivos auxiliares: `revision/MANUSCRITO_RAET_v5_antes_codex.md` conserva los bytes iniciales; `revision/cambios_codex.json` contiene el registro estructurado; `revision/verificacion_codex.json` contiene cálculos, perfiles y huellas de los insumos; `revision/verifica_codex.py` reproduce la verificación con Python, NumPy y SciPy sin escribir en los directorios de evidencia. `revision/aplica_codex.py` y `revision/cierra_codex.py` documentan las operaciones aplicadas; no deben volver a ejecutarse sobre el manuscrito ya corregido. Los documentos previos que había en `revision/` no se sobrescribieron y no sustituyen esta entrega.
