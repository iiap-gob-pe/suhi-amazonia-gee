# -*- coding: utf-8 -*-
"""Rebaja las etiquetas MapBiomas de la COLECCION 4 y rehace lo que depende de ellas.

Que hace, por ciudad y ano 1985-2025:
  1. re-descarga `mb_label_<ano>.tif` desde el asset C4 (config.COL_MAPBIOMAS),
     con la MISMA AOI, escala (30 m) y CRS que uso la FASE 1, asi que la rejilla
     coincide pixel a pixel con la C3 que sustituye y con la LST ya en disco;
  2. en los anos HISTORICOS (<= 2015, sin Dynamic World) regenera
     `mask_urbano_t_<ano>.tif` = clase 24 + la misma limpieza morfologica local
     (postproc.clean_urban_file) que aplica el pipeline;
  3. borra los derivados de la C3 que quedarian obsoletos
     (`mask_urbano_t_mb_<ano>.tif`, `mask_impermeable_mb_<ano>.tif`).

NO recalcula series: eso lo hace despues `cierre_reproceso.py`, que ya encadena
serie MapBiomas -> serie DW -> hibrida -> reportes -> tablas multiciudad.

Deja el rastro para poder replicar y auditar el cambio:
  mapbiomas_c3_a_c4_por_anio.csv   area urbana C3 vs C4 y clases por ciudad-ano
  mapbiomas_c3_a_c4_FUENTES.json   asset, escala, cobertura temporal y cita

FUENTE: MapBiomas Peru, Coleccion 4 de mapas anuales de cobertura y uso del suelo
(1985-2025), 30 m, Landsat. Asset publico en Earth Engine
projects/mapbiomas-public/assets/peru/collection4/mapbiomas_peru_collection4_coverage_v1
Cita: MapBiomas Peru - Coleccion 4 de la Serie Anual de Mapas de Cobertura y Uso
del Suelo del Peru, consultada el 2026-09-04 a traves de https://peru.mapbiomas.org

Uso:
    python rebuild_mapbiomas_c4.py --todas
    python rebuild_mapbiomas_c4.py --ciudades iquitos jaen --workers 1
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import rasterio

import config
from run_todas_ciudades import TODAS
from suhi_gee import gee_common as gc
from suhi_gee import mapbiomas as MB
from suhi_gee import postproc as PP

print = functools.partial(print, flush=True)

DW_DESDE = 2016          # desde aqui la mascara urbana anual es Dynamic World
OBSOLETOS = ["mask_urbano_t_mb_{y}.tif", "mask_impermeable_mb_{y}.tif"]
_lock = threading.Lock()


def _stats(fp: str) -> dict:
    """Area de la clase urbana y clases presentes en un label MapBiomas."""
    if not os.path.isfile(fp):
        return {}
    with rasterio.open(fp) as ds:
        a = ds.read(1)
        px_ha = abs(ds.transform.a * ds.transform.e) / 1e4
    val = a[a > 0]
    return {
        "urbano_ha": round(float((a == config.MB_URBAN_CLASS).sum()) * px_ha, 1),
        "clases": ";".join(str(int(k)) for k in sorted(np.unique(val).tolist())),
    }


def _area_mask_ha(fp: str) -> float | None:
    if not os.path.isfile(fp):
        return None
    with rasterio.open(fp) as ds:
        a = ds.read(1)
        px_ha = abs(ds.transform.a * ds.transform.e) / 1e4
    return round(float((a == 1).sum()) * px_ha, 1)


def _checkpoint_path() -> str:
    """Registro incremental ciudad-anio, en disco LOCAL.

    Vive fuera de la unidad de red a proposito: la sesion SMB se cae cada ~50 min
    y el punto de control es justo lo que no puede perderse cuando eso pasa. Con
    el, relanzar el paso reanuda donde iba en vez de repetir 615 descargas.
    """
    return os.path.join(tempfile.gettempdir(), "rebuild_mapbiomas_c4_hechos.csv")


def _hechos() -> set:
    fp = _checkpoint_path()
    if not os.path.isfile(fp):
        return set()
    with open(fp, encoding="utf-8") as fh:
        return {(r["ciudad"], int(r["anio"])) for r in csv.DictReader(fh)
                if r.get("anio")}


def _anota(fila: dict) -> None:
    fp = _checkpoint_path()
    nuevo = not os.path.isfile(fp)
    with _lock:
        with open(fp, "a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(fila))
            if nuevo:
                w.writeheader()
            w.writerow(fila)


def procesa_ciudad(city: str, y0: int, y1: int, hechos: set = frozenset()) -> list:
    aoi = gc.load_aoi(city)
    root = config.city_output_dir(city)
    filas = []
    for year in range(y0, y1 + 1):
        if (city, year) in hechos:
            continue
        ydir = os.path.join(root, str(year))
        if not os.path.isdir(ydir):
            continue
        lab = os.path.join(ydir, f"mb_label_{year}.tif")
        lst = os.path.join(ydir, f"LST_landsat_{year}.tif")
        # Se rehace el label si ya existia (venia de la C3) o si el ano tiene LST
        # (caso 2025: la C3 no llegaba y por eso no habia label).
        if not (os.path.isfile(lab) or os.path.isfile(lst)):
            continue
        antes = _stats(lab)
        urb_fp = os.path.join(ydir, f"mask_urbano_t_{year}.tif")
        urb_antes = _area_mask_ha(urb_fp) if year < DW_DESDE else None

        gc.download_image(MB.mb_label(aoi, year), aoi, config.SCALE_MAPBIOMAS,
                          lab, as_byte=True)
        despues = _stats(lab)

        urb_despues = None
        if year < DW_DESDE:
            # mismo camino que run_pilot_iquitos.py para los anos historicos
            gc.download_image(MB.urbano_t_mask(aoi, year).unmask(0).rename("urbano_t"),
                              aoi, config.SCALE_MAPBIOMAS, urb_fp, as_byte=True)
            PP.clean_urban_file(urb_fp, scale_m=config.SCALE_MAPBIOMAS)
            urb_despues = _area_mask_ha(urb_fp)

        for plantilla in OBSOLETOS:
            fp = os.path.join(ydir, plantilla.format(y=year))
            if os.path.isfile(fp):
                os.remove(fp)

        d = None
        if antes.get("urbano_ha") and despues.get("urbano_ha") is not None:
            d = round(100 * (despues["urbano_ha"] - antes["urbano_ha"])
                      / antes["urbano_ha"], 2)
        fila = {
            "ciudad": city, "anio": year,
            "label_c3_urbano_ha": antes.get("urbano_ha"),
            "label_c4_urbano_ha": despues.get("urbano_ha"),
            "dif_urbano_pct": d,
            "clases_c3": antes.get("clases"), "clases_c4": despues.get("clases"),
            "urbano_t_c3_ha": urb_antes, "urbano_t_c4_ha": urb_despues,
        }
        filas.append(fila)
        _anota(fila)
        with _lock:
            print(f"  {city:17s} {year}  urbano {antes.get('urbano_ha')} -> "
                  f"{despues.get('urbano_ha')} ha"
                  + (f"  ({d:+.1f} %)" if d is not None else "  (nuevo)")
                  + (f" | urbano_t {urb_antes} -> {urb_despues} ha"
                     if year < DW_DESDE else ""))
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--y0", type=int, default=config.MAPBIOMAS_YEAR_START)
    ap.add_argument("--y1", type=int, default=config.MAPBIOMAS_YEAR_END)
    ap.add_argument("--workers", type=int, default=3,
                    help="ciudades en paralelo (subir da 429 en getDownloadURL)")
    ap.add_argument("--desde-cero", action="store_true",
                    help="ignora el punto de control y rehace todo")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")
    if "collection4" not in config.COL_MAPBIOMAS:
        raise SystemExit(f"config.COL_MAPBIOMAS no apunta a la C4: {config.COL_MAPBIOMAS}")

    gc.init_ee()
    t0 = time.time()
    hechos = set() if args.desde_cero else _hechos()
    if hechos:
        print(f"reanudando: {len(hechos)} ciudad-anio ya hechos "
              f"({_checkpoint_path()})")
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futs = {ex.submit(procesa_ciudad, c, args.y0, args.y1, hechos): c
                for c in ciudades}
        for fut in as_completed(futs):
            c = futs[fut]
            try:
                fut.result()
            except Exception as e:                      # noqa: BLE001
                print(f"[{c}] FALLO: {type(e).__name__}: {e}")

    # El CSV final se arma desde el punto de control, no desde lo procesado en
    # esta pasada: asi una corrida reanudada produce el fichero completo.
    with open(_checkpoint_path(), encoding="utf-8") as fh:
        filas = [r for r in csv.DictReader(fh) if r.get("anio")]
    for r in filas:
        r["anio"] = int(r["anio"])
        for k in ("label_c3_urbano_ha", "label_c4_urbano_ha", "dif_urbano_pct",
                  "urbano_t_c3_ha", "urbano_t_c4_ha"):
            r[k] = float(r[k]) if r.get(k) not in (None, "") else None
    pendientes = [c for c in ciudades
                  if len([r for r in filas if r["ciudad"] == c]) == 0]
    filas.sort(key=lambda r: (r["ciudad"], r["anio"]))
    out_csv = os.path.join(config.OUTPUT_DIR, "mapbiomas_c3_a_c4_por_anio.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)

    difs = [r["dif_urbano_pct"] for r in filas if r["dif_urbano_pct"] is not None]
    fuentes = {
        "producto": "MapBiomas Peru, Coleccion 4 de cobertura y uso del suelo",
        "asset_gee": config.COL_MAPBIOMAS,
        "resolucion_m": config.SCALE_MAPBIOMAS,
        "cobertura_temporal": f"{config.MAPBIOMAS_YEAR_START}-{config.MAPBIOMAS_YEAR_END}",
        "sensor_base": "Landsat (TM/ETM+/OLI), clasificacion Random Forest anual",
        "clase_urbana": config.MB_URBAN_CLASS,
        "coleccion_sustituida": ("projects/mapbiomas-public/assets/peru/collection3/"
                                 "mapbiomas_peru_collection3_integration_v1 (1985-2024)"),
        "cita": ("MapBiomas Peru - Coleccion 4 de la Serie Anual de Mapas de Cobertura "
                 "y Uso del Suelo del Peru, consultada el 2026-09-04 en "
                 "https://peru.mapbiomas.org"),
        "generado": time.strftime("%Y-%m-%d %H:%M:%S"),
        "n_ciudad_anio": len(filas),
        "dif_urbano_pct_mediana": round(float(np.median(difs)), 2) if difs else None,
        "dif_urbano_pct_min": round(min(difs), 2) if difs else None,
        "dif_urbano_pct_max": round(max(difs), 2) if difs else None,
    }
    with open(os.path.join(config.OUTPUT_DIR, "mapbiomas_c3_a_c4_FUENTES.json"),
              "w", encoding="utf-8") as fh:
        json.dump(fuentes, fh, ensure_ascii=False, indent=2)

    print(f"\n{len(filas)} ciudad-anio -> {out_csv}  ({(time.time()-t0)/60:.1f} min)")
    if difs:
        print(f"dif area urbana C3->C4: mediana {np.median(difs):+.1f} %, "
              f"rango [{min(difs):+.1f}, {max(difs):+.1f}] %")
    if pendientes:
        # Salir con error hace que run_migracion_c4.py reintente el paso; al
        # reanudar solo procesara lo que falta.
        print(f"ciudades SIN ningun ano procesado: {pendientes}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
