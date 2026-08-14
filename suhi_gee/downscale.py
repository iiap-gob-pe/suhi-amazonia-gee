"""Producto P5 — Downscaling de LST MODIS con IA (Gradient Tree Boosting
server-side en GEE), validado con Landsat.

Reintroduce el downscaling ML que la variante 'sin IA' excluia, ahora solicitado
explicitamente. Enfoque: se entrena un GradientTreeBoost (regresion) sobre los
predictores biofisicos agregados a 1 km para reproducir la LST MODIS; el modelo
se aplica a los predictores FINOS (30 m) y se re-agrega el residuo grueso
(correccion tipo geographically-weighted / TsHARP). El mismo modelo espacial
descala dia y noche.

Nota clave para SUHI: el sesgo absoluto MODIS-Landsat (~4 C, por hora de paso y
emisividad) se CANCELA en la diferencia urbano-bosque, por lo que el downscaling
no necesita correccion de sesgo para el SUHI; su aporte es resolver el nucleo
urbano (a 1 km hay ~50 px; a 100 m ~5000), reduciendo la mezcla espacial que
subestima la mediana urbana.
"""

from __future__ import annotations

import ee

import config
from suhi_gee import landsat as L
from suhi_gee import modis as M
from suhi_gee import dynamicworld as DW

FEATS = ["NDVI", "NDBI", "NDWI", "BSI", "Albedo", "elev", "slope"]


def _predictors(aoi: ee.Geometry, year: int, scale_fine: int) -> ee.Image:
    comp = L.annual_composite(L.collection(aoi, year, _sensors(year)), aoi)
    topo = DW._dem_topo(aoi)
    return (comp.select(["NDVI", "NDBI", "NDWI", "BSI", "Albedo"])
            .addBands(topo.select(["elev", "slope"]))
            .reproject(crs=config.CRS_OUT, scale=scale_fine)), comp


def _sensors(year: int):
    if year < 2013:
        return ["L5", "L7"]
    if year <= 2013:
        return ["L5", "L7", "L8"]
    return ["L8", "L9"]


def downscale_daynight(aoi: ee.Geometry, year: int, scale_fine: int = 100,
                       n_trees: int = 100) -> ee.Image:
    """LST MODIS dia y noche descaladas a `scale_fine` m con GradientTreeBoost.

    Devuelve bandas: LST_day_ds, LST_night_ds (mismas unidades C que MODIS).
    """
    proj1km = ee.Projection(config.CRS_OUT).atScale(1000)
    pred_fine, _ = _predictors(aoi, year, scale_fine)
    pred_1km = pred_fine.reduceResolution(ee.Reducer.mean(), maxPixels=2000).reproject(proj1km)

    md = M.annual_daynight(aoi, year)
    day = md.select("LST_day").reproject(proj1km)
    night = md.select("LST_night").reproject(proj1km)

    def model_for(target):
        train = pred_1km.addBands(target.rename("LST")).updateMask(target.mask())
        fc = train.sample(region=aoi, scale=1000, numPixels=5000, seed=42,
                          geometries=False, dropNulls=True)
        return (ee.Classifier.smileGradientTreeBoost(n_trees, shrinkage=0.05,
                samplingRate=0.7).setOutputMode("REGRESSION").train(fc, "LST", FEATS))

    def apply_ds(target, clf):
        resid = target.subtract(pred_1km.classify(clf).rename("LST"))
        return pred_fine.classify(clf).rename("LST").add(resid.resample("bilinear"))

    clf_day = model_for(day)
    clf_night = model_for(night)
    ds_day = apply_ds(day, clf_day).rename("LST_day_ds")
    ds_night = apply_ds(night, clf_night).rename("LST_night_ds")
    return ds_day.addBands(ds_night).clip(aoi)
