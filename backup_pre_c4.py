# -*- coding: utf-8 -*-
"""Copia de seguridad de TODO lo que el paso a MapBiomas Coleccion 4 sobreescribe.

El cambio C3 -> C4 no toca solo el reporte MapBiomas: la serie principal
(<ciudad>/resumen_anual.csv) usa mascara MapBiomas para 1985-2015, asi que el
rebuild mueve tambien el hibrido, las tendencias, las tablas multiciudad, la
figura del PPT y los PDF. Antes de tocar nada se archiva el estado C3.

Se copia SOLO lo derivado de la mascara (no la LST ni los indices, que no
cambian): etiquetas MapBiomas, mascaras urbanas/impermeables, series anuales,
reportes de calidad, reportes historicos, tablas multiciudad y el PPT.

Destino: <DATA>/_backup_pre_c4/  (misma estructura relativa)
Manifiesto: <DATA>/_backup_pre_c4/MANIFIESTO_backup_pre_c4.json

Uso:  python backup_pre_c4.py [--dry-run]
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import shutil
import time

import config
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

DEST = os.path.join(config.OUTPUT_DIR, "_backup_pre_c4")

# Ficheros por ciudad (raiz de la ciudad)
CITY_FILES = [
    "resumen_anual.csv", "resumen_anual_mapbiomas.csv", "resumen_anual_dw.csv",
    "reporte_calidad.json", "reporte_calidad_mapbiomas.json",
    "reporte_calidad_dw.json",
    "mask_urbano_max.tif", "mask_bosque_ref_fijo.tif",
]
# Plantillas por ano (dentro de <ciudad>/<anio>/)
YEAR_FILES = [
    "mb_label_{y}.tif", "mask_urbano_t_{y}.tif", "mask_urbano_t_mb_{y}.tif",
    "mask_impermeable_{y}.tif",
]
# Carpetas de reporte por ciudad (solo html/md/png/csv/json)
REPORT_DIRS = ["reporte_historico", "reporte_historico_mapbiomas",
               "reporte_historico_dw"]
REPORT_EXT = {".html", ".md", ".png", ".csv", ".json"}

# Ficheros de la raiz de datos que dependen de la serie
ROOT_FILES = [
    "resumen_SUHI_multiciudad.csv", "resumen_SUHI_multiciudad_v2.csv",
    "tabla_maestra_paper.csv", "tabla_suplementaria.csv", "tabla_suplementaria.md",
    "resumen_daynight_multiciudad.csv", "resumen_daynight_multiciudad.md",
    "efecto_correccion_numerador.csv", "drivers_stats.json",
    "meteo_suhi_diagnostico.csv", "meteo_anual_multiciudad.csv",
    "reporte_ppt_2laminas_pucallpa_tarapoto_iquitos.pptx",
]

ANIOS = range(1985, 2026)


def _sha1(fp: str, chunk: int = 1 << 20) -> str:
    h = hashlib.sha1()
    with open(fp, "rb") as fh:
        for b in iter(lambda: fh.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def _copia(src: str, rel: str, manifiesto: list, dry: bool) -> int:
    """Copia src -> DEST/rel. Devuelve bytes copiados (0 si no existe)."""
    if not os.path.isfile(src):
        return 0
    dst = os.path.join(DEST, rel)
    n = os.path.getsize(src)
    if not dry:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    manifiesto.append({"rel": rel.replace("\\", "/"), "bytes": n,
                       "sha1": _sha1(src) if not dry else None})
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    manifiesto, total = [], 0

    for i, city in enumerate(TODAS, 1):
        root = config.city_output_dir(city)
        n_city = 0
        for f in CITY_FILES:
            n_city += _copia(os.path.join(root, f), os.path.join(city, f),
                             manifiesto, args.dry_run)
        for y in ANIOS:
            ydir = os.path.join(root, str(y))
            if not os.path.isdir(ydir):
                continue
            for plantilla in YEAR_FILES:
                f = plantilla.format(y=y)
                n_city += _copia(os.path.join(ydir, f),
                                 os.path.join(city, str(y), f),
                                 manifiesto, args.dry_run)
        for d in REPORT_DIRS:
            ddir = os.path.join(root, d)
            if not os.path.isdir(ddir):
                continue
            for f in sorted(os.listdir(ddir)):
                if os.path.splitext(f)[1].lower() in REPORT_EXT:
                    n_city += _copia(os.path.join(ddir, f),
                                     os.path.join(city, d, f),
                                     manifiesto, args.dry_run)
        total += n_city
        print(f"[{i:2d}/15] {city:18s} {n_city/1e6:8.1f} MB")

    for f in ROOT_FILES:
        total += _copia(os.path.join(config.OUTPUT_DIR, f), f, manifiesto,
                        args.dry_run)

    meta = {
        "creado": time.strftime("%Y-%m-%d %H:%M:%S"),
        "motivo": "estado previo al paso de MapBiomas Peru C3 a C4",
        "coleccion_origen": config.COL_MAPBIOMAS,
        "mapbiomas_year_end_origen": getattr(config, "MAPBIOMAS_YEAR_END", None),
        "n_ficheros": len(manifiesto),
        "bytes_totales": total,
        "ficheros": manifiesto,
    }
    if not args.dry_run:
        os.makedirs(DEST, exist_ok=True)
        with open(os.path.join(DEST, "MANIFIESTO_backup_pre_c4.json"), "w",
                  encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(manifiesto)} ficheros, {total/1e6:.0f} MB -> {DEST}"
          f"  ({(time.time()-t0)/60:.1f} min){' [DRY RUN]' if args.dry_run else ''}")


if __name__ == "__main__":
    main()
