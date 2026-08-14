"""Exporta mask_impermeable_<año>.tif (built>0.3, SOLO apertura, SIN rellenar huecos:
numerador FISICO del SUHI, metodologia v4.5 §11.1/§1.4.4) para las ciudades a las que
les falta. No depende de LST_landsat por año (a diferencia de fix_impermeable_dw.py), asi
que sirve para ciudades cuya Fase-1 historica no se corrio.

Uso:
    python run_impermeable_export.py --city yurimaguas --y0 2016 --y1 2025
    python run_impermeable_export.py --ciudades yurimaguas puerto_maldonado rioja tarapoto pucallpa
"""
from __future__ import annotations

import argparse
import functools
import os

import config
from suhi_gee import gee_common as gc
from suhi_gee import dynamicworld as DW
from suhi_gee import postproc as PP

print = functools.partial(print, flush=True)


def export_city(ciudad, y0, y1, overwrite=False):
    aoi = gc.load_aoi(ciudad)
    root = config.city_output_dir(ciudad)
    for year in range(y0, y1 + 1):
        ydir = os.path.join(root, str(year))
        os.makedirs(ydir, exist_ok=True)
        fp = os.path.join(ydir, f"mask_impermeable_{year}.tif")
        if os.path.exists(fp) and not overwrite:
            print(f"  {ciudad} {year}: ya existe"); continue
        try:
            urbano_t = DW.urbano_t_mask(aoi, year)   # built>0.3 compuesto anual
            gc.download_image(urbano_t.unmask(0).rename("impermeable"), aoi,
                              config.SCALE_DW, fp, as_byte=True)
            info = PP.clean_urban_file(fp, close_iter=0, fill_holes=False,
                                       scale_m=config.SCALE_DW)   # apertura, sin rellenar
            print(f"  {ciudad} {year}: {info['area_ha']} ha impermeable")
        except Exception as e:
            print(f"  {ciudad} {year}: ERROR {type(e).__name__}: {str(e)[:120]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default=None)
    ap.add_argument("--ciudades", nargs="+", default=None)
    ap.add_argument("--y0", type=int, default=2016)
    ap.add_argument("--y1", type=int, default=config.YEAR_END)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()
    gc.init_ee()
    cities = args.ciudades or ([args.city] if args.city else ["iquitos"])
    for c in cities:
        print(f"=== {c} ===")
        export_city(c, args.y0, args.y1, args.overwrite)


if __name__ == "__main__":
    main()
