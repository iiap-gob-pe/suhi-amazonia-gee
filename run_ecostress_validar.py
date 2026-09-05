"""VIA 2 (procesamiento) — Compone las escenas ECOSTRESS nocturnas descargadas en
una LST noche 70 m (media de pixeles claros) y VALIDA el producto fino E4/E7-noche
contra ella (validacion FINA independiente real de noche).

ECOSTRESS L2T_LSTE: banda LST (Kelvin, float32, EPSG:32718 70 m), mascaras `cloud`
(0=claro) y `water` (1=agua). Amazonia muy nubosa -> se promedian TODAS las noches
descargadas conservando solo pixeles claros; donde se acumulan suficientes se obtiene
una LST noche fina de referencia.

Uso:
    python run_ecostress_validar.py \
        --eco_dir <.../iquitos/ecostress> \
        --fine_tif <.../lst_fina/LST_night_10m_2020.tif>
"""

from __future__ import annotations

import argparse
import glob
import os
import re

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

# Iquitos = UTC-5. ECOSTRESS tiene orbita PRECESANTE: sus adquisiciones "Night"
# cubren TODA la noche (18-06 h local). Para validar un producto anclado al paso
# MODIS/VIIRS (~01:30) hay que restringir a NOCHE PROFUNDA (misma hora), o el
# atardecer (superficie aun caliente, ~28-30 C) infla la referencia.
UTC_OFFSET = -5


def _local_hour(fname: str) -> int:
    t = re.search(r"_(\d{8}T\d{6})_", fname).group(1)
    return (int(t[9:11]) + UTC_OFFSET) % 24


def _in_window(h: int, h0: int, h1: int) -> bool:
    return (h >= h0 or h < h1) if h0 > h1 else (h0 <= h < h1)


def _target_grid(fine_tif: str, out_res: float = 70.0):
    """Grilla destino: mismos bounds/CRS que el producto fino, a `out_res` m."""
    with rasterio.open(fine_tif) as ds:
        b, crs = ds.bounds, ds.crs
    w = int((b.right - b.left) / out_res)
    h = int((b.top - b.bottom) / out_res)
    transform = rasterio.transform.from_bounds(b.left, b.bottom, b.right, b.top, w, h)
    return crs, transform, w, h


def _accumulate_ecostress(eco_dir: str, crs, transform, w, h, hwin,
                          scene_med_range=(20.0, 24.0), min_clear=2000,
                          mask_water=True):
    """Compuesto ROBUSTO de LST noche (C): mediana por pixel sobre las noches
    ECOSTRESS en la ventana horaria hwin, DESCARTANDO escenas cuya mediana clara
    cae fuera de `scene_med_range` (nube fina/haze no detectada infla la LST
    nocturna; verificado: escenas hasta 34 C aun marcadas 'claras'). La mediana por
    pixel es ademas robusta a noches contaminadas residuales. Devuelve
    (comp, count, usadas, consideradas)."""
    lst_files = sorted(glob.glob(os.path.join(eco_dir, "*_LST.tif")))
    considered = [f for f in lst_files if _in_window(_local_hour(f), *hwin)]
    layers = []
    for lf in considered:
        cloud_f = lf.replace("_LST.tif", "_cloud.tif")
        water_f = lf.replace("_LST.tif", "_water.tif")
        with rasterio.open(lf) as ds:
            lst = ds.read(1).astype("float32")
            src_crs, src_tr = ds.crs, ds.transform
            nod = ds.nodata
        mask = np.isfinite(lst) & (lst > 250) & (lst < 330)
        if nod is not None:
            mask &= (lst != nod)
        pairs = [(cloud_f, 1)] + ([(water_f, 1)] if mask_water else [])
        for mf, bad in pairs:
            if os.path.exists(mf):
                with rasterio.open(mf) as ds:
                    mask &= (ds.read(1) != bad)
        if mask.sum() < min_clear:
            continue
        lst_c = np.where(mask, lst - 273.15, np.nan).astype("float32")
        dst = np.full((h, w), np.nan, "float32")
        reproject(lst_c, dst, src_transform=src_tr, src_crs=src_crs,
                  dst_transform=transform, dst_crs=crs, resampling=Resampling.average,
                  src_nodata=np.nan, dst_nodata=np.nan)
        finite = np.isfinite(dst)
        if finite.sum() < 500:
            continue
        smed = float(np.nanmedian(dst))
        if not (scene_med_range[0] <= smed <= scene_med_range[1]):
            continue                                 # escena anomala -> descartar
        layers.append(dst)
    if not layers:
        return np.full((h, w), np.nan), np.zeros((h, w)), 0, len(considered)
    stack = np.stack(layers)
    comp = np.nanmedian(stack, axis=0)               # compuesto robusto
    count = np.isfinite(stack).sum(axis=0)
    return comp, count, len(layers), len(considered)


def _resample_fine(fine_tif: str, crs, transform, w, h):
    with rasterio.open(fine_tif) as ds:
        src = ds.read(1).astype("float32")
        nod = ds.nodata
        src_crs, src_tr = ds.crs, ds.transform
    src = np.where((src == nod) | ~np.isfinite(src), np.nan, src)
    dst = np.full((h, w), np.nan, "float32")
    reproject(src, dst, src_transform=src_tr, src_crs=src_crs,
              dst_transform=transform, dst_crs=crs, resampling=Resampling.average,
              src_nodata=np.nan, dst_nodata=np.nan)
    return dst


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--eco_dir", required=True)
    ap.add_argument("--fine_tif", required=True)
    ap.add_argument("--hour-window", type=int, nargs=2, default=[0, 3],
                    help="ventana de hora LOCAL de noche profunda [h0,h1) (def 0-3, ~MODIS 01:30)")
    ap.add_argument("--scene-med-range", type=float, nargs=2, default=[20.0, 24.0],
                    help="rango de mediana clara por escena aceptado (C); descarta nube fina")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    crs, transform, w, h = _target_grid(args.fine_tif, 70.0)
    print(f"grilla destino: {w}x{h} @70 m  CRS={crs}  ventana={args.hour_window} "
          f"scene_med={args.scene_med_range}")

    comp, cnt, used, total = _accumulate_ecostress(
        args.eco_dir, crs, transform, w, h, tuple(args.hour_window),
        scene_med_range=tuple(args.scene_med_range))
    cov = np.isfinite(comp)
    print(f"escenas en ventana usadas: {used}/{total}  cobertura clara: {100*cov.mean():.1f}% "
          f"({int(cov.sum())} px 70 m)")
    if cov.sum() == 0:
        raise SystemExit("sin pixeles claros ECOSTRESS (todo nube); baja mas noches")
    ev = comp[cov]
    print(f"ECOSTRESS noche compuesta: med={np.median(ev):.2f} mean={ev.mean():.2f} "
          f"p05={np.percentile(ev,5):.2f} p95={np.percentile(ev,95):.2f} C  "
          f"(max solapamiento {int(cnt.max())} noches/px)")

    fine = _resample_fine(args.fine_tif, crs, transform, w, h)
    both = cov & np.isfinite(fine)
    n = int(both.sum())
    if n < 30:
        print(f"solo {n} px comunes: validacion poco fiable (mas noches ECOSTRESS)")
    x, y = comp[both], fine[both]
    err = y - x
    rmse = float(np.sqrt(np.mean(err**2)))
    mbe = float(err.mean())
    r = float(np.corrcoef(x, y)[0, 1]) if n > 2 else float("nan")
    r2 = 1 - np.sum(err**2) / np.sum((x - x.mean())**2) if n > 2 else float("nan")
    print(f"\n=== VALIDACION FINA E4/E7-noche vs ECOSTRESS 70 m (n={n} px) ===")
    print(f"  RMSE={rmse:.2f} C  sesgo(fino-ECO)={mbe:.2f} C  r={r:.2f}  R2={r2:.2f}")

    if args.out:
        with rasterio.open(args.out, "w", driver="GTiff", height=h, width=w, count=1,
                           dtype="float32", crs=crs, transform=transform,
                           nodata=-9999, compress="deflate") as dst:
            dst.write(np.where(cov, comp, -9999).astype("float32"), 1)
        print(f"compuesto ECOSTRESS guardado en {args.out}")


if __name__ == "__main__":
    main()
