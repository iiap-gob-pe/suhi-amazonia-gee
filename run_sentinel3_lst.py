# -*- coding: utf-8 -*-
"""Descarga la serie Sentinel-3 SLSTR L2 LST (1 km) de cada ciudad, via openEO.

openEO RECORTA EN SERVIDOR, asi que a disco solo baja el AOI: ~1.5 MB por
trimestre con un satelite y ~4 MB con los dos. Sin esto habria que bajar granulos
de swath completo (1400 km) para extraer 40x40 km.

Por que por LOTES y no de una: la descarga SINCRONA aguanta un mes pero revienta
con un ano entero (el servidor corta la ejecucion de Spark). Los BATCH JOBS son
la via prevista para volumenes mayores; se lanzan varios a la vez y se recogen
segun terminan, que es lo que hace este script.

Reanudable: salta los lotes ya en disco. Pensado para eso, porque la unidad de
red se cae cada ~50 min.

Uso:
    python run_sentinel3_lst.py                          # las 15, 2016-2025
    python run_sentinel3_lst.py --ciudades iquitos --meses 12
    python run_sentinel3_lst.py --y0 2016 --y1 2021 --activos 4
"""
from __future__ import annotations

import argparse
import functools
import os
import sys
import time

import config
from suhi_gee import sentinel3 as S3

print = functools.partial(print, flush=True)


def lotes(y0, y1, meses):
    """[(etiqueta, inicio, fin_exclusivo)] partiendo el periodo en tramos."""
    out = []
    for y in range(y0, y1 + 1):
        m = 1
        while m <= 12:
            m2 = m + meses
            fin = (f"{y}-{m2:02d}-01" if m2 <= 12 else f"{y + 1}-01-01")
            out.append((f"{y}_{m:02d}", f"{y}-{m:02d}-01", fin))
            m = m2
    return out


def pendientes(ciudades, y0, y1, meses):
    """Tareas que faltan, con su ruta de salida."""
    tareas = []
    for c in ciudades:
        d = os.path.join(config.city_output_dir(c), "sentinel3")
        os.makedirs(d, exist_ok=True)
        for etq, ini, fin in lotes(y0, y1, meses):
            fp = os.path.join(d, f"S3_SLSTR_LST_{etq}.nc")
            if os.path.exists(fp) and os.path.getsize(fp) > 5000:
                continue
            tareas.append({"ciudad": c, "etq": etq, "ini": ini, "fin": fin,
                           "fp": fp})
    return tareas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--y0", type=int, default=2016)   # S3A opera desde 2016
    ap.add_argument("--y1", type=int, default=2025)
    ap.add_argument("--meses", type=int, default=6,
                    help="meses por lote (3 probado; 12 revienta en sincrono)")
    ap.add_argument("--activos", type=int, default=3,
                    help="batch jobs simultaneos en el servidor")
    ap.add_argument("--margen", type=float, default=0.0)
    args = ap.parse_args()

    from run_todas_ciudades import TODAS
    ciudades = args.ciudades or TODAS

    tareas = pendientes(ciudades, args.y0, args.y1, args.meses)
    if not tareas:
        print("nada pendiente: todos los lotes ya estan en disco")
        return 0
    print(f"{len(tareas)} lotes pendientes en {len(ciudades)} ciudades "
          f"({args.meses} meses por lote, {args.activos} simultaneos)")

    con = S3.conecta()
    bboxes = {c: S3.bbox_ciudad(config.city_output_dir(c), args.margen)
              for c in ciudades}

    activos, hechos, fallidos = [], 0, []
    t0 = time.time()
    while tareas or activos:
        # lanzar hasta llenar el cupo
        while tareas and len(activos) < args.activos:
            t = tareas.pop(0)
            try:
                cube = con.load_collection(
                    S3.COLECCION, spatial_extent=bboxes[t["ciudad"]],
                    temporal_extent=[t["ini"], t["fin"]], bands=S3.BANDAS)
                job = cube.create_job(
                    out_format="netCDF",
                    title=f"SLSTR {t['ciudad']} {t['etq']}")
                job.start()
                t.update(job=job, t0=time.time())
                activos.append(t)
            except Exception as e:                    # noqa: BLE001
                fallidos.append((t["ciudad"], t["etq"], str(e)[:120]))
                print(f"  [{t['ciudad']:16} {t['etq']}] NO LANZADO: "
                      f"{str(e)[:120]}")

        if not activos:
            break
        time.sleep(30)

        for t in list(activos):
            try:
                st = t["job"].status()
            except Exception:                         # noqa: BLE001
                continue                              # error transitorio de red
            if st == "finished":
                try:
                    # el servidor puede declarar "finished" con los assets aun
                    # sin publicar (JobNotFinished al bajar): se reintenta corto
                    for intento in range(3):
                        try:
                            t["job"].get_results().download_file(t["fp"])
                            break
                        except Exception:             # noqa: BLE001
                            if intento == 2:
                                raise
                            time.sleep(20)
                    mb = os.path.getsize(t["fp"]) / 1e6
                    hechos += 1
                    print(f"  [{t['ciudad']:16} {t['etq']}] OK {mb:5.1f} MB "
                          f"en {(time.time() - t['t0']) / 60:4.1f} min "
                          f"({hechos} hechos)")
                except Exception as e:                # noqa: BLE001
                    fallidos.append((t["ciudad"], t["etq"], str(e)[:120]))
                    print(f"  [{t['ciudad']:16} {t['etq']}] FALLO AL BAJAR: "
                          f"{str(e)[:120]}")
                activos.remove(t)
            elif st in ("error", "canceled"):
                fallidos.append((t["ciudad"], t["etq"], st))
                print(f"  [{t['ciudad']:16} {t['etq']}] {st.upper()}")
                activos.remove(t)

    print(f"\n{hechos} lotes descargados en {(time.time() - t0) / 60:.0f} min")
    if fallidos:
        print(f"{len(fallidos)} fallidos (relanzar el script los reintenta):")
        for c, e, m in fallidos[:20]:
            print(f"  {c:16} {e}  {m}")
    return 1 if fallidos else 0


if __name__ == "__main__":
    sys.exit(main())
