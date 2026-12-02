# -*- coding: utf-8 -*-
"""Procesa un lote de ciudades con varias en paralelo, y sobrevive al NAS.

Pensado para completar C5 de las aglomeraciones que ya pasan C2+C3+C4. El
paralelismo lo permite el nivel de socio de Earth Engine; con la cuota normal
mas de dos a la vez disparaba `Too many concurrent aggregations` (429).

Cada ciudad corre --years 1985 2026 de una vez: el pipeline es reanudable, y
report.py reescribe resumen_anual.csv con los anos de la corrida, asi que
pedir el rango completo es lo que deja el CSV entero.

Reanudable a dos niveles: salta las ciudades que ya tienen el ano final en
disco, y si el NAS se cae espera a que vuelva y reintenta.

Uso:
  python run_lote_ciudades.py --ciudades nauta contamana [--trabajadores 3]
  python run_lote_ciudades.py --pendientes          # las 16 que faltan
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

LOCAL = os.path.join(os.environ.get("TEMP", "."), "suhi_logs_lote")
REPO = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
Y0, Y1 = 1985, 2026

# Las 16 aglomeraciones que pasan C2+C3+C4 y no las cubre ninguna ciudad ya
# procesada (ver data/cascada/aglomeraciones_pendientes.csv). Ordenadas por
# poblacion: si hay que parar a mitad, lo hecho es lo que mas pesa.
PENDIENTES = ["pichanaqui", "quillabamba", "pangoa", "san_ramon", "nauta",
              "contamana", "aucayacu", "aguaytia", "mazamari",
              "segunda_jerusalen", "soritor", "bellavista", "pichari",
              "lamas", "villa_rica", "oxapampa"]

imp = threading.Lock()


def log(msg):
    with imp:
        print(f"[{dt.datetime.now():%H:%M:%S}] {msg}", flush=True)


def espera_nas(maximo_min=90):
    t0 = time.time()
    avisado = False
    while time.time() - t0 < maximo_min * 60:
        if os.path.isdir(config.OUTPUT_DIR) and os.path.isdir(REPO):
            if avisado:
                log("NAS de vuelta")
            return True
        if not avisado:
            log("NAS caido, esperando...")
            avisado = True
        time.sleep(20)
    return False


def anios(c):
    b = os.path.join(config.OUTPUT_DIR, c)
    if not os.path.isdir(b):
        return 0
    try:
        return sum(1 for d in os.listdir(b) if len(d) == 4 and d.isdigit())
    except OSError:
        return -1


def completa(c):
    """Lista cuando tiene el ano final: es la senal de que recorrio la serie."""
    return os.path.isdir(os.path.join(config.OUTPUT_DIR, c, str(Y1)))


def trabaja(cola, reintentos):
    while True:
        try:
            c = cola.get_nowait()
        except queue.Empty:
            return
        for intento in range(1, reintentos + 1):
            if not espera_nas():
                log(f"{c}: el NAS no vuelve, lo dejo")
                break
            if completa(c):
                log(f"{c:18} ya esta completa")
                break
            antes = anios(c)
            log(f"{c:18} intento {intento}/{reintentos} · {antes} años en disco")
            ruta = os.path.join(LOCAL, f"{c}.log")
            with open(ruta, "a", encoding="utf-8") as fh:
                fh.write(f"\n===== {dt.datetime.now():%Y-%m-%d %H:%M:%S} "
                         f"{c} {Y0}-{Y1} (desde {antes} años) =====\n")
                fh.flush()
                r = subprocess.run(
                    [PY, "run_pilot_iquitos.py", "--ciudad", c,
                     "--years", str(Y0), str(Y1)],
                    cwd=REPO, stdout=fh, stderr=subprocess.STDOUT)
            desp = anios(c)
            if completa(c):
                log(f"{c:18} COMPLETA · {desp} años (rc={r.returncode})")
                break
            if desp == antes and r.returncode == 0:
                log(f"{c:18} rc=0 sin avanzar: caida del NAS a mitad")
            else:
                log(f"{c:18} parcial {desp} años (rc={r.returncode})")
            time.sleep(20)
        cola.task_done()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--pendientes", action="store_true",
                    help="las 16 aglomeraciones que faltan para cerrar C5")
    ap.add_argument("--trabajadores", type=int, default=3)
    ap.add_argument("--reintentos", type=int, default=6)
    a = ap.parse_args()
    ciudades = a.ciudades or (PENDIENTES if a.pendientes else None)
    if not ciudades:
        ap.error("hacen falta --ciudades o --pendientes")

    os.makedirs(LOCAL, exist_ok=True)
    falta = [c for c in ciudades if not completa(c)]
    log(f"lote de {len(ciudades)} ciudades, {len(falta)} por hacer, "
        f"{a.trabajadores} en paralelo")
    log(f"logs en {LOCAL}")
    if not falta:
        return 0

    cola = queue.Queue()
    for c in falta:
        cola.put(c)
    hilos = [threading.Thread(target=trabaja, args=(cola, a.reintentos),
                              daemon=True)
             for _ in range(max(1, a.trabajadores))]
    t0 = time.time()
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    hechas = [c for c in ciudades if completa(c)]
    log(f"fin · {len(hechas)}/{len(ciudades)} completas en "
        f"{(time.time()-t0)/3600:.1f} h")
    sin = [c for c in ciudades if not completa(c)]
    if sin:
        log(f"sin terminar: {', '.join(sin)}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
