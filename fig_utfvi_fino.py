"""Mapa clasificado de UTFVI sobre los productos LST finos (día E7 10 m + noche
ECOSTRESS 70 m) de Iquitos. 6 clases ecológicas (Zhang et al. 2006).

Genera: <ciudad>/lst_fina/fig_utfvi_fino.png
"""

from __future__ import annotations

import argparse
import os

import numpy as np
import rasterio

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

import config

# Paleta UTFVI (frío->caliente, tipo RdYlBu invertida)
UTFVI_COLORS = {1: "#2c7bb6", 2: "#abd9e9", 3: "#ffffbf",
                4: "#fdae61", 5: "#f46d43", 6: "#d7191c"}


def _read_class(fp):
    with rasterio.open(fp) as d:
        cls = d.read(2)          # banda 2 = UTFVI_class
        b = d.bounds
    return np.where((cls >= 1) & (cls <= 6), cls, np.nan), b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    args = ap.parse_args()
    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")

    panels = [("UTFVI_dia_E7.tif", "Día — E7 (S2+ambiental) 10 m"),
              ("UTFVI_noche_ECOSTRESS.tif", "Noche — ECOSTRESS 70 m (climatológico)"),
              ("UTFVI_noche_ASTER_2020.tif", "Noche — ASTER 90 m (2020-12-16, 22:30)")]

    cmap = ListedColormap([UTFVI_COLORS[i] for i in range(1, 7)])
    norm = BoundaryNorm(np.arange(0.5, 7.5, 1), cmap.N)

    fig, axes = plt.subplots(1, 3, figsize=(18, 6.2))
    fig.suptitle(f"UTFVI sobre LST fina — {args.city.title()} 2020 "
                 f"(campo de varianza térmica urbana, 6 clases)",
                 fontsize=12.5, fontweight="bold", y=1.0)
    for ax, (fname, titulo) in zip(axes, panels):
        fp = os.path.join(outdir, fname)
        if not os.path.exists(fp):
            ax.set_visible(False); continue
        cls, b = _read_class(fp)
        ax.imshow(cls, extent=[b.left, b.right, b.bottom, b.top],
                  cmap=cmap, norm=norm, interpolation="nearest")
        ax.set_title(titulo, fontsize=10.5)
        ax.set_xlabel("Este (m)"); ax.set_ylabel("Norte (m)")
        ax.ticklabel_format(style="plain")
        # % por clase
        tot = np.isfinite(cls).sum()
        pct = {i: 100 * np.sum(cls == i) / tot for i in range(1, 7)}
        txt = "\n".join(f"{lab}: {pct[c]:.1f}%"
                        for c, lab, *_ in config.UTFVI_CLASSES)
        ax.text(0.015, 0.015, txt, transform=ax.transAxes, fontsize=7.5,
                va="bottom", ha="left",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.8, ec="none"))

    handles = [Patch(fc=UTFVI_COLORS[c], label=f"{c}. {lab}")
               for c, lab, *_ in config.UTFVI_CLASSES]
    fig.legend(handles=handles, loc="lower center", ncol=6, fontsize=9,
               frameon=False, bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout()
    out = os.path.join(outdir, "fig_utfvi_comparacion.png")
    fig.savefig(out, dpi=130, bbox_inches="tight"); plt.close(fig)
    print(f"figura -> {out}")


if __name__ == "__main__":
    main()
