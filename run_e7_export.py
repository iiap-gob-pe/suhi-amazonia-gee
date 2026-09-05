"""Exporta los productos E7 (Sentinel-2 + covariables ambientales -> LST) a 10 m,
dia y noche, como GeoTIFF recortados al AOI. E7 fue el mejor metodo del benchmark
(ver METODOLOGIA_LST_FINA_multiestrategia.md).

Uso:
    python run_e7_export.py --city iquitos --year 2020
    python run_e7_export.py --day-only
"""

from __future__ import annotations

import argparse
import functools
import os

import config
from suhi_gee import gee_common as G
from suhi_gee import lst_fina as E4

print = functools.partial(print, flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--year", type=int, default=2020)
    ap.add_argument("--day-only", action="store_true")
    ap.add_argument("--night-only", action="store_true")
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    os.makedirs(outdir, exist_ok=True)

    if not args.night_only:
        print(f"[E7-DIA] entrenando y exportando LST_day_10m @ 10 m ...")
        r = E4.e7_s2_env(aoi, args.year, importance=False)
        fp = os.path.join(outdir, f"E7_LST_day_10m_{args.year}.tif")
        G.download_image(r["lst10"], aoi, config.SCALE_DW, fp)
        print(f"  -> {fp}")

    if not args.day_only:
        print(f"[E7-NOCHE] entrenando y exportando LST_night_10m @ 10 m ...")
        r = E4.e7_night(aoi, args.year, importance=False)
        fp = os.path.join(outdir, f"E7_LST_night_10m_{args.year}.tif")
        G.download_image(r["lst10"], aoi, config.SCALE_DW, fp)
        print(f"  -> {fp}")

    print("listo")


if __name__ == "__main__":
    main()
