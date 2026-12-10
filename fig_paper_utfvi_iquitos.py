"""Figura 6 — Inversión día/noche del patrón térmico en Iquitos.
Anomalía SUHI (LST - mediana bosque) de DÍA (E7 10 m) y de NOCHE (ECOSTRESS 70 m),
con contorno del área urbana. De día el núcleo urbano es el punto caliente; de noche
el patrón se invierte y los RÍOS (agua cálida por inercia) son el estrés aparente,
mientras la ciudad se enfría casi hasta el bosque.

Salida: <OUTPUT>/figuras_paper/fig6_inversion_dia_noche_iquitos.(png|pdf)
"""
from __future__ import annotations
import os
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import rasterio
from rasterio.enums import Resampling

import config

ROOT = config.OUTPUT_DIR
OUT = os.path.join(ROOT, "figuras_paper")
CITY = os.path.join(ROOT, "iquitos")
LST = os.path.join(CITY, "lst_fina")

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.titlesize": 10, "axes.titleweight": "bold",
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
    "text.color": "#222222",
})


def read_ds(fp, maxw=900):
    with rasterio.open(fp) as ds:
        sc = max(1, ds.width // maxw)
        h, w = ds.height // sc, ds.width // sc
        a = ds.read(1, out_shape=(h, w), resampling=Resampling.average).astype("float32")
        nod = ds.nodata
        if nod is not None:
            a[a == nod] = np.nan
        a[a < -100] = np.nan
        ext = [ds.bounds.left, ds.bounds.right, ds.bounds.bottom, ds.bounds.top]
    return a, ext


def urban_contour(ax, ext_ref):
    """Contorno del área urbana en coordenadas del mapa."""
    fp = os.path.join(CITY, config.MASK_URBANO_MAX)
    with rasterio.open(fp) as ds:
        sc = max(1, ds.width // 900)
        h, w = ds.height // sc, ds.width // sc
        m = ds.read(1, out_shape=(h, w), resampling=Resampling.average).astype("float32")
        ext = [ds.bounds.left, ds.bounds.right, ds.bounds.bottom, ds.bounds.top]
    xs = np.linspace(ext[0], ext[1], m.shape[1])
    ys = np.linspace(ext[3], ext[2], m.shape[0])
    ax.contour(xs, ys, m, levels=[0.5], colors="#111111", linewidths=0.7, zorder=4)


def panel(ax, fp, vlim, title, cbar_label):
    a, ext = read_ds(fp)
    im = ax.imshow(a, extent=ext, origin="upper", cmap="RdBu_r",
                   vmin=-vlim, vmax=vlim, interpolation="nearest")
    urban_contour(ax, ext)
    ax.set_title(title)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_edgecolor("#888888"); s.set_linewidth(0.6)
    cb = plt.colorbar(im, ax=ax, shrink=0.72, pad=0.02)
    cb.set_label(cbar_label, fontsize=8)
    cb.outline.set_linewidth(0.4)
    return a


def main():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.0, 4.8))
    panel(a1, os.path.join(LST, "SUHI_anom_dia_E7.tif"), 7.0,
          "Día — E7 Sentinel-2 (10 m)", "Anomalía térmica (°C)")
    panel(a2, os.path.join(LST, "SUHI_anom_noche_ECOSTRESS.tif"), 1.5,
          "Noche — ECOSTRESS (70 m)", "Anomalía térmica (°C)")
    a1.text(0.5, -0.06, "El núcleo urbano (contorno) es el punto caliente",
            transform=a1.transAxes, ha="center", fontsize=7.5, color="#B2182B")
    a2.text(0.5, -0.06, "Se invierte: los RÍOS son el estrés; la ciudad se enfría",
            transform=a2.transAxes, ha="center", fontsize=7.5, color="#B2182B")
    fig.suptitle("Inversión día/noche del patrón térmico urbano — Iquitos",
                 fontsize=11.5, fontweight="bold", y=1.02)
    for f in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"fig6_inversion_dia_noche_iquitos.{f}"))
    plt.close(fig)
    print("fig6 generada en", OUT)


if __name__ == "__main__":
    main()
