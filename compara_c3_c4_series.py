# -*- coding: utf-8 -*-
"""Efecto medido del paso MapBiomas C3 -> C4 sobre las series ya publicadas.

Compara, ciudad a ciudad y sobre los MISMOS anios, la serie archivada antes del
cambio (`_backup_pre_c4/`) con la recomputada. Sin esto, una serie corregida es
indistinguible de la vieja en el archivo (misma regla que exige METODOLOGIA §9.4
para el numerador).

Compara las tres series: hibrida (resumen_anual.csv), MapBiomas pura y Dynamic
World, mas la tendencia de Sen sobre anios publicables.

Salida: efecto_migracion_c4.csv en la raiz de datos.

Uso: python compara_c3_c4_series.py
"""

from __future__ import annotations

import csv
import functools
import os

import numpy as np

import config
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

BACKUP = os.path.join(config.OUTPUT_DIR, "_backup_pre_c4")
SERIES = [("hibrida", "resumen_anual.csv"),
          ("mapbiomas", "resumen_anual_mapbiomas.csv"),
          ("dw", "resumen_anual_dw.csv")]


def lee(fp):
    """{anio: (suhi_A, flag)} de un resumen anual."""
    if not os.path.isfile(fp):
        return {}
    out = {}
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                y = int(r["anio"])
                v = r.get("SUHI_A_expansion_C")
                out[y] = (float(v) if v not in (None, "") else None,
                          (r.get("flag_calidad") or "").strip())
            except (TypeError, ValueError):
                continue
    return out


def sen(anios, vals):
    """Pendiente de Sen (mediana de pendientes por pares), C/ano."""
    if len(anios) < 5:
        return None
    s = [(vals[j] - vals[i]) / (anios[j] - anios[i])
         for i in range(len(anios)) for j in range(i + 1, len(anios))
         if anios[j] != anios[i]]
    return round(float(np.median(s)), 4) if s else None


def main():
    filas = []
    for city in TODAS:
        root = config.city_output_dir(city)
        for etq, fn in SERIES:
            ant, act = lee(os.path.join(BACKUP, city, fn)), lee(os.path.join(root, fn))
            if not (ant and act):
                continue
            # solo anios publicables en AMBAS versiones: comparar peras con peras
            com = sorted(y for y in set(ant) & set(act)
                         if ant[y][0] is not None and act[y][0] is not None
                         and ant[y][1] == "publicable" and act[y][1] == "publicable")
            if len(com) < 3:
                continue
            a = np.array([ant[y][0] for y in com])
            b = np.array([act[y][0] for y in com])
            d = b - a
            filas.append(dict(
                ciudad=city, serie=etq, n_anios_comunes=len(com),
                suhi_medio_c3=round(float(a.mean()), 3),
                suhi_medio_c4=round(float(b.mean()), 3),
                delta_medio_C=round(float(d.mean()), 3),
                delta_max_abs_C=round(float(np.abs(d).max()), 3),
                tendencia_c3_C_por_ano=sen(com, list(a)),
                tendencia_c4_C_por_ano=sen(com, list(b)),
                n_publicables_c3=sum(1 for y in ant if ant[y][1] == "publicable"),
                n_publicables_c4=sum(1 for y in act if act[y][1] == "publicable"),
            ))

    out = os.path.join(config.OUTPUT_DIR, "efecto_migracion_c4.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)

    for etq, _fn in SERIES:
        sub = [f for f in filas if f["serie"] == etq]
        if not sub:
            continue
        print(f"\n=== serie {etq} ===")
        print(f"{'ciudad':18} {'n':>3} {'C3':>7} {'C4':>7} {'delta':>7} "
              f"{'pub C3->C4':>11}")
        for f in sorted(sub, key=lambda r: -abs(r["delta_medio_C"])):
            print(f"{f['ciudad']:18} {f['n_anios_comunes']:>3} "
                  f"{f['suhi_medio_c3']:>7.2f} {f['suhi_medio_c4']:>7.2f} "
                  f"{f['delta_medio_C']:>+7.2f} "
                  f"{f['n_publicables_c3']:>4} -> {f['n_publicables_c4']:<4}")
        d = [f["delta_medio_C"] for f in sub]
        print(f"  delta mediano {np.median(d):+.2f} C; "
              f"|delta| > 0.1 C en {sum(1 for x in d if abs(x) > 0.1)}/{len(d)} ciudades")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
