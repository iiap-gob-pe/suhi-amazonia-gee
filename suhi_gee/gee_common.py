"""Utilidades comunes: inicializacion de EE, lectura de AOI/mascaras desde los
GeoPackage locales, y descarga teselada de productos GEE a disco (sin Drive).
"""

from __future__ import annotations

import io
import math
import os
import sqlite3
import struct
import time
import zipfile
from typing import Dict, List, Tuple

import ee
import numpy as np
import rasterio
import requests
from rasterio.warp import transform as rio_transform

import config


# ---------------------------------------------------------------------------
# Earth Engine
# ---------------------------------------------------------------------------
_INITED = False


def init_ee(project: str = config.GEE_PROJECT) -> None:
    global _INITED
    if _INITED:
        return
    try:
        ee.Initialize(project=project)
    except Exception:
        ee.Authenticate()
        ee.Initialize(project=project)
    _INITED = True


# ---------------------------------------------------------------------------
# Lectura de geometria desde GeoPackage (sin geopandas/gdal)
# ---------------------------------------------------------------------------
def _gpkg_srs(path: str, table: str) -> int:
    con = sqlite3.connect(path)
    try:
        row = con.execute(
            "select srs_id from gpkg_contents where table_name=?", (table,)
        ).fetchone()
        return int(row[0]) if row else 4326
    finally:
        con.close()


def _read_gpkg_blobs(path: str, table: str, geom_col: str = "geom") -> List[bytes]:
    con = sqlite3.connect(path)
    try:
        return [r[0] for r in con.execute(f"select {geom_col} from {table}")]
    finally:
        con.close()


def _strip_gpkg_header(blob: bytes) -> bytes:
    assert blob[0:2] == b"GP", "no es un GeoPackage geometry blob"
    flags = blob[3]
    env_flag = (flags >> 1) & 0x07
    env_sizes = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}
    return blob[8 + env_sizes[env_flag]:]


def _parse_wkb(wkb: bytes) -> List[List[Tuple[float, float]]]:
    """Devuelve lista de anillos exteriores (uno por poligono)."""
    bo = "<" if wkb[0] == 1 else ">"
    gtype = struct.unpack(bo + "I", wkb[1:5])[0] % 1000
    off = 5
    exteriors: List[List[Tuple[float, float]]] = []

    def read_polygon(buf, o, order):
        nrings = struct.unpack(order + "I", buf[o:o + 4])[0]
        o += 4
        ext = None
        for r in range(nrings):
            npts = struct.unpack(order + "I", buf[o:o + 4])[0]
            o += 4
            pts = struct.unpack(order + f"{2 * npts}d", buf[o:o + 16 * npts])
            o += 16 * npts
            ring = [(pts[i], pts[i + 1]) for i in range(0, len(pts), 2)]
            if r == 0:
                ext = ring
        return ext, o

    if gtype == 3:  # Polygon
        ext, off = read_polygon(wkb, off, bo)
        exteriors.append(ext)
    elif gtype == 6:  # MultiPolygon
        npoly = struct.unpack(bo + "I", wkb[off:off + 4])[0]
        off += 4
        for _ in range(npoly):
            order = "<" if wkb[off] == 1 else ">"
            off += 1
            off += 4  # sub-geometry type
            ext, off = read_polygon(wkb, off, order)
            exteriors.append(ext)
    else:
        raise ValueError(f"tipo de geometria no soportado: {gtype}")
    return exteriors


def gpkg_polygons_wgs84(path: str, table: str) -> List[List[List[float]]]:
    """Lee todos los poligonos de una capa GPKG y los devuelve como listas de
    anillos exteriores en lon/lat (EPSG:4326), listos para ee.Geometry.
    """
    srs = _gpkg_srs(path, table)
    src_crs = f"EPSG:{srs}"
    rings_out: List[List[List[float]]] = []
    for blob in _read_gpkg_blobs(path, table):
        if blob is None:
            continue
        for ext in _parse_wkb(_strip_gpkg_header(blob)):
            xs = [c[0] for c in ext]
            ys = [c[1] for c in ext]
            if src_crs != "EPSG:4326":
                lon, lat = rio_transform(src_crs, "EPSG:4326", xs, ys)
            else:
                lon, lat = xs, ys
            rings_out.append([[float(x), float(y)] for x, y in zip(lon, lat)])
    return rings_out


def load_aoi(ciudad: str) -> ee.Geometry:
    """AOI_fijo de la ciudad como ee.Geometry (rectangulo/poligono en WGS84)."""
    path = os.path.join(config.INTERIM_DIR, ciudad, "aoi_fijo.gpkg")
    rings = gpkg_polygons_wgs84(path, "aoi_fijo")
    if len(rings) == 1:
        return ee.Geometry.Polygon([rings[0]])
    return ee.Geometry.MultiPolygon([[r] for r in rings])


# ---------------------------------------------------------------------------
# Descarga teselada a disco (getDownloadURL, sin Google Drive)
# ---------------------------------------------------------------------------
# Codigos HTTP que son un bache del servicio, no un error de la peticion: se
# reintenta la MISMA peticion. Un 400 ("too large") no entra aqui a proposito,
# porque su respuesta correcta es subdividir la tesela (ver download_image).
_HTTP_TRANSITORIOS = (429, 500, 502, 503, 504)


def _download_geotiff(url: str, timeout: int = 600, reintentos: int = 4,
                      espera_base: float = 5.0) -> bytes:
    """Descarga un GeoTIFF de getDownloadURL, reintentando los fallos pasajeros.

    Sin esto, un unico corte de red (`RemoteDisconnected`) aborta un reproceso de
    horas por una peticion de dos segundos: el reproceso completo son cientos de
    descargas y la probabilidad de que ninguna falle es baja. Se reintenta con
    espera exponencial ante cortes de conexion, timeouts y 429/5xx; cualquier otro
    error se propaga tal cual para que el llamador decida (p. ej. subdividir).
    """
    for intento in range(reintentos + 1):
        try:
            r = requests.get(url, timeout=timeout)
            if r.status_code in _HTTP_TRANSITORIOS:
                raise requests.HTTPError(
                    f"HTTP {r.status_code} transitorio", response=r)
            r.raise_for_status()
            content = r.content
            # getDownloadURL puede devolver un .zip (multibanda) o un .tif directo.
            if content[:2] == b"PK":
                with zipfile.ZipFile(io.BytesIO(content)) as zf:
                    tifs = [n for n in zf.namelist() if n.lower().endswith(".tif")]
                    if len(tifs) == 1:
                        return zf.read(tifs[0])
                    raise RuntimeError(
                        f"zip con {len(tifs)} tif, no soportado directamente")
            return content
        except (requests.ConnectionError, requests.Timeout,
                requests.HTTPError) as e:
            codigo = getattr(getattr(e, "response", None), "status_code", None)
            recuperable = (not isinstance(e, requests.HTTPError)
                           or codigo in _HTTP_TRANSITORIOS)
            if intento == reintentos or not recuperable:
                raise
            time.sleep(espera_base * (2 ** intento))
    raise RuntimeError("inalcanzable")


def _region_bounds_utm(region: ee.Geometry, crs: str) -> Tuple[float, float, float, float]:
    coords = region.bounds(1, crs).coordinates().getInfo()[0]
    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    return min(xs), min(ys), max(xs), max(ys)


def download_image(
    image: ee.Image,
    region: ee.Geometry,
    scale: float,
    out_path: str,
    crs: str = config.CRS_OUT,
    nodata: float = config.NODATA,
    as_byte: bool = False,
    single_request: bool = False,
    min_grid: int = 1,
) -> str:
    """Descarga una ee.Image recortada a `region` como GeoTIFF en `out_path`,
    teselando automaticamente si excede el presupuesto de bytes de getDownloadURL,
    y mosaiqueando las teselas con rasterio. Escribe nodata explicito.

    as_byte: exporta como uint8 (mascaras/clases 0-255; nodata=255).
    single_request: fuerza una sola peticion sin teselar (necesario para
        operaciones globales como connectedComponents, que no toleran teselado).
    """
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    band_names = image.bandNames().getInfo()
    nbands = len(band_names)
    itemsize = 1 if as_byte else 4
    nd = 255 if as_byte else nodata

    minx, miny, maxx, maxy = _region_bounds_utm(region, crs)
    cols = math.ceil((maxx - minx) / scale)
    rows = math.ceil((maxy - miny) / scale)
    est_bytes = cols * rows * nbands * itemsize
    if single_request:
        grid = 1
    else:
        ntiles = max(1, math.ceil(est_bytes / config.DOWNLOAD_TILE_BYTE_BUDGET))
        grid = max(min_grid, math.ceil(math.sqrt(ntiles)))

    img = image.unmask(nd).toByte() if as_byte else image.unmask(nodata).toFloat()
    nodata = nd

    tile_paths: List[str] = []
    tmp_dir = out_path + ".tiles"
    os.makedirs(tmp_dir, exist_ok=True)
    dx = (maxx - minx) / grid
    dy = (maxy - miny) / grid

    # Pila de rectangulos (x0, y0, x1, y1, depth). Si una tesela falla por
    # "computation too large" / 400 (tesela demasiado pesada), se subdivide en
    # 2x2 y se reintenta, hasta MAX_DEPTH. Robusto ante compuestos multianuales.
    MAX_DEPTH = 4
    stack = []
    for i in range(grid):
        for j in range(grid):
            stack.append((minx + i * dx, miny + j * dy,
                          minx + (i + 1) * dx, miny + (j + 1) * dy, 0))
    counter = 0
    while stack:
        tx0, ty0, tx1, ty1, depth = stack.pop()
        rect = ee.Geometry.Rectangle([tx0, ty0, tx1, ty1], proj=crs, evenOdd=False)
        params = {"region": rect, "scale": scale, "crs": crs, "format": "GEO_TIFF"}
        try:
            url = img.getDownloadURL(params)
            data = _download_geotiff(url)
        except Exception as e:
            transient = "too large" in str(e) or "Bad Request" in str(e) or \
                "500" in str(e) or "503" in str(e)
            if depth < MAX_DEPTH and transient:
                mx, my = (tx0 + tx1) / 2, (ty0 + ty1) / 2
                stack.extend([
                    (tx0, ty0, mx, my, depth + 1), (mx, ty0, tx1, my, depth + 1),
                    (tx0, my, mx, ty1, depth + 1), (mx, my, tx1, ty1, depth + 1),
                ])
                continue
            raise
        tp = os.path.join(tmp_dir, f"tile_{counter}.tif")
        counter += 1
        with open(tp, "wb") as fh:
            fh.write(data)
        tile_paths.append(tp)

    if len(tile_paths) == 1:
        _finalize(tile_paths[0], out_path, band_names, nodata)
    else:
        from rasterio.merge import merge as rio_merge

        srcs = [rasterio.open(p) for p in tile_paths]
        mosaic, transform = rio_merge(srcs, nodata=nodata)
        meta = srcs[0].meta.copy()
        meta.update(
            height=mosaic.shape[1],
            width=mosaic.shape[2],
            transform=transform,
            count=mosaic.shape[0],
            nodata=nodata,
            compress="deflate",
        )
        for s in srcs:
            s.close()
        mosaic = np.where(np.isfinite(mosaic), mosaic, nodata).astype(mosaic.dtype)
        with rasterio.open(out_path, "w", **meta) as dst:
            dst.write(mosaic)
            for bi, bn in enumerate(band_names, start=1):
                dst.set_band_description(bi, bn)

    # limpieza
    for p in tile_paths:
        try:
            os.remove(p)
        except OSError:
            pass
    try:
        os.rmdir(tmp_dir)
    except OSError:
        pass
    return out_path


def _finalize(src_path: str, out_path: str, band_names: List[str], nodata: float) -> None:
    with rasterio.open(src_path) as ds:
        data = ds.read()
        meta = ds.meta.copy()
    meta.update(nodata=nodata, compress="deflate")
    data = np.where(np.isfinite(data), data, nodata).astype(data.dtype)
    with rasterio.open(out_path, "w", **meta) as dst:
        dst.write(data)
        for bi, bn in enumerate(band_names, start=1):
            if bi <= meta["count"]:
                dst.set_band_description(bi, bn)
    if os.path.abspath(src_path) != os.path.abspath(out_path):
        try:
            os.remove(src_path)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Reductores / estadistica server-side
# ---------------------------------------------------------------------------
def region_stats(image: ee.Image, region: ee.Geometry, scale: float,
                 reducer: ee.Reducer, tile_scale: int = 4) -> dict:
    return image.reduceRegion(
        reducer=reducer,
        geometry=region,
        scale=scale,
        maxPixels=int(1e13),
        bestEffort=True,
        tileScale=tile_scale,
    ).getInfo()


def mask_fraccion_sensor(mask, escala_sensor, frac, escala_fina=30):
    """Mascara fina -> mascara en la rejilla del sensor por FRACCION DE AREA.

    Una mascara de 10-30 m no se puede llevar a 1 km con `updateMask`: eso deja
    valida cualquier celda que TOQUE la mascara, y en una ciudad de referencia
    fragmentada acaba promediando dosel con matorral, cultivo o suelo. Aqui se
    calcula la fraccion de area realmente cubierta y se exige un minimo.

    OJO con la proyeccion: NO sirve `probe.projection()` de un compuesto MODIS o
    VIIRS. Un compuesto sale de reducir una coleccion y llega SIN proyeccion
    fija, asi que `projection()` devuelve el defecto EPSG:4326 a 1 GRADO
    (~111 km). Agregar de 30 m a 111 km pide millones de pixeles por celda y
    reduceResolution falla. Por eso aqui se construyen las dos proyecciones a
    partir de la escala en metros: 30 m -> 1 km son ~33x33 pixeles por celda.

    mask           imagen binaria (1 = dentro)
    escala_sensor  escala del sensor grueso en metros (config.SCALE_MODIS)
    frac           fraccion minima [0-1], config.FRAC_1KM_URBANO / _BOSQUE
    """
    base = ee.Projection("EPSG:4326")
    fina = base.atScale(escala_fina)
    gruesa = base.atScale(escala_sensor)
    # setDefaultProjection y no reproject: las mascaras salen de reducciones de
    # colecciones y pueden llegar sin proyeccion fija, y reduceResolution la exige.
    m = mask.unmask(0).float().setDefaultProjection(fina)
    cubierto = (m.reduceResolution(ee.Reducer.mean(), maxPixels=65535)
                 .reproject(gruesa))
    return cubierto.gte(frac)
