"""EXPOSICION TERMICA DE SUPERFICIE + poblacion expuesta. Solo datos satelitales.

Cubre la parte de la metodologia §6.3 que se puede medir con SUPERFICIE. No entra
ninguna variable de aire (ni temperatura de 2 m, ni humedad, ni reanalisis): el
indice de calor y el WBGT exigen temperatura y humedad del aire —y el WBGT ademas
un termometro de globo— y quedan declarados FUERA DE ALCANCE en la metodologia.

A) EXPOSICION DE SUPERFICIE (MODIS MOD11A1 + MYD11A1 diario, 1 km, dia y noche)
   Por ano y ciudad, sobre la superficie impermeable y sobre el bosque de
   referencia (para tener el exceso urbano en las MISMAS unidades):
     lst_dia_media / lst_noche_media           (C)
     dias_lst_ge35, dias_lst_ge40              dias con LST diurna sobre umbral
     noches_lst_ge24                           noches con LST nocturna sobre umbral
     frac_* = dias excedidos / observaciones validas
   El conteo crudo depende de cuantos dias hubo cielo despejado, asi que la
   metrica que se compara entre anos y ciudades es la FRACCION, no el conteo.

B) POBLACION EXPUESTA (GHS-POP 100 m, WorldPop 100 m, GPW v4.11 ~1 km)
   Por ano con producto Landsat:
     poblacion total del AOI y poblacion sobre superficie impermeable
     anomalia termica de superficie PONDERADA POR POBLACION (C)
     persona-grados = suma(pob_i * anomalia_i) sobre impermeable
     poblacion en clases de estres UTFVI (4-6)
   La fraccion impermeable de cada celda de poblacion se calcula con
   reduceResolution (a 30 m), para no incluir o excluir celdas enteras de 100 m
   por un pixel fino.

Uso:
    python run_exposicion_calor.py --city iquitos
    python run_exposicion_calor.py --city iquitos --y0 2000 --y1 2025 --pop-years 2020 2024
"""
from __future__ import annotations

import argparse
import csv
import functools
import json
import os

import ee

import config
from suhi_gee import dynamicworld as DW
from suhi_gee import gee_common as G
from suhi_gee import landsat as L
from suhi_gee import modis as M

print = functools.partial(print, flush=True)

SCALE_POP = 100                 # GHS-POP y WorldPop
UMBRAL_LST_DIA = (35.0, 40.0)   # C, superficie diurna
UMBRAL_LST_NOCHE = 24.0         # C, superficie nocturna


# ---------------------------------------------------------------------------
# A) Exposicion de superficie (MODIS diario)
# ---------------------------------------------------------------------------
def _modis_diario(aoi: ee.Geometry, year: int):
    """Colecciones diarias de LST diurna y nocturna (Terra + Aqua, con QC)."""
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    region = aoi.buffer(config.MODIS_BUFFER_M)

    def load(col_id):
        c = (ee.ImageCollection(col_id).filterBounds(region)
             .filterDate(start, end))
        d = c.map(lambda im: M._scale_phase(im, "LST_Day_1km", "QC_Day", "LST_day"))
        n = c.map(lambda im: M._scale_phase(im, "LST_Night_1km", "QC_Night", "LST_night"))
        return d.select("LST_day"), n.select("LST_night")

    td, tn = load(config.COL_MOD11)
    ad, an = load(config.COL_MYD11)
    return td.merge(ad), tn.merge(an), region


def exposicion_superficie(aoi: ee.Geometry, city: str, year: int,
                          mascaras) -> dict:
    """Dias/noches de superficie caliente sobre impermeable y sobre bosque_ref."""
    um, br = mascaras
    day, night, region = _modis_diario(aoi, year)

    n_day = day.count().rename("n_obs_dia")
    n_night = night.count().rename("n_obs_noche")
    bandas = [
        day.mean().rename("lst_dia_media"),
        night.mean().rename("lst_noche_media"),
        n_day, n_night,
        day.map(lambda i: i.gte(UMBRAL_LST_DIA[0])).sum().rename("dias_lst_ge35"),
        day.map(lambda i: i.gte(UMBRAL_LST_DIA[1])).sum().rename("dias_lst_ge40"),
        night.map(lambda i: i.gte(UMBRAL_LST_NOCHE)).sum().rename("noches_lst_ge24"),
    ]
    img = ee.Image.cat(bandas)

    fila = {"year": year}
    for etiqueta, mask in (("impermeable", um), ("bosque_ref", br)):
        st = img.updateMask(mask).reduceRegion(
            ee.Reducer.mean(), region, config.SCALE_MODIS,
            maxPixels=int(1e12), bestEffort=True, tileScale=4).getInfo() or {}
        nd = st.get("n_obs_dia") or 0
        nn = st.get("n_obs_noche") or 0
        for k, v in st.items():
            fila[f"{etiqueta}_{k}"] = round(v, 2) if isinstance(v, (int, float)) else v
        # la fraccion es lo comparable: el conteo crudo depende de cuantos dias
        # hubo cielo despejado, que cambia entre anos y entre ciudades
        for k, n, nombre in (("dias_lst_ge35", nd, "frac_dia_ge35"),
                             ("dias_lst_ge40", nd, "frac_dia_ge40"),
                             ("noches_lst_ge24", nn, "frac_noche_ge24")):
            v = st.get(k)
            fila[f"{etiqueta}_{nombre}"] = (
                round(v / n, 3) if (v is not None and n) else None)
    # exceso urbano en las mismas unidades
    for k in ("lst_dia_media", "lst_noche_media"):
        a, b = fila.get(f"impermeable_{k}"), fila.get(f"bosque_ref_{k}")
        fila[f"exceso_{k}"] = round(a - b, 2) if (a is not None and b is not None) else None
    return fila


# ---------------------------------------------------------------------------
# B) Poblacion expuesta
# ---------------------------------------------------------------------------
def _reduce_robusto(img: ee.Image, region, escala, reducer, etiqueta=""):
    """reduceRegion con escalado de tileScale.

    En los AOI grandes (Puerto Maldonado, ~1090 km2) el compuesto Landsat sobre
    la mascara de bosque agota la memoria con tileScale bajo; trocear mas fino lo
    resuelve, a cambio de tiempo.
    """
    ultimo = None
    for ts in (4, 16, 64):
        try:
            return img.reduceRegion(reducer, region, escala, maxPixels=int(1e12),
                                    bestEffort=True, tileScale=ts).getInfo()
        except Exception as e:
            ultimo = e
            if ts != 64:
                print(f"    (reintento {etiqueta} con tileScale={ts * 4})")
    raise ultimo


def _pop_image(fuente: str, year: int, aoi: ee.Geometry):
    """Imagen de poblacion (conteo por celda) de la fuente y el ano mas cercano."""
    if fuente == "ghs_pop":
        epocas = [1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025, 2030]
        y = min(epocas, key=lambda e: abs(e - year))
        col = (ee.ImageCollection("JRC/GHSL/P2023A/GHS_POP")
               .filterDate(f"{y}-01-01", f"{y + 1}-01-01"))
        return col.mosaic().select("population_count"), y, SCALE_POP
    if fuente == "worldpop":
        y = min(max(year, 2000), 2020)
        col = (ee.ImageCollection("WorldPop/GP/100m/pop").filterBounds(aoi)
               .filterDate(f"{y}-01-01", f"{y + 1}-01-01"))
        return col.mosaic().select("population"), y, SCALE_POP
    if fuente == "gpw":
        epocas = [2000, 2005, 2010, 2015, 2020]
        y = min(epocas, key=lambda e: abs(e - year))
        col = (ee.ImageCollection("CIESIN/GPWv411/GPW_Population_Count")
               .filterDate(f"{y}-01-01", f"{y + 1}-01-01"))
        return col.mosaic().select("population_count"), y, 927.67
    raise ValueError(fuente)


def _agregar(img: ee.Image, escala_nativa: float, proj, escala) -> ee.Image:
    """Promedia una imagen fina a la grilla de poblacion.

    Los compuestos (mediana de la coleccion, probabilidades DW promediadas) no
    llevan proyeccion por defecto y `reduceResolution` falla sobre ellos: hay que
    declararsela explicitamente con la escala nativa del producto.
    """
    return (img.setDefaultProjection(crs="EPSG:4326", scale=escala_nativa)
            .reduceResolution(ee.Reducer.mean(), maxPixels=32768)
            .reproject(crs=proj, scale=escala))


def _fraccion(mask: ee.Image, proj, escala, escala_nativa=30) -> ee.Image:
    """Fraccion de cada celda de poblacion cubierta por la mascara fina.

    Sin esto, enmascarar una celda de 100 m con una mascara fina incluye o
    descarta la celda entera y la poblacion expuesta queda mal contada. Se evalua
    a 30 m: agregar el compuesto DW de 10 m sobre AOI grandes agota memoria y la
    fraccion por celda de 100 m no cambia de forma apreciable.
    """
    return _agregar(mask.unmask(0), escala_nativa, proj, escala)


def poblacion_expuesta(aoi: ee.Geometry, city: str, year: int, mascaras,
                       fuentes=("ghs_pop", "worldpop", "gpw")) -> list:
    """Poblacion sobre superficie impermeable y su exposicion termica."""
    um, br = mascaras
    imp = DW.urbano_t_mask(aoi, year)
    sensores = ["L8", "L9"] if year >= 2013 else ["L5", "L7"]
    col = L.collection(aoi, year, sensores, elev_m=config.city_elev_m(city))
    lst = L.annual_composite(col, aoi).select("LST_C")

    ref_c = _reduce_robusto(lst.updateMask(br).rename("lst"), aoi,
                            config.SCALE_LANDSAT, ee.Reducer.median(),
                            "ref bosque")["lst"]
    anom = lst.subtract(ee.Number(ref_c)).rename("anom")

    # UTFVI y clases de estres (4-6), misma definicion que §6.1
    lst_k = lst.add(273.15)
    media_k = ee.Number(_reduce_robusto(lst_k.rename("k"), aoi,
                                        config.SCALE_LANDSAT, ee.Reducer.mean(),
                                        "media UTFVI")["k"])
    utfvi = lst_k.subtract(media_k).divide(media_k)
    estres = utfvi.gte(0.010)          # clases 4, 5 y 6

    ref_c = round(ref_c, 2)
    filas = []
    for fuente in fuentes:
        pop, y_pop, escala = _pop_image(fuente, year, aoi)
        proj = pop.projection()
        f_imp = _fraccion(imp, proj, escala)
        f_est = _fraccion(estres, proj, escala, escala_nativa=config.SCALE_LANDSAT)
        anom_pop = _agregar(anom, config.SCALE_LANDSAT, proj, escala)
        pop_imp = pop.multiply(f_imp)
        capas = ee.Image.cat([
            pop.rename("pob_total"),
            pop_imp.rename("pob_impermeable"),
            pop.multiply(f_est).rename("pob_estres_utfvi"),
            pop_imp.multiply(anom_pop).rename("persona_grados"),
        ])
        stats = _reduce_robusto(capas, aoi, escala, ee.Reducer.sum(),
                                f"suma {fuente}") or {}
        pt = stats.get("pob_total") or 0.0
        pi = stats.get("pob_impermeable") or 0.0
        pg = stats.get("persona_grados") or 0.0
        pe = stats.get("pob_estres_utfvi") or 0.0
        filas.append({
            "year": year, "fuente_poblacion": fuente, "epoca_poblacion": y_pop,
            "pob_total_aoi": round(pt),
            "pob_impermeable": round(pi),
            "pct_pob_impermeable": round(100 * pi / pt, 1) if pt else None,
            "pob_estres_utfvi_4a6": round(pe),
            "pct_pob_estres": round(100 * pe / pt, 1) if pt else None,
            "persona_grados_C": round(pg),
            "anomalia_media_pond_C": round(pg / pi, 2) if pi else None,
            "ref_bosque_LST_C": ref_c,
        })
        print(f"  [{fuente} {y_pop}] pob_AOI={filas[-1]['pob_total_aoi']:,} "
              f"impermeable={filas[-1]['pob_impermeable']:,} "
              f"({filas[-1]['pct_pob_impermeable']}%)  "
              f"anom_pond={filas[-1]['anomalia_media_pond_C']} C  "
              f"estres={filas[-1]['pct_pob_estres']}%")
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--y0", type=int, default=2000)
    ap.add_argument("--y1", type=int, default=config.YEAR_END)
    ap.add_argument("--pop-years", nargs="+", type=int, default=[2020, 2024])
    ap.add_argument("--solo", choices=["superficie", "poblacion"], default=None)
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    outdir = os.path.join(config.city_output_dir(args.city), "exposicion")
    os.makedirs(outdir, exist_ok=True)

    dry = config.DRY_SEASON_MONTHS[config.CITY_SUBREGION.get(
        args.city, config.DEFAULT_SUBREGION)]
    mascaras = DW.build_fixed_masks(aoi, config.YEAR_START, config.YEAR_END, dry,
                                    city=args.city)

    sup = []
    if args.solo != "poblacion":
        print(f"[{args.city}] EXPOSICION DE SUPERFICIE (MODIS diario) "
              f"{args.y0}-{args.y1}")
        for year in range(args.y0, args.y1 + 1):
            try:
                r = exposicion_superficie(aoi, args.city, year, mascaras)
            except Exception as e:
                print(f"  {year}: FALLO {str(e)[:90]}")
                continue
            sup.append(r)
            print(f"  {year}: LST_dia imp={r.get('impermeable_lst_dia_media')} "
                  f"bosque={r.get('bosque_ref_lst_dia_media')} "
                  f"(exceso {r.get('exceso_lst_dia_media')}) | "
                  f"frac dias>=35C imp={r.get('impermeable_frac_dia_ge35')} "
                  f"bosque={r.get('bosque_ref_frac_dia_ge35')} | "
                  f"frac noches>=24C imp={r.get('impermeable_frac_noche_ge24')}")
        if sup:
            cols = list(sup[0].keys())
            fp = os.path.join(outdir, "exposicion_superficie_modis.csv")
            with open(fp, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
                w.writeheader(); w.writerows(sup)
            print(f"-> {fp}")

    pobl = []
    if args.solo != "superficie":
        for year in args.pop_years:
            print(f"[{args.city}] POBLACION EXPUESTA {year}")
            try:
                pobl += poblacion_expuesta(aoi, args.city, year, mascaras)
            except Exception as e:
                print(f"  {year}: FALLO {str(e)[:120]}")
        if pobl:
            fp = os.path.join(outdir, "poblacion_expuesta.csv")
            with open(fp, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(pobl[0].keys()))
                w.writeheader(); w.writerows(pobl)
            print(f"-> {fp}")

    with open(os.path.join(outdir, "exposicion_calor.json"), "w",
              encoding="utf-8") as fh:
        json.dump({"ciudad": args.city, "exposicion_superficie": sup,
                   "poblacion_expuesta": pobl,
                   "umbrales_C": {"lst_dia": UMBRAL_LST_DIA,
                                  "lst_noche": UMBRAL_LST_NOCHE}},
                  fh, indent=2, ensure_ascii=False)
    print(f"-> {os.path.join(outdir, 'exposicion_calor.json')}")


if __name__ == "__main__":
    main()
