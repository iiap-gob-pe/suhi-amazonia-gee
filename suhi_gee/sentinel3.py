# -*- coding: utf-8 -*-
"""Sentinel-3 SLSTR L2 LST (1 km) via openEO / Copernicus Data Space Ecosystem.

Es el PRIMER sensor del protocolo que no viene ni de GEE ni de LP DAAC. Entra por
una razon concreta: Terra se apaga (10.1, 10.4) y con el se van MODIS Terra y
ASTER, es decir, el unico termico fino nocturno y la ventana de 1 km de la
manana. SLSTR ocupa esas dos ventanas -nodo descendente ~10:00 y ascendente
~22:00 hora solar local- y la constelacion continua: S3C en octubre de 2026 y
S3D en 2029.

Se integra como SERIE PARALELA a ASTER, nunca fusionada: son sensores distintos
con resoluciones distintas (90 m frente a 1 km), y el protocolo ya no mezcla
series (9.1, 8.2 regla 4).

Acceso: openEO hace el RECORTE EN SERVIDOR, igual que GEE (3.1), asi que a disco
solo bajan los AOI y no los granulos de swath completo. Credenciales fuera del
repo: ~/.cdse.json o CDSE_USER / CDSE_PASS. Los flujos sin contrasena estan
cerrados en este servidor (el de dispositivo deshabilitado para `cdse-public`, el
de codigo de autorizacion sin redirect_uri valido a localhost).

Bandas que se piden y por que:
  LST              temperatura de superficie (K)
  confidence_in    bitmask de calidad; el bit 14 es el resumen de NUBE
  sunZenithAngles  fase: >90 grados = noche. Mas robusto que la direccion de
                   orbita, y no exige metadato aparte.
"""
from __future__ import annotations

import json
import os

import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject, transform_bounds

import config

COLECCION = "SENTINEL3_SLSTR_L2_LST"
URL_DEF = "https://openeo.dataspace.copernicus.eu"
CLIENTE_DEF = "cdse-public"
CRED_FILE = os.path.join(os.path.expanduser("~"), ".cdse.json")
PLACEHOLDER = "PON_AQUI_TU_CONTRASENA"
BANDAS = ["LST", "confidence_in", "sunZenithAngles"]

BIT_NUBE = 1 << 14          # summary_cloud de confidence_in (SLSTR)

# Agregacion de las mascaras de 30 m a la rejilla del sensor, por FRACCION DE
# AREA.
#
# El umbral de BOSQUE es 0.50, no el 0.80 que declaraban versiones anteriores de
# 10.1. Razon, medida y no supuesta: con 0.80 SIETE de las quince ciudades se
# quedan sin ninguna celda de referencia -Tarapoto tiene 51 celdas urbanas y
# CERO de bosque- porque en selva alta y valle seco la referencia natural esta
# fragmentada y ninguna celda de 1 km llega a estar cubierta al 80 %. Con 0.50 se
# recuperan las que tienen referencia real (Bagua Grande 51 celdas, Jaen 33) y
# siguen fuera las que sencillamente no la tienen a esta escala.
#
# Es una relajacion deliberada del criterio, no un descuido: a 1 km una celda
# cubierta a medias sigue promediando dosel con otra cosa, asi que el valor de
# 1 km es un ESTIMADOR GRUESO y el fino (30-90 m) manda donde exista (8.2 regla 4).
#
# Los valores viven en config (FRAC_1KM_*), compartidos con MODIS y VIIRS: el
# criterio debe ser UNO para los tres sensores de 1 km, o los numeros dejan de
# ser comparables entre series.
FRAC_URBANO = config.FRAC_1KM_URBANO
FRAC_BOSQUE = config.FRAC_1KM_BOSQUE
MIN_PX_URBANO = 3           # por debajo: no resoluble a 1 km (10.1)
MIN_PX_BOSQUE = 10
MIN_FRAC_CLARA = 0.30       # de la escena, para que la mediana sea diagnostica


# --------------------------------------------------------------------------
# credenciales y conexion
# --------------------------------------------------------------------------
def credenciales():
    """(url, client_id, usuario, clave). Fichero primero, entorno despues."""
    if os.path.isfile(CRED_FILE):
        with open(CRED_FILE, encoding="utf-8") as fh:
            d = json.load(fh)
        u, p = d.get("username"), d.get("password")
        if p == PLACEHOLDER:
            raise SystemExit(f"{CRED_FILE} sigue con la clave de ejemplo.")
        if u and p:
            return (d.get("url", URL_DEF), d.get("client_id", CLIENTE_DEF), u, p)
    u, p = os.environ.get("CDSE_USER"), os.environ.get("CDSE_PASS")
    if u and p:
        return URL_DEF, CLIENTE_DEF, u, p
    raise SystemExit(f"sin credenciales: crea {CRED_FILE} "
                     f"o define CDSE_USER / CDSE_PASS")


def conecta(verbose=True):
    import openeo
    url, cid, u, p = credenciales()
    con = openeo.connect(url)
    con.authenticate_oidc_resource_owner_password_credentials(
        client_id=cid, username=u, password=p)
    if verbose:
        print(f"openEO: autenticado en {url} como {u}", flush=True)
    return con


# --------------------------------------------------------------------------
# geometria
# --------------------------------------------------------------------------
def bbox_ciudad(cdir, margen_grados=0.0):
    """BBox EPSG:4326 del AOI, leido de una mascara local (no necesita EE)."""
    # Solo se usa para leer la EXTENSION del AOI, pero se toman igualmente las
    # mascaras MapBiomas (config, 2026-12-09): ningun producto abre las de DW.
    for n in (config.MASK_BOSQUE_REF_FIJO, config.MASK_URBANO_MAX):
        fp = os.path.join(cdir, n)
        if os.path.isfile(fp):
            break
    else:
        raise FileNotFoundError(f"sin mascara de referencia en {cdir}")
    with rasterio.open(fp) as d:
        w, s, e, n_ = transform_bounds(d.crs, "EPSG:4326", *d.bounds)
    m = margen_grados
    return {"west": w - m, "south": s - m, "east": e + m, "north": n_ + m,
            "crs": "EPSG:4326"}


def rejilla_nc(ds):
    """(transform, crs, ancho, alto) de la rejilla del netCDF descargado."""
    x, y = ds["x"].values, ds["y"].values
    dx, dy = float(x[1] - x[0]), float(y[1] - y[0])
    tr = rasterio.transform.from_origin(x[0] - dx / 2, y[0] - dy / 2, dx, -dy)
    crs = (ds["crs"].attrs.get("crs_wkt")
           or ds["crs"].attrs.get("spatial_ref") or "EPSG:4326")
    return tr, crs, len(x), len(y)


def fraccion_mascara(fp, tr, crs, w, h):
    """Fraccion de area de una mascara de 30 m dentro de cada celda de 1 km."""
    with rasterio.open(fp) as d:
        src = (d.read(1) > 0).astype("float32")
        out = np.zeros((h, w), "float32")
        reproject(src, out, src_transform=d.transform, src_crs=d.crs,
                  dst_transform=tr, dst_crs=crs, resampling=Resampling.average)
    return out


# --------------------------------------------------------------------------
# enmascarado
# --------------------------------------------------------------------------
def limpia_escena(lst_k, confidence, piso_C, techo_C=50.0):
    """Celsius con nube fuera: bit de nube de SLSTR + piso fisico por bioma.

    El bit de `confidence_in` no basta por si solo en la Amazonia -lo mismo que
    pasa con el QA de ASTER (10.4)-: las nubes finas frias sobreviven al flag y
    contaminan la referencia de bosque, inflando el SUHI. El piso fisico por
    bioma y altitud (config.night_lst_floor) es el que las atrapa.
    """
    conf = np.where(np.isfinite(confidence), confidence, 0).astype("int64")
    nube = (conf & BIT_NUBE) > 0
    c = lst_k - 273.15
    return np.where(np.isfinite(c) & ~nube & (c > piso_C) & (c < techo_C),
                    c, np.nan)


def es_noche(sza):
    """Fase por angulo cenital solar: >90 grados = el sol esta bajo el horizonte."""
    if not np.isfinite(sza).any():
        return None
    return bool(np.nanmedian(sza) > 90)
