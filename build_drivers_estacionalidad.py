# -*- coding: utf-8 -*-
"""¿La ESTACION en que se tomaron las imagenes mueve la LST y la SUHI? (§12.5).

§7.7 comprobo que la composicion estacional del muestreo NO deriva a lo largo de
la serie, asi que no explica una TENDENCIA. Queda otra pregunta, distinta y
tambien importante: ¿explica la VARIACION DE UN ANO AL SIGUIENTE? Si un ano tuvo
mas escenas de estacion seca que el anterior, ¿subio su LST? ¿y su SUHI?

POR QUE EN DIFERENCIAS Y NO EN NIVELES. Comparar niveles mezcla dos cosas: las
diferencias entre ciudades y la tendencia de largo plazo, que empujan a la vez.
Tomando la diferencia con el ano anterior -en la misma ciudad y en anos
consecutivos- ambas desaparecen: la tendencia se cancela y el nivel de la ciudad
tambien. Lo que queda es exactamente la pregunta: cuando el muestreo de un ano se
desplaza hacia la estacion seca respecto del anterior, ¿que le pasa a la LST?

Se contrastan las diferencias interanuales de:

  MUESTREO      frac_estacion_seca, dia juliano mediano, n de escenas,
                nubosidad media de las escenas, amplitud temporal del muestreo
  ATMOSFERA     T aire, VPD, radiacion, CMF, nubosidad ERA5, humedad de suelo,
                lluvia 24 h, capa limite, agua precipitable
  COMBINADAS    interacciones que pueden explicar mas que sus partes:
                  seca x radiacion   (temporada seca CON cielo despejado)
                  seca x humedad     (temporada seca pero con suelo aun humedo)
                  n_escenas x seca   (pocas escenas Y sesgadas a seca: el caso
                                      peor, un compuesto corto y sesgado)

frente a las diferencias de LST del impermeable, LST del bosque y SUHI.

Se hace AGRUPADO sobre las 15 ciudades -las diferencias ya son comparables entre
ciudades- y tambien por ciudad. Asociacion, NO causalidad (§12.1).

Salidas:
  drivers_estacionalidad_multiciudad.csv   una fila por ciudad-ano con las dif.
  drivers_estacionalidad.json              correlaciones agrupadas y por ciudad
  drivers_estacionalidad_FUENTES.json      con sello de procedencia
  <ciudad>/reporte_historico_*/fig_estacionalidad.png

Uso:
    python build_drivers_estacionalidad.py --todas
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import sys
import time

import numpy as np
from scipy import stats

import config
from procedencia import sello
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
TODAS = config.ciudades_estudio()

print = functools.partial(print, flush=True)

# driver -> (etiqueta, signo esperado sobre la LST/SUHI)
MUESTREO = {
    "frac_estacion_seca": ("Fracción de escenas en estación seca", "+"),
    "doy_mediano": ("Día juliano mediano del muestreo", None),
    "n_escenas": ("Número de escenas del año", None),
    "nubosidad_media_pct": ("Nubosidad media de las escenas", "-"),
    "amplitud_dias": ("Amplitud temporal del muestreo (días)", None),
}
ATMOSFERA = {
    "t2m_C": ("Temperatura del aire a 2 m", "+"),
    "vpd_kPa": ("Déficit de presión de vapor", "+"),
    "rad_solar_hora_MJm2": ("Radiación solar en el paso", "+"),
    "cmf": ("Factor de modificación por nube", "+"),
    "nub_era5_pct": ("Nubosidad ERA5", "-"),
    "swvl1_m3m3": ("Humedad del suelo 0–7 cm", "-"),
    "pp_24h_mm": ("Lluvia en las 24 h previas", "-"),
    "blh_m": ("Altura de la capa límite", "+"),
    "tcwv_kgm2": ("Agua precipitable (control de medida)", None),
}
# Interacciones: producto de dos diferencias ya centradas. Buscan el caso en que
# dos condiciones coinciden y el efecto es mayor que el de cada una por separado.
COMBINADAS = {
    "seca_x_radiacion": ("Estación seca × radiación", "+",
                         ("frac_estacion_seca", "rad_solar_hora_MJm2")),
    "seca_x_humedad_suelo": ("Estación seca × humedad de suelo", "-",
                             ("frac_estacion_seca", "swvl1_m3m3")),
    "pocas_escenas_x_seca": ("Pocas escenas × estación seca", None,
                             ("n_escenas", "frac_estacion_seca")),
}
RESPUESTAS = [("d_SUHI", "ΔSUHI"), ("d_LST_urb", "ΔLST impermeable"),
              ("d_LST_bos", "ΔLST bosque")]


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def _lee(fp, ciudad, campos):
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("ciudad") not in (None, ciudad):
                continue
            try:
                y = int(r["anio"])
            except (TypeError, ValueError, KeyError):
                continue
            d = out.setdefault(y, {})
            for c in campos:
                v = r.get(c, r.get(c + "_an"))
                if v not in (None, ""):
                    d[c] = _num(v)
    return out


def tabla_ciudad(city):
    """Diferencias interanuales, solo entre anos CONSECUTIVOS y publicables."""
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
    mues = _lee(os.path.join(root, "serie_anual_escenas.csv"), city, list(MUESTREO))
    atm = _lee(os.path.join(config.OUTPUT_DIR, "meteo_anual_multiciudad.csv"),
               city, list(ATMOSFERA))

    filas = []
    for y in sorted(term):
        if (y - 1) not in term:
            continue          # solo pares de anos consecutivos publicables
        u0, b0, s0 = term[y - 1]
        u1, b1, s1 = term[y]
        f = {"ciudad": city, "anio": y, "anio_previo": y - 1,
             "d_LST_urb": round(u1 - u0, 3), "d_LST_bos": round(b1 - b0, 3),
             "d_SUHI": round(s1 - s0, 3)}
        ok = True
        for k in list(MUESTREO) + list(ATMOSFERA):
            a = (mues if k in MUESTREO else atm).get(y, {}).get(k)
            p = (mues if k in MUESTREO else atm).get(y - 1, {}).get(k)
            f["d_" + k] = round(a - p, 5) if (a is not None and p is not None) else None
        for k, (_e, _s, (x, z)) in COMBINADAS.items():
            a, b = f.get("d_" + x), f.get("d_" + z)
            f["d_" + k] = round(a * b, 6) if (a is not None and b is not None) else None
        filas.append(f)
    return filas


def _corr(filas, resp, drv):
    pares = [(f["d_" + drv], f[resp]) for f in filas
             if f.get("d_" + drv) is not None and f.get(resp) is not None]
    if len(pares) < 15:
        return {"n": len(pares), "rho": None, "p": None}
    x = np.array([p[0] for p in pares], dtype=float)
    y = np.array([p[1] for p in pares], dtype=float)
    if np.all(x == x[0]):
        return {"n": len(pares), "rho": None, "p": None}
    rho, p = stats.spearmanr(x, y)
    return {"n": len(pares), "rho": round(float(rho), 3), "p": round(float(p), 4)}


def analiza(filas):
    todos = {**{k: v[:2] for k, v in MUESTREO.items()},
             **{k: v[:2] for k, v in ATMOSFERA.items()},
             **{k: v[:2] for k, v in COMBINADAS.items()}}
    out = {}
    for resp, etq in RESPUESTAS:
        res = {}
        for drv, (lab, esp) in todos.items():
            c = _corr(filas, resp, drv)
            c["etiqueta"], c["signo_esperado"] = lab, esp
            if c["rho"] is not None and esp is not None:
                c["coincide"] = bool((c["rho"] > 0) == (esp == "+"))
                c["utilizable"] = bool(c["coincide"] and c["p"] < 0.05)
            elif c["rho"] is not None:
                c["significativa"] = bool(c["p"] < 0.05)
            res[drv] = c
        out[resp] = {"etiqueta": etq, "drivers": res}
    return out


def figura(filas, destinos):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    x = [f.get("d_frac_estacion_seca") for f in filas]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.9))
    for ax, (resp, etq) in zip(axes, RESPUESTAS):
        y = [f.get(resp) for f in filas]
        px = [a for a, b in zip(x, y) if a is not None and b is not None]
        py = [b for a, b in zip(x, y) if a is not None and b is not None]
        ax.scatter(px, py, s=12, alpha=0.5, color="#5f4b8b", edgecolors="none")
        if len(px) > 15:
            rho, p = stats.spearmanr(px, py)
            ax.set_title(f"{etq}   ρ={rho:+.2f} (p={p:.3f})", fontsize=9)
        ax.axhline(0, color="#888", lw=0.8)
        ax.axvline(0, color="#888", lw=0.8)
        ax.set_xlabel("Δ fracción en estación seca", fontsize=8)
        ax.set_ylabel(f"{etq} (°C)", fontsize=8)
        ax.grid(True, color="#e8e8e8", lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.suptitle("¿Un año con más escenas de estación seca sale más caliente "
                 "que el anterior?", fontsize=11)
    fig.tight_layout()
    for d in destinos:
        os.makedirs(d, exist_ok=True)
        fig.savefig(os.path.join(d, "fig_estacionalidad.png"), dpi=110,
                    bbox_inches="tight")
    plt.close(fig)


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
        f = tabla_ciudad(c)
        todas += f
        print(f"[{i}/{len(ciudades)}] {c}: {len(f)} pares de años consecutivos")

    if not todas:
        raise SystemExit("sin pares de anos consecutivos")
    agrupado = analiza(todas)
    por_ciudad = {c: analiza([f for f in todas if f["ciudad"] == c])
                  for c in ciudades}

    dest = []
    for c in ciudades:
        r = config.city_output_dir(c)
        dest += [os.path.join(r, "reporte_historico_mapbiomas"),
                 os.path.join(r, "reporte_historico_dw")]
    figura(todas, dest)

    cols = list(todas[0])
    out = os.path.join(config.OUTPUT_DIR, "drivers_estacionalidad_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(todas)

    doc = {"producto": "drivers de estacionalidad del muestreo (§12.5)",
           "diseno": ("diferencias interanuales entre anos CONSECUTIVOS y "
                      "publicables de la misma ciudad: cancela la tendencia y el "
                      "nivel de cada ciudad, y aisla el efecto del muestreo"),
           "n_pares": len(todas), "agrupado": agrupado, "por_ciudad": por_ciudad}
    doc.update(sello("build_drivers_estacionalidad.py", argv=sys.argv,
                     insumos=[os.path.join(config.OUTPUT_DIR,
                                           "meteo_anual_multiciudad.csv")]))
    for fn in ("drivers_estacionalidad.json",
               "drivers_estacionalidad_FUENTES.json"):
        with open(os.path.join(config.OUTPUT_DIR, fn), "w", encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2)

    print(f"\n=== AGRUPADO ({len(todas)} pares ciudad-año) ===")
    for resp, etq in RESPUESTAS:
        print(f"\n  {etq}")
        d = agrupado[resp]["drivers"]
        for k, v in sorted(d.items(), key=lambda kv: -abs(kv[1]["rho"] or 0)):
            if v["rho"] is None:
                continue
            marca = " *" if v.get("utilizable") or v.get("significativa") else ""
            print(f"    {v['etiqueta'][:42]:44} rho={v['rho']:+.3f} "
                  f"p={v['p']:.4f} n={v['n']}{marca}")
    print(f"\n-> {out}  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
