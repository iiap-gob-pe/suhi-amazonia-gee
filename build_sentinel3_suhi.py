# -*- coding: utf-8 -*-
"""SUHI de Sentinel-3 SLSTR (1 km) por ciudad: inventario por pasada y producto.

SERIE PARALELA a las demas, nunca fusionada (9.1, 8.2 regla 4). Aporta dos cosas
que ninguna otra tiene a la vez:

  - la ventana V3 (noche temprana, ~21-22 h local) con CADENCIA DIARIA, cuando
    ASTER daba unas pocas noches usables por DECADA y ademas se cierra en 2021
    por la deriva de Terra (10.4);
  - la ventana V1 (~09-10 h) a 1 km, que junto a MODIS a ~13 h permite separar
    el efecto de la HORA del de la RESOLUCION, los dos ejes a los que 8.1
    identifica al estimador como sensible.

Mismo camino de calculo que MODIS 1 km: mascaras de 30 m agregadas por fraccion
de area y diferencia de medianas. Numerador: el PANEL impermeable
(`impermeable_max`), que es el que exige 10.5 para productos multianuales.

Uso:
    python build_sentinel3_suhi.py                     # las 15
    python build_sentinel3_suhi.py --ciudades iquitos
"""
from __future__ import annotations

import argparse
import csv
import functools
import glob
import io
import json
import os
import sys

import numpy as np
import xarray as xr

import config
from suhi_gee import sentinel3 as S3

print = functools.partial(print, flush=True)

COLS = ["fecha_utc", "anio", "hora_local", "fase", "frac_clara",
        "mediana_C", "px_urb", "px_bos", "suhi_C", "estado", "motivo"]


def procesa_ciudad(city, min_pasadas=10):
    d = os.path.join(config.city_output_dir(city), "sentinel3")
    files = sorted(f for f in glob.glob(os.path.join(d, "S3_SLSTR_LST_*.nc"))
                   if os.path.getsize(f) > 5000)
    if not files:
        print(f"  [{city:16}] sin descargas")
        return None

    cdir = config.city_output_dir(city)
    elev = config.elev_for_night_thresholds(city)
    # umbrales fisicos, los dos AJUSTADOS POR ALTITUD (7.9)
    piso_noche = config.night_lst_floor(elev)
    piso_dia = config.scene_lst_med_min(elev)
    um = bm = None
    filas = []

    for fp in files:
        ds = xr.open_dataset(fp)
        if um is None:
            tr, crs, w, h = S3.rejilla_nc(ds)
            fu = S3.fraccion_mascara(
                os.path.join(cdir, config.MASK_IMPERMEABLE_MAX), tr, crs, w, h)
            fb = S3.fraccion_mascara(
                os.path.join(cdir, config.MASK_BOSQUE_REF_FIJO), tr, crs, w, h)
            um, bm = fu >= S3.FRAC_URBANO, fb >= S3.FRAC_BOSQUE
            n_urb, n_bos = int(um.sum()), int(bm.sum())
            # Minimo POR PASADA adaptado al tamaño de la mascara: en una ciudad
            # con 6 celdas de bosque, exigir 10 con dato deja la serie vacia para
            # siempre. Se exige el minimo habitual o, si la mascara es menor,
            # TODAS sus celdas (10.1: 1-9 celdas = soporte debil, pero se reporta).
            min_u = max(1, min(S3.MIN_PX_URBANO, n_urb))
            min_b = max(1, min(S3.MIN_PX_BOSQUE, n_bos))

        for i in range(ds.sizes.get("t", 0)):
            sza = ds["sunZenithAngles"].isel(t=i).values.astype("float64")
            noche = S3.es_noche(sza)
            if noche is None:
                continue
            k = ds["LST"].isel(t=i).values.astype("float64")
            conf = ds["confidence_in"].isel(t=i).values.astype("float64")
            piso = piso_noche if noche else piso_dia
            c = S3.limpia_escena(k, conf, piso)

            clara = float(np.isfinite(c).mean())
            u = c[um & np.isfinite(c)]
            b = c[bm & np.isfinite(c)]
            ts = str(ds["t"].values[i])[:16]
            rec = {"fecha_utc": ts, "anio": int(ts[:4]),
                   "hora_local": (int(ts[11:13]) - 5) % 24,
                   "fase": "noche" if noche else "dia",
                   "frac_clara": round(clara, 3),
                   "mediana_C": (round(float(np.nanmedian(c)), 2)
                                 if clara else None),
                   "px_urb": int(u.size), "px_bos": int(b.size)}
            if clara < S3.MIN_FRAC_CLARA:
                rec.update(suhi_C=None, estado="excluida",
                           motivo="cobertura_clara_baja")
            elif u.size < min_u or b.size < min_b:
                rec.update(suhi_C=None, estado="excluida",
                           motivo="soporte_1km_insuficiente")
            else:
                rec.update(suhi_C=round(float(np.median(u) - np.median(b)), 3),
                           estado="usada", motivo="")
            filas.append(rec)
        ds.close()

    inv = os.path.join(d, "S3_SLSTR_suhi_pasadas.csv")
    with io.open(inv, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(filas)

    rep = {"city": city, "sensor": "Sentinel-3 SLSTR", "resolucion_m": 1000,
           "n_lotes": len(files), "n_pasadas": len(filas),
           "px_1km_urbano": n_urb, "px_1km_bosque": n_bos,
           "serie": "PARALELA (no fusionar con ASTER ni MODIS)"}
    if n_urb < S3.MIN_PX_URBANO or n_bos < S3.MIN_PX_BOSQUE:
        rep["estado"] = "no_resoluble_1km"

    for fase in ("noche", "dia"):
        v = [r for r in filas if r["fase"] == fase]
        us = [r["suhi_C"] for r in v if r["estado"] == "usada"]
        hs = [r["hora_local"] for r in v]
        b = {"n_pasadas": len(v), "n_usables": len(us)}
        if hs:
            b["hora_local_mediana"] = float(np.median(hs))
            b["hora_local_rango"] = [int(min(hs)), int(max(hs))]
        if len(us) >= min_pasadas:
            a = np.array(us)
            b.update(suhi_C=round(float(a.mean()), 3),
                     suhi_median_C=round(float(np.median(a)), 3),
                     sd_C=round(float(a.std(ddof=1)), 3),
                     error_tipico_C=round(float(a.std(ddof=1)
                                                / np.sqrt(a.size)), 4),
                     pct_positivas=round(100 * float((a > 0).mean()), 0),
                     por_anio={str(y): round(float(np.mean(
                         [r["suhi_C"] for r in v
                          if r["anio"] == y and r["estado"] == "usada"])), 3)
                         for y in sorted({r["anio"] for r in v})
                         if any(r["anio"] == y and r["estado"] == "usada"
                                for r in v)})
        else:
            b.update(suhi_C=None,
                     motivo=f"pasadas usables ({len(us)}) < minimo "
                            f"({min_pasadas})")
        rep[fase] = b

    with io.open(os.path.join(d, "S3_SLSTR_product.json"), "w",
                 encoding="utf-8") as fh:
        json.dump(rep, fh, indent=2, ensure_ascii=False)

    n = rep["noche"]
    dd = rep["dia"]
    print(f"  [{city:16}] px1km u/b {n_urb:4}/{n_bos:5} · "
          f"noche {n['n_usables']:4} usables "
          f"{('%+.2f' % n['suhi_C']) if n.get('suhi_C') is not None else '  -  '} C"
          f" · dia {dd['n_usables']:4} "
          f"{('%+.2f' % dd['suhi_C']) if dd.get('suhi_C') is not None else '  -  '} C")
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    args = ap.parse_args()
    # Universo del ESTUDIO, no la lista de procesamiento: las tres no
    # amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
    TODAS = config.ciudades_estudio()
    ciudades = args.ciudades or TODAS

    reps = []
    for c in ciudades:
        try:
            r = procesa_ciudad(c)
            if r:
                reps.append(r)
        except Exception as e:                        # noqa: BLE001
            print(f"  [{c:16}] FALLO: {type(e).__name__}: {str(e)[:140]}")

    if not reps:
        return 1
    out = os.path.join(config.OUTPUT_DIR, "sentinel3_suhi_multiciudad.csv")
    cols = ["ciudad", "px_1km_urbano", "px_1km_bosque",
            "noche_n_usables", "noche_suhi_C", "noche_sd_C", "noche_se_C",
            "noche_hora_mediana", "dia_n_usables", "dia_suhi_C", "dia_sd_C",
            "dia_se_C", "dia_hora_mediana"]
    with io.open(out, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        wr.writeheader()
        for r in reps:
            wr.writerow({
                "ciudad": r["city"],
                "px_1km_urbano": r["px_1km_urbano"],
                "px_1km_bosque": r["px_1km_bosque"],
                **{f"{f}_{k2}": r[f].get(k1)
                   for f in ("noche", "dia")
                   for k1, k2 in (("n_usables", "n_usables"),
                                  ("suhi_C", "suhi_C"), ("sd_C", "sd_C"),
                                  ("error_tipico_C", "se_C"),
                                  ("hora_local_mediana", "hora_mediana"))}})
    print(f"\n{len(reps)} ciudades -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
