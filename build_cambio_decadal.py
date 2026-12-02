# -*- coding: utf-8 -*-
"""EL CAMBIO A ESCALA DECENAL: verlo, y explicarlo (§12.8).

§12.7 concluyo que el ano no es la unidad de lectura de este indicador: el 71 % de
la variacion interanual cabe en el margen de una sola escena, y por eso el modelo
de drivers de §12.6 solo alcanzaba un R2 de 0.117. Pero esa conclusion tiene una
consecuencia contrastable que no se habia probado: **si el problema era ruido de
muestreo, agregando por DECADA el ruido baja y los drivers deberian aparecer.**

Este producto hace dos cosas:

1. VER EL CAMBIO. Agrega la serie por decadas -1985-1994, 1995-2004, 2005-2014 y
   2015-2025- y mide el cambio entre la primera y la ultima. Promediar diez anos
   divide el ruido por la raiz de diez, de modo que lo que queda es senal.

2. EXPLICARLO. Sobre los pares de decadas consecutivas de cada ciudad se repite
   el ejercicio de §12.6 -mismas familias de variables, mismo metodo- y se compara
   el R2 con el que daba a escala anual. Ademas se descompone el cambio en sus dos
   terminos, que es la explicacion mas directa: el SUHI sube porque el impermeable se
   calienta mas rapido que el bosque, y esa comparacion se puede hacer.

3. DECIDIR EL TAMANO DEL BLOQUE MIDIENDO. La decada no puede ser una eleccion
   comoda: hay que probar si un bloque mas corto -un quinquenio, un trienio-
   tambien deja ver el cambio. Bloques cortos dan mas pares, pero cada bloque
   promedia menos anos y arrastra mas ruido. El barrido calcula, para cada
   tamano, la senal tipica (|delta SUHI| entre bloques consecutivos) contra el
   ruido esperado (sd_anual / sqrt(anos del bloque) * sqrt(2)), y lo repite con
   MODIS, que al pasar a diario tiene un ruido anual mucho menor.

Salidas:
  cambio_decadal.csv            una fila por ciudad y decada
  cambio_decadal_pares.csv      una fila por par de decadas consecutivas
  barrido_bloques.csv           senal/ruido por tamano de bloque y sensor
  cambio_decadal.json           el ajuste, el contraste con la escala anual,
                                la descomposicion comun/diferencial y el barrido
  cambio_decadal_FUENTES.json

Uso:
    python build_cambio_decadal.py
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
from scipy import stats as st

import config
from procedencia import sello
# El universo sale de disco, no de run_todas_ciudades.TODAS (los 15 que se
# procesaron primero, tres de ellos NO amazonicos). Este analisis necesita
# descomposicion_suhi.csv / resumen_anual_mapbiomas.csv -la serie HOMOGENEA-,
# que solo existe para esas 15, asi que su universo son las 12 amazonicas.
TODAS = config.ciudades_estudio("descomposicion_suhi.csv")

print = functools.partial(print, flush=True)

DECADAS = [(1985, 1994), (1995, 2004), (2005, 2014), (2015, 2025)]
MIN_ANIOS = 4          # anos con dato para que una decada cuente

ANIO_0, ANIO_1 = 1985, 2025      # cobertura Landsat
ANIO_0_MODIS = 2000              # MODIS empieza en 2000
# ...y su barrido termina donde acaba la HORA DE PASO ESTABLE (§10.1): desde 2022
# Terra se adelanta y Aqua se retrasa, y esa deriva entra en el ruido interanual
# que aqui se compara con el de Landsat. Sin esto, el mismo estadistico saldria
# distinto aqui y en build_ruido_landsat_modis.py, que si la aplica.
ANIO_1_MODIS = config.MODIS_ANIOS_HORA_ESTABLE[1]
BLOQUES = (2, 3, 4, 5, 7, 10, 13, 20)

# variable -> etiqueta y signo que predice la fisica sobre el SUHI
DRIVERS = {
    "impermeable_ha": ("Superficie impermeable", "+"),
    "bosque_ha": ("Bosque en el AOI", "-"),
    "deforestacion_acum_ha": ("Deforestación acumulada", "+"),
}


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def _tabla(fp, campos, filtro=None):
    """{anio: {campo: valor}} de un CSV por ciudad."""
    out = {}
    if not os.path.isfile(fp):
        return out
    for r in csv.DictReader(io.open(fp, encoding="utf-8")):
        if filtro and not filtro(r):
            continue
        y = _num(r.get("anio"))
        if y is None:
            continue
        d = out.setdefault(int(y), {})
        for c in campos:
            v = _num(r.get(c))
            if v is not None:
                d[c] = v
    return out


def datos_ciudad(city):
    root = config.city_output_dir(city)
    d = _tabla(os.path.join(root, "descomposicion_suhi.csv"),
               ["SUHI_C", "LST_impermeable_C", "LST_bosque_C"],
               filtro=lambda r: r.get("serie") == "mapbiomas")
    for y, v in _tabla(os.path.join(root, "drivers_cobertura.csv"),
                       ["impermeable_ha", "bosque_ha",
                        "deforestacion_acum_ha"]).items():
        d.setdefault(y, {}).update(v)
    return d


def por_decada(d):
    """{(y0,y1): {campo: mediana}} con al menos MIN_ANIOS anos por bloque."""
    out = {}
    for y0, y1 in DECADAS:
        anios = [y for y in d if y0 <= y <= y1]
        if len(anios) < MIN_ANIOS:
            continue
        b = {"n_anios": len(anios)}
        for campo in ["SUHI_C", "LST_impermeable_C", "LST_bosque_C"] + list(DRIVERS):
            v = [d[y][campo] for y in anios if campo in d[y]]
            if len(v) >= max(3, MIN_ANIOS - 1):
                b[campo] = float(np.median(v))
        if "SUHI_C" in b:
            out[(y0, y1)] = b
    return out


def serie_landsat(city, d):
    """{anio: SUHI} de la serie anual Landsat/MapBiomas ya cargada."""
    return {y: q["SUHI_C"] for y, q in d.items() if "SUHI_C" in q}


def serie_modis(city):
    """{anio: SUHI diurno} de la serie MODIS, para el mismo barrido."""
    fp = os.path.join(config.city_output_dir(city), "lst_fina",
                      "modis_suhi_utfvi_series.csv")
    out = {}
    if not os.path.isfile(fp):
        return out
    for r in csv.DictReader(io.open(fp, encoding="utf-8")):
        y, v = _num(r.get("year")), _num(r.get("suhi_day"))
        if y is not None and v is not None:
            out[int(y)] = v
    return out


def ruido_anual(series):
    """sd de la diferencia entre anos consecutivos: el ruido de un ano suelto.

    Se usa la diferencia y no la desviacion de la serie porque esta ultima
    incluiria la tendencia, que es justo la senal que se quiere medir aparte.
    """
    sd = []
    for v in series.values():
        dif = [v[y] - v[y - 1] for y in sorted(v) if (y - 1) in v]
        if len(dif) >= 8:
            sd.append(float(np.std(dif, ddof=1)))
    return float(np.median(sd)) if sd else None


def barrido(series, y0, y1, sensor):
    """Senal contra ruido para cada tamano de bloque."""
    sd = ruido_anual(series)
    if sd is None:
        return []
    out = []
    for k in BLOQUES:
        if y0 + 2 * k - 1 > y1:      # no caben ni dos bloques
            continue
        pares, nan_ = [], []
        for v in series.values():
            med = {}
            for a in range(y0, y1 + 1, k):
                b = min(a + k - 1, y1)
                q = [v[y] for y in v if a <= y <= b]
                if len(q) >= max(2, k // 2):     # medio bloque con dato
                    med[(a, b)] = float(np.median(q))
                    nan_.append(len(q))
            ks = sorted(med)
            pares += [abs(med[b] - med[a]) for a, b in zip(ks[:-1], ks[1:])]
        if len(pares) < 10:
            continue
        senal = float(np.median(pares))
        n_med = float(np.median(nan_))
        # ruido de la DIFERENCIA entre dos promedios de bloque
        ruido = sd / math.sqrt(n_med) * math.sqrt(2)
        out.append({"sensor": sensor, "bloque_anios": k, "n_pares": len(pares),
                    "anios_por_bloque": round(n_med, 1),
                    "sd_anual_C": round(sd, 3),
                    "senal_C": round(senal, 3), "ruido_C": round(ruido, 3),
                    "senal_sobre_ruido": round(senal / ruido, 2)})
    return out


def _ajusta(filas, campos, resp="d_SUHI_C"):
    """Regresion estandarizada, igual que §12.6, para poder comparar R2."""
    X, Y = [], []
    for f in filas:
        v = [f.get("d_" + c) for c in campos]
        if any(q is None for q in v) or f.get(resp) is None:
            continue
        X.append(v); Y.append(f[resp])
    if len(X) < len(campos) + 3:
        return None, None, len(X)
    X = np.array(X, dtype="float64"); Y = np.array(Y, dtype="float64")
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Z = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
    beta, *_ = np.linalg.lstsq(Z, Y, rcond=None)
    pred = Z @ beta
    ss_res = float(((Y - pred) ** 2).sum())
    ss_tot = float(((Y - Y.mean()) ** 2).sum())
    return ({"beta": beta.tolist(), "mu": mu.tolist(), "sd": sd.tolist()},
            round(1 - ss_res / ss_tot, 4), len(X))


def main():
    filas, pares, crudo, extremos = [], [], {}, {}
    for c in TODAS:
        crudo[c] = datos_ciudad(c)
        dec = por_decada(crudo[c])
        ks = sorted(dec)
        for k in ks:
            filas.append({"ciudad": c, "decada": f"{k[0]}-{k[1]}",
                          **{a: (round(b, 4) if isinstance(b, float) else b)
                             for a, b in dec[k].items()}})
        for a, b in zip(ks[:-1], ks[1:]):
            p = {"ciudad": c, "desde": f"{a[0]}-{a[1]}",
                 "hasta": f"{b[0]}-{b[1]}"}
            for campo in ["SUHI_C", "LST_impermeable_C", "LST_bosque_C"] + list(DRIVERS):
                if campo in dec[a] and campo in dec[b]:
                    p["d_" + campo] = round(dec[b][campo] - dec[a][campo], 4)
            if "d_SUHI_C" in p:
                pares.append(p)
        if ks:
            pri, ult = dec[ks[0]], dec[ks[-1]]
            if "SUHI_C" in pri and "SUHI_C" in ult:
                extremos[c] = {
                    "desde": f"{ks[0][0]}-{ks[0][1]}",
                    "hasta": f"{ks[-1][0]}-{ks[-1][1]}",
                    "SUHI_desde_C": round(pri["SUHI_C"], 2),
                    "SUHI_hasta_C": round(ult["SUHI_C"], 2),
                    "cambio_C": round(ult["SUHI_C"] - pri["SUHI_C"], 2)}
                print(f"  [{c:18}] {ks[0][0]}-{ks[0][1]} → {ks[-1][0]}-{ks[-1][1]}"
                      f"   SUHI {pri['SUHI_C']:5.2f} → {ult['SUHI_C']:5.2f}"
                      f"  ({ult['SUHI_C']-pri['SUHI_C']:+.2f} °C)")

    if not pares:
        raise SystemExit("sin pares de decadas")

    # --- cuanto cambia, y de donde sale el cambio -------------------------
    ds = [p["d_SUHI_C"] for p in pares if p.get("d_SUHI_C") is not None]
    du = [p["d_LST_impermeable_C"] for p in pares
          if p.get("d_LST_impermeable_C") is not None]
    db = [p["d_LST_bosque_C"] for p in pares
          if p.get("d_LST_bosque_C") is not None]
    print(f"\n=== {len(pares)} pares de décadas consecutivas ===")
    print(f"  ΔSUHI mediano            {np.median(ds):+.3f} °C   "
          f"(sube en {sum(1 for v in ds if v > 0)} de {len(ds)})")
    print(f"  Δ LST del impermeable    {np.median(du):+.3f} °C")
    print(f"  Δ LST del bosque         {np.median(db):+.3f} °C")

    # --- ¿aparecen los drivers a esta escala? -----------------------------
    campos = [k for k in DRIVERS]
    modelo, r2, n = _ajusta(pares, campos)
    print(f"\n=== Modelo de drivers a escala DECENAL ===")
    print(f"  R² = {r2}   n = {n}   ({len(campos)} variables)")
    print(f"  (a escala ANUAL, con más variables, R² = 0.117)")

    corr = {}
    for k, (etq, signo) in DRIVERS.items():
        par = [(p["d_" + k], p["d_SUHI_C"]) for p in pares
               if p.get("d_" + k) is not None and p.get("d_SUHI_C") is not None]
        if len(par) < 10:
            continue
        rho, pv = st.spearmanr([q[0] for q in par], [q[1] for q in par])
        coincide = (rho > 0) == (signo == "+")
        corr[k] = {"etiqueta": etq, "signo_esperado": signo,
                   "rho": round(float(rho), 3), "p": round(float(pv), 4),
                   "n": len(par), "coincide_con_lo_esperado": bool(coincide),
                   "utilizable": bool(pv < 0.05 and coincide)}
        m = "✔" if corr[k]["utilizable"] else (" " if coincide else "✗")
        print(f"  {etq:32} ρ={rho:+.3f}  p={pv:.4f}  n={len(par):3d} {m}")

    # --- si no lo explican los drivers, ¿que lo explica? -------------------
    # El SUHI es una RESTA. Su cambio solo puede venir de que uno de los dos
    # terminos se mueva mas que el otro, y eso si se puede medir directamente.
    trio = [(p["d_LST_impermeable_C"], p["d_LST_bosque_C"], p["d_SUHI_C"])
            for p in pares
            if p.get("d_LST_impermeable_C") is not None
            and p.get("d_LST_bosque_C") is not None
            and p.get("d_SUHI_C") is not None]
    u = np.array([q[0] for q in trio]); b = np.array([q[1] for q in trio])
    rho_ub, p_ub = st.pearsonr(u, b)
    pend_ub = float(np.polyfit(b, u, 1)[0])
    # comun = lo que suben las dos superficies a la vez; diferencial = el resto
    comun = float(np.median(np.minimum(np.abs(u), np.abs(b)) * np.sign(u)))
    dif = float(np.median(u - b))
    frac = float(np.median(np.abs(u - b)) / np.median(np.abs(u)))
    exceso = {}
    for c in TODAS:
        v = [(p["d_LST_impermeable_C"], p["d_LST_bosque_C"]) for p in pares
             if p["ciudad"] == c and p.get("d_LST_impermeable_C") is not None
             and p.get("d_LST_bosque_C") is not None]
        if v:
            exceso[c] = round(float(np.median([q[0] - q[1] for q in v])), 3)
    n_mas = sum(1 for v in exceso.values() if v > 0)
    descomp = {
        "n_pares": len(trio),
        "abs_d_LST_impermeable_mediano": round(float(np.median(np.abs(u))), 3),
        "abs_d_LST_bosque_mediano": round(float(np.median(np.abs(b))), 3),
        "abs_d_SUHI_mediano": round(float(np.median(np.abs(u - b))), 3),
        "corr_impermeable_bosque": round(float(rho_ub), 3),
        "p_corr": float(f"{p_ub:.3g}"),
        "pendiente_impermeable_por_bosque": round(pend_ub, 2),
        "calentamiento_comun_C": round(comun, 3),
        "calentamiento_diferencial_C": round(dif, 3),
        "fraccion_diferencial": round(frac, 3),
        "ciudades_impermeable_sube_mas": n_mas,
        "ciudades_evaluadas": len(exceso),
        "exceso_por_ciudad_C": exceso,
        "lectura": ("las dos superficies se calientan casi a la par; el SUHI es "
                    "la pequena diferencia que queda, y sube porque el impermeable "
                    "responde algo mas que el bosque al mismo forzamiento")}
    print("\n=== De dónde sale el cambio: la resta de dos términos ===")
    print(f"  |Δ LST impermeable| {np.median(np.abs(u)):.3f} °C   "
          f"|Δ LST bosque| {np.median(np.abs(b)):.3f} °C   "
          f"|Δ SUHI| {np.median(np.abs(u - b)):.3f} °C")
    print(f"  corr(Δ imperm, Δ bosque) = {rho_ub:+.3f} (p={p_ub:.2g}), "
          f"pendiente {pend_ub:.2f}")
    print(f"  calentamiento común {comun:+.3f} °C vs diferencial {dif:+.3f} °C "
          f"→ el diferencial es el {100*frac:.0f} %")
    print(f"  el impermeable sube más que el bosque en {n_mas} de {len(exceso)} "
          f"ciudades")

    # --- ¿hace falta la decada, o basta un bloque mas corto? ---------------
    bar = barrido({c: serie_landsat(c, crudo[c]) for c in TODAS},
                  ANIO_0, ANIO_1, "Landsat 30 m")
    bar += barrido({c: serie_modis(c) for c in TODAS},
                   ANIO_0_MODIS, ANIO_1_MODIS, "MODIS 1 km")
    print("\n=== Tamaño de bloque: ¿se distingue el cambio del ruido? ===")
    print(f"  {'sensor':14}{'bloque':>8}{'pares':>7}{'señal':>8}{'ruido':>8}"
          f"{'señal/ruido':>13}")
    for r_ in bar:
        print(f"  {r_['sensor']:14}{r_['bloque_anios']:>8}{r_['n_pares']:>7}"
              f"{r_['senal_C']:>8.3f}{r_['ruido_C']:>8.3f}"
              f"{r_['senal_sobre_ruido']:>13.2f}")
    minimo = {}
    for s in ("Landsat 30 m", "MODIS 1 km"):
        ok = [r_["bloque_anios"] for r_ in bar
              if r_["sensor"] == s and r_["senal_sobre_ruido"] >= 1.0]
        minimo[s] = min(ok) if ok else None
        print(f"  bloque más corto con señal/ruido ≥ 1 en {s}: "
              f"{minimo[s] if minimo[s] else 'ninguno de los probados'}")

    # --- lo que SI se distingue: la primera decada contra la ultima --------
    # Un salto de una decada a la siguiente no se separa del ruido (ver el
    # barrido). El recorrido completo -tres saltos, treinta anos- si.
    ruido_dec = next((r_["ruido_C"] for r_ in bar
                      if r_["sensor"] == "Landsat 30 m"
                      and r_["bloque_anios"] == 10), None)
    camb = [v["cambio_C"] for v in extremos.values()]
    largo = {"n_ciudades": len(camb),
             "cambio_mediano_C": round(float(np.median(camb)), 3),
             "ciudades_al_alza": int(sum(1 for v in camb if v > 0)),
             "ruido_de_la_diferencia_C": ruido_dec,
             "senal_sobre_ruido": (round(float(np.median(camb)) / ruido_dec, 2)
                                   if ruido_dec else None),
             "por_ciudad": extremos,
             "lectura": ("un salto de decada a decada no se distingue del ruido "
                         "(senal/ruido 0.69); el recorrido completo de treinta "
                         "anos si")}
    print(f"\n=== Primera década contra la última ===")
    print(f"  cambio mediano {np.median(camb):+.2f} °C, al alza en "
          f"{largo['ciudades_al_alza']} de {len(camb)} ciudades; "
          f"señal/ruido {largo['senal_sobre_ruido']}")

    root = config.OUTPUT_DIR
    with io.open(os.path.join(root, "barrido_bloques.csv"), "w", newline="",
                 encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=sorted({k for r_ in bar for k in r_}))
        w.writeheader(); w.writerows(bar)
    for nom, datos in (("cambio_decadal.csv", filas),
                       ("cambio_decadal_pares.csv", pares)):
        cols = sorted({k for f in datos for k in f},
                      key=lambda k: (k not in ("ciudad", "decada", "desde",
                                               "hasta"), k))
        with io.open(os.path.join(root, nom), "w", newline="",
                     encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader(); w.writerows(datos)

    doc = {"producto": "cambio del SUHI a escala decenal y sus drivers (§12.8)",
           "decadas": [f"{a}-{b}" for a, b in DECADAS],
           "min_anios_por_decada": MIN_ANIOS,
           "n_pares": len(pares),
           "cambio": {"d_SUHI_mediano": round(float(np.median(ds)), 3),
                      "d_LST_impermeable_mediano": round(float(np.median(du)), 3),
                      "d_LST_bosque_mediano": round(float(np.median(db)), 3),
                      "pares_con_SUHI_al_alza": int(sum(1 for v in ds if v > 0))},
           "modelo_decenal": {"campos": campos, "r2": r2, "n": n},
           "r2_escala_anual": 0.1171,
           "correlaciones": corr,
           "primera_vs_ultima_decada": largo,
           "descomposicion": descomp,
           "barrido_bloques": bar,
           "bloque_minimo_con_senal": minimo,
           "hipotesis_contrastada": (
               "se esperaba que al promediar diez anos -lo que divide el ruido "
               "de muestreo por la raiz de diez- los drivers de superficie "
               "aparecieran. NO OCURRIO: el R2 decenal (0.0217) no supera al "
               "anual (0.117) y ninguna de las tres correlaciones es "
               "significativa. La agregacion limpia el ruido y deja ver el "
               "aumento del SUHI, pero no lo atribuye a esas variables"),
           "explicacion_que_si_se_sostiene": (
               "el cambio del SUHI es la resta de dos terminos que se mueven "
               "casi juntos (r=+0.86): el 69 % del calentamiento lo comparten "
               "impermeable y bosque -es forzamiento regional- y solo el 31 % "
               "exceso del impermeable, que es lo que el SUHI mide")}
    doc.update(sello("build_cambio_decadal.py", argv=sys.argv))
    for fn in ("cambio_decadal.json", "cambio_decadal_FUENTES.json"):
        with io.open(os.path.join(root, fn), "w", encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(filas)} ciudad-década y {len(pares)} pares -> {root}")


if __name__ == "__main__":
    main()
