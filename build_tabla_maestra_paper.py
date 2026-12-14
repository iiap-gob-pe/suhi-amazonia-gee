"""Consolida los resultados SUHI/UTFVI (CORREGIDOS: impermeable_t) de las 15 ciudades.

Nuevo formato de suhi_utfvi_fino.json: tags dia_E7_<año>/dia_E4_<año>/noche_*, con
SUHI_expansion_C (impermeable, PRINCIPAL) y SUHI_panel_C (urbano_max, diagnóstico).

Por ciudad:
  - DÍA E7 fino: MEDIANA multi-año de SUHI_expansion (robusta a años nubosos) + n + sd, y panel.
  - DÍA E4 fino (2020): expansion + panel.
  - DÍA Landsat multianual (resumen_SUHI_multiciudad, ya impermeable) y MODIS 1 km.
  - NOCHE: ECOSTRESS/ASTER SUHI_expansion (impermeable) + MODIS.

Salida: <OUTPUT>/tabla_maestra_paper.csv
"""
from __future__ import annotations
import csv, json, os, statistics as st
import numpy as np
import config

ROOT = config.OUTPUT_DIR
# Universo del estudio leido de DISCO (config.ciudades_estudio). Antes era una
# lista de 15 ciudades cableada a mano que incluia a Jaen, Bagua Grande y
# Chachapoyas -las tres incumplen C1, region natural Selva- y que no recogia
# ninguna de las 19 ampliaciones ya procesadas.
# Esta tabla usa la serie HOMOGENEA MapBiomas, que solo existe para las 15
# primeras ciudades, asi que su universo son las 12 amazonicas de entre ellas.
# Universo MEDIDO (config.ciudades_analizadas): este producto se cita
# como resultado, de modo que no puede incluir una ciudad sin ningun
# ano util. Ver la nota de ciudades_analizadas en config.py.
CITIES = config.ciudades_analizadas("resumen_anual_mapbiomas.csv")
SUBREG = {"iquitos": "loreto_ucayali", "pucallpa": "loreto_ucayali",
          "yurimaguas": "loreto_ucayali", "puerto_maldonado": "selva_sur",
          "jaen": "selva_alta_norte", "bagua_grande": "selva_alta_norte",
          "tarapoto": "selva_alta_norte", "moyobamba": "selva_alta_norte",
          "rioja": "selva_alta_norte", "nueva_cajamarca": "selva_alta_norte",
          "tocache": "selva_alta_norte", "chachapoyas": "selva_alta_norte",
          "tingo_maria": "selva_alta_central", "la_merced": "selva_alta_central",
          "satipo": "selva_alta_central"}


def _fino(city):
    fp = os.path.join(ROOT, city, "lst_fina", "suhi_utfvi_fino.json")
    if not os.path.exists(fp):
        return []
    return json.load(open(fp, encoding="utf-8"))


def _e7_series(recs):
    """(mediana, sd, n, dict{año:exp}) de SUHI_expansion de los dia_E7_<año>,
    excluyendo años con estrés urbano <10% (producto casi vacío/nuboso)."""
    ex = {}
    for r in recs:
        if r["tag"].startswith("dia_E7_") and r.get("SUHI_expansion_C") is not None:
            est = r.get("utfvi_estres_urbano_pct")
            if est is not None and est < 10:      # descarta año nuboso (p.ej. 2018)
                continue
            y = int(r["tag"].split("_")[-1]); ex[y] = r["SUHI_expansion_C"]
    if not ex:
        return (None, None, 0, {})
    vals = list(ex.values())
    med = round(float(np.median(vals)), 2)
    sd = round(float(np.std(vals, ddof=1)), 2) if len(vals) > 1 else 0.0
    return (med, sd, len(vals), ex)


def _tag(recs, tag, key):
    for r in recs:
        if r["tag"] == tag:
            return r.get(key)
    return None


def _modis_dn(city):
    fp = os.path.join(ROOT, city, "resumen_diurno_nocturno.csv")
    if not os.path.exists(fp):
        return (None, None)
    d, n = [], []
    for r in csv.DictReader(open(fp, encoding="utf-8")):
        try:
            d.append(float(r["SUHI_dia_C"])); n.append(float(r["SUHI_noche_C"]))
        except (ValueError, KeyError):
            pass
    return (round(st.mean(d), 2) if d else None, round(st.mean(n), 2) if n else None)


def main():
    land = {}
    # serie DW 2016-2025 (impermeable) como SUHI de día principal; MapBiomas como largo plazo
    fp_v2 = os.path.join(ROOT, "resumen_SUHI_multiciudad_v2.csv")
    src = fp_v2 if os.path.exists(fp_v2) else os.path.join(ROOT, "resumen_SUHI_multiciudad.csv")
    with open(src, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            land[r["ciudad"]] = r

    rows = []
    for c in CITIES:
        L = land.get(c, {})
        recs = _fino(c)
        e7_med, e7_sd, e7_n, _ = _e7_series(recs)
        # numerador FIJO (impermeable_max): unica columna comparable con la noche (§5.2)
        e7_fija = [r["SUHI_expfija_C"] for r in recs
                   if r["tag"].startswith("dia_E7_") and r.get("SUHI_expfija_C") is not None
                   and not ((r.get("utfvi_estres_urbano_pct") or 100) < 10)]
        e7_fija_med = round(float(np.median(e7_fija)), 2) if e7_fija else None
        e7_panel = _tag(recs, "dia_E7_2020", "SUHI_panel_C")
        e4_exp = _tag(recs, "dia_E4_2020", "SUHI_expansion_C")
        e4_panel = _tag(recs, "dia_E4_2020", "SUHI_panel_C")
        modis_d, modis_n = _modis_dn(c)
        rows.append({
            "ciudad": c, "subregion": SUBREG.get(c, L.get("subregion", "")),
            "SUHI_dia_landsat30m_multianual_C": L.get("SUHI_dia_DW_2016_2025_C",
                                                      L.get("SUHI_A_medio_C", "")),
            "SUHI_dia_MapBiomas_1985_2025_C": L.get("SUHI_dia_MapBiomas_1985_2025_C", ""),
            "n_anios_pub_landsat": L.get("n_DW", L.get("n_anios_publicables", "")),
            "ref_bosque_dia_C": L.get("ref_DW_C", L.get("ref_bosque_medio_C", "")),
            "SUHI_dia_modis1km_C": modis_d,
            "SUHI_dia_E7_imperm_median_C": e7_med, "E7_sd_C": e7_sd, "E7_n_anios": e7_n,
            "SUHI_dia_E7_expfija_median_C": e7_fija_med,
            "SUHI_dia_E7_panel_2020_C": e7_panel,
            "SUHI_dia_E4_imperm_2020_C": e4_exp, "SUHI_dia_E4_panel_2020_C": e4_panel,
            "SUHI_noche_modis1km_C": modis_n,
            "SUHI_noche_ECOSTRESS70m_C": _tag(recs, "noche_ECOSTRESS", "SUHI_expansion_C"),
            "SUHI_noche_ASTER90m_C": _tag(recs, "noche_ASTER_climat", "SUHI_expansion_C"),
        })

    out = os.path.join(ROOT, "tabla_maestra_paper.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

    print(f"{'ciudad':17} {'Land':>6} {'MOD_d':>6} {'E7_imp':>7} {'sd':>4} {'n':>2} "
          f"{'E7_pan':>7} {'E4_imp':>7} {'N_ECO':>6} {'N_AST':>6}")
    for r in rows:
        g = lambda k: ("%.2f" % r[k]) if isinstance(r[k], (int, float)) else str(r[k] or "-")
        print(f"{r['ciudad']:17} {str(r['SUHI_dia_landsat30m_multianual_C']):>6} {g('SUHI_dia_modis1km_C'):>6} "
              f"{g('SUHI_dia_E7_imperm_median_C'):>7} {g('E7_sd_C'):>4} {str(r['E7_n_anios']):>2} "
              f"{g('SUHI_dia_E7_panel_2020_C'):>7} {g('SUHI_dia_E4_imperm_2020_C'):>7} "
              f"{g('SUHI_noche_ECOSTRESS70m_C'):>6} {g('SUHI_noche_ASTER90m_C'):>6}")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
