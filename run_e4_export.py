"""Exporta SOLO el raster E4 (AlphaEarth embeddings -> LST) a 10 m, dia, como
GeoTIFF recortado al AOI. Sin calcular el SUHI en GEE (eso hace 'Computation timed
out' a 10 m en varias ciudades); el SUHI/UTFVI se calcula localmente despues con
run_suhi_utfvi_fino.py (tag dia_E4). Analogo a run_e7_export.py pero para E4.

Uso:
    python run_e4_export.py --city pucallpa --year 2020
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
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    os.makedirs(outdir, exist_ok=True)

    print(f"[E4-DIA] {args.city} {args.year}: entrenando embeddings -> LST 10 m ...")
    r = E4.e4_day(aoi, args.year)
    fp = os.path.join(outdir, f"LST_day_10m_{args.year}.tif")
    G.download_image(r["lst10"], aoi, config.SCALE_DW, fp)
    print(f"  -> {fp}")


if __name__ == "__main__":
    main()
