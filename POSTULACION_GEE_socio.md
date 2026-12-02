# Google Earth Engine — application answers / respuestas

## ESPAÑOL

### 1. ¿Cómo utilizas Earth Engine para mitigar el impacto ambiental y climático?

Usamos Earth Engine como **motor de cómputo en la nube** para medir la **isla de calor
urbana superficial en las ciudades amazónicas del Perú**, un vacío de la literatura
climática: la evidencia previa para la Amazonía peruana se limitaba a un estudio con
píxeles de 5,5 km.

**Alcance:** 15 ciudades · **15 295 km²** · **41 años (1985–2025)** · ~1,5 millones de
habitantes · **5 664 escenas Landsat** y ~18 000 observaciones MODIS por ciudad ·
**7 sensores térmicos** (Landsat 5/7/8/9, MODIS, VIIRS, ECOSTRESS, ASTER) · 53 000 ha de
superficie impermeable y 398 000 ha de bosque de referencia cartografiadas.

**Resultados:** la isla de calor diurna alcanza **+1,4 a +8,7 °C** (mediana +5,6 °C), en
el extremo alto del rango global; la nocturna (+0,3 a +0,6 °C) está confirmada por cuatro
sensores independientes. El fenómeno **crece +0,27 °C por década** y su motor es la
**expansión de superficie impermeable, no el clima**: el ENSO calienta el bosque de
referencia (+1,2 °C en El Niño) pero no el contraste urbano–bosque. El calentamiento es,
por tanto, atribuible a decisiones de uso del suelo y gestionable.

**Mitigación:** clasificamos el estrés térmico a 30 m dentro de la mancha impermeable,
lo que identifica los barrios críticos y convierte el diagnóstico en intervenciones
priorizadas (arborización, sombreado, pavimentos fríos). Al ser una serie
georreferenciada y trazable, se cruza con **salud** —la temperatura gobierna el ciclo del
*Aedes aegypti* y son ciudades con **dengue** endémico, siendo Iquitos uno de los sitios
de estudio más documentados del mundo—, además de mortalidad por calor, consumo
energético, valor del suelo y acceso a áreas verdes. El bosque circundante queda
cuantificado como infraestructura de enfriamiento.

### 2. ¿Qué se posibilita con mayor capacidad de procesamiento?

**Límites actuales:** una pasada sobre las 15 ciudades toma ~3 horas y debe correr en
serie (el paralelismo agota las cuotas de agregación); el cálculo a 10 m excede memoria
y tiempo, obligándonos a degradar productos de 10 a 100 m; exportar una banda a 10 m
toma ~1 hora, así que el producto fino existe solo para años seleccionados.

**Con mayor capacidad:** (1) escalar de 15 a ~40 ciudades peruanas y luego a la **cuenca
panamazónica**; (2) generar la **serie completa a 10 m** —recupera **>90 %** de la señal
térmica urbana frente a **~53 %** de los sensores de 1 km, que diluyen estos núcleos
urbanos pequeños—; (3) bajar a **compuestos mensuales** para alerta temprana ante olas de
calor, sequías y brotes epidemiológicos; (4) construir un **índice de vulnerabilidad al
calor** cruzando temperatura con población y salud; (5) **automatizar la actualización
anual**, hoy una jornada completa de cómputo.

---

## ENGLISH

### 1. How do you use Earth Engine to mitigate environmental and climate impact?

We use Earth Engine as a **cloud processing engine** to measure the **surface urban heat
island (SUHI) in the Amazonian cities of Peru**, a documented gap in climate literature:
prior peer-reviewed evidence for the Peruvian Amazon was limited to a single study using
5.5 km pixels.

**Scope:** 15 cities · **15,295 km²** · **41 years (1985–2025)** · ~1.5 million people ·
**5,664 Landsat scenes** and ~18,000 MODIS observations per city · **7 thermal sensors**
(Landsat 5/7/8/9, MODIS, VIIRS, ECOSTRESS, ASTER) · 53,000 ha of impervious surface and
398,000 ha of reference forest mapped.

**Results:** daytime SUHI reaches **+1.4 to +8.7 °C** (median +5.6 °C), at the high end
of the global range; the nighttime signal (+0.3 to +0.6 °C) is confirmed by four
independent sensors. The effect is **growing at +0.27 °C per decade**, and its driver is
**impervious-surface expansion, not climate variability**: ENSO warms the reference
forest (+1.2 °C in El Niño years) but not the urban–forest contrast. The warming we
measure is therefore attributable to land-use decisions, and is actionable.

**Mitigation:** we classify thermal stress at 30 m within the impervious footprint,
identifying critical neighborhoods and turning the diagnosis into prioritized
interventions (tree planting, shading, cool pavements). Being a georeferenced, traceable
time series, it can be correlated with **public health** —temperature governs the *Aedes
aegypti* life cycle and these are cities with endemic **dengue**, Iquitos being one of
the most studied dengue transmission sites worldwide— as well as heat mortality, energy
demand, land value and green-space inequality. The surrounding forest is quantified as
cooling infrastructure.

### 2. What does increased processing capacity enable?

**Current limits:** one pass over the 15 cities takes ~3 hours and must run serially
(parallelism exhausts concurrent-aggregation quotas); 10 m computation exceeds memory and
time limits, forcing us to downgrade products from 10 m to 100 m; exporting a single 10 m
band takes ~1 hour, so the fine product exists only for selected years.

**With more capacity:** (1) scale from 15 to ~40 Peruvian cities and then to the
**pan-Amazon basin**; (2) produce the **full 10 m series** — it recovers **>90 %** of the
urban thermal signal versus **~53 %** for 1 km sensors, which dilute these small urban
cores; (3) move to **monthly composites** for early warning of heat waves, droughts and
disease outbreaks; (4) build an operational **heat vulnerability index** combining
temperature with population and health data; (5) **automate annual updates**, currently a
full day of chained computation.
