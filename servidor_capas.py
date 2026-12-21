# -*- coding: utf-8 -*-
"""SERVIDOR DE CAPAS: visor interactivo de todo lo que calculo el articulo.

Sirve por HTTP los productos por ciudad y ano que ya estan en disco -SUHI,
UTFVI, LST diurna y nocturna, mascaras, color verdadero- y las estadisticas del
articulo, de modo que se puedan navegar y comparar desde cualquier maquina de la
red que vea el recurso. No recalcula nada que ya exista: RENDERIZA a peticion,
que es lo caro, y guarda el PNG en cache para la siguiente vez.

Por que asi y no teselas. Un servidor de teselas exige reproyectar y cortar
piramides para 30 ciudades x 41 anos x 20 capas, que son decenas de miles de
piramides. Un AOI entero cabe en un PNG de pocos cientos de kilobytes y Leaflet
lo dibuja como superposicion, que es lo que hace el visor del demo de URSA. A
esta escala -AOI de 1000 a 1600 km2 a 30 m- la superposicion es suficiente y el
coste de construirla es de segundos, no de horas.

Endpoints:
    GET  /                          el visor
    GET  /api/indice                ciudades, anos y capas disponibles
    GET  /api/ciudad/<c>            serie anual, descomposicion, drivers, flags
    GET  /api/zonas/<c>             zonas de vuelo restringido (DJI), GeoJSON
    GET  /api/cifras                cifras_manuscrito.json entero
    GET  /capa/<c>/<anio>/<capa>    PNG de la capa, con sus limites en cabecera
    GET  /capa/<c>/<anio>/<capa>/meta  limites y escala de color de la capa
    POST /api/calcular/<c>/<anio>   lanza el recalculo de una ciudad y ano
    GET  /api/tareas                estado de los recalculos lanzados

Uso:
    python servidor_capas.py                 # escucha en 0.0.0.0:8808
    python servidor_capas.py --puerto 9000 --host 127.0.0.1

Para que otra maquina de la red lo vea (ws1, por ejemplo) basta con que este
proceso corra en una maquina que tenga montado el recurso y que el cortafuegos
deje pasar el puerto; el visor es HTML y no necesita nada instalado al otro lado.
"""

from __future__ import annotations

import argparse
import csv
import functools
import io
import json
import os
import re
import subprocess
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np

import config

print = functools.partial(print, flush=True)

AQUI = os.path.dirname(os.path.abspath(__file__))
# La cache de PNG vivia junto a los datos, es decir DENTRO del recurso SMB, de
# modo que cada entrega de una capa ya renderizada volvia a cruzar la red: 3 s
# para 1,7 MB en bucle local. Es un derivado reconstruible, asi que su sitio es
# el disco local. Con --cache se puede devolver al recurso o llevar a otro lado.
CACHE = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"),
                     "visor_suhi_cache")

# Zonas de vuelo restringido (DJI Fly Safe) delimitadas por ciudad y guardadas
# como shapefile en la carpeta de metodologia. No son un producto del articulo
# ni se miden: sirven para planificar el vuelo del dron, de modo que entran en
# el visor como superposicion vectorial que se enciende y se apaga, y no como
# una capa mas del selector, que es donde van las cosas que el articulo mide.
ZONAS_DJI = os.environ.get("ZONAS_DJI") or os.path.join(
    os.path.dirname(os.path.dirname(AQUI)), "Metodologia", "Zona_restringida_dji")

# --- Que capas se ofrecen y como se pintan ---------------------------------
# (patron de fichero, etiqueta, tipo de escala). El tipo decide el color:
#   div   divergente centrada en 0 (anomalias)
#   seq   secuencial magma (temperaturas absolutas)
#   clase entero con paleta fija (UTFVI, etiquetas de cobertura)
#   mask  binaria
#   rgb   tres bandas en color verdadero
#   intra exceso sobre la mediana urbana, en clases fijas de grados (derivada)
CAPAS = [
    ("SUHI_anomalia_%d.tif", "SUHI, anomalia sobre el bosque", "div"),
    ("UTFVI_%d.tif", "UTFVI", "div"),
    ("LST_landsat_%d.tif", "LST Landsat, dia", "seq"),
    ("LST_p90_landsat_%d.tif", "LST Landsat, percentil 90", "seq"),
    ("LST_modis_daynight_%d.tif", "LST MODIS, dia y noche", "seq"),
    ("LST_ecostress_night_%d.tif", "LST ECOSTRESS, noche", "seq"),
    ("LST_aster_night_%d.tif", "LST ASTER, noche", "seq"),
    ("LST_viirs_daynight_%d.tif", "LST VIIRS, dia y noche", "seq"),
    ("RGB_landsat_%d.tif", "color verdadero Landsat", "rgb"),
    ("RGB_sentinel2_%d.tif", "color verdadero Sentinel-2", "rgb"),
    ("mb_label_%d.tif", "cobertura MapBiomas", "clase"),
    ("mask_urbano_t_mb_%d.tif", "urbano del ano", "mask"),
    ("mask_impermeable_mb_%d.tif", "impermeable del ano", "mask"),
    ("LST_count_%d.tif", "observaciones validas", "seq"),
]
# Capas que viven en la raiz de la ciudad, no en la carpeta del ano.
CAPAS_CIUDAD = [
    ("focos_persistentes.tif", "focos de calor persistentes 2013-2025",
     "focos"),
    ("mask_bosque_ref_anual_%d.tif", "bosque de referencia del ano", "mask"),
    ("dem.tif", "elevacion", "seq"),
]

# Exceso intraurbano: LST del pixel menos la MEDIANA DEL DOMINIO URBANO de esa
# ciudad y ese anio, en grados, cortado en clases FIJAS. Responde a una pregunta
# que la SUHI no puede: que parte del casco se calienta mas. Con la referencia
# forestal toda la ciudad esta 5-8 C por encima del bosque, de modo que el
# contraste ciudad-bosque agota el rango de color y la estructura interna, que
# son dos o tres grados, queda aplastada en una mancha uniforme.
#
# Es comparable entre ciudades PORQUE los cortes estan en grados y son fijos:
# "dos grados por encima de su propia mediana" significa lo mismo en Iquitos que
# en Oxapampa. Lo que NO es comparable es su cero, que es la mediana de cada
# ciudad; por eso sirve para el patron y no para el nivel, que se lee con la
# SUHI. Es el UTFVI con el cero reparado: aquel tiene el paso casi fijo (1,5 K)
# pero pone el cero en la media del AREA COMPLETA, que depende de cuanto bosque
# entre en el recuadro, y ademas lo deja en un cociente adimensional.
INTRA_CORTES = [0.0, 1.0, 2.0, 4.0]
INTRA_CLASES = [
    ("por debajo de su mediana", (69, 117, 180)),
    ("0 a +1 C", (255, 255, 191)),
    ("+1 a +2 C", (254, 178, 76)),
    ("+2 a +4 C", (227, 74, 51)),
    ("+4 C o mas", (127, 0, 0)),
]

# Focos persistentes (build_focos_persistentes.py): en que porcentaje de los
# anos utiles de 2013-2025 el pixel supera en 2 C a la mediana del nucleo.
FOCOS_CORTES = [25.0, 50.0, 75.0]
FOCOS_CLASES = [
    ("menos del 25 % de los anos", (69, 117, 180)),
    ("25 a 50 %", (255, 255, 191)),
    ("50 a 75 %", (254, 178, 76)),
    ("75 % o mas: foco persistente", (189, 0, 38)),
]

MB_COLORES = {
    3: (20, 110, 40), 4: (120, 150, 60), 6: (40, 160, 110), 9: (140, 200, 90),
    11: (120, 200, 200), 12: (200, 215, 120), 15: (235, 220, 120),
    21: (240, 180, 100), 23: (230, 220, 190), 24: (210, 60, 60),
    25: (200, 200, 200), 30: (120, 90, 160), 33: (40, 110, 220),
    35: (190, 160, 60), 40: (160, 210, 180), 51: (120, 200, 200),
    66: (170, 190, 110), 68: (190, 180, 160), 82: (120, 200, 200),
    92: (150, 150, 150),
}

_lock = threading.Lock()
TAREAS = {}

# Cada listado de directorio y cada CSV viaja por SMB, que es lo que hacia lento
# el cambio de ciudad: /api/ciudad tardaba segundos y no por el render. Se
# memorizan con caducidad corta, que basta para navegar y no congela el dato.
_memo = {}
_memo_lock = threading.Lock()


def memo(ttl):
    """Memoriza por argumentos durante ttl segundos."""
    import time

    def deco(fn):
        @functools.wraps(fn)
        def envoltorio(*a):
            clave = (fn.__name__,) + a
            ahora = time.time()
            with _memo_lock:
                hit = _memo.get(clave)
                if hit is not None and ahora - hit[0] < ttl:
                    return hit[1]
            val = fn(*a)
            with _memo_lock:
                _memo[clave] = (ahora, val)
            return val
        envoltorio.sin_memo = fn
        return envoltorio
    return deco


# --- utilidades -------------------------------------------------------------
def reintenta(fn, n=4):
    """El recurso SMB se cae; reintentar antes de dar nada por ausente."""
    import time
    for i in range(n):
        try:
            return fn()
        except OSError:
            if i == n - 1:
                raise
            time.sleep(1 + i)


@memo(600)
def ciudades() -> list:
    try:
        return sorted(config.ciudades_estudio(
            serie="resumen_anual_mapbiomas.csv", solo_amazonicas=True))
    except Exception:
        return sorted(
            d for d in os.listdir(config.OUTPUT_DIR)
            if os.path.isdir(os.path.join(config.OUTPUT_DIR, d))
            and not d.startswith((".", "_"))
            and d not in ("data", "informe", "demo_ursa",
                          "presentacion_resultados",
                          "revision_presentacion_original")
            and not d.startswith("figuras"))


@memo(120)
def anios(ciudad: str) -> list:
    d = os.path.join(config.OUTPUT_DIR, ciudad)
    if not os.path.isdir(d):
        return []
    return sorted(int(x) for x in os.listdir(d) if re.fullmatch(r"\d{4}", x))


def _sin_tildes(nombre: str) -> str:
    """Nombre de carpeta a identificador del visor: sin tildes y en minuscula."""
    import unicodedata
    s = unicodedata.normalize("NFKD", nombre)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower().replace(" ", "_")


def _carpeta_zonas(ciudad: str):
    """Empareja la ciudad con su carpeta de zonas por nombre NORMALIZADO.

    Las carpetas de zonas se nombraron a mano, con mayusculas y tildes
    (`Pucallpa` lleva la suya, `Puerto_Maldonado` la mayuscula), y los
    identificadores del visor salen de los directorios de datos, que no las
    llevan. Compararlas tal cual dejaria a Pucallpa sin zonas sin avisar.
    """
    if not os.path.isdir(ZONAS_DJI):
        return None
    try:
        hijos = reintenta(lambda: os.listdir(ZONAS_DJI))
    except OSError:
        return None
    for d in hijos or []:
        if d.startswith(("_", ".")):
            continue
        ruta = os.path.join(ZONAS_DJI, d)
        if _sin_tildes(d) == ciudad and os.path.isdir(ruta):
            return ruta
    return None


@memo(600)
def zonas_dji(ciudad: str) -> dict:
    """GeoJSON en WGS84 de las zonas de vuelo restringido de esa ciudad.

    Son pocos poligonos -siete por ciudad en las cinco delimitadas- y ya vienen
    en EPSG:4326, de modo que se sirven como vectores y los dibuja Leaflet:
    convertirlos a PNG como a las demas capas perderia el nombre y el nivel de
    cada zona, que es justo lo que hay que leer al planificar un vuelo.
    """
    carpeta = _carpeta_zonas(ciudad)
    vacio = {"type": "FeatureCollection", "features": []}
    if carpeta is None:
        return vacio
    shp = os.path.join(carpeta, "polygons", "polygons.shp")
    if not os.path.isfile(shp):
        return vacio
    try:
        import geopandas as gpd
        g = reintenta(lambda: gpd.read_file(shp))
        if g.crs is not None and g.crs.to_epsg() != 4326:
            g = g.to_crs(4326)
        return json.loads(g.to_json())
    except Exception:
        traceback.print_exc()
        return vacio


@memo(120)
def capas_de(ciudad: str, anio: int) -> list:
    out = []
    ydir = os.path.join(config.OUTPUT_DIR, ciudad, str(anio))
    cdir = os.path.join(config.OUTPUT_DIR, ciudad)
    for pat, etiq, tipo in CAPAS:
        f = pat % anio
        if os.path.exists(os.path.join(ydir, f)):
            out.append({"id": f[:-4], "fichero": f, "etiqueta": etiq,
                        "tipo": tipo, "donde": "anio"})
    for pat, etiq, tipo in CAPAS_CIUDAD:
        f = pat % anio if "%d" in pat else pat
        if os.path.exists(os.path.join(cdir, f)):
            out.append({"id": f[:-4], "fichero": f, "etiqueta": etiq,
                        "tipo": tipo, "donde": "ciudad"})
    if fuentes_intra(ciudad, anio)[0]:
        out.insert(1, {"id": "exceso_intraurbano_%d" % anio,
                       "fichero": "(derivada)",
                       "etiqueta": "exceso intraurbano, cortes fijos",
                       "tipo": "intra", "donde": "derivada"})
    return out


def fuentes_intra(ciudad: str, anio: int):
    """(LST, impermeable, anio de la mascara), o (None, None, None) si falta.

    MapBiomas C4 termina en 2025 y a alguna ciudad le falta un anio suelto. En
    esos casos se usa la mascara del anio ANTERIOR, y solo la de ese, para que
    la capa no desaparezca al recorrer los anios; la leyenda lo declara.
    """
    base = os.path.join(config.OUTPUT_DIR, ciudad)
    lst = os.path.join(base, str(anio), "LST_landsat_%d.tif" % anio)
    if not os.path.exists(lst):
        return None, None, None
    for a in (anio, anio - 1):
        urb = os.path.join(base, str(a), "mask_impermeable_mb_%d.tif" % a)
        if os.path.exists(urb):
            return lst, urb, a
    return None, None, None


def huella_dibujo(imp, urb_path: str, anio_urb: int):
    """Contorno continuo de la ciudad, SOLO para dibujar el exceso intraurbano.

    La mascara impermeable deja fuera patios, parques, solares y el borde fino
    del casco (MapBiomas los llama mosaico agropecuario), y pintada tal cual la
    ciudad salia agujereada. Aqui se une con el poligono urbano y con la clase
    24 sin limpiar que lo toca, se cierran huecos de hasta unos 300 m y se
    anaden 60 m de borde. El agua queda fuera. No interviene en ninguna cifra.
    """
    import rasterio
    from scipy import ndimage as ndi

    d = os.path.dirname(urb_path)

    def lee(nombre):
        p = os.path.join(d, nombre % anio_urb)
        if not os.path.exists(p):
            return None
        with rasterio.open(p) as ds:
            a = ds.read(1)
        return a if a.shape == imp.shape else None

    base = imp.copy()
    pol, lab = lee("mask_urbano_t_mb_%d.tif"), lee("mb_label_%d.tif")
    if pol is not None:
        base |= pol == 1
    if lab is not None:
        base |= ndi.binary_propagation(
            base, mask=base | (lab == config.MB_URBAN_CLASS),
            structure=np.ones((3, 3)))
    yy, xx = np.ogrid[-5:6, -5:6]
    r2 = yy ** 2 + xx ** 2
    m = ndi.binary_closing(np.pad(base, 8), r2 <= 26)
    m = ndi.binary_fill_holes(m)[8:-8, 8:-8]
    m = ndi.binary_dilation(m, (r2 <= 5)[3:8, 3:8])
    if lab is not None:
        m &= lab != 33
    return m | imp


def ruta_capa(ciudad: str, anio: int, capa: str):
    for base in (os.path.join(config.OUTPUT_DIR, ciudad, str(anio)),
                 os.path.join(config.OUTPUT_DIR, ciudad)):
        p = os.path.join(base, capa + ".tif")
        if os.path.exists(p):
            return p
    return None


def tipo_de(capa: str) -> str:
    if capa.startswith("exceso_intraurbano_"):
        return "intra"
    for pat, _, tipo in CAPAS + CAPAS_CIUDAD:
        if re.fullmatch(pat.replace("%d", r"\d{4}")[:-4], capa):
            return tipo
    return "seq"


UNIDADES = [
    (r"UTFVI_\d{4}", ""),
    (r"LST_count_\d{4}", "obs."),
    (r"dem", "m"),
    (r"mb_label_\d{4}", "clase"),
]


def unidad_de(capa: str) -> str:
    """Unidad de la capa, para rotular la leyenda. Casi todo es grados."""
    for pat, u in UNIDADES:
        if re.fullmatch(pat, capa):
            return u
    return "\u00b0C"


def rampa_de(mapa_color, n=11) -> list:
    """Paradas de color de la paleta, para dibujar la barra en el navegador."""
    return [[int(c * 255) for c in mapa_color(i / (n - 1.0))[:3]]
            for i in range(n)]


# --- renderizado ------------------------------------------------------------
def render(path: str, tipo: str, dst: str) -> dict:
    """GeoTIFF -> PNG RGBA en Web Mercator, con sus limites en lat/lon."""
    import rasterio
    from rasterio.warp import calculate_default_transform, reproject, Resampling
    from rasterio.warp import transform_bounds
    from matplotlib import cm
    from PIL import Image

    with rasterio.open(path) as src:
        dst_crs = "EPSG:3857"
        t, w, h = calculate_default_transform(
            src.crs, dst_crs, src.width, src.height, *src.bounds)
        # Techo de tamano: un AOI a 30 m cabe de sobra en 2000 px de lado.
        esc = min(1.0, 2000.0 / max(w, h))
        if esc < 1.0:
            t, w, h = calculate_default_transform(
                src.crs, dst_crs, src.width, src.height, *src.bounds,
                dst_width=int(w * esc), dst_height=int(h * esc))
        nb = min(src.count, 3)
        datos = np.zeros((nb, h, w), dtype="float32")
        for i in range(nb):
            reproject(source=rasterio.band(src, i + 1), destination=datos[i],
                      src_transform=src.transform, src_crs=src.crs,
                      dst_transform=t, dst_crs=dst_crs,
                      resampling=(Resampling.nearest if tipo in ("clase", "mask")
                                  else Resampling.bilinear),
                      src_nodata=src.nodata, dst_nodata=np.nan)
        bounds = transform_bounds(dst_crs, "EPSG:4326",
                                  t.c, t.f + t.e * h, t.c + t.a * w, t.f,
                                  densify_pts=21)
        nd = src.nodata

    a = datos[0]
    vacio = ~np.isfinite(a)
    if nd is not None:
        vacio |= np.isclose(a, nd)
    meta = {"tipo": tipo,
            "bounds": [[bounds[1], bounds[0]], [bounds[3], bounds[2]]]}

    if tipo == "rgb":
        rgb = np.zeros((a.shape[0], a.shape[1], 4), dtype=np.uint8)
        for i in range(min(3, datos.shape[0])):
            b = datos[i]
            lo, hi = np.nanpercentile(b[np.isfinite(b)], [2, 98]) \
                if np.isfinite(b).any() else (0, 1)
            rgb[:, :, i] = np.clip((b - lo) / max(hi - lo, 1e-6), 0, 1) * 255
        rgb[:, :, 3] = np.where(vacio, 0, 255)
        img = Image.fromarray(rgb, "RGBA")
    elif tipo == "clase":
        rgb = np.zeros((a.shape[0], a.shape[1], 4), dtype=np.uint8)
        for v, c in MB_COLORES.items():
            s = np.isclose(a, v)
            rgb[s, 0], rgb[s, 1], rgb[s, 2], rgb[s, 3] = c[0], c[1], c[2], 255
        rgb[vacio, 3] = 0
        img = Image.fromarray(rgb, "RGBA")
        meta["leyenda"] = [{"valor": v, "nombre": config.MB_NAMES.get(v, "?"),
                            "rgb": list(c)} for v, c in sorted(MB_COLORES.items())]
    elif tipo == "mask":
        rgb = np.zeros((a.shape[0], a.shape[1], 4), dtype=np.uint8)
        s = np.isfinite(a) & (a > 0)
        rgb[s] = (0, 150, 70, 220)
        img = Image.fromarray(rgb, "RGBA")
        meta["n_px"] = int(s.sum())
    else:
        fin = a[np.isfinite(a) & ~vacio]
        if fin.size == 0:
            lo, hi = 0.0, 1.0
        elif tipo == "div":
            m = float(np.nanpercentile(np.abs(fin), 98))
            lo, hi = -m, m
        else:
            lo, hi = [float(x) for x in np.nanpercentile(fin, [2, 98])]
        v = np.clip((a - lo) / max(hi - lo, 1e-6), 0, 1)
        mapa = cm.RdBu_r if tipo == "div" else cm.magma
        rgba = (mapa(np.nan_to_num(v)) * 255).astype(np.uint8)
        rgba[vacio, 3] = 0
        img = Image.fromarray(rgba, "RGBA")
        meta.update({"lo": round(lo, 3), "hi": round(hi, 3),
                     "paleta": "RdBu_r" if tipo == "div" else "magma",
                     "rampa": rampa_de(mapa)})
        if fin.size:
            meta["estadisticas"] = {
                "n": int(fin.size), "media": round(float(fin.mean()), 3),
                "mediana": round(float(np.median(fin)), 3),
                "p5": round(float(np.percentile(fin, 5)), 3),
                "p95": round(float(np.percentile(fin, 95)), 3)}

    os.makedirs(os.path.dirname(dst), exist_ok=True)
    img.save(dst, optimize=False, compress_level=6)
    with io.open(dst + ".json", "w", encoding="utf8") as fh:
        json.dump(meta, fh, ensure_ascii=False)
    return meta


_render_locks = {}


def _lock_de(dst: str) -> threading.Lock:
    with _lock:
        return _render_locks.setdefault(dst, threading.Lock())


def _en_cache(dst: str, src: str):
    try:
        if os.path.exists(dst) and os.path.exists(dst + ".json") and \
                os.path.getmtime(dst) >= os.path.getmtime(src):
            with io.open(dst + ".json", encoding="utf8") as fh:
                return json.load(fh)
    except (OSError, ValueError):
        return None
    return None


def render_intra(lst_path: str, urb_path: str, anio_urb: int,
                 dst: str) -> dict:
    """Exceso sobre la mediana urbana de la ciudad, en clases fijas de grados."""
    import rasterio
    from rasterio.warp import calculate_default_transform, reproject, Resampling
    from rasterio.warp import transform_bounds
    from PIL import Image

    with rasterio.open(lst_path) as src:
        lst = src.read(1).astype("float32")
        if src.nodata is not None:
            lst = np.where(np.isclose(lst, src.nodata), np.nan, lst)
        perfil = (src.crs, src.transform, src.width, src.height, src.bounds)
    with rasterio.open(urb_path) as su:
        urb = su.read(1, out_shape=(lst.shape[0], lst.shape[1]),
                      resampling=Resampling.nearest).astype("float32")
        if su.nodata is not None:
            urb = np.where(np.isclose(urb, su.nodata), 0, urb)

    dentro = np.isfinite(urb) & (urb > 0)
    valido = dentro & np.isfinite(lst)
    if not valido.any():
        raise ValueError("sin pixeles urbanos con LST valida")
    med = float(np.median(lst[valido]))
    # El cero, los porcentajes y las estadisticas salen SOLO del impermeable; el
    # dibujo cubre la huella completa para que la ciudad no salga agujereada.
    fin = (lst - med)[valido]
    pinta = huella_dibujo(dentro, urb_path, anio_urb) & np.isfinite(lst)
    exceso = np.where(pinta, lst - med, np.nan).astype("float32")

    crs, t0, w0, h0, bnds = perfil
    dst_crs = "EPSG:3857"
    t, w, h = calculate_default_transform(crs, dst_crs, w0, h0, *bnds)
    esc = min(1.0, 2000.0 / max(w, h))
    if esc < 1.0:
        t, w, h = calculate_default_transform(
            crs, dst_crs, w0, h0, *bnds,
            dst_width=int(w * esc), dst_height=int(h * esc))
    fuera = np.zeros((h, w), dtype="float32")
    reproject(source=exceso, destination=fuera, src_transform=t0, src_crs=crs,
              dst_transform=t, dst_crs=dst_crs,
              resampling=Resampling.nearest,
              src_nodata=np.nan, dst_nodata=np.nan)
    bounds = transform_bounds(dst_crs, "EPSG:4326",
                              t.c, t.f + t.e * h, t.c + t.a * w, t.f,
                              densify_pts=21)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    idx = np.digitize(fuera, INTRA_CORTES, right=False)  # 0..len(cortes)
    for k, (_, color) in enumerate(INTRA_CLASES):
        sel = np.isfinite(fuera) & (idx == k)
        rgba[sel, 0], rgba[sel, 1] = color[0], color[1]
        rgba[sel, 2], rgba[sel, 3] = color[2], 235

    clase = np.digitize(fin, INTRA_CORTES, right=False)
    leyenda = []
    for k, (nombre, color) in enumerate(INTRA_CLASES):
        leyenda.append({"valor": k, "rgb": list(color),
                        "nombre": "%s  (%.1f %%)" % (nombre, 100.0 * float((clase == k).mean()))})
    meta = {"tipo": "intra", "unidad": "\u00b0C",
            "bounds": [[bounds[1], bounds[0]], [bounds[3], bounds[2]]],
            "mediana_urbana_C": round(med, 3),
            "anio_mascara": anio_urb,
            "leyenda": leyenda,
            "estadisticas": {
                "n": int(fin.size), "media": round(float(fin.mean()), 3),
                "mediana": round(float(np.median(fin)), 3),
                "p5": round(float(np.percentile(fin, 5)), 3),
                "p95": round(float(np.percentile(fin, 95)), 3)}}

    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(dst, optimize=False, compress_level=6)
    with io.open(dst + ".json", "w", encoding="utf8") as fh:
        json.dump(meta, fh, ensure_ascii=False)
    return meta


def render_focos(src_path: str, ciudad: str, dst: str) -> dict:
    """Frecuencia del exceso >= 2 C; el nucleo opaco y el resto mas tenue."""
    import rasterio
    from rasterio.warp import calculate_default_transform, reproject, Resampling
    from rasterio.warp import transform_bounds
    from PIL import Image

    with rasterio.open(src_path) as ds:
        frec, nuc = ds.read(1), ds.read(2) == 1
        crs, t0, bnds = ds.crs, ds.transform, ds.bounds
    with io.open(src_path[:-4] + ".json", encoding="utf8") as fh:
        info = json.load(fh)
    ult = max(info["anios"])
    urb_path = os.path.join(config.OUTPUT_DIR, ciudad, str(ult),
                            "mask_impermeable_mb_%d.tif" % ult)
    with rasterio.open(urb_path) as ds:
        imp = ds.read(1) == 1
    pinta = (huella_dibujo(imp, urb_path, ult) | nuc) & (frec >= 0)

    # Un codigo entero por clase: 1..4 en el nucleo, 11..14 fuera de el.
    clase = np.digitize(frec, FOCOS_CORTES) + 1
    cod = np.where(pinta, clase + np.where(nuc, 0, 10), 0).astype("uint8")
    t, w, h = calculate_default_transform(crs, "EPSG:3857", cod.shape[1],
                                          cod.shape[0], *bnds)
    esc = min(1.0, 2000.0 / max(w, h))
    if esc < 1.0:
        t, w, h = calculate_default_transform(
            crs, "EPSG:3857", cod.shape[1], cod.shape[0], *bnds,
            dst_width=int(w * esc), dst_height=int(h * esc))
    fuera = np.zeros((h, w), dtype="uint8")
    reproject(source=cod, destination=fuera, src_transform=t0, src_crs=crs,
              dst_transform=t, dst_crs="EPSG:3857",
              resampling=Resampling.nearest)
    b = transform_bounds("EPSG:3857", "EPSG:4326", t.c, t.f + t.e * h,
                         t.c + t.a * w, t.f, densify_pts=21)
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    leyenda = []
    for k, (nombre, color) in enumerate(FOCOS_CLASES, 1):
        rgba[fuera == k] = color + (240,)
        rgba[fuera == k + 10] = color + (130,)
        leyenda.append({"valor": k, "rgb": list(color), "nombre": "%s  (%.1f %%)"
                        % (nombre, 100.0 * float((clase[nuc] == k).mean()))})
    meta = {"tipo": "focos", "unidad": "%",
            "bounds": [[b[1], b[0]], [b[3], b[2]]], "leyenda": leyenda,
            "anio_ini": min(info["anios"]), "anio_fin": ult,
            "n_anios": len(info["anios"]), "n_nucleo": int(nuc.sum())}
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(dst, optimize=False, compress_level=6)
    with io.open(dst + ".json", "w", encoding="utf8") as fh:
        json.dump(meta, fh, ensure_ascii=False)
    return meta


def capa_png(ciudad: str, anio: int, capa: str):
    """PNG de la capa, de cache si ya se construyo.

    El visor pide /meta y el PNG casi a la vez, y antes eso disparaba DOS
    renders del mismo fichero: el segundo llegaba mientras el primero aun
    escribia. Con un cerrojo por fichero, el segundo espera y lee la cache.
    """
    if capa.startswith("exceso_intraurbano_"):
        lst_p, urb_p, a_urb = fuentes_intra(ciudad, anio)
        if lst_p is None:
            return None, None
        # "_huella": los PNG de antes, recortados al impermeable, no se reusan.
        dst = os.path.join(CACHE, ciudad, str(anio), capa + "_huella.png")
        meta = _en_cache(dst, lst_p)
        if meta is None:
            with _lock_de(dst):
                meta = _en_cache(dst, lst_p)
                if meta is None:
                    meta = reintenta(lambda: render_intra(
                        lst_p, urb_p, a_urb, dst))
        return dst, meta
    src = ruta_capa(ciudad, anio, capa)
    if src is None:
        return None, None
    dst = os.path.join(CACHE, ciudad, str(anio), capa + ".png")
    meta = _en_cache(dst, src)
    if meta is not None:
        meta.setdefault("unidad", unidad_de(capa))
        return dst, meta
    with _lock_de(dst):
        meta = _en_cache(dst, src)
        if meta is None:
            if tipo_de(capa) == "focos":
                meta = reintenta(lambda: render_focos(src, ciudad, dst))
            else:
                meta = reintenta(lambda: render(src, tipo_de(capa), dst))
    meta.setdefault("unidad", unidad_de(capa))
    return dst, meta


def precalienta(ciudad: str, anio: int) -> int:
    """Renderiza en segundo plano las demas capas de la ciudad y el ano.

    Asi cambiar de capa es instantaneo en vez de costar un render. Se limita la
    concurrencia porque el cuello de botella es el recurso SMB, no la CPU.
    """
    pendientes = [c["id"] for c in capas_de(ciudad, anio)]
    sem = threading.Semaphore(3)

    def uno(k):
        with sem:
            try:
                capa_png(ciudad, anio, k)
            except Exception:
                pass

    for k in pendientes:
        threading.Thread(target=uno, args=(k,), daemon=True).start()
    return len(pendientes)


# --- datos tabulares --------------------------------------------------------
def lee_csv(path: str) -> list:
    if not os.path.exists(path):
        return []
    with io.open(path, encoding="utf8", newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh)]


_cifras = {"mtime": None, "nivel": {}}


def nivel_tabla3() -> dict:
    """Filas por ciudad de la Tabla 3, tal como las dejo cifras_manuscrito.

    No recalculamos la brecha ni el UTFVI: los leemos del mismo fichero que
    alimenta el articulo, para que el visor no pueda discrepar de el.
    """
    p = os.path.join(config.OUTPUT_DIR, "cifras_manuscrito.json")
    try:
        mt = os.path.getmtime(p)
    except OSError:
        return _cifras["nivel"]
    if _cifras["mtime"] != mt:
        try:
            with io.open(p, encoding="utf8") as fh:
                j = json.load(fh)
        except (OSError, ValueError):
            return _cifras["nivel"]
        _cifras["nivel"] = dict(
            (r["ciudad"], r) for r in (j.get("nivel") or []) if r.get("ciudad"))
        _cifras["mtime"] = mt
    return _cifras["nivel"]


@memo(120)
def datos_ciudad(c: str) -> dict:
    d = os.path.join(config.OUTPUT_DIR, c)
    return {
        "ciudad": c,
        "serie": lee_csv(os.path.join(d, "resumen_anual_mapbiomas.csv")),
        "descomposicion": lee_csv(os.path.join(d, "descomposicion_suhi.csv")),
        "drivers": lee_csv(os.path.join(d, "drivers_cobertura.csv")),
        "anios_con_capas": anios(c),
        "tabla3": nivel_tabla3().get(c) or {},
    }


@memo(120)
def indice() -> dict:
    cs = ciudades()
    out = {"ciudades": [], "flags_utiles": list(
        getattr(config, "FLAGS_UTILES", []) or [])}
    for c in cs:
        ys = anios(c)
        out["ciudades"].append({"ciudad": c, "anios": ys,
                                "n_anios": len(ys)})
    out["capas_posibles"] = [{"etiqueta": e, "tipo": t}
                             for _, e, t in CAPAS + CAPAS_CIUDAD]
    return out


# --- recalculo bajo demanda -------------------------------------------------
def lanza_calculo(ciudad: str, anio: int) -> str:
    """Relanza la cadena de GEE para una ciudad y un ano, en segundo plano."""
    clave = "%s/%d" % (ciudad, anio)
    with _lock:
        if TAREAS.get(clave, {}).get("estado") == "corriendo":
            return clave
        TAREAS[clave] = {"estado": "corriendo", "salida": ""}

    def _corre():
        cmd = [os.environ.get("PYTHON", "python"), "build_mapbiomas_series.py",
               "--ciudades", ciudad, "--y0", str(anio), "--y1", str(anio)]
        try:
            p = subprocess.run(cmd, cwd=AQUI, capture_output=True, text=True,
                               timeout=3600)
            with _lock:
                TAREAS[clave] = {
                    "estado": "hecho" if p.returncode == 0 else "fallo",
                    "rc": p.returncode,
                    "salida": (p.stdout or "")[-4000:] + (p.stderr or "")[-2000:]}
        except Exception as e:
            with _lock:
                TAREAS[clave] = {"estado": "fallo", "salida": str(e)}

    threading.Thread(target=_corre, daemon=True).start()
    return clave


# --- HTTP -------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    server_version = "VisorSUHI/1.0"

    def log_message(self, fmt, *a):
        print("  %s %s" % (self.address_string(), fmt % a))

    def _json(self, obj, codigo=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(b)

    def _bin(self, path, mime):
        with open(path, "rb") as fh:
            b = fh.read()
        etag = '"%x-%x"' % (int(os.path.getmtime(path)), len(b))
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(b)))
        # El PNG es inmutable mientras no cambie el .tif de origen, y el ETag
        # cubre ese caso. Sin esto, volver a una capa ya vista la bajaba entera.
        self.send_header("Cache-Control", "public, max-age=86400")
        self.send_header("ETag", etag)
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        m = re.fullmatch(r"/api/calcular/([a-z_]+)/(\d{4})", self.path)
        if not m:
            return self._json({"error": "ruta desconocida"}, 404)
        self._json({"tarea": lanza_calculo(m.group(1), int(m.group(2)))})

    def do_GET(self):
        try:
            self._get()
        except Exception as e:
            traceback.print_exc()
            self._json({"error": str(e)}, 500)

    def _get(self):
        p = self.path.split("?")[0]
        if p in ("/", "/index.html"):
            b = VISOR.encode("utf8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            return self.wfile.write(b)
        if p == "/api/indice":
            return self._json(indice())
        if p == "/api/tareas":
            with _lock:
                return self._json(TAREAS)
        if p == "/api/cifras":
            f = os.path.join(config.OUTPUT_DIR, "cifras_manuscrito.json")
            if not os.path.exists(f):
                return self._json({"error": "sin cifras"}, 404)
            with io.open(f, encoding="utf8") as fh:
                return self._json(json.load(fh))
        m = re.fullmatch(r"/api/ciudad/([a-z_]+)", p)
        if m:
            return self._json(datos_ciudad(m.group(1)))
        m = re.fullmatch(r"/api/precalienta/([a-z_]+)/(\d{4})", p)
        if m:
            n = precalienta(m.group(1), int(m.group(2)))
            return self._json({"capas": n})
        m = re.fullmatch(r"/api/zonas/([a-z_]+)", p)
        if m:
            return self._json(zonas_dji(m.group(1)))
        m = re.fullmatch(r"/api/capas/([a-z_]+)/(\d{4})", p)
        if m:
            return self._json(capas_de(m.group(1), int(m.group(2))))
        m = re.fullmatch(r"/capa/([a-z_]+)/(\d{4})/([A-Za-z0-9_]+)(/meta)?", p)
        if m:
            png, meta = capa_png(m.group(1), int(m.group(2)), m.group(3))
            if png is None:
                return self._json({"error": "capa no encontrada"}, 404)
            if m.group(4):
                return self._json(meta)
            return self._bin(png, "image/png")
        self._json({"error": "ruta desconocida", "ruta": p}, 404)


VISOR = u"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Islas de calor amazonicas - visor</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
 html,body{margin:0;height:100%;font:14px/1.45 system-ui,sans-serif;color:#191919}
 #app{display:flex;height:100%}
 #panel{width:340px;flex:0 0 340px;overflow:auto;padding:14px 16px;
        border-right:1px solid #dcdcdc;background:#fafafa}
 #mapa{flex:1}
 h1{font-size:16px;margin:0 0 10px}
 h2{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:#666;
    margin:16px 0 6px;font-weight:600}
 select,input[type=range]{width:100%}
 label{display:block;margin:4px 0}
 .nota{font-size:12px;color:#555}
 .num{font-variant-numeric:tabular-nums}
 table{border-collapse:collapse;width:100%;font-size:12.5px}
 td,th{padding:2px 4px;border-bottom:1px solid #e8e8e8;text-align:right}
 th:first-child,td:first-child{text-align:left}
 button{font:inherit;padding:4px 10px;cursor:pointer}
 #serie{width:100%;height:120px;background:#fff;border:1px solid #e0e0e0}
 .leg i{display:inline-block;width:14px;height:10px;margin-right:6px;
        border:1px solid rgba(0,0,0,.2)}
 .rampa{height:12px;border:1px solid #ccc;border-radius:2px;margin:4px 0 2px}
 .rampalab{display:flex;justify-content:space-between;font-size:11px;color:#555}
 .leyclases{max-height:150px;overflow:auto;font-size:11.5px}
 #cargando{position:absolute;z-index:1000;right:12px;top:12px;background:#fff;
   border:1px solid #ccc;border-radius:3px;padding:3px 9px;font-size:12px;
   box-shadow:0 1px 4px rgba(0,0,0,.2);display:none}
 #mapa{position:relative}
 .fila{display:flex;gap:6px;align-items:center;margin-top:6px}
 .fila button{flex:1}
 .fila select{flex:4;width:auto}
</style></head><body>
<div id="app"><div id="panel">
<h1>Islas de calor amazonicas</h1>
<div id="arranque" class="nota">cargando los datos del recurso de red, esto tarda unos segundos la primera vez...</div>
<h2>Ciudad</h2><select id="ciudad"></select>
<h2>Ano</h2><div class="fila"><button id="antes" title="ano anterior">&lsaquo;</button>
<select id="anio"></select><button id="despues" title="ano siguiente">&rsaquo;</button></div>
<h2>Capa</h2><select id="capa"></select>
<label>opacidad <input type="range" id="op" min="0" max="100" value="85"></label>
<div class="fila"><button id="encuadrar">encuadrar la ciudad</button></div>
<h2>Zonas de vuelo</h2><div id="zonasnota" class="nota"></div>
<h2>Esta capa</h2><div id="meta" class="nota"></div>
<div class="leg" id="leyenda"></div>
<h2>Serie anual de la ciudad</h2>
<svg id="serie" viewBox="0 0 320 120" preserveAspectRatio="none"></svg>
<div id="serieinfo" class="nota"></div>
<h2>Heterogeneidad intraurbana</h2><table id="intra"></table>
<div id="intranota" class="nota"></div>
<h2>Resumen</h2><table id="tabla"></table>
</div><div id="mapa"><div id="cargando">cargando capa...</div></div></div>
<script>
const mapa = L.map('mapa').setView([-6.5,-75.5], 6);
const BASES = {
 "satelite": L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:19,attribution:'Esri'}),
 // Calles con nombres de ciudades, pueblos y vias. El satelite no rotula nada,
 // de modo que para situarse hacia falta salir del visor. Este fondo y la
 // superposicion de rotulos resuelven lo mismo por dos caminos: el fondo
 // cuando importa la trama urbana, los rotulos cuando importa la imagen y solo
 // hace falta saber como se llama lo que se esta viendo.
 "calles": L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'OpenStreetMap'}),
 "claro": L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',{maxZoom:19,subdomains:'abcd',attribution:'OpenStreetMap, CARTO'}),
 "sin fondo": L.tileLayer('')
};
BASES["satelite"].addTo(mapa);

// Dos planos propios POR ENCIMA de la capa raster: la capa del articulo es un
// imageOverlay y vive en overlayPane (z 400), de modo que unos rotulos o unos
// poligonos en el plano por defecto quedarian tapados por ella en cuanto se
// subiera la opacidad, que es casi siempre.
mapa.createPane('rotulos');
mapa.getPane('rotulos').style.zIndex = 450;
mapa.getPane('rotulos').style.pointerEvents = 'none';
mapa.createPane('zonas');
mapa.getPane('zonas').style.zIndex = 460;

const ROTULOS = L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager_only_labels/{z}/{x}/{y}{r}.png',
 {maxZoom:19,subdomains:'abcd',attribution:'OpenStreetMap, CARTO',pane:'rotulos'});

const ZONAS = L.geoJSON(null, {
 pane:'zonas',
 style: f => {
   const c = (f.properties||{}).color || '#EE8815';
   return {color:c, weight:1.6, opacity:.95, fillColor:c, fillOpacity:.15};
 },
 onEachFeature: (f,l) => {
   const p = f.properties||{};
   const niv = (p.level===null||p.level===undefined) ? '?' : p.level;
   l.bindTooltip((p.name||'zona sin nombre')+' &middot; nivel '+niv,{sticky:true});
 }
});
ZONAS.addTo(mapa);

L.control.layers(BASES,
 {"nombres de lugares": ROTULOS, "zonas restringidas (DJI)": ZONAS},
 {collapsed:false}).addTo(mapa);

let IDX=null, CIUD=null, capa=null;
// Encuadre: 'ajustar' solo la primera vez, 'centrar' al cambiar de ciudad
// (conserva el zoom y lleva la vista al sitio), 'nada' al cambiar de ano o de
// capa, que es lo que antes reencuadraba el mapa en cada clic.
let modo='ajustar', ultimoBounds=null, peticion=0;
// Capa que el usuario QUIERE ver, sin el ano: los identificadores lo llevan
// dentro (UTFVI_2024), y compararlos enteros devolvia a la SUHI en cada cambio.
// Se conserva aunque un ano no la tenga, para recuperarla en el siguiente.
let querida='SUHI_anomalia', lista=0;
const sinAnio = id => id.replace(/_[0-9]{4}$/,'');
const $ = id => document.getElementById(id);

async function arranca(){
  $('cargando').textContent = 'cargando los datos...';
  $('cargando').style.display = 'block';
  try {
    IDX = await (await fetch('/api/indice')).json();
  } catch(e){
    $('arranque').textContent = 'no se pudo leer el indice: ' + e;
    $('cargando').style.display = 'none';
    return;
  }
  IDX.ciudades.forEach(c => {
    const o=document.createElement('option');
    o.value=c.ciudad; o.textContent=c.ciudad.replace(/_/g,' ')+' ('+c.n_anios+')';
    $('ciudad').appendChild(o);
  });
  $('ciudad').addEventListener('change', ()=>{ modo='centrar'; cargaCiudad(); });
  $('anio').addEventListener('change', ()=>{ modo='nada'; cargaCapas(); });
  $('capa').addEventListener('change', ()=>{
    modo='nada'; querida=sinAnio($('capa').value); pinta(); });
  const salta = d => {
    const s=$('anio'), i=s.selectedIndex+d;
    if(i<0 || i>=s.options.length) return;
    s.selectedIndex=i; modo='nada'; cargaCapas();
  };
  $('antes').addEventListener('click', ()=>salta(-1));
  $('despues').addEventListener('click', ()=>salta(1));
  $('encuadrar').addEventListener('click', ()=>{
    if(ultimoBounds) mapa.fitBounds(ultimoBounds);
  });
  $('op').addEventListener('input', ()=>{ if(capa) capa.setOpacity($('op').value/100); });
  await cargaCiudad();
  $('arranque').remove();
}

async function cargaCiudad(){
  const c = $('ciudad').value;
  $('cargando').textContent='cargando la ciudad...';
  $('cargando').style.display='block';
  CIUD = await (await fetch('/api/ciudad/'+c)).json();
  $('anio').innerHTML = CIUD.anios_con_capas.map(y=>'<option>'+y+'</option>').join('');
  if (CIUD.anios_con_capas.length)
    $('anio').value = CIUD.anios_con_capas[CIUD.anios_con_capas.length-1];
  dibujaSerie(); dibujaIntra(); resumen(); cargaZonas();
  await cargaCapas();
}

async function cargaZonas(){
  // Fuego y olvido, no bloquea el render de la capa: si esta ciudad no tiene
  // zonas -solo cinco estan delimitadas- se dice y ya esta.
  const c = $('ciudad').value;
  ZONAS.clearLayers();
  $('zonasnota').textContent = 'cargando zonas...';
  let gj;
  try { gj = await (await fetch('/api/zonas/'+c)).json(); }
  catch(e){ $('zonasnota').textContent = 'no se pudieron leer las zonas'; return; }
  if (c !== $('ciudad').value) return;   // el usuario ya cambio de ciudad
  const n = (gj.features||[]).length;
  if (!n){
    $('zonasnota').textContent = 'esta ciudad no tiene zonas de vuelo delimitadas';
    return;
  }
  ZONAS.addData(gj);
  const niv = {};
  gj.features.forEach(f => {
    const v = (f.properties||{}).level;
    const k = (v===null||v===undefined) ? '?' : v;
    niv[k] = (niv[k]||0) + 1;
  });
  $('zonasnota').innerHTML = '<span class="num">'+n+'</span> poligonos de vuelo '
   +'restringido ('+Object.keys(niv).sort().map(k=>niv[k]+' de nivel '+k).join(', ')
   +'). El nombre y el color son los de la fuente; pasa el raton por encima para '
   +'leerlos. No es un producto del articulo ni entra en ninguna cifra: esta aqui '
   +'para planificar el vuelo del dron sobre la ciudad.';
}

async function cargaCapas(){
  const c=$('ciudad').value, y=$('anio').value, mia=++lista;
  ++peticion;                        // anula el dibujo del ano que se deja
  $('cargando').textContent='cargando '+y+'...';
  $('cargando').style.display='block';
  let cs;
  try { cs = await (await fetch('/api/capas/'+c+'/'+y)).json(); }
  catch(e){
    if(mia===lista) $('cargando').textContent='no se pudo leer '+y;
    return;
  }
  if(mia!==lista) return;            // el usuario ya paso a otro ano
  $('capa').innerHTML = cs.map(x=>'<option value="'+x.id+'">'+x.etiqueta+'</option>').join('');
  const hay = cs.find(x=>sinAnio(x.id)===querida);
  if (!hay){
    // No se cambia de capa por el usuario: se dice que este ano no la tiene.
    $('capa').insertAdjacentHTML('afterbegin',
      '<option value="" disabled selected>(sin dato en '+y+')</option>');
    if(capa){ mapa.removeLayer(capa); capa=null; }
    $('leyenda').innerHTML='';
    $('meta').textContent='la capa elegida no existe para '+y
      +'; se recupera sola en el proximo ano que la tenga';
    $('cargando').style.display='none';
    return;
  }
  $('capa').value = hay.id;
  await pinta();
}

async function pinta(){
  const c=$('ciudad').value, y=$('anio').value, k=$('capa').value;
  if(!k) return;
  const mio = ++peticion;            // descarta respuestas fuera de orden
  $('cargando').textContent='cargando capa...';
  $('cargando').style.display='block';
  let meta;
  try {
    meta = await (await fetch('/capa/'+c+'/'+y+'/'+k+'/meta')).json();
  } catch(e){
    if(mio===peticion) $('cargando').style.display='none';
    return;
  }
  if(mio!==peticion) return;         // el usuario ya pidio otra cosa
  ultimoBounds = meta.bounds;

  // La capa nueva se anade y solo se retira la vieja cuando la imagen ya esta
  // dibujada: antes se quitaba primero y el mapa parpadeaba en blanco durante
  // todo el render, que es lo que se percibia como lentitud.
  const vieja = capa;
  const nueva = L.imageOverlay('/capa/'+c+'/'+y+'/'+k+'?v=2', meta.bounds,
                               {opacity:$('op').value/100});
  const quitaVieja = ()=>{
    if(vieja && mapa.hasLayer(vieja)) mapa.removeLayer(vieja);
    // Si mientras cargaba se paso a un ano sin esta capa, no debe quedarse.
    if(capa!==nueva && mapa.hasLayer(nueva)) mapa.removeLayer(nueva);
    if(mio===peticion) $('cargando').style.display='none';
  };
  nueva.on('load', quitaVieja);
  nueva.on('error', ()=>{ mapa.removeLayer(nueva); quitaVieja(); });
  nueva.addTo(mapa);
  capa = nueva;

  if(modo==='ajustar') mapa.fitBounds(meta.bounds);
  else if(modo==='centrar')
    mapa.setView(L.latLngBounds(meta.bounds).getCenter(), mapa.getZoom());
  modo='nada';

  let t='';
  if (meta.estadisticas){
    const e=meta.estadisticas;
    t = '<span class="num">mediana '+e.mediana+' &middot; media '+e.media
      + ' &middot; p5 '+e.p5+' &middot; p95 '+e.p95+' &middot; n '
      + e.n.toLocaleString('es')+'</span>';
  } else if (meta.n_px !== undefined){
    t = '<span class="num">'+meta.n_px.toLocaleString('es')+' pixeles ('
      + (meta.n_px*0.0009).toFixed(1)+' km&sup2;)</span>';
  }
  $('meta').innerHTML = t;
  pintaLeyenda(meta, $('capa').selectedOptions[0].textContent);

  // Deja renderizadas las demas capas de este ano, para que cambiar de capa
  // no cueste un render. Es fuego y olvido: si falla, no pasa nada.
  fetch('/api/precalienta/'+c+'/'+y).catch(()=>{});
  // Y esta misma capa en los anos vecinos, para recorrer la serie sin esperas.
  if(/_[0-9]{4}$/.test(k)) [+y-1, +y+1].forEach(v => {
    if(CIUD.anios_con_capas.includes(v))
      fetch('/capa/'+c+'/'+v+'/'+sinAnio(k)+'_'+v+'/meta').catch(()=>{});
  });
}

function pintaLeyenda(meta, etiqueta){
  const u = meta.unidad ? ' ' + meta.unidad : '';
  const n = v => (v===undefined||v===null) ? '' : (+v).toFixed(2);
  if (meta.tipo==='focos'){
    $('leyenda').innerHTML = '<div class="leyclases">' + meta.leyenda.map(x =>
      '<div><i style="background:rgb('+x.rgb.join(',')+')"></i>'+x.nombre+'</div>'
    ).join('') + '</div>'
     +'<div class="nota">En que parte de los <span class="num">'+meta.n_anios
     +'</span> anos utiles de '+meta.anio_ini+'-'+meta.anio_fin+' cada pixel '
     +'supera en 2 &deg;C o mas a la mediana del nucleo urbano. Es <b>un solo mapa '
     +'para todo el periodo</b>: no cambia con el ano elegido. El nucleo es el suelo '
     +'impermeable todos esos anos y fija el cero, de modo que el crecimiento de '
     +'la ciudad no lo mueve. Los porcentajes son solo del nucleo. En tono mas '
     +'tenue, el resto de la huella: ahi cuentan tambien los anos anteriores a '
     +'construirse.</div>';
    return;
  }
  if (meta.leyenda && meta.tipo!=='intra'){              // cobertura: clases con nombre
    $('leyenda').innerHTML = '<div class="leyclases">' + meta.leyenda.map(x =>
      '<div><i style="background:rgb('+x.rgb.join(',')+')"></i>'+x.nombre+'</div>'
    ).join('') + '</div>';
    return;
  }
  if (meta.tipo==='intra'){
    $('leyenda').innerHTML = '<div class="leyclases">' + meta.leyenda.map(x =>
      '<div><i style="background:rgb('+x.rgb.join(',')+')"></i>'+x.nombre+'</div>'
    ).join('') + '</div>'
     +'<div class="nota">Exceso sobre la mediana urbana de esta ciudad y ano, '
     +'que es <span class="num">'+(meta.mediana_urbana_C)+' &deg;C</span>. Los '
     +'cortes son fijos en grados, de modo que una clase significa lo mismo en '
     +'todas las ciudades; lo que cambia entre ellas es el cero, la mediana de '
     +'cada una. Sirve para el PATRON interno, no para el nivel: el nivel se lee '
     +'con la SUHI. Se pinta la huella urbana completa, con patios, parques y '
     +'borde; la mediana y los porcentajes salen solo del suelo impermeable.'
     +(meta.anio_mascara!=$('anio').value ? ' <b>No hay cobertura MapBiomas de '
       +'este ano: se usa la de '+meta.anio_mascara+'.</b>' : '')+'</div>';
    return;
  }
  if (meta.tipo==='mask'){
    $('leyenda').innerHTML =
      '<div><i style="background:rgb(0,150,70)"></i>'+etiqueta+'</div>'
     +'<div class="nota">el resto del dominio queda transparente</div>';
    return;
  }
  if (meta.tipo==='rgb'){
    $('leyenda').innerHTML = '<div class="nota">color verdadero, realce por '
      + 'percentiles 2 y 98 de cada banda; no es una escala de medida</div>';
    return;
  }
  if (meta.rampa && meta.lo!==undefined){
    const paradas = meta.rampa.map((c,i) =>
      'rgb('+c.join(',')+') '+(100*i/(meta.rampa.length-1)).toFixed(1)+'%'
    ).join(',');
    const medio = (meta.lo+meta.hi)/2;
    $('leyenda').innerHTML =
      '<div class="rampa" style="background:linear-gradient(to right,'+paradas+')"></div>'
     +'<div class="rampalab"><span class="num">'+n(meta.lo)+'</span>'
     +'<span class="num">'+n(medio)+'</span>'
     +'<span class="num">'+n(meta.hi)+u+'</span></div>'
     +'<div class="nota">'+(meta.tipo==='div'
        ? 'escala divergente, simetrica sobre el percentil 98 de |valor|; el '
          + 'centro es cero'
        : 'escala secuencial recortada a los percentiles 2 y 98')
     +'. Se recalcula por capa, de modo que no es comparable entre ciudades '
     +'sin leer sus extremos.</div>';
    return;
  }
  $('leyenda').innerHTML='';
}

function col(fila, nombres){
  for (const n of nombres) if (fila[n]!==undefined && fila[n]!=='') return fila[n];
  return null;
}

function dibujaSerie(){
  // Los anos que NO pasan el control de calidad se dibujan en gris y NO se
  // unen con la linea: el articulo solo usa los de FLAGS_UTILES, y pintarlos
  // todos iguales daria una serie mas larga de la que existe.
  const utiles = new Set(IDX.flags_utiles||[]);
  const s=(CIUD.serie||[]).map(r=>({
    a:+col(r,['anio','year','ano']),
    v:parseFloat(col(r,['SUHI_A_expansion_C','SUHI_C','suhi_C','SUHI'])||NaN),
    ok: utiles.size ? utiles.has(col(r,['flag_calidad'])) : true
  })).filter(d=>isFinite(d.a)&&isFinite(d.v));
  const svg=$('serie');
  if(!s.length){ svg.innerHTML=''; $('serieinfo').textContent='sin serie'; return; }
  const val=s.filter(d=>d.ok);
  const xs=s.map(d=>d.a), ys=s.map(d=>d.v);
  const x0=Math.min(...xs), x1=Math.max(...xs);
  const y0=Math.min(...ys), y1=Math.max(...ys);
  const X=a=>8+(a-x0)/Math.max(x1-x0,1)*304;
  const Y=v=>112-(v-y0)/Math.max(y1-y0,1e-6)*104;
  const d=val.map((p,i)=>(i?'L':'M')+X(p.a).toFixed(1)+' '+Y(p.v).toFixed(1)).join(' ');
  const pts=s.map(p=>'<circle cx="'+X(p.a).toFixed(1)+'" cy="'+Y(p.v).toFixed(1)
    +'" r="'+(p.ok?2:1.6)+'" fill="'+(p.ok?'#b2182b':'#bbb')+'"><title>'+p.a+': '
    +p.v.toFixed(2)+' C'+(p.ok?'':' (descartado por calidad)')+'</title></circle>').join('');
  svg.innerHTML=(d?'<path d="'+d+'" fill="none" stroke="#b2182b" stroke-width="1.5"/>':'')+pts;
  const vy=val.map(d=>d.v);
  $('serieinfo').innerHTML = !val.length ? 'ningun ano pasa el control de calidad'
    : 'SUHI de <span class="num">'+Math.min(...vy).toFixed(2)+'</span> a <span class="num">'
      +Math.max(...vy).toFixed(2)+'</span> &deg;C en '+val.length+' anos validos de '
      +s.length+' con dato (en gris, los descartados).';
}

function dibujaIntra(){
  const t=CIUD.tabla3||{};
  const f=(v,d)=>(v===null||v===undefined||!isFinite(v))?'&mdash;'
    :(+v).toFixed(d===undefined?2:d);
  if(!Object.keys(t).length){
    $('intra').innerHTML='';
    $('intranota').textContent=
      'esta ciudad no tiene fila en cifras_manuscrito.json';
    return;
  }
  const u = (t.utfvi_sin_degradar===null||t.utfvi_sin_degradar===undefined)
    ? null : t.utfvi_sin_degradar*100;
  $('intra').innerHTML =
    '<tr><th>medida</th><th>valor</th></tr>'
   +'<tr><td>nivel mediano SUHI</td><td class="num">'+f(t.suhi_med_C)
   +' &deg;C</td></tr>'
   +'<tr><td>extremo p95 sobre bosque</td><td class="num">'
   +f(t.extremo_p95_med_C)+' &deg;C</td></tr>'
   +'<tr><td>brecha p95 &minus; mediana</td><td class="num">'+f(t.brecha_C)
   +' &deg;C</td></tr>'
   +'<tr><td>UTFVI, clases 1 a 3</td><td class="num">'+f(u,1)+' %</td></tr>'
   +'<tr><td>tendencia de Sen</td><td class="num">'+f(t.sen_C_decada)
   +' &deg;C/decada</td></tr>'
   +'<tr><td>p, Mann-Kendall mod.</td><td class="num">'+f(t.p_hr,3)
   +'</td></tr>'
   +'<tr><td>anos utiles</td><td class="num">'+(t.n_anios||0)+' ('
   +(t.anio_ini||'')+'&ndash;'+(t.anio_fin||'')+')</td></tr>';
  $('intranota').innerHTML='Tabla 3 del articulo, sobre los anos que pasan el '
   +'control de calidad. La brecha es la mediana de las diferencias anuales '
   +'emparejadas entre percentil 95 y mediana urbana, no la resta de los dos '
   +'niveles multianuales. El UTFVI es la fraccion conjunta de superficie '
   +'urbana en clases 1 a 3, con media de referencia del area completa; su '
   +'denominacion convencional no acredita condicion ecologica. Ambas '
   +'describen heterogeneidad superficial del compuesto anual, no exposicion '
   +'poblacional. La capa de percentil 90 del mapa es otra cosa: un percentil '
   +'temporal por pixel, no el percentil espacial del dominio urbano.';
}

function resumen(){
  const d=CIUD.descomposicion||[], dr=CIUD.drivers||[];
  $('tabla').innerHTML =
    '<tr><th>producto</th><th>filas</th></tr>'
    +'<tr><td>serie anual</td><td class="num">'+(CIUD.serie||[]).length+'</td></tr>'
    +'<tr><td>descomposicion</td><td class="num">'+d.length+'</td></tr>'
    +'<tr><td>drivers de cobertura</td><td class="num">'+dr.length+'</td></tr>'
    +'<tr><td>anos con capas</td><td class="num">'+CIUD.anios_con_capas.length+'</td></tr>';
}

arranca();
</script></body></html>
"""


def main() -> None:
    global CACHE
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--puerto", type=int, default=8808)
    ap.add_argument("--cache", default=None,
                    help="donde guardar los PNG renderizados "
                         "(por defecto, disco local; es reconstruible)")
    a = ap.parse_args()
    if a.cache:
        CACHE = a.cache
    os.makedirs(CACHE, exist_ok=True)
    cs = ciudades()
    print("visor SUHI: %d ciudades, cache en %s" % (len(cs), CACHE))
    print("escuchando en http://%s:%d/  (desde otra maquina de la red, "
          "usar la IP de esta)" % (a.host, a.puerto))
    ThreadingHTTPServer((a.host, a.puerto), Handler).serve_forever()


if __name__ == "__main__":
    main()
