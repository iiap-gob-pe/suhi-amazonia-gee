"""Orquestador multi-ciudad — FASE 1: LST base (Landsat 30 m + MODIS 1 km) + máscaras
+ SUHI + UTFVI para TODAS las ciudades con AOI. Corre `run_pilot_iquitos.py` por ciudad
en SECUENCIA (evita 429 de GEE), con log por ciudad y robusto a fallos (si una falla,
sigue con las demás). Reanudable: el pipeline reutiliza máscaras/años ya hechos.

Uso:
    python run_todas_ciudades.py --y0 2016 --y1 2025            # periodo DW (default)
    python run_todas_ciudades.py --y0 1985 --y1 2025           # incluye histórico
    python run_todas_ciudades.py --ciudades pucallpa tarapoto  # subconjunto
    python run_todas_ciudades.py --skip iquitos
    python run_todas_ciudades.py --incluir-excluidas               # + las 4 fuera del estudio
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

import config

# El universo se lee de DISCO: las ciudades con AOI fijo delimitado, menos las
# cuatro excluidas del estudio. Antes era una lista de quince cableada a mano,
# heredada de cuando el estudio tenia quince ciudades y tres de ellas no eran
# amazonicas; cualquier `--todas` que la leyera procesaba Jaen, Bagua Grande y
# Chachapoyas -que estan fuera de todo- y se saltaba las diecinueve ciudades
# incorporadas despues. Ver `config.ciudades_con_aoi`, que explica por que aqui
# el criterio es tener AOI y no tener serie.
TODAS = config.ciudades_con_aoi()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--y0", type=int, default=config.YEAR_START)
    ap.add_argument("--y1", type=int, default=config.YEAR_END)
    ap.add_argument("--ciudades", nargs="+", default=None, help="subconjunto (default: todas)")
    ap.add_argument("--skip", nargs="+", default=[], help="ciudades a omitir")
    ap.add_argument("--extra", nargs="*", default=[], help="args extra para el pipeline")
    ap.add_argument("--incluir-excluidas", action="store_true",
                    help="procesa tambien las tres no amazonicas y quillabamba")
    args = ap.parse_args()

    universo = (config.ciudades_con_aoi(solo_amazonicas=False, con_soporte=False)
                if args.incluir_excluidas else TODAS)
    ciudades = [c for c in (args.ciudades or universo) if c not in args.skip]
    logdir = os.path.join(config.OUTPUT_DIR, "_logs_multiciudad")
    os.makedirs(logdir, exist_ok=True)
    print(f"FASE 1 LST base — {len(ciudades)} ciudades, años {args.y0}-{args.y1}", flush=True)
    print(f"ciudades: {', '.join(ciudades)}", flush=True)

    resumen = []
    for i, ciudad in enumerate(ciudades, 1):
        t0 = time.time()
        log = os.path.join(logdir, f"{ciudad}.log")
        print(f"\n[{i}/{len(ciudades)}] === {ciudad} === (log: {log})", flush=True)
        cmd = [sys.executable, "run_pilot_iquitos.py", "--ciudad", ciudad,
               "--years", str(args.y0), str(args.y1)] + args.extra
        with open(log, "w", encoding="utf-8") as fh:
            r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT)
        dt = (time.time() - t0) / 60
        estado = "OK" if r.returncode == 0 else f"FALLO(rc={r.returncode})"
        resumen.append((ciudad, estado, round(dt, 1)))
        print(f"    {estado} en {dt:.1f} min", flush=True)

    print("\n=== RESUMEN FASE 1 ===", flush=True)
    for c, e, m in resumen:
        print(f"  {c:20s} {e:14s} {m:>6} min", flush=True)
    ok = sum(1 for _, e, _ in resumen if e == "OK")
    print(f"\n{ok}/{len(resumen)} ciudades OK. Logs en {logdir}", flush=True)


if __name__ == "__main__":
    main()
