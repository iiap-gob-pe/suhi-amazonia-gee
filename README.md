# suhi_gee — Surface urban heat islands on Google Earth Engine

Processing engine on **Google Earth Engine** to quantify the **surface urban heat island
(SUHI)** and **urban thermal stress (UTFVI)**, **day and night**, in Amazonian cities.

Applied to **15 cities in Peru · 15,295 km² · 41 years (1985–2025) · 7 thermal sensors**.

## What this repository contains

Only the part that **runs on Earth Engine**: the server-side heat island computation and
the download of the resulting products. The post-processing that runs on the local machine
over already downloaded rasters — morphological mask cleaning, local zonal statistics,
per-city orchestrators, figures and reports — lives outside this repository.

**Design principle:** Earth Engine is used as a compute engine, not as a download catalog.
Scene filtering, quality masking, radiometric scaling, temporal compositing and thermal
index computation all happen in the cloud, and only AOI-clipped products are downloaded.
This avoids storing terabytes of raw scenes — a Landsat scene covers 185×180 km while the
urban area occupies a small fraction of it.

See [`suhi_gee/README.md`](suhi_gee/README.md) for the module-by-module reference.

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

## Sensors integrated

| Phase | Sensor | Resolution | Period |
|---|---|---|---|
| Day | Landsat 5/7/8/9 C2 L2 | 30 m | 1985– |
| Day and night | MODIS Terra/Aqua | 1 km | 2000– |
| Day and night | VIIRS | 1 km | 2012– |

Land cover: Dynamic World (10 m, 2016–) and MapBiomas Perú C3 (30 m, 1985–2024). The fine
nighttime phase (ECOSTRESS 70 m, ASTER 90 m) is obtained through LP DAAC and processed
locally, outside this repository.

## Usage

Python 3.11+. Dependencies in `requirements.txt`.

```bash
export GEE_PROJECT=<your-earth-engine-project>
export SUHI_INTERIM_DIR=<path to the AOIs: <city>/aoi_fijo.gpkg>
export SUHI_OUTPUT_DIR=<output path for the products>
```

```python
import config
from suhi_gee import gee_common as G, landsat as L, dynamicworld as DW, suhi as SUHI

G.init_ee()
aoi = G.load_aoi("iquitos")

# annual LST composite, server-side (median + p90 + count)
comp = L.annual_composite(L.collection(aoi, 2020, ["L8", "L9"]), aoi)

# period-fixed masks: urban panel and natural reference
urbano_max, bosque_ref = DW.build_fixed_masks(aoi, 2016, 2025, [6, 7, 8, 9],
                                              city="iquitos")
urbano_t = DW.urbano_t_mask(aoi, 2020)

# SUHI by methods A, C and D (returns client-side values)
res = SUHI.suhi_methods(comp, urbano_t, urbano_max, bosque_ref,
                        DW.dw_composite(aoi, 2020).select("label_median"), aoi)
print(res["A_expansion"], res["ref_forest_median_C"])

# continuous anomaly map and UTFVI, downloaded clipped to the AOI
anomalia = SUHI.suhi_anomaly_map(comp, res["ref_forest_median_C"])
G.download_image(anomalia, aoi, config.SCALE_LANDSAT, "SUHI_anomalia_2020.tif")
G.download_image(SUHI.utfvi(comp, aoi), aoi, config.SCALE_LANDSAT, "UTFVI_2020.tif")
```

No credentials are versioned in this repository; LP DAAC credentials are read from
`~/.netrc` or from `EARTHDATA_USERNAME` / `EARTHDATA_PASSWORD`.

## Scalability optimizations

The code is written against the platform limits actually encountered:

- **Mask before reducing**, with high `tileScale`, to work around
  `User memory limit exceeded` in 10 m computations.
- **Serialized evaluation with exponential backoff** against
  `Too many concurrent aggregations` (429), rather than parallelizing and failing.
- **Automatic tiling with local mosaicking** in `gee_common.download_image`, since
  `getDownloadURL` cannot return large extents; this bypasses Google Drive and its 15 GB
  quota.
- **Period-fixed masks computed once** and reused across all 41 years, instead of
  recomputing them per year.
- **Reference forest at 30 m instead of 10 m**: multi-year composite ~9× lighter, with no
  effect on the zonal statistic.
- **Annual instead of daily composites**, two orders of magnitude fewer observations to
  reduce.
- **Pre-flight support check** of the masks on the sensor grid before iterating over
  decades of years, to avoid spending compute on cities the sensor cannot resolve.

## License

To be defined by the responsible institution.
