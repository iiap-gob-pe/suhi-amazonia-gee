"""Re-aplica las banderas de calidad con el nivel DIAGNOSTICO
(`cobertura_baja_limpio`) sobre las series ya calculadas.

No recalcula LST ni SUHI: solo vuelve a evaluar `report.quality_flag` con los
valores de cobertura, conteo de escenas y SUHI que ya estan en el CSV, de modo
que los años con cobertura entre COVERAGE_DIAGNOSTIC y COVERAGE_MIN que pasaron
los controles fisicos dejen de confundirse con los que no tienen dato.

Actua sobre resumen_anual.csv, resumen_anual_dw.csv y resumen_anual_mapbiomas.csv
(y sus JSON), porque las tres series comparten el mismo criterio de calidad.

Uso:
    python reflag_cobertura_diagnostico.py --ciudad iquitos
    python reflag_cobertura_diagnostico.py --todas
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import shutil

import config
from run_todas_ciudades import TODAS
from suhi_gee import report as R

print = functools.partial(print, flush=True)

SERIES = [("resumen_anual.csv", "reporte_calidad.json"),
          ("resumen_anual_dw.csv", "reporte_calidad_dw.json"),
          ("resumen_anual_mapbiomas.csv", "reporte_calidad_mapbiomas.json")]


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _i(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def reflag(ciudad: str) -> int:
    root = config.city_output_dir(ciudad)
    ref_min = config.ref_lst_min_plausible(config.city_elev_m(ciudad))
    cambios_totales = 0

    for csv_name, json_name in SERIES:
        fp = os.path.join(root, csv_name)
        if not os.path.isfile(fp):
            continue
        with open(fp, encoding="utf-8") as fh:
            filas = list(csv.DictReader(fh))
        if not filas:
            continue
        cols = list(filas[0].keys())

        cambios = []
        for r in filas:
            cu, cb = _f(r.get("cobertura_urbano")), _f(r.get("cobertura_bosque"))
            if cu is None or cb is None:
                continue
            suhi = {"A_expansion": _f(r.get("SUHI_A_expansion_C")),
                    "ref_forest_median_C": _f(r.get("ref_bosque_LST_C"))}
            nuevo = R.quality_flag(cu, cb, _i(r.get("n_escenas_landsat")), suhi,
                                   ref_min_c=ref_min,
                                   suhi_min_c=config.suhi_min_plausible(ciudad))
            if nuevo != (r.get("flag_calidad") or ""):
                cambios.append((r["anio"], r.get("flag_calidad"), nuevo,
                                min(cu, cb), suhi["A_expansion"]))
                r["flag_calidad"] = nuevo

        if cambios:
            if not os.path.isfile(fp + ".preflag"):
                shutil.copy2(fp, fp + ".preflag")
            with open(fp, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
                w.writeheader(); w.writerows(filas)
            jp = os.path.join(root, json_name)
            if os.path.isfile(jp):
                with open(jp, encoding="utf-8") as fh:
                    d = json.load(fh)
                por = {int(a["anio"]): a for a in d.get("anios", [])}
                for r in filas:
                    a = por.get(int(r["anio"]))
                    if a is not None:
                        a["flag_calidad"] = r["flag_calidad"]
                with open(jp, "w", encoding="utf-8") as fh:
                    json.dump(d, fh, ensure_ascii=False, indent=2)
            for anio, viejo, nuevo, cov, suhi in cambios:
                s = "-" if suhi is None else f"{suhi:.2f}"
                print(f"  [{csv_name:28s}] {anio}: {viejo} -> {nuevo} "
                      f"(cobertura {cov:.2f}, SUHI {s})")
            cambios_totales += len(cambios)

    if not cambios_totales:
        print(f"[{ciudad}] sin cambios")
    return cambios_totales


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else [args.ciudad]
    if not ciudades or ciudades == [None]:
        raise SystemExit("indica --ciudad X o --todas")
    tot = 0
    for c in ciudades:
        print(f"[{c}]")
        tot += reflag(c)
    print(f"\n{tot} banderas actualizadas")


if __name__ == "__main__":
    main()
