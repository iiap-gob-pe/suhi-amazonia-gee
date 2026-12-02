# -*- coding: utf-8 -*-
"""El estado hidrico del BOSQUE, a escala regional y a escala de cada ciudad.

LA PREGUNTA
-----------
El SUHI de este estudio es una RESTA: la LST de la superficie impermeable menos
la LST del bosque de referencia. Por tanto el SUHI puede ensancharse de dos
maneras completamente distintas: porque la ciudad se caliente, o porque el
bosque deje de refrescar. La segunda es la que depende del agua: un bosque con
agua disponible transpira y se mantiene fresco; un bosque en estres hidrico
cierra estomas, deja de transpirar y su temperatura de superficie sube.

Hasta ahora el proyecto solo tenia variables meteorologicas del AOI de cada
ciudad (`build_meteo_escenas.py`). Eso mide el aire sobre la ciudad, no el
estado del bosque amazonico. Y el mecanismo que se quiere contrastar es
REGIONAL: la sequia de 2005 o la de 2023-2024 no se ven en el AOI de Iquitos,
se ven en la cuenca.

QUE VARIABLE DE HUMEDAD, Y POR QUE ESA
--------------------------------------
Se calculan tres y se declara cual es la principal.

1. VPD, deficit de presion de vapor (kPa). ES LA PRINCIPAL.
   VPD = es(T2m) - es(Td2m), con la formula de Tetens.
   Razones para preferirla:
     - es la variable que ACCIONA el mecanismo: el cierre estomatico y la
       caida de la transpiracion responden al VPD, no a la lluvia acumulada;
     - se construye solo con T2m y Td2m, que en ERA5 estan ASIMILADAS a
       observaciones, mientras que la humedad del suelo de ERA5-Land es una
       variable de MODELO sobre la Amazonia (no hay red de observacion que la
       asimile) y su valor absoluto no es comparable con medidas de campo;
     - es la misma variable que la literatura de "atmospheric drying" de la
       Amazonia usa como indicador de estres (Barkhordarian et al. 2019).
   Lo que NO es: el VPD depende de la temperatura, asi que SUBE con el
   calentamiento de fondo aunque la humedad relativa no cambie. Por eso todos
   los analisis posteriores quitan la tendencia antes de correlacionar.

2. Humedad del suelo de la zona de raices (m3/m3), como las cuatro capas de
   ERA5-Land ponderadas por su espesor (7, 21, 72 y 189 cm). Es la variable
   con MEMORIA: integra los meses anteriores y por tanto es la que puede
   explicar un desfase. Se usa como segunda variable, no como principal, por
   lo dicho arriba sobre su naturaleza de modelo.

3. Fraccion evaporativa AET/PET: evaporacion total real dividida por la
   potencial. Es el indicador de estres propiamente dicho: cuando baja de 1 el
   bosque esta evaporando menos de lo que la atmosfera le pide. Se calcula
   como COCIENTE DE LAS MEDIAS REGIONALES y no como media de cocientes por
   pixel, porque lo que interesa es el balance agregado de la region; la media
   de cocientes la dominarian los pixeles con PET minimo.
   ADVERTENCIA sobre su valor absoluto: la evaporacion potencial de ERA5-Land
   es conocidamente ALTA en el tropico humedo (usa una formulacion propia, no
   la Penman-Monteith de referencia de FAO-56), y esta fraccion sale en torno a
   0,19-0,29 cuando la realidad amazonica esta por encima de 0,7. Se usa por
   tanto SOLO como indice RELATIVO entre anos -su caida de un ano al siguiente
   si es informativa, y en la cuenca cae de 0,236 en 2004 a 0,188 en la sequia
   de 2005- y nunca como una fraccion evaporativa absoluta.

Se guardan tambien T2m, la precipitacion y el LAI de vegetacion alta como
contexto, para que el .md pueda decir si un ano seco lo fue por poca lluvia o
por mucha demanda atmosferica.

LO REGIONAL Y LO LOCAL, SEPARADOS
---------------------------------
La idea del encargo es poder distinguir si el SUHI de una ciudad responde al
estado del bosque amazonico EN GENERAL o solo al de su propio entorno. Para eso
se agrega sobre:

  amazonia_peruana   la region natural Selva de GEOPERU (la misma capa que
                     define el universo del estudio en build_universo_selva.py),
                     ~782 000 km2.
  cuenca_amazonica   la cuenca del Amazonas completa, de HydroSHEDS nivel 4
                     filtrada por MAIN_BAS = 6040007000, ~5,91 millones de km2.
  bosque_<ciudad>    la ventana de bosque de referencia de cada ciudad, el
                     MISMO poligono `bosque_ref_fijo.gpkg` con el que se mide
                     la LST del denominador del SUHI. Que sea el mismo poligono
                     no es un detalle de comodidad: cualquier otra ventana
                     haria que "la humedad local" y "la LST del bosque" se
                     midieran sobre superficies distintas.

ATENCION A LA ESCALA: ERA5-Land tiene celdas de ~11 km y las ventanas de
bosque_ref son de decenas a pocos cientos de km2. La "humedad local" es por
tanto el valor de unas pocas celdas de reanalisis, no una medida fina; el
numero de celdas de cada ventana se reporta en la salida para que se pueda
juzgar. Lo que distingue a lo local de lo regional aqui es la POSICION, no la
resolucion.

FUENTE
------
ECMWF/ERA5_LAND/MONTHLY_AGGR en Google Earth Engine, mensual, 1950-presente,
~11 132 m. Es un producto SOLO TERRESTRE, que para el bosque es exactamente lo
que se quiere.

Salidas (en config.OUTPUT_DIR):
  humedad_bosque_mensual.csv   region x anio x mes, las variables crudas
  humedad_bosque_anual.csv     region x anio x ventana (anual | seca)
  humedad_bosque.json          tendencias, regional vs local, metadatos
  humedad_bosque_FUENTES.json  procedencia

Uso:
  python build_humedad_bosque.py [--anios 1985 2026] [--salida <dir>]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

import config
from mann_kendall_modificado import mann_kendall_mod
from procedencia import sello

D = config.OUTPUT_DIR
COL_ERA5 = "ECMWF/ERA5_LAND/MONTHLY_AGGR"
ESCALA_M = 11132                  # la nativa de ERA5-Land (0.1 grados)
SERIE_REF = "resumen_anual_mapbiomas.csv"
CACHE = os.path.join(os.path.expanduser("~"), "suhi_oceanos_cache")
LOG = os.path.join(os.path.expanduser("~"), "humedad_bosque.log")

SHP_REGIONES = os.path.join(
    D, "data", "fuentes", "geoperu_regiones_naturales", "peru_regiones_",
    "peru_regiones_.shp")
MAIN_BAS_AMAZONAS = 6040007000    # HydroSHEDS: el id de cuenca principal
# Espesor de las cuatro capas de suelo de ERA5-Land, en cm. Se usan como pesos
# para componer la humedad de la zona de raices.
CAPAS_CM = (7.0, 21.0, 72.0, 189.0)

# Ventana "seca" por omision para las regiones grandes. Jun-sep es la seca de
# la llanura amazonica peruana (config.DRY_SEASON_MONTHS["loreto_ucayali"]), que
# es donde esta la mayor parte del area de la region natural Selva. Para cada
# CIUDAD se usa su propia seca subregional, no esta.
MESES_SECA_REGIONAL = tuple(config.DRY_SEASON_MONTHS["loreto_ucayali"])
# Tolerancia de simplificacion de la region Selva, en grados (~2,2 km): ver
# la cabecera de regiones().
SIMPLIFICA_REG = 0.02

VARIABLES = ["t2m_C", "td_C", "vpd_kPa", "hr_pct", "swvl_raiz_m3m3",
             "swvl1_m3m3", "aet_mm", "pet_mm", "precip_mm", "lai_alta"]


def log(msg, fp=LOG):
    print(msg, flush=True)
    try:
        with open(fp, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except OSError:
        pass                       # el log es una ayuda, no una dependencia


# ---------------------------------------------------------------------------
# geometrias
# ---------------------------------------------------------------------------
def a_ee(geom):
    """shapely en EPSG:4326 -> ee.Geometry plana (no geodesica)."""
    import ee
    import geopandas as gpd
    gj = json.loads(gpd.GeoSeries([geom], crs=4326).to_json())
    return ee.Geometry(gj["features"][0]["geometry"], proj="EPSG:4326",
                       geodesic=False)


def regiones(ciudades):
    """Las regiones de agregacion: lista de (nombre, ee.Geometry, nota, dict).

    DOS DECISIONES DE GEOMETRIA QUE HAY QUE DECLARAR
    ------------------------------------------------
    1. La region Selva se SIMPLIFICA a 0.02 grados (~2,2 km). Las peticiones de
       GEE llevan la geometria en el cuerpo y tienen un tope de 10 MB: el
       poligono original tiene 63 772 vertices y la peticion se rechazaba. A
       0.02 grados quedan 1 216 vertices, y 2,2 km es cinco veces mas fino que
       la celda de ERA5-Land (11 km), asi que no mueve ningun promedio.

    2. Para cada ciudad se usa la ENVOLVENTE CONVEXA de su mascara
       `bosque_ref_fijo.gpkg`, no la mascara misma. La mascara es un mosaico de
       miles de parches de 30 m (131 787 vertices en Iquitos) que simplificar no
       arregla, porque el problema es el numero de parches y no su detalle. Y a
       11 km de celda esa fragmentacion es irresoluble por construccion: las
       mascaras miden entre 7,7 km2 (Satipo) y 541 km2 (Puerto Maldonado), o
       sea entre una fraccion de celda y unas pocas celdas.
       La envolvente es, por tanto, el ENTORNO donde esta el bosque de
       referencia, no el bosque exacto: entre 421 y 1 595 km2 segun la ciudad.
       En ciudades como Satipo o La Merced, donde la mascara es de 8 km2 y la
       envolvente de 400-600, el valor "local" describe el entorno y no la
       mascara, y asi hay que leerlo. Las dos areas se guardan en la salida
       para que el lector pueda juzgarlo caso por caso.
    """
    import ee
    import geopandas as gpd

    out = []
    if os.path.isfile(SHP_REGIONES):
        reg = gpd.read_file(SHP_REGIONES, engine="pyogrio")
        sel = reg[reg["REG_DESC"].astype(str).str.strip().str.lower() == "selva"]
        if not sel.empty:
            g = sel.to_crs(4326).geometry.union_all().simplify(SIMPLIFICA_REG)
            out.append(("amazonia_peruana", a_ee(g),
                        "region natural Selva, GEOPERU peru_regiones_.shp "
                        "(la misma capa del criterio C1 del estudio), "
                        f"simplificada a {SIMPLIFICA_REG} grados", {}))
    else:
        log(f"  AVISO: no esta {SHP_REGIONES}; sin amazonia_peruana")

    cuenca = (ee.FeatureCollection("WWF/HydroSHEDS/v1/Basins/hybas_4")
              .filter(ee.Filter.eq("MAIN_BAS", MAIN_BAS_AMAZONAS)))
    out.append(("cuenca_amazonica", cuenca.geometry(2000),
                f"HydroSHEDS v1 hybas_4, MAIN_BAS={MAIN_BAS_AMAZONAS}", {}))

    for c in ciudades:
        fp = os.path.join(config.INTERIM_DIR, c, "bosque_ref_fijo.gpkg")
        if not os.path.isfile(fp):
            log(f"  AVISO: {c} sin bosque_ref_fijo.gpkg; se omite su local")
            continue
        g = gpd.read_file(fp, engine="pyogrio")
        m = g.to_crs(32718).geometry.union_all()
        out.append((f"bosque_{c}", a_ee(g.to_crs(4326).geometry.union_all()
                                       .convex_hull),
                    f"envolvente convexa de bosque_ref_fijo.gpkg de {c}",
                    {"area_mascara_km2": round(m.area / 1e6, 1),
                     "area_envolvente_km2": round(m.convex_hull.area / 1e6, 1)}))
    return out


# ---------------------------------------------------------------------------
# GEE
# ---------------------------------------------------------------------------
def deriva(im):
    """Imagen mensual de ERA5-Land -> las variables de humedad derivadas."""
    import ee
    t = im.select("temperature_2m").subtract(273.15).rename("t2m_C")
    td = im.select("dewpoint_temperature_2m").subtract(273.15).rename("td_C")
    # Tetens: es(T) en kPa. Es la aproximacion estandar de FAO-56; su error
    # frente a Goff-Gratch es < 0.1 % en el rango tropical.
    def es(x):
        return x.multiply(17.27).divide(x.add(237.3)).exp().multiply(0.6108)
    es_t, es_td = es(t), es(td)
    vpd = es_t.subtract(es_td).rename("vpd_kPa")
    hr = es_td.divide(es_t).multiply(100).rename("hr_pct")
    pesos = ee.Image.constant(list(CAPAS_CM)).divide(sum(CAPAS_CM))
    swvl = (im.select(["volumetric_soil_water_layer_1",
                       "volumetric_soil_water_layer_2",
                       "volumetric_soil_water_layer_3",
                       "volumetric_soil_water_layer_4"])
            .multiply(pesos).reduce(ee.Reducer.sum())
            .rename("swvl_raiz_m3m3"))
    swvl1 = im.select("volumetric_soil_water_layer_1").rename("swvl1_m3m3")
    # En ERA5 la evaporacion es NEGATIVA hacia arriba y viene en m de agua. Se
    # pasa a mm positivos para que "mas evaporacion" sea un numero mayor.
    aet = im.select("total_evaporation_sum").multiply(-1000).rename("aet_mm")
    pet = im.select("potential_evaporation_sum").multiply(-1000).rename("pet_mm")
    pre = im.select("total_precipitation_sum").multiply(1000).rename("precip_mm")
    lai = im.select("leaf_area_index_high_vegetation").rename("lai_alta")
    return (t.addBands([td, vpd, hr, swvl, swvl1, aet, pet, pre, lai])
            .toFloat())


def baja_anio(anio, fc_regiones, log=log):
    """Las 12 medias mensuales de cada region, en UNA sola peticion a GEE.

    Los doce meses se apilan como BANDAS de una sola imagen (m01_vpd_kPa,
    m02_vpd_kPa, ...) y se hace UNA reduccion sobre todas las regiones. La
    alternativa -mapear los doce meses y reducir doce veces- obliga a GEE a
    resolver doce veces la interseccion de cada region con la malla, y en las
    pruebas no acababa: la cuenca del Amazonas son ~49 000 celdas de ERA5-Land.

    Con 14 regiones y 12 meses, la version ingenua (una peticion por region y
    mes) serian ~7 000 peticiones; esto son 42, una por ano.
    """
    import ee
    col = ee.ImageCollection(COL_ERA5)
    bandas, meses_vivos = [], []
    for m in range(1, 13):
        ini = ee.Date.fromYMD(anio, m, 1)
        sub = col.filterDate(ini, ini.advance(1, "month"))
        meses_vivos.append(sub.size())
        im = deriva(ee.Image(sub.first()))
        bandas.append(im.rename([f"m{m:02d}_{v}" for v in VARIABLES]))
    # Los meses que aun no existen en la coleccion dan una imagen vacia; el
    # recuento de imagenes por mes se baja aparte para saber cuales son.
    vivos = ee.List(meses_vivos).getInfo()
    idx = [i for i, n in enumerate(vivos) if n]
    if not idx:
        return []
    apilada = ee.Image(bandas[idx[0]])
    for i in idx[1:]:
        apilada = apilada.addBands(bandas[i])

    got = (apilada.reduceRegions(collection=fc_regiones,
                                 reducer=ee.Reducer.mean(),
                                 scale=ESCALA_M)
           .getInfo())
    filas = []
    for ft in got["features"]:
        p = ft["properties"]
        for i in idx:
            m = i + 1
            f = {"region": p["region"], "anio": anio, "mes": m,
                 "n_celdas_era5": None}  # se cuenta aparte, no por mes
            for v in VARIABLES:
                f[v] = p.get(f"m{m:02d}_{v}")
            filas.append(f)
    return filas


def celdas_por_region(fc_regiones):
    """Numero de celdas de ERA5-Land que caen en cada region.

    Se mide UNA vez y no en cada ano: es una propiedad de la geometria y de la
    malla, no del tiempo. Es la cifra que permite juzgar si un valor "local"
    descansa en tres celdas o en tres mil.
    """
    import ee
    im = (ee.ImageCollection(COL_ERA5).filterDate("2005-07-01", "2005-08-01")
          .first().select("temperature_2m"))
    got = (im.reduceRegions(collection=fc_regiones,
                            reducer=ee.Reducer.count(), scale=ESCALA_M)
           .getInfo())
    return {ft["properties"]["region"]: ft["properties"].get("count")
            for ft in got["features"]}


def serie_mensual(anios, fc_regiones, log=log):
    """Reanudable: cachea por ano en el disco LOCAL (~), no en el NAS."""
    os.makedirs(CACHE, exist_ok=True)
    filas = []
    for y in anios:
        fcache = os.path.join(CACHE, f"era5_humedad_{y}.json")
        if os.path.isfile(fcache):
            with open(fcache, encoding="utf-8") as f:
                filas.extend(json.load(f))
            continue
        try:
            d = baja_anio(y, fc_regiones)
        except Exception as e:                               # noqa: BLE001
            log(f"  ERA5 {y}: fallo ({str(e)[:110]})")
            continue
        if not d:
            continue
        meses = len({r["mes"] for r in d})
        if meses == 12:
            with open(fcache, "w", encoding="utf-8") as f:
                json.dump(d, f)
        filas.extend(d)
        log(f"  ERA5 {y}: {meses} meses x {len({r['region'] for r in d})} "
            "regiones")
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
def agrega_anual(m, meses_ciudad):
    """Mensual -> anual, en dos ventanas: todo el ano y la estacion seca.

    Se exige el mes COMPLETO de la ventana: un ano con cuatro de los seis meses
    de seca no es comparable con uno que tenga los seis, y mezclarlos
    introduciria una varianza que no es climatica.
    """
    filas = []
    for (reg, y), q in m.groupby(["region", "anio"]):
        ciudad = reg[len("bosque_"):] if reg.startswith("bosque_") else None
        seca = (tuple(meses_ciudad.get(ciudad, MESES_SECA_REGIONAL))
                if ciudad else MESES_SECA_REGIONAL)
        for vent, meses in (("anual", tuple(range(1, 13))), ("seca", seca)):
            w = q[q.mes.isin(meses)]
            f = {"region": reg, "ciudad": ciudad, "anio": int(y),
                 "ventana": vent, "meses": "-".join(str(x) for x in meses),
                 "n_meses": int(len(w))}
            completo = len(w) == len(meses)
            for v in VARIABLES:
                f[v] = float(w[v].mean()) if completo else np.nan
            # Fraccion evaporativa: cociente de las MEDIAS, no media de
            # cocientes (ver cabecera).
            f["ef_aet_pet"] = (f["aet_mm"] / f["pet_mm"]
                               if completo and f["pet_mm"] else np.nan)
            filas.append(f)
    return pd.DataFrame(filas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=D)
    ap.add_argument("--anios", nargs=2, type=int, default=[1985, 2026])
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    anios = list(range(a.anios[0], a.anios[1] + 1))

    import ee
    ee.Initialize(project=config.GEE_PROJECT)

    ciudades = config.ciudades_estudio(SERIE_REF)
    log(f"Humedad del bosque — {len(ciudades)} ciudades de la serie "
        f"{SERIE_REF}, anos {anios[0]}-{anios[-1]}")
    regs = regiones(ciudades)
    fc = ee.FeatureCollection([ee.Feature(g, {"region": n})
                               for n, g, _, _ in regs])
    log(f"{len(regs)} regiones de agregacion: "
        + ", ".join(n for n, _, _, _ in regs[:3]) + ", ...")

    # area real de cada region, calculada y no supuesta
    areas = {}
    for n, g, _, extra in regs:
        try:
            areas[n] = round(float(g.area(2000).divide(1e6).getInfo()), 1)
        except Exception:                                    # noqa: BLE001
            areas[n] = None
    detalle_ciudad = {n: e for n, _, _, e in regs if e}
    log(f"  amazonia_peruana {areas.get('amazonia_peruana')} km2 · "
        f"cuenca_amazonica {areas.get('cuenca_amazonica')} km2")

    m = serie_mensual(anios, fc)
    if m.empty:
        log("ERROR: no se bajo ningun mes. Aborta.")
        return 2
    m = m.sort_values(["region", "anio", "mes"])
    fp_m = os.path.join(a.salida, "humedad_bosque_mensual.csv")
    m.to_csv(fp_m, index=False, encoding="utf-8")
    log(f"\nmensual: {len(m)} filas · {m.region.nunique()} regiones · "
        f"{m.anio.min()}-{m.anio.max()}")

    meses_ciudad = {c: config.DRY_SEASON_MONTHS[
        config.CITY_SUBREGION.get(c, config.DEFAULT_SUBREGION)]
        for c in ciudades}
    anual = agrega_anual(m, meses_ciudad)
    fp_a = os.path.join(a.salida, "humedad_bosque_anual.csv")
    anual.round(5).to_csv(fp_a, index=False, encoding="utf-8")

    res = {"coleccion": COL_ERA5, "escala_m": ESCALA_M,
           "variable_principal": "vpd_kPa",
           "areas_km2": areas,
           "regiones": {n: nota for n, _, nota, _ in regs},
           "areas_mascara_vs_envolvente": detalle_ciudad,
           "capas_suelo_cm": list(CAPAS_CM),
           "meses_seca_regional": list(MESES_SECA_REGIONAL),
           "meses_seca_por_ciudad": {k: list(v) for k, v in
                                     meses_ciudad.items()}}

    # celdas de ERA5 por region: lo que de verdad hay detras de cada numero
    try:
        cel = celdas_por_region(fc)
    except Exception as e:                                   # noqa: BLE001
        log(f"  no se pudo contar celdas: {str(e)[:80]}")
        cel = {}
    res["celdas_era5_por_region"] = cel
    log("\nCeldas de ERA5-Land por region. Las ventanas de bosque son de pocas "
        "celdas:\nsu valor es de reanalisis grueso, y asi se declara.")
    for k, v in sorted(cel.items(), key=lambda x: -(x[1] or 0)):
        log(f"   {k:28} {v}")

    # ------------------------------------------------ tendencias
    log("\nTENDENCIAS (Mann-Kendall modificado, Hamed-Rao), ventana seca")
    log(f"   {'region':28} {'variable':16} {'Sen/decada':>11} {'p_hr':>8} "
        f"{'n':>4}  veredicto")
    res["tendencias_seca"] = {}
    for reg in sorted(anual.region.unique()):
        q = anual[(anual.region == reg) & (anual.ventana == "seca")]
        for v in ("vpd_kPa", "swvl_raiz_m3m3", "ef_aet_pet", "precip_mm",
                  "t2m_C"):
            w = q[["anio", v]].dropna()
            if len(w) < 10:
                continue
            mk = mann_kendall_mod(w.anio.to_numpy(float),
                                  w[v].to_numpy(float), min_n=10)
            if mk["sen_C_decada"] is None:
                continue
            res["tendencias_seca"][f"{reg}|{v}"] = mk
            if reg in ("amazonia_peruana", "cuenca_amazonica"):
                sig = ("significativa" if mk["p_hr"] < 0.05
                       else "no significativa")
                log(f"   {reg:28} {v:16} {mk['sen_C_decada']:+11.4f} "
                    f"{mk['p_hr']:8.4f} {mk['n']:4d}  {sig}")
    nsig = sum(1 for k, v in res["tendencias_seca"].items()
               if k.endswith("|vpd_kPa") and v.get("p_hr") is not None
               and v["p_hr"] < 0.05)
    nt = sum(1 for k in res["tendencias_seca"] if k.endswith("|vpd_kPa"))
    log(f"   VPD en seca: {nsig} de {nt} regiones con tendencia significativa")

    # ------------------------------------------------ control contra la literatura
    # Un indicador de estres hidrico que no reconozca las sequias amazonicas
    # DOCUMENTADAS no sirve, por muy bien construido que este. Este control no
    # es un resultado: es la comprobacion de que la variable mide lo que dice.
    # Los anos y su motor son los mismos de build_enso_atlantico.py, tomados
    # de Marengo et al. 2008 y 2011, Zeng et al. 2008 y Espinoza et al. 2024.
    SEQUIAS = {1998: "Pacífico", 2005: "Atlántico", 2010: "ambos",
               2016: "Pacífico", 2023: "ambos", 2024: "Atlántico"}
    q = anual[(anual.region == "cuenca_amazonica")
              & (anual.ventana == "seca")].dropna(subset=["vpd_kPa"])
    if len(q) >= 20:
        q = q.copy()
        q["rango_vpd"] = q.vpd_kPa.rank(ascending=False).astype(int)
        log("\nCONTROL: ¿reconoce la variable las sequías documentadas?")
        log(f"   {'año':>5} {'motor':10} {'VPD':>7} {'rango':>6} de "
            f"{len(q)} años  {'precip':>8} {'AET/PET':>8}")
        ctrl = {}
        for y, motor in sorted(SEQUIAS.items()):
            w = q[q.anio == y]
            if w.empty:
                continue
            r = w.iloc[0]
            log(f"   {y:5d} {motor:10} {r.vpd_kPa:7.3f} {int(r.rango_vpd):6d}"
                f"            {r.precip_mm:8.1f} {r.ef_aet_pet:8.3f}")
            ctrl[str(y)] = {"motor_literatura": motor,
                            "vpd_kPa": round(float(r.vpd_kPa), 3),
                            "rango_vpd": int(r.rango_vpd),
                            "de_n_anios": int(len(q)),
                            "precip_mm": round(float(r.precip_mm), 1),
                            "ef_aet_pet": round(float(r.ef_aet_pet), 3)}
        res["control_sequias_documentadas"] = ctrl
        rangos = [v["rango_vpd"] for v in ctrl.values()]
        if rangos:
            res["control_sequias_documentadas"]["_resumen"] = {
                "n_sequias": len(rangos), "rango_mediano": int(np.median(rangos)),
                "n_en_el_decil_superior": int(sum(
                    1 for r in rangos if r <= max(len(q) // 10, 1)))}
            log(f"   rango mediano de las {len(rangos)} sequías documentadas: "
                f"{int(np.median(rangos))} de {len(q)}. Un indicador que no "
                "las pusiera\n   arriba no serviría, por bien construido que "
                "estuviera.")

    # ------------------------------------------------ regional vs local
    log("\nLO REGIONAL Y LO LOCAL: ¿miden lo mismo?")
    log("   Si el VPD de la ventana de bosque de cada ciudad copia el de la\n"
        "   cuenca, 'local' y 'regional' son la misma variable y no se podra\n"
        "   atribuir nada a una u otra. Spearman sobre la seca, y tambien sin\n"
        "   tendencia, que es lo que de verdad importa.")
    res["regional_vs_local"] = {}
    base = anual[(anual.region == "cuenca_amazonica")
                 & (anual.ventana == "seca")].set_index("anio")
    perua = anual[(anual.region == "amazonia_peruana")
                  & (anual.ventana == "seca")].set_index("anio")

    def sin_tend(y, v):
        mk = np.isfinite(v)
        if mk.sum() < 10:
            return v
        b, a0 = np.polyfit(y[mk], v[mk], 1)
        return v - (a0 + b * y)

    log(f"   {'ciudad':18} {'rho vs cuenca':>14} {'sin tend.':>10} "
        f"{'rho vs Peru':>12} {'sin tend.':>10}")
    for c in ciudades:
        q = anual[(anual.region == f"bosque_{c}")
                  & (anual.ventana == "seca")].set_index("anio")
        if q.empty:
            continue
        fila = {}
        for nom, ref in (("cuenca", base), ("amazonia_peruana", perua)):
            if ref.empty:
                continue
            j = q[["vpd_kPa"]].join(ref[["vpd_kPa"]], rsuffix="_ref").dropna()
            if len(j) < 10:
                continue
            r, p = stats.spearmanr(j.vpd_kPa, j.vpd_kPa_ref)
            yv = j.index.to_numpy(float)
            rd, pdd = stats.spearmanr(sin_tend(yv, j.vpd_kPa.to_numpy(float)),
                                      sin_tend(yv,
                                               j.vpd_kPa_ref.to_numpy(float)))
            fila[nom] = {"rho": round(float(r), 3), "p": round(float(p), 5),
                         "rho_sin_tendencia": round(float(rd), 3),
                         "p_sin_tendencia": round(float(pdd), 5),
                         "n": int(len(j))}
        res["regional_vs_local"][c] = fila
        cu = fila.get("cuenca", {})
        pe = fila.get("amazonia_peruana", {})
        log(f"   {c:18} {cu.get('rho', float('nan')):+14.3f} "
            f"{cu.get('rho_sin_tendencia', float('nan')):+10.3f} "
            f"{pe.get('rho', float('nan')):+12.3f} "
            f"{pe.get('rho_sin_tendencia', float('nan')):+10.3f}")

    rs = [v["cuenca"]["rho_sin_tendencia"] for v in
          res["regional_vs_local"].values() if "cuenca" in v]
    if rs:
        res["resumen_regional_vs_local"] = {
            "rho_sin_tendencia_mediana": round(float(np.median(rs)), 3),
            "rho_sin_tendencia_min": round(float(np.min(rs)), 3),
            "rho_sin_tendencia_max": round(float(np.max(rs)), 3),
            "n_ciudades": len(rs)}
        log(f"\n   mediana del rho sin tendencia (local vs cuenca): "
            f"{np.median(rs):+.3f} "
            f"[{np.min(rs):+.3f}, {np.max(rs):+.3f}] en {len(rs)} ciudades")

    with open(os.path.join(a.salida, "humedad_bosque.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1,
                  default=lambda o: None if o is None else float(o))

    doc = {"producto": "humedad_bosque",
           "descripcion": "estado hidrico del bosque amazonico (VPD, humedad "
                          "de suelo, fraccion evaporativa) a escala regional y "
                          "en la ventana de bosque de referencia de cada "
                          "ciudad",
           "fuentes": {"era5_land": {
               "coleccion_gee": COL_ERA5, "escala_m": ESCALA_M,
               "nota": "reanalisis SOLO TERRESTRE, mensual; la humedad de "
                       "suelo es variable de modelo, el VPD se deriva de T2m y "
                       "Td2m asimilados"}},
           "geometrias": {n: nota for n, _, nota, _ in regs},
           "areas_km2": areas,
           "variable_principal": "vpd_kPa (Tetens; es(T2m) - es(Td2m))",
           "salidas": ["humedad_bosque_mensual.csv",
                       "humedad_bosque_anual.csv", "humedad_bosque.json"]}
    doc.update(sello("build_humedad_bosque.py", argv=sys.argv,
                     insumos=[SHP_REGIONES],
                     parametros={"anios": a.anios, "escala_m": ESCALA_M,
                                 "capas_suelo_cm": list(CAPAS_CM),
                                 "meses_seca_regional":
                                     list(MESES_SECA_REGIONAL),
                                 "main_bas_amazonas": MAIN_BAS_AMAZONAS}))
    with open(os.path.join(a.salida, "humedad_bosque_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    log(f"\n-> {fp_m}\n-> {fp_a}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
