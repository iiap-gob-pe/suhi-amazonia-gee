"""Recomputa EN LOCAL la serie anual Dynamic World (2016+) desde los rásters ya
descargados, con la máscara de referencia ACTUAL del disco.

Por qué existe: `build_dw_series.py` NO recalcula — solo filtra los años DW de la
serie que produjo la FASE 1. Por tanto, si cambia la REGLA de la referencia
natural (p. ej. al adoptar la referencia leñosa de valle seco, §4.5), la serie DW
seguiría arrastrando el valor viejo mientras el resto de productos ya usa el nuevo,
dejando dos definiciones conviviendo en la misma ciudad.

Este script cierra ese hueco reutilizando lo que ya está en disco —LST Landsat,
`mask_impermeable_<año>`, `mask_urbano_max`, `mask_bosque_ref_fijo`, `dw_label`— con
las MISMAS funciones locales que la serie MapBiomas (`PP.zonal_suhi`), así que no
re-descarga nada ni introduce un camino de cálculo distinto.

Salidas: resumen_anual_dw.csv y reporte_calidad_dw.json (mismo formato que
`build_dw_series.py`, para que `analisis_historico.py --suffix _dw` no cambie).

Uso:
    python rebuild_dw_series_local.py --ciudad jaen
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os

import config
from suhi_gee import postproc as PP
from suhi_gee import report as R

print = functools.partial(print, flush=True)

DW_YEAR_START = 2016


def _r(v, nd=3):
    try:
        return round(float(v), nd)
    except (TypeError, ValueError):
        return None


# Columnas de COMPOSICION TEMPORAL: que dias y meses componen el ano (§7.5bis).
# Las produce build_serie_anual_escenas.py; se copian a la serie anual para que
# un ano pueda auditarse sin abrir otro fichero. Si falta, la serie sale igual
# que antes: son columnas anadidas, no requeridas.
COLS_ESCENAS = ["fechas_escenas", "meses_escenas", "doy_mediano",
                "frac_estacion_seca"]


def composicion_temporal(out_root):
    """{anio: {columna: valor}} desde serie_anual_escenas.csv."""
    fp = os.path.join(out_root, "serie_anual_escenas.csv")
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                y = int(r["anio"])
            except (TypeError, ValueError, KeyError):
                continue
            out[y] = {"fechas_escenas": r.get("fechas", ""),
                      "meses_escenas": r.get("meses", ""),
                      "doy_mediano": r.get("doy_mediano", ""),
                      "frac_estacion_seca": r.get("frac_estacion_seca", "")}
    return out


def _n_escenas(out_root):
    """Nº de escenas por año, leído de la salida de FASE 1 (no es una serie)."""
    fp = os.path.join(out_root, "resumen_anual.csv")
    out = {}
    if os.path.isfile(fp):
        with open(fp, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                try:
                    out[int(r["anio"])] = int(float(r.get("n_escenas_landsat") or 0))
                except (TypeError, ValueError):
                    pass
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", required=True)
    ap.add_argument("--y0", type=int, default=DW_YEAR_START)
    ap.add_argument("--y1", type=int, default=config.YEAR_END)
    args = ap.parse_args()

    out_root = config.city_output_dir(args.ciudad)
    urbmax = os.path.join(out_root, "mask_urbano_max.tif")
    bos = os.path.join(out_root, "mask_bosque_ref_fijo.tif")
    if not os.path.isfile(bos):
        raise SystemExit(f"falta {bos}")

    elev = config.city_elev_m(args.ciudad)
    ref_min_c = config.ref_lst_min_plausible(elev)
    regla = ("leñosa nativa trees+shrub>%.1f (valle seco, §4.5)"
             % config.DW_DRY_VALLEY_WOODY_THRESH
             if args.ciudad in config.DRY_VALLEY_CITIES
             else "bosque húmedo TREES>%.1f" % config.DW_TREES_THRESH)
    print(f"[{args.ciudad}] referencia: {regla}")
    print(f"  umbral fisico ref_bosque >= {ref_min_c:.1f} C (elev {elev} m)")

    n_esc = _n_escenas(out_root)
    per_year = []
    for year in range(args.y0, args.y1 + 1):
        ydir = os.path.join(out_root, str(year))
        lst = os.path.join(ydir, f"LST_landsat_{year}.tif")
        imp = os.path.join(ydir, f"mask_impermeable_{year}.tif")
        lab = os.path.join(ydir, f"dw_label_{year}.tif")
        if not (os.path.isfile(lst) and os.path.isfile(imp) and os.path.isfile(lab)):
            print(f"  {year}: faltan rasters -> omitido")
            continue
        cov_u = PP.coverage_local(lst, imp)
        cov_f = PP.coverage_local(lst, bos)
        suhi = PP.zonal_suhi(lst, imp, urbmax, bos, lab)
        n = n_esc.get(year, 0)
        flag = R.quality_flag(cov_u, cov_f, n, suhi, ref_min_c=ref_min_c,
                              suhi_min_c=config.suhi_min_plausible(args.ciudad))
        per_year.append({
            "anio": year, "n_escenas_landsat": n,
            "cobertura_urbano": cov_u, "cobertura_bosque": cov_f,
            "flag_calidad": flag, "suhi": suhi,
            "fuente_mascara_urbana": "dynamic_world",
        })
        print(f"  {year}: A={_r(suhi.get('A_expansion'), 2)} "
              f"ref={_r(suhi.get('ref_forest_median_C'), 2)} "
              f"cob_u={cov_u:.2f} [{flag}]")

    csv_path = os.path.join(out_root, "resumen_anual_dw.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anio", "n_escenas_landsat", "cobertura_urbano",
                    "cobertura_bosque", "flag_calidad", "SUHI_A_expansion_C",
                    "SUHI_C_expansion_C", "ref_bosque_LST_C",
                    "fuente_mascara_urbana"] + COLS_ESCENAS)
        comp = composicion_temporal(out_root)
        for y in per_year:
            s = y["suhi"] or {}
            ct = comp.get(y["anio"], {})
            w.writerow([y["anio"], y["n_escenas_landsat"],
                        _r(y["cobertura_urbano"]), _r(y["cobertura_bosque"]),
                        y["flag_calidad"], _r(s.get("A_expansion")),
                        _r(s.get("C_expansion")), _r(s.get("ref_forest_median_C")),
                        "dynamic_world"] + [ct.get(k, "") for k in COLS_ESCENAS])

    json_path = os.path.join(out_root, "reporte_calidad_dw.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"ciudad": args.ciudad,
                   "serie": f"Dynamic World {args.y0}-{args.y1} (recomputada local)",
                   "referencia_natural": regla,
                   "anios": per_year}, f, ensure_ascii=False, indent=2)
    print(f"\nSerie DW recomputada: {len(per_year)} años -> {csv_path}")


if __name__ == "__main__":
    main()
