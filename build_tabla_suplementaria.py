"""Tabla suplementaria del artículo: comparación completa de métodos por ciudad.

Añade a la tabla maestra:
  - SUHI día Landsat MULTIANUAL (media ± sd de años publicables)  [incertidumbre]
  - SUHI día Landsat 2020 (mismo año que E7/E4)  [comparación justa fino vs grueso]
  - Recuperación E7/E4 respecto de Landsat-2020 por ciudad  [generaliza el hallazgo]
Lee <ciudad>/resumen_anual.csv (SUHI_A_expansion_C por año, flag_calidad).

Salida: <OUTPUT>/tabla_suplementaria.csv  +  tabla_suplementaria.md
"""
from __future__ import annotations
import csv, os
import numpy as np
import config

ROOT = config.OUTPUT_DIR
# Universo del estudio leido de DISCO (config.ciudades_estudio). Antes era una
# lista de 15 ciudades cableada a mano que incluia a Jaen, Bagua Grande y
# Chachapoyas -las tres incumplen C1, region natural Selva- y que no recogia
# ninguna de las 19 ampliaciones ya procesadas.
# Universo MEDIDO (config.ciudades_analizadas): este producto se cita
# como resultado, de modo que no puede incluir una ciudad sin ningun
# ano util. Ver la nota de ciudades_analizadas en config.py.
CITIES = config.ciudades_analizadas("resumen_anual.csv")
NAME = {"puerto_maldonado": "Pto. Maldonado", "nueva_cajamarca": "N. Cajamarca",
        "bagua_grande": "Bagua Grande", "tingo_maria": "Tingo María",
        "la_merced": "La Merced"}
def nm(c): return NAME.get(c, c.capitalize())


def fl(v):
    try: return float(v)
    except (TypeError, ValueError): return np.nan


def landsat_stats(city):
    """(media, sd, n) de años publicables y valor de 2020 (mismo año que E7)."""
    fp = os.path.join(ROOT, city, "resumen_anual_mapbiomas.csv")
    if not os.path.exists(fp):
        return (np.nan, np.nan, 0, np.nan)
    pub, y2020 = [], np.nan
    with open(fp, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v = fl(r.get("SUHI_A_expansion_C"))
            if r.get("flag_calidad") in config.FLAGS_UTILES and not np.isnan(v):
                pub.append(v)
            if r.get("anio") == "2020" and not np.isnan(v):
                y2020 = v
    if pub:
        return (float(np.mean(pub)), float(np.std(pub, ddof=1)) if len(pub) > 1 else 0.0,
                len(pub), y2020)
    return (np.nan, np.nan, 0, y2020)


def main():
    master = {r["ciudad"]: r for r in csv.DictReader(
        open(os.path.join(ROOT, "tabla_maestra_paper.csv"), encoding="utf-8"))}

    rows = []
    for c in CITIES:
        m = master.get(c, {})
        lmean, lsd, ln, l2020 = landsat_stats(c)
        e7 = fl(m.get("SUHI_dia_E7_imperm_median_C")); e4 = fl(m.get("SUHI_dia_E4_imperm_2020_C"))
        modis_d = fl(m.get("SUHI_dia_modis1km_C"))
        ref = lmean   # E7/E4 son medianas multi-año -> comparar vs Landsat MULTIANUAL
        rec_e7 = 100 * e7 / ref if (not np.isnan(e7) and not np.isnan(ref) and ref) else np.nan
        rec_e4 = 100 * e4 / ref if (not np.isnan(e4) and not np.isnan(ref) and ref) else np.nan
        rec_mod = 100 * modis_d / ref if (not np.isnan(modis_d) and not np.isnan(ref) and ref) else np.nan
        rows.append(dict(
            ciudad=nm(c), subregion=m.get("subregion", ""),
            land_multi=lmean, land_sd=lsd, n=ln, land_2020=l2020,
            modis_d=modis_d, e7=e7, e4=e4,
            rec_e7=rec_e7, rec_e4=rec_e4, rec_mod=rec_mod,
            n_modis=fl(m.get("SUHI_noche_modis1km_C")),
            n_eco=fl(m.get("SUHI_noche_ECOSTRESS70m_C")),
            eco_noches=m.get("ECOSTRESS_noches_usadas", ""),
            n_ast=fl(m.get("SUHI_noche_ASTER90m_C")),
            ast_noches=m.get("ASTER_noches_full", ""),
            ast_pos=m.get("ASTER_pos_pct", ""),
        ))

    # CSV
    out = os.path.join(ROOT, "tabla_suplementaria.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

    # Markdown
    def s(v, d=2):
        return "—" if (v is None or (isinstance(v, float) and np.isnan(v))) else f"{v:.{d}f}"
    md = []
    md.append("## Tabla S1. Día — SUHI por ciudad y método, y recuperación del fino vs Landsat-2020\n")
    md.append("| Ciudad | Subregión | Landsat multianual (°C) | n | Landsat 2020 (°C) | "
              "MODIS 1 km (°C) | E7 10 m (°C) | E4 10 m (°C) | Rec. MODIS | Rec. E7 | Rec. E4 |")
    md.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    recs_e7, recs_e4, recs_mod = [], [], []
    for r in rows:
        lm = f"{s(r['land_multi'])} ± {s(r['land_sd'])}" if not np.isnan(r['land_multi']) else "—"
        md.append(f"| {r['ciudad']} | {r['subregion']} | {lm} | {r['n']} | {s(r['land_2020'])} | "
                  f"{s(r['modis_d'])} | {s(r['e7'])} | {s(r['e4'])} | "
                  f"{s(r['rec_mod'],0)+'%' if not np.isnan(r['rec_mod']) else '—'} | "
                  f"{s(r['rec_e7'],0)+'%' if not np.isnan(r['rec_e7']) else '—'} | "
                  f"{s(r['rec_e4'],0)+'%' if not np.isnan(r['rec_e4']) else '—'} |")
        if not np.isnan(r['rec_e7']): recs_e7.append(r['rec_e7'])
        if not np.isnan(r['rec_e4']): recs_e4.append(r['rec_e4'])
        if not np.isnan(r['rec_mod']): recs_mod.append(r['rec_mod'])
    md.append("\n## Tabla S2. Noche — SUHI multi-sensor por ciudad (con n de noches)\n")
    md.append("| Ciudad | MODIS 1 km (°C) | ECOSTRESS (°C) | n noches ECO | ASTER (°C) | "
              "n noches ASTER | % noches ASTER + |")
    md.append("|---|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        md.append(f"| {r['ciudad']} | {s(r['n_modis'])} | {s(r['n_eco'])} | {r['eco_noches']} | "
                  f"{s(r['n_ast'])} | {r['ast_noches']} | {r['ast_pos']} |")
    md.append("")
    def stat(a):
        if not a:
            return "sin datos"
        a = np.array(a); return f"media {a.mean():.0f} %, rango {a.min():.0f}–{a.max():.0f} %, n={len(a)}"
    md.append(f"**Recuperación media del SUHI-2020 vs Landsat-2020 (15 ciudades):** "
              f"MODIS 1 km = {stat(recs_mod)}; E4 10 m = {stat(recs_e4)}; E7 10 m = {stat(recs_e7)}.")
    with open(os.path.join(ROOT, "tabla_suplementaria.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    print("\n".join(md))
    print(f"\n-> {out}\n-> tabla_suplementaria.md")


if __name__ == "__main__":
    main()
