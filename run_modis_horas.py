"""SUHI de MODIS por OVERPASS (hora local), separando AGUA, y tambien la version
UNIDA (Terra+Aqua). Objetivo: ver como evoluciona el SUHI a lo largo del dia/noche
y reconciliar la pregunta de la hora (Terra noche ~22:30 vs Aqua noche ~01:30).

Overpasses MODIS (hora local aprox):
  Terra dia  ~10:30   Aqua dia  ~13:30
  Terra noche~22:30   Aqua noche~01:30

Para cada uno: SUHI = mediana(urbano) - mediana(bosque) sobre TIERRA (excluye agua),
mas la temperatura mediana del AGUA por separado. 1 km, media anual.

Uso:
    python run_modis_horas.py --city iquitos --year 2020
"""

from __future__ import annotations

import argparse
import functools
import json
import os

import ee

import config
from suhi_gee import gee_common as G
from suhi_gee import dynamicworld as DW
from suhi_gee import modis as M

print = functools.partial(print, flush=True)


def _phase_mean(col_id, aoi, year, lst_band, qc_band):
    """Media anual de LST (C) para una fase (dia/noche) de una coleccion MODIS."""
    region = aoi.buffer(config.MODIS_BUFFER_M)
    start = ee.Date.fromYMD(year, 1, 1)
    c = (ee.ImageCollection(col_id).filterBounds(region)
         .filterDate(start, start.advance(1, "year")))
    phase = c.map(lambda im: M._scale_phase(im, lst_band, qc_band, "LST"))
    return phase.select("LST").mean()


def _median(img, mask, aoi, scale=1000):
    v = img.updateMask(mask).reduceRegion(
        reducer=ee.Reducer.median(), geometry=aoi, scale=scale,
        maxPixels=int(1e12), bestEffort=True, tileScale=4).values().get(0)
    return ee.Number(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--year", type=int, default=2020)
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    dry = config.DRY_SEASON_MONTHS[config.CITY_SUBREGION.get(args.city,
                                                             config.DEFAULT_SUBREGION)]
    print("mascaras urbano/bosque + agua...")
    um, br = DW.build_fixed_masks(aoi, config.YEAR_START, config.YEAR_END, dry,
                                  city=args.city)
    water = DW.dw_composite(aoi, args.year).select("water").gt(0.5).selfMask()
    land = water.unmask(0).eq(0)
    um_land = um.unmask(0).And(land).selfMask()
    br_land = br.unmask(0).And(land).selfMask()

    # cada overpass: (label, hora, coleccion, banda LST, banda QC)
    passes = [
        ("Terra_dia",   "10:30", config.COL_MOD11, "LST_Day_1km",   "QC_Day"),
        ("Aqua_dia",    "13:30", config.COL_MYD11, "LST_Day_1km",   "QC_Day"),
        ("Terra_noche", "22:30", config.COL_MOD11, "LST_Night_1km", "QC_Night"),
        ("Aqua_noche",  "01:30", config.COL_MYD11, "LST_Night_1km", "QC_Night"),
    ]

    rows = []
    imgs = {}
    for label, hora, col, lb, qb in passes:
        img = _phase_mean(col, aoi, args.year, lb, qb)
        imgs[label] = img
        u = _median(img, um_land, aoi); b = _median(img, br_land, aoi)
        wt = _median(img, water, aoi)
        d = ee.Dictionary({"urb": u, "bos": b, "suhi": u.subtract(b),
                           "agua": wt}).getInfo()
        rows.append((label, hora, d))
        print(f"  {label:12s} {hora}: SUHI={d['suhi']:+.2f}C "
              f"(urb {d['urb']:.1f} / bos {d['bos']:.1f} / AGUA {d['agua']:.1f})")

    # versiones UNIDAS (Terra+Aqua) dia y noche
    def merged(a, b_):
        m = ee.ImageCollection([imgs[a], imgs[b_]]).mean()
        u = _median(m, um_land, aoi); f = _median(m, br_land, aoi)
        w = _median(m, water, aoi)
        return ee.Dictionary({"urb": u, "bos": f, "suhi": u.subtract(f),
                              "agua": w}).getInfo()

    md = merged("Terra_dia", "Aqua_dia")
    mn = merged("Terra_noche", "Aqua_noche")
    print(f"\n  UNIDO dia   (Terra+Aqua): SUHI={md['suhi']:+.2f}C "
          f"(urb {md['urb']:.1f}/bos {md['bos']:.1f}/AGUA {md['agua']:.1f})")
    print(f"  UNIDO noche (Terra+Aqua): SUHI={mn['suhi']:+.2f}C "
          f"(urb {mn['urb']:.1f}/bos {mn['bos']:.1f}/AGUA {mn['agua']:.1f})")

    out = {"city": args.city, "year": args.year,
           "por_overpass": [{"pass": l, "hora": h, **d} for l, h, d in rows],
           "unido_dia": md, "unido_noche": mn}
    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    fp = os.path.join(outdir, f"modis_suhi_horas_{args.year}.json")
    with open(fp, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(f"\nguardado en {fp}")


if __name__ == "__main__":
    main()
