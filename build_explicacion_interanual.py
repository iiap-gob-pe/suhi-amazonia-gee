# -*- coding: utf-8 -*-
"""¿Por que el SUHI de este ano es mayor o menor que el del anterior? (§12.6).

El proyecto ha ido acumulando piezas que explican trozos del valor anual: el
contexto meteorologico de las escenas (§11.2-11.4), la composicion mensual del
muestreo (§12.5), la cobertura del suelo (§12.2-12.3) y la descomposicion en
los dos terminos de la resta (§12.4). Faltaba juntarlas para responder la pregunta
practica que se hace cualquiera al mirar la serie: **este ano subio o bajo, ¿por
que?**

METODO. Se trabaja con la DIFERENCIA respecto al ano anterior -mismo par de anos
consecutivos y publicables- porque cancela la tendencia y el nivel de la ciudad.
Sobre esa diferencia se descompone la variacion observada en tres contribuciones
estimadas y un resto:

  MUESTREO     lo que aportan las fechas de captura. Se toma del modelo de §12.5,
               que ya esta ajustado: contribucion = sesgo(t) - sesgo(t-1).
  METEOROLOGIA lo que aportan las condiciones del dia del paso. Se ajusta un
               modelo lineal agrupado sobre las diferencias de los indicadores
               VALIDADOS de §11.4 (los que son significativos Y tienen el signo
               que predice la fisica).
  SUPERFICIE   lo que aporta el cambio del territorio: superficie impermeable,
               superficie impermeable, razon verde-construido y carga termica
               (§12.2-12.3).
  RESTO        lo que ninguna de las tres explica.

Cada modelo se ajusta AGRUPANDO las 15 ciudades sobre las diferencias, y luego se
aplica a cada ano. La suma de las tres contribuciones no reproduce exactamente la
variacion observada -no es una particion exacta de la varianza- y por eso el resto
se reporta explicitamente en vez de repartirlo.

FACTOR DOMINANTE. Para cada ano se declara cual de las cuatro componentes tiene
mayor valor absoluto. Si domina el RESTO, el ano queda como "sin explicacion
identificada", que es informacion util: son los anos que merecen mirarse como
posible senal real o como problema de la mascara.

ADVERTENCIA. Es atribucion ESTADISTICA, no causal (§12.1). Las tres familias no
son independientes entre si -un ano con mas escenas de octubre tambien tiende a
tener mas radiacion- de modo que las contribuciones se solapan y no deben sumarse
como si fueran efectos separados. Se reportan para ordenar la sospecha, no para
cerrar la explicacion.

Salidas:
  <ciudad>/explicacion_interanual.csv     un ano por fila con las contribuciones
  <ciudad>/explicacion_interanual.json    resumen y calidad del ajuste
  explicacion_interanual_multiciudad.csv  las 15 juntas
  explicacion_interanual_FUENTES.json     modelos, R2 y sello de procedencia
  <ciudad>/reporte_historico_*/fig_explicacion_interanual.png

Uso:
    python build_explicacion_interanual.py --todas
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

import config
from procedencia import sello
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
TODAS = config.ciudades_estudio()

print = functools.partial(print, flush=True)

# Indicadores meteorologicos VALIDADOS en §11.4: significativos y con el signo
# que predice la fisica. No se usan los demas para no meter ruido.
METEO = ["t2m_C", "vpd_kPa", "rad_solar_hora_MJm2", "blh_m", "cmf",
         "nub_baja_era5_pct", "swvl1_m3m3", "nub_era5_pct", "pp_24h_mm"]
# Los indices derivados se retiraron del protocolo: la familia de
# superficie se queda con las cantidades crudas de cobertura, que son las
# que siguen publicandose (§12.2).
SUPERFICIE = ["impermeable_ha", "bosque_ha", "deforestacion_acum_ha"]
FAMILIAS = [("muestreo", "Muestreo (fechas de captura)"),
            ("meteo", "Meteorología del día del paso"),
            ("superficie", "Cambio de la superficie"),
            ("resto", "No explicado")]


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def _tabla(fp, ciudad, campos):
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
    ses = _tabla(os.path.join(root, "sesgo_muestreo.csv"), city,
                 ["sesgo_SUHI_C", "sesgo_LST_impermeable_C", "sesgo_LST_bosque_C"])
    met = _tabla(os.path.join(config.OUTPUT_DIR, "meteo_anual_multiciudad.csv"),
                 city, METEO)
    sup = _tabla(os.path.join(root, "drivers_cobertura.csv"), city, SUPERFICIE)
    return term, ses, met, sup


def pares(datos):
    """Diferencias interanuales de todas las variables, agrupadas."""
    out = []
    for c, (term, ses, met, sup) in datos.items():
        for y in sorted(term):
            if (y - 1) not in term:
                continue
            u0, b0, s0 = term[y - 1]
            u1, b1, s1 = term[y]
            f = {"ciudad": c, "anio": y, "anio_previo": y - 1,
                 "SUHI_previo": s0, "SUHI": s1,
                 "d_SUHI": s1 - s0, "d_LST_urb": u1 - u0, "d_LST_bos": b1 - b0}
            sa, sb = ses.get(y, {}).get("sesgo_SUHI_C"), ses.get(y - 1, {}).get("sesgo_SUHI_C")
            f["c_muestreo"] = (sa - sb) if (sa is not None and sb is not None) else None
            for k in METEO:
                a, p = met.get(y, {}).get(k), met.get(y - 1, {}).get(k)
                f["d_" + k] = (a - p) if (a is not None and p is not None) else None
            for k in SUPERFICIE:
                a, p = sup.get(y, {}).get(k), sup.get(y - 1, {}).get(k)
                f["d_" + k] = (a - p) if (a is not None and p is not None) else None
            out.append(f)
    return out


def _ajusta(filas, campos, resp="d_SUHI"):
    """Modelo lineal agrupado sobre las diferencias. Devuelve (beta, R2, n)."""
    usables = [f for f in filas
               if f.get(resp) is not None
               and all(f.get("d_" + k) is not None for k in campos)]
    if len(usables) < 40:
        return None, None, len(usables)
    X = np.column_stack([[f["d_" + k] for f in usables] for k in campos])
    # estandarizar: los campos tienen escalas muy distintas (ha frente a kPa)
    mu, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd == 0] = 1.0
    Xs = np.column_stack([np.ones(len(usables)), (X - mu) / sd])
    y = np.array([f[resp] for f in usables])
    beta, *_ = np.linalg.lstsq(Xs, y, rcond=None)
    pred = Xs @ beta
    r2 = 1 - float(((y - pred) ** 2).sum()) / float(((y - y.mean()) ** 2).sum())
    return {"beta": beta.tolist(), "mu": mu.tolist(), "sd": sd.tolist(),
            "campos": campos}, round(r2, 4), len(usables)


def _predice(modelo, fila):
    if modelo is None:
        return None
    campos, mu, sd = modelo["campos"], np.array(modelo["mu"]), np.array(modelo["sd"])
    v = [fila.get("d_" + k) for k in campos]
    if any(x is None for x in v):
        return None
    x = (np.array(v, dtype=float) - mu) / sd
    b = np.array(modelo["beta"])
    return float(b[0] + x @ b[1:])


def figura(city, filas, destinos):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    filas = [f for f in filas if f.get("d_SUHI") is not None]
    if not filas:
        return
    ys = [f["anio"] for f in filas]
    obs = [f["d_SUHI"] for f in filas]
    comp = {k: [f.get("c_" + k) or 0.0 for f in filas]
            for k, _e in FAMILIAS if k != "resto"}
    resto = [f.get("c_resto") or 0.0 for f in filas]

    fig, ax = plt.subplots(figsize=(11.5, 4.4))
    x = np.arange(len(ys))
    cols = {"muestreo": "#8e6fb3", "meteo": "#4a90c2", "superficie": "#c9873a"}
    abajo_p = np.zeros(len(ys))
    abajo_n = np.zeros(len(ys))
    for k in ("muestreo", "meteo", "superficie"):
        v = np.array(comp[k])
        pos, neg = np.clip(v, 0, None), np.clip(v, None, 0)
        ax.bar(x, pos, bottom=abajo_p, color=cols[k], width=0.72, lw=0,
               label=dict(FAMILIAS)[k])
        ax.bar(x, neg, bottom=abajo_n, color=cols[k], width=0.72, lw=0)
        abajo_p += pos
        abajo_n += neg
    r = np.array(resto)
    ax.bar(x, np.clip(r, 0, None), bottom=abajo_p, color="#bdbdbd", width=0.72,
           lw=0, label="No explicado")
    ax.bar(x, np.clip(r, None, 0), bottom=abajo_n, color="#bdbdbd", width=0.72, lw=0)
    ax.plot(x, obs, "o-", color="#111", lw=1.5, ms=4,
            label="ΔSUHI observado (°C)")
    ax.axhline(0, color="#444", lw=0.9)
    paso = max(1, len(ys) // 20)
    ax.set_xticks(x[::paso])
    ax.set_xticklabels([str(y) for y in ys[::paso]], fontsize=8)
    ax.set_ylabel("Cambio respecto al año anterior (°C)")
    ax.set_xlabel("Año")
    ax.set_title(f"¿Por qué el SUHI subió o bajó? — "
                 f"{city.replace('_', ' ').title()}", fontsize=11)
    ax.legend(fontsize=7.5, frameon=False, ncol=5, loc="upper center",
              bbox_to_anchor=(0.5, -0.16))
    ax.grid(True, axis="y", color="#e8e8e8", lw=0.7)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    for d in destinos:
        os.makedirs(d, exist_ok=True)
        fig.savefig(os.path.join(d, "fig_explicacion_interanual.png"), dpi=110,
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

    t0 = time.time()
    datos = {c: datos_ciudad(c) for c in ciudades}
    todos = pares(datos)
    print(f"pares de años consecutivos: {len(todos)}")

    # UN solo modelo con las tres familias. La contribucion de cada familia es
    # la suma de sus propios terminos; el resto es el residuo real del ajuste.
    campos = ["sesgo"] + METEO + SUPERFICIE
    for f in todos:
        f["d_sesgo"] = f.get("c_muestreo")
    modelo, r2, n = _ajusta(todos, campos)
    if modelo is None:
        raise SystemExit("no hay suficientes pares completos para el ajuste")
    print(f"  modelo conjunto: R²={r2} n={n}  "
          f"({len(campos)} variables de 3 familias)")
    r2_met = r2_sup = None
    n_met = n_sup = n

    grupos = {"muestreo": ["sesgo"], "meteo": METEO, "superficie": SUPERFICIE}
    beta = modelo["beta"]
    mu, sd = modelo["mu"], modelo["sd"]
    idx = {c: i for i, c in enumerate(campos)}
    for f in todos:
        v = [f.get("d_" + c) for c in campos]
        if any(x is None for x in v) or f.get("d_SUHI") is None:
            # Un ano al que le falta alguna variable no se puede descomponer.
            # Se marca como tal en vez de dejar el campo sin definir, para que
            # los consumidores no tengan que adivinar por que no esta.
            for k in grupos:
                f["c_" + k] = None
            f["c_resto"] = None
            f["factor_dominante"] = "sin_datos_suficientes"
            f["direccion"] = ("sube" if (f.get("d_SUHI") or 0) > 0 else "baja")
            continue
        for k, cs in grupos.items():
            f["c_" + k] = float(sum(
                beta[idx[c] + 1] * ((f["d_" + c] - mu[idx[c]]) / sd[idx[c]])
                for c in cs))
        pred = beta[0] + sum(f["c_" + k] for k in grupos)
        f["c_resto"] = f["d_SUHI"] - pred
        cand = {k: abs(f.get("c_" + k)) for k, _e in FAMILIAS
                if f.get("c_" + k) is not None}
        f["factor_dominante"] = max(cand, key=cand.get) if cand else None
        for k in ("muestreo", "meteo", "superficie", "resto"):
            if f.get("c_" + k) is not None:
                f["c_" + k] = round(f["c_" + k], 3)
        f["direccion"] = ("sube" if (f.get("d_SUHI") or 0) > 0 else "baja")

    cols = ["ciudad", "anio", "anio_previo", "SUHI_previo", "SUHI", "d_SUHI",
            "direccion", "c_muestreo", "c_meteo", "c_superficie", "c_resto",
            "factor_dominante"]
    for c in ciudades:
        filas = [f for f in todos if f["ciudad"] == c]
        if not filas:
            continue
        root = config.city_output_dir(c)
        with open(os.path.join(root, "explicacion_interanual.csv"), "w",
                  newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for f in filas:
                w.writerow({k: (round(v, 3) if isinstance(v, float) else v)
                            for k, v in f.items() if k in cols})
        cuenta = {}
        for f in filas:
            cuenta[f["factor_dominante"]] = cuenta.get(f["factor_dominante"], 0) + 1
        with open(os.path.join(root, "explicacion_interanual.json"), "w",
                  encoding="utf-8") as fh:
            json.dump({"ciudad": c, "n_anios": len(filas),
                       "factor_dominante_conteo": cuenta}, fh,
                      ensure_ascii=False, indent=2)
        figura(c, filas, [os.path.join(root, "reporte_historico_mapbiomas"),
                          os.path.join(root, "reporte_historico_dw")])
        top = sorted(cuenta.items(), key=lambda kv: -kv[1])
        print(f"  [{c}] {len(filas)} años · dominante: "
              + ", ".join(f"{k} {v}" for k, v in top))

    out = os.path.join(config.OUTPUT_DIR, "explicacion_interanual_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for f in todos:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v)
                        for k, v in f.items() if k in cols})

    glob = {}
    for f in todos:
        glob[f["factor_dominante"]] = glob.get(f["factor_dominante"], 0) + 1
    doc = {"producto": "explicacion de la variacion interanual del SUHI (§12.6)",
           "modelo_conjunto": {
               "familias": {"muestreo": ["sesgo de §12.5"], "meteo": METEO,
                            "superficie": SUPERFICIE},
               "r2": r2, "n": n,
               "nota": ("un solo ajuste con las tres familias; la contribucion de "
                        "cada una es la suma de sus terminos y el resto es el "
                        "residuo. Ajustar por separado y restar no seria una "
                        "descomposicion: cada modelo se llevaria tambien la parte "
                        "compartida con las otras")},
           "factor_dominante_global": glob, "n_pares": len(todos),
           "advertencia": ("atribucion estadistica, NO causal; las familias no "
                           "son independientes y sus contribuciones se solapan, "
                           "asi que no deben sumarse como efectos separados")}
    doc.update(sello("build_explicacion_interanual.py", argv=sys.argv))
    with open(os.path.join(config.OUTPUT_DIR,
                           "explicacion_interanual_FUENTES.json"), "w",
              encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\nfactor dominante en el conjunto: {glob}")
    print(f"-> {out}  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
