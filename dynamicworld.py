"""Producto 4 (Dynamic World compuesto) + delimitacion urbano/bosque en GEE.

Reconstruye las mascaras urbano_t / urbano_max / bosque_ref_fijo directamente en
Earth Engine a partir de Dynamic World, con los mismos umbrales documentados en
manifest_delimitacion.json y en las secciones 1.4.4 / 9.3 / 9.6 de la metodologia.
Esto mantiene coherencia con el pipeline local pero enteramente server-side.
"""

from __future__ import annotations

from typing import List

import ee

from . import config

DW_PROB_BANDS = ["water", "trees", "grass", "flooded_vegetation", "crops",
                 "shrub_and_scrub", "built", "bare", "snow_and_ice"]


def dw_year(aoi: ee.Geometry, year: int) -> ee.ImageCollection:
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    if year <= 2015:
        start = ee.Date(config.DW_START)
    return (ee.ImageCollection(config.COL_DW).filterBounds(aoi).filterDate(start, end))


def dw_composite(aoi: ee.Geometry, year: int) -> ee.Image:
    """Compuesto anual DW: mediana de las 9 probabilidades + label por argmax (9.2)."""
    col = dw_year(aoi, year)
    probs = col.select(DW_PROB_BANDS).median()
    label = probs.toArray().arrayArgmax().arrayGet([0]).rename("label_median").toByte()
    return probs.addBands(label).clip(aoi)


def dw_dryseason_probs(aoi: ee.Geometry, years: range, months: list) -> ee.Image:
    """Mediana multianual de las 9 probabilidades DW restringida a la estacion
    seca (9.6 / 18.4): clasificacion mas limpia para la mascara de bosque.

    Solo define que pixeles son bosque de referencia, NO el periodo de la LST.
    """
    y0, y1 = max(min(years), 2015), max(years)
    col = (ee.ImageCollection(config.COL_DW).filterBounds(aoi)
           .filterDate(f"{y0}-01-01", f"{y1 + 1}-01-01")
           .filter(ee.Filter.calendarRange(months[0], months[-1], "month")))
    return col.select(DW_PROB_BANDS).median()


def _dem_topo(aoi: ee.Geometry) -> ee.Image:
    dem = ee.ImageCollection(config.COL_DEM).select("DEM").mosaic()
    slope = ee.Terrain.slope(dem.setDefaultProjection("EPSG:4326", None, 30))
    return dem.rename("elev").addBands(slope.rename("slope"))


def urban_mask(probs: ee.Image) -> ee.Image:
    """Mascara CRUDA de superficies impermeables/construidas: BUILT > umbral (9.3).

    La limpieza morfologica definitiva (apertura, relleno de huecos interiores y
    descarte de componentes pequenos) se hace localmente con scipy en
    suhi_gee.postproc tras la descarga: binary_fill_holes rellena solo los huecos
    encerrados sin dilatar el borde, algo que connectedComponents no permite
    exportar desde GEE. Aqui se entrega la mascara binaria base.
    """
    return probs.select("built").gt(config.DW_BUILT_THRESH).rename("urbano").selfMask()


def forest_ref_candidate(probs: ee.Image, aoi: ee.Geometry,
                         urb_elev_m: float, dry_valley: bool = False) -> ee.Image:
    """Candidato de bosque_ref_fijo (9.6): TREES>0.7, FLOODED<0.1, sin
    agua/cultivo/suelo/built, en banda altitudinal +/-elev respecto de la mediana
    urbana (`urb_elev_m`, precalculada) y pendiente < umbral.

    NOTA: la exclusion del anillo de transicion de 500 m alrededor del urbano se
    aplica localmente con scipy (postproc.apply_edge_exclusion) para evitar la
    operacion global fastDistanceTransform, que no tolera teselado en export.
    Todo aqui es por-pixel y por tanto teselable.
    """
    # Ciudades de VALLE SECO interandino (Jaen, Bagua Grande): no hay bosque humedo
    # denso, y exigir TREES>0.7 VACIA la referencia (verificado: jaen queda con ~38
    # px). La referencia natural estable se operacionaliza entonces como vegetacion
    # lenosa nativa (bosque + matorral seco) = trees + shrub_and_scrub > 0.5,
    # manteniendo las MISMAS exclusiones canonicas. La ciudad queda marcada como
    # `referencia_no_homologable`: su SUHI no se compara directamente con las de
    # bosque humedo sin analisis de sensibilidad.
    if dry_valley:
        leñosa = probs.select("trees").add(probs.select("shrub_and_scrub"))
        base = leñosa.gt(config.DW_DRY_VALLEY_WOODY_THRESH)
    else:
        base = probs.select("trees").gt(config.DW_TREES_THRESH)
    natural = (base
               .And(probs.select("flooded_vegetation").lt(config.DW_FLOODED_MAX))
               .And(probs.select("water").lt(config.DW_WATER_MAX))
               .And(probs.select("crops").lt(config.DW_CROPS_MAX))
               .And(probs.select("bare").lt(config.DW_BARE_MAX))
               .And(probs.select("built").lt(0.05)))

    topo = _dem_topo(aoi)
    lo = urb_elev_m - config.REF_BANDA_ELEV_M
    hi = urb_elev_m + config.REF_BANDA_ELEV_M
    elev_ok = topo.select("elev").gte(lo).And(topo.select("elev").lte(hi))
    slope_ok = topo.select("slope").lt(config.REF_SLOPE_MAX_DEG)
    return natural.And(elev_ok).And(slope_ok).rename("bosque_ref").selfMask()


def city_ref_elev(aoi: ee.Geometry) -> float:
    """Elevacion mediana (m) del AOI: ancla altitudinal para el umbral fisico de
    LST de bosque (config.ref_lst_min_plausible). La mediana es robusta a las
    cimas/quebradas del borde del AOI, asi que aproxima bien la cota del nucleo
    urbano y su banda de bosque_ref. Una sola evaluacion server-side."""
    topo = _dem_topo(aoi)
    v = topo.select("elev").reduceRegion(
        reducer=ee.Reducer.median(), geometry=aoi, scale=90,
        maxPixels=int(1e12), bestEffort=True, tileScale=4).get("elev").getInfo()
    return float(v) if v is not None else 0.0


def urban_median_elev(aoi: ee.Geometry, urbano_max: ee.Image) -> float:
    """Elevacion mediana (m) bajo urbano_max, evaluada una sola vez."""
    topo = _dem_topo(aoi)
    v = topo.select("elev").updateMask(urbano_max.unmask(0)).reduceRegion(
        reducer=ee.Reducer.median(), geometry=aoi, scale=90,
        maxPixels=int(1e12), bestEffort=True, tileScale=4).get("elev").getInfo()
    return float(v) if v is not None else 100.0


def urbano_t_mask(aoi: ee.Geometry, year: int) -> ee.Image:
    """Mascara impermeable del ano t (compuesto ANUAL de DW)."""
    return urban_mask(dw_composite(aoi, year).select(DW_PROB_BANDS))


def build_fixed_masks(aoi: ee.Geometry, year_start: int, year_end: int,
                      dry_months: list, city: str | None = None):
    """Mascaras FIJAS del periodo (identicas para todos los anos): se calculan y
    descargan una sola vez.

    Devuelve (urbano_max, bosque_ref_candidato) como ee.Image binarias. Todas las
    operaciones son por-pixel (teselables); la exclusion del anillo de 500 m se
    aplica despues, localmente.
    """
    y0 = max(year_start, 2015)
    urb_imgs = [dw_composite(aoi, y).select("built").gt(config.DW_BUILT_THRESH).unmask(0)
                for y in range(y0, year_end + 1)]
    urbano_max = ee.ImageCollection(urb_imgs).max().rename("urbano_max").selfMask()

    urb_elev = urban_median_elev(aoi, urbano_max)
    probs_dry = dw_dryseason_probs(aoi, range(y0, year_end + 1), dry_months)
    bosque_ref = forest_ref_candidate(
        probs_dry, aoi, urb_elev,
        dry_valley=bool(city) and city in config.DRY_VALLEY_CITIES)
    return urbano_max, bosque_ref
