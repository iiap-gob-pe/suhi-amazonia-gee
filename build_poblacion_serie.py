# -*- coding: utf-8 -*-
"""SERIE DE POBLACION por epoca, para cerrar los indices que la necesitan (§6.5).

run_exposicion_calor.py ya extrae poblacion, pero solo para los anos con producto
Landsat que se le piden (en la practica 2020 y 2024). Dos indices de §6.5 -area
verde por habitante y el ODS 11.3.1- necesitan una SERIE, no dos puntos: la tasa
de crecimiento poblacional sobre cuatro anos no es un dato, es ruido.

GHS-POP (JRC/GHSL/P2023A) publica epocas quinquenales de 1975 a 2030 y esta en el
catalogo de GEE, asi que la serie se extrae sin descargar nada a mano. WorldPop
cubre 2000-2020 anual y se toma como segunda fuente para acotar la incertidumbre:
las tres fuentes discrepan en un factor 2 sobre el mismo AOI (Iquitos 2020: 301k
GHS-POP, 219k WorldPop, 143k GPW), asi que cualquier indicador per capita debe
declarar su fuente y no presentarse como cifra unica.

IMPORTANTE sobre que es esta poblacion. Es la que cae DENTRO DEL AOI del estudio,
que no coincide con el limite administrativo del distrito ni con la ciudad censal.
No sustituye al censo del INEI: sirve para una serie homogenea y comparable entre
las 15 ciudades, que es lo que el indicador necesita.

Salidas:
  <ciudad>/poblacion_serie.csv        epoca x fuente: total del AOI y en impermeable
  poblacion_serie_multiciudad.csv     las 15 juntas
  poblacion_serie_FUENTES.json        datasets, epocas, citas y sello de procedencia

Uso:
    python build_poblacion_serie.py --todas
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import sys
import time

import ee

import config
from procedencia import sello
from run_exposicion_calor import SCALE_POP, _fraccion, _pop_image, _reduce_robusto
from run_todas_ciudades import TODAS
from suhi_gee import dynamicworld as DW
from suhi_gee import gee_common as G

print = functools.partial(print, flush=True)

# GHS-POP cubre 1975-2030; se arranca en 1990 porque es la primera epoca con la
# serie Landsat ya en marcha, y se corta en 2025 como el resto del estudio.
EPOCAS_GHS = [1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025]
EPOCAS_WP = [2000, 2005, 2010, 2015, 2020]

CITA = {
    "ghs_pop": ("Schiavina, M., Freire, S., Carioli, A., MacManus, K. (2023). "
                "GHS-POP R2023A - GHS population grid multitemporal (1975-2030). "
                "European Commission, Joint Research Centre. "
                "doi:10.2905/2FF68A52-5B5B-4A22-8F40-C41DA8332CFE. "
                "GEE: JRC/GHSL/P2023A/GHS_POP, 100 m, epocas quinquenales"),
    "worldpop": ("WorldPop (2018). Global High Resolution Population Denominators "
                 "Project. University of Southampton. doi:10.5258/SOTON/WP00645. "
                 "GEE: WorldPop/GP/100m/pop, 100 m, anual 2000-2020"),
}


def una_ciudad(city):
    aoi = G.load_aoi(city)
    filas = []
    for fuente, epocas in (("ghs_pop", EPOCAS_GHS), ("worldpop", EPOCAS_WP)):
        for y in epocas:
            pop, y_real, escala = _pop_image(fuente, y, aoi)
            if y_real != y:
                continue                      # no hay epoca propia: no se inventa
            proj = pop.projection()
            # fraccion impermeable de cada celda de poblacion, para no contar o
            # descartar celdas enteras de 100 m por un pixel fino
            # la mascara impermeable de DW solo existe desde 2016: para epocas
            # anteriores se deja el reparto en blanco en vez de extrapolarlo
            imp = (DW.urbano_t_mask(aoi, min(y, config.YEAR_END))
                   if y >= config.YEAR_START else None)
            capas = pop.rename("pob_total")
            if imp is not None:
                capas = capas.addBands(
                    pop.multiply(_fraccion(imp, proj, escala)).rename("pob_imp"))
            st = _reduce_robusto(capas, aoi, escala, ee.Reducer.sum(),
                                 f"{fuente} {y}") or {}
            pt = st.get("pob_total")
            if pt is None:
                continue
            filas.append({"ciudad": city, "epoca": y, "fuente_poblacion": fuente,
                          "pob_total_aoi": round(float(pt)),
                          "pob_impermeable": (round(float(st["pob_imp"]))
                                              if st.get("pob_imp") is not None
                                              else None),
                          "escala_m": escala})
            print(f"    {fuente:9} {y}  {round(float(pt)):>9,}")
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    G.init_ee()
    t0 = time.time()
    todas = []
    for i, c in enumerate(ciudades, 1):
        print(f"[{i}/{len(ciudades)}] {c}")
        try:
            filas = una_ciudad(c)
        except Exception as e:                 # una ciudad no debe tumbar la tanda
            print(f"    ERROR: {type(e).__name__}: {e}")
            continue
        if not filas:
            print("    sin datos")
            continue
        root = config.city_output_dir(c)
        with open(os.path.join(root, "poblacion_serie.csv"), "w", newline="",
                  encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(filas[0]))
            w.writeheader(); w.writerows(filas)
        todas += filas

    if not todas:
        raise SystemExit("ninguna ciudad con datos")
    out = os.path.join(config.OUTPUT_DIR, "poblacion_serie_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(todas[0]))
        w.writeheader(); w.writerows(todas)

    doc = {"producto": "serie de poblacion por epoca dentro del AOI (§6.5)",
           "fuentes": CITA,
           "epocas": {"ghs_pop": EPOCAS_GHS, "worldpop": EPOCAS_WP},
           "advertencia": ("es la poblacion dentro del AOI del estudio, que NO "
                           "coincide con el limite administrativo ni con la "
                           "ciudad censal del INEI; las fuentes discrepan hasta "
                           "un factor 2, asi que todo indicador per capita debe "
                           "declarar su fuente"),
           "n_filas": len(todas)}
    doc.update(sello("build_poblacion_serie.py", argv=sys.argv))
    with open(os.path.join(config.OUTPUT_DIR, "poblacion_serie_FUENTES.json"),
              "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} filas -> {out}  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
