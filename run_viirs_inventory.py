"""INVENTARIO DE ESCENAS VIIRS — trazabilidad del compuesto anual día/noche.

Lista CADA imagen diaria (VNP21A1D día + VNP21A1N noche, Suomi-NPP) que cubre el AOI,
con fecha, hora de paso local, píxeles válidos tras el QC y fracción del AOI cubierta
(proxy inverso de nubosidad). Mismo formato que modis_scene_inventory.csv.

Salida: <ciudad>/lst_fina/viirs_scene_inventory.csv          (una fila por día)
        <ciudad>/lst_fina/viirs_scene_inventory_resumen.csv  (por año)

Uso:
    python run_viirs_inventory.py --city iquitos --y0 2012 --y1 2025
    python run_viirs_inventory.py --todas
"""

from __future__ import annotations

import argparse
import csv
import functools
import os

import ee

import config
from suhi_gee import gee_common as G

print = functools.partial(print, flush=True)

COL_VNP_DIA = "NASA/VIIRS/002/VNP21A1D"
COL_VNP_NOCHE = "NASA/VIIRS/002/VNP21A1N"
VIIRS_Y0 = 2012                      # VNP21A1 empieza el 2012-01-19

CIUDADES = ["iquitos", "pucallpa", "yurimaguas", "puerto_maldonado", "jaen",
            "bagua_grande", "la_merced", "rioja", "tarapoto", "moyobamba",
            "nueva_cajamarca", "satipo", "tocache", "tingo_maria", "chachapoyas"]

CAMPOS = ["fecha", "satelite", "hora_dia", "hora_noche",
          "px_valid_dia", "frac_dia", "px_valid_noche", "frac_noche"]


def _lst_valida(im):
    """LST con QC bueno: bits 0-1 de QC == 00 (calidad obligatoria 'good')."""
    qc = im.select("QC")
    buena = qc.bitwiseAnd(3).eq(0)
    return im.select("LST_1KM").multiply(0.02).updateMask(buena)


def _features(region, col_id, year, sufijo):
    start = ee.Date.fromYMD(year, 1, 1)
    col = (ee.ImageCollection(col_id).filterBounds(region)
           .filterDate(start, start.advance(1, "year")))

    def feat(im):
        lst = _lst_valida(im).rename("v")
        n = lst.reduceRegion(ee.Reducer.count(), region, config.SCALE_MODIS,
                             maxPixels=int(1e10), bestEffort=True).get("v")
        # OJO: a diferencia de MOD11A1 (Day/Night_view_time, que exige x0.1), en
        # VNP21A1 GEE ya devuelve View_Time en HORAS solares locales decimales
        # (comprobado: ~12.8-14.1 de dia, ~0.6-2.0 de noche). No reescalar.
        vt = im.select("View_Time").reduceRegion(
            ee.Reducer.mean(), region, config.SCALE_MODIS,
            maxPixels=int(1e10), bestEffort=True).get("View_Time")
        return ee.Feature(None, {
            "fecha": ee.Date(im.get("system:time_start")).format("YYYY-MM-dd"),
            "fase": sufijo, "px": n, "hora": vt})

    return col.map(feat)


def procesar(ciudad, y0, y1):
    aoi = G.load_aoi(ciudad)
    region = aoi.buffer(config.MODIS_BUFFER_M)
    npix = ee.Number(ee.Image.constant(1).reduceRegion(
        ee.Reducer.count(), region, config.SCALE_MODIS,
        maxPixels=int(1e10), bestEffort=True).values().get(0)).getInfo()
    print(f"{ciudad}: AOI (buffer 1 km) ~{npix:.0f} px")

    por_fecha, resumen = {}, []
    for year in range(max(y0, VIIRS_Y0), y1 + 1):
        fc = (_features(region, COL_VNP_DIA, year, "dia")
              .merge(_features(region, COL_VNP_NOCHE, year, "noche")))
        try:
            feats = fc.getInfo()["features"]
        except Exception as e:
            print(f"  {year}: FALLO {str(e)[:80]}")
            continue
        for f in feats:
            p = f["properties"]
            fecha = p.get("fecha")
            if not fecha:
                continue
            r = por_fecha.setdefault(fecha, {"fecha": fecha, "satelite": "Suomi-NPP",
                                             "hora_dia": None, "hora_noche": None,
                                             "px_valid_dia": 0, "frac_dia": 0.0,
                                             "px_valid_noche": 0, "frac_noche": 0.0})
            px = int(p.get("px") or 0)
            hora = round(p["hora"], 1) if p.get("hora") is not None else None
            if p.get("fase") == "dia":
                r["px_valid_dia"], r["frac_dia"], r["hora_dia"] = px, round(px / npix, 3), hora
            else:
                r["px_valid_noche"], r["frac_noche"], r["hora_noche"] = px, round(px / npix, 3), hora

        delanio = [r for k, r in por_fecha.items() if k.startswith(str(year))]
        nd = sum(1 for r in delanio if r["frac_dia"] > 0)
        nn = sum(1 for r in delanio if r["frac_noche"] > 0)
        fdm = sum(r["frac_dia"] for r in delanio) / max(len(delanio), 1)
        fnm = sum(r["frac_noche"] for r in delanio) / max(len(delanio), 1)
        resumen.append({"year": year, "n_imagenes": len(delanio),
                        "n_con_dia": nd, "n_con_noche": nn,
                        "frac_media_dia": round(fdm, 3), "frac_media_noche": round(fnm, 3)})
        print(f"  {year}: {len(delanio)} dias, con dato dia={nd} noche={nn}, "
              f"cobertura media dia={fdm:.2f} noche={fnm:.2f}")

    outdir = os.path.join(config.city_output_dir(ciudad), "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    fp = os.path.join(outdir, "viirs_scene_inventory.csv")
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=CAMPOS)
        wr.writeheader()
        wr.writerows([por_fecha[k] for k in sorted(por_fecha)])
    fr = os.path.join(outdir, "viirs_scene_inventory_resumen.csv")
    with open(fr, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=["year", "n_imagenes", "n_con_dia",
                                            "n_con_noche", "frac_media_dia", "frac_media_noche"])
        wr.writeheader()
        wr.writerows(resumen)
    print(f"  -> {fp}  ({len(por_fecha)} dias)")
    return len(por_fecha)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default=None)
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--y0", type=int, default=VIIRS_Y0)
    ap.add_argument("--y1", type=int, default=2025)
    a = ap.parse_args()
    G.init_ee()
    objetivo = CIUDADES if a.todas else [a.city or "iquitos"]
    total = 0
    for c in objetivo:
        try:
            total += procesar(c, a.y0, a.y1)
        except Exception as e:
            print(f"{c}: FALLO {str(e)[:150]}")
    print(f"\ntotal dias inventariados: {total}")


if __name__ == "__main__":
    main()
