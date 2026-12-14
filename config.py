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
# COLECCION 4 (desde 2026-09-04). La C3 llegaba solo a 2024 (40 bandas) y obligaba a
# cerrar la serie MapBiomas un ano antes que la principal; la C4 tiene 41 bandas,
# classification_1985 ... classification_2025, verificado contra el asset.
COL_MAPBIOMAS = ("projects/mapbiomas-public/assets/peru/collection4/"
                 "mapbiomas_peru_collection4_coverage_v1")
MAPBIOMAS_YEAR_START = 1985
MAPBIOMAS_YEAR_END = 2025   # LIMITE DURO DE LA FUENTE (ultima banda del asset)
# Contraste C3 vs C4 en el ano solapado 2024, sobre la rejilla local de cada ciudad
# (evalua_mapbiomas_c4.py -> mapbiomas_c3_vs_c4_2024.csv): acuerdo global mediana
# 87.8 %, IoU de la clase urbana mediana 0.96, diferencia de area urbana mediana
# -0.1 %. 12 de 15 ciudades son intercambiables. Tres no: Jaen (-22 %), Bagua
# Grande (-22 %) y Chachapoyas (-46 %), y es una correccion real, no cosmetica: lo
# que la C3 llamaba urbano la C4 lo reparte en 66 (matorral y otros arbustales) y
# 68 (otra area natural sin vegetacion). La firma termica lo confirma -en Jaen la
# clase 66 esta a +15.3 C sobre el bosque y la 24 a +15.0 C-: matorral seco de
# valle termicamente indistinguible del asfalto. Es el sesgo de "valle seco" que ya
# se sospechaba (ver run_sensibilidad_ref_valle_seco.py y DRY_VALLEY_CITIES).
#
# Renumeraciones C3 -> C4 (rompen cualquier codigo que fije IDs a mano):
#   29 -> 92 (superficie rocosa), 32 -> 52 (salina costera),
#   11 se divide en 51 (herbazal inundable de tierras bajas) y 82 (altoandino),
#   72 (otros cultivos) desaparece.
# La 24 (infraestructura urbana) NO cambia: es la unica que usa el pipeline.
# Verificado en el AOI de Iquitos: la 24 crece 40 834 px (1985) -> 86 767 px (2025).
MB_URBAN_CLASS = 24         # infraestructura urbana
MB_FOREST_CLASS = 3         # bosque (tierra firme); 6 = bosque inundable se excluye
SCALE_MAPBIOMAS = 30        # m (resolucion nativa Landsat de MapBiomas)
# Leyenda de la COLECCION 4 (codigos presentes en los AOI amazonicos); usada para
# el metodo D por clase en los anos historicos. Verificado sobre los 15 AOI: las
# clases que aparecen son 3, 6, 15, 21, 23, 24, 25, 30, 33, 51 y 68; en los valles
# secos (Jaen, Bagua Grande, Chachapoyas) aparece ademas la 66, que la C3 asignaba
# en parte a la 24. Se incluyen tambien las renumeradas para que un AOI nuevo no
# caiga en "clase_<id>" sin nombre.
# Verificado sobre los 15 mb_label de 2024 (build_leyenda_mapbiomas.py ->
# leyenda_mapbiomas_c4_uso.csv): aparecen realmente 17 clases. Las 4, 9, 35 y 40
# faltaban aqui y el metodo D por cobertura las reportaba como "clase_<id>".
MB_NAMES = {
    3:  "bosque",
    4:  "bosque_seco",                        # presente en 6 AOI (valles secos)
    6:  "bosque_inundable",
    9:  "plantacion_forestal",
    11: "formacion_herbacea_inundable",
    12: "formacion_herbacea",
    15: "pasto",
    21: "mosaico_agropecuario",
    23: "playa",
    24: "infraestructura_urbana",
    25: "otra_area_antropica_sin_vegetacion",
    30: "mineria",
    33: "rio_lago",
    35: "palma_aceitera",
    40: "arroz",
    51: "herbazal_inundable_tierras_bajas",   # C4: desdobla la 11 de la C3
    52: "superficie_salina_costera",          # C4: antes 32
    66: "matorral_y_otros_arbustales",
    68: "otra_area_natural_sin_vegetacion",
    82: "herbazal_inundable_altoandino",      # C4: desdobla la 11 de la C3
    92: "superficie_rocosa",                  # C4: antes 29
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

# ---------------------------------------------------------------------------
# MASCARAS FIJAS CANONICAS (decision del autor, 2026-12-09)
# ---------------------------------------------------------------------------
# Ningun dato del estudio debe depender de Dynamic World. Las tres mascaras
# fijas pasan a ser las derivadas SOLO de MapBiomas Peru C4, que produce
# build_mascaras_mapbiomas_fijas.py:
#
#   mask_urbano_max_mb.tif        union de urbano_t MapBiomas 1985-2025
#   mask_impermeable_max_mb.tif   union de impermeable MapBiomas 1985-2025
#   mask_bosque_ref_fijo_mb.tif   bosque admisible en TODOS los anos 2000-2025
#
# Las de DW (`mask_urbano_max.tif`, `mask_impermeable_max.tif`,
# `mask_bosque_ref_fijo.tif`) se conservan en disco como historico del proyecto
# y solo las leen los scripts de la rama DW retirada (rebuild_dw_series_local,
# fix_impermeable_dw, analiza_persistencia_ref_bosque), que documentan por que
# se retiro. Todo consumidor del articulo lee estas constantes.
MASK_URBANO_MAX = "mask_urbano_max_mb.tif"
MASK_IMPERMEABLE_MAX = "mask_impermeable_max_mb.tif"
MASK_BOSQUE_REF_FIJO = "mask_bosque_ref_fijo_mb.tif"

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
    # --- ampliacion a las 31 aglomeraciones que pasan C2+C3+C4 -------------
    # Requena, Atalaya y Juanjui corrieron antes de estar registradas, con
    # DEFAULT_SUBREGION. No las afecto: loreto_ucayali y selva_alta_norte
    # tienen los MISMOS meses (jun-sep), y las tres caen en uno de los dos.
    # Para las de Junin, Pasco, Huanuco y Cusco si cambia, y por eso se
    # registran antes de procesarlas.
    "requena": "loreto_ucayali", "atalaya": "loreto_ucayali",
    "nauta": "loreto_ucayali", "contamana": "loreto_ucayali",
    "aguaytia": "loreto_ucayali",
    "juanjui": "selva_alta_norte", "soritor": "selva_alta_norte",
    "bellavista": "selva_alta_norte", "lamas": "selva_alta_norte",
    "segunda_jerusalen": "selva_alta_norte",
    "aucayacu": "selva_alta_central", "pichanaqui": "selva_alta_central",
    "pangoa": "selva_alta_central", "mazamari": "selva_alta_central",
    "san_ramon": "selva_alta_central", "villa_rica": "selva_alta_central",
    "oxapampa": "selva_alta_central",
    # Cusco no tenia precedente. Quillabamba (-12.86) y Pichari (-12.52)
    # estan a la latitud de Puerto Maldonado (-12.60) y al sur de Satipo
    # (-11.25), asi que les toca la seca del sur, mas larga (may-oct).
    "quillabamba": "selva_sur", "pichari": "selva_sur",
}
DEFAULT_SUBREGION = "loreto_ucayali"

# ---------------------------------------------------------------------------
# Ciudades de REFERENCIA, no amazonicas (excluidas del universo del estudio)
# ---------------------------------------------------------------------------
# Las tres incumplen C1 (region natural Selva): ver
# PROPUESTA_definicion_ciudad_amazonica.md y DECISIONES_universo_criterios.md.
#   - bagua_grande : ecorregion Bosque Seco Ecuatorial, FUERA de Selva Alta/Baja
#   - chachapoyas  : 2 444 m, por encima del techo de 1 000 m de C1; vecina Puna
#   - jaen         : 1 000 m justo en el umbral y a 6,2 km del Bosque Seco
# DECISION del 2026-11-30: quedan FUERA DE TODO lo que mira al articulo. No
# entran en ninguna estadistica multiciudad (medias por subregion, tendencias
# agregadas, cambio decadal), ni en ninguna tabla, figura o informe final, ni
# como fila de contraste. Antes se publicaban "como contraste" y eso obligaba a
# explicar en cada salida por que una ciudad andina o de bosque seco aparecia
# junto a las amazonicas; el universo del estudio es uno y se declara una vez.
# Sus productos por ciudad siguen en disco -se procesaron- y la trazabilidad de
# por que salen esta en DECISIONES_universo_criterios.md; simplemente ningun
# consumidor del estudio los lee. Toda muestra debe filtrar con `es_amazonica()`
# o, mejor, tomar el universo de `ciudades_estudio()`.
CIUDADES_REFERENCIA_NO_AMAZONICA = ("bagua_grande", "chachapoyas", "jaen")


def es_amazonica(ciudad):
    """True si la ciudad entra en el universo amazonico del estudio (C1)."""
    return str(ciudad).strip().lower() not in CIUDADES_REFERENCIA_NO_AMAZONICA


# Exclusion por SOPORTE de la referencia, no por geografia. Quillabamba es
# amazonica por la definicion adoptada, pero su dominio forestal de referencia
# no admite la estimacion que el indicador exige: medido el 2026-12-02 sobre los
# 37 anios que su control de calidad declara utiles, 30 de ellos quedan por
# debajo del piso de 1000 px de MIN_PX_REF, y su maximo es de 1248 px cuando la
# siguiente ciudad mas pequena del universo (san_ramon) tiene entre 1858 y 2771.
# Es la unica de las 31 que incumple ese piso en algun anio. Mantenerla obligaba
# a reportar una mediana zonal sobre menos de 90 ha junto a ciudades con cientos
# de miles de pixeles, es decir a mezclar dos regimenes de medida en una misma
# fila; y restringirla a sus 7 anios admisibles la deja por debajo del minimo de
# ocho anios que exigen los generadores. DECISION del 2026-12-02: fuera de todo
# analisis, tabla, figura e informe, con el mismo estatuto que las tres no
# amazonicas. Sus productos por ciudad siguen en disco y el conteo que motiva la
# exclusion se publica en el manuscrito.
CIUDADES_SOPORTE_INSUFICIENTE = ("quillabamba",)


def tiene_soporte(ciudad):
    """True si la referencia de la ciudad admite estimacion zonal (MIN_PX_REF)."""
    return str(ciudad).strip().lower() not in CIUDADES_SOPORTE_INSUFICIENTE


# Los anos UTILIZABLES. Definicion unica para todo el proyecto: la comparten
# reflag_fisico.py, analisis_historico.py (FLAGS_UTILES), build_tabla_viva.py y
# build_tendencias_mk.py. Toda muestra estadistica debe filtrar con esta.
FLAGS_UTILES = ("publicable", "valido")


# ---------------------------------------------------------------------------
# Nombres para mostrar
# ---------------------------------------------------------------------------
# Habia SEIS diccionarios de etiquetas repartidos por el repositorio, todos
# congelados en las 15 ciudades con las que empezo el estudio. Cuando el
# universo paso a 31 nadie los amplio, asi que `build_informe_15ciudades.py`
# reventaba con KeyError: 'lamas' en cuanto recorria el universo de verdad. El
# mapa vive aqui una sola vez; `nombre_ciudad` nunca falla, porque para un slug
# que no este declarado deriva una etiqueta legible en vez de romper.
CITY_NOMBRE = {
    "aguaytia": "Aguaytía",
    "atalaya": "Atalaya",
    "aucayacu": "Aucayacu",
    "bagua_grande": "Bagua Grande",
    "bellavista": "Bellavista",
    "chachapoyas": "Chachapoyas",
    "contamana": "Contamana",
    "iquitos": "Iquitos",
    "jaen": "Jaén",
    "juanjui": "Juanjuí",
    "la_merced": "La Merced",
    "lamas": "Lamas",
    "mazamari": "Mazamari",
    "moyobamba": "Moyobamba",
    "nauta": "Nauta",
    "nueva_cajamarca": "Nueva Cajamarca",
    "oxapampa": "Oxapampa",
    "pangoa": "Pangoa",
    "pichanaqui": "Pichanaqui",
    "pichari": "Pichari",
    "pucallpa": "Pucallpa",
    "puerto_maldonado": "Puerto Maldonado",
    "quillabamba": "Quillabamba",
    "requena": "Requena",
    "rioja": "Rioja",
    "san_ramon": "San Ramón",
    "satipo": "Satipo",
    "segunda_jerusalen": "Segunda Jerusalén",
    "soritor": "Soritor",
    "tarapoto": "Tarapoto",
    "tingo_maria": "Tingo María",
    "tocache": "Tocache",
    "villa_rica": "Villa Rica",
    "yurimaguas": "Yurimaguas",
}


def nombre_ciudad(slug):
    """Etiqueta para mostrar. Nunca lanza: deriva del slug si no esta mapeada."""
    s = str(slug).strip().lower()
    if s in CITY_NOMBRE:
        return CITY_NOMBRE[s]
    return s.replace("_", " ").title()


def ciudades_estudio(serie="resumen_anual.csv", solo_amazonicas=True,
                     con_soporte=True):
    """Universo del estudio leido de DISCO, no cableado a mano.

    Habia DOCE listas de 15 ciudades copiadas a mano por el repositorio, de
    cuando el estudio tenia 15 ciudades y tres de ellas no eran amazonicas.
    Cualquier ampliacion o exclusion obligaba a tocar las doce, y en la
    practica no se tocaban: por eso las tablas del paper seguian contando
    15 ciudades cuando ya habia 34 procesadas.

    `serie` es el CSV por ciudad que el llamador necesita, y es lo que de
    verdad acota el universo: `resumen_anual.csv` existe para las 34, pero
    `resumen_anual_mapbiomas.csv` -la serie HOMOGENEA 1985-2025- solo para las
    15 primeras, asi que un analisis que la use no puede abarcar mas que esas.

    Aplica las DOS exclusiones del estudio: las no amazonicas (C1) y las que no
    tienen soporte en la referencia (MIN_PX_REF). `con_soporte=False` devuelve
    tambien las segundas, y existe solo para el analisis que documenta por que
    quedan fuera; ningun consumidor del articulo debe usarlo.
    """
    import os
    raiz = OUTPUT_DIR
    out = []
    for c in sorted(os.listdir(raiz)):
        if c.startswith(("_", ".")):
            continue
        if not os.path.isfile(os.path.join(raiz, c, serie)):
            continue
        if solo_amazonicas and not es_amazonica(c):
            continue
        if con_soporte and not tiene_soporte(c):
            continue
        out.append(c)
    return out


def ciudades_con_aoi(solo_amazonicas=True, con_soporte=True):
    """Universo PROCESABLE: las que tienen AOI fijo delimitado en INTERIM_DIR.

    `ciudades_estudio` no sirve para el orquestador de la fase 1, porque ese es
    justamente el que ESCRIBE la serie que aquella busca en disco: pedirsela
    seria pedir que una ciudad nueva no se procese nunca. Lo que acota el
    procesamiento es tener AOI, y el AOI vive en INTERIM_DIR/<ciudad>/aoi_fijo.gpkg.

    Aplica por defecto las mismas dos exclusiones del estudio, no por geografia
    sino por economia: las tres no amazonicas y Quillabamba ya estan procesadas
    en disco y ningun consumidor del articulo las lee, de modo que volver a
    correrlas son horas de Earth Engine para productos que nadie abre. Con
    `solo_amazonicas=False` o `con_soporte=False` vuelven a entrar, que es lo que
    hace falta si alguna vez hay que regenerar sus productos.
    """
    out = []
    for c in sorted(os.listdir(INTERIM_DIR)):
        if c.startswith(("_", ".")):
            continue
        if not os.path.isfile(os.path.join(INTERIM_DIR, c, "aoi_fijo.gpkg")):
            continue
        if solo_amazonicas and not es_amazonica(c):
            continue
        if con_soporte and not tiene_soporte(c):
            continue
        out.append(c)
    return out


SERIE_PRINCIPAL = "resumen_anual_mapbiomas.csv"


def ciudades_analizadas(serie=SERIE_PRINCIPAL, **kw):
    """Universo MEDIDO: las que conservan al menos un ano util.

    `serie` es, como en `ciudades_estudio`, el producto por ciudad que el
    llamador necesita encontrar en disco. La UTILIDAD, en cambio, se juzga
    siempre sobre SERIE_PRINCIPAL: lo que decide si una ciudad entra en un
    agregado publicable es si la serie homogenea del estudio le deja algun ano,
    no si el producto auxiliar que lea el generador trae o no una columna de
    calidad.

    `ciudades_estudio` devuelve el universo DESCUBIERTO -las que tienen la serie
    en disco-, y no es lo mismo. Una ciudad puede tener cuarenta anos de serie y
    ningun ano que pase el control de calidad; a Nauta le ocurrio el 2026-12-13
    al subir COVERAGE_MIN a 0,80. Mientras cada generador decidia por su cuenta
    si filtraba por `flag_calidad`, la exclusion dependia de que todos acertaran:
    `nivel`, `tendencia` y `cobertura` filtraban, el bloque del UTFVI no filtraba
    en absoluto y el de las eras dependia de que el producto en disco estuviera
    al dia, de modo que Nauta reaparecia en la era L8/L9 con pendientes de -1,46
    y -1,30 C/decada. Todo agregado que se publique como RESULTADO debe acotarse
    con esta funcion; `ciudades_estudio` queda para describir el universo y para
    los inventarios de imagenes, donde una ciudad sin anos utiles sigue teniendo
    escenas que contar.
    """
    import csv
    import io
    import os
    out = []
    for c in ciudades_estudio(serie, **kw):
        fp = os.path.join(OUTPUT_DIR, c, SERIE_PRINCIPAL)
        try:
            with io.open(fp, encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    if (r.get("flag_calidad") or "").strip() in FLAGS_UTILES:
                        out.append(c)
                        break
        except OSError:
            continue
    return out


# ---------------------------------------------------------------------------
# Control de cobertura valida sobre las mascaras (criterio C5, 4.1.7)
# ---------------------------------------------------------------------------
# Subido de 0,60 a 0,80 el 2026-12-13. El valor de 0,60 dejaba entrar a Nauta
# como "valido" con una cobertura urbana mediana de 0,670: un tercio de su mancha
# urbana no tiene LST, y ese tercio es INTEGRAMENTE clase construida (el 100 % de
# los px urbanos sin LST en 2018, 2022 y 2025) y optico un 23-38 % mas brillante
# que el retenido, es decir cubierta metalica, donde la emisividad baja y mal
# conocida dispara el ST_QA y la temperatura recuperada no es fiable. El filtro
# hace su trabajo; lo que fallaba era admitir una ciudad medida sobre dos tercios
# de si misma. El umbral cae en un hueco real: la cobertura mediana de Nauta es
# 0,670 y la de la siguiente ciudad, Iquitos, 0,932, de modo que 0,80 y 0,85 dan
# el mismo resultado y el desenlace no depende del valor exacto. Medido sobre el
# universo entero una vez reetiquetado -la cuenta de 16 anios que figuraba aqui se
# hizo con solo 12 ciudades reetiquetadas y era falsa-, retira 43 de los 1037
# anios-ciudad utiles (4 %) repartidos entre 21 localidades: los 9 de Nauta, que
# sale del estudio por regla y no por nombre, 7 de Requena, que conserva 26, y
# entre 1 y 3 de las demas. Ninguna otra ciudad baja del minimo operativo. Sobre
# el agregado no cambia nada apreciable (SUHI mediana 5,388 -> 5,351 C), de modo
# que es higiene y no rescate.
COVERAGE_MIN = 0.80         # fraccion minima de pixeles validos por mascara
COVERAGE_PUBLISHABLE = 0.90 # calidad publicable

# Piso de cobertura para el nivel DIAGNOSTICO (`cobertura_baja_limpio`). Un año
# entre este piso y COVERAGE_MIN que YA paso los controles fisicos no es lo mismo
# que un año contaminado o casi sin dato: su valor es coherente con la serie, solo
# esta medido sobre menos area. Se reporta con advertencia (figuras, discusion,
# anexos) pero NO entra en las tendencias formales, que siguen exigiendo publicable.
#
# Motivacion medida: al activar el cribado por escena (§7.2) la cobertura baja
# de forma sistematica, y años cuyo VALOR mejoro quedaban descartados junto a años
# cuyo dato no existe. Caso Iquitos 1991: el SUHI paso de 2.53 (contaminado) a 4.89
# -coherente con sus vecinos 1989=6.36, 1993=5.01, 1994=5.36- y la cobertura urbana
# cayo de 0.70 a 0.49. Meterlo en la misma bolsa que 1992 (0.19 de cobertura, las
# dos escenas rechazadas) pierde informacion real.
#
# Se prefirio esto a BAJAR COVERAGE_MIN: se verifico que el umbral no introduce
# sesgo temporal (historico vs moderno pasan casi igual en 13 de 15 ciudades) y que
# la tendencia es robusta a su valor (Iquitos: +0.62 a 60 %, +0.60 a 55 %, +0.64 a
# 45 % C/decada), asi que relajarlo debilitaria el estandar sin corregir nada.
COVERAGE_DIAGNOSTIC = 0.40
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


# --- CRITERIO VIGENTE: anomalia fria RELATIVA AL PROPIO SITIO ----------------
# Lo anterior (umbral absoluto, corregido por altitud) se conserva arriba por
# trazabilidad pero YA NO ES EL CRITERIO. Se sustituyo por dos razones medidas:
#
# 1. No media nube, media ALTITUD. La correlacion de Spearman entre la LST del
#    bosque de referencia y el porcentaje de anos descartados es -0.96: las
#    ciudades altas perdian la serie entera (Oxapampa 100 %, Villa Rica 97 %)
#    por estar frias, no por estar nubladas. La correccion por lapse rate
#    mitigaba el sintoma en las ciudades con elevacion conocida, no la causa.
#
# 2. Cribaba por la componente equivocada. El SUHI es una DIFERENCIA dentro de
#    la misma escena, y de ahi viene su robustez: Li et al. 2023 (Remote Sensing
#    of Environment 295:113650), 511 ciudades, reconstruyendo >250 000 escenas
#    Landsat, reporta un error de LST de ~3 C y aun asi un error mucho menor en
#    el SUHI y su tendencia, "probably because the Is calculation (i.e., the
#    difference between urban and rural mean LSTs) significantly offsets the
#    influence of weather systems". Filtrar por el NIVEL ABSOLUTO de la
#    referencia rural elimina justo lo que la resta ya cancela sola.
#
# La nube residual no se manifiesta como un nivel bajo en terminos absolutos,
# sino como una ANOMALIA FRIA del sitio respecto de si mismo. Eso es lo que se
# mide ahora. El umbral se fija en 3 C: ~3.5 veces la sd interanual medida
# (sigma = 0.86 C sobre las 31 series, sin tendencia), de modo que la
# variabilidad climatica legitima no activa el descarte.
#
# El piso duro REF_LST_MIN_FLOOR_C se mantiene: una anomalia relativa no atrapa
# una serie contaminada de punta a punta, y 12 C de LST diurna no es bosque
# despejado a ninguna altitud.
REF_LST_ANOM_MAX_C = 3.0     # anomalia fria maxima respecto de la mediana del sitio


def ref_lst_min_relativo(refs):
    """Umbral de LST de bosque de una ciudad, a partir de SU PROPIA serie.

    `refs` es el iterable de LST medianas de bosque de referencia de todos los
    anos con dato. Devuelve mediana - REF_LST_ANOM_MAX_C, con el piso duro
    aplicado, o None si no hay datos suficientes para estimar la mediana.

    Se usa la MEDIANA y no la media porque los anos contaminados son justamente
    cola fria: la mediana no se desplaza con ellos mientras sean minoria.
    """
    v = sorted(float(r) for r in refs
               if r is not None and float(r) == float(r))
    if len(v) < MIN_ANIOS_UMBRAL_RELATIVO:
        return None
    n = len(v)
    med = v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])
    return max(REF_LST_MIN_FLOOR_C, med - REF_LST_ANOM_MAX_C)


# Por debajo de esta cantidad de anos con dato la mediana del sitio no es
# estimable con sentido y se cae al umbral absoluto corregido por altitud.
MIN_ANIOS_UMBRAL_RELATIVO = 8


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


# Piso de SUHI para el control fisico en VALLE SECO. El guardarrail general
# (SUHI_MIN_PLAUSIBLE_C = 0) asume que el contraste urbano-natural es netamente
# positivo, lo cual vale en bosque humedo (5-8 C) pero NO en valle seco, donde la
# vegetacion natural evapotranspira poco y se calienta casi como el pavimento: el
# SUHI real ronda +0.3 a +2.3 C y el ruido interanual lo cruza a negativo. La
# propia metodologia (§4.5) reconoce que en biomas secos la literatura documenta
# SUHI negativa (efecto oasis), asi que descartar esos años como "no fisicos" es
# una contradiccion. Verificado: en Jaen, 21 de 21 años descartados por fisica lo
# eran SOLO por este guardarrail, con SUHI de mediana -0.76 C y maximo -0.01.
# Por debajo de este piso si hay contaminacion real.
SUHI_MIN_DRY_VALLEY_C = -3.0


def suhi_min_plausible(city):
    """Piso de SUHI admisible en el control fisico, segun el bioma de la ciudad."""
    if city in DRY_VALLEY_CITIES:
        return SUHI_MIN_DRY_VALLEY_C
    return SUHI_MIN_PLAUSIBLE_C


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


# --- DERIVA HORARIA DE TERRA (MODIS Terra y ASTER) ------------------------
# Terra dejo de mantener su orbita heliosincrona al agotarse el combustible y su
# hora de paso deriva de forma monotona desde 2022. Medido sobre las propias
# adquisiciones del proyecto (adquisiciones_multisensor.csv):
#
#   ASTER dia   10.55 h (mediana 2000-2021) -> 10.32 (2022) -> 9.18 (2025)
#   ASTER noche 22.62 h (mediana 2006-2021) -> 22.43 (2022) -> 21.17 (2025)
#
# Es la misma deriva que 10.1 ya declaro para MODIS Terra, y afecta igual a
# ASTER porque va a bordo del MISMO satelite. Un compuesto climatologico que
# mezcle 22:38 con 21:17 promedia dos fases distintas del enfriamiento nocturno,
# que es justo lo que prohibe la primera regla de 10.5. Por eso el producto
# nocturno de ASTER se compone SOLO con los anos de hora estable; las
# adquisiciones posteriores se inventarian y se declaran, pero no entran.
#
# Landsat NO esta afectado: su hora es plana (9.9-10.2 h) en los 41 anos.
TERRA_ANIOS_HORA_ESTABLE = (2000, 2021)

# La misma deriva afecta a MODIS, en las dos plataformas y en sentidos opuestos
# (Terra se adelanta, Aqua se retrasa; 10.1). Las TENDENCIAS de MODIS se ajustan
# solo sobre este tramo: una hora de diferencia sobre la curva de calentamiento
# diurno cambia el contraste urbano-bosque, asi que una pendiente ajustada sobre
# 2000-2025 mezclaria señal urbana con desplazamiento del muestreo horario. Los
# años posteriores se dibujan marcados, pero no entran en el ajuste.
MODIS_ANIOS_HORA_ESTABLE = (2000, 2021)

# ERAS INSTRUMENTALES DE LANDSAT. El paso de L7 a L8 en 2013 mete un escalon de
# +1.02 C en el NIVEL de LST (medido sobre las 15 ciudades comparando 2005-2012
# con 2013-2020). El SUHI, por ser una DIFERENCIA entre dos superficies de la
# misma escena, lo cancela: su escalon es +0.02 C. Los terminos por separado, no.
#
# Regla: todo estadistico de NIVEL declara su era; los de DIFERENCIA la cruzan.
ERAS_LANDSAT = [("L5_L7", 1985, 2012), ("L8_L9", 2013, 2025)]

# Minimo de noches usables para publicar un compuesto climatologico fino
# (ECOSTRESS/ASTER). 10.10 regla 2 ya prohibe presentar como climatologia un
# producto con pocas escenas validas; esto le pone numero. Por debajo, el
# producto se declara ausente con motivo, en vez de publicar una mediana de una
# o dos noches que ningun raster sostiene.
MIN_NOCHES_CLIMATOLOGIA = 3


# --- CRIBADO POR ESCENA de la LST DIURNA (Landsat) ------------------------
# Misma logica ya validada de noche en ECOSTRESS/ASTER: una escena velada por
# nube fina pasa el QA por pixel y contamina el compuesto entero, asi que se
# descarta la ESCENA antes de componer, no el año despues.
#
# Dos firmas de contaminacion, verificadas sobre los 41 años de Iquitos:
#   - VELO TOTAL  : la mediana cae y el CONTRASTE colapsa (1992: mediana 23.4 C,
#                   contraste 4.7 C, con rango intercuartilico de 1.3 C, imposible
#                   en una escena que contiene ciudad, bosque y rio).
#   - NUBE PARCIAL: la mediana cae pero el contraste SE DISPARA porque mezcla
#                   topes de nube con superficie despejada (1990: contraste 30.8 C
#                   entre 11.9 y 42.7 C).
# Los 31 años publicables caen en una banda estrecha: contraste 5.2-11.6 C y
# mediana 29-35 C. De ahi salen los limites, con margen.
SCENE_LST_MED_MIN_C = 27.0      # mediana de escena minima en TIERRA BAJA (dia)
SCENE_LST_MED_MAX_C = 45.0      # por encima: artefacto radiometrico
SCENE_CONTRAST_MIN_C = 4.0      # p95-p05: por debajo = velo uniforme
SCENE_CONTRAST_MAX_C = 20.0     # por encima = nube parcial mezclada con superficie
SCENE_SCREEN_SCALE_M = 120      # escala de la evaluacion por escena (rapida)
SCENE_SCREEN_MIN_COV = 0.50     # cobertura minima del AOI para que el criterio de
                                # contraste sea diagnostico; por debajo, la escena
                                # es homogenea por pequeña y solo se juzga la mediana
ST_QA_STRICT_K = 3.0            # ST_QA exigente (4.1.5) para pixeles sin redundancia


def scene_lst_med_min(elev_m):
    """Mediana minima de escena (C) ajustada por altitud, como los umbrales
    nocturnos: en altura la superficie es genuinamente mas fria y un umbral de
    tierra baja descartaria escenas validas (ver night_lst_floor)."""
    return max(NIGHT_LST_FLOOR_MIN_C,
               SCENE_LST_MED_MIN_C - _lapse_shift(elev_m))


# Soporte minimo de una mascara en la grilla de 1 km (MODIS/VIIRS) para que la
# mediana zonal sea interpretable. Por debajo, el nucleo urbano o la referencia de
# bosque no estan resueltos por el sensor grueso: el valor se marca como debil
# (o la ciudad como no resoluble si es 0) en vez de reportarse como si tal cosa.
# Bajado de 10 a 5 el 2026-11-30. El valor de 10 contradecia la regla escrita
# justo encima -"el valor se marca como debil (o la ciudad como no resoluble si
# es 0)"-, porque anulaba la serie de toda ciudad con 1-9 celdas en lugar de
# marcarla. Medido: con 10 resuelven 10 ciudades amazonicas y con 5 resuelven 18,
# y las 8 que entran lo hacen por el dominio URBANO (manchas de menos de 10 km2
# contiguos al 50 % de cobertura), no por la referencia. Se baja el minimo de
# celdas y NO la fraccion FRAC_1KM_*: aceptar celdas cubiertas al 30 % mezclaria
# ciudad y entorno en el mismo pixel, diluyendo justo el contraste de escala que
# el trabajo mide. Las ciudades con 5-9 celdas se reportan marcadas.
MIN_PX_1KM = 5

# FRACCION DE AREA minima de una celda del sensor grueso (1 km) cubierta por cada
# mascara para que la celda cuente. Es el criterio que 10.1 declara; hasta la
# revision de 2026-09-17 el codigo de MODIS/VIIRS hacia PRESENCIA (la celda toca
# la mascara), que en ciudades de referencia fragmentada mete en el "bosque" de
# 1 km celdas mayoritariamente no forestales.
#
# El umbral de bosque es 0.50 y no 0.80: con 0.80, siete de las quince ciudades
# se quedan sin NINGUNA celda de referencia (Tarapoto 51 celdas urbanas y cero de
# bosque), porque en selva alta y valle seco la referencia esta fragmentada. Es
# una relajacion deliberada y declarada; el valor de 1 km es estimador grueso y
# el fino manda donde exista (8.2 regla 4).
FRAC_1KM_URBANO = 0.50
FRAC_1KM_BOSQUE = 0.50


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
    # --- 2025: NEUTRAL (verificado, no es una omision) ---------------------
    # ONI v6 (NOAA CPC) para 2025:
    #   DJF -0.5 | JFM -0.2 | FMA -0.1 | MAM 0.0 | AMJ 0.0 | MJJ 0.0
    #   JJA -0.1 | JAS -0.3 | ASO -0.4 | SON -0.6 | OND -0.6 | NDJ -0.6
    # El criterio oficial de episodio exige 5 temporadas solapadas consecutivas
    # en o por debajo de -0.5; en 2025 solo hay 3 (SON, OND, NDJ) y el episodio
    # 2024-25 nunca alcanzo el umbral. Jan Null (ggweather) clasifica 2024-25
    # como neutral y 2025-26 como neutral / La Nina emergente sin confirmar.
    # => 2025 NO lleva entrada: es fase neutral. Revisar cuando cierre 2026.
    # Consultado: 2026-09-03.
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
