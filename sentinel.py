"""Sentinel-2 (complemento optico 10 m, sin LST): RGB e indices de alta resolucion.

Compuesto anual mediana con enmascarado de nubes (QA60 + SCL + s2cloudless),
secc. 4.3. Sirve para validacion visual de las mascaras y como RGB de referencia.
"""

from __future__ import annotations

import ee

from . import config


def _mask_s2(img: ee.Image) -> ee.Image:
    qa = img.select("QA60")
    cloud_bit = 1 << 10
    cirrus_bit = 1 << 11
    qa_ok = qa.bitwiseAnd(cloud_bit).eq(0).And(qa.bitwiseAnd(cirrus_bit).eq(0))
    scl = img.select("SCL")
    scl_bad = (scl.eq(3).Or(scl.eq(8)).Or(scl.eq(9)).Or(scl.eq(10)).Or(scl.eq(11)))
    prob = ee.Image(img.get("cloud_prob")).select("probability")
    prob_ok = prob.lt(config.S2_CLOUDPROB_MAX)
    return img.updateMask(qa_ok.And(scl_bad.Not()).And(prob_ok))


def annual_composite(aoi: ee.Geometry, year: int) -> ee.Image:
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    s2 = (ee.ImageCollection(config.COL_S2).filterBounds(aoi).filterDate(start, end)
          .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", config.S2_CLOUDY_PIXEL_MAX)))
    prob = (ee.ImageCollection(config.COL_S2_CLOUDPROB)
            .filterBounds(aoi).filterDate(start, end))
    joined = ee.Join.saveFirst("cloud_prob").apply(
        primary=s2, secondary=prob,
        condition=ee.Filter.equals(leftField="system:index", rightField="system:index"))
    masked = ee.ImageCollection(joined).map(_mask_s2)

    def scale(img):
        sr = img.select(["B2", "B3", "B4", "B8"]).multiply(1e-4)
        red, green, blue, nir = (sr.select("B4"), sr.select("B3"),
                                 sr.select("B2"), sr.select("B8"))
        ndvi = nir.subtract(red).divide(nir.add(red)).rename("NDVI_s2")
        return (red.rename("red").addBands(green.rename("green"))
                .addBands(blue.rename("blue")).addBands(ndvi))

    comp = masked.map(scale).median()
    count = masked.select("B4").count().rename("count_s2")
    return comp.addBands(count).clip(aoi)
