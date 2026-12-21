# Metodología para la evaluación de islas de calor urbanas superficiales (SUHI) en ciudades amazónicas

**Procesamiento íntegro en Google Earth Engine — Versión 1.0 (2026)**

Marco metodológico operativo, replicable y trazable para cuantificar la isla de
calor urbana superficial (SUHI) **diurna y nocturna** en las ciudades amazónicas
peruanas, usando **todos los satélites térmicos disponibles**: Landsat 5/7/8/9
(día, 30 m, 1984+), MODIS Terra/Aqua (día y noche, 1 km, 2000+), VIIRS (día y
noche, 1 km, 2012+), ECOSTRESS (noche, 70 m, 2018+) y ASTER (noche, 90 m,
2000+). Google Earth Engine (GEE) actúa como **motor de procesamiento en la
nube**: ejecuta la cadena científica completa —selección de escenas, enmascarado
por calidad, escalado radiométrico, composición temporal, cálculo de SUHI y
UTFVI— y a disco solo se descargan los **productos derivados recortados al área
de interés**; ECOSTRESS y ASTER, sin cobertura amazónica operativa en el
catálogo GEE, se integran por la ruta LP DAAC (§10). Se excluyen deliberadamente
los componentes de inteligencia artificial.

---

## Índice

- **1.** Contexto, definición y objetivos
  - 1.1. El vacío de conocimiento amazónico
  - 1.2. Definición rectora de SUHI
  - 1.3. Objetivos
- **2.** Universo de ciudades y criterios de selección
- **3.** Arquitectura de procesamiento y fuentes de datos
  - 3.1. Principio de diseño: GEE como motor de cómputo
  - 3.2. Fuentes y su procesamiento en GEE
  - 3.3. Landsat (Producto 1)
  - 3.4. MODIS (Producto 2)
  - 3.5. Dynamic World y máscaras (Producto 4)
- **4.** AOI y jerarquía de máscaras
  - 4.1. AOI_fijo
  - 4.2. Cuatro máscaras anidadas
  - 4.3. Delimitación operativa (pasos)
  - 4.4. Justificación de la referencia de bosque estable
  - 4.4bis. El bosque de referencia se deriva del MapBiomas de cada año
  - 4.5. Referencia natural en ciudades de valle seco (Jaén, Bagua Grande)
- **5.** Cálculo de SUHI (Producto 6)
  - 5.1. Jerarquía del reporte: un estimador, varias diagnósticas
  - 5.2. Consistencia de la referencia entre productos
  - 5.3. Métodos usados en investigaciones previas
- **6.** Índices derivados (Producto 7 y siguientes)
  - 6.1. UTFVI
  - 6.2. Índices biofísicos de la capa térmica
  - 6.3. Exposición térmica de superficie y población expuesta
  - 6.4. Índice de Vulnerabilidad al Calor (HVI) — protocolo NASA ARSET
  - 6.5. Enfriamiento del verde urbano
  - 6.6. Prioridad de implementación
- **7.** Control de calidad: cascada de filtros y descarte
  - 7.1. Nivel escena — cuándo una imagen NO entra a la colección
  - 7.2. Cribado físico por escena (día) — el control que el QA por píxel no da
  - 7.3. Nivel píxel — cuándo un píxel NO entra al compuesto
  - 7.4. Nivel compuesto anual — mínimos de muestra
  - 7.5. Nivel resultado final — cuándo un año NO se reporta
  - 7.6. Trazabilidad del reporte
  - 7.7. Composición temporal del compuesto anual: qué días y meses lo forman
  - 7.8. Hora de adquisición: los cinco sensores, en hora de Perú
  - 7.9. Corrección por altitud de los umbrales físicos (noche)
  - 7.10. Cuántos años válidos hace falta, y a qué análisis alcanza cada ciudad
- **8.** La unidad de análisis
  - 8.1. Los tres ejes de la unidad, y a cuál es sensible el estimador
  - 8.2. Las cuatro ventanas horarias (no «día» y «noche»)
  - 8.3. El año, réplica interna y no unidad de reporte
  - 8.4. La unidad de análisis de cada serie, y por qué no hay una sola
  - 8.5. El margen de mejora por diseño está agotado
  - 8.6. Procedimiento para definir la unidad de un sensor nuevo
  - 8.7. Reglas de comparación entre series
  - 8.8. El escalón instrumental de 2013: qué series lo absorben y cuáles no
  - 8.9. Síntesis multisensor: qué aporta cada uno y qué se obtiene en conjunto
- **9.** Máscaras del periodo histórico (1985–2015) — MapBiomas Perú
  - 9.1. REQUISITO — DOS análisis separados por fuente de máscara
  - 9.2. Categorización MapBiomas: clases usadas, valor en el ráster y papel
  - 9.3. Numerador del SUHI = impermeable_t (NO urbano_t rellena)
  - 9.4. Verificación del numerador en la serie almacenada (obligatoria)
- **10.** SUHI diurna y nocturna con todos los satélites disponibles
  - 10.1. MODIS día/noche (serie interanual)
  - 10.2. VIIRS día/noche (corroboración independiente)
  - 10.3. ECOSTRESS nocturno fino (70 m, 2018+)
  - 10.4. ASTER nocturno fino histórico (90 m, 2000+)
  - 10.5. Reglas transversales de la fase nocturna
  - 10.6. Cuadro de consistencia multisensor (Iquitos)
  - 10.7. Dónde la SUHI nocturna es robusta y dónde no (15 ciudades)
  - 10.8. Downscaling MODIS→100 m — probado y descartado
  - 10.9. Fase DIURNA de ECOSTRESS y ASTER — inventario
  - 10.10. Número de observaciones — declaración obligatoria
  - 10.11. Sentinel-3 SLSTR — la serie que cubre lo que Terra se lleva
- **11.** Contextualización climática y meteorológica
  - 11.1. Eventos climáticos / naturales
  - 11.2. Contexto meteorológico de las escenas — planteamiento y fuentes
  - 11.3. Extracción, agregación y contraste estadístico
  - 11.4. Resultados: qué explica las caídas de la SUHI
- **12.** Drivers del SUHI: qué lo explica, qué lo causa
  - 12.1. Drivers del SUHI (build_drivers.py)
  - 12.2. Drivers de cobertura: qué cambios del territorio acompañan al SUHI
  - 12.3. Trazabilidad: el sello de procedencia
  - 12.4. Por qué sube o baja el SUHI: descomposición en sus dos términos
  - 12.5. Cuánto desplaza a cada año la composición mensual de sus escenas
  - 12.6. Cómo explicar que un año sea mayor o menor que el anterior
  - 12.7. Cuántas observaciones harían falta para leer un año concreto
  - 12.8. El cambio a escala decenal: verlo y explicarlo
- **13.** Descarga de productos (sin Google Drive)
- **14.** Consideraciones amazónicas adicionales
- **15.** Alcance: productos generados y exclusiones
- **16.** Caso piloto: Iquitos
- **17.** Referencias

---

## 1. Contexto, definición y objetivos

### 1.1. El vacío de conocimiento amazónico

Las ciudades amazónicas son un punto ciego de la literatura internacional sobre
SUHI. La revisión sistemática de trópicos de Lefevre et al. (2025; 156 estudios
PRISMA, 2000–2024) reporta un fuerte sesgo hacia el Norte Global y Asia, con las
ciudades tropicales medianas notablemente subrepresentadas pese a su
vulnerabilidad demográfica. Para la Amazonía peruana la evidencia peer-reviewed
se limita esencialmente a Ángeles Suazo et al. (2019) en Iquitos, con productos
MODIS de 0,05° (~5,5 km) que probablemente subestiman la intensidad real;
Pucallpa, Tarapoto, Puerto Maldonado, Moyobamba, Yurimaguas y el resto del
sistema urbano regional no han sido caracterizados de forma sistemática. La
evidencia de ciudades amazónicas consolidadas (Manaus ~3–4,2 °C; Belém hasta
~10 °C frente al bosque) sugiere contrastes extremos.

### 1.2. Definición rectora de SUHI

Siguiendo a Voogt y Oke (2003) y su operacionalización en NASA ARSET (2022), la
SUHI es la **diferencia de temperatura radiativa de superficie entre superficies
impermeables/construidas y superficies naturales de referencia**. La variable
observada es la temperatura superficial del suelo (LST); el contraste no es
"ciudad administrativa versus todo lo rural", sino "superficie impermeable
versus superficie natural estable". Esta metodología adopta una referencia
natural estricta: **bosque amazónico estable no inundable** (§4.4), por
representar el estado biofísico regional menos transformado y térmicamente
estable. Imhoff et al. (2010) mostraron que la magnitud de la SUHI depende
conjuntamente de la fracción impermeable y del bioma circundante: el entorno de
bosque maximiza el contraste urbano-natural, condición central en la Amazonía.

Drivers diurnos y nocturnos difieren: de día dominan el albedo reducido y el
déficit de evapotranspiración; de noche, la liberación lenta del calor
almacenado en los materiales urbanos. Por ello el análisis separa siempre las
fases, que este protocolo define como **cuatro ventanas horarias** y no como un
binario día/noche, porque los cinco sensores observan a horas muy distintas
(§8.2).

La literatura documenta además que la intensidad SUHI estimada **depende
fuertemente del método de cálculo** (Schwarz et al. 2011; Yao et al. 2018; Zhou
et al. 2019: los métodos pueden diferir por un factor de dos e incluso invertir
el signo). Esta metodología responde **fijando y justificando la decisión más
influyente —la referencia no urbana (§4.4)— y declarando explícitamente las
demás**: numerador urbano, estadístico, sensor y fase. Se reporta un
**estimador principal** (Método A sobre `impermeable_t` contra `bosque_ref`)
acompañado de su incertidumbre propia —dispersión interanual, número de escenas
y sensibilidad del umbral de máscara—, junto con métricas **diagnósticas**
(panel espacial fijo, contraste extremo P95, desglose por cobertura). Las
diagnósticas **no se promedian ni se presentan como intervalo de incertidumbre
del estimador principal**: miden cantidades distintas y se interpretan por
separado (§5). Nunca se reporta un valor único sin declarar de qué combinación
numerador/referencia/estadístico/sensor proviene.

### 1.3. Objetivos

1. Cuantificar la SUHI diurna y nocturna, anual e interanual de largo plazo
   (hasta cuatro décadas donde el registro satelital lo permita) en ciudades
   amazónicas peruanas mediante productos satelitales multisensor armonizados.
2. Mapear la distribución espacial intraurbana de la LST en ambas fases:
   día a 30 m (Landsat) y 1 km (MODIS/VIIRS); noche a 70–90 m
   (ECOSTRESS/ASTER) y 1 km (MODIS/VIIRS).
3. Identificar las coberturas del suelo asociadas a máximos térmicos mediante
   Dynamic World (Brown et al. 2022) a 10 m.
4. Clasificar la degradación ecológica con el índice UTFVI y su esquema de seis
   categorías (§6).
5. **Identificar qué variables explican que el SUHI y la LST suban o bajen**,
   distinguiendo los **dos términos** de los que el SUHI es la diferencia: la LST
   de la superficie impermeable y la LST del bosque de referencia. Un SUHI que
   sube puede significar que la ciudad se calienta *o* que el bosque se enfría, y
   son diagnósticos opuestos con respuestas de política opuestas, así que se
   analizan por separado (§12.4). Para cada término se contrastan dos familias de
   variables: las del **territorio** —pérdida de bosque, conversión de cobertura,
   expansión impermeable, reparto de coberturas (§12.2, §12.3)— y las
   **atmosféricas y de medida** —temperatura y humedad del aire, radiación
   recibida, nubosidad, agua precipitable (§11.2, §12.4)—. El objetivo es de
   **atribución estadística, no causal**: establecer qué variable presenta la
   asociación más fuerte con la variación interanual, separando la transformación
   urbana de la variabilidad térmica del entorno natural y del error de la propia
   medida (§12.1).
6. Generar productos replicables y auditables, con trazabilidad completa de
   escenas y criterios de calidad explícitos (§7).

## 2. Universo de ciudades y criterios de selección

El universo de "ciudades amazónicas" se define mediante criterios técnicos
explícitos, no discrecionales:

- **C1 — Dominio amazónico (obligatorio):** el punto del centro poblado cae
  dentro del polígono de la **región natural Selva** del mapa oficial de
  Regiones Naturales del Perú (Costa / Sierra / Selva), capa `peru_regiones_`
  (campo `REG_DESC`, atributo REG0305, últ. mod. 10-03-05), descargada de
  **GEOPERÚ**, Plataforma Nacional de Datos Georreferenciados (PCM–SGTD, IDE
  PERÚ). Superficie del polígono: 779 514 km². La región natural Selva es, en
  esa cartografía, la **unión de Selva Alta y Selva Baja**: no vienen como
  polígonos separados.

  *Es un criterio de polígono, no de altitud.* Las versiones anteriores de este
  documento fijaban bandas de <400 m y 400–1000 m sin declarar sobre qué
  superficie se medía la cota (casco urbano, mediana del AOI o bosque de
  referencia). Medida sobre el AOI, La Merced da 1 464 m: incumplía su propio
  criterio mientras se contaba entre las doce amazónicas. Un polígono oficial
  no tiene esa ambigüedad y es reproducible por un tercero con una sola
  intersección espacial.

  La **subregión Selva Alta / Selva Baja** se sigue reportando como atributo
  descriptivo y se resuelve con la cota de 400 m de Pulgar Vidal aplicada a la
  **elevación mediana del AOI** que calcula el propio pipeline. No se toma de
  la ecorregión del MINAM porque esa cartografía mapea como *Bosque Tropical
  Amazónico* los fondos de valle del Alto Mayo y del Huallaga, que están entre
  500 y 950 m: por ese camino Moyobamba (948 m), Rioja (836 m), Nueva Cajamarca
  (855 m), Satipo (956 m) y Tocache (532 m) saldrían etiquetadas como Selva
  Baja, que es físicamente insostenible.

  Dos capas acompañan al criterio como **comprobación**, sin intervenir en él:
  las *Ecorregiones del Perú* del MINAM (`TEM_BIOLO_ECORREGIONES_FINAL`, base
  de Brack 1976, 1986) y la *Propuesta Técnica de Límites Amazónicos* de la
  DGOT-MINAM. Las dos cartografías oficiales **no coinciden en el piedemonte**:
  de los 2 886 centros poblados del país categorizados como ciudad, villa o
  pueblo, 821 caen en ecorregión amazónica del MINAM y 471 en la región natural
  Selva, con 456 en común; la diferencia son 353 puntos que el MINAM llama
  *Selva Alta (Yungas)* y las regiones naturales llaman Sierra. **Este
  protocolo usa la región natural Selva** y lo declara explícitamente.

  La condición de "ciudad o pueblo" tampoco la fija un umbral inventado aquí:
  es la **categoría oficial del IGN** (`CAT_POBLAD` ∈ {CIUDAD, VILLA, PUEBLO})
  en la capa `CCPP_IGN100K` a 1:100 000, 136 587 centros poblados.

  El criterio está **ejecutado sobre el padrón nacional completo** en
  `build_universo_selva.py`; el universo resultante, el mapa interactivo con la
  ficha C1–C6 de cada centro poblado y las fuentes están en
  `<data>/universo_selva/` (ver `<data>/LEEME.md`).
- **C2 — Consolidación urbana (obligatorio):** mancha contigua de superficies
  impermeables/construidas **≥ 1 km²**. El valor se deriva de la resolución del
  sensor térmico: una mancha compacta de lado *L* píxeles conserva (L−2)²
  píxeles interiores no contaminados por mezcla espectral, y exigir que al
  menos la mitad del área sea interior puro obliga a L ≥ 7. A los 100 m nativos
  del térmico Landsat eso son **0,49 km²**, así que el umbral de 1 km² lleva un
  factor 2 de margen. **A 1 km de MODIS/VIIRS el mismo cálculo da 49 km², que
  ninguna ciudad amazónica peruana alcanza** (§4.2 de
  `JUSTIFICACION_CRITERIOS.md`): los productos SUHI de 1 km de este protocolo
  están diluidos por píxeles mixtos y deben presentarse con esa advertencia.
- **C3 — Umbral poblacional (obligatorio):** **≥ 10 001 habitantes**, medidos
  **sobre la aglomeración urbana contigua que delimita C2**, no sobre el centro
  poblado suelto. Esto último importa: Iquitos como centro poblado son 144 463
  habitantes, pero la ciudad incluye Punchana y San Juan de Miraflores, que el
  censo lista aparte; Pucallpa va con Puerto Callao; y Tocache, con 15 752,
  suspendería un umbral de 20 000 pese a ser una de las ciudades del estudio.

  **El valor está anclado en dos criterios independientes que coinciden.**

  *Funcional.* 10 001 es el límite inferior del **rango 7.º, «Ciudad Menor
  Principal», del Sistema Nacional de Centros Poblados** (SINCEP,
  D.S. 022-2016-VIVIENDA art. 9), y es **el rango más bajo al que el RATDUS
  sigue asignando la función de centro dinamizador** (art. 10, cuadro 01). Del
  rango 8.º hacia abajo el reglamento los degrada a «centro secundario que
  desempeña funciones de servicios de apoyo a la producción localizada y
  funciones complementarias a los centros poblados del distrito»: dejan de ser
  nodos urbanos autónomos. El estudio cubre, por tanto, **las ciudades que el
  Estado peruano reconoce como centros dinamizadores de su red urbana**.

  *Físico.* La relación alométrica medida sobre 161 aglomeraciones de este
  universo, log₁₀(mancha km²) = −3,682 + 0,935·log₁₀(población) con r = 0,939,
  dice que a 10 000 habitantes la mancha mediana es 1,15 km² y el 90 % de las
  ciudades supera 0,64 km², por encima del mínimo de 0,49 km² que exige el
  térmico Landsat (ver C2). A 5 000 habitantes ese percentil cae a 0,33 km² y
  **no** lo alcanza. La frontera física está también en 10 000.

  *Lo que no se puede afirmar.* El Reglamento de Demarcación
  (D.S. 019-2003-PCM, art. 9) define «ciudad» desde 5 001 habitantes, y el
  RATDUS asigna el Plan de Desarrollo Urbano desde 5 000: **ninguno de los dos
  justifica 10 000 ni 20 000**. Y **no existe fuente sanitaria** que fije un
  umbral de relevancia poblacional frente al calor; versiones anteriores de
  este documento lo insinuaban y se ha retirado.

  La fuente de población es el **Censo 2017** del INEI mientras el INEI publica
  el **Censo 2025** por ciudad. La jerarquía de tamaños se reporta con los
  **rangos del SINCEP**, no con los niveles N1–N3 de versiones anteriores, que
  juntaban dos rangos oficiales sin motivo.

  La fuente oficial es el **Censo Nacional 2025** del INEI (Censos Nacionales
  XIII de Población y VIII de Vivienda, ejecutados ago–oct 2025; resultados en
  <https://censos2025.inei.gob.pe/>). Mientras el INEI publica los resultados
  por ciudad/aglomeración urbana (los primeros resultados, may-2026, son
  nacionales y departamentales: 34 157 732 hab., crecimiento medio
  +1,11 %/año desde 2017), se usan provisionalmente las cifras del Censo 2017.
  Niveles jerárquicos: N1 metrópolis regionales (≥ 250 000), N2 intermedias
  (50 000–250 000), N3 menores (20 000–50 000). Los niveles deben re-verificarse
  con el dato 2025 antes del reporte final; un cambio de nivel solo reordena la
  prioridad de ejecución, no altera el cálculo del SUHI.
- **C4 — Viabilidad del registro satelital (clasificatorio):** **≥ 5 escenas
  Landsat útiles/año** para entrar; **≥ 10 para tratamiento temporal completo**.
  Los dos valores se derivan del sesgo de muestreo estacional ya medido en el
  proyecto sobre 488 pares ciudad-año: con 3–4 escenas el percentil 90 del
  sesgo del SUHI anual es 0,75 °C (dos tercios del ruido interanual de
  1,16 °C), con 5–6 baja a 0,58 °C (la mitad del ruido) y **la curva se aplana
  en 10–14 escenas** (0,39 °C), sin mejorar ya hasta las 25.
- **C5 — Disponibilidad mínima de datos térmicos (exclusión técnica):**
  **≥ 10 años con SUHI calculado**, de modo que el nivel multianual tenga error
  estándar ≤ 1,16/√10 ≈ 0,37 °C. Si tras el QA una ciudad no los alcanza, se
  registra como "no procesable por datos insuficientes" y no se calcula SUHI.
  **Las tendencias por ciudad quedan fuera de lo que C5 puede garantizar:** el
  ruido interanual medido exige una mediana de 48 años para que la pendiente de
  una ciudad sea detectable, y la serie disponible es de 41 (1985–2025). El
  protocolo declara el nivel multianual y el cambio por bloques de décadas, no
  tendencias anuales por ciudad.
- **C6 — Prioridad por vulnerabilidad (ordenamiento):** densidad poblacional,
  crecimiento de la mancha urbana y exposición al calor ordenan el cronograma.

**De dónde sale cada umbral.** Los valores de C2 a C5 están derivados de
cantidades medidas sobre los propios datos del proyecto, no heredados: el
razonamiento completo, con las tablas y la bibliografía, está en
[`JUSTIFICACION_CRITERIOS.md`](JUSTIFICACION_CRITERIOS.md) y se reproduce con
`analisis_umbrales_criterios.py`. La única elección libre es la tolerancia, y
también está medida: **σ_interanual = 1,16 °C**, el ruido interanual del SUHI
Landsat de las 15 ciudades.

### 2.1 Dónde se mide cada criterio

No todos los criterios se pueden evaluar sobre el padrón nacional, y conviene
decirlo antes que después:

| Criterio | Se evalúa en | Fuente del dato |
|---|---|---|
| C1 | los **2 886** centros poblados del país que son ciudad, villa o pueblo | intersección con el polígono de GEOPERÚ |
| C2 | los **471** que cumplen C1 | GHS-BUILT-S 2020 a 100 m, componente conexa calculada en local |
| C3 | los **46** que cumplen C2 | Censo 2017 del INEI, sumado dentro de la mancha de C2 |
| C4 | los **39** que cumplen C3 | catálogo Landsat 5/7/8/9 en Earth Engine |
| C5 | solo las ciudades ya procesadas | `resumen_SUHI_multiciudad_v2.csv` |
| C6 | sobre el subconjunto que ya cumple C1–C3 | rango del SINCEP por población |

La cascada se ejecuta en ese orden con `build_cascada_criterios.py`, y cada
escalón se evalúa **solo sobre lo que pasó el anterior**: así C3 se mide sobre
la aglomeración que delimita C2, y C4 solo se consulta para lo que ya es una
ciudad. En lo que no llegó a evaluarse, los criterios figuran como **«sin
evaluar»**, que no es lo mismo que incumplir.

### 2.2 Universo resultante

De los 136 587 centros poblados del padrón del IGN, **2 886** son ciudad,
villa o pueblo. La cascada los reduce así:

| Escalón | Criterio | Entran | Pasan |
|---|---|---:|---:|
| C1 | región natural Selva | 2 886 | **471** |
| C2 | mancha contigua ≥ 1 km² | 471 | **46** |
| C3 | aglomeración ≥ 10 001 hab. | 46 | **39** |
| C4 | ≥ 5 escenas Landsat/año | 39 | **39** |

Los 39 centros poblados son **31 aglomeraciones**, porque varias ciudades se
reparten en varios centros poblados contiguos (Iquitos + San Juan de Miraflores
+ Punchana; Pucallpa + Puerto Callao + San Pablo de Tushmo; Tarapoto + La Banda
+ Morales). **Ese es el universo procesable del estudio**, listado en
`<data>/cascada/cascada_criterios.csv`; el universo completo que cumple C1 está
en `<data>/universo_selva/universo_selva_ciudades_pueblos.csv`.

### 2.3 El universo procesable, y en qué estado está cada ciudad

Las 31 aglomeraciones (39 centros poblados) que cumplen C1–C4. **La tabla se
genera de los datos con `build_tabla_universo.py` y se actualiza sola**: C5 se
lee del estado real de los productos de cada ciudad y C6 se recalcula sobre lo
que falta, así que no hay que tocarla a mano cuando entra una ciudad nueva.

En **negrita** las que aún no están procesadas y las de **Selva Baja**, que es
el brazo corto del diseño (§2.5).

<!-- TABLA_UNIVERSO_INICIO -->
<!-- generado por build_tabla_universo.py el 2026-11-18 — no editar a mano -->

| # | Aglomeración | Depto. | Pob. 2017 | Mancha | Subregión | Esc./año | Rango SINCEP | C1 | C2 | C3 | C4 | **C5** | **C6** |
|--:|---|---|---:|---:|---|---:|---|:--:|:--:|:--:|:--:|:--:|--:|
| 1 | Iquitos + San Juan De Miraflores + Punchana | Loreto | 313 073 | 2 603 ha | **Selva Baja** | 10 | 2.º | ✓ | ✓ | ✓ | ✓ | ✓ cumple (29 años) | — |
| 2 | San Pablo De Tushmo + Pucallpa + Puerto Callao | Ucayali | 237 455 | 4 450 ha | **Selva Baja** | 14 | — | ✓ | ✓ | ✓ | ✓ | ✓ cumple (36 años) | — |
| 3 | Tarapoto + La Banda + Morales | San Martín | 142 024 | 1 409 ha | Selva Alta | 26 | 4.º | ✓ | ✓ | ✓ | ✓ | ✓ cumple (37 años) | — |
| 4 | Puerto Maldonado | Madre De Dios | 77 233 | 944 ha | **Selva Baja** | 17 | 4.º | ✓ | ✓ | ✓ | ✓ | ✓ cumple (40 años) | — |
| 5 | Yurimaguas | Loreto | 62 903 | 635 ha | **Selva Baja** | 13 | 5.º | ✓ | ✓ | ✓ | ✓ | ✓ cumple (34 años) | — |
| 6 | Moyobamba | San Martín | 50 075 | 557 ha | Selva Alta | 13 | 5.º | ✓ | ✓ | ✓ | ✓ | ✓ cumple (28 años) | — |
| 7 | Tingo María | Huanuco | 46 191 | 347 ha | Selva Alta | 27 | 5.º | ✓ | ✓ | ✓ | ✓ | ✓ cumple (39 años) | — |
| 8 | Nueva Cajamarca | San Martín | 25 812 | 285 ha | Selva Alta | 14 | 6.º | ✓ | ✓ | ✓ | ✓ | ✓ cumple (28 años) | — |
| 9 | La Merced | Junín | 24 629 | 244 ha | Selva Alta | 23 | — | ✓ | ✓ | ✓ | ✓ | ✓ cumple (41 años) | — |
| 10 | Satipo | Junín | 23 203 | 339 ha | Selva Alta | 19 | 6.º | ✓ | ✓ | ✓ | ✓ | ✓ cumple (38 años) | — |
| 11 | Rioja | San Martín | 22 104 | 248 ha | Selva Alta | 13 | 6.º | ✓ | ✓ | ✓ | ✓ | ✓ cumple (27 años) | — |
| 12 | Tocache Nuevo | San Martín | 15 752 | 270 ha | Selva Alta | 23 | — | ✓ | ✓ | ✓ | ✓ | ✓ cumple (38 años) | — |
| 13 | **Juanjui** | San Martín | 28 453 | 324 ha | **Selva Baja** | 16 | 6.º | ✓ | ✓ | ✓ | ✓ | ⏳ en proceso | 11.ª |
| 14 | **Requena** | Loreto | 22 875 | 162 ha | **Selva Baja** | 23 | 6.º | ✓ | ✓ | ✓ | ✓ | ⏳ en proceso | 1.ª |
| 15 | **Atalaya** | Ucayali | 12 946 | 231 ha | **Selva Baja** | 41 | 7.º | ✓ | ✓ | ✓ | ✓ | ⏳ en proceso | 2.ª |
| 16 | **A.H. Santa Rosa + Bajo Pichanaqui** | Junín | 41 743 | 460 ha | Selva Alta | 19 | — | ✓ | ✓ | ✓ | ✓ | · pendiente | 7.ª |
| 17 | **Quillabamba** | Cusco | 23 985 | 385 ha | Selva Alta | 39 | — | ✓ | ✓ | ✓ | ✓ | · pendiente | 3.ª |
| 18 | **San Ramon De Pangoa + San Martin De Pangoa** | Junín | 21 551 | 268 ha | Selva Alta | 19 | — | ✓ | ✓ | ✓ | ✓ | · pendiente | 8.ª |
| 19 | **San Ramon** | Junín | 20 033 | 193 ha | Selva Alta | 28 | 6.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 4.ª |
| 20 | **Nauta** | Loreto | 19 561 | 119 ha | **Selva Baja** | 10 | 6.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 18.ª |
| 21 | **Contamana** | Loreto | 17 429 | 148 ha | **Selva Baja** | 15 | 6.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 16.ª |
| 22 | **Aucayacu** | Huanuco | 16 929 | 236 ha | Selva Alta | 14 | 7.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 17.ª |
| 23 | **Aguaytía** | Ucayali | 15 587 | 108 ha | **Selva Baja** | 14 | 7.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 19.ª |
| 24 | **Mazamari** | Junín | 15 454 | 198 ha | Selva Alta | 19 | 6.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 9.ª |
| 25 | **Segunda Jerusalen-Azunguillo** | San Martín | 14 884 | 132 ha | Selva Alta | 13 | — | ✓ | ✓ | ✓ | ✓ | · pendiente | 13.ª |
| 26 | **Soritor** | San Martín | 14 310 | 241 ha | Selva Alta | 13 | 6.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 12.ª |
| 27 | **Bellavista** | San Martín | 12 117 | 216 ha | **Selva Baja** | 16 | 7.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 15.ª |
| 28 | **Pichari** | Cusco | 12 050 | 159 ha | Selva Alta | 21 | 8.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 10.ª |
| 29 | **Lamas** | San Martín | 11 165 | 156 ha | Selva Alta | 14 | 7.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 14.ª |
| 30 | **Villa Rica** | Pasco | 11 036 | 164 ha | Selva Alta | 40 | 7.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 6.ª |
| 31 | **Oxapampa** | Pasco | 10 887 | 260 ha | Selva Alta | 32 | 7.º | ✓ | ✓ | ✓ | ✓ | · pendiente | 5.ª |

**12 procesadas · 3 en proceso · 16 pendientes** de 31 aglomeraciones (39 centros poblados) que cumplen C1–C4.

C5 se lee del estado real de los productos. C6 es la prioridad de ejecución sobre lo que falta, con los pesos declarados en `build_tabla_universo.py`: registro en 1985–1994 (0,35), serie completa (0,25), tamaño (0,20) e independencia espacial (0,20), multiplicado por 1,5 en **Selva Baja**, que es donde existe el contraste ENSO del SUHI y donde el diseño está corto de casos.
<!-- TABLA_UNIVERSO_FIN -->

La población es la del **Censo 2017 sumada dentro de la mancha** (lo que
evalúa C3). El rango es el del **Anexo N.º 1 del RATDUS, SINCEP al año 2025**,
y entra como caracterización oficial, no como criterio; «—» significa que esa
ciudad no figura en el anexo, que solo lista centros dinamizadores. Pucallpa
no cruza automáticamente porque la cabecera de su aglomeración es San Pablo de
Tushmo, pero el RATDUS (art. 11.1) la nombra expresamente **Metrópoli
Regional**, cabecera del Macrosistema Centro, igual que a **Iquitos** en el
Macrosistema Norte.

**Las tres que no cumplen C1** —Jaén, Bagua Grande y Chachapoyas— se calculan
exactamente igual pero quedan fuera de esta tabla y del conjunto amazónico:
son **controles externos declarados aparte**, su bioma de referencia es
distinto y promediarlas daría una cifra sin significado físico. Bagua Grande y
Chachapoyas incumplen además C4.

La subregión es la cota de 400 m de Pulgar Vidal sobre la **elevación mediana
del AOI** de cada ciudad, que es la misma cifra que gobierna los umbrales
nocturnos corregidos por altitud (§7.9) y procede de `reporte_calidad.json`.

Las tres excluidas quedan fuera por C1 con distinta holgura: **Bagua Grande a
11,9 km** del borde de la Selva, **Chachapoyas a 2,8 km** y **Jaén a 1,3 km**.
Las dos últimas caen dentro de la franja de ±10 km en la que el veredicto
depende del trazo de una línea dibujada a 1:100 000, así que su exclusión
coincide con su física —Jaén es la SUHI más baja de las quince, 0,69 °C— pero
no es geométricamente robusta y debe declararse así. Bagua Grande y Chachapoyas
**incumplen además C4** por sí solas: su mediana es de 4 escenas Landsat útiles
al año y solo 11 de 39 años alcanzan el umbral de 5.

\* Jaén y Bagua Grande se asientan en bosque tropical estacionalmente seco: su
referencia natural no es homologable con el bosque húmedo (§4.4) y su SUHI no se
compara directamente sin análisis de sensibilidad. \** Referencia comparativa
andina, fuera del promedio amazónico. La cota es la **elevación mediana del
AOI** que calcula el propio pipeline y que gobierna los umbrales nocturnos
corregidos por altitud (§7.9): 2 444 m según `reporte_calidad.json`. Versiones anteriores de
este documento citaban ~2 335 m, cifra sin origen trazable en el proyecto. \*** Cifras provisionales de la
aglomeración urbana contigua del Censo 2017; deben reemplazarse por los
resultados por ciudad del **Censo Nacional 2025**
(<https://censos2025.inei.gob.pe/>) en cuanto el INEI los publique a ese nivel,
re-verificando los niveles N1–N3 (C2).

## 3. Arquitectura de procesamiento y fuentes de datos

### 3.1. Principio de diseño: GEE como motor de cómputo

Todo el cómputo científico se ejecuta **server-side en Google Earth Engine** y
solo salen a disco los productos ya procesados y recortados al `AOI_fijo`.
**No se descargan imágenes satelitales crudas.** Se descargan: LST, RGB, falso
color, índices, cobertura Dynamic World, máscaras, LST MODIS día/noche, anomalía
SUHI y UTFVI; más un reporte de trazabilidad y calidad.

Motivación: procesar escenas de ~185×180 km por ciudad y multidecadalmente en
local exigiría del orden de terabytes de disco y semanas de descarga; el cómputo
en la nube elimina ese almacenamiento, acelera la ejecución y mantiene un único
entorno reproducible (la cadena completa queda definida en código versionado
contra colecciones GEE identificadas por su ID y versión). El costo asumido es
la exclusión de los productos que dependen de librerías de aprendizaje
automático inexistentes en GEE, que se declaran fuera de alcance (§15).

### 3.2. Fuentes y su procesamiento en GEE

Se procesan todos los sensores operativos dentro del catálogo GEE:

| Sensor | Colección GEE | Procesamiento server-side | Escala descarga |
|---|---|---|---|
| Landsat 5/7/8/9 C2 L2 | `LANDSAT/L{T05,E07,C08,C09}/C02/T1_L2` | QA_PIXEL + ST_QA, escala LST, índices, RGB, mediana+p90+count anual | 30 m |
| MODIS Terra/Aqua | `MODIS/061/{MOD,MYD}11A1` | QC día/noche, escala 0.02 K, media anual día/noche + amplitud | 1 km |
| VIIRS Suomi-NPP | `NASA/VIIRS/002/VNP21A1{D,N}` | QC, banda LST_1KM, media anual día/noche | 1 km |
| Sentinel-2 SR | `COPERNICUS/S2_SR_HARMONIZED` | QA60+SCL+s2cloudless, mediana anual, NDVI | 10 m |
| Dynamic World | `GOOGLE/DYNAMICWORLD/V1` | mediana anual de 9 probabilidades + label; máscaras | 10 m |

Capas auxiliares: **MapBiomas Perú Colección 4** (máscaras históricas, §9),
**Sentinel-3 SLSTR L2 LST** (`SENTINEL3_SLSTR_L2_LST`, 1 km, 2016+), que **no
viene de GEE ni de LP DAAC** sino de **openEO sobre el Copernicus Data Space
Ecosystem** — es la tercera vía de acceso del protocolo y la única con
autenticación propia (§10.11);
**Copernicus DEM GLO-30** (banda altitudinal y pendiente de la referencia),
GHSL/OSM/INEI como validación de la huella urbana. Para el contexto
meteorológico de cada escena (§11.2) se añaden **ERA5-Land horario**
(`ECMWF/ERA5_LAND/HOURLY`, ~11 km), **ERA5 single levels horario**
(`ECMWF/ERA5/HOURLY`, ~28 km, columna atmosférica) y **CHIRPS v2.0 diario**
(`UCSB-CHG/CHIRPS/DAILY`, ~5.5 km).

**Sensores integrados fuera de GEE (ruta LP DAAC):** ECOSTRESS y ASTER carecen
de cobertura amazónica operativa en el catálogo GEE (la colección
`NASA/ECOSTRESS/L2T_LSTE/V2` solo ingiere mosaicos de Los Ángeles; AST_08 no
está en el catálogo estándar). Ese vacío es un artefacto del catálogo, **no**
falta de datos: vía LP DAAC (`earthaccess`, login Earthdata) existen p. ej.
1 887 escenas ECOSTRESS sobre Iquitos 2019–2025, de ellas **957 nocturnas**.
Ambos se descargan con `run_ecostress_lpdaac.py` / `run_aster_lpdaac.py` y se
procesan localmente con las mismas máscaras y reglas de esta metodología (§10);
son la única fuente térmica **fina nocturna** (70–90 m) y por eso su
integración es obligatoria, como excepción justificada al flujo 100 % GEE.

### 3.3. Landsat (Producto 1)

Cadena única para las cuatro misiones (registro térmico desde 1984 con L5 TM;
L7 ETM+ 1999–2024, con SLC-off desde 2003; L8 2013–; L9 2021–), con bits de
QA_PIXEL parametrizados por sensor: nube dilatada (bit 1), nube (3) y sombra (4)
en todas las misiones; cirros (bit 2) solo en L8/9 (el bit no es aplicable en
TM/ETM+). Filtro de incertidumbre térmica `ST_QA·0.01 < 5 K` (criterio
estándar). LST = `ST·0.00341802 + 149.0 − 273.15` (°C), válida en (−5, 70).
Selección de escenas por intersección espacial (`filterBounds` sobre el AOI, sin
codificar path/row: en la franja ecuatorial una ciudad puede caer en el solape
de dos órbitas) y umbral laxo de escena `CLOUD_COVER < 40 %` — el control de
calidad efectivo es por píxel y por cobertura sobre las máscaras (§7), porque el
CLOUD_COVER de una escena de 185×185 km es un proxy pobre de la nubosidad sobre
la ciudad. Índices espectrales con la equivalencia por misión (TM/ETM+ vs OLI:
p. ej. NDVI = (B4−B3)/(B4+B3) en L5/7 y (B5−B4)/(B5+B4) en L8/9). Composición:
**mediana anual** + percentil 90 + banda `count` de observaciones válidas.

### 3.4. MODIS (Producto 2)

MOD11A1/MYD11A1 v6.1 (Terra ~10:30/22:30, Aqua ~13:30/01:30, con deriva orbital
desde 2022). QC diurno: bits 0–1 = 00 (buena calidad) y bits 6–7 ≤ 01 (error
LST ≤ 2 K); QC nocturno relajado a bits 0–1 ≤ 01 (§10). Escala 0,02 K. Día y
noche por separado, Terra+Aqua promediados, compuestos anuales + amplitud
térmica diaria. AOI ampliado a buffer de 20 km (a 1 km de píxel, un anillo de
10 km aporta pocos píxeles de referencia).

### 3.5. Dynamic World y máscaras (Producto 4)

Compuesto anual: mediana temporal de las 9 bandas de probabilidad +
`label_median` por argmax (más estable que la clasificación instantánea). Las
máscaras se construyen en GEE con los umbrales siguientes, cuyo estado
de validación se declara en cada caso:

Las nueve bandas de Dynamic World son **probabilidades de pertenencia a cada
clase** (0–1) para cada píxel, no coberturas fraccionales. Por tanto un corte como
`BUILT > 0.3` selecciona los píxeles con **más de un 30 % de probabilidad de ser
superficie construida**, y `TREES > 0.7` retiene solo aquellos cuya probabilidad
de ser arbolado supera el **70 %**. Subir el corte gana especificidad y pierde
exhaustividad; bajarlo, al revés.

- `urbano_t`: `BUILT > 0.3`. Se adopta un corte **permisivo** porque en el
  periurbano amazónico la vivienda se mezcla con el dosel dentro del mismo píxel
  de 10 m, de modo que el reparto de probabilidad entre `built` y `trees` deja el
  borde de la ciudad por debajo de un corte estricto de 0.5 y la mancha urbana se
  amputa.

**Análisis de sensibilidad del umbral (`run_sensibilidad_built.py`) — el resultado
obliga a cambiar cómo se declara este parámetro.** Versiones anteriores de este
documento describían el 0.3 como "calibrado" y remitían su validación a un
`manifest_delimitacion.json` que **no existe en el repositorio**. Ejecutado el
análisis con el mismo diseño de §4.5 —variar solo el umbral, misma referencia de
bosque, misma LST— sobre las **15 ciudades** (año 2020):

SUHI (°C) resultante por umbral, y variación del área impermeable entre el corte
más permisivo y el más estricto:

| Ciudad | 0.2 | **0.3** (adoptado) | 0.4 | 0.5 | Rango | Δ área 0.2→0.5 |
|---|---:|---:|---:|---:|---:|---:|
| Jaén | **−0.26** | **+0.48** | +1.05 | −45 % |
| La Merced | +5.06 | +5.79 | +6.42 | −38 % |
| Iquitos | +7.99 | +8.66 | +9.18 | −25 % |
| Bagua Grande | **−0.20** | **+0.55** | +1.03 | −45 % |
| Yurimaguas | +6.01 | +6.60 | +7.03 | −32 % |
| Satipo | +4.04 | +4.40 | +4.69 | −42 % |
| Puerto Maldonado | +7.66 | +8.02 | +8.31 | −28 % |
| Pucallpa | +7.66 | +8.01 | +8.30 | −22 % |
| Tingo María | +3.57 | +3.88 | +4.12 | −38 % |
| Tarapoto | +3.81 | +4.06 | +4.27 | −38 % |
| Moyobamba | +4.21 | +4.51 | +4.70 | −38 % |
| Tocache | +3.61 | +3.86 | +4.07 | −36 % |
| Rioja | +4.37 | +4.62 | +4.82 | −34 % |
| Nueva Cajamarca | +4.36 | +4.55 | +4.69 | −38 % |
| Chachapoyas | +5.36 | +5.52 | +5.65 | −43 % |

**El umbral es SENSIBLE, no estable: solo 2 de 15 ciudades** quedan por debajo
del disparador de 0.5 °C que §4.5 usa como criterio de estabilidad. El rango
mediano es **0.91 °C** y llega a **1.89 °C** en Jaén. El área impermeable cambia
entre **−22 % y −45 %** según el corte. El comportamiento es **monótono en las 15
ciudades**, así que es un efecto sistemático y no ruido: subir el corte retiene
solo el núcleo densamente construido, que es más caliente, y descarta el borde
mezclado con dosel — exactamente el borde que motivaba adoptar 0.3.

**Y en los valles secos cambia el signo, no solo la magnitud.** En Jaén el SUHI va
de **−0.26 °C** (corte 0.2) a **+1.63 °C** (corte 0.5); en Bagua Grande, de −0.20
a +1.40. Es decir: en esas dos ciudades **la elección del umbral decide si la
ciudad aparece más caliente o más fría que su entorno natural**. La conclusión de
§4.5 —que allí la SUHI real ronda cero— se sostiene precisamente porque el
contraste es tan pequeño que cae dentro de la incertidumbre de la definición; lo
que **no** puede afirmarse es el signo con un umbral concreto. Esto es coherente
con la física de §4.5 (vegetación natural que evapotranspira poco y se calienta
casi como el pavimento) y con la firma térmica de §9.2, donde el matorral seco y
el bosque seco son térmicamente indistinguibles de lo construido.

Consecuencias que se adoptan:

1. El 0.3 es un **criterio adoptado con justificación física**, no un umbral
   calibrado contra verdad-terreno. Mientras no exista esa calibración —que
   exigiría una referencia independiente de superficie impermeable— no debe
   describirse como calibrado.
2. El rango entre umbrales se reporta como **incertidumbre de la definición**,
   igual que en §4.5: p. ej. Iquitos = +8.66 °C con rango definicional +7.99 a
   +9.74. La tabla de arriba es la fuente de ese rango para cada ciudad
   (`sensibilidad_built_umbral.csv`).
5. En **Jaén y Bagua Grande no se afirma el signo** de la SUHI a partir de un
   umbral concreto: se reporta que el contraste es indistinguible de cero dentro
   de la incertidumbre de la definición.
3. La comparación **entre ciudades y entre años sigue siendo válida**, porque el
   umbral es el mismo en todas; lo que no es directamente comparable es la
   magnitud absoluta frente a estudios que usen otra definición de impermeable.
4. Las tendencias son las menos afectadas: al ser el corte constante en toda la
   serie, un sesgo de nivel no genera pendiente. El estimador de **panel**
   (píxeles fijos, §4.2) es además inmune por construcción.

*Alcance:* el barrido es del año 2020 en las 15 ciudades, sobre la máscara antes
de excluir el anillo de transición de 500 m (§4.3, Paso 6), igual que la tabla de
§4.5. Reproducible con `run_sensibilidad_built.py --todas` (~4,5 min por ciudad);
salida en `sensibilidad_built_umbral.csv`.
- `urbano_max`: unión temporal de `urbano_t` del periodo.
- `bosque_ref_fijo`: `TREES > 0.7` ∧ `FLOODED < 0.1` ∧ (sin agua/cultivo/suelo/
  built) ∧ fuera del anillo de transición de 500 m ∧ banda altitudinal ±150 m
  respecto de la mediana urbana ∧ pendiente < 15° (Copernicus DEM GLO-30). Se
  compila sobre un **compuesto DW multianual de estación seca** (Iquitos/Loreto:
  jun–sep), donde la clasificación es más limpia y estable; esto solo define qué
  píxeles son bosque de referencia, **no** el periodo de la LST (anual).

El `AOI_fijo` se toma de los GeoPackage por ciudad ya validados
(`aoi_fijo.gpkg`); la clasificación urbano/bosque se ejecuta en la nube para
mantener el flujo íntegramente en GEE.

## 4. AOI y jerarquía de máscaras

### 4.1. AOI_fijo

Para cada ciudad se define un área de interés **fija para todo el periodo**: el
envolvente de la máxima extensión urbana del periodo más un buffer natural de
10 km (20 km para MODIS), que garantiza la captura de bosque de referencia. El
AOI **no cambia por año**: un AOI dinámico mezclaría cambios térmicos reales con
cambios de extensión espacial. Salida raster en el EPSG UTM local de cada ciudad.

### 4.2. Cuatro máscaras anidadas

La intensidad SUHI depende fuertemente de cómo se delimita el dominio urbano y
la referencia natural (Schwarz et al. 2011; Yao et al. 2018; Chakraborty y Lee
2019). Se usan **cuatro máscaras anidadas**, todas en UTM local, con roles
distintos que NO deben intercambiarse:

| Máscara | Definición | Rol en el SUHI |
|---|---|---|
| **`impermeable_t`** | superficie impermeable/construida del año *t* (`BUILT>0.3`), con **solo apertura morfológica** (quita speckle), **SIN rellenar huecos** | **Numerador PRINCIPAL** (SUHI_expansion, Método A/C). Excluye agua por construcción. |
| **`urbano_t`** | polígono urbano funcional continuo, **con huecos rellenos** (parques, patios, cochas, vegetación interna) | **Dominio/envolvente**; NO se usa como numerador del SUHI. Sus coberturas internas se reportan aparte (Método D). |
| **`urbano_max`** | **unión temporal** de los `urbano_t` (o de `impermeable_t`) del periodo, panel fijo | **Panel espacial fijo** (SUHI_panel). Ver uso obligatorio abajo. |
| **`bosque_ref_anual`** | bosque de MapBiomas C4 **del año t** (clases 3 y 6) dentro del dominio geométrico fijo: fuera del anillo de transición de 500 m, banda altitudinal ±150 m respecto de la mediana urbana y pendiente <15° | **Referencia natural** (denominador de todos los métodos) desde el 2026-12-01. Ver §4.4bis. |
| **`bosque_ref_fijo`** | superficie natural estable derivada de un compuesto de Dynamic World 2016-2025: `TREES>0.7 ∧ FLOODED<0.1`, sin agua/cultivo/suelo/minería, mismas restricciones geométricas | **Retirada.** Fue el denominador hasta el 2026-11-30 y queda como histórico del proyecto: su supuesto de bosque invariante se midió y es falso (§4.4bis). |

**Regla topológica de no-huecos:** `urbano_t` y `urbano_max` son polígonos
cerrados sin anillos interiores. Los huecos de clasificación se rellenan siempre
en la geometría urbana funcional; si el hueco es una cobertura real (parque,
agua urbana, aeropuerto), se conserva como clase interna pero no perfora el
polígono. La exclusión del cálculo SUHI se hace por máscara de clase, no por
agujeros en la geometría.

**Regla de oro:** *la intensidad SUHI principal se calcula sobre `impermeable_t`
frente a `bosque_ref_fijo`*. Medir el SUHI sobre el polígono relleno
(`urbano_t`/`urbano_max`) **subestima** el contraste (~0.5 °C a 30 m; **hasta
~1.7 °C a 10 m**, verificado en Iquitos 2020: +8.46 °C sobre impermeable vs
+6.77 °C sobre urbano_max relleno), porque incorpora píxeles interiores de
vegetación/agua más fríos. El agua se excluye **siempre** (el Método C lo exige
explícitamente). El polígono urbano no se diseña para maximizar la SUHI: se
diseña para representar la región urbana funcional; el numerador físico es la
superficie impermeable.

**Por qué `urbano_max` es imprescindible aunque no sea el numerador:** es un
**panel de píxeles fijo** y por eso cumple funciones que `impermeable_t` no
puede:

1. **Tendencias multidecadales.** En la serie 1985–2025 la extensión impermeable
   anual tiene error de clasificación variable (sobre todo pre-2015, sin
   validación óptica fina). El panel **cancela el error de extensión anual**
   porque es el mismo conjunto de píxeles todos los años → la tendencia del
   SUHI_panel es más robusta que la del SUHI_expansion. Para tendencias se
   **privilegia el panel**.
2. **Puente entre fuentes de máscara.** Es el único estimador comparable a lo
   largo de TODA la serie entre MapBiomas (1985–2025) y Dynamic World
   (2016–2025): un conjunto fijo de píxeles es inmune al salto de definición de
   «urbano» entre fuentes (§9.1). Sin él, unir las dos series crearía un salto
   artificial en 2015→2016.
3. **Diagnóstico de sensibilidad.** Reportar SUHI_expansion y SUHI_panel juntos
   caracteriza la sensibilidad del resultado a la definición del dominio urbano,
   requisito de esta metodología (nunca reportar un valor único).

**Resumen operativo:** estado térmico anual y SUHI fino → `impermeable_t`
(expansion); tendencias y comparación MapBiomas↔DW → `urbano_max` (panel). Se
reportan ambos siempre. Para productos **climatológicos multianuales** (noche
ECOSTRESS/ASTER, §10) el numerador es el **panel impermeable** = unión de los
`impermeable_<año>` del periodo (no la envolvente rellena).

### 4.3. Delimitación operativa (pasos)

1. **Semilla espacial:** centroide urbano INEI/GHSL; el polígono administrativo
   solo ubica la aglomeración, nunca define la SUHI.
2. **Probabilidad impermeable:** capa anual `BUILT` de Dynamic World (o clase
   urbana MapBiomas en el histórico), con GHSL/OSM/INEI y validación visual como
   apoyo; el umbral se calibra por ciudad (techos de palma, sombra de dosel y
   calles sin pavimentar reducen la separabilidad espectral).
3. **Máscara impermeable anual (`impermeable_t`):** binarización + reglas
   topológicas (excluir agua/riberas/minería, remover componentes menores al
   área mínima cartografiable, apertura morfológica). Sin rellenar huecos.
4. **Polígono urbano funcional (`urbano_t`):** relleno de todos los huecos
   internos; las coberturas internas se conservan como clases aparte.
5. **`urbano_max` y `AOI_fijo`:** unión temporal + envolvente con buffer
   natural; si hay grandes ríos o relieve fuerte, el AOI se ajusta como polígono
   y queda registrado en el GeoPackage `aoi_fijo.gpkg` de la ciudad, que es la
   fuente única del AOI para todo el pipeline.
6. **Dominio natural candidato:** dentro del anillo de referencia, excluyendo
   `urbano_max`, un buffer de transición de 500 m–1 km, agua permanente, riberas
   mixtas, zonas inundables, agricultura, pastos, minería, deforestación
   reciente y pendientes/elevaciones no comparables.
7. **`bosque_ref_fijo`:** bosque estable no inundable dentro del candidato
   (§4.4). Si el área válida es < 3× el área urbana o < 500 píxeles válidos, se
   amplía el buffer con la misma fisiografía; si aun así no alcanza, bandera de
   *referencia rural débil* y reporte de sensibilidad.
8. **Control de calidad de polígonos:** lámina de validación por ciudad
   (máscaras sobre imagen óptica reciente) y manifiesto con umbrales,
   operaciones morfológicas y áreas finales.

### 4.4. Justificación de la referencia de bosque estable

La SUHI mide la anomalía térmica atribuible al reemplazo de superficies
naturales por impermeables; la línea base debe ser el estado biofísico regional
menos transformado y térmicamente estable. El bosque amazónico estable tiene
alta evapotranspiración, rugosidad, almacenamiento de humedad y continuidad de
dosel: funciona como referencia del balance energético natural. **No** se usan
como referencia agricultura, pastos, suelos desnudos antrópicos ni periurbano
arbolado: cambian con ciclos de cultivo/quema/humedad, pueden calentarse más que
la ciudad, o ya incorporan techos y compactación; incluirlos sesgaría la SUHI en
cualquier dirección según la estación. Esas coberturas se reportan por separado
(Método D) como diagnósticos térmicos, no como línea base.

Los cortes `TREES > 0.7` y `FLOODED < 0.1` se fijan altos para privilegiar
especificidad sobre exhaustividad (retener solo dosel cerrado no inundable
inequívoco). Al fijar bosque maduro como línea base, la SUHI resultante mide el
contraste contra el bosque circundante —no contra la vegetación que ocuparía el
sitio sin ciudad— y tiende al extremo alto del rango plausible; se asume
deliberadamente por reproducibilidad y comparabilidad entre ciudades.

**Comparabilidad fisiográfica:** banda altitudinal ±150 m (selva baja) / ±300 m
(selva alta/andina) respecto de la elevación mediana urbana y pendiente < 15°
sobre el DEM, para no confundir gradiente topográfico con SUHI.

### 4.4bis. El bosque de referencia se deriva del MapBiomas de cada año

Hasta el 30 de noviembre de 2026 el denominador de la SUHI fue una máscara
congelada, `bosque_ref_fijo`, compilada sobre un compuesto multianual de Dynamic
World de 2016-2025 y aplicada sin cambios a los cuarenta y un años de la serie.
Esa elección descansaba sobre un supuesto explícito —que la deforestación
amazónica es esencialmente unidireccional, de modo que el bosque del decenio
moderno también fue bosque en el tramo histórico— y el supuesto se midió contra
MapBiomas Perú C4, píxel a píxel y año a año, y resultó falso. Solo el 34 % de
los píxeles de la referencia es bosque admisible en todos los años; el fallo
dominante en la selva alta no es pérdida sino ganancia por regeneración sobre
antiguo mosaico agropecuario, mientras que en la llanura sí es pérdida; y en
siete ciudades la máscara congelada no es bosque para MapBiomas ni siquiera al
principio de la serie, con Tocache en un 27 % que cae al 12 %, Lamas en 27 %,
Soritor en 31 %, Bellavista en 43 %, Juanjuí en 44 %, Tingo María en 45 % y
Tarapoto en 49 %. En esas ciudades el problema no era la deriva temporal sino la
colocación espacial: la referencia publicada estaba sobre terreno que no es
bosque, y el nivel de SUHI salía hasta 0,94 °C por debajo del que da la
referencia anual, con la LST de referencia hasta 1,38 °C más cálida de lo
que es el bosque realmente existente (Lamas).

Desde el 1 de diciembre de 2026 la referencia se deriva del MapBiomas del propio
año t. El dominio geométrico no cambia y se reconstruye en local a partir del
DEM: banda altitudinal de ±150 m respecto de la elevación mediana del urbano,
pendiente menor de 15° y exclusión de la vecindad de `urbano_max`, con la misma
dilatación que ya aplicaba `apply_edge_exclusion`.

Esa exclusión conviene describirla por lo que hace y no por lo que se anunciaba.
No es un anillo euclidiano de 500 m: son 17 iteraciones de dilatación con
conectividad de cuatro vecinos sobre la rejilla de 30 m, es decir un rombo.
Medido, su alcance es de 510 m sobre los ejes y de 339 m en la diagonal, de modo
que la vecindad excluida no es uniforme en todas las direcciones. Lo que no
cambia es su tamaño: el rombo abarca 613 píxeles y el disco euclidiano de 500 m
abarca 609, menos del 1 % de diferencia. La discrepancia con la cifra declarada
es por tanto de forma y no de superficie, y se deja documentada en vez de
corregida, porque rectificar la máscara obligaría a reprocesar las 31 ciudades
sin que ninguna cifra del análisis dependa de la diferencia.
Lo que cambia es el test de bosque, que deja de ser un umbral sobre las
probabilidades de Dynamic World del decenio moderno y pasa a ser la pertenencia
a las clases 3 y 6 de MapBiomas —tierra firme e inundable— en el año que se está
midiendo. Excluir la clase 6 vacía la referencia en la llanura, donde la várzea
es el bosque dominante del entorno, así que las dos entran, igual que en el
conjunto «amplia» del análisis de persistencia. El generador es
`build_bosque_ref_anual.py` y deja en disco `mask_bosque_ref_anual_<año>.tif`,
el dominio en `mask_bosque_ref_dominio.tif` y un diagnóstico por año en
`bosque_ref_anual.json`.

Con esto la serie homogénea lo es en las dos máscaras y no solo en la urbana,
que era el propósito declarado de recomputarla: numerador y denominador salen
del mismo producto, de la misma colección y del mismo año. Es además lo que hace
la literatura más próxima, que usa la LST media del bosque de cada año de
análisis como valor de referencia (Carrillo-Niquete et al., 2022) o cobertura
anual para definir el entorno rural (Yang et al., 2024).

El riesgo de un denominador cuyo soporte se mueve es que un cambio en el
clasificador se cuele en la serie como si fuera señal térmica, y se midió. La
fracción del dominio admitida deriva más de diez puntos en catorce de treinta
ciudades y con signos opuestos —Moyobamba pierde diecisiete puntos y Oxapampa
gana veintisiete—, y esa deriva correlaciona −0,82 con el desplazamiento de la
pendiente.

El efecto sobre el nivel es moderado y de signo claro. La SUHI mediana del
conjunto pasa de 5,40 a 5,50 °C, con un cambio mediano por ciudad de +0,14 °C
que va de −0,35 a +0,94 y que sube en veinticuatro ciudades y baja en siete; la
LST de la referencia cae 0,30 °C, que es lo que cabía esperar al dejar de
promediar mosaico agropecuario junto con bosque. La serie gana además cincuenta
y siete años-ciudad admitidos, de 1016 a 1073.

El efecto sobre la tendencia es menor pero no nulo, y conviene no sobrevenderlo.
La correlación entre las pendientes de Sen calculadas con una y otra referencia
es 0,902, el cambio mediano −0,005 °C/década y el máximo 0,31, con ocho de
treinta ciudades por encima de 0,15. El número de tendencias significativas no
cambia —dieciocho de treinta en ambas—, pero seis ciudades cruzan el umbral en
un sentido o en otro y cuatro cambian de signo: Aguaytía, Bellavista, Mazamari y
Pangoa, todas con pendientes próximas a cero. La conclusión correcta es que el
conjunto de ciudades con tendencia significativa conserva su tamaño pero no su
composición, y que por tanto las pendientes individuales de las ciudades con
contraste débil no deben leerse como resultados firmes. Esa asimetría entre
nivel y tendencia se reporta como resultado, no como supuesto del método.

Quedan dos límites que conviene declarar. MapBiomas Perú C4 termina en 2025
mientras las series Landsat llegan a 2026, de modo que el último año queda sin
referencia anual y fuera de la serie homogénea. Y la banda altitudinal es de
±150 m en todas las ciudades: el texto de §4.3 anunciaba ±300 m para selva alta,
pero `config.REF_BANDA_ELEV_M` es un único valor y el código nunca aplicó la
banda ancha, ni antes ni ahora.

La banda de ±150 m se mantuvo tras medir la alternativa. Ensancharla a ±300 m
—lo que el texto anunciaba para selva alta— no cambia absolutamente nada en la
llanura, donde el relieve del AOI no llega a esa cota: Iquitos, Pucallpa, Nauta,
Requena y Puerto Maldonado conservan el píxel por píxel. En las ciudades con
relieve sí multiplica la referencia por entre 1,7 y 3,4, lo que resolvería el
problema de las referencias escasas, pero lo haría al precio equivocado. La
referencia disponible no se reparte simétricamente alrededor de la cota urbana:
el bosque que queda está ladera arriba, de modo que su elevación mediana supera
la del dominio urbano en 33 a 91 m con la banda estrecha y en 59 a 212 m con la
ancha. Eso es lo medido: un desnivel, en metros. La conversión a grados exige un
supuesto, y conviene no disfrazarlo de medición. Aplicando el gradiente
ambiental habitual de 0,6 °C por cada 100 m, los desniveles de la banda estrecha
equivaldrían a entre 0,20 y 0,55 °C y los de la ancha a entre 0,36 y 1,27 °C.
Pero ese gradiente se calibra sobre temperatura del aire en atmósfera libre y
aquí se trata de la temperatura radiativa de un dosel, que responde además a la
exposición, a la pendiente y al régimen de nubes: la cifra es ilustrativa, no
una estimación del sesgo ni una cota superior de él, y medirla exigiría observar
la LST del bosque a distintas cotas dentro de una misma ciudad. La banda ancha
se descartó porque duplica un desnivel que ya es asimétrico, no porque esté
cuantificado lo que ese desnivel cuesta en grados.

Conviene declarar entonces que la banda estrecha tampoco deja el desnivel en
cero. En la llanura es despreciable —Iquitos +12 m— pero en selva alta la
referencia queda entre 33 y 91 m ladera arriba de la ciudad, y ese sesgo
topográfico no se descuenta ni está cuantificado en grados. Es una limitación
declarada del contraste de esas ciudades, y la línea de trabajo que la
resolvería es estratificar la referencia por cota y medir su LST en cada
estrato.

La máscara congelada queda en disco y la serie que produjo se conserva en
`resumen_anual_mapbiomas.csv.ref_congelada`. Es el histórico del proyecto y no
se cita en el artículo.

### 4.5. Referencia natural en ciudades de valle seco (Jaén, Bagua Grande)

Estas dos ciudades se asientan en el **bosque tropical estacionalmente seco del
valle del Marañón**, no en bosque amazónico húmedo. Aplicarles la referencia
húmeda es un error de bioma con consecuencias de primer orden, y así se
diagnostica y se corrige.

**Por qué `TREES > 0.7` no sirve ahí.** El bosque seco es **caducifolio y de dosel
abierto**: Dynamic World reparte su probabilidad entre `trees` y
`shrub_and_scrub`, de modo que un corte de 0.7 sobre `trees` —calibrado para dosel
húmedo cerrado— casi no retiene píxeles. Verificado: la referencia resultante es de
**54,8 ha en Jaén y 499 ha en Bagua Grande**, muy por debajo del mínimo de 3× el
área urbana que exige el Paso 7 de §4.3, y desaparece por completo en la grilla de
1 km (0 y 2 celdas, §10.1).

**Qué mide realmente esa referencia mínima.** No es bosque de fondo: son
remanentes húmedos/ribereños o parcelas irrigadas, anómalamente frías. Su LST
mediana es **~30,8–31,4 °C**, frente a **~36,0–36,4 °C** de la vegetación leñosa
del valle: **5 °C más fría que la línea base regional**. Medir contra ella infla
la SUHI por construcción — es exactamente la sustitución de la referencia natural
por coberturas no representativas que §4.4 prohíbe.

**Regla adoptada.** La referencia natural estable se operacionaliza como
**vegetación leñosa nativa** (bosque y matorral seco):
`trees + shrub_and_scrub > 0.5`, con las **mismas exclusiones canónicas** (agua,
cultivo, suelo desnudo, urbano, minería), la misma banda altitudinal, la misma
pendiente y el mismo anillo de transición. La ciudad queda marcada
`referencia_no_homologable`.

**Análisis de sensibilidad al umbral** (exigido por §4.4; `run_sensibilidad_ref_valle_seco.py`,
media 2018–2024 sobre LST Landsat 30 m):

| Ciudad | Referencia | Área (ha) | LST_ref (°C) | LST_urb (°C) | **SUHI (°C)** |
|---|---|---|---|---|---|
| **Bagua Grande** | húmeda `TREES>0.7` | 499 | 31.41 | 37.02 | **+5.61** |
| | leñosa > 0.4 | 15 727 | 36.44 | 37.02 | +0.58 |
| | **leñosa > 0.5 (adoptada)** | **13 834** | **36.37** | 37.02 | **+0.64** |
| | leñosa > 0.6 | 10 382 | 36.21 | 37.02 | +0.81 |
| **Jaén** | húmeda `TREES>0.7` | 55 | 30.75 | 36.67 | **+5.92** |
| | leñosa > 0.4 | 10 035 | 36.35 | 36.67 | +0.32 |
| | **leñosa > 0.5 (adoptada)** | **9 247** | **36.38** | 36.67 | **+0.29** |
| | leñosa > 0.6 | 7 076 | 36.00 | 36.67 | +0.67 |

La LST de referencia varía **0.23 °C (Bagua Grande) y 0.38 °C (Jaén)** entre los
tres umbrales leñosos: por debajo del disparador de 0.5 °C, de modo que la máscara
es **estable** y no requiere revisión. Se conserva el umbral documentado de 0.5 y
se reporta el rango entre umbrales como incertidumbre de la definición, en vez de
presentar un valor único.

*Alcance de esta tabla:* compara **solo el efecto del umbral**, sobre la máscara
antes de excluir el anillo de transición de 500 m (§4.3, Paso 6) y en la ventana
2018–2024. La serie publicable aplica además esa exclusión —que retira los píxeles
periurbanos más cálidos y por tanto **enfría la referencia y sube el SUHI**— y usa
los años publicables 2016–2025. Valores finales de la serie: **+1.41 °C en Jaén**
(4 años) y **+2.31 °C en Bagua Grande** (6 años), frente a los +6.52 y +6.33 °C
que arrojaba la referencia húmeda sobre esos mismos años. La conclusión no cambia:
la corrección reduce el SUHI a menos de la mitad y elimina un sesgo de ~4–5 °C.

**Interpretación física — una SUHI casi nula aquí es el resultado esperado, no un
fallo.** Imhoff et al. (2010) establecen que la magnitud de la SUHI está
controlada conjuntamente por la fracción impermeable y **el bioma de referencia**.
En un valle seco la vegetación natural evapotranspira poco y se calienta casi
tanto como el pavimento (36,4 vs 37,0 °C en Bagua Grande), así que el contraste
urbano-natural genuino es pequeño; en biomas áridos la literatura documenta
incluso SUHI negativa (efecto oasis). Lo que cambia al corregir la referencia no
es la temperatura de la ciudad —`LST_urb` es la misma— sino **contra qué se la
compara**.

**Consecuencia para el reporte.** La SUHI de Jaén y Bagua Grande **no se promedia
ni se compara directamente** con las ciudades de bosque húmedo, por la misma razón
por la que Chachapoyas se excluye del promedio amazónico (§2): miden contrastes
frente a biomas distintos. Se reportan con su bandera y su rango de sensibilidad.

**El control de plausibilidad física también depende del bioma.** El guardarraíl
`SUHI_A > 0` (§7.5) se apoya en que el contraste urbano-natural es netamente
positivo, lo cual es cierto en bosque húmedo —donde ronda 5–8 °C— pero **no en
valle seco**, donde el valor real está cerca de cero y el ruido interanual lo cruza
sin que eso signifique contaminación. Aplicarlo sin distinguir el bioma contradice
lo que esta misma sección afirma: que en biomas secos la SUHI negativa es
físicamente admisible.

El efecto medido era grande. En Jaén, **21 de los 21 años descartados por física lo
eran exclusivamente por ese guardarraíl** —ninguno por referencia baja—, con SUHI
de mediana −0,76 °C y máximo −0,01; es decir, años con 94–97 % de cobertura
descartados por un valor de −0,3 °C. Se adopta por tanto un **piso de SUHI por
bioma** (`config.suhi_min_plausible`): 0 °C en bosque húmedo y **−3 °C en valle
seco**, por debajo del cual sí hay contaminación real. Con ello Jaén recupera
años publicables con cobertura del 95 % y SUHI entre −0,1 y −1,0 °C, que son
mediciones válidas de un contraste casi nulo, no fallos.

**Consistencia obligatoria.** La regla debe aplicarse a **todos** los productos de
la ciudad —serie Landsat 30 m, series MODIS/VIIRS de 1 km y productos nocturnos
finos— y no solo a los que se calculan al vuelo en GEE. Las máscaras en disco se
regeneran con `run_rebuild_masks.py` (dirigido, sin re-descargar la LST) y las
series se recomputan en local; convivir con dos definiciones de referencia en la
misma ciudad invalida cualquier comparación interna.

## 5. Cálculo de SUHI (Producto 6)

Unidad de **composición**: el año calendario; unidad de **reporte**: el bloque
plurianual, porque un año suelto no es interpretable (§8.3). Todo contra
`bosque_ref_fijo`. El
numerador **principal** es la superficie impermeable del año, `impermeable_t`
(§4.2), **no** el polígono urbano relleno.

- **Método A** — `mediana(LST|impermeable_t) − mediana(LST|bosque_ref)` =
  **SUHI_expansion** (principal) y `mediana(LST|urbano_max) −
  mediana(LST|bosque_ref)` = **SUHI_panel** (diagnóstico de panel espacial
  fijo). Se reportan **ambas** siempre.
- **Método C** (cuantiles; Flores R. et al. 2016) —
  `P95(LST|impermeable_t) − P50(LST|bosque_ref)`; contraste extremo, no
  estimador robusto de la media urbana; exige enmascarado estricto de agua.
- **Método D** — por clase Dynamic World:
  `mediana(LST|clase) − mediana(LST|bosque_ref)`, vía reductor agrupado por
  `label`. Identifica qué coberturas contribuyen al calentamiento.
- **Método B** (ajuste gaussiano 2D de Streutker 2003) — **no implementado** en
  GEE: requiere un ajuste por mínimos cuadrados no lineal que no es nativo del
  motor; se calcula localmente si se necesita y se marca como tal en el reporte.

Se exporta además el **mapa de anomalía continua**
`LST − mediana(LST|bosque_ref)`, visualización píxel a píxel de la SUHI.

### 5.1. Jerarquía del reporte: un estimador, varias diagnósticas

**Estimador principal:** Método A sobre `impermeable_t` contra `bosque_ref`
(SUHI_expansion), por año y fase. Es el único valor que se reporta como *la*
SUHI de la ciudad.

**Su incertidumbre** se construye con cantidades del mismo estimador, no con
otros métodos:

- dispersión interanual (sd y n de años válidos tras el QC físico, §9);
- número de escenas y cobertura válida bajo cada máscara;
- sensibilidad al umbral de la máscara de referencia (§4.5) y a la banda
  altitudinal.

**Métricas diagnósticas** (se reportan siempre, etiquetadas como tales, y
**nunca** agregadas en un min–max con el principal):

| Diagnóstica | Qué mide | Para qué se usa |
|---|---|---|
| SUHI_panel (`urbano_max`) | contraste del panel espacial fijo | separa expansión de intensificación; su diferencia con A cuantifica el efecto de rellenar huecos internos |
| SUHI_C P95 (Método C) | contraste térmico **extremo** | exposición al calor; no es estimador de la media urbana |
| Método D por clase DW | qué cobertura aporta el calentamiento | atribución; identifica coberturas antrópicas más calientes que la ciudad |
| Mapa de anomalía continua | distribución espacial | verificación visual y focos intraurbanos |

Presentar A, panel y P95 dentro de un mismo intervalo min–max es incorrecto:
miden cantidades distintas (contraste central vs. panel fijo vs. cola alta) y el
rango resultante está dominado por esa diferencia conceptual, no por la
incertidumbre del estimador. En estas 15 ciudades la diferencia A−panel tiene
mediana 1.1 °C (máx. 2.6 °C) y P95−A mediana 3.0 °C (máx. 6.1 °C), mientras que
la dispersión interanual **del propio A** tiene mediana 2.2 °C y llega a 6.7 °C
en Iquitos: la incertidumbre dominante es temporal, no metodológica.

**Regla de control (se conserva):** si A y panel **cambian de signo** en la misma
ciudad-año, se marca y se discute. Ocurre en Bagua Grande y Jaén —las dos
ciudades de valle seco (§4.5)—, donde A da SUHI positiva débil (+1.4 y +0.8 °C)
y el panel la da negativa (−1.1 y −1.5 °C): el polígono relleno incorpora
vegetación interna y el contraste con el fondo prácticamente desaparece. Ese
diagnóstico se perdería con un único número.

### 5.2. Consistencia de la referencia entre productos

Todos los productos SUHI de una ciudad —Landsat 30 m, LST fina 10 m, MODIS y
VIIRS 1 km, ECOSTRESS 70 m y ASTER 90 m, día y noche, y la serie histórica
MapBiomas 1985–2025— se calculan contra **la misma máscara**
`mask_bosque_ref_fijo`, derivada de Dynamic World y congelada para todo el
periodo. La serie MapBiomas cambia el **numerador** (clase 24 para 1985–2015),
no la referencia; la clase 3 de MapBiomas se usa sólo para verificar
estabilidad del bosque, nunca como línea base.

Tres matices que deben declararse al comparar productos entre sí:

1. **Regla de bioma:** en Jaén y Bagua Grande la máscara se construye con la
   variante leñosa `trees + shrub_and_scrub > 0.5` (§4.5). Misma fuente y mismas
   exclusiones, distinta regla; la ciudad queda marcada
   `referencia_no_homologable`.
2. **Soporte por grilla:** la misma máscara remuestreada a 1 km puede quedarse
   sin píxeles resueltos. El pipeline lo verifica antes de iterar la serie
   (`MIN_PX_1KM`) y declara `no_resoluble_1km` en vez de devolver una serie
   vacía. No es la misma población de píxeles a 10 m que a 1 km.
3. **LST de referencia distinta por producto:** cada sensor y periodo tiene su
   propio valor de `ref_forest_median_C` (p. ej. Iquitos: 33.1 °C en la serie DW
   2016–2025, 32.5 °C en la serie MapBiomas 1985–2025, 23.1 °C en el producto
   nocturno ECOSTRESS). Es esperable —distinta hora, ventana y resolución— pero
   obliga a reportar el valor de referencia junto a cada SUHI.

**Numerador homogéneo entre fases (implementado).** El numerador nativo no es
idéntico entre productos —la serie fina diurna usa `impermeable_t` del año, los
productos nocturnos climatológicos usan `impermeable_max` y las series MODIS de
1 km usan `urbano_max`—, así que parte de la diferencia día–noche sería de
máscara y no física. Para eliminarla, `run_suhi_utfvi_fino.py` calcula en todos
los productos `SUHI_expfija` sobre `impermeable_max`, y el cuadro día/noche
(`resumen_daynight_multiciudad`) compara **solo** esa métrica.

Efecto medido en las 15 ciudades: de día `SUHI_expfija` es **sistemáticamente
menor** que `SUHI_expansion` (diferencia mediana 1.2 °C, rango 0.3–1.7 °C),
porque la máscara fija incluye píxeles que aún no eran impermeables en el año de
la imagen. De noche ambas coinciden por construcción. Esa penalización es el
precio de la comparabilidad: **las series y tendencias siguen reportándose con
`SUHI_expansion`** y solo la comparación entre fases usa `SUHI_expfija`.

Con el numerador fijo, la relación noche/día en las ciudades amazónicas
homologables queda en **0.05–0.17** (la SUHI nocturna es del orden del 5–17 % de
la diurna). Jaén y Bagua Grande caen a ~0 o negativo también con esta métrica,
lo que refuerza el diagnóstico de §4.5: en el valle seco no hay contraste
urbano-natural estable, con cualquier numerador.

**Reporte requerido:** tabla con el estimador principal por año y fase, su
incertidumbre (sd interanual, n años, cobertura), las diagnósticas etiquetadas,
la máscara de numerador y el `ref_forest_median_C` efectivamente usados, y la
bandera de inversión de signo cuando aplique.

**Homogeneización aplicada.** Para que la comparación día/noche no mezcle
numeradores, `run_suhi_utfvi_fino.py` calcula en **todos** los productos —diurnos
y nocturnos— la métrica `SUHI_expfija` con el numerador fijo `impermeable_max`
(unión de las impermeables anuales), además de `SUHI_expansion` con
`impermeable_t`. Las comparaciones entre fases y entre sensores usan
`SUHI_expfija`; las series temporales y las tendencias usan `SUHI_expansion`,
que es el numerador físico del año. Ambas se publican junto con el nombre del
archivo de máscara empleado.

### 5.3. Métodos usados en investigaciones previas

La SUHI no tiene una definición operativa única: cada antecedente fija de manera
distinta el numerador urbano, la referencia y el estadístico. La tabla sitúa esta
metodología frente a ellos.

| Estudio | Sensor / resolución | Numerador urbano | Referencia | Estadístico |
|---|---|---|---|---|
| Streutker (2003), Houston | AVHRR ~1 km | campo continuo de LST | fondo rural ajustado como plano | ajuste gaussiano 2D (magnitud y extensión) |
| Imhoff et al. (2010), EE.UU. | MODIS 1 km | área impermeable (ISA, NLCD) | entorno no urbano de área equivalente, **estratificado por bioma** | medias por clase de impermeabilidad |
| Schwarz et al. (2011), 263 ciudades europeas | MODIS 1 km | límite administrativo | varias (buffers y entorno) | **11 indicadores distintos**; correlación baja entre ellos |
| Peng et al. (2012), 419 ciudades | MODIS 1 km | extensión urbana global | anillo rural de área igual, sin agua ni urbano | media |
| Clinton y Gong (2013), global | MODIS 1 km | *urban clusters* | anillo rural filtrado por cobertura | media; documenta también islas frías |
| Flores R. et al. (2016), ciudades tropicales | MODIS 5 km | área urbana IGBP | área rural IGBP | **P0.95 urbano − mediana rural** |
| Yao et al. (2018) | MODIS | varias | varias | comparación sistemática de datos × métodos |
| Chakraborty y Lee (2019), >9500 aglomeraciones | MODIS, sobre GEE | *urban cluster* (algoritmo SUE) | anillo no urbano derivado del propio cluster | media |
| **Ángeles Suazo et al. (2019), Iquitos** | MODIS 0.05° (≈5.6 km), 2001–2016 | clase urbana de MCD12C1 (IGBP) | resto de clases IGBP como "rural" | Streutker gaussiano **y** Flores (P0.95 − mediana) |
| Liu y He (2023), 281 ciudades chinas | MODIS | fijo | **siete delineaciones distintas** de lo no urbano | comparación de magnitud y tendencia |
| Stewart y Oke (2012) | marco conceptual | zonas LCZ construidas | LCZ de cobertura natural | ΔT entre LCZ, con metadatos obligatorios |
| Zhang et al. (2006); Liu y Zhang (2011) | CBERS; Landsat TM + ASTER | — | media regional de la escena | UTFVI |

**Qué se toma y qué se aparta.** El estadístico de cuantiles (Método C) viene de
Flores R. et al. (2016) y se conserva como diagnóstico de contraste extremo, no
como estimador principal. El ajuste gaussiano de Streutker (2003) no se
implementa en GEE (§5, Método B). La estratificación por bioma de Imhoff et al.
(2010) y la referencia derivada de la propia extensión urbana de Chakraborty y
Lee (2019) son los antecedentes directos de fijar la referencia por cobertura y
no por categoría administrativa; la crítica de Stewart (2011) y Martín-Vide et
al. (2015) al término "rural" es lo que lleva a sustituirlo por bosque estable
(§4.4). La diferencia con Liu y He (2023) es de propósito: ellos miden cuánto
cambia el resultado según la delineación; aquí se fija una y se declara, y la
sensibilidad se reporta sobre el umbral de la máscara (§4.5).

**Comparación directa con el antecedente amazónico.** Ángeles Suazo et al. (2019)
reportan para Iquitos SUHI diurna máxima de 1.51 °C (setiembre) y nocturna de
0.80 °C (marzo). Esta metodología obtiene ~6.7 °C diurnos para la misma ciudad.
La diferencia **no es una discrepancia de resultados sino de definición**, y por
eso ambas cifras deben citarse con su método:

1. **Resolución.** Un píxel de 5.6 km promedia el núcleo urbano de Iquitos con
   bosque y río circundantes; a 10–30 m el numerador contiene sólo superficie
   impermeable. La dilución del píxel grueso es el término dominante.
2. **Referencia.** "Rural" en IGBP mezcla bosque, cultivo, pasto y suelo desnudo;
   aquí la línea base es bosque estable no inundable (§4.4), sistemáticamente más
   frío que esa mezcla.
3. **Estadístico.** Su valor mensual máximo con ajuste gaussiano o cuantiles no
   es la mediana anual impermeable−bosque que aquí se reporta.

## 6. Índices derivados (Producto 7 y siguientes)

El SUHI es el indicador de contraste térmico, pero por sí solo no dice quién está
expuesto ni qué calidad ambiental tiene la ciudad. Esta sección fija el conjunto
completo de índices: §6.1 UTFVI (ya implementado), §6.2 índices biofísicos de la
capa térmica, §6.3 exposición al calor humano, §6.4 índice de vulnerabilidad al
calor (HVI) siguiendo el protocolo de NASA ARSET, §6.5 índices de calidad
ecológica y sostenibilidad urbana, y §6.6 la tabla de prioridades.

### 6.1. UTFVI

**UTFVI** = `(LST_K − LST_media_K) / LST_media_K`, calculado en Kelvin (Zhang et
al. 2006; Liu y Zhang 2011). La media regional es la del `AOI_fijo`. Se reporta
además el % de estrés (clases 4–6) **dentro de `impermeable_t`** como estrés
térmico urbano real. El UTFVI se calcula en **ambas fases**; en la fase
**nocturna es obligatorio separar el agua** antes de clasificar: los ríos y
cochas, más cálidos que el bosque de noche por inercia térmica, se clasifican
como "estrés" y se malinterpretan como si fueran ciudad (§10.5).

| Clase | Rango UTFVI | Evaluación ecológica |
|---|---|---|
| 1 | < 0 | Excelente |
| 2 | 0 – 0.005 | Buena |
| 3 | 0.005 – 0.010 | Normal |
| 4 | 0.010 – 0.015 | Mala |
| 5 | 0.015 – 0.020 | Peor |
| 6 | > 0.020 | Pésima |

Salidas: GeoTIFF continuo, GeoTIFF de 6 clases y estadística porcentual.

La clasificación en seis niveles del UTFVI se usa como **índice de evaluación
ecológica** de la superficie urbana (clases "excelente" a "pésima"), que es la
forma en que lo emplean Zhang et al. (2006) y Liu y Zhang (2011).

**Cómo NO debe interpretarse.** Las etiquetas "mala", "peor" o "pésima" describen
la **intensidad térmica relativa de la superficie**, y no son umbrales de riesgo
para la salud humana. Dos razones, ambas estructurales:

1. **No mide lo que siente una persona.** El UTFVI se calcula sobre LST, que es la
   temperatura radiativa de la superficie, no la del aire ni un índice de estrés
   térmico. Los índices sanitarios (índice de calor del NWS, WBGT) requieren
   temperatura y humedad del aire, que este protocolo declara fuera de alcance
   (§6.3).
2. **Es relativo al propio AOI.** Al normalizar por la LST media del `AOI_fijo`,
   el mismo píxel a la misma temperatura cae en una clase u otra según qué haya
   alrededor: un AOI con más bosque baja la media y **sube** el UTFVI de la ciudad
   sin que nada haya cambiado en ella. Por eso las clases **no son comparables
   entre ciudades ni entre fechas** como si fueran umbrales absolutos, y el UTFVI
   se usa aquí para lo que sí sirve: **cartografiar la distribución espacial** de
   la condición térmica dentro de una ciudad y una fecha.

Para comparar entre ciudades se usa la SUHI, que está referida a una línea base
física explícita (el bosque, §5), no a la media del recuadro.

### 6.2. Índices biofísicos de la capa térmica

Son los que explican *por qué* una zona está caliente y los que alimentan tanto
el HVI (§6.4). Todos se calculan sobre el mismo compuesto
anual de estación seca, en la grilla del producto (10 m fino / 30 m Landsat) y se
agregan por unidad de reporte (manzana, distrito, celda de 1 km).

| Índice | Fórmula / fuente | Papel |
|---|---|---|
| **LST** | Landsat C2L2 ST, MODIS MOD/MYD11, ECOSTRESS, ASTER (§3) | variable térmica base |
| **NDVI** | `(NIR − R)/(NIR + R)` | vegetación; control principal del enfriamiento |
| **Fracción de dosel arbóreo** | `TREES` de Dynamic World (o MapBiomas para el histórico) | insumo directo del HVI (se invierte: `NoCan = 100 − dosel`) |
| **Fracción impermeable** | `BUILT` de Dynamic World (`impermeable_t`, §4.2) | exposición; motor del SUHI |
| **NDBI / IBI** | `(SWIR1 − NIR)/(SWIR1 + NIR)` | construido; **auxiliar**, ver nota de redundancia abajo |
| **NDWI / WET** | McFeeters; o componente húmedo de *tasseled cap* | agua y humedad superficial |
| **Emisividad (ε)** | ASTER GED / método NDVI-threshold | ya incorporada en el producto ST; se reporta para trazabilidad |
| **Albedo superficial** | combinación lineal de bandas Landsat | ARSET lo cita entre los controladores del balance energético |
| **Anomalía térmica continua** | `LST` menos la mediana de LST del `bosque_ref` (§5) | mapa píxel a píxel de la SUHI |

NASA ARSET (2022) organiza estos productos como **medidas directas e indirectas
(proxy) de exposición**: temperatura del aire y días de calor son medidas
directas; LST, superficie impermeable, vegetación, densidad urbana, cobertura y
uso del suelo son proxies de exposición.

**Jerarquía: qué es núcleo y qué es auxiliar.** El estudio gana coherencia
limitando el núcleo a variables no redundantes, cada una con un papel físico
distinto e irremplazable:

| Papel | Variable núcleo | Por qué es irremplazable |
|---|---|---|
| Térmico | **LST** y la **SUHI** derivada | magnitud medida y su contraste frente a una línea base física |
| Urbanización | **fracción impermeable** (`impermeable_t`) | superficie efectivamente transformada; sirve a la vez para delimitar, para el numerador del SUHI y para la tendencia de expansión |
| Enfriamiento vegetal | **NDVI** (+ fracción de dosel) | sombra y evapotranspiración; larga disponibilidad y comparable entre sensores |
| Agua y humedad | **NDWI / WET** | ríos, cochas y humedales son parte del balance térmico amazónico, no ruido |
| Balance radiativo | **albedo** | controla cuánta radiación se absorbe, independiente de los anteriores |
| Dimensión humana | **exposición de población** (§6.3) | conecta temperatura, espacio y personas |

**NDBI e IBI son auxiliares, no variables centrales.** Miden lo mismo que la
fracción impermeable —cuán construida está la superficie— por una vía distinta
(reflectancia SWIR/NIR en vez de clasificación), de modo que añadirlos al núcleo
introduce redundancia sin información nueva y complica atribuir el resultado. Se
conservan para análisis específicos.

### 6.3. Exposición térmica de superficie y población expuesta

**Alcance declarado.** Este protocolo mide **superficie**. Los índices de estrés
térmico que usa ARSET en su Parte 4 —índice de calor del US National Weather
Service, WBGT y el producto UHE-Daily de Tuholske et al. (2021)— requieren
temperatura y humedad **del aire**, y el WBGT además un termómetro de globo
negro: no son observables desde un sensor térmico satelital y **quedan fuera de
alcance**. No se sustituyen por reanálisis ni se mezclan con la LST: son
magnitudes distintas y combinarlas daría una cifra sin significado físico
(§1.2). Lo que sí se calcula es la exposición **de superficie**, en las mismas
unidades y con los mismos sensores que la SUHI.

**Implementado en `run_exposicion_calor.py`.** Las máscaras de ciudad y de bosque
son las de MapBiomas Perú C4 del resto del estudio. Hasta el 2026-12-21 este
producto usaba Dynamic World; aquella versión se conserva con el sufijo `.dw` y
sus cifras no son comparables con las de esta sección. A 1 km se aplica la regla
de §10.1: una celda cuenta si al menos la mitad de su área está en la máscara, y
hacen falta cinco celdas para dar un valor.

*(a) Exposición de superficie* — MODIS MOD11A1 + MYD11A1 diarios, 1 km, día y
noche, 2000–2025, evaluados por separado sobre `impermeable` y sobre
`bosque_ref`:

| Variable | Definición |
|---|---|
| `lst_dia_media`, `lst_noche_media` | LST media anual de cada fase |
| `dias_lst_ge35`, `dias_lst_ge40` | días con LST diurna sobre 35 y 40 °C |
| `noches_lst_ge24` | noches con LST nocturna sobre 24 °C |
| `frac_dia_ge35`, `frac_dia_ge40`, `frac_noche_ge24` | días excedidos ÷ observaciones válidas |
| `exceso_lst_dia_media`, `exceso_lst_noche_media` | diferencia impermeable − bosque_ref |

**La fracción es la métrica comparable, no el conteo**: el número de días
excedidos depende de cuántos días hubo cielo despejado, que cambia entre años y
entre ciudades; la fracción normaliza por observaciones válidas. Los umbrales son
de superficie y **no deben leerse como temperatura del aire**.

Resultados **2016–2024** (medianas de las **11 de 29 ciudades** que MODIS resuelve
a 1 km en ambas máscaras): exceso diurno impermeable−bosque **+3.3 °C**, exceso
nocturno **+0.05 °C**, con signo negativo en cinco de las once, y fracción de días
con LST ≥ 35 °C de **0.106 sobre impermeable frente a 0.005 sobre bosque**. El
mayor contraste es el de Pucallpa (0.409 frente a 0.008). A las otras 18 ciudades
les faltan celdas de ciudad, de bosque o de ambas: es un límite del sensor, no un
cálculo pendiente. En Iquitos la fracción diurna media pasa de 0.149 en 2003–2007 a
0.167 en 2016–2020 y baja a 0.089 en 2025, con el bosque siempre por debajo de
0.01. Los años 2000–2002 no entran en esa comparación porque Aqua, que
observa a primera hora de la tarde, solo aporta datos desde mediados de 2002.

**Advertencia sobre umbrales fijos.** Los cortes de 35/40 °C diurnos y 24 °C
nocturnos son absolutos y por tanto **dependen de la altitud**: en Moyobamba la
fracción nocturna sobre 24 °C es 0.000 aunque su exceso nocturno es positivo
(+0.21 °C), porque la LST nocturna de ese piso altitudinal no alcanza el umbral.
Para comparar entre pisos hay que usar el **exceso impermeable−bosque**, que sí es
homologable, o umbrales ajustados por altitud como los que ya define §7 para el
control de calidad nocturno.

*(b) Población expuesta* — bases de población en grilla cruzadas con la anomalía
térmica de superficie contra `bosque_ref` (§5):

- `pob_total_aoi` y `pob_impermeable`: población del AOI y sobre superficie
  impermeable;
- `anomalia_media_pond_C`: anomalía térmica **ponderada por población**, mayor
  que la SUHI mediana porque la población se concentra en el núcleo más caliente;
- `persona_grados_C`: suma de (población × anomalía), exposición agregada
  comparable entre ciudades;
- `pob_estres_utfvi_4a6`: población en clases de estrés térmico del UTFVI.

Fuentes: **GHS-POP** 100 m (Schiavina et al. 2023), **WorldPop** 3 segundos de arco
(~93 m; Tatem 2017) y **GPW v4.11** ~1 km (CIESIN 2018). Se reportan **las tres**:
en Iquitos 2020 dan 309 170, 254 128 y 143 840 habitantes en el mismo AOI, y la
fracción sobre superficie impermeable pasa de 45.7 % (GHS-POP) a 28.0 % (WorldPop)
y 4.7 % (GPW). La divergencia no es un error de cálculo sino la diferencia de
método de desagregación y de resolución: con celdas de ~1 km, GPW no resuelve
núcleos urbanos amazónicos pequeños, igual que ocurre con la LST de 1 km
(§10.1). **Se publica el rango entre fuentes**, y el censo INEI es el árbitro
cuando se necesita una cifra única.

**La población es la del AOI, no la de la ciudad.** El recuadro incluye periferia y
otros centros poblados, y los de ciudades vecinas pueden solaparse, de modo que
estas cifras no se suman entre ciudades ni sustituyen a la población urbana.

**GPW no es utilizable donde el distrito es extenso.** Reparte la población por
unidad censal sin refinar por área construida, así que en distritos amazónicos
enormes la difumina sobre la selva: en Puerto Maldonado da **3 932 habitantes en
el AOI frente a 94 989 de GHS-POP** en 2020, un factor 24. Se conserva en el reporte como
cota inferior y como control de la sensibilidad del indicador a la fuente, no
como estimación válida de población urbana.

Resultados de **2024** (29 ciudades, GHS-POP de la época 2025): la ciudad mediana
tiene **80.5 % de su población sobre superficie impermeable** y una **anomalía
térmica ponderada por población de +7.7 °C**, frente a una SUHI mediana de +6.0 °C
ese mismo año; la ponderada es mayor en las 29. Las fracciones dependen mucho de
la fuente: con WorldPop la mediana sobre impermeable es 33.8 %. Los casos extremos
son Yurimaguas (+11.2 °C), Pucallpa (+9.7 °C, con 98 % de población en clases de
estrés UTFVI) y Puerto Maldonado (+9.2 °C, con 96 %). En 2020 cinco ciudades del
Alto Mayo no pasan el control de cobertura (Moyobamba, Nueva Cajamarca, Rioja,
Segunda Jerusalén y Soritor) y sus valores de ese año no deben usarse.

Detalle técnico: cada fuente se suma en su **rejilla nativa**, porque son conteos
por celda y sumarlos a otra escala no conserva la población; la versión anterior
sumaba WorldPop a 100 m y perdía un 14 %. La fracción impermeable de cada celda se
obtiene promediando la máscara de 30 m antes de multiplicar por la población;
enmascarar directamente incluiría o descartaría celdas enteras por un solo píxel
fino. La anomalía ponderada y el porcentaje en estrés se calculan sobre la
población con LST válida, que se declara en `pct_pob_con_lst`.

### 6.4. Índice de Vulnerabilidad al Calor (HVI) — protocolo NASA ARSET

ARSET (2022, Partes 2 y 3) construye el HVI sobre el marco de tres componentes,
con origen en el "método ecológico" de superposición de McHarg (1969):

| Componente | Qué mide | Indicadores del entrenamiento |
|---|---|---|
| **Exposición** | cuán caliente es el lugar | días de calor y días consecutivos, temperatura mín/media/máx, **LST**, superficie impermeable, vegetación, densidad urbana, cobertura y uso del suelo, viviendas sin aire acondicionado, densidad poblacional |
| **Sensibilidad** | condición fisiológica previa | adultos mayores, infantes, sexo, diabetes, enfermedad cardiopulmonar, renal, respiratoria, obesidad |
| **Capacidad adaptativa** | recursos para afrontar el calor | acceso a climatización, vivir solo, ingreso/riqueza, tenencia de vivienda, personas sin techo, educación, etnicidad, idioma, población migrante, deterioro cognitivo, movilidad/transporte |

**Procedimiento de construcción (el que se adopta):**

1. **Definir la intervención** primero (arborización, refugios climatizados,
   pavimentos fríos) y elegir los indicadores que localizan las zonas
   prioritarias para *esa* intervención.
2. **Limpiar** la tabla: eliminar unidades con población cero (rompen la
   normalización).
3. **Normalizar** cada indicador como proporción, con numerador = población
   objetivo y denominador = **población elegible**, que no siempre es la
   población total (ejemplo de ARSET: "sin secundaria completa" se divide entre
   la población de 25 años a más, no entre el total).
4. **Unidireccionalidad**: todos los indicadores deben crecer con la
   vulnerabilidad. Los protectores se invierten con su complemento
   (`NoCan = 100 − dosel arbóreo`).
5. **Independencia**: matriz de correlación entre indicadores; se descartan los
   muy correlacionados (Conlon et al. 2020) para no contar dos veces el mismo
   efecto.
6. **Puntaje por z-score** siguiendo el esquema de Reid et al. (2009):
   `z = (valor − media)/desviación`, y luego 1 a 6 según el intervalo
   (`z ≤ −2` → 1; `−2 a −1` → 2; `−1 a 0` → 3; `0 a 1` → 4; `1 a 2` → 5;
   `z > 2` → 6).
7. **Agregación**: HVI no ponderado = suma de los puntajes; HVI ponderado = suma
   con pesos, típicamente igualando el peso de los tres componentes
   (exposición, sensibilidad, capacidad adaptativa) aunque tengan distinto
   número de indicadores. Se publican **ambas versiones** y una versión
   simplificada (solo LST y población mayor de 65) como control de robustez, tal
   como hace el ejercicio de Detroit del propio curso.
8. **Mapeo** por unidad censal, uniendo la tabla al polígono por código de
   unidad.

**Adaptación a las ciudades amazónicas peruanas.** El listado de ARSET es de
contexto estadounidense y no se copia literal: "viviendas sin aire
acondicionado" es casi universal aquí y por tanto no discrimina, mientras que sí
discriminan **material de techo y pared** (calamina sin cielo raso), **hacinamiento**,
**acceso a agua potable y continuidad del servicio**, **electrificación**,
**vivienda en zona inundable** y **acceso a establecimiento de salud**. Fuentes:
Censos Nacionales INEI 2017 y 2025 a nivel de manzana, ENDES para condiciones de
salud y hogar, y padrones de MINSA. La sensibilidad epidemiológica local relevante
incluye **dengue** —cuyo vector responde a temperatura— además de la mortalidad
por calor.

**Nota de escala.** El HVI se calcula en la unidad censal más fina disponible y
se declara: mezclar LST de 10–30 m con datos de encuesta representativos solo a
nivel distrital produce un mapa con falsa precisión.

### 6.5. Enfriamiento del verde urbano

De la familia de índices ambientales que suelen acompañar a un estudio de isla de
calor, este protocolo publica **uno solo**: la capacidad de enfriamiento del verde
urbano. El criterio para quedarse con él y descartar el resto es el mismo que rige
todo el trabajo —dato abierto, reproducible como serie anual para las 15 ciudades,
y una lectura que se sostenga por sí sola— y aplicado con honestidad deja fuera a
casi todos.

| Índice | Veredicto | Por qué |
|---|---|---|
| **Capacidad de enfriamiento del verde** | **se publica** | LST, NDVI y máscaras ya en disco; responde una pregunta que un municipio puede accionar y su lectura no depende de ninguna otra |
| **UTFVI** | **se publica** (§6.1) | se deriva de la propia LST del compuesto, sin insumos añadidos |
| **RSEI** | **retirado** | mide un *nivel*, no una diferencia, así que no absorbe el cambio de sensor de 2013: el escalón instrumental es siete veces mayor que la tendencia de fondo y sin corregirlo el índice aparentaba mejorar donde empeora |
| **Área verde por habitante** y **ODS 11.3.1** | **retirados** | el numerador lo medimos nosotros y es firme, pero el denominador —población— cambia el veredicto según la fuente: GHS-POP y WorldPop discrepan en signo en dos ciudades y hasta un factor 4 en magnitud |
| **Índices de cobertura** (sellado urbano, razón verde/construido, índice térmico de la cobertura, tasas de consumo de suelo y deforestación) | **retirados** | sellado urbano y razón verde/construido son la misma medida invertida (ρ = −0.90) y el índice térmico no guarda relación con lo urbano (ρ = −0.02); lo encabezan las tres ciudades no amazónicas porque mide el bioma, no la ciudad |
| **HVI por manzana** | no calculable | el protocolo ARSET exige censo INEI a nivel de manzana, que no está disponible |
| **Regla 3-30-300** y **ODS 11.7.1** | no calculables | exigen inventario de espacio público; OSM no tiene cobertura suficiente en estas 15 ciudades |
| **Métricas de paisaje**, **ICAU**, **ODS 11.6.2 / 15.3.1 / 6.6.1** | fuera de alcance | contexto ambiental; no añaden dimensión térmica ni explican la SUHI |

Los no calculables **no se aproximan con sustitutos**: un HVI sin censo de manzana
o un 11.7.1 sin espacio público serían números con nombre de indicador y sin el
contenido que ese nombre promete. Los retirados quedan archivados —código y
productos— en `_retirado_indices_derivados/`, con la razón de cada uno.

**Advertencia sobre los índices compuestos.** Cuantas más dimensiones se agregan
en un solo número, más difícil es saber qué lo está moviendo. El RSEI combinaba
verdor, humedad, calor y sequedad, y este protocolo ya analiza **por separado**
NDVI, WET, LST y la fracción impermeable, que son precisamente esas cuatro. Cuando
un índice compuesto y las variables que lo componen discrepan, mandan las
variables; ese fue el argumento para retirarlo y no para corregirlo una vez más.

#### 6.5.1. Capacidad de enfriamiento del verde urbano

Responde la pregunta que un municipio puede accionar: **si se conserva o se
planta verde dentro de la ciudad, cuánto enfría y hasta dónde llega**.

- **CEV** (°C): LST mediana del dominio impermeable menos la del **verde
  intraurbano**, ambos dentro de la huella urbana del año (superficie impermeable dilatada
  300 m). No es el SUHI: el SUHI contrasta la ciudad con el bosque de referencia
  **exterior**, y la CEV con el verde que sobrevive **dentro**, cuyo enfriamiento
  está amortiguado por el entorno construido. La CEV es por eso sistemáticamente
  menor, y esa diferencia es información.
- **Distancia de influencia** (m): punto de giro de la curva LST-distancia,
  donde la temperatura deja de subir al alejarse del parche.
- **Amplitud** (°C): cuánto sube la LST entre el borde del parche y ese punto.

**Por qué se mide por parche y no desde «el verde» en bloque.** La primera
implementación tomaba la distancia al píxel verde más cercano fuese cual fuese, y
la curva resultante **crecía de forma monótona hasta 900 m sin aplanarse**:
alejarse de todo lo verde es lo mismo que adentrarse en el núcleo denso, de modo
que lo que se medía era el gradiente de densidad urbana, no el efecto del parche.
Asignando cada píxel impermeable al **parche que realmente lo influye** —una sola
transformada de distancia con índices da a la vez distancia y parche más
cercano—, cada curva recupera su punto de giro. Se exige un mínimo de 1 ha por
parche y de 30 píxeles por anillo.

**Resultados.** Mediana global **+3.52 °C**, con un rango entre ciudades de
+0.94 a +4.70 °C, y distancia de influencia mediana **210 m** (90–450 m), que cae
dentro de lo que reporta la literatura para verde urbano.

| Ciudad | CEV (°C) | Influencia (m) | Tendencia CEV |
|---|---:|---:|---|
| Iquitos | +4.70 | 270 | +0.014 °C/año n.s. |
| Puerto Maldonado | +4.28 | 210 | **+0.019 °C/año** |
| La Merced | +4.17 | 210 | **+0.033 °C/año** |
| Bagua Grande | +4.10 | 120 | **−0.028 °C/año** |
| Yurimaguas | +4.02 | 210 | **+0.035 °C/año** |
| Jaén | +3.99 | 210 | −0.017 °C/año n.s. |
| Pucallpa | +3.65 | 150 | −0.003 °C/año n.s. |
| Tingo María | +3.52 | 150 | −0.012 °C/año n.s. |
| Satipo | +3.20 | 330 | **+0.014 °C/año** |
| Tarapoto | +3.12 | 330 | **+0.025 °C/año** |
| Tocache | +2.56 | 450 | **+0.033 °C/año** |
| Moyobamba | +2.10 | 135 | **+0.018 °C/año** |
| Rioja | +1.88 | 120 | **+0.010 °C/año** |
| Nueva Cajamarca | +1.85 | 270 | **+0.022 °C/año** |
| Chachapoyas | +0.94 | 90 | **+0.029 °C/año** |

La CEV **crece** de forma significativa en 10 de las 15 ciudades y solo cae en
una (Bagua Grande). Es coherente con el resto del protocolo y no es una buena
noticia: si el impermeable se calienta más rápido que el verde que le queda al lado,
el contraste entre ambos aumenta aunque el verde no mejore.

**Dos límites que hay que declarar.** Primero, es **asociación espacial, no un
experimento**: un parche grande suele estar donde ya había condiciones distintas
—agua, topografía, menor densidad— y parte del contraste puede venir de ahí.
Segundo, alrededor del 40 % de los parches **no alcanzan punto de giro** dentro
de los 900 m evaluados; su distancia queda censurada y se reporta como tal en la
columna `n_parches_sin_giro`, no se rellena con la cota.

Implementado en `build_cev.py`. Salidas: `<ciudad>/cev.csv`,
`<ciudad>/cev_perfil.csv` con la curva por parche y anillo, `<ciudad>/cev.json`,
`cev_multiciudad.csv` y `cev_FUENTES.json`.

## 7. Control de calidad: cascada de filtros y descarte

Principio rector: la calidad se controla en **cuatro niveles consecutivos** —
escena, píxel, compuesto anual y resultado final — y **toda exclusión queda
registrada con su motivo** (ninguna imagen ni año "desaparece" en silencio).
El control efectivo NO es el filtro de escena sino los niveles píxel y
compuesto: en una escena Landsat de 185×185 km la ciudad ocupa una fracción
mínima, de modo que el `CLOUD_COVER` global es un proxy pobre de la nubosidad
sobre el objetivo (una escena 50 % nubosa puede estar despejada sobre la ciudad
y viceversa).

### 7.1. Nivel escena — cuándo una imagen NO entra a la colección

| Sensor | Se descarta la escena si... | Justificación |
|---|---|---|
| Landsat 5–9 | no es **Tier 1 / Collection 2 Level 2** (Tier 2 tiene degradación radiométrica o geométrica) | calidad orbital |
| Landsat 5–9 | `CLOUD_COVER ≥ 40 %` | umbral **laxo deliberado**: solo elimina escenas globalmente inutilizables; en la Amazonía las escenas parcialmente despejadas aportan los únicos píxeles válidos de una temporada. No se relaja por encima de 40 % en la corrida estándar |
| Landsat 5–9 | su footprint no intersecta el AOI (`filterBounds` sobre el polígono, nunca path/row fijo) | evita perder escenas del solape orbital |
| Sentinel-2 | `CLOUDY_PIXEL_PERCENTAGE ≥ 35 %` | umbral más flexible por la revisita de 5 días |
| MODIS/VIIRS | *(no hay filtro de escena)* — imagen diaria global; todo el control es por píxel (QC) | el compuesto anual con QC absorbe los días nubosos |
| ECOSTRESS | hora de paso fuera de la **noche profunda** (22–05 h local); o **mediana de escena** fuera del rango físico nocturno (20–24 °C en selva baja, **ajustado por altitud**, §7.9) = bruma no detectada por la máscara de nube; o **cobertura del núcleo urbano < 85 %** (una escena que solo roza la ciudad da SUHI no representativo, hasta −2.7 °C) | §10.3 |
| ASTER | nubosidad de metadato ≥ 20 %; y por píxel el modo de nube físico (§10.4) | archivo discontinuo; QA insuficiente por sí solo |

### 7.2. Cribado físico por escena (día) — el control que el QA por píxel no da

El enmascarado por píxel detecta la nube densa, pero **no la nube fina ni la
bruma**: el píxel conserva un valor aparentemente válido, varios grados por
debajo de la superficie real, y contamina el compuesto sin que nada lo delate.
Esa es la razón de fondo por la que años enteros terminaban descartados *después*
de componer, cuando el daño ya estaba hecho.

La solución es la misma que ya se aplica de noche en ECOSTRESS y ASTER (§10.3,
§10.4): **evaluar la escena completa sobre el AOI y descartarla antes de
componer**, en vez de juzgar el año a posteriori. Trasladada a la fase diurna
(`landsat.screen_scene`), la escena se rechaza si:

| Criterio | Umbral (tierra baja) | Qué detecta |
|---|---|---|
| **Mediana de escena** sobre el AOI | fuera de 27–45 °C, **ajustada por altitud** (§7.9) | criterio primario: tanto el velo como la nube parcial deprimen la temperatura |
| **Contraste** (p95 − p05) | fuera de 4–20 °C | secundario: distingue el tipo de contaminación |
| Cobertura del AOI para aplicar el contraste | ≥ 50 % | evita falsos positivos (ver abajo) |

**Las dos firmas de contaminación**, verificadas sobre los 41 años de Iquitos:

- **Velo total** — la mediana cae *y* el contraste **colapsa**. Caso 1992:
  mediana 23,4 °C y contraste 4,7 °C, con un rango intercuartílico de **1,3 °C**,
  físicamente imposible en una escena que contiene ciudad, bosque y río.
- **Nube parcial** — la mediana cae pero el contraste **se dispara**, porque
  mezcla topes de nube con superficie despejada. Caso 1990: contraste 30,8 °C
  entre 11,9 y 42,7 °C.

Los 31 años publicables de Iquitos caen en una banda estrecha —contraste
5,2–11,6 °C, mediana 29–35 °C—, y de ahí salen los límites, con margen.

**Por qué la mediana es el criterio primario y el contraste solo secundario.** Una
escena de cobertura parcial es homogénea *por ser pequeña*, no por estar velada:
al aplicar el contraste sin guarda de cobertura se descartaba en 1994 —año
publicable— una escena de mediana 32,6 °C perfectamente sana. Por eso el
contraste solo se evalúa cuando la escena cubre al menos la mitad del AOI.

**Efecto verificado** (Iquitos, escenas que pasan / totales):

| Año | Estado previo | Antes | Después | Escenas descartadas |
|---|---|---|---|---|
| 1992 | `insuficiente_escenas` | 2 | **0** | ambas: una de mediana 24,1 °C, otra velada (contraste 3,9) |
| 1990 | `descartado_fisica` | 5 | **3** | dos topes de nube (medianas 14,6 y 14,8 °C) |
| 2007 | `descartado_fisica` | 9 | **6** | tres de mediana 22–27 °C |
| 1994 | `publicable` | 9 | **8** | solo la escena 100 % enmascarada |
| 2020 | sano | 10 | **9** | una de mediana 26,6 °C |

El cribado es agresivo con lo contaminado e inocuo con lo sano, que es la
condición para que sirva. Nótese que **1992 sigue sin ser recuperable**: dos
escenas de filas WRS distintas, que ni se solapan, con 33 % de cobertura y 99,3 %
de píxeles de una sola observación. El valor del cribado está en los años que sí
tienen escenas suficientes y hoy quedan invalidados por unas pocas contaminadas.

**Qué se gana al reprocesar (Iquitos, verificado):**

| Año | Referencia de bosque | SUHI A | Bandera |
|---|---|---|---|
| 2007 | 23,9 → **32,4 °C** | 12,7 → **8,7 °C** | `descartado_fisica` → `descartado_cobertura` |
| 1990 | 24,7 → **41,4 °C** | −3,9 → +6,3 °C | `descartado_fisica` → `descartado_cobertura` |

En **2007** el cribado hace exactamente lo previsto: la referencia de bosque pasa
de 23,9 °C —ocho grados por debajo de lo normal, la firma de la contaminación— a
32,4 °C, el valor de los años sanos, y el SUHI baja de un implausible 12,7 a
8,7 °C. En **1990**, en cambio, corregir el signo no basta: al retirar las dos
escenas de tope de nube quedan tres y la cobertura cae al 24 %, de modo que los
píxeles supervivientes quedan sesgados hacia el día más caluroso y la referencia
se va a 41,4 °C, tampoco física para bosque amazónico.

La lección operativa es que **el cribado corrige la contaminación pero no fabrica
observaciones**: cuando el año no tiene suficientes escenas limpias, el resultado
correcto es que quede excluido. Lo que cambia —y es lo que importa— es el motivo:
esos años pasan de `descartado_fisica` (el dato estaba contaminado) a
`descartado_cobertura` (no hay dato suficiente), que es un diagnóstico honesto y
auditable en vez de un valor sin sentido físico.

Una escena sin ningún píxel válido (100 % enmascarada) devuelve estadísticos
nulos; se sustituyen por un centinela que la hace fallar el cribado, en vez de
romper la evaluación de la colección entera.

**Cómo se evalúa el cribado, y por qué importa.** El cribado se resuelve **una
sola vez** y devuelve una colección filtrada por lista de identificadores. La
alternativa aparentemente natural —devolver `col.map(cribar).filter(...)`— arrastra
un `reduceRegion` **por escena** que se vuelve a evaluar en cada uso posterior
(compuesto, descarga, estadística zonal), y en los años con ~20 escenas dispara
`Too many concurrent aggregations` (429) tumbando el año completo. Verificado: con
esa forma, los años 2022–2025 de Iquitos fallaban íntegros; con la evaluación
única, los mismos años se resuelven en 11–19 s. Las dos reducciones por escena
(percentiles y cobertura) se combinan además en una sola, que era la otra mitad
del coste.

**Un año que falla no debe pisar el dato previo.** El reporte fusiona cada corrida
con las anteriores para que una corrida parcial no borre lo ya calculado; los años
con error quedan ahora **excluidos de esa fusión**. Sin esa salvaguarda, un fallo
transitorio de la plataforma —un 429— sustituye una serie válida por filas vacías:
verificado, una corrida con 429 dejó 21 años de Iquitos sin dato, y hubo que
restaurar desde respaldo. El fallo de la plataforma es inevitable y aceptable; que
destruya trabajo válido, no.

### 7.3. Nivel píxel — cuándo un píxel NO entra al compuesto

**Landsat — QA_PIXEL (bitmask):** se descartan los píxeles con cualquiera de
estos bits activos —el bit de cirros solo existe operativamente en L8/9— **y
además los de confianza media/alta**, que son los que atrapan la nube fina que
los bits binarios dejan pasar: confianza de nube (bits 8–9), de sombra (10–11) y
de cirros (14–15, solo L8/9). Estos bits estaban tabulados en el protocolo pero
no se aplicaban en el código; ahora sí.

| Bit | Significado | Acción |
|---|---|---|
| 0 | Fill (sin dato) | descartar |
| 1 | Nube dilatada | descartar |
| 2 | Cirro (solo L8/9) | descartar |
| 3 | Nube | descartar |
| 4 | Sombra de nube | descartar |
| 7 | Agua | excluir de las máscaras SUHI (se analiza aparte, §10.5) |

**Landsat — ST_QA:** se descartan los píxeles con incertidumbre térmica
`ST_QA·0.01 ≥ 5 K` (proximidad a nube, baja transmitancia atmosférica o ángulo
de visión extremo). LST fuera del rango físico (−5, 70) °C → descartada.

**MODIS — QC_Day / QC_Night (bitmask):**

| Bits | Significado | Día | Noche |
|---|---|---|---|
| 0–1 | calidad obligatoria | solo `00` (buena) | `00` o `01` (**relajado**: exigir `00` descarta toda la banda nocturna en la Amazonía nubosa) |
| 6–7 | error de LST | `00`/`01` (≤ 2 K) | `00`/`01` (≤ 2 K) |

**Sentinel-2:** máscara combinada QA60 (bits 10–11: nube/cirro) + SCL (clases
3, 8, 9, 10, 11: sombra, nube media/alta, cirro, nieve) + s2cloudless
(probabilidad > 40–60 %).

**ECOSTRESS:** solo calidad Best/Nominal, `cloud = 0`, y compuesto por
**mediana por píxel** (la media es vulnerable a bruma residual, §10.3).

**ASTER:** máscara de nube en dos modos — `qa0` (solo QA=0, limpio pero deja
22–40 % del AOI) o `fisico` (**recomendado**: piso de LST nocturna ≥ 18 °C en
selva baja, **ajustado por altitud** (§7.9) + descarte de clases QA de nube),
porque AST_08 no viene libre de nubes y las nubes finas frías (~11 °C sobre
bosque nocturno) inflan el SUHI vía la referencia (§10.4).

### 7.4. Nivel compuesto anual — mínimos de muestra

- Compuesto Landsat anual: mínimo **3 escenas útiles** en el año y ≥ 2
  observaciones válidas por píxel; la banda `count` se exporta siempre para
  auditar el soporte de cada píxel.
- Compuestos MODIS/VIIRS anuales: el muestreo diario garantiza N grande; se
  reporta la fracción de días válidos (Iquitos: cobertura media por imagen ~19 %
  de día y ~2 % de noche — por eso el compuesto anual es imprescindible).
- Compuestos nocturnos ECOSTRESS/ASTER: solo escenas que superan §7.1,
  compuestas por mediana de **anomalías por noche** (ECOSTRESS) o mediana
  climatológica multianual (ASTER).

### 7.5. Nivel resultado final — cuándo un año NO se reporta

Cascada de decisión por año y ciudad (la bandera queda en
`reporte_calidad.json`):

| Orden | Condición | Bandera | Efecto |
|---|---|---|---|
| 1 | < 3 escenas útiles | `insuficiente_escenas` | el año no produce SUHI |
| 2 | `SUHI_A ≤ 0` **o** LST de bosque < umbral físico | `descartado_fisica` | el año se descarta aunque tenga cobertura (el valor no es físico) |
| 3 | cobertura válida < 40 % | `descartado_cobertura` | el año no produce SUHI |
| 4 | cobertura 40–60 %, controles físicos superados | `cobertura_baja_limpio` | **se reporta con advertencia; NO entra en tendencias** |
| 5 | cobertura ≥ 60 % en ambas | `valido` | entra a la serie |
| 6 | cobertura ≥ 90 % en ambas | `publicable` | único nivel usado para difusión y tendencias |

**El nivel diagnóstico `cobertura_baja_limpio` y por qué existe.** Al activar el
cribado por escena (§7.2) la cobertura baja de forma sistemática, y años cuyo
*valor mejoró* quedaban descartados junto a años cuyo dato sencillamente no
existe. No es lo mismo: Iquitos 1991 pasó de un SUHI contaminado de 2,53 °C a
**4,89 °C** —coherente con sus vecinos (1989: 6,36 · 1993: 5,01 · 1994: 5,36)—
con la cobertura urbana cayendo de 70 % a 49 %; Iquitos 1992, en cambio, tiene
19 % de cobertura y sus dos escenas rechazadas. Agrupar ambos bajo
`descartado_cobertura` pierde información real.

Estos años se grafican con marcador hueco, se discuten y se anexan, pero quedan
**fuera del Mann-Kendall y de la pendiente de Sen**, que siguen exigiendo
`publicable`. En las 15 ciudades el nivel recupera 15 registros año-serie
(Iquitos 1991 y 1998, Jaén 2014, Moyobamba 2020, Nueva Cajamarca 2011 y 2019,
Yurimaguas 2002, y sus equivalentes en las series MapBiomas y DW).

**Por qué NO se bajó el umbral general de cobertura.** Era la alternativa obvia y
se descartó con evidencia. Primero, **no hay sesgo temporal que corregir**: la
fracción de años que pasan el 60 % es prácticamente igual en el tramo histórico y
en el moderno en 13 de las 15 ciudades (bagua_grande 13/13 y 10/10, la_merced
15/15 y 10/10, tingo_maría 15/15 y 10/10); solo Iquitos y Jaén muestran hueco
histórico. Segundo, **la tendencia es robusta al umbral**: en Iquitos da
+0,62 °C/década al 60 %, +0,60 al 55 % y +0,64 al 45 %, una variación muy por
debajo de la incertidumbre del estimador. Y tercero, relajar el umbral general
admitiría años flojos **sin cribar** en el resto de la serie, que es donde el
filtro por escena aún no se ha aplicado. El nivel diagnóstico conserva la
información sin debilitar el estándar de lo publicable.

La justificación del umbral de cobertura: los huecos por nube dentro de las
máscaras reducen la muestra (inestabilizan mediana y sobre todo el P95 del
Método C) y, si son espacialmente sistemáticos —nube sobre el núcleo urbano
más cálido, o nube fina no detectada que rebaja la LST— **sesgan la SUHI hacia
la subestimación**; un compuesto con la zona urbana muy perforada no es fiable
aunque tenga muchos píxeles válidos en términos absolutos.

### 7.6. Trazabilidad del reporte

Por cada año y ciudad el reporte documenta:

- **Inventario de escenas** usadas: cada producto debe poder rastrearse a las
  escenas que lo componen (fecha, hora, satélite, fracción válida del AOI tras
  QC, usada/excluida y motivo). Landsat: `inventario_escenas.csv` (`scene_id`,
  sensor, fecha, hora UTC `SCENE_CENTER_TIME`, WRS-2 path/row, `CLOUD_COVER`,
  `CLOUD_COVER_LAND`). MODIS: `modis_scene_inventory.csv`
  (`run_modis_inventory.py`; por imagen-día: fecha, Terra/Aqua, hora de paso,
  píxeles válidos día/noche). ECOSTRESS/ASTER: inventario por noche emitido por
  sus procesadores de producto nocturno.
- **Procesamiento de nubes** aplicado por sensor (bits, umbrales, escalas).
- **Cobertura válida** de LST sobre las máscaras urbana y de bosque, y la
  bandera de calidad resultante de la cascada §7.4.
- **Control de plausibilidad física** (`descartado_fisica`): descarta el año si
  `SUHI_A ≤ 0` (la SUHI diurna urbano−bosque es positiva por definición) o si la
  LST de referencia del bosque cae por debajo de un umbral físico. Ambas señales
  delatan nube/sombra residual no filtrada por QA_PIXEL, típica en años con pocas
  escenas de temporada húmeda y `count/píxel = 1` (sin mediana temporal que
  descarte la mirada contaminada). Caso testigo: Iquitos 1990 (5 escenas ene–may,
  LST mediana 21.5 °C, SUHI A = −4.2 °C). Se aplica antes que la cobertura porque
  el valor, aunque "cubierto", no es físico.

  **Umbral de LST de bosque: anomalía fría relativa al propio sitio.** El año se
  descarta si la LST de referencia del bosque cae más de **3 °C por debajo de la
  mediana de su propia ciudad**, con un piso duro de `12 °C`:

  `ref_min(°C) = máx(12, mediana_ciudad(ref_bosque) − 3)`

  Se exige un mínimo de 8 años con dato para estimar esa mediana; por debajo de
  eso se cae al umbral absoluto corregido por altitud que se describe más abajo.
  Parámetros en `config.ref_lst_min_relativo()`; `reflag_fisico.py --todas`
  re-clasifica la serie completa desde `reporte_calidad.json` sin re-descargar
  productos y, al no necesitar la elevación, sin conectarse a Earth Engine.

  *Por qué es relativo y no absoluto.* Hasta la versión anterior el umbral era
  un nivel absoluto de `27 °C` corregido por un gradiente de −6.5 °C/km sobre la
  cota de 150 m. Se sustituyó por dos razones medidas sobre las 34 series:

  1. **No medía nube, medía altitud.** La correlación de Spearman entre la LST
     mediana del bosque de referencia y el porcentaje de años descartados es
     **−0.96**, y de 342 descartes **341 lo eran por el umbral de referencia** y
     solo 1 por `SUHI_A ≤ 0`. Las ciudades frías perdían la serie entera por
     estar frías: Oxapampa 100 % de los años descartados, Villa Rica 97 %. La
     corrección por gradiente mitigaba el síntoma donde se conocía la elevación,
     no la causa.

  2. **Cribaba por la componente que la resta ya cancela.** La SUHI es una
     *diferencia dentro de la misma escena*, y de ahí viene su robustez. Li et
     al. (2023, *Remote Sensing of Environment* 295:113650), sobre 511 ciudades
     y >250 000 escenas Landsat reconstruidas, reporta un error de LST de ~3 °C
     —comparable a la propia SUHI— y aun así un error mucho menor en la SUHI y
     en su tendencia, *"probably because the Is calculation (i.e., the difference
     between urban and rural mean LSTs) significantly offsets the influence of
     weather systems"*. Filtrar por el **nivel absoluto** de la referencia rural
     elimina precisamente lo que la resta neutraliza sola.

  La nube residual no se manifiesta como un nivel bajo en términos absolutos
  sino como una **anomalía fría del sitio respecto de sí mismo**, que es lo que
  el criterio vigente mide. El valor de 3 °C equivale a ~3.5 veces la desviación
  estándar interanual medida (σ = 0.86 °C sobre las series, sin tendencia), de
  modo que la variabilidad climática legítima no activa el descarte.

  *El cambio no es solo una relajación.* En ciudades frías recupera serie
  (Oxapampa 0 → 36 años utilizables; Villa Rica → 38), pero en ciudades cálidas
  **endurece** el criterio: Tarapoto descarta 1994 y 2011 (referencia 27.4 y
  27.3 °C) que el umbral absoluto de 27 °C admitía, porque frente a su propia
  mediana de 30.5 °C son anomalías de −3.1 y −3.2 °C. El guardarraíl
  `SUHI_A > 0` y el piso duro de 12 °C se mantienen sin cambio.

  *Verificación de sesgo de selección.* Una prueba de Mann-Whitney entre los
  años retenidos y los descartados no detecta sesgo hacia años cálidos: la
  diferencia de medianas es de +0.19 °C y resulta significativa (p<0.05) en
  **0 de 16** ciudades contrastadas.

  *Sesgo por relieve, descartado con dato.* Li et al. (2023) y Zhou et al.
  (2014, *Scientific Reports* 4:4798) excluyen de la referencia rural los
  píxeles que se salen de ±50 m de la cota urbana, para que el gradiente
  adiabático no entre en la resta como si fuera isla de calor. Aquí esa
  restricción se cumple de hecho: la máscara `bosque_ref_fijo` ya impone una
  banda altitudinal (±150 m en selva baja, ±300 m en selva alta, §13), y la
  diferencia de cota **medida** entre el dominio impermeable y el bosque de
  referencia sobre las 15 ciudades con DEM en disco tiene mediana de **28 m** y
  máximo de **54 m** (descontando 25 m de dosel, porque el GLO-30 es un DSM y
  sobre bosque mide la copa). El sesgo implicado en la SUHI es de **0.18 °C de
  mediana y 0.35 °C como máximo**, frente a una SUHI de ~5 °C. Y por ser el AOI
  fijo, ese desplazamiento es **constante por ciudad**: afecta al nivel, no
  puede generar una tendencia. Script: `run_dem_export.py` para el DEM.
- Valores SUHI por método y LST de referencia del bosque.

Formatos: `reporte_calidad.json`, `resumen_anual.csv`, `inventario_escenas.csv`,
`REPORTE.md`.

### 7.7. Composición temporal del compuesto anual: qué días y meses lo forman

El compuesto anual de LST no se construye con "el año", sino con las escenas
concretas que sobrevivieron a la cascada de filtros, y esas escenas caen en días y
meses distintos cada año. Hasta ahora la serie solo registraba **cuántas** eran
(`n_escenas_landsat`); ahora registra **cuáles**, con la fecha de cada una.

No es un dato de archivo. En un clima con estación seca marcada, un año compuesto
mayoritariamente con escenas de julio y otro con escenas de febrero **no son
comparables**, y si esa composición deriva a lo largo de la serie, la LST anual
cambia sin que la superficie lo haga. Sin las fechas no hay manera de comprobarlo.

Por ciudad y año se registran: la **lista completa de fechas**, los meses
presentes y su conteo, el primer y último paso, el día juliano mediano con sus
percentiles 25 y 75, la amplitud en días, la **fracción de escenas en estación
seca** de la subregión (`config.DRY_SEASON_MONTHS`), el reparto por sensor, la
nubosidad media y la hora local media del paso.

Las cuatro columnas más útiles —`fechas_escenas`, `meses_escenas`, `doy_mediano`
y `frac_estacion_seca`— se copian además a las series anuales
(`resumen_anual_mapbiomas.csv` y `resumen_anual_dw.csv`), de modo que un año pueda
auditarse sin abrir otro fichero.

**Contraste de deriva estacional.** Se ajusta Mann-Kendall + Sen a la fracción en
estación seca y al día juliano mediano frente al año. Resultado sobre las 15
ciudades y 6 647 escenas:

| Contraste | Ciudades con tendencia significativa (p < 0.05) |
|---|:---:|
| Fracción de escenas en estación seca | **1 de 15** (solo Yurimaguas, p = 0.040) |
| Día juliano mediano | **0 de 15** |

**La composición estacional del muestreo es estable en 14 de 15 ciudades.** Es un
resultado negativo, y es exactamente el que hacía falta: descarta en buena medida
que la tendencia de LST observada en §12.4 —incluido el calentamiento del bosque
de referencia— sea un artefacto de que el muestreo se haya ido corriendo hacia los
meses secos. Yurimaguas queda marcada, y su serie debe leerse con esa advertencia.

Implementado en `build_serie_anual_escenas.py`. Salidas:
`<ciudad>/serie_anual_escenas.csv`, `<ciudad>/serie_anual_escenas.json` (con la
deriva y un aviso explícito si es significativa),
`serie_anual_escenas_multiciudad.csv` y `serie_anual_escenas_FUENTES.json` con
sello de procedencia (§12.3).

### 7.8. Hora de adquisición: los cinco sensores, en hora de Perú

§7.7 registra **qué días** componen el año en Landsat. Esta sección lo extiende
a los cinco sensores y añade la **hora**, que en un análisis térmico no es un
metadato sino la variable que decide en qué punto de la curva diurna se mide la
superficie: dos observaciones del mismo día a las 10:00 y a las 13:00 no son
comparables, y la deriva orbital de MODIS (§10.1) demostró que ese sesgo puede
instalarse sin que nadie lo advierta.

**Todas las horas se expresan en la zona horaria de Perú (UTC−5)**, y llegar a eso
exige tratar los sensores por separado:

| Sensores | Qué guarda la fuente | Conversión |
|---|---|---|
| Landsat, ASTER, ECOSTRESS | el **instante UTC** del paso | `civil = UTC − 5 h`, exacta |
| MODIS, VIIRS | la **hora solar local** (`Day/Night_view_time`, `View_Time`) | `civil = solar − lon/15 − 5`, con la longitud del centroide del AOI |

La segunda fila importa más de lo que parece. La hora solar local no coincide con
la civil: difieren según la separación entre el meridiano del lugar y el de la
zona horaria. Para Iquitos (−73.25°) la corrección es de **−7 minutos**; para las
ciudades al oeste del meridiano −75° va en sentido contrario. Sin aplicarla, poner
la hora de MODIS junto a la de Landsat mezcla dos definiciones distintas de "hora
local". Cada fila declara su `base_horaria`.

**Precisión de minuto: se vuelve a la fuente de cada sensor.** El inventario
multisensor normaliza `hora_local` a hora **entera**, de modo que tomarla de ahí
daba a Landsat y ASTER un rango horario de 0.00 h — un artefacto de redondeo, no
un paso realmente constante. Se leen por tanto el instante UTC completo del
inventario de escenas (Landsat) y el campo `hora_utc` de los inventarios de ASTER
y ECOSTRESS. Donde la fuente no guarda minutos —el inventario nocturno antiguo de
ECOSTRESS— se declara explícitamente en `base_horaria` en vez de aparentar una
precisión que no existe.

**Lo que revela el resultado** (Iquitos, 2020, hora de Perú):

| Sensor y fase | Hora mín. | Hora máx. | Rango | Lectura |
|---|---|---|---:|---|
| Landsat día | 10:01 | 10:03 | 0.03 h | heliosíncrona fija |
| ASTER día | 10:19 | 10:20 | 0.02 h | fija |
| ASTER noche | 22:26 | 22:27 | 0.02 h | fija |
| VIIRS día | 12:53 | 13:41 | 0.8 h | heliosíncrona |
| MODIS día | 09:41 | 14:11 | 4.5 h | Terra y Aqua combinados |
| **ECOSTRESS día** | **06:38** | **17:19** | **10.7 h** | órbita precesante de la ISS |

Los 10.7 h de ECOSTRESS son la confirmación numérica de lo que §10.3 advierte:
ese sensor **muestrea casi once horas distintas del día**, así que su producto es
un compuesto y no una serie temporal, y cualquier comparación con Landsat debe
declarar la diferencia de hora de paso.

Implementado en `build_horas_adquisicion.py`. Salidas: por ciudad,
`horas_adquisicion_anual.csv` —año × sensor × fase, con número de observaciones,
horas mínima, máxima y mediana, rango, meses y la **lista explícita
`hora,día,mes`** de cada adquisición (completa hasta 60 observaciones anuales;
por encima remite al fichero largo, porque MODIS y VIIRS tienen cientos)—;
`adquisiciones_multisensor.csv` con **una fila por adquisición** (386 735 en
total) para auditar cualquier valor; `horas_adquisicion_multiciudad.csv` y
`horas_adquisicion_FUENTES.json` con la conversión documentada y sello de
procedencia (§12.3).

**Cómo llega esto al reporte.** Los sensores con pocas escenas al año —Landsat,
ASTER, ECOSTRESS— se listan adquisición por adquisición (tablas 2b y 2d), que es
lo que permite auditar una fecha concreta sin salir del reporte. Para **MODIS y
VIIRS** esa lista tendría entre cien y setecientas entradas por año, así que van
en una tabla propia (**2e**) al nivel que sí es legible y responde la misma
pregunta: **año, fase, número de observaciones, hora mínima / mediana / máxima del
paso y cuántas escenas aportó cada mes**. El día exacto de cada una sigue en
`adquisiciones_multisensor.csv`, que es el fichero de auditoría.

### 7.9. Corrección por altitud de los umbrales físicos (noche)

Todo umbral de LST absoluta usado como criterio de contaminación está calibrado
para **tierra baja amazónica** (~150 m) y debe corregirse por el **gradiente
térmico ambiental** (~6,5 °C/km) antes de aplicarse a ciudades de altura; de lo
contrario descarta dato genuinamente frío como si fuera nube.

> **Alcance de esta sección.** Esta corrección **ya no se aplica de día**. El
> umbral diurno de referencia de bosque dejó de ser absoluto: pasó a ser una
> **anomalía fría relativa a la mediana de la propia ciudad** (−3 °C, §7.5), que
> es inmune a la altitud por construcción y no necesita gradiente ninguno. La
> corrección por altitud se conserva **solo para los umbrales nocturnos**, que
> siguen siendo absolutos porque no son diferencias. El ajuste diurno queda
> documentado aquí por trazabilidad de las versiones anteriores y sigue en el
> código como respaldo (`config.ref_lst_min_plausible()`) para las ciudades con
> menos de 8 años de dato, donde la mediana del sitio no es estimable.

| Umbral | Base (tierra baja) | Ajuste | Piso duro |
|---|---|---|---|
| ~~Referencia de bosque diurna~~ | ~~27 °C~~ | **sustituido por anomalía relativa (§7.5)** | 12 °C |
| Piso de nube nocturno ASTER | 18 °C | −6,5 °C/km sobre 150 m | 0 °C |
| Rango de mediana de escena nocturna | 18–28 °C (ASTER) / 20–24 °C (ECOSTRESS) | ídem (se desplaza, conserva el ancho) | 0 °C |

Efecto verificado: con el piso fijo de 18 °C, **Chachapoyas (2444 m) daba
fracción despejada 0,000 en todas las noches** → 0 escenas usables → sin
producto nocturno; con el piso ajustado (3,1 °C) las medianas reales de escena
(9–13 °C) pasan el filtro y la ciudad produce serie nocturna (ECOSTRESS: 0 → 11
noches usables). Igual en La Merced (1464 m). La elevación mediana del AOI se lee
de `reporte_calidad.json` (`config.city_elev_m`), y los umbrales efectivos se
imprimen y registran en cada corrida. El guardarraíl `SUHI_A > 0` y los pisos
duros siguen atrapando contaminación gruesa a cualquier altitud.

**Excepción: valles secos interandinos (Jaén, Bagua Grande).** La corrección
supone el perfil térmico húmedo estándar, que **no** describe un valle en sombra
orográfica: el aire descendente lo hace anómalamente **cálido para su altitud**.
Aplicarles el gradiente desplaza la ventana por debajo de su régimen real y
descarta justamente las noches buenas — verificado en el inventario ECOSTRESS de
Jaén (1000 m): con ventana corregida entraban 4 de 36 escenas, pese a que sus
medianas de escena llegan a 22 °C. Por eso estas ciudades **conservan los
umbrales de tierra baja** (`config.DRY_VALLEY_CITIES`). Son las mismas que ya
llevan `referencia_no_homologable` por su referencia de bosque seco (§4.4). El
criterio general se mantiene: el umbral debe representar el régimen térmico real
de la ciudad, que la altitud explica en la montaña húmeda pero no en el valle
seco. Contraste de control: en las ciudades montanas húmedas la corrección centra
bien la ventana (Moyobamba 28 escenas aceptadas, Tarapoto 27, Chachapoyas 12).

### 7.10. Cuántos años válidos hace falta, y a qué análisis alcanza cada ciudad

El criterio de años válidos (§7.5) dice qué año entra. Esta sección dice **cuántos
hacen falta**, y la respuesta no es una sola cifra: depende de qué pregunta se le
haga a la serie. Un umbral único de «≥10 años» confunde el nivel multianual —que
se estima bien con pocos años— con la comparación década a década, que no.

**Las dos constantes del problema, medidas y no supuestas.** Sobre las series del
estudio, la desviación estándar interanual del SUHI *sin tendencia* es
**σ = 0.86 °C** (mediana entre ciudades) y la autocorrelación de orden 1 de los
residuos de Theil-Sen, calculada solo sobre pares de años consecutivos, es
**r₁ = +0.162**. La persistencia infla la varianza de una media por
**f = (1+r₁)/(1−r₁) = 1.39**, de modo que el tamaño de muestra efectivo es
`n_ef = n·(1−r₁)/(1+r₁)`.

> **Corrección respecto de versiones anteriores.** La justificación previa del
> «≥10 años» suponía σ ≈ 1.17 °C y años independientes. Ambos supuestos eran
> inexactos y en direcciones opuestas: la σ real es menor (0.86) y la
> persistencia penaliza (×1.39). Casi se cancelan —el error estándar con 10 años
> sale 0.32 °C frente al objetivo de 0.37— así que **el umbral de 10 años
> sobrevive, pero el argumento que lo sostenía era equivocado** y queda
> sustituido por este.

**Salto mínimo detectable entre dos bloques** de k₁ y k₂ años válidos, con
α = 0.05 bilateral y potencia 0.80:

`Δ_mín = 2.80 · σ · √f · √(1/k₁ + 1/k₂)`

De ahí salen tres niveles de análisis, cada uno con su requisito y su potencia:

| Nivel | Pregunta que responde | Requisito | Δ detectable | Ciudades |
|---|---|---|---|---|
| **C** | nivel multianual del SUHI y **tendencia de largo plazo** (Theil-Sen + Mann-Kendall sobre toda la serie) | ≥10 años válidos **y** ≥3 en cada década | — | **28** |
| **B** | **cambio por bloques de 20 años** (1985–2005 vs 2006–2026) | ≥14 años válidos en cada bloque | ≈1.1 °C | **18** |
| **A** | **cambio década a década** (cuatro décadas) | ≥8 años válidos en las cuatro | ≈1.4 °C | **3** |

**El análisis década a década no es viable por ciudad, y es un resultado, no una
limitación que se calla.** Solo 3 ciudades (La Merced, Tocache, Puerto Maldonado)
reúnen 8 años válidos en las cuatro décadas, y el cuello de botella es siempre
**1985–1994**: Landsat 5 con cobertura irregular de la Amazonía peruana. Pero
incluso con la década *completa* (10 años) el salto mínimo detectable es de
**1.27 °C**, mayor que el cambio decenal observado (~1.14 °C): una década de
Landsat **no tiene potencia** para resolver el cambio decenal de una sola
ciudad, por limpia que esté. Por eso el cambio temporal por ciudad se reporta en
**bloques de 20 años** (nivel B), y las décadas solo sobre el **conjunto
agrupado**, donde el ruido baja por √n y el salto detectable cae a ~0.24 °C.

**Series de longitud desigual: el Mann-Kendall modificado, ya adoptado.** Tras
el criterio vigente las series van de 17 a 42 años válidos, y el Mann-Kendall
clásico supone años **independientes**: su varianza `Var₀(S) = n(n−1)(2n+5)/18`
depende solo de n. Con la persistencia que estas series tienen (r₁ = +0.18
mediano entre años consecutivos) esa varianza está subestimada, el estadístico
z sale inflado y el contraste declara significativas tendencias que no lo son.

Se adopta la corrección de **Hamed y Rao (1998)**, `Var*(S) = Var₀(S)·n/n*`,
que es la vía de la literatura de tendencias de LST satelital (producto del
Tibet, *Scientific Data* 6:43, 2019). Implementación en
`mann_kendall_modificado.py`, aplicación en `build_tendencias_mk.py`,
justificación completa en `TENDENCIAS_mann_kendall_modificado.md`.

Dos consecuencias que hay que declarar:

- **De las 10 tendencias significativas al nivel C quedan 7.** Pierden
  significancia Aucayacu, Mazamari y Oxapampa, en las tres porque el IC95
  corregido cruza el cero. El factor n/n* es > 1 en 14 de las 28 ciudades, con
  mediana 1.22 y máximo 5.03 (Atalaya, siete retardos significativos — y aun
  así su tendencia sobrevive, p = 0.018).
- **La pendiente de Theil-Sen no cambia**; lo que cambia es el p y el intervalo
  de confianza, cuyo ancho mediano es de 0.681 °C/década. Por debajo de ~0.7
  °C/década estas series no distinguen, y esa es la cifra con la que hay que
  comparar cualquier pendiente ajena.

Los huecos de la serie obligan a una decisión: la fórmula de Hamed y Rao está
derivada para series equiespaciadas. Se calculan las dos variantes honestas
—retardo por posición (el método publicado, y el más conservador aquí) y
factor f = (1+r₁)/(1−r₁) con r₁ medido solo entre años de calendario
consecutivos (coherente con los umbrales de esta misma sección)— y se reporta
la primera, con la segunda guardada como comprobación de robustez.

**Lo que no se puede resolver con más años.** La SUHI de este protocolo es de
**cielo claro**, y el SUHI de cielo claro sobrevalora el de todo tiempo; el
exceso es máximo **de día, en verano y en regiones húmedas** (Zhou et al. 2024,
*Geophysical Research Letters*, >600 ciudades) — las tres condiciones de este
estudio. El nivel que se reporta es por tanto una **cota superior**, y eso no lo
corrige ningún criterio de selección de años.

## 8. La unidad de análisis

### 8.1. Los tres ejes de la unidad, y a cuál es sensible el estimador

El SUHI de este protocolo es una **diferencia de dos medianas sobre máscaras
fijas**, calculada sobre un compuesto (§5). Definir la unidad de análisis es
decidir qué se agrega dentro de ese compuesto, y hay **tres ejes** que se fijan
por separado: la **hora** a la que se mide, la **resolución** del sensor y el
**tramo temporal** que se agrega. El estimador no responde igual a los tres, y
medirlo es lo que ordena el resto de la sección:

| Eje | Efecto sobre el SUHI | Evidencia |
|---|---|---|
| **Qué escenas y qué píxeles** entran en el compuesto | por debajo del ~10 % detectable con este diseño | pruebas de reducción de ruido (§12.7, §12.8) |
| **Qué año** | **ruido, no señal**: el 71 % de la variación anual cabe en el margen de una sola escena | §12.7 |
| **A qué hora** se mide | **mueve el nivel**: +0.8 °C entre las 10:00 y las 13:00 | curva diurna, 789 adquisiciones ECOSTRESS |
| **A qué resolución** | **mueve el nivel**: de día +4.83 °C a 30 m frente a +3.22 °C a 1 km | 15 ciudades, §10.6 |

De ahí sale la consecuencia que gobierna esta sección: **el estimador es
deliberadamente ciego a lo que varía dentro del compuesto** —por eso cancela el
84 % de la varianza y sobrevivió al cambio de sensor de 2013 donde el RSEI se
rompió (§6.5)— y es **sensible a hora y resolución**, que son justamente los dos
ejes que estaban fijados por convención y no por medida. La unidad se fija en esos
dos y se amplía en el tercero.

### 8.2. Las cuatro ventanas horarias (no «día» y «noche»)

Llamar «día» y «noche» a las fases oculta que los cinco sensores observan a horas
muy distintas: de día entre las 09:29 y las 13:39, de noche entre las 21:00 y las
02:00. Dos observaciones separadas tres horas no miden el mismo punto de la curva
térmica. La fase se define por tanto en **cuatro ventanas horarias**, cada una con
los sensores que realmente la muestrean (horas medianas medidas sobre las 386 735
adquisiciones del inventario, §7.8):

| Ventana | Hora local | Sensores | Resolución |
|---|---|---|---|
| **V1 · mañana** | 09:30–10:40 | **Landsat (09:59)**, ASTER día (10:28, hasta 2021), MODIS Terra (hasta 2021), **Sentinel-3 (09:16–10:08)** | 30 m / 90 m / 1 km / 1 km |
| **V2 · máximo diurno** | 12:20–13:40 | MODIS Aqua (13:11), VIIRS (13:30), ECOSTRESS día | 1 km / 1 km / 70 m |
| **V3 · noche temprana** | 21:00–23:30 | ASTER noche (22:36, hasta 2021), MODIS noche (23:10), **Sentinel-3 (21:36–22:28)** | 90 m / 1 km / 1 km |
| **V4 · noche profunda** | 00:00–02:00 | ECOSTRESS noche (01:00), VIIRS noche (01:21) | 70 m / 1 km |

**ECOSTRESS no pertenece a una ventana: las barre todas.** Su órbita precesante
sobre la ISS lo lleva a muestrear casi once horas distintas del día (§7.8), lo que
lo inutiliza como serie temporal y lo convierte en el **único instrumento capaz de
medir la curva**. Sobre sus 789 adquisiciones usables en las 15 ciudades,
centrando cada ciudad en su propia mediana, el perfil medido es:

| Hora local | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 00–02 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Anomalía del SUHI (°C) | −0.46 | 0.00 | +0.23 | **+0.74** | **+1.74** | +1.07 | **+1.58** | +0.57 | −0.04 | +0.12 | −1.26 | −1.3 a −1.9 |

Hay una **meseta entre las 10:00 y las 13:00** —donde caen V1 y V2— con unos
0.8 °C entre sus extremos, y una caída pronunciada a partir de las 14:00.

**Reglas de homologación**, que es para lo que sirve la partición:

1. **Dentro de una ventana**, sensores de la misma clase de resolución son
   homologables y se corroboran entre sí.
2. **Entre V1 y V2** se declara el desfase medido (~0.8 °C) y **no se promedia**.
3. **V3 y V4 son homologables**, y esto es un resultado, no un supuesto: los
   cuatro sensores nocturnos coinciden dentro de **0.15 °C** (ASTER +0.39, MODIS
   +0.30, ECOSTRESS +0.25, VIIRS +0.40, medianas de las 15 ciudades) pese a cubrir
   tres horas de curva y un factor 14 de resolución. De noche el contraste
   ciudad–bosque es suave y espacialmente extenso, así que ni la hora ni el
   promediado a 1 km lo alteran apreciablemente.
4. **De día, 30 m y 1 km NO son homologables.** El valor de 1 km es un tercio
   menor (+3.22 frente a +4.83 °C) porque el contraste diurno se concentra en el
   núcleo impermeable y la celda de 1 km lo mezcla con su entorno. El valor grueso
   **no es corroboración** del fino: es otra magnitud, y por eso las dos series se
   reportan por separado y nunca se mezclan (§10.1).
5. **La deriva de la plataforma mueve la ventana.** ASTER y MODIS Terra salen de
   V1 y V3 a partir de 2022 (§10.1, §10.4): sus productos se componen solo hasta
   2021 y los años posteriores se declaran aparte.

**Qué mide cada ventana, y qué se pierde.** V1 es la única con serie multidecadal
y detalle de 30 m, y por eso es el **estimador diurno principal**. V2 está más
cerca del máximo térmico pero solo existe a 1 km, salvo ECOSTRESS, que no es
serie. V3 y V4, homologadas, dan la fase nocturna. Con el fin de misión de Terra,
V1 pierde a ASTER y a MODIS Terra —Landsat la sostiene en solitario— y V3 se queda
sin sensor fino. **Sentinel-3 cubre las dos ventanas** con cadencia diaria y
continuidad asegurada hasta los años treinta, aunque a 1 km y como serie paralela
(§10.11): no devuelve el detalle de 90 m que ASTER daba de noche, pero sí la
cadencia, que es lo que convierte un año en legible (§8.3).

### 8.3. El año, réplica interna y no unidad de reporte

El año calendario sigue siendo la unidad de **composición**: en el régimen
amazónico perhúmedo la nubosidad de la estación
lluviosa deja muy pocas escenas despejadas: un compuesto estacional lluvioso
resulta escaso, con huecos extensos. Al reunir todas las escenas del año, el
número de observaciones por compuesto aumenta sustancialmente (en Iquitos, de
~10–15 por estación a ~25–40 por año), se llenan los huecos y mejora la
cobertura válida sobre las máscaras. La contrapartida —la LST anual promedia
regímenes seco y lluvioso— se asume deliberadamente: la disponibilidad de datos
prima sobre una separación estacional que el propio dato no sostiene. El
análisis estacional sigue siendo reproducible bajo demanda, pero no es el modo
por defecto.

**Pero deja de ser la unidad de reporte.** Un año concreto no es interpretable, y
está medido: quitar **una sola escena** Landsat mueve el SUHI de ese año 1.12 °C,
mientras la variación completa de un año al siguiente es 1.41 °C — el **71 %** de
lo que se intentaría explicar cabe en el margen de una imagen (§12.7). El ruido
interanual es de **1.112 °C** con Landsat y **0.372 °C** con MODIS, que compone el
mismo año con 127 observaciones en vez de 11: la mayor parte de la variación
interanual es **muestreo**, no fenómeno.

El año pasa por tanto a **réplica interna**: se calcula, se almacena y se audita
—con su número de escenas, sus fechas, sus horas y su estado de control de calidad
(§7.6, §7.7)— pero **no se interpreta como resultado**. Lo que se reporta es el
bloque plurianual, y el barrido de tamaños de bloque (§12.8.5) fija la escala:

| Bloque | Señal/ruido Landsat | Señal/ruido MODIS |
|---|---:|---:|
| 5 años | 0.58 | 0.99 |
| 7 años | 0.58 | **1.24** |
| **10 años** | 0.69 | **1.77** |
| 20 años | **1.65** | — |

Con Landsat ningún bloque por debajo de **20 años** alcanza señal/ruido = 1, así
que un salto suelto de una década a la siguiente no se distingue del azar. La
década se mantiene como **escala de presentación**, y la significación se toma del
recorrido completo de la serie y no de un par de bloques: el cambio de la primera
a la última década da señal/ruido 2.18, y Mann-Kendall sobre los 41 años es
significativo en 11 de 15 ciudades. **Con MODIS bastan 7 años** —el quinquenio se
queda en 0.99, al borde— que es la aportación real de la revisita diaria (§12.7).

**Regla operativa.** Todo valor anual que aparezca en una tabla o figura de este
protocolo es una **réplica, no un resultado**, y así debe leerse; los enunciados
sobre aumento o descenso del SUHI se hacen sobre bloques o sobre la tendencia de
la serie completa.

El calendario estacional subregional conserva dos funciones acotadas: definir la
ventana de estación seca de la máscara `bosque_ref_fijo` (§3.5) y habilitar
desagregaciones opcionales:

| Subregión | Ciudades | Seca / menos lluviosa |
|---|---|---|
| Selva baja norte (Loreto) | Iquitos, Yurimaguas | jun–sep (sin seca verdadera) |
| Selva baja central (Ucayali) | Pucallpa | jun–sep |
| Selva alta norte-central | Tarapoto, Moyobamba, Rioja, N. Cajamarca, Tocache, Jaén, Bagua Grande, Chachapoyas | jun–oct |
| Selva central | Satipo, La Merced, Tingo María | jun–oct |
| Selva sur (Madre de Dios) | Puerto Maldonado | may–oct |

### 8.4. La unidad de análisis de cada serie, y por qué no hay una sola

§8.3 formula la regla general —el año es réplica, el bloque es reporte— pero esa
regla **se calibró con Landsat**, y no vale igual para todas las series. La unidad
de análisis no es una propiedad del fenómeno: es una propiedad **de cada
combinación de sensor, ventana y resolución**. Esta es la tabla operativa:

| Serie | Ventana | Resolución | Periodo | Obs/año | Ruido interanual | **Unidad de lectura** |
|---|---|---|---:|---:|---:|---|
| **Landsat** | V1 (09:59) | 30 m | 1985–2025 | 10 | 1.158 °C | **bloque plurianual**; la década se presenta, la significación sale de la serie completa |
| **MODIS** | V1 + V2 (hasta 2021) | 1 km | 2000–2021 | 126 | 0.320 °C | **bloque de 5 años** (señal/ruido 1.04); la década da 2.79 |
| **VIIRS** | V2 + V4 | 1 km | 2012–2025 | ~100 | — | **corroboración**, no serie principal |
| **Sentinel-3** | V1 + V3 | 1 km | 2016–2025 | ~80–180 | — | **el año**, en la mayoría de ciudades (ver abajo) |
| **ECOSTRESS** | barre V1–V2 y V4 | 70 m | 2018–2025 | — | — | **compuesto climatológico, NUNCA serie**: muestrea 11 h distintas del día |
| **ASTER** | V1 + V3 (hasta 2021) | 90 m | 2011–2021 | <1 | — | **compuesto climatológico, NUNCA serie**: 3–10 noches usables por ciudad en once años |

**Cómo se lee cada fila.** La columna que manda es la última. Un valor anual de
Landsat **no se interpreta**; uno de Sentinel-3, en general sí. Un valor de ASTER
o ECOSTRESS no es un año ni una tendencia: es una mediana de las pocas noches
despejadas que hubo, condicionada a que lo fueran, y así debe citarse.

**Con Sentinel-3 el año sí es legible, y está medido.** Un año es legible cuando
la variación real entre años supera el error con que se mide cada año. Sobre las
pasadas nocturnas, por ciudad:

| Ciudad | Años | Pasadas/año | sd entre años | Error típico de un año | Cociente |
|---|---:|---:|---:|---:|---:|
| iquitos | 10 | 107 | 0.307 | 0.046 | **6.7** |
| puerto_maldonado | 10 | 167 | 0.361 | 0.055 | **6.5** |
| yurimaguas | 10 | 140 | 0.345 | 0.054 | **6.4** |
| pucallpa | 10 | 179 | 0.248 | 0.048 | **5.2** |
| bagua_grande | 10 | 90 | 0.265 | 0.086 | 3.1 |
| rioja | 10 | 140 | 0.315 | 0.103 | 3.1 |
| nueva_cajamarca | 10 | 126 | 0.346 | 0.125 | 2.8 |
| moyobamba | 10 | 142 | 0.264 | 0.100 | 2.6 |
| jaen | 9 | 78 | 0.216 | 0.106 | 2.0 |
| tocache | 10 | 134 | 0.194 | 0.098 | 2.0 |
| tarapoto | 10 | 84 | 0.168 | 0.101 | 1.7 |
| tingo_maria | 10 | 108 | 0.155 | 0.145 | **1.1** |

Cociente mediano **2.9**. Con Landsat ese cociente es ~1, que es la formulación
cuantitativa de §12.7: el año no se distingue del error.

**Dos preguntas distintas que conviene no confundir.** Ese cociente responde
«¿se distingue el año A del año B?», y la respuesta con Sentinel-3 es **sí**. Pero
«¿se puede leer una **tendencia** año a año?» es otra cosa, y la responde la
fórmula de §8.6:

| Ciudad | σ | τ (°C/año) | **B_mín** |
|---|---:|---:|---:|
| puerto_maldonado | 0.195 | +0.100 | **2.0** |
| rioja | 0.182 | +0.085 | 2.1 |
| nueva_cajamarca | 0.221 | +0.088 | 2.3 |
| yurimaguas | 0.229 | +0.085 | 2.4 |
| pucallpa | 0.180 | +0.057 | 2.7 |
| tocache | 0.141 | +0.044 | 2.8 |
| moyobamba | 0.209 | +0.053 | 3.1 |
| tarapoto | 0.141 | +0.030 | 3.6 |
| jaen | 0.195 | +0.035 | 4.0 |
| iquitos | 0.274 | +0.045 | 4.2 |
| tingo_maria | 0.149 | −0.014 | 6.2 |
| bagua_grande | 0.258 | −0.020 | **7.0** |

**En ninguna ciudad B_mín ≤ 1**: el año se distingue de otro año, pero la
tendencia no se lee de un año al siguiente. Mediana 3.0 años; 10 de 12 ciudades
por debajo de 5.

**La unidad única de Sentinel-3 es el QUINQUENIO**, y la elección tiene tres
razones y no una:

1. Cubre **10 de 12** ciudades; el trienio solo 6.
2. **Queda en el mismo orden que el bloque mínimo de MODIS** (§12.8.5), el otro
   sensor de 1 km con cadencia alta, que cruza señal/ruido 1 a los 7 años y se
   queda en 0.99 a los 5. Dos sensores con la misma resolución y un muestreo
   comparable dan una unidad comparable —quinquenio frente a 5–7 años—, lo que
   confirma que el criterio es coherente por dos vías independientes. No es una
   coincidencia exacta y no se presenta como tal.
3. Las dos ciudades por encima de 5 —Bagua Grande (7.0) y Tingo María (6.2)— son
   **exactamente las dos cuya tendencia es casi nula o negativa**. B_mín se dispara
   cuando el denominador τ tiende a cero, así que ahí el criterio no dice «el dato
   es malo» sino «no hay tendencia que detectar». Se declaran como tales en vez de
   arrastrar la unidad de todos hasta 7 años.

Se prefiere **una sola unidad para las quince** a una unidad por ciudad: publicar
una regla con doce excepciones obliga a notas al pie que nadie lee. **Pero no es uniforme**:
en Tingo María (1.1) y Tarapoto (1.7) el año sigue sin ser legible ni con
Sentinel-3, porque su SUHI nocturno varía poco entre años y su referencia es
pequeña. La regla, por tanto, se aplica **ciudad a ciudad y no por decreto**: el
JSON de cada producto lleva el error típico al lado del valor para que el lector
haga esa cuenta sin rehacer el análisis.

### 8.5. El margen de mejora por diseño está agotado

Esta sección existe para que una conclusión negativa quede escrita, con su
evidencia, en vez de repetirse cada vez que alguien tenga la misma idea.

**Se probaron ocho palancas** para reducir el ruido interanual, todas sobre *qué
entra en el compuesto*:

| Palanca | Resultado |
|---|---|
| Excluir mayo–junio | peor en 10 de 15 |
| Ventana fija septiembre–octubre | inviable: 4 pares de 400 |
| Excluir meses con SUHI negativo | peor en 12 de 14 |
| Una escena por mes | peor en 12 de 15 |
| Corregir la composición mensual | −1.9 % |
| Ampliar la referencia (más píxeles) | codo en ~1 000 px: agotada |
| Emparejar la referencia por distancia / altitud / TPI | 1 de 5, 7 de 15, 5 de 15 |
| Ponderar por altitud / excluir bosque inundable | 5 de 15, 4 de 15 |

**Ninguna mejora de forma consistente.** Y hay un límite que hace honesta la
conclusión: con ~35 pares de años por ciudad, la incertidumbre de una desviación
típica es de **≈12 %**, así que este diseño **no puede detectar mejoras menores
del ~10 %**. La afirmación correcta no es «nada mejora», sino «nada mejora por
encima del suelo de lo que este diseño puede ver».

**Por qué era previsible.** El estimador es una diferencia de medianas sobre
máscaras grandes y fijas: está construido para ser insensible a lo que varía
dentro del compuesto (§8.1). Las ocho palancas empujaban justo ese eje.

**Lo único que queda es la cadencia, y no es una decisión metodológica.** El ruido
de una mediana decae con la raíz del número de observaciones, y eso está
confirmado: pasar de 10 observaciones/año (Landsat) a 126 (MODIS) predice un
factor de 3.46 y se observa **3.62** (§12.7). El ruido residual **es** muestreo.
Bajarlo exige más pasadas, que es una propiedad del satélite y no de cómo
definamos las máscaras.

**Y la cadencia se paga en resolución.** No existe un sensor térmico con paso
diario y 30 m. Lo que se pierde al subir a 1 km está medido:

- **El nivel cambia**: el SUHI diurno mediano es **+5.68 °C a 30 m** y **+2.48 °C
  a 1 km**, porque la celda de 1 km mezcla el núcleo impermeable con su entorno.
- **Tres ciudades desaparecen**: Chachapoyas, La Merced y Satipo no tienen **ni
  una sola** celda de 1 km cubierta mayoritariamente por bosque. A 30 m sí tienen
  referencia; a 1 km, ninguna.

**Conclusión, que es de diseño y no de resultado.** No hay una elección correcta
entre las dos familias de series, y **no se pueden fusionar**: miden magnitudes
distintas (§8.2, regla 4). El protocolo no puede optimizar este intercambio porque
depende de qué satélites existen. Lo que sí puede, y hace, es **declarar con
precisión qué mide cada serie, con qué error y con qué pérdidas**, y dejar que
quien la use elija según su pregunta: **para tendencias multidecadales y detalle
de barrio, Landsat; para leer un año concreto, la serie de 1 km**.

### 8.6. Procedimiento para definir la unidad de un sensor nuevo

La tabla de §8.4 no es una lista cerrada: es el resultado de aplicar un
procedimiento. Cualquier sensor que se incorpore al protocolo —Sentinel-3 lo fue,
y Sentinel-3C lo será en 2026— debe pasar por estos **cinco pasos antes de que se
publique una sola cifra suya**.

#### Paso 1 · Ventana horaria (¿qué mide?)

Sobre las adquisiciones reales del sensor en estos AOI, **no sobre la hora
nominal del catálogo**:

1. Convertir a hora civil de Perú (UTC−5). Los sensores que guardan el instante
   UTC (Landsat, ASTER, ECOSTRESS, Sentinel-3) se convierten directamente; los que
   guardan **hora solar local** (MODIS, VIIRS) requieren `civil = solar − lon/15 − 5`
   con la longitud del centroide (§7.8).
2. Calcular mediana y percentiles 10–90 de la hora por año.
3. **Contrastar deriva**: Mann-Kendall de la hora mediana frente al año. Una
   deriva significativa parte la serie en tramos (§10.1, §10.4).
4. Asignar a una ventana V1–V4 (§8.2). Si el rango p10–p90 **excede dos horas**,
   el sensor no pertenece a una ventana: barre varias, y entonces **no es serie
   temporal sino compuesto** (el caso de ECOSTRESS, con 10.7 h de rango).

#### Paso 2 · Resolubilidad espacial (¿sobre qué?)

Agregar las máscaras finas a la rejilla del sensor **por fracción de área** y
contar celdas que superen `config.FRAC_1KM_*` (§10.1). Tres estados: 0 celdas = no
resoluble; 1–9 = soporte débil, se reporta marcado; ≥10 = normal.

#### Paso 3 · Muestreo efectivo (¿con cuántas?)

Contar las observaciones que **superan los controles**, no las descargadas. La
diferencia no es menor: en ECOSTRESS y ASTER pasan los controles el 10–19 %, y en
Sentinel-3 el 16–21 %.

#### Paso 4 · Ruido interanual

σ = desviación típica de las diferencias entre años consecutivos, sd(Δ). Es la
cantidad que gobierna todo lo demás.

#### Paso 5 · Unidad de lectura (la fórmula)

Un bloque de **B** años tiene error típico σ/√B, y la diferencia entre dos bloques
consecutivos, σ·√(2/B). La señal que se quiere detectar es la tendencia τ (°C/año)
acumulada sobre el bloque, es decir τ·B. Exigir señal/ruido ≥ 1 da:

> **B_mín = ( σ·√2 / |τ| )^(2/3)**

Aplicada a este protocolo, con τ ≈ 0.022 °C/año:

| Serie | σ | B_mín por fórmula | B_mín medido (barrido) |
|---|---:|---:|---:|
| Landsat 30 m | 1.158 °C | **17.7 años** | 20 años |
| MODIS 1 km | 0.318 °C | **7.4 años** | **7 años** |

**La fórmula y el barrido empírico coinciden**, y en MODIS casi exactamente (7.4
frente a 7). Esa concordancia entre una derivación teórica y una medición
independiente es la comprobación de que el criterio es correcto. **Se reporta el
mayor de los dos**, que es el conservador.

**Caso especial: cuando B_mín < 1.** Si el muestreo es suficiente, la fórmula
devuelve un bloque menor que el año, y entonces el año es legible. Eso no se
declara por fórmula sino **por ciudad**, con el contraste de §8.4: cociente entre
la variación real entre años y el error de medida de un año. Con Sentinel-3 ese
cociente es 2.9 de mediana pero baja a 1.1 en Tingo María, así que la conclusión
es por ciudad y no por sensor.

### 8.7. Reglas de comparación entre series

Definida la unidad de cada serie, la pregunta siguiente es qué comparaciones son
legítimas. **Tres ejes, tres reglas**, y la comparación solo es directa cuando los
tres coinciden.

| Situación | ¿Comparable? | Qué hacer |
|---|---|---|
| Misma ventana, misma clase de resolución | **Sí, directamente** | se corroboran entre sí; una coincidencia entre sensores independientes es un hallazgo (VIIRS corrobora MODIS de noche) |
| Misma ventana, **distinta resolución** | **No en nivel** | declarar ambas por separado. El valor grueso **no es corroboración** del fino: es otra magnitud (+5.68 a 30 m frente a +2.48 a 1 km) |
| **Distinta ventana**, misma resolución | **Solo con desfase declarado** | medir el desfase, **no suponerlo**: entre V1 (~09 h) y V2 (~13 h) a 1 km va de +1.6 °C en Iquitos a −0.9 en Tocache. **No es constante**, así que no admite corrección por un número |
| Distinta ventana y distinta resolución | **No** | no se comparan |
| V3 frente a V4 (noche temprana y profunda) | **Sí** | excepción **medida**: los cuatro sensores nocturnos coinciden dentro de 0.15 °C pese a tres horas y un factor 14 de resolución |

**Cuatro reglas transversales**, que se aplican por encima de la tabla:

1. **Nunca fusionar dos series en una sola serie temporal.** Coincidir en el nivel
   medio no autoriza a empalmar: Sentinel-3 y ASTER no difieren
   significativamente (+0.14 °C, z = +0.90) y **aun así van paralelas**, porque
   empalmar dos resoluciones distintas introduce un escalón instrumental donde se
   junten. Es la lección del RSEI, que no cruza el cambio de sensor de 2013.
2. **Comparar tendencias, no niveles**, cuando las resoluciones difieren. El nivel
   depende de la escala; la dirección y el ritmo del cambio, mucho menos.
3. **Declarar siempre N y el error típico** junto al valor. Un +0.20 °C con 969
   pasadas y un +0.61 °C con 7 noches no tienen el mismo estatuto aunque se
   impriman con los mismos decimales.
4. **Comprobar la deriva de plataforma antes de comparar entre periodos.** Dos
   tramos del mismo sensor pueden no ser comparables entre sí: es lo que ocurre en
   MODIS y ASTER desde 2022 (§10.1, §10.4).

### 8.8. El escalón instrumental de 2013: qué series lo absorben y cuáles no

El paso de Landsat 7 a Landsat 8 en 2013 introduce un **escalón en el nivel de
LST**. El SUHI, por ser una **diferencia** entre dos superficies medidas por la
misma escena, lo cancela. Los términos por separado, no. Medido sobre las 15
ciudades, comparando la mediana de 2005–2012 con la de 2013–2020:

| Serie | Escalón en 2013 |
|---|---:|
| LST del bosque de referencia | **+1.02 °C** |
| LST de la superficie impermeable | ~+1.0 °C |
| **SUHI** | **+0.02 °C** |

**Consecuencia obligatoria:** las tendencias de **LST_impermeable** y
**LST_bosque** por separado **no se pueden ajustar sobre 1985–2025**. Un ajuste de
41 años sobre una serie con un escalón de un grado a la mitad devuelve una
pendiente inflada que **no es física**. Solo son defendibles:

- la tendencia del **SUHI** sobre la serie completa (absorbe el escalón);
- las tendencias de **cada término dentro de su era instrumental**, por separado.

Hecho así, el resultado es más informativo que el ajuste ingenuo:

| | L5/L7 (1985–2012) | L8/L9 (2013–2025) |
|---|---:|---:|
| Impermeable | +1.36 °C/década | +1.26 °C/década |
| Bosque de referencia | +0.84 | +0.34 |
| **SUHI** | **+0.55** | **+0.60** |
| Bosque / impermeable | 61 % | 27 % |
| Amplificación (imperm/bosque) | 1.47 | 1.91 |
| Acoplamiento imperm–bosque | r = 0.781 | r = 0.825 |
| SUHI al alza | 12 / 15 | 13 / 15 |

**La tendencia del SUHI es +0.55 y +0.60 °C/década en las dos eras
instrumentales**, con sensores distintos y periodos distintos. No son idénticas
—la segunda era tiene 13 años y su pendiente es menos estable— pero **concuerdan
dentro de lo esperable**, y esa replicación entre instrumentos independientes es
el argumento más fuerte del protocolo a favor de que el aumento es real.

Y el **acoplamiento entre el calentamiento de las dos superficies se mantiene
dentro de cada era** (r = 0.781 y 0.825), así que tampoco es un artefacto del
escalón compartido: es físico.

*(Todas las cifras de esta tabla son pendientes de **Sen**, el estimador que usa
el protocolo, no ajustes por mínimos cuadrados. Con ajuste lineal las medianas
salen ligeramente distintas —SUHI +0.50 en ambas eras— y la conclusión no cambia;
se reporta Sen por coherencia con §12.4.)*

**Esto es la misma lección que el RSEI** (§6.5), que mide un nivel y no cruza
2013. La regla general: **todo estadístico de NIVEL debe declarar su era
instrumental; los de DIFERENCIA pueden cruzarla.**

### 8.9. Síntesis multisensor: qué aporta cada uno y qué se obtiene en conjunto

| Sensor | Aportación **única** | Sin él se pierde |
|---|---|---|
| **Landsat 30 m** | la única serie **multidecadal** y con detalle de barrio | 41 años y toda la escala intraurbana |
| **MODIS 1 km** | **cadencia alta con registro largo** (2000–2021), día y noche | la validación de que el ruido interanual es muestreo |
| **VIIRS 1 km** | **testigo independiente** con algoritmo de LST propio | la comprobación de que un valor no es un artefacto de MODIS |
| **ECOSTRESS 70 m** | **barre 11 horas del día**: mide la curva diurna con un solo instrumento | la única medida del eje horario libre de cambio de sensor |
| **ASTER 90 m** | LST **fina nocturna anterior a 2018** | la estructura nocturna intraurbana histórica |
| **Sentinel-3 1 km** | **cadencia diaria en V1 y V3** con continuidad a los años treinta | el relevo de Terra y la lectura por quinquenios |

**El patrón global, que ningún sensor aislado revela:**

1. **La SUHI amazónica es un fenómeno esencialmente DIURNO.** El contraste de día
   es de **+5.7 °C** a 30 m; de noche, de **+0.3 a +0.4 °C**. Un factor ~15. El
   cociente noche/día medido va de 0.05 a 0.17.

2. **La medida nocturna es robusta y la diurna es dependiente de la escala.** Los
   cuatro sensores nocturnos coinciden dentro de 0.15 °C pese a cubrir tres horas
   y un factor 14 de resolución; de día, el valor de 1 km es **menos de la mitad**
   del de 30 m. Físicamente: de noche el contraste es suave y extenso, de día se
   concentra en el núcleo impermeable.

3. **Esa asimetría dicta el diseño de cualquier estudio.** Para la fase nocturna
   basta un sensor grueso, y conviene el de mayor cadencia. Para la diurna hace
   falta resolución fina, y la cadencia no la puede sustituir: no es que el sensor
   grueso mida peor, es que **mide otra cosa**.

4. **El aumento del SUHI se replica entre sensores y entre eras.** +0.50 °C/década
   en las dos eras de Landsat, con la serie de MODIS en el mismo sentido. La
   convergencia entre instrumentos independientes es lo que sostiene la afirmación.

## 9. Máscaras del periodo histórico (1985–2015) — MapBiomas Perú

Dynamic World solo existe desde 2015-06-27. Para la serie histórica L5/L7 la
máscara urbana anual (`urbano_t`) y el `label` de cobertura (método D) se derivan
de **MapBiomas Perú Colección 4** (`projects/mapbiomas-public/assets/peru/
collection4/mapbiomas_peru_collection4_coverage_v1`), asset único con una banda
`classification_<año>` por año (1985–2025, 30 m). Clase **24** = infraestructura
urbana; clase **3** = bosque de tierra firme. Usar la máscara urbana actual de
forma retroactiva está prohibido: confundiría expansión urbana con calentamiento
(píxeles hoy urbanos eran bosque en 1990).

**¿Es MapBiomas comparable con Dynamic World?** Solo *parcialmente*. Son productos
distintos: MapBiomas usa Landsat (30 m, clasificador Random Forest por bioma,
anual) y Dynamic World usa Sentinel-2 (10 m, red neuronal por escena,
probabilidad `built`). Difieren en sensor, resolución y **definición de "urbano"**,
por lo que las áreas absolutas y los métodos de *expansión* presentan un salto en
el límite 2015→2016 que **no debe leerse como señal física**. Sí son comparables
las *tendencias internas de cada producto*. Por eso:

- Las **máscaras fijas** (`urbano_max` panel y `bosque_ref_fijo`) se mantienen
  Dynamic World 2016–2025 para toda la serie: el panel es un conjunto **fijo** de
  píxeles y el bosque estable actual fue bosque en el pasado (la deforestación
  amazónica es esencialmente unidireccional). El método **A panel** (píxeles fijos)
  es así homogéneo en 1985–2025 e inmune al cambio de fuente.
- Para una serie **homogénea de expansión** se genera además un análisis **puro
  MapBiomas 1985–2025** (`resumen_anual_mapbiomas.csv`, `reporte_historico_
  mapbiomas.html`), con `urbano_t` = clase 24 de MapBiomas en **todos** los años,
  incluidos 2016–2025. Es **la** serie para tendencias multidecadales.

**Paso de la Colección 3 a la Colección 4 (2026-09-04).** La C3 terminaba en 2024
y obligaba a cerrar la serie MapBiomas un año antes que la principal. La decisión
de migrar se tomó midiendo, no por defecto: `evalua_mapbiomas_c4.py` contrasta
ambas colecciones en el **año solapado 2024** sobre la rejilla local de cada
ciudad (`mapbiomas_c3_vs_c4_2024.csv`). Resultado: acuerdo global **mediana
87.8 %**, IoU de la clase urbana **mediana 0.96** y diferencia de área urbana
**mediana −0.1 %**. **12 de 15 ciudades son intercambiables.** Tres no lo son:
**Jaén (−22 %), Bagua Grande (−22 %) y Chachapoyas (−46 %)** de área urbana.

Esa diferencia es una **corrección real, no cosmética**: lo que la C3 etiquetaba
como urbano, la C4 lo reparte en las clases **66** (matorral y otros arbustales)
y **68** (otra área natural sin vegetación). La firma térmica lo confirma — en
Jaén la clase 66 está a **+15.3 °C** sobre el bosque y la clase 24 a **+15.0 °C**:
matorral seco de valle **térmicamente indistinguible del asfalto**. Es exactamente
el sesgo de valle seco que motivó §4.5, ahora visible en la capa de cobertura y no
solo en la referencia. Ni 66 ni 68 son clases nuevas —ya estaban en la leyenda de
la C3—; lo nuevo es que la C4 **sí las asigna** dentro de estos AOI. La única
clase realmente nueva es la **51**.

**Renumeraciones C3 → C4** (rompen cualquier código que fije IDs a mano): 29 → 92
(superficie rocosa), 32 → 52 (salina costera), la 11 se desdobla en 51 (herbazal
inundable de tierras bajas) y 82 (altoandino), y la 72 (otros cultivos)
desaparece. La **24 no cambia**, que es la única que usa el pipeline; se verificó
contra el asset antes de reprocesar. La leyenda vigente está en `config.MB_NAMES`.

**Alcance del reproceso.** Cambiar de colección no afecta solo al reporte
MapBiomas: la serie principal (`<ciudad>/resumen_anual.csv`) usa máscara MapBiomas
para 1985–2015 (columna `fuente_mascara_urbana`), así que el cambio **mueve
también las tendencias, las tablas multi-ciudad, los PDF por ciudad y la
figura del PPT**. El reproceso lo ejecuta `rebuild_mapbiomas_c4.py`
(re-descarga `mb_label_<año>` 1985–2025 con la misma AOI, escala y CRS, y
regenera `mask_urbano_t_<año>` en los años históricos) seguido de
`cierre_reproceso.py`, en el orden de dependencias de §9.4. El estado previo queda
archivado por `backup_pre_c4.py` en `_backup_pre_c4/` con manifiesto y SHA-1, y la
traza del cambio en `mapbiomas_c3_a_c4_por_anio.csv` +
`mapbiomas_c3_a_c4_FUENTES.json`.

**Serie híbrida: retirada (2026-09-04).** Existió un tercer producto que unía
MapBiomas (1985–2015) con Dynamic World (2016–2025) en una sola curva
(`resumen_anual.csv`, `reporte_historico.html`). Se retiró por contradecir §9.1:
es exactamente la mezcla que esa sección prohíbe, y su tendencia de expansión
incorpora el salto de definición de "urbano" en 2016 como si fuera señal. Durante
un tiempo el defecto quedó oculto porque el numerador de los años DW estaba
pisado por máscaras MapBiomas (§9.4), lo que hacía que la híbrida coincidiera casi
exactamente con la serie MapBiomas pura; al corregir el numerador, el salto
apareció y la tendencia híbrida perdió significancia en dos de las tres ciudades
del reporte, mientras la serie homogénea la mantenía. Los productos híbridos ya
generados se archivaron con `retira_reportes_hibridos.py` en `_retirado_hibrido/`.

`resumen_anual.csv` y `reporte_calidad.json` **se conservan**, pero solo en su
papel de salida de **FASE 1**: número de escenas Landsat por año, elevación
mediana del AOI y metadatos de nubes, que consumen `config.city_elev_m`, los
`reflag_*` y las dos series paralelas. No son una serie publicada y no se
reportan como tal.

### 9.1. REQUISITO — DOS análisis separados por fuente de máscara

Por lo anterior, para cada ciudad se producen y reportan **DOS análisis SUHI
independientes**, NUNCA mezclados en una sola serie de expansión:

| Análisis | Fuente urbana | Sensor | Periodo | Para qué se busca |
|---|---|---|---|---|
| **A. MapBiomas** | clase 24 (RF) | Landsat 30 m | **1985–2025** | **tendencia multidecadal** del SUHI y la urbanización (41 años homogéneos) |
| **B. Dynamic World** | built>0.3 (NN) | Sentinel-2 10 m | **2016–2025** | **estructura urbana FINA reciente** (detalle 10 m del núcleo impermeable) |

**Por qué dos y no una:** MapBiomas y DW tienen **definiciones de "urbano"
distintas** (sensor, resolución, algoritmo) → unirlas crea un **salto artificial
en 2015→2016** que contamina cualquier tendencia de expansión. Separándolas, cada
serie es **internamente homogénea**: MapBiomas cubre el largo plazo (única capaz
de 1985+), DW aporta el detalle fino moderno (pero es demasiado corta para
tendencias). El **método A-panel** (píxeles urbano_max fijos) es el único
comparable a lo largo de TODA la serie 1985–2025 y sirve de puente entre ambos.
Scripts: `rebuild_mapbiomas_c4.py` (etiquetas de cobertura),
`build_mapbiomas_series.py` (A) y `build_dw_series.py` (B), seguidos de
`analisis_historico.py --suffix _mapbiomas|_dw`. Multi-ciudad:
`run_todas_ciudades.py --y0 1985 --y1 2015` (histórico) + los builders por ciudad.

### 9.2. Categorización MapBiomas: clases usadas, valor en el ráster y papel

El producto MapBiomas es un **ráster de una banda por año** (`classification_<año>`)
cuyo valor de píxel **es directamente el código de clase** del catálogo MapBiomas
—no un índice reescalado ni una posición en una paleta—, almacenado como entero
sin signo. `mb_label_<año>.tif` conserva ese valor tal cual, así que
`raster == 24` selecciona infraestructura urbana sin ninguna conversión previa.
El 0 es "sin dato" y se trata como nodata.

La tabla siguiente **no es la leyenda completa del catálogo**: es el inventario de
las clases que realmente aparecen en los 15 AOI de este proyecto, medido sobre los
15 rásters de 2024 con `build_leyenda_mapbiomas.py`
(→ `leyenda_mapbiomas_c4_uso.csv`). La columna de contraste térmico es la mediana,
entre las ciudades donde la clase tiene soporte suficiente (≥ 200 píxeles), de la
diferencia entre la LST mediana de la clase y la del bosque de tierra firme
(clase 3) **del mismo AOI y año**.

| Valor | Clase MapBiomas | Ciudades | Área (ha) | ΔT vs bosque (°C) | Papel en el protocolo |
|---:|---|---:|---:|---:|---|
| **24** | Infraestructura urbana | 15 | 40 430 | **+9.35** | **Numerador.** Define `impermeable_t` y `urbano_t` en el tramo histórico 1985–2015 (§9.3). Es la **única clase que entra en el cálculo del SUHI**. |
| **3** | Bosque (tierra firme) | 15 | 437 253 | 0 (referencia) | **Verificación.** La línea base del SUHI es `bosque_ref_fijo` de Dynamic World (§4.4); la clase 3 solo se usa para comprobar la estabilidad del bosque histórico y como referencia de esta tabla. |
| 4 | Bosque seco | 6 | 45 822 | **+9.54** | Diagnóstico crítico en valle seco (§4.5): véase la nota de abajo. |
| 6 | Bosque inundable | 9 | 145 117 | +0.22 | **Excluida** de la referencia: su LST responde al pulso de inundación, no al bioma de fondo. |
| 66 | Matorral y otros arbustales | 10 | 72 741 | +4.17 | Diagnóstico clave: es una de las dos clases donde la C4 reasigna lo que la C3 llamaba urbano (§9.1). |
| 68 | Otra área natural sin vegetación | 13 | 4 919 | +7.19 | La otra clase de esa reasignación. Muy caliente pese a ser natural. |
| 21 | Mosaico agropecuario | 15 | 574 308 | +3.69 | Método D. **No** puede ser referencia: cambia con el ciclo de cultivo y quema (§4.4). |
| 40 | Arroz (beta) | 10 | 44 131 | +5.30 | Método D; su LST depende del calendario de inundación. |
| 12 | Formación herbácea | 9 | 33 518 | +4.45 | Método D. |
| 25 | Otra área antrópica sin vegetación | 14 | 24 749 | +6.33 | Método D. No entra al numerador: no es necesariamente impermeable. |
| 51 | Herbazal inundable de tierras bajas | 8 | 19 529 | +0.91 | Método D. **Clase nueva de la C4**: en la C3 formaba parte de la 11. |
| 35 | Palma aceitera | 4 | 16 033 | +2.73 | Método D. Dosel cerrado pero antrópico: no sirve de referencia natural. |
| 15 | Pasto (beta) | 5 | 11 639 | +2.67 | Método D. |
| 33 | Río, lago u océano | 15 | 43 156 | +3.25 | **Excluida siempre**: el agua invierte su rol térmico entre día y noche (§10.5). |
| 23 | Playa | 14 | 4 860 | +7.50 | Contexto; superficie natural sin vegetación, muy caliente. |
| 30 | Minería | 9 | 1 133 | +4.61 | Contexto; suelo desnudo antrópico. |
| 9 | Plantación forestal | 1 | 85 | +1.44 | Contexto; cobertura arbórea antrópica, no es referencia natural. |

**Lo que esta tabla demuestra, y que justifica §4.5.** La clase que más se calienta
sobre el bosque húmedo no es la ciudad: es el **bosque seco (+9.54 °C)**, por
delante de la propia infraestructura urbana (+9.35 °C). Con el matorral seco (66)
a +4.17 °C y la otra área natural sin vegetación (68) a +7.19 °C, el resultado es
que **en un valle seco varias coberturas naturales son térmicamente
indistinguibles de una superficie construida**. Medir ahí la SUHI contra el bosque
húmedo no compara ciudad con naturaleza: compara dos biomas.

*Matiz necesario para no sobreinterpretar el +9.54.* En los AOI donde existe la
clase 4, la clase 3 es escasa y corresponde a remanentes ribereños o parcelas
irrigadas anómalamente frías —lo que §4.5 ya documenta y cuantifica—, de modo que
parte de ese contraste procede de que la propia referencia está sesgada hacia lo
frío. Ambas lecturas apuntan a la misma conclusión operativa: en esas ciudades la
línea base no puede ser la clase 3 ni `TREES > 0.7`, y por eso se adopta la
vegetación leñosa nativa de §4.5.

**Cambios de código entre colecciones que rompen cualquier filtro por ID.** Las
renumeraciones de la C3 a la C4 están en §9.1; la comprobación operativa es que la
**24 no cambió**, que es la única de la que depende el cálculo. Las clases 4, 9,
35 y 40 estaban presentes en los AOI pero faltaban en `config.MB_NAMES`, de modo
que el método D las reportaba como `clase_<id>` sin nombre; se añadieron tras este
inventario.

### 9.3. Numerador del SUHI = impermeable_t (NO urbano_t rellena)

El SUHI de EXPANSIÓN se mide sobre **impermeable_t** = superficie
impermeable/construida del año (built>0.3 en DW / clase 24 en MapBiomas) con
**solo apertura morfológica** (quita speckle), **SIN rellenar huecos
interiores**. Es el numerador físico de §4.2. Se distingue de **urbano_t** = el
polígono urbano funcional **relleno** (huecos cerrados), que es solo el
*dominio/envolvente*. Medir la SUHI sobre urbano_t rellena mete píxeles
interiores de vegetación/agua más fríos y la **subestima ~0.5 °C** (hasta
~1.7 °C a 10 m). Ambas series (A y B) usan impermeable_t, pero **cada una escribe
el suyo**: la serie DW (y el pipeline canónico de la ciudad) exporta
`mask_impermeable_<año>.tif` a 10 m, y la serie MapBiomas exporta
`mask_impermeable_mb_<año>.tif` a 30 m. En los años **sin** Dynamic World
(< 2016) MapBiomas es la única fuente y escribe también el nombre canónico. El
porqué de esa separación está en §9.4.

*Nota de implementación (2026-07-19):* el cálculo del SUHI **fino**
(`run_suhi_utfvi_fino.py`) usaba `urbano_max` (envolvente rellena) como
numerador principal; se corrigió para usar `impermeable_t` del año como
SUHI_expansion y reportar `urbano_max` solo como SUHI_panel.

### 9.4. Verificación del numerador en la serie almacenada (obligatoria)

Corregir el numerador **en el código** no corrige las series **ya escritas**: si
no se reprocesa, el CSV conserva los valores del numerador viejo mientras el
código dice otra cosa, y nada en el archivo lo delata. Por eso la regla de §4.2
se verifica sobre el dato, no sobre el script.

**Prueba de identificación del numerador.** Para un año con todos los rásters en
disco se recalcula el SUHI con cada máscara candidata y se compara con el valor
almacenado; la coincidencia exacta identifica qué numerador se usó realmente:

| Ciudad (2020) | Guardado | Sobre `impermeable_t` | Sobre `urbano_t` relleno | Veredicto |
|---|---|---|---|---|
| Tarapoto | 3.943 | 4.864 | **3.943** | urbano_t (incumple §4.2) |
| Moyobamba | 4.467 | 4.541 | **4.467** | urbano_t (incumple §4.2) |
| Yurimaguas | 4.126 | 5.024 | **4.126** | urbano_t (incumple §4.2) |

La serie Dynamic World almacenada se había calculado sobre el **polígono urbano
relleno**, no sobre la superficie impermeable — el sesgo que §4.2 predice al
incorporar píxeles interiores de vegetación y agua más fríos.

**Efecto medido tras recomputar las 15 ciudades** (`compara_correccion_numerador.py`,
años publicables pareados): el SUHI diurno sube en **13 de 13** ciudades de bosque
húmedo, con **mediana +0.76 °C** y rango **+0.01 a +1.86 °C** (Satipo +1.86,
Tingo María +1.23, Puerto Maldonado +1.19, Yurimaguas +1.11, Tarapoto +1.10). El
signo es sistemáticamente positivo, como exige la física del sesgo: rellenar el
polígono solo puede añadir píxeles más fríos. Las dos ciudades de valle seco se
mueven en sentido contrario y con mucha más amplitud (**−5.33 °C en Jaén**,
**−4.02 en Bagua Grande**) porque en ellas domina la corrección de la referencia
(§4.5), no la del numerador.

**Corrección aplicada.** `rebuild_dw_series_local.py` recomputa la serie DW de
cada ciudad desde los rásters ya descargados (`LST_landsat_<año>`,
`mask_impermeable_<año>`, `mask_urbano_max`, `mask_bosque_ref_fijo`,
`dw_label_<año>`) usando las mismas funciones locales que la serie MapBiomas, sin
volver a descargar nada. Existe porque `build_dw_series.py` **no recalcula**: solo
filtraba los años DW de la serie híbrida —hoy retirada—, de modo que cualquier
cambio de regla, de numerador o de referencia, no llegaba a la serie DW por sí
solo.

**Alcance de la corrección.** Quedan corregidas las **dos** series que exige
§9.1: MapBiomas y Dynamic World. La tercera, la híbrida, ya no existe (ver el
final del encabezado de §9).

**Cadena de dependencias (el orden importa).** Un cambio de máscara, numerador o
referencia no afecta a un archivo: afecta a una cadena, y cada eslabón lee del
anterior. El orden de reproceso es: máscaras fijas → serie DW y serie MapBiomas →
reportes históricos (MapBiomas y DW) → **productos finos**
(`run_suhi_utfvi_fino.py`: E7/E4 diurnos y nocturnos, que leen las máscaras del
disco) → tabla maestra → tabla suplementaria → resúmenes multi-ciudad.

*Síntoma de haber saltado el eslabón de los productos finos:* la **recuperación
del SUHI fino frente a Landsat supera el 100 %** de forma imposible, porque el
numerador fino conserva la referencia vieja mientras el denominador ya está
corregido. Verificado: Jaén llegó a marcar 801 % y Bagua Grande 310 %; tras
recomputar los finos, la recuperación de las 15 ciudades queda en **E7 94 %
(rango 62–110 %) y E4 90 % (63–126 %)**, valores físicamente admisibles. Esta
comprobación funciona como test de integridad de toda la cadena: si alguna
recuperación se dispara, hay un eslabón sin rehacer.

**Regla operativa.** Cada vez que cambie la definición del numerador o de la
referencia natural, se ejecuta esta prueba de identificación sobre una ciudad
testigo antes de dar la serie por buena. Una serie cuyo valor coincide con una
máscara distinta de `impermeable_t` se reprocesa, no se publica. El efecto de cada
corrección se registra de forma auditable con `compara_correccion_numerador.py`,
que compara la serie previa (`.bak`) con la recomputada sobre los mismos años
publicables: sin ese registro, una serie corregida es indistinguible de la vieja
en el archivo.

**Segunda instancia del mismo fallo: el numerador pisado (2026-09-04).** La regla
anterior se verifica sobre el *valor* almacenado; esta se verifica sobre el
*fichero*. `build_mapbiomas_series.py` escribía su numerador MapBiomas (clase 24,
30 m) en el nombre canónico `mask_impermeable_<año>.tif` **para todos sus años**,
incluidos los ≥ 2016, donde ese nombre debe contener la máscara **Dynamic World a
10 m** (`run_impermeable_export.py` / `fix_impermeable_dw.py`). Como
`cierre_reproceso.py` ejecuta la serie MapBiomas **antes** que la DW, y
`rebuild_dw_series_local.py` lee precisamente ese fichero, la serie "Dynamic
World" de 2016–2024 se estaba calculando **sobre máscaras MapBiomas**, y la
serie híbrida entonces vigente heredaba el resultado por su tramo moderno. El síntoma es visible sin
recomputar nada: `mask_impermeable_2020.tif` medía 1339×1331 px a 30 m en vez de
4013×3991 px a 10 m, y su marca de tiempo coincidía al segundo con la de
`mask_urbano_t_mb_2020.tif`. El único año que se salvaba era 2025, fuera del rango
de la C3 — y al ampliar la C4 hasta 2025 habría caído también.

**Corrección.** Todo producto propio de la serie MapBiomas lleva el sufijo `_mb`,
también el numerador: `mask_impermeable_mb_<año>.tif`. El nombre canónico
`mask_impermeable_<año>.tif` solo lo escribe la serie MapBiomas en los años
**sin** Dynamic World (< 2016), donde es la única fuente posible. Las máscaras DW
de 2016–2024 se regeneran con `fix_impermeable_dw.py --todas --solo-mascaras`
antes de recomputar las series.

**Regla derivada.** Cuando dos series comparten directorio de salida, cada una
nombra sus productos con su sufijo; un fichero sin sufijo pertenece a la serie
canónica de la ciudad y ninguna serie alterna puede escribirlo. Comprobación
barata: la **resolución del ráster** delata la fuente (30 m MapBiomas / 10 m
Dynamic World), así que basta un `rasterio.open(...).transform` para detectar el
pisado sin recalcular una sola SUHI.

## 10. SUHI diurna y nocturna con todos los satélites disponibles

**Requisito metodológico:** la SUHI y el UTFVI se calculan y reportan **siempre
en ambas fases (día y noche)**, empleando **todos los sensores térmicos
disponibles** para cada fase, y los sensores independientes se corroboran entre
sí (una isla nocturna confirmada por 4 sensores es un hallazgo; la de un solo
sensor, una hipótesis):

| Sensor | Fase | Resolución | Periodo | Rol |
|---|---|---|---|---|
| Landsat 5–9 | día (~10:30) | 30 m | 1985+ | serie multidecadal fina diurna; referencia de validación |
| MODIS Terra/Aqua | día y noche (22:30 / 01:30) | 1 km | 2000+ | serie interanual día/noche + amplitud |
| VIIRS VNP21A1D/N | día y noche (~13:30 / 01:30) | 1 km | 2012+ | corroboración independiente de MODIS |
| ECOSTRESS L2T_LSTE | noche (hora variable) | 70 m | 2018+ | estructura nocturna fina moderna (LP DAAC) |
| ASTER AST_08 | noche (~22:30 hasta 2021; **deriva desde 2022**) | 90 m | 2011+ usable | único térmico fino nocturno histórico (LP DAAC) |
| **Sentinel-3 SLSTR** | día (~09–10 h) y noche (~21–22 h) | 1 km | 2016+ | **serie paralela** con cadencia diaria en V1 y V3; sucede a Terra (§10.11) |

### 10.1. MODIS día/noche (serie interanual)

MODIS Terra+Aqua (1 km) aporta la fase NOCTURNA que Landsat no puede medir. Se
computa el compuesto anual de LST día y noche (2000–2025), y sobre las máscaras
urbano_max y bosque_ref agregadas a la grilla de 1 km por fracción de área
(**urbano ≥50 %, bosque ≥50 %**) se obtienen SUHI diurna, SUHI nocturna y la
amplitud térmica diaria. Resultado en Iquitos: SUHI diurna ~3.4–4.7 °C según el
año, nocturna ~0.7–0.9 °C (la ciudad retiene algo de calor de noche pero mucho
menos que el exceso diurno); la amplitud urbana (~10 °C) supera a la del bosque
(~7.5 °C). La serie 2000–2025 (`run_modis_suhi_utfvi_series.py`) muestra SUHI
diurna en ascenso (~+0.27 °C/década) y nocturna estable (~0.9 °C, ruidosa).
Validación cruzada MODIS–Landsat diurna: r≈0.53. **QC nocturno**: bits 0–1 ≤ 01
(no ==00) con error de LST ≤ 2 K; exigir "good quality" descarta toda la banda
nocturna en la Amazonía nubosa (ver `suhi_gee/modis.py`). La separación
Terra/Aqua (`run_modis_horas.py`) verifica que la SUHI nocturna es estable a lo
largo de la noche (22:30: +0.73 °C ≈ 01:30: +0.74 °C en Iquitos 2020) — el
contraste no depende de la hora del sensor.

**Por qué el umbral de bosque es 50 % y no 80 % (revisión 2026-09-17).** Las
versiones anteriores de esta sección declaraban `bosque ≥80 %`. Al implementarlo
de verdad —en el camino de Sentinel-3 (§10.11), que agrega las máscaras
localmente y permite contar celda a celda— resultó que **siete de las quince
ciudades se quedaban sin ninguna celda de referencia**: Tarapoto con 51 celdas
urbanas y **cero** de bosque, y lo mismo Chachapoyas, La Merced, Satipo, Jaén
(3), Bagua Grande (9) y Tingo María (4). No es un defecto del sensor: en selva
alta y valle seco la referencia natural está fragmentada y ninguna celda de 1 km
llega a estar cubierta al 80 %.

| Ciudad | celdas de bosque >0 % | ≥25 % | ≥50 % | ≥80 % |
|---|---:|---:|---:|---:|
| iquitos | 1 537 | 1 334 | **1 187** | 967 |
| bagua_grande | 429 | 129 | **51** | 9 |
| jaen | 416 | 109 | **33** | 3 |
| chachapoyas | 112 | 0 | **0** | 0 |

Con **≥50 %** resuelven **11 de 15** ciudades. Siguen fuera Chachapoyas, La
Merced y Satipo —que tienen **cero** celdas a ese umbral— y Tarapoto, con 6, por
debajo del mínimo de 10. Es una **relajación deliberada y declarada** del
criterio, no un descuido: a 1 km una celda cubierta a medias sigue promediando
dosel con otra cosa, así que el valor de 1 km es un **estimador grueso** y el
fino (30–90 m) manda donde exista (§8.2, regla 4).

**Cómo se calcula la fracción: dos vías, ambas reproducibles.** El criterio es
uno, pero puede evaluarse de dos formas, y las dos quedan implementadas y
documentadas porque el protocolo exige reproducibilidad íntegra.

**Vía B (la que corre).** La fracción se calcula **en local**, sobre las máscaras
de 30 m que ya están en disco, con `suhi_gee/rejilla.py`:
`Resampling.average` sobre la máscara binaria da exactamente la fracción de área
cubierta por cada celda del sensor. La usan **los tres sensores de 1 km** —MODIS,
VIIRS y Sentinel-3— a través de la misma función, que es la única forma de
garantizar que sus cifras son comparables entre sí. GEE sigue generando los
compuestos; lo que baja a disco es el AOI recortado a 1 km, unas 40×40 celdas por
año, del orden de kilobytes. Los compuestos quedan archivados en
`<ciudad>/modis_1km/` y `<ciudad>/viirs_1km/`, de modo que la serie se puede
recomputar **sin volver a tocar Earth Engine**.

**Vía A (server-side, para reproducir dentro de Earth Engine).**
`gee_common.mask_fraccion_sensor(mask, escala_sensor, frac)` hace lo mismo con
`reduceResolution(mean)` + `reproject`, sin salir de GEE. Se conserva porque un
tercero que quiera reproducir el protocolo íntegramente en Earth Engine debe
poder hacerlo. **Dos avisos imprescindibles para usarla:**

1. **No pasarle `probe.projection()`.** Un compuesto de MODIS o VIIRS sale de
   reducir una colección y llega **sin proyección fija**, así que `projection()`
   devuelve el defecto EPSG:4326 a **1 grado** (~111 km), no a 1 km. Agregar de
   30 m a 111 km pide millones de píxeles por celda y `reduceResolution` falla.
   Por eso la función construye las dos proyecciones a partir de la escala en
   metros.
2. **A 30 m no cabe en memoria** sobre el compuesto multianual de Dynamic World,
   ni siquiera con `tileScale=16`, que es el máximo que admite `reduceRegion`.
   Subir la escala intermedia sí entra, pero **sesga la fracción al alza** porque
   engorda la máscara antes de agregarla. Medido en Bagua Grande: **51 celdas de
   bosque a 30 m, 129 a 100 m, 200 a 250 m y 205 a 500 m**. Es decir, la vía A es
   fiel solo si se le da una máscara ya materializada —exportada como *asset* de
   EE con `Export.image.toAsset`— en vez del compuesto calculado al vuelo. Ese es
   el paso extra que la vía B evita.

Esa es la razón de la elección: no es preferencia por lo local, es que la vía A
exige materializar las máscaras para no sesgar, y la vía B da el resultado exacto
sin paso intermedio. §3.1 sigue valiendo —GEE es el motor de cómputo y lo que baja
son productos recortados—; 40×40 celdas no es descargar un ráster para procesarlo
fuera.

**Efecto de aplicar por fin el criterio.** Hasta la
revisión de 2026-09-17, el conteo de soporte de `run_modis_suhi_utfvi_series.py`
y `run_viirs_series.py` **no implementaba la fracción de área**: hacía
`updateMask(mask)` y contaba píxeles a escala del sensor, que es un criterio de
**presencia** —la celda toca la máscara—. Los números lo delataban: para Bagua
Grande declaraba **522** celdas de bosque, cifra incompatible con el ≥80 % de
entonces (9 celdas) y del orden de la de presencia (429). En las ciudades de
referencia fragmentada, el «bosque de referencia» de 1 km promediaba celdas
mayoritariamente no forestales. Corregido: con fracción ≥50 %, Bagua Grande pasa
de 522 a **56** celdas, y sus series de MODIS y VIIRS se recalcularon enteras.

**Criterio de resolubilidad a 1 km (obligatorio antes de reportar).** Una máscara
puede tener área suficiente a 30 m y aun así **no estar resuelta** en la grilla de
1 km, si el núcleo urbano es pequeño o la referencia natural está fragmentada. Por
eso, antes de calcular la serie se cuenta el soporte de cada máscara en la grilla
del sensor y se aplica:

| Soporte a 1 km | Estado | Qué se reporta |
|---|---|---|
| 0 píxeles en cualquiera de las dos máscaras | `no_resoluble_1km` | **no se reporta SUHI de 1 km**; se declara la limitación y el SUHI se toma de los sensores finos (Landsat día 30 m; ECOSTRESS 70 m / ASTER 90 m noche) |
| 1–9 píxeles | `soporte_debil_1km` | se reporta, marcado como soporte débil (mediana sobre pocas celdas) |
| | | *Esta fila importa: al implementar la fracción se endureció por error a «<10 = no resoluble», y eso tiraba ciudades por UNA celda de diferencia según el alineamiento de la rejilla —Tocache da 10 celdas urbanas en la rejilla de Sentinel-3 y 9 en la de MODIS—. Restaurado el criterio original.* |
| ≥ 10 píxeles | ok | serie normal |

Verificado en las 15 ciudades. El chequeo reveló que las dos ciudades de valle
seco estaban mal referenciadas: con la referencia de bosque húmedo (`TREES>0.7`)
**Bagua Grande daba 0 celdas de 1 km** (no resoluble) y **Jaén solo 2** (soporte
débil), pese a tener área válida a 30 m. Al aplicar la referencia que les
corresponde —vegetación leñosa nativa, `trees + shrub_and_scrub > 0.5`, con el
análisis de sensibilidad de §4.5—
pasan a **522 y 689 celdas** respectivamente: eran resolubles, lo que fallaba era
la definición de la referencia, no el sensor. Esto ilustra el valor del chequeo:
un soporte nulo o mínimo a 1 km es, antes que una limitación del sensor, un
síntoma de que la máscara de referencia no representa el bioma de la ciudad.

El conteo (`n_px_1km`) queda en el JSON de cada serie, de modo que un valor con
soporte débil nunca se confunde con uno robusto.

**Aviso adicional para ciudades de topografía compleja.** El criterio anterior
resuelve el *soporte* de la máscara, no la *confusión física*. En ciudades
encajadas en valles —Chachapoyas, Jaén, Bagua Grande, Tingo María— un píxel de
1 km mezcla laderas de distinta altitud, pendiente y orientación, y de noche el
aire frío drena hacia el fondo del valle. Una diferencia térmica de 1 km puede
entonces reflejar topografía y no urbanización. En esos casos el SUHI nocturno de
referencia se toma de los sensores finos (ECOSTRESS 70 m, ASTER 90 m), y el valor
de 1 km se reporta solo como contraste, nunca como estimador principal.

**Deriva de la hora de paso de MODIS (2022–2025) — límite duro de la serie.**
Terra y Aqua dejaron de mantener su órbita heliosíncrona y su hora de paso ha
derivado. Medido sobre el inventario del propio proyecto
(`inventario_multisensor_multiciudad.csv`, ~2 900 observaciones por año y
plataforma, `modis_deriva_horaria.csv`):

| Plataforma y fase | Hora local estable 2002–2021 | 2023 | 2024 | 2025 | Deriva |
|---|---:|---:|---:|---:|---:|
| Terra día | 10.50 | 10.00 | 9.70 | **9.30** | **−72 min** |
| Terra noche | 22.60 | 22.10 | 21.80 | **21.40** | −72 min |
| Aqua día | 13.70 | 13.90 | 14.30 | **14.80** | **+66 min** |
| Aqua noche | 1.50 | 1.80 | 2.10 | **2.70** | +72 min |

La hora es **plana durante veinte años** y se mueve de forma monótona a partir de
2022, en sentidos opuestos (Terra se adelanta, Aqua se retrasa). El número de
observaciones por año es constante, así que no es un artefacto de muestreo.

Consecuencia metodológica, que **no es menor**: una hora de diferencia sobre la
curva de calentamiento diurno cambia la LST y, con ella, el contraste
urbano–bosque, porque las superficies impermeables se calientan mucho más rápido
que el dosel a media mañana. Los años 2022–2025 de MODIS **no son directamente
comparables** con 2000–2021, y una tendencia diurna ajustada sobre 2000–2025
—como el ~+0.27 °C/década citado arriba— mezcla señal urbana con desplazamiento
del muestreo horario. Reglas que se derivan:

1. Las tendencias MODIS se calculan sobre **2000–2021**, el tramo de hora estable,
   y los años posteriores se muestran marcados pero no entran en el ajuste.
2. La fase nocturna es **menos sensible**: el enfriamiento nocturno es más lento y
   más plano que el calentamiento matinal, pero la deriva de 72 min también se
   declara.
3. Para el periodo reciente el estimador preferente es **Landsat 30 m** (hora de
   paso estable ~10:15–10:30 en toda la serie) y, de noche, ECOSTRESS y ASTER.

Esto refuerza lo que ya decía §10.8: el aporte único de MODIS es la **fase
nocturna** y la longitud del registro, no la precisión del valor diurno.

### 10.2. VIIRS día/noche (corroboración independiente)

VIIRS (`VNP21A1D`/`VNP21A1N`, 1 km, diario, 2012+; `suhi_gee/viirs.py`) es un
sensor distinto de MODIS con algoritmo de LST propio: sirve como **segundo
testigo** de la fase nocturna. Resultado Iquitos 2020: SUHI nocturna VIIRS
+0.67 °C corrobora MODIS +0.73–0.77 °C. En nivel absoluto VIIRS es ~2.6 °C más
cálido (diferencia de algoritmo/emisividad), pero la **diferencia urbano−bosque
coincide**: la isla nocturna no es artefacto de un sensor.

### 10.3. ECOSTRESS nocturno fino (70 m, 2018+)

Vía LP DAAC (`run_ecostress_lpdaac.py` descarga; `run_ecostress_validar.py` y
`run_ecostress_producto_noche.py` componen). Tres reglas obligatorias aprendidas
del dato, sin las cuales el compuesto nocturno es espurio:

1. **Hora coherente.** La órbita de la ISS es precesante: "Night" cubre
   18:00–06:00 local, y el atardecer (18–21 h) aún registra 27–30 °C. Se filtra
   **noche profunda** (22–05 h, `--hour-window`); mezclar fases de enfriamiento
   lava el contraste (verificado: ventana coherente da contraste p05–p95
   ~5.0–5.2 °C vs ~4.0 °C con la ventana amplia).
2. **Anti-nube robusto.** Aunque la nube densa da LST=NaN, escenas "claras" con
   bruma inflan el compuesto por media (r espurio 0.22). Se compone por
   **mediana por píxel** y se descartan escenas con mediana fuera del rango
   físico nocturno (20–24 °C en selva baja, `--scene-med-range`).
3. **Cobertura urbana completa + modo anomalía.** Compositar valores crudos de
   noches con niveles absolutos distintos (medianas 20.4–23.9 °C) crea patrones
   espurios, y las escenas que cubren solo un fragmento del núcleo urbano dan
   SUHI no representativo (hasta −2.7 °C). Se exige cobertura urbana ≥85 %
   (`--min-urban-cov`) y se compone la **anomalía por noche** (cada escena menos
   su mediana espacial), modo por defecto.

Con esas reglas el SUHI nocturno ECOSTRESS de Iquitos es **positivo y
consistente**: +0.36 °C por escena (88 % de noches positivas) y +0.46 °C en el
producto de anomalía (`ECOSTRESS_night_product_70m.tif`).

**Qué NO es este producto.** A diferencia de MODIS, ECOSTRESS **no observa todas
las noches, ni a la misma hora, ni con frecuencia uniforme**: la órbita de la ISS
precesa y las adquisiciones dependen de la programación del instrumento. El
resultado es por tanto un **compuesto climatológico** de las noches disponibles,
no una serie temporal en el sentido en que lo es la de Landsat o la de MODIS. No
admite lectura de tendencia interanual ni comparación año contra año, y el número
de noches usables debe acompañar siempre a la cifra (§10.10). En todo el
proyecto son **1 247 adquisiciones nocturnas** para 15 ciudades y 8 años, y de
ellas solo una fracción supera los controles.

### 10.4. ASTER nocturno fino histórico (90 m, 2000+)

AST_08 (paso fijo ~22:30; `run_aster_lpdaac.py` + `run_aster_producto_noche.py`)
es, **entre los productos evaluados en este protocolo**, el único térmico fino
(< 100 m) nocturno anterior a 2018: Landsat solo observa de día en estas
ciudades, MODIS y VIIRS son de 1 km y 750 m, y ECOSTRESS empieza en 2018. La
afirmación se limita a ese conjunto y a la cobertura efectiva sobre estos AOI; no
es una revisión exhaustiva de todo archivo térmico existente. **Periodo real
disponible:** aunque AST_08 existe desde 2000, la búsqueda en LP DAAC para estos
15 AOI devuelve adquisiciones nocturnas desde **2005**, pero ninguna de las de
2005–2010 supera los controles de calidad: el registro nocturno **efectivamente
utilizable empieza en 2011** (1 237 adquisiciones nocturnas descargadas en
total). De 223 noches descargadas sobre Iquitos solo ~16 son usables (nubosidad).
Dentro de la ventana de hora estable todas las noches muestrean la misma fase de
enfriamiento → el compuesto es coherente y el contraste ciudad–bosque se ve
**más nítido que en ECOSTRESS** pese a la menor resolución.

**Deriva horaria de Terra: el producto se compone solo hasta 2021.** ASTER va a
bordo de **Terra**, el mismo satélite cuya deriva declara §10.1 para MODIS, y le
ocurre exactamente lo mismo: al agotarse el combustible dejó de mantenerse la
órbita heliosíncrona y la hora de paso se mueve de forma monótona desde 2022.
Medido sobre las adquisiciones del propio proyecto:

| Año | ASTER día | ASTER noche | Landsat día (control) |
|---|---:|---:|---:|
| 2000–2021 (mediana) | 10.55 | 22.62 | 9.9–10.2 |
| 2022 | 10.32 | 22.43 | 10.18 |
| 2023 | 10.02 | 22.25 | 10.17 |
| 2024 | 9.80 | 21.91 | 10.23 |
| **2025** | **9.18** | **21.17** | 10.18 |

Son **−82 min de día y −87 min de noche**, mientras Landsat permanece plano a lo
largo de los 41 años. Componer 2022–2025 junto a los años anteriores promedia la
noche de las 22:38 con la de las 21:17 — dos fases distintas del enfriamiento —,
que es justo lo que prohíbe la primera regla de §10.5. Y no era un residuo: **el
36 % de las adquisiciones nocturnas usables (45 de 124) procedía de esos cuatro
años**, y en Iquitos el 56 % (9 de 16).

Por eso el producto climatológico se compone **solo con los años de hora estable**
(`config.TERRA_ANIOS_HORA_ESTABLE = (2000, 2021)`). Las 417 adquisiciones
posteriores **no se borran**: entran al inventario con
`motivo = deriva_horaria_terra`, de modo que la exclusión sea auditable, y el JSON
del producto declara `anios_compuestos`, `n_excluidas_deriva_terra` y la hora
local mediana de las noches usadas. Con `--years` se abre la ventana a mano.

**Efecto de la corrección.** El nivel cambia poco en la mayoría de ciudades
(±0.3 °C), pero **Nueva Cajamarca invierte el signo** (−0.22 → **+0.37 °C**):
pasaba por ciudad sin isla nocturna y no lo era, el valor negativo lo producían
noches medidas más de una hora antes. Pucallpa sube de +0.70 a +1.03 y Tarapoto
de +0.67 a +0.84. En sentido contrario, la corrección deja sin base a tres
ciudades cuyo producto se sostenía en parte sobre los años derivados:
**Chachapoyas** se queda sin producto nocturno ASTER (su única noche usable era
de un año derivado), **La Merced** conserva ráster pero sin SUHI por escena, y
**Tingo María** queda con una sola noche. Es el resultado honesto: el registro
fino nocturno de estas tres ciudades era más débil de lo que aparentaba. **Máscara de nube obligatoria** (`--cloud-mode
fisico`, recomendado): AST_08 no viene libre de nubes y las nubes finas frías
(~11 °C sobre bosque nocturno) contaminan la referencia e **inflan** el SUHI; el
modo físico combina un piso de LST nocturna por bioma (≥18 °C en selva baja:
inercia del dosel + rocío ~22–23 °C) con descarte por QA, preservando 53–98 % de
cobertura con bosque limpio. Producto climatológico
(`ASTER_night_product_90m.tif`): SUHI nocturna mediana **+0.43–0.45 °C** (69 %
de noches positivas), consistente con ECOSTRESS y MODIS.

### 10.5. Reglas transversales de la fase nocturna

- **Componer por hora coherente** (nunca mezclar atardecer con madrugada). Incluye la **deriva de la plataforma**, no solo la hora nominal: el producto de ASTER incumplía esta regla sin que se notara, porque su hora de paso se movió 87 min entre 2021 y 2025 (§10.4).
- **Máscara de nube con criterio físico por bioma + QA**: en el térmico nocturno
  de paso esporádico las nubes frías inflan el SUHI vía la referencia de bosque.
- **Cobertura urbana completa y normalización por noche** en sensores de paso
  esporádico (ECOSTRESS/ASTER).
- **Separar el agua siempre**: el agua invierte su rol térmico (de día más fría
  que el bosque, 27.5 vs 28.6 °C; de noche más cálida, 21.9 vs 21.5 °C, por
  inercia térmica). Si no se separa, sesga el SUHI y el UTFVI nocturno
  malinterpreta los ríos como estrés urbano (§6).
- **Numerador climatológico**: en los productos nocturnos multianuales el
  numerador es el panel impermeable (unión de `impermeable_<año>`, §4.2).

### 10.6. Cuadro de consistencia multisensor (Iquitos)

| Fase | Sensor | SUHI | Base |
|---|---|---|---|
| Día | Landsat 30 m | +8.3…+8.5 °C (impermeable) | año 2020 |
| Día | VIIRS 1 km (~13:30) | +5.94 °C (media; rango 4.8–6.8) | serie 2012–2025 |
| Día | MODIS 1 km (~10:30) | +4.5…+4.7 °C | serie 2000–2025 |
| Noche | MODIS 1 km | +0.73…+0.90 °C | serie 2000–2025 |
| Noche | VIIRS 1 km | +0.60 °C (media; rango 0.15–1.47) | serie 2012–2025 |
| Noche | ECOSTRESS 70 m | +0.36…+0.46 °C | climatológico 2019–2025 |
| Noche | ASTER 90 m | +0.43…+0.45 °C | climatológico 2000–2025 |

Tres lecturas de este cuadro:

1. **La isla nocturna es real.** ~+0.4–0.9 °C, confirmada por cuatro sensores
   independientes (dos plataformas de 1 km y dos térmicos finos) y estable a lo
   largo de la noche; es un orden de magnitud más débil que la diurna.
2. **La resolución manda de día.** Landsat 30 m (+8.4) vs MODIS 1 km (+4.6): el
   píxel de 1 km promedia el núcleo urbano pequeño con la vegetación vecina y
   subestima el contraste ~45 %. Por eso el SUHI diurno de referencia es el fino.
3. **La hora de paso también manda.** VIIRS (~13:30, cerca del pico térmico) da
   +5.9 °C de día frente a +4.6 °C de MODIS Terra (~10:30) **a la misma
   resolución de 1 km**: la diferencia es de hora, no de sensor. Comparar SUHI
   entre sensores exige declarar la hora de paso. Corolario operativo: la regla
   «1 km < 30 m» solo es diagnóstica **entre sensores de la misma hora** (MODIS
   Terra vs Landsat); aplicarla a VIIRS confunde el efecto de hora con el de
   resolución.

### 10.7. Dónde la SUHI nocturna es robusta y dónde no (15 ciudades)

Consolidando las 15 ciudades por fase y resolución (`resumen_daynight_multiciudad.csv`):

| Grupo | Sensores de 1 km | Sensores finos (70–90 m) |
|---|---|---|
| **Tierra baja (< 400 m)**: Iquitos, Yurimaguas, Pucallpa, Puerto Maldonado | mediana **+0.86 °C**, negativos **0/8** | mediana +0.48 °C, negativos 1/8 |
| **Montaña (≥ 400 m)**: 11 ciudades de selva alta / valle / andina | mediana **+0.07 °C**, negativos **9/22** | mediana +0.25 °C, negativos 6/21 |

Lectura: **la isla de calor nocturna es un resultado sólido en las ciudades
amazónicas de tierra baja** — positiva en los cuatro sensores, sin una sola
excepción. En las ciudades de montaña la señal es débil y dependiente del sensor,
y las **excursiones grandes aparecen justamente en los sensores de 1 km**
(Satipo −2.62 °C con VIIRS y −1.67 con MODIS, frente a +0.23 y +0.19 con
ECOSTRESS y ASTER; La Merced −1.79 vs +0.11). La explicación es topoclimática: en
un valle de montaña la celda de 1 km mezcla la ciudad con el fondo de valle, donde
de noche se acumula aire frío por drenaje catabático, y con laderas de régimen
distinto; el resultado no mide urbanización sino relieve. **Regla:** en ciudades
de montaña la SUHI nocturna se reporta con los sensores finos, y un valor
nocturno de 1 km fuertemente negativo se trata como artefacto topoclimático hasta
que un sensor fino lo confirme.

### 10.8. Downscaling MODIS→100 m — probado y descartado

**Sin IA (validado contra Landsat).** Se prototipó un downscaling estadístico
estilo TsHARP/DisTrad
(regresión lineal LST≈b₀+b₁·NDVI+b₂·NDBI+b₃·Albedo a 1 km, aplicada a los
índices de 30 m + residuo grueso re-agregado; sin ML) y se validó contra la LST
Landsat, en compuesto anual y por **escena diaria**. Hallazgo empírico (Iquitos
2020): el downscaling **no mejora** la LST (reducción de RMSE ≈ +0.08 °C, y
hasta −3 °C peor en algún día; r=0.17–0.60). Razón física: la escena está
dominada por bosque uniforme de NDVI alto donde los índices no discriminan la
LST, y domina un sesgo sistemático MODIS–Landsat de ~−4.4 °C (hora de
paso/emisividad). **Conclusión:** el downscaling lineal no-IA es insuficiente
aquí; **no se justifica** la descarga masiva de MODIS diario.

**Downscaling CON IA — implementado y evaluado, también descartado.** A pedido,
se implementó el downscaling ML: **Gradient Tree Boosting** server-side en GEE
(`ee.Classifier.smileGradientTreeBoost` en modo REGRESSION) entrenado sobre 7
predictores biofísicos (NDVI, NDBI, NDWI, BSI, Albedo, elevación, pendiente)
agregados a 1 km, aplicado a los predictores de 30 m con re-agregación del
residuo grueso (`suhi_gee/downscale.py`). Evaluado anual y por escena diaria:
**tampoco alcanza buen rendimiento** (RMSE ≈ 5.1 °C anual y 2.9–6.6 °C diario,
r≈0.5–0.6). Más decisivo: **no acerca el SUHI a Landsat** (Iquitos 2020: SUHI
día MODIS 1 km +4.7 °C → ML 100 m +3.8 °C, frente a Landsat +8.3 °C). **Causa
física, no del método:** el sesgo MODIS–Landsat NO es uniforme — ~4 °C sobre
bosque pero ~8 °C sobre lo urbano — porque el píxel MODIS de 1 km promedia el
pequeño núcleo urbano caliente con la vegetación vecina; esa temperatura urbana
extrema **nunca fue captada** por MODIS y ningún modelo la reconstruye a partir
de predictores. Productos defendibles: (i) SUHI día Landsat 30 m (serie
multidecadal) y (ii) SUHI día/noche MODIS nativo 1 km — el aporte único de MODIS
es la fase NOCTURNA, no un día descalado. El módulo queda disponible por si se
aplica a ciudades con núcleo urbano de varios km, donde el píxel MODIS sí
resuelve superficie urbana.

### 10.9. Fase DIURNA de ECOSTRESS y ASTER — inventario

Los dos sensores que se integran fuera de GEE (§3.2) entraron al proyecto por su
fase **nocturna**, que es donde son insustituibles: son la única LST fina de noche
(70 y 90 m). Consecuencia práctica: durante un tiempo solo se descargaron gránulos
nocturnos (22h–04h local) y sus inventarios eran solo de noche, un hueco visible
en `inventario_multisensor_multiciudad.csv`, donde ASTER y ECOSTRESS aparecían con
una única fase mientras Landsat, MODIS y VIIRS aportaban día y noche.

La fase diurna se cataloga con el **mismo esquema** que la nocturna, de modo que
el inventario multisensor la integre sin cambiar de formato:

| | ECOSTRESS | ASTER |
|---|---|---|
| Producto | `ECOv002_L2T_LSTE` (tileado, GeoTIFF UTM) | `AST_08` v004, Surface Kinetic Temperature |
| Banda | `_LST.tif` (Kelvin) + `_cloud.tif` | `_SKT.tif` (DN × 0.1 K) |
| Resolución | 70 m | 90 m |
| Plataforma / paso diurno | ISS, hora variable (órbita precesante) | Terra, ~10:30 local |
| Cobertura | 2018 en adelante | 2000 en adelante |
| Gránulos diurnos sobre los 15 AOI | **8 476** | **2 820** |
| Adquisiciones diurnas inventariadas | **3 363** | **1 729** |
| De ellas, que superan los controles | **650 (19 %)** | **310 (18 %)** |

**Separación por fase en disco.** Los gránulos diurnos van a
`<ciudad>/ecostress_dia` y `<ciudad>/aster_dia`, **no** a las carpetas nocturnas.
No es cosmético: el compuesto de noche hace `glob` de `*_LST.tif` / `*_SKT.tif`
sobre su carpeta y solo descarta lo diurno por la ventana horaria, así que mezclar
ambas fases en un mismo directorio deja el producto nocturno a merced de un único
filtro. Descarga: `run_{ecostress,aster}_lpdaac.py --day` (filtro
`DataGranule.DayNightFlag = Day` del UMM-G).

**Criterios del inventario** (`build_inventario_diurno_lpdaac.py`). Réplica de los
del producto nocturno, con los umbrales **diurnos** que ya define §7.2 y
ajustados por altitud de la ciudad:

- `excluida / cobertura_clara_baja` — menos de 5 000 píxeles claros en el AOI.
- `excluida / mediana_anomala_nube_haze` — mediana de la adquisición fuera de
  `[scene_lst_med_min(elev), 45 °C]`.
- `parcial / cobertura_urbana_insuficiente` — la adquisición no cubre la fracción
  mínima de `mask_urbano_max`, así que su SUHI no sería representativo.
- `usada` — supera todos los controles.

Es un **inventario, no un producto**: cuenta y caracteriza adquisiciones (fecha,
hora local, píxeles claros, fracción de AOI despejada, mediana y el SUHI que
daría), y no compone ningún ráster diurno. Sirve para responder qué hay disponible
y con qué calidad antes de decidir si merece la pena un producto diurno fino.

**Lo que revela el inventario, ya construido.** La fase diurna es
**sistemáticamente más aprovechable que la nocturna** en estos dos sensores: pasa
los controles el 19 % de las adquisiciones ECOSTRESS y el 18 % de las ASTER,
frente al 11 % y 10 % de sus equivalentes nocturnas. Y aporta volumen: ECOSTRESS
suma 3 363 adquisiciones diurnas frente a 1 247 nocturnas, y ASTER 1 729 frente a
1 237. El registro **ASTER se extiende además hasta 2000** por la vía diurna,
cinco años antes que el nocturno, que empieza en 2005 (§10.4).

Que la fase diurna rinda más no la convierte en preferible para el SUHI: de día
el estimador principal sigue siendo **Landsat a 30 m**, con hora de paso estable y
serie continua desde 1985 (§10.1). El valor de este inventario es distinto —
permite decidir si compensa construir un producto diurno fino de 70/90 m para
casos donde 30 m no basta, y da la base para un análisis diurno/nocturno con el
**mismo** sensor, que evita mezclar plataformas al comparar fases.

Salidas: `<ciudad>/lst_fina/ECOSTRESS_day_inventory.csv` y
`ASTER_day_inventory.csv`, más `inventario_diurno_lpdaac_FUENTES.json` con
productos, bandas, citas y criterios. `build_inventario_multisensor.py` los
incorpora con `fase = dia`.

### 10.10. Número de observaciones — declaración obligatoria

Ningún valor multisensor se reporta sin el número de observaciones que lo
sustenta. La razón es que los cinco sensores difieren en dos órdenes de magnitud
de muestreo, y una cifra de ASTER y una de MODIS **no tienen el mismo estatuto**
aunque se impriman con los mismos decimales. Recuento del proyecto
(`inventario_multisensor_multiciudad.csv`, 15 ciudades):

| Sensor | Fase | Periodo | Observaciones | Naturaleza del producto |
|---|---|---|---:|---|
| Landsat | día | 1985–2025 | 6 647 | serie temporal anual (estimador principal) |
| MODIS | día | 2000–2025 | 155 449 | serie temporal, con el límite horario de §10.1 |
| MODIS | noche | 2000–2025 | 140 588 | serie temporal nocturna |
| VIIRS | día | 2012–2025 | 38 857 | corroboración independiente |
| VIIRS | noche | 2012–2025 | 37 618 | corroboración independiente |
| ECOSTRESS | noche | 2018–2025 | 1 247 (142 usables) | **compuesto climatológico**, no serie |
| ECOSTRESS | día | 2018–2025 | 3 363 (650 usables) | inventario (§10.9) |
| ASTER | noche | 2011–2021 compuesto (descargado 2005–2025) | 1 237 (124 usables, de ellas **45 excluidas por deriva**) | **compuesto climatológico**, no serie |
| ASTER | día | 2000–2025 | 1 729 (310 usables) | inventario (§10.9) |
| **Sentinel-3** | noche | 2016–2025 | **63 901 (13 358 usables, 21 %)** | serie paralela de 1 km (§10.11) |
| **Sentinel-3** | día | 2016–2025 | **56 000 (9 212 usables, 16 %)** | serie paralela de 1 km (§10.11) |

Reglas que se derivan:

1. **Declarar siempre N**, por ciudad y por fase, junto al valor. Para ECOSTRESS
   y ASTER, además, el número de adquisiciones que **superaron** los controles,
   que es mucho menor que el descargado: en el conjunto del proyecto solo pasan
   los controles el 10–11 % de las adquisiciones nocturnas y el 18–19 % de las
   diurnas (en Iquitos, ~16 noches usables de 223).
2. **No presentar como climatología** un producto con pocas escenas válidas. Con
   ~80 adquisiciones nocturnas por ciudad en veinte años (ASTER), el resultado es
   una **mediana de las noches disponibles**, condicionada a que fueran despejadas
   —lo que ya introduce un sesgo de buen tiempo— y no una climatología nocturna.
3. **No leer tendencias** en los sensores de paso esporádico (§10.3): su muestreo
   irregular en fecha y hora no lo permite.
4. Las ciudades donde una fase no alcanza muestra mínima se declaran como tales,
   en vez de rellenar el hueco con el sensor grueso (§10.7).

### 10.11. Sentinel-3 SLSTR — la serie que cubre lo que Terra se lleva

**Por qué se incorpora.** Terra agotó su combustible y se apaga, y con él se van
**dos** sensores de este protocolo: MODIS Terra y ASTER (§10.1, §10.4). Con ellos
desaparecen la única LST fina nocturna (90 m) y la ventana de 1 km de la mañana.
SLSTR ocupa exactamente esas dos ventanas —nodo descendente a las **10:00** y
ascendente a las **22:00** hora solar local— y su continuidad está asegurada:
**Sentinel-3C se lanza en octubre de 2026 y Sentinel-3D en 2029**, de modo que el
registro llega a los años treinta mientras Terra y Aqua terminan.

**Horas de paso medidas, no nominales.** Sobre las adquisiciones reales de estos
AOI, en hora de Perú: **noche 21:36–22:28** y **día 09:16–10:08**. Caen por tanto
en **V3** —donde estaba ASTER (22:36)— y en **V1**, junto a Landsat (09:59). La
asignación de ventanas de §8.2 no se supuso: se midió.

**Es una serie PARALELA.** No se fusiona con MODIS, VIIRS ni ASTER: son sensores
distintos con resoluciones distintas, y el protocolo no mezcla series (§9.1, §8.2
regla 4). Cada JSON de producto lo declara en un campo explícito.

#### Acceso: la tercera vía del protocolo

SLSTR **no está en el catálogo de Earth Engine** —solo entra OLCI, que es
óptico— y tampoco viene de LP DAAC. Se sirve por **openEO sobre el Copernicus Data
Space Ecosystem**, que **recorta en servidor** igual que GEE: a disco bajan los AOI
recortados (~1.5 MB por trimestre con un satélite, ~4 MB con los dos) y no los
gránulos de swath completo de 1 400 km. El principio de §3.1 se mantiene.

Tres cosas que hay que saber para reproducirlo:

1. **Autenticación por usuario y contraseña.** Los dos flujos sin contraseña están
   cerrados en este servidor: el **de dispositivo está deshabilitado** para el
   cliente `cdse-public` (`unauthorized_client`), y el **de código de
   autorización** no tiene `redirect_uri` válido a localhost. Las credenciales van
   en `~/.cdse.json`, **fuera del repositorio**.
2. **Por lotes, con batch jobs.** La descarga síncrona aguanta **un mes** pero
   revienta con un año entero (`Spark execution cancelled`, `502`). Los batch jobs
   son la vía prevista; se lanzan varios a la vez y se recogen según terminan.
   Lotes de 3 meses rinden mejor que los de 6: el coste no escala con el tamaño,
   así que trocear fino paraleliza mejor (4–5 min por lote de 3 meses frente a
   11–17 min por uno de 6).
3. **Reanudable por diseño.** `run_sentinel3_lst.py` salta los lotes ya en disco.
   Con la unidad de red cayéndose cada ~50 min no hay alternativa: las 15 ciudades
   son 600 lotes y ~1 GB.

#### Fase y enmascarado

- **Fase por ángulo cenital solar** (`sunZenithAngles > 90°` = noche), más robusto
  que filtrar por dirección de órbita y sin depender de un metadato aparte.
- **Nube por combinación**, igual que en ASTER (§10.4): el **bit 14 de
  `confidence_in`** (resumen de nube de SLSTR) **más el piso físico de LST
  nocturna por bioma** ajustado por altitud (§7.9). El bit solo no basta en la
  Amazonía: las nubes finas frías lo atraviesan y contaminan la referencia de
  bosque, inflando el SUHI.
- **Máscaras agregadas a 1 km por fracción de área**, con la misma función que
  MODIS y VIIRS (`suhi_gee/rejilla.py`, §10.1).

#### Lo que aporta, y lo que no

**Cadencia.** Sobre Iquitos, ASTER da **7 noches usables en once años**;
Sentinel-3 da **969 pasadas nocturnas usables en diez**. El error típico del SUHI
nocturno baja de ~0.15 °C a **0.02 °C**. En el conjunto de las 15 ciudades son
**63 901 pasadas nocturnas** (21 % usables) y **56 000 diurnas** (16 %).

Es un cambio de régimen, no una mejora incremental: con esa cadencia **un año
concreto de SUHI nocturno empieza a ser legible**, que es justo lo que §8.3
declara imposible con Landsat.

**Resolución.** A 1 km, **tres ciudades no tienen referencia natural en
absoluto**: Chachapoyas, La Merced y Satipo, con **cero** celdas de bosque
cubiertas al 50 %. En ellas el SUHI se toma de los sensores finos, como ya ocurría
con MODIS y VIIRS. Otras dos se reportan con **soporte débil declarado** conforme
a la tabla de §10.1: **Tarapoto** (6 celdas de bosque) y **Tocache** (9–10 celdas
urbanas según el alineamiento de la rejilla). Que una ciudad quede a un lado u
otro por una celda es un artefacto de rejilla, y por eso el protocolo la reporta
marcada en vez de descartarla.

#### Contraste con ASTER: coinciden

Una inspección preliminar sobre 8 ciudades sugirió que Sentinel-3 salía
**sistemáticamente por debajo** de ASTER. **Medido sobre las 11 ciudades donde
ambos producen valor, y con las incertidumbres de cada uno, no se sostiene:**

| Estadístico | Valor |
|---|---|
| Diferencia media ASTER − Sentinel-3 | **+0.14 °C** |
| Desviación típica entre ciudades | 0.52 °C |
| z de la diferencia media | **+0.90** — no significativa |
| Ciudades que superan 2 errores típicos | **2 de 11** |
| ASTER mayor en | 7 de 11 |

Lo que parecía un sesgo con signo era **el ruido de muestreo de ASTER**: con 3 a
10 noches usables por ciudad, su error típico va de 0.12 a **0.97 °C**
(Tocache), mientras el de Sentinel-3 está entre 0.017 y 0.042. Las diferencias por
ciudad —de −0.99 en Puerto Maldonado a +0.76 en Tocache— caben casi todas dentro
de la incertidumbre del propio ASTER.

**El efecto de la hora, medido dentro de Sentinel-3.** Sus pasadas nocturnas
barren de las 20 h a las 22 h, así que el efecto horario se puede estimar sin
comparar sensores, centrando cada ciudad en su propia mediana (14 261 pasadas, 12
ciudades):

| Hora local | 20 h | 21 h | 22 h |
|---|---:|---:|---:|
| Anomalía del SUHI (°C) | −0.112 | −0.052 | +0.061 |

La pendiente es de **+0.095 °C por hora**, así que extrapolar de la hora mediana
de Sentinel-3 a la de ASTER (22.6 h) da apenas **+0.06 °C** — una cuarta parte de
la diferencia mediana observada, y del mismo signo. Consistente con que el resto
sea ruido.

**Conclusión operativa:** los dos sensores miden lo mismo dentro de lo que ASTER
puede resolver, y Sentinel-3 lo fija con un error típico **un orden de magnitud
menor**. Aun así la serie va **paralela** y no sustituye a ASTER en el registro
histórico: coincidir en el nivel medio no autoriza a empalmar dos sensores de
resolución distinta en una sola serie temporal (§9.1, §8.2 regla 4).

#### Implementación

`suhi_gee/sentinel3.py` (módulo), `run_sentinel3_lst.py` (descarga por lotes) y
`build_sentinel3_suhi.py` (producto). Salidas: `<ciudad>/sentinel3/` con los
netCDF por lote, `S3_SLSTR_suhi_pasadas.csv` (una fila por pasada, con `estado` y
`motivo` como el inventario de ASTER) y `S3_SLSTR_product.json`; más
`sentinel3_suhi_multiciudad.csv` en el directorio de datos.

## 11. Contextualización climática y meteorológica

### 11.1. Eventos climáticos / naturales

Para separar la señal urbana de la variabilidad climática, la serie SUHI se
superpone con eventos naturales documentados (`config.CLIMATE_EVENTS`):

- **ENSO** (El Niño / La Niña) según el índice **ONI de NOAA CPC** (umbral
  ±0.5 °C, ≥ 5 trimestres consecutivos), eventos moderados o mayores; bandas
  verticales (rojo El Niño, azul La Niña; opacidad ∝ intensidad ONI).
- **Sequías amazónicas extremas** (2005, 2010, 2016, 2023–24) e **inundaciones
  récord** (2012, 2015, 2021), marcadas con símbolos (▼/▲); fuentes: Marengo,
  Lewis, Espinoza et al.; SENAMHI Perú.
- **Forzamiento volcánico**: erupción del **Pinatubo** (jun 1991), cuyo aerosol
  estratosférico enfrió la superficie en 1991–1993 (★).

Además se calcula una **composición por fase ENSO**: LST del bosque de
referencia y SUHI A medias en años El Niño vs Neutral vs La Niña (solo años
publicables).

**Análisis estadístico ENSO (`build_enso_stats.py`).** Pruebas de significancia
robustas a *n* pequeño y a la heterogeneidad entre ciudades:

1. **Agrupación por anomalías:** cada valor se convierte en anomalía respecto de
   la mediana de su ciudad (años publicables), para agrupar las 15 ciudades
   removiendo el efecto de nivel.
2. **Diferencia entre fases:** **Kruskal-Wallis** sobre las tres fases y
   **Mann-Whitney** para El Niño vs La Niña; se reporta H, p y medianas por fase.
3. **Relación con la intensidad:** **correlación de Spearman** de la anomalía
   frente al ONI (proxy anual), con ρ y p.
4. **Los tres términos, no dos:** el contraste se hace sobre la LST de la
   **superficie impermeable**, la del **bosque de referencia** y el **SUHI**. Sin el
   primero no se puede saber por cuál de las dos puertas entra el ENSO en la
   diferencia.
5. **Ciudad a ciudad, con control de falsos positivos:** el mismo contraste El
   Niño vs La Niña se repite en cada ciudad y las 15 pruebas se corrigen con
   **Benjamini-Hochberg al 10 %**, igual que en §12.5. Con quince contrastes
   simultáneos, uno «significativo» a p < 0.05 es lo esperable por azar.
6. **Tendencia:** independiente del ENSO, **Mann-Kendall + pendiente de Sen**
   sobre años publicables (`analisis_historico.py`).

**Hipótesis a contrastar** (no es un resultado asumido): el ENSO en fase cálida
y las sequías **elevan la LST del bosque de referencia**, porque el bioma entero
se calienta, con un efecto más fuerte sobre la referencia natural que sobre el
contraste SUHI. De ahí que numerador (impermeable) y denominador (bosque) se
analicen por separado, lo que permite que la hipótesis sea falsable: si el efecto
apareciera igual en ambos, no sería del bioma.

**Resultado del contraste** (`build_enso_stats.py`, 489 registros ciudad-año de
las 15 ciudades): la hipótesis se sostiene para la referencia y se rechaza para el
contraste.

| Variable | El Niño | Neutral | La Niña | Kruskal-Wallis | Spearman vs ONI |
|---|---:|---:|---:|---:|---:|
| LST de la superficie impermeable | +0.01 | −0.03 | +0.00 | p = 0.869 | ρ = +0.08 (p = 0.072) |
| LST del bosque de referencia | −0.01 | +0.09 | −0.12 | p = 0.594 | **ρ = +0.12 (p = 0.007)** |
| SUHI A | −0.01 | −0.07 | +0.09 | p = 0.041 | ρ = −0.02 (p = 0.670) |

*(anomalías en °C respecto a la mediana de cada ciudad)*

**La superficie impermeable no responde a la fase ENSO** (p = 0.869): el asfalto está
igual de caliente en El Niño que en La Niña. **El bosque de referencia sí, un
poco**, y es el único término con relación significativa con el ONI. La
consecuencia es que **el ENSO entra en el SUHI por el denominador y con el signo
contrario a la intuición**: como el SUHI resta el bosque, un El Niño que calienta
la referencia **baja** el SUHI. Eso es lo que muestran las medianas (+0.09 °C en
La Niña frente a −0.01 °C en El Niño) y por eso el contraste global roza la
significación (p = 0.041) mientras la correlación con la intensidad del ONI es
nula.

**El tamaño del efecto lo cierra.** Una décima de grado, frente a los **1.12 °C**
que mueve quitar una sola escena del compuesto (§12.7): es la décima parte del
ruido de muestreo. Y **ciudad a ciudad no se sostiene ninguna diferencia**: de las
15 pruebas de El Niño contra La Niña, solo Puerto Maldonado baja de p = 0.05
(p = 0.024) y no sobrevive a Benjamini-Hochberg al 10 %. **0 de 15.**

**Lectura.** El ENSO opera como el mes de captura (§12.5): **desplaza a las dos
superficies a la vez y la resta lo cancela**. Es otro argumento a favor de
publicar una diferencia contra una referencia local en lugar de una LST urbana
suelta —una serie de LST sí llevaría dentro la señal ENSO y habría que
descontarla—. Lo que **no** se puede concluir es que el ENSO no afecte al calor
que sufre la gente: afecta a la temperatura del aire y a la sequía, que este
indicador no mide. Los eventos se siguen señalando como bandas verticales en las
series por ciudad, como contexto de lectura y no como corrección.

Salidas: `enso_stats.json` y `enso_stats_FUENTES.json` (con el sello de
procedencia), `enso_por_ciudad.csv` —una fila por ciudad con las medianas por
fase, el contraste, su p y si supera el control de falsos positivos—,
`enso_anomalias.csv` —las 489 anomalías ciudad-año, para rehacer figuras sin
recomputar— y las figuras `fig7_enso.png` y `f16_enso.png` (informe).

### 11.2. Contexto meteorológico de las escenas — planteamiento y fuentes

Cuando la SUHI de un año baja en la serie 1985–2025, hay que poder distinguir si
es una señal real de la ciudad o un artefacto de las condiciones en que se
tomaron las escenas de ese año (lluvia reciente, suelo mojado, poca radiación).
Esta sección define ese diagnóstico. No es un filtro de calidad —los filtros
están en §7— sino una **capa de interpretación** que se aplica sobre años ya
declarados publicables.

**Qué puede y qué no puede mover la SUHI.** La SUHI de esta metodología es una
**diferencia** (mediana de la LST impermeable − mediana de la LST del bosque de
referencia, §4.2), así que un forzamiento que enfríe por igual a la ciudad y al
bosque **se cancela**. Solo importan los procesos **asimétricos**:

| Proceso | Efecto sobre la ciudad | Efecto sobre el bosque | Efecto neto sobre la SUHI |
|---|---|---|---|
| **Lluvia reciente** | El agua en asfalto, techos y suelo desnudo se evapora rápido y enfría mucho la superficie | El dosel ya transpira cerca de su máximo; gana poco | **Baja** |
| **Suelo húmedo** (0–7 cm) | Aumenta la evaporación en las superficies no impermeables de la trama urbana | Cambio pequeño, la raíz ya accede a agua | **Baja** |
| **Radiación solar baja** (día nublado) | Menos calentamiento de las superficies impermeables, que son las que más se calientan | El dosel se calienta poco de todos modos | **Baja** |
| **Nubosidad alta en la escena** | Menos píxeles válidos y sesgo hacia los huecos entre nubes, típicamente más húmedos | Igual | **Baja / ruido** |
| **VPD alto, aire seco y caliente** | Favorece el sobrecalentamiento de lo impermeable | El bosque se defiende transpirando | **Sube** |

De ahí los **signos esperados** que se contrastan: la SUHI debe correlacionar
**negativamente** con lluvia, humedad de suelo y nubosidad, y **positivamente**
con radiación solar y VPD. Exigir el signo esperado —y no solo la significación—
evita dar por buena una correlación que apunte al revés de la física. Es el mismo
criterio de plausibilidad que gobierna los descartes de §7.4.

Todas las variables se extraen en el **centroide del AOI_fijo** de cada ciudad y
en el **instante exacto del paso** que consta en los metadatos de cada escena.

**Estado atmosférico y del suelo — ERA5-Land horario.**

- **Dataset:** `ECMWF/ERA5_LAND/HOURLY` (GEE) · **Productor:** ECMWF / Copernicus
  Climate Change Service (C3S)
- **Resolución:** ~11 km (0.1°), paso horario · **Cobertura:** 1950 en adelante,
  cubre toda la serie 1985–2025
- **Bandas:** `temperature_2m`, `dewpoint_temperature_2m`, `skin_temperature`,
  `volumetric_soil_water_layer_1` (0–7 cm), `volumetric_soil_water_layer_2`
  (7–28 cm), `u_component_of_wind_10m`, `v_component_of_wind_10m`,
  `surface_solar_radiation_downwards_hourly`, `total_precipitation_hourly`
- **Cita:** Muñoz-Sabater et al. (2021), §16.

**Columna atmosférica — ERA5 single levels horario.**

- **Dataset:** `ECMWF/ERA5/HOURLY` (GEE) · **Productor:** ECMWF / C3S
- **Resolución:** ~28 km (0.25°), horaria · **Cobertura:** 1940 en adelante
  (en el catálogo GEE, desde 1943-03) — cubre la serie 1985–2025
- **Bandas:** `total_cloud_cover`, `low_cloud_cover`,
  `surface_solar_radiation_downwards`,
  `surface_solar_radiation_downward_clear_sky`, `boundary_layer_height`,
  `total_column_water_vapour`, `convective_available_potential_energy`,
  `instantaneous_10m_wind_gust`
- **Cita:** Hersbach et al. (2020), §16.

**Por qué se añade a ERA5-Land y no lo sustituye.** ERA5-Land es más fino
(~11 km) y está resuelto solo sobre tierra, así que sigue siendo la fuente de las
variables de superficie y suelo (T2m, punto de rocío, humedad del suelo,
temperatura de piel, viento, lluvia horaria). Lo que **no** tiene es la columna
atmosférica. ERA5 single levels la aporta, a costa de una malla más gruesa que
para un AOI de ~40 km equivale a una o dos celdas — aceptable porque el propósito
declarado es describir la situación sinóptica, no el microclima urbano (§11.3,
limitación 1). Está en el catálogo de Earth Engine, así que no rompe el principio
de §3.1: no hace falta el CDS API ni una descarga fuera de GEE.

Aporta cuatro cosas que el diagnóstico no tenía:

1. **Nubosidad independiente de la escena.** La nubosidad usada hasta ahora es
   `CLOUD_COVER` del metadato Landsat, y es **circular**: la propia nube decide
   qué píxeles sobreviven al enmascarado, de modo que correlaciona con la SUHI a
   través de un artefacto de muestreo (§11.4). Además es un estadístico de la
   **escena completa** (~185 km), no del AOI. Medido sobre 150 escenas de
   Yurimaguas, la nubosidad ERA5 sobre el AOI y el `CLOUD_COVER` de la escena
   apenas se parecen (ρ = +0.11): **no están midiendo lo mismo**. La de ERA5 no
   depende del enmascarado, así que permite contrastar el signo esperado sin la
   circularidad.
2. **Factor de modificación por nube**, `CMF = ssrd / ssrdc`: radiación recibida
   dividida por la de cielo despejado. Es mejor que la radiación absoluta que se
   venía usando porque **normaliza la geometría solar** (estación, hora, latitud)
   y aísla la atenuación por nube, con lo que se vuelve comparable entre las 15
   ciudades y entre meses. Al ser un cociente de dos bandas con el mismo convenio
   de acumulación, tampoco depende de ese convenio.
3. **Altura de la capa límite** (`blh`): un mecanismo ausente hasta ahora. Una
   capa somera concentra el calentamiento superficial; una profunda lo diluye,
   modulando el contraste urbano–bosque.
4. **Agua precipitable** (`tcwv`): además de variable explicativa, gobierna el
   error de la corrección atmosférica de la LST Landsat, así que es también una
   variable de control de calidad (§7.3).

*Validación previa del CMF* (150 escenas de Yurimaguas, antes de adoptarlo): se
mueve en 0.35–1.00 sin ningún valor fuera de \[0,1\], baja con la nubosidad total
(ρ = −0.58) y **más aún con la nube baja** (ρ = −0.76), que es la que realmente
bloquea al Landsat, y sube con la radiación de ERA5-Land (ρ = +0.77), que es un
producto independiente. Los tres signos son los que predice la física, así que el
cociente mide atenuación por nube y no un artefacto de acumulación.

**Precipitación diaria — CHIRPS v2.0.**

- **Dataset:** `UCSB-CHG/CHIRPS/DAILY` (GEE) · **Productor:** Climate Hazards
  Center, UC Santa Barbara
- **Resolución:** ~5.5 km (0.05°), diaria · **Cobertura:** 1981 en adelante
- **Banda:** `precipitation` (mm/día) · **Cita:** Funk et al. (2015), §16.

CHIRPS combina infrarrojo satelital con estaciones en superficie y es el estándar
para series largas de precipitación en la Amazonía, donde la red de pluviómetros
es escasa.

**Nubosidad y hora del paso — metadatos Landsat.** `CLOUD_COVER`,
`CLOUD_COVER_LAND` y `system:time_start` de `LANDSAT/L{T05,E07,C08,C09}/C02/T1_L2`
(USGS). Ya estaban recogidos en `<ciudad>/inventario_escenas.csv` (§7.6); este
análisis no los vuelve a pedir.

**Lo que NO se pudo usar, y por qué.**

- **GPM IMERG** (`NASA/GPM_L3/IMERG_V07`), que daría lluvia cada 30 minutos: solo
  existe desde **junio de 2000**, así que cubriría poco más de la mitad de la
  serie. Usarlo habría roto la homogeneidad del registro 1985–2025. Se descartó a
  propósito.
- **MODIS, VIIRS, ECOSTRESS y ASTER:** el proyecto no guarda inventario de escenas
  por fecha para estos sensores, solo los productos anuales ya compuestos, y sin
  las fechas individuales no se puede reconstruir su contexto meteorológico.
  Además **la serie SUHI anual es exclusivamente Landsat** (§8.3), así que el
  diagnóstico se hace sobre el sensor que realmente produce el valor.

### 11.3. Extracción, agregación y contraste estadístico

Para cada escena, con `t` = instante del paso (UTC) y el punto = centroide del AOI:

| Variable | Definición |
|---|---|
| `hora_local` | `time_utc − 5 h` (Perú es UTC−5 todo el año, sin horario de verano) |
| `t2m_C`, `d2m_C`, `skin_C` | ERA5-Land en la hora que contiene a `t`, convertido de K a °C |
| `hr_pct` | Humedad relativa a partir de T2m y Td, fórmula de Tetens |
| `vpd_kPa` | Déficit de presión de vapor = `es(T2m) − es(Td)`, Tetens |
| `swvl1_m3m3`, `swvl2_m3m3` | Humedad volumétrica del suelo, capas 0–7 cm y 7–28 cm |
| `viento_ms` | `sqrt(u10² + v10²)` |
| `rad_solar_hora_MJm2` | `surface_solar_radiation_downwards_hourly / 10⁶` |
| `pp_hora_mm` | Lluvia ERA5-Land en la hora del paso (m → mm) |
| `pp_3h_mm`, `pp_6h_mm`, `pp_24h_mm` | Suma de `total_precipitation_hourly` en las 3 / 6 / 24 h **anteriores** a `t` |
| `chirps_dia_mm` | Lluvia CHIRPS del día de la escena |
| `chirps_3d_mm`, `chirps_7d_mm`, `chirps_30d_mm` | Lluvia CHIRPS acumulada en los 3 / 7 / 30 días previos |
| `nub_era5_pct`, `nub_baja_era5_pct` | Nubosidad total y baja de ERA5 sobre el AOI en la hora del paso (%) |
| `cmf` | Factor de modificación por nube = `ssrd / ssrdc` (1 = despejado) |
| `blh_m` | Altura de la capa límite planetaria (m) |
| `tcwv_kgm2` | Agua precipitable en columna (kg/m²) |
| `cape_Jkg` | Energía potencial convectiva disponible (J/kg) |
| `racha_viento_ms` | Racha instantánea de viento a 10 m (m/s) |

**Fórmula de Tetens** usada para HR y VPD:
`es(T) = 0.6108 · exp(17.27·T / (T + 237.3))` en kPa, con T en °C.

**Agregación a año.** Cada año de la serie SUHI se resume con la **mediana** de
sus escenas (no la media: es robusta a una escena atípica), más
`frac_escenas_lluvia24h` = fracción de escenas del año tomadas con ≥1 mm de
lluvia en las 24 h previas. Solo entran años con `flag_calidad = publicable`
(§7.5).

**Contraste estadístico.** Las ciudades tienen niveles de SUHI muy distintos (de
~0 °C en Jaén a ~8.7 °C en Pucallpa), así que agruparlas en crudo mezclaría
diferencias entre ciudades con diferencias entre años. Se trabaja con
**anomalías por ciudad** —a cada variable se le resta la mediana de esa ciudad—,
igual que en el análisis ENSO de §11.1. Después:

- **Spearman** (no paramétrico, robusto a valores extremos) entre la anomalía de
  SUHI y la anomalía de cada variable meteorológica.
- Una variable se considera **utilizable para explicar** solo si es significativa
  (p < 0.05) **y** su signo coincide con el esperado por la física de §11.3.
- Para marcar años concretos: se toma el **20 % de años más fríos de cada ciudad**
  y se comprueba si alguna variable utilizable está también en su extremo
  (percentil 80 para las de signo negativo, percentil 20 para las de positivo).

**Limitaciones que hay que declarar.**

1. **ERA5-Land es un reanálisis a ~11 km.** No "ve" la ciudad: describe las
   condiciones sinópticas del entorno, no el microclima urbano. Es lo correcto
   para preguntar *en qué condiciones se tomó la foto*, pero no sustituye a una
   estación en superficie.
2. **CHIRPS a ~5.5 km** puede no capturar una tormenta convectiva local, muy
   frecuente en la Amazonía. Una escena puede figurar como seca y haber tenido
   lluvia a pocos km.
3. **El compuesto es anual** (§8.3), una mediana de varias escenas y no una foto
   única. La mediana amortigua el efecto de una escena mojada; el diagnóstico
   solo tiene sentido cuando *varias* escenas del año comparten condición.
4. **Correlación no es causa.** El análisis identifica coincidencias compatibles
   con un mecanismo físico conocido; no demuestra causalidad en un año concreto.
5. **El sesgo de muestreo por nubes** es real y no se corrige aquí: en un año muy
   nublado las escenas útiles tienden a caer en las ventanas despejadas, que no
   son representativas del año.

**Ficheros generados (para replicar).**

| Fichero | Contenido |
|---|---|
| `<ciudad>/meteo_escenas.csv` | Una fila por escena Landsat con las 17 variables meteorológicas |
| `meteo_escenas_multiciudad.csv` | Las 15 ciudades juntas |
| `meteo_escenas_FUENTES.json` | Datasets, bandas, resoluciones, citas y conversiones de unidades |
| `meteo_anual_multiciudad.csv` | Agregado ciudad-año + SUHI + anomalías por ciudad |
| `meteo_suhi_correlaciones.csv` | Spearman por variable, con signo esperado y significación |
| `meteo_suhi_diagnostico.csv` | Años fríos marcados y su causa probable |

Reproducción (entorno `islas2026_gee`, con earthengine-api y rasterio):

```bash
# 1) contexto meteorológico de cada escena (reanudable; ~17 min para 6 647 escenas)
python build_meteo_escenas.py --chunk 40
# 2) agregación anual, correlaciones y diagnóstico
python analiza_meteo_suhi.py
# 3) gráfico anotado con la franja de diagnóstico
python fig_ppt_suhi_eventos.py
```

### 11.4. Resultados: qué explica las caídas de la SUHI

Base: **6 647 escenas Landsat** de las 15 ciudades, agregadas a **488 pares
ciudad-año** con SUHI publicable.

Correlación de Spearman entre la anomalía de SUHI y la anomalía de cada variable
(anomalías por ciudad, n = 488):

| Variable | ρ | p | Signo esperado | ¿Coincide? | ¿Significativa? |
|---|---:|---:|:---:|:---:|:---:|
| Temperatura del aire a 2 m | **+0.381** | 2.8 × 10⁻¹⁸ | + | sí | **sí** |
| Déficit de presión de vapor (VPD) | **+0.352** | 1.2 × 10⁻¹⁵ | + | sí | **sí** |
| Radiación solar en la hora del paso | **+0.345** | 4.7 × 10⁻¹⁵ | + | sí | **sí** |
| **Altura de la capa límite** | **+0.340** | 1.1 × 10⁻¹⁴ | + | sí | **sí** |
| **Factor de modificación por nube (CMF)** | **+0.253** | 1.4 × 10⁻⁸ | + | sí | **sí** |
| **Nubosidad BAJA (ERA5, independiente)** | **−0.242** | 6.0 × 10⁻⁸ | − | sí | **sí** |
| Humedad del suelo 0–7 cm | **−0.175** | 1.0 × 10⁻⁴ | − | sí | **sí** |
| **Nubosidad total (ERA5, independiente)** | **−0.166** | 2.3 × 10⁻⁴ | − | sí | **sí** |
| Fracción de escenas con lluvia en 24 h | **−0.161** | 3.7 × 10⁻⁴ | − | sí | **sí** |
| Lluvia en las 24 h previas | **−0.132** | 3.5 × 10⁻³ | − | sí | **sí** |
| Nubosidad de la escena (`CLOUD_COVER` Landsat) | +0.143 | 1.6 × 10⁻³ | − | **no** | sí |
| Racha de viento a 10 m | +0.136 | 2.5 × 10⁻³ | − | **no** | sí |
| CAPE | −0.107 | 0.019 | *control* | — | sí |
| Lluvia acumulada 7 días antes | −0.041 | 0.370 | − | sí | no |
| Lluvia acumulada 30 días antes | +0.048 | 0.287 | − | no | no |
| **Agua precipitable (control de medida)** | −0.018 | 0.697 | *control* | — | **no** |

**Los diez primeros son los indicadores validados** —significativos y con el
signo que predice la física de §11.2— y son los que se llevan al gráfico.

**La cuestión de la nubosidad queda resuelta, y era un artefacto.** §11.2 planteó
que el signo contrario de la nubosidad podía venir de que la medida usada era
**circular**: el `CLOUD_COVER` del metadato Landsat describe la escena completa
(~185 km) y es la propia nube la que decide qué píxeles sobreviven al
enmascarado. La prueba consistía en repetir el contraste con una medida
independiente. El resultado es inequívoco:

| Medida de nubosidad | ρ | Signo | Veredicto |
|---|---:|:---:|---|
| `CLOUD_COVER` de la escena Landsat | +0.143 | ✗ | circular; se mantiene excluida |
| Nubosidad total ERA5 sobre el AOI | **−0.166** | ✓ | validada (p = 2.3 × 10⁻⁴) |
| Nubosidad **baja** ERA5 sobre el AOI | **−0.242** | ✓ | validada (p = 6.0 × 10⁻⁸) |

Medida sin circularidad, la nubosidad correlaciona **negativamente** con la SUHI,
tal como predice la física de §11.2, y lo hace **con más fuerza la nube baja** —que
es justamente la que bloquea al Landsat— que la total. El signo positivo del
metadato era, en efecto, un artefacto de muestreo. Se recuperan así dos
indicadores que estaban perdidos.

**Tres variables nuevas que aportan mecanismo, no solo confirmación:**

1. **La altura de la capa límite entra directamente al cuarto puesto**
   (ρ = +0.340, p = 1.1 × 10⁻¹⁴). Es un mecanismo que el análisis anterior no
   representaba: una capa límite somera concentra el calentamiento superficial y
   una profunda lo diluye, de modo que modula el contraste urbano–bosque.
2. **El CMF valida el mecanismo de la radiación por una vía independiente**
   (ρ = +0.253). Al normalizar por el cielo despejado quita la geometría solar y
   aísla la atenuación por nube, y coincide en signo y significación con la
   radiación absoluta — dos formas distintas de medir lo mismo que concuerdan.
3. **El agua precipitable NO correlaciona** (ρ = −0.018, p = 0.70). Es un buen
   resultado, no un resultado nulo decepcionante: entró como **variable de control
   de medida** (§12.4), y que no muestre relación con la SUHI indica que el sesgo
   de la corrección atmosférica **no se está filtrando al contraste**, algo
   esperable porque afecta a los dos términos de la resta y se cancela en buena
   parte. Si hubiera salido significativa, habría obligado a revisar la magnitud
   absoluta de toda la serie.

**Una variable nueva sale con el signo contrario:** la racha de viento
(ρ = +0.136, significativa). Se esperaba negativa —el viento mezcla y reduce el
contraste—, así que **se excluye del diagnóstico** con el mismo criterio que la
nubosidad de escena. La explicación más plausible es que las rachas acompañan a
situaciones convectivas y secas, de modo que la variable está actuando como proxy
de otra cosa; queda anotada como cuestión abierta y no como indicador.

Tres lecturas de esta tabla:

1. **Manda el estado instantáneo, no la lluvia acumulada.** Las variables del
   momento del paso (T del aire, VPD, radiación) son las más fuertes; la lluvia
   de 7 y 30 días antes **no correlaciona en absoluto**. Tiene sentido físico: la
   superficie urbana se seca en horas, no en semanas. Importa si llovió *anoche*,
   no si el mes fue lluvioso.
2. **La nubosidad sale significativa pero con el signo contrario** (ρ = +0.102):
   más nubes en la escena van con *más* SUHI, no menos. La explicación más
   probable es el sesgo de enmascarado —en una escena nublada solo sobreviven los
   huecos despejados, que son los más soleados y calientes—, el mismo efecto que
   §11.3 declara como limitación 5. **Por eso se excluye del diagnóstico:** usarla
   sería confundir un artefacto de muestreo con un mecanismo físico.
3. **Los tamaños de efecto son moderados** (ρ máximo 0.35). La meteorología del
   día del paso modula la SUHI, pero no la determina: queda mucha varianza que
   responde a la ciudad misma.

**Años fríos y su causa probable.** Tomando el **20 % de años más fríos de cada
ciudad** (104 casos en las 15 ciudades), **76 de 104 (73 %)** tienen al menos un
indicador validado en su extremo de enfriamiento. Los 28 restantes quedan como
`sin_explicacion_meteo`. En las tres ciudades del reporte:

| Ciudad | Año | SUHI (°C) | Anomalía | Indicadores en su extremo |
|---|---|---:|---:|---|
| Pucallpa | 1987 | 6.77 | −1.56 | T aire, VPD, radiación, frac. lluvia, lluvia 24 h |
| Pucallpa | 1989 | 7.53 | −0.80 | T aire, VPD, radiación, frac. lluvia, lluvia 24 h |
| Pucallpa | **1993** | **6.31** | **−2.02** | T aire, VPD, radiación |
| Pucallpa | 2008 | 7.09 | −1.24 | T aire, VPD, radiación |
| Tarapoto | 1986 | 3.41 | −2.06 | VPD, radiación, lluvia 24 h |
| Tarapoto | 1991 | 3.52 | −1.96 | **los 6** |
| Tarapoto | 1992 | 4.59 | −0.88 | **los 6** |
| Tarapoto | **1996** | **3.31** | **−2.17** | T aire, VPD, radiación, suelo, lluvia 24 h |
| Iquitos | 1986 | 6.11 | −0.93 | **los 6** |
| Iquitos | **1993** | **4.99** | **−2.05** | T aire, VPD, radiación, suelo, lluvia 24 h |
| Iquitos | 1994 | 5.36 | −1.69 | T aire, VPD, radiación, suelo, frac. lluvia |

**El mínimo de cada ciudad está explicado.** Pucallpa 1993 e Iquitos 1993 —los dos
mínimos de la serie— y Tarapoto 1996 coinciden con pases tomados en aire frío y
húmedo, con poca radiación y, en dos de los tres casos, suelo mojado. **1993 fue
un año de pases malos, no un año en que la isla de calor desapareciera.**

Los casos sin explicación meteorológica —Iquitos 2002, Tarapoto 2003, 2011 y
2018— son los que merecen mirarse como posible señal urbana real (obra, cambio de
cobertura) o como problema de la máscara de ese año.

**Cómo leer la franja del gráfico.** La franja bajo la serie de SUHI muestra, por
ciudad y año, **cuántos de los indicadores validados están en su extremo de
enfriamiento** (0 = blanco, el máximo = azul oscuro). Un año bajo con la casilla oscura es
**sospechoso de artefacto de muestreo**; un año bajo con la casilla clara es
**candidato a señal real** y merece investigarse. La franja solo se dibuja en años
`publicable`: los de menor calidad (círculo hueco en la serie) no tienen
diagnóstico porque no entran en el cálculo de percentiles.

## 12. Drivers del SUHI: qué lo explica, qué lo causa

Este capítulo reúne el análisis de atribución. Va de lo más directo a lo más
estructural: qué variable acompaña al SUHI año a año (§12.1), cómo cambia la
cobertura del suelo que lo produce (§12.2), qué índices resumen esa
transformación (§12.3), cuál de los dos términos de la resta se mueve (§12.4) y,
y qué cambios del territorio lo acompañan. En todo el
capítulo se habla de **asociación, no de causalidad**.

### 12.1. Drivers del SUHI (`build_drivers.py`)

Objetivo: identificar qué variable está directamente relacionada con el aumento
anual del SUHI, separando **urbanización** (expansión impermeable) de **clima**
(temperatura del bosque). Variables por año: `area_imperm_ha` (proxy de
expansión), `ref_bosque_LST` (proxy climático), `anio`. Respuesta =
`SUHI_A_expansion`.

1. **Por ciudad** — Spearman de SUHI frente a cada driver; Mann-Kendall del área
   impermeable y del SUHI vs año.
2. **Global** — anomalías por ciudad (elimina niveles) + **regresión múltiple
   estandarizada** `SUHI ~ area_impermeable + LST_bosque` (β comparables) y
   correlaciones simples, para atribuir la variación a expansión vs clima.

**Qué establece y qué no establece este análisis.** Una regresión sobre datos
observacionales dice "cuando aumenta X, Y tiende a aumentar"; **no** demuestra que
X cause Y. El objetivo declarado es, por tanto, determinar **qué variable presenta
la asociación estadística más fuerte con la variación interanual del SUHI**,
separando la expansión urbana de la variabilidad térmica del entorno natural. No
se afirma causalidad: no hay asignación aleatoria, ni control de confusores no
observados, ni diseño cuasi-experimental que la sustente.

Con esa lectura, la expectativa —coherente con §11.1— es que el área impermeable
muestre la asociación dominante (β del área >> β del bosque). Si se cumple, la
formulación correcta es "la expansión impermeable es el factor **asociado** de
forma más fuerte al aumento del SUHI", y el mecanismo físico que lo haría
plausible (impermeabilización del suelo, pérdida de evapotranspiración, mayor inercia
térmica) se cita como interpretación, no como demostración. Salidas:
`drivers_stats.json`, `fig9_drivers.png`.

### 12.2. Drivers de cobertura: qué cambios del territorio acompañan al SUHI

§12.1 mide dos variables —área impermeable y LST del bosque de referencia— y
separa así urbanización de clima. Falta la dimensión intermedia: **qué le pasa a
la cobertura del suelo**. Una ciudad amazónica no se expande sobre un territorio
quieto; pierde bosque, lo convierte a mosaico agropecuario y solo una parte de esa
transformación acaba siendo superficie impermeable. Esas fases tienen firmas térmicas
distintas —§9.2 las cuantifica: el mosaico agropecuario está a +3.69 °C sobre el
bosque, el suelo desnudo antrópico a +6.33 °C y la infraestructura urbana a
+9.35 °C— así que el camino de conversión importa, no solo el punto de llegada.

**Fuente.** La serie anual de MapBiomas C4 (1985–2025, 30 m), que es la única
capaz de cubrir cuatro décadas con el mismo esquema de clases. Todo se mide dentro
del `AOI_fijo`, la misma ventana en la que se calcula el SUHI.

| Variable | Definición (clases de §9.2) |
|---|---|
| `bosque_ha` | Formación boscosa natural: clases **3 + 4 + 6** (tierra firme, seco, inundable). Se incluye la 4 para que las ciudades de valle seco no figuren como "sin bosque": su formación boscosa es otra, no inexistente |
| `bosque_frac` | `bosque_ha` / área del AOI |
| `deforestacion_ha` | `bosque_ha(t−1) − bosque_ha(t)`; positivo = pérdida |
| `deforestacion_acum_ha` | Bosque del primer año − bosque del año *t* |
| `impermeable_ha` | Clase **24** |
| `agropecuario_ha` | Clases **21, 15, 40, 35, 9**: cobertura antrópica **no impermeable** |
| `veg_no_boscosa_ha` | Clases **12, 66, 51, 11, 82** |
| `suelo_desnudo_ha` | Clases **25, 68, 23, 30, 92** |
| `agua_ha` | Clase **33** |
| `bosque_a_urbano_ha` | Píxeles que eran bosque en *t−1* y son clase 24 en *t* |
| `bosque_a_agro_ha` | Ídem hacia cobertura agropecuaria |

**Las dos últimas son transiciones píxel a píxel, no diferencias de totales.** Es
una distinción que importa: una resta de áreas dice que hay más ciudad y menos
bosque, pero no si la ciudad creció *sobre* el bosque o sobre pasto ya deforestado
hace veinte años. Solo el cruce de las dos capas anuales lo separa, y son procesos
con implicaciones distintas para la planificación.

**Contraste con las tres series de SUHI, sin mezclarlas** (§9.1): la diurna
MapBiomas (1985–2025), la diurna Dynamic World (2016–2025) y la nocturna MODIS
(2000–2025, `suhi_night`). Se usa **Spearman** sobre años publicables, y una
variable se considera **utilizable** solo si es significativa (p < 0.05) **y** su
signo coincide con el esperado por la física —más bosque enfría; más impermeable,
más suelo desnudo y más conversión calientan—, el mismo criterio de §11.2 que
evita dar por buena una correlación que apunte al revés.

**Tres advertencias que acompañan siempre al resultado:**

1. **Asociación, no causalidad** (§12.1). No hay asignación aleatoria ni control
   de confusores.
2. **Colinealidad.** Pérdida de bosque, expansión impermeable y tiempo avanzan
   juntos: sus correlaciones no son efectos independientes y no deben sumarse
   como si lo fueran.
3. **El *n* manda tanto como ρ.** La ventana Dynamic World tiene 10 años y la
   nocturna MODIS 26; con esas longitudes un ρ alto no es evidencia fuerte, y por
   eso el *n* se imprime junto a cada correlación.

Implementado en `build_drivers_cobertura.py`. Salidas por ciudad:
`drivers_cobertura.csv` (una fila por año), `drivers_cobertura.json`
(correlaciones) y `fig_drivers_cobertura.png`, que se incrusta en **los dos
reportes** —MapBiomas y Dynamic World— con la serie diurna que corresponde a cada
uno y la nocturna en ambos. Consolidado:
`drivers_cobertura_multiciudad.csv`.

### 12.3. Trazabilidad: el sello de procedencia

El **sello de procedencia** (`procedencia.py`) acompaña a cada producto derivado
con: commit y rama de git, si el árbol de trabajo estaba limpio —si no lo estaba
se avisa, porque entonces el commit **no** identifica el código que corrió—, el
comando exacto, la versión de Python y la plataforma, los parámetros usados
(agrupaciones de clases, colección MapBiomas, umbrales) y el SHA-1 de los ficheros
de entrada. Sin ese bloque, un CSV en disco no permite saber con qué código ni con
qué parámetros se generó, y la cifra deja de ser verificable.

Todo producto derivado se acompaña además de su consolidado multi-ciudad y de un
`*_FUENTES.json` con las fórmulas, unidades, umbrales e insumos, de modo que
cualquier cifra publicada se pueda rastrear hasta el fichero y el código que la
produjeron.

**Nota sobre los índices derivados retirados.** Una versión anterior de este
protocolo publicaba en esta sección seis índices de cobertura —tasa de consumo de
suelo, tasa de deforestación, presión de conversión urbana, sellado urbano, razón
verde/construido e índice térmico de la cobertura— y, en §6.5, el área verde por
habitante con el ODS 11.3.1 y el RSEI. **Se retiraron**: ninguno aportaba una
lectura que se sostuviera por sí sola —el sellado urbano y la razón
verde/construido resultaron ser la misma medida invertida (ρ = −0.90), el índice
térmico no tiene relación con lo urbano (ρ = −0.02) y lo encabezan las tres
ciudades no amazónicas, el ODS 11.3.1 cambia de veredicto según la fuente de
población y el RSEI no cruza el cambio de sensor de 2013—. Los productos y el
código quedan archivados en `_retirado_indices_derivados/`. De la familia se
conservan los dos que sí se explican y sí dan resultado: el **UTFVI** (§6.1) y la
**capacidad de enfriamiento del verde urbano** (§6.5).

Las cantidades de cobertura que aquellos índices resumían —hectáreas
impermeables, hectáreas de bosque, deforestación acumulada— se siguen calculando
(§12.2) y se siguen usando como **variables candidatas** en las pruebas de
drivers de §12.7 y §12.9, que es donde vive el resultado de que ninguna de ellas
explica el cambio del SUHI.

### 12.4. Por qué sube o baja el SUHI: descomposición en sus dos términos

El SUHI es una **resta**: `SUHI = LST_impermeable − LST_bosque_referencia`.
Tratarlo solo como un número agregado esconde que puede subir por dos motivos
opuestos —que la ciudad se caliente, o que el bosque se enfríe— y que cada uno
exige una explicación y una respuesta distintas. Esta sección separa los dos
términos y busca los drivers de cada uno.

La reconstrucción es directa: la serie ya guarda `ref_bosque_LST_C`, así que
`LST_impermeable = SUHI + ref_bosque_LST_C`.

**Atribución de la tendencia.** Como el SUHI es una diferencia, su pendiente es la
diferencia de pendientes: `sen(SUHI) = sen(LST_urb) − sen(LST_bos)`. Se reporta
cuánto aporta cada término y su peso relativo. Ejemplo medido en Pucallpa
(MapBiomas, años publicables): el impermeable se calienta a **+0.135 °C/año** y el
bosque de referencia a **+0.108 °C/año**, de modo que el SUHI solo sube
**+0.037 °C/año**. Leer únicamente el SUHI llevaría a concluir que apenas pasa
nada, cuando lo que ocurre es que **el bioma entero se está calentando** y el SUHI
es el pequeño residuo de dos señales grandes. Es exactamente el tipo de conclusión
que la descomposición hace visible y el agregado oculta.

#### Resultado en las 15 ciudades: el SUHI capta una fracción del calentamiento

> **Aviso:** las cifras de esta subsección proceden de un ajuste sobre la serie
> completa y **están afectadas por el escalón instrumental de 2013**, medido más
> abajo. Se conservan porque la comparación con la versión corregida es
> instructiva, pero **la estimación válida es la de la tabla por eras**.

Aplicada la descomposición a la serie MapBiomas homogénea de las 15 ciudades
(`descomposicion_suhi_multiciudad.csv`):

| Término | Mediana | Rango | Ciudades con tendencia positiva | En cuatro décadas |
|---|---:|---|:---:|---:|
| LST de la superficie impermeable | **+0.132 °C/año** | +0.042 a +0.187 | **15 / 15** | **+5.3 °C** |
| LST del bosque de referencia | **+0.079 °C/año** | +0.026 a +0.158 | **15 / 15** | **+3.1 °C** |
| SUHI (la diferencia) | +0.035 °C/año | −0.015 a +0.082 | 14 / 15 | +1.4 °C |

**El bosque de referencia se calienta en las 15 ciudades, a un ritmo equivalente
al 76 % del calentamiento urbano.** La consecuencia metodológica es de primer
orden: como el SUHI es una resta, **capta solo alrededor de un cuarto del
calentamiento superficial que estas ciudades experimentan**. Reportar únicamente
el SUHI —+1.4 °C en cuatro décadas— transmitiría que el cambio térmico es modesto,
cuando la superficie impermeable se ha calentado unos +5.3 °C y el bosque unos
+3.1 °C. **El SUHI mide contraste, no calentamiento**, y esa distinción debe
declararse en cualquier lectura de estos resultados.

El caso que mejor lo ilustra es **Tingo María**, la única ciudad con tendencia
SUHI negativa (−0.015 °C/año, p = 0.034). Leído solo el agregado, parecería que su
isla de calor se está reduciendo. La descomposición muestra lo contrario: su
superficie impermeable **también se calienta** (+0.042 °C/año), y el SUHI baja
porque su bosque de referencia se calienta aún más rápido (+0.067). No es una
ciudad que mejore; es una referencia que se degrada.

**Cautela obligatoria sobre la magnitud del término del bosque.** Un
calentamiento de ~+3 °C en cuatro décadas en la LST del bosque es **mayor de lo
que muestran los registros de temperatura del aire** para la región, así que la
cifra no debe tomarse al pie de la letra como calentamiento climático. Hipótesis
que la explicarían y que este protocolo aún no separa:

1. **Degradación real de la superficie**: el bosque de referencia se fragmenta,
   pierde humedad de suelo y sufre efecto de borde a medida que la matriz agrícola
   avanza (§12.2 mide esas variables y permite contrastarlo).
2. **Sesgo de muestreo por nubes**: el filtro de calidad retiene los días
   despejados, y si la frecuencia de días despejados —y por tanto secos— aumenta
   con el tiempo, la LST media anual sube sin que el clima cambie. **Contrastado
   en §7.7 y en buena medida descartado**: la fracción de escenas en estación
   seca solo deriva de forma significativa en **1 de las 15** ciudades
   (Yurimaguas) y el día juliano mediano en **ninguna**. El sesgo de muestreo
   sigue existiendo como limitación (§11.3), pero no está *aumentando* con el
   tiempo, así que no explica una tendencia.
3. **LST no es temperatura del aire**: la superficie responde con mucha más
   amplitud que el aire a cambios de humedad del suelo y de evapotranspiración, de
   modo que un calentamiento del aire modesto puede traducirse en uno superficial
   bastante mayor.
4. **Deriva del método**: cambio de sensor a lo largo de la serie (L5 → L7 → L8/9)
   y correcciones atmosféricas distintas. **MEDIDA, y no es pequeña** — ver abajo.

#### La hipótesis 4, medida: hay un escalón instrumental de +1.02 °C en 2013

Comparando la mediana de 2005–2012 con la de 2013–2020 sobre las 15 ciudades:

| Serie | Escalón en 2013 |
|---|---:|
| LST del bosque de referencia | **+1.02 °C** |
| LST de la superficie impermeable | ~+1.0 °C |
| **SUHI** | **+0.02 °C** |

El paso de Landsat 7 a Landsat 8 introduce **un grado de escalón en el nivel** de
LST. El SUHI, por ser una diferencia entre dos superficies medidas en la misma
escena, **lo cancela por completo**. Los términos por separado, no.

**Consecuencia obligatoria y retroactiva:** las tendencias de `LST_impermeable` y
`LST_bosque` **no se pueden ajustar sobre 1985–2025**. Un ajuste de 41 años sobre
una serie con un escalón de un grado a la mitad devuelve una pendiente inflada que
no es física. Las cifras de la tabla anterior —+0.132 y +0.079 °C/año— **quedan
retiradas como estimación de tendencia física** y se conservan solo como
descripción del ajuste ingenuo, para que la comparación sea auditable.

**Lo que sí es defendible: la descomposición dentro de cada era instrumental.**

| | L5/L7 (1985–2012) | L8/L9 (2013–2025) |
|---|---:|---:|
| LST impermeable | +1.36 °C/década | +1.26 °C/década |
| LST bosque de referencia | +0.84 | +0.34 |
| **SUHI** | **+0.55** | **+0.60** |
| Bosque / impermeable | 61 % | 27 % |
| Amplificación (imperm/bosque) | 1.47 | 1.91 |
| Acoplamiento imperm–bosque | r = 0.781 | r = 0.825 |
| SUHI al alza | 12 / 15 | 13 / 15 |

Tres lecturas, y las tres cambian conclusiones anteriores:

1. **La tendencia del SUHI es +0.55 y +0.60 °C/década en las dos eras**, con
   sensores distintos y periodos distintos. Esa **replicación entre instrumentos
   independientes** es el argumento más fuerte de que el aumento es real y no
   instrumental — más fuerte que cualquier ajuste sobre la serie completa.
2. **El bosque de referencia sigue calentándose dentro de cada era** (+0.84 y
   +0.34), así que el fenómeno existe; lo que estaba inflado era su magnitud. La
   afirmación «el bosque se calienta al 76 % del ritmo urbano» **se corrige a
   61 % en la primera era y 27 % en la segunda**.
3. **El acoplamiento entre las dos superficies se mantiene dentro de cada era**
   (r = 0.781 y 0.825), de modo que **no** es un artefacto del escalón
   compartido: es físico.

**Regla general que de aquí se deriva** (§8.8): todo estadístico de **nivel** debe
declarar su era instrumental; los de **diferencia** pueden cruzarla. Es la misma
lección que el RSEI (§6.5), que mide un nivel y por eso no cruza 2013.

Con el escalón ya medido, las hipótesis 1 a 3 siguen abiertas para explicar el
residuo: el término del bosque se reporta como observación **por era**, con su
magnitud y su incertidumbre, y no como conclusión climática.

#### Qué puede mover la LST del bosque de referencia

| Familia | Mecanismo |
|---|---|
| **Forzamiento atmosférico** | Aire más cálido y seco (T2m, VPD) y más radiación recibida suben la LST del dosel; lluvia reciente, suelo húmedo y nubosidad la bajan. En fase cálida del ENSO y en sequía amazónica el bosque entero se calienta (§11.1, verificado: ρ = +0.12, p = 0.007), pero el impermeable no responde (p = 0.869) |
| **Cambio del propio bosque** | Fragmentación y efecto de borde: si la matriz agrícola se acerca, el bosque remanente se calienta sin que la ciudad haya cambiado. Se controla con las variables de §12.2 |
| **Medida** | Ver más abajo: la corrección atmosférica del térmico |

#### Qué puede mover la LST de la superficie impermeable

| Familia | Mecanismo |
|---|---|
| **Forzamiento atmosférico** | El mismo que para el bosque — y ahí está la clave: **afecta a los dos términos a la vez y se cancela en parte al restar**. Por eso una correlación fuerte con el SUHI *neto* es mucho más exigente, y más informativa, que una correlación con cualquiera de los términos por separado |
| **Propiedades de la superficie** | Cuánta área es impermeable (ISU), cuánta vegetación queda por unidad impermeable (RVC), qué mezcla de coberturas la rodea (ITC), y los materiales: un techo metálico o asfalto nuevo tiene albedo e inercia térmica distintos de un techo de teja o de un tejado envejecido |
| **Medida** | Emisividad asumida y corrección atmosférica |

#### Factores que afectan a la MEDIDA de la LST, no a la superficie

Distinguirlos importa: una tendencia en la LST puede venir de la superficie o del
método con que se recupera. Lo que el estado del arte del proyecto sostiene
(§17: Malakar et al. 2018; Sekertekin y Bonafoni 2020; Wan 2014; Hulley et al.
2015; Zhou et al. 2019):

1. **Vapor de agua en columna — el término dominante.** La recuperación de LST
   desde un canal térmico depende de la transmisividad atmosférica, gobernada por
   el agua precipitable. En atmósferas húmedas el error crece y la LST recuperada
   tiende a **subestimarse**. En la Amazonía, con TCWV típico de 40–50 kg/m²
   (medido: §11.2), estamos en el extremo húmedo del rango donde estos algoritmos
   pierden precisión. Por eso el TCWV se incorpora como **variable de control de
   medida** y **sin signo esperado**: sube la LST real —aire húmedo y cálido— pero
   sesga a la baja la recuperada, y los dos efectos tiran en sentidos opuestos.
2. **Emisividad.** El producto Landsat C2 L2 la deriva de ASTER GED con ajuste por
   NDVI. Un error de 0.01 en emisividad se traduce en ~0.5–0.7 °C de error en LST,
   y afecta **de forma desigual** a ciudad y bosque, porque el dosel es casi un
   cuerpo negro (ε ≈ 0.98–0.99) mientras las superficies urbanas son más variables
   (ε ≈ 0.92–0.97). Este sesgo **no se cancela al restar**, así que es una
   incertidumbre estructural del SUHI, no ruido.
3. **Aerosoles.** Humo de quema de biomasa —estacional y abundante en la
   Amazonía— y aerosol volcánico atenúan la señal. El filtro de nubes retira los
   casos densos, pero el velo fino sobrevive; §7.2 lo aborda por el contraste
   de escena.
4. **Nube residual y cirro fino.** Es el modo de fallo dominante en esta región y
   el que motiva los controles físicos de §7.
5. **Hora de paso.** Un desplazamiento del sobrepaso cambia la LST sin que la
   superficie cambie: es exactamente el problema de la deriva orbital de MODIS
   (§10.1, −72 min en Terra desde 2022).

**Sobre el ozono, que es una hipótesis razonable pero que aquí no aplica.** El
ozono absorbe con fuerza en el ultravioleta y tiene una banda infrarroja en
**9.6 µm**. Las bandas térmicas que usa este protocolo están fuera de ella:
Landsat TIRS observa en 10.6–11.2 y 11.5–12.5 µm, MODIS en 10.8 y 12.0 µm y ASTER
entre 8.1 y 11.3 µm. Por eso la variación de la columna de ozono **no es un
término relevante** para la LST recuperada en estos sensores; el término
atmosférico que domina es el vapor de agua. Se documenta aquí precisamente para
que la pregunta quede cerrada con su razón y no se vuelva a plantear.

**Implementación** (`build_descomposicion_suhi.py`). Por ciudad y para cada una de
las dos series paralelas: tendencia de Sen y Mann-Kendall de los tres valores
(LST impermeable, LST bosque y SUHI), atribución de la tendencia del SUHI a cada
término, y correlación de Spearman de **cada término por separado** contra las dos
familias de drivers —atmosféricos y de superficie— con el mismo criterio de
§12.2: significación y signo esperado. Los signos esperados aquí son sobre una
**LST**, no sobre el SUHI: aire cálido y seco y radiación alta suben la LST de
cualquier superficie; lluvia, humedad de suelo y nube la bajan.

Salidas por ciudad: `descomposicion_suhi.csv`, `descomposicion_suhi.json` y
`fig_descomposicion_suhi.png` en los dos reportes; consolidado
`descomposicion_suhi_multiciudad.csv` y `descomposicion_suhi_FUENTES.json` con
sello de procedencia (§12.3).

### 12.5. Cuánto desplaza a cada año la composición mensual de sus escenas

§7.7 comprobó que la composición estacional del muestreo **no deriva** a lo largo
de la serie, y por tanto no explica una *tendencia*. Queda la pregunta distinta:
¿mueve la **variación de un año al siguiente**? La respuesta es que sí, y esta
sección la convierte en un **número por año**, para poder mirar la serie y saber
si un año concreto está desplazado por sus fechas de captura. Se trabaja en
diferencias entre años consecutivos y publicables de la misma ciudad, lo que
cancela a la vez la tendencia y el nivel de la ciudad. Base: **402 pares
ciudad-año**, de los que 400 tienen la composición mensual completa y entran en el
ajuste.

**El efecto se concentra en dos meses.** El contraste mes a mes sobre esos 400
pares es inequívoco: de los doce meses, solo **julio** y
**octubre** salen significativos, y con signos opuestos.

| Mes | ΔLST bosque | ΔLST impermeable | ΔSUHI |
|---|---:|---:|---:|
| **julio** | −0.236 | **−0.315** | **−0.232** |
| junio | −0.145 | −0.112 | — |
| **octubre** | **+0.237** | **+0.264** | +0.176 |

Los otros nueve meses no aportan nada significativo. Es el ciclo solar del
hemisferio sur: julio es el **mínimo anual de radiación** y octubre va hacia el
máximo.

**Pero eso describe el conjunto, no a cada ciudad, y la diferencia importa.**
Verificando ciudad por ciudad con los coeficientes locales de §12.5, sobre las 13
que tienen datos suficientes —Bagua Grande y Chachapoyas no alcanzan el mínimo de
pares con variación en ningún mes—:

| | Δ LST impermeable | Δ LST bosque | Δ SUHI |
|---|---:|---:|---:|
| Julio es el mes más frío | 4 de 13 | 4 de 13 | 1 de 13 |
| Octubre es el más caliente | 4 de 13 | 5 de 13 | 3 de 13 |
| Signos opuestos (jul < 0 < oct) | **10 de 13** | **10 de 13** | **9 de 13** |
| Las tres condiciones a la vez | **2** | 3 | **0** |

Lo que generaliza es el **signo**: julio enfría y octubre calienta en diez de
trece ciudades. Lo que **no** generaliza es que sean los dos extremos: solo
Moyobamba y Rioja lo cumplen del todo en la LST del impermeable, y sobre el SUHI
no lo cumple ninguna. En la mayoría los meses extremos son otros —marzo en Tingo
María (−2.15 °C por +10 pp) y Pucallpa, mayo en La Merced y Tocache, noviembre en
Iquitos y Tarapoto, diciembre o enero en Puerto Maldonado y Jaén—.

Tampoco lo ordena la latitud: las dos ciudades que cumplen el patrón completo
están en −6.0° y −6.1°, con media −6.05° frente a −8.05° de las que no lo cumplen.
Si algo, va en sentido contrario a lo que predice la geometría orbital, que espera
más contraste hacia el sur; con n = 2 no significa nada, pero desde luego no la
respalda. Es el mismo resultado negativo que el contraste latitudinal de más
abajo, por otra vía.

La lectura operativa: «julio enfría, octubre calienta» vale como **descripción del
conjunto** y como guía de qué mirar, pero para una ciudad concreta hay que usar
sus propios coeficientes, y los reportes lo advierten expresamente. Conviene decirlo explícitamente porque la intuición contraria es común:
en la Amazonía peruana **«seco» no equivale a «caliente»**. Esa equivalencia vale
en climas de verano seco, donde sequedad y máximo de radiación coinciden; aquí la
estación seca de junio a septiembre cae en el mínimo de radiación, y aplicar la
intuición llevaría a corregir el muestreo en el sentido equivocado.

**Ruido interanual, no sesgo de tendencia.** Que el muestreo mueva un año concreto
y que la pendiente de cuatro décadas esté limpia son compatibles, y hay que
sostener las dos: §7.7 mostró que la composición mensual **no deriva** a lo largo
de la serie.

**El modelo.** Se ajusta, agrupando las 15 ciudades, una regresión de la
diferencia interanual de LST sobre las diferencias de las doce fracciones
mensuales, `ΔLST = Σ_m β_m · Δfrac_m`. Los coeficientes son el efecto marginal de
cada mes en grados:

| Respuesta | β julio | β octubre | R² |
|---|---:|---:|---:|
| LST del impermeable | **−4.42** | **+4.25** | 0.183 |
| LST del bosque | −2.74 | +2.76 | 0.152 |
| SUHI | −1.68 | +1.49 | **0.089** |

**El SUHI es notablemente más robusto al muestreo que sus términos.** La
composición mensual explica el 15–18 % de la variación interanual de cada LST pero
solo el **9 %** de la del SUHI. Tiene sentido: el mes afecta a las dos superficies
a la vez y se cancela en buena parte al restar. Es un argumento a favor del SUHI
como estimador frente a la LST bruta.

**Del modelo al año.** Como es lineal en las fracciones, los mismos coeficientes
se aplican al desvío de un año respecto de la composición **media de su ciudad**:

`sesgo(año) = Σ_m β_m · (frac_m del año − frac_m media de la ciudad)`

Positivo significa que las fechas de ese año lo hacen salir más caliente de lo que
saldría con el muestreo típico de la ciudad; negativo, más frío. Los valores
observados van de **−0.96 a +0.88 °C** en SUHI según ciudad y año, magnitudes nada
despreciables frente a una tendencia de ~0.035 °C/año.

**Es una estimación, no una corrección.** No se resta de la serie publicada, por
tres razones: el modelo explica menos del 10 % de la varianza del SUHI, se ajustó
agrupando ciudades con climas distintos, y corregir introduciría una dependencia
del propio modelo en el dato publicado. Se muestra **al lado** del valor, como
franja bajo la Figura 1 de cada reporte —rojo si las fechas empujan al alza, azul
si a la baja—, para que quien lea la serie pueda juzgar si un pico o un valle
merece confianza.

**Un hallazgo secundario:** la **dispersión temporal** del muestreo también
correlaciona (ρ = +0.12 a +0.17): un año con escenas repartidas a lo largo del año
sale más caliente que uno concentrado, probablemente porque concentrarse suele
significar concentrarse en la ventana despejada de mitad de año, que es la fría.

Implementado en `build_sesgo_muestreo.py`. Salidas: `<ciudad>/sesgo_muestreo.csv`,
`sesgo_muestreo_multiciudad.csv` y `sesgo_muestreo_FUENTES.json` con los
coeficientes, el R² y el sello de procedencia. El análisis exploratorio que
originó la sección está en `exploratorio_meses_lst.csv`.

**El desglose por ciudad y por mes.** Los coeficientes anteriores son
agrupados: con ~30 años por ciudad y 12 meses, un ajuste local de 12 coeficientes
sería sobreajuste. Pero la pregunta «¿qué mes calienta **mi** ciudad?» sí tiene
respuesta honesta si se hace **un mes a la vez**, sin ajuste multivariante: sobre
los pares de años consecutivos de esa ciudad se correlaciona la diferencia del
peso de cada mes con la diferencia de cada término (Spearman) y se acompaña de una
pendiente que da la magnitud, expresada en **°C por cada +10 puntos porcentuales**
de escenas de ese mes. Como se ponen a prueba hasta 12 meses por respuesta, se
controla la tasa de falsos descubrimientos con Benjamini-Hochberg al 10 % dentro
de cada ciudad y respuesta; lo que no lo supera se publica igualmente, pero
marcado como indicio.

El resultado, sobre 159 pares ciudad-mes evaluables, tiene una lectura clara:

| Término | Meses con efecto sólido |
|---|---|
| LST impermeable | **13** |
| LST bosque | **9** |
| SUHI | **3** |

**El mes de captura mueve la LST, pero apenas mueve el SUHI.** Marzo enfría Tingo
María (−2.16 °C por +10 pp sobre la LST impermeable), octubre calienta Rioja,
Moyobamba y La Merced (+1.1 a +1.2 °C), julio enfría Moyobamba, Puerto Maldonado y
Tarapoto —todo coherente con el ciclo de radiación anterior—. Pero esos mismos
meses desplazan la LST de bosque en el **mismo sentido**, y la resta cancela la
mayor parte: solo tres ciudades conservan un mes con efecto sólido sobre el SUHI
(La Merced en enero, Tingo María en marzo, Yurimaguas en octubre). **Es un
argumento a favor del diseño**: publicar una diferencia respecto a una referencia
local, y no la LST absoluta, elimina buena parte del ruido de calendario. La tabla
por ciudad se incrusta en los dos reportes.

Implementado en `build_efecto_mes_ciudad.py`. Salidas: `<ciudad>/efecto_mes.csv`,
`<ciudad>/efecto_mes.json` con el resumen en prosa, `efecto_mes_multiciudad.csv` y
`efecto_mes_FUENTES.json`.

**Y debajo del efecto del mes hay una causa fisica exacta: la geometria
orbital.** Conviene descartar primero lo que NO es. No es la rotacion de la
Tierra: Landsat es **heliosincronico** y cruza siempre a la misma hora solar
local (~10:00), de modo que la rotacion esta fijada por diseno y no puede
explicar diferencias entre anos. Lo que si cambia con la fecha es la orbita: la
**declinacion solar**, que fija la altura del Sol en el instante del paso, y la
**distancia Tierra-Sol**, que varia un 3.4 % entre el perihelio de enero y el
afelio de julio y mueve la irradiancia un 6.9 %.

Ambas se calculan **exactamente** a partir de la fecha de cada escena y la
latitud del AOI (series de Spencer 1971), y dan la irradiancia en el tope de la
atmosfera en el momento del paso:

    I_TOA = 1367 · E0(dia del ano) · cos(theta_z)

A diferencia de todos los demas drivers del protocolo, **este no se mide: se
calcula**, y no arrastra incertidumbre de reanalisis ni de sensor.

El contraste que produce explica el signo del efecto mensual:

| Latitud | Julio | Octubre | Octubre sobre julio |
|---|---:|---:|---:|
| −3.75° (Iquitos) | 1030 W/m² | 1189 W/m² | **+15.5 %** |
| −6.48° (mediana de las 15) | 1002 W/m² | 1193 W/m² | **+19.1 %** |
| −12.59° (Puerto Maldonado) | 932 W/m² | 1193 W/m² | **+28.0 %** |

El minimo anual cae en **junio** y el maximo en enero-febrero. Esto es lo que
desmonta la intuicion «estacion seca = caliente»: la seca amazonica de junio a
septiembre coincide con el **minimo de irradiancia**, no con el maximo.

**Como driver bivariado es el mas fuerte del protocolo.** Sobre los 400 pares de
anos consecutivos, la diferencia interanual de irradiancia TOA correlaciona con:

| Respuesta | ρ de Spearman | p |
|---|---:|---:|
| Δ LST impermeable | **+0.350** | <0.0001 |
| Δ LST bosque | **+0.320** | <0.0001 |
| Δ SUHI | +0.197 | 0.0001 |

Supera a los drivers meteorologicos de §11.4 (radiacion +0.287, temperatura del
aire +0.298 sobre la LST del impermeable). Y el patron es el que debe ser: el
efecto es **mas debil en el SUHI que en las LST**, porque el SUHI es una resta y
cancela lo que afecta por igual a las dos superficies. Es una validacion interna
del diseno.

**Pero NO entra en el modelo conjunto de §12.6, y conviene decir por que.**
Anadirla como decimoquinta variable no mejora el ajuste:

| Familia de muestreo | k | R² | R² ajustado |
|---|---:|---:|---:|
| sin variable de muestreo | 13 | 0.0621 | 0.0296 |
| solo el sesgo mensual | 14 | **0.1266** | **0.0939** |
| solo irradiancia TOA | 14 | 0.0637 | 0.0287 |
| sesgo + irradiancia TOA | 15 | 0.1298 | 0.0948 |

Por si sola la irradiancia TOA **no explica nada** de la variacion interanual
(0.0621 → 0.0637), mientras que el sesgo mensual empirico sube el R² en seis
puntos y medio. Juntas, el R² ajustado es indistinguible del del sesgo solo. La
razon es que ambas son funcion de las **mismas fechas** —correlacionan a
r = +0.55— y el sesgo, con sus doce coeficientes mensuales, ya captura esa
informacion con mas grados de libertad; ademas lo que la irradiancia aporta ya
esta en el termino de radiacion de ERA5. Incluirla solo reasignaba varianza
entre familias por colinealidad, sin ganar ajuste.

La conclusion es una distincion que merece la pena sostener: **la irradiancia TOA
es la EXPLICACION del efecto del mes, no un predictor adicional de el.** Responde
«por que octubre calienta y julio enfria», que es justo lo que el sesgo empirico
no dice.

**Dos contrastes mas, uno negativo y otro que cierra una via.** El mecanismo
predice que el contraste julio-octubre debe crecer hacia el sur; contrastado
sobre las 15 ciudades, **no se detecta** (ρ = −0.07, p = 0.80). No es evidencia en
contra: la prueba tiene muy poca potencia, porque el rango predicho es estrecho
—doce de quince ciudades caen entre 18 % y 26 %, con nueve apinadas entre −5.7° y
−8.4° de latitud— y los efectos por ciudad son individualmente ruidosos. Lo que si
se sostiene es el **signo**: las **15 de 15** ciudades tienen contraste
octubre > julio (prueba de signos, p ≈ 6·10⁻⁵).

Y la via obvia de eliminar el problema —componer solo con una **ventana fija** de
septiembre-octubre— **no es viable con Landsat**: exigiendo que la mitad de las
escenas de ambos anos caigan en esa ventana quedan **4 pares de 400**, y al 67 %
ninguno. Con revisita de 16 dias y cribado de nubes no hay serie posible en
ventana estrecha; haria falta un sensor de revisita diaria (MODIS o VIIRS, a
costa de bajar a 1 km).

Implementado en `build_geometria_solar.py`. Salidas: `<ciudad>/geometria_solar.csv`
—declinacion, factor de distancia, coseno cenital e irradiancia TOA por ano—,
`geometria_solar_multiciudad.csv` y `geometria_solar_FUENTES.json` con las
formulas, las latitudes de los AOI y el contraste julio-octubre de cada ciudad.

### 12.6. Cómo explicar que un año sea mayor o menor que el anterior

Las secciones anteriores explican trozos del valor anual por separado. Esta las
junta para responder la pregunta práctica que se hace cualquiera al mirar la
serie: **este año subió o bajó, ¿por qué?**

#### Las familias candidatas y sus indicadores

Lo que la literatura y este protocolo permiten poner sobre la mesa, con la
variable concreta que lo mide y de dónde sale:

| Familia | Qué postula | Indicadores | Origen |
|---|---|---|---|
| **Muestreo** | El año se midió en fechas distintas, y julio enfría mientras octubre calienta | sesgo estimado por composición mensual | §12.5 |
| **Meteorología del paso** | Las escenas se tomaron con aire más cálido y seco, más radiación o menos nube | T2m, VPD, radiación, CMF, nubosidad ERA5 total y baja, humedad de suelo, lluvia 24 h, capa límite | §11.2–11.4, solo los **validados** |
| **Superficie** | El territorio cambió: más superficie impermeable, menos verde por unidad impermeable, mosaico más caliente | superficie impermeable, ISU, RVC, ITC | §12.2–12.3 |
| **Medida** | El error de recuperación de la LST cambió | agua precipitable (control, sin signo esperado) | §12.4 |
| **Clima de gran escala** | Fase ENSO y sequías amazónicas | ONI, catálogo de eventos | §11.1 |

Solo se usan los indicadores meteorológicos **validados** en §11.4 —significativos
y con el signo que predice la física—; meter los demás añadiría ruido con
apariencia de información.

**Al ajuste entran solo las tres primeras familias.** «Medida» queda fuera porque
el agua precipitable es una variable de control sin signo esperado (§12.4): meterla
le permitiría absorber varianza sin que ese ajuste signifique nada. «Clima de gran
escala» queda fuera porque el ONI es prácticamente constante dentro de un año y
común a las 15 ciudades, de modo que en un diseño en diferencias aporta casi la
misma información a todos los pares y no discrimina entre ellos; su lugar es el
sombreado de eventos de §11.1, no un regresor. Ambas se dejan enunciadas porque son
candidatas legítimas si en el futuro se dispone de la resolución que hoy falta.

#### La técnica

1. **Trabajar en diferencias** entre años consecutivos y publicables de la misma
   ciudad. Cancela la tendencia y el nivel de la ciudad, que son justo lo que no
   interesa para esta pregunta.
2. **Un solo modelo con las tres familias**, no tres modelos sueltos. Ajustar una
   familia a la vez y restar del observado **no** es una descomposición: cada
   modelo se lleva también la parte que comparte con las otras y el resto queda
   mal definido. Con un ajuste conjunto, la contribución de cada familia es la
   suma de sus propios términos y el resto es el residuo real.
3. **Estandarizar** las variables antes de ajustar, porque conviven hectáreas con
   kilopascales.
4. **Declarar el factor dominante** de cada año como el de mayor valor absoluto,
   incluido el resto. Si domina el resto, el año queda como *no explicado*.

#### El resultado, y es más modesto de lo que se querría

| | |
|---|---|
| R² del modelo conjunto (13 variables, 3 familias) | **0.117** |
| Años donde domina «no explicado» | **287 de 402 (71 %)** |
| Años donde domina el muestreo | 71 |
| Años donde domina la meteorología | 28 |
| Años donde domina la superficie | 3 |

**Las tres familias juntas explican el 12 % de la variación interanual del SUHI.**
El 87 % restante no lo captura ninguna de ellas. No es un fallo del análisis: es
la respuesta, y tiene una consecuencia operativa de primer orden.

**Consecuencia: el cambio de un año concreto no es interpretable.** Con lo que hoy
se mide no se puede afirmar por qué el SUHI de un año dado subió o bajó respecto
al anterior. Lo interpretable son las **tendencias multianuales**, que promedian
ese ruido, y por eso el protocolo las calcula con Mann-Kendall y Sen sobre años
publicables (§7.5) en vez de comentar variaciones puntuales. Cuando en un año
concreto domina «fechas de captura» o «meteorología», la lectura correcta es *«hay
motivo para desconfiar de ese punto»*, nunca *«la causa está identificada»*.

**Qué queda en ese 87 %.** Candidatos que este protocolo no separa hoy: nube
residual y bruma fina que sobreviven al cribado (§7.2), ruido de la máscara urbana
de ese año concreto, variabilidad dentro del propio mes —dos escenas de julio con
dos semanas de diferencia no son equivalentes—, y cambios reales de superficie de
corto plazo (obra, quema, inundación) que la clasificación anual no resuelve.
Discriminarlos exigiría trabajo a nivel de escena y no de compuesto anual.

**Las contribuciones no son independientes.** Un año con más escenas de octubre
tiende también a tener más radiación, de modo que las familias se solapan y sus
contribuciones **no deben sumarse** como efectos separados. Se reportan para
ordenar la sospecha, no para cerrar la explicación. Es atribución estadística, no
causal (§12.1).

Implementado en `build_explicacion_interanual.py`. Salidas por ciudad:
`explicacion_interanual.csv` —un año por fila con las cuatro contribuciones y el
factor dominante—, `explicacion_interanual.json` y
`fig_explicacion_interanual.png`, que se incrustan en los dos reportes;
consolidado `explicacion_interanual_multiciudad.csv` y procedencia en
`explicacion_interanual_FUENTES.json`.

**En el reporte va junto a §12.5, no en sección aparte.** Las dos secciones
respondían a la misma pregunta —por qué un año sale por encima o por debajo del
anterior— y la respuesta apunta al mismo sitio: de lo poco que el modelo conjunto
llega a explicar, la familia que más años domina es la de **fechas de captura**,
por delante de la meteorología y de la superficie. Tenerlas separadas obligaba a
leer dos veces lo mismo y sugería que eran dos causas distintas. Van unidas bajo
«¿Qué mes de captura calienta esta ciudad y qué mes la enfría?», primero el efecto
de cada mes por separado y después el reparto entre las tres familias.

### 12.7. Cuántas observaciones harían falta para leer un año concreto

§12.6 dejó una conclusión incómoda: la variación interanual del SUHI no es
interpretable, y el 87 % de ella no lo explica ninguna variable del protocolo.
Esta sección cierra esa pregunta identificando la causa y midiendo qué haría
falta para removerla.

**La causa es el tamaño del compuesto, no el fenómeno.** El análisis de
influencia dejando una escena fuera lo cuantifica: quitar **una sola escena
Landsat** mueve el SUHI de ese año **1.12 °C** de mediana, mientras que la
variación completa de un año al siguiente es **1.41 °C**. Es decir, el **71 %**
de lo que se intenta explicar cabe dentro del margen de una imagen. En Jaén y
Pucallpa la razón supera 1: una escena mueve más que toda la variación anual. Y
la influencia depende del número de escenas (ρ = −0.27, p = 1.6·10⁻⁸): con 5–7
escenas una sola mueve 1.24 °C; con 12 o más, 0.81 °C.

**El contraste que lo demuestra.** Si la variación fuera del fenómeno, un sensor
con muchas más observaciones la vería igual de errática. MODIS pasa a diario y
compone el mismo año con más de cien observaciones. Sobre las mismas ciudades y
los mismos años, restringidos a la **ventana de hora de paso estable de MODIS**
(2000–2021, §10.1: desde 2022 Terra se adelanta y Aqua se retrasa, y esa deriva
entra en el ruido que aquí se mide):

| | Landsat 30 m | MODIS 1 km |
|---|---:|---:|
| Observaciones por año (mediana) | 10 | **126** |
| Ruido interanual, sd(Δ) | 1.158 °C | **0.318 °C** |
| Ruido relativo al nivel medido | 0.165 | **0.136** |
| Años de serie para detectar la tendencia | **48** | **17** |

**MODIS es menos ruidoso, con un factor mediano de 3.64.** Como el ruido de un
promedio decae con la raíz del número de observaciones, pasar de 10 a 125 predice
un factor de **3.54**: el observado lo supera en un **2.8 %**. La variación
interanual es, en la práctica, **muestreo puro**.

*(La comparación se hace sobre las **13 ciudades** donde ambos sensores producen
serie; las que no son resolubles a 1 km quedan fuera por construcción, §10.1.)*

**El «suelo de ruido» no existía: eran dos artefactos.** Versiones anteriores de
esta sección midieron un factor de **2.55** frente a un 3.4 predicho, y
atribuyeron esa distancia a un suelo de ruido irreducible —variabilidad real,
error de recuperación de la LST, mezcla de píxeles—. Dos correcciones lo
disolvieron, y en este orden:

| Estado | Factor observado | Predicho |
|---|---:|---:|
| Serie original | 2.55 | 3.4 |
| Tras excluir los años de hora derivada (§10.1) | 3.29 | 3.46 |
| Tras exigir fracción de área en la referencia de 1 km (§10.1) | **3.64** | 3.54 |

Es decir: lo que parecía una propiedad física del fenómeno era **la deriva de la
hora de paso más una referencia de 1 km mal definida**. Ninguna de las dos se veía
en el resultado; las dos estaban declaradas en la metodología y ausentes del
código. Es el caso concreto de lo que §8.1 formula en general —el estimador es
sensible a la hora y a la resolución, y no declararlas convierte un artefacto de
muestreo en una conclusión sobre la naturaleza del ruido—, y además una lección
sobre el orden de los factores: la primera corrección sola habría dejado la
conclusión a medias.

**Qué cambió en el nivel, y por qué importa.** Al exigir que una celda de 1 km sea
mayoritariamente bosque para contar como referencia, el SUHI diurno mediano de
MODIS baja de 3.16 a **2.48 °C**. El ruido baja menos que el nivel, así que el
ruido *relativo* sube de 0.112 a 0.136 y los años para detectar la tendencia pasan
de 15 a **17**. No es un empeoramiento del dato: es que antes el nivel estaba
inflado por una referencia que incluía celdas no forestales.

**Y aun así, un año concreto sigue sin ser interpretable.** El incremento anual
de la tendencia es de ~0.022 °C, y el ruido de MODIS es de 0.318 °C: la tendencia
de un año cabe **14 veces** dentro del ruido (con Landsat, 53 veces). Ninguna
cifra realista de observaciones cierra esa brecha: cerrarla exigiría un orden de
magnitud más de observaciones por año, que ningún sensor térmico proporciona.

**Lo que sí cambia, y es mucho:** con revisita diaria la tendencia se detecta en
**un tercio del tiempo** —17 años en vez de 48—. Esa es la aportación real de un
sensor de alta cadencia a este problema, y la razón por la que el fin de misión de
Terra y Aqua (§10.1) no es un detalle de archivo.

**Conclusión operativa, que es la que gobierna cómo se lee todo este trabajo:**

- **El valor de un año concreto no se interpreta.** Ni con Landsat ni con MODIS.
  Cuando una ciudad sube en 2004 y baja en 2005, lo esperable es que sea qué
  imágenes se salvaron de las nubes, no un cambio del territorio.
- **La tendencia multianual sí es real y sí se mide.** Promedia ese ruido, y por
  eso el SUHI sube de forma significativa en 11 de 15 ciudades pese a todo.
- **La década es la unidad de lectura de este indicador.** No el año.
- **Para vigilancia año a año haría falta otro diseño**: componer con MODIS o
  VIIRS aceptando 1 km, o combinar ambos —Landsat para el detalle espacial,
  MODIS para la estabilidad temporal—, que es la vía que este protocolo deja
  abierta y no ha recorrido.

**Cuidado con el intercambio.** MODIS gana estabilidad y pierde resolución: a
1 km el núcleo urbano de estas ciudades ocupa pocos píxeles y su SUHI mediano sale
en 2.48 °C frente a los 5.68 °C de Landsat (§8.2, regla 4). No es un sustituto, es otro
compromiso, y por eso las dos series se reportan por separado y no se mezclan.

Implementado en `build_ruido_landsat_modis.py`. Salidas:
`ruido_landsat_modis.csv` —una fila por ciudad con observaciones, nivel, ruido,
ruido relativo, tendencia y años necesarios para detectarla en cada sensor— y
`ruido_landsat_modis_FUENTES.json`.

### 12.8. El cambio a escala decenal: verlo y explicarlo

§12.7 cerró la pregunta del año con una conclusión operativa —la década es la
unidad de lectura de este indicador— pero dejó dos deudas: **mostrar ese cambio**
en vez de solo afirmarlo, y **explicar por qué ocurre**. Esta sección paga las
dos, y añade un tercer resultado que no estaba previsto: la comprobación de que la
década no es una elección cómoda, sino el bloque más corto que este dato admite.

#### 12.8.1. Diseño

La serie anual de cada ciudad se agrega en cuatro bloques —1985–1994, 1995–2004,
2005–2014 y 2015–2025— tomando la **mediana** de los años del bloque, y se exige
un mínimo de **4 años con dato** para que un bloque cuente (`MIN_ANIOS`). Quedan
60 pares ciudad-década y **45 pares de décadas consecutivas**. Promediar diez años
divide el ruido de muestreo por la raíz del número de años, que es exactamente el
mecanismo que §12.7 identificó como necesario.

#### 12.8.2. El cambio que se ve

**El SUHI sube entre la primera década y la última en 13 de 15 ciudades**, con un
cambio mediano de **+1.14 °C**. Las excepciones son Tingo María (−0.16 °C) y
Tocache (−0.29 °C), ambas por debajo del ruido. Los mayores aumentos son
Yurimaguas (+2.68 °C), Jaén (+2.34 °C) y Chachapoyas (+2.07 °C). Sobre los 45
pares de décadas consecutivas el ΔSUHI mediano es **+0.358 °C**, positivo en
**38 de 45**.

Ese recorrido completo sí se separa del ruido: el error típico de la diferencia
entre dos medianas decenales es de 0.524 °C, de modo que **+1.14 °C equivale a una
razón señal/ruido de 2.18**. Un salto de una sola década a la siguiente, en
cambio, no —y eso se cuantifica en §12.8.5—.

#### 12.8.3. La hipótesis que se puso a prueba, y falló

La conclusión de §12.7 tenía una consecuencia contrastable: **si a escala anual
los drivers de superficie quedaban tapados por el ruido de muestreo, al agregar
por década deberían aparecer.** Se repitió el ejercicio de §12.6 sobre los 45
pares decenales —mismas familias de variables, misma regresión estandarizada— para
poder comparar el R² directamente.

**No aparecieron.**

| | escala anual (§12.6) | escala decenal |
|---|---:|---:|
| R² del modelo de drivers | 0.117 | **0.0217** |
| n | 411 | 45 |
| Drivers con signo esperado y p < 0.05 | 0 de 8 | **0 de 6** |

| Driver del cambio decenal | ρ de Spearman | p | ¿signo esperado? |
|---|---:|---:|:--:|
| Superficie impermeable (ha) | −0.048 | 0.756 | no |
| ISU — superficie urbana impermeable (%) | −0.081 | 0.598 | no |
| Razón verde/construido RVC | −0.159 | 0.297 | sí |
| Índice térmico de la cobertura ITC | +0.012 | 0.936 | sí |
| Bosque en el AOI (ha) | −0.080 | 0.602 | sí |
| Deforestación acumulada (ha) | +0.080 | 0.602 | sí |

Ninguna correlación es significativa y ninguna alcanza |ρ| = 0.2. **La agregación
decenal limpia el ruido lo suficiente para ver el aumento, pero no lo atribuye a
esas variables.** Se documenta como resultado negativo y no se convierte en
explicación: la hipótesis era razonable, la predicción era clara y la medición la
rechazó.

#### 12.8.4. La explicación que sí se sostiene

Si los drivers de superficie no lo explican, queda una vía que no depende de
ninguna covariable, porque **el SUHI es una resta**:

> SUHI = LST(superficie impermeable) − LST(bosque de referencia)

Su cambio solo puede venir de que uno de los dos términos se mueva más que el
otro, y los dos términos están medidos. Sobre los 45 pares de décadas:

| | mediana del valor absoluto |
|---|---:|
| Δ LST de la superficie impermeable | 1.167 °C |
| Δ LST del bosque de referencia | 0.952 °C |
| **Δ SUHI** | **0.365 °C** |

El SUHI es el **32 %** de lo que se mueve el impermeable: es el **resto de dos cifras
grandes y casi iguales**. Y son casi iguales porque **se mueven juntas**:
corr(Δ impermeable, Δ bosque) = **+0.864** (p = 2.3·10⁻¹⁴), con pendiente 0.96 —por
cada grado que sube el bosque, el impermeable sube 0.96 grados—.

Separando ese movimiento en sus dos partes:

- **Calentamiento común**, el que comparten las dos superficies: **+0.857 °C** por
  paso de década.
- **Calentamiento diferencial**, el exceso del impermeable sobre el bosque, que *es* el
  cambio del SUHI: **+0.286 °C**.

Es decir, **el 69 % del calentamiento que registran estas ciudades lo comparten el
asfalto y el bosque, y solo el 31 % es el diferencial que el SUHI mide.** El
exceso pareado del impermeable sobre el bosque es positivo en **12 de 15 ciudades**;
las excepciones son Tingo María (−0.23 °C), Tocache (−0.09 °C) y Satipo
(−0.08 °C), las tres dentro del ruido.

**Lectura física.** El SUHI sube no porque la ciudad se caliente y el bosque no
—los dos se calientan, y casi lo mismo— sino porque **la superficie impermeable
responde algo más que el bosque al mismo forzamiento regional**. Es consistente
con el mecanismo conocido: el bosque dispone de agua y disipa energía por
evapotranspiración, lo que amortigua su respuesta; el impermeable no puede hacerlo y
traduce el exceso de energía en temperatura de superficie.

La implicación práctica es incómoda y conviene decirla: **la mayor parte del
calentamiento que sufre una de estas ciudades no se resuelve con intervención
urbana**, porque no es de origen urbano. Lo que sí es urbano —y sí es accionable—
es ese 31 %, que además es el que crece. Y el SUHI es precisamente el indicador
que aísla esa parte accionable: no mide cuánto se calienta la ciudad, mide cuánto
se calienta **de más** que su entorno natural.

Esto explica también por qué fracasaron §12.6 y §12.8.3: se pedía a variables de
superficie que explicaran una diferencia de 0.36 °C obtenida restando dos señales
de más de 1 °C fuertemente correlacionadas entre sí. La parte grande del
movimiento es común y se cancela en la resta por construcción; lo que queda es
pequeño, y su relación con la superficie impermeable o la deforestación no se distingue del ruido
con 45 observaciones.

#### 12.8.5. ¿Hace falta la década, o basta un quinquenio?

La década fue una elección de diseño, y una elección de diseño hay que medirla.
Bloques más cortos dan **más pares** —más potencia estadística— pero cada bloque
promedia menos años y por tanto **arrastra más ruido**. El equilibrio se decide con
el cociente señal/ruido, donde:

- **señal** = |Δ SUHI| típico entre bloques consecutivos;
- **ruido** = error típico de esa diferencia = `sd_anual / raíz(años del bloque) *
  raíz(2)`, con `sd_anual` estimado como la desviación de las diferencias entre
  años consecutivos —así no incluye la tendencia, que es justo la señal que se
  quiere medir aparte—.

| Bloque | Landsat: pares | Landsat: señal | **Landsat: S/R** | MODIS: pares | MODIS: señal | **MODIS: S/R** |
|---|---:|---:|---:|---:|---:|---:|
| 2 años | 185 | 0.554 | 0.50 | 180 | 0.245 | 0.66 |
| 3 años | 157 | 0.514 | 0.57 | 120 | 0.235 | 0.77 |
| 4 años | 124 | 0.417 | 0.53 | 90 | 0.212 | 0.81 |
| **5 años** | 102 | 0.454 | 0.58 | 60 | 0.260 | **1.10** |
| 7 años | 75 | 0.373 | 0.58 | 45 | 0.250 | 1.26 |
| **10 años** | 40 | 0.363 | **0.69** | 30 | 0.367 | 2.21 |
| 13 años | 28 | 0.436 | 0.92 | 15 | 0.430 | 2.95 |
| 20 años | 14 | 0.628 | **1.65** | — | — | — |

El ruido anual del SUHI es de 1.112 °C con Landsat y de 0.372 °C con MODIS
(medianas de las 15 ciudades). La respuesta es clara, y no es la cómoda:

- **Con Landsat, ningún bloque por debajo de 20 años alcanza señal/ruido = 1.** Ni
  el quinquenio (0.58) ni la década (0.69). Un salto suelto de una década a la
  siguiente **no se distingue del azar**.
- **Con MODIS bastaría un quinquenio** (1.10), y la década daría 2.21. Es el
  resultado de §12.7 visto desde otro ángulo: lo que compra la revisita diaria no
  es leer un año, es poder leer bloques más cortos.

**Por qué, entonces, la década sigue siendo la unidad de lectura.** Porque el
aumento no se afirma comparando *dos* décadas, sino con el recorrido completo de
la serie: el cambio de la primera década a la última —tres saltos, treinta años—
da señal/ruido 2.18, y la tendencia de Mann-Kendall sobre los 41 años es
significativa en 11 de 15 ciudades. La década es la escala a la que el indicador
**se presenta**; la significación viene de la serie entera, no de un par de
bloques. Con bloques de 20 años solo caben dos por ciudad: una única comparación,
sin trayectoria y sin posibilidad de contrastar tendencia.

#### 12.8.6. Implementación

`build_cambio_decadal.py`. Salidas en el directorio de datos:

- `cambio_decadal.csv` — una fila por ciudad y década, con el SUHI, sus dos
  términos y los seis drivers.
- `cambio_decadal_pares.csv` — una fila por par de décadas consecutivas, con los
  incrementos.
- `barrido_bloques.csv` — señal, ruido y cociente por tamaño de bloque y sensor.
- `cambio_decadal.json` y `cambio_decadal_FUENTES.json` — el ajuste decenal y su
  contraste con la escala anual, la descomposición común/diferencial, el cambio
  primera-última década por ciudad, el barrido y el sello de procedencia.

Figura de síntesis `f15_cambio_decadal.png`: a la izquierda el SUHI por década de
las 15 ciudades; a la derecha, cuánto sube cada una de las dos superficies por
paso de década —la distancia entre los dos puntos es el cambio del SUHI—. Para que
esa distancia sea exactamente el estadístico pareado que se reporta, los dos
extremos de cada barra proceden del mismo par de décadas: el de exceso mediano de
esa ciudad.

### 12.9. Categorización de las islas de calor (`build_categoria_islas.py`)

Publicar la isla de calor en grados no dice si 6.8 °C es mucho o poco.
Categorizar exige decidir antes **qué** se categoriza, y aquí se separan tres
preguntas que la literatura suele fundir en una:

| Eje | Variable | Qué responde |
|---|---|---|
| Intensidad | `SUHI_A` = mediana(impermeable) − mediana(bosque_ref) | cuánto se calienta la mancha urbana |
| Exposición al extremo | `SUHI_C` = p95(impermeable) − mediana(bosque_ref) | cómo de caliente está la peor parte de la ciudad |
| Condición ecológica | clases UTFVI (Zhang *et al.* 2006, `config.UTFVI_CLASSES`) | qué fracción del tejido está degradada |

**Qué umbral se cita y cuál se deriva.** Las clases UTFVI son de la literatura y
se usan sin tocar. La escala de **intensidad**, en cambio, se deriva de la propia
muestra, y la razón es un resultado: las ciudades del estudio tienen SUHI mediano
entre 4.6 y 8.4 °C, de modo que cualquier escala global al uso —calibrada en
ciudades templadas con islas de 1 a 3 °C, y cuya clase más alta cierra en
«> 4 °C»— las mete a todas en el mismo cajón. Eso ocurre porque la referencia de
este estudio es **bosque húmedo intacto**, la línea base más fría posible, no
porque estas ciudades sean anómalas. La escala relativa son los **cuartiles de
las medianas por ciudad**, y se declara como lo que es: un orden entre ciudades
amazónicas, no un grado absoluto. Es el mismo criterio que el resto de umbrales
derivados del proyecto (§ `JUSTIFICACION_CRITERIOS.md`): cuando no hay umbral
citable que discrimine, se deriva del dato y se dice cuál es.

**Dominio de las clases UTFVI.** Las fracciones se calculan **dentro de la
máscara impermeable del año**, no sobre el AOI completo. Sobre el AOI la clase
«Excelente» ronda el 70 % —es bosque— y la categorización no distingue nada; la
pregunta es qué parte del **tejido urbano** está degradada.

**La escala UTFVI también se satura, y hay que decirlo.** Medido dentro de la
máscara impermeable, las clases «Excelente», «Bueno» y «Normal» retienen entre el
0.2 % (La Merced) y el 36 % (Rioja) del tejido según la ciudad; en 7 de las 12 la
clase «El peor» se lleva ella sola más de la mitad, y es la clase *dominante* en
9 de 12. El UTFVI se define contra la **media de la
escena**, y aquí la escena es bosque: el tejido urbano se va entero al extremo
superior de una escala pensada para ciudades cuyo entorno no es selva. Es **el
mismo fenómeno que con la escala global de intensidad, y por la misma causa**.

Dos consecuencias prácticas, ambas aplicadas:

- La *clase dominante* no informa —sale «El peor» en 9 de 12 ciudades— y en su
  lugar se publica la **fracción sin degradar** (clases 1–3), que sí discrimina:
  va del 0.2 % al 36 %.
- Donde la clase tope ya está en el 90 %, una tendencia próxima a cero **no es
  estabilidad sino techo**. Esas ciudades se marcan en la tabla para que no se
  lean como estables, y la tendencia solo se interpreta donde queda recorrido.

**Universo y años.** Serie homogénea `resumen_anual_mapbiomas.csv` y solo años
con flag útil: la categoría de una ciudad no puede depender de años descartados
por física ni de un salto de máscara a mitad de serie.

Salidas: `categoria_islas.csv` (una fila por ciudad), `categoria_islas.json`
(más los umbrales usados) y `categoria_islas_utfvi.csv` (la serie por año). El
script es **reanudable**: la parte cara son ~420 ráster UTFVI en el NAS, y la
serie por año se cachea.

### 12.10. El mapa en modo línea de tiempo (`build_mapa_timeline.py`)

Los mapas del estudio dibujan **un número por ciudad**, la mediana de sus años
válidos. Es lo correcto para el resumen, pero esconde lo que el trabajo mide: una
ciudad que pasó de +3 a +7 °C y otra estable en +5 °C salen del mismo color. Este
script mantiene el estilo de `fig_paper_suhi.py:fig_mapa` y lo despliega en el
tiempo, con cuatro salidas que responden a preguntas distintas:

- `timeline_suhi.gif` — un fotograma por año, con el ONI en el panel inferior.
- `fig_timeline_contactos.png/.pdf` — los mismos fotogramas en rejilla, que es
  lo único imprimible.
- `fig_timeline_decadas.png/.pdf` — un panel por bloque decenal con su mediana;
  promediar diez años quita el ruido interanual (±1.07 °C) que en el fotograma
  anual tapa la tendencia. Los bloques extremos no son décadas completas y el
  rótulo lo dice.
- `fig_timeline_inventario.png/.pdf` — mapa de calor ciudad × año del **flag de
  calidad**, en las dos series una sobre otra. No es del fenómeno sino **de lo
  generado**: responde de un vistazo qué año falta, en qué ciudad y por qué, y
  la diferencia entre los dos paneles es la deuda de cómputo de MapBiomas.

**Dos decisiones que evitan que la animación engañe.** (a) Los 41 fotogramas
comparten **vmin/vmax**, fijados con los percentiles 2 y 98 de toda la serie: con
escala por fotograma un año frío se vería igual de rojo que uno cálido y la
secuencia mentiría sobre la tendencia, que es justo lo que se quiere ver. (b) Un
año sin dato válido **no se omite**: el punto se dibuja como anillo gris hueco y
el rótulo dice cuántas ciudades aportan dato. Una animación en la que las
ciudades aparecen y desaparecen sin aviso hace creer que la isla de calor se
apagó, cuando lo que faltó fue la escena.

## 13. Descarga de productos (sin Google Drive)

Cada producto se recorta al `AOI_fijo` en la nube y se descarga con
`getDownloadURL` (GeoTIFF), teselando automáticamente si excede el presupuesto
de bytes y mosaiqueando localmente con rasterio. Salida en el EPSG UTM local
(Iquitos: `EPSG:32718`), nodata explícito. Los tamaños son pequeños (LST 30 m ≈
7 MB) porque el recorte al AOI se hace en la nube antes de bajar. No se usa
Google Drive ni `Export.image.toDrive`.

## 14. Consideraciones amazónicas adicionales

- **Nubosidad:** cobertura nubosa típica de 60–85 % del tiempo; es común obtener
  solo 5–10 escenas Landsat útiles por año y ciudad. El compuesto anual (§8.3) y
  el control por cobertura válida (§7) son la respuesta metodológica.
- **Paisajes ribereños:** los grandes ríos y cochas actúan como sumideros
  térmicos; antes del cálculo SUHI se excluyen cauces, cochas y una franja
  ribereña mediante máscara de agua + erosión morfológica, para eliminar píxeles
  mixtos agua-tierra.
- **Minería y disturbio periurbano:** enclaves de superficie expuesta (arena,
  roca) pueden superar la LST urbana; se excluyen de las máscaras urbana y de
  referencia.
- **Interpretación:** parte del contraste bosque–urbano es intrínseco al cambio
  de uso del suelo y no mitigable sin reforestación; no debe leerse todo el
  valor como efecto antropogénico gestionable.

## 15. Alcance: productos generados y exclusiones

**Productos generados (por ciudad y año):**

| # | Producto | Resolución | Contenido |
|---|---|---|---|
| P1 | LST Landsat anual | 30 m | mediana, p90, count; día |
| P2 | LST MODIS anual | 1 km | día, noche, amplitud (2000+); Terra/Aqua por hora |
| P3 | Compuesto óptico | 10–30 m | RGB, falso color, NDVI/NDBI/NDWI |
| P4 | Dynamic World anual | 10 m | 9 probabilidades + label; máscaras (2016+) |
| P5 | Máscaras | 10–30 m | impermeable_t, urbano_t, urbano_max, bosque_ref |
| P6 | SUHI **día y noche** | 30 m – 1 km | métodos A/C/D + anomalía continua, por fase y sensor |
| P7 | UTFVI **día y noche** | 30 m – 1 km | continuo + 6 clases (noche con agua separada) |
| P8 | Series y tendencias | tabla | Mann-Kendall + Sen, ENSO, drivers, ciclo día/noche |
| P9 | Reporte | json/csv/md/pdf | trazabilidad, calidad, figuras |
| P10 | LST VIIRS anual | 1 km | día y noche (2012+); corroboración de MODIS |
| P11 | LST nocturna fina | 70–90 m | ECOSTRESS (2018+) y ASTER climatológico (2000+), vía LP DAAC |
| P12 | Categorización de islas | tabla | intensidad (cuartiles derivados), exposición al extremo (p95) y condición UTFVI del tejido |
| P13 | Mapa en línea de tiempo | figura | serie anual, hoja de contactos, bloques decenales e inventario ciudad × año de lo generado |

**Fuera de alcance (componentes de IA y afines):** downscaling LST con
XGBoost, reconstrucción de huecos ECOSTRESS con CatBoost/TDI, interpretabilidad
SHAP, Índice de Vulnerabilidad al Calor con datos sociales, y clasificación LCZ
reentrenada. El método B (gaussiano) no es nativo de GEE (§5). El resto de
productos observacionales se genera íntegramente en GEE, con la excepción
justificada de ECOSTRESS/ASTER, que se descargan de LP DAAC y se procesan
localmente con las mismas máscaras y reglas (§10).

## 16. Caso piloto: Iquitos

Ciudad Nivel 1 (Loreto, selva baja), registro Landsat más completo de la
Amazonía peruana. AOI de `…\interim\iquitos\aoi_fijo.gpkg` (UTM 18S, ~40×40 km).
Serie procesada: **1985–2025** (41 años, desde el inicio del registro térmico
Landsat 5), con máscara urbana de Dynamic World (2016+) y MapBiomas Perú C4
(1985–2015). El histórico L5/L7 se activa con `INCLUDE_HISTORIC_L57 = True` en
`config.py` (`HISTORIC_YEAR_START = 1985`). El análisis de tendencias
(`analisis_historico.py`) usa Mann-Kendall + pendiente de Sen sobre años
publicables, con contextualización por eventos climáticos (§11).

## 17. Referencias

- Ángeles Suazo, J. M. et al. (2019). Estimación de Isla de Calor Urbana
  Superficial en el Área Metropolitana de Iquitos/Perú. *Anuário do Instituto de
  Geociências*, 42(1), 135–145.
- Brown, C. F. et al. (2022). Dynamic World, near real-time global 10 m land use
  land cover mapping. *Scientific Data*, 9, 251.
- Chakraborty, T. & Lee, X. (2019). A simplified urban-extent algorithm to
  characterize surface urban heat islands on a global scale. *Int. J. Appl.
  Earth Obs. Geoinf.*, 74, 269–280.
- CIESIN (2018). *Gridded Population of the World, Version 4.11 (GPWv4.11):
  Population Count*. NASA SEDAC. doi:10.7927/H4JW8BX5.
- Clinton, N. & Gong, P. (2013). MODIS detected surface urban heat islands and
  sinks: Global locations and controls. *RSE*, 134, 294–304.
  doi:10.1016/j.rse.2013.03.008.
- Conlon, K. C., Mallen, E., Gronlund, C. J., et al. (2020). Mapping human
  vulnerability to extreme heat: a critical assessment of heat vulnerability
  indices created using principal components analysis. *Environmental Health
  Perspectives*, 128(9), 097001. doi:10.1289/EHP4030.
- Arraut, J. M. et al. / Ver también la línea de forzamiento no-GHG por cambio de
  uso del suelo en la Amazonía: *Agricultural expansion dominates climate changes
  in southeastern Amazonia: the overlooked non-GHG forcing*. *Environmental
  Research Letters*, 10(10), 104015. doi:10.1088/1748-9326/10/10/104015.
- Flores R., J. L., Pereira Filho, A. J. & Karam, H. A. (2016). Estimation of
  long term low resolution surface urban heat island intensities for tropical
  cities using MODIS remote sensing data. *Urban Climate*, 17, 32–66.
  doi:10.1016/j.uclim.2016.04.002.
- Hersbach, H. et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of
  the Royal Meteorological Society*, 146(730), 1999–2049. doi:10.1002/qj.3803.
- Imhoff, M. L. et al. (2010). Remote sensing of the urban heat island effect
  across biomes in the continental USA. *RSE*, 114(3), 504–513.
- INEI (2018). Censos Nacionales 2017: XII de Población y VII de Vivienda —
  resultados definitivos. Instituto Nacional de Estadística e Informática.
- INEI (2026). Censos Nacionales 2025: XIII de Población, VIII de Vivienda y
  IV de Comunidades Indígenas — primeros resultados. Instituto Nacional de
  Estadística e Informática. <https://censos2025.inei.gob.pe/>.
- Konijnendijk, C. C. (2023). Evidence-based guidelines for greener, healthier,
  more resilient neighbourhoods: introducing the 3–30–300 rule. *Journal of
  Forestry Research*, 34, 821–830. doi:10.1007/s11676-022-01523-z.
- Lefevre, A. et al. (2025). Urban heat island in the tropics: A review of
  advances, challenges, and future directions. *City and Environment
  Interactions*, 28, 100265.
- Liu, H. & He, B.-J. (2023). Influence of non-urban reference delineation on
  trend estimate of surface urban heat island intensity: A comparison of seven
  methods. *RSE*, 296, 113735. doi:10.1016/j.rse.2023.113735.
- Liu, L. & Zhang, Y. (2011). Urban heat island analysis using the Landsat TM
  data and ASTER data: A case study in Hong Kong. *Remote Sensing*, 3(7),
  1535–1552.
- Malakar, N. K. et al. (2018). An operational land surface temperature product
  for Landsat thermal data. *IEEE TGRS*, 56(10), 5717–5735.
- Funk, C. et al. (2015). The climate hazards infrared precipitation with
  stations — a new environmental record for monitoring extremes. *Scientific
  Data*, 2, 150066. doi:10.1038/sdata.2015.66.
- MapBiomas Perú (2026). Colección 4 de mapas anuales de cobertura y uso del
  suelo, 1985–2025, 30 m. <https://peru.mapbiomas.org>.
- Muñoz-Sabater, J. et al. (2021). ERA5-Land: a state-of-the-art global
  reanalysis dataset for land applications. *Earth System Science Data*, 13,
  4349–4383. doi:10.5194/essd-13-4349-2021.
- Martín-Vide, J., Sarricolea, P. & Moreno-García, M. C. (2015). On the
  definition of urban heat island intensity: the "rural" reference. *Frontiers
  in Earth Science*, 3, 24. doi:10.3389/feart.2015.00024.
- McHarg, I. L. (1969). *Design with Nature*. Natural History Press.
- NASA ARSET (2022). Satellite Remote Sensing for Measuring Urban Heat Islands
  and Constructing Heat Vulnerability Indices. NASA Applied Remote Sensing
  Training Program.
- Oke, T. R., Mills, G., Christen, A. & Voogt, J. A. (2017). *Urban Climates*.
  Cambridge University Press.
- Peng, S., Piao, S., Ciais, P., et al. (2012). Surface urban heat island across
  419 global big cities. *Environmental Science & Technology*, 46(2), 696–703.
  doi:10.1021/es2030438.
- Reid, C. E., O'Neill, M. S., Gronlund, C. J., et al. (2009). Mapping community
  determinants of heat vulnerability. *Environmental Health Perspectives*,
  117(11), 1730–1736. doi:10.1289/ehp.0900683.
- Schiavina, M., Freire, S., Carioli, A. & MacManus, K. (2023). *GHS-POP R2023A
  — GHS population grid multitemporal (1975–2030)*. European Commission, Joint
  Research Centre. <https://ghsl.jrc.ec.europa.eu/>.
- Schwarz, N., Lautenbach, S. & Seppelt, R. (2011). Exploring indicators for
  quantifying surface urban heat islands of European cities with MODIS LST.
  *RSE*, 115, 3175–3186.
- Stewart, I. D. & Oke, T. R. (2012). Local Climate Zones for urban temperature
  studies. *BAMS*, 93, 1879–1900.
- Stewart, I. D. (2011). A systematic review and scientific critique of
  methodology in modern urban heat island literature. *International Journal of
  Climatology*, 31(2), 200–217. doi:10.1002/joc.2141.
- Streutker, D. R. (2003). Satellite-measured growth of the urban heat island of
  Houston, Texas. *RSE*, 85, 282–289.
- Tatem, A. J. (2017). WorldPop, open data for spatial demography. *Scientific
  Data*, 4, 170004. doi:10.1038/sdata.2017.4.
- Tuholske, C., Caylor, K., Funk, C., et al. (2021). Global urban population
  exposure to extreme heat. *PNAS*, 118(41), e2024792118.
  doi:10.1073/pnas.2024792118.
- UN-Habitat (2021). Indicator 11.3.1 Training Module: Land Use Efficiency; y
  Metadata on SDG indicators 11.3.1 y 11.7.1. Naciones Unidas.
- USGS (2024). Landsat Collection 2 Level-2 Science Product Guide.
- Voogt, J. A. & Oke, T. R. (2003). Thermal remote sensing of urban climates.
  *RSE*, 86(3), 370–384.
- Xu, H. (2013). A remote sensing urban ecological index and its application /
  A remote sensing index for assessment of regional ecological changes.
  *China Environmental Science*, 33(5), 889–897 (índice RSEI).
- Yao, R. et al. (2018). The influence of different data and method on
  estimating the surface urban heat island intensity. *Ecological Indicators*,
  89, 45–55.
- Zhang, Y. et al. (2006). Land surface temperature retrieval from CBERS-02
  IRMSS thermal infrared data and its applications in quantitative analysis of
  urban heat island effect. *Journal of Remote Sensing*, 10(5), 789–797.
- Zhao, L., Fan, X. & Hong, T. (2025). Urban Heat Island Effect: Remote Sensing
  Monitoring and Assessment. *Atmosphere*, 16(7), 791.
- Zhou, D. et al. (2019). Satellite remote sensing of surface urban heat
  islands: Progress, challenges, and perspectives. *Remote Sensing*, 11(1), 48.
