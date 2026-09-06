"""Producto 1 (LST Landsat 30 m) + indices espectrales + composites RGB.

Todo el procesamiento (enmascarado QA_PIXEL, filtro ST_QA, escalado a Celsius,
indices, composicion anual mediana + p90 + count) se ejecuta en GEE. Cadena
unica para L5/L7/L8/L9 con parametrizacion de bits por sensor (secc. 4.7.2, 6.2).
"""

from __future__ import annotations

import time
from typing import Dict, List

import ee

import config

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
    """Mascara QA_PIXEL: bits binarios + bits de CONFIANZA (Tabla 3).

    Binarios: nube dilatada(1), cirros(2, solo L8/9), nube(3), sombra(4).
    Confianza: nube(8-9), sombra(10-11) y cirros(14-15, solo L8/9) se descartan
    cuando son media/alta (valor >= 2). Los bits binarios marcan la nube densa;
    los de confianza son los que atrapan la NUBE FINA que, si entra, no se ve en
    el pixel pero enfria el compuesto (ver cribado por escena en `collection`).
    """
    qa = img.select("QA_PIXEL")
    m = (qa.bitwiseAnd(1 << 1).eq(0)
         .And(qa.bitwiseAnd(1 << 3).eq(0))
         .And(qa.bitwiseAnd(1 << 4).eq(0))
         .And(qa.rightShift(8).bitwiseAnd(3).lt(2))       # confianza de nube
         .And(qa.rightShift(10).bitwiseAnd(3).lt(2)))     # confianza de sombra
    if cirrus:
        m = (m.And(qa.bitwiseAnd(1 << 2).eq(0))
             .And(qa.rightShift(14).bitwiseAnd(3).lt(2)))  # confianza de cirros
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

    # Componente HUMEDAD de la transformacion tasseled cap. Es la capa de humedad
    # que pide el RSEI (§6.5): el NDWI de McFeeters es un indice de LAMINA DE
    # AGUA, esta anticorrelacionado con el NDVI y no sirve para ese papel.
    # Coeficientes de reflectancia por sensor: Crist (1985) para TM/ETM+ y Baig
    # et al. (2014) para OLI, que son los que usa la literatura de RSEI.
    cw = ((0.1511, 0.1973, 0.3283, 0.3407, -0.7117, -0.4559) if bands["cirrus"]
          else (0.0315, 0.2021, 0.3102, 0.1594, -0.6806, -0.6109))
    wet = (blue.multiply(cw[0]).add(green.multiply(cw[1])).add(red.multiply(cw[2]))
           .add(nir.multiply(cw[3])).add(swir1.multiply(cw[4]))
           .add(swir2.multiply(cw[5])).rename("WET"))

    optical = (ee.Image.cat([
        ndvi, ndbi, ndwi, bsi, albedo, wet,
        red.rename("red"), green.rename("green"), blue.rename("blue"),
        nir.rename("nir"), red.rename("red_fcc"), green.rename("green_fcc"),
    ]).updateMask(cloud))

    out = (lst.addBands(optical)
           .copyProperties(img, img.propertyNames()))
    return ee.Image(out)


def screen_scene(img: ee.Image, aoi: ee.Geometry, elev_m: float = None) -> ee.Image:
    """Marca una escena como valida/invalida segun su PLAUSIBILIDAD FISICA.

    Mismo criterio ya validado de noche en ECOSTRESS/ASTER, trasladado al dia: el
    QA por pixel no detecta la nube fina, asi que se evalua la ESCENA COMPLETA
    sobre el AOI antes de componer.

    Se rechaza si la mediana cae por debajo del sobre fisico del bioma (ajustado
    por altitud) o si el CONTRASTE (p95-p05) sale de rango:
      - contraste MUY BAJO  -> velo uniforme de nube fina (campo termico plano;
        una escena real con ciudad, bosque y rio abarca varios grados);
      - contraste MUY ALTO  -> nube parcial mezclada con superficie despejada.

    Devuelve la imagen con las propiedades `scene_med_C`, `scene_contrast_C` y
    `scene_ok` (1/0), de modo que el descarte queda auditable escena por escena.
    """
    # UNA sola reduccion por escena (percentiles + conteo combinados). Hacer dos
    # reducciones separadas duplicaba las agregaciones concurrentes y disparaba
    # `Too many concurrent aggregations` (429) en los años con muchas escenas.
    st = img.select("LST_C").reduceRegion(
        reducer=(ee.Reducer.percentile([5, 50, 95])
                 .combine(ee.Reducer.count(), sharedInputs=True)),
        geometry=aoi, scale=config.SCENE_SCREEN_SCALE_M, maxPixels=int(1e12),
        bestEffort=True, tileScale=4)

    def _num(clave, defecto=-999):
        """Estadistico como numero; una escena SIN pixeles validos (100 %
        enmascarada) devuelve null -> centinela que la hace fallar el cribado,
        en vez de romper la evaluacion de la coleccion."""
        v = st.get(clave)
        return ee.Number(ee.Algorithms.If(v, v, defecto))

    p05, med, p95 = _num("LST_C_p5"), _num("LST_C_p50"), _num("LST_C_p95")
    contraste = p95.subtract(p05)

    # Fraccion del AOI con LST valida: del mismo conteo, sin otra reduccion. El
    # contraste solo es diagnostico si la escena cubre area suficiente: un
    # recorte pequeño (p. ej. solo bosque tras enmascarar la nube) es homogeneo
    # POR SER PEQUEÑO, no por estar velado, y rechazarlo descartaria dato limpio.
    # Verificado: en 1994 (año publicable) una escena de mediana 32.6 C -sana-
    # caia solo por contraste bajo.
    n_val = _num("LST_C_count", 0)
    n_tot = ee.Number(aoi.area(maxError=100)).divide(
        config.SCENE_SCREEN_SCALE_M ** 2).max(1)
    frac = n_val.divide(n_tot).min(1)

    med_min = config.scene_lst_med_min(elev_m)
    # Criterio PRIMARIO: la mediana. Un velo o una nube parcial deprimen la
    # temperatura de la escena; es la señal comun a ambas firmas.
    ok_med = med.gte(med_min).And(med.lte(config.SCENE_LST_MED_MAX_C))
    # Criterio SECUNDARIO: el contraste, solo con cobertura suficiente.
    ok_con = (contraste.gte(config.SCENE_CONTRAST_MIN_C)
              .And(contraste.lte(config.SCENE_CONTRAST_MAX_C))
              .Or(frac.lt(config.SCENE_SCREEN_MIN_COV)))
    ok = ok_med.And(ok_con)
    return img.set("scene_med_C", med, "scene_contrast_C", contraste,
                   "scene_cov_aoi", frac, "scene_ok", ee.Number(ok).int())


def collection(aoi: ee.Geometry, year: int, sensors: List[str],
               screen: bool = True, elev_m: float = None) -> ee.ImageCollection:
    """Coleccion Landsat anual combinada y procesada para los sensores dados.

    Con `screen=True` (por defecto) se aplica el cribado por escena de
    `screen_scene`: las escenas veladas por nube fina se descartan ANTES de
    componer, en vez de contaminar el compuesto y descartar el año entero
    despues. `elev_m` ajusta el umbral por altitud; None = tierra baja.
    """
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
    if screen:
        merged = _aplicar_cribado(merged, aoi, elev_m)
    return merged


def _aplicar_cribado(col: ee.ImageCollection, aoi: ee.Geometry,
                     elev_m: float = None) -> ee.ImageCollection:
    """Evalua el cribado UNA VEZ y devuelve la coleccion filtrada por id.

    Es deliberado no devolver `col.map(screen_scene).filter(...)`: esa coleccion
    arrastra un reduceRegion POR ESCENA que se re-evalua en cada uso posterior
    (compuesto, descarga, estadistica), y en los años con ~20 escenas dispara
    `Too many concurrent aggregations` (429), tumbando el año completo.

    Aqui el cribado se resuelve en UNA sola peticion (`aggregate_array` sobre los
    ids que pasan) y lo que se devuelve es una coleccion filtrada por lista de
    ids: sin computo incrustado, tan barata de usar como la original.
    """
    marcada = col.map(lambda im: screen_scene(im, aoi, elev_m))
    ok = marcada.filter(ee.Filter.eq("scene_ok", 1))
    for intento in range(4):
        try:
            ids = ok.aggregate_array("system:index").getInfo()
            break
        except Exception:
            if intento == 3:
                # si el cribado no se puede evaluar, es preferible seguir con la
                # coleccion sin cribar que perder el año entero
                return col
            time.sleep(15 * (intento + 1))
    return col.filter(ee.Filter.inList("system:index", ids))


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
