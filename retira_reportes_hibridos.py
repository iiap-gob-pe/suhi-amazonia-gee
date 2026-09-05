# -*- coding: utf-8 -*-
"""Retira de las carpetas de salida los productos de la serie HIBRIDA.

MapBiomas y Dynamic World son dos analisis PARALELOS (METODOLOGIA §9.1) y no
deben unirse en una sola serie; la hibrida era un residuo que ademas metia un
salto de fuente de mascara en 2016 dentro de la misma curva.

NO borra: mueve a `_retirado_hibrido/` conservando la estructura, para que el
cambio sea reversible y quede constancia de que existio.

Se conservan `resumen_anual.csv` y `reporte_calidad.json` porque cumplen un
SEGUNDO papel que no es el de serie publicada: son la salida de FASE 1 y de ahi
salen el numero de escenas Landsat por ano, la elevacion mediana del AOI y los
metadatos de nubes que consumen config.city_elev_m, los reflag_* y las dos
series paralelas.

Uso: python retira_reportes_hibridos.py [--dry-run]
"""

from __future__ import annotations

import argparse
import functools
import json
import os
import shutil
import time

import config
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

DEST = os.path.join(config.OUTPUT_DIR, "_retirado_hibrido")
# Productos del reporte hibrido: son los que analisis_historico.py escribe SIN
# --suffix. Los de MapBiomas y DW llevan _mapbiomas / _dw y se quedan.
FICHEROS = ["reporte_historico.html", "reporte_historico.md",
            "interpretacion_historica.md"]
CARPETAS = ["reporte_historico"]
PDF_HIBRIDOS = ["reporte_historico.pdf"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    movidos, total = [], 0

    for city in TODAS:
        root = config.city_output_dir(city)
        for f in FICHEROS:
            src = os.path.join(root, f)
            if os.path.isfile(src):
                total += os.path.getsize(src)
                movidos.append(os.path.join(city, f))
                if not args.dry_run:
                    dst = os.path.join(DEST, city, f)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.move(src, dst)
        for f in PDF_HIBRIDOS:
            src = os.path.join(root, "pdf", f)
            if os.path.isfile(src):
                total += os.path.getsize(src)
                movidos.append(os.path.join(city, "pdf", f))
                if not args.dry_run:
                    dst = os.path.join(DEST, city, "pdf", f)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.move(src, dst)
        for d in CARPETAS:
            src = os.path.join(root, d)
            if os.path.isdir(src):
                n = sum(os.path.getsize(os.path.join(src, x))
                        for x in os.listdir(src)
                        if os.path.isfile(os.path.join(src, x)))
                total += n
                movidos.append(os.path.join(city, d) + os.sep)
                if not args.dry_run:
                    dst = os.path.join(DEST, city, d)
                    if os.path.isdir(dst):
                        shutil.rmtree(dst)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.move(src, dst)
        print(f"  [{city}] revisado")

    if not args.dry_run and movidos:
        os.makedirs(DEST, exist_ok=True)
        with open(os.path.join(DEST, "MANIFIESTO_retirado_hibrido.json"), "w",
                  encoding="utf-8") as fh:
            json.dump({
                "retirado": time.strftime("%Y-%m-%d %H:%M:%S"),
                "motivo": ("la serie hibrida unia MapBiomas (1985-2015) con Dynamic "
                           "World (2016+) en una sola curva; METODOLOGIA §9.1 exige "
                           "analisis PARALELOS y el salto de fuente en 2016 contamina "
                           "cualquier tendencia de expansion"),
                "conservado": ["resumen_anual.csv", "reporte_calidad.json",
                               "(salida de FASE 1: n de escenas, elevacion, "
                               "metadatos; no son una serie publicada)"],
                "series_vigentes": ["resumen_anual_mapbiomas.csv (largo plazo)",
                                    "resumen_anual_dw.csv (detalle fino 2016-2025)"],
                "n_elementos": len(movidos), "bytes": total,
                "elementos": sorted(movidos),
            }, fh, ensure_ascii=False, indent=2)

    print(f"\n{len(movidos)} elementos ({total/1e6:.1f} MB) "
          f"{'se moverian a' if args.dry_run else 'movidos a'} {DEST}")
    for m in sorted(movidos)[:12]:
        print("   " + m)
    if len(movidos) > 12:
        print(f"   ... y {len(movidos)-12} mas")


if __name__ == "__main__":
    main()
