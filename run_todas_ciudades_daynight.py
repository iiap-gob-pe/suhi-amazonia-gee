"""Orquestador multi-ciudad — SUHI DÍA/NOCHE MULTISENSOR + TRAZABILIDAD.

Cierra lo que la metodología exige para las 15 ciudades y solo existía en Iquitos:

  1. Serie MODIS SUHI+UTFVI día/noche 2000-2025   (§10.1)  -> modis_suhi_utfvi_series.csv
  2. Serie VIIRS SUHI día/noche 2012-2025         (§10.2)  -> viirs_suhi_series.csv
  3. Inventario de escenas MODIS (trazabilidad)   (§7.6)   -> modis_scene_inventory.csv

Secuencial por ciudad (evita 429 de GEE) y REANUDABLE: si el CSV de salida ya
existe, ese paso se omite salvo --force.

Uso:
    python run_todas_ciudades_daynight.py                      # todo lo que falte
    python run_todas_ciudades_daynight.py --pasos modis viirs
    python run_todas_ciudades_daynight.py --ciudades pucallpa tarapoto --force
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

import config
from run_todas_ciudades import TODAS

# paso -> (script, archivo testigo en <ciudad>/lst_fina/, args extra)
PASOS = {
    "modis": ("run_modis_suhi_utfvi_series.py", "modis_suhi_utfvi_series.csv",
              ["--y0", "2000", "--y1", str(config.YEAR_END)]),
    "viirs": ("run_viirs_series.py", "viirs_suhi_series.csv",
              ["--y0", "2012", "--y1", str(config.YEAR_END)]),
    "inventario": ("run_modis_inventory.py", "modis_scene_inventory.csv",
                   ["--y0", "2000", "--y1", str(config.YEAR_END)]),
}


def _done(city: str, testigo: str) -> bool:
    """Un CSV con solo cabecera NO cuenta como hecho (todos los años fallaron).

    Excepcion: si el JSON hermano declara la ciudad `no_resoluble_1km`, el paso SI
    esta resuelto — el resultado es esa declaracion, no una serie.
    """
    fp = os.path.join(config.city_output_dir(city), "lst_fina", testigo)
    jp = os.path.splitext(fp)[0] + ".json"
    if os.path.isfile(jp):
        try:
            import json
            with open(jp, encoding="utf-8") as fh:
                if json.load(fh).get("estado") == "no_resoluble_1km":
                    return True
        except Exception:
            pass
    if not os.path.isfile(fp):
        return False
    with open(fp, encoding="utf-8") as fh:
        return sum(1 for _ in fh) > 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+", default=None)
    ap.add_argument("--skip", nargs="+", default=[])
    ap.add_argument("--pasos", nargs="+", default=list(PASOS), choices=list(PASOS))
    ap.add_argument("--force", action="store_true", help="rehacer aunque exista salida")
    args = ap.parse_args()

    ciudades = [c for c in (args.ciudades or TODAS) if c not in args.skip]
    logdir = os.path.join(config.OUTPUT_DIR, "_logs_multiciudad_daynight")
    os.makedirs(logdir, exist_ok=True)
    py = sys.executable
    t_ini = time.time()
    print(f"SUHI dia/noche multisensor — {len(ciudades)} ciudades, pasos={args.pasos}",
          flush=True)

    fallos = []
    for i, city in enumerate(ciudades, 1):
        log = os.path.join(logdir, f"{city}.log")
        print(f"\n[{i}/{len(ciudades)}] {city}", flush=True)
        for paso in args.pasos:
            script, testigo, extra = PASOS[paso]
            if _done(city, testigo) and not args.force:
                print(f"   {paso:11s} ya existe, omitido", flush=True)
                continue
            t0 = time.time()
            cmd = [py, script, "--city", city] + extra
            with open(log, "a", encoding="utf-8") as fh:
                fh.write(f"\n$ {' '.join(cmd)}\n")
                fh.flush()
                rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT).returncode
            dt = (time.time() - t0) / 60
            estado = "OK" if rc == 0 and _done(city, testigo) else f"FALLO(rc={rc})"
            if estado != "OK":
                fallos.append((city, paso))
            print(f"   {paso:11s} {estado} ({dt:.1f} min)", flush=True)

    print(f"\nTERMINADO en {(time.time()-t_ini)/60:.1f} min. "
          f"fallos={fallos if fallos else 'ninguno'}", flush=True)


if __name__ == "__main__":
    main()
