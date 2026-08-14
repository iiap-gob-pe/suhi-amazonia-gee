"""Subproyecto LST fina — Estrategia E4 (AlphaEarth Embeddings -> LST, 10 m).

Regresion GradientTreeBoost (server-side, GEE) de los 64 embeddings anuales
AlphaEarth (GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL, 10 m nativos) sobre una LST
objetivo. Dos variantes:

  E4-DIA   : target = LST Landsat 30 m (mediana anual). Entreno a 30 m y predigo
             a 10 m. Validado (Iquitos 2020, hold-out 30 %): RMSE ~2.1 C, R2 ~0.54,
             y recupera el SUHI urbano a 10 m (+7.7 C vs Landsat +8.3, 92 %).

  E4-NOCHE : target = LST MODIS nocturna 1 km (no existe termico fino nocturno).
             Es un DOWNSCALING: se entrena embeddings_1km -> LST_noche_1km y se
             aplica al embedding de 10 m, con correccion de residuo tipo TsHARP
             (se preserva la media a 1 km). Sin validacion termica fina directa de
             noche (no hay sensor fino nocturno sobre Iquitos: ECOSTRESS 0 imgs);
             se valida (a) el ajuste a 1 km con hold-out espacial y (b) la
             plausibilidad fisica del SUHI nocturno reconstruido vs el de MODIS.

Por que E4 funciona donde el downscaling clasico (suhi_gee.downscale) falla: los
embeddings son NATIVAMENTE 10 m y ya codifican multi-sensor, asi que el nucleo
urbano de una ciudad amazonica pequena SI esta resuelto en los features (a 1 km
MODIS nunca lo estuvo).
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import ee

import config
from suhi_gee import landsat as L
from suhi_gee import modis as M
from suhi_gee import sentinel as S2
from suhi_gee import dynamicworld as DW

COL_EMBED = "GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL"
COL_ERA5 = "ECMWF/ERA5_LAND/MONTHLY_AGGR"
EMBED_BANDS = [f"A{i:02d}" for i in range(64)]   # A00 .. A63, 10 m
EMBED_YEAR_MIN, EMBED_YEAR_MAX = 2017, 2025


# ---------------------------------------------------------------------------
# Features (embeddings 10 m)
# ---------------------------------------------------------------------------
def embeddings(aoi: ee.Geometry, year: int) -> ee.Image:
    """Imagen de 64 bandas (A00..A63) de AlphaEarth para el ano dado, 10 m.

    El embedding es anual y unico por ano; se recorta el ano a [EMBED_YEAR_MIN,
    EMBED_YEAR_MAX] (rango disponible en GEE).
    """
    y = max(EMBED_YEAR_MIN, min(EMBED_YEAR_MAX, year))
    col = (ee.ImageCollection(COL_EMBED).filterBounds(aoi)
           .filterDate(f"{y}-01-01", f"{y + 1}-01-01"))
    # mosaic() pierde la proyeccion por defecto; se re-fija a la nativa 10 m del
    # embedding para que reduceResolution (E4-noche) tenga proyeccion valida.
    proj = col.first().select(0).projection()
    return col.mosaic().select(EMBED_BANDS).setDefaultProjection(proj).clip(aoi)


# ---------------------------------------------------------------------------
# Entrenamiento / validacion GradientTreeBoost
# ---------------------------------------------------------------------------
def _sampled_split(stack: ee.Image, aoi: ee.Geometry, scale: float,
                   n: int, holdout: float, seed: int) -> Tuple[ee.FeatureCollection,
                                                               ee.FeatureCollection]:
    """Muestrea `stack` (features + banda 'LST') y separa train/test por una
    columna aleatoria reproducible. holdout = fraccion de test (p.ej. 0.3)."""
    fc = stack.sample(region=aoi, scale=scale, numPixels=n, seed=seed,
                      geometries=False, dropNulls=True)
    fc = fc.randomColumn("rnd", seed)
    train = fc.filter(ee.Filter.gte("rnd", holdout))
    test = fc.filter(ee.Filter.lt("rnd", holdout))
    return train, test


def _train_gtb(train: ee.FeatureCollection, feats: List[str], n_trees: int,
               shrinkage: float) -> ee.Classifier:
    return (ee.Classifier.smileGradientTreeBoost(
                n_trees, shrinkage=shrinkage, samplingRate=0.7)
            .setOutputMode("REGRESSION")
            .train(train, "LST", feats))


def _regression_metrics(test: ee.FeatureCollection, clf: ee.Classifier,
                        feats: List[str]) -> ee.Dictionary:
    """RMSE, MBE, MAE, R2 y N sobre el conjunto de test (server-side)."""
    pred = test.classify(clf, "pred")

    def add_err(f):
        t = ee.Number(f.get("LST"))
        p = ee.Number(f.get("pred"))
        e = p.subtract(t)
        return f.set("e", e, "ae", e.abs(), "se", e.pow(2))

    p2 = pred.map(add_err)
    mse = ee.Number(p2.aggregate_mean("se"))
    var = ee.Number(p2.aggregate_sample_var("LST"))
    return ee.Dictionary({
        "rmse": mse.sqrt(),
        "mbe": p2.aggregate_mean("e"),
        "mae": p2.aggregate_mean("ae"),
        "r2": ee.Number(1).subtract(mse.divide(var)),
        "n_test": p2.size(),
    })


# ---------------------------------------------------------------------------
# E4-DIA : embeddings -> LST Landsat 30 m ; prediccion a 10 m
# ---------------------------------------------------------------------------
def e4_day(aoi: ee.Geometry, year: int, n: int = 6000, holdout: float = 0.30,
           n_trees: int = 150, shrinkage: float = 0.05, seed: int = 42) -> Dict:
    """Entrena embeddings(year)->LST_Landsat_dia y predice LST diurna a 10 m.

    Devuelve dict con:
      lst10   : ee.Image LST diurna 10 m ('LST_day_10m')
      target  : ee.Image LST Landsat 30 m usada como objetivo ('LST_C')
      metrics : ee.Dictionary (hold-out)
    """
    sensors = _sensors(year)
    comp = L.annual_composite(L.collection(aoi, year, sensors), aoi)
    target = comp.select("LST_C")

    emb = embeddings(aoi, year)
    stack = emb.addBands(target.rename("LST")).updateMask(target.mask())

    train, test = _sampled_split(stack, aoi, config.SCALE_LANDSAT, n, holdout, seed)
    clf = _train_gtb(train, EMBED_BANDS, n_trees, shrinkage)
    metrics = _regression_metrics(test, clf, EMBED_BANDS)

    lst10 = emb.classify(clf).rename("LST_day_10m")
    return {"lst10": lst10, "target": target, "metrics": metrics, "clf": clf}


# ---------------------------------------------------------------------------
# E4-NOCHE : embeddings -> LST MODIS noche 1 km ; downscaling a 10 m (TsHARP)
# ---------------------------------------------------------------------------
def e4_night(aoi: ee.Geometry, year: int, n: int = 5000, holdout: float = 0.30,
             n_trees: int = 150, shrinkage: float = 0.05, seed: int = 42,
             residual_correction: bool = True) -> Dict:
    """Downscaling de LST MODIS NOCTURNA (1 km) a 10 m via embeddings AlphaEarth.

    Se entrena embeddings agregados a 1 km -> LST_noche_1km y se aplica el modelo
    al embedding de 10 m. Con `residual_correction` se anade el residuo grueso
    (observado - predicho a 1 km) re-muestreado bilinealmente, preservando la
    media a 1 km (correccion tipo TsHARP; el detalle sub-km lo aporta el modelo).

    Validacion: hold-out a 1 km (RMSE/R2 del ajuste embeddings->noche). NO hay
    validacion termica fina nocturna (sin sensor fino de noche).

    Devuelve dict: lst10 ('LST_night_10m'), target_1km ('LST_night'),
    metrics (hold-out 1 km), clf.
    """
    region = aoi.buffer(config.MODIS_BUFFER_M)
    proj1km = ee.Projection(config.CRS_OUT).atScale(config.SCALE_MODIS)

    md = M.annual_daynight(aoi, year)
    night1km = md.select("LST_night").reproject(proj1km)

    emb10 = embeddings(region, year)   # 10 m, proyeccion nativa fijada

    # Entrenamiento: se muestrea el stack emb10 + noche 1 km a escala 1 km. NO se
    # agrega el embedding a 1 km como imagen completa (reduceResolution de 64
    # bandas sobre toda la region -> "User memory limit exceeded"); sample a
    # scale=1000 agrega los embeddings solo en los ~n puntos (mucho mas barato).
    stack = emb10.addBands(night1km.rename("LST")).updateMask(night1km.mask())
    train, test = _sampled_split(stack, region, config.SCALE_MODIS, n, holdout, seed)
    clf = _train_gtb(train, EMBED_BANDS, n_trees, shrinkage)
    metrics = _regression_metrics(test, clf, EMBED_BANDS)

    pred10 = emb10.classify(clf).rename("LST_night_10m")
    if residual_correction:
        # TsHARP: se agrega la PREDICCION fina (1 banda) a 1 km y se corrige con el
        # residuo grueso (observado - predicho), preservando la media a 1 km. Solo
        # 1 banda en reduceResolution -> ligero.
        pred1km = (pred10.reduceResolution(ee.Reducer.mean(), maxPixels=12000)
                   .reproject(proj1km))
        resid = night1km.subtract(pred1km)
        pred10 = pred10.add(resid.resample("bilinear")).rename("LST_night_10m")

    return {"lst10": pred10.clip(aoi), "target_1km": night1km.clip(aoi),
            "metrics": metrics, "clf": clf}


# ---------------------------------------------------------------------------
# E7 : Sentinel-2 + covariables ambientales -> LST (ML tabular, 10-20 m)
# ---------------------------------------------------------------------------
# La via "todas las variables": interpretable (importancia de features) y
# condicionable a la meteo (a diferencia de E4, anual y opaco). Target = LST
# Landsat 30 m; se entrena a 30 m y se predice a 10 m (resolucion S2).
S2_SR_BANDS = ["B2", "B3", "B4", "B8", "B11", "B12"]   # azul,verde,rojo,nir,swir1,swir2
E7_S2_FEATS = ["s2_blue", "s2_green", "s2_red", "s2_nir", "s2_swir1", "s2_swir2",
               "NDVI", "NDBI", "NDWI", "BSI", "Albedo"]
E7_ENV_FEATS = ["era5_t2m", "era5_dewpoint", "era5_wind", "era5_solar", "era5_precip",
                "elev", "slope", "aspect", "tpi",
                "dw_built", "dw_trees", "dw_water", "dw_grass", "dw_crops", "dw_bare"]
E7_FEATS = E7_S2_FEATS + E7_ENV_FEATS


def _s2_features(aoi: ee.Geometry, year: int) -> ee.Image:
    """Compuesto S2 anual (mediana, enmascarado de nubes) con 6 bandas SR 10-20 m
    + indices espectrales (NDVI, NDBI, NDWI, BSI, Albedo)."""
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    s2 = (ee.ImageCollection(config.COL_S2).filterBounds(aoi).filterDate(start, end)
          .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", config.S2_CLOUDY_PIXEL_MAX)))
    prob = (ee.ImageCollection(config.COL_S2_CLOUDPROB)
            .filterBounds(aoi).filterDate(start, end))
    joined = ee.Join.saveFirst("cloud_prob").apply(
        primary=s2, secondary=prob,
        condition=ee.Filter.equals(leftField="system:index", rightField="system:index"))
    comp = ee.ImageCollection(joined).map(S2._mask_s2).select(S2_SR_BANDS).median()
    comp = comp.multiply(1e-4)
    b = {k: comp.select(v) for k, v in zip(E7_S2_FEATS[:6], S2_SR_BANDS)}
    ndvi = b["s2_nir"].subtract(b["s2_red"]).divide(b["s2_nir"].add(b["s2_red"]))
    ndbi = b["s2_swir1"].subtract(b["s2_nir"]).divide(b["s2_swir1"].add(b["s2_nir"]))
    ndwi = b["s2_green"].subtract(b["s2_nir"]).divide(b["s2_green"].add(b["s2_nir"]))
    bsi = (b["s2_swir1"].add(b["s2_red"]).subtract(b["s2_nir"].add(b["s2_blue"]))
           .divide(b["s2_swir1"].add(b["s2_red"]).add(b["s2_nir"]).add(b["s2_blue"])))
    albedo = (b["s2_blue"].multiply(0.356).add(b["s2_red"].multiply(0.130))
              .add(b["s2_nir"].multiply(0.373)).add(b["s2_swir1"].multiply(0.085))
              .add(b["s2_swir2"].multiply(0.072)).subtract(0.0018).clamp(0, 1))
    sr = comp.rename(E7_S2_FEATS[:6])
    idx = ee.Image.cat([ndvi, ndbi, ndwi, bsi, albedo]).rename(
        ["NDVI", "NDBI", "NDWI", "BSI", "Albedo"])
    return sr.addBands(idx)


def _env_features(aoi: ee.Geometry, year: int) -> ee.Image:
    """Covariables ambientales: ERA5-Land anual (T2m, rocio, viento, radiacion,
    precip), DEM (elev, pendiente, orientacion, TPI) y fracciones de cobertura DW."""
    start = ee.Date.fromYMD(year, 1, 1)
    end = start.advance(1, "year")
    era = (ee.ImageCollection(COL_ERA5).filterDate(start, end).mean())
    t2m = era.select("temperature_2m").subtract(273.15).rename("era5_t2m")
    dew = era.select("dewpoint_temperature_2m").subtract(273.15).rename("era5_dewpoint")
    u = era.select("u_component_of_wind_10m")
    v = era.select("v_component_of_wind_10m")
    wind = u.hypot(v).rename("era5_wind")
    solar = era.select("surface_net_solar_radiation_sum").rename("era5_solar")
    precip = era.select("total_precipitation_sum").rename("era5_precip")

    topo = DW._dem_topo(aoi)                       # elev, slope
    dem = topo.select("elev")
    aspect = ee.Terrain.aspect(dem.setDefaultProjection("EPSG:4326", None, 30)).rename("aspect")
    tpi = dem.subtract(dem.focalMean(5, "circle", "pixels")).rename("tpi")

    probs = DW.dw_composite(aoi, year).select(DW.DW_PROB_BANDS)
    dw = probs.select(["built", "trees", "water", "grass", "crops", "bare"]).rename(
        ["dw_built", "dw_trees", "dw_water", "dw_grass", "dw_crops", "dw_bare"])

    return ee.Image.cat([t2m, dew, wind, solar, precip,
                         topo.select("elev"), topo.select("slope"), aspect, tpi, dw])


def e7_s2_env(aoi: ee.Geometry, year: int, n: int = 6000, holdout: float = 0.30,
              n_trees: int = 200, shrinkage: float = 0.05, seed: int = 42,
              importance: bool = True) -> Dict:
    """E7: predice LST diurna 10 m desde Sentinel-2 + covariables ambientales.

    Target = LST Landsat 30 m (mediana anual). Entrena GradientTreeBoost tabular
    sobre S2 (6 bandas + 5 indices) + ambientales (ERA5, DEM, cobertura DW). Devuelve
    lst10, target, metrics (hold-out) y, si importance, feature importances (dict).
    """
    comp = L.annual_composite(L.collection(aoi, year, _sensors(year)), aoi)
    target = comp.select("LST_C")

    feats_img = _s2_features(aoi, year).addBands(_env_features(aoi, year))
    stack = feats_img.addBands(target.rename("LST")).updateMask(target.mask())

    train, test = _sampled_split(stack, aoi, config.SCALE_LANDSAT, n, holdout, seed)
    clf = _train_gtb(train, E7_FEATS, n_trees, shrinkage)
    metrics = _regression_metrics(test, clf, E7_FEATS)

    lst10 = feats_img.classify(clf).rename("LST_day_10m")
    out = {"lst10": lst10, "target": target, "metrics": metrics, "clf": clf}
    if importance:
        out["importance"] = clf.explain().get("importance")
    return out


def e7_night(aoi: ee.Geometry, year: int, n: int = 5000, holdout: float = 0.30,
             n_trees: int = 200, shrinkage: float = 0.05, seed: int = 42,
             residual_correction: bool = True, importance: bool = True) -> Dict:
    """E7 nocturna: downscaling de LST MODIS noche (1 km) a 10 m usando S2 +
    covariables ambientales (mismo esquema TsHARP que `e4_night`, con features
    interpretables en vez de embeddings). Sin validacion termica fina nocturna."""
    region = aoi.buffer(config.MODIS_BUFFER_M)
    proj1km = ee.Projection(config.CRS_OUT).atScale(config.SCALE_MODIS)

    md = M.annual_daynight(aoi, year)
    night1km = md.select("LST_night").reproject(proj1km)

    feats_img = _s2_features(region, year).addBands(_env_features(region, year))
    stack = feats_img.addBands(night1km.rename("LST")).updateMask(night1km.mask())
    train, test = _sampled_split(stack, region, config.SCALE_MODIS, n, holdout, seed)
    clf = _train_gtb(train, E7_FEATS, n_trees, shrinkage)
    metrics = _regression_metrics(test, clf, E7_FEATS)

    proj10 = ee.Projection(config.CRS_OUT).atScale(config.SCALE_DW)
    pred10 = feats_img.classify(clf).rename("LST_night_10m").setDefaultProjection(proj10)
    if residual_correction:
        pred1km = (pred10.reduceResolution(ee.Reducer.mean(), maxPixels=12000)
                   .reproject(proj1km))
        resid = night1km.subtract(pred1km)
        pred10 = pred10.add(resid.resample("bilinear")).rename("LST_night_10m")

    out = {"lst10": pred10.clip(aoi), "target_1km": night1km.clip(aoi),
           "metrics": metrics, "clf": clf}
    if importance:
        out["importance"] = clf.explain().get("importance")
    return out


# ---------------------------------------------------------------------------
# SUHI reconstruido (mediana urbano - mediana bosque_ref)
# ---------------------------------------------------------------------------
def suhi_from_lst(lst: ee.Image, urbano_max: ee.Image, bosque_ref: ee.Image,
                  aoi: ee.Geometry, scale: float, tile_scale: int = 16
                  ) -> ee.Dictionary:
    """SUHI = mediana(LST | urbano_max) - mediana(LST | bosque_ref), server-side.

    Devuelve dict {urbano, bosque, suhi} en C. `lst` puede ser fina (10 m) o
    gruesa; `scale` fija la resolucion de reduccion. Para LST fina proveniente de
    un clasificador (E4), enmascarar ANTES de reducir restringe la evaluacion del
    GTB a los pixeles bajo cada mascara (evita "User memory limit exceeded"); un
    tileScale alto (16) trocea aun mas la reduccion.
    """
    def med(mask):
        return ee.Number(lst.updateMask(mask).reduceRegion(
            reducer=ee.Reducer.median(), geometry=aoi, scale=scale,
            maxPixels=int(1e13), bestEffort=True, tileScale=tile_scale).values().get(0))

    u = med(urbano_max.unmask(0).selfMask())
    b = med(bosque_ref.unmask(0).selfMask())
    return ee.Dictionary({"urbano": u, "bosque": b, "suhi": u.subtract(b)})


def _sensors(year: int) -> List[str]:
    if year < 2013:
        return ["L5", "L7"]
    if year == 2013:
        return ["L5", "L7", "L8"]
    return ["L8", "L9"]
