"""BAJADOR ASTER AST_08 (Surface Kinetic Temperature, 90 m) NOCTURNO via LP DAAC.

ASTER AST_08 v004 (cloud) = GeoTIFF: banda `_SKT.tif` (temp. cinética, DN×0.1 K) +
QA planes. ASTER en Terra, paso nocturno ~22:30 local. Es el ÚNICO registro térmico
fino nocturno (90 m) que llega a 2000 → LST nocturna fina HISTÓRICA (complementa
ECOSTRESS, solo 2018+). On-demand: ~223 noches sobre Iquitos en 25 años (esparso e
irregular) → el producto será un compuesto climatológico multi-año.

Setup: igual que ECOSTRESS (earthaccess + login Earthdata; ver run_ecostress_lpdaac.py).

Uso:
    python run_aster_lpdaac.py --city iquitos --start 2000-01-01 --end 2025-12-31 --night
"""

from __future__ import annotations

import argparse
import os
import re
import sys

import config
from suhi_gee import gee_common as G


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--start", default="2000-01-01")
    ap.add_argument("--end", default="2025-12-31")
    ap.add_argument("--night", action="store_true")
    ap.add_argument("--day", action="store_true",
                    help="solo adquisiciones DIURNAS (paso Terra ~10:30 local). "
                         "Salida por defecto: <ciudad>/aster_dia")
    ap.add_argument("--bands", nargs="+", default=["SKT"],
                    help="sufijos de banda a bajar (SKT = temperatura; QA opcional)")
    ap.add_argument("--max", type=int, default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    try:
        import earthaccess
    except ImportError:
        sys.exit("FALTA earthaccess. pip install earthaccess + login Earthdata.")

    gp = os.path.join(config.INTERIM_DIR, args.city, "aoi_fijo.gpkg")
    rings = G.gpkg_polygons_wgs84(gp, "aoi_fijo")
    lons = [p[0] for r in rings for p in r]; lats = [p[1] for r in rings for p in r]
    bbox = (min(lons), min(lats), max(lons), max(lats))
    print(f"AOI bbox: {tuple(round(v, 4) for v in bbox)}")

    earthaccess.login(persist=True)
    results = earthaccess.search_data(short_name="AST_08", version="004",
                                      bounding_box=bbox, temporal=(args.start, args.end),
                                      count=5000)
    print(f"granulos AST_08: {len(results)}")

    if args.night and args.day:
        sys.exit("--night y --day son excluyentes")

    def _flag(g):
        return str(g.get("umm", {}).get("DataGranule", {})
                   .get("DayNightFlag", "")).lower()

    if args.night:
        results = [g for g in results if _flag(g).startswith("n")]
        print(f"NOCTURNOS: {len(results)}")
    elif args.day:
        results = [g for g in results if _flag(g).startswith("d")]
        print(f"DIURNOS: {len(results)}")

    if args.max:
        results = results[:args.max]

    # Carpeta separada por fase (ver nota equivalente en run_ecostress_lpdaac.py).
    subdir = "aster_dia" if args.day else "aster"
    outdir = args.out or os.path.join(config.city_output_dir(args.city), subdir)
    os.makedirs(outdir, exist_ok=True)
    wanted = tuple(f"_{b}.tif" for b in args.bands)
    urls = [u for g in results for u in g.data_links(access="external")
            if u.endswith(wanted)]
    print(f"descargando {len(urls)} archivos ({len(args.bands)} banda(s) x {len(results)} granulos)...")
    files = earthaccess.download(urls, outdir)
    print(f"descargados {len(files)} archivos a {outdir}")


if __name__ == "__main__":
    main()
