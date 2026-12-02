# -*- coding: utf-8 -*-
"""Corre el pipeline de una ciudad y sobrevive a las caidas del NAS.

La unidad X: se desmonta cada cierto tiempo y mata el proceso con rc=120. El
pipeline ya es reanudable —reutiliza los anos y mascaras que encuentra
hechos— pero el orquestador no reintenta, asi que una caida cuesta la corrida
entera. Esto lo arregla:

  - espera a que la unidad vuelva antes de empezar y entre reintentos,
  - reintenta hasta --reintentos veces,
  - escribe su propio log en disco LOCAL, para que el log no desaparezca
    justo cuando hace falta para saber que paso.

Uso:
  python run_ciudad_reanudable.py --ciudad requena [--reintentos 8]
"""
import argparse
import datetime as dt
import os
import subprocess
import sys
import time

import config

LOCAL = os.path.join(os.environ.get("TEMP", "."), "suhi_logs")


def hay_nas(ruta, espera=30, maximo=40):
    """Espera a que vuelva la unidad. Devuelve False si no vuelve."""
    for i in range(maximo):
        if os.path.isdir(ruta):
            return True
        if i == 0:
            print(f"[{dt.datetime.now():%H:%M:%S}] NAS caido, esperando...",
                  flush=True)
        time.sleep(espera)
    return False


def anios_hechos(ciudad):
    base = os.path.join(config.OUTPUT_DIR, ciudad)
    if not os.path.isdir(base):
        return 0
    return sum(1 for d in os.listdir(base)
               if len(d) == 4 and d.isdigit())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", required=True)
    ap.add_argument("--y0", type=int, default=1985)
    ap.add_argument("--y1", type=int, default=2025)
    ap.add_argument("--reintentos", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(LOCAL, exist_ok=True)
    log = os.path.join(LOCAL, f"{a.ciudad}.log")

    for intento in range(1, a.reintentos + 1):
        if not hay_nas(config.OUTPUT_DIR):
            print(f"[{a.ciudad}] el NAS no vuelve; abandono", flush=True)
            return 2
        hechos = anios_hechos(a.ciudad)
        print(f"[{dt.datetime.now():%H:%M:%S}] [{a.ciudad}] intento "
              f"{intento}/{a.reintentos} · {hechos} años ya en disco",
              flush=True)
        cmd = [sys.executable, "run_pilot_iquitos.py", "--ciudad", a.ciudad,
               "--years", str(a.y0), str(a.y1)]
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(f"\n===== intento {intento} "
                     f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} =====\n")
            fh.flush()
            r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT)
        if r.returncode == 0:
            print(f"[{dt.datetime.now():%H:%M:%S}] [{a.ciudad}] OK con "
                  f"{anios_hechos(a.ciudad)} años", flush=True)
            return 0
        print(f"[{dt.datetime.now():%H:%M:%S}] [{a.ciudad}] rc={r.returncode}"
              f" · {anios_hechos(a.ciudad)} años hechos · reintento",
              flush=True)
        time.sleep(20)
    print(f"[{a.ciudad}] agotados los reintentos", flush=True)
    return 1


if __name__ == "__main__":
    sys.exit(main())
