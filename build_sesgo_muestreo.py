# -*- coding: utf-8 -*-
"""SESGO DE MUESTREO por composicion mensual: cuanto desplaza a cada ano (§12.5).

El contraste mes a mes sobre los pares de anos consecutivos muestra que el efecto
del muestreo se concentra en dos meses: julio enfria y octubre calienta. Aqui se
convierte ese hallazgo en un NUMERO POR ANO, para poder mirar la serie y saber si
un ano concreto esta desplazado por sus fechas de captura.

COMO. Se ajusta, agrupando las 15 ciudades, una regresion de la diferencia
interanual de LST sobre las diferencias de las 12 fracciones mensuales:

    dLST = SUMA_m  beta_m * d(fraccion del mes m)

Los coeficientes beta_m son el efecto marginal de cada mes en grados. Como el
modelo es lineal en las fracciones, los mismos coeficientes aplican al desvio de
un ano respecto de la composicion MEDIA de su ciudad:

    sesgo(ano) = SUMA_m  beta_m * (frac_m del ano - frac_m media de la ciudad)

Positivo = las fechas de ese ano lo hacen salir mas caliente de lo que saldria con
el muestreo tipico de la ciudad; negativo, mas frio. Es una ESTIMACION, no una
correccion: no se resta de la serie, se muestra al lado para poder juzgar.

Se ajusta con las diferencias (que cancelan tendencia y nivel de ciudad) y se
aplica a los desvios respecto de la media de cada ciudad, que es la forma
coherente de trasladar un modelo en diferencias a un valor por ano.

Salidas:
  <ciudad>/sesgo_muestreo.csv          ano, sesgo por termino, fracciones
  sesgo_muestreo_multiciudad.csv       las 15 juntas
  sesgo_muestreo_FUENTES.json          coeficientes, R2 y sello de procedencia

Uso:
    python build_sesgo_muestreo.py --todas
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import functools
import json
import os
import sys
import time

import numpy as np

import config
from procedencia import sello
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
# Universo MEDIDO (config.ciudades_analizadas): este producto se cita
# como resultado, de modo que no puede incluir una ciudad sin ningun
# ano util. Ver la nota de ciudades_analizadas en config.py.
TODAS = config.ciudades_analizadas("resumen_anual.csv")

print = functools.partial(print, flush=True)

MESES = ["ene", "feb", "mar", "abr", "may", "jun",
         "jul", "ago", "sep", "oct", "nov", "dic"]
RESP = [("d_LST_bos", "LST_bosque"), ("d_LST_urb", "LST_impermeable"),
        ("d_SUHI", "SUHI")]


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def datos_ciudad(city):
    root = config.city_output_dir(city)
    term = {}
    fp = os.path.join(root, "descomposicion_suhi.csv")
    if os.path.isfile(fp):
        with open(fp, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r.get("serie") != "mapbiomas":
                    continue
                u, b, s = (_num(r.get("LST_impermeable_C")),
                           _num(r.get("LST_bosque_C")), _num(r.get("SUHI_C")))
                if None not in (u, b, s):
                    term[int(r["anio"])] = (u, b, s)
    comp = {}
    fp = os.path.join(root, "inventario_escenas.csv")
    if os.path.isfile(fp):
        with open(fp, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                d = (r.get("date") or "")[:10]
                if len(d) != 10:
                    continue
                try:
                    f = dt.date.fromisoformat(d)
                except ValueError:
                    continue
                comp.setdefault(f.year, []).append(f)
    frac = {y: np.array([sum(1 for x in v if x.month == m) / len(v)
                         for m in range(1, 13)]) for y, v in comp.items() if v}
    return term, frac


def ajusta(datos):
    """Coeficientes por mes desde las diferencias interanuales agrupadas."""
    X, Y = [], {k: [] for k, _e in RESP}
    for _c, (term, frac) in datos.items():
        for y in sorted(term):
            if (y - 1) not in term or y not in frac or (y - 1) not in frac:
                continue
            X.append(frac[y] - frac[y - 1])
            u0, b0, s0 = term[y - 1]
            u1, b1, s1 = term[y]
            Y["d_LST_bos"].append(b1 - b0)
            Y["d_LST_urb"].append(u1 - u0)
            Y["d_SUHI"].append(s1 - s0)
    X = np.array(X)
    # sin termino independiente: una diferencia de fracciones suma cero, de modo
    # que la constante no es identificable y ademas no tiene sentido fisico.
    modelo = {}
    for k, etq in RESP:
        y = np.array(Y[k])
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        pred = X @ beta
        ss_res = float(((y - pred) ** 2).sum())
        ss_tot = float(((y - y.mean()) ** 2).sum())
        modelo[etq] = {"beta": {m: round(float(b), 4)
                                for m, b in zip(MESES, beta)},
                       "r2": round(1 - ss_res / ss_tot, 4), "n": int(len(y))}
        print(f"  {etq:16} R²={modelo[etq]['r2']:.3f} n={len(y)}  "
              f"jul={beta[6]:+.2f}  oct={beta[9]:+.2f}")
    return modelo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0 = time.time()
    datos = {c: datos_ciudad(c) for c in ciudades}
    print("Ajuste agrupado (diferencias interanuales):")
    modelo = ajusta(datos)

    todas = []
    for c in ciudades:
        term, frac = datos[c]
        anios = sorted(set(term) & set(frac))
        if len(anios) < 5:
            print(f"  [{c}] pocos años -> omitido")
            continue
        media = np.mean([frac[y] for y in anios], axis=0)
        filas = []
        for y in anios:
            dev = frac[y] - media
            f = {"ciudad": c, "anio": y}
            for _k, etq in RESP:
                b = np.array([modelo[etq]["beta"][m] for m in MESES])
                f["sesgo_" + etq + "_C"] = round(float(dev @ b), 3)
            for i, m in enumerate(MESES):
                f["frac_" + m] = round(float(frac[y][i]), 4)
            filas.append(f)
        root = config.city_output_dir(c)
        cols = list(filas[0])
        with open(os.path.join(root, "sesgo_muestreo.csv"), "w", newline="",
                  encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader(); w.writerows(filas)
        todas += filas
        s = [f["sesgo_SUHI_C"] for f in filas]
        print(f"  [{c}] {len(filas)} años · sesgo SUHI entre {min(s):+.2f} y "
              f"{max(s):+.2f} °C")

    out = os.path.join(config.OUTPUT_DIR, "sesgo_muestreo_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(todas[0]))
        w.writeheader(); w.writerows(todas)

    doc = {"producto": "sesgo de muestreo por composicion mensual (§12.5)",
           "modelo": modelo,
           "interpretacion": ("positivo = las fechas de captura de ese ano lo "
                              "hacen salir mas caliente de lo que saldria con el "
                              "muestreo tipico de su ciudad; negativo, mas frio"),
           "advertencia": ("es una ESTIMACION que se muestra al lado de la serie, "
                           "NO una correccion: no se resta del valor publicado"),
           "n_ciudad_anio": len(todas)}
    doc.update(sello("build_sesgo_muestreo.py", argv=sys.argv))
    with open(os.path.join(config.OUTPUT_DIR, "sesgo_muestreo_FUENTES.json"),
              "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} ciudad-año -> {out}  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
