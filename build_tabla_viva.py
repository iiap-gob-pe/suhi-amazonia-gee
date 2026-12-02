# -*- coding: utf-8 -*-
"""Tabla viva del estudio tras adoptar el criterio de anomalia relativa.

Ahora los anos validos se leen del FLAG OFICIAL (publicable/valido) que escribio
reflag_fisico.py, no de un filtro ad hoc: es la misma definicion que usa el
resto del repositorio.

Niveles de analisis y su potencia (sigma = 0.86 C y r1 = +0.162 medidos sobre
las series; factor de persistencia f = (1+r1)/(1-r1) = 1.39):
  C  nivel multianual y tendencia larga : n >= 10 y >= 3 por decada
  B  comparacion por bloques de 20 anos : >= 14 en 1985-2005 y en 2006-2026
  A  comparacion decada a decada        : >= 8 en las cuatro decadas
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

import config

D = config.OUTPUT_DIR
OK = ("publicable", "valido")
DECADAS = [(1985, 1994), (1995, 2004), (2005, 2014), (2015, 2026)]
BLOQUES20 = [(1985, 2005), (2006, 2026)]
SIGMA, R1, Z = 0.86, 0.162, 2.80
F = (1 + R1) / (1 - R1)
SALIDA = os.path.join(D, "tabla_viva_criterio_relativo.csv")


def mk_p(v):
    n = len(v)
    if n < 4:
        return float("nan")
    s = sum(np.sign(v[j] - v[i])
            for i in range(n - 1) for j in range(i + 1, n))
    var = n * (n - 1) * (2 * n + 5) / 18.0
    if s == 0:
        return 1.0
    z = (s - np.sign(s)) / np.sqrt(var)
    return 2 * (1 - stats.norm.cdf(abs(z)))


def serie(c):
    fp = os.path.join(D, c, "resumen_anual.csv")
    if not os.path.exists(fp):
        return None
    d = pd.read_csv(fp)
    if "flag_calidad" not in d.columns:
        return None
    d["s"] = pd.to_numeric(d.SUHI_A_expansion_C, errors="coerce")
    d = d[d.flag_calidad.isin(OK) & d.s.notna()]
    return d if len(d) else None


def main():
    # Universo canonico: excluye las tres ciudades de referencia no amazonicas
    # (Jaen, Bagua Grande, Chachapoyas), que incumplen C1.
    ciudades = config.ciudades_estudio()
    sub = getattr(config, "CITY_SUBREGION", {})
    filas = []
    for c in ciudades:
        d = serie(c)
        if d is None:
            continue
        dec = [int(((d.anio >= a) & (d.anio <= b)).sum()) for a, b in DECADAS]
        b20 = [int(((d.anio >= a) & (d.anio <= b)).sum()) for a, b in BLOQUES20]
        y = d.anio.to_numpy(float)
        v = d.s.to_numpy(float)
        ts = stats.theilslopes(v, y)
        filas.append({"ciudad": c, "sub": sub.get(c, "?"), "n": len(d),
                      "d1": dec[0], "d2": dec[1], "d3": dec[2], "d4": dec[3],
                      "b1": b20[0], "b2": b20[1],
                      "A": min(dec) >= 8, "B": min(b20) >= 14,
                      "C": len(d) >= 10 and min(dec) >= 3,
                      "suhi": float(np.median(v)), "pend": ts[0] * 10,
                      "p": mk_p(v)})
    t = pd.DataFrame(filas).sort_values(["sub", "ciudad"])

    print("%-18s %-18s %4s %3s%3s%3s%3s %4s%4s  %s%s%s %8s %7s"
          % ("ciudad", "subregion", "n", "d1", "d2", "d3", "d4", "b1", "b2",
             "A", "B", "C", "C/dec", "p"))
    for _, x in t.iterrows():
        print("%-18s %-18s %4d %3d%3d%3d%3d %4d%4d  %s%s%s %+8.3f %7.4f"
              % (x.ciudad, x["sub"], x.n, x.d1, x.d2, x.d3, x.d4, x.b1, x.b2,
                 "A" if x.A else ".", "B" if x.B else ".",
                 "C" if x.C else ".", x.pend, x.p))

    print("\n" + "=" * 66)
    print("series con dato                                      %3d" % len(t))
    print("C  nivel y tendencia larga (n>=10, >=3/decada)        %3d"
          % int(t.C.sum()))
    print("B  bloques de 20 anos (>=14 cada uno)                 %3d"
          % int(t.B.sum()))
    print("A  decada a decada (>=8 en las cuatro)                %3d"
          % int(t.A.sum()))
    for niv in ("C", "B", "A"):
        f = t[~t[niv]]
        print("  fuera de %s: %s" % (niv, ", ".join(f.ciudad) if len(f)
                                     else "ninguna"))

    u = t[t.C]
    print("\n--- conjunto del estudio (nivel C) ---")
    print("ciudades          %d" % len(u))
    print("SUHI mediano      %+.2f C" % u.suhi.median())
    print("pendiente mediana %+.3f C/decada" % u.pend.median())
    print("suben             %d de %d" % (int((u.pend > 0).sum()), len(u)))
    print("significativas    %d (Mann-Kendall p<0.05)" % int((u.p < 0.05).sum()))
    print("\npor subregion:")
    g = u.groupby("sub").agg(n=("ciudad", "count"), suhi=("suhi", "median"),
                             pend=("pend", "median"))
    print(g.round(3).to_string())

    t.to_csv(SALIDA, index=False, encoding="utf-8")
    print("\ntabla -> %s" % SALIDA)
    meta = {"criterio": "flag publicable/valido con umbral de bosque relativo",
            "anomalia_max_C": config.REF_LST_ANOM_MAX_C,
            "piso_duro_C": config.REF_LST_MIN_FLOOR_C,
            "sigma_C": SIGMA, "r1": R1, "factor_persistencia": round(F, 3),
            "n_series": len(t), "n_nivel_C": int(t.C.sum()),
            "n_nivel_B": int(t.B.sum()), "n_nivel_A": int(t.A.sum())}
    with open(os.path.join(D, "tabla_viva_criterio_relativo.json"), "w",
              encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
