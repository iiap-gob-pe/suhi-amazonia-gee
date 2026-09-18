"""SERIE TEMPORAL de SUHI con VIIRS 1 km, DÍA Y NOCHE (VNP21A1D/VNP21A1N, 2012+).

Aplica la metodología §10.2: VIIRS (Suomi-NPP) es un sensor INDEPENDIENTE de MODIS
(Terra/Aqua), con algoritmo de LST propio, y sirve como SEGUNDO TESTIGO de la isla
de calor nocturna. El nivel absoluto puede diferir de MODIS (algoritmo/emisividad),
pero la DIFERENCIA urbano−bosque debe coincidir: eso es lo que se corrobora.

Por año y fase (día/noche), con las MISMAS máscaras fijas que la serie MODIS:
  SUHI = mediana(LST | urbano_max) − mediana(LST | bosque_ref)   (agua excluida)

Salida: <ciudad>/lst_fina/viirs_suhi_series.csv  (+ .json)

Uso:
    python run_viirs_series.py --city iquitos --y0 2012 --y1 2025
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os

import ee

import config
import numpy as np
import rasterio

from suhi_gee import gee_common as G
from suhi_gee import rejilla as RJ
from suhi_gee import dynamicworld as DW
from suhi_gee import viirs as V

print = functools.partial(print, flush=True)

VIIRS_YEAR_START = 2012


def _num(v):
    return float(v) if v is not None else None


def _median(img, mask, region, scale=config.SCALE_MODIS):
    v = img.updateMask(mask).reduceRegion(
        ee.Reducer.median(), region, scale, maxPixels=int(1e12),
        bestEffort=True, tileScale=16).values().get(0)
    return ee.Number(v)


def _count(img, mask, region, scale=config.SCALE_MODIS):
    v = img.updateMask(mask).reduceRegion(
        ee.Reducer.count(), region, scale, maxPixels=int(1e12),
        bestEffort=True, tileScale=16).values().get(0)
    return ee.Number(v)


def _lee(fp, banda=1):
    """Banda de un GeoTIFF descargado, con nodata a NaN."""
    with rasterio.open(fp) as d:
        a = d.read(banda).astype("float64")
        if d.nodata is not None:
            a[a == d.nodata] = np.nan
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--y0", type=int, default=VIIRS_YEAR_START)
    ap.add_argument("--y1", type=int, default=config.YEAR_END)
    args = ap.parse_args()
    y0 = max(args.y0, VIIRS_YEAR_START)

    G.init_ee()
    aoi = G.load_aoi(args.city)
    region = aoi.buffer(config.MODIS_BUFFER_M)
    dry = config.DRY_SEASON_MONTHS[config.CITY_SUBREGION.get(args.city,
                                                            config.DEFAULT_SUBREGION)]
    print(f"[{args.city}] mascaras fijas urbano/bosque + agua...")
    um, br = DW.build_fixed_masks(aoi, config.YEAR_START, config.YEAR_END, dry,
                                  city=args.city)
    # el agua invierte su rol termico de noche (mas calida que el bosque por
    # inercia): se excluye SIEMPRE de ambas mascaras (metodologia §10.5)
    water = (DW.dw_dryseason_probs(aoi, range(config.YEAR_START, config.YEAR_END + 1), dry)
             .select("water").gt(0.5))
    um = um.updateMask(water.Not())
    br = br.updateMask(water.Not())

    # soporte en la grilla de 1 km (igual criterio que la serie MODIS): si el
    # nucleo urbano o la referencia no estan resueltos, se dice explicitamente.
    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    probe = V.annual_day(aoi, 2020)
    # FRACCION DE AREA, no presencia (10.1), calculada EN LOCAL: ver la nota
    # larga en suhi_gee/rejilla.py y en el script de MODIS.
    cdir = config.city_output_dir(args.city)
    vdir = os.path.join(cdir, "viirs_1km")
    os.makedirs(vdir, exist_ok=True)
    fp_probe = os.path.join(vdir, "annual_day_2020.tif")
    if not os.path.exists(fp_probe):
        G.download_image(probe, region, config.SCALE_MODIS, fp_probe)
    tr, crs, w, h = RJ.grid_de_raster(fp_probe)
    um_a, bm_a, n_urb, n_bos = RJ.mascaras_1km(cdir, tr, crs, w, h)
    debil = [k for k, n in (("urbano", n_urb), ("bosque_ref", n_bos))
             if 0 < n < config.MIN_PX_1KM]
    print(f"soporte a 1 km: urbano={n_urb} px, bosque_ref={n_bos} px"
          + (f"  [DEBIL: {', '.join(debil)}]" if debil else ""))
    # 10.1: solo cero celdas es 'no resoluble'; 1-9 se reporta como debil.
    if n_urb == 0 or n_bos == 0:
        falta = "urbano" if n_urb == 0 else "bosque_ref"
        nota = (f"{args.city}: la mascara '{falta}' no tiene NINGUNA celda cubierta al {100 * config.FRAC_1KM_BOSQUE:.0f}% (urbano={n_urb}, bosque_ref={n_bos}) en la grilla "
                f"de 1 km -> VIIRS no resuelve esta ciudad; usar los sensores finos.")
        print(f"NO RESOLUBLE A 1 km. {nota}")
        with open(os.path.join(outdir, "viirs_suhi_series.json"), "w",
                  encoding="utf-8") as fh:
            json.dump({"estado": "no_resoluble_1km",
                       "n_px_1km": {"urbano": n_urb, "bosque_ref": n_bos},
                       "nota": nota, "serie": []}, fh, indent=2, ensure_ascii=False)
        return

    rows = []
    for year in range(y0, args.y1 + 1):
        try:
            row = {"year": year}
            for phase, fn in [("day", V.annual_day), ("night", V.annual_night)]:
                fp = os.path.join(vdir, f"annual_{phase}_{year}.tif")
                if not os.path.exists(fp):
                    G.download_image(fn(aoi, year), region, config.SCALE_MODIS, fp)
                suhi, u, b = RJ.suhi_local(_lee(fp), um_a, bm_a)
                for v, dst in ((suhi, f"suhi_{phase}"), (u, f"urb_{phase}"),
                               (b, f"bos_{phase}")):
                    row[dst] = round(v, 2) if v is not None else None
            rows.append(row)
            print(f"  {year}: SUHI dia={row.get('suhi_day')} noche={row.get('suhi_night')}")
        except Exception as e:
            print(f"  {year}: FALLO {str(e)[:100]}")

    cols = ["year", "suhi_day", "suhi_night", "urb_day", "bos_day",
            "urb_night", "bos_night"]
    fp = os.path.join(outdir, "viirs_suhi_series.csv")
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

    ok_n = [r["suhi_night"] for r in rows if r.get("suhi_night") is not None]
    ok_d = [r["suhi_day"] for r in rows if r.get("suhi_day") is not None]
    resumen = {
        "sensor": "VIIRS VNP21A1D/VNP21A1N (Suomi-NPP, 1 km)",
        "rol": "corroboracion independiente de MODIS (metodologia §10.2)",
        "ciudad": args.city, "n_anios": len(rows),
        "estado": "ok" if rows else "sin_anios_validos",
        "n_px_1km": {"urbano": n_urb, "bosque_ref": n_bos},
        "soporte_debil_1km": debil,
        "suhi_day_media": round(sum(ok_d) / len(ok_d), 2) if ok_d else None,
        "suhi_night_media": round(sum(ok_n) / len(ok_n), 2) if ok_n else None,
    }
    with open(fp.replace(".csv", ".json"), "w", encoding="utf-8") as fh:
        json.dump({"resumen": resumen, "serie": rows}, fh, indent=2, ensure_ascii=False)
    print(f"\nserie VIIRS ({len(rows)} años) -> {fp}")
    print(f"  SUHI media dia={resumen['suhi_day_media']} noche={resumen['suhi_night_media']}")


if __name__ == "__main__":
    main()
