"""E1 / REFERENCIA NOCTURNA INDEPENDIENTE — VIIRS VNP21A1D (dia) / VNP21A1N (noche).

VIIRS LST 1 km, banda `LST_1KM` en KELVIN (GEE ya aplica el escalado; media cruda
nocturna ~298 K = ~25 C, fisica), paso ~13:30/01:30. Es de OTRO sensor y plataforma
que MODIS (Suomi-NPP vs Terra/Aqua), por lo que sirve como referencia INDEPENDIENTE
para validar el downscaling nocturno de E4/E7 y romper la circularidad de validar
MODIS contra MODIS.

Verificado en GEE (2026-07, AOI Iquitos): VNP21A1N 366 imgs/2020; bandas
[LST_1KM, QC, Emis_14/15/16, View_Angle]. ECOSTRESS (70 m dia/noche, el ideal fino)
sigue con 0 imgs sobre Iquitos -> ver `run_ecostress_lpdaac.py` (via LP DAAC).
"""

from __future__ import annotations

import ee

from . import config

COL_VNP21_DAY = "NASA/VIIRS/002/VNP21A1D"
COL_VNP21_NIGHT = "NASA/VIIRS/002/VNP21A1N"


def _qc_mask(img: ee.Image) -> ee.Image:
    """QC VNP21: bits 0-1 (Mandatory QA) <= 01 => pixel producido (buena u 'otra'
    calidad). Exigir 00 descarta casi toda la noche amazonica nubosa (igual que
    MOD11, ver `modis._qc_mask`)."""
    qc = img.select("QC")
    return qc.bitwiseAnd(0b11).lte(1)


def _scale(img: ee.Image, out_name: str) -> ee.Image:
    lst = img.select("LST_1KM").subtract(273.15).rename(out_name)   # K -> C
    return lst.updateMask(_qc_mask(img)).updateMask(lst.gt(-5).And(lst.lt(70)))


def annual_night(aoi: ee.Geometry, year: int) -> ee.Image:
    """LST nocturna VIIRS 1 km, media anual (banda `LST_night_viirs`, C)."""
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    region = aoi.buffer(config.MODIS_BUFFER_M)
    c = (ee.ImageCollection(COL_VNP21_NIGHT).filterBounds(region).filterDate(start, end)
         .map(lambda im: _scale(im, "LST_night_viirs")))
    return c.select("LST_night_viirs").mean().rename("LST_night_viirs").clip(region)


def annual_day(aoi: ee.Geometry, year: int) -> ee.Image:
    """LST diurna VIIRS 1 km, media anual (banda `LST_day_viirs`, C)."""
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    region = aoi.buffer(config.MODIS_BUFFER_M)
    c = (ee.ImageCollection(COL_VNP21_DAY).filterBounds(region).filterDate(start, end)
         .map(lambda im: _scale(im, "LST_day_viirs")))
    return c.select("LST_day_viirs").mean().rename("LST_day_viirs").clip(region)


def validate_fine_vs_viirs(fine_lst10: ee.Image, aoi: ee.Geometry, year: int,
                           seed: int = 42, n: int = 4000) -> ee.Dictionary:
    """Valida un campo LST fino nocturno (E4/E7-noche, 10 m) contra VIIRS 1 km
    INDEPENDIENTE: agrega el campo fino a 1 km y compara con VIIRS en puntos
    muestreados. Devuelve {rmse, mbe, r2, n} (acuerdo entre sensores, NO circular).
    """
    proj1km = ee.Projection(config.CRS_OUT).atScale(config.SCALE_MODIS)
    viirs = annual_night(aoi, year).reproject(proj1km)
    fine1km = (fine_lst10.setDefaultProjection(
                   ee.Projection(config.CRS_OUT).atScale(config.SCALE_DW))
               .reduceResolution(ee.Reducer.mean(), maxPixels=12000)
               .reproject(proj1km))
    stack = fine1km.rename("fine").addBands(viirs.rename("ref")).updateMask(viirs.mask())
    fc = stack.sample(region=aoi.buffer(config.MODIS_BUFFER_M), scale=config.SCALE_MODIS,
                      numPixels=n, seed=seed, dropNulls=True, geometries=False)

    def add(f):
        e = ee.Number(f.get("fine")).subtract(f.get("ref"))
        return f.set("e", e, "se", e.pow(2))

    fc = fc.map(add)
    mse = ee.Number(fc.aggregate_mean("se"))
    var = ee.Number(fc.aggregate_sample_var("ref"))
    return ee.Dictionary({"rmse": mse.sqrt(), "mbe": fc.aggregate_mean("e"),
                          "r2": ee.Number(1).subtract(mse.divide(var)),
                          "n": fc.size()})
