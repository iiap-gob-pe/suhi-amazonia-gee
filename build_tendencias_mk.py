# -*- coding: utf-8 -*-
"""Tendencias del SUHI por ciudad con Mann-Kendall MODIFICADO.

Lee los anos validos del flag oficial (publicable/valido) -la misma definicion
que build_tabla_viva.py- y aplica `mann_kendall_modificado`, que corrige la
varianza del contraste por autocorrelacion. Deja en claro QUE CAMBIA respecto
del Mann-Kendall clasico que el repositorio venia usando: la pendiente de Sen
es la misma; lo que se mueve es el p y el intervalo de confianza.

Salidas (en la raiz de productos):
  tendencias_mk_modificado.csv   una fila por ciudad, las tres variantes
  tendencias_mk_modificado.json  lo mismo mas los metadatos del metodo
"""
import json
import os
import sys

import numpy as np
import pandas as pd

import config
from mann_kendall_modificado import mann_kendall_mod

D = config.OUTPUT_DIR
OK = ("publicable", "valido")
# Serie HOMOGENEA, la misma que leen build_cifras_manuscrito.py,
# build_categoria_islas.py y build_tabla_maestra_paper.py. Hasta el
# 2026-12-01 este guion era el UNICO del articulo que seguia leyendo
# `resumen_anual.csv`, la serie hibrida retirada en la 9.1: las tendencias
# y los niveles del manuscrito salian de series distintas.
SERIE = "resumen_anual_mapbiomas.csv"
MIN_N = 10          # el mismo umbral del nivel C de la seccion 7.10
DECADAS = [(1985, 1994), (1995, 2004), (2005, 2014), (2015, 2026)]
SALIDA = os.path.join(D, "tendencias_mk_modificado")


def serie(c):
    fp = os.path.join(D, c, SERIE)
    if not os.path.exists(fp):
        return None
    d = pd.read_csv(fp)
    if "flag_calidad" not in d.columns:
        return None
    d["s"] = pd.to_numeric(d.SUHI_A_expansion_C, errors="coerce")
    d = d[d.flag_calidad.isin(OK) & d.s.notna()].sort_values("anio")
    return d if len(d) else None


def main():
    # Universo canonico: excluye las tres ciudades de referencia no amazonicas
    # (Jaen, Bagua Grande, Chachapoyas), que incumplen C1.
    ciudades = config.ciudades_estudio(SERIE)
    sub = getattr(config, "CITY_SUBREGION", {})
    filas = []
    for c in ciudades:
        d = serie(c)
        if d is None:
            continue
        mk = mann_kendall_mod(d.anio.to_numpy(float), d.s.to_numpy(float),
                              min_n=MIN_N)
        mk["ciudad"] = c
        mk["subregion"] = sub.get(c, "?")
        mk["suhi_mediano_C"] = float(np.median(d.s.to_numpy(float)))
        # El nivel C de la seccion 7.10 no es solo n >= 10: pide ademas >= 3
        # anos en cada decada, para que el nivel y la pendiente no se apoyen en
        # un solo tramo de la serie. Las tendencias que se publican son las de
        # las ciudades de nivel C; el resto se calcula pero se declara aparte.
        dec = [int(((d.anio >= a) & (d.anio <= b)).sum()) for a, b in DECADAS]
        mk["nivel_C"] = bool(len(d) >= MIN_N and min(dec) >= 3)
        filas.append(mk)

    t = pd.DataFrame(filas)
    cols = ["ciudad", "subregion", "n", "anio_ini", "anio_fin",
            "suhi_mediano_C", "sen_C_decada", "tau",
            "p_clasico", "f_hr", "lags_hr", "p_hr",
            "ic_hr_lo_C_decada", "ic_hr_hi_C_decada",
            "r1_calendario", "pares_consecutivos", "f_ar1", "p_ar1",
            "ic_ar1_lo_C_decada", "ic_ar1_hi_C_decada", "nivel_C"]
    t = t[cols + [x for x in t.columns if x not in cols]]
    t = t.sort_values(["subregion", "ciudad"])

    ev = t[t.sen_C_decada.notna()].copy()
    print("%-18s %-16s %3s %8s %7s %5s %7s %7s %s"
          % ("ciudad", "subregion", "n", "C/dec", "p_clas", "n/n*", "p_hr",
             "p_ar1", "cambia"))
    for _, x in ev.iterrows():
        sc, sh = x.p_clasico < 0.05, x.p_hr < 0.05
        marca = "" if sc == sh else ("  <- PIERDE significancia" if sc
                                     else "  <- GANA significancia")
        print("%-18s %-16s %3d %+8.3f %7.4f %5.2f %7.4f %7.4f%s"
              % (x.ciudad, x.subregion, x.n, x.sen_C_decada, x.p_clasico,
                 x.f_hr, x.p_hr, x.p_ar1, marca))

    cortas = t[t.sen_C_decada.isna()]
    if len(cortas):
        print("\nsin contraste (n < %d): %s"
              % (MIN_N, ", ".join(sorted(cortas.ciudad))))

    print("\n" + "=" * 78)
    print("ciudades con contraste                         %3d" % len(ev))
    print("significativas, Mann-Kendall CLASICO           %3d"
          % int((ev.p_clasico < 0.05).sum()))
    print("significativas, MODIFICADO Hamed-Rao           %3d"
          % int((ev.p_hr < 0.05).sum()))
    print("significativas, MODIFICADO AR(1) calendario    %3d"
          % int((ev.p_ar1 < 0.05).sum()))
    print("factor n/n* : mediana %.2f  max %.2f  (en %d de %d es > 1)"
          % (ev.f_hr.median(), ev.f_hr.max(), int((ev.f_hr > 1.001).sum()),
             len(ev)))
    print("r1 de calendario: mediana %+.3f  (pares consecutivos, mediana %d)"
          % (ev.r1_calendario.median(), int(ev.pares_consecutivos.median())))
    c = ev[ev.nivel_C]
    print("-" * 78)
    print("RESTRINGIDO AL NIVEL C (n>=10 y >=3/decada), que es lo publicable:")
    print("  ciudades                                     %3d" % len(c))
    print("  significativas, CLASICO                      %3d"
          % int((c.p_clasico < 0.05).sum()))
    print("  significativas, MODIFICADO Hamed-Rao         %3d"
          % int((c.p_hr < 0.05).sum()))
    print("  significativas, MODIFICADO AR(1) calendario  %3d"
          % int((c.p_ar1 < 0.05).sum()))
    print("pendiente de Sen: IDENTICA en las tres variantes por construccion")

    t.to_csv(SALIDA + ".csv", index=False, encoding="utf-8")
    meta = {
        "metodo": "Mann-Kendall modificado por autocorrelacion",
        "pendiente": "Theil-Sen sobre ano de calendario (no cambia con la "
                     "correccion)",
        "variante_hr": "Hamed y Rao 1998 (J. Hydrol. 204:182-196) sobre la "
                       "serie compactada; retardo = posicion, no ano",
        "variante_ar1": "inflacion f=(1+r1)/(1-r1) con r1 medido solo entre "
                        "anos de calendario consecutivos",
        "anios_validos": "flag oficial publicable|valido",
        "serie": SERIE,
        "min_n": MIN_N,
        "ciudades": json.loads(t.to_json(orient="records")),
    }
    with open(SALIDA + ".json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print("\n->", SALIDA + ".csv")


if __name__ == "__main__":
    sys.exit(main())
