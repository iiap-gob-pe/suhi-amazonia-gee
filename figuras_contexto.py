"""Figuras de contexto para los reportes: AOI y máscaras (urbano_max /
bosque_ref) superpuestas sobre el RGB Landsat. Compartidas por todos los
análisis (histórico, MapBiomas, DW, día/noche).

Genera (una sola vez, reutilizables):
  - fig_aoi.png             : extensión del AOI sobre RGB, con escala y tamaño.
  - fig_mascaras_rgb.png    : urbano_max (rojo) y bosque_ref (verde) sobre RGB.
"""

from __future__ import annotations

import os

import numpy as np
import rasterio
from rasterio.enums import Resampling

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
from matplotlib.lines import Line2D

import config


def _rgb(path):
    with rasterio.open(path) as ds:
        rgb = np.transpose(ds.read([1, 2, 3]).astype("float32"), (1, 2, 0))
        bounds = ds.bounds
        H, W = ds.shape
    return np.clip(rgb / 0.3, 0, 1), bounds, (H, W)


def _mask_on(path, shape):
    with rasterio.open(path) as ds:
        return ds.read(1, out_shape=shape, resampling=Resampling.nearest) == 1


def _scalebar(ax, bounds, km=10):
    x0 = bounds.left + (bounds.right - bounds.left) * 0.06
    y0 = bounds.bottom + (bounds.top - bounds.bottom) * 0.07
    ax.plot([x0, x0 + km * 1000], [y0, y0], "-", color="white", lw=4,
            solid_capstyle="butt")
    ax.plot([x0, x0 + km * 1000], [y0, y0], "-", color="black", lw=2,
            solid_capstyle="butt")
    ax.text(x0 + km * 500, y0 + (bounds.top - bounds.bottom) * 0.012,
            f"{km} km", ha="center", va="bottom", color="black", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.7))


def fig_aoi(out_root: str, fig_dir: str, year: int) -> str:
    rgb_p = os.path.join(out_root, str(year), f"RGB_landsat_{year}.tif")
    if not os.path.exists(rgb_p):
        return None
    rgb, b, shape = _rgb(rgb_p)
    w_km = (b.right - b.left) / 1000
    h_km = (b.top - b.bottom) / 1000
    fig, ax = plt.subplots(figsize=(7.2, 7.2))
    ax.imshow(rgb, extent=[b.left, b.right, b.bottom, b.top])
    ax.add_patch(Rectangle((b.left, b.bottom), b.right - b.left, b.top - b.bottom,
                           fill=False, ec="#ffd400", lw=2.5))
    _scalebar(ax, b)
    # flecha norte
    ax.annotate("N", xy=(b.right - (b.right-b.left)*0.06, b.top - (b.top-b.bottom)*0.14),
                xytext=(b.right - (b.right-b.left)*0.06, b.top - (b.top-b.bottom)*0.06),
                ha="center", va="center", color="white", fontsize=13, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="white", lw=2))
    ax.set_title(f"AOI fijo — {config.CRS_OUT} · {w_km:.0f}×{h_km:.0f} km "
                 f"(RGB Landsat {year})", fontsize=11)
    ax.set_xlabel("Este (m)"); ax.set_ylabel("Norte (m)")
    fig.tight_layout()
    out = os.path.join(fig_dir, "fig_aoi.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out


def fig_mascaras_rgb(out_root: str, fig_dir: str, year: int, ciudad: str = "iquitos") -> str:
    rgb_p = os.path.join(out_root, str(year), f"RGB_landsat_{year}.tif")
    urb_p = os.path.join(out_root, config.MASK_URBANO_MAX)
    bos_p = os.path.join(out_root, config.MASK_BOSQUE_REF_FIJO)
    if not all(os.path.exists(p) for p in [rgb_p, urb_p, bos_p]):
        return None
    rgb, b, shape = _rgb(rgb_p)
    urb = _mask_on(urb_p, shape)
    bos = _mask_on(bos_p, shape)
    H, W = shape
    ov = np.zeros((H, W, 4))
    ov[bos] = [0.10, 0.70, 0.25, 0.45]   # bosque_ref verde
    ov[urb] = [0.90, 0.10, 0.10, 0.60]   # urbano_max rojo
    fig, ax = plt.subplots(figsize=(7.6, 7.6))
    ax.imshow(rgb, extent=[b.left, b.right, b.bottom, b.top])
    ax.imshow(ov, extent=[b.left, b.right, b.bottom, b.top])
    _scalebar(ax, b)
    urb_ha = urb.sum() * (config.SCALE_LANDSAT ** 2) / 1e4
    bos_ha = bos.sum() * (config.SCALE_LANDSAT ** 2) / 1e4
    ax.legend(handles=[
        Patch(fc=(0.90, 0.10, 0.10, 0.6), label=f"urbano_max (panel fijo, {urb_ha:.0f} ha)"),
        Patch(fc=(0.10, 0.70, 0.25, 0.45), label=f"bosque_ref_fijo (referencia, {bos_ha:.0f} ha)"),
    ], fontsize=9, frameon=True, loc="lower right", framealpha=0.85)
    ax.set_title(f"Máscaras fijas sobre RGB Landsat {year} — {ciudad.replace('_',' ').title()}",
                 fontsize=11)
    ax.set_xlabel("Este (m)"); ax.set_ylabel("Norte (m)")
    fig.tight_layout()
    out = os.path.join(fig_dir, "fig_mascaras_rgb.png")
    fig.savefig(out, dpi=115, bbox_inches="tight"); plt.close(fig)
    return out


def generar(out_root: str, fig_dir: str, year: int, ciudad: str = "iquitos") -> dict:
    os.makedirs(fig_dir, exist_ok=True)
    return {"aoi": fig_aoi(out_root, fig_dir, year),
            "mascaras": fig_mascaras_rgb(out_root, fig_dir, year, ciudad)}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default="iquitos")
    ap.add_argument("--year", type=int, default=2024)
    o = ap.parse_args()
    root = config.city_output_dir(o.ciudad)
    figs = generar(root, os.path.join(root, "reporte_historico"), o.year)
    print(figs)
