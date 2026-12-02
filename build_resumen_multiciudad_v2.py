"""Resumen SUHI multi-ciudad CONSISTENTE, desde las series homogéneas sobre IMPERMEABLE:
  - DW (2016-2025):        resumen_anual_dw.csv        -> media SUHI_A_expansion (era Sentinel-2/DW)
  - MapBiomas (1985-2025): resumen_anual_mapbiomas.csv -> media SUHI_A_expansion (registro largo)
Ambas medias por ciudad (solo años publicables). Reemplaza al resumen_SUHI_multiciudad.csv viejo,
que estaba sobre urbano_t/panel y con periodos mezclados (iquitos full vs resto 2016-2025).

Salida: <OUTPUT>/resumen_SUHI_multiciudad_v2.csv + comparación en consola.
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
CITIES = config.ciudades_estudio("resumen_anual_mapbiomas.csv")


def series_mean(city, fname, y0=None, y1=None):
    fp = os.path.join(ROOT, city, fname)
    if not os.path.exists(fp):
        return (None, None, 0)
    suhi, ref = [], []
    for r in csv.DictReader(open(fp, encoding="utf-8")):
        if r.get("flag_calidad") not in config.FLAGS_UTILES:
            continue
        y = int(r["anio"])
        if (y0 and y < y0) or (y1 and y > y1):
            continue
        try:
            suhi.append(float(r["SUHI_A_expansion_C"])); ref.append(float(r["ref_bosque_LST_C"]))
        except (ValueError, KeyError):
            pass
    if not suhi:
        return (None, None, 0)
    return (round(float(np.mean(suhi)), 2), round(float(np.mean(ref)), 2), len(suhi))


def old_value(city):
    fp = os.path.join(ROOT, "resumen_SUHI_multiciudad.csv")
    for r in csv.DictReader(open(fp, encoding="utf-8")):
        if r["ciudad"] == city:
            return r.get("SUHI_A_medio_C", "")
    return ""


def main():
    rows = []
    for c in CITIES:
        dw, dw_ref, dw_n = series_mean(c, "resumen_anual_dw.csv")
        mb, mb_ref, mb_n = series_mean(c, "resumen_anual_mapbiomas.csv")
        rows.append({
            "ciudad": c,
            "SUHI_dia_DW_2016_2025_C": dw, "ref_DW_C": dw_ref, "n_DW": dw_n,
            "SUHI_dia_MapBiomas_1985_2025_C": mb, "ref_MB_C": mb_ref, "n_MB": mb_n,
            "SUHI_viejo_CSV_C": old_value(c),
        })
    out = os.path.join(ROOT, "resumen_SUHI_multiciudad_v2.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

    print(f"{'ciudad':17} {'DW16-25':>8} {'nDW':>3} {'MB85-24':>8} {'nMB':>3} {'viejo':>7}")
    for r in rows:
        g = lambda k: ("%.2f" % r[k]) if isinstance(r[k], float) else str(r[k] or "-")
        print(f"{r['ciudad']:17} {g('SUHI_dia_DW_2016_2025_C'):>8} {str(r['n_DW']):>3} "
              f"{g('SUHI_dia_MapBiomas_1985_2025_C'):>8} {str(r['n_MB']):>3} {str(r['SUHI_viejo_CSV_C']):>7}")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
