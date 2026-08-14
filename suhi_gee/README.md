# `suhi_gee` — module reference

Server-side Earth Engine modules that compute the **surface urban heat island (SUHI)**
and **urban thermal stress (UTFVI)**, day and night, plus the tiled download of the
resulting products.

Every module here builds and evaluates `ee` objects: the computation happens in the
cloud, and only AOI-clipped products are downloaded. Local post-processing of already
downloaded rasters lives outside this repository.

---

## Satellite sources

### `landsat.py` — Landsat 5/7/8/9, Collection 2 Level 2 (30 m, day)

Single chain for the four missions, with `QA_PIXEL` bits parameterized per sensor
(dilated cloud, cloud and shadow in all missions; cirrus only in L8/9, where the bit is
applicable). Thermal uncertainty filter `ST_QA·0.01 < 5 K`, scaling to Celsius, spectral
indices with per-mission band equivalence, and annual compositing.

| Function | Returns |
|---|---|
| `collection(aoi, year, sensors)` | filtered `ee.ImageCollection` (spatial intersection, date, `CLOUD_COVER < 40`) |
| `annual_composite(col, aoi)` | median + p90 + `count`, indices, RGB and false colour |
| `scene_inventory(aoi, year, sensors)` | per-scene traceability: id, sensor, date, UTC time, WRS-2 path/row, cloud cover |

### `modis.py` — MODIS Terra/Aqua MOD/MYD11A1 (1 km, day and night)

`annual_daynight(aoi, year)` returns the annual day and night composites plus the diurnal
thermal amplitude. Night QC is deliberately relaxed (mandatory QA ≤ 01 instead of == 00):
requiring "good quality" discards the entire night band over the cloudy Amazon. The AOI is
buffered to 20 km, since at 1 km a 10 km ring yields too few reference pixels.

### `viirs.py` — VIIRS VNP21A1D / VNP21A1N (1 km, day and night)

Independent second witness to MODIS: a different platform (Suomi-NPP) with its own LST
algorithm, which breaks the circularity of validating MODIS against MODIS.
`annual_day` / `annual_night` return the annual composites; `validate_fine_vs_viirs`
compares a fine LST field against VIIRS aggregated to 1 km.

### `sentinel.py` — Sentinel-2 SR (10 m, optical)

`annual_composite(aoi, year)`: median composite with combined cloud masking
(QA60 + SCL + s2cloudless). No thermal band; used for visual validation of the masks and
as a predictor for the fine LST strategies.

### `dynamicworld.py` — land cover and mask delimitation (10 m, 2016–)

Rebuilds the mask hierarchy directly in Earth Engine.

| Function | Purpose |
|---|---|
| `dw_composite(aoi, year)` | annual median of the 9 class probabilities + `label_median` by argmax |
| `dw_dryseason_probs(aoi, years, months)` | multi-year dry-season composite, where classification is cleanest |
| `urbano_t_mask(aoi, year)` | annual urban mask (`built > 0.3`, calibrated for Amazonian peri-urban fabric) |
| `forest_ref_candidate(probs, aoi, urb_elev_m, dry_valley=False)` | stable natural reference, with water/crop/bare/built exclusions, elevation band and slope limit |
| `build_fixed_masks(aoi, y0, y1, dry_months, city=None)` | period-fixed `urbano_max` and `bosque_ref`, computed once and reused across the whole series |
| `city_ref_elev`, `urban_median_elev` | median elevation of the AOI and of the urban core, used to set altitude-dependent thresholds |

`dry_valley=True` switches the natural reference to native woody vegetation
(`trees + shrub_and_scrub`) for seasonally dry inter-Andean valleys, where requiring
`TREES > 0.7` empties the reference because the forest is deciduous and open-canopy.

### `mapbiomas.py` — historical masks (30 m, 1985–2015)

Dynamic World only exists from 2015-06-27, so the historical L5/L7 period derives its
annual urban mask and land-cover label from MapBiomas Perú C3 (class 24 = urban
infrastructure, class 3 = terra firme forest). `mb_label`, `urbano_t_mask`, `forest_mask`,
`available(year)`.

---

## Computation and quality control

### `suhi.py` — SUHI and UTFVI

```
SUHI_expansion = median(LST | impermeable_t) − median(LST | bosque_ref_fijo)
```

The numerator is the **impervious surface** of the year, not the filled urban polygon:
using the filled polygon underestimates the contrast by 0.9–1.5 °C because it includes
cooler interior pixels of vegetation and water.

| Function | Purpose |
|---|---|
| `suhi_methods(lst, urbano_t, urbano_max, bosque_ref, dw_label, region)` | methods A (expansion and panel), C (P95 − P50 quantiles) and D (per land-cover class); returns client-side floats |
| `suhi_anomaly_map(lst, ref_median_c)` | continuous per-pixel anomaly map |
| `utfvi(lst, region)` | thermal stress index in Kelvin, classified into 6 ecological categories |

Method B (Streutker's 2D Gaussian fit) requires a non-linear least-squares fit that is not
native to Earth Engine, and is documented as not implemented here.

### `report.py` — traceability and quality flags

`valid_coverage` computes, server-side, the fraction of finite LST inside each mask;
`quality_flag` turns that into the decision cascade — insufficient scenes, physically
implausible, insufficient coverage, valid, publishable — with the forest reference
threshold adjusted by altitude. `write_reports` emits the JSON/CSV/Markdown traceability
report.

### `lst_fina.py`, `downscale.py` — fine LST (experimental)

Server-side `GradientTreeBoost` regressions for sub-100 m LST: `e4_*` from AlphaEarth
embeddings (10 m native), `e7_*` from Sentinel-2 plus environmental covariates, and
`downscale_daynight` for classic MODIS downscaling. All report hold-out validation
metrics. Included for reproducibility of the published benchmark; see the project
methodology for which of them are defensible for SUHI and which are not.

---

## Download

### `gee_common.py`

| Function | Purpose |
|---|---|
| `init_ee(project)` | idempotent Earth Engine initialization |
| `load_aoi(city)` | reads the fixed AOI from a local GeoPackage (own WKB reader, no geopandas dependency) |
| `download_image(image, region, scale, out_path, ...)` | **tiled download with local mosaicking** |
| `region_stats(image, region, scale, reducer)` | zonal reduction with configurable `tileScale` |

`download_image` is where the platform limits are handled: `getDownloadURL` cannot return
large extents, so the request is split into tiles automatically and mosaicked locally with
`rasterio`. This bypasses Google Drive and its 15 GB quota entirely.

---

## Scalability notes

Written against the platform limits actually encountered:

- **Mask before reducing**, with high `tileScale`, to work around
  `User memory limit exceeded` in 10 m computations.
- **Serialized evaluation with exponential backoff** against
  `Too many concurrent aggregations` (429), rather than parallelizing and failing.
- **Period-fixed masks computed once** and reused across all 41 years.
- **Reference forest at 30 m instead of 10 m** — it is a broad zonal reference, making the
  multi-year composite ~9× lighter with no effect on the statistic.
- **Annual instead of daily composites**, two orders of magnitude fewer observations to
  reduce.
