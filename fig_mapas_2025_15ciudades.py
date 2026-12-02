# -*- coding: utf-8 -*-
"""Mapas 2025 de LST Landsat y de SUHI para las ciudades amazonicas.

Dos figuras de anexo, rejilla de cinco columnas y tantas filas como hagan falta:
  figuras_paper/fig_mapas_2025_LST_15ciudades.png
  figuras_paper/fig_mapas_2025_SUHI_15ciudades.png

Las tres ciudades NO amazonicas (Jaen, Bagua Grande, Chachapoyas) quedaron fuera
el 2026-11-30: no entran en ningun analisis ni figura del estudio, y la escala
comun dejaria de significar lo mismo si se mezclara un regimen andino.

Escala comun a todas las ciudades en cada figura, para que sean comparables.
Requiere el entorno del proyecto (rasterio): .conda/envs/islas2026_gee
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

import config

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
ANIO = 2025
BG = "#F7F7F5"

_CANDIDATAS = [
    ("iquitos", "Iquitos"), ("pucallpa", "Pucallpa"), ("yurimaguas", "Yurimaguas"),
    ("puerto_maldonado", "Pto. Maldonado"), ("tarapoto", "Tarapoto"),
    ("moyobamba", "Moyobamba"), ("rioja", "Rioja"), ("nueva_cajamarca", "N. Cajamarca"),
    ("jaen", "Jaén"), ("bagua_grande", "Bagua Grande"),
    ("la_merced", "La Merced"), ("satipo", "Satipo"), ("tocache", "Tocache"),
    ("tingo_maria", "Tingo María"), ("chachapoyas", "Chachapoyas"),
]
# El filtro es el del universo del estudio, no una lista aparte: incluye las dos
# exclusiones, geografica y de soporte de la referencia.
CIUDADES = [(s, n) for s, n in _CANDIDATAS
            if config.es_amazonica(s) and config.tiene_soporte(s)]
NCOL = 5
NFIL = -(-len(CIUDADES) // NCOL)

VARS = {
    "LST": dict(fichero="LST_landsat", cmap="inferno", divergente=False,
                etiqueta=f"LST diurna Landsat {ANIO} (°C)",
                titulo=f"Temperatura superficial diurna {ANIO} — ciudades amazónicas",
                fuente=("Fuente — Landsat 8 OLI/TIRS y 9 OLI-2/TIRS-2, Collection 2 Nivel 2 (banda térmica ST_B10, "
                        "30 m), compuesto anual 2025 en Google Earth Engine.\nEscala común a todas las ciudades "
                        "(percentiles 2–98 agregados); las diferencias de nivel entre paneles son reales, no de "
                        "realce.")),
    "SUHI": dict(fichero="SUHI_anomalia", cmap="RdBu_r", divergente=True,
                 etiqueta=f"SUHI {ANIO} · LST − mediana del bosque (°C)",
                 titulo=f"Isla de calor superficial {ANIO} — ciudades amazónicas",
                 fuente=("Fuente — SUHI = LST del píxel − mediana de la LST del bosque de referencia del mismo año, "
                         "sobre el compuesto Landsat 2025 (30 m, Google Earth Engine); máscara urbana y de bosque: "
                         "Google Dynamic World V1 (2025).\nEscala divergente común centrada en 0. El azul dominante "
                         "en la selva alta corresponde al relieve circundante, más frío que el bosque de referencia "
                         "del valle; el núcleo urbano sigue siendo el foco rojo. En Jaén y Bagua Grande la "
                         "referencia alcanza 37–38 °C (valle seco) frente a 24–33 °C en el resto, lo que comprime "
                         "el contraste urbano.")),
}


def leer(slug, fichero):
    fp = os.path.join(ROOT, slug, str(ANIO), f"{fichero}_{ANIO}.tif")
    with rasterio.open(fp) as src:
        return src.read(1, masked=True), abs(src.transform.a)


def barra_escala(ax, res_m, alto_px, ancho_px):
    km = max(1, round(ancho_px * res_m * 0.25 / 1000 / 5) * 5)
    largo = km * 1000 / res_m
    x0, y0 = ancho_px * 0.06, alto_px * 0.94
    ax.plot([x0, x0 + largo], [y0, y0], color="white", lw=3.2, solid_capstyle="butt", zorder=6)
    ax.plot([x0, x0 + largo], [y0, y0], color="#111111", lw=1.4, solid_capstyle="butt", zorder=7)
    t = ax.text(x0 + largo / 2, y0 - alto_px * 0.025, f"{km} km", ha="center", va="bottom",
                fontsize=6.5, color="#111111", zorder=8)
    t.set_path_effects([pe.withStroke(linewidth=2.0, foreground="white")])


def construir(clave):
    cfg = VARS[clave]
    datos = {slug: leer(slug, cfg["fichero"]) for slug, _ in CIUDADES}
    todo = np.concatenate([a.compressed() for a, _ in datos.values()])
    if cfg["divergente"]:
        lim = np.ceil(max(abs(np.percentile(todo, 2)), abs(np.percentile(todo, 98))))
        norm, vmin, vmax = TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim), None, None
        print(f"{clave}: escala ±{lim:.0f} °C")
    else:
        vmin, vmax = np.percentile(todo, [2, 98])
        norm = None
        print(f"{clave}: escala {vmin:.1f} a {vmax:.1f} °C")

    fig, axes = plt.subplots(NFIL, NCOL, figsize=(13.6, 2.87 * NFIL), dpi=170)
    fig.patch.set_facecolor(BG)
    im = None
    for ax, (slug, nombre) in zip(axes.ravel(), CIUDADES):
        arr, res = datos[slug]
        kw = dict(cmap=cfg["cmap"])
        kw.update(dict(norm=norm) if norm is not None else dict(vmin=vmin, vmax=vmax))
        im = ax.imshow(arr, interpolation="nearest", **kw)
        ax.set_facecolor("#E8E8E6")
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#BFBFBF"); s.set_linewidth(0.7)
        ax.set_title(nombre, fontsize=10, fontweight="bold", color="#14191B", pad=4)
        barra_escala(ax, res, arr.shape[0], arr.shape[1])

    fig.subplots_adjust(left=0.012, right=0.90, top=0.915, bottom=0.075,
                        wspace=0.05, hspace=0.14)
    for ax in axes.ravel()[len(CIUDADES):]:
        ax.set_visible(False)
    p0, p1 = axes[NFIL - 1, NCOL - 1].get_position(), axes[0, NCOL - 1].get_position()
    cax = fig.add_axes([0.915, p0.y0, 0.013, p1.y1 - p0.y0])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label(cfg["etiqueta"], fontsize=9, color="#57686C")
    cb.ax.tick_params(labelsize=8, color="#9A9A9A")
    cb.outline.set_edgecolor("#BFBFBF")

    fig.suptitle(cfg["titulo"], fontsize=15, fontweight="bold", x=0.012, ha="left", y=0.975)
    fig.text(0.012, 0.010, cfg["fuente"], fontsize=7.6, color="#5A5A5A", ha="left",
             va="bottom", linespacing=1.5)

    out = os.path.join(ROOT, "figuras_paper", f"fig_mapas_{ANIO}_{clave}_15ciudades.png")
    fig.savefig(out, dpi=170, facecolor=BG)
    plt.close(fig)
    print("  ->", out)

    return {slug: dict(mediana=round(float(np.median(a.compressed())), 2),
                       p98=round(float(np.percentile(a.compressed(), 98)), 2))
            for slug, (a, _) in datos.items()}


def main():
    resumen = {clave: construir(clave) for clave in ("LST", "SUHI")}
    fj = os.path.join(ROOT, "figuras_paper", f"stats_mapas_{ANIO}_15ciudades.json")
    with open(fj, "w", encoding="utf-8") as f:
        json.dump(resumen, f, indent=2, ensure_ascii=False)
    print("cifras:", fj)
    print(f"\n{'ciudad':16} {'LST med':>8} {'LST p98':>8} {'SUHI med':>9} {'SUHI p98':>9}")
    for slug, nombre in CIUDADES:
        l, s = resumen["LST"][slug], resumen["SUHI"][slug]
        print(f"{nombre:16} {l['mediana']:8.2f} {l['p98']:8.2f} {s['mediana']:9.2f} {s['p98']:9.2f}")


if __name__ == "__main__":
    main()
