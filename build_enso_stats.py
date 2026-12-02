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
# Universo del estudio leido de DISCO (config.ciudades_estudio). Antes era una
# lista de 15 ciudades cableada a mano que incluia a Jaen, Bagua Grande y
# Chachapoyas -las tres incumplen C1, region natural Selva- y que no recogia
# ninguna de las 19 ampliaciones ya procesadas.
CITIES = config.ciudades_estudio("resumen_anual_mapbiomas.csv")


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
            if r.get("flag_calidad") not in config.FLAGS_UTILES:
                continue
            try:
                yr = int(r["anio"]); suhi = float(r["SUHI_A_expansion_C"])
                ref = float(r["ref_bosque_LST_C"])
            except (ValueError, KeyError, TypeError):
                continue
            ph, oni = phase_and_oni(yr)
            # el impermeable es exacto por construccion: SUHI = imperm - bosque
            rows.append(dict(city=c, year=yr, suhi=suhi, ref=ref,
                             imp=ref + suhi, phase=ph, oni=oni))
        if len(rows) >= 5:
            smed = np.median([x["suhi"] for x in rows])
            rmed = np.median([x["ref"] for x in rows])
            imed = np.median([x["imp"] for x in rows])
            for x in rows:
                x["suhi_an"] = x["suhi"] - smed   # anomalia por ciudad
                x["ref_an"] = x["ref"] - rmed
                x["imp_an"] = x["imp"] - imed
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


def por_ciudad(recs):
    """El mismo contraste, ciudad a ciudad.

    Con ~30 anos por ciudad repartidos en tres fases, cada prueba individual tiene
    poca potencia: se reporta el contraste El Nino - La Nina y su p, y se controla
    la tasa de falsos positivos sobre las N pruebas (una por ciudad) con
    Benjamini-Hochberg al
    10 %, igual que en el efecto del mes (§12.5).
    """
    filas = []
    for c in sorted({r["city"] for r in recs}):
        rs = [r for r in recs if r["city"] == c]
        f = {"ciudad": c, "n_anios": len(rs)}
        for key, suf in (("suhi_an", "SUHI"), ("ref_an", "bosque"),
                         ("imp_an", "impermeable")):
            en = np.array([r[key] for r in rs if r["phase"] == "el_nino"])
            ln = np.array([r[key] for r in rs if r["phase"] == "la_nina"])
            ne = np.array([r[key] for r in rs if r["phase"] == "neutral"])
            f[f"n_el_nino"] = int(en.size)
            f[f"n_neutral"] = int(ne.size)
            f[f"n_la_nina"] = int(ln.size)
            if en.size >= 3 and ln.size >= 3:
                p = float(stats.mannwhitneyu(en, ln, alternative="two-sided").pvalue)
                f[f"med_el_nino_{suf}"] = round(float(np.median(en)), 3)
                f[f"med_la_nina_{suf}"] = round(float(np.median(ln)), 3)
                f[f"contraste_{suf}"] = round(float(np.median(en) - np.median(ln)), 3)
                f[f"p_{suf}"] = round(p, 4)
            else:
                for k in (f"med_el_nino_{suf}", f"med_la_nina_{suf}",
                          f"contraste_{suf}", f"p_{suf}"):
                    f[k] = None
        filas.append(f)

    # Benjamini-Hochberg al 10 % sobre las pruebas de cada variable
    for suf in ("SUHI", "bosque", "impermeable"):
        ps = sorted((f[f"p_{suf}"], i) for i, f in enumerate(filas)
                    if f.get(f"p_{suf}") is not None)
        m = len(ps)
        corte = 0.0
        for k, (p, _) in enumerate(ps, start=1):
            if p <= 0.10 * k / m:
                corte = p
        for f in filas:
            p = f.get(f"p_{suf}")
            f[f"solido_{suf}"] = bool(p is not None and p <= corte)
    return filas


def main():
    recs = load()
    print(f"n registros ciudad-año publicables = {len(recs)} ({len(set(r['city'] for r in recs))} ciudades)")
    res = {}
    groups = {}
    for key, lab in [("imp_an", "LST superficie impermeable (anomalía, °C)"),
                     ("ref_an", "LST bosque (anomalía, °C)"),
                     ("suhi_an", "SUHI A (anomalía, °C)")]:
        r, g = analyze(recs, key, lab); res[key] = r; groups[key] = g
        print(f"\n### {lab} ###")
        print(f"  medianas por fase: ElNino={r['median_el_nino']:+.2f}  Neutral={r['median_neutral']:+.2f}  "
              f"LaNina={r['median_la_nina']:+.2f} (°C, anomalía)")
        print(f"  Kruskal-Wallis H={r['kruskal_H']} p={r['kruskal_p']:.4f}  |  "
              f"Mann-Whitney ElNino vs LaNina p={r['mannwhitney_ElNino_vs_LaNina_p']:.4f}")
        print(f"  Spearman vs ONI: rho={r['spearman_rho_vs_ONI']:+.2f} p={r['spearman_p']:.4f} "
              f"(n={len(recs)})")

    # las anomalias ciudad-ano, para poder rehacer figuras sin recomputar
    cols = ["city", "year", "phase", "oni", "suhi", "ref", "imp",
            "suhi_an", "ref_an", "imp_an"]
    with open(os.path.join(ROOT, "enso_anomalias.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows([{k: (round(r[k], 4) if isinstance(r[k], float) else r[k])
                      for k in cols} for r in recs])

    filas = por_ciudad(recs)
    campos = sorted({k for f in filas for k in f},
                    key=lambda k: (k != "ciudad", k))
    with open(os.path.join(ROOT, "enso_por_ciudad.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader(); w.writerows(filas)
    n_sol = sum(1 for f in filas if f.get("solido_SUHI"))
    print(f"\n### Ciudad a ciudad ###")
    print(f"  {n_sol} de {len(filas)} ciudades con contraste El Niño vs La Niña "
          f"sólido sobre el SUHI tras Benjamini-Hochberg 10 %")
    for f in sorted(filas, key=lambda f: -(f.get("contraste_SUHI") or 0)):
        m = "*" if f.get("solido_SUHI") else " "
        print(f"  {f['ciudad']:18}{(f.get('contraste_SUHI') or 0):+6.2f} °C  "
              f"p={f.get('p_SUHI')} {m}")

    doc = {"producto": "modulacion ENSO de la LST del bosque y del SUHI (§11.5)",
           "n_records": len(recs), "results": res,
           "por_ciudad": filas,
           "n_ciudades_contraste_solido_SUHI": n_sol,
           "control_falsos_positivos": ("Benjamini-Hochberg 10 %% sobre %d pruebas"
                                       % len(CITIES)),
           "lectura": ("la fase ENSO no modula el SUHI de forma utilizable: mueve "
                       "las dos superficies en el mismo sentido y la resta lo "
                       "cancela, igual que el mes de captura (§12.5)")}
    try:
        from procedencia import sello
        import sys as _sys
        doc.update(sello("build_enso_stats.py", argv=_sys.argv))
    except Exception:
        pass
    for fn in ("enso_stats.json", "enso_stats_FUENTES.json"):
        with open(os.path.join(ROOT, fn), "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=2, ensure_ascii=False)

    # Figura: boxplots de anomalía por fase (bosque y SUHI)
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 4.2))
    COL = {"el_nino": "#d1495b", "neutral": "#9aa0a6", "la_nina": "#2c7bb6"}
    order = ["el_nino", "neutral", "la_nina"]; labs = ["El Niño", "Neutral", "La Niña"]
    for ax, (key, lab) in zip(axes, [("ref_an", "LST bosque de referencia"),
                                     ("suhi_an", "SUHI A")]):  # noqa: figura antigua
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
