"""Regenera EN LOCAL la serie HÍBRIDA (resumen_anual.csv + reporte_calidad.json).

La serie híbrida es, por definición (§9), **MapBiomas en el tramo histórico +
Dynamic World en el moderno**. Como las dos series fuente ya se recomputan con el
numerador correcto (`impermeable_t`, §4.2) y la referencia vigente de cada ciudad
(§4.5), el híbrido se **ensambla a partir de ellas** en vez de recalcularse por
tercera vez: así es consistente *por construcción* con lo publicado y no puede
volver a divergir, que es exactamente lo que produjo el desfase de §9.4.

Se preservan los metadatos del reporte de calidad (criterios, elevación mediana
usada por `config.city_elev_m`, procesamiento de nubes) y la trazabilidad por año;
solo se sustituyen los valores de SUHI y las banderas por los de la serie fuente.

Salidas: resumen_anual.csv y reporte_calidad.json (con copia .bak).

Uso:
    python rebuild_hibrido_local.py --ciudad tarapoto
    python rebuild_hibrido_local.py --todas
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

print = functools.partial(print, flush=True)

DW_DESDE = 2016


def _por_anio(fp):
    """{anio: fila} de un reporte_calidad_*.json ya recomputado."""
    if not os.path.isfile(fp):
        return {}
    with open(fp, encoding="utf-8") as fh:
        d = json.load(fh)
    return {int(a["anio"]): a for a in d.get("anios", []) if a.get("anio") is not None}


def _r(v, nd=3):
    try:
        return round(float(v), nd)
    except (TypeError, ValueError):
        return None


def rebuild(city: str) -> dict:
    root = config.city_output_dir(city)
    fp_csv = os.path.join(root, "resumen_anual.csv")
    fp_json = os.path.join(root, "reporte_calidad.json")
    if not os.path.isfile(fp_json):
        print(f"[{city}] sin reporte_calidad.json -> omitido")
        return {}

    mb = _por_anio(os.path.join(root, "reporte_calidad_mapbiomas.json"))
    dw = _por_anio(os.path.join(root, "reporte_calidad_dw.json"))
    if not (mb or dw):
        print(f"[{city}] faltan las series fuente -> omitido")
        return {}

    with open(fp_json, encoding="utf-8") as fh:
        base = json.load(fh)
    for f in (fp_csv, fp_json):
        if os.path.isfile(f) and not os.path.isfile(f + ".bak"):
            shutil.copy2(f, f + ".bak")

    n_cambiados = 0
    deltas = []
    for a in base.get("anios", []):
        y = a.get("anio")
        src = dw.get(y) if y is not None and y >= DW_DESDE else mb.get(y)
        if not src:
            continue
        antes = (a.get("suhi") or {}).get("A_expansion")
        a["suhi"] = src.get("suhi")
        a["flag_calidad"] = src.get("flag_calidad")
        a["fuente_mascara_urbana"] = src.get("fuente_mascara_urbana")
        for k in ("cobertura_urbano", "cobertura_bosque"):
            if src.get(k) is not None:
                a[k] = src[k]
        ahora = (a.get("suhi") or {}).get("A_expansion")
        n_cambiados += 1
        if antes is not None and ahora is not None:
            deltas.append(ahora - antes)

    base["serie"] = (f"hibrida ensamblada: MapBiomas <{DW_DESDE} + Dynamic World "
                     f">={DW_DESDE} (numerador impermeable_t, §4.2/§9.4)")
    with open(fp_json, "w", encoding="utf-8") as fh:
        json.dump(base, fh, ensure_ascii=False, indent=2)

    with open(fp_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["anio", "n_escenas_landsat", "cobertura_urbano",
                    "cobertura_bosque", "flag_calidad", "SUHI_A_expansion_C",
                    "SUHI_C_expansion_C", "ref_bosque_LST_C", "fuente_mascara_urbana"])
        for a in base.get("anios", []):
            s = a.get("suhi") or {}
            w.writerow([a.get("anio"), a.get("n_escenas_landsat"),
                        _r(a.get("cobertura_urbano")), _r(a.get("cobertura_bosque")),
                        a.get("flag_calidad"), _r(s.get("A_expansion")),
                        _r(s.get("C_expansion")), _r(s.get("ref_forest_median_C")),
                        a.get("fuente_mascara_urbana")])

    med = None
    if deltas:
        d = sorted(deltas)
        n = len(d)
        med = round(d[n // 2] if n % 2 else (d[n // 2 - 1] + d[n // 2]) / 2, 2)
    print(f"[{city}] {n_cambiados} años reensamblados "
          f"(MapBiomas {len(mb)}, DW {len(dw)}); delta mediano SUHI_A = {med}")
    return {"ciudad": city, "anios": n_cambiados, "delta_mediano_C": med}


def main():
    raise SystemExit(
        "RETIRADO: la serie hibrida ya no se produce. MapBiomas y Dynamic World\n"
        "son dos analisis PARALELOS (METODOLOGIA §9.1) y unirlos mete un salto de\n"
        "fuente de mascara en 2016 que contamina cualquier tendencia de expansion.\n"
        "Para el largo plazo usa resumen_anual_mapbiomas.csv; para el detalle fino\n"
        "moderno, resumen_anual_dw.csv. Este script se conserva solo como registro.")


def _main_retirado():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else [args.ciudad]
    if not ciudades or ciudades == [None]:
        raise SystemExit("indica --ciudad X o --todas")
    for c in ciudades:
        rebuild(c)


if __name__ == "__main__":
    main()
