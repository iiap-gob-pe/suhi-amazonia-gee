# -*- coding: utf-8 -*-
"""Lamina 3 del reporte PPT: mapas 2025 de LST Landsat y de SUHI.

Rejilla 2 x 3 (filas = variable, columnas = ciudad) a partir de los productos
anuales ya procesados <ciudad>/2025/LST_landsat_2025.tif y SUHI_anomalia_2025.tif.

Escalas COMUNES por fila para que las tres ciudades sean comparables entre si:
  - LST: percentiles 2-98 agregados de las tres ciudades (secuencial 'inferno').
  - SUHI: divergente simetrica centrada en 0 ('RdBu_r'), porque el cero tiene
    significado fisico (misma temperatura que el bosque de referencia).

Requiere el entorno del proyecto (rasterio): .conda/envs/islas2026_gee
Salida: <OUTPUT>/figuras_paper/fig_ppt_mapas_2025.png
"""
from __future__ import annotations
import os, json
import numpy as np
import rasterio
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import TwoSlopeNorm

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
OUT = os.path.join(ROOT, "figuras_paper", "fig_ppt_mapas_2025.png")
ANIO = 2025

CITIES = [("pucallpa", "Pucallpa", "UCAYALI"),
          ("tarapoto", "Tarapoto", "SAN MARTÍN"),
          ("iquitos",  "Iquitos",  "LORETO")]

BG = "#F7F7F5"
FUENTE = (
    "Fuente de los datos — Landsat 8 OLI/TIRS y 9 OLI-2/TIRS-2, Collection 2 Nivel 2 (banda térmica ST_B10, 30 m), "
    "compuesto anual 2025 procesado en Google Earth Engine  ·  SUHI = LST del píxel − mediana de la LST del bosque "
    "de referencia del mismo año  ·  Máscara urbana: Google Dynamic World V1 (2025)."
)


def leer(slug, var):
    fp = os.path.join(ROOT, slug, str(ANIO), f"{var}_{ANIO}.tif")
    with rasterio.open(fp) as src:
        a = src.read(1, masked=True)
        res = abs(src.transform.a)          # tamano de pixel en metros (UTM)
    return np.ma.masked_invalid(a), res


def barra_escala(ax, res_m, alto_px, ancho_px):
    """Barra de escala en km, abajo a la izquierda, legible sobre cualquier fondo."""
    objetivo = ancho_px * res_m * 0.25                    # ~1/4 del ancho
    km = max(1, round(objetivo / 1000 / 5) * 5)           # multiplo de 5 km
    largo = km * 1000 / res_m
    x0 = ancho_px * 0.06
    y0 = alto_px * 0.945                                  # origin='upper': +y = abajo
    ax.plot([x0, x0 + largo], [y0, y0], color="white", lw=3.6,
            solid_capstyle="butt", zorder=6)
    ax.plot([x0, x0 + largo], [y0, y0], color="#111111", lw=1.5,
            solid_capstyle="butt", zorder=7)
    t = ax.text(x0 + largo / 2, y0 - alto_px * 0.022, f"{km} km", ha="center",
                va="bottom", fontsize=7.5, color="#111111", zorder=8)
    t.set_path_effects([pe.withStroke(linewidth=2.2, foreground="white")])


def main():
    datos = {}
    for slug, _, _ in CITIES:
        datos[(slug, "lst")] = leer(slug, "LST_landsat")
        datos[(slug, "suhi")] = leer(slug, "SUHI_anomalia")

    # --- escalas comunes por fila ------------------------------------------
    lst_all = np.concatenate([datos[(s, "lst")][0].compressed() for s, _, _ in CITIES])
    lst_lo, lst_hi = np.percentile(lst_all, [2, 98])
    suhi_all = np.concatenate([datos[(s, "suhi")][0].compressed() for s, _, _ in CITIES])
    suhi_lim = np.ceil(max(abs(np.percentile(suhi_all, 2)),
                           abs(np.percentile(suhi_all, 98))))
    print(f"escala LST comun: {lst_lo:.1f} a {lst_hi:.1f} °C | escala SUHI: ±{suhi_lim:.0f} °C")

    # Ratio ajustado a paneles cuadrados: 3 columnas x 2 filas de rasteres
    # cuadrados dan ~1.4, no 16:9. El titulo, las cifras y la fuente van en la
    # lamina, no en la figura, para que los mapas ocupen todo el lienzo.
    fig, axes = plt.subplots(2, 3, figsize=(9.0, 5.5), dpi=200)
    fig.patch.set_facecolor(BG)

    FILAS = [("lst", "inferno", None, f"LST diurna Landsat {ANIO} (°C)"),
             ("suhi", "RdBu_r", TwoSlopeNorm(vmin=-suhi_lim, vcenter=0, vmax=suhi_lim),
              f"SUHI {ANIO} · LST − mediana del bosque (°C)")]

    ims = []
    for r, (var, cmap, norm, _) in enumerate(FILAS):
        for c, (slug, nombre, region) in enumerate(CITIES):
            ax = axes[r, c]
            arr, res = datos[(slug, var)]
            kw = dict(cmap=cmap) if norm is None else dict(cmap=cmap, norm=norm)
            if norm is None:
                kw.update(vmin=lst_lo, vmax=lst_hi)
            im = ax.imshow(arr, interpolation="nearest", **kw)
            ax.set_facecolor("#E8E8E6")            # huecos sin dato
            ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_color("#BFBFBF"); s.set_linewidth(0.8)
            if r == 0:
                ax.set_title(f"{nombre}   ·   {region}", fontsize=11,
                             fontweight="bold", color="#14191B", pad=6)
            barra_escala(ax, res, arr.shape[0], arr.shape[1])
            if c == 0:
                ims.append(im)

    # --- colorbars por fila -------------------------------------------------
    fig.subplots_adjust(left=0.015, right=0.855, top=0.955, bottom=0.012,
                        wspace=0.04, hspace=0.05)
    for r, (im, (_, _, _, etiqueta)) in enumerate(zip(ims, FILAS)):
        pos = axes[r, 2].get_position()
        cax = fig.add_axes([0.875, pos.y0, 0.016, pos.height])
        cb = fig.colorbar(im, cax=cax)
        cb.set_label(etiqueta, fontsize=8.5, color="#57686C")
        cb.ax.tick_params(labelsize=8, color="#9A9A9A")
        cb.outline.set_edgecolor("#BFBFBF")

    fig.savefig(OUT, dpi=200, facecolor=BG)
    plt.close(fig)
    print("figura:", OUT)

    # Resumen numerico -> JSON. El entorno con rasterio (islas2026_gee) no tiene
    # python-pptx y el base no tiene rasterio, asi que las cifras se pasan por
    # fichero en vez de recalcularse al montar la lamina.
    resumen = {}
    for slug, nombre, _ in CITIES:
        lst = datos[(slug, "lst")][0].compressed()
        suhi = datos[(slug, "suhi")][0].compressed()
        resumen[slug] = dict(lst_mediana=round(float(np.median(lst)), 2),
                             lst_p98=round(float(np.percentile(lst, 98)), 2),
                             suhi_mediana=round(float(np.median(suhi)), 2),
                             suhi_p98=round(float(np.percentile(suhi, 98)), 2))
        print(f"{nombre:9} LST mediana={np.median(lst):5.2f} °C  p98={np.percentile(lst,98):5.2f}  |  "
              f"SUHI mediana={np.median(suhi):5.2f} °C  p98={np.percentile(suhi,98):5.2f}")
    fj = os.path.join(ROOT, "figuras_paper", "stats_mapas_2025.json")
    with open(fj, "w", encoding="utf-8") as f:
        json.dump(resumen, f, indent=2, ensure_ascii=False)
    print("cifras:", fj)


if __name__ == "__main__":
    main()
