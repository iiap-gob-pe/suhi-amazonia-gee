"""ANÁLISIS DE SENSIBILIDAD de la referencia natural en ciudades de VALLE SECO.

La metodología (§4.4) exige que, en las ciudades de bosque estacionalmente seco
del Marañón (Jaén, Bagua Grande), donde `TREES>0.7` vacía la referencia, esta se
operacionalice como vegetación leñosa nativa (`trees + shrub_and_scrub`), y que la
elección del umbral se acompañe de un análisis de sensibilidad con umbrales
{0.4, 0.5, 0.6}, reportando la variación de la LST de referencia y del SUHI.

Este script implementa esa prueba: para cada umbral calcula, sobre la LST Landsat
anual (día, 30 m),

    area_ref_ha, LST_ref (mediana), SUHI_A_expansion = mediana(LST|impermeable)
                                                        − mediana(LST|ref)

y añade como control la referencia de bosque húmedo (`TREES>0.7`) que se usa en el
resto de ciudades, para dimensionar cuánto cambia el resultado.

Criterio de la metodología: si la mediana de LST de referencia se desplaza más de
0.5 °C entre variantes, la ciudad se marca para revisión de la máscara.

Salida: <OUTPUT>/<ciudad>/sensibilidad_ref_valle_seco.json  (+ tabla en consola)

Uso:
    python run_sensibilidad_ref_valle_seco.py --years 2018 2024
"""

from __future__ import annotations

import argparse
import functools
import json
import os
import time

import ee

import config
from suhi_gee import gee_common as G
from suhi_gee import dynamicworld as DW
from suhi_gee import landsat as L

print = functools.partial(print, flush=True)

UMBRALES = [0.4, 0.5, 0.6]
SENSORES = ["L5", "L7", "L8", "L9"]


def _ref_mask(probs, aoi, urb_elev, modo, thr):
    """Referencia natural: 'lenosa' = trees+shrub>thr; 'humeda' = TREES>0.7."""
    if modo == "humeda":
        base = probs.select("trees").gt(config.DW_TREES_THRESH)
    else:
        base = probs.select("trees").add(probs.select("shrub_and_scrub")).gt(thr)
    natural = (base
               .And(probs.select("flooded_vegetation").lt(config.DW_FLOODED_MAX))
               .And(probs.select("water").lt(config.DW_WATER_MAX))
               .And(probs.select("crops").lt(config.DW_CROPS_MAX))
               .And(probs.select("bare").lt(config.DW_BARE_MAX))
               .And(probs.select("built").lt(0.05)))
    topo = DW._dem_topo(aoi)
    elev_ok = (topo.select("elev").gte(urb_elev - config.REF_BANDA_ELEV_M)
               .And(topo.select("elev").lte(urb_elev + config.REF_BANDA_ELEV_M)))
    slope_ok = topo.select("slope").lt(config.REF_SLOPE_MAX_DEG)
    return natural.And(elev_ok).And(slope_ok).selfMask()


def _stats(lst, ref, imperm, aoi):
    """(area_ref_ha, LST_ref, LST_urb, SUHI) sobre la LST Landsat de 30 m."""
    sc = config.SCALE_LANDSAT
    area = (ee.Image.pixelArea().updateMask(ref).reduceRegion(
        ee.Reducer.sum(), aoi, sc, maxPixels=int(1e12), bestEffort=True,
        tileScale=4).values().get(0))
    med = lambda m: ee.Number(lst.updateMask(m).reduceRegion(
        ee.Reducer.median(), aoi, sc, maxPixels=int(1e12), bestEffort=True,
        tileScale=4).values().get(0))
    r, u = med(ref), med(imperm)
    return ee.Dictionary({
        "area_ref_ha": ee.Number(area).divide(1e4),
        "lst_ref": r, "lst_urb": u,
        "suhi": ee.Algorithms.If(ee.Algorithms.IsEqual(r, None), None,
                                 ee.Number(u).subtract(r)),
    })


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+", default=sorted(config.DRY_VALLEY_CITIES))
    ap.add_argument("--years", nargs=2, type=int, default=[2018, 2024],
                    help="ventana de años; se promedia el resultado por año")
    args = ap.parse_args()

    G.init_ee()
    for city in args.ciudades:
        aoi = G.load_aoi(city)
        dry = config.DRY_SEASON_MONTHS[config.CITY_SUBREGION.get(
            city, config.DEFAULT_SUBREGION)]
        y0 = max(config.YEAR_START, 2015)
        probs = DW.dw_dryseason_probs(aoi, range(y0, config.YEAR_END + 1), dry)
        urbano_max = ee.ImageCollection([
            DW.dw_composite(aoi, y).select("built").gt(config.DW_BUILT_THRESH).unmask(0)
            for y in range(y0, config.YEAR_END + 1)]).max().selfMask()
        urb_elev = DW.urban_median_elev(aoi, urbano_max)
        # numerador = superficie impermeable (sin rellenar huecos), §4.2
        imperm = probs.select("built").gt(config.DW_BUILT_THRESH).selfMask()

        variantes = [("humeda_TREES>0.7", "humeda", None)]
        variantes += [(f"lenosa>{t}", "lenosa", t) for t in UMBRALES]

        print(f"\n=== {city} (elev urbana {urb_elev:.0f} m) ===")
        print(f"{'variante':20s} {'area_ref_ha':>12s} {'LST_ref':>8s} {'LST_urb':>8s} "
              f"{'SUHI':>7s}   (media {args.years[0]}-{args.years[1]})")
        res = {}
        for nombre, modo, thr in variantes:
            ref = _ref_mask(probs, aoi, urb_elev, modo, thr)
            vals = []
            for year in range(args.years[0], args.years[1] + 1):
                # evaluar AÑO POR AÑO: agrupar varios years en un getInfo dispara
                # "Too many concurrent aggregations" (429) en GEE.
                for intento in range(4):
                    try:
                        col = L.collection(aoi, year, SENSORES)
                        lst = L.annual_composite(col, aoi).select("LST_C")
                        vals.append(_stats(lst, ref, imperm, aoi).getInfo())
                        break
                    except Exception as e:
                        if intento == 3:
                            print(f"    {year}: fallo {str(e)[:60]}")
                        else:
                            time.sleep(10 * (intento + 1))
            num = lambda k: [v[k] for v in vals if v.get(k) is not None]
            prom = lambda k: (round(sum(num(k)) / len(num(k)), 2) if num(k) else None)
            fila = {k: prom(k) for k in ("area_ref_ha", "lst_ref", "lst_urb", "suhi")}
            fila["n_anios"] = len(num("suhi"))
            res[nombre] = fila
            f = lambda v: "   -  " if v is None else f"{v:6.2f}"
            print(f"{nombre:20s} {f(fila['area_ref_ha']):>12s} {f(fila['lst_ref']):>8s} "
                  f"{f(fila['lst_urb']):>8s} {f(fila['suhi']):>7s}   n={fila['n_anios']}")

        # criterio §4.4: desplazamiento de la LST de referencia entre variantes lenosas
        refs = [res[f"lenosa>{t}"]["lst_ref"] for t in UMBRALES
                if res[f"lenosa>{t}"]["lst_ref"] is not None]
        rango = round(max(refs) - min(refs), 2) if len(refs) > 1 else None
        estable = (rango is not None and rango <= 0.5)
        print(f"  rango de LST_ref entre umbrales lenosos: {rango} C -> "
              f"{'ESTABLE (<=0.5 C)' if estable else 'REVISAR MASCARA (>0.5 C)'}")

        out = {
            "ciudad": city, "elev_urbana_m": round(urb_elev),
            "ventana_anios": args.years, "variantes": res,
            "rango_lst_ref_umbrales_lenosos_C": rango,
            "estable_segun_criterio_0.5C": estable,
            "umbral_adoptado": config.DW_DRY_VALLEY_WOODY_THRESH,
            "nota": ("Referencia de bosque seco: vegetacion lenosa nativa "
                     "(trees+shrub). La ciudad queda marcada referencia_no_homologable: "
                     "su SUHI no se compara directamente con las de bosque humedo."),
        }
        fp = os.path.join(config.city_output_dir(city),
                          "sensibilidad_ref_valle_seco.json")
        with open(fp, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2, ensure_ascii=False)
        print(f"  -> {fp}")


if __name__ == "__main__":
    main()
