# -*- coding: utf-8 -*-
"""¿Cuantas observaciones hacen falta para leer un ANO concreto? (§12.7)

El resultado de §12.6 fue que la variacion interanual del SUHI no es
interpretable: un modelo con fechas, meteorologia y superficie explica el 12 %, y
el analisis de influencia mostro que quitar UNA sola escena Landsat mueve el ano
1.12 C, cuando toda la variacion interanual es 1.41 C. La causa no es el
fenomeno: es que el compuesto anual se construye con unas 7 escenas.

Este producto contrasta esa explicacion con el unico dato que puede refutarla:
MODIS, que pasa a diario y compone el mismo ano con cientos de observaciones en
vez de siete. Si la culpa es del muestreo, la serie de MODIS debe ser
sustancialmente mas estable; si el SUHI fuese de verdad tan erratico ano a ano,
MODIS lo veria igual de erratico.

QUE SE COMPARA. Sobre las mismas ciudades y los mismos anos (2000-2025):

  ruido       desviacion tipica de la diferencia entre anos consecutivos
  nivel       SUHI mediano de la serie
  ruido/nivel el ruido en relacion a lo que se mide, que es lo comparable entre
              sensores: MODIS mide a 1 km y diluye el nucleo urbano, asi que su
              SUHI es menor y su ruido absoluto no es homologable sin normalizar
  anos_para   cuantos anos de serie hacen falta para que la tendencia destaque
              del ruido; es la traduccion practica de todo lo anterior

ATENCION AL INTERCAMBIO. MODIS gana estabilidad y pierde resolucion: a 1 km el
nucleo urbano de estas ciudades ocupa pocos pixeles y el SUHI sale amortiguado.
No es un sustituto de Landsat, es un complemento con otro compromiso.

Salidas:
  ruido_landsat_modis.csv        una fila por ciudad
  ruido_landsat_modis_FUENTES.json

Uso:
    python build_ruido_landsat_modis.py
"""

from __future__ import annotations

import csv
import functools
import io
import json
import math
import os
import sys

import numpy as np

import config
from procedencia import sello
# Universo canonico desde disco (config.ciudades_estudio): la comparacion
# usa la serie HOMOGENEA MapBiomas, que solo existe para las 15 primeras,
# y de ellas se excluyen Jaen, Bagua Grande y Chachapoyas por incumplir C1.
# Universo MEDIDO (config.ciudades_analizadas): este producto se cita
# como resultado, de modo que no puede incluir una ciudad sin ningun
# ano util. Ver la nota de ciudades_analizadas en config.py.
TODAS = config.ciudades_analizadas("resumen_anual_mapbiomas.csv")

print = functools.partial(print, flush=True)


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def serie_landsat(city):
    """{anio: SUHI} de la serie publicada (MapBiomas, 30 m)."""
    fp = os.path.join(config.city_output_dir(city), "resumen_anual_mapbiomas.csv")
    out = {}
    if not os.path.isfile(fp):
        return out
    for r in csv.DictReader(io.open(fp, encoding="utf-8")):
        y, v = _num(r.get("anio")), _num(r.get("SUHI_A_expansion_C"))
        f = (r.get("flag_calidad") or "").strip()
        if y is None or v is None or f.startswith(("descartado", "insuficiente")):
            continue
        out[int(y)] = (v, _num(r.get("n_escenas_landsat")) or 0)
    return out


def serie_modis(city):
    """{anio: (SUHI diurna, n observaciones)} de MODIS 1 km.

    Se respeta la DECLARACION del pipeline. `run_modis_suhi_utfvi_series.py`
    marca `estado = "no_resoluble_1km"` en el JSON hermano cuando la ciudad no
    conserva ninguna celda de 1 km urbana o forestal, y en ese caso sale sin
    reescribir el CSV, de modo que puede quedar en disco un CSV ANTIGUO con
    valores que el propio pipeline considera invalidos. Leerlo sin mirar el
    JSON metia La Merced y Satipo -cero celdas forestales- en el ruido de MODIS
    y por tanto en sigma y en la longitud minima de bloque.
    """
    root = os.path.join(config.city_output_dir(city), "lst_fina")
    fp = os.path.join(root, "modis_suhi_utfvi_series.csv")
    jp = os.path.join(root, "modis_suhi_utfvi_series.json")
    out = {}
    if os.path.isfile(jp):
        try:
            with io.open(jp, encoding="utf-8") as fh:
                if json.load(fh).get("estado") == "no_resoluble_1km":
                    print(f"  [{city}] declarada no resoluble a 1 km -> excluida")
                    return out
        except (ValueError, OSError):
            pass
    if not os.path.isfile(fp):
        return out
    for r in csv.DictReader(io.open(fp, encoding="utf-8")):
        y, v = _num(r.get("year")), _num(r.get("suhi_day"))
        if y is None or v is None:
            continue
        out[int(y)] = (v, _num(r.get("n_obs_day")) or 0)
    return out


def ruido(d, anios):
    v = [d[y][0] for y in anios]
    dif = [v[i] - v[i - 1] for i in range(1, len(anios))
           if anios[i] - anios[i - 1] == 1]
    return (float(np.std(dif, ddof=1)) if len(dif) >= 8 else None), len(dif)


def sen(anios, vals):
    n = len(anios)
    if n < 8:
        return None
    p = [(vals[j] - vals[i]) / (anios[j] - anios[i])
         for i in range(n) for j in range(i + 1, n) if anios[j] != anios[i]]
    return float(np.median(p)) if p else None


def anios_necesarios(sd, pend):
    """Anos de serie para que la tendencia supere al ruido.

    Con ruido blanco de desviacion `sd`, el error tipico de la pendiente de una
    regresion sobre n anos equiespaciados es sd*sqrt(12/(n^3-n)). Se busca el n
    mas pequeno con |pendiente| >= 2 errores tipicos, que es el criterio habitual
    de deteccion.
    """
    if not sd or not pend or pend == 0:
        return None
    for n in range(5, 201):
        se = sd * math.sqrt(12.0 / (n ** 3 - n))
        if abs(pend) >= 2 * se:
            return n
    return None


def main():
    filas = []
    for c in TODAS:
        L, M = serie_landsat(c), serie_modis(c)
        # Solo el tramo de HORA DE PASO ESTABLE de MODIS (§10.1): desde 2022 Terra
        # se adelanta y Aqua se retrasa, y esa deriva entra tanto en la pendiente
        # como en el ruido interanual que aqui se compara. Landsat se restringe a
        # los mismos años para que la comparacion siga siendo pareada.
        y1 = config.MODIS_ANIOS_HORA_ESTABLE[1]
        comunes = sorted(y for y in (set(L) & set(M)) if y <= y1)
        if len(comunes) < 10:
            print(f"  [{c}] solo {len(comunes)} años comunes -> omitido")
            continue
        f = {"ciudad": c, "n_anios_comunes": len(comunes),
             "periodo": f"{comunes[0]}-{comunes[-1]}",
             "anios_hora_estable_modis": f"{config.MODIS_ANIOS_HORA_ESTABLE[0]}-{y1}"}
        for etq, d in (("landsat", L), ("modis", M)):
            sd, npares = ruido(d, comunes)
            vals = [d[y][0] for y in comunes]
            pend = sen([float(y) for y in comunes], vals)
            nobs = float(np.median([d[y][1] for y in comunes]))
            niv = float(np.median(vals))
            f[f"{etq}_obs_medianas"] = round(nobs, 1)
            f[f"{etq}_nivel_C"] = round(niv, 3)
            f[f"{etq}_ruido_C"] = round(sd, 3) if sd else None
            f[f"{etq}_ruido_rel"] = (round(sd / abs(niv), 3)
                                     if (sd and niv) else None)
            f[f"{etq}_sen_C_ano"] = round(pend, 5) if pend else None
            f[f"{etq}_anios_para_detectar"] = anios_necesarios(sd, pend)
        filas.append(f)
        print(f"  [{c:18}] Landsat {f['landsat_obs_medianas']:5.0f} obs · "
              f"ruido {f['landsat_ruido_C']}  |  "
              f"MODIS {f['modis_obs_medianas']:5.0f} obs · "
              f"ruido {f['modis_ruido_C']}")

    if not filas:
        raise SystemExit("sin ciudades con datos suficientes")
    out = os.path.join(config.OUTPUT_DIR, "ruido_landsat_modis.csv")
    with io.open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader(); w.writerows(filas)

    def med(k):
        v = [f[k] for f in filas if f.get(k) is not None]
        return float(np.median(v)) if v else None

    resumen = {k: med(k) for k in
               ("landsat_obs_medianas", "modis_obs_medianas",
                "landsat_ruido_C", "modis_ruido_C",
                "landsat_ruido_rel", "modis_ruido_rel",
                "landsat_anios_para_detectar", "modis_anios_para_detectar")}
    print("\n=== MEDIANAS DE LAS %d CIUDADES CON LAS DOS SERIES ==="
          % len(filas))
    print(f"  observaciones por año : Landsat {resumen['landsat_obs_medianas']:.0f}"
          f"   MODIS {resumen['modis_obs_medianas']:.0f}")
    print(f"  ruido interanual (°C) : Landsat {resumen['landsat_ruido_C']:.3f}"
          f"   MODIS {resumen['modis_ruido_C']:.3f}")
    print(f"  ruido / nivel         : Landsat {resumen['landsat_ruido_rel']:.3f}"
          f"   MODIS {resumen['modis_ruido_rel']:.3f}")
    print(f"  años para detectar    : Landsat "
          f"{resumen['landsat_anios_para_detectar']:.0f}"
          f"   MODIS {resumen['modis_anios_para_detectar']:.0f}")

    doc = {"producto": "ruido interanual de Landsat frente a MODIS (§12.7)",
           "pregunta": ("si la variacion interanual del SUHI es ruido de "
                        "muestreo, componer con un sensor de revisita diaria "
                        "debe reducirla; si fuese el fenomeno, no"),
           "medianas_ciudades_pareadas": {k: (round(v, 4) if v is not None else None)
                                    for k, v in resumen.items()},
           "criterio_deteccion": ("anos de serie para que |pendiente| supere dos "
                                  "errores tipicos, con error tipico "
                                  "sd*sqrt(12/(n^3-n))"),
           "advertencia": ("MODIS mide a 1 km y diluye el nucleo urbano: su SUHI "
                           "es menor y su ruido absoluto no es homologable sin "
                           "normalizar por el nivel. No sustituye a Landsat, es "
                           "otro compromiso entre estabilidad y resolucion"),
           "n_ciudades": len(filas)}
    doc.update(sello("build_ruido_landsat_modis.py", argv=sys.argv))
    with io.open(os.path.join(config.OUTPUT_DIR,
                              "ruido_landsat_modis_FUENTES.json"), "w",
                 encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(filas)} ciudades -> {out}")


if __name__ == "__main__":
    main()
