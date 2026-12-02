# -*- coding: utf-8 -*-
"""Universo de ciudades y pueblos de la region natural Selva del Peru.

DEFINICION EJECUTADA AQUI
-------------------------
Es ciudad o pueblo amazonico, para este estudio, el centro poblado cuyo punto
cae dentro del poligono de la region natural SELVA del mapa oficial de
Regiones Naturales del Peru (Costa / Sierra / Selva). La region natural Selva
es, en esa cartografia, la union de Selva Alta y Selva Baja: no vienen como
poligonos separados, asi que la subdivision Alta/Baja se adjunta como ATRIBUTO
descriptivo tomado de las ecorregiones del MINAM, y NO interviene en el filtro.

Es un criterio de POLIGONO, no de altitud, y eso resuelve a proposito la
ambiguedad del criterio C1 anterior, que fijaba bandas de 400 y 1000 m sin
decir sobre que superficie se median (casco urbano, mediana del AOI o bosque de
referencia): medida sobre el AOI, La Merced daba 1464 m y quedaba fuera de su
propio criterio mientras se contaba dentro de las doce. Un poligono no tiene
esa ambiguedad.

La condicion de "ciudad o pueblo" NO la pone un umbral de poblacion inventado
aqui, sino la categoria que el propio IGN asigna a cada centro poblado
(CAT_POBLAD): CIUDAD, VILLA o PUEBLO. El umbral poblacional C2 del protocolo se
sigue reportando aparte cuando la capa trae poblacion.

FUENTES OFICIALES
-----------------
1. EL FILTRO. Regiones naturales del Peru (Costa, Sierra, Selva), capa
   peru_regiones_ (campo REG_DESC, atributo REG0305, ultima modificacion
   10-03-05), EPSG:4326, 3 poligonos. Descargada de GEOPERU, Plataforma
   Nacional de Datos Georreferenciados, PCM - Secretaria de Gobierno y
   Transformacion Digital, parte de la IDE PERU.
   Atribucion exigida por su aviso legal: citar la licencia de la entidad
   proveedora y a la plataforma GEOPERU en todo producto derivado.
2. EL UNIVERSO QUE SE FILTRA. IGN, "Centros Poblados" a escala 1:100 000, capa
   CCPP_IGN100K, 136 587 puntos, EPSG:4326, campos NOM_POBLAD, CAT_POBLAD,
   CATEGORIA, DEP/PROV/DIST. Plataforma Nacional de Datos Abiertos.
   https://www.datosabiertos.gob.pe/dataset/dataset-centros-poblados
3. ATRIBUTO DESCRIPTIVO, no filtro. MINAM, "Ecorregiones del Peru", capa
   TEM_BIOLO_ECORREGIONES_FINAL, base biogeografica de Brack (1976, 1986), la
   misma que el MINAM declara en la memoria del Mapa Nacional de Ecosistemas
   del Peru (2019). De ahi sale la etiqueta Selva Alta (Yungas) / Bosque
   Tropical Amazonico de cada punto.
4. COMPROBACION CRUZADA, no filtro. MINAM, Direccion General de Ordenamiento
   Territorial, "Propuesta Tecnica de Limites Amazonicos".

FUENTE DESCARTADA, y por que
----------------------------
La capa geonode:centro_poblado de sdmr.inei.gob.pe trae POBCENSADA, que seria
ideal, pero solo cubre 5964 puntos de cinco departamentos andinos (Apurimac,
Ayacucho, Cusco, Huancavelica y Junin): es un subconjunto, no el padron
nacional, y con ella el universo saldria truncado. El control esta en
comprueba_cobertura_nacional() y aborta la ejecucion si se intenta.

SALIDAS (todas en --salida, dentro de la carpeta de datos)
----------------------------------------------------------
  universo_selva_candidatos.csv      LAS 2886 ciudades, villas y pueblos del
                                     PAIS con su veredicto: las que pasan el
                                     filtro y las que no, con el motivo
  universo_selva_ciudades_pueblos.csv  solo las que PASAN
  universo_selva_resumen.csv         recuentos por region, categoria y depto
  universo_selva_padron_por_region.csv  los 136 587 puntos por region natural
  universo_selva_las15.csv           veredicto de las 34 ciudades con serie
  mapa_universo_selva.html           mapa interactivo: todas las ciudades,
                                     villas y pueblos, filtrables, con un
                                     modal por punto que dice por que paso o
                                     por que no
  FUENTES.json                       procedencia y conteos de esta corrida

Uso:
  python build_universo_selva.py [--salida <dir>]
  python build_universo_selva.py --regiones <zip|shp> --centros <zip|shp>
                                 [--ecorregiones <zip|shp>]
                                 [--limite-amazonico <zip|shp>] [--salida <dir>]
"""
import argparse
import datetime as dt
import json
import os
import sys
import unicodedata
import zipfile

import geopandas as gpd
import pandas as pd

# --------------------------------------------------------------- definicion
REGION_FILTRO = "Selva"          # valor de REG_DESC que define el universo

# Categorias del IGN que son ciudad o pueblo propiamente dicho. El resto de
# valores de CAT_POBLAD son unidades menores (caserio, anexo, comunidad,
# cooperativa, unidad agropecuaria...) o etiquetas intraurbanas (urbanizacion,
# pueblo joven, AA.HH., conjunto habitacional) que no son asentamientos
# independientes y que duplicarian ciudades ya contadas.
CAT_CIUDAD_PUEBLO = ["CIUDAD", "VILLA", "PUEBLO"]

# Franja en la que la etiqueta no es robusta: a menos de esta distancia del
# borde, el veredicto depende del trazo de una linea dibujada a 1:100 000.
KM_TRANSICION = 10.0

# Las ciudades CON SERIE SUHI CALCULADA. Eran 15; el lote de 2026 las llevo a
# 34. Las coordenadas son el CENTROIDE DEL AOI FIJO de cada una, leido de
# `aoi_fijo.gpkg` con `centroides_aoi.py`, no una referencia aproximada: asi el
# punto del mapa coincide con el recinto sobre el que se midio.
#
# Estan escritas a mano a proposito, en vez de leerse del disco en cada
# corrida: el NAS se cae periodicamente y el mapa debe poder regenerarse sin
# el. `revisa_cobertura_procesadas()` avisa si el disco trae alguna ciudad que
# no este aqui, de modo que la lista no puede quedarse atras en silencio.
CIUDADES_PROCESADAS = {
    # las 15 originales
    "Iquitos": (-73.2539, -3.7490), "Pucallpa": (-74.5538, -8.3790),
    "Yurimaguas": (-76.0821, -5.9000), "Puerto Maldonado": (-69.1891, -12.5931),
    "Jaen": (-78.8079, -5.7080), "Bagua Grande": (-78.4420, -5.7550),
    "La Merced": (-75.3391, -11.0570), "Rioja": (-77.1661, -6.0570),
    "Tarapoto": (-76.3721, -6.4841), "Moyobamba": (-76.9720, -6.0341),
    "Nueva Cajamarca": (-77.3080, -5.9420), "Satipo": (-74.6379, -11.2520),
    "Tocache": (-76.5151, -8.1839), "Tingo Maria": (-75.9991, -9.2960),
    "Chachapoyas": (-77.8690, -6.2291),
    # el lote de 2026
    "Aguaytia": (-75.5099, -9.0371), "Atalaya": (-73.7556, -10.7273),
    "Aucayacu": (-76.1125, -8.9313), "Bellavista": (-76.5879, -7.0587),
    "Contamana": (-75.0068, -7.3501), "Juanjui": (-76.7293, -7.1813),
    "Lamas": (-76.5186, -6.4211), "Mazamari": (-74.5299, -11.3282),
    "Nauta": (-73.5756, -4.5051), "Oxapampa": (-75.4032, -10.5752),
    "Pangoa": (-74.4888, -11.4302), "Pichanaqui": (-74.8754, -10.9278),
    "Pichari": (-73.8277, -12.5184), "Quillabamba": (-72.6935, -12.8638),
    "Requena": (-73.8499, -5.0583), "San Ramon": (-75.3533, -11.1214),
    "Segunda Jerusalen": (-77.2786, -5.9885), "Soritor": (-77.1023, -6.1402),
    "Villa Rica": (-75.2703, -10.7365),
}
# alias para no romper lecturas antiguas del modulo
LAS_15 = CIUDADES_PROCESADAS

DEP_AMAZONICOS = {"loreto", "ucayali", "san martin", "amazonas",
                  "madre de dios", "huanuco", "junin", "pasco", "cusco",
                  "puno", "ayacucho", "cajamarca"}

# Poblacion urbana de la aglomeracion contigua, Censo 2017 del INEI (§2 de la
# metodologia, criterio C2). Provisional: hay que sustituirla por el Censo
# Nacional 2025 en cuanto el INEI publique a nivel de ciudad.
POB_2017 = {
    "Iquitos": 470000, "Pucallpa": 330000, "Tarapoto": 180000,
    "Puerto Maldonado": 85000, "Jaen": 77000, "Yurimaguas": 70000,
    "Tingo Maria": 60000, "Moyobamba": 52000, "Bagua Grande": 36000,
    "Nueva Cajamarca": 35000, "Chachapoyas": 33000, "Satipo": 28000,
    "Rioja": 28000, "La Merced": 25000, "Tocache": 25000,
}
# Nombre de cada ciudad en los productos del pipeline (columna 'ciudad').
SLUG = {
    "Iquitos": "iquitos", "Pucallpa": "pucallpa", "Tarapoto": "tarapoto",
    "Puerto Maldonado": "puerto_maldonado", "Jaen": "jaen",
    "Yurimaguas": "yurimaguas", "Tingo Maria": "tingo_maria",
    "Moyobamba": "moyobamba", "Bagua Grande": "bagua_grande",
    "Nueva Cajamarca": "nueva_cajamarca", "Chachapoyas": "chachapoyas",
    "Satipo": "satipo", "Rioja": "rioja", "La Merced": "la_merced",
    "Tocache": "tocache",
    "Aguaytia": "aguaytia", "Atalaya": "atalaya", "Aucayacu": "aucayacu",
    "Bellavista": "bellavista", "Contamana": "contamana",
    "Juanjui": "juanjui", "Lamas": "lamas", "Mazamari": "mazamari",
    "Nauta": "nauta", "Oxapampa": "oxapampa", "Pangoa": "pangoa",
    "Pichanaqui": "pichanaqui", "Pichari": "pichari",
    "Quillabamba": "quillabamba", "Requena": "requena",
    "San Ramon": "san_ramon", "Segunda Jerusalen": "segunda_jerusalen",
    "Soritor": "soritor", "Villa Rica": "villa_rica",
}


def revisa_cobertura_procesadas(dir_productos):
    """Avisa si el disco trae ciudades con serie que no estan en el dict.

    No falla la corrida -el mapa se puede querer regenerar sin el NAS- pero
    deja constancia en la salida para que la lista no se quede atras callada.
    """
    import os
    if not dir_productos or not os.path.isdir(dir_productos):
        print("   (sin acceso a los productos: no se revisa la cobertura)")
        return
    try:
        en_disco = {c for c in os.listdir(dir_productos)
                    if not c.startswith(("_", "."))
                    and os.path.exists(os.path.join(dir_productos, c,
                                                    "resumen_anual.csv"))}
    except OSError as e:
        print("   (no se pudo listar los productos: %s)" % e)
        return
    conocidos = set(SLUG.values())
    faltan = sorted(en_disco - conocidos)
    sobran = sorted(conocidos - en_disco)
    print("   %d ciudades con serie en disco, %d en el dict del mapa"
          % (len(en_disco), len(conocidos)))
    if faltan:
        print("   AVISO: con serie en disco y SIN punto en el mapa: %s"
              % ", ".join(faltan))
        print("          anadirlas a CIUDADES_PROCESADAS y SLUG "
              "(centroides_aoi.py da las coordenadas)")
    if sobran:
        print("   AVISO: en el mapa y SIN serie en disco: %s"
              % ", ".join(sobran))

# ORDEN DE LOS CRITERIOS (cambiado el 2026-11-18): la consolidacion urbana es
# C2 y el umbral poblacional C3. La mancha urbana contigua DEFINE la
# aglomeracion, y la aglomeracion es el recinto sobre el que se suma la
# poblacion: no se puede evaluar el umbral poblacional antes de tener la
# mancha. Ver JUSTIFICACION_CRITERIOS.md.
UMBRAL_C2_HA = 100.0       # C2: 1 km2 de mancha urbana contigua
UMBRAL_C3_POB = 10001      # C3: habitantes en la aglomeracion (rango 7 SINCEP)
UMBRAL_C4_ESCENAS = 5      # escenas Landsat utiles al ano
UMBRAL_C5_ANIOS = 10       # anos con SUHI calculado para un diagnostico


def nivel_sincep(pob):
    """Rango del Sistema Nacional de Centros Poblados (RATDUS art. 9).

    Se usa la jerarquia oficial en vez de los niveles N1-N3 inventados: N2
    juntaba dos rangos del SINCEP sin motivo.
    """
    if pob is None:
        return None
    for lim, nombre in ((250000, "Ciudad Mayor Principal (3.º)"),
                        (100001, "Ciudad Mayor (4.º)"),
                        (50001, "Ciudad Intermedia Principal (5.º)"),
                        (20001, "Ciudad Intermedia (6.º)"),
                        (10001, "Ciudad Menor Principal (7.º)"),
                        (5001, "Ciudad Menor (8.º)"),
                        (2501, "Villa (9.º)")):
        if pob >= lim:
            return nombre
    return "Pueblo o menor"

# Carpeta de datos del proyecto. Las fuentes viven ahi, no en el repositorio.
DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")
FUENTES = os.path.join(DATA, "fuentes")
POR_DEFECTO = {
    "regiones": os.path.join(FUENTES, "geoperu_regiones_naturales.zip"),
    "centros": os.path.join(FUENTES, "ign_centros_poblados_CCPP_IGN100K.zip"),
    "ecorregiones": os.path.join(FUENTES, "minam_ecorregiones_N53.zip"),
    "limite_amazonico": os.path.join(FUENTES,
                                     "minam_dgot_limite_amazonico.zip"),
}
CRS_METRICO = 32718     # UTM 18S; las distancias al borde son aproximadas (±2 %)


def normaliza(s):
    """Minusculas sin acentos, para comparar nombres con holgura."""
    s = unicodedata.normalize("NFKD", str(s))
    return "".join(c for c in s if not unicodedata.combining(c)).strip().lower()


def abre_vector(ruta, pista=None):
    """Lee un .shp, o el .shp que haya dentro de un .zip."""
    if ruta.lower().endswith(".zip"):
        with zipfile.ZipFile(ruta) as z:
            shps = [n for n in z.namelist() if n.lower().endswith(".shp")]
        if not shps:
            raise SystemExit(f"{ruta}: el zip no contiene ningun .shp")
        if pista:
            shps.sort(key=lambda n: pista.lower() not in n.lower())
        return gpd.read_file(f"zip://{ruta}!{shps[0]}", engine="pyogrio")
    return gpd.read_file(ruta, engine="pyogrio")


def busca_campo(gdf, candidatos):
    cols = {normaliza(c): c for c in gdf.columns}
    for c in candidatos:
        if normaliza(c) in cols:
            return cols[normaliza(c)]
    return None


def exige_campo(gdf, candidatos, que):
    c = busca_campo(gdf, candidatos)
    if c is None:
        raise SystemExit(f"No encuentro el campo de {que}. Probe {candidatos}. "
                         f"La capa trae: {list(gdf.columns)}")
    return c


def comprueba_cobertura_nacional(pts, campo_dep):
    """Rechaza una capa de centros poblados que sea un subconjunto regional."""
    deps = {normaliza(d) for d in pts[campo_dep].dropna().unique()}
    faltan = sorted(DEP_AMAZONICOS - deps)
    print(f"   departamentos en la capa: {len(deps)}")
    if len(deps) < 20 or faltan:
        raise SystemExit(
            "\nLa capa de centros poblados NO es nacional y el universo "
            f"saldria incompleto.\n  departamentos presentes: {len(deps)}\n"
            f"  faltan departamentos amazonicos: {faltan}\n"
            "  Ver la cabecera del script, FUENTE DESCARTADA.")
    print("   cobertura nacional: OK")


def carga_productos(dirp):
    """Lee de los productos del pipeline lo que hace falta para C3, C4 y C5.

    Solo existe para las ciudades ya procesadas (34): para el resto los
    tres criterios se declaran 'sin evaluar', que es lo honesto. Evaluar C3 en
    las 2886 exigiria correr la delimitacion de mancha impermeable en cada una.
    """
    p = {}
    try:
        a = pd.read_csv(os.path.join(dirp, "areas_aoi.csv"))
        p["c3"] = a.set_index("ciudad")["impermeable_max_ha"].to_dict()
    except Exception as e:                                   # noqa: BLE001
        print(f"   aviso: sin areas_aoi.csv ({e}); C3 ira sin evaluar")
        p["c3"] = {}
    try:
        inv = pd.read_csv(os.path.join(dirp,
                                       "inventario_multisensor_multiciudad.csv"))
        L = inv[inv["sensor"].astype(str).eq("Landsat")]
        n = L.groupby(["ciudad", "anio"]).size().rename("n").reset_index()
        g = n.groupby("ciudad")["n"]
        p["c4"] = {c: {"anios": int(g.size()[c]), "mediana": float(g.median()[c]),
                       "anios_ge5": int((n[n.ciudad == c]["n"]
                                         >= UMBRAL_C4_ESCENAS).sum())}
                   for c in g.size().index}
    except Exception as e:                                   # noqa: BLE001
        print(f"   aviso: sin inventario multisensor ({e}); C4 sin evaluar")
        p["c4"] = {}
    # C5 sale de la TABLA VIVA (build_tabla_viva.py), que cuenta los anos
    # validos con el flag oficial publicable/valido y el criterio de anomalia
    # relativa (§7.5). Antes se leia `resumen_SUHI_multiciudad_v2.csv`, que
    # servia solo a las 15 originales -depende de `resumen_anual_dw.csv` y
    # `resumen_anual_mapbiomas.csv`, que las 19 nuevas no tienen- y que ademas
    # contaba solo 'publicable', descartando los anos 'valido'. Se conserva
    # como respaldo por si la tabla viva no esta generada.
    p["c5"] = {}
    tv = os.path.join(dirp, "tabla_viva_criterio_relativo.csv")
    try:
        r = pd.read_csv(tv)
        p["c5"] = {row["ciudad"]: {"n_mb": int(row["n"]),
                                   "n_dw": int(row["d4"]),
                                   "suhi": float(row["suhi"]),
                                   "pend": float(row["pend"]),
                                   "nivel_b": bool(row["B"]),
                                   "nivel_a": bool(row["A"])}
                   for _, row in r.iterrows()}
        print(f"   C5 desde la tabla viva: {len(p['c5'])} ciudades")
    except Exception as e:                                   # noqa: BLE001
        print(f"   aviso: sin tabla viva ({e}); se intenta el resumen viejo")
        try:
            r = pd.read_csv(os.path.join(dirp,
                                         "resumen_SUHI_multiciudad_v2.csv"))
            p["c5"] = {row["ciudad"]: {"n_mb": int(row["n_MB"]),
                                       "n_dw": int(row["n_DW"]),
                                       "suhi": float(
                                           row["SUHI_dia_MapBiomas_1985_2025_C"])}
                       for _, row in r.iterrows()}
        except Exception as e2:                              # noqa: BLE001
            print(f"   aviso: sin resumen_SUHI ({e2}); C5 sin evaluar")
    p["elev"] = {}
    for ciudad, slug in SLUG.items():
        f = os.path.join(dirp, slug, "reporte_calidad.json")
        if not os.path.exists(f):
            continue
        try:
            with open(f, encoding="utf-8") as fh:
                d = json.load(fh)
            v = d.get("elevacion_aoi_mediana_m") if isinstance(d, dict) else None
            if v is None and isinstance(d, dict):
                for k in d:
                    if (isinstance(d[k], dict)
                            and "elevacion_aoi_mediana_m" in d[k]):
                        v = d[k]["elevacion_aoi_mediana_m"]
                        break
            if v is not None:
                p["elev"][slug] = float(v)
        except Exception:                                    # noqa: BLE001
            pass
    print(f"   productos del pipeline: C3 {len(p['c3'])} ciudades · "
          f"C4 {len(p['c4'])} · C5 {len(p['c5'])} · elevacion {len(p['elev'])}")

    # ---- Censo 2017 por centro poblado (C2) y cascada de criterios.
    # Son opcionales: si no estan, los criterios siguen saliendo "sin evaluar"
    # como antes, y el mapa se genera igual.
    p["censo"], p["cascada"] = {}, {}
    f = os.path.join(DATA, "censo2017", "censo2017_centros_poblados.csv")
    if os.path.exists(f):
        c = pd.read_csv(f, dtype={"codigo_ign": str})
        p["censo"] = {r["codigo_ign"]: {
            "pob": int(r["pob_total"]), "alt": r["altitud_m"],
            "pv": r["region_natural_pv"], "sub": r["subregion_censo"]}
            for _, r in c.iterrows()}
        print(f"   Censo 2017: {len(p['censo'])} centros poblados")
    # ---- Anexo N.o 1 del RATDUS: el SINCEP al ano 2025. Es la
    # caracterizacion oficial de cada ciudad (jerarquia, rango, funcion,
    # tipologia y funcion politico-administrativa), y entra en la ficha como
    # atributo: NO interviene en ningun criterio.
    p["sincep"] = {}
    f = os.path.join(DATA, "sincep", "sincep_2025.csv")
    if os.path.exists(f):
        s = pd.read_csv(f)
        for _, row in s.iterrows():
            p["sincep"].setdefault(row["clave"], []).append(row.to_dict())
        amb = sum(1 for v in p["sincep"].values() if len(v) > 1)
        print(f"   SINCEP 2025: {len(s)} centros poblados, {amb} nombres "
              "repetidos (se desempata por poblacion)")

    f = os.path.join(DATA, "cascada", "cascada_criterios.csv")
    if os.path.exists(f):
        c = pd.read_csv(f, dtype={"codigo_ign": str})
        p["cascada"] = {r["codigo_ign"]: r.to_dict() for _, r in c.iterrows()}
        print(f"   cascada de criterios: {len(c)} candidatos, "
              f"{len(p['cascada'])} con codigo unico")
        if len(p["cascada"]) < len(c):
            print(f"   aviso: {len(c) - len(p['cascada'])} candidatos "
                  "comparten codigo del IGN o no lo traen; sus criterios "
                  "medidos no se pueden enganchar y saldran sin evaluar")
    return p


def subregion(elev_m, eco):
    """Selva Alta / Selva Baja. Manda la cota (Pulgar Vidal: 400 m), porque la
    ecorregion del MINAM mapea como Bosque Tropical Amazonico los fondos de
    valle del Alto Mayo y del Huallaga que estan a 500-950 m."""
    if elev_m is None:
        return (ECO_A_SUBREGION.get(str(eco), "") or "")
    return "Selva Baja" if elev_m < 400 else "Selva Alta"


ECO_A_SUBREGION = {"Bosque Tropical Amazonico": "Selva Baja",
                   "Selva Alta (Yungas)": "Selva Alta"}

# Los seis criterios de seleccion, §2 de la metodologia. El texto corto es el
# que se ve en la ficha de cada centro poblado del mapa.
CRITERIOS = [
    ("C1", "Dominio amazónico", "obligatorio",
     "El punto cae dentro de la región natural Selva"),
    ("C2", "Consolidación urbana", "obligatorio",
     "Mancha urbana contigua ≥ 1 km²"),
    ("C3", "Umbral poblacional", "obligatorio",
     f"≥ {UMBRAL_C3_POB:,} hab. en la aglomeración".replace(",", " ")),
    ("C4", "Viabilidad del registro satelital", "clasificatorio",
     f"≥ {UMBRAL_C4_ESCENAS} escenas Landsat útiles al año"),
    ("C5", "Datos térmicos mínimos", "exclusión técnica",
     "Muestra suficiente para un SUHI defendible"),
    ("C6", "Prioridad por vulnerabilidad", "ordenamiento",
     "Ordena el cronograma; no altera el cálculo"),
]
CUMPLE, NO, SIN = "cumple", "no cumple", "sin evaluar"


def evalua_criterios(r, prod):
    """Devuelve [(estado, detalle)] x6 para un candidato.

    C1 se evalua en los 2886 porque solo necesita el poligono. C2 necesita
    poblacion, que la capa del IGN no trae. C3, C4 y C5 necesitan haber
    procesado el AOI. Por eso fuera de las 34 ya procesadas salen 'sin evaluar':
    no es que se incumplan, es que todavia no se han medido.
    """
    slug = r.get("ciudad_estudio_slug") or ""
    km = r["km_al_borde_selva"]
    out = []

    # ---- C1 dominio amazonico
    eco = str(r.get("ecorregion_minam") or "").strip() or "sin ecorregión"
    dgot = r.get("en_limite_dgot")
    extra = (f" Ecorregión MINAM: {eco}."
             + ("" if dgot is None else
                (" Dentro del límite amazónico DGOT."
                 if dgot else " Fuera del límite amazónico DGOT.")))
    if r["pasa"]:
        d = (f"Región natural Selva (GEOPERÚ), a {abs(km):.1f} km del borde."
             + extra)
        if r["transicion"]:
            d += (f" A menos de {KM_TRANSICION:.0f} km del límite: el veredicto "
                  "depende del trazo a 1:100 000 y no es robusto.")
        out.append((CUMPLE, d))
    else:
        d = (f"Cae en {r['region_natural']}, a {abs(km):.1f} km del borde de la "
             "región natural Selva." + extra)
        if r["transicion"]:
            d += (f" A menos de {KM_TRANSICION:.0f} km del límite: la exclusión "
                  "tampoco es geométricamente robusta.")
        out.append((NO, d))

    cod = str(r.get("codigo_ign") or "")
    casc = prod["cascada"].get(cod)
    censo = prod["censo"].get(cod)
    ciudad = r.get("ciudad_estudio") or ""
    pob = POB_2017.get(ciudad)
    slug_ha = prod["c3"].get(slug)       # mancha propia del pipeline, si hay

    # ---- C2 consolidacion urbana (va antes que la poblacion: la mancha
    #      define la aglomeracion sobre la que luego se cuenta)
    if casc and not pd.isna(casc.get("mancha_km2")):
        km2 = float(casc["mancha_km2"])
        d = (f"Mancha urbana contigua de {km2 * 100:,.0f} ha = {km2:.2f} km² "
             .replace(",", " ")
             + "(GHS-BUILT-S 2020, 100 m, ≥15 % de suelo construido). El "
               "mínimo que exige el térmico Landsat a 100 m es 0,49 km²; el "
               "umbral de 1 km² lleva factor 2 de margen.")
        if casc.get("mancha_truncada"):
            d += (" La mancha toca el borde de la ventana de 50 km: la "
                  "superficie es un mínimo.")
        if slug_ha is not None:
            d += (f" La máscara propia del pipeline da {slug_ha:,.0f} ha de "
                  .replace(",", " ") + "impermeable máximo.")
        out.append((CUMPLE if km2 >= UMBRAL_C2_HA / 100 else NO, d))
    elif slug_ha is not None:
        out.append((CUMPLE if slug_ha >= UMBRAL_C2_HA else NO,
                    f"Mancha impermeable máxima de la serie: {slug_ha:,.0f} ha "
                    f"= {slug_ha / 100:.1f} km² (areas_aoi.csv)."
                    .replace(",", " ")))
    else:
        out.append((SIN, "No evaluado: la cascada solo delimita la mancha de "
                         "los candidatos que cumplen C1."))

    # ---- C3 umbral poblacional, sobre la aglomeracion que define C2
    if casc and not pd.isna(casc.get("aglomeracion_pob_2017")):
        # Medido: poblacion censada sumada dentro de la mancha urbana
        # contigua, que es la aglomeracion que pide el criterio.
        ag = int(casc["aglomeracion_pob_2017"])
        n = int(casc.get("aglomeracion_ccpp") or 0)
        propia = f"{censo['pob']:,}".replace(",", " ") if censo else "—"
        d = (f"Aglomeración urbana contigua: "
             f"{ag:,} hab.".replace(",", " ")
             + f" (Censo 2017, suma de {n} centro(s) poblado(s) dentro de la "
               f"mancha que delimita C2). El centro poblado por sí solo: "
               f"{propia} hab. Rango SINCEP: {nivel_sincep(ag)}.")
        if pob is not None:
            d += (f" La metodología venía citando ~{pob:,} hab."
                  .replace(",", " ") + " para esta ciudad.")
        out.append((CUMPLE if ag >= UMBRAL_C3_POB else NO, d))
    elif pob is not None:
        out.append((CUMPLE if pob >= UMBRAL_C3_POB else NO,
                    f"~{pob:,} hab. (aglomeración urbana contigua, Censo 2017 "
                    f"del INEI); {nivel_sincep(pob)}. Provisional hasta que el "
                    "INEI publique el Censo 2025 por ciudad."
                    .replace(",", " ")))
    elif censo:
        out.append((CUMPLE if censo["pob"] >= UMBRAL_C3_POB else NO,
                    f"{censo['pob']:,} hab. en el centro poblado"
                    .replace(",", " ")
                    + " (Censo 2017). No se ha delimitado su aglomeración, "
                      "así que la cifra puede quedarse corta si la ciudad se "
                      "reparte en varios centros poblados."))
    else:
        out.append((SIN, "Sin cifra de población: este centro poblado no "
                         "cruza con el Directorio Nacional de Centros "
                         "Poblados del Censo 2017 por su código."))

    # ---- C4 viabilidad del registro satelital
    c4 = prod["c4"].get(slug)
    if casc and not pd.isna(casc.get("c4_mediana_escenas")):
        med = float(casc["c4_mediana_escenas"])
        pct = float(casc["c4_pct_anios"])
        out.append((CUMPLE if pct >= 50 else NO,
                    f"Mediana de {med:.0f} escenas Landsat con menos del 70 % "
                    f"de nube al año; el {pct:.0f} % de los años de 1985–2025 "
                    f"alcanza el umbral de {UMBRAL_C4_ESCENAS}."))
    elif c4:
        ok = c4["mediana"] >= UMBRAL_C4_ESCENAS
        out.append((CUMPLE if ok else NO,
                    f"Mediana de {c4['mediana']:.0f} escenas Landsat útiles al "
                    f"año; {c4['anios_ge5']} de {c4['anios']} años alcanzan el "
                    f"umbral de {UMBRAL_C4_ESCENAS}."))
    else:
        out.append((SIN, "No evaluado: la cascada solo inventaría el archivo "
                         "Landsat de lo que ya pasó C2 y C3."))

    # ---- C5 datos termicos minimos
    c5 = prod["c5"].get(slug)
    if c5:
        ok = c5["n_mb"] >= UMBRAL_C5_ANIOS
        det = (f"{c5['n_mb']} años válidos de 1985–2026 con el criterio de "
               f"anomalía relativa (§7.5); SUHI diurno mediano "
               f"{c5['suhi']:.2f} °C.")
        if "pend" in c5:
            # a que analisis alcanza esta ciudad (§7.10): el nivel, los bloques
            # de 20 anos o la comparacion decada a decada
            alcance = "nivel y tendencia larga"
            if c5.get("nivel_a"):
                alcance = "hasta década a década"
            elif c5.get("nivel_b"):
                alcance = "hasta bloques de 20 años"
            det += (f" Tendencia Theil-Sen {c5['pend']:+.3f} °C/década. "
                    f"Alcance del análisis: {alcance} (§7.10).")
        out.append((CUMPLE if ok else NO, det))
    else:
        out.append((SIN, "Solo se puede declarar después de procesar la serie "
                         "térmica."))

    # ---- C6 prioridad por vulnerabilidad
    if pob is not None:
        out.append((CUMPLE, f"{nivel_sincep(pob)} en el SINCEP. Ordena el "
                            "cronograma de ejecución; no altera el cálculo "
                            "del SUHI."))
    else:
        out.append((SIN, "Criterio de ordenamiento; se aplica sobre el "
                         "subconjunto que ya cumple C1 a C3."))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--regiones", default=POR_DEFECTO["regiones"])
    ap.add_argument("--centros", default=POR_DEFECTO["centros"])
    ap.add_argument("--ecorregiones", default=POR_DEFECTO["ecorregiones"])
    ap.add_argument("--limite-amazonico",
                    default=POR_DEFECTO["limite_amazonico"])
    ap.add_argument("--productos", default=os.path.dirname(DATA.rstrip("\\/")),
                    help="carpeta de productos del pipeline (areas_aoi.csv, "
                         "inventario, resumen SUHI) para evaluar C3, C4 y C5")
    ap.add_argument("--salida", default=os.path.join(DATA, "universo_selva"))
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    proc = {}

    # ------------------------------------------- 1. regiones naturales (filtro)
    print("1. Regiones naturales del Peru (GEOPERU) — la capa del filtro")
    reg = abre_vector(a.regiones, "regiones")
    campo_reg = exige_campo(reg, ["REG_DESC", "REGION", "NOMBRE", "DESCRIP"],
                            "region natural")
    reg["region_natural"] = reg[campo_reg].astype(str).str.strip()
    print(f"   {len(reg)} poligonos · CRS {reg.crs} · campo '{campo_reg}'")
    for _, r in reg.to_crs(CRS_METRICO).iterrows():
        print(f"   {r['region_natural']:8} {r.geometry.area / 1e6:11,.0f} km2")

    selva = reg[reg["region_natural"].map(normaliza)
                == normaliza(REGION_FILTRO)].copy()
    if selva.empty:
        raise SystemExit(f"No hay region '{REGION_FILTRO}'. Hay: "
                         f"{sorted(reg['region_natural'].unique())}")
    selva_m = selva.to_crs(CRS_METRICO).geometry.union_all()
    proc["selva_km2"] = round(selva_m.area / 1e6, 1)

    # ------------------------------------------- 2. centros poblados (universo)
    print("\n2. Centros poblados (IGN) — el universo que se filtra")
    pts = abre_vector(a.centros, "CCPP")
    campo_nom = exige_campo(pts, ["NOM_POBLAD", "NOMCCPP", "NOMBRE"], "nombre")
    campo_dep = exige_campo(pts, ["DEP", "NOMDEP", "DEPARTAMENTO"],
                            "departamento")
    campo_cat = busca_campo(pts, ["CAT_POBLAD", "CATEGORIA_POBLADO"])
    campo_cat2 = busca_campo(pts, ["CATEGORIA"])
    campo_pob = busca_campo(pts, ["POBCENSADA", "POBLACION", "POB_TOTAL"])
    campo_prov = busca_campo(pts, ["PROV", "NOMPROV", "PROVINCIA"])
    campo_dist = busca_campo(pts, ["DIST", "NOMDIST", "DISTRITO"])
    campo_cod = busca_campo(pts, ["CODIGO", "UBIGEO", "COD_INT"])
    print(f"   {len(pts)} puntos · CRS {pts.crs}")
    comprueba_cobertura_nacional(pts, campo_dep)
    if campo_cat is None:
        raise SystemExit("La capa no trae categoria de centro poblado "
                         "(CAT_POBLAD): no puedo distinguir ciudad de caserio.")
    if campo_pob is None:
        print("   aviso: la capa no trae poblacion; el universo se define por "
              "la categoria oficial del IGN y el umbral C2 va aparte.")

    # ------------------------------------------- 3. region natural de cada punto
    print("\n3. En que region natural cae cada centro poblado")
    pts = pts.to_crs(reg.crs)
    pts["_i"] = range(len(pts))
    j = gpd.sjoin(pts[["_i", "geometry"]], reg[["region_natural", "geometry"]],
                  how="left", predicate="within")
    j = j.drop_duplicates("_i").set_index("_i")["region_natural"]
    pts["region_natural"] = pts["_i"].map(j).fillna("fuera de las tres")
    padron = (pts["region_natural"].value_counts(dropna=False)
              .rename_axis("region_natural").reset_index(name="centros"))
    padron["pct"] = (100 * padron["centros"] / len(pts)).round(2)
    padron.to_csv(os.path.join(a.salida, "universo_selva_padron_por_region.csv"),
                  index=False, encoding="utf-8")
    print(padron.to_string(index=False))
    proc["padron_nacional"] = int(len(pts))
    proc["padron_en_selva"] = int((pts["region_natural"] == "Selva").sum())

    # Padron completo con coordenadas y el codigo de 10 digitos. Es lo que
    # necesita la cascada de criterios para sumar la poblacion censada dentro
    # de cada mancha urbana (C2), y se escribe aqui para no volver a abrir el
    # shapefile entero en el otro script.
    if campo_cod:
        g4a = pts.to_crs(4326)
        padron_xy = pd.DataFrame({
            "codigo_ign": pts[campo_cod].astype(str).str.strip(),
            "centro_poblado": pts[campo_nom],
            "region_natural": pts["region_natural"],
            "lon": g4a.geometry.x.round(5), "lat": g4a.geometry.y.round(5)})
        fpx = os.path.join(a.salida, "padron_ign_coordenadas.csv")
        padron_xy.to_csv(fpx, index=False, encoding="utf-8")
        print(f"   padron con coordenadas -> {fpx}")

    # ------------------------------------------- 4. candidatos: ciudad/villa/pueblo
    print("\n4. Candidatos — toda CIUDAD, VILLA o PUEBLO del pais")
    objetivo = [normaliza(c) for c in CAT_CIUDAD_PUEBLO]
    cand = pts[pts[campo_cat].map(normaliza).isin(objetivo)].copy()
    print(f"   {len(cand)} candidatos de {len(pts)} centros poblados")
    print(cand.groupby([cand[campo_cat], "region_natural"]).size().to_string())

    # distancia (con signo) al borde del poligono Selva
    cm = cand.to_crs(CRS_METRICO)
    borde = selva_m.boundary
    d = cm.geometry.distance(borde) / 1000.0
    dentro = cand["region_natural"].map(normaliza) == normaliza(REGION_FILTRO)
    cand["pasa"] = dentro
    cand["km_al_borde_selva"] = (d * dentro.map({True: 1, False: -1})).round(2)

    # atributo descriptivo: subdivision Selva Alta / Selva Baja (MINAM)
    cand["ecorregion_minam"] = ""
    if a.ecorregiones and os.path.exists(a.ecorregiones):
        eco = abre_vector(a.ecorregiones, "ECORREGIONES")
        campo_eco = exige_campo(eco, ["ecorregion", "ECORREGIO", "DENOMINA"],
                                "ecorregion")
        eco = eco.to_crs(reg.crs)
        je = gpd.sjoin(cand[["_i", "geometry"]], eco[[campo_eco, "geometry"]],
                       how="left", predicate="within")
        je = je.drop_duplicates("_i").set_index("_i")[campo_eco]
        cand["ecorregion_minam"] = cand["_i"].map(je).fillna("")
        print("\n   Subdivision MINAM de los candidatos que pasan "
              "(atributo, no filtro):")
        print(cand[cand["pasa"]]["ecorregion_minam"].value_counts().to_string())

    # comprobacion cruzada: limite amazonico de la DGOT
    cand["en_limite_dgot"] = None
    if a.limite_amazonico and os.path.exists(a.limite_amazonico):
        lim = abre_vector(a.limite_amazonico, "Limite").to_crs(reg.crs)
        jl = gpd.sjoin(cand[["_i", "geometry"]], lim[["geometry"]],
                       how="inner", predicate="within")
        en = set(jl["_i"])
        cand["en_limite_dgot"] = cand["_i"].isin(en)
        n_ambos = int((cand["pasa"] & cand["en_limite_dgot"]).sum())
        print(f"\n   Comprobacion cruzada con el limite amazonico DGOT-MINAM:")
        print(f"   pasan el filtro Selva: {int(cand['pasa'].sum())} · "
              f"dentro del limite DGOT: {int(cand['en_limite_dgot'].sum())} · "
              f"en los dos: {n_ambos}")
        proc["acuerdo_dgot"] = {
            "pasan_selva": int(cand["pasa"].sum()),
            "en_limite_dgot": int(cand["en_limite_dgot"].sum()),
            "en_ambos": n_ambos}

    # ------------------------------------------- 5. tabla con el motivo
    ren = {campo_nom: "centro_poblado", campo_dep: "departamento",
           campo_cat: "categoria_ign"}
    if campo_cat2:
        ren[campo_cat2] = "jerarquia_ign"
    if campo_prov:
        ren[campo_prov] = "provincia"
    if campo_dist:
        ren[campo_dist] = "distrito"
    if campo_cod:
        ren[campo_cod] = "codigo_ign"
    if campo_pob:
        ren[campo_pob] = "poblacion"
    t = cand.rename(columns=ren)
    g4 = t.to_crs(4326)
    t["lon"] = g4.geometry.x.round(5)
    t["lat"] = g4.geometry.y.round(5)
    t["transicion"] = t["km_al_borde_selva"].abs() < KM_TRANSICION
    t["motivo"] = [motivo(r) for _, r in t.iterrows()]

    # --------------------------- cual de los candidatos es cada una de las 15
    print("\n5. Criterios de selección C1–C6")
    prod = carga_productos(a.productos)
    t["ciudad_estudio"] = ""
    t["ciudad_estudio_slug"] = ""
    t["elevacion_aoi_m"] = None
    tm = t.to_crs(CRS_METRICO)
    nom = t["centro_poblado"].map(normaliza)
    for ciudad, (lo, la) in CIUDADES_PROCESADAS.items():
        p = gpd.GeoSeries(gpd.points_from_xy([lo], [la]), crs=4326)\
            .to_crs(CRS_METRICO).iloc[0]
        d = tm.geometry.distance(p)
        cerca = d < 15000
        idx = t.index[cerca & (nom == normaliza(ciudad))]
        if len(idx) == 0 and cerca.any():
            idx = [d[cerca].idxmin()]
        if len(idx) == 0:
            print(f"   {ciudad:17} SIN emparejar en el padron del IGN")
            continue
        i = idx[0]
        t.loc[i, "ciudad_estudio"] = ciudad
        t.loc[i, "ciudad_estudio_slug"] = SLUG[ciudad]
        t.loc[i, "elevacion_aoi_m"] = prod["elev"].get(SLUG[ciudad])
        print(f"   {ciudad:17} -> {t.loc[i, 'centro_poblado']:20} "
              f"({t.loc[i, 'categoria_ign']}, {d[i] / 1000:.1f} km)")

    # --------------------------- cifras medidas, para la ficha y el csv
    cod = t["codigo_ign"].astype(str) if "codigo_ign" in t.columns else None
    if cod is not None:
        t["pob_censo_2017"] = [prod["censo"].get(k, {}).get("pob")
                               for k in cod]
        t["altitud_censo_m"] = [prod["censo"].get(k, {}).get("alt")
                                for k in cod]
        t["region_natural_pv"] = [prod["censo"].get(k, {}).get("pv") or ""
                                  for k in cod]
        for c, orig in (("aglomeracion_pob_2017", "aglomeracion_pob_2017"),
                        ("aglomeracion_ccpp", "aglomeracion_ccpp"),
                        ("mancha_km2", "mancha_km2"),
                        ("c4_mediana_escenas", "c4_mediana_escenas"),
                        ("c4_pct_anios", "c4_pct_anios"),
                        ("escalon", "escalon")):
            t[c] = [prod["cascada"].get(k, {}).get(orig) for k in cod]
        t["mancha_ha"] = [None if v is None or pd.isna(v) else round(v * 100)
                          for v in t["mancha_km2"]]

        # SINCEP: se empareja por nombre normalizado; si el nombre esta
        # repetido en el pais (hay varias Bellavista), gana la entrada cuya
        # poblacion proyectada se parece mas a la aglomeracion medida.
        def busca_sincep(nombre, pob_ag):
            cands = prod["sincep"].get(normaliza(nombre), [])
            if not cands:
                return {}
            if len(cands) == 1 or pob_ag is None or pd.isna(pob_ag):
                return cands[0]
            return min(cands, key=lambda c: abs(c["pob_estimada_2025"]
                                                - float(pob_ag)))

        sc = [busca_sincep(n, p_) for n, p_ in
              zip(t["centro_poblado"], t["aglomeracion_pob_2017"])]
        for col, campo in (("sincep_pob_2025", "pob_estimada_2025"),
                           ("sincep_jerarquia", "jerarquia_urbana"),
                           ("sincep_rango", "rango"),
                           ("sincep_funcion", "funcion"),
                           ("sincep_tipologia", "tipologia"),
                           ("sincep_funcion_politica",
                            "funcion_politico_administrativa"),
                           ("sincep_macrosistema", "macrosistema"),
                           ("sincep_unidad_espacial", "unidad_espacial")):
            t[col] = [x.get(campo) if x else None for x in sc]
        print(f"   emparejadas con el SINCEP: "
              f"{sum(1 for x in sc if x)} de {len(sc)}")

    # --------------------------- C1 a C6 para cada candidato
    ev = [evalua_criterios(r, prod) for _, r in t.iterrows()]
    for k, (cod, _nom, _tipo, _reg) in enumerate(CRITERIOS):
        c = cod.lower()
        t[c] = [e[k][0] for e in ev]
        t[c + "_detalle"] = [e[k][1] for e in ev]
    # Una ciudad esta SELECCIONADA cuando cumple los tres obligatorios y no la
    # excluye C5. Donde falte medicion, el estado es "candidata".
    def estado(r):
        if r["c1"] == NO:
            return "excluida por C1"
        for cod_c in ("c2", "c3", "c4"):
            if r[cod_c] == NO:
                return f"excluida en {cod_c.upper()}"
        if r["c5"] == NO:
            return "excluida en C5"
        if SIN in (r["c2"], r["c3"], r["c4"]):
            return "candidata (sin medir)"
        if r["c5"] == SIN:
            return "pasa C1–C4, falta procesar (C5)"
        return "seleccionada"
    t["estado_seleccion"] = [estado(r) for _, r in t.iterrows()]
    t["subregion"] = [subregion(r["elevacion_aoi_m"], r["ecorregion_minam"])
                      if r["pasa"] else "" for _, r in t.iterrows()]
    print("\n   Estado de selección de los 2886 candidatos:")
    print(t["estado_seleccion"].value_counts().to_string())

    cols = ["centro_poblado", "categoria_ign", "departamento"]
    for c in ("provincia", "distrito", "jerarquia_ign", "codigo_ign",
              "poblacion"):
        if c in t.columns:
            cols.append(c)
    cols += ["region_natural", "subregion", "pasa", "km_al_borde_selva",
             "transicion", "ecorregion_minam", "en_limite_dgot",
             "ciudad_estudio", "elevacion_aoi_m", "estado_seleccion"]
    for c in ("pob_censo_2017", "altitud_censo_m", "region_natural_pv",
              "aglomeracion_pob_2017", "aglomeracion_ccpp", "mancha_ha",
              "mancha_km2", "c4_mediana_escenas", "c4_pct_anios", "escalon",
              "sincep_pob_2025", "sincep_jerarquia", "sincep_rango",
              "sincep_funcion", "sincep_tipologia", "sincep_funcion_politica",
              "sincep_macrosistema", "sincep_unidad_espacial"):
        if c in t.columns:
            cols.append(c)
    for cod, _n, _ti, _r in CRITERIOS:
        cols += [cod.lower(), cod.lower() + "_detalle"]
    cols += ["motivo", "lon", "lat"]
    orden = {normaliza(c): i for i, c in enumerate(CAT_CIUDAD_PUEBLO)}
    tabla = (t[cols]
             .assign(_o=t["categoria_ign"].map(normaliza).map(orden))
             .sort_values(["pasa", "_o", "centro_poblado"],
                          ascending=[False, True, True])
             .drop(columns="_o").reset_index(drop=True))

    fp = os.path.join(a.salida, "universo_selva_candidatos.csv")
    tabla.to_csv(fp, index=False, encoding="utf-8")
    print(f"\n6. {fp}  ({len(tabla)} candidatos del pais, pasen o no)")

    pasan = tabla[tabla["pasa"]].reset_index(drop=True)
    fp = os.path.join(a.salida, "universo_selva_ciudades_pueblos.csv")
    pasan.to_csv(fp, index=False, encoding="utf-8")
    print(f"   {fp}  ({len(pasan)} pasan el filtro)")

    piv = (tabla.assign(n=1).pivot_table(index="categoria_ign",
                                         columns="region_natural", values="n",
                                         aggfunc="sum", fill_value=0))
    print("\n   Candidatos por categoria y region natural:")
    print(piv.to_string())
    res = (tabla.assign(n=1)
           .groupby(["region_natural", "categoria_ign", "departamento"])
           .agg(centros=("n", "sum")).reset_index()
           .sort_values(["region_natural", "categoria_ign", "centros"],
                        ascending=[True, True, False]))
    res.to_csv(os.path.join(a.salida, "universo_selva_resumen.csv"),
               index=False, encoding="utf-8")
    print("\n   Ciudades, villas y pueblos que pasan, por departamento:")
    print(pasan.assign(n=1).pivot_table(index="departamento",
                                        columns="categoria_ign", values="n",
                                        aggfunc="sum", fill_value=0)
          .to_string())

    # --------------------------------- 6. las ciudades ya procesadas
    revisa_cobertura_procesadas(a.productos)
    g15 = gpd.GeoDataFrame(
        {"ciudad": list(CIUDADES_PROCESADAS)},
        geometry=gpd.points_from_xy(
            [v[0] for v in CIUDADES_PROCESADAS.values()],
            [v[1] for v in CIUDADES_PROCESADAS.values()]),
        crs=4326).to_crs(reg.crs)
    j15 = gpd.sjoin(g15, reg[["region_natural", "geometry"]], how="left",
                    predicate="within").drop_duplicates("ciudad")
    j15["region_natural"] = j15["region_natural"].fillna("fuera de las tres")
    j15["pasa"] = (j15["region_natural"].map(normaliza)
                   == normaliza(REGION_FILTRO))
    dm = j15.to_crs(CRS_METRICO).geometry.distance(borde) / 1000.0
    j15["km_al_borde_selva"] = (dm * j15["pasa"].map({True: 1, False: -1})
                                ).round(2)
    if a.ecorregiones and os.path.exists(a.ecorregiones):
        je = gpd.sjoin(j15[["ciudad", "geometry"]], eco[[campo_eco, "geometry"]],
                       how="left", predicate="within").drop_duplicates("ciudad")
        j15["ecorregion_minam"] = je[campo_eco].values
    c15 = ["ciudad", "region_natural", "pasa", "km_al_borde_selva"]
    if "ecorregion_minam" in j15.columns:
        c15.append("ecorregion_minam")
    t15 = j15[c15].sort_values("km_al_borde_selva")
    t15.to_csv(os.path.join(a.salida, "universo_selva_las15.csv"),
               index=False, encoding="utf-8")
    print(f"\n7. Las {len(CIUDADES_PROCESADAS)} procesadas frente al filtro:")
    print(t15.to_string(index=False))
    proc["las15_pasan"] = int(t15["pasa"].sum())

    # ------------------------------------------- 7. mapa interactivo
    print("\n8. Mapa interactivo")
    sub = None
    if a.ecorregiones and os.path.exists(a.ecorregiones):
        sub = poligonos_subregion(selva, eco, campo_eco)
        for _, r in sub.to_crs(CRS_METRICO).iterrows():
            print(f"   {r['subregion']:11} {r.geometry.area / 1e6:11,.0f} km2")
    html = os.path.join(a.salida, "mapa_universo_selva.html")
    escribe_html(html, tabla, selva.to_crs(4326), t15, j15, sub)
    print(f"   {html}  ({os.path.getsize(html) / 1e6:.2f} MB)")

    # ------------------------------------------- 8. procedencia
    proc.update({
        "generado": dt.datetime.now().isoformat(timespec="seconds"),
        "script": os.path.basename(__file__),
        "definicion": ("ciudad o pueblo amazonico = centro poblado del IGN con "
                       "CAT_POBLAD en {CIUDAD, VILLA, PUEBLO} cuyo punto cae "
                       "dentro del poligono de la region natural Selva"),
        "fuentes": {
            "filtro_regiones_naturales": {
                "archivo": a.regiones, "campo": campo_reg,
                "proveedor": "GEOPERU — Plataforma Nacional de Datos "
                             "Georreferenciados, PCM/SGTD, IDE PERU",
                "capa": "peru_regiones_ (REG0305, ult. mod. 10-03-05)",
                "atribucion": "citar la licencia de la entidad proveedora y a "
                              "la plataforma GEOPERU en todo producto derivado"},
            "universo_centros_poblados": {
                "archivo": a.centros, "capa": "CCPP_IGN100K",
                "proveedor": "IGN — Instituto Geografico Nacional",
                "escala": "1:100 000",
                "portal": "https://www.datosabiertos.gob.pe/dataset/"
                          "dataset-centros-poblados"},
            "atributo_ecorregion": {
                "archivo": a.ecorregiones,
                "proveedor": "MINAM — Geoservidor",
                "capa": "TEM_BIOLO_ECORREGIONES_FINAL (Brack 1976, 1986)",
                "papel": "atributo descriptivo Selva Alta / Selva Baja; NO "
                         "interviene en el filtro"},
            "comprobacion_limite_amazonico": {
                "archivo": a.limite_amazonico,
                "proveedor": "MINAM — DGOT",
                "capa": "Propuesta Tecnica de Limites Amazonicos",
                "papel": "comprobacion cruzada; NO interviene en el filtro"}},
        "candidatos": int(len(tabla)),
        "pasan": int(len(pasan)),
        "por_categoria": {k: int(v) for k, v in
                          pasan["categoria_ign"].value_counts().items()},
        "crs_metrico": CRS_METRICO,
        "nota_distancias": "distancias al borde en EPSG:32718; el pais abarca "
                           "las zonas UTM 17-19, el error es de orden ±2 %",
        "km_transicion": KM_TRANSICION,
        "fuente_descartada": {
            "capa": "geonode:centro_poblado (INEI SDMR)",
            "por_que": "trae POBCENSADA pero solo 5964 puntos de 5 "
                       "departamentos andinos; no es el padron nacional"}})
    with open(os.path.join(a.salida, "FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump(proc, f, ensure_ascii=False, indent=2)
    print(f"   {os.path.join(a.salida, 'FUENTES.json')}")
    return 0


def motivo(r):
    """Frase que explica el veredicto de un candidato."""
    cat = str(r["categoria_ign"]).lower()
    km = r["km_al_borde_selva"]
    if r["pasa"]:
        txt = (f"PASA. Es {cat} segun el IGN y su punto cae dentro del "
               f"poligono de la region natural Selva, a {abs(km):.1f} km del "
               f"borde.")
        if r["transicion"]:
            txt += (f" Esta a menos de {KM_TRANSICION:.0f} km del limite: el "
                    "veredicto depende del trazo de la linea a 1:100 000 y no "
                    "es robusto.")
    else:
        txt = (f"NO PASA. Es {cat} segun el IGN, pero su punto cae en "
               f"{r['region_natural']}, a {abs(km):.1f} km del borde de la "
               f"region natural Selva.")
        if r["transicion"]:
            txt += (f" Esta a menos de {KM_TRANSICION:.0f} km del limite: la "
                    "exclusion depende del trazo de la linea y no es robusta.")
    eco = str(r.get("ecorregion_minam") or "").strip()
    if eco:
        txt += f" Ecorregion MINAM: {eco}."
    if r.get("en_limite_dgot") is not None:
        txt += (" Dentro del limite amazonico de la DGOT."
                if r["en_limite_dgot"]
                else " Fuera del limite amazonico de la DGOT.")
    return txt


def poligonos_subregion(selva, eco, campo_eco):
    """Parte el poligono de Selva en Selva Alta y Selva Baja.

    El mapa oficial de regiones naturales trae la Selva como UN solo poligono.
    La division interna se toma de las ecorregiones del MINAM (Selva Alta
    (Yungas) / Bosque Tropical Amazonico) recortadas al poligono de Selva: es
    cartografia de dibujo, para ver el piedemonte, y NO es la que decide la
    subregion de cada ciudad, que va por la cota de 400 m (ver subregion()).
    """
    obj = {normaliza(k): v for k, v in ECO_A_SUBREGION.items()}
    e = eco[eco[campo_eco].map(normaliza).isin(obj)].copy()
    e["subregion"] = e[campo_eco].map(lambda v: obj[normaliza(v)])
    inter = gpd.overlay(selva[["geometry"]].to_crs(e.crs),
                        e[["subregion", "geometry"]], how="intersection")
    return inter.dissolve("subregion").reset_index().to_crs(4326)


# --------------------------------------------------------------------- html
PLANTILLA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Universo Selva</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css">
<style>
:root{--bg:#ffffff;--fg:#1a1a1a;--mut:#6b6b6b;--line:#e2e2e2;--panel:#fafafa;
      --si:#1b7837;--no:#b2182b;--est:#d95f02;--sel:#b7e0b0}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#15181c;--fg:#e8e8e8;--mut:#9aa0a6;--line:#2c3136;--panel:#1c2026;
  --si:#49a86a;--no:#e05a6e;--est:#f0862d;--sel:#2b4a33}}
:root[data-theme="dark"]{--bg:#15181c;--fg:#e8e8e8;--mut:#9aa0a6;--line:#2c3136;
  --panel:#1c2026;--si:#49a86a;--no:#e05a6e;--est:#f0862d;--sel:#2b4a33}
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,-apple-system,
     "Segoe UI",Roboto,sans-serif;display:flex;overflow:hidden}
#lat{width:330px;flex:0 0 330px;height:100vh;overflow-y:auto;padding:16px;
     border-right:1px solid var(--line);background:var(--panel)}
#map{flex:1;height:100vh}
h1{font-size:17px;margin:0 0 2px;letter-spacing:-.01em}
.sub{color:var(--mut);font-size:12px;margin:0 0 14px}
h2{font-size:11px;text-transform:uppercase;letter-spacing:.07em;
   color:var(--mut);margin:18px 0 7px;font-weight:600}
label{display:flex;align-items:center;gap:8px;padding:3px 0;cursor:pointer}
label span.n{margin-left:auto;color:var(--mut);font-variant-numeric:tabular-nums;
             font-size:12px}
input[type=search],select{width:100%;padding:7px 9px;border:1px solid var(--line);
  border-radius:6px;background:var(--bg);color:var(--fg);font:inherit;font-size:13px}
.dot{width:11px;height:11px;border-radius:50%;flex:0 0 11px;
     border:1.5px solid rgba(255,255,255,.75)}
.cuenta{background:var(--bg);border:1px solid var(--line);border-radius:8px;
        padding:11px 13px;margin-bottom:4px}
.cuenta b{font-size:24px;font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.cuenta small{display:block;color:var(--mut);font-size:11.5px}
ul.lista{list-style:none;margin:6px 0 0;padding:0;max-height:260px;
         overflow-y:auto;border:1px solid var(--line);border-radius:6px}
ul.lista li{padding:6px 9px;border-bottom:1px solid var(--line);cursor:pointer;
            font-size:12.5px}
ul.lista li:last-child{border-bottom:0}
ul.lista li:hover{background:var(--sel)}
ul.lista li small{color:var(--mut);display:block}
.pie{margin-top:18px;padding-top:12px;border-top:1px solid var(--line);
     color:var(--mut);font-size:11px}
.pie a{color:inherit}
#velo{position:fixed;inset:0;background:rgba(0,0,0,.45);display:none;
      align-items:center;justify-content:center;z-index:9000;padding:16px}
#velo.on{display:flex}
#modal{background:var(--bg);color:var(--fg);border-radius:12px;max-width:520px;
       width:100%;max-height:86vh;overflow-y:auto;padding:22px 24px;
       box-shadow:0 18px 50px rgba(0,0,0,.35)}
#modal h3{margin:0 0 2px;font-size:19px;letter-spacing:-.01em}
#modal .cat{color:var(--mut);font-size:12.5px;margin:0 0 14px}
.vered{display:inline-block;padding:4px 11px;border-radius:999px;font-size:12px;
       font-weight:600;color:#fff;margin-bottom:12px}
.vered.si{background:var(--si)}.vered.no{background:var(--no)}
.porque{background:var(--panel);border-left:3px solid var(--line);
        padding:11px 13px;border-radius:0 6px 6px 0;font-size:13px;
        margin-bottom:14px}
h4{font-size:11px;text-transform:uppercase;letter-spacing:.07em;
   color:var(--mut);margin:18px 0 8px;font-weight:600}
.crit{border:1px solid var(--line);border-radius:8px;overflow:hidden;
      margin-bottom:4px}
.crit .c{display:flex;gap:10px;padding:9px 11px;border-bottom:1px solid var(--line)}
.crit .c:last-child{border-bottom:0}
.crit .c.ok{background:color-mix(in srgb,var(--si) 9%,transparent)}
.crit .c.ko{background:color-mix(in srgb,var(--no) 9%,transparent)}
.crit .ico{flex:0 0 18px;font-weight:700;text-align:center;line-height:1.35}
.crit .c.ok .ico{color:var(--si)}
.crit .c.ko .ico{color:var(--no)}
.crit .c.sd .ico{color:var(--mut)}
.crit b{font-size:12.5px}
.crit .tipo{color:var(--mut);font-weight:400;font-size:11px}
.crit .det{color:var(--mut);font-size:12px;margin-top:2px}
.estado{display:inline-block;padding:3px 10px;border-radius:999px;font-size:11.5px;
        border:1px solid var(--line);color:var(--mut);margin:0 0 12px 8px}
table.d{width:100%;border-collapse:collapse;font-size:13px}
table.d th{text-align:left;color:var(--mut);font-weight:500;padding:5px 10px 5px 0;
           white-space:nowrap;vertical-align:top;width:40%}
table.d td{padding:5px 0;border-bottom:1px solid var(--line)}
table.d tr:last-child td{border-bottom:0}
#cerrar{float:right;background:none;border:0;color:var(--mut);font-size:24px;
        cursor:pointer;line-height:1;margin:-6px -6px 0 0}
.leaflet-container{background:var(--bg)}
@media(max-width:820px){body{flex-direction:column;overflow:auto}
  #lat{width:100%;flex:none;height:auto;border-right:0;
       border-bottom:1px solid var(--line)}
  #map{height:62vh;flex:none}}
</style>
</head>
<body>
<aside id="lat">
  <h1>Ciudades y pueblos de la Selva</h1>
  <p class="sub">__SUB__</p>

  <div class="cuenta"><b id="c_pasa">0</b><small>cumplen C1 (dominio
    amazónico), de <span id="c_tot">0</span> visibles</small></div>

  <h2>Filtros</h2>
  <p class="sub" style="margin:0 0 8px">Cada lista ofrece solo los valores que
    siguen existiendo tras los demás filtros, con cuántos puntos tiene cada
    uno. La <i>franja de transición</i> son los que están a menos de
    __KMT__ km del borde de la Selva.</p>
  <div id="filtros"></div>
  <button id="limpiar" type="button" style="width:100%;margin-top:8px;
    padding:6px;cursor:pointer">quitar todos los filtros</button>

  <h2>Buscar</h2>
  <input type="search" id="q" placeholder="nombre del centro poblado…">
  <ul class="lista" id="res"></ul>

  <h2>Otras capas</h2>
  <label><input type="checkbox" id="f_poly" checked>
    <span class="dot" style="background:#00441b"></span> región natural Selva
    <span class="n">el filtro</span></label>
  <label><input type="checkbox" id="f_sub" checked>
    <span class="dot" style="background:#1b7837"></span> Selva Baja ·
    <span class="dot" style="background:#78c679"></span> Selva Alta</label>
  <label><input type="checkbox" id="f_man" checked>
    <span class="dot" style="background:#d73027"></span> manchas urbanas
    contiguas <span class="n">C2 y C3</span></label>
  <label><input type="checkbox" id="f_15" checked> las 34 ciudades del
    estudio</label>

  <div class="pie">
    <b>Filtro:</b> región natural Selva — GEOPERÚ, Plataforma Nacional de Datos
    Georreferenciados (PCM/SGTD, IDE PERÚ), capa <code>peru_regiones_</code>
    (REG0305).<br><br>
    <b>Universo:</b> IGN, Centros Poblados 1:100 000, capa
    <code>CCPP_IGN100K</code>, 136 587 puntos; la condición de ciudad o pueblo
    es la categoría oficial del IGN (CIUDAD, VILLA, PUEBLO).<br><br>
    <b>Selva Alta / Selva Baja:</b> la capa de regiones naturales trae la Selva
    como <b>un solo polígono</b>. La partición que se dibuja aquí sale de las
    <i>Ecorregiones del Perú</i> del MINAM (<code>Selva Alta (Yungas)</code> y
    <code>Bosque Tropical Amazónico</code>, base de Brack 1976, 1986),
    recortadas al polígono de Selva. Es cartografía de dibujo: la subregión que
    se asigna a cada ciudad en la ficha va por la <b>cota de 400 m</b> de
    Pulgar Vidal sobre la elevación mediana de su AOI, porque la ecorregión
    mapea como Bosque Tropical Amazónico los fondos de valle del Alto Mayo y
    del Huallaga, que están entre 500 y 950 m.<br><br>
    <b>Atributos:</b> ecorregión de MINAM y límite amazónico de la DGOT-MINAM,
    descriptivos; no intervienen en el filtro.<br><br>
    <b>Criterios C1–C6:</b> §2 de <code>METODOLOGIA_GEE_variante.md</code>. C1
    se evalúa en los 2 886 porque solo necesita el polígono. C2 necesita
    población, que la capa del IGN no trae. C3, C4 y C5 salen de los productos
    del pipeline (<code>areas_aoi.csv</code>,
    <code>inventario_multisensor_multiciudad.csv</code>,
    <code>tabla_viva_criterio_relativo.csv</code>) y por eso solo están medidos
    en las <b>34 ciudades ya procesadas</b>: en el resto dicen «sin evaluar»,
    que no es lo mismo que incumplir.<br><br>
    <b>C5 y el alcance de cada serie.</b> Un año es válido si
    <code>SUHI&nbsp;&gt;&nbsp;0</code> y la LST del bosque de referencia no cae
    más de 3 °C por debajo de la mediana de la propia ciudad (§7.5 de la
    metodología). El umbral absoluto de 27 °C que se usaba antes medía altitud,
    no nube. Cada ciudad declara además a qué análisis le alcanza la serie
    (§7.10): el nivel y la tendencia larga, los bloques de 20 años, o la
    comparación década a década, que solo 3 ciudades soportan.<br><br>
    Generado por <code>build_universo_selva.py</code> el __FECHA__.
  </div>
</aside>
<div id="map"></div>

<div id="velo"><div id="modal" role="dialog" aria-modal="true">
  <button id="cerrar" aria-label="cerrar">&times;</button>
  <div id="cuerpo"></div>
</div></div>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>
<script>
const CAMPOS = __CAMPOS__;
const FILAS  = __FILAS__;
const SELVA  = __SELVA__;
const SUB    = __SUBREG__;
const MANCHAS = __MANCHAS__;
const LAS15  = __LAS15__;
const KMT    = __KMT__;
const CRIT   = __CRIT__;
const TEXTOS = __TEXTOS__;

const D = FILAS.map(f => Object.fromEntries(CAMPOS.map((c,i) =>
  [c, c.endsWith('_detalle') ? TEXTOS[f[i]] : f[i]])));
const COLOR = {CIUDAD:'#08306b', VILLA:'#2171b5', PUEBLO:'#6baed6'};
const RADIO = {CIUDAD:7, VILLA:5.5, PUEBLO:4};

const map = L.map('map',{preferCanvas:true}).setView([-9.2,-74.5],5);

// Teselas de OpenStreetMap servidas por OSM France. Los otros dos candidatos
// no sirven para un html que se abre como archivo local:
//   - tile.openstreetmap.org devuelve 403 (su politica de uso no admite ese
//     hotlinking desde servidores de voluntarios),
//   - basemaps.cartocdn.com devuelve ya una tesela de "API KEY REQUIRED".
// Los servidores de OSM France publican la misma cartografia de OSM, no piden
// clave y responden con tesela real (comprobado el 2026-11-18).
const OSM = '&copy; colaboradores de <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';
const OSMFR = ' | teselas de <a href="https://openstreetmap.fr/">OSM France</a>';
const BASES = {
  'OpenStreetMap': L.tileLayer(
    'https://{s}.tile.openstreetmap.fr/osmfr/{z}/{x}/{y}.png',
    {maxZoom:19, subdomains:'abc', attribution: OSM + OSMFR}),
  'OpenStreetMap humanitario': L.tileLayer(
    'https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png',
    {maxZoom:19, subdomains:'abc', attribution: OSM + ', estilo <a href="https://www.hotosm.org/">HOT</a>' + OSMFR}),
  'Relieve (OpenTopoMap)': L.tileLayer(
    'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',
    {maxZoom:17, subdomains:'abc', attribution: OSM + ', SRTM | teselas &copy; <a href="https://opentopomap.org">OpenTopoMap</a> (CC-BY-SA)'}),
  'Satélite (Esri World Imagery)': L.tileLayer(
    'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    {maxZoom:19, attribution:'Imagen &copy; Esri, Maxar, Earthstar Geographics'}),
};
BASES['OpenStreetMap'].addTo(map);
L.control.layers(BASES, null, {position:'topright'}).addTo(map);

// Dos capas distintas, y conviene no confundirlas: la region natural Selva es
// LA QUE FILTRA; la particion Alta/Baja es cartografia de dibujo tomada de las
// ecorregiones del MINAM.
const COLSUB = {'Selva Baja':'#1b7837', 'Selva Alta':'#78c679'};
const capaSub = L.geoJSON(SUB && SUB.features ? SUB : {type:'FeatureCollection',
  features:[]}, {style: f => ({color:COLSUB[f.properties.subregion]||'#1b7837',
    weight:.8, fillColor:COLSUB[f.properties.subregion]||'#1b7837',
    fillOpacity:.22})}).bindTooltip(l => l.feature.properties.subregion);
const capaSelva = L.geoJSON(SELVA,{style:{color:'#00441b',weight:2,
  fill:true, fillColor:'#00441b', fillOpacity:.05}})
  .bindTooltip('Región natural Selva — el polígono que filtra');
capaSub.addTo(map);
capaSelva.addTo(map);

// Manchas urbanas contiguas: son el objeto sobre el que se miden C2 y C3.
const capaManchas = L.geoJSON(MANCHAS, {
  style:{color:'#d73027', weight:1.4, fillColor:'#d73027', fillOpacity:.30},
  onEachFeature: (f, l) => {
    const p = f.properties;
    l.bindTooltip(`<b>${p.centro_poblado}</b><br>${
      Math.round(p.mancha_ha).toLocaleString('es-PE')} ha · ${
      p.aglomeracion_pob_2017.toLocaleString('es-PE')} hab.`,
      {sticky:true});
  }}).addTo(map);
// Indice para resaltar la mancha del punto que se abre en la ficha.
const MANCHA_DE = {};
(MANCHAS.features||[]).forEach(f => MANCHA_DE[f.properties.codigo_ign] = f);
let resalte = null;

const capa15 = L.layerGroup(LAS15.map(c =>
  L.circleMarker([c[2],c[1]],{radius:11,color:'#d95f02',weight:2.5,
    fill:false}).bindTooltip(c[0],{permanent:true,direction:'right',
    className:'t15',offset:[10,0]}))).addTo(map);

const cluster = L.markerClusterGroup({maxClusterRadius:38, chunkedLoading:true,
  disableClusteringAtZoom:11, spiderfyOnMaxZoom:true});
map.addLayer(cluster);

// ------------------------------------------------------------------ panel
const el = id => document.getElementById(id);
const cats = [...new Set(D.map(d=>d.categoria_ign))];

// Todos los filtros de atributo son listas, y se encadenan: las opciones de
// cada una se recalculan con los registros que pasan LAS DEMAS, de modo que
// nunca ofrece un valor que daria cero. Las capas del mapa siguen siendo
// casillas, que es lo que son: se encienden y se apagan, no filtran.
const FILTROS = [
  {k:'categoria_ign',    et:'Categoría oficial del IGN'},
  {k:'departamento',     et:'Departamento'},
  {k:'provincia',        et:'Provincia'},
  {k:'distrito',         et:'Distrito'},
  {k:'subregion',        et:'Subregión'},
  {k:'estado_seleccion', et:'Estado en la cascada'},
  {k:'escalon',          et:'Resultado de la cascada'},
  {k:'sincep_jerarquia', et:'Jerarquía urbana (SINCEP)'},
  {k:'_transicion',      et:'Franja de transición'},
  {k:'_estudio',         et:'Ciudad del estudio'},
].concat(CRIT.map(c => ({k:c[0].toLowerCase(), et:c[0]+' — '+c[1]})));

// Los booleanos no son campos del dato: se derivan, para que la lista diga
// si/no en vez de true/false.
function val(d, k){
  if(k === '_transicion') return d.transicion ? 'sí' : 'no';
  if(k === '_estudio')    return d.ciudad_estudio ? 'sí' : 'no';
  const v = d[k];
  return (v === null || v === undefined || v === '') ? '' : String(v);
}
const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;')
                          .replace(/"/g,'&quot;');
const mil = n => n.toLocaleString('es-PE');

el('filtros').innerHTML = FILTROS.map(f =>
  `<div style="margin:0 0 6px">
     <span style="display:block;font-size:11px;opacity:.75">${f.et}</span>
     <select class="fx" data-k="${f.k}" style="width:100%">
       <option value="">cualquiera</option></select>
   </div>`).join('');

// La seleccion se fotografia antes de repoblar: repoblar reescribe el innerHTML
// de los <select> y eso borraria el valor que se esta usando para filtrar.
function seleccion(){
  const o = {};
  document.querySelectorAll('.fx').forEach(s => o[s.dataset.k] = s.value);
  return o;
}
function pasaCon(d, sel, excepto){
  for(const k in sel){
    if(k === excepto || !sel[k]) continue;
    if(val(d, k) !== sel[k]) return false;
  }
  return true;
}

function repuebla(){
  const sel = seleccion();
  document.querySelectorAll('.fx').forEach(s => {
    const k = s.dataset.k, cuenta = new Map();
    D.forEach(d => {
      if(!pasaCon(d, sel, k)) return;
      const v = val(d, k);
      if(v) cuenta.set(v, (cuenta.get(v)||0) + 1);
    });
    const tot = [...cuenta.values()].reduce((a,b)=>a+b, 0);
    const vals = [...cuenta.keys()].sort((a,b)=>a.localeCompare(b,'es'));
    let h = `<option value="">cualquiera (${mil(tot)})</option>`
          + vals.map(v=>`<option value="${esc(v)}">${v} (${mil(cuenta.get(v))})`
                        + `</option>`).join('');
    // Si el valor elegido ya no tiene registros se conserva con (0), para que
    // se vea por que la vista salio vacia y se pueda deshacer.
    if(sel[k] && !cuenta.has(sel[k]))
      h += `<option value="${esc(sel[k])}">${sel[k]} (0)</option>`;
    s.innerHTML = h;
    s.value = sel[k] || '';
  });
}

const visible = d => pasaCon(d, seleccion(), null);

let marcadores = [];
function pinta(){
  cluster.clearLayers();
  marcadores = [];
  let nsi=0, nno=0;
  D.forEach(d => {
    if(!visible(d)) return;
    d.pasa ? nsi++ : nno++;
    const m = L.circleMarker([d.lat,d.lon],{
      radius: RADIO[d.categoria_ign]||4,
      fillColor: COLOR[d.categoria_ign]||'#888',
      color: d.pasa ? '#1b7837' : '#b2182b',
      weight: 2, opacity: 1, fillOpacity: d.pasa ? .95 : .35});
    m.bindTooltip(`${d.centro_poblado} — ${d.pasa?'cumple C1':'no cumple C1'}`);
    m.on('click', ()=>abre(d));
    m._d = d;
    marcadores.push(m);
    cluster.addLayer(m);
  });
  el('c_pasa').textContent = mil(nsi);
  el('c_tot').textContent  = mil(nsi+nno);
}

// ------------------------------------------------------------------ modal
const ETIQ = {centro_poblado:'Centro poblado', categoria_ign:'Categoría IGN',
  jerarquia_ign:'Jerarquía IGN', departamento:'Departamento',
  provincia:'Provincia', distrito:'Distrito', codigo_ign:'Código',
  poblacion:'Población', region_natural:'Región natural (GEOPERÚ)',
  subregion:'Subregión', km_al_borde_selva:'Distancia al borde de Selva',
  ecorregion_minam:'Ecorregión (MINAM)',
  en_limite_dgot:'Dentro del límite amazónico DGOT',
  ciudad_estudio:'Ciudad del estudio SUHI',
  elevacion_aoi_m:'Elevación mediana del AOI', lon:'Longitud', lat:'Latitud',
  pob_censo_2017:'Población del centro poblado (Censo 2017)',
  altitud_censo_m:'Altitud (Censo 2017)',
  region_natural_pv:'Región natural del censo (Pulgar Vidal)',
  aglomeracion_pob_2017:'Población de la aglomeración (Censo 2017)',
  aglomeracion_ccpp:'Centros poblados en la aglomeración',
  mancha_ha:'Mancha urbana contigua',
  c4_mediana_escenas:'Escenas Landsat al año (mediana)',
  c4_pct_anios:'Años con ≥5 escenas', escalon:'Escalón de la cascada',
  sincep_pob_2025:'Población estimada al 2025 (SINCEP)',
  sincep_jerarquia:'Jerarquía urbana (SINCEP)',
  sincep_rango:'Rango (SINCEP)', sincep_funcion:'Función (SINCEP)',
  sincep_tipologia:'Tipología (SINCEP)',
  sincep_funcion_politica:'Función político-administrativa (SINCEP)',
  sincep_macrosistema:'Macrosistema (SINCEP)',
  sincep_unidad_espacial:'Unidad espacial (SINCEP)'};
const ORDEN = ['categoria_ign','jerarquia_ign','departamento','provincia',
  'distrito','codigo_ign','pob_censo_2017','aglomeracion_pob_2017',
  'aglomeracion_ccpp','mancha_ha','c4_mediana_escenas','c4_pct_anios',
  'escalon','region_natural','subregion','region_natural_pv',
  'altitud_censo_m','km_al_borde_selva','ecorregion_minam','en_limite_dgot',
  'ciudad_estudio','elevacion_aoi_m','lon','lat'];
// El SINCEP va en su propio bloque de la ficha: es la caracterización oficial
// de la ciudad y no interviene en ningún criterio.
const ORDEN_SINCEP = ['sincep_jerarquia','sincep_rango','sincep_pob_2025',
  'sincep_funcion','sincep_tipologia','sincep_funcion_politica',
  'sincep_macrosistema','sincep_unidad_espacial'];
const ICONO = {'cumple':'✓','no cumple':'✗','sin evaluar':'–'};
const CLASE = {'cumple':'ok','no cumple':'ko','sin evaluar':'sd'};

function fmt(k,v){
  if(v===null||v===''||v===undefined) return '—';
  if(k==='km_al_borde_selva'){
    const a = Math.abs(v).toFixed(1).replace('.',',');
    return v>=0 ? `${a} km hacia dentro` : `${a} km hacia fuera`;
  }
  if(k==='en_limite_dgot') return v ? 'sí' : 'no';
  if(k==='lon'||k==='lat') return String(v).replace('.',',')+'°';
  if(k==='elevacion_aoi_m'||k==='altitud_censo_m')
    return String(Math.round(v))+' m';
  if(k==='pob_censo_2017'||k==='aglomeracion_pob_2017'||k==='sincep_pob_2025')
    return Math.round(v).toLocaleString('es-PE')+' hab.';
  if(k==='mancha_ha')
    return Math.round(v).toLocaleString('es-PE')+' ha ('
      +(v/100).toFixed(2).replace('.',',')+' km²)';
  if(k==='c4_pct_anios') return String(Math.round(v))+' %';
  if(k==='c4_mediana_escenas') return String(Math.round(v))+' al año';
  return v;
}

function abre(d){
  const criterios = CRIT.map(c => {
    const est = d[c[0].toLowerCase()];
    const det = d[c[0].toLowerCase()+'_detalle'];
    return `<div class="c ${CLASE[est]||'sd'}">
      <div class="ico">${ICONO[est]||'–'}</div>
      <div><b>${c[0]} — ${c[1]}</b> <span class="tipo">(${c[2]})</span><br>
        <span class="tipo">${c[3]}</span>
        <div class="det">${det||''}</div></div></div>`;
  }).join('');
  el('cuerpo').innerHTML =
    `<h3>${d.centro_poblado}</h3>
     <p class="cat">${d.departamento} · ${d.provincia||''} ${d.distrito?'· '+d.distrito:''}
       ${d.ciudad_estudio?' · <b>ciudad del estudio SUHI</b>':''}</p>
     <span class="vered ${d.pasa?'si':'no'}">${d.pasa?'CUMPLE C1':'NO CUMPLE C1'}</span>
     <span class="estado">${d.estado_seleccion}</span>
     <h4>Criterios de selección (§2 de la metodología)</h4>
     <div class="crit">${criterios}</div>
     <h4>Ficha del centro poblado</h4>
     <table class="d">${ORDEN.filter(k=>k in d && d[k]!=='' ).map(k =>
       `<tr><th>${ETIQ[k]||k}</th><td>${fmt(k,d[k])}</td></tr>`).join('')}
     </table>
     ${ORDEN_SINCEP.some(k => d[k]) ? `
     <h4>Sistema Nacional de Centros Poblados al año 2025</h4>
     <table class="d">${ORDEN_SINCEP.filter(k=>d[k]).map(k =>
       `<tr><th>${ETIQ[k]||k}</th><td>${fmt(k,d[k])}</td></tr>`).join('')}
     </table>
     <p class="cat" style="margin-top:8px">Anexo N.º 1 del RATDUS
       (D.S. 022-2016-VIVIENDA). La población es una proyección hecha en 2016
       para 2025, no un dato censal, y no interviene en ningún criterio.</p>`
     : ''}`;
  // Resalta y encuadra la mancha urbana del punto, si la tiene.
  if(resalte){ map.removeLayer(resalte); resalte = null; }
  const f = MANCHA_DE[d.codigo_ign];
  if(f){
    resalte = L.geoJSON(f,{style:{color:'#ffffff',weight:3,fill:false,
      dashArray:'4 3'}}).addTo(map);
    try{ map.fitBounds(resalte.getBounds().pad(1.2)); }catch(e){}
  }
  el('velo').classList.add('on');
}
el('cerrar').onclick = ()=> el('velo').classList.remove('on');
el('velo').onclick = e => { if(e.target.id==='velo')
  el('velo').classList.remove('on'); };
document.addEventListener('keydown', e => { if(e.key==='Escape')
  el('velo').classList.remove('on'); });

// ------------------------------------------------------------------ buscar
function norm(s){return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')
  .toLowerCase();}
el('q').addEventListener('input', () => {
  const q = norm(el('q').value.trim());
  const ul = el('res');
  if(q.length < 2){ ul.innerHTML=''; return; }
  const hit = D.filter(d => norm(d.centro_poblado).includes(q)).slice(0,60);
  ul.innerHTML = hit.map((d,i) =>
    `<li data-i="${D.indexOf(d)}"><b>${d.centro_poblado}</b>
     <small>${d.categoria_ign.toLowerCase()} · ${d.departamento} ·
     ${d.estado_seleccion}</small></li>`).join('');
  [...ul.children].forEach(li => li.onclick = () => {
    const d = D[+li.dataset.i];
    map.setView([d.lat,d.lon], 11);
    abre(d);
  });
});

// Al tocar una lista se repuebla el resto y se repinta: asi el encadenado se
// ve en el acto, sin tener que adivinar que combinaciones quedan vivas.
document.addEventListener('change', e => {
  if(e.target.classList.contains('fx')){ repuebla(); pinta(); }
});
el('limpiar').addEventListener('click', () => {
  document.querySelectorAll('.fx').forEach(s => s.value = '');
  repuebla(); pinta();
});
el('f_poly').addEventListener('change', e =>
  e.target.checked ? capaSelva.addTo(map) : map.removeLayer(capaSelva));
el('f_sub').addEventListener('change', e =>
  e.target.checked ? capaSub.addTo(map) : map.removeLayer(capaSub));
el('f_man').addEventListener('change', e =>
  e.target.checked ? capaManchas.addTo(map) : map.removeLayer(capaManchas));
el('f_15').addEventListener('change', e =>
  e.target.checked ? capa15.addTo(map) : map.removeLayer(capa15));

repuebla();
pinta();
</script>
</body>
</html>
"""


def escribe_html(ruta, tabla, selva4326, t15, j15, sub=None):
    """Mapa interactivo de una sola pieza: todos los candidatos, filtrables,
    con un modal por punto que dice por que paso o por que no."""
    t = tabla.copy()
    t["pasa"] = t["pasa"].astype(bool)
    t["transicion"] = t["transicion"].astype(bool)
    if "en_limite_dgot" in t.columns:
        t["en_limite_dgot"] = t["en_limite_dgot"].map(
            lambda v: None if pd.isna(v) else bool(v))
    # 'motivo' repite lo que ya dice el detalle de C1, y los detalles de los
    # criterios sin evaluar son la misma frase en miles de filas: se mandan por
    # indice a una tabla de textos y el html baja de 3,5 a ~1 MB.
    campos = [c for c in t.columns if c != "motivo"]
    t = t.where(pd.notna(t), None)
    textos, idx = [], {}
    for c in campos:
        if not c.endswith("_detalle"):
            continue
        vals = []
        for v in t[c]:
            s = "" if v is None else str(v)
            if s not in idx:
                idx[s] = len(textos)
                textos.append(s)
            vals.append(idx[s])
        t[c] = vals
    filas = t[campos].values.tolist()

    # El poligono se simplifica a ~1 km: es un fondo, no una medicion, y sin
    # esto el html pasa de los 3 MB.
    geo = selva4326.copy()
    geo["geometry"] = geo.geometry.simplify(0.01, preserve_topology=True)
    selva_gj = json.loads(geo[["geometry"]].to_json())

    # Manchas urbanas contiguas, si la cascada ya las vectorizo.
    man_gj = {"type": "FeatureCollection", "features": []}
    fman = os.path.join(DATA, "cascada", "manchas_urbanas.geojson")
    if os.path.exists(fman):
        with open(fman, encoding="utf-8") as fh:
            man_gj = json.load(fh)
        print(f"   manchas urbanas: {len(man_gj.get('features', []))}")

    sub_gj = {"type": "FeatureCollection", "features": []}
    if sub is not None and len(sub):
        s = sub.copy()
        s["geometry"] = s.geometry.simplify(0.01, preserve_topology=True)
        sub_gj = json.loads(s[["subregion", "geometry"]].to_json())

    g15 = j15.to_crs(4326)
    las15 = [[r["ciudad"], round(g.x, 5), round(g.y, 5)]
             for (_, r), g in zip(g15.iterrows(), g15.geometry)]

    mil = lambda n: f"{n:,}".replace(",", " ")          # noqa: E731
    sub = (f"{mil(int(t['pasa'].sum()))} de {mil(len(t))} ciudades, villas y "
           "pueblos del Perú caen dentro de la región natural Selva")
    html = (PLANTILLA
            .replace("__CRIT__", json.dumps(CRITERIOS, ensure_ascii=False))
            .replace("__TEXTOS__", json.dumps(textos, ensure_ascii=False))
            .replace("__CAMPOS__", json.dumps(campos, ensure_ascii=False))
            .replace("__FILAS__", json.dumps(filas, ensure_ascii=False))
            .replace("__SELVA__", json.dumps(selva_gj))
            .replace("__SUBREG__", json.dumps(sub_gj, ensure_ascii=False))
            .replace("__MANCHAS__", json.dumps(man_gj, ensure_ascii=False))
            .replace("__LAS15__", json.dumps(las15, ensure_ascii=False))
            .replace("__KMT__", f"{KM_TRANSICION:.0f}")
            .replace("__SUB__", sub)
            .replace("__FECHA__", dt.date.today().isoformat()))
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    sys.exit(main())
