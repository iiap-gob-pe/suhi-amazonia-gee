"""INVENTARIO DE ESCENAS MODIS — trazabilidad del compuesto anual día/noche.

Lista CADA imagen diaria (MOD11A1 Terra + MYD11A1 Aqua) que entra al compuesto
anual, con: fecha, satélite, hora de paso local (día/noche), y CALIDAD = fracción
del AOI con LST válida tras el QC (proxy inverso de nubosidad). Así se sabe de qué
día/hora y con qué cobertura viene cada dato.

Salida: <ciudad>/lst_fina/modis_scene_inventory.csv  (una fila por imagen-día)
        + modis_scene_inventory_resumen.csv (por año: n imágenes, cobertura media)

Uso:
    python run_modis_inventory.py --city iquitos --y0 2000 --y1 2025
"""

from __future__ import annotations

import argparse
import csv
import functools
import os

import ee

import config
from suhi_gee import gee_common as G
from suhi_gee import modis as M

print = functools.partial(print, flush=True)


def _year_features(aoi, region, npix, col_id, sat, year):
    start = ee.Date.fromYMD(year, 1, 1)
    col = (ee.ImageCollection(col_id).filterBounds(region)
           .filterDate(start, start.advance(1, "year")))

    def feat(im):
        day = M._scale_phase(im, "LST_Day_1km", "QC_Day", "d")
        night = M._scale_phase(im, "LST_Night_1km", "QC_Night", "n")
        nd = day.select("d").reduceRegion(ee.Reducer.count(), region,
                                          config.SCALE_MODIS, maxPixels=int(1e10),
                                          bestEffort=True).get("d")
        nn = night.select("n").reduceRegion(ee.Reducer.count(), region,
                                            config.SCALE_MODIS, maxPixels=int(1e10),
                                            bestEffort=True).get("n")
        vt_d = im.select("Day_view_time").multiply(0.1).reduceRegion(
            ee.Reducer.mean(), region, config.SCALE_MODIS, maxPixels=int(1e10),
            bestEffort=True).get("Day_view_time")
        vt_n = im.select("Night_view_time").multiply(0.1).reduceRegion(
            ee.Reducer.mean(), region, config.SCALE_MODIS, maxPixels=int(1e10),
            bestEffort=True).get("Night_view_time")
        return ee.Feature(None, {
            "fecha": ee.Date(im.get("system:time_start")).format("YYYY-MM-dd"),
            "satelite": sat, "px_dia": nd, "px_noche": nn,
            "hora_dia": vt_d, "hora_noche": vt_n})
    return col.map(feat)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--y0", type=int, default=2000)
    ap.add_argument("--y1", type=int, default=2025)
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    region = aoi.buffer(config.MODIS_BUFFER_M)
    npix = ee.Number(ee.Image.constant(1).reduceRegion(
        ee.Reducer.count(), region, config.SCALE_MODIS, maxPixels=int(1e10),
        bestEffort=True).values().get(0)).getInfo()
    print(f"AOI (buffer MODIS): ~{npix:.0f} px a 1 km")

    rows, resumen = [], []
    for year in range(args.y0, args.y1 + 1):
        fc = (_year_features(aoi, region, npix, config.COL_MOD11, "Terra", year)
              .merge(_year_features(aoi, region, npix, config.COL_MYD11, "Aqua", year)))
        try:
            feats = fc.getInfo()["features"]
        except Exception as e:
            print(f"  {year}: FALLO {str(e)[:70]}"); continue
        nd = nn = 0
        for f in feats:
            p = f["properties"]
            fd = round((p.get("px_dia") or 0) / npix, 3)
            fn = round((p.get("px_noche") or 0) / npix, 3)
            rows.append({
                "fecha": p.get("fecha"), "satelite": p.get("satelite"),
                "hora_dia": round(p["hora_dia"], 1) if p.get("hora_dia") else None,
                "hora_noche": round(p["hora_noche"], 1) if p.get("hora_noche") else None,
                "px_valid_dia": int(p.get("px_dia") or 0), "frac_dia": fd,
                "px_valid_noche": int(p.get("px_noche") or 0), "frac_noche": fn})
            nd += 1 if fd > 0 else 0
            nn += 1 if fn > 0 else 0
        # cobertura media del compuesto (fraccion AOI con dato) ese año
        fdm = sum(r["frac_dia"] for r in rows if r["fecha"].startswith(str(year))) / max(len(feats), 1)
        fnm = sum(r["frac_noche"] for r in rows if r["fecha"].startswith(str(year))) / max(len(feats), 1)
        resumen.append({"year": year, "n_imagenes": len(feats),
                        "n_con_dia": nd, "n_con_noche": nn,
                        "frac_media_dia": round(fdm, 3), "frac_media_noche": round(fnm, 3)})
        print(f"  {year}: {len(feats)} imgs (Terra+Aqua), con dato dia={nd} noche={nn}, "
              f"cobertura media dia={fdm:.2f} noche={fnm:.2f}")

    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    fp = os.path.join(outdir, "modis_scene_inventory.csv")
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=["fecha", "satelite", "hora_dia", "hora_noche",
                            "px_valid_dia", "frac_dia", "px_valid_noche", "frac_noche"])
        wr.writeheader(); wr.writerows(rows)
    fp2 = fp.replace(".csv", "_resumen.csv")
    with open(fp2, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=["year", "n_imagenes", "n_con_dia",
                            "n_con_noche", "frac_media_dia", "frac_media_noche"])
        wr.writeheader(); wr.writerows(resumen)
    print(f"\ninventario ({len(rows)} imagenes) -> {fp}\nresumen -> {fp2}")


if __name__ == "__main__":
    main()
