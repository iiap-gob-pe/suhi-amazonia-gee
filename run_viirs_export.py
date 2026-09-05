"""Exporta el raster anual de LST VIIRS (día y noche, 1 km) a la carpeta del año.

VIIRS ya se usaba como segundo testigo independiente de MODIS (§10.2) pero solo
como serie de cifras; faltaba el raster para poder mostrarlo junto a los demas
sensores en el reporte. Sale como `LST_viirs_daynight_<año>.tif` (2 bandas:
LST_day_viirs, LST_night_viirs), en la misma carpeta de año que Landsat, MODIS,
ECOSTRESS y ASTER.

Uso:
    python run_viirs_export.py --city iquitos --years 2020 2023
    python run_viirs_export.py --todas --years 2022 2022
"""

from __future__ import annotations

import argparse
import functools
import os
import time

import config
from run_todas_ciudades import TODAS
from suhi_gee import gee_common as G
from suhi_gee import viirs as V

print = functools.partial(print, flush=True)


def exportar(city: str, year: int) -> bool:
    root = config.city_output_dir(city)
    ydir = os.path.join(root, str(year))
    os.makedirs(ydir, exist_ok=True)
    out = os.path.join(ydir, f"LST_viirs_daynight_{year}.tif")
    if os.path.isfile(out):
        print(f"  {city} {year}: ya existe")
        return True
    aoi = G.load_aoi(city)
    img = (V.annual_day(aoi, year).rename("LST_day_viirs")
           .addBands(V.annual_night(aoi, year).rename("LST_night_viirs")))
    for intento in range(3):
        try:
            G.download_image(img, aoi, config.SCALE_MODIS, out)
            print(f"  {city} {year}: -> {os.path.basename(out)}")
            return True
        except Exception as e:
            if intento == 2:
                print(f"  {city} {year}: FALLO {str(e)[:70]}")
                return False
            time.sleep(20 * (intento + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--years", nargs=2, type=int, default=[2022, 2022])
    args = ap.parse_args()
    ciudades = TODAS if args.todas else [args.city]
    if not ciudades or ciudades == [None]:
        raise SystemExit("indica --city X o --todas")
    G.init_ee()
    ok = 0
    for c in ciudades:
        for y in range(args.years[0], args.years[1] + 1):
            if y < 2012:                       # VIIRS arranca en 2012
                continue
            ok += bool(exportar(c, y))
    print(f"\n{ok} rasters VIIRS exportados")


if __name__ == "__main__":
    main()
