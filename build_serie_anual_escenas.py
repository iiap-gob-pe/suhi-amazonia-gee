# -*- coding: utf-8 -*-
"""SERIE ANUAL DE ESCENAS: que dias y meses componen la LST de cada ano (§7.7).

El compuesto anual de LST no se hace con "el ano": se hace con las escenas
concretas que sobrevivieron a la cascada de filtros de §7, y esas escenas caen en
dias y meses distintos cada ano. Hasta ahora la serie solo guardaba CUANTAS eran
(`n_escenas_landsat`); aqui se guarda **cuales**, con la fecha de cada una.

Por que importa y no es un dato de archivo: si la composicion estacional deriva
con el tiempo -por ejemplo, si en los anos recientes sobreviven mas escenas de
estacion seca porque hay mas revisitas y el filtro de nubes puede permitirse ser
selectivo- entonces la LST anual sube sin que la superficie haya cambiado. Es la
hipotesis 2 de §12.4 para explicar el calentamiento aparente del bosque, y sin
las fechas no se puede contrastar.

Por ciudad y ano:
  n_escenas, fechas (lista completa AAAA-MM-DD), meses presentes y su conteo,
  dia juliano mediano y su dispersion, fraccion de escenas en estacion seca de la
  subregion (config.DRY_SEASON_MONTHS), reparto por sensor, nubosidad media y
  hora local media del paso.

Ademas contrasta la DERIVA ESTACIONAL: tendencia de Mann-Kendall + Sen de la
fraccion en estacion seca y del dia juliano mediano frente al ano, por ciudad.
Una deriva significativa es una advertencia sobre la comparabilidad interanual de
toda la serie de esa ciudad.

Salidas:
  <ciudad>/serie_anual_escenas.csv          una fila por ano
  <ciudad>/serie_anual_escenas.json         deriva estacional y resumen
  serie_anual_escenas_multiciudad.csv       las 15 juntas
  serie_anual_escenas_FUENTES.json          con sello de procedencia

Uso:
    python build_serie_anual_escenas.py --todas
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
from collections import Counter

import numpy as np
from scipy import stats

import config
from procedencia import sello
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
TODAS = config.ciudades_estudio()

print = functools.partial(print, flush=True)

MESES = ["ene", "feb", "mar", "abr", "may", "jun",
         "jul", "ago", "sep", "oct", "nov", "dic"]
TZ_PERU_H = -5

CAMPOS = ["ciudad", "anio", "n_escenas", "fechas", "meses", "n_por_mes",
          "lista_hora_dia_mes", "primer_paso", "ultimo_paso",
          "doy_mediano", "doy_p25", "doy_p75", "amplitud_dias",
          "frac_estacion_seca", "n_estacion_seca", "sensores",
          "nubosidad_media_pct", "hora_local_min", "hora_local_max",
          "hora_local_mediana", "rango_horas"]


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def escenas_por_anio(city):
    fp = os.path.join(config.city_output_dir(city), "inventario_escenas.csv")
    por = {}
    if not os.path.isfile(fp):
        return por
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = (r.get("date") or "").strip()
            if len(d) < 10:
                continue
            try:
                fecha = dt.date.fromisoformat(d[:10])
            except ValueError:
                continue
            # Hora EXACTA en zona horaria de Peru (UTC-5): el instante del
            # paso viene en UTC en el metadato, asi que la conversion es
            # exacta y no una aproximacion a la hora entera.
            t = (r.get("time_utc") or "")
            hora = None
            if len(t) >= 5 and t[:2].isdigit() and t[3:5].isdigit():
                hora = (int(t[:2]) + int(t[3:5]) / 60.0 + TZ_PERU_H) % 24
            por.setdefault(fecha.year, []).append(
                {"fecha": fecha, "sensor": (r.get("sensor") or "").strip(),
                 "nube": _num(r.get("cloud_cover")), "hora": hora})
    return por


def _hhmm(h):
    """Hora decimal -> 'HH:MM'."""
    h = h % 24
    hh = int(h)
    mm = int(round((h - hh) * 60))
    if mm == 60:
        hh, mm = (hh + 1) % 24, 0
    return f"{hh:02d}:{mm:02d}"


def fila_anual(city, anio, escenas, meses_secos):
    escenas = sorted(escenas, key=lambda e: e["fecha"])
    doys = np.array([e["fecha"].timetuple().tm_yday for e in escenas], dtype=float)
    meses = [e["fecha"].month for e in escenas]
    cm = Counter(meses)
    secas = sum(1 for m in meses if m in meses_secos)
    nubes = [e["nube"] for e in escenas if e["nube"] is not None]
    horas = [e["hora"] for e in escenas if e["hora"] is not None]
    return {
        "ciudad": city, "anio": anio, "n_escenas": len(escenas),
        # La lista completa de fechas es el dato que faltaba: permite auditar
        # cualquier ano sin volver al inventario por escena.
        "fechas": ";".join(e["fecha"].isoformat() for e in escenas),
        "meses": ";".join(MESES[m - 1] for m in sorted(set(meses))),
        "n_por_mes": ";".join(f"{MESES[m - 1]}:{cm[m]}" for m in sorted(cm)),
        "primer_paso": escenas[0]["fecha"].isoformat(),
        "ultimo_paso": escenas[-1]["fecha"].isoformat(),
        "doy_mediano": int(np.median(doys)),
        "doy_p25": int(np.percentile(doys, 25)),
        "doy_p75": int(np.percentile(doys, 75)),
        "amplitud_dias": int(doys.max() - doys.min()),
        "frac_estacion_seca": round(secas / len(escenas), 3),
        "n_estacion_seca": secas,
        "sensores": ";".join(f"{s}:{n}" for s, n in
                             sorted(Counter(e["sensor"] for e in escenas).items())),
        "nubosidad_media_pct": round(float(np.mean(nubes)), 1) if nubes else None,
        # Lista explicita hora,dia,mes de cada escena del ano (hora de Peru).
        "lista_hora_dia_mes": ";".join(
            f"{_hhmm(e['hora']) if e['hora'] is not None else '--:--'},"
            f"{e['fecha'].day:02d},{e['fecha'].month:02d}" for e in escenas),
        "hora_local_min": _hhmm(min(horas)) if horas else None,
        "hora_local_max": _hhmm(max(horas)) if horas else None,
        "hora_local_mediana": _hhmm(float(np.median(horas))) if horas else None,
        "rango_horas": round(max(horas) - min(horas), 2) if horas else None,
    }


def _tendencia(x, y):
    if len(x) < 8:
        return {"sen": None, "p": None, "n": len(x)}
    pend = [(y[j] - y[i]) / (x[j] - x[i])
            for i in range(len(x)) for j in range(i + 1, len(x)) if x[j] != x[i]]
    _tau, p = stats.kendalltau(x, y)
    return {"sen": round(float(np.median(pend)), 5), "p": round(float(p), 4),
            "n": len(x)}


def procesa(city):
    por = escenas_por_anio(city)
    if not por:
        print(f"  [{city}] sin inventario_escenas.csv -> omitido")
        return []
    sub = config.CITY_SUBREGION.get(city, config.DEFAULT_SUBREGION)
    meses_secos = set(config.DRY_SEASON_MONTHS.get(sub, []))

    filas = [fila_anual(city, a, por[a], meses_secos) for a in sorted(por)]
    root = config.city_output_dir(city)
    with open(os.path.join(root, "serie_anual_escenas.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        w.writeheader(); w.writerows(filas)

    x = np.array([f["anio"] for f in filas], dtype=float)
    d_seca = _tendencia(x, np.array([f["frac_estacion_seca"] for f in filas]))
    d_doy = _tendencia(x, np.array([f["doy_mediano"] for f in filas], dtype=float))
    d_n = _tendencia(x, np.array([f["n_escenas"] for f in filas], dtype=float))
    aviso = None
    if d_seca["p"] is not None and d_seca["p"] < 0.05:
        aviso = ("la fracción de escenas en estación seca deriva de forma "
                 "significativa a lo largo de la serie: parte de la tendencia de "
                 "LST puede ser cambio del muestreo y no de la superficie (§12.4)")
    with open(os.path.join(root, "serie_anual_escenas.json"), "w",
              encoding="utf-8") as fh:
        json.dump({"ciudad": city, "subregion": sub,
                   "meses_estacion_seca": sorted(meses_secos),
                   "n_anios": len(filas),
                   "periodo": [filas[0]["anio"], filas[-1]["anio"]],
                   "n_escenas_total": sum(f["n_escenas"] for f in filas),
                   "deriva_estacional": {
                       "frac_estacion_seca_por_ano": d_seca,
                       "doy_mediano_por_ano": d_doy,
                       "n_escenas_por_ano": d_n},
                   "aviso": aviso}, fh, ensure_ascii=False, indent=2)

    marca = "  <-- DERIVA" if aviso else ""
    print(f"  [{city}] {len(filas)} años, {sum(f['n_escenas'] for f in filas)} escenas; "
          f"frac. seca {d_seca['sen']:+.5f}/año (p={d_seca['p']}){marca}")
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0, todas = time.time(), []
    for i, c in enumerate(ciudades, 1):
        print(f"[{i}/{len(ciudades)}] {c}")
        todas += procesa(c)

    if not todas:
        raise SystemExit("sin resultados")
    out = os.path.join(config.OUTPUT_DIR, "serie_anual_escenas_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        w.writeheader(); w.writerows(todas)

    doc = {
        "producto": "serie anual de escenas Landsat por ciudad (METODOLOGIA §7.7)",
        "motivo": ("la serie solo guardaba cuantas escenas componian cada ano; "
                   "aqui se guardan CUALES, con su fecha, para poder auditar la "
                   "composicion temporal y contrastar la deriva estacional"),
        "insumo": "<ciudad>/inventario_escenas.csv (FASE 1)",
        "campos": CAMPOS,
        "estacion_seca": {"definicion": "config.DRY_SEASON_MONTHS por subregion",
                          "subregiones": config.DRY_SEASON_MONTHS},
        "n_ciudad_anio": len(todas),
        "n_escenas": sum(f["n_escenas"] for f in todas),
    }
    doc.update(sello("build_serie_anual_escenas.py", argv=sys.argv,
                     insumos=[os.path.join(config.city_output_dir(c),
                                           "inventario_escenas.csv")
                              for c in ciudades]))
    with open(os.path.join(config.OUTPUT_DIR,
                           "serie_anual_escenas_FUENTES.json"), "w",
              encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} ciudad-año, {doc['n_escenas']} escenas -> {out}  "
          f"({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
