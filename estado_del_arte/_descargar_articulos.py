# -*- coding: utf-8 -*-
"""
Descarga automatica del corpus de estado del arte SUHI.

Estrategia:
  1) Resolver cada entrada en OpenAlex (por DOI si se conoce, si no por titulo).
  2) Tomar la mejor localizacion open access (best_oa_location / locations).
  3) Descargar el PDF a la carpeta tematica correspondiente.
  4) Registrar en JSON/CSV lo descargado y lo NO descargable (paywall).

Uso:  python _descargar_articulos.py [clave|categoria|all]
"""
import csv
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
OPENALEX = "https://api.openalex.org/works"

# clave | categoria | titulo (para busqueda) | doi | pdf directo conocido
CORPUS = [
    # ---------------- 01. Conceptos UHI / SUHI ----------------
    ("oke1982_energetic_basis", "01_conceptos_uhi_suhi",
     "The energetic basis of the urban heat island",
     "10.1002/qj.49710845502", "https://www.patarnott.com/pdf/Oake1982_UHI.pdf"),
    ("oke1973_city_size_uhi", "01_conceptos_uhi_suhi",
     "City size and the urban heat island",
     "10.1016/0004-6981(73)90140-6", None),
    ("voogt_oke2003_thermal_rs", "01_conceptos_uhi_suhi",
     "Thermal remote sensing of urban climates",
     "10.1016/S0034-4257(03)00079-8", None),
    ("arnfield2003_two_decades", "01_conceptos_uhi_suhi",
     "Two decades of urban climate research: a review of turbulence, exchanges of energy and water, and the urban heat island",
     "10.1002/joc.859", None),
    ("stewart2011_critica_metodologia_uhi", "01_conceptos_uhi_suhi",
     "A systematic review and scientific critique of methodology in modern urban heat island literature",
     "10.1002/joc.2141", None),
    ("stewart_oke2012_local_climate_zones", "01_conceptos_uhi_suhi",
     "Local Climate Zones for Urban Temperature Studies",
     "10.1175/BAMS-D-11-00019.1",
     "https://journals.ametsoc.org/downloadpdf/journals/bams/93/12/bams-d-11-00019.1.pdf"),
    ("weng2009_tir_urban_climate", "01_conceptos_uhi_suhi",
     "Thermal infrared remote sensing for urban climate and environmental studies: Methods, applications, and trends",
     "10.1016/j.isprsjprs.2009.03.007", None),
    ("streutker2003_houston_uhi_growth", "01_conceptos_uhi_suhi",
     "Satellite-measured growth of the urban heat island of Houston, Texas",
     "10.1016/S0034-4257(03)00007-5", None),
    ("zhao2014_local_background_climate", "01_conceptos_uhi_suhi",
     "Strong contributions of local background climate to urban heat islands",
     "10.1038/nature13462", None),
    ("manoli2019_magnitud_uhi_clima_poblacion", "01_conceptos_uhi_suhi",
     "Magnitude of urban heat islands largely explained by climate and population",
     "10.1038/s41586-019-1512-9", None),

    # ------- 02. Referencia rural / natural: justificacion y sensibilidad -------
    ("martinvide2015_referencia_rural_definicion", "02_referencia_rural_vs_natural",
     "On the definition of urban heat island intensity: the rural reference",
     "10.3389/feart.2015.00024", None),
    ("chakraborty_lee2019_simplified_urban_extent", "02_referencia_rural_vs_natural",
     "A simplified urban-extent algorithm to characterize surface urban heat islands on a global scale and examine vegetation control on their spatiotemporal variability",
     "10.1016/j.jag.2018.09.015",
     "https://resources.environment.yale.edu/xlee-downloads/files/chakraborty_ijaeog_2019.pdf"),
    ("liu_he2023_referencia_no_urbana_siete_metodos", "02_referencia_rural_vs_natural",
     "Influence of non-urban reference delineation on trend estimate of surface urban heat island intensity: A comparison of seven methods",
     None, None),
    ("imhoff2010_uhi_across_biomes", "02_referencia_rural_vs_natural",
     "Remote sensing of the urban heat island effect across biomes in the continental USA",
     "10.1016/j.rse.2009.10.008", None),
    ("peng2012_suhi_419_ciudades", "02_referencia_rural_vs_natural",
     "Surface Urban Heat Island Across 419 Global Big Cities",
     "10.1021/es2030438", None),
    ("schwarz2011_indicadores_suhi_modis", "02_referencia_rural_vs_natural",
     "Exploring indicators for quantifying surface urban heat islands of European cities with MODIS land surface temperatures",
     "10.1016/j.rse.2011.07.003", None),
    ("yao2018_influencia_datos_metodo_suhii", "02_referencia_rural_vs_natural",
     "The influence of different data and method on estimating the surface urban heat island intensity",
     "10.1016/j.ecolind.2018.01.044", None),
    ("clinton_gong2013_modis_suhi_sinks", "02_referencia_rural_vs_natural",
     "MODIS detected surface urban heat islands and sinks: Global locations and controls",
     "10.1016/j.rse.2013.03.008", None),
    ("zhou2014_footprint_uhi_china", "02_referencia_rural_vs_natural",
     "The footprint of urban heat island effect in China",
     "10.1038/srep11160", None),
    ("zhang2015_metodo_alternativo_suhi", "02_referencia_rural_vs_natural",
     "An alternative method to characterize the surface urban heat island",
     "10.1007/s00484-014-0902-9", None),
    ("venter2021_crowdsourced_vs_satelite", "02_referencia_rural_vs_natural",
     "Crowdsourced air temperatures contrast satellite measures of the urban heat island and its mechanisms",
     "10.1126/sciadv.abb9569", None),
    ("yang2024_dataset_global_uhii", "02_referencia_rural_vs_natural",
     "A global urban heat island intensity dataset: Generation, comparison, and analysis",
     None, None),

    # ---------------- 03. LST: sensores y algoritmos ----------------
    ("ermida2020_gee_lst_landsat", "03_lst_sensores_algoritmos",
     "Google Earth Engine open-source code for land surface temperature estimation from the Landsat series",
     "10.3390/rs12091471", None),
    ("malakar2018_landsat_lst_operacional", "03_lst_sensores_algoritmos",
     "An Operational Land Surface Temperature Product for Landsat Thermal Data: Methodology and Validation",
     "10.1109/TGRS.2018.2824828", None),
    ("cook2014_landsat_lst_calibracion", "03_lst_sensores_algoritmos",
     "Development of an Operational Calibration Methodology for the Landsat Thermal Data Archive and Initial Testing of the Atmospheric Compensation Component of a Land Surface Temperature (LST) Product from the Archive",
     "10.3390/rs61111244", None),
    ("wan2014_modis_lst_c6_validacion", "03_lst_sensores_algoritmos",
     "New refinements and validation of the Collection-6 MODIS land-surface temperature/emissivity product",
     "10.1016/j.rse.2013.08.027", None),
    ("sekertekin_bonafoni2020_lst_landsat", "03_lst_sensores_algoritmos",
     "Land Surface Temperature Retrieval from Landsat 5, 7, and 8 over Rural Areas: Assessment of Different Retrieval Algorithms and Emissivity Models and Toolbox Implementation",
     "10.3390/rs12020294", None),
    ("jimenezmunoz2014_single_channel_landsat8", "03_lst_sensores_algoritmos",
     "Land Surface Temperature Retrieval Methods From Landsat-8 Thermal Infrared Sensor Data",
     "10.1109/LGRS.2014.2312032", None),
    ("fisher2020_ecostress", "03_lst_sensores_algoritmos",
     "ECOSTRESS: NASA next generation mission to measure evapotranspiration from the International Space Station",
     "10.1029/2019WR026058", None),
    ("hulley2021_ecostress_lste_validacion", "03_lst_sensores_algoritmos",
     "Validation and Quality Assessment of the ECOSTRESS Level-2 Land Surface Temperature and Emissivity Product",
     None, None),
    ("gorelick2017_google_earth_engine", "03_lst_sensores_algoritmos",
     "Google Earth Engine: Planetary-scale geospatial analysis for everyone",
     "10.1016/j.rse.2017.06.031", None),
    ("liu_zhang2011_landsat_aster_hong_kong", "03_lst_sensores_algoritmos",
     "Urban Heat Island Analysis Using the Landsat TM Data and ASTER Data: A Case Study in Hong Kong",
     "10.3390/rs3071535", None),
    ("zhou2019_suhi_progreso_retos", "03_lst_sensores_algoritmos",
     "Satellite Remote Sensing of Surface Urban Heat Islands: Progress, Challenges, and Perspectives",
     "10.3390/rs11010048", None),

    # ---------------- 04. Tropico / Amazonia / ciudades ----------------
    ("lefevre2025_uhi_tropicos_revision", "04_tropico_amazonia_ciudades",
     "Urban heat island in the tropics: A review of advances, challenges, and future directions",
     None, None),
    ("flores2016_suhi_tropical_modis", "04_tropico_amazonia_ciudades",
     "Estimation of long term low resolution surface urban heat island intensities for tropical cities using MODIS remote sensing data",
     "10.1016/j.uclim.2016.04.002", None),
    ("marengo2011_sequia_amazonia_2010", "04_tropico_amazonia_ciudades",
     "The drought of 2010 in the context of historical droughts in the Amazon region",
     "10.1029/2011GL047436", None),
    ("silverio2015_amazonia_forzamiento_superficie", "04_tropico_amazonia_ciudades",
     "Agricultural expansion dominates climate changes in southeastern Amazonia: the overlooked non-GHG forcing",
     "10.1088/1748-9326/10/10/104015", None),
    ("scott2018_uhi_menor_bajo_calor", "04_tropico_amazonia_ciudades",
     "Reduced Urban Heat Island intensity under warmer conditions",
     "10.1088/1748-9326/aabd6c", None),

    # ---------------- 05. Revisiones globales / indices ----------------
    ("zhao2025_uhi_monitoreo_evaluacion", "05_revisiones_globales",
     "Urban Heat Island Effect: Remote Sensing Monitoring and Assessment",
     "10.3390/atmos16070791", None),
    ("deng2021_uhi_revision_regional", "05_revisiones_globales",
     "Urban Heat Island and Its Regional Impacts Using Remotely Sensed Thermal Data: A Review of Recent Developments and Methodology",
     "10.3390/land10090867", None),
    ("guha2018_lst_ndvi_ndbi_utfvi", "05_revisiones_globales",
     "Analytical study of land surface temperature with NDVI and NDBI using Landsat 8 OLI and TIRS data in Florence and Naples city, Italy",
     "10.1080/22797254.2018.1474494", None),

    # ---------------- 06. Coberturas y datasets ----------------
    ("brown2022_dynamic_world", "06_coberturas_datasets",
     "Dynamic World, Near real-time global 10 m land use land cover mapping",
     "10.1038/s41597-022-01307-4", None),
    ("pesaresi2024_ghsl", "06_coberturas_datasets",
     "Advances on the Global Human Settlement Layer by joint assessment of Earth Observation and population survey data",
     "10.1080/17538947.2024.2390454", None),
    ("gong2020_gaia_impermeable", "06_coberturas_datasets",
     "Annual maps of global artificial impervious area (GAIA) between 1985 and 2018",
     "10.1016/j.rse.2019.111510", None),
    ("brown2025_alphaearth_foundations", "06_coberturas_datasets",
     "AlphaEarth Foundations: An embedding field model for accurate and efficient global mapping from sparse label data",
     None, "https://arxiv.org/pdf/2507.22291"),

    # ================= LOTE 2: busqueda ampliada =================
    # -- conceptos --
    ("oke1976_canopy_vs_boundary_layer_uhi", "01_conceptos_uhi_suhi",
     "The distinction between canopy and boundary-layer urban heat islands",
     "10.1080/00046973.1976.9648422", None),
    ("stewart2014_evaluacion_esquema_lcz", "01_conceptos_uhi_suhi",
     "Evaluation of the local climate zone scheme using temperature observations and model simulations",
     "10.1002/joc.3746", None),
    ("mohajerani2017_uhi_revision_asfalto", "01_conceptos_uhi_suhi",
     "The urban heat island effect, its causes, and mitigation, with reference to the thermal properties of asphalt concrete",
     None, None),

    # -- referencia rural vs natural (nucleo del argumento) --
    ("chakraborty2020_base_datos_suhi_eeuu", "02_referencia_rural_vs_natural",
     "A spatially explicit surface urban heat island database for the United States: Characterization, uncertainties, and possible applications",
     "10.1016/j.isprsjprs.2020.04.011", None),
    ("naserikia2022_clima_de_fondo_modula_cobertura", "02_referencia_rural_vs_natural",
     "Background climate modulates the impact of land cover on urban surface temperature",
     "10.1038/s41598-022-19431-x", None),
    ("li_zhou2021_context_sensitivity_suhi", "02_referencia_rural_vs_natural",
     "Context sensitivity of surface urban heat island at the local and regional scales",
     "10.1016/j.scs.2021.103146", None),
    ("chen2019_fracciones_cobertura_suhi", "02_referencia_rural_vs_natural",
     "Effect of Land Cover Fractions on Changes in Surface Urban Heat Islands Using Landsat Time-Series Images",
     "10.3390/ijerph16050884", None),
    ("carrillo2021_deforestacion_suhi_ciudad_tropical", "02_referencia_rural_vs_natural",
     "Characterizing spatial and temporal deforestation and its effects on surface urban heat islands in a tropical city using Landsat time series",
     "10.1016/j.landurbplan.2021.104280", None),
    ("yuan2025_suhi_paises_bajos_ingresos", "02_referencia_rural_vs_natural",
     "Surface urban heat island effects intensify more rapidly in lower income countries",
     "10.1038/s42949-025-00198-9", None),
    ("sobrino2020_metodologia_suhi_sentinel3", "02_referencia_rural_vs_natural",
     "A Methodology for Comparing the Surface Urban Heat Island in Selected Urban Agglomerations Around the World from Sentinel-3 SLSTR Data",
     "10.3390/rs12122052", None),
    ("2025_lst_satelital_mischaracterise_urban_heat", "02_referencia_rural_vs_natural",
     "Satellite-derived Land Surface Temperatures Strongly Mischaracterise Urban Heat Hazard",
     None, "https://arxiv.org/pdf/2509.16568"),
    ("du2025_suhi_limites_administrativos", "02_referencia_rural_vs_natural",
     "Urban heat island assessment constrained by administrative boundaries: Methodological framework and comparison analysis",
     None, None),
    ("2019_limite_crecimiento_urbano_desviacion_urbano_rural", "02_referencia_rural_vs_natural",
     "Urban-Rural Surface Temperature Deviation and Intra-Urban Variations Contained by an Urban Growth Boundary",
     "10.3390/rs11222683", None),
    ("2024_lcz_revision_critica", "02_referencia_rural_vs_natural",
     "Advancing the local climate zones framework: a critical review of methodological progress, persisting challenges, and future research prospects",
     "10.1057/s41599-024-03072-8", None),
    ("2025_tendencias_globales_islas_frias_calor", "02_referencia_rural_vs_natural",
     "Long-term global trends and influencing factors of surface urban cool and heat islands",
     "10.1080/17538947.2025.2489731", None),

    # -- tropico / Amazonia --
    ("angeles2019_suhi_iquitos", "04_tropico_amazonia_ciudades",
     "Estimacion de Isla de Calor Urbana Superficial en el Area Metropolitana de Iquitos/Peru",
     "10.11137/2019_1_135_145", None),
    ("angeles2019_suhi_huancayo_arequipa", "04_tropico_amazonia_ciudades",
     "Isla de Calor Urbana Superficial en las Areas Metropolitanas de Huancayo y Arequipa/Peru",
     None, None),
    ("2024_uhi_ciudad_amazonia_oriental_isprs", "04_tropico_amazonia_ciudades",
     "Assessment of Urban Heat Islands in an Eastern Amazonian city",
     None,
     "https://isprs-archives.copernicus.org/articles/XLVIII-3-2024/437/2024/isprs-archives-XLVIII-3-2024-437-2024.pdf"),
    ("2022_uhi_disconfort_termico_manaus", "04_tropico_amazonia_ciudades",
     "Assessment of urban heat islands and thermal discomfort in the Amazonia biome in Brazil: A case study of Manaus city",
     "10.1016/j.buildenv.2022.109772", None),
    ("monteiro2020_uhi_brasil_modis", "04_tropico_amazonia_ciudades",
     "Assessment of Urban Heat Islands in Brazil based on MODIS remote sensing data",
     None, None),
    ("belem_variabilidad_espaciotemporal_uhi", "04_tropico_amazonia_ciudades",
     "Spatiotemporal variability of urban heat island: Influence of urbanization on seasonal pattern of land surface temperature in the Metropolitan Region of Belem, Brazil",
     None, None),

    # ---------------- 07. LST fina: downscaling y sensores complementarios ----------------
    ("zhan2013_desagregacion_lst_revision", "07_lst_fina_downscaling",
     "Disaggregation of remotely sensed land surface temperature: Literature survey, taxonomy, issues, and caveats",
     "10.1016/j.rse.2013.05.033", None),
    ("agam2007_tsharp_sharpening_termico", "07_lst_fina_downscaling",
     "A vegetation index based technique for spatial sharpening of thermal imagery",
     "10.1016/j.rse.2006.11.021", None),
    ("hulley2015_aster_ged", "07_lst_fina_downscaling",
     "The ASTER Global Emissivity Dataset (ASTER GED): Mapping Earth land surface emissivity at 100 meter spatial scale",
     "10.1002/2015GL065564", None),
    ("viirs_lst_validacion", "07_lst_fina_downscaling",
     "Evaluation of the VIIRS land surface temperature product",
     None, None),
    ("deep_learning_downscaling_lst_revision", "07_lst_fina_downscaling",
     "Deep learning based downscaling of land surface temperature: a review",
     None, None),

    # ------- 08. Indices de vulnerabilidad, calidad ecologica y sostenibilidad -------
    ("reid2009_hvi_determinantes_comunitarios", "08_indices_vulnerabilidad_sostenibilidad",
     "Mapping community determinants of heat vulnerability",
     "10.1289/ehp.0900683", None),
    ("conlon2020_hvi_evaluacion_critica_pca", "08_indices_vulnerabilidad_sostenibilidad",
     "Mapping human vulnerability to extreme heat: a critical assessment of heat vulnerability indices created using principal components analysis",
     "10.1289/EHP4030", None),
    ("tuholske2021_exposicion_global_calor_extremo", "08_indices_vulnerabilidad_sostenibilidad",
     "Global urban population exposure to extreme heat",
     "10.1073/pnas.2024792118", None),
    ("konijnendijk2022_regla_3_30_300", "08_indices_vulnerabilidad_sostenibilidad",
     "Evidence-based guidelines for greener healthier more resilient neighbourhoods: introducing the 3-30-300 rule",
     "10.1007/s11676-022-01523-z", None),
    ("zheng2022_rsei_inestabilidad_series", "08_indices_vulnerabilidad_sostenibilidad",
     "Instability of remote sensing based ecological index (RSEI) and its improvement for time series analysis",
     "10.1016/j.scitotenv.2021.152595", None),
    ("rsei_mejorado_calidad_ecosistema_urbano", "08_indices_vulnerabilidad_sostenibilidad",
     "Urban ecosystem quality assessment based on the improved remote sensing ecological index",
     None, None),
    ("onu_sdg_11_3_1_metadatos", "08_indices_vulnerabilidad_sostenibilidad",
     "SDG indicator 11.3.1 metadata land consumption rate to population growth rate",
     None, "https://unstats.un.org/sdgs/metadata/files/Metadata-11-03-01.pdf"),
    ("onu_sdg_11_7_1_metadatos", "08_indices_vulnerabilidad_sostenibilidad",
     "SDG indicator 11.7.1 metadata open public space",
     None, "https://unstats.un.org/sdgs/metadata/files/Metadata-11-07-01.pdf"),
    ("unhabitat_11_3_1_modulo_eficiencia_suelo", "08_indices_vulnerabilidad_sostenibilidad",
     "Indicator 11.3.1 Training Module Land Use Efficiency",
     None, "https://unhabitat.org/sites/default/files/2021/08/indicator_11.3.1_training_module_land_use_efficiency.pdf"),
    ("tatem2017_worldpop", "08_indices_vulnerabilidad_sostenibilidad",
     "WorldPop open data for spatial demography",
     "10.1038/sdata.2017.4", None),
]


def http_get(url, timeout=45):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "application/json, text/html, application/pdf, */*",
    })
    return urllib.request.urlopen(req, timeout=timeout)


def openalex_lookup(doi, titulo):
    """Devuelve el registro OpenAlex (dict) o None."""
    urls = []
    if doi:
        urls.append(OPENALEX + "/doi:" + urllib.parse.quote(doi, safe=""))
    if titulo:
        limpio = re.sub(r"[,:;|]", " ", titulo)          # rompen el filtro de OpenAlex
        q = urllib.parse.quote(" ".join(limpio.split())[:250])
        urls.append(OPENALEX + "?filter=title.search:" + q + "&per-page=3")
    for u in urls:
        try:
            data = json.loads(http_get(u, timeout=40).read().decode("utf-8"))
        except Exception:
            continue
        if "results" in data:
            if not data["results"]:
                continue
            return data["results"][0]
        return data
    return None


def oa_pdf_candidates(rec):
    """Lista de URLs de PDF candidatas, mejor primero."""
    out = []
    if not rec:
        return out
    locs = []
    for key in ("best_oa_location", "primary_location"):
        if rec.get(key):
            locs.append(rec[key])
    locs.extend(rec.get("locations") or [])
    for loc in locs:
        if not loc:
            continue
        u = loc.get("pdf_url")
        if u and u not in out:
            out.append(u)
    for loc in locs:
        if not loc or not loc.get("is_oa"):
            continue
        u = loc.get("landing_page_url")
        if u and u not in out:
            out.append(u)
    ids = rec.get("ids") or {}
    pmcid = ids.get("pmcid")
    if pmcid:
        out.append("https://www.ncbi.nlm.nih.gov/pmc/articles/%s/pdf/"
                   % pmcid.split("/")[-1])
    return out


def semantic_scholar_pdf(doi, titulo):
    """Fallback: Semantic Scholar suele indexar copias verde-OA que OpenAlex no ve."""
    urls = []
    if doi:
        urls.append("https://api.semanticscholar.org/graph/v1/paper/DOI:"
                    + urllib.parse.quote(doi, safe="")
                    + "?fields=title,openAccessPdf,externalIds")
    if titulo:
        urls.append("https://api.semanticscholar.org/graph/v1/paper/search?query="
                    + urllib.parse.quote(titulo[:200])
                    + "&limit=1&fields=title,openAccessPdf,externalIds")
    out = []
    for u in urls:
        d = None
        for intento in range(3):  # la API sin clave limita a ~1 req/s: reintentar
            try:
                d = json.loads(http_get(u, timeout=40).read().decode("utf-8"))
                break
            except Exception:
                time.sleep(4 * (intento + 1))
        if d is None:
            continue
        recs = d.get("data") if isinstance(d.get("data"), list) else [d]
        for r in recs or []:
            if not r:
                continue
            oa = r.get("openAccessPdf") or {}
            if oa.get("url"):
                out.append(oa["url"])
            ax = (r.get("externalIds") or {}).get("ArXiv")
            if ax:
                out.append("https://arxiv.org/pdf/%s" % ax)
        if out:
            break
    return out


MDPI_SLUG = {
    "rs": "remotesensing", "atmos": "atmosphere", "land": "land",
    "ijerph": "ijerph", "su": "sustainability", "ijgi": "ijgi",
    "sensors": "sensors", "water": "water", "cli": "climate",
    "urbansci": "urbansci", "buildings": "buildings", "forests": "forests",
}


def mdpi_mirror(doi):
    """MDPI bloquea www.mdpi.com con Akamai; mdpi-res.com sirve el mismo PDF."""
    if not doi or not doi.lower().startswith("10.3390/"):
        return []
    code = doi.split("/", 1)[1].lower()
    m = re.match(r"^([a-z]+)(\d+)$", code)
    if not m:
        return []
    abbrev, digits = m.group(1), m.group(2)
    slug = MDPI_SLUG.get(abbrev)
    if not slug:
        return []
    out = []
    for n_art in (4, 5):
        if len(digits) < n_art + 3:
            continue
        art = digits[-n_art:]
        vol = digits[:-(n_art + 2)]
        if not vol:
            continue
        name = "%s-%s-%s" % (slug, vol.zfill(2), art.zfill(5))
        out.append("https://mdpi-res.com/d_attachment/%s/%s/article_deploy/%s.pdf"
                   % (slug, name, name))
    return out


def europepmc_pdf(doi):
    if not doi:
        return []
    u = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:%22"
         + urllib.parse.quote(doi) + "%22&format=json&resultType=core&pageSize=1")
    try:
        d = json.loads(http_get(u, timeout=40).read().decode("utf-8"))
    except Exception:
        return []
    res = (d.get("resultList") or {}).get("result") or []
    out = []
    for r in res:
        pmcid = r.get("pmcid")
        if pmcid:
            out.append("https://europepmc.org/articles/%s?pdf=render" % pmcid)
    return out


def pdf_desde_html(url):
    """Repositorios: extraer el PDF real de la pagina de aterrizaje."""
    try:
        r = http_get(url, timeout=40)
        blob = r.read(400000)
        ctype = (r.headers.get("Content-Type") or "").lower()
    except Exception:
        return []
    if "html" not in ctype:
        return []
    try:
        html = blob.decode("utf-8", "ignore")
    except Exception:
        return []
    out = []
    m = re.search(r'<meta[^>]+name=["\']citation_pdf_url["\'][^>]+content=["\']([^"\']+)', html, re.I)
    if m:
        out.append(m.group(1))
    for href in re.findall(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', html, re.I)[:3]:
        out.append(urllib.parse.urljoin(url, href))
    return out


def try_download(url, destino):
    try:
        r = http_get(url)
        ctype = (r.headers.get("Content-Type") or "").lower()
        blob = r.read()
    except Exception as e:
        return False, "error: %s" % e
    if not blob.startswith(b"%PDF") and "pdf" not in ctype:
        return False, "no es PDF (%s)" % (ctype or "?")
    if len(blob) < 20000:
        return False, "PDF sospechosamente pequeno (%d bytes)" % len(blob)
    with open(destino, "wb") as f:
        f.write(blob)
    return True, "%.1f MB" % (len(blob) / 1048576.0)


def main():
    objetivo = sys.argv[1] if len(sys.argv) > 1 else "all"
    reporte = []
    for clave, cat, titulo, doi, pdf_manual in CORPUS:
        if objetivo not in ("all", clave, cat):
            continue
        carpeta = os.path.join(BASE, cat)
        if not os.path.isdir(carpeta):
            os.makedirs(carpeta)
        destino = os.path.join(carpeta, clave + ".pdf")
        fila = {"clave": clave, "categoria": cat, "titulo": titulo,
                "doi": doi or "", "estado": "", "detalle": "", "fuente": ""}
        if os.path.exists(destino) and os.path.getsize(destino) > 20000:
            fila["estado"] = "ya_estaba"
            fila["detalle"] = "%.1f MB" % (os.path.getsize(destino) / 1048576.0)
            reporte.append(fila)
            print("[=] %s" % clave)
            continue

        rec = openalex_lookup(doi, titulo)
        if rec:
            fila["doi"] = (rec.get("doi") or fila["doi"] or "").replace("https://doi.org/", "")
            fila["titulo"] = rec.get("title") or titulo
        cands = []
        if pdf_manual:
            cands.append(pdf_manual)
        doi_ok = fila["doi"] or doi
        cands.extend(mdpi_mirror(doi_ok))
        cands.extend(oa_pdf_candidates(rec))
        cands.extend(europepmc_pdf(doi_ok))
        for u in semantic_scholar_pdf(doi_ok, titulo):
            if u not in cands:
                cands.append(u)

        ok = False
        probados = 0
        for u in list(cands[:8]):
            probados += 1
            ok, detalle = try_download(u, destino)
            if ok:
                fila.update(estado="descargado", detalle=detalle, fuente=u)
                print("[OK] %-45s %s" % (clave, detalle))
                break
            # la URL puede ser una pagina de repositorio: buscar el PDF dentro
            for u2 in pdf_desde_html(u)[:2]:
                probados += 1
                ok, detalle = try_download(u2, destino)
                if ok:
                    fila.update(estado="descargado", detalle=detalle, fuente=u2)
                    print("[OK] %-45s %s (via %s)" % (clave, detalle, u[:40]))
                    break
            if ok:
                break
        if not ok:
            fila["estado"] = "no_disponible"
            fila["detalle"] = "sin PDF abierto (%d candidatos probados)" % probados
            fila["fuente"] = ("https://doi.org/" + fila["doi"]) if fila["doi"] else ""
            print("[--] %-45s %s" % (clave, fila["detalle"]))
        reporte.append(fila)
        time.sleep(0.3)

    rep_json = os.path.join(BASE, "_reporte_descarga.json")
    prev = []
    if os.path.exists(rep_json):
        try:
            prev = json.load(open(rep_json, encoding="utf-8"))
        except Exception:
            prev = []
    vigentes = {c[0] for c in CORPUS}
    idx = {r["clave"]: r for r in prev if r["clave"] in vigentes}
    for r in reporte:
        idx[r["clave"]] = r
    final = [idx[k] for k in sorted(idx)]
    json.dump(final, open(rep_json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    with open(os.path.join(BASE, "_reporte_descarga.csv"), "w", newline="",
              encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["clave", "categoria", "titulo", "doi",
                                          "estado", "detalle", "fuente"])
        w.writeheader()
        w.writerows(final)
    n_ok = sum(1 for r in final if r["estado"] in ("descargado", "ya_estaba"))
    print("\nTotal en corpus: %d | con PDF: %d | sin PDF abierto: %d"
          % (len(final), n_ok, len(final) - n_ok))


if __name__ == "__main__":
    main()
