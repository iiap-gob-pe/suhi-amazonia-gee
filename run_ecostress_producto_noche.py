"""PRODUCTO NOCTURNO DIRECTO — LST noche fina 70 m desde ECOSTRESS (medicion real,
NO downscaling). Es la via recomendada para la noche: el downscaling nocturno tiene
techo bajo por falta de senal (ver METODOLOGIA §9.4), asi que la mejor LST nocturna
fina es el compuesto climatologico ROBUSTO de ECOSTRESS.

Genera:
  - <ciudad>/lst_fina/ECOSTRESS_night_product_70m.tif   (LST noche 70 m, C)
  - <ciudad>/lst_fina/ECOSTRESS_night_coverage.tif       (n escenas limpias/pixel)
  - <ciudad>/lst_fina/ECOSTRESS_night_product.json       (reporte + SUHI nocturno)

El SUHI nocturno se mide DIRECTAMENTE (mediana urbano_max - mediana bosque_ref) sobre
el producto, usando las mascaras fijas del pipeline principal.

Uso:
    python run_ecostress_producto_noche.py --city iquitos --hour-window 0 3
"""

from __future__ import annotations

import argparse
import json
import os

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

import glob
import re

import config
from run_ecostress_validar import (_target_grid, _accumulate_ecostress,
                                    _local_hour, _in_window)
from rasterio.warp import reproject as _reproject


def _night_anomaly_composite(eco_dir, crs, tr, w, h, hwin, scene_med_range,
                             min_scenes, urban_mask=None, min_urban_cov=0.0,
                             forest_mask=None):
    """Compuesto por ANOMALIAS agrupando por NOCHE (no por tile). Cada noche se
    mosaica, se normaliza restando su mediana espacial (elimina el nivel absoluto
    noche-a-noche: meteo/angulo/calibracion), y se compone la MEDIANA de anomalias.
    Devuelve (comp_C, count, ref_median, per_night). Corrige el artefacto de
    mosaiquear noches de niveles distintos (zonas 'frias/calientes' que en realidad
    son solo distinta noche, no distinta infraestructura)."""
    def _date(f):
        return re.search(r"_(\d{8})T", f).group(1)

    def _to_grid(a, st, sc):
        dst = np.full((h, w), np.nan, "float32")
        _reproject(a, dst, src_transform=st, src_crs=sc, dst_transform=tr, dst_crs=crs,
                   resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
        return dst

    by_date, hours = {}, {}
    for lf in glob.glob(os.path.join(eco_dir, "*_LST.tif")):
        lh = _local_hour(lf)
        if not _in_window(lh, *hwin):
            continue
        cf = lf.replace("_LST.tif", "_cloud.tif")
        with rasterio.open(lf) as d:
            lst = d.read(1).astype("float32"); st, sc = d.transform, d.crs
        m = np.isfinite(lst) & (lst > 250) & (lst < 330)
        if os.path.exists(cf):
            with rasterio.open(cf) as d:
                m &= (d.read(1) != 1)
        if m.sum() < 2000:
            continue
        dt = _date(lf)
        by_date.setdefault(dt, []).append(
            _to_grid(np.where(m, lst - 273.15, np.nan).astype("float32"), st, sc))
        hours.setdefault(dt, lh)

    npix = w * h
    anoms, levels, per_night, inventory = [], [], [], []
    for dt, gs in sorted(by_date.items()):
        g = np.nanmean(np.stack(gs), axis=0)
        clear = int(np.isfinite(g).sum())
        rec = {"fecha": f"{dt[0:4]}-{dt[4:6]}-{dt[6:8]}", "hora_local": hours.get(dt),
               "n_tiles": len(gs), "px_claros": clear,
               "frac_clara_aoi": round(clear / npix, 3)}
        if clear < 5000:
            rec.update(estado="excluida", motivo="cobertura_clara_baja")
            inventory.append(rec); continue
        smed = float(np.nanmedian(g))
        rec["mediana_C"] = round(smed, 2)
        if not (scene_med_range[0] <= smed <= scene_med_range[1]):
            rec.update(estado="excluida", motivo="mediana_anomala_nube/haze")
            inventory.append(rec); continue
        cov = ((urban_mask & np.isfinite(g)).sum() / max(urban_mask.sum(), 1)
               if urban_mask is not None else 1.0)
        rec["cob_urbana"] = round(cov, 2)
        if forest_mask is not None:
            u = g[urban_mask & np.isfinite(g)]; b = g[forest_mask & np.isfinite(g)]
            rec["suhi_C"] = (round(float(np.median(u) - np.median(b)), 2)
                             if (u.size > 30 and b.size > 100) else None)
        if urban_mask is not None and min_urban_cov > 0 and cov < min_urban_cov:
            rec.update(estado="parcial", motivo="cobertura_urbana_insuficiente")
            inventory.append(rec); continue
        rec.update(estado="usada", motivo="ok")
        anoms.append(g - smed); levels.append(smed)
        per_night.append((dt, smed)); inventory.append(rec)
    if not anoms:
        return np.full((h, w), np.nan), np.zeros((h, w)), np.nan, per_night, inventory
    stack = np.stack(anoms)
    count = np.isfinite(stack).sum(axis=0)
    comp_anom = np.nanmedian(stack, axis=0)
    comp_anom = np.where(count >= min_scenes, comp_anom, np.nan)
    ref = float(np.median(levels))        # nivel de referencia (mediana de niveles)
    return comp_anom + ref, count, ref, per_night, inventory


def _mask_to_grid(fp, crs, tr, w, h):
    with rasterio.open(fp) as d:
        a = d.read(1); nod = d.nodata; sc, st = d.crs, d.transform
    m = (a == 1).astype("float32")
    if nod is not None:
        m[a == nod] = np.nan
    dst = np.full((h, w), np.nan, "float32")
    reproject(m, dst, src_transform=st, src_crs=sc, dst_transform=tr, dst_crs=crs,
              resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
    return dst >= 0.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--hour-window", type=int, nargs=2, default=[0, 3])
    ap.add_argument("--scene-med-range", type=float, nargs=2, default=None,
                    help="rango de mediana de escena (C). Por defecto se ajusta por "
                         "la altitud de la ciudad (tierra baja: 20-24)")
    ap.add_argument("--min-scenes", type=int, default=2,
                    help="minimo de noches limpias por pixel (descarta outliers de 1 obs)")
    ap.add_argument("--mode", choices=["anomaly", "raw"], default="anomaly",
                    help="anomaly=normaliza cada noche por su mediana (recomendado, quita "
                         "el artefacto de mezclar noches de niveles distintos); raw=valores crudos")
    ap.add_argument("--min-urban-cov", type=float, default=0.85,
                    help="fraccion minima del urbano que una noche debe cubrir (evita "
                         "'slivers' no representativos que diluyen el SUHI nocturno)")
    args = ap.parse_args()

    # Rango de mediana de escena AJUSTADO POR ALTITUD: el rango 20-24 C se calibro
    # en tierra baja y descartaria todas las noches de una ciudad de altura, donde
    # la LST nocturna es genuinamente mas fria (gradiente ambiental ~6.5 C/km).
    elev_m = config.elev_for_night_thresholds(args.city)
    if args.scene_med_range is None:
        args.scene_med_range = list(config.night_scene_med_range(
            elev_m, base=config.ECOSTRESS_SCENE_MED_RANGE_C))
    print(f"[{args.city}] elevacion AOI ~{elev_m if elev_m is None else round(elev_m)} m "
          f"-> mediana escena aceptable {args.scene_med_range[0]:.1f}-"
          f"{args.scene_med_range[1]:.1f} C", flush=True)

    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    ecodir = os.path.join(config.city_output_dir(args.city), "ecostress")
    cdir = config.city_output_dir(args.city)
    os.makedirs(outdir, exist_ok=True)   # la noche puede correr antes que el dia (E7)
    # grilla 70 m anclada al producto fino existente (o al AOI si no hay). Solo se
    # usan bounds+CRS, asi que cualquier raster 10 m del AOI sirve; mask_urbano_max
    # (FASE 1) existe siempre y evita depender del export E7-noche (dia-solo).
    ref = os.path.join(outdir, "LST_night_10m_2020.tif")
    if not os.path.exists(ref):
        ref = os.path.join(cdir, config.MASK_URBANO_MAX)
    crs, tr, w, h = _target_grid(ref, 70.0)

    # mascaras (urbano/bosque/agua) — el urbano se usa tambien para exigir
    # cobertura. Desde el 2026-12-09 son las MapBiomas (config), no las de DW.
    um_fp = os.path.join(cdir, config.MASK_URBANO_MAX)
    br_fp = os.path.join(cdir, config.MASK_BOSQUE_REF_FIJO)
    um = _mask_to_grid(um_fp, crs, tr, w, h) if os.path.exists(um_fp) else None
    br = _mask_to_grid(br_fp, crs, tr, w, h) if os.path.exists(br_fp) else None

    if args.mode == "anomaly":
        comp, cnt, refc, per_night, inventory = _night_anomaly_composite(
            ecodir, crs, tr, w, h, tuple(args.hour_window),
            tuple(args.scene_med_range), args.min_scenes,
            urban_mask=um, min_urban_cov=args.min_urban_cov, forest_mask=br)
        used = len(per_night); total = len(inventory)
        print(f"NOCHES: {total} en ventana; usadas (cobertura completa)={used}  "
              f"nivel de referencia={refc:.2f} C")
        import csv as _csv
        inv_fp = os.path.join(outdir, "ECOSTRESS_night_inventory.csv")
        cols = ["fecha", "hora_local", "n_tiles", "px_claros", "frac_clara_aoi",
                "mediana_C", "cob_urbana", "suhi_C", "estado", "motivo"]
        with open(inv_fp, "w", newline="", encoding="utf-8") as fh:
            wr = _csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            wr.writeheader(); wr.writerows(inventory)
        print(f"  inventario -> {inv_fp}")
    else:
        comp, cnt, used, total = _accumulate_ecostress(
            ecodir, crs, tr, w, h, tuple(args.hour_window),
            scene_med_range=tuple(args.scene_med_range))
        comp = np.where(cnt >= args.min_scenes, comp, np.nan)
    cov = np.isfinite(comp)
    print(f"modo={args.mode}  cobertura: {100*cov.mean():.1f}%  "
          f"solapamiento max {int(cnt.max())}")
    if not cov.any():   # ciudad hipernubosa (p.ej. chachapoyas): 0 noches usables
        print("sin noches de cobertura completa en la ventana -> no hay producto ECOSTRESS")
        report = {"city": args.city, "hour_window": args.hour_window,
                  "scenes_used": used, "scenes_considered": total, "coverage_pct": 0.0,
                  "suhi_night_C": None,
                  "motivo": "sin noches de cobertura completa (nubosidad)"}
        with open(os.path.join(outdir, "ECOSTRESS_night_product.json"), "w",
                  encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, ensure_ascii=False)
        print(f"reporte -> {os.path.join(outdir, 'ECOSTRESS_night_product.json')}")
        return
    ev = comp[cov]
    print(f"LST noche producto: med={np.median(ev):.2f} mean={ev.mean():.2f} "
          f"p05={np.percentile(ev,5):.2f} p95={np.percentile(ev,95):.2f} C")

    # SUHI nocturno DIRECTO (mediana urbano - mediana bosque)
    report = {"city": args.city, "hour_window": args.hour_window,
              "scenes_used": used, "scenes_considered": total,
              "coverage_pct": round(100 * float(cov.mean()), 1),
              "lst_median_C": round(float(np.median(ev)), 2),
              "lst_p05_C": round(float(np.percentile(ev, 5)), 2),
              "lst_p95_C": round(float(np.percentile(ev, 95)), 2)}
    if um is not None and br is not None:
        u = comp[cov & um]; b = comp[cov & br]
        if u.size > 20 and b.size > 20:
            suhi = float(np.median(u) - np.median(b))
            report.update(suhi_night_C=round(suhi, 2),
                          urban_median_C=round(float(np.median(u)), 2),
                          forest_median_C=round(float(np.median(b)), 2),
                          urban_px=int(u.size), forest_px=int(b.size),
                          min_urban_cov=args.min_urban_cov, mode=args.mode)
            print(f"SUHI NOCTURNO DIRECTO: {suhi:+.2f} C "
                  f"(urbano {np.median(u):.2f} / bosque {np.median(b):.2f}; "
                  f"n_urb={u.size}, n_bos={b.size})")
        else:
            print("cobertura insuficiente bajo mascaras para SUHI "
                  f"(urb={u.size}, bos={b.size})")
    else:
        print("faltan mascaras urbano/bosque; sin SUHI directo")

    # escribir productos
    prod_fp = os.path.join(outdir, "ECOSTRESS_night_product_70m.tif")
    cov_fp = os.path.join(outdir, "ECOSTRESS_night_coverage.tif")
    prof = dict(driver="GTiff", height=h, width=w, count=1, crs=crs, transform=tr,
                compress="deflate")
    with rasterio.open(prod_fp, "w", dtype="float32", nodata=-9999, **prof) as d:
        d.write(np.where(cov, comp, -9999).astype("float32"), 1)
        d.set_band_description(1, "LST_night_C")
    with rasterio.open(cov_fp, "w", dtype="int16", nodata=0, **prof) as d:
        d.write(cnt.astype("int16"), 1)
        d.set_band_description(1, "n_scenes")
    with open(os.path.join(outdir, "ECOSTRESS_night_product.json"), "w",
              encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
    print(f"\nproducto -> {prod_fp}\ncobertura -> {cov_fp}\nreporte -> "
          f"{os.path.join(outdir, 'ECOSTRESS_night_product.json')}")


if __name__ == "__main__":
    main()
