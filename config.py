"""Configuracion central de la variante GEE del protocolo SUHI Amazonia v4.5/v4.6.

Este archivo concentra todos los parametros del flujo. La filosofia de esta
variante es la INVERSA del protocolo v4.5 original:

  - v4.5 : GEE = solo descarga de escenas crudas; el computo se hace local (Python).
  - VARIANTE GEE (este repo): GEE = motor de PROCESAMIENTO. Todo el enmascarado
    de calidad, escalado a temperatura, composicion anual, calculo de SUHI y UTFVI
    se ejecuta server-side en Earth Engine. NO se descargan imagenes crudas: solo
    se bajan los PRODUCTOS ya procesados y recortados al AOI de interes.

Se excluye deliberadamente todo lo que requiere IA / aprendizaje automatico
(downscaling XGBoost P5, reconstruccion ECOSTRESS con CatBoost P3, SHAP, HVI P11
social, LCZ reentrenado P8), conforme al pedido del caso piloto.
"""

from __future__ import annotations

import os

# ---------------------------------------------------------------------------
# Earth Engine
# ---------------------------------------------------------------------------
# Proyecto de Earth Engine. Configurable por entorno para que el repositorio sea
# reutilizable por terceros: export GEE_PROJECT=<tu-proyecto>
GEE_PROJECT = os.environ.get("GEE_PROJECT", "islas-de-calor-484915")

# ---------------------------------------------------------------------------
# Rutas (configurables por variable de entorno; los valores por defecto son los
# del entorno de desarrollo original y se sobreescriben con SUHI_INTERIM_DIR /
# SUHI_OUTPUT_DIR sin tocar el codigo).
# ---------------------------------------------------------------------------
# AOI y mascaras ya delimitadas por el pipeline local (se reutilizan, no se recalculan).
INTERIM_DIR = os.environ.get(
    "SUHI_INTERIM_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026\data\interim")
# Salida de esta variante GEE.
OUTPUT_DIR = os.environ.get(
    "SUHI_OUTPUT_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee")

# ---------------------------------------------------------------------------
# Ventana temporal (v4.6: la unidad de composicion es el ANO CALENDARIO)
# ---------------------------------------------------------------------------
# Dynamic World (mascaras urbano/bosque) existe desde 2015-06-27; el primer ano
# calendario COMPLETO de DW es 2016. Para 2016+ las mascaras se derivan de DW.
# Para anos previos (historico L5/L7, termico desde 1985) las mascaras anuales se
# derivan de MapBiomas Peru Coleccion 3 (ver seccion MapBiomas mas abajo).
YEAR_START = 2016          # primer ano completo de Dynamic World
YEAR_END = 2025            # ultimo ano completo/parcial a procesar
# Historico L5/L7 (P9, tendencias multidecadales). El termico Landsat existe
# desde 1984 (L5 TM), pero la mascara MapBiomas arranca en 1985 -> ese es el
# primer ano procesable con SUHI completo.
INCLUDE_HISTORIC_L57 = True
HISTORIC_YEAR_START = 1985

# ---------------------------------------------------------------------------
# Colecciones GEE (seccion 4 de la metodologia)
# ---------------------------------------------------------------------------
COL_L5 = "LANDSAT/LT05/C02/T1_L2"
COL_L7 = "LANDSAT/LE07/C02/T1_L2"
COL_L8 = "LANDSAT/LC08/C02/T1_L2"
COL_L9 = "LANDSAT/LC09/C02/T1_L2"
COL_MOD11 = "MODIS/061/MOD11A1"     # Terra dia/noche
COL_MYD11 = "MODIS/061/MYD11A1"     # Aqua dia/noche
COL_S2 = "COPERNICUS/S2_SR_HARMONIZED"
COL_S2_CLOUDPROB = "COPERNICUS/S2_CLOUD_PROBABILITY"
COL_DW = "GOOGLE/DYNAMICWORLD/V1"
COL_DEM = "COPERNICUS/DEM/GLO30"

# ---------------------------------------------------------------------------
# MapBiomas Peru (mascaras anuales del periodo historico, pre-Dynamic World)
# ---------------------------------------------------------------------------
# Imagen unica con una banda por ano: classification_1985 ... classification_2024.
# Verificado en GEE (2026-07): 40 bandas; sobre el AOI de Iquitos la clase 24
# (infraestructura urbana) crece 2572 -> 5412 px (a 120 m) entre 1985 y 2024.
COL_MAPBIOMAS = ("projects/mapbiomas-public/assets/peru/collection3/"
                 "mapbiomas_peru_collection3_integration_v1")
MAPBIOMAS_YEAR_START = 1985
MAPBIOMAS_YEAR_END = 2024
MB_URBAN_CLASS = 24         # infraestructura urbana
MB_FOREST_CLASS = 3         # bosque (tierra firme); 6 = bosque inundable se excluye
SCALE_MAPBIOMAS = 30        # m (resolucion nativa Landsat de MapBiomas)
# Leyenda (codigos estandar MapBiomas presentes en el AOI amazonico); usada para
# el metodo D por clase en los anos historicos.
MB_NAMES = {
    3:  "bosque",
    6:  "bosque_inundable",
    11: "veg_natural_inundable",
    15: "pasto",
    21: "mosaico_agropecuario",
    23: "playa_arenal",
    24: "infraestructura_urbana",
    25: "otra_area_sin_vegetacion",
    30: "mineria",
    33: "rio_lago",
}

# ---------------------------------------------------------------------------
# Filtros de seleccion (secciones 4.1 - 4.8)
# ---------------------------------------------------------------------------
CLOUD_COVER_MAX = 40        # umbral de nubosidad de escena (coincide con codigo base)
ST_QA_MAX_K = 5.0           # incertidumbre termica ST_QA < 5 K (4.1.5, estandar)
S2_CLOUDY_PIXEL_MAX = 35    # 4.3.1
S2_CLOUDPROB_MAX = 40       # s2cloudless (4.3.1)
DW_START = "2015-06-27"     # Dynamic World disponible desde esta fecha

# Factores de escala Landsat C2 L2 (comun a L5/7/8/9)
LST_SCALE = 0.00341802
LST_OFFSET = 149.0
SR_SCALE = 0.0000275
SR_OFFSET = -0.2

# ---------------------------------------------------------------------------
# Umbrales de delimitacion urbano/bosque (manifest_delimitacion.json + secc. 9)
# ---------------------------------------------------------------------------
DW_BUILT_THRESH = 0.3       # nucleo urbano calibrado Amazonia periurbana (9.3)
# Limpieza morfologica de la mascara urbana (1.4.4 Paso 3-4), estilo codigo base
# SUHI_LST_Analysis_GEE.js: apertura (focal_min->focal_max) elimina speckle
# aislado; cierre (focal_max->focal_min) suaviza el borde y rellena huecos
# pequenos. Solo operaciones FOCALES (toleran teselado/export; connectedComponents
# no). El cierre con radio mayor rellena huecos mas grandes.
URBAN_OPEN_RADIUS_PX = 2    # radio de apertura (px a 10 m) -> quita motas < ~2 px
URBAN_CLOSE_RADIUS_PX = 5   # radio de cierre (px a 10 m) -> rellena huecos <~ 10 px (~100 m)
DW_TREES_THRESH = 0.7       # bosque estable de referencia (9.6)
DW_FLOODED_MAX = 0.1        # excluir vegetacion inundable (9.6)
DW_WATER_MAX = 0.10
DW_CROPS_MAX = 0.20
DW_BARE_MAX = 0.10
URBAN_EDGE_BUFFER_M = 500   # anillo de transicion excluido de la referencia (paso 6)
REF_BANDA_ELEV_M = 150      # banda altitudinal comparable (selva baja, 9.6)
REF_SLOPE_MAX_DEG = 15.0

# Meses de estacion seca por subregion (calendario subregional, 18.3/18.4).
# La mascara bosque_ref_fijo se ancla a la estacion seca porque la clasificacion
# Dynamic World es mas limpia y estable (9.6 / enmienda anual v4.6). NO define el
# periodo de la LST analizada, que es anual.
# Iquitos pertenece a la llanura de Loreto: periodo menos lluvioso jun-sep.
DRY_SEASON_MONTHS = {
    "loreto_ucayali": [6, 7, 8, 9],       # llanura amazonica (Loreto/Ucayali)
    "selva_alta_norte": [6, 7, 8, 9],     # Amazonas/San Martin/Cajamarca (jungla alta N)
    "selva_alta_central": [6, 7, 8, 9, 10],  # Huanuco/Junin/Pasco (jungla alta central)
    "selva_sur": [5, 6, 7, 8, 9, 10],     # Madre de Dios
}
# Subregion climatica de cada ciudad (define la estacion seca para anclar el
# bosque_ref; NO afecta la LST anual). Solo las 4 lowland/sur estaban asignadas;
# el resto (selva alta N y central) se asignan por region politica/geografica.
CITY_SUBREGION = {
    # llanura amazonica
    "iquitos": "loreto_ucayali", "pucallpa": "loreto_ucayali",
    "yurimaguas": "loreto_ucayali",
    # selva alta norte (Amazonas, San Martin, Cajamarca)
    "bagua_grande": "selva_alta_norte", "chachapoyas": "selva_alta_norte",
    "jaen": "selva_alta_norte", "moyobamba": "selva_alta_norte",
    "nueva_cajamarca": "selva_alta_norte", "rioja": "selva_alta_norte",
    "tarapoto": "selva_alta_norte", "tocache": "selva_alta_norte",
    # selva alta central (Huanuco, Junin)
    "tingo_maria": "selva_alta_central", "la_merced": "selva_alta_central",
    "satipo": "selva_alta_central",
    # selva sur (Madre de Dios)
    "puerto_maldonado": "selva_sur",
}
DEFAULT_SUBREGION = "loreto_ucayali"

# ---------------------------------------------------------------------------
# Control de cobertura valida sobre las mascaras (criterio C5, 4.1.7)
# ---------------------------------------------------------------------------
COVERAGE_MIN = 0.60         # fraccion minima de pixeles validos por mascara
COVERAGE_PUBLISHABLE = 0.90 # calidad publicable
MIN_SCENES_YEAR = 3         # N minimo de escenas Landsat utiles por ano (4.1.6)
# Control de plausibilidad fisica (descarta compuestos contaminados por nube
# residual que sobreviven al filtro de cobertura). La SUHI diurna urbano-bosque
# es positiva; la LST diurna del bosque amazonico ronda 29-35 C (nunca < 27).
SUHI_MIN_PLAUSIBLE_C = 0.0     # SUHI A <= 0 => contaminacion (urbano "mas frio")
REF_LST_MIN_PLAUSIBLE_C = 27.0 # ref. bosque por debajo => nube residual (TIERRA BAJA)

# --- Correccion por ALTITUD del umbral fisico de referencia de bosque ---------
# El umbral de 27 C se calibro para ciudades amazonicas de TIERRA BAJA (~150 m;
# p.ej. Iquitos 106 m). En ciudades andinas / de altura (Chachapoyas ~2300 m,
# La Merced, Jaen alto) la LST diurna del bosque es genuinamente mas fria por el
# gradiente termico ambiental (~6.5 C/km), NO por nube residual: aplicar 27 C fijo
# descarta TODA la serie valida (chachapoyas: 24/24 anos con escenas -> descartados;
# la_merced: ~26). Se corrige bajando el umbral segun la elevacion de la ciudad
# sobre la cota base amazonica, con un piso duro que aun atrapa contaminacion gruesa
# (nube/nieve) a cualquier altitud. El control SUHI_A > 0 se mantiene sin cambio.
LST_LAPSE_RATE_C_PER_M = 0.0065  # gradiente termico ambiental estandar ~6.5 C/km
REF_ELEV_BASELINE_M = 150.0      # cota (m) donde aplica el umbral base de 27 C
REF_LST_MIN_FLOOR_C = 12.0       # piso: aun corrigiendo por altura, ref < 12 C => contaminacion


def ref_lst_min_plausible(elev_m):
    """Umbral fisico minimo de LST de bosque (C) ajustado por altitud.

    Devuelve el umbral base de TIERRA BAJA (REF_LST_MIN_PLAUSIBLE_C) y lo baja
    ~6.5 C/km por cada metro de elevacion sobre la cota amazonica base, acotado
    por un piso duro. `elev_m` None => sin correccion (umbral base), para no alterar
    el comportamiento historico cuando no se dispone de la elevacion de la ciudad.
    """
    if elev_m is None:
        return REF_LST_MIN_PLAUSIBLE_C
    ajustado = REF_LST_MIN_PLAUSIBLE_C - LST_LAPSE_RATE_C_PER_M * max(0.0, elev_m - REF_ELEV_BASELINE_M)
    return max(REF_LST_MIN_FLOOR_C, ajustado)


# --- Umbrales NOCTURNOS (ASTER/ECOSTRESS), tambien ajustados por altitud -----
# El enmascarado de nube del termico nocturno usa un PISO fisico de LST (bosque
# amazonico despejado >= ~18 C de noche por inercia del dosel + humedad; por
# debajo = nube fria) y un rango de MEDIANA de escena para descartar bruma. Ambos
# se calibraron en TIERRA BAJA y sufren el MISMO problema que el umbral diurno:
# en ciudades de altura la LST nocturna es genuinamente mas fria por el gradiente
# ambiental, de modo que un piso fijo de 18 C enmascara TODA la escena como nube
# (verificado: chachapoyas 2444 m -> frac_clara = 0.0 en todas las noches ASTER,
# 0 escenas usables). Se corrigen con el mismo lapse rate y cota base.
NIGHT_LST_FLOOR_C = 18.0          # piso nocturno de tierra baja (ASTER 'fisico')
NIGHT_LST_FLOOR_MIN_C = 0.0       # piso duro: por debajo de 0 C = nube/nieve segura
ASTER_SCENE_MED_RANGE_C = (18.0, 28.0)    # rango de mediana de escena (tierra baja)
ECOSTRESS_SCENE_MED_RANGE_C = (20.0, 24.0)


# Ciudades de VALLE SECO interandino (Maranon): la correccion por gradiente NO
# aplica. El gradiente estandar supone perfil humedo; un valle seco en sombra
# orografica es anomalamente CALIDO para su altitud, asi que corregir por altura
# desplaza la ventana por debajo de su regimen real y descarta las noches buenas
# (verificado en el inventario ECOSTRESS: jaen 808-1000 m tiene medianas de escena
# hasta 22 C; con la ventana corregida entraban 4 de 36 escenas, con la de tierra
# baja entran las del regimen real). Son las mismas ciudades que ya llevan
# `referencia_no_homologable` por su bosque seco.
DRY_VALLEY_CITIES = {"jaen", "bagua_grande"}
# En esas ciudades la referencia natural es vegetacion lenosa nativa (bosque +
# matorral seco), no bosque humedo: trees + shrub_and_scrub > este umbral (§4.4).
DW_DRY_VALLEY_WOODY_THRESH = 0.5


def elev_for_night_thresholds(city):
    """Elevacion a usar para corregir umbrales nocturnos (None = sin correccion)."""
    if city in DRY_VALLEY_CITIES:
        return None
    return city_elev_m(city)


def _lapse_shift(elev_m):
    """Descenso (C) de la LST esperable por altitud sobre la cota base amazonica."""
    if elev_m is None:
        return 0.0
    return LST_LAPSE_RATE_C_PER_M * max(0.0, elev_m - REF_ELEV_BASELINE_M)


def night_lst_floor(elev_m):
    """Piso fisico de LST nocturna (C) para el enmascarado de nube, por altitud."""
    return max(NIGHT_LST_FLOOR_MIN_C, NIGHT_LST_FLOOR_C - _lapse_shift(elev_m))


def night_scene_med_range(elev_m, base=None):
    """Rango (lo, hi) de mediana de escena nocturna aceptable, por altitud."""
    lo, hi = base or ASTER_SCENE_MED_RANGE_C
    d = _lapse_shift(elev_m)
    return (max(NIGHT_LST_FLOOR_MIN_C, lo - d), hi - d)


# Soporte minimo de una mascara en la grilla de 1 km (MODIS/VIIRS) para que la
# mediana zonal sea interpretable. Por debajo, el nucleo urbano o la referencia de
# bosque no estan resueltos por el sensor grueso: el valor se marca como debil
# (o la ciudad como no resoluble si es 0) en vez de reportarse como si tal cosa.
MIN_PX_1KM = 10


def city_elev_m(city):
    """Elevacion mediana del AOI (m) leida del reporte de calidad ya generado.

    Evita depender de GEE en los procesadores locales (ASTER/ECOSTRESS). Devuelve
    None si el reporte no existe todavia, en cuyo caso los umbrales quedan en su
    valor de tierra baja (comportamiento historico).
    """
    import json
    import os
    fp = os.path.join(city_output_dir(city), "reporte_calidad.json")
    try:
        with open(fp, encoding="utf-8") as fh:
            d = json.load(fh)
        v = d.get("criterio_plausibilidad_fisica", {}).get("elevacion_aoi_mediana_m")
        return float(v) if v is not None else None
    except Exception:
        return None

# ---------------------------------------------------------------------------
# Parametros de exportacion / descarga
# ---------------------------------------------------------------------------
SCALE_LANDSAT = 30          # m
SCALE_MODIS = 1000          # m
SCALE_S2 = 10               # m
SCALE_DW = 10               # m (urbano_t / dw_label; detalle de la mancha urbana)
# bosque_ref es una region amplia usada solo como referencia zonal (la SUHI se
# calcula a 30 m). Computarla/descargarla a 30 m aligera ~9x el compuesto de
# estacion seca multianual sin afectar el resultado.
SCALE_REF_M = 30
CRS_OUT = "EPSG:32718"      # UTM 18S (Iquitos), coherente con el AOI local
MODIS_BUFFER_M = 20000      # buffer especifico MODIS (7.1 / 4.8.5)
NODATA = -9999.0
# Presupuesto de bytes por peticion getDownloadURL (limite ~ 32-48 MB). Se tesela
# automaticamente si el producto lo excede.
DOWNLOAD_TILE_BYTE_BUDGET = 26_000_000

# ---------------------------------------------------------------------------
# Eventos climaticos / naturales para contextualizar la serie SUHI (analisis)
# ---------------------------------------------------------------------------
# ENSO: fases El Nino / La Nina segun el indice ONI de NOAA CPC (umbral +/-0.5,
# >=5 trimestres consecutivos). Se listan los eventos MODERADOS o mayores
# (|ONI pico| >~ 1.0), que son los que modulan de forma detectable el clima
# amazonico. El rango es en ANO CALENDARIO (coherente con el compuesto anual);
# como el ENSO alcanza su pico en DEF, un evento suele abarcar dos anos.
# Sequias/inundaciones amazonicas extremas y el forzamiento volcanico (Pinatubo)
# se incluyen como eventos puntuales documentados en la literatura (Marengo et al.,
# Lewis et al., Espinoza et al.; SENAMHI Peru). intensidad: 1=debil..4=muy fuerte.
# kind: el_nino | la_nina | sequia | inundacion | volcanico.
CLIMATE_EVENTS = [
    # --- El Nino (ONI >= +0.5) ---
    dict(kind="el_nino", y0=1986, y1=1987, intensidad=2, oni=+1.6, label="El Nino 86-87"),
    dict(kind="el_nino", y0=1991, y1=1992, intensidad=3, oni=+1.7, label="El Nino 91-92"),
    dict(kind="el_nino", y0=1997, y1=1998, intensidad=4, oni=+2.4, label="El Nino 97-98"),
    dict(kind="el_nino", y0=2002, y1=2003, intensidad=2, oni=+1.3, label="El Nino 02-03"),
    dict(kind="el_nino", y0=2009, y1=2010, intensidad=2, oni=+1.6, label="El Nino 09-10"),
    dict(kind="el_nino", y0=2015, y1=2016, intensidad=4, oni=+2.6, label="El Nino 15-16"),
    dict(kind="el_nino", y0=2023, y1=2024, intensidad=3, oni=+2.0, label="El Nino 23-24"),
    # --- La Nina (ONI <= -0.5) ---
    dict(kind="la_nina", y0=1988, y1=1989, intensidad=3, oni=-1.9, label="La Nina 88-89"),
    dict(kind="la_nina", y0=1999, y1=2000, intensidad=2, oni=-1.7, label="La Nina 99-00"),
    dict(kind="la_nina", y0=2007, y1=2008, intensidad=3, oni=-1.6, label="La Nina 07-08"),
    dict(kind="la_nina", y0=2010, y1=2012, intensidad=3, oni=-1.6, label="La Nina 10-12"),
    dict(kind="la_nina", y0=2020, y1=2022, intensidad=2, oni=-1.3, label="La Nina 20-22"),
    # --- Sequias amazonicas extremas (rios historicamente bajos) ---
    dict(kind="sequia", y0=2005, y1=2005, intensidad=3, label="Sequia 2005 (Atlantico)"),
    dict(kind="sequia", y0=2010, y1=2010, intensidad=4, label="Sequia 2010"),
    dict(kind="sequia", y0=2016, y1=2016, intensidad=3, label="Sequia 2016"),
    dict(kind="sequia", y0=2023, y1=2024, intensidad=4, label="Sequia 2023-24 (record)"),
    # --- Inundaciones record en la Amazonia peruana/central ---
    dict(kind="inundacion", y0=2012, y1=2012, intensidad=3, label="Creciente 2012 (record Iquitos)"),
    dict(kind="inundacion", y0=2015, y1=2015, intensidad=2, label="Creciente 2015"),
    dict(kind="inundacion", y0=2021, y1=2021, intensidad=3, label="Creciente 2021"),
    # --- Forzamiento volcanico (aerosol estratosferico -> enfriamiento) ---
    dict(kind="volcanico", y0=1991, y1=1993, intensidad=3,
         label="Erupcion Pinatubo (jun 1991)"),
]

# ---------------------------------------------------------------------------
# UTFVI: clasificacion ecologica (Zhang et al. 2006; Tabla 6)
# ---------------------------------------------------------------------------
# umbrales en unidades UTFVI (adimensional); clase, etiqueta, [min, max)
UTFVI_CLASSES = [
    (1, "Excelente",   -1e9,   0.000),
    (2, "Bueno",        0.000, 0.005),
    (3, "Normal",       0.005, 0.010),
    (4, "Malo",         0.010, 0.015),
    (5, "Peor",         0.015, 0.020),
    (6, "El peor",      0.020, 1e9),
]

# ---------------------------------------------------------------------------
# Ciudades del piloto (AOI se lee de INTERIM_DIR/<ciudad>/aoi_fijo.gpkg)
# ---------------------------------------------------------------------------
CIUDADES_PILOTO = ["iquitos"]


def city_output_dir(ciudad: str) -> str:
    return os.path.join(OUTPUT_DIR, ciudad)
