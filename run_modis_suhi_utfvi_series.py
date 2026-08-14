"""SERIE TEMPORAL de SUHI y UTFVI sobre Iquitos con MODIS 1 km, DÍA Y NOCHE, todos
los años disponibles (MOD/MYD11A1 desde 2000). Aplica el requisito metodológico de
calcular SUHI y UTFVI en ambas fases.

Por año y fase (día/noche):
  SUHI  = mediana(LST | urbano_max) − mediana(LST | bosque_ref)   (máscaras sin agua)
  UTFVI = (LST_K − media_K)/media_K sobre TIERRA (excluye agua), clasificado (6 clases)

Salida: <ciudad>/lst_fina/modis_suhi_utfvi_series.csv  (+ .json)

Uso:
    python run_modis_suhi_utfvi_series.py --city iquitos --y0 2000 --y1 2025
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os

import ee

import config
from suhi_gee import gee_common as G
from suhi_gee import dynamicworld as DW
from suhi_gee import modis as M

print = functools.partial(print, flush=True)

CLS = [(c, lab) for c, lab, _lo, _hi in config.UTFVI_CLASSES]


def _num(v):
    return float(v) if v is not None else None


def _median(img, mask, region, scale=config.SCALE_MODIS):
    v = img.updateMask(mask).reduceRegion(
        ee.Reducer.median(), region, scale, maxPixels=int(1e12),
        bestEffort=True, tileScale=4).values().get(0)
    return ee.Number(v)


def _count(img, mask, region, scale=config.SCALE_MODIS):
    """Nº de pixeles de la grilla del sensor con dato dentro de la mascara."""
    v = img.updateMask(mask).reduceRegion(
        ee.Reducer.count(), region, scale, maxPixels=int(1e12),
        bestEffort=True, tileScale=4).values().get(0)
    return ee.Number(v)


def _utfvi_classes(img, land, region, scale=config.SCALE_MODIS):
    """Devuelve (utfvi_min, utfvi_max, {clase: fraccion%}) sobre tierra."""
    lst_k = img.updateMask(land).add(273.15)
    mean_k = ee.Number(lst_k.reduceRegion(
        ee.Reducer.mean(), region, scale, maxPixels=int(1e12),
        bestEffort=True, tileScale=4).values().get(0))
    idx = lst_k.subtract(mean_k).divide(mean_k)
    cls = ee.Image(0)
    for code, _lab, lo, hi in config.UTFVI_CLASSES:
        cls = cls.where(idx.gte(lo).And(idx.lt(hi)), code)
    cls = cls.updateMask(idx.mask()).rename("utfvi_cls")
    hist = cls.reduceRegion(ee.Reducer.frequencyHistogram(), region, scale,
                            maxPixels=int(1e12), bestEffort=True, tileScale=4)
    return idx, hist


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--y0", type=int, default=2000)
    ap.add_argument("--y1", type=int, default=2025)
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    region = aoi.buffer(config.MODIS_BUFFER_M)
    dry = config.DRY_SEASON_MONTHS[config.CITY_SUBREGION.get(args.city,
                                                             config.DEFAULT_SUBREGION)]
    print("mascaras fijas urbano/bosque + agua...")
    um, br = DW.build_fixed_masks(aoi, config.YEAR_START, config.YEAR_END, dry,
                                  city=args.city)
    # agua fija (DW 2016-2025, cuerpos estables): se excluye del UTFVI
    water = (DW.dw_dryseason_probs(aoi, range(config.YEAR_START, config.YEAR_END + 1), dry)
             .select("water").gt(0.5))
    land = water.Not()

    # SOPORTE EN LA GRILLA DE 1 km. Una mascara de 10 m puede tener area suficiente
    # a 30 m y aun asi NO estar resuelta a 1 km (nucleo urbano pequeño, referencia
    # fragmentada de valle seco). Se mide antes de iterar 26 años: si falta soporte,
    # se dice explicitamente en vez de devolver una serie vacia.
    probe = M.annual_daynight(aoi, 2020).select("LST_day")
    cnt = ee.Dictionary({
        "urb": _count(probe, um, region), "bos": _count(probe, br, region)}).getInfo()
    n_urb, n_bos = int(cnt["urb"] or 0), int(cnt["bos"] or 0)
    debil = [k for k, n in (("urbano", n_urb), ("bosque_ref", n_bos))
             if 0 < n < config.MIN_PX_1KM]
    print(f"soporte a 1 km: urbano={n_urb} px, bosque_ref={n_bos} px"
          + (f"  [DEBIL: {', '.join(debil)}]" if debil else ""))
    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    if n_urb == 0 or n_bos == 0:
        falta = "urbano" if n_urb == 0 else "bosque_ref"
        nota = (f"{args.city}: la mascara '{falta}' no tiene NINGUN pixel en la grilla "
                f"de 1 km -> MODIS no resuelve esta ciudad. El SUHI dia/noche debe "
                f"tomarse de los sensores finos (Landsat 30 m dia; ECOSTRESS 70 m / "
                f"ASTER 90 m noche).")
        print(f"NO RESOLUBLE A 1 km. {nota}")
        with open(os.path.join(outdir, "modis_suhi_utfvi_series.json"), "w",
                  encoding="utf-8") as fh:
            json.dump({"estado": "no_resoluble_1km", "n_px_1km": {"urbano": n_urb,
                       "bosque_ref": n_bos}, "nota": nota, "serie": []}, fh,
                      indent=2, ensure_ascii=False)
        return

    rows = []
    for year in range(args.y0, args.y1 + 1):
        try:
            md = M.annual_daynight(aoi, year)
            nday = _num(ee.Number(md.select("count_day").reduceRegion(
                ee.Reducer.mean(), region, config.SCALE_MODIS, maxPixels=int(1e12),
                bestEffort=True).values().get(0)).getInfo())
            row = {"year": year, "n_obs_day": round(nday, 0) if nday else None}
            for phase, band in [("day", "LST_day"), ("night", "LST_night")]:
                img = md.select(band)
                u = _median(img, um, region); b = _median(img, br, region)
                suhi = u.subtract(b)
                idx, hist = _utfvi_classes(img, land, region)
                out = ee.Dictionary({"u": u, "b": b, "suhi": suhi,
                                     "hist": hist}).getInfo()
                row[f"suhi_{phase}"] = round(out["suhi"], 2) if out["suhi"] is not None else None
                row[f"urb_{phase}"] = round(out["u"], 2) if out["u"] is not None else None
                row[f"bos_{phase}"] = round(out["b"], 2) if out["b"] is not None else None
                hd = out["hist"] or {}
                h = hd.get("utfvi_cls", {}) if isinstance(hd, dict) else {}
                tot = sum(h.values()) or 1.0
                for code, lab in CLS:
                    row[f"utfvi_{phase}_{code}"] = round(100 * h.get(str(code), 0) / tot, 1)
            rows.append(row)
            print(f"  {year}: SUHI dia={row.get('suhi_day')} noche={row.get('suhi_night')} "
                  f"(n_obs_dia~{row.get('n_obs_day')})")
        except Exception as e:
            print(f"  {year}: FALLO {str(e)[:80]}")

    cols = ["year", "n_obs_day", "suhi_day", "suhi_night", "urb_day", "bos_day",
            "urb_night", "bos_night"]
    cols += [f"utfvi_day_{c}" for c, _ in CLS] + [f"utfvi_night_{c}" for c, _ in CLS]
    fp = os.path.join(outdir, "modis_suhi_utfvi_series.csv")
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    with open(fp.replace(".csv", ".json"), "w", encoding="utf-8") as fh:
        json.dump({"estado": "ok" if rows else "sin_anios_validos",
                   "n_px_1km": {"urbano": n_urb, "bosque_ref": n_bos},
                   "soporte_debil_1km": debil,
                   "clases": {c: lab for c, lab in CLS}, "serie": rows}, fh,
                  indent=2, ensure_ascii=False)
    print(f"\nserie ({len(rows)} años) -> {fp}")


if __name__ == "__main__":
    main()
