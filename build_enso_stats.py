"""Análisis estadístico ENSO de la serie SUHI histórica (Landsat, impermeable_t).

Pregunta: ¿la fase ENSO (El Niño/Neutral/La Niña, índice ONI de NOAA CPC) modula de
forma ESTADÍSTICAMENTE significativa (a) la LST del bosque de referencia y (b) la SUHI?

Método (robusto a n pequeño y a heterogeneidad entre ciudades):
  - Se agrupan las 15 ciudades usando ANOMALÍAS por ciudad (valor − mediana de la ciudad
    en años publicables), para remover el efecto de nivel de cada ciudad.
  - Kruskal-Wallis (no paramétrico) sobre las 3 fases; Mann-Whitney El Niño vs La Niña.
  - Correlación de Spearman de la anomalía vs ONI (proxy anual: ONI del evento; 0 neutral).
Fuente: <ciudad>/resumen_anual.csv (SUHI_A_expansion_C, ref_bosque_LST_C, flag_calidad).

Salida: <OUTPUT>/enso_stats.json + resumen en consola + figura fig7_enso.png
"""
from __future__ import annotations
import csv, json, os
import numpy as np
from scipy import stats
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

_MPL = tuple(int(x) for x in mpl.__version__.split(".")[:2])

import config

ROOT = config.OUTPUT_DIR
CITIES = ["iquitos","pucallpa","yurimaguas","puerto_maldonado","jaen","bagua_grande",
          "la_merced","rioja","tarapoto","moyobamba","nueva_cajamarca","satipo",
          "tocache","tingo_maria","chachapoyas"]


def phase_and_oni(year):
    for ev in config.CLIMATE_EVENTS:
        if ev["kind"] in ("el_nino", "la_nina") and ev["y0"] <= year <= ev["y1"]:
            return ev["kind"], ev.get("oni", 0.0)
    return "neutral", 0.0


def load():
    recs = []
    for c in CITIES:
        fp = os.path.join(ROOT, c, "resumen_anual_mapbiomas.csv")
        if not os.path.exists(fp):
            continue
        rows = []
        for r in csv.DictReader(open(fp, encoding="utf-8")):
            if r.get("flag_calidad") != "publicable":
                continue
            try:
                yr = int(r["anio"]); suhi = float(r["SUHI_A_expansion_C"])
                ref = float(r["ref_bosque_LST_C"])
            except (ValueError, KeyError, TypeError):
                continue
            ph, oni = phase_and_oni(yr)
            rows.append(dict(city=c, year=yr, suhi=suhi, ref=ref, phase=ph, oni=oni))
        if len(rows) >= 5:
            smed = np.median([x["suhi"] for x in rows])
            rmed = np.median([x["ref"] for x in rows])
            for x in rows:
                x["suhi_an"] = x["suhi"] - smed   # anomalia por ciudad
                x["ref_an"] = x["ref"] - rmed
            recs += rows
    return recs


def group(recs, key, phase):
    return np.array([r[key] for r in recs if r["phase"] == phase])


def analyze(recs, key, label):
    en, ne, ln = group(recs, key, "el_nino"), group(recs, key, "neutral"), group(recs, key, "la_nina")
    kw = stats.kruskal(en, ne, ln)
    mw = stats.mannwhitneyu(en, ln, alternative="two-sided")
    oni = np.array([r["oni"] for r in recs]); val = np.array([r[key] for r in recs])
    rho, prho = stats.spearmanr(oni, val)
    out = {
        "variable": label,
        "n_el_nino": int(en.size), "n_neutral": int(ne.size), "n_la_nina": int(ln.size),
        "median_el_nino": round(float(np.median(en)), 3),
        "median_neutral": round(float(np.median(ne)), 3),
        "median_la_nina": round(float(np.median(ln)), 3),
        "kruskal_H": round(float(kw.statistic), 2), "kruskal_p": float(kw.pvalue),
        "mannwhitney_ElNino_vs_LaNina_p": float(mw.pvalue),
        "spearman_rho_vs_ONI": round(float(rho), 3), "spearman_p": float(prho),
    }
    return out, (en, ne, ln)


def main():
    recs = load()
    print(f"n registros ciudad-año publicables = {len(recs)} ({len(set(r['city'] for r in recs))} ciudades)")
    res = {}
    groups = {}
    for key, lab in [("ref_an", "LST bosque (anomalía, °C)"),
                     ("suhi_an", "SUHI A (anomalía, °C)")]:
        r, g = analyze(recs, key, lab); res[key] = r; groups[key] = g
        print(f"\n### {lab} ###")
        print(f"  medianas por fase: ElNino={r['median_el_nino']:+.2f}  Neutral={r['median_neutral']:+.2f}  "
              f"LaNina={r['median_la_nina']:+.2f} (°C, anomalía)")
        print(f"  Kruskal-Wallis H={r['kruskal_H']} p={r['kruskal_p']:.4f}  |  "
              f"Mann-Whitney ElNino vs LaNina p={r['mannwhitney_ElNino_vs_LaNina_p']:.4f}")
        print(f"  Spearman vs ONI: rho={r['spearman_rho_vs_ONI']:+.2f} p={r['spearman_p']:.4f} "
              f"(n={len(recs)})")

    with open(os.path.join(ROOT, "enso_stats.json"), "w", encoding="utf-8") as f:
        json.dump({"n_records": len(recs), "results": res}, f, indent=2, ensure_ascii=False)

    # Figura: boxplots de anomalía por fase (bosque y SUHI)
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 4.2))
    COL = {"el_nino": "#d1495b", "neutral": "#9aa0a6", "la_nina": "#2c7bb6"}
    order = ["el_nino", "neutral", "la_nina"]; labs = ["El Niño", "Neutral", "La Niña"]
    for ax, (key, lab) in zip(axes, [("ref_an", "LST bosque de referencia"),
                                     ("suhi_an", "SUHI A")]):
        g = groups[key]
        # matplotlib renombro 'labels' -> 'tick_labels' en 3.9; soportar ambas
        kw = "tick_labels" if _MPL >= (3, 9) else "labels"
        bp = ax.boxplot(g, patch_artist=True, widths=0.6, **{kw: labs},
                        medianprops=dict(color="#222222", linewidth=1.4), showfliers=False)
        for patch, ph in zip(bp["boxes"], order):
            patch.set_facecolor(COL[ph]); patch.set_alpha(0.6); patch.set_edgecolor("#333333")
        ax.axhline(0, color="#bbbbbb", lw=0.8, ls="--")
        ax.set_title(lab, fontsize=10, fontweight="bold")
        ax.set_ylabel("Anomalía (°C)")
        p = res[key]["kruskal_p"]
        ax.text(0.5, 0.96, f"Kruskal-Wallis p = {p:.3f}", transform=ax.transAxes,
                ha="center", va="top", fontsize=8, color="#444444")
        ax.grid(True, axis="y", color="#eeeeee", lw=0.6)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.suptitle("Respuesta térmica a la fase ENSO — 15 ciudades amazónicas (anomalías por ciudad)",
                 fontsize=11, fontweight="bold")
    outdir = os.path.join(ROOT, "figuras_paper"); os.makedirs(outdir, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(outdir, f"fig7_enso.{ext}"), dpi=300, bbox_inches="tight")
    print(f"\n-> enso_stats.json  +  figuras_paper/fig7_enso.png")


if __name__ == "__main__":
    main()
