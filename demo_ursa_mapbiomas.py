"""DEMO: el metodo de islas de calor de URSA (BID) frente al nuestro, y por que
la diferencia es de REFERENCIA y no de producto de cobertura.

URSA (https://github.com/EL-BID/URSA, GPL-3.0) es la herramienta del BID para
planificacion urbana con datos satelitales. Su modulo de islas de calor
(`ursa/heat_islands.py`, `ursa/world_cover.py`) define:

  urbano  = ESA WorldCover v200 clase 50 (construido)
  rural   = NO urbano, a mas de 500 m de cualquier pixel urbano (focalMax
            circular de 500 m, negado), excluyendo nieve (70) y agua (80)
  LST     = media de LANDSAT/LC08/C02/T1_L2, banda ST_B10, ano natural 2022,
            enmascarando por bits 1 (dilated cloud), 3 (cloud) y 4 (shadow) de
            QA_PIXEL; conversion DN*0.00341802 + 149 - 273.15
  ICU     = LST - media(LST | rural), por pixel
  clases  = 7 categorias a +-0,5 / 1,5 / 2,5 sigma, donde sigma es la desviacion
            tipica de la LST (no de la ICU) sobre TODO el bbox

Su referencia es por tanto de COMPOSICION MIXTA (cultivo, pasto, matorral,
bosque, lo que haya) y CONTIGUA, a un solo anillo de 500 m. Liu et al. (2023,
doi 10.1016/j.rse.2023.113735) prueban siete delimitaciones de referencia no
urbana sobre 281 ciudades chinas: la eleccion altera el valor de la SUHI en el
74 % de las ciudades y su naturaleza -isla de calor o de frio- en el 8 %. De sus
siete metodos, el suburbio contiguo (su Metodo 4) es el que declaran NO
recomendable en general, por producir de 2,7 a 4,5 veces mas tendencias
descendentes significativas mal estimadas; el optimo relativo es el suburbio
exterior (octavo anillo equiarea) con las interferencias excluidas.

DISENO DEL DEMO (tres brazos, misma ciudad, mismo ano, MISMA imagen de LST):

  A. ursa_worldcover : URSA tal cual esta en su repositorio.
  B. ursa_mapbiomas  : la GEOMETRIA de URSA (todo lo no urbano a mas de 500 m,
                       promediado) leyendo MapBiomas Peru C4 del ano, no
                       WorldCover.
  C. nuestro         : urbano = clase 24 de MapBiomas (impermeable_t); referencia
                       = clase 3 (bosque de tierra firme) del mismo ano, a mas de
                       500 m del urbano, dentro de la banda altitudinal de +-150 m
                       sobre la elevacion media urbana y con pendiente <= 15 deg;
                       mediana, no media.

A - B aisla el efecto del PRODUCTO de cobertura, porque la geometria no cambia.
B - C aisla el efecto de la DEFINICION DE REFERENCIA, porque el producto no
cambia. Los tres brazos se calculan tambien con media y con mediana, de modo que
el efecto del ESTIMADOR queda separado del de la referencia.

El brazo A se evalua sobre el bbox del AOI, que es lo que URSA usa; B tambien,
para que A-B sea limpio; C se evalua sobre nuestro AOI. Se reporta ademas B
sobre el AOI para medir cuanto aporta el cambio de soporte espacial.

Diagnostico adicional: la composicion de la referencia de B por clase MapBiomas,
con su superficie y su LST media. Es la cifra que explica el resto.

Uso:
    python demo_ursa_mapbiomas.py --ciudades pucallpa tarapoto
    python demo_ursa_mapbiomas.py --ciudades pucallpa --anio 2022

Salida: <OUTPUT_DIR>/demo_ursa/demo_ursa_<anio>.json y .csv
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os

import ee

import config
from suhi_gee import gee_common as G

print = functools.partial(print, flush=True)

# --- constantes de URSA, leidas de su codigo -------------------------------
URSA_COL = "LANDSAT/LC08/C02/T1_L2"
URSA_BANDA = "ST_B10"
URSA_MULT = 0.00341802
URSA_OFFSET = 149 - 273.15
URSA_WC = "ESA/WorldCover/v200"
URSA_WC_URBANO = 50
URSA_WC_NIEVE = 70
URSA_WC_AGUA = 80
URSA_RING_M = 500          # focalMax(radius=500, units="meters", kernelType="circle")
URSA_ANIO = 2022           # pages/suhi.py: YEAR = 2022, SEASON = "Qall"

MB_AGUA = 33               # equivalente de la clase 80 de WorldCover
MAX_PIXELS = int(1e10)


def lst_ursa(bbox: ee.Geometry, anio: int) -> ee.Image:
    """La LST de URSA, replicada: media anual de LC08 ST_B10 en grados C.

    Reproduce `ursa.heat_islands.get_lst`: fmask por bits 1/3/4 de QA_PIXEL,
    reductor MEDIA sobre todas las escenas del ano natural, y la proyeccion
    nativa de la primera imagen fijada como proyeccion por defecto.
    """
    col = (ee.ImageCollection(URSA_COL)
           .filterDate("%d-01-01" % anio, "%d-12-31" % anio)
           .filterBounds(bbox))

    def fmask(img):
        qa = img.select("QA_PIXEL")
        m = qa.bitwiseAnd(1 << 1).eq(0)
        m = m.And(qa.bitwiseAnd(1 << 3).eq(0))
        m = m.And(qa.bitwiseAnd(1 << 4).eq(0))
        return img.updateMask(m)

    proj = col.first().projection()
    lst = (col.map(fmask).select(URSA_BANDA).reduce(ee.Reducer.mean())
           .multiply(URSA_MULT).add(URSA_OFFSET)
           .rename("lst").setDefaultProjection(proj))
    return lst, col.size()


def _fmask(img: ee.Image) -> ee.Image:
    """La mascara de nubes de URSA: bits 1, 3 y 4 de QA_PIXEL."""
    qa = img.select("QA_PIXEL")
    m = qa.bitwiseAnd(1 << 1).eq(0)
    m = m.And(qa.bitwiseAnd(1 << 3).eq(0))
    m = m.And(qa.bitwiseAnd(1 << 4).eq(0))
    return img.updateMask(m)


def lst_ciudad_viva(bbox: ee.Geometry, y0: int = 2020, y1: int = 2025,
                    meses: tuple = (8, 10)) -> tuple:
    """La LST del informe de Jaen (Ciudad Viva y MITIGA, 2026).

    Difiere de la de URSA en tres cosas declaradas en ese informe: usa Landsat
    7, 8 y 9 en vez de solo el 8; compone por MEDIANA en vez de por media; y la
    ventana es la estacion de agosto a octubre acumulada de 2020 a 2025, no un
    ano natural. La banda termica del Landsat 7 en Coleccion 2 nivel 2 es ST_B6;
    la de los otros dos, ST_B10. Los factores de escala son los mismos.
    """
    def _col(cid, banda):
        return (ee.ImageCollection(cid)
                .filterDate("%d-01-01" % y0, "%d-12-31" % y1)
                .filter(ee.Filter.calendarRange(meses[0], meses[1], "month"))
                .filterBounds(bbox)
                .map(_fmask)
                .select([banda], ["st"]))

    col = (_col(config.COL_L7, "ST_B6")
           .merge(_col(config.COL_L8, "ST_B10"))
           .merge(_col(config.COL_L9, "ST_B10")))
    proj = ee.ImageCollection(config.COL_L8).filterBounds(bbox).first().projection()
    lst = (col.median().multiply(URSA_MULT).add(URSA_OFFSET)
           .rename("lst").setDefaultProjection(proj))
    return lst, col.size()


def mascaras_ciudad_viva(bbox: ee.Geometry, y0: int = 2020,
                         y1: int = 2025) -> dict:
    """Las mascaras del informe de Jaen: Dynamic World ACUMULADO.

    Reclasifican DW en agua, urbano y resto, y acumulan el urbano de forma
    irreversible: un pixel que fue urbano alguna vez sigue siendo urbano. El
    rural conserva la regla de URSA, el anillo de 500 m y la exclusion del agua.

    OJO: esto depende de Dynamic World a proposito, porque es el metodo AJENO
    que se esta replicando. Ningun dato del estudio puede salir de aqui.
    """
    dw = (ee.ImageCollection(config.COL_DW)
          .filterDate("%d-01-01" % y0, "%d-12-31" % y1)
          .filterBounds(bbox).select("label"))
    urb = dw.map(lambda i: i.eq(6).rename("u")).max().clip(bbox)
    agua = dw.map(lambda i: i.eq(0).rename("w")).mode().clip(bbox)
    rur = anillo_ursa(urb).And(agua.Not())
    return {"urbano": urb.selfMask(), "rural": rur.selfMask(),
            "label": dw.mode().clip(bbox)}


def anillo_ursa(urbano: ee.Image) -> ee.Image:
    """El complemento del anillo de 500 m de URSA (`ursa.world_cover.get_masks`).

    URSA hace focalMax circular de 500 m sobre el urbano y lo niega, sin pasar
    escala explicita. Aqui se replica igual.
    """
    return (urbano.unmask(0)
            .focalMax(radius=URSA_RING_M, units="meters", kernelType="circle")
            .Not())


def mascaras_worldcover(bbox: ee.Geometry) -> dict:
    """Urbano y rural de URSA, con ESA WorldCover v200 (clase 50)."""
    wc = ee.ImageCollection(URSA_WC).first().clip(bbox)
    urb = wc.eq(URSA_WC_URBANO)
    rur = anillo_ursa(urb)
    sin_nieve = wc.neq(URSA_WC_NIEVE)
    sin_agua = wc.neq(URSA_WC_AGUA)
    no_deseado = sin_nieve.And(sin_agua)
    return {"urbano": urb.selfMask(), "rural": rur.And(no_deseado).selfMask(),
            "label": wc}


def mascaras_mapbiomas_geom_ursa(bbox: ee.Geometry, anio: int) -> dict:
    """La geometria de URSA leyendo MapBiomas C4: urbano = 24, rural = el resto.

    Unico cambio frente a `mascaras_worldcover`: el producto de cobertura. El
    anillo de 500 m, la exclusion del agua y el caracter mixto de la referencia
    se conservan.
    """
    lab = (ee.Image(config.COL_MAPBIOMAS).select("classification_%d" % anio)
           .toByte().clip(bbox))
    urb = lab.eq(config.MB_URBAN_CLASS)
    rur = anillo_ursa(urb).And(lab.neq(MB_AGUA)).And(lab.gt(0))
    return {"urbano": urb.selfMask(), "rural": rur.selfMask(), "label": lab}


def urbano_max_mb(region: ee.Geometry) -> ee.Image:
    """Union de las mascaras urbanas MapBiomas de toda la serie (urbano_max_mb).

    `build_bosque_ref_anual.py` ancla el dominio de la referencia en esta
    envolvente de 1985-2025, no en el urbano del ano t: la banda altitudinal y
    el anillo de exclusion se definen sobre la mancha de cuatro decenios.
    """
    img = ee.Image(config.COL_MAPBIOMAS)
    anios = list(range(config.MAPBIOMAS_YEAR_START, config.MAPBIOMAS_YEAR_END + 1))
    col = ee.ImageCollection([
        img.select("classification_%d" % y).eq(config.MB_URBAN_CLASS).rename("urb")
        for y in anios])
    return col.max().clip(region)


def mascaras_nuestras(aoi: ee.Geometry, anio: int) -> dict:
    """Nuestra definicion, la de `build_bosque_ref_anual.py`.

    urbano     = clase 24 del ano (impermeable_t, el numerador del estudio)
    referencia = clases 3 y 6 del ano t -el conjunto `amplia`: excluir la 6
                 vacia la referencia en la llanura, donde la varzea es el bosque
                 dominante- dentro del DOMINIO geometrico, que es la banda de
                 +-REF_BANDA_ELEV_M sobre la elevacion MEDIANA de urbano_max_mb,
                 con pendiente < REF_SLOPE_MAX_DEG y fuera del anillo de
                 URBAN_EDGE_BUFFER_M alrededor de esa misma envolvente.
    """
    lab = (ee.Image(config.COL_MAPBIOMAS).select("classification_%d" % anio)
           .toByte().clip(aoi))
    urb = lab.eq(config.MB_URBAN_CLASS)
    umax = urbano_max_mb(aoi)

    dem = ee.ImageCollection(config.COL_DEM).select("DEM").mosaic()
    pend = ee.Terrain.slope(dem.setDefaultProjection("EPSG:4326", None, 30))
    elev_urb = ee.Number(dem.updateMask(umax.selfMask()).reduceRegion(
        ee.Reducer.median(), aoi, config.SCALE_LANDSAT,
        maxPixels=MAX_PIXELS, bestEffort=True).values().get(0))

    banda = (dem.gte(elev_urb.subtract(config.REF_BANDA_ELEV_M))
             .And(dem.lte(elev_urb.add(config.REF_BANDA_ELEV_M))))
    anillo = (umax.unmask(0)
              .focalMax(radius=config.URBAN_EDGE_BUFFER_M, units="meters",
                        kernelType="circle").Not())
    bosque = lab.eq(config.MB_FOREST_CLASS).Or(lab.eq(6))
    ref = (bosque.And(anillo).And(banda)
           .And(pend.lt(config.REF_SLOPE_MAX_DEG)))
    return {"urbano": urb.selfMask(), "rural": ref.selfMask(), "label": lab,
            "elev_urb_m": elev_urb}


def dominio_geometrico(region: ee.Geometry, con_banda: bool,
                       con_pendiente: bool) -> ee.Image:
    """El dominio geometrico, por piezas, para la ESCALERA de filtros.

    Permite anadir un filtro cada vez y atribuir la diferencia a ese filtro y no
    a varios a la vez. Siempre va anclado en urbano_max_mb, como el del estudio.
    """
    umax = urbano_max_mb(region)
    d = (umax.unmask(0).focalMax(radius=config.URBAN_EDGE_BUFFER_M,
                                 units="meters", kernelType="circle").Not())
    dem = ee.ImageCollection(config.COL_DEM).select("DEM").mosaic()
    if con_banda:
        e = ee.Number(dem.updateMask(umax.selfMask()).reduceRegion(
            ee.Reducer.median(), region, config.SCALE_LANDSAT,
            maxPixels=MAX_PIXELS, bestEffort=True).values().get(0))
        d = d.And(dem.gte(e.subtract(config.REF_BANDA_ELEV_M))
                  .And(dem.lte(e.add(config.REF_BANDA_ELEV_M))))
    if con_pendiente:
        pend = ee.Terrain.slope(dem.setDefaultProjection("EPSG:4326", None, 30))
        d = d.And(pend.lt(config.REF_SLOPE_MAX_DEG))
    return d


def escalera(region: ee.Geometry, anio: int) -> list:
    """Los pasos entre la referencia de URSA y la nuestra, uno por filtro.

    B0  no urbano, sin agua, anillo sobre urbano_max   (frente a B solo cambia
                                                        el ancla del anillo)
    B2  B0 + banda altitudinal de +-REF_BANDA_ELEV_M
    B3  B2 + pendiente < REF_SLOPE_MAX_DEG
    C   B3 + exigir bosque (clases 3 y 6) del ano t    = nuestra referencia

    Cada paso se mide contra el anterior, de modo que la distancia entre la
    referencia de URSA y la nuestra queda repartida entre altitud, pendiente y
    composicion de la cobertura, en vez de quedar como un unico numero opaco.
    """
    lab = (ee.Image(config.COL_MAPBIOMAS).select("classification_%d" % anio)
           .toByte().clip(region))
    urb = lab.eq(config.MB_URBAN_CLASS)
    no_urb = urb.Not().And(lab.neq(MB_AGUA)).And(lab.gt(0))
    bosque = lab.eq(config.MB_FOREST_CLASS).Or(lab.eq(6))

    d0 = dominio_geometrico(region, False, False)
    d2 = dominio_geometrico(region, True, False)
    d3 = dominio_geometrico(region, True, True)
    pasos = [("B0_anillo_urbano_max", no_urb.And(d0)),
             ("B2_mas_banda_altitudinal", no_urb.And(d2)),
             ("B3_mas_pendiente", no_urb.And(d3)),
             ("C_mas_exigir_bosque", bosque.And(d3))]
    return [(n, {"urbano": urb.selfMask(), "rural": m.selfMask(), "label": lab})
            for n, m in pasos]


def stats(lst: ee.Image, mask: ee.Image, region: ee.Geometry) -> dict:
    """Media, mediana, desviacion tipica y recuento de la LST bajo una mascara."""
    red = (ee.Reducer.mean()
           .combine(ee.Reducer.median(), sharedInputs=True)
           .combine(ee.Reducer.stdDev(), sharedInputs=True)
           .combine(ee.Reducer.count(), sharedInputs=True))
    return lst.updateMask(mask).reduceRegion(
        red, region, config.SCALE_LANDSAT, maxPixels=MAX_PIXELS,
        bestEffort=True, tileScale=16).getInfo()


def brazo(nombre: str, lst: ee.Image, m: dict, region: ee.Geometry,
          area_px_m2: float) -> dict:
    u = stats(lst, m["urbano"], region)
    r = stats(lst, m["rural"], region)
    out = {"brazo": nombre}
    for k, d in (("urb", u), ("ref", r)):
        out["%s_media_C" % k] = d.get("lst_mean")
        out["%s_mediana_C" % k] = d.get("lst_median")
        out["%s_px" % k] = d.get("lst_count")
        out["%s_km2" % k] = (d.get("lst_count") or 0) * area_px_m2 / 1e6
    if out["urb_media_C"] is not None and out["ref_media_C"] is not None:
        out["suhi_media_C"] = out["urb_media_C"] - out["ref_media_C"]
    else:
        out["suhi_media_C"] = None
    if out["urb_mediana_C"] is not None and out["ref_mediana_C"] is not None:
        out["suhi_mediana_C"] = out["urb_mediana_C"] - out["ref_mediana_C"]
    else:
        out["suhi_mediana_C"] = None
    # El respaldo de URSA (`get_temps`): si la referencia no es al menos 0,5 C
    # mas fria que el urbano, sustituye la media rural por el percentil 5 de la
    # LST urbana. Se declara si se habria disparado.
    if out["urb_media_C"] is not None and out["ref_media_C"] is not None:
        d = out["urb_media_C"] - out["ref_media_C"]
        out["respaldo_ursa_se_dispara"] = bool(d < 0.5)
    return out


def composicion_referencia(lst: ee.Image, m: dict, region: ee.Geometry,
                           area_px_m2: float) -> list:
    """Clases MapBiomas que componen la referencia mixta, con su LST media.

    Es el diagnostico que explica la diferencia entre brazos: si la referencia
    de URSA esta dominada por mosaico agropecuario y pasto, su temperatura no es
    la del dosel.
    """
    lab = m["label"].updateMask(m["rural"]).rename("clase")
    img = lst.updateMask(m["rural"]).addBands(lab)
    fc = img.reduceRegion(
        ee.Reducer.mean().combine(ee.Reducer.count(), sharedInputs=True)
        .group(groupField=1, groupName="clase"),
        region, config.SCALE_LANDSAT, maxPixels=MAX_PIXELS,
        bestEffort=True, tileScale=16).getInfo()
    filas = []
    for g in (fc.get("groups") or []):
        c = int(g["clase"])
        filas.append({"clase": c, "nombre": config.MB_NAMES.get(c, "?"),
                      "lst_media_C": g.get("mean"),
                      "px": g.get("count"),
                      "km2": (g.get("count") or 0) * area_px_m2 / 1e6})
    tot = sum(f["px"] or 0 for f in filas) or 1
    for f in filas:
        f["frac"] = (f["px"] or 0) / tot
    filas.sort(key=lambda f: -(f["px"] or 0))
    return filas


def diagnostico_altitud(lst: ee.Image, aoi: ee.Geometry, anio: int) -> dict:
    """Por que la referencia mixta puede ser mas FRIA que la nuestra.

    La referencia de URSA no controla la altitud: en selva alta recoge bosque de
    ladera, mas alto y mas frio que la cota de la ciudad, y eso infla la SUHI.
    Nuestra banda de +-REF_BANDA_ELEV_M lo excluye. Aqui se mide el bosque
    (clases 3 y 6) DENTRO y FUERA de la banda, con su altitud y su LST.
    """
    lab = (ee.Image(config.COL_MAPBIOMAS).select("classification_%d" % anio)
           .toByte().clip(aoi))
    umax = urbano_max_mb(aoi)
    dem = ee.ImageCollection(config.COL_DEM).select("DEM").mosaic()
    elev_urb = ee.Number(dem.updateMask(umax.selfMask()).reduceRegion(
        ee.Reducer.median(), aoi, config.SCALE_LANDSAT,
        maxPixels=MAX_PIXELS, bestEffort=True).values().get(0))
    banda = (dem.gte(elev_urb.subtract(config.REF_BANDA_ELEV_M))
             .And(dem.lte(elev_urb.add(config.REF_BANDA_ELEV_M))))
    bosque = lab.eq(config.MB_FOREST_CLASS).Or(lab.eq(6))
    fuera_anillo = (umax.unmask(0).focalMax(
        radius=config.URBAN_EDGE_BUFFER_M, units="meters",
        kernelType="circle").Not())

    red = (ee.Reducer.mean().combine(ee.Reducer.median(), sharedInputs=True)
           .combine(ee.Reducer.count(), sharedInputs=True))
    out = {"elev_mediana_urbano_max_m": None}
    for nombre, m in (("bosque_en_banda", bosque.And(fuera_anillo).And(banda)),
                      ("bosque_fuera_de_banda",
                       bosque.And(fuera_anillo).And(banda.Not()))):
        d = (lst.rename("lst").addBands(dem.rename("elev"))
             .updateMask(m.selfMask()).reduceRegion(
                 red, aoi, config.SCALE_LANDSAT, maxPixels=MAX_PIXELS,
                 bestEffort=True, tileScale=16).getInfo())
        out[nombre] = {
            "lst_media_C": d.get("lst_mean"), "lst_mediana_C": d.get("lst_median"),
            "elev_media_m": d.get("elev_mean"), "elev_mediana_m": d.get("elev_median"),
            "px": d.get("lst_count"),
            "km2": (d.get("lst_count") or 0) * config.SCALE_LANDSAT ** 2 / 1e6}
    out["elev_mediana_urbano_max_m"] = elev_urb.getInfo()
    return out


def corre_ciudad(ciudad: str, anio: int) -> dict:
    aoi = G.load_aoi(ciudad)
    bbox = aoi.bounds()
    lst, n_escenas = lst_ursa(bbox, anio)
    area_px = float(config.SCALE_LANDSAT) ** 2

    res = {"ciudad": ciudad, "anio": anio,
           "n_escenas_lc08": int(n_escenas.getInfo()),
           "aoi_km2": aoi.area(maxError=1).getInfo() / 1e6,
           "bbox_km2": bbox.area(maxError=1).getInfo() / 1e6,
           "brazos": [], "composicion_referencia_ursa_mb": []}

    mwc = mascaras_worldcover(bbox)
    res["brazos"].append(brazo("A_ursa_worldcover_bbox", lst, mwc, bbox, area_px))

    mmb = mascaras_mapbiomas_geom_ursa(bbox, anio)
    res["brazos"].append(brazo("B_ursa_mapbiomas_bbox", lst, mmb, bbox, area_px))

    mmb_aoi = mascaras_mapbiomas_geom_ursa(aoi, anio)
    res["brazos"].append(brazo("B_ursa_mapbiomas_aoi", lst, mmb_aoi, aoi, area_px))

    mn = mascaras_nuestras(aoi, anio)
    res["brazos"].append(brazo("C_nuestro_aoi", lst, mn, aoi, area_px))
    res["elev_media_urbana_m"] = mn["elev_urb_m"].getInfo()

    # Escalera de filtros: de la referencia de URSA a la nuestra, uno a uno.
    res["escalera"] = []
    prev = None
    for nombre, m in escalera(aoi, anio):
        b = brazo(nombre, lst, m, aoi, area_px)
        b["delta_ref_vs_paso_anterior_C"] = (
            None if prev is None else round(b["ref_media_C"] - prev, 3))
        prev = b["ref_media_C"]
        res["escalera"].append(b)

    res["composicion_referencia_ursa_mb"] = composicion_referencia(
        lst, mmb_aoi, aoi, area_px)
    res["diagnostico_altitud"] = diagnostico_altitud(lst, aoi, anio)

    # sigma de URSA para sus 7 categorias: desviacion tipica de la LST en todo
    # el bbox, sin mascara de urbano ni de rural.
    tot = stats(lst, lst.mask(), bbox)
    res["sigma_lst_bbox_C"] = tot.get("lst_stdDev")
    res["lst_media_bbox_C"] = tot.get("lst_mean")
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ciudades", nargs="+", required=True)
    ap.add_argument("--anio", type=int, default=URSA_ANIO)
    a = ap.parse_args()

    G.init_ee()
    odir = os.path.join(config.OUTPUT_DIR, "demo_ursa")
    os.makedirs(odir, exist_ok=True)

    todo = []
    for c in a.ciudades:
        print("== %s (%d)" % (c, a.anio))
        r = corre_ciudad(c, a.anio)
        todo.append(r)
        for b in r["brazos"]:
            print("   %-26s urb %6.2f  ref %6.2f  SUHI media %6.2f  mediana %6.2f"
                  % (b["brazo"], b["urb_media_C"] or float("nan"),
                     b["ref_media_C"] or float("nan"),
                     b["suhi_media_C"] or float("nan"),
                     b["suhi_mediana_C"] or float("nan")))
        print("   escalera de filtros (referencia y su desplazamiento):")
        for b in r["escalera"]:
            d = b["delta_ref_vs_paso_anterior_C"]
            print("     %-26s ref %6.2f C  %8s  SUHI %6.2f  ref %8.1f km2"
                  % (b["brazo"], b["ref_media_C"],
                     "" if d is None else "%+0.2f" % d,
                     b["suhi_media_C"], b["ref_km2"]))
        print("   referencia mixta de URSA/MapBiomas, clases dominantes:")
        for f in r["composicion_referencia_ursa_mb"][:5]:
            print("     %-34s %5.1f %%  LST %6.2f C"
                  % (f["nombre"], 100 * f["frac"], f["lst_media_C"]))
        da = r["diagnostico_altitud"]
        print("   bosque, cota mediana del urbano_max %.0f m:"
              % da["elev_mediana_urbano_max_m"])
        for k in ("bosque_en_banda", "bosque_fuera_de_banda"):
            d = da[k]
            print("     %-22s %8.1f km2  elev %6.0f m  LST %6.2f C"
                  % (k, d["km2"], d["elev_media_m"] or float("nan"),
                     d["lst_media_C"] or float("nan")))

    fj = os.path.join(odir, "demo_ursa_%d.json" % a.anio)
    with open(fj, "w", encoding="utf8") as fh:
        json.dump(todo, fh, ensure_ascii=False, indent=2)

    fc = os.path.join(odir, "demo_ursa_%d.csv" % a.anio)
    cols = ["ciudad", "anio", "brazo", "urb_media_C", "urb_mediana_C", "urb_km2",
            "ref_media_C", "ref_mediana_C", "ref_km2", "suhi_media_C",
            "suhi_mediana_C", "respaldo_ursa_se_dispara"]
    with open(fc, "w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in todo:
            for b in r["brazos"]:
                row = dict(b)
                row["ciudad"] = r["ciudad"]
                row["anio"] = r["anio"]
                w.writerow(row)
    print("\nescrito %s\nescrito %s" % (fj, fc))


if __name__ == "__main__":
    main()
