# Metodología — LST fina día/noche multi-estrategia con IA (proyecto SUHI Amazonía)

**Versión 0.1 (borrador de arranque).** Objetivo: obtener **temperatura superficial
(LST) a resolución fina (≤100 m, meta 10–70 m), lo más frecuente posible, de DÍA y
de NOCHE**, para un análisis SUHI mucho más robusto que el actual (Landsat solo día,
MODIS 1 km noche). Se prueban **varias estrategias en paralelo** y se elige la mejor
por **validación contra Landsat** (benchmark común). Documento separado del pipeline
principal (`METODOLOGIA_GEE_variante.md`); aquí vive todo lo de LST fina + IA.

Motivación empírica: el downscaling clásico (lineal y ML) de MODIS **falló** para
ciudades pequeñas amazónicas porque el píxel de 1 km nunca captó el núcleo urbano
(sesgo no uniforme ~4 °C bosque / ~8 °C urbano). Ver §4quater de la metodología
principal. La salida no es "descalar MODIS" sino **combinar sensores y aprender de
imágenes ópticas finas**.

---

## 0. Síntesis ejecutiva (resultados Iquitos 2020)

Figura resumen: `fig_resumen_suhi.png` (día: métodos · noche: sensores · ciclo con agua).

**DÍA — el downscaling fino funciona muy bien** (referencia Landsat 30 m, SUHI +6.94 °C):

| Método | SUHI día | Recupera | Validación |
|---|---|---|---|
| **E7 (Sentinel-2 + ambiental)** | +7.03 °C | **101 %** | RMSE 2.11, R² 0.49; interpretable (agua/topografía) |
| **E4 (AlphaEarth embeddings)** | +6.28 °C | 91 % | RMSE 2.25, R² 0.46 |
| MODIS 1 km (grueso) | +4.68 °C | 68 % | — |
| E3 (downscaling ML clásico) | +2.95 °C | 43 % | **diluye el núcleo urbano** |

**NOCHE — sí hay isla de calor, débil pero real y estable** (reconciliado entre sensores):

| Fuente | SUHI noche | Nota |
|---|---|---|
| MODIS Terra 22:30 / Aqua 01:30 | +0.73 / +0.74 °C | **hora-independiente** (no decae en la noche) |
| MODIS unido | +0.76 °C | — |
| **ECOSTRESS 70 m (cobertura completa)** | **+0.36–0.46 °C** | medición fina real; requiere escenas que cubran el urbano |

- El downscaling **nocturno** tiene **poca habilidad espacial** (§9.4): la señal nocturna
  es débil (~1 °C) y la gobierna la **inercia térmica**, no la cobertura tipo-diurna.
  ⇒ Para la noche, **producto ECOSTRESS directo**; para el día, **downscaling E7/E4**.
- **Agua**: de día es la más **fría** (−1.1 °C vs bosque), de noche la más **cálida**
  (+0.4 °C) → **separarla siempre** de las máscaras urbano/bosque.
- Trampas resueltas (§9): validación solo-MODIS es **circular** (usar VIIRS/ECOSTRESS
  independientes); compositar térmico multi-fecha exige **normalizar por noche** y
  **exigir cobertura urbana completa** (si no, aparecen SUHI espurios ~0 o negativos).

> **REQUISITO METODOLÓGICO:** el SUHI y el UTFVI se calculan **SIEMPRE de DÍA Y de
> NOCHE** (no solo de día). Son fenómenos físicamente distintos: el SUHI diurno es
> fuerte (~+4–7 °C) y lo domina el núcleo urbano impermeable; el nocturno es débil
> (~+0.4–0.8 °C) y lo modula la inercia térmica (agua/materiales). Reportar ambos y,
> en el UTFVI nocturno, **separar el agua** (los ríos son el falso "estrés" de noche).
> Aplica tanto a la LST fina (día E7/E4, noche ECOSTRESS) como a la serie MODIS 1 km
> (día/noche, todos los años; ver `run_modis_suhi_utfvi_series.py`).

**Productos SUHI + UTFVI sobre la LST fina** (`run_suhi_utfvi_fino.py`; fórmulas de
`suhi_gee/suhi.py` aplicadas a los GeoTIFF finos; figura `fig_utfvi_fino.png`):

| Producto | SUHI | UTFVI: zonas de estrés (Malo+Peor+El peor) |
|---|---|---|
| Día E7 10 m | +6.77 °C | 6.5 % (**El peor 2.3 %** = núcleo urbano compacto) |
| Día E4 10 m | +5.94 °C | 6.5 % |
| Noche ECOSTRESS 70 m | +0.46 °C | 4.2 % (**El peor 0 %**; el estrés son los **RÍOS**) |

**Hallazgo visual (fig_utfvi_fino.png):** de **día** el UTFVI marca el **núcleo urbano**
como "El peor" (estrés térmico, rojo); de **noche el patrón se INVIERTE** — los **ríos**
aparecen como "Malo/Peor" (agua cálida por inercia térmica) y la ciudad queda "Excelente/
Bueno", casi como el bosque. ⇒ Un UTFVI nocturno naíf malinterpretaría los ríos como
estrés urbano: **separar el agua es imprescindible** para leer el UTFVI de noche.
Salidas: `SUHI_anom_<tag>.tif`, `UTFVI_<tag>.tif` (UTFVI + clase), `suhi_utfvi_fino.json`.

**Serie MODIS SUHI+UTFVI día/noche 2000–2025** (`run_modis_suhi_utfvi_series.py`,
figura `fig_modis_series_suhi.png`; máscaras fijas, agua excluida del UTFVI):
- **SUHI DÍA**: sube de ~3.7 (2000) a ~4.7–5 °C, **tendencia +0.27 °C/década**
  (coherente con crecimiento urbano; pico 2012). Media fiable 4.5 °C.
- **SUHI NOCHE**: media ~0.9 °C, más ruidoso, sin tendencia clara (2000–2002 son
  Terra-solo con muestreo escaso → baja confianza, marcados en la figura).
- **UTFVI a 1 km casi no marca estrés** (día 0.8 %, noche 0 % en clases Malo+Peor+
  El peor) porque a 1 km el núcleo urbano se **diluye** — contraste directo con la
  LST fina (E7 10 m: 2.3 % "El peor"). **Refuerza la necesidad de resolución fina**
  para el UTFVI urbano. Salida: `modis_suhi_utfvi_series.csv` (+ `.json`).

---

## 1. Fuentes de LST y su disponibilidad (verificado en GEE, 2026-07, AOI Iquitos)

| Fuente | Resolución | Hora local | Frecuencia | Periodo | Día/Noche | GEE Iquitos |
|---|---|---|---|---|---|---|
| Landsat 5/7/8/9 ST | 30 m (100 m térmico nativo) | ~10:30 | 16 d/sensor | 1984+ | solo día | ✅ (ya bajado) |
| MODIS MOD/MYD11A1 | 1 km | 10:30/13:30 y 22:30/01:30 | diario | 2000+ | día+noche | ✅ (ya bajado) |
| **VIIRS VNP21A1D/N** | 1 km | ~13:30/01:30 | **diario (366+366/año)** | 2012+ | día+noche | ✅ 366+366 imgs/año |
| **AlphaEarth Embeddings** | **10 m** (64-D) | (embedding anual) | anual | **2017–2025** | — (features) | ✅ 9 años |
| ECOSTRESS L2T_LSTE | 70 m | variable (precesión ISS) | esporádica | 2018+ | día+noche | ❌ **0 imgs** en AOI |
| Sentinel-2 / SPOT | 10 m / 1.5–6 m | ~10:30 | 5 d / bajo demanda | 2015+ / hist. | óptico (input IA) | ✅ S2; SPOT según catálogo |

**Hallazgos clave:** ECOSTRESS (el sensor "ideal" 70 m día/noche) **no cubre** la
Amazonía peruana en la colección tileada de GEE → descartado salvo vía LP DAAC.
VIIRS aporta día/noche **diario** (mejor frecuencia que MODIS) a 1 km. AlphaEarth
da features de **10 m** (la resolución más fina disponible sin IA propia).

---

## 2. Estrategias a comparar (benchmark)

Todas producen una estimación de LST (día y/o noche) que se valida contra la LST
Landsat (día) y, donde exista, contra estaciones in-situ. Se comparan con métricas
comunes (§3).

- **E1 — VIIRS nativo día/noche 1 km.** Compuesto diario/anual, análogo a MODIS
  pero mayor frecuencia. Base de referencia "sin trucos".
- **E2 — Transferencia día→noche.** `LST_noche_fina ≈ LST_Landsat_día_30m ×
  (LST_noche / LST_día)_coarse`, con la razón de VIIRS o MODIS. Hereda el detalle
  espacial de Landsat y la información temporal (caída día→noche) del sensor coarse.
  Hipótesis a validar: la razón noche/día es espacialmente suave (transferible).
- **E3 — Downscaling ML de MODIS/VIIRS (P5).** GradientTreeBoost / red, ya
  implementado (`suhi_gee/downscale.py`). Se re-evalúa con VIIRS como fuente y en
  ciudades de núcleo grande (donde sí aporta).
- **E4 — AlphaEarth → LST (regresión de embeddings, 10 m).** Regresión (GBM o MLP)
  de los 64 embeddings de 10 m sobre la LST Landsat como target; predice LST a
  **10 m**. Muy prometedora: los embeddings ya codifican multi-sensor. Limitación:
  anual (no capta un día concreto) → se entrena por año/época.
- **E5 — IA óptico→térmico (SPOT/Sentinel-2 RGB+NIR → LST), deep learning.**
  CNN/U-Net (o super-resolución guiada) que aprende LST desde reflectancia óptica
  fina, **condicionada** a LST coarse (VIIRS/MODIS) + estacionalidad, entrenada y
  validada contra Landsat ST. Da la resolución más fina (hasta 6–10 m) y es la vía
  para el **histórico pre-Landsat** (§5). Requiere GPU (§6).
- **E6 — Fusión espacio-temporal (STARFM/ESTARFM).** Landsat espacial + MODIS/VIIRS
  temporal. Opcional; frágil con nubosidad amazónica.
- **E7 — Sentinel-2 + covariables ambientales → LST (regresión rica).** Predecir LST
  (target Landsat ST) usando **todas las variables posibles**: bandas Sentinel-2
  (10–20 m) + índices (NDVI, NDBI, NDWI, BSI, Albedo), **datos ambientales/meteo**
  (ERA5-Land: T aire, punto de rocío, viento, radiación; hora/estación), **DEM**
  (elevación, pendiente, orientación, TPI), distancia a agua/urbano, cobertura. ML
  tabular (LightGBM/XGBoost) o red; da LST a 10–20 m para cualquier fecha con
  Sentinel-2 (5 d), condicionable a la meteo del momento (a diferencia de E4 que es
  anual). Es la vía "todas las variables" y complementa a E4/E5.

**Comparación final:** una tabla-benchmark por estrategia (RMSE, sesgo, R², y —lo
más importante para SUHI— el **error del SUHI urbano-bosque** reconstruido vs
Landsat), para elegir la mejor por objetivo (día fino, noche fino, histórico).

---

## 3. Marco de validación (común a todas)

- **Target de referencia:** LST Landsat ST (30 m, C2 L2), en fechas despejadas.
- **Partición:** validación temporal (años/escemas hold-out) y espacial (bloques),
  para no inflar métricas por autocorrelación.
- **Métricas:** RMSE, sesgo (MBE), MAE, R², y **error del SUHI** (mediana
  urbano_max − mediana bosque_ref, comparado con el de Landsat). Reportar sesgo
  separado del spread (el sesgo MODIS/VIIRS-Landsat es corregible; el spread mide
  la habilidad real).
- **In-situ:** si hay estaciones T_aire/T_superficie (proyecto ENDES/red urbana),
  usarlas como validación independiente (con cautela: LST ≠ T_aire).
- **Enmascarado de nubes** consistente con el pipeline principal (QA_PIXEL, QC).

---

## 4. IA — arquitecturas y datos (E4, E5)

- **E4 (embeddings→LST):** entrada 64-D AlphaEarth (10 m) + opcional LST coarse y
  DEM; salida LST 10 m. Modelos: LightGBM/XGBoost (tabular) o MLP; entrenamiento
  local o server. Barato y fuerte de base.
- **E5 (óptico→térmico, deep):** entrada = parche óptico fino (SPOT/S2: B,G,R,NIR,
  +SWIR si hay) + LST coarse (VIIRS) upsampled + máscara + coords/fecha; salida =
  LST fina. Arquitecturas candidatas: **U-Net** con skip, **atención/Transformer
  ligero (SwinIR/Restormer)** para super-resolución guiada, o difusión guiada si
  se quiere lo mejor. Pérdida: L1 + gradiente (bordes) + término de conservación
  (la media a resolución coarse debe igualar la LST coarse observada). Entrenar con
  pares (óptico, Landsat ST) 2015–2025; validar hold-out + in-situ.
- **"La mejor IA posible":** empezar por E4 (rápida, robusta) como línea base ML;
  escalar a E5 deep (U-Net → Transformer) en GPU; comparar todas en el benchmark.

---

## 5. Histórico pre-Landsat (antes de ~1984)

No hay térmico satelital antes de Landsat 5 (1984). Estrategia: el modelo óptico→
LST (E5) entrenado con datos modernos se **aplica a imágenes ópticas históricas**
(fotografía aérea, CORONA/declasificada, u otros ópticos antiguos) para **estimar**
LST pasada, con incertidumbre alta y explícita (sin validación térmica directa;
solo consistencia con proxies). Es exploratorio, claramente rotulado como
estimación, no medición.

---

## 6. Cómputo

- **GEE:** E1–E4 y la preparación de datos (extracción de parches/tabulares).
- **Servidor GPU institucional** (acceso por LAN; credenciales fuera del
  repositorio): entrenamiento de E5 (deep) y E4 pesado. Pendiente: configurar
  acceso SSH no interactivo para lanzar entrenamientos.

---

## 7. Plan por fases

1. **F1 (GEE, sin GPU):** implementar E1 (VIIRS), E2 (día→noche), E4 (AlphaEarth→LST)
   y validar contra Landsat en Iquitos. Elegir el mejor "sin deep".
2. **F2 (GPU):** preparar dataset de parches (óptico S2/SPOT + Landsat ST), entrenar
   E5 (U-Net→Transformer) en el servidor, validar.
3. **F3:** benchmark final de todas las estrategias; producir LST día/noche fina
   frecuente para el SUHI; integrar al pipeline.
4. **F4:** histórico pre-Landsat (E5 aplicado a óptico antiguo), exploratorio.

## 8. Estado actual (2026-07-12)

- Datasets verificados en GEE (§1). ECOSTRESS descartado (sin cobertura).
- **E4 IMPLEMENTADO Y PERSISTIDO** en `suhi_gee/lst_fina.py` (día `e4_day`, noche
  `e4_night`, SUHI `suhi_from_lst`) + runner `run_e4_lst_fina.py`. Se ejecuta con
  el entorno conda `islas2026_gee` (ver README y memoria del entorno). Salida:
  `<OUTPUT_DIR>/<ciudad>/lst_fina/e4_benchmark_<año>.json`.

**Benchmark de MÉTODOS de downscaling — Iquitos 2020** (`run_benchmark_metodos.py`;
SUHI diurno medido a 100 m para comparación justa; referencia Landsat 30 m = 6.94 °C;
GradientTreeBoost, hold-out 30 %):

| Método | Resolución | RMSE / R² | SUHI día | Recupera día | SUHI noche |
|---|---|---|---|---|---|
| **E7 — S2 + ambiental** | 10 m | 2.11 °C / 0.49 | **+7.03 °C** | **101 %** | +0.50 °C (67 %; R² 0.26) |
| **E4 — AlphaEarth** | 10 m | 2.25 °C / 0.46 | +6.28 °C | 91 % | +0.47 °C (63 %; R² 0.16) |
| **MODIS 1 km nativo** | 1 km | — | +4.68 °C | 68 % | +0.77 °C (ref. noche) |
| **E3 — downscaling ML clásico** | 100 m | — | +2.95 °C | 43 % | +0.44 °C |

- **E7 y E4 ganan claramente**: recuperan 91–101 % del SUHI diurno de referencia
  con features nativamente finas (S2 10 m / embeddings 10 m). E7 empata/supera la
  referencia y, a diferencia de E4, es **interpretable** (importancia de variables:
  domina `s2_blue` 35 %, luego topografía y cobertura DW).
- **Hallazgo clave**: **E3 (downscaling ML clásico) recupera *menos* SUHI que MODIS
  1 km sin descalar** (43 % vs 68 %). La regresión sobre predictores biofísicos
  suaviza hacia la media y **diluye el núcleo urbano** → confirma empíricamente por
  qué el downscaling clásico falla en ciudades amazónicas pequeñas, y por qué la
  vía correcta es aprender de imágenes finas nativas (E4/E7).
- **Noche**: contraste físico muy débil (SUHI ~0.5–0.8 °C, ~9× menor que el diurno);
  E4-noche RMSE 0.56 °C @1km pero R² 0.16 (poca varianza espacial nocturna que
  explicar). **Sin validación térmica fina nocturna** (no hay sensor fino de noche);
  se valida el ajuste a 1 km + que el downscaling preserva la media MODIS a 1 km
  (verificado en el GeoTIFF exportado: media tif = media MODIS = 21.27 °C exacta).

**Productos exportados (Iquitos 2020, GeoTIFF 10 m en `<OUTPUT>/iquitos/lst_fina/`):**

| Archivo | Método | Fase | Verificación |
|---|---|---|---|
| `LST_day_10m_2020.tif` | E4 | día | CRS 32718, 10 m, 99.9 % válido, mediana 32.9 °C |
| `LST_night_10m_2020.tif` | E4 | noche | media tif = media MODIS 1 km = **21.27 °C exacta** (TsHARP) |
| `E7_LST_day_10m_2020.tif` | E7 | día | CRS 32718, 10 m, 100 % válido, mediana 32.8 °C |
| `E7_LST_night_10m_2020.tif` | E7 | noche | mediana 21.24 °C, media = MODIS 21.27 °C (TsHARP) |
| `ECOSTRESS_night_70m_clean.tif` | ECOSTRESS | noche | verdad-terreno fina robusta, 31 noches limpias, ~22.8 °C |

Cada export a 10 m tarda ~50 min/banda (getDownloadURL teselado, sin Drive).
Tablas: `benchmark_metodos_<año>.csv`, `e4_benchmark_<año>.json`.

**Notas de implementación (límites de GEE):** enmascarar antes de reducir y
`tileScale=16` para el SUHI a 10 m; reducir el SUHI a 100 m (mediana estable) para
evitar *Computation timed out*; `setDefaultProjection` sobre el mosaico de
embeddings / compuesto S2 antes de `reduceResolution` (mosaic/median pierden la
proyección); en E4/E7-noche se agrega la **predicción fina** (1 banda) a 1 km, no
las features (evita *User memory limit exceeded*).

**Estado de estrategias:** E3 (`downscale.py`), **E4** y **E7 implementados y en el
benchmark**; E7 es el mejor método (día y noche). Pendientes: E2 (transferencia
día→noche), E5 (óptico→térmico deep, GPU), E6 (STARFM).
Ver memorias [[lst-fina-subproyecto]] y [[gee-run-environment]] para retomar.

---

## 9. Mejorar la REFERENCIA NOCTURNA (validación independiente)

**Problema.** La validación nocturna actual usa MODIS 1 km como referencia, lo que
es (a) *grueso* (1 km, sin verdad-terreno fina) y (b) parcialmente *circular* (se
descala MODIS y se valida contra MODIS). Para robustecerla se añaden **tres
referencias independientes**, en orden de disponibilidad. Todo replicable con los
scripts indicados.

### 9.1 VIIRS 1 km — referencia independiente (implementado, corre en GEE)
`suhi_gee/viirs.py`. VIIRS VNP21A1N (noche) / VNP21A1D (día), banda `LST_1KM` en
**Kelvin** (GEE ya escala; noche ~298 K), Suomi-NPP (**otro sensor/plataforma que
MODIS**), diario. Verificado: **366 imgs/2020** sobre Iquitos. Rompe la
circularidad: se **entrena** el downscaling con MODIS y se **valida** el campo fino
—agregado de vuelta a 1 km— contra **VIIRS** (`viirs.validate_fine_vs_viirs` →
RMSE/MBE/R² de acuerdo entre sensores). QC: bits 0-1 de `QC` ≤ 01 (igual criterio
que MOD11 en la Amazonia nubosa). Es además la estrategia **E1**.

*Resultado (Iquitos 2020):* VIIRS **corrobora** el SUHI nocturno de MODIS →
VIIRS SUHI **+0.67 °C** (urb 24.66 / bos 23.98) vs MODIS **+0.77 °C** (urb 22.01 /
bos 21.24). VIIRS corre ~2.6 °C más cálido en absoluto (otra hora de paso/emisividad)
pero la **diferencia urbano-bosque coincide** — un segundo sensor independiente
confirma la isla nocturna, lo que rompe la circularidad de validar MODIS con MODIS.
Pendiente: validación fina completa (`viirs.validate_fine_vs_viirs`: campo
E4/E7-noche agregado a 1 km vs VIIRS).

### 9.2 ECOSTRESS 70 m vía LP DAAC — única verdad-terreno FINA de noche (¡disponible!)
`run_ecostress_lpdaac.py`. ECOSTRESS (térmico de la ISS, **70 m, día y noche**) es
la única LST fina nocturna. **CORRECCIÓN IMPORTANTE (2026-07-12):** el "0 imgs" que
veíamos era un **artefacto de la colección tileada de GEE**, NO falta de cobertura:
vía LP DAAC hay **1887 escenas sobre Iquitos (2019–2025), de las cuales 957 son
NOCTURNAS** (producto `ECO_L2T_LSTE` v002, GeoTIFF MGRS/UTM). Se baja fuera de GEE
con `earthaccess` (LP DAAC). Es el único dato que valida el **detalle sub-km**
nocturno. Setup (ya realizado en el entorno):
1. Cuenta Earthdata: <https://urs.earthdata.nasa.gov/users/new>
2. `pip install earthaccess` (hecho; v0.17.0 en `islas2026_gee`)
3. Login: env `EARTHDATA_USERNAME`/`EARTHDATA_PASSWORD` o `earthaccess.login(persist=True)`
   (crea `~/.netrc`). **No** versionar credenciales.
Uso: `python run_ecostress_lpdaac.py --city iquitos --start 2020-06-01
--end 2020-10-01 --night --max 30`. Filtro noche = UMM-G
`DataGranule.DayNightFlag == 'Night'`. El L2T_LSTE trae LST (Kelvin float, EPSG:32718
70 m), QC, `cloud` (0=claro), `water`. Procesado + validación:
`run_ecostress_validar.py` (compone píxeles claros y compara con E4/E7-noche).

**⚠️ Clave — órbita precesante:** ECOSTRESS "Night" cubre TODA la noche (18–06 h
local), no un paso fijo. Las escenas de **atardecer (18–21 h)** están a 27–30 °C
(superficie aún caliente) y **no** son comparables con un producto anclado a MODIS
~01:30. **Hay que filtrar a NOCHE PROFUNDA** (hora local ~22–05 h, opción
`--hour-window`): ahí ECOSTRESS da ~19–20 °C, coherente con MODIS/VIIRS.

*Resultado DENSO (Iquitos, 454 noches profundas 2019–2025 descargadas; ventana 0–3 h
≈ paso MODIS 01:30):*
- **Curva de enfriamiento** (mediana horaria): mínimo ~01 h ≈ 21.9 °C, sube a 04 h
  (23.7) y al atardecer (18–21 h: 24–29 °C) → confirma por qué hay que fijar la hora.
- **⚠️ Contaminación por nube fina**: aunque el producto ya pone LST=NaN bajo nube
  dura (banda `cloud`), quedan escenas marcadas "claras" con **mediana anómala hasta
  34 °C** (haze/nube fina no detectada) que, con compuesto por MEDIA, **inflaban** la
  referencia (24.4 °C) y creaban correlación espuria. **Solución (robusta):** compuesto
  por **MEDIANA por píxel** + **descarte de escenas** cuya mediana clara caiga fuera de
  20–24 °C (`run_ecostress_validar.py --scene-med-range 20 24`). Quedan 31 escenas
  limpias; agua (10 % del AOI) +1.3 °C por inercia térmica.
- **Validación LIMPIA E4/E7-noche vs ECOSTRESS** (ECOSTRESS 22.8 °C): RMSE **1.97 °C**,
  sesgo **−1.5 °C**, **r ≈ 0.07** (E4 y E7 casi idénticos). *(Con el compuesto sucio
  por media daba RMSE 3.4 / sesgo −3.4 / r 0.22, pero ese r era la propia contaminación.)*

**Conclusión (el resultado más importante del esfuerzo nocturno):** (1) el **nivel
absoluto se valida bien** — E4/E7-noche (~21.2 °C) a **~1.5 °C** de la verdad-terreno
fina ECOSTRESS limpia (22.8 °C), diferencia atribuible al sensor MODIS↔ECOSTRESS de
noche (emisividad/ángulo); (2) el **patrón espacial fino NO se valida** (r≈0.07 tras
limpiar): el campo nocturno es **casi plano**. **Por qué:** E4/E7 aprenden estructura
tipo-**diurna** (cobertura/óptico/embeddings), que gobierna la LST de día, no la
nocturna (dominada por inercia térmica) → el downscaling nocturno desde features
ópticas tiene **poca habilidad espacial real**. **ECOSTRESS fue esencial para
revelarlo**: la validación solo-MODIS (circular) reportaba "63–67 % recuperado" y
**sobrestimaba** la habilidad nocturna. Implicación: para LST nocturna fina con
habilidad real, (a) usar ECOSTRESS directamente donde haya cobertura, o (b) features de
inercia térmica (LST diurna previa, humedad de suelo, agua), no solo óptico anual.
Compuestos guardados: `ECOSTRESS_night_70m_clean.tif` (robusto, recomendado),
`ECOSTRESS_night_70m_dense.tif` (media, con contaminación — no usar).

### 9.4 E8 — ¿features de inercia térmica mejoran la noche? (`run_e8_inercia_termica.py`)
Test de la hipótesis "el patrón nocturno lo gobierna la inercia térmica, no la
cobertura tipo-diurna de E4/E7". Se entrena **directamente contra ECOSTRESS limpio**
70 m (que sí tiene estructura) con features de inercia (LST **diurna** fina, **fracción
de agua** de ECOSTRESS, **elevación**), hold-out **espacial** por bloques.

| Modelo | r (patrón) | R² espacial |
|---|---|---|
| Baseline (E4-noche solo) | 0.055 | −0.24 |
| Solo LST diurna | 0.102 | −0.16 |
| **Inercia (día + agua + elev)** | **0.150** | −0.17 |

Importancia: **agua 34 %, elevación 29 %, LST diurna 25 %**, baseline 12 %.
**Conclusión:** la hipótesis se confirma *direccionalmente* — las features de inercia
(agua, topografía) pesan más que la cobertura y **triplican la correlación** (0.055→
0.15) — **pero el R² espacial sigue negativo**: la señal espacial nocturna de Iquitos
es intrínsecamente **débil (~1 °C) y ruidosa** (cerca del piso de ruido), así que ni
las features correctas dan habilidad predictiva real. **Para LST nocturna fina con
skill, la única vía es la observación directa de ECOSTRESS** (donde haya cobertura
clara); el downscaling nocturno —con cualquier feature— tiene techo bajo en ciudades
amazónicas pequeñas por falta de señal, no por falta de método.

**Estado E1–E8:** E3/E4/E7 en benchmark (E7 mejor de día); E1 (VIIRS) implementado;
E8 (inercia térmica noche) probado — techo bajo por señal. Referencias nocturnas
(VIIRS/ECOSTRESS/in-situ) en §9. Pendientes: E2, E5 (deep GPU), E6 (STARFM).

### 9.5 PRODUCTO NOCTURNO — ECOSTRESS directo, y el ARTEFACTO de compositar noches
Dado que el downscaling nocturno tiene techo bajo (§9.4), se prueba la **medición
DIRECTA**: compuesto de ECOSTRESS 70 m (`run_ecostress_producto_noche.py`).

**⚠️ Artefacto crítico detectado (compositar valores crudos):** las ~8–23 noches
limpias tienen **niveles absolutos muy distintos** (mediana espacial 20.4–23.9 °C, por
meteo/ángulo/calibración de cada noche) y —clave— sus **patrones espaciales NO se
repiten** (correlación par-a-par entre noches ≈ **0.07**). Un compuesto por MEDIA/mediana
de **valores crudos** produce un mapa donde una zona parece "fría" o "cálida" según
**qué noche la cubrió**, no según su infraestructura → patrón espurio. El SUHI así
medido daba +0.77 °C, pero estaba **dominado por 1 escena bien cubierta** (el SUHI por
noche individual es inconsistente: media −0.03, **solo 43 % positivo**, std 0.38).

**Solución 1 — modo ANOMALÍA** (`--mode anomaly`): normaliza cada noche por su mediana
antes de componer (elimina el nivel absoluto). Pero da SUHI ≈ 0 (−0.02 °C) si se
incluyen **escenas de cobertura parcial**.

**Solución 2 (la clave) — exigir COBERTURA URBANA COMPLETA** (`--min-urban-cov 0.85`):
las escenas que solo captan un *sliver* del urbano (pocos px, borde/río) dan un SUHI
no representativo (hasta −2.7 °C) y **diluían/invertían** el promedio. Restringiendo a
noches que ven el **núcleo urbano completo**, el SUHI es consistentemente **POSITIVO**:
per-escena media **+0.36 °C (88 % positivas)**; producto anomalía **+0.46 °C**
(urbano 23.5 / bosque 23.1).

**¿Es la hora?** NO (verificado con `run_modis_horas.py`, separando Terra/Aqua):
MODIS **Terra 22:30 SUHI +0.73** ≈ **Aqua 01:30 +0.74** — el SUHI nocturno es
**estable toda la noche**, no un fenómeno de atardecer. La discrepancia era la
**cobertura de escena de ECOSTRESS**, no el horario.

**AGUA (analizada por separado, `run_modis_horas.py`):** el agua **voltea** su rol —
de día es la **más fría** (27.5 °C vs bosque 28.6, urbano 33.1), de noche es **más
cálida que el bosque** (21.9 vs 21.5 °C, inercia térmica). ⇒ hay que **separar el agua**
de las máscaras urbano/bosque o sesga el SUHI (de noche infla la referencia bosque).

**Cuadro reconciliado del SUHI en Iquitos:**

| Fuente / hora | Día | Noche |
|---|---|---|
| MODIS Terra (10:30 / 22:30) | +4.48 | +0.73 |
| MODIS Aqua (13:30 / 01:30) | +4.47 | +0.74 |
| MODIS unido | +4.59 | +0.76 |
| **ECOSTRESS 70 m (cobertura completa)** | — | **+0.36 a +0.46** |
| Agua (ref., vs bosque) | −1.1 (más fría) | +0.4 (más cálida) |

**Conclusión (corregida y final):** **SÍ hay isla de calor nocturna** en Iquitos
(~+0.4–0.7 °C), consistente entre MODIS y ECOSTRESS, **estable en la noche** (no
depende de la hora). El "≈ 0" previo fue **artefacto de cobertura parcial** de las
escenas ECOSTRESS; se corrige exigiendo cobertura urbana completa. Lección: al medir
SUHI nocturno con un sensor de **paso esporádico** (ECOSTRESS), usar solo escenas que
cubran el núcleo urbano, normalizar por noche, y separar el agua. Productos:
`ECOSTRESS_night_product_70m.tif` (+ `_coverage`, `_product.json`) y
`modis_suhi_horas_<año>.json`. Día: E7/E4 downscaling (Landsat valida, §8).

### 9.3 In-situ (T aire nocturna) — referencia complementaria (datos locales 2025)
`run_validacion_insitu.py`. Sensores locales en
`Data\Data_sensores_ambientales\...` (IIAP; prueba SENAMHI-CIRNA): CSV diarios con
`Temp (°C)` + `Fecha,Hora` (7 variables: CO2, humedad, presión, PM2.5/10, ruido,
viento). Se promedia la T aire en horas nocturnas y se compara con la LST del píxel
de la estación. **Caveats** (obligatorio reportarlos): es **T_aire ≠ LST** (de
noche el acoplamiento es *mejor* que de día → se usa como consistencia, no error
absoluto); los CSV son de **ago–sep 2025** → requieren productos LST de **2025**
(generar E4/E7 2025); y el CSV **no trae coordenadas** → aportar `--lon --lat` de la
estación. Sirve como chequeo independiente del signo/orden de magnitud.

**Resumen replicable:**

| Vía | Script | Resolución | ¿Corre ya? | Falta |
|---|---|---|---|---|
| VIIRS (E1) | `suhi_gee/viirs.py` | 1 km | ✅ GEE | — |
| ECOSTRESS | `run_ecostress_lpdaac.py` | 70 m | ✅ (con creds) | — |
| In-situ | `run_validacion_insitu.py` | punto | ⚠️ | coords estación + LST 2025 |

---

## 10. TRAZABILIDAD — inventario de escenas por satélite (REQUISITO)

> **REQUISITO:** todo producto debe poder rastrearse a las **escenas que lo componen**:
> de qué **día**, **hora** (paso), **satélite** y con qué **calidad** (fracción del AOI
> con dato válido tras QC = proxy inverso de nubosidad), y si la escena se **usó o se
> excluyó y por qué**. Se genera un inventario CSV por fuente.

| Fuente | Inventario | Contenido |
|---|---|---|
| Landsat | `inventario_escenas.csv` (pipeline) | escena, fecha, hora, path/row, nube |
| **MODIS** | `modis_scene_inventory.csv` (+ `_resumen`) | por imagen-día: fecha, satélite (Terra/Aqua), hora paso día/noche, px válidos y fracción AOI día/noche |
| **ECOSTRESS** | `ECOSTRESS_night_inventory.csv` | por noche: fecha, hora local, px claros, mediana, cobertura urbana, SUHI, estado (usada/parcial/excluida) + motivo |
| **ASTER** | `ASTER_night_inventory.csv` | ídem por noche (2000–2025) |

Scripts: `run_modis_inventory.py`, y los inventarios de ECOSTRESS/ASTER salen de sus
`run_*_producto_noche.py`. Hallazgo de calidad (MODIS Iquitos): la cobertura media por
imagen es **día ~19 %, noche ~2 %** (Amazonía muy nubosa) → el compuesto anual acumula
las pocas observaciones claras de cada píxel; por eso se reporta `count`/píxel y años de
muestreo escaso se marcan de baja confianza.

## 11. LST nocturna fina HISTÓRICA — ASTER AST_08 (2000–2025)

`run_aster_lpdaac.py` (bajador) + `run_aster_producto_noche.py` (producto). ASTER
AST_08 (Terra/SGLI-no, **90 m**, paso ~22:30 local) es el **único** registro térmico
fino nocturno que llega a **2000** (ECOSTRESS solo 2018+). GeoTIFF `_SKT.tif`
(DN×0.1 K). On-demand → **223 noches** sobre Iquitos en 25 años, pero **solo ~16 usables**
(resto excluidas por nube: ver inventario). **SUHI nocturno ASTER (cobertura completa):
mediana +0.43 °C (69 % positivas)** — consistente con ECOSTRESS (+0.36–0.46) y MODIS
(+0.73). Mismo esquema robusto (anomalía + cobertura urbana completa + filtro de mediana).
Producto: `ASTER_night_product_90m.tif` (+ coverage, json, inventory).

**⚠️ Enmascarado de nubes ASTER (obligatorio; con criterio publicable):** el AST_08 SKT
NO viene libre de nubes; sin filtro, nubes finas frías (~11 °C sobre bosque de noche)
contaminan la referencia de bosque e **inflan el SUHI** (SUHI 2020 sin filtro +1.79 °C,
bosque p05 11 °C). Dos modos (`--cloud-mode`):
- **`qa0`** — solo QA=0 (mejor calidad ASTER). Muy limpio pero **agresivo: deja ~22–40 %
  del AOI**. SUHI 2020 +0.52, climatológico +0.44.
- **`fisico`** (RECOMENDADO, publicable) — **piso LST nocturno de 18 °C + descarte de QA
  claramente malo** ({48,192}). *Justificación*: la LST nocturna despejada del bosque
  amazónico de tierra baja está acotada por abajo (~18–19 °C) por la **inercia térmica del
  dosel** y la **alta humedad** (punto de rocío ~22–23 °C) que limita el enfriamiento
  radiativo; píxeles <18 °C de noche = nube. Mantiene **~53–98 % de cobertura** (vs 22–40 %
  de qa0) con referencia de bosque casi igual de limpia (p05 21 °C). Verificado sobre 6
  noches: bosque p05 21.1 °C (vs 13.7 sin filtro, 22.2 con qa0). **Producto climatológico:
  SUHI mediana +0.43–0.45 °C (16 noches, 98 % cobertura)** = consistente con ECOSTRESS
  (+0.46) y MODIS. *(El SUHI 2020 de 1 noche da +0.89: snapshot con algo de nube fina
  residual; el estadístico robusto es el climatológico.)* Regla general: térmico nocturno
  de paso esporádico → SIEMPRE máscara de nube (física justificada + QA).

**Órbita fija vs precesante (por qué ASTER muestra mejor el contraste ciudad-bosque):**
ASTER (sol-síncrona, paso fijo ~22:30) toma todas sus noches a la MISMA fase de
enfriamiento → composite coherente → contraste nítido. ECOSTRESS (precesante ISS) toma
escenas de 22h a 4h; para juntar suficientes hay que ampliar la ventana → **mezcla fases
de enfriamiento → lava el contraste**. Verificado: compuesto ECOSTRESS con ventana
coherente (21–24h o 0–3h) da contraste espacial p05–p95 = **5.0–5.2 °C**, vs ventana
amplia 22–5h = **4.0 °C**. Además las ~22:30 (atardecer temprano) tienen SUHI más fuerte
(ciudad aún retiene calor; a las 4h converge). **Recomendación: componer LST nocturna por
HORA COHERENTE** (o preferir un sensor de paso fijo tipo ASTER), no mezclar toda la noche.

## 12. Fuentes de LST evaluadas (y veredicto)

| Fuente | Sensor | Resolución | Período | Noche | Veredicto para SUHI Iquitos |
|---|---|---|---|---|---|
| Landsat 5-9 | NASA | 30 m | 1984+ | no | día fino ✓ (referencia) |
| Sentinel-2/AlphaEarth | ESA/Google | 10 m | 2015/2017+ | no (features) | día fino E7/E4 ✓ |
| **ECOSTRESS** L2T_LSTE | NASA/ISS | 70 m | 2018+ | sí | verdad-terreno noche fina ✓ |
| **ASTER** AST_08 | NASA/METI | 90 m | 2000+ | sí | **noche fina histórica** ✓ |
| MODIS MOD/MYD11A1 | NASA | 1 km | 2000+ | sí | base gruesa día/noche ✓ (serie) |
| VIIRS VNP21A1D/N | NASA | 1 km | 2012+ | sí | grueso independiente ✓ (validación) |
| MODIS **MOD11A2** | NASA | 1 km | 2000+ | sí | = MOD11A1 pero 8-días → **sin ganancia** (idéntico anual) |
| **GCOM-C** L3 LST | JAXA/SGLI | **4.6 km** | 2018+ | sí | **demasiado grueso** ✗ (urbano ~3 px; útil solo ciudades grandes) |
| ECOSTRESS **en GEE** | — | 70 m | — | — | ✗ colección tileada GEE = 0 imgs (usar LP DAAC) |

---

## 13. Escalado a TODAS las ciudades (15 ciudades amazónicas)

Del piloto Iquitos se escala a las **15 ciudades** con AOI: bagua_grande, chachapoyas,
iquitos, jaen, la_merced, moyobamba, nueva_cajamarca, pucallpa, puerto_maldonado, rioja,
satipo, tarapoto, tingo_maria, tocache, yurimaguas. En dos fases, secuenciales por ciudad
(evita el 429 de GEE; reanudable, reutiliza máscaras/años ya hechos):

- **FASE 1 — LST base/grueso** (`run_todas_ciudades.py`): corre el pipeline
  `run_pilot_iquitos.py --ciudad <c>` por ciudad → Landsat 30 m (LST+índices+RGB) + MODIS
  1 km día/noche + máscaras urbano/bosque + SUHI (A/C/D) + UTFVI + reportes. Log por
  ciudad en `_logs_multiciudad/<c>.log`.
- **FASE 2 — LST fino** (`run_todas_ciudades_fino.py`): por ciudad, DÍA (E7/E4 10 m, GEE)
  y NOCHE (ECOSTRESS 70 m 2018+ y ASTER 90 m 2000+, LP DAAC + producto climatológico
  robusto: anomalía + cobertura urbana completa + máscara de nube física). Requiere
  credenciales Earthdata (en `~/.netrc`). Log en `_logs_multiciudad_fino/<c>.log`.

**Subregión climática por ciudad** (`config.CITY_SUBREGION`): define la estación seca que
ancla el `bosque_ref` (NO afecta la LST anual). Asignadas las 15: llanura amazónica
(loreto_ucayali, jun–sep) para Iquitos/Pucallpa/Yurimaguas; **selva alta norte**
(Amazonas/San Martín/Cajamarca, jun–sep) para bagua_grande/chachapoyas/jaen/moyobamba/
nueva_cajamarca/rioja/tarapoto/tocache; **selva alta central** (Huánuco/Junín, jun–oct)
para tingo_maria/la_merced/satipo; **selva sur** (Madre de Dios, may–oct) para
puerto_maldonado. *Nota: si las máscaras de una ciudad se construyeron con la subregión
por defecto, sólo cambian las 3 de selva alta central (añaden octubre) al reconstruir con
`--rebuild-masks`; el resto ya coincide.*
