"""E8 (linea futura) — LST NOCTURNA fina desde features de INERCIA TERMICA, entrenada
DIRECTAMENTE contra ECOSTRESS 70 m (verdad-terreno fina), no contra MODIS 1 km.

Hipotesis (motivada por la validacion §9.2): el patron nocturno lo gobierna la
inercia termica, no la cobertura tipo-diurna que usan E4/E7. Test: predecir el
compuesto ECOSTRESS noche limpio (que SI tiene estructura, p05-p95 ~20.7-24.5 C)
desde features de inercia (LST DIURNA fina, fraccion de AGUA, altura) y comparar el
R2 (hold-out ESPACIAL por bloques) contra el baseline (el propio E4-noche actual).

Si el R2 de inercia >> baseline -> la via correcta para noche fina es esta.

Uso:
    python run_e8_inercia_termica.py
"""

from __future__ import annotations

import glob
import os

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import r2_score, mean_squared_error

LF = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\iquitos\lst_fina"
ECO = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\iquitos\ecostress"
TARGET = os.path.join(LF, "ECOSTRESS_night_70m_clean.tif")


def _grid(fp):
    with rasterio.open(fp) as d:
        return d.crs, d.transform, d.width, d.height, d.read(1).astype("float32"), d.nodata


def _to_grid(fp, crs, tr, w, h, band=1):
    with rasterio.open(fp) as d:
        a = d.read(band).astype("float32")
        sc, st, nod = d.crs, d.transform, d.nodata
    a = np.where((a == nod) | ~np.isfinite(a), np.nan, a)
    dst = np.full((h, w), np.nan, "float32")
    reproject(a, dst, src_transform=st, src_crs=sc, dst_transform=tr, dst_crs=crs,
              resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
    return dst


def _water_fraction(crs, tr, w, h):
    ssum = np.zeros((h, w)); scnt = np.zeros((h, w))
    for wf in glob.glob(os.path.join(ECO, "*_water.tif")):
        with rasterio.open(wf) as d:
            a = d.read(1).astype("float32"); sc, st = d.crs, d.transform
        wat = np.where(np.isfinite(a), (a == 1).astype("float32"), np.nan)
        dst = np.full((h, w), np.nan, "float32")
        reproject(wat, dst, src_transform=st, src_crs=sc, dst_transform=tr, dst_crs=crs,
                  resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
        ok = np.isfinite(dst); ssum[ok] += dst[ok]; scnt[ok] += 1
    return np.where(scnt > 0, ssum / np.maximum(scnt, 1), np.nan)


def _height(crs, tr, w, h):
    layers = []
    for hf in glob.glob(os.path.join(ECO, "*_height.tif")):
        layers.append(_to_grid(hf, crs, tr, w, h))
    if not layers:
        return np.full((h, w), np.nan)
    return np.nanmedian(np.stack(layers), axis=0)


def _spatial_blocks(h, w, nb=6, test_frac=0.3, seed=0):
    """Asigna bloques nb x nb a train/test (hold-out ESPACIAL, evita fuga por
    autocorrelacion). Devuelve mascara booleana de test por pixel."""
    bh, bw = h // nb + 1, w // nb + 1
    rng = np.random.default_rng(seed)
    n_blocks = nb * nb
    test_blocks = set(rng.choice(n_blocks, int(test_frac * n_blocks), replace=False).tolist())
    rr, cc = np.mgrid[0:h, 0:w]
    bid = (rr // bh) * nb + (cc // bw)
    return np.isin(bid, list(test_blocks))


def main():
    crs, tr, w, h, target, nod = _grid(TARGET)
    target = np.where((target == nod) | ~np.isfinite(target), np.nan, target)
    print(f"grilla {w}x{h} @70 m  target ECOSTRESS noche limpio")

    feats = {
        "day_lst":   _to_grid(os.path.join(LF, "LST_day_10m_2020.tif"), crs, tr, w, h),
        "night_base": _to_grid(os.path.join(LF, "LST_night_10m_2020.tif"), crs, tr, w, h),
        "water_frac": _water_fraction(crs, tr, w, h),
        "elev":      _height(crs, tr, w, h),
    }
    for k, v in feats.items():
        print(f"  feature {k:11s}: valido {100*np.isfinite(v).mean():.0f}%")

    test_mask = _spatial_blocks(h, w)
    names = list(feats.keys())
    X = np.stack([feats[k] for k in names], axis=-1).reshape(-1, len(names))
    y = target.reshape(-1)
    te = test_mask.reshape(-1)
    valid = np.isfinite(y) & np.isfinite(X).all(axis=1)

    def run(cols, label):
        idx = [names.index(c) for c in cols]
        tr_sel = valid & ~te
        te_sel = valid & te
        m = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05,
                                          max_depth=6, random_state=0)
        m.fit(X[tr_sel][:, idx], y[tr_sel])
        pred = m.predict(X[te_sel][:, idx])
        r2 = r2_score(y[te_sel], pred)
        rmse = mean_squared_error(y[te_sel], pred) ** 0.5
        r = np.corrcoef(y[te_sel], pred)[0, 1]
        print(f"  {label:34s} R2={r2:+.3f}  RMSE={rmse:.2f}  r={r:.3f}  "
              f"(n_tr={tr_sel.sum()}, n_te={te_sel.sum()})")
        return m, idx, te_sel

    print("\n=== Prediccion del patron ECOSTRESS noche (hold-out ESPACIAL) ===")
    run(["night_base"], "BASELINE (E4-noche solo)")
    run(["day_lst"], "solo LST DIURNA")
    run(["day_lst", "water_frac", "elev"], "INERCIA (dia+agua+elev)")
    m, idx, _ = run(["day_lst", "night_base", "water_frac", "elev"], "INERCIA + baseline (todo)")

    imp = getattr(m, "feature_importances_", None)
    if imp is None:  # HistGBR no expone importances_ nativas
        from sklearn.inspection import permutation_importance
        te_sel = valid & te
        pi = permutation_importance(m, X[te_sel][:, idx], y[te_sel], n_repeats=3,
                                    random_state=0)
        imp = pi.importances_mean
    alln = ["day_lst", "night_base", "water_frac", "elev"]
    tot = np.sum(np.abs(imp)) or 1.0
    print("  importancia (perm):", ", ".join(
        f"{alln[i]}={100*abs(imp[j])/tot:.0f}%" for j, i in enumerate(idx)))


if __name__ == "__main__":
    main()
