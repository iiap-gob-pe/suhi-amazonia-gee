"""Producto 2 (LST MODIS dia/noche 1 km). Terra (MOD11A1) + Aqua (MYD11A1).

Compuesto anual (v4.6) de LST diurna y nocturna + amplitud termica. El AOI se
amplia a un buffer de 20 km (menor resolucion, secc. 7.1 / 4.8.5).
"""

from __future__ import annotations

import ee

from . import config


def _qc_mask(img: ee.Image, qc_band: str) -> ee.Image:
    """QC MOD11A1: bits 0-1 <= 01 (LST producida, buena u 'otra calidad') y
    bits 6-7 <= 01 (error LST <= 2 K).

    NOTA: exigir bits 0-1 == 00 (solo 'good quality') descarta TODA la banda
    NOCTURNA en la Amazonia nubosa (0 pixeles validos/ano; verificado 2016): de
    noche el producto casi nunca marca 'good quality'. El estandar de uso de
    MOD11A1 acepta 00 y 01 y filtra por el bit de error de LST (<= 2 K), que es
    el control efectivo de incertidumbre termica. Con este criterio la noche
    recupera ~6200 px/ano (media ~21 C) sin degradar el dia.
    """
    qc = img.select(qc_band)
    mandatory = qc.bitwiseAnd(0b11).lte(1)              # 00 o 01 (LST producida)
    lst_err = qc.rightShift(6).bitwiseAnd(0b11).lte(1)  # error <= 2 K
    return mandatory.And(lst_err)


def _scale_phase(img: ee.Image, lst_band: str, qc_band: str, out_name: str) -> ee.Image:
    lst = img.select(lst_band).multiply(0.02).subtract(273.15).rename(out_name)
    lst = lst.updateMask(_qc_mask(img, qc_band)).updateMask(lst.gt(-5).And(lst.lt(70)))
    return lst


def annual_daynight(aoi: ee.Geometry, year: int) -> ee.Image:
    """LST diurna, nocturna y amplitud (dia-noche), 1 km, compuesto anual.

    Devuelve bandas: LST_day, LST_night, LST_amp, count_day, count_night.
    """
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    region = aoi.buffer(config.MODIS_BUFFER_M)

    def load(col_id):
        c = ee.ImageCollection(col_id).filterBounds(region).filterDate(start, end)
        day = c.map(lambda im: _scale_phase(im, "LST_Day_1km", "QC_Day", "LST_day"))
        night = c.map(lambda im: _scale_phase(im, "LST_Night_1km", "QC_Night", "LST_night"))
        return day.select("LST_day"), night.select("LST_night")

    tday, tnight = load(config.COL_MOD11)
    aday, anight = load(config.COL_MYD11)

    day = tday.merge(aday)
    night = tnight.merge(anight)

    lst_day = day.mean().rename("LST_day")
    lst_night = night.mean().rename("LST_night")
    amp = lst_day.subtract(lst_night).rename("LST_amp")
    cday = day.count().rename("count_day")
    cnight = night.count().rename("count_night")
    return (lst_day.addBands([lst_night, amp, cday, cnight])
            .clip(region))
