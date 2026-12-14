# -*- coding: utf-8 -*-
"""Categorizacion de las islas de calor: en que clase cae cada ciudad.

Por que hace falta
------------------
El estudio publica la INTENSIDAD del SUHI en grados, pero un numero suelto no
dice si 6.8 C es mucho o poco. Categorizar es poner cada ciudad en una clase, y
aqui hay tres preguntas distintas que se suelen confundir en una sola:

  1. ?Cuanto se calienta la mancha urbana respecto al bosque? -> SUHI_A
     (mediana impermeable - mediana bosque). Es la intensidad de la isla.
  2. ?Como de caliente es la parte PEOR de la ciudad? -> SUHI_C
     (p95 impermeable - mediana bosque). Es la exposicion al extremo, que es
     la que importa para salud, y en estas ciudades es MUCHO mayor que 1.
  3. ?Que fraccion del tejido urbano esta en condicion termica degradada?
     -> clases UTFVI de Zhang et al. (2006), ya en `config.UTFVI_CLASSES`.

Los umbrales: cual se cita y cual se deriva
-------------------------------------------
Las clases UTFVI son de la literatura (Zhang et al. 2006) y estan en config sin
tocar. Para la INTENSIDAD, en cambio, este trabajo NO adopta una escala
absoluta de la literatura, y la razon es un resultado, no una omision: las 12
ciudades tienen SUHI mediano entre 4.6 y 8.4 C, de modo que cualquier escala
global -que suele cerrar en ">4 C = muy fuerte", pensada para ciudades
templadas con SUHI de 1 a 3 C- mete a las 12 en la misma clase y no distingue
nada. Eso pasa porque la referencia de este estudio es bosque humedo intacto,
la linea base mas fria posible; no porque estas ciudades sean anomalas.

Asi que la escala de intensidad se DERIVA de la propia muestra (cuartiles de
las 12 medianas) y se declara como lo que es: un orden RELATIVO entre ciudades
amazonicas, no un grado absoluto. Es el mismo criterio que el resto de umbrales
del proyecto (ver JUSTIFICACION_CRITERIOS.md): si no hay umbral citable que
discrimine, se deriva del dato y se dice.

Universo
--------
Serie HOMOGENEA (`resumen_anual_mapbiomas.csv`) y solo anos con flag util: la
categoria de una ciudad no puede depender de anos descartados por fisica ni de
un salto de mascara en 2016. Son 12 ciudades amazonicas.

Salidas (en OUTPUT_DIR)
-----------------------
  categoria_islas.csv        una fila por ciudad
  categoria_islas.json       lo mismo + umbrales usados y metadatos
  categoria_islas_utfvi.csv  una fila por ciudad y ano (la serie UTFVI)

Es REANUDABLE: la parte caras son los rasteres UTFVI en el NAS (~3 s cada uno,
y el SMB se cae cada ~50 min). La serie por ano se cachea y una segunda corrida
solo lee lo que falta.

Uso:
    python build_categoria_islas.py
    python build_categoria_islas.py --sin-utfvi     # solo intensidad, rapido
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import time
from typing import Dict, List, Optional

import numpy as np

import config
from mann_kendall_modificado import mann_kendall_mod

SERIE = "resumen_anual_mapbiomas.csv"
CSV_CIUDAD = "categoria_islas.csv"
CSV_UTFVI = "categoria_islas_utfvi.csv"
JSON_OUT = "categoria_islas.json"

# Clases UTFVI que cuentan como tejido termicamente degradado: de "Malo" hacia
# arriba (4, 5, 6 en Zhang et al. 2006). El corte en 4 es el que usa la propia
# tabla de Zhang para separar condicion aceptable de condicion deficiente.
UTFVI_DEGRADADAS = (4, 5, 6)

LOG = os.path.join(os.path.expanduser("~"), "categoria_islas.log")


def apunta(msg: str) -> None:
    linea = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(linea, flush=True)
    try:
        with io.open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except OSError:
        pass


def _num(v) -> Optional[float]:
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# 1. Intensidad y extremo, de la serie homogenea
# ---------------------------------------------------------------------------
def serie_ciudad(ciudad: str) -> List[Dict]:
    """Anos con flag util de la serie homogenea, con A (intensidad) y C (p95)."""
    fp = os.path.join(config.OUTPUT_DIR, ciudad, SERIE)
    if not os.path.exists(fp):
        return []
    out = []
    with io.open(fp, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (r.get("flag_calidad") or "") not in config.FLAGS_UTILES:
                continue
            a, c = _num(r.get("SUHI_A_expansion_C")), _num(r.get("SUHI_C_expansion_C"))
            anio = _num(r.get("anio"))
            if anio is None or a is None:
                continue
            out.append({"anio": int(anio), "A": a, "C": c})
    return out


# ---------------------------------------------------------------------------
# 2. Clases UTFVI dentro de la mancha impermeable
# ---------------------------------------------------------------------------
def utfvi_anio(ciudad: str, anio: int) -> Optional[Dict]:
    """Fracciones UTFVI por clase, en el AOI y DENTRO del impermeable.

    La fraccion sobre el AOI completo esta dominada por el bosque (clase
    "Excelente" ~70 %) y por eso no categoriza nada: la pregunta es que parte
    del TEJIDO URBANO esta degradada. Se usa la mascara impermeable de
    MapBiomas, que es la de la serie homogenea.
    """
    import rasterio

    d = os.path.join(config.OUTPUT_DIR, ciudad, str(anio))
    fu = os.path.join(d, "UTFVI_%d.tif" % anio)
    if not os.path.exists(fu):
        return None
    try:
        with rasterio.open(fu) as ds:
            if ds.count < 2:
                return None
            cls = ds.read(2)
    except Exception as e:                                   # noqa: BLE001
        apunta("   %s %d UTFVI ilegible: %s" % (ciudad, anio, str(e)[:70]))
        return None

    val = (cls >= 1) & (cls <= 6)
    if not val.any():
        return None

    fila = {"ciudad": ciudad, "anio": anio, "px_aoi": int(val.sum())}
    for c, _lab, _lo, _hi in config.UTFVI_CLASSES:
        fila["aoi_c%d" % c] = float((cls == c).sum()) / float(val.sum())

    # ... y ahora restringido al impermeable de ese ano.
    fila["px_imp"] = 0
    for c, _lab, _lo, _hi in config.UTFVI_CLASSES:
        fila["imp_c%d" % c] = None
    fm = os.path.join(d, "mask_impermeable_mb_%d.tif" % anio)
    if not os.path.exists(fm):
        fm = os.path.join(d, "mask_impermeable_%d.tif" % anio)
    if os.path.exists(fm):
        try:
            with rasterio.open(fm) as ds:
                m = ds.read(1)
            if m.shape == cls.shape:
                sel = val & (m == 1)
                if sel.any():
                    fila["px_imp"] = int(sel.sum())
                    for c, _lab, _lo, _hi in config.UTFVI_CLASSES:
                        fila["imp_c%d" % c] = float((cls[sel] == c).sum()) / float(sel.sum())
            else:
                apunta("   %s %d mascara %s != UTFVI %s, se omite"
                       % (ciudad, anio, m.shape, cls.shape))
        except Exception as e:                               # noqa: BLE001
            apunta("   %s %d mascara ilegible: %s" % (ciudad, anio, str(e)[:70]))
    return fila


def _campos_utfvi() -> List[str]:
    f = ["ciudad", "anio", "px_aoi", "px_imp"]
    f += ["aoi_c%d" % c for c, *_ in config.UTFVI_CLASSES]
    f += ["imp_c%d" % c for c, *_ in config.UTFVI_CLASSES]
    return f


def cache_utfvi() -> Dict[tuple, Dict]:
    """Lo ya medido en corridas anteriores, para no releer el NAS."""
    fp = os.path.join(config.OUTPUT_DIR, CSV_UTFVI)
    if not os.path.exists(fp):
        return {}
    out = {}
    try:
        with io.open(fp, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                a = _num(r.get("anio"))
                if a is None:
                    continue
                d = {"ciudad": r["ciudad"], "anio": int(a)}
                for k in _campos_utfvi()[2:]:
                    d[k] = _num(r.get(k))
                out[(r["ciudad"], int(a))] = d
    except Exception as e:                                   # noqa: BLE001
        apunta("cache UTFVI ilegible (%s), se rehace" % str(e)[:60])
        return {}
    return out


def escribe_utfvi(filas: List[Dict]) -> None:
    fp = os.path.join(config.OUTPUT_DIR, CSV_UTFVI)
    tmp = fp + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=_campos_utfvi(), extrasaction="ignore")
        w.writeheader()
        for r in sorted(filas, key=lambda d: (d["ciudad"], d["anio"])):
            w.writerow(r)
    _reemplaza_con_reintento(tmp, fp)


def _reemplaza_con_reintento(tmp: str, fp: str, intentos: int = 6) -> None:
    """os.replace con reintentos: el renombrado atomico sobre SMB falla a veces.

    El NAS de X: devuelve WinError 5 (acceso denegado) en el renombrado aunque
    el fichero sea escribible, por un bloqueo momentaneo del servidor. El
    escrito temporal ya esta COMPLETO cuando se llega aqui, asi que abandonar
    pierde el trabajo de la ciudad entera -y de las siguientes, porque este
    CSV se reescribe completo tras cada una-. Se reintenta con espera
    creciente y, si aun falla, se deja el .tmp en su sitio y se avisa: el
    siguiente arranque lo encuentra y el CSV viejo sigue siendo valido.
    """
    import time
    for i in range(intentos):
        try:
            os.replace(tmp, fp)
            return
        except OSError as e:
            if i == intentos - 1:
                apunta("no se pudo renombrar %s (%s); queda el .tmp"
                       % (os.path.basename(fp), str(e)[:60]))
                return
            time.sleep(1.5 * (i + 1))


# ---------------------------------------------------------------------------
# 3. La escala de intensidad, derivada de la muestra
# ---------------------------------------------------------------------------
def escala_intensidad(medianas: List[float]) -> Dict:
    """Cuartiles de las medianas por ciudad. Orden RELATIVO, no grado absoluto.

    Se devuelven los cortes para que el informe los imprima: un umbral que no
    se publica no es reproducible.
    """
    v = sorted(x for x in medianas if x is not None and np.isfinite(x))
    if len(v) < 4:
        return {}
    q = [float(np.percentile(v, p)) for p in (25, 50, 75)]
    return {
        "q25": q[0], "q50": q[1], "q75": q[2],
        "min": float(v[0]), "max": float(v[-1]), "n": len(v),
        "clases": [
            (1, "Moderada (cuartil inferior)", -1e9, q[0]),
            (2, "Alta", q[0], q[1]),
            (3, "Muy alta", q[1], q[2]),
            (4, "Extrema (cuartil superior)", q[2], 1e9),
        ],
    }


def clasifica(v: Optional[float], clases) -> tuple:
    if v is None or not np.isfinite(v):
        return (None, None)
    for c, lab, lo, hi in clases:
        if lo <= v < hi:
            return (c, lab)
    return (None, None)


def clase_utfvi_dominante(fr: Dict[int, float]) -> tuple:
    """La clase UTFVI con mas superficie dentro del impermeable."""
    val = {c: v for c, v in fr.items() if v is not None and np.isfinite(v)}
    if not val:
        return (None, None)
    c = max(val, key=lambda k: val[k])
    lab = {k: l for k, l, _lo, _hi in config.UTFVI_CLASSES}.get(c)
    return (c, lab)


# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-utfvi", action="store_true",
                    help="salta los rasteres (rapido, sin clases ecologicas)")
    ap.add_argument("--ciudad", nargs="+")
    o = ap.parse_args()

    # Universo MEDIDO (config.ciudades_analizadas): este producto se cita
    # como resultado, de modo que no puede incluir una ciudad sin ningun
    # ano util. Ver la nota de ciudades_analizadas en config.py.
    ciudades = o.ciudad or config.ciudades_analizadas(SERIE)
    apunta("universo: %d ciudades de la serie homogenea" % len(ciudades))

    # --- intensidad y extremo -------------------------------------------
    datos: Dict[str, Dict] = {}
    for c in ciudades:
        s = serie_ciudad(c)
        if not s:
            apunta("%-18s sin anos utiles, fuera" % c)
            continue
        A = [r["A"] for r in s]
        C = [r["C"] for r in s if r["C"] is not None]
        anios = [r["anio"] for r in s]
        mk = mann_kendall_mod(anios, A)
        datos[c] = {
            "ciudad": c, "n_anios": len(s),
            "anio_ini": min(anios), "anio_fin": max(anios),
            "suhi_med_C": float(np.median(A)),
            "suhi_p10_C": float(np.percentile(A, 10)),
            "suhi_p90_C": float(np.percentile(A, 90)),
            "extremo_med_C": float(np.median(C)) if C else None,
            "sen_C_decada": mk.get("sen_C_decada"),
            "p_hr": mk.get("p_hr"),
        }

    # --- clases UTFVI ----------------------------------------------------
    if not o.sin_utfvi:
        cache = cache_utfvi()
        apunta("cache UTFVI: %d filas ya medidas" % len(cache))
        filas = dict(cache)
        pend = [(c, r["anio"]) for c in datos for r in serie_ciudad(c)
                if (c, r["anio"]) not in cache]
        apunta("por medir: %d rasteres" % len(pend))
        t0, hechos = time.time(), 0
        for i, (c, y) in enumerate(pend, 1):
            fila = utfvi_anio(c, y)
            if fila is not None:
                filas[(c, y)] = fila
                hechos += 1
            if hechos and hechos % 10 == 0:
                escribe_utfvi(list(filas.values()))      # reanudable
                apunta("  %d/%d  (%.0f s)" % (i, len(pend), time.time() - t0))
        if hechos:
            escribe_utfvi(list(filas.values()))
        apunta("UTFVI: %d filas nuevas, %d en total" % (hechos, len(filas)))

        for c, d in datos.items():
            sub = [f for (cc, _y), f in filas.items() if cc == c]
            if not sub:
                continue
            # Fraccion degradada (clases 4-6) dentro del impermeable, por ano.
            serie_deg = []
            for f in sorted(sub, key=lambda r: r["anio"]):
                vs = [f.get("imp_c%d" % k) for k in UTFVI_DEGRADADAS]
                if any(v is None for v in vs):
                    continue
                serie_deg.append((f["anio"], float(sum(vs))))
            if serie_deg:
                aa = [t[0] for t in serie_deg]
                vv = [t[1] for t in serie_deg]
                mkd = mann_kendall_mod(aa, vv)
                d["utfvi_deg_frac_med"] = float(np.median(vv))
                d["utfvi_deg_n_anios"] = len(vv)
                d["utfvi_deg_sen_decada"] = mkd.get("sen_C_decada")
                d["utfvi_deg_p_hr"] = mkd.get("p_hr")
            # Clase dominante: promedio de las fracciones sobre los anos.
            med = {}
            for k, _lab, _lo, _hi in config.UTFVI_CLASSES:
                vs = [f.get("imp_c%d" % k) for f in sub
                      if f.get("imp_c%d" % k) is not None]
                med[k] = float(np.median(vs)) if vs else None
                d["utfvi_imp_c%d" % k] = med[k]
            cl, lab = clase_utfvi_dominante(med)
            d["utfvi_clase_dominante"] = cl
            d["utfvi_clase_dominante_etq"] = lab

    # --- escala de intensidad, derivada ---------------------------------
    esc = escala_intensidad([d["suhi_med_C"] for d in datos.values()])
    for d in datos.values():
        cl, lab = clasifica(d["suhi_med_C"], esc.get("clases", []))
        d["clase_intensidad"] = cl
        d["clase_intensidad_etq"] = lab

    # --- salidas ---------------------------------------------------------
    campos = ["ciudad", "n_anios", "anio_ini", "anio_fin", "suhi_med_C",
              "suhi_p10_C", "suhi_p90_C", "clase_intensidad",
              "clase_intensidad_etq", "extremo_med_C", "sen_C_decada", "p_hr",
              "utfvi_clase_dominante", "utfvi_clase_dominante_etq",
              "utfvi_deg_frac_med", "utfvi_deg_n_anios",
              "utfvi_deg_sen_decada", "utfvi_deg_p_hr"]
    campos += ["utfvi_imp_c%d" % c for c, *_ in config.UTFVI_CLASSES]

    fp = os.path.join(config.OUTPUT_DIR, CSV_CIUDAD)
    tmp = fp + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        for c in sorted(datos, key=lambda k: -datos[k]["suhi_med_C"]):
            w.writerow(datos[c])
    os.replace(tmp, fp)

    meta = {
        "generado": time.strftime("%Y-%m-%d %H:%M"),
        "serie": SERIE,
        "flags_utiles": list(config.FLAGS_UTILES),
        "n_ciudades": len(datos),
        "intensidad": {
            "variable": "SUHI_A_expansion_C (mediana impermeable - mediana bosque)",
            "escala": "DERIVADA de la muestra (cuartiles de las medianas por ciudad)",
            "por_que_no_absoluta": (
                "Las 12 ciudades tienen SUHI mediano entre %.2f y %.2f C. Una "
                "escala global, calibrada en ciudades templadas de 1 a 3 C y "
                "que cierra en >4 C, las mete todas en la misma clase. La "
                "referencia de este estudio es bosque humedo intacto, la linea "
                "base mas fria posible."
                % (esc.get("min", float("nan")), esc.get("max", float("nan")))),
            "cortes_C": {k: esc.get(k) for k in ("q25", "q50", "q75")},
            "clases": [{"clase": c, "etiqueta": l, "min_C": None if lo < -1e8 else lo,
                        "max_C": None if hi > 1e8 else hi}
                       for c, l, lo, hi in esc.get("clases", [])],
        },
        "extremo": {
            "variable": "SUHI_C_expansion_C (p95 impermeable - mediana bosque)",
            "para_que": "exposicion al extremo calido, no intensidad de la isla",
        },
        "utfvi": {
            "fuente_umbrales": "Zhang et al. (2006), config.UTFVI_CLASSES",
            "dominio": "dentro de la mascara impermeable de MapBiomas del ano",
            "clases_degradadas": list(UTFVI_DEGRADADAS),
        },
        "ciudades": [datos[c] for c in
                     sorted(datos, key=lambda k: -datos[k]["suhi_med_C"])],
    }
    fp = os.path.join(config.OUTPUT_DIR, JSON_OUT)
    tmp = fp + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    os.replace(tmp, fp)

    apunta("escrito %s y %s (%d ciudades)" % (CSV_CIUDAD, JSON_OUT, len(datos)))
    if esc:
        apunta("cortes de intensidad: q25=%.2f  q50=%.2f  q75=%.2f C"
               % (esc["q25"], esc["q50"], esc["q75"]))
    for c in sorted(datos, key=lambda k: -datos[k]["suhi_med_C"]):
        d = datos[c]
        apunta("  %-18s %5.2f C  %-28s  UTFVI dom %s  deg %s"
               % (c, d["suhi_med_C"], d.get("clase_intensidad_etq") or "-",
                  d.get("utfvi_clase_dominante_etq") or "-",
                  ("%.1f %%" % (100 * d["utfvi_deg_frac_med"]))
                  if d.get("utfvi_deg_frac_med") is not None else "-"))


if __name__ == "__main__":
    main()
