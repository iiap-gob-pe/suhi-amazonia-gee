"""Post-proceso multi-ciudad: arma las DOS series de análisis (MapBiomas 1985-2025
homogénea + Dynamic World 2016-2025) y sus reportes históricos, por ciudad.

Requiere: FASE 1 base + histórico ya corridos (LST_landsat + mb_label + máscaras
fijas por año). Es LOCAL (no GEE) salvo lo ya descargado -> rápido; se puede correr
en paralelo a descargas.

Por ciudad:
  1. build_mapbiomas_series.py   -> resumen_anual_mapbiomas.csv (impermeable clase 24)
  2. rebuild_dw_series_local.py  -> resumen_anual_dw.csv (recomputa DW 2016+)
  3. analisis_historico.py (x2)  -> reporte_historico_[mapbiomas|dw].html + .md

Uso:
    python run_series_reportes.py                 # todas
    python run_series_reportes.py --ciudades pucallpa tarapoto
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys

import config
from run_todas_ciudades import TODAS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+", default=None)
    ap.add_argument("--skip", nargs="+", default=[])
    args = ap.parse_args()
    ciudades = [c for c in (args.ciudades or TODAS) if c not in args.skip]
    py = sys.executable
    logdir = os.path.join(config.OUTPUT_DIR, "_logs_series")
    os.makedirs(logdir, exist_ok=True)

    def run(cmd, log):
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(f"\n$ {' '.join(cmd)}\n"); fh.flush()
            return subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT).returncode

    resumen = []
    for i, c in enumerate(ciudades, 1):
        log = os.path.join(logdir, f"{c}.log")
        print(f"[{i}/{len(ciudades)}] {c}", flush=True)
        rc = []
        # primero la composicion temporal: las series anuales copian de ella
        # las columnas de fechas y meses (§7.5bis)
        rc.append(("escenas", run([py, "build_serie_anual_escenas.py",
                                   "--ciudades", c], log)))
        rc.append(("mb_series", run([py, "build_mapbiomas_series.py", "--ciudad", c], log)))
        # rebuild_dw_series_local, NO build_dw_series: este ultimo no recalcula,
        # solo filtraba los anos DW de la serie hibrida, y con la hibrida retirada
        # acabaria copiando valores obsoletos de resumen_anual.csv (que hoy es
        # salida de FASE 1) sobre la serie DW recien recomputada.
        rc.append(("dw_series", run([py, "rebuild_dw_series_local.py",
                                     "--ciudad", c], log)))
        # Los DOS reportes paralelos de §9.1: MapBiomas puro y DW puro. El
        # reporte hibrido (analisis_historico.py sin --suffix) se retiro.
        rc.append(("rep_mapbiomas", run(
            [py, "analisis_historico.py", "--ciudad", c,
             "--csv", "resumen_anual_mapbiomas.csv",
             "--json", "reporte_calidad_mapbiomas.json",
             "--suffix", "_mapbiomas", "--mask-suffix", "_mb", "--homogeneo"], log)))
        rc.append(("rep_dw", run(
            [py, "analisis_historico.py", "--ciudad", c,
             "--csv", "resumen_anual_dw.csv", "--json", "reporte_calidad_dw.json",
             "--suffix", "_dw", "--homogeneo"], log)))
        estado = ",".join(f"{n}:{'ok' if r == 0 else 'x'}" for n, r in rc)
        resumen.append((c, estado))
        print(f"    {estado}", flush=True)

    print("\n=== RESUMEN SERIES+REPORTES ===", flush=True)
    for c, e in resumen:
        print(f"  {c:20s} {e}", flush=True)


if __name__ == "__main__":
    main()
