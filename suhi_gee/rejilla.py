# -*- coding: utf-8 -*-
"""Agregacion de las mascaras finas a la rejilla de un sensor grueso, EN LOCAL.

UNA sola implementacion para los tres sensores de 1 km -MODIS, VIIRS y
Sentinel-3-, que es la unica forma de garantizar que sus numeros son comparables
entre si. Antes cada uno hacia una cosa: 10.1 declaraba fraccion de area, el
codigo de MODIS/VIIRS hacia PRESENCIA (`updateMask`, que deja valida cualquier
celda que TOQUE la mascara) y Sentinel-3 hacia fraccion. En ciudades de
referencia fragmentada la diferencia no es cosmetica: en Bagua Grande la
presencia da 429 celdas de "bosque" y la fraccion al 50 %, 51.

POR QUE EN LOCAL Y NO EN EARTH ENGINE. Se intento primero en GEE, que es donde
vive el resto del computo (3.1), y no cabe: `reduceResolution` de 30 m a 1 km
sobre el compuesto multianual de Dynamic World agota la memoria de usuario
incluso con tileScale=16, el maximo que admite reduceRegion. Subir la escala
intermedia si entra, pero sesga el resultado al alza porque engorda la mascara
antes de agregarla -en Bagua Grande: 51 celdas a 30 m, 129 a 100 m, 200 a 250 m-,
y ese sesgo seria invisible en el resultado. Como las mascaras de 30 m YA estan
en disco y un AOI a 1 km son ~40x40 celdas, el calculo local es exacto y
practicamente gratis.

La via server-side sigue documentada y disponible para reproducir en Earth
Engine: ver `gee_common.mask_fraccion_sensor` y la nota de 10.1.
"""
from __future__ import annotations

import os

import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject

import config

# Mascaras fijas canonicas: MapBiomas, no Dynamic World (config, 2026-12-09).
MASCARA_URBANO = config.MASK_IMPERMEABLE_MAX    # panel impermeable (10.5)
MASCARA_BOSQUE = config.MASK_BOSQUE_REF_FIJO


def grid_de_raster(fp):
    """(transform, crs, ancho, alto) de un GeoTIFF ya descargado."""
    with rasterio.open(fp) as d:
        return d.transform, d.crs, d.width, d.height


def grid_de_nc(ds):
    """Idem para un netCDF con coordenadas x/y de centro de celda."""
    x, y = ds["x"].values, ds["y"].values
    dx, dy = float(x[1] - x[0]), float(y[1] - y[0])
    tr = rasterio.transform.from_origin(x[0] - dx / 2, y[0] - dy / 2, dx, -dy)
    crs = (ds["crs"].attrs.get("crs_wkt")
           or ds["crs"].attrs.get("spatial_ref") or "EPSG:4326")
    return tr, crs, len(x), len(y)


def fraccion_mascara(fp, tr, crs, w, h):
    """Fraccion de area [0-1] de la mascara fina dentro de cada celda destino.

    `Resampling.average` sobre la mascara binaria da exactamente la fraccion de
    area cubierta, que es la definicion del criterio.
    """
    with rasterio.open(fp) as d:
        src = (d.read(1) > 0).astype("float32")
        out = np.zeros((h, w), "float32")
        reproject(src, out, src_transform=d.transform, src_crs=d.crs,
                  dst_transform=tr, dst_crs=crs, resampling=Resampling.average)
    return out


def mascaras_1km(cdir, tr, crs, w, h, frac_urb=None, frac_bos=None):
    """(urbano, bosque, n_urb, n_bos) booleanos en la rejilla del sensor."""
    fu = fraccion_mascara(os.path.join(cdir, MASCARA_URBANO), tr, crs, w, h)
    fb = fraccion_mascara(os.path.join(cdir, MASCARA_BOSQUE), tr, crs, w, h)
    um = fu >= (config.FRAC_1KM_URBANO if frac_urb is None else frac_urb)
    bm = fb >= (config.FRAC_1KM_BOSQUE if frac_bos is None else frac_bos)
    return um, bm, int(um.sum()), int(bm.sum())


def suhi_local(arr, um, bm, min_urb=None, min_bos=None):
    """SUHI = mediana(urbano) - mediana(bosque) sobre la rejilla del sensor."""
    min_urb = config.MIN_PX_1KM if min_urb is None else min_urb
    min_bos = config.MIN_PX_1KM if min_bos is None else min_bos
    u = arr[um & np.isfinite(arr)]
    b = arr[bm & np.isfinite(arr)]
    if u.size < min_urb or b.size < min_bos:
        return None, None, None
    mu, mb = float(np.median(u)), float(np.median(b))
    return mu - mb, mu, mb
