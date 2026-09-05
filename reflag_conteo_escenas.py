"""Recupera el CONTEO DE ESCENAS perdido y re-clasifica los años afectados.

Problema: varios años tienen `n_escenas_landsat` vacio en resumen_anual.csv. El
control de calidad lo lee como cero y marca el año `insuficiente_escenas`, aunque
el compuesto exista y sea sano. Verificado: nueva_cajamarca 2018-2025 (mediana
27-31 C, cobertura 64-100 %, SUHI 3.9-5.3) e iquitos 2020 (mediana 32.8 C,
cobertura 95 %, SUHI 7.84) estaban excluidos solo por ese campo vacio.

El conteo no se puede recuperar del inventario local porque tampoco esta ahi, asi
que se vuelve a consultar a GEE (barato: solo metadatos de escena) y se re-aplica
`report.quality_flag` con los valores de cobertura y SUHI que ya estan calculados.

No recalcula la LST ni el SUHI: solo repara el metadato y la bandera.

Uso:
    python reflag_conteo_escenas.py --ciudad nueva_cajamarca
    python reflag_conteo_escenas.py --todas
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os

import config
from run_todas_ciudades import TODAS
from suhi_gee import gee_common as G
from suhi_gee import landsat as L
from suhi_gee import report as R

print = functools.partial(print, flush=True)


def _sensores(year: int):
    s = []
    if year <= 2012:
        s.append("L5")
    if 1999 <= year <= 2024:
        s.append("L7")
    if year >= 2013:
        s.append("L8")
    if year >= 2021:
        s.append("L9")
    return s


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def reparar(ciudad: str) -> int:
    root = config.city_output_dir(ciudad)
    fp = os.path.join(root, "resumen_anual.csv")
    if not os.path.isfile(fp):
        print(f"[{ciudad}] sin resumen_anual.csv")
        return 0

    with open(fp, encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
        cols = list(filas[0].keys()) if filas else []

    faltan = [r for r in filas
              if not (r.get("n_escenas_landsat") or "").strip()
              or (r.get("n_escenas_landsat") or "").strip() == "0"]
    # solo interesan los años que SI tienen compuesto (cobertura calculada)
    faltan = [r for r in faltan if _f(r.get("cobertura_urbano")) is not None]
    if not faltan:
        print(f"[{ciudad}] nada que reparar")
        return 0

    aoi = G.load_aoi(ciudad)
    elev = config.city_elev_m(ciudad)
    ref_min = config.ref_lst_min_plausible(elev)
    print(f"[{ciudad}] {len(faltan)} años a reparar (umbral ref_bosque "
          f">= {ref_min:.1f} C)")

    n_rep = 0
    for r in faltan:
        year = int(r["anio"])
        try:
            inv = L.scene_inventory(aoi, year, _sensores(year))
        except Exception as e:
            print(f"  {year}: fallo consultando GEE -> {str(e)[:60]}")
            continue
        n = len(inv)
        suhi = {"A_expansion": _f(r.get("SUHI_A_expansion_C")),
                "ref_forest_median_C": _f(r.get("ref_bosque_LST_C"))}
        flag = R.quality_flag(_f(r.get("cobertura_urbano")),
                              _f(r.get("cobertura_bosque")), n, suhi,
                              ref_min_c=ref_min)
        print(f"  {year}: escenas {r.get('n_escenas_landsat') or 'vacio'} -> {n}   "
              f"{r.get('flag_calidad')} -> {flag}")
        r["n_escenas_landsat"] = str(n)
        r["flag_calidad"] = flag
        n_rep += 1

    if n_rep:
        for f in (fp, os.path.join(root, "reporte_calidad.json")):
            if os.path.isfile(f) and not os.path.isfile(f + ".prebak"):
                import shutil
                shutil.copy2(f, f + ".prebak")
        with open(fp, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            w.writeheader(); w.writerows(filas)
        # reflejar en el JSON de calidad
        jp = os.path.join(root, "reporte_calidad.json")
        if os.path.isfile(jp):
            with open(jp, encoding="utf-8") as fh:
                d = json.load(fh)
            por_anio = {int(x["anio"]): x for x in d.get("anios", [])}
            for r in filas:
                a = por_anio.get(int(r["anio"]))
                if a is not None:
                    a["n_escenas_landsat"] = int(r["n_escenas_landsat"] or 0)
                    a["flag_calidad"] = r["flag_calidad"]
            with open(jp, "w", encoding="utf-8") as fh:
                json.dump(d, fh, ensure_ascii=False, indent=2)
    return n_rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    G.init_ee()
    ciudades = TODAS if args.todas else [args.ciudad]
    if not ciudades or ciudades == [None]:
        raise SystemExit("indica --ciudad X o --todas")
    tot = sum(reparar(c) for c in ciudades)
    print(f"\nreparados {tot} años")


if __name__ == "__main__":
    main()
