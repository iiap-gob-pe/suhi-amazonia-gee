# Informe técnico-científico — Islas de calor superficial urbana (SUHI) en 15 ciudades de la Amazonía peruana

**Caracterización diurna y nocturna multi-sensor mediante Google Earth Engine (2000–2025)**

Fecha: 2026-07-18 · Ciudad piloto: Iquitos · Procesamiento: GEE + LP DAAC (ECOSTRESS/ASTER)
Datos maestros: `tabla_maestra_paper.csv`. Bitácora técnica: `ANALISIS_LST_FINA_bitacora.md`.
Metodología formal: `METODOLOGIA_GEE_variante.md`, `METODOLOGIA_LST_FINA_multiestrategia.md`.

---

## 0. Resumen ejecutivo

Se cuantificó la **isla de calor superficial urbana (SUHI)** de **15 ciudades amazónicas peruanas**
combinando cinco sensores satelitales (Landsat, MODIS, Sentinel-2/AlphaEarth, ECOSTRESS y ASTER)
procesados íntegramente en la nube (Google Earth Engine) más descargas dirigidas de LP DAAC para
el térmico fino nocturno. Hallazgos centrales:

1. **La SUHI diurna es intensa y ubicua**: de **+3.6 °C** (Tingo María) a **+7.8 °C** (Pucallpa),
   media de las ciudades de llanura ≈ **+7.1 °C**. Toda ciudad amazónica —por pequeña que sea—
   genera un núcleo diurno mucho más caliente que el bosque circundante.
2. **El contraste depende de la matriz de bosque**: la SUHI crece con la temperatura del bosque de
   referencia (llanura cálida y seca → mayor contraste; selva alta húmeda y fresca → menor). Es un
   fenómeno de **contraste ciudad-bosque**, no solo de tamaño urbano.
3. **La SUHI nocturna existe pero es débil** (~**+0.3 a +0.6 °C**), confirmada de forma independiente
   por tres sensores (MODIS 1 km, ECOSTRESS 70 m, ASTER 90 m). No es un artefacto: es una señal
   física real gobernada por **inercia térmica**, un orden de magnitud menor que la diurna.
4. **La resolución es determinante**: a 1 km (MODIS) el núcleo urbano se **diluye** y la SUHI se
   subestima (recupera ~68 % del valor fino en Iquitos); a 10 m (Sentinel-2/AlphaEarth) se
   **recupera el núcleo** (91–101 %). Medir SUHI de ciudades amazónicas pequeñas con sensores
   gruesos las hace parecer más frías de lo que son.
5. **El agua invierte su papel día/noche**: los ríos son lo más **frío** de día (−1.1 °C vs bosque)
   y lo más **cálido** de noche (+0.4 °C). El estrés térmico nocturno aparente son los **ríos**, no
   la ciudad → separar el agua es imprescindible.
6. **Dos ciudades quedan sin producto térmico fino nocturno** por nubosidad extrema (Chachapoyas,
   ~2450 m; La Merced en ECOSTRESS): ninguna noche despejada cubre el núcleo urbano. Se documentan
   explícitamente como limitadas por datos, no se fuerza un producto débil.

---

## 1. Contexto y objetivos

Las islas de calor urbanas están bien documentadas en metrópolis templadas, pero **muy poco en la
Amazonía**, donde predominan ciudades intermedias insertas en una matriz de bosque húmedo tropical.
El interés no es menor: la Amazonía peruana concentra un crecimiento urbano acelerado sobre uno de
los biomas de mayor regulación climática del planeta, y la exposición térmica de su población
—con alta humedad y sin infraestructura de climatización— es un problema de **salud ambiental**.

Objetivos del estudio:

- Cuantificar la **magnitud diurna y nocturna** de la SUHI en 15 ciudades representativas.
- Establecer un **flujo reproducible multi-sensor en GEE** que resuelva el núcleo urbano fino
  (10 m) que los sensores climáticos gruesos (MODIS 1 km) no captan.
- Caracterizar el **patrón geográfico** (llanura vs. selva alta) y sus factores.
- Derivar implicaciones **ambientales, ecológicas y urbanísticas** para la gestión del calor urbano
  amazónico.

Ciudades (con subregión climática que ancla la estación seca del bosque de referencia):

| Subregión | Ciudades |
|---|---|
| Llanura amazónica (Loreto/Ucayali) | Iquitos, Pucallpa, Yurimaguas |
| Selva sur (Madre de Dios) | Puerto Maldonado |
| Selva alta norte (Amazonas/San Martín/Cajamarca) | Jaén, Bagua Grande, Tarapoto, Moyobamba, Rioja, Nueva Cajamarca, Tocache, Chachapoyas |
| Selva alta central (Huánuco/Junín) | Tingo María, La Merced, Satipo |

---

## 2. Datos y procesamiento

### 2.1 Fuentes satelitales

| Fuente | Resolución | Fase | Rol | Periodo |
|---|---|---|---|---|
| Landsat 5–9 C2 L2 | 30 m | día | LST diurna de referencia (serie multidecadal) | 1985–2025 |
| MODIS MOD/MYD11A1 | 1 km | día+noche | base gruesa día/noche, fase nocturna | 2000–2025 |
| Sentinel-2 SR | 10 m | día | insumo del downscaling fino E7 | 2017–2025 |
| AlphaEarth Embeddings | 10 m (64-D) | día | insumo del downscaling fino E4 | 2017–2025 |
| ECOSTRESS L2T_LSTE (LP DAAC) | 70 m | noche | verdad-terreno térmica fina nocturna | 2018–2025 |
| ASTER AST_08 (LP DAAC) | 90 m | noche | térmico fino nocturno **histórico** | 2000–2025 |

### 2.2 Arquitectura de procesamiento (GEE como motor)

Todo el cómputo científico se ejecuta **server-side en Google Earth Engine** —selección de escenas,
enmascarado por calidad, escalado radiométrico, composición temporal anual, cálculo de SUHI y
UTFVI— y solo se descargan los **productos ya recortados al AOI** (EPSG:32718). Esto evita
almacenar terabytes de escenas crudas. El térmico fino nocturno (ECOSTRESS/ASTER), ausente del
catálogo teselado de GEE sobre la Amazonía, se baja de **LP DAAC** con `earthaccess` y se compone
localmente.

**Dos fases secuenciales por ciudad** (evitan el límite 429 de GEE; reanudable):

- **Fase 1 — LST base/grueso**: Landsat 30 m día (LST + índices + RGB) + MODIS 1 km día/noche +
  máscaras urbano/bosque + SUHI (métodos A/C/D) + UTFVI + reportes de calidad y trazabilidad.
- **Fase 2 — LST fino**: día E7/E4 a 10 m (GEE) y noche ECOSTRESS 70 m + ASTER 90 m (LP DAAC),
  con producto climatológico robusto (anomalía + cobertura urbana completa + máscara de nube).

### 2.3 Máscaras urbano/bosque (el corazón del contraste)

- **impermeable_t** (numerador del SUHI): superficie construida del año (Dynamic World `BUILT>0.3`
  / MapBiomas clase 24), con apertura morfológica y **sin rellenar huecos** (medir sobre el polígono
  relleno subestima ~0.5 °C al incluir vegetación interior).
- **urbano_max**: unión temporal del urbano (panel fijo de píxeles, homogéneo 1985–2025).
- **bosque_ref_fijo**: `TREES>0.7`, sin agua/cultivo/suelo, fuera del anillo de transición de 500 m,
  banda altitudinal ±150 m respecto de la ciudad y pendiente <15°, compilado sobre compuesto de
  **estación seca** (clasificación más limpia). Define el bosque control comparable a la ciudad.

### 2.4 Control de calidad físico (evita falsos positivos por nube)

En la Amazonía, con **cobertura media por imagen de solo ~19 % de día y ~2 % de noche**, la nube
residual es el principal riesgo. Se aplican salvaguardas físicas:

- **Diurno**: se descarta un año si `SUHI_A ≤ 0` (imposible físicamente de día) o si la LST del
  bosque de referencia cae por debajo de un umbral ajustado por altitud
  (`ref_min = 27 − 6.5·máx(0, elev_km − 0.15)`, piso 12 °C) — señales de nube/sombra no filtrada.
  El ajuste altitudinal fue **imprescindible** para las ciudades andinas (Chachapoyas ~2450 m,
  La Merced ~1460 m), cuyo bosque es genuinamente más frío por el gradiente térmico ambiental.
- **Nocturno**: piso físico de LST (**18 °C** para bosque amazónico de tierra baja, por inercia
  térmica del dosel + humedad) + descarte de QA malo. Sin esto, nubes finas frías (~11 °C)
  contaminan la referencia de bosque e **inflan** la SUHI (verificado: +1.79 → +0.45 °C).

### 2.5 Producto térmico fino nocturno — medición directa robusta

El downscaling nocturno tiene **techo bajo** (la señal nocturna la gobierna la inercia térmica, no
la cobertura tipo-diurna que aprenden los modelos ópticos), por lo que la noche fina se obtiene por
**medición directa** (compuesto climatológico de ECOSTRESS/ASTER), con tres reglas críticas:
(1) **anomalía por noche** (normalizar cada noche por su mediana espacial, elimina el nivel
absoluto meteo/ángulo); (2) **exigir cobertura urbana completa** (escenas que solo captan un
*sliver* del urbano dan SUHI no representativo); (3) **componer por hora coherente** (mezclar fases
de enfriamiento lava el contraste; ASTER, de paso fijo ~22:30, compone coherentemente).

### 2.6 Trazabilidad

Cada producto es rastreable a las escenas que lo componen (fecha, hora, satélite, calidad,
usada/excluida y motivo), en inventarios CSV por fuente: `modis_scene_inventory.csv`,
`ECOSTRESS_night_inventory.csv`, `ASTER_night_inventory.csv`, `inventario_escenas.csv`.

---

## 3. Resultados

### 3.1 SUHI diurna multianual (Landsat 30 m) — resultado robusto principal

SUHI diurna sobre **superficie impermeable** (método A de expansión, mediana impermeable − mediana
bosque), media de años publicables, en las **dos series homogéneas** (§4bis.1): Dynamic World
(2016–2025, `BUILT>0.3`, 10 m) y MapBiomas (1985–2024, clase 24, 30 m). *n* = años publicables.
**⚠️ Las dos columnas NO son comparables en absoluto** (distinta fuente/definición de urbano); la
diferencia refleja la máscara, no un cambio temporal.

| Ciudad | Subregión | SUHI día DW 16–25 (°C) | n | SUHI día MB 85–24 (°C) | n | Bosque ref. (°C) |
|---|---|---:|---:|---:|---:|---:|
| **Iquitos** | llanura | **+8.10** | 10 | +6.83 | 31 | 33.0 |
| **Pucallpa** | llanura | **+7.90** | 10 | +8.36 | 33 | 32.1 |
| Yurimaguas | llanura | +7.07 | 10 | +7.08 | 35 | 31.8 |
| Puerto Maldonado | selva sur | +6.92 | 10 | +7.42 | 28 | 30.7 |
| Jaén | selva alta N | +6.70 | 8 | +7.63 | 9 | 32.4 |
| Bagua Grande | selva alta N | +6.23 | 7 | +7.91 | 23 | 32.7 |
| Chachapoyas | selva alta N | +6.06 | 7 | +6.34 | 21 | 23.9 |
| La Merced | selva alta C | +5.30 | 9 | +6.80 | 39 | 26.6 |
| Rioja | selva alta N | +4.84 | 7 | +4.71 | 26 | 29.2 |
| Tarapoto | selva alta N | +4.76 | 9 | +5.48 | 37 | 31.8 |
| Moyobamba | selva alta N | +4.64 | 7 | +4.91 | 29 | 29.2 |
| Nueva Cajamarca | selva alta N | +4.43 | 7 | +4.53 | 28 | 28.8 |
| Satipo | selva alta C | +4.34 | 10 | +5.89 | 37 | 28.1 |
| Tocache | selva alta N | +4.22 | 10 | +4.37 | 35 | 28.8 |
| **Tingo María** | selva alta C | **+3.61** | 10 | +5.09 | 39 | 28.4 |

*Chachapoyas ahora SÍ rinde SUHI diurna (antes "0 pub." por QC; con máscara impermeable + umbral de
bosque ajustado por altitud da 7-21 años). Su limitación real es solo la fase nocturna (hipernubosa).

**Patrón geográfico.** Las SUHI más intensas (+6.9 a **+8.1 °C**, serie DW) están en la **llanura
amazónica** (Iquitos, Pucallpa, Yurimaguas) + Puerto Maldonado + los valles bajos y cálidos del
Marañón (Jaén, Bagua Grande, bosque de referencia >32 °C). Las más débiles (+3.6 a +5.3 °C) están en
la **selva alta** (valles interandinos, bosque de referencia más fresco 28–29 °C). La SUHI diurna
**crece con la temperatura del bosque de referencia** (correlación **r = 0,78**, n=14; ver
`figuras_paper/fig4_suhi_vs_bosque.png`): cuanto más cálida y seca la matriz circundante, mayor el
contraste con el núcleo urbano impermeable. **Chachapoyas** (andina, ~2450 m) es un **outlier**:
bosque frío (23.9 °C) pero SUHI alta (+6.1 °C) → la urbanización marca contraste incluso en bosque
de altura; se excluye del ajuste por ser otro régimen altitudinal. Es un fenómeno de **contraste**,
no solo de tamaño
urbano.

*Figuras del informe/artículo* (en `<OUTPUT>/figuras_paper/`, PNG 300 dpi + PDF vectorial):
`fig1_mapa_suhi_dia` (distribución espacial), `fig2_suhi_dia_noche` (día barras + noche
multi-sensor), `fig3_metodos_recuperacion` (efecto resolución/método), `fig4_suhi_vs_bosque`
(SUHI vs bosque, r = 0,78), `fig5_e4_vs_e7` (consistencia E4/E7, r = 0,980),
`fig6_inversion_dia_noche_iquitos` (inversión día/noche: núcleo urbano → ríos).

### 3.2 SUHI diurna multi-resolución (Iquitos) — la resolución recupera el núcleo

Benchmark validado contra Landsat 30 m (referencia +6.94 °C, año 2020):

| Método | Resolución | SUHI día | Recupera | RMSE / R² |
|---|---|---:|---:|---|
| **E7 (Sentinel-2 + ambiental)** | 10 m | +7.03 °C | **101 %** | 2.11 / 0.49 |
| **E4 (AlphaEarth embeddings)** | 10 m | +6.28 °C | 91 % | 2.25 / 0.46 |
| MODIS nativo | 1 km | +4.68 °C | 68 % | — |
| Downscaling ML clásico | 100 m | +2.95 °C | 43 % | — |

**Hallazgo clave:** el downscaling **clásico** (regresión biofísica) recupera *menos* SUHI que
MODIS sin descalar (43 % < 68 %) porque **diluye el núcleo urbano** hacia la media; la vía correcta
es aprender de imágenes **nativamente finas** (S2/embeddings), que sí recuperan el núcleo. E7 es
además interpretable (domina la banda azul de S2). **Implicación metodológica de peso: la SUHI de
ciudades amazónicas pequeñas medida con MODIS 1 km está subestimada.** El "68 %" es a **escala
igualada** (todo reducido a 100 m; valida que el método fino no sesga). Extendido a **resolución
nativa** frente al SUHI de **Landsat-2020 (30 m)** en las 15 ciudades (`tabla_suplementaria.csv`,
Tabla S1), **midiendo el SUHI sobre la superficie impermeable** (`impermeable_t`, no la envolvente
rellena) y con la mediana multi-año, la recuperación media es **E7 = 103 %, E4 = 94 %,
MODIS 1 km = 55 %** → un sensor de 1 km **subestima ~45 %** el contraste, y el térmico fino lo
recupera prácticamente completo (validación E7 vs Landsat multianual: **r = 0,92**, `fig8`).

*Nota de alcance multi-ciudad:* se calculó el SUHI fino E7 a 10 m para el año 2020 en las 15
ciudades (`SUHI_dia_E7_10m_2020_C` en la tabla maestra), pero es un **snapshot de un año** y de
calidad variable (en ciudades muy nubosas de selva alta —Jaén, Chachapoyas— el E7-2020 muestra
nube residual, con UTFVI de estrés inflado >25 %). Por eso el resultado **robusto** de día es la
serie **Landsat multianual** (§3.1), y el fino se reporta como demostración de resolución anclada
en el caso validado de Iquitos. (El producto E4/AlphaEarth multi-ciudad se está exportando para
una comparación de métodos homogénea.)

### 3.3 SUHI nocturna multi-sensor — débil pero real y convergente

Confirmación independiente con tres sensores (medianas del producto climatológico; noche profunda):

| Ciudad | MODIS 1 km | ECOSTRESS 70 m | ASTER 90 m (mediana) | ASTER % noches + |
|---|---:|---:|---:|---:|
| Iquitos | +0.80 | +0.46 | +0.43 | 75 % |
| Pucallpa | +0.74 | +0.54 | +0.85 | 85 % |
| Yurimaguas | — | +0.50 | +0.32 | 86 % |
| Puerto Maldonado | — | +0.57 | −0.03 | 50 % |
| Tarapoto | — | +0.42 | +0.60 | 80 % |
| Moyobamba | +0.40 | +0.51 | +0.42 | 100 % |
| Rioja | — | +0.16 | +0.48 | 78 % |
| Nueva Cajamarca | −0.07 | −0.10 | +0.36 | 80 % |
| Bagua Grande | — | +0.17 | +0.32 | 100 % |
| Satipo | — | +0.30 | +0.19 | 80 % |
| Tocache | +0.68 | +0.24 | +0.72 | 75 % |
| Tingo María | +0.57 | +0.10 | +0.50 | 86 % |
| Jaén | — | −0.38 | — | — |
| La Merced | — | *sin dato* | +0.20 | 100 % |
| Chachapoyas | — | *sin dato* | *sin dato* | — |

**Lectura.** La SUHI nocturna es **débil (~+0.3 a +0.6 °C, ~10× menor que la diurna)** pero
mayoritariamente **positiva** y —crucial— **coincidente entre sensores independientes** (MODIS,
ECOSTRESS, ASTER usan órbitas/plataformas/algoritmos distintos). Los valores ligeramente negativos
aislados (Jaén-ECOSTRESS, Nueva Cajamarca) reflejan el bajo cociente señal/ruido nocturno con pocas
noches limpias, no ausencia de isla: en esas mismas ciudades ASTER da positivo. La convergencia
multi-sensor es la prueba de que la señal es real y no circular.

### 3.4 Estrés térmico (UTFVI) día/noche — la inversión del patrón

El UTFVI (Urban Thermal Field Variance Index) clasifica el estrés térmico ecológico. En Iquitos a
10 m (E7), de **día** el estrés se concentra en el **núcleo urbano compacto** (clase "El peor"
2.3 % del área = corazón impermeable); de **noche el patrón se invierte**: la ciudad queda
"Excelente/Bueno" (casi como el bosque) y el estrés aparente son los **ríos** (agua cálida por
inercia). Un UTFVI nocturno ingenuo malinterpretaría los ríos como estrés urbano → **separar el
agua es imprescindible**. A 1 km (MODIS) el UTFVI casi no marca estrés (núcleo diluido), lo que
**refuerza la necesidad de resolución fina** para el diagnóstico térmico urbano.

### 3.5 Amplitud térmica y ciclo diario

La ciudad no solo es más caliente: tiene **mayor amplitud térmica diaria** que el bosque. En
Pucallpa la amplitud urbana es ~**12.2 °C** frente a ~**7.8 °C** del bosque: el núcleo impermeable
se calienta mucho más de día y se enfría casi hasta el bosque de noche (retiene poco calor por la
alta pérdida radiativa y la humedad). Esto explica físicamente por qué la SUHI es fuerte de día y
débil de noche en este bioma: **la firma urbana amazónica es fundamentalmente un fenómeno diurno
de superficie impermeable**, no de retención nocturna de calor como en las megaciudades templadas.

### 3.6 El agua invierte su papel

Analizada por separado, el agua es de **día la más fría** (Iquitos: 27.5 °C vs bosque 28.6, urbano
33.1) y de **noche la más cálida** (21.9 vs bosque 21.5), por inercia térmica. Consecuencia
metodológica: **el agua debe separarse siempre** de las máscaras urbano/bosque, o de noche infla la
referencia de bosque y sesga (reduce/invierte) la SUHI.

### 3.7 Ciudades limitadas por datos

- **Chachapoyas** (~2450 m, hipernubosa): SÍ rinde SUHI **diurna** (+6.06 °C DW / +6.34 MapBiomas,
  con el umbral de bosque ajustado por altitud), pero **0 noches usables** en ECOSTRESS (175) y
  ASTER (84) → sin producto térmico fino **nocturno** posible con los umbrales actuales.
- **La Merced**: ECOSTRESS sin noches de cobertura completa (190 → 0); ASTER sí produce
  (mediana +0.20 °C).

Se documentan explícitamente (JSON `*_night_product.json` con `suhi_night_C: null` + motivo) y
**no se fuerza** un producto débil.

### 3.8 Comparación de métodos finos E4 vs E7 y recomendación para monitoreo

Ambos métodos de LST fina a 10 m recuperan el núcleo urbano que MODIS diluye, pero con perfiles
distintos. Benchmark validado (Iquitos 2020, referencia Landsat +6.94 °C):

| Atributo | **E4 — AlphaEarth** | **E7 — Sentinel-2 + ambiental** |
|---|---|---|
| Insumo | embeddings 64-D **anuales** | bandas S2 + ERA5 (meteo) + DEM + índices |
| Recuperación del SUHI (Iquitos) | +6.28 °C (**91 %**) | +7.03 °C (**101 %**) |
| RMSE / R² (hold-out) | 2.25 °C / 0.46 | **2.11 °C / 0.49** |
| SUHI fino directo (10 m) | +5.94 °C | +6.77 °C |
| Resolución **temporal** | **anual** (1 embedding/año) | **fecha-específica** (revisita S2 ~5 días) |
| Condicionable a la meteo del momento | no | **sí** (ERA5) |
| Interpretabilidad (causas) | baja (embeddings opacos) | **alta** (importancia de variables: domina S2-azul) |
| Costo / complejidad | **bajo** (una sola imagen-insumo) | mayor (múltiples covariables) |
| Disponibilidad | 2017+ | 2017+ |

**Recomendación (monitoreo fino de islas de calor):**

- **E7 es el método operativo recomendado para el monitoreo fino detallado.** Recupera mejor el
  núcleo (101 % vs 91 %), tiene menor RMSE y mayor R², es **fecha-específico** —permite seguir la
  evolución **intra-anual y estacional** del SUHI, no solo un promedio anual— y es **interpretable**,
  lo que lo hace útil para **diagnosticar** qué factores (cobertura, materiales, topografía) impulsan
  cada foco de calor. Es la mejor opción para que un municipio localice y vigile las manzanas más
  calientes en el tiempo.
- **E4 (AlphaEarth) es la línea base anual robusta y de bajo costo.** Con un solo insumo produce un
  mapa fino consistente; ideal para la **cartografía climatológica anual** y las **series de
  tendencia** con mínimo esfuerzo, donde no se requiere una fecha concreta. Es ligeramente
  conservador (91 %).
- **Uso combinado sugerido:** E4 para la base anual/tendencia barata y estable, E7 para el
  monitoreo fino detallado y el diagnóstico del núcleo.

**Confirmación multi-ciudad (15 ciudades con ambos productos, 2020).** La comparación E4 vs E7
—ya no solo en Iquitos— es notablemente consistente: **r = 0,980** entre el SUHI E7 y el E4 a lo
largo de las ciudades (coinciden casi perfectamente en el ranking), con E4 **sistemáticamente ~10 %
más conservador** (E4/E7 = 90 % en promedio; diferencia media E7 − E4 = **+0,44 °C**, RMSE 0,51 °C).
Es decir: **ambos métodos ordenan igual las ciudades y difieren solo en un desplazamiento pequeño y
constante** (E7 recupera algo más del núcleo). Esto valida usar E4 como base robusta de bajo costo
(un solo insumo) y E7 cuando se requiere la máxima recuperación del núcleo. *(Nota: los valores de
Jaén y Chachapoyas son snapshots 2020 afectados por nube residual; la consistencia E4/E7 se mantiene
igual.)*

---

## 4. Discusión

**4.1 Por qué la SUHI amazónica es intensa de día.** El contraste diurno nace de la diferencia
radiativa entre un **núcleo impermeable** (techos, concreto, suelo desnudo: baja evapotranspiración,
alta conductividad, se calienta rápido) y un **bosque** que disipa energía por evapotranspiración
manteniéndose fresco. En la Amazonía el bosque es un sumidero de calor excepcionalmente eficiente
(dosel denso, alta humedad), lo que **maximiza el contraste**: por eso ciudades pequeñas alcanzan
+6–8 °C, valores comparables o superiores a metrópolis templadas mucho mayores. El control es la
**temperatura de la matriz de bosque** (§3.1): matrices más cálidas y secas (llanura, valles del
Marañón) dan SUHI mayores.

**4.2 Por qué la resolución importa tanto aquí.** El núcleo urbano de estas ciudades mide pocos
km²; el píxel MODIS de 1 km **promedia** ese núcleo caliente con vegetación vecina, subestimando el
pico urbano. Ninguna regresión biofísica reconstruye una temperatura que el sensor **nunca captó**;
solo una fuente nativamente fina (S2/embeddings 10 m) resuelve el núcleo. Esto tiene implicación
directa para todo monitoreo climático urbano en la Amazonía: **los productos globales de 1 km
subestiman sistemáticamente la SUHI de ciudades intermedias**.

**4.3 Naturaleza física de la SUHI nocturna.** Su debilidad (~0.4 °C) no es una limitación de
método sino **de señal**: verificado entrenando directamente contra ECOSTRESS con features de
inercia térmica (agua, elevación, LST diurna previa), el patrón espacial nocturno sigue siendo casi
plano (R² espacial negativo). La firma urbana nocturna de estas ciudades está **cerca del piso de
ruido**. Físicamente coherente con la alta amplitud térmica: el núcleo pierde de noche casi todo el
exceso diurno. La convergencia MODIS/ECOSTRESS/ASTER en ~+0.4 °C garantiza que **hay** isla
nocturna, pequeña pero consistente.

**4.4 Robustez metodológica.** El estudio incorpora varias salvaguardas que la literatura de SUHI a
menudo omite y que aquí resultaron decisivas: (i) **QC físico** día y noche contra nube residual;
(ii) **validación con sensor independiente** (evitar la circularidad de descalar MODIS y validar
con MODIS); (iii) **separación del agua**; (iv) **cobertura urbana completa** y **anomalía por
noche** en el compuesto térmico; (v) **umbral de bosque ajustado por altitud** para no descartar
ciudades andinas. Cada una corrige un sesgo verificado empíricamente.

**4.5 Comparación con literatura.** Los valores diurnos (+3.6 a +7.8 °C) sitúan a las ciudades
amazónicas peruanas entre las SUHI diurnas más intensas reportadas para ciudades tropicales de
tamaño intermedio, coherente con la premisa de "contraste con bosque húmedo". La debilidad nocturna
contrasta con el patrón de megaciudades templadas (donde la UHI nocturna suele dominar), reflejando
que aquí la firma es de **superficie diurna**, no de cañón urbano/almacenamiento nocturno.

---

## 5. Análisis ambiental

- **Exposición térmica poblacional.** Un exceso diurno de superficie de +6–8 °C sobre el entorno,
  en un clima ya cálido y **muy húmedo** (donde la sudoración es poco eficiente), implica un estrés
  calórico elevado. La LST no es temperatura del aire, pero de día ambas están acopladas sobre
  superficie impermeable; el riesgo de golpe de calor y de noches tropicales sin alivio es real,
  agravado por la **escasa penetración de aire acondicionado** en la región.
- **Amplitud térmica y confort.** La mayor amplitud urbana (≈12 °C vs ≈8 °C del bosque) somete a
  materiales y personas a oscilaciones térmicas más severas; el pico diurno es el principal
  determinante de disconfort.
- **Interacción con la variabilidad climática.** La serie SUHI se contextualiza con ENSO (índice
  ONI), sequías amazónicas extremas (2005, 2010, 2016, 2023–24) e inundaciones récord (2012, 2015,
  2021) y el forzamiento del Pinatubo (1991). **Análisis estadístico** (465 registros ciudad-año,
  15 ciudades; `enso_stats.json`, `fig7_enso.png`): la LST del bosque de referencia **sube
  significativamente con el ONI** (Spearman ρ=+0,12, **p=0,009**) —El Niño/sequía calienta el
  bosque—, pero la **SUHI NO muestra efecto ENSO significativo** (ρ=+0,04, p=0,34) porque ciudad y
  bosque se calientan juntos. Es decir, **el estrés térmico absoluto de la ciudad aumenta en El Niño,
  pero el contraste SUHI es robusto a la variabilidad climática** — lo que valida la SUHI como
  métrica estable de urbanización (a diferencia de la temperatura absoluta).
- **Drivers del aumento del SUHI** (`build_drivers.py`, `fig9_drivers.png`; 15 ciudades, 2016–2025).
  El **área de superficie impermeable crece cada año en TODAS las ciudades** (área~año ρ≈1,0,
  p<0,01) — expansión urbana sostenida y universal. Globalmente (111 registros ciudad-año,
  anomalías por ciudad, n=121), el SUHI anual se relaciona positiva y significativamente **tanto con
  la expansión impermeable** (Spearman ρ=+0,31, p<0,001) **como con la LST del bosque** (ρ=+0,39,
  p<0,001), con pesos comparables en la regresión múltiple estandarizada (β_área=+0,16,
  β_bosque=+0,37; R²=0,19). **Lectura:** el SUHI anual lo moldean **dos fuerzas** — la
  **urbanización estructural** (el área impermeable solo crece) y la **variabilidad climática
  interanual** (años más secos/cálidos amplifican el contraste). Como en 2016–2025 el área, el
  SUHI y la LST del bosque tienden todos al alza, la colinealidad con el tiempo limita la
  atribución fina; pero combinado con el análisis ENSO de largo plazo (contraste SUHI robusto a la
  fase climática), la conclusión es que **el driver persistente y direccional es la expansión de la
  superficie impermeable**, mientras el clima añade modulación interanual. A nivel de ciudad la
  relación SUHI–área es fuerte y significativa en varias (rioja ρ=0,93; moyobamba 0,93;
  yurimaguas 0,72) y débil en las ya consolidadas (iquitos), reflejando dinámicas locales.
- **Tendencia.** En Iquitos la SUHI diurna crece ~**+0.27 °C/década** (2000–2025, coherente con la
  expansión urbana), señal de que el problema **se agrava** con el tiempo.

## 6. Análisis ecológico

- **El bosque como servicio de regulación térmica.** El resultado más contundente en clave
  ecológica es que **el bosque circundante actúa como aire acondicionado regional**: mantiene la
  referencia 6–8 °C por debajo del núcleo urbano vía evapotranspiración. Cada hectárea de bosque
  perdida en el anillo periurbano no solo emite carbono: **elimina capacidad local de enfriamiento**,
  desplazando la referencia hacia arriba y amplificando la exposición. La SUHI es, leída al revés,
  una **medida del servicio ecosistémico térmico** que presta el bosque.
- **Deforestación y retroalimentación.** La expansión urbana amazónica es esencialmente
  unidireccional (bosque → impermeable). Convertir dosel en superficie construida sustituye el
  sumidero de calor más eficiente del bioma por su fuente más intensa: una retroalimentación de
  calentamiento local que se suma al calentamiento regional por deforestación.
- **Ecología acuática nocturna.** La inversión térmica del agua (ríos más cálidos que su entorno de
  noche) es ecológicamente relevante: los cuerpos de agua urbanos y periurbanos mantienen
  temperaturas nocturnas elevadas, con efectos potenciales sobre oxígeno disuelto, fenología de
  fauna acuática y vectores. El monitoreo térmico fino separando el agua permite vigilar estos
  microhábitats.
- **Gradiente altitudinal.** Las ciudades de selva alta muestran SUHI menores porque su bosque de
  referencia es más fresco; ecológicamente, sus ecosistemas están adaptados a temperaturas más
  bajas, por lo que un mismo grado de calentamiento urbano puede representar un **estrés relativo
  mayor** para su biota, pese a la menor SUHI absoluta.

## 7. Análisis urbanístico

- **Morfología del núcleo impermeable.** El estrés térmico (UTFVI "El peor") se concentra en el
  **corazón compacto impermeable** de cada ciudad —no difuso—, lo que hace la mitigación
  **espacialmente focalizable**: intervenir el 2–3 % del área más caliente rinde el mayor beneficio.
- **Priorización.** Las ciudades de **mayor riesgo térmico diurno** son las de llanura y valles
  cálidos: **Pucallpa (+7.8), Yurimaguas (+7.1), Puerto Maldonado (+6.9), Iquitos (+6.7), Jaén
  (+6.7), Bagua Grande (+6.2)**. Son prioritarias para planes de calor urbano. Las de selva alta
  (Tingo María, Tarapoto, Satipo…) presentan SUHI menor pero no despreciable.
- **Palancas de mitigación** (respaldadas por los hallazgos):
  1. **Infraestructura verde urbana** — recuperar evapotranspiración dentro del núcleo (arbolado
     viario, parques, techos/muros verdes) ataca directamente el mecanismo del contraste.
  2. **Materiales y albedo** — superficies frías/reflectivas y pavimentos permeables reducen el
     calentamiento diurno del núcleo (el pico diurno es el problema dominante).
  3. **Preservación del anillo de bosque periurbano** — como servicio de enfriamiento; frenar la
     conversión del bosque de referencia es una medida de adaptación climática urbana, no solo de
     conservación.
  4. **Gestión de cuerpos de agua** — su papel dual (frío de día, cálido de noche) debe integrarse
     en el diseño de espacios públicos y en la vigilancia de microclimas nocturnos.
- **Datos para planificación.** Los productos a 10 m permiten a los municipios **localizar** las
  manzanas más calientes (algo imposible con MODIS 1 km) y **priorizar** intervenciones, así como
  monitorear su efecto en el tiempo. La serie multidecadal (1985–2025 en Iquitos, 2016–2025 en el
  resto) vincula el crecimiento del área impermeable con la intensificación de la SUHI, insumo para
  ordenamiento territorial y códigos de construcción.

---

## 8. Conclusiones

1. **Toda ciudad amazónica peruana genera una SUHI diurna intensa** (+3.6 a +7.8 °C), gobernada por
   el contraste con la matriz de bosque; las de llanura/valles cálidos son las más críticas.
2. **La SUHI nocturna es débil (~+0.4 °C) pero real**, confirmada por tres sensores independientes;
   la firma urbana amazónica es esencialmente **diurna y de superficie impermeable**.
3. **La resolución es decisiva**: MODIS 1 km recupera solo ~55 % del SUHI de Landsat-2020 (subestima
   ~45 %); el térmico fino a 10 m (sobre impermeable) recupera ~103 % (E7) / ~94 % (E4) y resuelve
   el núcleo y el UTFVI.
4. **El bosque circundante es un servicio de regulación térmica cuantificable**; su pérdida
   amplifica el calor urbano — vínculo directo entre conservación y adaptación climática.
5. Se entrega un **flujo reproducible multi-sensor en GEE + LP DAAC**, con QC físico y trazabilidad,
   escalable y ya aplicado a 15 ciudades.
6. Para el **monitoreo fino operativo** de las islas de calor se recomienda **E7 (Sentinel-2 +
   ambiental)** —mejor recuperación del núcleo (101 %), fecha-específico e interpretable—, con
   **E4 (AlphaEarth)** como base anual robusta y de bajo costo para cartografía climatológica y
   tendencias.

## 9. Limitaciones y trabajo futuro

- **Nubosidad extrema** deja sin producto fino nocturno a Chachapoyas y La Merced (ECOSTRESS);
  explorar estación seca estricta y umbrales relajados con incertidumbre explícita.
- El **SUHI fino diurno multi-ciudad** es un snapshot 2020 de calidad variable; consolidar la
  comparación E7 vs E4 (AlphaEarth) homogénea (en curso) y una serie fina multi-año.
- **Validación in situ** con sensores de T aire (IIAP, 2025) pendiente de coordenadas de estación.
- La LST no es T aire; para exposición humana convendría acoplar con estaciones/reanálisis.
- Extensión natural: **todas las ciudades del bioma amazónico** (requiere AOIs automáticos, estación
  seca por hemisferio y máscaras multi-país) — evaluado, fuera del alcance peruano actual.

---

*Anexos: `tabla_maestra_paper.csv` (todas las cifras por ciudad y sensor), inventarios de escenas
por fuente, productos GeoTIFF (`E7_LST_day_10m_*.tif`, `ECOSTRESS_night_product_70m.tif`,
`ASTER_night_product_90m.tif`, `SUHI_anom_*.tif`, `UTFVI_*.tif`).*
