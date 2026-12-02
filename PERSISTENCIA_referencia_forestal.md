# Persistencia de la referencia forestal: ¿fue bosque en 1985 lo que es bosque estable en 2016-2025?

*Auditoría interna, 30 de noviembre de 2026. Productos: `persistencia_referencia_multiciudad.csv`, `persistencia_direccion_multiciudad.csv`, `persistencia_efecto_suhi.csv` en la raíz de productos; `persistencia_referencia.csv`, `persistencia_referencia.json`, `persistencia_direccion.json`, `suhi_persistente.csv` y las máscaras `mask_bosque_ref_persistente*.tif` en la carpeta de cada localidad. Código: `analiza_persistencia_ref_bosque.py`.*

## El supuesto y por qué había que medirlo

El indicador del proyecto es una diferencia: la mediana de LST sobre superficie impermeable menos la mediana de LST sobre una referencia de bosque. La referencia es un compuesto de estación seca de Dynamic World 2016-2025 que se congela en `mask_bosque_ref_fijo.tif` y se aplica sin cambios a los cuarenta y un años de la serie, 1985-2025. El docstring de `suhi_gee/mapbiomas.py` declara el supuesto que hace legítima esa extrapolación hacia atrás: «el bosque de referencia estable 2016-2025 fue bosque tambien en 1985-2015 (la deforestacion amazonica es esencialmente unidireccional)». Si el supuesto falla, el denominador de la SUHI no es un bosque persistente sino una mezcla cuya composición cambia con el tiempo, y entonces una parte de la tendencia que el estudio atribuye a la ciudad proviene en realidad de que la referencia era otra cosa en los años ochenta. La objeción es del tipo que un revisor plantea primero, y hasta ahora el proyecto la respondía con una afirmación general sobre la deforestación amazónica y no con una medida.

Esta auditoría la convierte en una verificación. La definición de trabajo es la que ya fijó el proyecto: bosque estable significa estabilidad de **cobertura** —que el área no cambie de clase—, no estabilidad térmica; que la referencia se caliente a lo largo de cuarenta años es esperable y no es un defecto, y en ningún paso de la selección entra la temperatura, porque hacerlo reintroduciría la selección por la variable respuesta que el proyecto está corrigiendo.

## Método

La serie larga independiente con la que se contrasta la referencia es la clasificación anual completa de MapBiomas Perú Colección 4, ya descargada como `mb_label_<año>.tif` a 30 m en la carpeta de cada año y de cada localidad. Se verificó antes de empezar que en todas las localidades del universo el `mb_label` comparte exactamente la rejilla de `mask_bosque_ref_fijo.tif` —mismo CRS, misma transformación afín, mismas dimensiones, 30 m—, de modo que la comparación es píxel a píxel y no media ningún remuestreo. Todo el cálculo es local; no se usó Earth Engine en ningún paso.

Para cada localidad y cada año disponible se mide la fracción de los píxeles de la referencia que MapBiomas clasifica como bosque admisible. Se reportan dos definiciones de admisible, porque cuál cuenta es precisamente una de las decisiones en discusión: la **estricta**, sólo la clase 3 (bosque de tierra firme), que es la que fija `MB_FOREST_CLASS`, y la **amplia**, clases 3 y 6, que admite el bosque inundable. Las clases 4 (bosque seco) y 9 (plantación forestal) se contabilizan aparte y no cuentan como bosque admisible en ninguna de las dos: una plantación forestal no es bosque persistente en el sentido que el estudio necesita, y el bosque seco no pertenece al bioma amazónico, de modo que ningún píxel del universo debería apoyarse en él. Su peso se publica para que la decisión quede auditable, y más abajo se discute el único caso en que es decisiva. Los resultados que se citan en el texto son los de la definición amplia salvo mención expresa, por la razón que da la memoria del proyecto: el desacuerdo sobre el inundable entre Dynamic World y MapBiomas es térmicamente nulo, mientras que excluirlo castiga a las ciudades de llanura donde el inundable es una fracción grande del entorno.

De esa serie anual se derivan, por localidad, el mínimo y el año en que se alcanza, la fracción que es bosque en todos los años y la fracción que lo es en al menos el 95 % de ellos; y, para los píxeles que fallan, la composición por clase de ese fallo, que es lo que distingue un cambio real de cobertura de un error del producto. Como la fracción anual no distingue por sí sola la dirección del fallo —y las dos direcciones tienen lecturas opuestas—, se añade una clasificación por píxel que compara dos ventanas de cinco años, la primera y la última disponibles, con mayoría simple: *estable* si es bosque en las dos ventanas, *ganancia* si no lo era al principio y sí al final —que es exactamente el caso que el revisor teme—, *pérdida* si lo era al principio y no al final, y *nunca* si no lo es en ninguna de las dos.

La referencia persistente alternativa se construye por intersección: los píxeles de la referencia original que son bosque admisible en todos los años disponibles (`mask_bosque_ref_persistente.tif`) y, como variante tolerante, en al menos el 95 % de ellos (`..._p95.tif`); se escriben también las dos equivalentes de la definición estricta (`..._c3.tif`). Sobre ellas se recalcula la mediana de LST de la referencia y la SUHI año a año con las mismas escenas, los mismos años y las mismas reglas que la serie homogénea MapBiomas: numerador `mask_impermeable_mb_<año>.tif`, mediana zonal, flag de `report.quality_flag` con el piso de SUHI por bioma de `config.suhi_min_plausible` y el umbral de anomalía fría relativa de `config.ref_lst_min_relativo` recalculado sobre la propia serie de cada referencia, y tendencia con `mann_kendall_mod`. La fidelidad de esa recomputación se comprobó contra el producto canónico: en las treinta y una ciudades del universo la variante «original» reproduce `resumen_anual_mapbiomas.csv` exactamente, valor por valor y flag por flag.

El universo son las treinta y una aglomeraciones amazónicas que devuelve `config.ciudades_estudio`, identificadas por el criterio operativo del resto del código: que exista `resumen_anual_mapbiomas.csv`. Jaen, Bagua Grande y Chachapoyas no son amazónicas por el criterio C1 y desde el 30 de noviembre de 2026 quedan fuera de todo análisis e informe del estudio, de modo que no aparecen en ninguna cifra ni anexo de este documento aunque sus productos sigan en disco.

## La referencia no es tan persistente como se suponía

La primera cifra es la que decide el tono de todo lo demás. En la mediana de las treinta y una ciudades amazónicas, la referencia congelada es bosque admisible en el 69,8 % de sus píxeles en un año cualquiera, y el año peor de cada ciudad baja a una mediana del 58,7 %. La fracción que es bosque admisible en **todos** los años disponibles es, en la mediana, del 34,4 %: de los 6 723 km² de referencia que suman las treinta y una ciudades, sólo 3 254 km² —el 48 % del área, repartido muy desigualmente— superan el criterio estricto de permanencia. Relajar la exigencia al 95 % de los años apenas lo mueve, a una mediana del 37,5 %, lo que ya dice algo: el fallo no es un parpadeo de uno o dos años mal clasificados, sino una condición que persiste. Con la definición estricta de bosque, sólo clase 3, la mediana cae al 26,2 %, y en Pucallpa a cero —su entorno forestal es inundable para MapBiomas de punta a punta—, lo que confirma que la definición amplia no es una comodidad sino una necesidad en la llanura.

La composición del fallo apunta en la dirección incómoda. En la mediana de las ciudades, el 89 % de los píxeles-año que fallan están clasificados como mosaico agropecuario, una clase de cobertura antrópica, y no como río, nube o cualquiera de las categorías que delatarían error del producto: el río y lago representa una fracción pequeña en las ciudades fluviales —el 9,4 % de los fallos en Pucallpa, el 8,5 % en Nauta, el 8,3 % en Requena— y las clases claramente espurias son residuales. Es decir, allí donde MapBiomas y la referencia de Dynamic World no coinciden, MapBiomas está diciendo «esto es un mosaico de cultivos y pastos», no «aquí no sé qué hay».

## Pero el desacuerdo no tiene el signo que la objeción supone

Medir sólo la fracción anual habría llevado a una conclusión equivocada, y por eso importa la clasificación por dirección. En la mediana de las treinta y una ciudades, el 52,2 % de la referencia es bosque en las dos ventanas extremas, el 11,9 % lo era al principio y no al final —pérdida, deforestación dentro de la propia referencia—, el 18,1 % no lo es en ninguna de las dos —desacuerdo de fondo entre los dos productos, concentrado en la clase mosaico agropecuario— y el 12,5 % no lo era al principio y sí al final. Esa última cifra es la que responde a la objeción, y no es despreciable: supera el 10 % en diecinueve de las treinta y una ciudades y el 5 % en veinticinco de las treinta y una. En el año del mínimo se lee lo mismo desde otro ángulo: en dieciséis ciudades el mínimo de bosque admisible cae en 2020 o después, y en trece de ellas exactamente en 2025, mientras que sólo en nueve cae en 1995 o antes. Hay, por tanto, dos fenómenos superpuestos y de signo contrario. En la llanura —Iquitos, Requena, Nauta, Contamana, Atalaya, Puerto Maldonado— la referencia era *más* bosque en los años ochenta que ahora, con ganancias por debajo del 7 % y pérdidas de hasta el 18 %: ahí la unidireccionalidad se cumple en el sentido que el proyecto necesita, y si algo contamina la serie es que la referencia se está degradando hacia el presente, no que fuera pasto en el pasado. En la selva alta central ocurre lo contrario y con fuerza: en Oxapampa el 30,7 % de la referencia no era bosque al principio de la serie, en Mazamari el 30,2 %, en La Merced el 28,3 %, en San Ramón el 28,1 %, en Satipo el 27,3 %, en Aucayacu el 24,2 %, en Tingo María el 23,2 %, en Lamas el 19,6 %, en Villa Rica el 18,4 %, en Pangoa el 17,7 % y en Pichari el 17,6 %. Ahí la referencia incluye una fracción grande de bosque secundario o de cobertura arbórea recuperada sobre lo que en los ochenta era mosaico agropecuario, y el supuesto de unidireccionalidad simplemente no describe el paisaje: en los Andes amazónicos de Junín, Pasco y Huánuco el frente agrícola avanzó y retrocedió, y la regeneración es parte de la historia.

## La referencia persistente alternativa, y qué cuesta construirla

El criterio estricto —bosque admisible en todos los años disponibles— deja soporte suficiente para una mediana zonal en treinta de las treinta y una ciudades amazónicas, con el umbral declarado de mil píxeles, noventa hectáreas. La excepción es Quillabamba, que se queda en 250 píxeles, 22,5 ha, y cuya mediana de referencia pasa a apoyarse en una muestra demasiado pequeña para que su valor anual sea estable; para esa ciudad la variante al 95 % tampoco ayuda, porque sube sólo a 256, y lo honesto es declararla como la localidad donde la verificación no puede hacerse con el mismo rigor que en las demás. Hay cuatro más que quedan justo por encima del umbral y conviene tratar con la misma cautela: San Ramón con 1 042 píxeles, La Merced con 1 224, Pichanaqui con 1 331 y Lamas con 1 634. En el otro extremo, Requena conserva 482 734 píxeles e Iquitos 533 628, y en esas ciudades la referencia persistente es un objeto tan robusto como la original.


## El efecto sobre el resultado: el nivel se mueve, la tendencia no

Aquí está lo que decide si el supuesto era inocuo. Restringir la referencia a los píxeles persistentes la **enfría**: la mediana de la LST de referencia baja 0,45 °C en la mediana de las treinta y una ciudades, y hasta 1,50 °C en Tocache, 1,11 en Lamas, 1,06 en Tarapoto y 0,96 en San Ramón. Como la SUHI es la diferencia entre el impermeable y la referencia, esa caída se traslada íntegra al indicador: la SUHI multianual **sube** 0,53 °C en la mediana —0,57 °C si la comparación se restringe a los años útiles comunes a las dos series, que es la forma pareada y por tanto la más limpia—, con un recorrido de +0,02 °C en Iquitos a +1,35 °C en Tocache. En términos del nivel que publica el estudio, la mediana de las treinta y una ciudades pasa de 5,40 a 6,04 °C. Ninguna ciudad cambia el signo de su SUHI, lo que era esperable con brechas de este tamaño, pero el desplazamiento del nivel no es cosmético: es del orden de la mitad de un grado en el indicador central del artículo, y es sistemático —positivo en treinta de las treinta y una ciudades y en todas en la comparación pareada—, de modo que no se promedia a cero al agregar.

La tendencia, en cambio, es casi indiferente. La pendiente de Sen sobre años comunes se mueve en la mediana −0,015 °C/década y, en el conjunto de años útiles propio de cada serie, +0,002 °C/década, con un máximo absoluto de 0,17 °C/década y una correlación de 0,955 entre las pendientes de las dos referencias. Tres ciudades cambian el signo de su pendiente —Aguaytía de −0,101 a +0,053, Bellavista de −0,002 a +0,146 y Lamas de +0,072 a −0,054—, pero las tres tenían y siguen teniendo p muy por encima de 0,38: son pendientes indistinguibles de cero antes y después, y su signo nunca significó nada. El recuento de tendencias significativas con Mann-Kendall modificado pasa de quince a catorce de las treinta ciudades con contraste —Nauta se queda en nueve años útiles y no admite contraste—, y cinco ciudades cruzan el umbral de 0,05 en una dirección o en otra: La Merced pierde significación por un margen mínimo (p de 0,008 a 0,051, con la pendiente bajando de +0,46 a +0,37), Pucallpa también (0,044 a 0,083, pendiente de +0,39 a +0,36) y San Ramón de forma más clara (0,005 a 0,099, pendiente de +0,34 a +0,21), mientras que Nueva Cajamarca (0,081 a 0,045) y Tingo María (0,143 a 0,038, con un enfriamiento relativo que se refuerza de −0,14 a −0,21 °C/década) la ganan. Que los cinco casos sean ciudades de selva alta central y norte, las mismas donde la fracción de «ganancia» es alta, es coherente: es ahí donde la composición del denominador cambia a lo largo de la serie, y por tanto donde cabía esperar que el cambio de referencia moviera algo más que el nivel.

Las dos variantes alternativas confirman el cuadro sin matizarlo: con la referencia al 95 % de los años el nivel sube 0,51 °C en la mediana y la pendiente se mueve +0,005 °C/década, y con la definición estricta de bosque —sólo clase 3— el nivel sube 0,58 °C y la pendiente +0,000 °C/década. La conclusión no depende, por tanto, de dónde se ponga el corte de persistencia ni de si se admite el bosque inundable.

## Veredicto

El supuesto **no se sostiene como se enunció, y se sostiene en lo que de verdad usa el estudio**. No se sostiene como enunciado general sobre la cobertura: la deforestación amazónica no es unidireccional dentro del área que el proyecto usa como referencia, y en una parte sustancial del universo el bosque de referencia no era bosque al principio de la serie. El 12,5 % de la referencia en la mediana, y más del 27 % en Oxapampa, Mazamari, La Merced, San Ramón y Satipo, no era bosque en 1985-1989 y sí lo es en 2021-2025. Esas son las localidades concretas donde falla, y la explicación es geográfica y nítida: el supuesto se escribió pensando en la llanura de Loreto y Ucayali, donde se cumple —en Iquitos la ganancia es del 3,0 %, en Requena del 1,9 %, en Nauta del 2,9 %—, y se aplicó sin más a la selva alta central, donde el paisaje incluye regeneración sobre antiguo mosaico agropecuario y el supuesto es falso. A eso se añade un desacuerdo de fondo entre los dos productos —un 18,1 % de la referencia que MapBiomas no llama bosque en ninguna de las dos ventanas, casi siempre como mosaico agropecuario— que no es cambio de cobertura sino discrepancia de clasificación entre Sentinel-2 a 10 m con red neuronal y Landsat a 30 m con bosques aleatorios, y que conviene no confundir con lo anterior.

Sostiene, en cambio, lo que el estudio de verdad apoya en él. La magnitud que el supuesto podría haber arruinado es la tendencia multidecadal de la SUHI, que es el resultado del artículo, y la tendencia es robusta: corregir la referencia a los píxeles verdaderamente persistentes la mueve en la mediana dos milésimas de grado por década, nunca más de 0,17, no cambia el signo de ninguna pendiente significativa y altera el recuento de ciudades con tendencia significativa de quince a catorce, con tres pérdidas marginales y dos ganancias. La razón de esa robustez es la misma que el proyecto ya había argumentado para abandonar el cribado por el nivel absoluto de la referencia: la SUHI es una diferencia tomada dentro de la misma escena, y un sesgo del denominador que es aproximadamente constante en el tiempo se cancela en la pendiente aunque no se cancele en el nivel.

Lo que sí hay que corregir es la afirmación sobre el nivel. La SUHI medida contra la referencia congelada está **subestimada** de forma sistemática en unos 0,5 °C —0,53 °C en la mediana, hasta 1,35 °C en Tocache—, porque la referencia congelada incluye píxeles que no son bosque persistente y que son más cálidos que el bosque. Cualquier cifra absoluta de SUHI que el manuscrito publique con la referencia original debería declararse como cota inferior, o recalcularse con la referencia persistente. Y el enunciado del docstring de `suhi_gee/mapbiomas.py` debería reescribirse: no «la deforestación amazónica es esencialmente unidireccional», que es falso en la selva alta, sino que el bosque de referencia congelado contiene una fracción no persistente, medida, que desplaza el nivel de la SUHI y deja su tendencia prácticamente intacta, con la verificación citada.

## Lo que no se puede medir con lo que hay en disco

Tres límites, declarados en lugar de sustituidos por una aproximación silenciosa. El primero es que esta auditoría mide el acuerdo entre dos productos de clasificación, no la verdad del terreno: no hay forma, con lo que hay en disco, de separar el cambio real de cobertura del error de clasificación de MapBiomas en los años tempranos de Landsat 5, que es justamente donde su exactitud es menor. La categoría «ganancia» es la más expuesta a esa confusión, porque un bosque mal clasificado como mosaico en 1986 produce exactamente la misma firma que un mosaico realmente convertido en bosque; lo que sostiene la lectura es que el fenómeno es espacialmente coherente —se concentra en una subregión y no se reparte al azar— y que la clase del fallo es siempre la misma. Verificarlo de verdad exigiría una fuente independiente para los años ochenta, por ejemplo el producto de pérdida de bosque de Hansen desde 2000 o una inspección visual de compuestos Landsat, y eso queda fuera de lo que hay descargado.

El segundo es que el criterio «todos los años» se evalúa sobre los años con `mb_label` en disco, que no siempre son los cuarenta y uno: diecisiete localidades tienen huecos, y los huecos están concentrados en el arranque de la serie, que es la parte que más importa para esta pregunta. Oxapampa carece de 1985 a 1989, Villa Rica de 1985 a 1988, Pichari y Soritor de tres años tempranos cada una, y una docena más de uno o dos. En esas ciudades la ventana inicial de la clasificación por dirección empieza más tarde de 1985 —en 1990 en Oxapampa, en 1989 en Villa Rica— y la persistencia está medida, por tanto, sobre una serie algo más corta y algo más benévola. Completar los `mb_label` que faltan es una descarga pendiente, no un límite del método.

El tercero es que la referencia persistente hereda del original todo lo que el original ya decidió: la banda altitudinal, la exclusión del anillo de transición alrededor de la mancha urbana y el umbral de Dynamic World. Esta auditoría sólo le quita píxeles; no vuelve a delimitar la referencia desde cero, y por tanto no responde a la pregunta distinta —y legítima— de si una referencia construida directamente sobre MapBiomas 1985 habría sido mejor desde el principio.

## Anexo A. Persistencia y dirección por localidad

Fracciones sobre los píxeles de `mask_bosque_ref_fijo.tif` con la definición amplia de bosque admisible (clases 3 y 6 de MapBiomas Perú C4). «Bosque adm. medio» es la media de la fracción anual; «mínimo (año)» el peor año de la serie; «persistente todos los años» la fracción que es bosque admisible en todos los años disponibles. Las cuatro últimas columnas son la clasificación por dirección descrita en el método, comparando la primera y la última ventana de cinco años.

| ciudad | px ref | bosque adm. medio | mínimo (año) | persistente todos los años | px persistentes | estable | ganancia | pérdida | nunca |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aguaytia | 450637 | 0.698 | 0.553 (2025) | 0.355 | 159854 | 0.522 | 0.085 | 0.245 | 0.148 |
| atalaya | 369791 | 0.865 | 0.767 (2025) | 0.650 | 240189 | 0.747 | 0.043 | 0.129 | 0.080 |
| aucayacu | 126686 | 0.604 | 0.508 (1991) | 0.270 | 34194 | 0.431 | 0.242 | 0.088 | 0.238 |
| bellavista | 86841 | 0.430 | 0.380 (2025) | 0.218 | 18956 | 0.305 | 0.103 | 0.139 | 0.454 |
| contamana | 593660 | 0.853 | 0.821 (2025) | 0.627 | 372471 | 0.776 | 0.054 | 0.102 | 0.069 |
| iquitos | 1212734 | 0.615 | 0.522 (2025) | 0.440 | 533628 | 0.505 | 0.030 | 0.181 | 0.285 |
| juanjui | 93033 | 0.386 | 0.300 (2011) | 0.141 | 13086 | 0.285 | 0.122 | 0.161 | 0.433 |
| la merced | 2706 | 0.767 | 0.587 (1985) | 0.452 | 1224 | 0.566 | 0.283 | 0.035 | 0.115 |
| lamas | 20140 | 0.302 | 0.235 (1998) | 0.081 | 1634 | 0.189 | 0.196 | 0.082 | 0.533 |
| mazamari | 14222 | 0.749 | 0.608 (1987) | 0.338 | 4804 | 0.532 | 0.301 | 0.080 | 0.087 |
| moyobamba | 149541 | 0.607 | 0.503 (2025) | 0.266 | 39811 | 0.427 | 0.092 | 0.296 | 0.185 |
| nauta | 580800 | 0.748 | 0.670 (2025) | 0.613 | 355988 | 0.651 | 0.029 | 0.119 | 0.202 |
| nueva cajamarca | 76566 | 0.676 | 0.585 (2025) | 0.284 | 21763 | 0.464 | 0.163 | 0.181 | 0.193 |
| oxapampa | 11119 | 0.819 | 0.665 (1991) | 0.554 | 6160 | 0.651 | 0.307 | 0.013 | 0.028 |
| pangoa | 15965 | 0.792 | 0.662 (1986) | 0.432 | 6903 | 0.669 | 0.177 | 0.074 | 0.080 |
| pichanaqui | 3738 | 0.766 | 0.660 (2001) | 0.356 | 1331 | 0.650 | 0.098 | 0.145 | 0.108 |
| pichari | 22324 | 0.746 | 0.624 (2025) | 0.344 | 7686 | 0.492 | 0.176 | 0.165 | 0.168 |
| pucallpa | 865635 | 0.731 | 0.667 (2024) | 0.476 | 412015 | 0.627 | 0.089 | 0.115 | 0.169 |
| puerto maldonado | 792761 | 0.840 | 0.814 (2025) | 0.658 | 521897 | 0.777 | 0.065 | 0.070 | 0.087 |
| quillabamba | 1057 | 0.554 | 0.463 (2023) | 0.237 | 250 | 0.426 | 0.037 | 0.260 | 0.277 |
| requena | 643776 | 0.853 | 0.807 (2025) | 0.750 | 482734 | 0.792 | 0.019 | 0.092 | 0.098 |
| rioja | 125255 | 0.577 | 0.548 (2025) | 0.249 | 31216 | 0.417 | 0.145 | 0.178 | 0.260 |
| san ramon | 2164 | 0.792 | 0.620 (1988) | 0.482 | 1042 | 0.611 | 0.281 | 0.029 | 0.079 |
| satipo | 8021 | 0.742 | 0.613 (1987) | 0.344 | 2761 | 0.531 | 0.273 | 0.083 | 0.113 |
| segunda jerusalen | 83923 | 0.695 | 0.577 (1986) | 0.326 | 27329 | 0.546 | 0.102 | 0.142 | 0.210 |
| soritor | 62409 | 0.354 | 0.277 (2012) | 0.101 | 6328 | 0.235 | 0.145 | 0.241 | 0.378 |
| tarapoto | 40863 | 0.512 | 0.443 (2000) | 0.264 | 10803 | 0.410 | 0.169 | 0.100 | 0.322 |
| tingo maria | 76076 | 0.469 | 0.396 (2006) | 0.181 | 13747 | 0.329 | 0.232 | 0.099 | 0.341 |
| tocache | 163765 | 0.184 | 0.115 (2022) | 0.039 | 6335 | 0.081 | 0.041 | 0.212 | 0.666 |
| villa rica | 28539 | 0.788 | 0.697 (1991) | 0.521 | 14869 | 0.622 | 0.184 | 0.075 | 0.119 |
| yurimaguas | 745102 | 0.650 | 0.595 (2025) | 0.354 | 264015 | 0.511 | 0.125 | 0.183 | 0.181 |

## Anexo B. Efecto sobre la SUHI, por localidad amazónica

Nivel = mediana multianual de la SUHI sobre los años útiles (`publicable` o `valido`) de cada serie; Sen = pendiente de Mann-Kendall modificado en °C/década; p = p de Hamed-Rao. «Δ referencia» es el cambio en la mediana multianual de la LST de la referencia de bosque, en °C, y es la causa del cambio de nivel, con signo opuesto. Las dos columnas de diferencia son restas de medianas calculadas sobre los años útiles de cada serie, no medianas de la resta año a año, de modo que no se compensan exactamente cuando los dos conjuntos de años útiles no coinciden; la comparación pareada sobre años comunes, que es la que se cita en el texto, está en `persistencia_efecto_suhi.csv` y en `suhi_persistente.csv` de cada localidad.

| ciudad | n años útiles | SUHI original (°C) | SUHI persistente (°C) | Δ nivel | Δ referencia | Sen original (°C/déc) | Sen persistente | Δ Sen | p original | p persistente |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aguaytia | 34 | 5.934 | 6.246 | 0.313 | -0.439 | -0.101 | 0.053 | 0.154 | 0.7216 | 0.8356 |
| atalaya | 38 | 5.385 | 5.549 | 0.164 | -0.087 | 0.823 | 0.872 | 0.049 | 0.0202 | 0.0189 |
| aucayacu | 33 | 5.985 | 6.446 | 0.461 | -0.420 | -0.322 | -0.350 | -0.028 | 0.0278 | 0.0456 |
| bellavista | 29 | 5.589 | 6.122 | 0.532 | -0.449 | -0.002 | 0.146 | 0.149 | 0.9715 | 0.5698 |
| contamana | 30 | 5.078 | 5.214 | 0.136 | -0.221 | 0.149 | 0.161 | 0.012 | 0.4537 | 0.4754 |
| iquitos | 34 | 6.886 | 6.947 | 0.062 | 0.000 | 0.303 | 0.336 | 0.033 | 0.1587 | 0.1166 |
| juanjui | 31 | 6.015 | 6.860 | 0.845 | -0.926 | 0.174 | 0.309 | 0.135 | 0.3644 | 0.1137 |
| la merced | 40 | 6.803 | 7.778 | 0.976 | -0.714 | 0.463 | 0.370 | -0.093 | 0.0084 | 0.0513 |
| lamas | 31 | 3.254 | 4.306 | 1.052 | -1.299 | 0.072 | -0.054 | -0.126 | 0.3867 | 0.6101 |
| mazamari | 36 | 5.450 | 6.341 | 0.891 | -1.117 | 0.163 | 0.181 | 0.018 | 0.1728 | 0.1050 |
| moyobamba | 29 | 4.971 | 5.359 | 0.388 | -0.270 | 0.254 | 0.325 | 0.071 | 0.0370 | 0.0292 |
| nauta | 9 | 4.537 | 4.478 | -0.060 | -0.021 | n.d. | n.d. | n.d. | n.d. | n.d. |
| nueva cajamarca | 29 | 4.636 | 4.929 | 0.293 | -0.285 | 0.380 | 0.332 | -0.048 | 0.0809 | 0.0447 |
| oxapampa | 35 | 5.325 | 5.865 | 0.540 | -0.443 | 0.759 | 0.607 | -0.153 | 0.0060 | 0.0037 |
| pangoa | 38 | 5.397 | 6.044 | 0.647 | -0.806 | 0.202 | 0.202 | 0.000 | 0.2583 | 0.2911 |
| pichanaqui | 37 | 6.530 | 6.961 | 0.431 | -0.772 | 0.641 | 0.726 | 0.085 | 0.0086 | 0.0033 |
| pichari | 34 | 4.729 | 5.268 | 0.539 | -0.661 | 0.719 | 0.717 | -0.002 | 0.0085 | 0.0069 |
| pucallpa | 38 | 8.362 | 8.563 | 0.201 | -0.243 | 0.390 | 0.360 | -0.030 | 0.0438 | 0.0833 |
| puerto maldonado | 40 | 7.430 | 7.613 | 0.183 | -0.162 | 0.446 | 0.455 | 0.010 | 0.0149 | 0.0022 |
| quillabamba | 31 | 6.956 | 7.763 | 0.807 | -1.106 | 0.539 | 0.479 | -0.060 | 0.0959 | 0.0753 |
| requena | 32 | 4.860 | 4.978 | 0.117 | -0.065 | 0.114 | 0.086 | -0.029 | 0.5824 | 0.6852 |
| rioja | 25 | 4.817 | 5.271 | 0.453 | -0.433 | 0.259 | 0.263 | 0.004 | 0.1787 | 0.1543 |
| san ramon | 36 | 7.098 | 7.979 | 0.881 | -0.789 | 0.337 | 0.213 | -0.124 | 0.0048 | 0.0993 |
| satipo | 35 | 5.844 | 6.515 | 0.671 | -0.713 | 0.263 | 0.280 | 0.017 | 0.0034 | 0.0064 |
| segunda jerusalen | 25 | 5.329 | 5.568 | 0.239 | -0.092 | 0.319 | 0.281 | -0.037 | 0.0650 | 0.0926 |
| soritor | 24 | 4.351 | 5.070 | 0.719 | -0.615 | 0.551 | 0.500 | -0.051 | 0.0014 | 0.0129 |
| tarapoto | 36 | 5.530 | 6.515 | 0.985 | -0.987 | 0.584 | 0.736 | 0.152 | 0.0114 | 0.0063 |
| tingo maria | 39 | 5.264 | 5.973 | 0.709 | -1.083 | -0.142 | -0.216 | -0.074 | 0.1425 | 0.0385 |
| tocache | 39 | 4.568 | 5.917 | 1.348 | -1.503 | 0.049 | 0.215 | 0.166 | 0.7808 | 0.1569 |
| villa rica | 37 | 5.033 | 5.656 | 0.623 | -0.651 | 0.493 | 0.431 | -0.061 | 0.0066 | 0.0059 |
| yurimaguas | 37 | 7.362 | 7.581 | 0.220 | -0.405 | 0.844 | 0.916 | 0.072 | 0.0132 | 0.0162 |

## Anexo C. Reproducción

```
python analiza_persistencia_ref_bosque.py --todas        # pasos 1 a 3, por localidad
python analiza_persistencia_ref_bosque.py --direccion --todas   # paso 1bis
python analiza_persistencia_ref_bosque.py --agregar      # tablas multiciudad
```

El intérprete es el de conda `islas2026_gee`. El trabajo es reanudable por localidad: cada una escribe sus productos al terminar y se omite si ya están, de modo que una caída del montaje SMB se recupera volviendo a lanzar el mismo comando; el log se escribe en disco local, bajo `%TEMP%\persistencia_ref_log`. Ninguna escritura toca un producto canónico: todos los ficheros nuevos llevan nombre propio.
