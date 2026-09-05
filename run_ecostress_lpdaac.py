"""VIA 2 — ECOSTRESS 70 m dia/noche como VERDAD-TERRENO FINA nocturna, via LP DAAC.

ECOSTRESS (sensor termico de la ISS, 70 m, dia Y noche) es la unica fuente de LST
FINA nocturna, pero NO esta en Earth Engine para la Amazonia peruana (coleccion
tileada GEE = 0 imgs sobre Iquitos, verificado). Se baja fuera de GEE desde LP DAAC
con `earthaccess` (NASA Earthdata) y sirve como validacion INDEPENDIENTE y FINA del
downscaling nocturno E4/E7 (lo unico que puede validar el detalle sub-km de noche).

------------------------------------------------------------------------------
SETUP (una sola vez; NO disponible aun en el entorno `islas2026_gee`):
  1. Crear cuenta Earthdata:  https://urs.earthdata.nasa.gov/users/new
  2. pip install earthaccess    (en el env islas2026_gee)
  3. Autenticar: python -c "import earthaccess; earthaccess.login(persist=True)"
     (guarda credenciales en ~/.netrc; o exportar EARTHDATA_USERNAME/PASSWORD)
Producto: ECO2LSTE (L2_LSTE, 70 m, SDS 'SDS/LST', escala 0.02, Kelvin) + geoloc
ECO1BGEO, o el ya-tileado ECO2TSE/ECO_L2T_LSTE (GeoTIFF UTM directo, mas simple).
------------------------------------------------------------------------------

Uso (tras el setup):
    python run_ecostress_lpdaac.py --city iquitos --start 2020-01-01 --end 2021-01-01 --night
"""

from __future__ import annotations

import argparse
import os
import sys

import re

import config
from suhi_gee import gee_common as G


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--start", default="2019-01-01")
    ap.add_argument("--end", default="2021-01-01")
    ap.add_argument("--night", action="store_true", help="filtrar solo adquisiciones nocturnas")
    ap.add_argument("--day", action="store_true",
                    help="filtrar solo adquisiciones DIURNAS (DayNightFlag=Day). "
                         "Salida por defecto: <ciudad>/ecostress_dia, separada de la "
                         "nocturna para que el compuesto de noche no las mezcle")
    ap.add_argument("--hour-window", type=int, nargs=2, default=None,
                    help="noche profunda: rango de hora LOCAL [h0,h1) (p.ej. 22 5)")
    ap.add_argument("--utc-offset", type=int, default=-5, help="offset UTC del AOI (Iquitos=-5)")
    ap.add_argument("--bands", nargs="+", default=["LST", "cloud", "water"],
                    help="bandas a bajar (sufijos); default LST cloud water")
    ap.add_argument("--max", type=int, default=None, help="maximo de granulos a bajar")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    try:
        import earthaccess
    except ImportError:
        sys.exit("FALTA earthaccess. Instalar: pip install earthaccess ; luego "
                 "earthaccess.login(persist=True). Ver cabecera de este archivo.")

    # AOI bbox (lon/lat) leido directo del GPKG (sin GEE, no interfiere con exports).
    gp = os.path.join(config.INTERIM_DIR, args.city, "aoi_fijo.gpkg")
    rings = G.gpkg_polygons_wgs84(gp, "aoi_fijo")
    lons = [p[0] for r in rings for p in r]
    lats = [p[1] for r in rings for p in r]
    bbox = (min(lons), min(lats), max(lons), max(lats))
    print(f"AOI bbox: {tuple(round(v, 4) for v in bbox)}")

    earthaccess.login(persist=True)
    # ECO_L2T_LSTE = producto TILEADO (GeoTIFF UTM, mas facil que L2_LSTE + geoloc).
    results = earthaccess.search_data(
        short_name="ECO_L2T_LSTE", version="002",
        bounding_box=bbox, temporal=(args.start, args.end))
    print(f"granulos encontrados: {len(results)}")

    if args.night and args.day:
        sys.exit("--night y --day son excluyentes")

    # Filtro dia/noche: UMM-G DataGranule.DayNightFlag ('Day'|'Night').
    def _flag(g):
        return str(g.get("umm", {}).get("DataGranule", {})
                   .get("DayNightFlag", "")).lower()

    if args.night:
        results = [g for g in results if _flag(g).startswith("n")]
        print(f"granulos NOCTURNOS: {len(results)}")
    elif args.day:
        results = [g for g in results if _flag(g).startswith("d")]
        print(f"granulos DIURNOS: {len(results)}")

    # Filtro NOCHE PROFUNDA por hora local (orbita precesante: 'Night' incluye el
    # atardecer 18-21 h, aun caliente). Solo horas comparables a MODIS ~01:30.
    if args.hour_window:
        h0, h1 = args.hour_window
        off = args.utc_offset

        def local_hour(g):
            ur = g.get("umm", {}).get("GranuleUR", "")
            m = re.search(r"_(\d{8}T\d{6})_", ur)
            return (int(m.group(1)[9:11]) + off) % 24 if m else -1

        def deep(h):
            return (h >= h0 or h < h1) if h0 > h1 else (h0 <= h < h1)
        results = [g for g in results if deep(local_hour(g))]
        print(f"granulos NOCHE PROFUNDA ({h0}-{h1} h local): {len(results)}")

    if args.max and len(results) > args.max:
        results = results[:args.max]
        print(f"limitado a {args.max} granulos")

    # Carpetas separadas por fase: el compuesto nocturno hace glob de *_LST.tif en
    # <ciudad>/ecostress, asi que mezclar granulos diurnos ahi seria peligroso.
    subdir = "ecostress_dia" if args.day else "ecostress"
    outdir = args.out or os.path.join(config.city_output_dir(args.city), subdir)
    os.makedirs(outdir, exist_ok=True)

    # Descargar SOLO las bandas necesarias (LST, cloud, water) -> ~60% menos volumen.
    wanted = tuple(f"_{b}.tif" for b in args.bands)
    urls = []
    for g in results:
        for u in g.data_links(access="external"):
            if u.endswith(wanted):
                urls.append(u)
    print(f"descargando {len(urls)} archivos ({len(args.bands)} bandas x {len(results)} granulos)...")
    files = earthaccess.download(urls, outdir)
    print(f"descargados {len(files)} archivos a {outdir}")
    print("Siguiente: run_ecostress_validar.py (compone noche profunda 70 m y valida "
          "E4/E7-noche).")


if __name__ == "__main__":
    main()
