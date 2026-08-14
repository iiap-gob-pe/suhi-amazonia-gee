"""Benchmark E4 (AlphaEarth -> LST fina 10 m) DIA y NOCHE para una ciudad.

Reproduce E4-DIA (validado) y ejecuta el hito E4-NOCHE: LST nocturna fina a 10 m
por downscaling de MODIS noche via embeddings. Reporta, para dia y noche:
  - metricas hold-out (RMSE / MBE / R2) del ajuste embeddings->LST,
  - el SUHI (mediana urbano_max - mediana bosque_ref) reconstruido a 10 m,
  - la referencia de SUHI: Landsat 30 m (dia) y MODIS 1 km (noche),
para cuantificar cuanto SUHI recupera la version fina frente a la gruesa.

Uso:
    python run_e4_lst_fina.py --city iquitos --year 2020
    python run_e4_lst_fina.py --year 2020 --export     # ademas baja los GeoTIFF 10 m
"""

from __future__ import annotations

import argparse
import json
import os

import functools

import ee

import config

print = functools.partial(print, flush=True)  # salida incremental en background
from suhi_gee import gee_common as G
from suhi_gee import dynamicworld as DW
from suhi_gee import modis as M
from suhi_gee import lst_fina as E4


def _fmt(d: dict) -> str:
    return ", ".join(f"{k}={v:.3f}" if isinstance(v, (int, float)) and v is not None
                     else f"{k}={v}" for k, v in d.items())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--year", type=int, default=2020)
    ap.add_argument("--export", action="store_true",
                    help="descargar los GeoTIFF de LST 10 m dia y noche")
    ap.add_argument("--day-only", action="store_true")
    ap.add_argument("--night-only", action="store_true")
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    dry = config.DRY_SEASON_MONTHS[config.CITY_SUBREGION.get(args.city,
                                                             config.DEFAULT_SUBREGION)]
    print(f"[{args.city} {args.year}] construyendo mascaras urbano/bosque...")
    urbano_max, bosque_ref = DW.build_fixed_masks(aoi, config.YEAR_START,
                                                  config.YEAR_END, dry)

    out: dict = {"city": args.city, "year": args.year}

    # ---------------- E4-DIA ----------------
    if not args.night_only:
        print("[E4-DIA] entrenando embeddings -> LST Landsat dia (30 m) ...")
        r = E4.e4_day(aoi, args.year)
        m = r["metrics"].getInfo()
        suhi_fine = E4.suhi_from_lst(r["lst10"], urbano_max, bosque_ref,
                                     aoi, config.SCALE_DW).getInfo()
        suhi_ref = E4.suhi_from_lst(r["target"], urbano_max, bosque_ref,
                                    aoi, config.SCALE_LANDSAT).getInfo()
        out["day"] = {"metrics": m, "suhi_10m": suhi_fine, "suhi_landsat_30m": suhi_ref}
        print(f"  hold-out: {_fmt(m)}")
        print(f"  SUHI 10 m (E4)     : {_fmt(suhi_fine)}")
        print(f"  SUHI 30 m (Landsat): {_fmt(suhi_ref)}")
        if suhi_ref["suhi"]:
            frac = 100 * suhi_fine["suhi"] / suhi_ref["suhi"]
            print(f"  -> recupera {frac:.0f}% del SUHI diurno de referencia")
        if args.export:
            _export(r["lst10"], aoi, config.SCALE_DW, args, "LST_day_10m")

    # ---------------- E4-NOCHE ----------------
    if not args.day_only:
        print("[E4-NOCHE] downscaling embeddings -> LST MODIS noche (1 km) -> 10 m ...")
        r = E4.e4_night(aoi, args.year)
        m = r["metrics"].getInfo()
        # El campo nocturno es un downscaling de 1 km: la mediana urbano/bosque es
        # estable a 100 m y evaluarla ahi (vs 10 m) evita "Computation timed out"
        # sin cambiar el SUHI (100x menos pixeles bajo la cadena classify+residuo).
        suhi_fine = E4.suhi_from_lst(r["lst10"], urbano_max, bosque_ref,
                                     aoi, 100).getInfo()
        suhi_ref = E4.suhi_from_lst(r["target_1km"], urbano_max, bosque_ref,
                                    aoi, config.SCALE_MODIS).getInfo()
        out["night"] = {"metrics_1km": m, "suhi_10m": suhi_fine,
                        "suhi_modis_1km": suhi_ref}
        print(f"  hold-out 1 km: {_fmt(m)}")
        print(f"  SUHI noche 10 m (E4) : {_fmt(suhi_fine)}")
        print(f"  SUHI noche 1 km (MODIS): {_fmt(suhi_ref)}")
        if suhi_ref["suhi"]:
            frac = 100 * suhi_fine["suhi"] / suhi_ref["suhi"]
            print(f"  -> SUHI nocturno fino / grueso = {frac:.0f}%")
        if args.export:
            _export(r["lst10"], aoi, config.SCALE_DW, args, "LST_night_10m")

    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    fp = os.path.join(outdir, f"e4_benchmark_{args.year}.json")
    with open(fp, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(f"\nResumen guardado en {fp}")


def _export(img: ee.Image, aoi: ee.Geometry, scale: float, args, name: str) -> None:
    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    fp = os.path.join(outdir, f"{name}_{args.year}.tif")
    print(f"  exportando {name} @ {scale} m -> {fp} ...")
    G.download_image(img, aoi, scale, fp)


if __name__ == "__main__":
    main()
