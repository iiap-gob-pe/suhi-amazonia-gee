"""Producto 6 (SUHI por metodos A, C, D) y Producto 7 (UTFVI), computados en GEE.

Metodo B (ajuste gaussiano 2D de Streutker 2003) requiere un ajuste por minimos
cuadrados que no es nativo en GEE; se documenta como NO IMPLEMENTADO en la
variante GEE (calcularlo localmente). A, C, D se resuelven con reduceRegion.

Las agregaciones se evaluan de forma SECUENCIAL (un reduceRegion por llamada)
para no exceder el limite de agregaciones concurrentes de Earth Engine.
"""

from __future__ import annotations

from typing import Dict, Optional

import ee

from . import config

DW_NAMES = {0: "water", 1: "trees", 2: "grass", 3: "flooded_vegetation",
            4: "crops", 5: "shrub_and_scrub", 6: "built", 7: "bare",
            8: "snow_and_ice"}


def _reduce(img: ee.Image, mask: ee.Image, region: ee.Geometry, scale: float,
            reducer: ee.Reducer, key: str, band: str = "LST_C") -> Optional[float]:
    d = (img.select(band).updateMask(mask).reduceRegion(
        reducer=reducer, geometry=region, scale=scale,
        maxPixels=int(1e13), bestEffort=True, tileScale=4)).getInfo()
    v = d.get(key)
    return float(v) if v is not None else None


def suhi_methods(lst_img: ee.Image, urbano_t: ee.Image, urbano_max: ee.Image,
                 bosque_ref: ee.Image, dw_label: ee.Image, region: ee.Geometry,
                 scale: float = config.SCALE_LANDSAT) -> Dict:
    """Calcula SUHI por metodos A, C, D (todos contra bosque_ref_fijo).

    Evalua secuencialmente y devuelve valores cliente (float / None).
    """
    ref_med = _reduce(lst_img, bosque_ref, region, scale,
                      ee.Reducer.median(), "LST_C")

    def sub(v):
        return (v - ref_med) if (v is not None and ref_med is not None) else None

    a_exp = sub(_reduce(lst_img, urbano_t, region, scale, ee.Reducer.median(), "LST_C"))
    a_panel = sub(_reduce(lst_img, urbano_max, region, scale, ee.Reducer.median(), "LST_C"))
    c_exp = sub(_reduce(lst_img, urbano_t, region, scale,
                        ee.Reducer.percentile([95]), "LST_C"))
    c_panel = sub(_reduce(lst_img, urbano_max, region, scale,
                          ee.Reducer.percentile([95]), "LST_C"))

    # Metodo D: mediana de LST por clase DW en una sola agregacion agrupada.
    grouped = (lst_img.select("LST_C").addBands(dw_label.rename("cls"))
               .reduceRegion(
                   reducer=ee.Reducer.median().group(groupField=1, groupName="cls"),
                   geometry=region, scale=scale, maxPixels=int(1e13),
                   bestEffort=True, tileScale=4)).getInfo()
    d_by_class = {name: None for name in DW_NAMES.values()}
    for g in grouped.get("groups", []):
        code = int(g["cls"])
        med = g.get("median")
        if code in DW_NAMES and med is not None and ref_med is not None:
            d_by_class[DW_NAMES[code]] = float(med) - ref_med

    return {
        "ref_forest_median_C": ref_med,
        "A_expansion": a_exp, "A_panel": a_panel,
        "C_expansion": c_exp, "C_panel": c_panel,
        "D_by_class": d_by_class,
        "B_gaussian": None,
    }


def suhi_anomaly_map(lst_img: ee.Image, ref_median_c: float) -> ee.Image:
    """Mapa continuo de anomalia LST = LST - mediana(LST | bosque_ref) (11.2)."""
    return lst_img.select("LST_C").subtract(ee.Number(ref_median_c)).rename("SUHI_anom")


def utfvi(lst_img: ee.Image, region: ee.Geometry,
          scale: float = config.SCALE_LANDSAT) -> ee.Image:
    """Producto 7: UTFVI = (LST - LST_media) / LST_media, en Kelvin (12.1)."""
    lst_k = lst_img.select("LST_C").add(273.15)
    mean_k = ee.Number(lst_k.reduceRegion(
        reducer=ee.Reducer.mean(), geometry=region, scale=scale,
        maxPixels=int(1e13), bestEffort=True, tileScale=4).get("LST_C"))
    idx = lst_k.subtract(mean_k).divide(mean_k).rename("UTFVI")
    cls = ee.Image(0)
    for code, _label, lo, hi in config.UTFVI_CLASSES:
        cls = cls.where(idx.gte(lo).And(idx.lt(hi)), code)
    cls = cls.updateMask(idx.mask()).rename("UTFVI_class").toByte()
    return idx.addBands(cls)
