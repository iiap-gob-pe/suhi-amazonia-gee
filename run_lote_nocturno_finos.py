# -*- coding: utf-8 -*-
"""Cierra la laguna de descarga de los sensores finos nocturnos.

ECOSTRESS (70 m, 2018+) y ASTER (90 m, 2000-2021) solo se bajaron para las doce
primeras ciudades del estudio. Las dieciocho incorporadas despues no tienen
ninguna medida nocturna fina, y por eso el contraste multisensor de la noche se
reportaba sobre doce ciudades y no sobre el universo. Esto es una laguna de
descarga, no una restriccion fisica como la del kilometro.

Cuatro pasos por ciudad y sensor: bajar los granulos de LP DAAC y componer el
producto nocturno. REANUDABLE por construccion -cada paso mira su testigo en
disco y se omite si ya esta-, porque el NAS de X: se cae cada ~50 min y mata el
proceso con rc=120: basta relanzar.

El registro va a un log LOCAL (TEMP), no al NAS, para que una caida no se lleve
tambien la traza de lo que ya estaba hecho.

Uso:
    python run_lote_nocturno_finos.py                 # las que falten
    python run_lote_nocturno_finos.py --sensores eco  # solo ECOSTRESS
    python run_lote_nocturno_finos.py --ciudades lamas pichari
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import io
import json
import os
import subprocess
import sys
import time

import config

BASE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
LOG_DIR = os.path.join(os.environ.get("TEMP", "."), "lote_nocturno_log")

# sensor -> (bajador, args del bajador, compositor, args, subdir de teselas,
#            patron de tesela, testigo del producto)
SENSORES = {
    "eco": ("run_ecostress_lpdaac.py",
            ["--start", "2018-01-01", "--end", "2026-01-01", "--night",
             "--hour-window", "0", "3"],
            "run_ecostress_producto_noche.py", [],
            "ecostress", "*_LST.tif", "ECOSTRESS_night_product.json"),
    "aster": ("run_aster_lpdaac.py",
              ["--start", "2000-01-01", "--end", "2022-01-01", "--night"],
              "run_aster_producto_noche.py", [],
              "aster", "*_SKT.tif", "ASTER_night_product.json"),
}


def _log(fh, txt):
    linea = "%s  %s" % (dt.datetime.now().strftime("%H:%M:%S"), txt)
    print(linea, flush=True)
    fh.write(linea + "\n")
    fh.flush()


def _teselas(ciudad, subdir, patron):
    d = os.path.join(config.city_output_dir(ciudad), subdir)
    return glob.glob(os.path.join(d, patron)) if os.path.isdir(d) else []


def _producto_hecho(ciudad, testigo):
    fp = os.path.join(config.city_output_dir(ciudad), "lst_fina", testigo)
    if not os.path.isfile(fp):
        return False
    try:
        j = json.load(io.open(fp, encoding="utf-8"))
    except Exception:
        return False
    # Un JSON que declara que no hay noches utiles TAMBIEN es un resultado: la
    # ciudad no se vuelve a intentar, igual que `no_resoluble_1km` en el km.
    return bool(j)


def _corre(fh, script, extra, ciudad, tmo=None):
    cmd = [PY, os.path.join(BASE, script), "--city", ciudad] + list(extra)
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True,
                           timeout=tmo)
    except subprocess.TimeoutExpired:
        _log(fh, "    TIMEOUT tras %.0f min" % ((tmo or 0) / 60.0))
        return False
    cola = (p.stdout or "").strip().splitlines()[-3:]
    for l in cola:
        _log(fh, "      | %s" % l[:150])
    if p.returncode != 0:
        err = (p.stderr or "").strip().splitlines()[-3:]
        for l in err:
            _log(fh, "      ! %s" % l[:150])
    _log(fh, "    %s rc=%d en %.1f min" % (script, p.returncode,
                                           (time.time() - t0) / 60.0))
    return p.returncode == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+", default=None)
    ap.add_argument("--sensores", nargs="+", default=list(SENSORES),
                    choices=list(SENSORES))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--timeout-min", type=int, default=90,
                    help="tope por paso; el bajador de ASTER es el lento")
    a = ap.parse_args()

    os.makedirs(LOG_DIR, exist_ok=True)
    fl = os.path.join(LOG_DIR, dt.datetime.now().strftime("lote_%Y%m%d_%H%M.log"))
    ciudades = a.ciudades or config.ciudades_estudio(
        serie="resumen_anual_mapbiomas.csv")

    with io.open(fl, "w", encoding="utf-8") as fh:
        _log(fh, "universo: %d ciudades | sensores: %s"
             % (len(ciudades), ", ".join(a.sensores)))
        pend = {}
        for s in a.sensores:
            testigo = SENSORES[s][6]
            pend[s] = [c for c in ciudades
                       if a.force or not _producto_hecho(c, testigo)]
            _log(fh, "%-6s pendientes: %d -> %s"
                 % (s, len(pend[s]), ", ".join(pend[s]) or "ninguna"))

        for s in a.sensores:
            baj, baja_args, comp, comp_args, sub, pat, testigo = SENSORES[s]
            for i, c in enumerate(pend[s], 1):
                _log(fh, "[%s %d/%d] %s" % (s, i, len(pend[s]), c))
                n0 = len(_teselas(c, sub, pat))
                if n0:
                    _log(fh, "    ya hay %d teselas en disco" % n0)
                else:
                    _corre(fh, baj, baja_args, c, a.timeout_min * 60)
                n = len(_teselas(c, sub, pat))
                if not n:
                    _log(fh, "    sin teselas: no hay adquisiciones utiles")
                    continue
                _log(fh, "    %d teselas -> componiendo" % n)
                _corre(fh, comp, comp_args, c, a.timeout_min * 60)

        _log(fh, "fin. log en %s" % fl)


if __name__ == "__main__":
    main()
