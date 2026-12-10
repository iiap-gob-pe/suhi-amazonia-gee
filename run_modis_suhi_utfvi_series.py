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
import numpy as np
import rasterio

from suhi_gee import gee_common as G
from suhi_gee import rejilla as RJ
from suhi_gee import modis as M

print = functools.partial(print, flush=True)

CLS = [(c, lab) for c, lab, _lo, _hi in config.UTFVI_CLASSES]


def _num(v):
    return float(v) if v is not None else None


def _median(img, mask, region, scale=config.SCALE_MODIS):
    v = img.updateMask(mask).reduceRegion(
        ee.Reducer.median(), region, scale, maxPixels=int(1e12),
        bestEffort=True, tileScale=16).values().get(0)
    return ee.Number(v)


def _count(img, mask, region, scale=config.SCALE_MODIS):
    """Nº de pixeles de la grilla del sensor con dato dentro de la mascara."""
    v = img.updateMask(mask).reduceRegion(
        ee.Reducer.count(), region, scale, maxPixels=int(1e12),
        bestEffort=True, tileScale=16).values().get(0)
    return ee.Number(v)


def _utfvi_classes(img, land, region, scale=config.SCALE_MODIS):
    """Devuelve (utfvi_min, utfvi_max, {clase: fraccion%}) sobre tierra."""
    lst_k = img.updateMask(land).add(273.15)
    mean_k = ee.Number(lst_k.reduceRegion(
        ee.Reducer.mean(), region, scale, maxPixels=int(1e12),
        bestEffort=True, tileScale=16).values().get(0))
    idx = lst_k.subtract(mean_k).divide(mean_k)
    cls = ee.Image(0)
    for code, _lab, lo, hi in config.UTFVI_CLASSES:
        cls = cls.where(idx.gte(lo).And(idx.lt(hi)), code)
    cls = cls.updateMask(idx.mask()).rename("utfvi_cls")
    hist = cls.reduceRegion(ee.Reducer.frequencyHistogram(), region, scale,
                            maxPixels=int(1e12), bestEffort=True, tileScale=16)
    return idx, hist


def _utfvi_local(arr_c, land):
    """Histograma de clases UTFVI sobre tierra, calculado en local.

    UTFVI = (LST_K - media_K) / media_K, con la media tomada SOBRE TIERRA: el
    agua invierte su papel termico y sesgaria la referencia (10.5).
    """
    k = arr_c + 273.15
    ok = np.isfinite(k) & land
    if not ok.any():
        return {}
    idx = (k - float(np.mean(k[ok]))) / float(np.mean(k[ok]))
    return {code: int((ok & (idx >= lo) & (idx < hi)).sum())
            for code, _lab, lo, hi in config.UTFVI_CLASSES}


def _lee(fp, banda):
    """Banda de un GeoTIFF descargado, con nodata a NaN."""
    with rasterio.open(fp) as d:
        a = d.read(banda).astype("float64")
        if d.nodata is not None:
            a[a == d.nodata] = np.nan
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--y0", type=int, default=2000)
    ap.add_argument("--y1", type=int, default=2025)
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    region = aoi.buffer(config.MODIS_BUFFER_M)

    # DYNAMIC WORLD FUERA (2026-12-09). Aqui habia dos llamadas a DW:
    #   - `DW.build_fixed_masks(...)`, cuyo resultado NO se usaba en ningun sitio:
    #     las mascaras del calculo se leen en local con RJ.mascaras_1km. Era un
    #     viaje al servidor por nada.
    #   - el agua fija (`water > 0.5` del compuesto DW de estacion seca), que si
    #     se usa, para excluir cuerpos de agua del UTFVI. Pasa a ser la clase 33
    #     de MapBiomas en al menos la mitad de los anos
    #     (build_mascaras_mapbiomas_fijas.py --fase agua), agregada a la rejilla
    #     de 1 km por fraccion de area como el resto de mascaras.

    # SOPORTE EN LA GRILLA DE 1 km. Una mascara de 10 m puede tener area suficiente
    # a 30 m y aun asi NO estar resuelta a 1 km (nucleo urbano pequeño, referencia
    # fragmentada de valle seco). Se mide antes de iterar 26 años: si falta soporte,
    # se dice explicitamente en vez de devolver una serie vacia.
    # FRACCION DE AREA, no presencia (10.1). El calculo va EN LOCAL: en GEE,
    # reduceResolution de 30 m a 1 km sobre el compuesto de DW agota la memoria
    # de usuario, y subir la escala intermedia sesga la fraccion al alza. Las
    # mascaras de 30 m ya estan en disco y el AOI a 1 km son ~40x40 celdas.
    # La via server-side queda documentada en G.mask_fraccion_sensor y en 10.1.
    cdir = config.city_output_dir(args.city)
    moddir = os.path.join(cdir, "modis_1km")
    os.makedirs(moddir, exist_ok=True)

    fp_probe = os.path.join(moddir, "annual_2020.tif")
    if not os.path.exists(fp_probe):
        G.download_image(M.annual_daynight(aoi, 2020)
                         .select(["LST_day", "LST_night", "count_day"]),
                         region, config.SCALE_MODIS, fp_probe)

    tr, crs, w, h = RJ.grid_de_raster(fp_probe)
    um_a, bm_a, n_urb, n_bos = RJ.mascaras_1km(cdir, tr, crs, w, h)
    # Tierra = celda de 1 km con menos de la mitad de su area en agua estable
    # MapBiomas. Si la mascara no esta, se trata todo como tierra y se declara:
    # callarselo meteria los rios en el UTFVI sin que se notara.
    fp_agua = os.path.join(cdir, "mask_agua_mb.tif")
    if os.path.isfile(fp_agua):
        land_a = RJ.fraccion_mascara(fp_agua, tr, crs, w, h) < 0.5
    else:
        land_a = np.ones((h, w), dtype=bool)
        print("  OJO: sin mask_agua_mb.tif; el UTFVI de 1 km NO excluye agua")
    debil = [k for k, n in (("urbano", n_urb), ("bosque_ref", n_bos))
             if 0 < n < config.MIN_PX_1KM]
    print(f"soporte a 1 km: urbano={n_urb} px, bosque_ref={n_bos} px"
          + (f"  [DEBIL: {', '.join(debil)}]" if debil else ""))
    outdir = os.path.join(cdir, "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    # 10.1: SOLO cero celdas es "no resoluble". Con 1-9 la serie SI se reporta,
    # marcada como soporte debil, y es el lector quien decide. Endurecerlo a <10
    # tiraba ciudades por una celda de diferencia segun el alineamiento de la
    # rejilla (Tocache: 10 celdas urbanas en la rejilla de Sentinel-3, 9 en la de
    # MODIS), que es un artefacto y no un resultado.
    if n_urb == 0 or n_bos == 0:
        falta = "urbano" if n_urb == 0 else "bosque_ref"
        nota = (f"{args.city}: la mascara '{falta}' no tiene NINGUNA celda de "
                f"1 km cubierta al {100 * config.FRAC_1KM_BOSQUE:.0f}% "
                f"(urbano={n_urb}, bosque_ref={n_bos}) -> MODIS no resuelve esta "
                f"ciudad. El SUHI dia/noche debe "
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
            fp = os.path.join(moddir, f"annual_{year}.tif")
            if not os.path.exists(fp):
                G.download_image(M.annual_daynight(aoi, year)
                                 .select(["LST_day", "LST_night", "count_day"]),
                                 region, config.SCALE_MODIS, fp)
            nday = float(np.nanmean(_lee(fp, 3)))
            row = {"year": year,
                   "n_obs_day": round(nday, 0) if np.isfinite(nday) else None}
            for phase, banda in [("day", 1), ("night", 2)]:
                arr = _lee(fp, banda)
                suhi, u, b = RJ.suhi_local(arr, um_a, bm_a)
                row[f"suhi_{phase}"] = round(suhi, 2) if suhi is not None else None
                row[f"urb_{phase}"] = round(u, 2) if u is not None else None
                row[f"bos_{phase}"] = round(b, 2) if b is not None else None
                h = _utfvi_local(arr, land_a)
                tot = sum(h.values()) or 1.0
                for code, lab in CLS:
                    row[f"utfvi_{phase}_{code}"] = round(
                        100 * h.get(code, 0) / tot, 1)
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
