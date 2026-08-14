"""Producto 1 (LST Landsat 30 m) + indices espectrales + composites RGB.

Todo el procesamiento (enmascarado QA_PIXEL, filtro ST_QA, escalado a Celsius,
indices, composicion anual mediana + p90 + count) se ejecuta en GEE. Cadena
unica para L5/L7/L8/L9 con parametrizacion de bits por sensor (secc. 4.7.2, 6.2).
"""

from __future__ import annotations

from typing import Dict, List

import ee

from . import config

# Mapeo de nombres de banda por familia de sensor.
# L4/5/7 (TM/ETM+): azul=B1 verde=B2 rojo=B3 nir=B4 swir1=B5 swir2=B7 termica=B6
# L8/9 (OLI/TIRS):  azul=B2 verde=B3 rojo=B4 nir=B5 swir1=B6 swir2=B7 termica=B10
BANDS_TM = dict(blue="SR_B1", green="SR_B2", red="SR_B3", nir="SR_B4",
                swir1="SR_B5", swir2="SR_B7", st="ST_B6", cirrus=False)
BANDS_OLI = dict(blue="SR_B2", green="SR_B3", red="SR_B4", nir="SR_B5",
                 swir1="SR_B6", swir2="SR_B7", st="ST_B10", cirrus=True)

SENSORS = {
    "L5": dict(col=config.COL_L5, bands=BANDS_TM, first=1984),
    "L7": dict(col=config.COL_L7, bands=BANDS_TM, first=1999),
    "L8": dict(col=config.COL_L8, bands=BANDS_OLI, first=2013),
    "L9": dict(col=config.COL_L9, bands=BANDS_OLI, first=2021),
}


def _qa_mask(img: ee.Image, cirrus: bool) -> ee.Image:
    """Mascara QA_PIXEL: descarta nube dilatada(1), cirros(2, solo L8/9),
    nube(3) y sombra de nube(4). Equivale a (QA_PIXEL & 30)==0 en L8/9.
    """
    qa = img.select("QA_PIXEL")
    m = (qa.bitwiseAnd(1 << 1).eq(0)
         .And(qa.bitwiseAnd(1 << 3).eq(0))
         .And(qa.bitwiseAnd(1 << 4).eq(0)))
    if cirrus:
        m = m.And(qa.bitwiseAnd(1 << 2).eq(0))
    return m


def _process(img: ee.Image, bands: Dict) -> ee.Image:
    """Escala una escena a LST (C) + reflectancias + indices.

    Enmascarado SEPARADO por dominio (evita huecos espurios en el optico):
      - LST: mascara de nubes QA_PIXEL + ST_QA < umbral + rango fisico.
      - Optico (RGB/indices): SOLO mascara de nubes QA_PIXEL. El ST_QA es
        incertidumbre TERMICA y no debe perforar las bandas opticas.
    """
    cloud = _qa_mask(img, bands["cirrus"])                 # QA_PIXEL: nube/sombra/cirros/dilatada
    st_qa = img.select("ST_QA").multiply(0.01)

    lst = (img.select(bands["st"]).multiply(config.LST_SCALE).add(config.LST_OFFSET)
           .subtract(273.15).rename("LST_C"))
    lst = (lst.updateMask(cloud)
           .updateMask(st_qa.lt(config.ST_QA_MAX_K))
           .updateMask(lst.gt(-5).And(lst.lt(70))))

    def sr(name):
        return img.select(bands[name]).multiply(config.SR_SCALE).add(config.SR_OFFSET)

    blue, green, red = sr("blue"), sr("green"), sr("red")
    nir, swir1, swir2 = sr("nir"), sr("swir1"), sr("swir2")

    ndvi = nir.subtract(red).divide(nir.add(red)).rename("NDVI")
    ndbi = swir1.subtract(nir).divide(swir1.add(nir)).rename("NDBI")
    ndwi = green.subtract(nir).divide(green.add(nir)).rename("NDWI")
    bsi = (swir1.add(red).subtract(nir.add(blue))
           .divide(swir1.add(red).add(nir).add(blue)).rename("BSI"))
    albedo = (blue.multiply(0.356).add(red.multiply(0.130)).add(nir.multiply(0.373))
              .add(swir1.multiply(0.085)).add(swir2.multiply(0.072))
              .subtract(0.0018).rename("Albedo").clamp(0, 1))

    optical = (ee.Image.cat([
        ndvi, ndbi, ndwi, bsi, albedo,
        red.rename("red"), green.rename("green"), blue.rename("blue"),
        nir.rename("nir"), red.rename("red_fcc"), green.rename("green_fcc"),
    ]).updateMask(cloud))

    out = (lst.addBands(optical)
           .copyProperties(img, img.propertyNames()))
    return ee.Image(out)


def collection(aoi: ee.Geometry, year: int, sensors: List[str]) -> ee.ImageCollection:
    """Coleccion Landsat anual combinada y procesada para los sensores dados."""
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    merged = None
    for key in sensors:
        s = SENSORS[key]
        if year < s["first"]:
            continue
        bands = s["bands"]
        col = (ee.ImageCollection(s["col"]).filterBounds(aoi)
               .filterDate(start, end)
               .filter(ee.Filter.lt("CLOUD_COVER", config.CLOUD_COVER_MAX))
               .map(lambda im, b=bands: _process(im, b).set("SENSOR_ID", key)))
        merged = col if merged is None else merged.merge(col)
    if merged is None:
        return ee.ImageCollection([])
    return merged


def annual_composite(col: ee.ImageCollection, aoi: ee.Geometry) -> ee.Image:
    """Compuesto anual: mediana + p90 de LST + banda count + medianas de indices/RGB."""
    lst_median = col.select("LST_C").median().rename("LST_C")
    lst_p90 = col.select("LST_C").reduce(ee.Reducer.percentile([90])).rename("LST_p90")
    count = col.select("LST_C").count().rename("count")
    idx = col.select(["NDVI", "NDBI", "NDWI", "BSI", "Albedo"]).median()
    rgb = col.select(["red", "green", "blue"]).median()
    fcc = col.select(["nir", "red_fcc", "green_fcc"]).median()
    return (lst_median.addBands([lst_p90, count, idx, rgb, fcc])).clip(aoi)


def scene_inventory(aoi: ee.Geometry, year: int, sensors: List[str]) -> List[dict]:
    """Inventario server-side de escenas usadas (id, fecha, hora, path/row, nube)."""
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    rows: List[dict] = []
    for key in sensors:
        s = SENSORS[key]
        if year < s["first"]:
            continue
        col = (ee.ImageCollection(s["col"]).filterBounds(aoi)
               .filterDate(start, end)
               .filter(ee.Filter.lt("CLOUD_COVER", config.CLOUD_COVER_MAX)))

        def feat(im):
            return ee.Feature(None, {
                "scene_id": im.get("system:index"),
                "sensor": key,
                "date": ee.Date(im.get("system:time_start")).format("YYYY-MM-dd"),
                "time_utc": im.get("SCENE_CENTER_TIME"),
                "wrs_path": im.get("WRS_PATH"),
                "wrs_row": im.get("WRS_ROW"),
                "cloud_cover": im.get("CLOUD_COVER"),
                "cloud_cover_land": im.get("CLOUD_COVER_LAND"),
            })

        fc = col.map(feat).getInfo()
        for f in fc["features"]:
            rows.append(f["properties"])
    rows.sort(key=lambda r: (r.get("date") or "", r.get("sensor") or ""))
    return rows
