# -*- coding: utf-8 -*-
"""Analisis de sensibilidad del umbral BUILT de Dynamic World (METODOLOGIA §3.5).

Por que existe: §3.5 adopta `BUILT > 0.3` para `urbano_t` describiendolo como
"calibrado para el periurbano amazonico", pero esa calibracion no estaba
documentada en ninguna parte -el documento remitia a un `manifest_delimitacion.json`
que no existe en el repositorio-. Este script produce la evidencia que faltaba,
con el MISMO diseno que `run_sensibilidad_ref_valle_seco.py` uso para el umbral
lenoso de §4.5: variar solo el umbral y medir que le pasa al area y al SUHI.

Que hace, por ciudad y para cada corte de BUILT:
  - deriva impermeable_t (built > u, solo apertura, sin rellenar huecos), que es
    el numerador fisico del SUHI (§4.2);
  - mide su area y la mediana de LST Landsat dentro de ella;
  - calcula el SUHI contra la MISMA mascara de bosque de referencia del disco,
    de modo que lo unico que cambia entre filas es el umbral.

Es local salvo la descarga de la mascara built por umbral: reutiliza la LST y las
mascaras fijas ya descargadas.

Criterio de lectura (el de §4.5): si la LST de la clase impermeable varia menos
que el disparador de 0.5 C entre umbrales, la definicion es estable y el valor
adoptado no condiciona el resultado; si varia mas, hay que justificar el corte.

Salida: sensibilidad_built_umbral.csv en la raiz de datos.

Uso:
    python run_sensibilidad_built.py --todas
    python run_sensibilidad_built.py --ciudades iquitos tarapoto --umbrales 0.2 0.3 0.4 0.5
"""

from __future__ import annotations

import argparse
import csv
import functools
import os
import time

import numpy as np
import rasterio
from scipy import ndimage

import config
from run_todas_ciudades import TODAS
from suhi_gee import dynamicworld as DW
from suhi_gee import gee_common as gc

print = functools.partial(print, flush=True)

UMBRALES = [0.2, 0.3, 0.4, 0.5]
ANIO = 2020          # ano con producto completo en las 15 ciudades


def _mediana_bajo(lst_fp: str, mask_fp: str):
    """(mediana de LST dentro de la mascara, area en ha, n pixeles)."""
    with rasterio.open(lst_fp) as d:
        lst = d.read(1, masked=True)
        tr_l, w_l, h_l = d.transform, d.width, d.height
    with rasterio.open(mask_fp) as d:
        m = d.read(1)
        px_ha = abs(d.transform.a * d.transform.e) / 1e4
        if (d.width, d.height) != (w_l, h_l):
            from rasterio.warp import reproject, Resampling
            dst = np.zeros((h_l, w_l), dtype="uint8")
            reproject(m, dst, src_transform=d.transform, src_crs=d.crs,
                      dst_transform=tr_l, dst_crs=d.crs,
                      resampling=Resampling.nearest)
            area_ha = float((m == 1).sum()) * px_ha
            m = dst
        else:
            area_ha = float((m == 1).sum()) * px_ha
    sel = (m == 1) & (~lst.mask)
    n = int(sel.sum())
    if n < 30:
        return None, round(area_ha, 1), n
    return round(float(np.ma.median(lst[sel])), 2), round(area_ha, 1), n


def procesa(city: str, umbrales, anio: int, tmpdir: str):
    root = config.city_output_dir(city)
    lst = os.path.join(root, str(anio), f"LST_landsat_{anio}.tif")
    bos = os.path.join(root, "mask_bosque_ref_fijo.tif")
    if not (os.path.isfile(lst) and os.path.isfile(bos)):
        print(f"  [{city}] falta LST {anio} o bosque_ref -> omitido")
        return []
    ref_c, ref_ha, ref_n = _mediana_bajo(lst, bos)
    if ref_c is None:
        print(f"  [{city}] referencia sin soporte -> omitido")
        return []

    aoi = gc.load_aoi(city)
    filas = []
    for u in umbrales:
        fp = os.path.join(tmpdir, f"{city}_built_{u}.tif")
        # mismo camino que el pipeline: built > u, unmask(0), apertura sin relleno
        built = DW.dw_composite(aoi, anio).select("built")
        gc.download_image(built.gt(u).unmask(0).rename("impermeable"), aoi,
                          config.SCALE_DW, fp, as_byte=True)
        with rasterio.open(fp) as d:
            a = d.read(1)
            prof = d.profile
        imp = ndimage.binary_opening(a == 1, iterations=1)
        with rasterio.open(fp, "w", **prof) as d:
            d.write(np.where(imp, 1, 0).astype("uint8"), 1)
        urb_c, urb_ha, urb_n = _mediana_bajo(lst, fp)
        suhi = round(urb_c - ref_c, 2) if urb_c is not None else None
        filas.append(dict(ciudad=city, anio=anio, umbral_built=u,
                          area_impermeable_ha=urb_ha, n_px_impermeable=urb_n,
                          lst_impermeable_C=urb_c, area_bosque_ref_ha=ref_ha,
                          lst_bosque_ref_C=ref_c, suhi_C=suhi))
        print(f"  [{city}] built>{u}: {urb_ha:>9.0f} ha  "
              f"LST={urb_c}  SUHI={suhi}")
    if filas:
        vals = [f["lst_impermeable_C"] for f in filas if f["lst_impermeable_C"]]
        rango = round(max(vals) - min(vals), 2) if vals else None
        for f in filas:
            f["rango_lst_entre_umbrales_C"] = rango
            f["estable"] = (rango is not None and rango < 0.5)
        print(f"  [{city}] rango de LST impermeable entre umbrales: {rango} C "
              f"-> {'ESTABLE' if rango is not None and rango < 0.5 else 'SENSIBLE'}")
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--umbrales", type=float, nargs="+", default=UMBRALES)
    ap.add_argument("--anio", type=int, default=ANIO)
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    import tempfile
    tmpdir = os.path.join(tempfile.gettempdir(), "sensibilidad_built")
    os.makedirs(tmpdir, exist_ok=True)
    gc.init_ee()
    t0 = time.time()
    filas = []
    for i, c in enumerate(ciudades, 1):
        print(f"[{i}/{len(ciudades)}] {c}")
        try:
            filas += procesa(c, args.umbrales, args.anio, tmpdir)
        except Exception as e:                          # noqa: BLE001
            print(f"  [{c}] FALLO {type(e).__name__}: {e}")

    if not filas:
        raise SystemExit("sin resultados")
    out = os.path.join(config.OUTPUT_DIR, "sensibilidad_built_umbral.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)

    rangos = sorted({(f["ciudad"], f["rango_lst_entre_umbrales_C"]) for f in filas})
    estables = sum(1 for _c, r in rangos if r is not None and r < 0.5)
    print(f"\n{len(filas)} filas -> {out}  ({(time.time()-t0)/60:.1f} min)")
    print(f"ciudades con definicion ESTABLE (rango < 0.5 C): {estables}/{len(rangos)}")
    for c, r in rangos:
        print(f"  {c:18} rango {r} C")


if __name__ == "__main__":
    main()
