# suhi_gee — Surface urban heat islands on Google Earth Engine

Processing engine on **Google Earth Engine** to quantify the **surface urban heat island
(SUHI)** and **urban thermal stress (UTFVI)**, **day and night**, in Amazonian cities.

Applied to **15 cities in Peru · 15,295 km² · 41 years (1985–2025) · 7 thermal sensors**.

**Design principle:** Earth Engine is a compute engine, not a download catalog. Scene
filtering, quality masking, radiometric scaling, temporal compositing and thermal index
computation all run server-side, and only AOI-clipped products are downloaded. This avoids
storing terabytes of raw scenes — a Landsat scene covers 185×180 km while the urban area
occupies a small fraction of it.

This repository holds **only the part that runs on Earth Engine**. Local post-processing of
already-downloaded rasters (morphological mask cleaning, local zonal statistics, per-city
orchestration, figures and reports) lives outside it.

---

## Installation

> **Important:** this is a Python package — the modules use relative imports, so the folder
> **must be named `suhi_gee`** and it must be imported from its parent directory. Clone it
> with that target name:

```bash
git clone https://github.com/iiap-gob-pe/suhi-amazonia-gee.git suhi_gee
pip install -r suhi_gee/requirements.txt
```

Then run your scripts from the directory that *contains* `suhi_gee`, so that
`from suhi_gee import ...` resolves. Importing the files individually from inside the
folder will not work, by design.

Requires Python 3.11+ and an authenticated Earth Engine account:

```bash
earthengine authenticate
```

## Configuration

Set these environment variables (they override the defaults in `config.py`, so you do not
need to edit any code):

```bash
export GEE_PROJECT=<your-earth-engine-project>
export SUHI_INTERIM_DIR=<path containing <city>/aoi_fijo.gpkg>
export SUHI_OUTPUT_DIR=<output path for the products>
```

`SUHI_INTERIM_DIR` must contain one folder per city, each with an `aoi_fijo.gpkg` holding
the fixed area of interest (the bounding polygon of maximum urban extent plus a 10 km
natural buffer). No credentials are stored in this repository.

## How to run

Run from the **parent directory** of `suhi_gee`, so the package resolves:

```python
import config
from suhi_gee import gee_common as G, landsat as L, dynamicworld as DW, suhi as SUHI

G.init_ee()
aoi = G.load_aoi("iquitos")

# 1. Annual LST composite, server-side (median + p90 + valid-observation count)
comp = L.annual_composite(L.collection(aoi, 2020, ["L8", "L9"]), aoi)

# 2. Period-fixed masks: urban panel and stable natural reference
urbano_max, bosque_ref = DW.build_fixed_masks(aoi, 2016, 2025, [6, 7, 8, 9],
                                              city="iquitos")
urbano_t = DW.urbano_t_mask(aoi, 2020)          # impervious surface of the year

# 3. SUHI by methods A, C and D — returns client-side floats
res = SUHI.suhi_methods(comp, urbano_t, urbano_max, bosque_ref,
                        DW.dw_composite(aoi, 2020).select("label_median"), aoi)
print(res["A_expansion"], res["ref_forest_median_C"])

# 4. Download the products, already clipped to the AOI
anomaly = SUHI.suhi_anomaly_map(comp, res["ref_forest_median_C"])
G.download_image(anomaly, aoi, config.SCALE_LANDSAT, "SUHI_anomaly_2020.tif")
G.download_image(SUHI.utfvi(comp, aoi), aoi, config.SCALE_LANDSAT, "UTFVI_2020.tif")
```

Night phase with MODIS, and VIIRS as an independent cross-check:

```python
from suhi_gee import modis as M, viirs as V

md = M.annual_daynight(aoi, 2020)               # LST_day, LST_night, amplitude
night_viirs = V.annual_night(aoi, 2020)         # second sensor, breaks circularity
```

Historical period (1985–2015), before Dynamic World exists:

```python
from suhi_gee import mapbiomas as MB

urbano_hist = MB.urbano_t_mask(aoi, 1995)       # MapBiomas Perú C3, class 24
```

## SUHI definition

```
SUHI_expansion = median(LST | impermeable_t) − median(LST | bosque_ref_fijo)
```

The numerator is the **impervious surface** of the year (morphological opening, holes not
filled), **not** the filled urban polygon: using the filled polygon underestimates the
contrast by 0.9–1.5 °C because it incorporates cooler interior pixels of vegetation and
water. The reference is stable forest, excluding water, cropland, mining, a 500 m
transition ring, outside an elevation band (±150 m lowland / ±300 m montane) and slopes
above 15°.

## Modules

| Module | Purpose |
|---|---|
| `gee_common.py` | EE initialization, AOI loading, **tiled download with local mosaicking** |
| `landsat.py` | Landsat 5/7/8/9 C2 L2 (30 m, day): per-sensor QA_PIXEL mask, ST_QA filter, annual composite, scene inventory |
| `modis.py` | MODIS Terra/Aqua (1 km, day and night): per-phase QC, annual composite, thermal amplitude |
| `viirs.py` | VIIRS (1 km, day and night): independent second witness to MODIS |
| `sentinel.py` | Sentinel-2 SR (10 m, optical): cloud-masked annual composite and indices |
| `dynamicworld.py` | land cover (10 m, 2016–), urban/impervious masks and natural reference |
| `mapbiomas.py` | MapBiomas Perú C3 (30 m) for the 1985–2015 historical period |
| `suhi.py` | SUHI methods A, C, D and UTFVI classified into 6 categories |
| `report.py` | server-side valid coverage and per-year quality flags |
| `lst_fina.py`, `downscale.py` | fine LST (≤100 m) and downscaling, server-side GradientTreeBoost |

Method B (Streutker's 2D Gaussian fit) requires a non-linear least-squares fit that is not
native to Earth Engine, and is documented as not implemented.

## Sensors

| Phase | Sensor | Resolution | Period |
|---|---|---|---|
| Day | Landsat 5/7/8/9 C2 L2 | 30 m | 1985– |
| Day and night | MODIS Terra/Aqua | 1 km | 2000– |
| Day and night | VIIRS | 1 km | 2012– |

Land cover: Dynamic World (10 m, 2016–) and MapBiomas Perú C3 (30 m, 1985–2024). The fine
nighttime phase (ECOSTRESS 70 m, ASTER 90 m) comes through LP DAAC and is processed
locally, outside this repository.

## Scalability optimizations

Written against the platform limits actually encountered:

- **Mask before reducing**, with high `tileScale`, to work around
  `User memory limit exceeded` in 10 m computations.
- **Serialized evaluation with exponential backoff** against
  `Too many concurrent aggregations` (429), rather than parallelizing and failing.
- **Automatic tiling with local mosaicking** in `gee_common.download_image`, since
  `getDownloadURL` cannot return large extents; this bypasses Google Drive and its 15 GB
  quota.
- **Period-fixed masks computed once** and reused across all 41 years.
- **Reference forest at 30 m instead of 10 m**: multi-year composite ~9× lighter, with no
  effect on the zonal statistic.
- **Annual instead of daily composites**, two orders of magnitude fewer observations.
- **Pre-flight support check** of the masks on the sensor grid before iterating over
  decades, to avoid spending compute on cities the sensor cannot resolve.

## License

Apache License 2.0 — see [`LICENSE`](LICENSE).

Instituto de Investigaciones de la Amazonía Peruana (IIAP).
