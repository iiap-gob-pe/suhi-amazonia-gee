"""Figuras de publicación para el artículo RAET (SUHI 15 ciudades Amazonía).
Estilo: print-friendly, CVD-safe (secuencial=magnitud, divergente=polaridad,
categórico Okabe-Ito), marcas finas, etiquetas directas, 300 dpi.

Salida: <OUTPUT>/figuras_paper/*.png  (+ .pdf vectorial)
Fuente: tabla_maestra_paper.csv
"""
from __future__ import annotations
import csv, os
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import config

ROOT = config.OUTPUT_DIR
OUT = os.path.join(ROOT, "figuras_paper")
os.makedirs(OUT, exist_ok=True)

# Estilo base
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#444444", "axes.linewidth": 0.8,
    "axes.titlesize": 10, "axes.titleweight": "bold",
    "xtick.color": "#444444", "ytick.color": "#444444",
    "text.color": "#222222", "axes.labelcolor": "#222222",
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
})

# Okabe-Ito (categórico CVD-safe) para subregiones
SUBREG_COL = {
    "loreto_ucayali":    "#0072B2",  # azul  - llanura
    "selva_sur":         "#D55E00",  # bermellón - selva sur
    "selva_alta_norte":  "#009E73",  # verde-azulado
    "selva_alta_central":"#E69F00",  # naranja
}
SUBREG_LAB = {
    "loreto_ucayali": "Llanura amazónica", "selva_sur": "Selva sur",
    "selva_alta_norte": "Selva alta norte", "selva_alta_central": "Selva alta central",
}
CENTROID = {
    "iquitos": (-73.254, -3.749), "pucallpa": (-74.554, -8.379),
    "yurimaguas": (-76.082, -5.900), "puerto_maldonado": (-69.189, -12.593),
    "jaen": (-78.808, -5.708), "bagua_grande": (-78.442, -5.755),
    "tarapoto": (-76.372, -6.484), "moyobamba": (-76.972, -6.034),
    "rioja": (-77.166, -6.057), "nueva_cajamarca": (-77.308, -5.942),
    "satipo": (-74.638, -11.252), "tocache": (-76.515, -8.184),
    "la_merced": (-75.339, -11.057), "tingo_maria": (-75.999, -9.296),
    "chachapoyas": (-77.869, -6.229),
}
NAME = {"puerto_maldonado": "Pto. Maldonado", "nueva_cajamarca": "N. Cajamarca",
        "bagua_grande": "Bagua Grande", "tingo_maria": "Tingo María",
        "la_merced": "La Merced"}
def nm(c): return NAME.get(c, c.capitalize())


def load():
    rows = {}
    with open(os.path.join(ROOT, "tabla_maestra_paper.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["ciudad"]] = r
    def fl(v):
        try: return float(v)
        except (TypeError, ValueError): return np.nan
    data = []
    for c, r in rows.items():
        night = [fl(r[k]) for k in ("SUHI_noche_modis1km_C", "SUHI_noche_ECOSTRESS70m_C",
                                    "SUHI_noche_ASTER90m_C")]
        night = [x for x in night if not np.isnan(x)]
        data.append(dict(
            city=c, sub=r["subregion"],
            day=fl(r["SUHI_dia_landsat30m_multianual_C"]),
            refbos=fl(r["ref_bosque_dia_C"]),
            e7imp=fl(r["SUHI_dia_E7_imperm_median_C"]),
            e4imp=fl(r["SUHI_dia_E4_imperm_2020_C"]),
            n_modis=fl(r["SUHI_noche_modis1km_C"]),
            n_eco=fl(r["SUHI_noche_ECOSTRESS70m_C"]),
            n_ast=fl(r["SUHI_noche_ASTER90m_C"]),
            n_mean=(np.mean(night) if night else np.nan),
        ))
    return data


# ---------- FIG 1: mapa (distribución espacial) SUHI diurno ----------
def fig_mapa(data):
    # desplazamiento de etiqueta (dx,dy en puntos, alineación h) para de-colisionar
    LBLOFF = {
        "iquitos": (10, 0, "left"), "pucallpa": (10, -2, "left"),
        "yurimaguas": (12, 9, "left"), "puerto_maldonado": (-10, -12, "right"),
        "jaen": (-4, 16, "center"), "bagua_grande": (-12, -12, "right"),
        "tarapoto": (20, -16, "left"), "moyobamba": (-2, -26, "center"),
        "rioja": (-16, -2, "right"), "nueva_cajamarca": (-12, 13, "right"),
        "satipo": (12, -4, "left"), "tocache": (12, 4, "left"),
        "la_merced": (-6, 14, "center"), "tingo_maria": (12, -2, "left"),
        "chachapoyas": (-14, -14, "right"),
    }
    d = [x for x in data if not np.isnan(x["day"])]
    fig, ax = plt.subplots(figsize=(5.6, 6.2))
    lons = [CENTROID[x["city"]][0] for x in d]
    lats = [CENTROID[x["city"]][1] for x in d]
    vals = [x["day"] for x in d]
    sc = ax.scatter(lons, lats, c=vals, s=110, cmap="YlOrRd",
                    vmin=3, vmax=8, edgecolor="#333333", linewidth=0.8, zorder=3)
    for x, lo, la in zip(d, lons, lats):
        dx, dy, ha = LBLOFF[x["city"]]
        ax.annotate(f"{nm(x['city'])} ({x['day']:.1f})", (lo, la),
                    textcoords="offset points", xytext=(dx, dy), fontsize=6.3,
                    va="center", ha=ha, color="#222222",
                    arrowprops=dict(arrowstyle="-", lw=0.4, color="#AAAAAA",
                                    shrinkA=0, shrinkB=4))
    ax.set_xlabel("Longitud (°)"); ax.set_ylabel("Latitud (°)")
    ax.set_title("SUHI diurna (°C) — 15 ciudades de la Amazonía peruana")
    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(True, color="#EEEEEE", linewidth=0.6, zorder=0)
    cb = fig.colorbar(sc, ax=ax, shrink=0.55, pad=0.02)
    cb.set_label("SUHI diurna Landsat 30 m (°C)", fontsize=8)
    cb.outline.set_linewidth(0.5)
    fig.text(0.01, 0.01, "SUHI sobre impermeable, serie DW 2016-2025", fontsize=6,
             color="#888888")
    fig.savefig(os.path.join(OUT, "fig1_mapa_suhi_dia.png"))
    fig.savefig(os.path.join(OUT, "fig1_mapa_suhi_dia.pdf"))
    plt.close(fig)


# ---------- FIG 2: SUHI día (barras) + noche multi-sensor (puntos) ----------
def fig_dia_noche(data):
    d = [x for x in data if not np.isnan(x["day"])]
    d.sort(key=lambda x: x["day"])
    y = np.arange(len(d)); labels = [nm(x["city"]) for x in d]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.4, 5.4), sharey=True,
                                 gridspec_kw=dict(width_ratios=[1.4, 1]))
    # panel día
    cols = [SUBREG_COL[x["sub"]] for x in d]
    a1.barh(y, [x["day"] for x in d], color=cols, height=0.62, zorder=3)
    for yi, x in zip(y, d):
        a1.text(x["day"] + 0.08, yi, f"{x['day']:.1f}", va="center", fontsize=7,
                color="#222222")
    a1.set_yticks(y); a1.set_yticklabels(labels, fontsize=8)
    a1.set_xlabel("SUHI diurna (°C)"); a1.set_xlim(0, 8.6)
    a1.set_title("Día — Landsat 30 m")
    a1.grid(True, axis="x", color="#EEEEEE", linewidth=0.6, zorder=0)
    # panel noche multi-sensor
    a2.axvline(0, color="#BBBBBB", linewidth=0.8, zorder=1)
    mk = [("n_modis", "o", "MODIS 1 km", "#0072B2"),
          ("n_eco", "s", "ECOSTRESS 70 m", "#D55E00"),
          ("n_ast", "^", "ASTER 90 m", "#009E73")]
    for yi, x in zip(y, d):
        for key, m, _lab, col in mk:
            v = x[key]
            if not np.isnan(v):
                a2.scatter(v, yi, marker=m, s=34, color=col, edgecolor="white",
                           linewidth=0.5, zorder=3)
    a2.set_xlabel("SUHI nocturna (°C)"); a2.set_xlim(-0.7, 1.0)
    a2.set_title("Noche — multi-sensor")
    a2.grid(True, axis="x", color="#EEEEEE", linewidth=0.6, zorder=0)
    handles = [Line2D([0], [0], marker=m, color="w", markerfacecolor=col,
                      markeredgecolor="white", markersize=7, label=lab)
               for _k, m, lab, col in mk]
    a2.legend(handles=handles, fontsize=6.8, loc="lower right", frameon=False)
    # leyenda subregión (panel día)
    sh = [mpl.patches.Patch(color=SUBREG_COL[k], label=SUBREG_LAB[k])
          for k in ["loreto_ucayali", "selva_sur", "selva_alta_norte", "selva_alta_central"]]
    a1.legend(handles=sh, fontsize=6.5, loc="lower right", frameon=False, title="Subregión",
              title_fontsize=6.8)
    fig.suptitle("Isla de calor superficial urbana diurna y nocturna", fontsize=11,
                 fontweight="bold", y=1.00)
    fig.savefig(os.path.join(OUT, "fig2_suhi_dia_noche.png"))
    fig.savefig(os.path.join(OUT, "fig2_suhi_dia_noche.pdf"))
    plt.close(fig)


# ---------- FIG 3: recuperación del SUHI por método (efecto resolución) ----------
def fig_metodos():
    met = [("Downscaling\nclásico 100 m", 43, "#BDBDBD"),
           ("MODIS\n1 km", 68, "#9E9E9E"),
           ("E4 AlphaEarth\n10 m", 91, "#56B4E9"),
           ("E7 Sentinel-2\n10 m", 101, "#0072B2")]
    fig, ax = plt.subplots(figsize=(5.0, 3.8))
    x = np.arange(len(met))
    ax.bar(x, [m[1] for m in met], color=[m[2] for m in met], width=0.62, zorder=3)
    for xi, m in zip(x, met):
        ax.text(xi, m[1] + 1.5, f"{m[1]}%", ha="center", fontsize=8.5, fontweight="bold",
                color="#222222")
    ax.axhline(100, color="#D55E00", linewidth=1.0, linestyle="--", zorder=2)
    ax.text(3.45, 100, "Landsat 30 m\n(referencia)", fontsize=6.5, color="#D55E00",
            va="center", ha="left")
    ax.set_xticks(x); ax.set_xticklabels([m[0] for m in met], fontsize=7.5)
    ax.set_ylabel("SUHI diurna recuperada (% de Landsat)")
    ax.set_ylim(0, 118); ax.set_xlim(-0.6, 4.3)
    ax.set_title("Efecto de la resolución y el método (Iquitos 2020)")
    ax.grid(True, axis="y", color="#EEEEEE", linewidth=0.6, zorder=0)
    fig.savefig(os.path.join(OUT, "fig3_metodos_recuperacion.png"))
    fig.savefig(os.path.join(OUT, "fig3_metodos_recuperacion.pdf"))
    plt.close(fig)


# ---------- FIG 4: SUHI diurna vs temperatura del bosque de referencia ----------
def fig_scatter(data):
    d = [x for x in data if not np.isnan(x["day"]) and not np.isnan(x["refbos"])]
    fig, ax = plt.subplots(figsize=(5.2, 4.2))
    for sub in ["loreto_ucayali", "selva_sur", "selva_alta_norte", "selva_alta_central"]:
        pts = [x for x in d if x["sub"] == sub]
        if pts:
            ax.scatter([p["refbos"] for p in pts], [p["day"] for p in pts],
                       c=SUBREG_COL[sub], s=70, edgecolor="#333333", linewidth=0.6,
                       label=SUBREG_LAB[sub], zorder=3)
    for x in d:
        ax.annotate(nm(x["city"]), (x["refbos"], x["day"]), textcoords="offset points",
                    xytext=(5, 3), fontsize=6, color="#555555")
    # ajuste y r SIN Chachapoyas (outlier andino: bosque frío de altura, régimen distinto)
    dfit = [x for x in d if x["city"] != "chachapoyas"]
    xs = np.array([x["refbos"] for x in dfit]); ys = np.array([x["day"] for x in dfit])
    b, a = np.polyfit(xs, ys, 1)
    xf = np.linspace(xs.min(), xs.max(), 50)
    r = np.corrcoef(xs, ys)[0, 1]
    ax.plot(xf, a + b * xf, color="#666666", linewidth=1.2, linestyle="--", zorder=2)
    ax.text(0.04, 0.94, f"r = {r:.2f}\n(sin Chachapoyas,\noutlier andino)",
            transform=ax.transAxes, fontsize=7.5, color="#444444", va="top")
    ax.set_xlabel("Temperatura del bosque de referencia (°C)")
    ax.set_ylabel("SUHI diurna (°C)")
    ax.set_title("La SUHI crece con la temperatura de la matriz de bosque")
    ax.grid(True, color="#EEEEEE", linewidth=0.6, zorder=0)
    ax.legend(fontsize=6.8, loc="lower right", frameon=False)
    fig.savefig(os.path.join(OUT, "fig4_suhi_vs_bosque.png"))
    fig.savefig(os.path.join(OUT, "fig4_suhi_vs_bosque.pdf"))
    plt.close(fig)


# ---------- FIG 5: consistencia E4 vs E7 (métodos finos) ----------
def fig_e4_e7():
    import csv as _csv
    rows = list(_csv.DictReader(open(os.path.join(ROOT, "tabla_maestra_paper.csv"),
                                     encoding="utf-8")))
    def fl(v):
        try: return float(v)
        except (TypeError, ValueError): return np.nan
    pts = []
    for r in rows:
        e7 = fl(r["SUHI_dia_E7_imperm_median_C"]); e4 = fl(r["SUHI_dia_E4_imperm_2020_C"])
        if not (np.isnan(e7) or np.isnan(e4)):
            pts.append((r["ciudad"], r["subregion"], e4, e7))
    e4 = np.array([p[2] for p in pts]); e7 = np.array([p[3] for p in pts])
    r = np.corrcoef(e4, e7)[0, 1]
    fig, ax = plt.subplots(figsize=(4.6, 4.6))
    lim = [1.5, 7.5]
    ax.plot(lim, lim, color="#BBBBBB", linewidth=1.0, linestyle="--", zorder=1)
    ax.text(6.7, 6.95, "1:1", color="#999999", fontsize=7, rotation=45, ha="center")
    for c, sub, x, y in pts:
        ax.scatter(x, y, c=SUBREG_COL.get(sub, "#888888"), s=62, edgecolor="#333333",
                   linewidth=0.6, zorder=3)
    ax.annotate("Pucallpa", (6.51, 6.61), fontsize=6, xytext=(4, 4),
                textcoords="offset points", color="#555555")
    ax.annotate("Iquitos", (5.94, 6.77), fontsize=6, xytext=(4, 2),
                textcoords="offset points", color="#555555")
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
    ax.text(0.05, 0.93, f"r = {r:.3f}\nE4/E7 ≈ 90 %", transform=ax.transAxes,
            fontsize=8, va="top", color="#444444")
    ax.set_xlabel("SUHI diurna E4 — AlphaEarth (°C)")
    ax.set_ylabel("SUHI diurna E7 — Sentinel-2 (°C)")
    ax.set_title("Consistencia de los métodos finos (n=%d)" % len(pts))
    ax.grid(True, color="#EEEEEE", linewidth=0.6, zorder=0)
    sh = [mpl.patches.Patch(color=SUBREG_COL[k], label=SUBREG_LAB[k])
          for k in ["loreto_ucayali", "selva_sur", "selva_alta_norte", "selva_alta_central"]]
    ax.legend(handles=sh, fontsize=6, loc="lower right", frameon=False)
    fig.savefig(os.path.join(OUT, "fig5_e4_vs_e7.png"))
    fig.savefig(os.path.join(OUT, "fig5_e4_vs_e7.pdf"))
    plt.close(fig)


# ---------- FIG 8: validación SUHI fino E7 (impermeable) vs Landsat multianual ----------
def fig_e7_landsat(data):
    d = [x for x in data if not np.isnan(x["day"]) and not np.isnan(x["e7imp"])]
    xs = np.array([x["day"] for x in d]); ys = np.array([x["e7imp"] for x in d])
    r = np.corrcoef(xs, ys)[0, 1]
    fig, ax = plt.subplots(figsize=(4.7, 4.7))
    lim = [3, 8.5]
    ax.plot(lim, lim, color="#BBBBBB", lw=1.0, ls="--", zorder=1)
    ax.text(8.0, 8.25, "1:1", color="#999", fontsize=7, rotation=45, ha="center")
    for x in d:
        ax.scatter(x["day"], x["e7imp"], c=SUBREG_COL.get(x["sub"], "#888"), s=62,
                   edgecolor="#333", linewidth=0.6, zorder=3)
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
    ax.text(0.05, 0.94, f"r = {r:.2f}\nn = {len(d)}", transform=ax.transAxes,
            fontsize=8, va="top", color="#444")
    ax.set_xlabel("SUHI diurna Landsat 30 m multianual (°C)")
    ax.set_ylabel("SUHI diurna E7 fino 10 m,\nimpermeable, mediana multi-año (°C)")
    ax.set_title("Validación del SUHI fino sobre impermeable")
    ax.grid(True, color="#EEEEEE", lw=0.6, zorder=0)
    sh = [mpl.patches.Patch(color=SUBREG_COL[k], label=SUBREG_LAB[k])
          for k in ["loreto_ucayali", "selva_sur", "selva_alta_norte", "selva_alta_central"]]
    ax.legend(handles=sh, fontsize=6, loc="lower right", frameon=False)
    fig.savefig(os.path.join(OUT, "fig8_e7imperm_vs_landsat.png"))
    fig.savefig(os.path.join(OUT, "fig8_e7imperm_vs_landsat.pdf"))
    plt.close(fig)


def main():
    data = load()
    fig_mapa(data)
    fig_dia_noche(data)
    fig_metodos()
    fig_scatter(data)
    fig_e4_e7()
    fig_e7_landsat(data)
    print("Figuras generadas en", OUT)
    for f in sorted(os.listdir(OUT)):
        print("  ", f)


if __name__ == "__main__":
    main()
