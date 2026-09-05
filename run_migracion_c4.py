# -*- coding: utf-8 -*-
"""Orquesta la migracion completa de MapBiomas C3 -> C4, en el orden que exige
la cadena de dependencias de METODOLOGIA §9.4. Cada eslabon lee del anterior.

  0. (previo, aparte) backup_pre_c4.py  -- estado C3 archivado con manifiesto
  1. fix_impermeable_dw.py --todas --solo-mascaras
     Restaura `mask_impermeable_<ano>.tif` DIURNO de Dynamic World (10 m) en
     2016-2025. Hacia falta porque la serie MapBiomas venia escribiendo su
     impermeable de 30 m sobre ese mismo nombre (§9.4); sin esto, la serie "DW"
     se recomputaria otra vez sobre mascaras MapBiomas.
  2. rebuild_mapbiomas_c4.py --todas
     Re-descarga mb_label_<ano> 1985-2025 desde el asset C4 y regenera
     mask_urbano_t_<ano> en los anos historicos (<2016).
  3. cierre_reproceso.py
     serie MapBiomas -> serie DW -> hibrida ensamblada -> reportes historicos ->
     sintesis multi-ciudad.
  4. regen_pdfs_ciudades.py            PDF por ciudad desde el HTML vigente
  5. fig_ppt_suhi_eventos.py           figura de la serie con eventos y meteo
  6. update_ppt_2laminas.py            PPT de 3 laminas (necesita python-pptx:
     va con el interprete de Anaconda base, no con el del entorno GEE)

Uso:
    python run_migracion_c4.py                 # todo
    python run_migracion_c4.py --desde 3       # reanudar desde un paso
    python run_migracion_c4.py --hasta 3       # parar antes del PPT
"""

from __future__ import annotations

import argparse
import functools
import os
import shutil
import subprocess
import sys
import tempfile
import time

import config

print = functools.partial(print, flush=True)

# Interprete con python-pptx (Anaconda base); el del entorno GEE no lo tiene.
# Va por RUTA ABSOLUTA a proposito: invocarlo como "python" lo resuelve bien por
# PATH, pero el hijo hereda PYTHONHOME/PYTHONPATH del entorno conda que lanza la
# cadena y acaba cargando el site-packages de islas2026_gee, donde no esta pptx
# (sintoma: ModuleNotFoundError: No module named 'pptx' pese a estar instalado).
PY_PPTX = r"C:\ProgramData\Anaconda3\python.exe"


def _env_limpio():
    """Entorno sin las variables que atan el hijo al interprete de conda."""
    env = os.environ.copy()
    for k in ("PYTHONHOME", "PYTHONPATH", "CONDA_PREFIX", "CONDA_DEFAULT_ENV"):
        env.pop(k, None)
    return env

# Reintentos por paso. TODOS los pasos son reanudables o idempotentes, asi que
# repetir uno es seguro y barato (salta lo ya hecho). Hace falta porque la sesion
# SMB de la unidad de red se cae cada ~50 min: no es un error del calculo, pero
# tumbaba la cadena entera y obligaba a relanzar a mano.
REINTENTOS = 6
ESPERA_REINTENTO_S = 60

PASOS = [
    # --saltar-hechas hace el paso reanudable: si una caida de red corta la
    # cadena, se relanza y no repite las ciudades ya pasadas a 10 m.
    (1, "impermeable DW restaurado", [sys.executable, "fix_impermeable_dw.py",
                                      "--todas", "--solo-mascaras",
                                      "--saltar-hechas"], 14400),
    (2, "etiquetas MapBiomas C4", [sys.executable, "rebuild_mapbiomas_c4.py",
                                   "--todas"], 21600),
    (3, "cierre de reproceso", [sys.executable, "cierre_reproceso.py"], 36000),
    (4, "PDF por ciudad", [sys.executable, "regen_pdfs_ciudades.py"], 7200),
    (5, "figura SUHI + eventos", [sys.executable, "fig_ppt_suhi_eventos.py"], 1800),
    (6, "PPT 3 laminas", [PY_PPTX, "update_ppt_2laminas.py"], 1800),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", type=int, default=1)
    ap.add_argument("--hasta", type=int, default=6)
    args = ap.parse_args()

    # Los logs se escriben en disco LOCAL, no en la unidad de red: si la sesion
    # SMB se cae, escribir el log falla y Python muere al vaciar stdout (rc=120)
    # aunque el calculo fuera bien. Al final se copian al directorio de datos.
    logdir = os.path.join(tempfile.gettempdir(), "logs_migracion_c4")
    os.makedirs(logdir, exist_ok=True)
    logdir_final = os.path.join(config.OUTPUT_DIR, "_logs_migracion_c4")
    t0 = time.time()
    estado = []
    for n, etiqueta, cmd, timeout in PASOS:
        if not (args.desde <= n <= args.hasta):
            continue
        log = os.path.join(logdir, f"{n}_{etiqueta.replace(' ', '_')}.log")
        print(f"\n=== PASO {n}. {etiqueta} ===")
        print(f"    $ {' '.join(cmd)}")
        ok, rc = False, None
        for intento in range(1, REINTENTOS + 1):
            t = time.time()
            # -u: sin buffer, para que el log refleje el avance real y no se
            # pierdan las ultimas lineas si el proceso cae.
            cmd_u = ([cmd[0], "-u"] + cmd[1:]) if cmd[0].endswith("python.exe") else cmd
            with open(log, "a", encoding="utf-8") as fh:
                fh.write(f"\n$ (intento {intento}) {' '.join(cmd_u)}\n")
                fh.flush()
                try:
                    rc = subprocess.run(cmd_u, stdout=fh, stderr=subprocess.STDOUT,
                                        timeout=timeout,
                                        env=_env_limpio() if cmd[0] == PY_PPTX
                                        else None).returncode
                except subprocess.TimeoutExpired:
                    rc = -1
                    fh.write("\n*** TIMEOUT ***\n")
            ok = rc == 0
            dur = time.time() - t
            print(f"    intento {intento}: {'OK' if ok else f'FALLO (rc={rc})'} "
                  f"en {dur/60:.1f} min")
            if ok:
                break
            # Los reintentos existen para las caidas de red, que ocurren tras
            # minutos de trabajo. Un fallo inmediato es determinista (import que
            # falta, argumento malo) y repetirlo seis veces solo pierde tiempo.
            if dur < 20:
                print("    fallo inmediato: es determinista, no se reintenta")
                break
            if intento < REINTENTOS:
                print(f"    reintentando en {ESPERA_REINTENTO_S}s "
                      f"(el paso es reanudable: saltara lo ya hecho)")
                time.sleep(ESPERA_REINTENTO_S)
        print(f"    -> {log}")
        estado.append((n, etiqueta, ok))
        if not ok:
            print(f"    la cadena se detiene tras {REINTENTOS} intentos: "
                  f"cada eslabon lee del anterior")
            break

    try:
        os.makedirs(logdir_final, exist_ok=True)
        for f in os.listdir(logdir):
            shutil.copy2(os.path.join(logdir, f), os.path.join(logdir_final, f))
    except OSError as e:
        print(f"  (no se pudieron copiar los logs a {logdir_final}: {e})")

    print(f"\n=== RESUMEN ({(time.time()-t0)/60:.0f} min) ===")
    for n, etiqueta, ok in estado:
        print(f"  {n}. {etiqueta:28s} {'OK' if ok else 'FALLO'}")


if __name__ == "__main__":
    main()
