# -*- coding: utf-8 -*-
"""Descarga el DEM de cada ciudad, recortado a su AOI fijo.

El protocolo cita el Copernicus DEM GLO-30 (`config.COL_DEM`) pero hasta ahora
solo se usaba dentro de GEE -para la elevacion mediana del AOI y para el modelo
de LST fina- y nunca se bajaba a disco. Hace falta en disco para poder emparejar
el bosque de referencia con el dominio urbano por altitud, que es la unica via
de la capa 1 del diseno que queda sin probar.

Se descargan tres bandas en un solo GeoTIFF, en la MISMA malla de 30 m y el
mismo EPSG UTM local que el resto de rasters de la ciudad, de modo que se pueda
enmascarar directamente contra `mask_bosque_ref_fijo.tif` sin remuestrear:

  elev       elevacion sobre el nivel del mar (m)
  pendiente  grados
  tpi        indice de posicion topografica: elevacion menos la media de un
             vecindario de 500 m. Positivo = loma, negativo = fondo de valle.
             Es lo que distingue una terraza de un fondo de quebrada a la misma
             altitud, y el aire frio se acumula en los fondos.

El GLO-30 es un DSM: sobre bosque denso mide la copa, no el suelo. Para
emparejar dominios da igual -lo que importa es la posicion relativa- pero no se
debe usar como cota absoluta del terreno.

Uso:
    python run_dem_export.py                 # las 15 ciudades
    python run_dem_export.py --ciudades iquitos chachapoyas
    python run_dem_export.py --overwrite
"""

from __future__ import annotations

import argparse
import functools
import os
import sys

import ee

import config
from suhi_gee import gee_common as gc

print = functools.partial(print, flush=True)

RADIO_TPI_M = 500


def imagen_dem(aoi):
    """DEM + pendiente + TPI, listos para descargar."""
    dem = ee.ImageCollection(config.COL_DEM).select("DEM").mosaic().rename("elev")
    # la pendiente hay que calcularla en una proyeccion metrica, no en grados
    dem = dem.setDefaultProjection("EPSG:3857", None, 30)
    pend = ee.Terrain.slope(dem).rename("pendiente")
    vecindad = dem.focal_mean(RADIO_TPI_M, "circle", "meters")
    tpi = dem.subtract(vecindad).rename("tpi")
    return dem.addBands(pend).addBands(tpi).clip(aoi)


def export_city(ciudad, overwrite=False):
    root = config.city_output_dir(ciudad)
    fp = os.path.join(root, "dem.tif")
    if os.path.exists(fp) and not overwrite:
        print(f"  [{ciudad:18}] ya existe")
        return fp
    aoi = gc.load_aoi(ciudad)
    gc.download_image(imagen_dem(aoi), aoi, config.SCALE_LANDSAT, fp)
    try:
        import rasterio
        import numpy as np
        with rasterio.open(fp) as s:
            a = s.read(1).astype("float32")
            if s.nodata is not None:
                a[a == s.nodata] = np.nan
            v = a[np.isfinite(a)]
            print(f"  [{ciudad:18}] {s.width}x{s.height} px · elev "
                  f"{np.nanmin(v):.0f}–{np.nanmax(v):.0f} m "
                  f"(mediana {np.nanmedian(v):.0f})")
    except Exception as e:      # noqa: BLE001
        print(f"  [{ciudad:18}] descargado; no se pudo resumir: {e}")
    return fp


def main():
    from run_todas_ciudades import TODAS
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()
    ciudades = args.ciudades or TODAS
    gc.init_ee()
    print(f"Copernicus DEM GLO-30 ({config.COL_DEM}), "
          f"{config.SCALE_LANDSAT} m, TPI con radio {RADIO_TPI_M} m\n")
    mal = []
    for i, c in enumerate(ciudades, 1):
        try:
            export_city(c, args.overwrite)
        except Exception as e:      # noqa: BLE001
            mal.append((c, str(e)[:160]))
            print(f"  [{c:18}] FALLO: {str(e)[:160]}")
    print(f"\n{len(ciudades) - len(mal)} de {len(ciudades)} ciudades con DEM")
    for c, e in mal:
        print(f"  {c}: {e}")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
