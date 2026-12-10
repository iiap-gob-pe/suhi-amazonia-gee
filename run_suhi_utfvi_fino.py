"""SUHI (anomalia) y UTFVI sobre los productos LST FINOS, con las MISMAS definiciones
de la metodologia original (v4.5 §11.1): el SUHI PRINCIPAL se mide sobre la superficie
IMPERMEABLE del ano (impermeable_t), no sobre el poligono urbano relleno.

  SUHI_expansion = mediana(LST | impermeable_t)   - mediana(LST | bosque_ref)  (PRINCIPAL, Metodo A)
  SUHI_expfija   = mediana(LST | impermeable_max) - mediana(LST | bosque_ref)  (numerador FIJO: comparacion dia/noche)
  SUHI_panel     = mediana(LST | urbano_max)     - mediana(LST | bosque_ref)   (diagnostico de panel)
  SUHI_C_p95     = P95(LST | impermeable_t)       - P50(LST | bosque_ref)       (contraste extremo, Metodo C)
  UTFVI          = (LST_K - media_K) / media_K,  clasificado (Zhang 2006)

Se reportan AMBAS (expansion y panel): impermeable_t es el numerador fisico anual; urbano_max
es el panel espacial fijo, clave para tendencias multidecadales (el error de extension anual
se cancela). El agua queda excluida por construccion (impermeable = built; bosque_ref excluye agua).

Procesa TODOS los anos con producto fino (E7/E4 dia) usando la mascara impermeable del MISMO ano;
la noche (climatologica) usa el PANEL impermeable (union de impermeable_<ano>).

Uso:
    python run_suhi_utfvi_fino.py --city iquitos            # todos los anos disponibles
    python run_suhi_utfvi_fino.py --city iquitos --tags dia_E7_2020
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

import config


def _mask_on(mask_fp, ref_ds):
    with rasterio.open(mask_fp) as d:
        a = d.read(1); nod = d.nodata; sc, st = d.crs, d.transform
    m = (a == 1).astype("float32")
    if nod is not None:
        m[a == nod] = np.nan
    dst = np.full((ref_ds.height, ref_ds.width), np.nan, "float32")
    reproject(m, dst, src_transform=st, src_crs=sc,
              dst_transform=ref_ds.transform, dst_crs=ref_ds.crs,
              resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
    return dst >= 0.5


def _save(fp, arr, ref_ds, band_names, dtype="float32", nodata=-9999):
    prof = ref_ds.profile.copy()
    prof.update(count=arr.shape[0], dtype=dtype, nodata=nodata, compress="deflate")
    try:
        target = fp
        with rasterio.open(target, "w", **prof) as d:
            d.write(arr.astype(dtype))
            for i, bn in enumerate(band_names, 1):
                d.set_band_description(i, bn)
    except Exception:
        target = fp.replace(".tif", "_v2.tif")
        with rasterio.open(target, "w", **prof) as d:
            d.write(arr.astype(dtype))
            for i, bn in enumerate(band_names, 1):
                d.set_band_description(i, bn)
        print(f"   (OJO: {os.path.basename(fp)} bloqueado -> {os.path.basename(target)})")


RX_IMPERMEABLE_ANUAL = re.compile(r"mask_impermeable_(\d{4})\.tif$")


def _impermeable_panel(cdir):
    """Panel impermeable = union (max) de mask_impermeable_<ano>.tif. Cachea a
    mask_impermeable_max.tif (grilla del primero). Devuelve la ruta o None.

    OJO con el patron. El glob `mask_impermeable_*.tif` capturaba tambien
    `mask_impermeable_mb_<ano>.tif`, la version MapBiomas de 30 m, que lleva
    sufijo precisamente para NO confundirse con el numerador canonico. Mientras
    las mascaras `_mb` no existieron el error fue inocuo; en cuanto existen, el
    panel se infla con una fuente distinta y a otra resolucion. Se exige ahora
    que el nombre acabe en cuatro digitos y la extension, que es lo que
    distingue al canonico. En 1985-2015 ese canonico ES MapBiomas, porque
    Dynamic World no existe y `build_mapbiomas_series` lo copia a ese nombre:
    eso es deliberado y no contradice la regla.
    """
    fps = sorted(f for f in glob.glob(os.path.join(cdir, "*",
                                                   "mask_impermeable_*.tif"))
                 if RX_IMPERMEABLE_ANUAL.search(os.path.basename(f)))
    if not fps:
        return None
    out = os.path.join(cdir, "mask_impermeable_max.tif")
    with rasterio.open(fps[0]) as d0:
        prof = d0.profile.copy(); H, W = d0.height, d0.width
        acc = (d0.read(1) == 1)
    for fp in fps[1:]:
        with rasterio.open(fp) as d:
            a = d.read(1, out_shape=(H, W), resampling=Resampling.nearest)
        acc |= (a == 1)
    prof.update(dtype="uint8", nodata=255, count=1, compress="deflate")
    with rasterio.open(out, "w", **prof) as d:
        d.write(acc.astype("uint8"), 1); d.set_band_description(1, "impermeable_max")
    return out


def procesar(lst_fp, tag, imp_fp, imp_fija_fp, umax_fp, br_fp, outdir):
    """Calcula SUHI expansion (impermeable_t) + expansion FIJA (impermeable_max)
    + panel (urbano_max) + C + UTFVI.

    `SUHI_expfija_C` existe para HOMOGENEIZAR el numerador entre productos: el
    dia usa la impermeable del ano y la noche es climatologica, asi que solo el
    numerador fijo permite comparar dia contra noche sin confundir el efecto de
    la mascara con el efecto fisico (metodologia §5.2).
    """
    with rasterio.open(lst_fp) as ds:
        lst = ds.read(1).astype("float64"); nod = ds.nodata
        valid = np.isfinite(lst) & (lst != nod) & (lst > -50) & (lst < 70)
        br = _mask_on(br_fp, ds)
        imp = _mask_on(imp_fp, ds) if (imp_fp and os.path.exists(imp_fp)) else None
        impf = (_mask_on(imp_fija_fp, ds)
                if (imp_fija_fp and os.path.exists(imp_fija_fp)) else None)
        umax = _mask_on(umax_fp, ds) if os.path.exists(umax_fp) else None

        def med(mk):
            v = lst[valid & mk]
            return float(np.median(v)) if v.size > 20 else np.nan
        def p95(mk):
            v = lst[valid & mk]
            return float(np.percentile(v, 95)) if v.size > 20 else np.nan

        ref_med = med(br) if br is not None else np.nan
        imp_med = med(imp) if imp is not None else np.nan
        impf_med = med(impf) if impf is not None else np.nan
        umax_med = med(umax) if umax is not None else np.nan
        suhi_exp = imp_med - ref_med
        suhi_expfija = impf_med - ref_med
        suhi_panel = umax_med - ref_med
        suhi_c = (p95(imp) - ref_med) if imp is not None else np.nan

        # anomalia (respecto de bosque_ref) + UTFVI (respecto de media AOI, en K)
        suhi_anom = np.where(valid, lst - ref_med, -9999)
        lst_k = lst + 273.15
        mean_k = float(np.mean(lst_k[valid]))
        utfvi = np.where(valid, (lst_k - mean_k) / mean_k, np.nan)
        cls = np.zeros_like(utfvi)
        for code, _lab, lo, hi in config.UTFVI_CLASSES:
            cls = np.where(valid & (utfvi >= lo) & (utfvi < hi), code, cls)
        _save(os.path.join(outdir, f"SUHI_anom_{tag}.tif"), suhi_anom[None], ds, ["SUHI_anom_C"])
        _save(os.path.join(outdir, f"UTFVI_{tag}.tif"),
              np.stack([np.where(valid, utfvi, -9999), np.where(valid, cls, -9999)]),
              ds, ["UTFVI", "UTFVI_class"])

        nvalid = int(valid.sum())
        classdist = {f"{c}_{l}": round(100 * np.sum(valid & (cls == c)) / nvalid, 1)
                     for c, l, _lo, _hi in config.UTFVI_CLASSES}
        # % de estres (clases 4-6) DENTRO de la impermeable (estres urbano real)
        estres = None
        if imp is not None and (valid & imp).sum() > 20:
            iv = valid & imp
            estres = round(100 * np.sum(iv & (cls >= 4)) / int(iv.sum()), 1)
        return {
            "tag": tag, "lst_file": os.path.basename(lst_fp),
            "res_m": round(ds.res[0], 1), "n_valid_px": nvalid,
            "ref_forest_median_C": round(ref_med, 2) if np.isfinite(ref_med) else None,
            "impermeable_median_C": round(imp_med, 2) if np.isfinite(imp_med) else None,
            "impermeable_max_median_C": round(impf_med, 2) if np.isfinite(impf_med) else None,
            "urbano_max_median_C": round(umax_med, 2) if np.isfinite(umax_med) else None,
            "SUHI_expansion_C": round(suhi_exp, 2) if np.isfinite(suhi_exp) else None,
            "SUHI_expfija_C": round(suhi_expfija, 2) if np.isfinite(suhi_expfija) else None,
            "SUHI_panel_C": round(suhi_panel, 2) if np.isfinite(suhi_panel) else None,
            "SUHI_C_p95_C": round(suhi_c, 2) if np.isfinite(suhi_c) else None,
            "n_px_impermeable": int((valid & imp).sum()) if imp is not None else 0,
            "n_px_impermeable_max": int((valid & impf).sum()) if impf is not None else 0,
            "n_px_urbano_max": int((valid & umax).sum()) if umax is not None else 0,
            "utfvi_class_pct": classdist,
            "utfvi_estres_urbano_pct": estres,
        }


def _year_of(fname):
    m = re.search(r"_(\d{4})\.tif$", fname)
    return int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--tags", nargs="+", default=None)
    args = ap.parse_args()
    cdir = config.city_output_dir(args.city)
    outdir = os.path.join(cdir, "lst_fina")
    # MASCARAS MapBiomas (config, decision del 2026-12-09): ningun dato del
    # estudio depende de Dynamic World. Antes aqui entraban las tres de DW -el
    # panel urbano, el bosque congelado y, por `_impermeable_panel`, la union de
    # impermeables canonicos, que en 2016-2025 son DW a 10 m-. Ahora el panel
    # impermeable es la union MapBiomas y el numerador anual su mascara `_mb`.
    # `_impermeable_panel` se conserva sin uso para la rama DW retirada.
    umax = os.path.join(cdir, config.MASK_URBANO_MAX)
    br = os.path.join(cdir, config.MASK_BOSQUE_REF_FIJO)

    panel = os.path.join(cdir, config.MASK_IMPERMEABLE_MAX)
    if not os.path.exists(panel):
        raise SystemExit(
            f"[{args.city}] falta {config.MASK_IMPERMEABLE_MAX}: corre antes\n"
            f"  python build_mascaras_mapbiomas_fijas.py --fase urbano "
            f"--ciudades {args.city}")

    def imp_year(y):
        fp = os.path.join(cdir, str(y), f"mask_impermeable_mb_{y}.tif")
        return fp if os.path.exists(fp) else panel

    # DIA: todos los anos con E7/E4; mascara impermeable del MISMO ano
    productos = []
    for fp in sorted(glob.glob(os.path.join(outdir, "E7_LST_day_10m_*.tif"))):
        y = _year_of(os.path.basename(fp))
        productos.append((os.path.basename(fp), f"dia_E7_{y}", imp_year(y)))
    for fp in sorted(glob.glob(os.path.join(outdir, "LST_day_10m_*.tif"))):
        y = _year_of(os.path.basename(fp))
        productos.append((os.path.basename(fp), f"dia_E4_{y}", imp_year(y)))
    # NOCHE (climatologica): panel impermeable
    for fn, tag in [("ECOSTRESS_night_product_70m.tif", "noche_ECOSTRESS"),
                    ("ASTER_night_product_90m.tif", "noche_ASTER_climat")]:
        productos.append((fn, tag, panel))

    res = []
    for fname, tag, imp_fp in productos:
        if args.tags and tag not in args.tags:
            continue
        fp = os.path.join(outdir, fname)
        if not os.path.exists(fp):
            continue
        r = procesar(fp, tag, imp_fp, panel, umax, br, outdir)
        r["impermeable_mask"] = os.path.relpath(imp_fp, cdir) if imp_fp else None
        r["impermeable_mask_fija"] = os.path.relpath(panel, cdir) if panel else None
        res.append(r)
        print(f"[{tag}] {r['res_m']:.0f}m  SUHI_exp={r['SUHI_expansion_C']} "
              f"expfija={r['SUHI_expfija_C']} "
              f"panel={r['SUHI_panel_C']} C  (imp {r['impermeable_median_C']} / "
              f"umax {r['urbano_max_median_C']} / bos {r['ref_forest_median_C']}; "
              f"estres_urb={r['utfvi_estres_urbano_pct']}%)")

    jf = os.path.join(outdir, "suhi_utfvi_fino.json")
    if args.tags and os.path.exists(jf):
        prev = {r["tag"]: r for r in json.load(open(jf, encoding="utf-8"))}
        for r in res:
            prev[r["tag"]] = r
        res = list(prev.values())
    with open(jf, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(f"\nresumen ({len(res)} productos) -> {jf}")


if __name__ == "__main__":
    main()
