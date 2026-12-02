# Bitácora de análisis y hallazgos — LST fina día/noche (SUHI Iquitos)

Registro consolidado de **todos los análisis realizados, resultados y decisiones** del
subproyecto LST fina. Complementa la metodología formal
(`METODOLOGIA_LST_FINA_multiestrategia.md`); aquí va el hilo de análisis, los hallazgos
y el índice de productos/scripts/figuras. Ciudad piloto: **Iquitos**. Actualizado
2026-07-13.

---

## 0. Resumen de una línea

- **DÍA**: el downscaling fino funciona muy bien → **E7 (S2+ambiental) recupera 101 %**
  del SUHI Landsat (+7 °C). **NOCHE**: la isla es débil (~+0.4–0.8 °C) pero **real y
  consistente** entre MODIS/VIIRS/ECOSTRESS/ASTER; el downscaling nocturno NO tiene skill
  fino → se usa **medición directa ECOSTRESS/ASTER**.

---

## 1. Benchmark de métodos — SUHI DÍA (Iquitos 2020)

Referencia Landsat 30 m = **+6.94 °C**. `run_benchmark_metodos.py`.

| Método | SUHI día | Recupera | RMSE/R² |
|---|---|---|---|
| **E7 — Sentinel-2 + ambiental** (10 m) | +7.03 °C | **101 %** | 2.11 / 0.49 |
| **E4 — AlphaEarth embeddings** (10 m) | +6.28 °C | 91 % | 2.25 / 0.46 |
| MODIS 1 km nativo | +4.68 °C | 68 % | — |
| E3 — downscaling ML clásico (100 m) | +2.95 °C | 43 % | — |

**Hallazgo**: E3 (downscaling clásico) recupera *menos* que MODIS sin descalar → la
regresión biofísica **diluye el núcleo urbano**. La vía correcta es aprender de imágenes
finas nativas (E4/E7). E7 además es interpretable (domina `s2_blue`).

---

## 2. Reconciliación día/noche multi-sensor

`run_modis_horas.py` (MODIS por overpass, agua separada):

| Fuente / hora | Día | Noche |
|---|---|---|
| MODIS Terra (10:30 / 22:30) | +4.48 | +0.73 |
| MODIS Aqua (13:30 / 01:30) | +4.47 | +0.74 |
| ECOSTRESS 70 m (cobertura completa) | — | +0.36–0.46 |
| ASTER 90 m (cobertura completa) | — | +0.43 (mediana) |

**Hallazgos**:
- **La hora NO explica** las diferencias dentro de MODIS (Terra 22:30 ≈ Aqua 01:30).
- **El agua VOLTEA**: de día es la más fría (−1.1 °C vs bosque), de noche la más cálida
  (+0.4 °C, inercia térmica) → **separar el agua** siempre.

---

## 3. Validación nocturna — el arco de correcciones (importante)

La pregunta "¿cómo mejorar la referencia noche?" llevó a un hilo de correcciones, cada
una motivada por una observación crítica:

1. **Problema inicial**: validar la noche solo contra MODIS es *circular* (se descala
   MODIS y se valida vs MODIS) y grueso.
2. **VIIRS** (independiente, 1 km): corrobora el SUHI noche (+0.67 vs MODIS +0.77) →
   rompe la circularidad.
3. **ECOSTRESS** (70 m, verdad-terreno fina): al validar surgieron DOS artefactos:
   - **Contaminación por nube fina** (escenas "claras" con mediana anómala) inflaba el
     compuesto → fix: **mediana robusta + filtro de escena** (`--scene-med-range`).
   - **Cobertura parcial** (escenas que solo captan un *sliver* del urbano) daba SUHI
     no representativo → fix: **exigir cobertura urbana completa** (`--min-urban-cov`).
   - Tras los fixes: SUHI noche **+0.46 °C** (consistente con MODIS).
4. **E8 — inercia térmica**: entrenar contra ECOSTRESS con features de inercia (LST
   diurna, agua, elevación) triplica la correlación (0.055→0.15) pero el R² espacial
   sigue negativo → **la señal nocturna fina es intrínsecamente débil** (techo por señal,
   no por método). ⇒ para noche fina, **medición directa**, no downscaling.

**Regla aprendida**: al componer térmico multi-fecha → **normalizar por noche** (quita
el nivel absoluto) **y exigir cobertura urbana completa**; validación siempre con sensor
**independiente**.

---

## 4. SUHI + UTFVI sobre la LST fina (día y noche)

`run_suhi_utfvi_fino.py`, figura `fig_utfvi_fino.png`. **Requisito: día Y noche.**

| Producto | Res | SUHI | UTFVI "El peor" |
|---|---|---|---|
| Día E7 | 10 m | +6.77 °C | 2.3 % (núcleo urbano) |
| Día E4 | 10 m | +5.94 °C | 2.0 % |
| Noche ASTER 2020 (1 noche, 2020-12-16 22:30) | 90 m | **+0.52 °C** | 0.1 % |
| Noche ECOSTRESS (climatológico) | 70 m | +0.46 °C | 0 % |
| Noche ASTER (climatológico) | 90 m | +0.49 °C | 0 % |

**Hallazgo visual**: de día el UTFVI marca el **núcleo urbano** en rojo; de noche **se
invierte** — los **ríos** aparecen como estrés (agua cálida) y la ciudad queda fría.
⇒ el UTFVI nocturno exige separar el agua.

**⚠️ Corrección — enmascarado de nubes ASTER (crítico):** la primera versión daba SUHI
2020 **+1.79 °C** y 26 % de estrés, pero era **artefacto de nubes**: el procesador NO
aplicaba el QA → nubes finas frías (~11 °C sobre bosque) contaminaban la **referencia de
bosque** (p05 11 °C) e **inflaban el SUHI**. Filtro elegido (publicable, `--cloud-mode
fisico`): **piso LST nocturno 18 °C + descarte de QA malo {48,192}**, justificado por la
climatología nocturna del bosque amazónico (inercia térmica del dosel + humedad, punto de
rocío ~22–23 °C → LST despejada ≥ ~18 °C; <18 = nube). Balance cobertura/limpieza (6
noches): sin filtro p05 13.7 °C / 68 % cobertura; **fisico p05 21.1 °C / 53 %**; qa0 p05
22.2 °C / 40 %. **Producto climatológico: SUHI mediana +0.43–0.45 °C, 16 noches, 98 %
cobertura** = consistente con ECOSTRESS (+0.46)/MODIS. **Lección: térmico nocturno de paso
esporádico → SIEMPRE máscara de nube; las nubes frías inflan el SUHI vía la referencia de
bosque. Un umbral físico justificado por bioma preserva más datos que "solo QA=0".**

**Serie MODIS SUHI+UTFVI día/noche 2000–2025** (`run_modis_suhi_utfvi_series.py`,
`fig_modis_series_suhi.png`): SUHI día 3.7→4.7 °C (**tendencia +0.27 °C/década**), noche
~0.9 °C. UTFVI a 1 km casi no marca estrés (núcleo diluido) → confirma la necesidad de
resolución fina.

---

## 5. Reportes históricos con MODIS día/noche

`analisis_historico.py` (sección "2c. Ciclo día/noche — MODIS 1 km") integrada en los
**tres** reportes: `reporte_historico.html`, `_mapbiomas.html`, `_dw.html` (+ `.md`).
Antes eran solo Landsat diurno; ahora incluyen la fase nocturna.

---

## 6. Fuentes de LST evaluadas (verificadas en GEE / LP DAAC)

| Fuente | Sensor | Resolución | Período | Veredicto |
|---|---|---|---|---|
| Landsat 5-9 | NASA | 30 m | 1984+ | día fino ✓ (referencia) |
| S2 / AlphaEarth | ESA/Google | 10 m | 2015/2017+ | día fino E7/E4 ✓ |
| ECOSTRESS L2T_LSTE | NASA/ISS | 70 m | 2018+ | noche fina ✓ |
| ASTER AST_08 | NASA/METI | 90 m | 2000+ | **noche fina histórica** ✓ |
| MODIS MOD/MYD11A1 | NASA | 1 km | 2000+ | base gruesa día/noche ✓ |
| VIIRS VNP21A1D/N | NASA | 1 km | 2012+ | grueso independiente ✓ |
| MODIS MOD11A2 | NASA | 1 km | 2000+ | = MOD11A1 8-días → sin ganancia |
| GCOM-C L3 LST | JAXA | 4.6 km | 2018+ | **demasiado grueso** ✗ |

---

## 7. ASTER vs ECOSTRESS — la órbita condiciona el contraste nocturno

Observación del usuario: en ASTER se ve **mejor el contraste ciudad-bosque** que en
ECOSTRESS (pese a que ECOSTRESS 70 m es más fino que ASTER 90 m). Causa = **la órbita**:

| | ASTER | ECOSTRESS |
|---|---|---|
| Órbita | **sol-síncrona, paso fijo ~22:30** | **precesante (ISS)** |
| Horas de escenas usadas | todas 21–22h | dispersas 22h, 23h, 0h, 4h |

**Prueba (compuesto ECOSTRESS por ventana horaria):**

| Ventana | Noches | SUHI | **Contraste (p05–p95)** |
|---|---|---|---|
| 21–24h (coherente, tipo ASTER) | 2 | +0.15 | **5.2 °C** |
| 0–3h profunda (coherente) | 1 | +0.66 | 5.0 °C |
| 22–5h amplia (mezcla horas) | 4 | +0.46 | **4.0 °C** |

**Hallazgo**: las ventanas **coherentes** (una sola fase de enfriamiento) dan más
contraste espacial (5.0–5.2 °C) que la ventana **amplia** que mezcla horas (4.0 °C) →
**mezclar fases de enfriamiento lava el contraste**. ASTER, con paso fijo ~22:30,
compone coherentemente y además acumula 16 noches claras (25 años) → contraste nítido;
ECOSTRESS (precesante, 2018+) debe ampliar la ventana para juntar escenas → mezcla horas
→ contraste más lavado. Las **~22:30** (atardecer temprano) tienen además SUHI más fuerte
(la ciudad aún retiene calor; a las 4h converge con el bosque). **Recomendación**: para
producto nocturno, componer por **hora coherente** (o por sensor de paso fijo como ASTER),
no mezclar toda la noche.

---

## 8. Trazabilidad — inventarios de escenas por satélite

Cada producto rastreable a sus escenas (fecha, hora, satélite, calidad, usada/excluida).

| Fuente | Inventario | Escenas |
|---|---|---|
| MODIS | `modis_scene_inventory.csv` (+ resumen) | 17.929 (26 años) |
| ECOSTRESS | `ECOSTRESS_night_inventory.csv` | 103 noches (4 usadas) |
| ASTER | `ASTER_night_inventory.csv` | 223 noches (16 usables) |
| Landsat | `inventario_escenas.csv` | (pipeline) |

Calidad MODIS Iquitos: cobertura media por imagen **día ~19 %, noche ~2 %** (nubosidad
amazónica).

---

## 9. Índice de productos, scripts y figuras

**Scripts** (repo): `run_benchmark_metodos.py`, `run_e4_lst_fina.py`, `run_e7_export.py`,
`run_modis_horas.py`, `run_modis_suhi_utfvi_series.py`, `run_suhi_utfvi_fino.py`,
`run_ecostress_lpdaac.py`, `run_ecostress_validar.py`, `run_ecostress_producto_noche.py`,
`run_aster_lpdaac.py`, `run_aster_producto_noche.py`, `run_e8_inercia_termica.py`,
`run_modis_inventory.py`, `run_validacion_insitu.py`; módulos `suhi_gee/lst_fina.py`,
`suhi_gee/viirs.py`. Figuras: `fig_resumen_lst_fina.py`, `fig_utfvi_fino.py`,
`fig_modis_series_suhi.py`.

**Productos** (`<OUTPUT>/iquitos/lst_fina/`): `LST_day_10m_2020.tif`,
`E7_LST_day_10m_2020.tif`, `LST_night_10m_2020.tif`, `E7_LST_night_10m_2020.tif`,
`ECOSTRESS_night_product_70m.tif`, `ASTER_night_product_90m.tif`, `SUHI_anom_*.tif`,
`UTFVI_*.tif`; tablas `benchmark_metodos_2020.csv`, `modis_suhi_horas_2020.json`,
`modis_suhi_utfvi_series.csv`, `suhi_utfvi_fino.json`; inventarios (§8); figuras
`fig_resumen_suhi.png`, `fig_utfvi_fino.png`, `fig_modis_series_suhi.png`.

**Memorias** (recall): `lst-fina-subproyecto`, `gee-run-environment`.

---

## 10. APUNTE — SUHI diurno de las 15 ciudades (Fase 1, LST base Landsat, 2016–2025)

Fase 1 completa (14/14 ciudades OK + Iquitos). SUHI A (mediana urbano−bosque, método
expansión), media de años publicables. CSV: `resumen_SUHI_multiciudad.csv`.

| Ciudad | SUHI_A medio | Subregión | n años pub. |
|---|---|---|---|
| **pucallpa** | **+7.75 °C** | llanura | 10 |
| yurimaguas | +7.07 | llanura | 10 |
| puerto_maldonado | +6.92 | selva sur | 10 |
| iquitos | +6.73 | llanura | 32 |
| jaen | +6.70 | selva alta N | 8 |
| bagua_grande | +6.23 | selva alta N | 7 |
| la_merced | +4.95 | selva alta C | 3 |
| rioja | +4.84 | selva alta N | 7 |
| tarapoto | +4.76 | selva alta N | 9 |
| moyobamba | +4.64 | selva alta N | 7 |
| satipo | +4.43 | selva alta C | 8 |
| nueva_cajamarca | +4.43 | selva alta N | 7 |
| tocache | +4.35 | selva alta N | 9 |
| **tingo_maria** | **+3.59 °C** | selva alta C | 9 |
| chachapoyas | (0 pub.) | selva alta N | 0 |

**Hallazgo (patrón geográfico):** las **ciudades de llanura amazónica** (pucallpa,
yurimaguas, iquitos) + puerto_maldonado + jaén tienen **SUHI fuerte (+6.7 a +7.8 °C)**
—terreno plano, bosque denso alrededor, máximo contraste—, mientras las de **selva alta**
(tingo_maria, tocache, satipo…) tienen **SUHI más débil (+3.6 a +5.0 °C)** —valles,
heterogeneidad topográfica, bosque de referencia más fresco (ref ~28–29 °C vs ~32 °C en
llanura)—. **Nota de calidad:** **chachapoyas** (ciudad de altura ~2300 m, muy nubosa)
quedó con **0 años publicables** en 2016–2025 → requiere tratamiento especial (relajar
umbrales de cobertura o usar más años/estación seca). CSV en `<OUTPUT>/resumen_SUHI_multiciudad.csv`.

---

## 11. FASE 2 — LST fino multi-ciudad (día E7 + noche ECOSTRESS/ASTER)

Corrida `run_todas_ciudades_fino.py` sobre las 15 ciudades: por ciudad, noche
(ECOSTRESS 70 m + ASTER 90 m, compuesto climatológico robusto) y día E7 (10 m,
`--day-only`) para 2016–2025. Estado final:

- **14 ciudades OK.** El día E7 sale para los años con cobertura Sentinel-2
  (mínimo 2019–2025; algunas alcanzan 2016–2018 según disponibilidad S2). Los años
  tempranos sin S2 fallan rápido y sin efecto (`Image.multiply … Got 0 and 1`) — es
  la era pre-S2, no un error del pipeline.
- **yurimaguas**: noche completa; el pase de día se reanudó aparte (2016–2025).

**Ciudades limitadas por datos en la NOCHE fina (dejadas SIN producto, a propósito):**

| Ciudad | ECOSTRESS | ASTER | Motivo |
|---|---|---|---|
| **chachapoyas** | sin producto (175 noches → 0 usables) | sin producto (84 noches → 0 de cobertura completa) | altura ~2300 m, hipernubosa; ninguna noche despejada supera el umbral de cobertura urbana |
| **la_merced** | sin producto (190 noches → 0 usables) | ✓ producto OK | ECOSTRESS no junta noche despejada con cobertura urbana completa |

En estos casos **no se fuerza** un producto débil: los scripts escriben un JSON
`*_night_product.json` con `suhi_night_C: null` y `motivo: "sin noches de cobertura
completa (nubosidad)"` y **no** generan GeoTIFF. Consistente con §10 (chachapoyas =
0 años publicables de día). Si se quisiera recuperar, la vía sería relajar
`--min-urban-cov` / usar estación seca, asumiendo mayor incertidumbre.

**Bug corregido (robustez):** cuando 0 noches son usables, los productores de noche
podían caer con `FileNotFoundError` al escribir el inventario (la carpeta `lst_fina`
aún no existía si la noche corría antes que el día). Fix: `os.makedirs(outdir,
exist_ok=True)` al inicio de ambos scripts + rama de salida limpia "sin producto".
Además se homogeneizó el JSON de ASTER para que, sin producto, incluya
`suhi_night_C: null` + `motivo` igual que ECOSTRESS.
