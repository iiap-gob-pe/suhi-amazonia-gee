"""Experimentos E4 multi-ano: corre el benchmark dia+noche para varios anos y
consolida una tabla comparativa (CSV). Objetivo: ver la robustez de E4-dia y si
el SUHI/R2 nocturno cambia entre anos normales y de sequia (senal termica mas
marcada). NO exporta GeoTIFF (solo estadistica).

Uso:
    python run_e4_experimentos.py --city iquitos --years 2018 2020 2023 2024
"""

from __future__ import annotations

import argparse
import csv
import functools
import os

import config
from suhi_gee import gee_common as G
from suhi_gee import dynamicworld as DW
from suhi_gee import lst_fina as E4

print = functools.partial(print, flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--years", type=int, nargs="+", default=[2018, 2020, 2023])
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    dry = config.DRY_SEASON_MONTHS[config.CITY_SUBREGION.get(args.city,
                                                             config.DEFAULT_SUBREGION)]
    print(f"[{args.city}] mascaras fijas (una vez para todos los anos)...")
    urbano_max, bosque_ref = DW.build_fixed_masks(aoi, config.YEAR_START,
                                                  config.YEAR_END, dry)

    rows = []
    for y in args.years:
        print(f"\n=== {args.city} {y} ===")
        row = {"year": y}
        try:
            r = E4.e4_day(aoi, y)
            m = r["metrics"].getInfo()
            sf = E4.suhi_from_lst(r["lst10"], urbano_max, bosque_ref,
                                  aoi, config.SCALE_DW).getInfo()
            sr = E4.suhi_from_lst(r["target"], urbano_max, bosque_ref,
                                  aoi, config.SCALE_LANDSAT).getInfo()
            row.update(day_rmse=m["rmse"], day_r2=m["r2"], day_suhi10=sf["suhi"],
                       day_suhi_ref=sr["suhi"],
                       day_recup=(100 * sf["suhi"] / sr["suhi"]) if sr["suhi"] else None)
            print(f"  DIA  RMSE={m['rmse']:.2f} R2={m['r2']:.2f} "
                  f"SUHI10={sf['suhi']:.2f} ref={sr['suhi']:.2f} "
                  f"({row['day_recup']:.0f}%)")
        except Exception as e:
            print(f"  DIA fallo: {e}")
        try:
            r = E4.e4_night(aoi, y)
            m = r["metrics"].getInfo()
            sf = E4.suhi_from_lst(r["lst10"], urbano_max, bosque_ref,
                                  aoi, 100).getInfo()
            sr = E4.suhi_from_lst(r["target_1km"], urbano_max, bosque_ref,
                                  aoi, config.SCALE_MODIS).getInfo()
            row.update(nig_rmse=m["rmse"], nig_r2=m["r2"], nig_suhi10=sf["suhi"],
                       nig_suhi_ref=sr["suhi"],
                       nig_recup=(100 * sf["suhi"] / sr["suhi"]) if sr["suhi"] else None)
            print(f"  NOCHE RMSE1km={m['rmse']:.2f} R2={m['r2']:.2f} "
                  f"SUHI10={sf['suhi']:.2f} ref={sr['suhi']:.2f} "
                  f"({row['nig_recup']:.0f}%)")
        except Exception as e:
            print(f"  NOCHE fallo: {e}")
        rows.append(row)

    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    fp = os.path.join(outdir, "e4_experimentos_multianio.csv")
    cols = ["year", "day_rmse", "day_r2", "day_suhi10", "day_suhi_ref", "day_recup",
            "nig_rmse", "nig_r2", "nig_suhi10", "nig_suhi_ref", "nig_recup"]
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for row in rows:
            w.writerow(row)
    print(f"\nTabla guardada en {fp}")


if __name__ == "__main__":
    main()
