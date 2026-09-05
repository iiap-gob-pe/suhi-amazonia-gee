"""Orquestador multi-ciudad — FASE 2: LST FINO para todas las ciudades.

Por ciudad (secuencial, evita 429; reanudable):
  DÍA   : E7/E4 (AlphaEarth+S2, 10 m) -> SUHI fino + export (GEE).
  NOCHE : ECOSTRESS (70 m, 2018+) y ASTER (90 m, 2000+) -> descarga LP DAAC +
          producto climatológico robusto (anomalía + cobertura urbana + máscara nube).

Requiere: FASE 1 hecha (máscaras urbano/bosque) y credenciales Earthdata para la
noche (EARTHDATA_USERNAME/PASSWORD; ver run_ecostress_lpdaac.py).

Uso:
    python run_todas_ciudades_fino.py --dia --years 2020 2024          # solo día fino
    python run_todas_ciudades_fino.py --noche --sensores ecostress aster
    python run_todas_ciudades_fino.py --dia --noche                    # todo
    python run_todas_ciudades_fino.py --ciudades pucallpa tarapoto
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

import config
from run_todas_ciudades import TODAS


def _run(cmd, log):
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(f"\n$ {' '.join(cmd)}\n"); fh.flush()
        return subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT).returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+", default=None)
    ap.add_argument("--skip", nargs="+", default=[])
    ap.add_argument("--dia", action="store_true", help="LST fina diurna (E7/E4 export)")
    ap.add_argument("--dia-day-only", action="store_true",
                    help="en el dia, exportar SOLO la banda diurna E7 (omite el "
                         "downscaling nocturno E7, redundante con ECOSTRESS/ASTER)")
    ap.add_argument("--noche", action="store_true", help="LST fina nocturna (ECOSTRESS/ASTER)")
    ap.add_argument("--years", nargs="+", type=int, default=[2020],
                    help="años para el día fino (E7); la noche es climatológica")
    ap.add_argument("--sensores", nargs="+", default=["ecostress", "aster"],
                    choices=["ecostress", "aster"])
    ap.add_argument("--start", default="2000-01-01"); ap.add_argument("--end", default="2025-12-31")
    args = ap.parse_args()
    if not (args.dia or args.noche):
        args.dia = args.noche = True

    ciudades = [c for c in (args.ciudades or TODAS) if c not in args.skip]
    logdir = os.path.join(config.OUTPUT_DIR, "_logs_multiciudad_fino")
    os.makedirs(logdir, exist_ok=True)
    py = sys.executable
    print(f"FASE 2 LST fino — {len(ciudades)} ciudades. día={args.dia} noche={args.noche} "
          f"sensores={args.sensores}", flush=True)

    resumen = []
    for i, ciudad in enumerate(ciudades, 1):
        t0 = time.time(); log = os.path.join(logdir, f"{ciudad}.log")
        print(f"\n[{i}/{len(ciudades)}] === {ciudad} ===", flush=True)
        pasos = []
        if args.dia:
            for y in args.years:
                cmd = [py, "run_e7_export.py", "--city", ciudad, "--year", str(y)]
                if args.dia_day_only:
                    cmd.append("--day-only")
                rc = _run(cmd, log)
                pasos.append(("E7-dia-%d" % y, rc))
        if args.noche:
            if "ecostress" in args.sensores:
                _run([py, "run_ecostress_lpdaac.py", "--city", ciudad, "--start", args.start,
                      "--end", args.end, "--night", "--hour-window", "22", "5"], log)
                rc = _run([py, "run_ecostress_producto_noche.py", "--city", ciudad,
                           "--mode", "anomaly", "--hour-window", "22", "5",
                           "--min-urban-cov", "0.6"], log)
                pasos.append(("ECOSTRESS", rc))
            if "aster" in args.sensores:
                _run([py, "run_aster_lpdaac.py", "--city", ciudad, "--start", args.start,
                      "--end", args.end, "--night", "--bands", "SKT", "SKT_QA_DataPlane"], log)
                rc = _run([py, "run_aster_producto_noche.py", "--city", ciudad,
                           "--min-urban-cov", "0.4"], log)
                pasos.append(("ASTER", rc))
        dt = (time.time() - t0) / 60
        estado = ",".join(f"{n}:{'ok' if rc == 0 else 'x'}" for n, rc in pasos)
        resumen.append((ciudad, estado, round(dt, 1)))
        print(f"    {estado}  ({dt:.1f} min)", flush=True)

    print("\n=== RESUMEN FASE 2 ===", flush=True)
    for c, e, m in resumen:
        print(f"  {c:20s} {e:40s} {m:>6} min", flush=True)


if __name__ == "__main__":
    main()
