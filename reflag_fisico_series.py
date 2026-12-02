# -*- coding: utf-8 -*-
"""Aplica el reflag de PLAUSIBILIDAD FISICA a las series PARALELAS
(`resumen_anual_mapbiomas.csv` y `resumen_anual_dw.csv`), que `reflag_fisico.py`
NO toca.

Por que hacia falta
-------------------
`reflag_fisico.py` escribe via `report.write_reports`, y esa funcion tiene
cableados `reporte_calidad.json` y `resumen_anual.csv`. Las series paralelas
-que son las que usan las tablas multiciudad del manuscrito, porque la serie
MapBiomas es la HOMOGENEA 1985-2025 y `resumen_anual.csv` es la hibrida con el
salto de mascara en 2016- se quedaron con los flags de su corrida original de
septiembre de 2026. Medido antes de corregir: los flags de
`resumen_anual_mapbiomas.csv` discrepaban de los de `resumen_anual.csv` en
entre 1 y 22 anos por ciudad, de 42.

Es decir: el control fisico que reemplazo el umbral absoluto de 27 C por la
anomalia relativa al propio sitio se habia aplicado a la serie que casi nadie
lee, y no a la que sostiene las tablas del paper.

Que hace
--------
Reevalua `report.quality_flag` con el umbral RELATIVO de la propia serie
(`config.ref_lst_min_relativo`) y con el piso de SUHI del bioma
(`config.suhi_min_plausible`), exactamente como lo hace el pipeline que creo la
serie. Reescribe SOLO la columna `flag_calidad` del CSV -las demas columnas se
copian literales, incluidas las de composicion temporal que este script no sabe
recalcular- y el `flag_calidad` del JSON correspondiente.

NO necesita Earth Engine ni vuelve a bajar nada: todo sale de valores ya
guardados. Si una serie es demasiado corta para estimar su propia mediana, se
deja intacta y se avisa, en lugar de caer al umbral absoluto por altitud (que
es justo el criterio que se abandono).

Uso:
    python reflag_fisico_series.py --todas
    python reflag_fisico_series.py --ciudad iquitos --serie mapbiomas
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os

import config
from suhi_gee import report as R

SERIES = {
    "mapbiomas": ("resumen_anual_mapbiomas.csv", "reporte_calidad_mapbiomas.json"),
    "dw": ("resumen_anual_dw.csv", "reporte_calidad_dw.json"),
}
UTILES = ("publicable", "valido")


def _refs_del_csv(filas):
    out = []
    for r in filas:
        try:
            out.append(float(r["ref_bosque_LST_C"]))
        except (TypeError, ValueError, KeyError):
            out.append(None)
    return out


def reflag_serie(ciudad, serie):
    nom_csv, nom_json = SERIES[serie]
    d = config.city_output_dir(ciudad)
    fcsv = os.path.join(d, nom_csv)
    if not os.path.exists(fcsv):
        return None

    with io.open(fcsv, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        cols = list(rd.fieldnames or [])
        filas = list(rd)
    if "flag_calidad" not in cols:
        print("[%s/%s] el CSV no tiene flag_calidad -> se omite" % (ciudad, serie))
        return None

    ref_min = config.ref_lst_min_relativo(_refs_del_csv(filas))
    if ref_min is None:
        print("[%s/%s] serie demasiado corta para el umbral relativo -> intacta"
              % (ciudad, serie))
        return None
    smin = config.suhi_min_plausible(ciudad)

    cambios = []
    for r in filas:
        old = r.get("flag_calidad")
        # Los flags de AUSENCIA de insumo no son fisicos: se preservan, igual
        # que en reflag_fisico.py.
        if str(old).startswith("sin_escenas"):
            continue

        def num(k):
            try:
                return float(r[k])
            except (TypeError, ValueError, KeyError):
                return None

        a, ref = num("SUHI_A_expansion_C"), num("ref_bosque_LST_C")
        suhi = None if (a is None and ref is None) else {
            "A_expansion": a, "ref_forest_median_C": ref}
        try:
            n_esc = int(float(r["n_escenas_landsat"]))
        except (TypeError, ValueError, KeyError):
            n_esc = 0
        new = R.quality_flag(num("cobertura_urbano") or 0.0,
                             num("cobertura_bosque") or 0.0,
                             n_esc, suhi, ref_min_c=ref_min, suhi_min_c=smin)
        if new != old:
            cambios.append((r.get("anio"), old, new, ref))
            r["flag_calidad"] = new

    if cambios:
        with io.open(fcsv, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(filas)
        fj = os.path.join(d, nom_json)
        if os.path.exists(fj):
            j = json.load(io.open(fj, encoding="utf-8"))
            porano = {str(r["anio"]): r["flag_calidad"] for r in filas}
            for y in j.get("anios", []):
                k = str(y.get("anio"))
                if k in porano:
                    y["flag_calidad"] = porano[k]
            with io.open(fj, "w", encoding="utf-8", newline="") as f:
                json.dump(j, f, ensure_ascii=False, indent=2)

    util = sum(1 for r in filas if r.get("flag_calidad") in UTILES)
    print("[%-18s %-10s] umbral rel. %.1f C, piso SUHI %+.0f C: %2d anos "
          "reclasificados, %2d utilizables de %2d"
          % (ciudad, serie, ref_min, smin, len(cambios), util, len(filas)))
    for anio, old, new, ref in cambios:
        rt = "%.1f C" % ref if isinstance(ref, float) else "NA"
        print("      %s: %22s -> %-22s (ref_bosque %s)" % (anio, old, new, rt))
    return len(cambios)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--serie", choices=sorted(SERIES), action="append",
                    help="por omision, todas las series que existan en disco")
    o = ap.parse_args()
    if not o.ciudad and not o.todas:
        ap.error("hace falta --ciudad o --todas")
    ciudades = o.ciudad or sorted(
        c for c in os.listdir(config.OUTPUT_DIR)
        if not c.startswith(("_", "."))
        and os.path.isfile(os.path.join(config.OUTPUT_DIR, c, "resumen_anual.csv")))
    series = o.serie or sorted(SERIES)

    tot, hechas = 0, 0
    for c in ciudades:
        for s in series:
            n = reflag_serie(c, s)
            if n is not None:
                hechas += 1
                tot += n
    print("\n%d series reflagueadas, %d anos reclasificados en total"
          % (hechas, tot))


if __name__ == "__main__":
    main()
