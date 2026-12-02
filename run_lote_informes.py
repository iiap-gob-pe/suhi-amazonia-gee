# -*- coding: utf-8 -*-
"""Genera el informe historico de todas las ciudades, en paralelo y reanudable.

`analisis_historico.py` solo lee productos ya en disco: no toca Earth Engine, y
por tanto no esta limitado por la cuota de agregaciones concurrentes que obliga
a `run_lote_ciudades.py` a ir de tres en tres. El limite aqui es CPU (matplotlib
compone unas veinte figuras por ciudad) y la E/S del NAS.

Reanudable porque el NAS se cae cada ~50 min y mata procesos con rc=120: se
salta las ciudades cuyo informe ya es MAS NUEVO que su resumen_anual.csv, y
reintenta las que fallan.

El exito NO se da por el codigo de retorno: igual que en el pase de anos, un
rc=0 con el NAS caido no significa nada. Se comprueba que el HTML exista en
disco y sea posterior al resumen del que sale.

Uso:
  python run_lote_informes.py                      # las que falten
  python run_lote_informes.py --todas              # rehacer todas
  python run_lote_informes.py --ciudades oxapampa contamana
"""
import argparse
import datetime as dt
import os
import queue
import subprocess
import sys
import threading
import time

import config

AQUI = os.path.dirname(os.path.abspath(__file__))
GUION = os.path.join(AQUI, "analisis_historico.py")
LOG_LOCAL = os.path.join(os.path.expanduser("~"), "lote_informes.log")
_lock = threading.Lock()


def di(msg):
    """Escribe por pantalla y en un log LOCAL, no en el NAS.

    Si el log viviera en X: una caida del SMB se llevaria por delante justo el
    registro que hace falta para saber donde reanudar.
    """
    ln = "[%s] %s" % (dt.datetime.now().strftime("%H:%M:%S"), msg)
    with _lock:
        print(ln, flush=True)
        try:
            with open(LOG_LOCAL, "a", encoding="utf-8") as f:
                f.write(ln + "\n")
        except OSError:
            pass


def ciudades_con_serie():
    d = config.OUTPUT_DIR
    return sorted(c for c in os.listdir(d)
                  if not c.startswith(("_", "."))
                  and os.path.isfile(os.path.join(d, c, "resumen_anual.csv")))


def al_dia(ciudad):
    """True si el informe existe y es posterior al resumen del que deriva."""
    d = os.path.join(config.OUTPUT_DIR, ciudad)
    html = os.path.join(d, "reporte_historico.html")
    csv_ = os.path.join(d, "resumen_anual.csv")
    try:
        return (os.path.exists(html) and os.path.exists(csv_)
                and os.path.getmtime(html) >= os.path.getmtime(csv_))
    except OSError:
        return False


def una(ciudad, intentos):
    for i in range(1, intentos + 1):
        di("%-18s intento %d/%d" % (ciudad, i, intentos))
        try:
            p = subprocess.run(
                [sys.executable, GUION, "--ciudad", ciudad],
                cwd=AQUI, capture_output=True, text=True, timeout=3600)
        except subprocess.TimeoutExpired:
            di("%-18s se paso de una hora, se reintenta" % ciudad)
            continue
        if al_dia(ciudad):
            di("%-18s LISTO (rc=%d)" % (ciudad, p.returncode))
            return True
        cola = (p.stderr or p.stdout or "").strip().splitlines()
        di("%-18s sin informe en disco (rc=%d): %s"
           % (ciudad, p.returncode, cola[-1][:150] if cola else "sin salida"))
        if i < intentos:
            espera = 60 * i
            di("%-18s espera %d s (puede ser el NAS)" % (ciudad, espera))
            time.sleep(espera)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true",
                    help="rehacer tambien las que ya estan al dia")
    ap.add_argument("--trabajadores", type=int, default=4)
    ap.add_argument("--reintentos", type=int, default=3)
    a = ap.parse_args()

    cs = a.ciudades or ciudades_con_serie()
    if not a.todas and not a.ciudades:
        ya = [c for c in cs if al_dia(c)]
        cs = [c for c in cs if c not in ya]
        if ya:
            di("ya al dia, se saltan: %s" % ", ".join(ya))
    if not cs:
        di("nada que hacer")
        return 0

    di("informes: %d por hacer, %d hilos" % (len(cs), a.trabajadores))
    q = queue.Queue()
    for c in cs:
        q.put(c)
    ok, fallo = [], []

    def worker():
        while True:
            try:
                c = q.get_nowait()
            except queue.Empty:
                return
            try:
                (ok if una(c, a.reintentos) else fallo).append(c)
            finally:
                q.task_done()

    t0 = time.time()
    hilos = [threading.Thread(target=worker, daemon=True)
             for _ in range(max(1, a.trabajadores))]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()

    di("fin · %d/%d en %.1f min" % (len(ok), len(cs), (time.time() - t0) / 60))
    if fallo:
        di("SIN informe: %s" % ", ".join(sorted(fallo)))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
