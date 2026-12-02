# -*- coding: utf-8 -*-
"""Aplica la referencia forestal ANUAL a todas las ciudades, de punta a punta.

Encadena, por ciudad y en este orden:

  1. build_bosque_ref_anual.py    mask_bosque_ref_anual_<ano>.tif + dominio
  2. build_mapbiomas_series.py    resumen_anual_mapbiomas.csv con el nuevo
                                  denominador (guarda .ref_congelada la 1a vez)
  3. analisis_historico.py        informe de ciudad, con la figura 4b de las
                                  capas del bosque de referencia

Reanudable, porque el NAS se cae cada ~50 min y mata procesos con rc=120: cada
paso comprueba su salida en disco y se salta lo ya hecho salvo --force. El exito
NO se da por el codigo de retorno, por la misma razon.

Despues de este lote hay que regenerar los productos multiciudad que leen la
serie homogenea (cifras del manuscrito, categorizacion, descomposicion,
tendencias, persistencia): este guion no los toca.

Uso:
  python run_lote_ref_anual.py --todas
  python run_lote_ref_anual.py --ciudades tocache lamas
  python run_lote_ref_anual.py --todas --force
  python run_lote_ref_anual.py --todas --hasta serie   # sin informes
"""

from __future__ import annotations

import argparse
import datetime as dt
import functools
import os
import subprocess
import sys
import time

import config

print = functools.partial(print, flush=True)

AQUI = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
LOG = os.path.join(os.path.expanduser("~"), "lote_ref_anual.log")

PASOS = ("referencia", "serie", "informe")


def log(msg):
    linea = "%s  %s" % (dt.datetime.now().strftime("%H:%M:%S"), msg)
    print(linea)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except OSError:
        pass


def corre(cmd, timeout):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=AQUI, capture_output=True, text=True,
                           timeout=timeout, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return None, time.time() - t0, "timeout"
    return p, time.time() - t0, None


def hecho(cdir, paso):
    if paso == "referencia":
        return os.path.isfile(os.path.join(cdir, "bosque_ref_anual.json"))
    if paso == "serie":
        # La serie esta rehecha cuando ya existe el historico congelado Y el CSV
        # es posterior: asi un CSV viejo no se da por bueno.
        csv = os.path.join(cdir, "resumen_anual_mapbiomas.csv")
        hist = csv + ".ref_congelada"
        return (os.path.isfile(csv) and os.path.isfile(hist)
                and os.path.getmtime(csv) >= os.path.getmtime(hist))
    fig = os.path.join(cdir, "reporte_historico_mapbiomas",
                       "fig_bosque_referencia.png")
    csv = os.path.join(cdir, "resumen_anual_mapbiomas.csv")
    return (os.path.isfile(fig) and os.path.isfile(csv)
            and os.path.getmtime(fig) >= os.path.getmtime(csv))


def comando(paso, ciudad):
    if paso == "referencia":
        return [PY, "build_bosque_ref_anual.py", "--ciudades", ciudad], 1200
    if paso == "serie":
        return [PY, "build_mapbiomas_series.py", "--ciudad", ciudad], 3600
    return ([PY, "analisis_historico.py", "--ciudad", ciudad,
             "--csv", "resumen_anual_mapbiomas.csv",
             "--json", "reporte_calidad_mapbiomas.json",
             "--suffix", "_mapbiomas", "--mask-suffix", "_mb",
             "--homogeneo"], 3600)


def una(ciudad, pasos, force):
    cdir = config.city_output_dir(ciudad)
    for paso in pasos:
        if hecho(cdir, paso) and not force:
            log("[%s] %s ya hecho" % (ciudad, paso))
            continue
        cmd, tmo = comando(paso, ciudad)
        if force and paso == "referencia":
            cmd.append("--force")
        p, seg, err = corre(cmd, tmo)
        if err == "timeout":
            log("[%s] %s TIMEOUT tras %.0f min" % (ciudad, paso, seg / 60))
            return paso
        if not hecho(cdir, paso):
            cola = (p.stderr or p.stdout or "").strip().splitlines()[-6:]
            log("[%s] %s FALLA rc=%s (%.0f s)" % (ciudad, paso, p.returncode, seg))
            for ln in cola:
                log("      | " + ln)
            return paso
        log("[%s] %s OK (%.0f s)" % (ciudad, paso, seg))
    return None


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--ciudades", nargs="+")
    g.add_argument("--todas", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--hasta", choices=PASOS, default="informe",
                    help="ultimo paso a ejecutar")
    a = ap.parse_args()

    cs = sorted(config.ciudades_estudio()) if a.todas else a.ciudades
    pasos = PASOS[:PASOS.index(a.hasta) + 1]
    log("=" * 70)
    log("LOTE referencia anual: %d ciudades, pasos %s" % (len(cs), list(pasos)))

    t0 = time.time()
    fallos = {}
    for i, c in enumerate(cs, 1):
        log("--- [%d/%d] %s" % (i, len(cs), c))
        try:
            paso = una(c, pasos, a.force)
        except (OSError, ValueError) as e:
            log("[%s] EXCEPCION %s: %s" % (c, type(e).__name__, e))
            paso = "excepcion"
        if paso:
            fallos[c] = paso

    log("=" * 70)
    log("%d/%d completas en %.1f min" % (len(cs) - len(fallos), len(cs),
                                         (time.time() - t0) / 60))
    for c, p in sorted(fallos.items()):
        log("  pendiente: %-20s en %s" % (c, p))
    if fallos:
        log("Relanza solo esas: python run_lote_ref_anual.py --ciudades "
            + " ".join(sorted(fallos)))


if __name__ == "__main__":
    main()
