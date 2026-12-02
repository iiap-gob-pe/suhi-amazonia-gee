# Propuesta externa de estructura y plan de analisis (Codex, gpt-6.1-sol)

Pedida el 2026-11-30 sobre el protocolo completo, el manuscrito, el marco de
oceanos y los resultados ya calculados de ENSO e indices oceanicos. Entregable
unico: propuesta para revisar, sin escribir el articulo. Texto integro abajo.

---

Propongo un artículo regional centrado en **la magnitud, la distribución y la evolución de la isla de calor superficial urbana diurna**, con las temperaturas urbana y forestal presentadas por separado. La referencia, la escala y la noche deben sostener y delimitar esa caracterización, sin convertirse en tres argumentos principales adicionales.

**Recomiendo reservar la atribución a ENSO y al Atlántico Norte tropical para otro artículo.** Los resultados actuales son exploratorios y requieren una revisión estadística considerable; incorporarlos ahora dispersaría el trabajo. A continuación detallo también el análisis que permitiría evaluarlos.

La propuesta se basa en los documentos y JSON locales. No he modificado archivos ni recalculado las series originales, que no están incluidas en esta copia.

**1. Diagnóstico metodológico y destino de los resultados**

La definición de bosque estable por persistencia de cobertura queda asumida. Lo pendiente es comprobar que la máscara empleada cumple esa definición durante el periodo que representa.

*Decisiones legítimas que deben explicarse mejor*

| Decisión | Justificación defendible y precisión necesaria |
|---|---|
| Bosque de referencia fijo | Mantiene constante la geografía del contraste; su calentamiento es un resultado ambiental compatible con su función de referencia. |
| Dominio urbano anual de MapBiomas | Describe la superficie clasificada como urbana en cada año; su evolución combina cambios térmicos y cambios en la composición espacial del dominio. |
| Compuestos anuales | Son una respuesta razonable a la nubosidad amazónica; representan las observaciones despejadas disponibles, con un reparto estacional que debe documentarse. |
| Mediana urbana menos mediana forestal | Es un estimador reproducible del contraste central; deben declararse el orden de las agregaciones temporales y espaciales y los datos efectivos de ambos dominios. |
| MODIS restringido a 2000–2021 | Reduce el problema de deriva horaria y basta para su función de contraste; conviene conservar Terra y Aqua identificables. |
| Mínimo de cinco celdas por dominio | Es un criterio operativo admisible, sujeto a sensibilidad; no constituye por sí solo una garantía de precisión. |
| Noche limitada al nivel multianual | Es coherente con el alcance y la información disponible; se informa de magnitud, heterogeneidad e incertidumbre, sin tendencias nocturnas. |

Estas decisiones no necesitan convertirse en aportaciones metodológicas. Necesitan parámetros inequívocos, trazabilidad y comprobaciones proporcionadas.

*Defectos reales que deben resolverse*

1. **Selección por el valor de la respuesta.** El protocolo conserva el descarte de años con `SUHI_A ≤ 0`, alegando que el contraste es positivo por definición. Una diferencia nula o negativa puede ser real: ese filtro trunca la distribución. Debe retirarse como criterio automático, revisar los registros afectados y repetir niveles, tendencias y contrastes. Que aparentemente afectara a pocos registros en una revisión anterior limita su impacto posible, pero no valida la regla.

2. **Filtros térmicos que pueden eliminar variabilidad ambiental legítima.** Los umbrales de mediana de escena y anomalía fría del bosque requieren contrastarse con QA, imágenes y condiciones meteorológicas independientes. La ausencia de diferencias significativas entre retenidos y descartados no demuestra ausencia de sesgo. Esto importa especialmente para analizar episodios climáticos.

3. **Persistencia histórica todavía no acreditada.** La coincidencia entre productos en 2020 y las tendencias de 2016–2025 no verifican cobertura forestal persistente desde 1985. Debe construirse una máscara fija respaldada por la serie anual de MapBiomas, con clases forestales admisibles y tratamiento explícito de errores aislados. La selección no debe depender de la temperatura. Después se compara con la máscara original usando las mismas escenas.

4. **Protocolo e implementación con reglas contradictorias.** Hay diferencias entre apartados sobre cobertura válida —60 % o 90 %, y uso de `valido` junto a `publicable`—, banda altitudinal, anillo de transición, numerador fijo y numerador anual. También subsiste la afirmación antigua de que la SUHI cancela la discontinuidad de 2013. Hay que establecer una especificación única y comprobarla contra los productos.

5. **Procedimiento de recuperación de LST mal identificado.** El manuscrito remite a Ermida, mientras el protocolo describe las bandas ST de Collection 2 Level 2. Debe documentarse el procedimiento realmente ejecutado y su referencia correspondiente. La explicación instrumental tiene que seguir esa cadena.

6. **Comparaciones espaciales y temporales confundidas.** El rango multianual actual reúne ciudades con ventanas observadas distintas: Nauta, por ejemplo, aporta nueve años de 2016–2025. Para comparar magnitudes regionales propongo una ventana común reciente, inicialmente **2013–2025**, sujeta a cobertura suficiente y declarando los años efectivos. Las observaciones históricas siguen sosteniendo el análisis temporal donde exista registro adecuado.

7. **Inferencia temporal insuficientemente armonizada.** Compactar años con huecos convierte intervalos de calendario distintos en retardos iguales. Debe comprobarse la sensibilidad mediante un procedimiento que respete el calendario y la dependencia temporal. Los intervalos regionales deben conservar también la dependencia entre ciudades que comparten escenas y anomalías ambientales.

8. **Potencia presentada como una regla universal de bloques.** La fórmula de longitud mínima utiliza señal/ruido igual a uno, supuesto de independencia y error de una media, aunque se presentan medianas. Es una aproximación orientativa, no un umbral de detección con significación y potencia fijadas. Debe sustituirse por una evaluación con el muestreo real, la autocorrelación y una magnitud de cambio definida previamente. Los trece años recientes pueden proporcionar una pendiente, pero no garantizan una estimación precisa.

9. **Comparación Landsat–MODIS todavía confundida.** Resolución, horario, fechas, composición temporal y máscaras cambian simultáneamente. Para aislar el componente espacial se deben agregar las mismas escenas Landsat a una rejilla kilométrica, recalcular ambos dominios y comparar después con MODIS, comenzando por Terra. También debe armonizarse el ámbito de referencia de los buffers de 10 y 20 km.

10. **Identidad de las superficies y soporte térmico.** La clase 24 debe denominarse infraestructura urbana o superficie urbana cartografiada, salvo validación independiente de impermeabilidad. Landsat proporciona una rejilla de 30 m con soporte térmico nativo más grueso; el número de píxeles remuestreados no equivale a observaciones independientes.

Hay además dos límites interpretativos que deben quedar incorporados al diseño. Una máscara urbana fija elimina el cambio de geometría, pero su unión multianual puede contener superficies que todavía eran bosque o suelo agrícola: no representa necesariamente intensificación de superficies ya urbanizadas. Y una serie de cielo claro describe ese régimen de observación; no constituye automáticamente una cota superior demostrada del contraste de todo tiempo.

*Resultados existentes: conservación, revisión y descarte*

Las cifras canónicas identifican lo calculado actualmente; no quedan exentas de recalcularse si cambia una máscara o una regla de calidad.

| Resultado actual | Qué sostiene y qué hacer |
|---|---|
| SUHI multianual entre +3,25 y +8,36 °C | Describe los registros retenidos de las 31 ciudades. Conservar como antecedente del cálculo; recalcular con referencia persistente, QC corregido y ventana comparable antes de establecer diferencias regionales. |
| Pendiente mediana de +0,32 °C/década; 27 pendientes positivas y 15 significativas | Describe el ajuste actual sobre series de longitud desigual y con discontinuidad. Recalcular; no usar todavía como conclusión regional de largo plazo. |
| Pendientes por era: SUHI +0,52 y +0,65 °C/década | Conservar el análisis por periodos, añadiendo intervalos y muestras comparables. La coincidencia de signo no demuestra replicación independiente ni igualdad entre eras. |
| Correlaciones entre pendientes urbana y forestal de 0,883 y 0,878 | Conservar como asociación espacial entre estimaciones, con incertidumbre y sensibilidad a ciudades influyentes. No identifica sincronía temporal ni un forzamiento común concreto. |
| Tingo María: pendiente completa de −0,14 °C/década | Puede ilustrar la diferencia entre contraste y niveles; con p = 0,142 no demuestra un descenso establecido. Su interpretación debe hacerse con ambos términos y periodos comparables. |
| Crecimiento urbano frente a tendencia de SUHI: R² = 0,001 | Conservar como resultado exploratorio de escasa asociación estimada. Repetir con respuesta temporal admisible y periodos coincidentes; trasladar al suplemento. |
| Panel con área urbana y temperatura forestal como predictores de SUHI | **Retirar del argumento explicativo.** La temperatura forestal integra algebraicamente la respuesta; sus coeficientes no permiten jerarquizar causas. No hace falta reconstruir este modelo para el artículo propuesto. |
| Discontinuidad estimada de −0,30 °C en SUHI alrededor de 2013 | Conservar como diagnóstico de heterogeneidad temporal. Reestimar con dependencia entre ciudades y comprobar adquisiciones solapadas; descartar por ahora la atribución instrumental concluyente. |
| Bosque estricto: +0,77 °C/década en 2016–2025 | Evidencia exploratoria reciente, pendiente de resolver el denominador muestral y la persistencia histórica. No acredita la referencia de toda la serie. |
| MODIS: +2,28 °C diurnos y +0,31 °C nocturnos en 18 ciudades | Conservar como niveles actuales del subconjunto admitido. Actualizar tras revisar máscaras y soporte; la noche es pequeña y heterogénea, sin conclusión de ausencia. |
| P95 y amplitud intraurbana | Conservar como distribución térmica superficial, con sensibilidad al soporte y a la cobertura válida. Retirar la interpretación como exposición poblacional. |

Deben descartarse expresamente del artículo:

- La jerarquía «depende más» y la supuesta refutación general del efecto de la expansión urbana.
- Los repartos 69/31 o 76/24 como atribución causal a calentamiento regional y urbano.
- Los factores de amplificación basados en cocientes de pendientes como evidencia de una respuesta física: son además inestables cuando el denominador se aproxima a cero.
- La estimación de un sesgo forestal de +0,3 a +0,4 °C mediante ponderación de fracciones y medianas: la mediana de una mezcla no es la media ponderada de sus medianas. Debe medirse directamente la diferencia entre referencias.
- La equivalencia entre bosque inundable y tierra firme fundada en una diferencia mediana cercana a cero: requiere una pregunta de equivalencia y un margen pertinente, o una descripción limitada.
- La atribución de toda la diferencia Landsat–MODIS a dilución espacial.
- Las tendencias nocturnas, la concordancia entre los sensores excluidos y los resultados UTFVI del cuerpo principal.
- Las explicaciones de degradación forestal, exposición humana o salud que no cuentan con mediciones del estudio.

**2. Estructura del artículo y relación con el corpus**

La copia local contiene la bibliografía, pero no los PDF que anuncia. Para justificar la estructura consulté textos accesibles de varios trabajos incluidos en ella; no atribuyo contenidos específicos a los trabajos cuyo texto completo sigue pendiente.

| Artículo comparable | Organización comprobada y consecuencia para esta propuesta |
|---|---|
| Ángeles Suazo et al. (2019), Iquitos | Presenta materiales y métodos, magnitud de SUHI, comportamiento térmico urbano/rural y comparación diurna/nocturna; respalda comenzar por el fenómeno y mostrar sus términos. [Texto completo](https://ppegeo.igc.usp.br/portal/wp-content/uploads/tainacan-items/1974/65044/13113-17410-1-SM.pdf). |
| Chakraborty y Lee (2019) | Tras metodología y validación, ordena resultados por patrones geográficos, variabilidad diaria/estacional y tendencia; después discute vegetación y limitaciones. Adoptaría esa progresión descriptiva, sin reproducir su sección de validación de un algoritmo nuevo. [Texto completo](https://resources.environment.yale.edu/xlee-downloads/files/chakraborty_ijaeog_2019.pdf). |
| Naserikia et al. (2022) | Presenta primero características superficiales y variabilidad de LST y después asociaciones y modelos; sustenta que los análisis explicativos deben seguir a una caracterización térmica suficiente. Su objeto es variabilidad intraurbana, por lo que no corresponde trasladar directamente sus resultados a tendencias de SUHI. [Texto completo](https://pmc.ncbi.nlm.nih.gov/articles/PMC9474840/). |
| Liu et al. (2023) | Su introducción anuncia materiales, metodología, resultados, discusión y conclusiones, dentro de un experimento explícito de comparación de referencias. Ese diseño sirve como contraste: aquí la sensibilidad comprueba una medición regional y no organiza el artículo entero. La comparación detallada exige conseguir el texto completo. [Registro y extractos editoriales](https://www.sciencedirect.com/science/article/pii/S0034425723002869/pdf). |

La estructura propuesta mantiene, por tanto, **Introducción–Materiales y métodos–Resultados–Discusión–Conclusiones**, con resultados ordenados desde la caracterización regional hacia sus límites de interpretación.

Las frases siguientes indican la función de cada apartado; las afirmaciones de resultados quedan condicionadas a las mediciones pendientes.

| Apartado | Qué afirma o establece y con qué evidencia |
|---|---|
| **1. Introducción** | Plantea la necesidad de caracterizar la SUHI diurna de ciudades amazónicas de distintos tamaños mediante antecedentes regionales y estudios comparables de teledetección. |
| **1.1. Objetivo y alcance** | Define como objetivo estimar magnitudes y evolución del contraste urbano–bosque, distinguiendo ambos términos y acotando la comparación con MODIS. |
| **2.1. Área de estudio y selección de ciudades** | Delimita las 31 aglomeraciones y sus subregiones mediante la cascada geográfica y poblacional, separando universo, cobertura disponible y muestras analíticas. |
| **2.2. Datos y dominios espaciales** | Define productos, recuperación de LST, superficie urbana anual y bosque persistente fijo mediante versiones, parámetros y cartografía verificable. |
| **2.3. Indicadores y agregación** | Especifica SUHI central, LST de ambos dominios y cola cálida mediante ecuaciones y orden explícito de las operaciones. |
| **2.4. Calidad y comparabilidad temporal** | Establece qué observaciones admiten estimación mediante QA, cobertura, fechas, soporte térmico y tratamiento de la transición de 2013. |
| **2.5. Análisis estadístico y sensibilidad** | Define niveles, tendencias, incertidumbre y contrastes pareados mediante procedimientos que respeten dependencia temporal y espacial. |
| **2.6. Contraste con MODIS** | Delimita ciudades, años, máscaras y horarios comparables, incluida la agregación controlada de Landsat y el nivel nocturno. |
| **3.1. Magnitud y distribución regional de la SUHI diurna** | Describe diferencias entre ciudades y subregiones con niveles de una ventana común, intervalos y distribución intraurbana. |
| **3.2. Evolución del contraste y de sus componentes térmicos** | Describe cambios temporales mediante estimaciones admisibles de SUHI, LST urbana y LST forestal, acompañadas de la sensibilidad a referencia y composición urbana. |
| **3.3. Contraste con MODIS y nivel nocturno** | Cuantifica diferencias entre productos y el componente espacial controlado, cerrando con un párrafo sobre la magnitud nocturna y su heterogeneidad en el subconjunto resoluble. |
| **4.1. Características regionales y comparación con estudios anteriores** | Sitúa los resultados amazónicos frente a antecedentes, distinguiendo periodos, estadísticos, referencias y soportes antes de comparar números. |
| **4.2. Interpretación de la evolución térmica** | Explica qué aporta seguir ciudad y bosque conjuntamente, sin convertir su covariación en atribución climática o degradación demostrada. |
| **4.3. Alcance y limitaciones** | Delimita representatividad geográfica, cielo claro, discontinuidades, ciudades pequeñas, incertidumbre cartográfica y falta de medición de exposición humana. |
| **5. Conclusiones** | Recoge únicamente magnitudes, cambios y límites respaldados por el análisis final. |

Los controles externos quedarían en el suplemento y, si aportan una comparación pertinente, en una frase de discusión. No son necesarios para demostrar una diferencia específica entre Amazonía y otras regiones.

La asociación con crecimiento urbano tampoco tendría una sección propia. Puede conservarse como análisis secundario transparente, sin presentar el artículo como selección entre explicaciones.

**3. ENSO y Atlántico Norte tropical: evaluación y análisis propuesto**

El marco físico permite formular estas preguntas, pero no fija el signo de su efecto sobre la SUHI. La literatura describe conexiones oceánicas con la precipitación amazónica que varían espacial y estacionalmente; no demuestra directamente una respuesta diferencial de las superficies urbanas y forestales peruanas. [Yoon y Zeng, 2010](https://www2.atmos.umd.edu/~zeng/papers/Yoon%2BZeng2010_Atlantic_Amazon_Linkage.pdf).

Para cualquier predictor oceánico \(X\), la pregunta pertinente es:

\[
\beta_{\mathrm{SUHI},X}=\beta_{\mathrm{urbana},X}-\beta_{\mathrm{forestal},X}
\]

Esta igualdad exige el mismo modelo lineal, observaciones y ponderaciones para los dos términos. Una asociación oceánica con ambos niveles puede coexistir con un efecto pequeño sobre su diferencia.

*Eventos ENSO*

- **Hipótesis contrastable:** las anomalías térmicas durante episodios El Niño o La Niña difieren de las condiciones neutrales; la hipótesis específica sobre SUHI es que esa diferencia entre fases cambia entre los dominios urbano y forestal.
- **Respuestas:** LST urbana, LST forestal y SUHI en observaciones temporalmente comparables, con ajuste de tendencia y transición instrumental.
- **Contraste principal:** El Niño frente a neutral y La Niña frente a neutral, seguido del contraste de interacción fase × dominio; El Niño frente a La Niña sería secundario.
- **Definición de eventos:** identificar episodios completos y su correspondencia con las fechas térmicas. El umbral aislado de ONI o una etiqueta anual no sustituyen la regla de persistencia de cinco temporadas trimestrales consecutivas superpuestas. Debe congelarse la versión del índice utilizada. [Convención histórica de NOAA CPC](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v5/).
- **Inferencia:** conservar todas las ciudades de cada año juntas y tratar la persistencia entre años y dentro de episodios; informar número de episodios distintos, intervalos y sensibilidad al retirar un episodio completo.
- **Lo que falta:** series originales, identificación de episodios, correspondencia estacional, actualización al universo pertinente y repetición con QC y referencia corregidos.

`enso_stats.json` contiene **421 observaciones ciudad-año de doce ciudades**, repartidas en 142, 163 y 116 por fase; esas cantidades no son números de episodios independientes.

En esos datos, Spearman con ONI es 0,130 para LST urbana, 0,168 para bosque y −0,005 para SUHI. Los p de 0,0075 y 0,00052 de los niveles proceden del agrupamiento de filas y deben descartarse como inferencia válida. Los contrastes globales por fase tampoco controlan adecuadamente esa dependencia. Restar la mediana de cada ciudad elimina su nivel, pero no elimina tendencia, discontinuidades ni autocorrelación.

Puerto Maldonado presenta un contraste SUHI El Niño–La Niña de −0,643 °C y p nominal = 0,0239; ninguna ciudad supera la corrección BH del 10 %. Esto sostiene que **el procedimiento actual no identifica diferencias robustas por ciudad**. No demuestra cancelación del efecto ENSO ni ausencia de influencia.

**Destino recomendado:** contexto climático en este artículo; análisis de eventos en otro. La resolución anual y el ruido del compuesto impiden comentar años concretos como respuestas identificadas a ENSO. Promediar por décadas tampoco resolvería esa pregunta, porque eliminaría la estructura de los eventos.

*Atlántico Norte tropical*

- **Hipótesis contrastable:** anomalías cálidas de TNA se asocian con cambios de LST urbana y forestal, condicionados por ENSO; el contraste específico de SUHI evalúa si sus coeficientes difieren.
- **Respuestas:** los mismos tres términos, con fechas, ciudades y ponderaciones idénticas.
- **Predictor principal:** TNA continuo en una ventana estacional justificada previamente; deben reconciliarse «marzo–agosto» del marco y `MJJA` —mayo–agosto— de los productos.
- **Contraste estadístico:** modelo parsimonioso con TNA y ENSO, ajuste temporal e instrumental y errores dependientes; estimar directamente la diferencia entre las respuestas urbana y forestal.
- **Sensibilidad secundaria:** sustituir TNA por TNA−TSA; no introducir ambos como si aportaran evidencias independientes. AMO y sus variantes quedarían fuera.
- **Lo que falta:** separar la pregunta interanual de la pregunta sobre calentamiento sostenido, armonizar 1985–2025, revisar ventanas y reconstruir la inferencia con las series originales.

`indices_oceanicos.json` registra una tendencia TNA de aproximadamente **+0,172 °C/década**, con intervalo corregido de +0,059 a +0,297, para **1985–2026**. Es evidencia del índice y periodo analizados; no atribuye ningún calentamiento urbano. Debe recalcularse hasta 2025 para coincidir con el estudio.

El archivo también muestra diferencias entre productos SST pese a correlaciones altas. La concordancia sirve para detectar problemas de lectura; no convierte las tendencias en intercambiables.

**Un modelo con TNA sin tendencia estudia asociaciones interanuales; no estima la contribución de su calentamiento sostenido.** Con 41 años, tendencia temporal y calentamiento oceánico comparten información difícil de separar. Atribuir la tendencia térmica al Atlántico exigiría un diseño adicional y evidencia física independiente.

**Destino recomendado:** otro artículo. En el actual cabe una contextualización breve de la variabilidad hidroclimática, sin coeficientes propios de atribución.

*Qué hacer con el modelo oceánico conjunto existente*

`modelo_conjunto_oceanos.json` constituye una exploración útil para diseñar ese segundo trabajo, pero no debe trasladarse a los resultados principales:

- Su R² = 0,0517 describe un ajuste de siete predictores sobre 421 filas; no acredita la cadena océano–transporte–bosque–SUHI.
- Agrupar errores por año reconoce dependencia contemporánea, pero no resuelve la dependencia entre años. El bootstrap de años aislados tampoco la conserva.
- Reemplazar el número de filas por 41 en una fórmula de p o F no reproduce una inferencia válida de panel.
- El coeficiente ONI tiene p = 0,0129, mientras su bloque univariado al entrar último tiene p = 0,5522: usan construcciones inferenciales distintas. Deben reconstruirse con una misma covarianza y un mismo contraste.
- El coeficiente TNA condicionado es prácticamente nulo, pero, dada la colinealidad y el diseño, tampoco demuestra ausencia de efecto.
- El modelo anual —R² = 0,3554; ajustado = 0,2187; p = 0,0298— sigue necesitando controlar autocorrelación y composición cambiante de ciudades; una fila por año no vuelve independientes los años.
- R² de 0,077 para ciudad y 0,073 para bosque no cuantifican una sensibilidad urbana «dos o tres veces mayor».
- Incluir VPD y transporte junto a los océanos condiciona por posibles mediadores: el coeficiente oceánico resultante ya no representa su asociación total.

Se descartan, por tanto, las afirmaciones «los océanos actúan en direcciones opuestas», «se mueve la ciudad, no el bosque», «el bosque amortigua dos o tres veces» y «el efecto no sirve como alerta temprana» como resultados establecidos. Las correlaciones y retardos explorados no sostienen esas conclusiones.

El segundo artículo debería comenzar con **dos predictores oceánicos y tres respuestas térmicas**. Humedad y transporte entrarían después, si una pregunta de mecanismo y los datos lo justifican. Sus 41 años máximos —menos en varias ciudades— no admiten una búsqueda extensa de ventanas, retardos, índices e interacciones.

**4. Título, orden de resultados y material gráfico**

Título recomendado:

**«Isla de calor superficial urbana diurna en ciudades de la Amazonía peruana»**

Es nominal, regional y no anticipa resultados pendientes. El periodo se especificaría en resumen y métodos, distinguiendo extensión del archivo y cobertura efectiva.

Orden de resultados:

1. Magnitud y distribución regional, incluida la cola cálida superficial.
2. Evolución de SUHI y temperaturas urbana y forestal.
3. Contraste pareado con MODIS, componente espacial controlado y breve resultado nocturno.

Propongo **cuatro figuras y dos tablas principales**, con los diagnósticos detallados en suplemento.

| Material propuesto | Contenido y procedencia |
|---|---|
| Figura 1, nueva | Mapa regional de ciudades y SUHI diurna en ventana común, con subregiones y distinción del subconjunto MODIS. |
| Figura 2, por crear a partir del contenido previsto para la antigua 6 | Mediana y P95 por ciudad, con soporte suficiente; sin UTFVI ni etiquetas de exposición humana. |
| Figura 3, adaptación de la antigua 2 | Evolución de los tres términos, estimaciones por periodo e intervalos; el pie no debe afirmar que la separación de pendientes de Sen equivale a la pendiente de SUHI. |
| Figura 4, nueva | Contraste pareado Landsat nativo–Landsat agregado–MODIS; un panel acotado muestra niveles diurnos y nocturnos de MODIS. |
| Tabla 1, reducción de la antigua 1 | Productos, soporte térmico, rejilla, horario, periodo, máscaras y criterios de admisión. |
| Tabla 2, reconstrucción de la antigua 6 | Síntesis temporal de los tres términos con incertidumbre, número de ciudades y años; sin porcentajes causales ni factores de amplificación. |

Destino del material anterior:

- **Figura 1:** retirar el esquema de seis sensores.
- **Figura 2:** conservar su función, reconstruyendo cálculos y representación.
- **Figura 3:** como solo existe el pie, no se conserva una figura; crear un diagnóstico suplementario de discontinuidad si sigue siendo necesario.
- **Figura 4:** trasladar al suplemento únicamente tras repetir el contraste de crecimiento.
- **Figura 5:** retirar el patrón multisensor.
- **Figura 6:** crear la figura de distribución térmica propuesta, suprimiendo UTFVI.
- **Figura 7:** su pie actual no basta; reemplazarla por una figura suplementaria de persistencia histórica y cambio efectivo de SUHI entre referencias.

Las tablas antiguas 2 y 5 pasarían, revisadas, al suplemento; la 3 se convertiría en tabla suplementaria completa por ciudad; la 7 sería opcional y secundaria. Se retiran la tabla 4 de Sentinel-3 y la 8 multisensor.

La comparación con Iquitos necesita especial cuidado: los **1,51 °C diurnos y 0,80 °C nocturnos son máximos mensuales** obtenidos con un contraste de cuantiles a 0,05°, no niveles multianuales equivalentes a los actuales. La comparación debe explicitar esas diferencias. [Ángeles Suazo et al., 2019](https://revistas.ufrj.br/index.php/aigeo/article/view/29977).

**5. Orden de ejecución y condiciones previas a la escritura**

| Orden | Trabajo | Dependencia y criterio de cierre |
|---|---|---|
| 1 | Consolidar la especificación y procedencia | Fijar recuperación de LST, máscaras, filtros, agregaciones, muestras y versiones; resolver contradicciones entre protocolo y productos. |
| 2 | Revisar selección y calidad | Identificar descartes por signo o temperatura, justificar su tratamiento y establecer criterios independientes de la respuesta. |
| 3 | Verificar la referencia persistente | Construir la máscara fija histórica y evaluar soporte, topografía, inundación y sensibilidad; sin soporte suficiente, declarar la limitación de esa ciudad. |
| 4 | Reconstruir la tabla analítica | Reunir los tres términos, máscaras, escenas, fechas, cobertura y banderas bajo las mismas reglas. |
| 5 | Resolver la comparabilidad temporal | Evaluar solapamientos entre sensores y sensibilidad de 2013; si no permite una serie homologada, mantener inferencias separadas por periodo. |
| 6 | Estimar magnitudes y evolución regional | Aplicar ventanas comparables, incertidumbre temporal y espacial, y análisis de sensibilidad ya definidos. |
| 7 | Ejecutar el contraste MODIS | Recalcular admisión y umbrales, agregar Landsat y comparar muestras pareadas; después estimar el nivel nocturno. |
| 8 | Cerrar material principal y suplemento | Cada figura y tabla debe existir, proceder del cálculo final y sostener una afirmación identificada. |
| 9 | Escribir | Redactar sobre resultados cerrados y bibliografía pertinente leída; completar antes la comparación específica con los trabajos aún inaccesibles. |

Los análisis oceánicos seguirían una ejecución independiente después de disponer de las series corregidas; **no serían condición previa para escribir este artículo**.

No se puede escribir todavía:

- «Bosque persistente durante 1985–2025», hasta comprobar su historia de cobertura.
- Una tendencia regional única de cuatro décadas, hasta tratar la discontinuidad y la cobertura desigual.
- Una reducción porcentual atribuible a escala, hasta realizar la agregación controlada.
- Una diferencia sistemática entre subregiones, hasta estimarla sobre periodos comparables.
- Cancelación de ENSO, respuesta diferencial al Atlántico o amortiguación forestal cuantificada, hasta contrastarlas conjuntamente.
- Equivalencia térmica, ausencia de señal nocturna o exposición poblacional a partir de los resultados actuales.

El resultado buscado es un artículo regional con tres bloques de resultados, cuatro figuras y dos tablas principales. La comprobación de la referencia y de la serie temporal es indispensable; la atribución oceánica constituye una investigación posterior.
