# -*- coding: utf-8 -*-
"""EFECTO DEL MES DE CAPTURA, ciudad por ciudad (§12.5).

build_sesgo_muestreo.py ajusta los coeficientes mensuales AGRUPANDO las 15
ciudades, porque con ~30 anos por ciudad y 12 meses un ajuste local de 12
coeficientes seria puro sobreajuste. Pero el lector de un reporte de ciudad
quiere saber que pasa EN SU CIUDAD, y eso si se puede responder de forma
honesta: un mes a la vez, sin ajuste multivariante.

COMO. Sobre los pares de anos consecutivos y publicables de la ciudad, para cada
mes m por separado:

    x = d(fraccion de escenas del mes m)        y = d(LST o SUHI)

y se mide (a) la correlacion de Spearman, robusta y sin suponer linealidad, y
(b) una pendiente por minimos cuadrados que da la MAGNITUD en grados. La
pendiente se reporta por cada +10 puntos porcentuales de escenas de ese mes, que
es un cambio de composicion realista de un ano a otro.

Trabajar en diferencias cancela la tendencia y el nivel de la ciudad, que es
justo lo que no interesa aqui.

MULTIPLICIDAD. Se prueban hasta 12 meses por respuesta: a 0.05 se esperaria mas
de medio hallazgo falso por ciudad solo por azar. Se aplica Benjamini-Hochberg
(FDR 10 %) dentro de cada ciudad y respuesta, y solo los meses que lo superan se
marcan como solidos. Los demas se publican igual, pero sin negrita: son senal
debil, no resultado.

Se exige un minimo de pares en que el mes efectivamente varie; un mes que en esa
ciudad nunca aporta escenas no se puede evaluar y sale como "sin datos".

Salidas:
  <ciudad>/efecto_mes.csv         un mes por fila, las tres respuestas
  <ciudad>/efecto_mes.json        lo mismo mas el resumen legible de la ciudad
  efecto_mes_multiciudad.csv      las 15 juntas
  efecto_mes_FUENTES.json         parametros y sello de procedencia

Uso:
    python build_efecto_mes_ciudad.py --todas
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
from build_sesgo_muestreo import MESES, datos_ciudad
from procedencia import sello
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
TODAS = config.ciudades_estudio()

print = functools.partial(print, flush=True)

NOMBRE = {"ene": "enero", "feb": "febrero", "mar": "marzo", "abr": "abril",
          "may": "mayo", "jun": "junio", "jul": "julio", "ago": "agosto",
          "sep": "septiembre", "oct": "octubre", "nov": "noviembre",
          "dic": "diciembre"}
RESP = [("d_LST_urb", "LST_impermeable"), ("d_LST_bos", "LST_bosque"),
        ("d_SUHI", "SUHI")]

MIN_PARES = 8      # pares consecutivos con el mes variando
FDR = 0.10         # Benjamini-Hochberg dentro de cada ciudad y respuesta


def pares(term, frac):
    """d(fraccion mensual) y d(termino) de cada par de anos consecutivos."""
    X, Y = [], {k: [] for k, _e in RESP}
    for y in sorted(term):
        if (y - 1) not in term or y not in frac or (y - 1) not in frac:
            continue
        X.append(frac[y] - frac[y - 1])
        u0, b0, s0 = term[y - 1]
        u1, b1, s1 = term[y]
        Y["d_LST_urb"].append(u1 - u0)
        Y["d_LST_bos"].append(b1 - b0)
        Y["d_SUHI"].append(s1 - s0)
    return np.array(X), {k: np.array(v) for k, v in Y.items()}


def _bh(ps, q):
    """Benjamini-Hochberg: devuelve la mascara de los que pasan al FDR q."""
    ps = np.asarray(ps, dtype=float)
    val = np.isfinite(ps)
    ok = np.zeros(len(ps), dtype=bool)
    if not val.any():
        return ok
    idx = np.where(val)[0][np.argsort(ps[val])]
    m = len(idx)
    corte = 0
    for i, j in enumerate(idx, start=1):
        if ps[j] <= q * i / m:
            corte = i
    ok[idx[:corte]] = True
    return ok


def analiza(city):
    term, frac = datos_ciudad(city)
    X, Y = pares(term, frac)
    if len(X) < MIN_PARES:
        return None
    anios = sorted(set(term) & set(frac))
    media = np.mean([frac[y] for y in anios], axis=0) if anios else None

    filas = [{"ciudad": city, "mes": m, "mes_nombre": NOMBRE[m],
              "n_pares": int(len(X)),
              "n_pares_con_variacion": int((np.abs(X[:, i]) > 1e-9).sum()),
              "frac_media_pct": (round(float(media[i]) * 100, 1)
                                 if media is not None else None),
              "n_anios_con_escenas": sum(1 for y in anios
                                         if frac[y][i] > 1e-9)}
             for i, m in enumerate(MESES)]

    for k, etq in RESP:
        y = Y[k]
        ps = []
        for i, f in enumerate(filas):
            x = X[:, i]
            if f["n_pares_con_variacion"] < MIN_PARES or np.ptp(x) < 1e-9:
                f[f"rho_{etq}"] = f[f"p_{etq}"] = None
                f[f"efecto_{etq}_C_por_10pp"] = None
                ps.append(np.nan)
                continue
            rho, p = stats.spearmanr(x, y)
            # pendiente sin constante: una diferencia de fracciones ya esta
            # centrada en cero, y la constante no seria identificable
            b = float(np.linalg.lstsq(x[:, None], y, rcond=None)[0][0])
            f[f"rho_{etq}"] = round(float(rho), 3)
            f[f"p_{etq}"] = round(float(p), 4)
            f[f"efecto_{etq}_C_por_10pp"] = round(b * 0.10, 3)
            ps.append(float(p))
        for f, ok in zip(filas, _bh(ps, FDR)):
            f[f"solido_{etq}"] = bool(ok) if f[f"p_{etq}"] is not None else None
    return filas


def _lista(filas, etq):
    ev = sorted((f for f in filas if f.get("solido_" + etq)),
                key=lambda f: -abs(f[f"efecto_{etq}_C_por_10pp"]))
    return ", ".join(f"{f['mes_nombre']} ({f[f'efecto_{etq}_C_por_10pp']:+.2f} °C)"
                     for f in ev)


def resumen(filas):
    """Que le pasa a ESTA ciudad, en prosa, para el reporte."""
    if not any(f.get("p_SUHI") is not None for f in filas):
        return ("No hay meses con variación suficiente para evaluar su efecto "
                "en esta ciudad.")
    u, b, s = (_lista(filas, e) for e in
               ("LST_impermeable", "LST_bosque", "SUHI"))
    p = []
    if u:
        p.append(f"En la <b>LST impermeable</b> el mes de captura sí pesa: {u} "
                 f"por cada +10 puntos porcentuales de escenas de ese mes.")
    if b:
        p.append(f"En la <b>LST de bosque</b>: {b}.")
    if not u and not b:
        p.append("Ningún mes desplaza de forma sólida la LST de esta ciudad al "
                 "control de falsos positivos aplicado.")
    if s:
        p.append(f"Y el efecto llega hasta el <b>SUHI</b>: {s}. Un año con más "
                 f"escenas de un mes de efecto positivo sale más caliente sin "
                 f"que la ciudad haya cambiado.")
    else:
        p.append("Sobre el <b>SUHI</b>, en cambio, ningún mes resulta sólido: "
                 "el mes mueve las dos superficies en el mismo sentido y la "
                 "resta cancela buena parte del efecto. Es la razón de fondo "
                 "para publicar el SUHI y no la LST suelta.")
    return " ".join(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0 = time.time()
    todas = []
    for c in ciudades:
        filas = analiza(c)
        if not filas:
            print(f"  [{c}] pares insuficientes -> omitido")
            continue
        root = config.city_output_dir(c)
        cols = list(filas[0])
        with open(os.path.join(root, "efecto_mes.csv"), "w", newline="",
                  encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader(); w.writerows(filas)
        txt = resumen(filas)
        with open(os.path.join(root, "efecto_mes.json"), "w",
                  encoding="utf-8") as fh:
            json.dump({"ciudad": c, "resumen": txt, "fdr": FDR,
                       "min_pares": MIN_PARES, "meses": filas},
                      fh, ensure_ascii=False, indent=2)
        todas += filas
        n = sum(1 for f in filas if f.get("solido_SUHI"))
        print(f"  [{c}] {filas[0]['n_pares']} pares · {n} mes(es) sólido(s) "
              f"sobre el SUHI")

    if not todas:
        raise SystemExit("ninguna ciudad con datos suficientes")
    out = os.path.join(config.OUTPUT_DIR, "efecto_mes_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(todas[0]))
        w.writeheader(); w.writerows(todas)

    doc = {"producto": "efecto del mes de captura por ciudad (§12.5)",
           "diseno": ("diferencias entre anos consecutivos publicables; un mes "
                      "a la vez, sin ajuste multivariante"),
           "unidad_efecto": "°C por cada +10 puntos porcentuales de escenas",
           "control_multiplicidad": f"Benjamini-Hochberg, FDR {FDR}",
           "min_pares_con_variacion": MIN_PARES,
           "advertencia": ("es atribucion estadistica, no causal; se reporta "
                           "para juzgar la fiabilidad de un ano, no para "
                           "corregir la serie"),
           "n_ciudad_mes": len(todas)}
    doc.update(sello("build_efecto_mes_ciudad.py", argv=sys.argv))
    with open(os.path.join(config.OUTPUT_DIR, "efecto_mes_FUENTES.json"),
              "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} ciudad-mes -> {out}  ({time.time()-t0:.0f} s)")


if __name__ == "__main__":
    main()
