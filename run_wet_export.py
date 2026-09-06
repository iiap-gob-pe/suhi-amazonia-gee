# -*- coding: utf-8 -*-
"""Exporta WET_landsat_<ano>.tif: humedad de tasseled cap, para el RSEI (§6.5).

POR QUE HACE FALTA. El RSEI de Xu (2013) se apoya en cuatro capas: verdor,
HUMEDAD, calor y sequedad. En disco estaban las otras tres, y como capa de
humedad solo el NDWI de McFeeters. No sirve: el NDWI es un indice de lamina de
agua, esta fuertemente anticorrelacionado con el NDVI, y al meterlo en la PCA la
primera componente sale como un eje NDVI-contra-NDWI en vez de un eje de calidad
ecologica —comprobado sobre Iquitos: cargas verdor +0.72, humedad -0.69, calor
+0.04, sequedad -0.06, es decir el calor, que es la variable de interes, no pesa
nada y la humedad entra con el signo cambiado—. Con la humedad de tasseled cap,
que es lo que pide la definicion, la componente recupera su sentido fisico.

La transformacion tasseled cap combina las SEIS bandas opticas con coeficientes
de reflectancia por sensor: Crist (1985) para TM/ETM+ y Baig et al. (2014) para
OLI. Se calcula por ESCENA en suhi_gee/landsat.py -donde se sabe de que sensor
viene cada imagen- y aqui se compone la mediana anual, igual que el resto de
indices.

Se escribe en un fichero aparte y no dentro de indices_landsat_<ano>.tif para no
alterar el orden de bandas de ficheros que ya estan en disco y que leen otros
scripts.

Uso:
    python run_wet_export.py --ciudades iquitos
    python run_wet_export.py --todas
"""

from __future__ import annotations

import argparse
import functools
import os
import time

import config
from run_todas_ciudades import TODAS
from suhi_gee import gee_common as gc
from suhi_gee import landsat as L

print = functools.partial(print, flush=True)


def sensores_de(year):
    return ["L8", "L9"] if year >= 2013 else ["L5", "L7"]


def export_city(ciudad, y0, y1, overwrite=False):
    aoi = gc.load_aoi(ciudad)
    root = config.city_output_dir(ciudad)
    hechos = saltados = fallos = vacios = 0
    for year in range(y0, y1 + 1):
        ydir = os.path.join(root, str(year))
        # solo donde ya hay producto optico: si no hay indices de ese ano, es que
        # el ano no tenia escenas utilizables y tampoco tendria WET
        if not os.path.isfile(os.path.join(ydir,
                                           f"indices_landsat_{year}.tif")):
            continue
        fp = os.path.join(ydir, f"WET_landsat_{year}.tif")
        if os.path.exists(fp) and not overwrite:
            saltados += 1
            continue
        try:
            col = L.collection(aoi, year, sensores_de(year),
                               elev_m=config.city_elev_m(ciudad))
            # Un ano puede quedarse sin escenas tras el cribado por escena
            # (§7.2). La mediana de una coleccion vacia no tiene bandas y
            # download_image falla con un EEException confuso: mejor decir que
            # ese ano no tiene material y seguir. Son los mismos anos que el
            # control de calidad ya descarta.
            if int(col.size().getInfo() or 0) == 0:
                vacios += 1
                print(f"  {ciudad} {year}: sin escenas utilizables tras el "
                      f"cribado -> se omite")
                continue
            wet = col.select("WET").median().rename("WET").clip(aoi)
            gc.download_image(wet, aoi, config.SCALE_LANDSAT, fp)
            hechos += 1
            print(f"  {ciudad} {year}: ok")
        except Exception as e:
            fallos += 1
            print(f"  {ciudad} {year}: ERROR {type(e).__name__}: {str(e)[:110]}")
    print(f"  [{ciudad}] {hechos} nuevos, {saltados} ya estaban, {vacios} sin "
          f"escenas, {fallos} fallos")
    return fallos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--y0", type=int, default=config.MAPBIOMAS_YEAR_START)
    ap.add_argument("--y1", type=int, default=config.YEAR_END)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    gc.init_ee()
    t0 = time.time()
    total = 0
    for i, c in enumerate(ciudades, 1):
        print(f"=== [{i}/{len(ciudades)}] {c} ===")
        total += export_city(c, args.y0, args.y1, args.overwrite)
    print(f"\n{total} fallos en total  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
