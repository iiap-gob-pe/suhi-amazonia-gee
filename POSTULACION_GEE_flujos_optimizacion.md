# GEE — Flujos de trabajo, cuellos de botella y optimizaciones ya aplicadas
# Workflows, bottlenecks and optimizations already applied

---

## ESPAÑOL

### Flujo de trabajo actual

Earth Engine ejecuta la cadena completa server-side —filtrado de escenas, enmascarado por
calidad, escalado radiométrico, composición anual, cálculo de índices térmicos— y solo
descargamos los productos ya recortados al área de interés. Orquestamos por ciudad con
scripts en Python (`earthengine-api`), de forma secuencial y reanudable, sobre 15
ciudades × 41 años × 7 sensores térmicos.

### Cuellos de botella y errores concretos

- **`Too many concurrent aggregations` (429).** Agrupar varios años en un mismo `getInfo`
  falla sistemáticamente. Nos obliga a evaluar **año por año y ciudad por ciudad**, en
  serie: una pasada de tres productos sobre las 15 ciudades toma **~3 horas** de reloj,
  casi toda en espera.
- **`User memory limit exceeded`.** Reducir a 10 m sobre el AOI completo agota memoria,
  incluso con `tileScale` alto.
- **`Computation timed out` en `getInfo`.** Nos forzó a **degradar el SUHI nocturno fino
  de 10 m a 100 m** para que la reducción terminara.
- **Límites de `getDownloadURL`.** No admite extensiones grandes: exportar una banda a
  10 m requiere teselado manual y toma **~1 hora**.
- **Cuota de Drive (15 GB).** Inviable para exportaciones masivas; tuvimos que abandonar
  esa vía por completo.

### Impacto en los resultados del proyecto

Estos límites no ralentizan el trabajo: **recortan el alcance científico**. (1) El
producto fino de 10 m existe **solo para años seleccionados**, no para la serie completa,
pese a que recupera **>90 %** de la señal térmica urbana frente a **~53 %** de los
sensores de 1 km. (2) La fase nocturna quedó a 100 m, perdiendo el detalle intraurbano
que la hace útil para decisiones de barrio. (3) Componemos por año calendario en vez de
por mes, lo que impide vincular picos térmicos con olas de calor y brotes
epidemiológicos en tiempo casi real. (4) Cada corrección metodológica obliga a
reprocesar toda la cadena: la última nos costó **una jornada completa de cómputo
encadenado**.

### Optimizaciones ya implementadas

1. **GEE como motor de cómputo, no de descarga.** Procesamos server-side y bajamos solo
   productos recortados al AOI, evitando terabytes de escenas crudas (una escena Landsat
   completa cubre 185×180 km; nuestra ciudad ocupa una fracción).
2. **Enmascarar antes de reducir**, con `tileScale` alto (hasta 16), para sortear el
   límite de memoria en los cálculos a 10 m.
3. **Evaluación serializada con reintento exponencial** (4 intentos, espera creciente)
   frente a los 429, en lugar de paralelizar y fallar.
4. **Teselado automático y mosaicado local** con `rasterio` para las descargas grandes,
   evitando Drive y su cuota.
5. **Reducción de escala donde no afecta al estadístico:** el bosque de referencia se
   computa a 30 m en vez de 10 m —es una referencia zonal amplia—, lo que aligera ~9× el
   compuesto multianual sin cambiar el resultado.
6. **Máscaras fijas calculadas una sola vez** para todo el periodo y reutilizadas en los
   41 años, en lugar de recalcularlas por año.
7. **Compuestos anuales en lugar de diarios**, reduciendo dos órdenes de magnitud el
   número de observaciones a reducir.
8. **Chequeo previo de viabilidad:** antes de iterar 26 años verificamos que las máscaras
   tengan soporte suficiente en la grilla del sensor; si no lo tienen, se declara y no se
   gasta cómputo.
9. **Recomputación local desde los rásters ya descargados** para todo lo que no requiere
   la nube: las series anuales de SUHI se recalculan en disco, sin volver a GEE.
10. **Ensamblado en vez de recálculo** de las series derivadas, eliminando un tercer
    camino de cómputo redundante.
11. **Orquestadores reanudables e idempotentes:** si una corrida falla, se retoma sin
    repetir lo ya hecho.
12. **Descarte de una vía costosa por evidencia:** evaluamos el *downscaling* de MODIS y
    demostramos que no mejora el resultado en núcleos urbanos pequeños, evitando la
    descarga masiva de MODIS diario.

### Necesidad de ampliar el estudio a centros poblados menores

El universo actual se limita a ciudades de **≥20 000 habitantes**, que son solo 15. Pero
la Amazonía peruana concentra **cientos de centros poblados menores** —entre 2 000 y
20 000 habitantes— que son justamente donde la expansión urbana es más rápida, la
planificación más débil y la evidencia térmica **inexistente**. Ampliar el análisis a
esos pueblos multiplica en un orden de magnitud el número de áreas de interés y el
cómputo asociado; es exactamente la barrera que la capacidad actual nos impide cruzar, y
donde el impacto en política pública sería mayor, porque hoy no aparecen en ningún mapa
de calor urbano.

---

## ENGLISH

### Current workflow

Earth Engine runs the full chain server-side —scene filtering, quality masking,
radiometric scaling, annual compositing, thermal index computation— and we download only
the products already clipped to the area of interest. We orchestrate city by city with
Python (`earthengine-api`), sequentially and resumably, across 15 cities × 41 years ×
7 thermal sensors.

### Bottlenecks and specific errors

- **`Too many concurrent aggregations` (429).** Batching several years into one `getInfo`
  fails consistently, forcing **year-by-year, city-by-city serial evaluation**: a single
  three-product pass over 15 cities takes **~3 hours**, most of it waiting.
- **`User memory limit exceeded`.** Reducing at 10 m over the full AOI exhausts memory
  even with high `tileScale`.
- **`Computation timed out` on `getInfo`.** This forced us to **downgrade the fine
  nighttime SUHI from 10 m to 100 m** so the reduction would complete.
- **`getDownloadURL` size limits.** Exporting a single 10 m band requires manual tiling
  and takes **~1 hour**.
- **Drive quota (15 GB).** Unworkable for bulk exports; we abandoned that route entirely.

### Impact on project outcomes

These limits do not merely slow us down — they **cap the science**. (1) The fine 10 m
product exists **only for selected years**, not the full series, even though it recovers
**>90 %** of the urban thermal signal versus **~53 %** for 1 km sensors. (2) The
nighttime phase was degraded to 100 m, losing the intra-urban detail that makes it
actionable at neighborhood scale. (3) We composite annually rather than monthly, which
prevents linking thermal peaks to heat waves and disease outbreaks in near-real time.
(4) Every methodological correction requires reprocessing the whole chain — the last one
cost **a full day of chained computation**.

### Optimizations already implemented

1. **GEE as a compute engine, not a download service:** all processing server-side, only
   AOI-clipped products downloaded, avoiding terabytes of raw scenes.
2. **Mask before reducing**, with high `tileScale` (up to 16), to work around memory
   limits at 10 m.
3. **Serialized evaluation with exponential backoff** (4 retries) against 429s, instead
   of parallelizing and failing.
4. **Automatic tiling and local mosaicking** with `rasterio` for large downloads,
   bypassing Drive and its quota.
5. **Scale reduction where it does not affect the statistic:** the reference forest is
   computed at 30 m instead of 10 m — it is a broad zonal reference — making the
   multi-year composite ~9× lighter with no change in result.
6. **Period-fixed masks computed once** and reused across all 41 years.
7. **Annual instead of daily composites**, cutting the number of reduced observations by
   two orders of magnitude.
8. **Pre-flight feasibility check:** before looping 26 years we verify the masks have
   sufficient support on the sensor grid; if not, we declare it and spend no compute.
9. **Local recomputation from already-downloaded rasters** for everything that does not
   require the cloud: annual SUHI series are recalculated on disk, without returning to
   GEE.
10. **Assembly instead of recomputation** for derived series, removing a redundant third
    computation path.
11. **Resumable, idempotent orchestrators:** a failed run resumes without repeating
    completed work.
12. **Evidence-based rejection of an expensive route:** we evaluated MODIS downscaling
    and demonstrated it does not improve results for small urban cores, avoiding a bulk
    download of daily MODIS.

### Need to extend the study to smaller settlements

Our current universe is limited to cities of **≥20,000 inhabitants** — only 15. Yet the
Peruvian Amazon contains **hundreds of smaller settlements** (2,000–20,000 inhabitants)
where urban expansion is fastest, planning capacity weakest, and thermal evidence
**nonexistent**. Extending the analysis to these towns multiplies the number of areas of
interest and the associated computation by an order of magnitude. That is precisely the
barrier our current capacity prevents us from crossing, and where the public-policy
impact would be greatest — because today they appear on no urban heat map at all.
