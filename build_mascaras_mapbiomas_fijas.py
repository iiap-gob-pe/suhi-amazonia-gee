# -*- coding: utf-8 -*-
"""Las dos mascaras FIJAS de cada ciudad, derivadas solo de MapBiomas Peru C4.

Por que existe
--------------
Hasta el 2026-12-09 las dos mascaras fijas del proyecto venian de Dynamic World:

    mask_urbano_max.tif        envolvente urbana de DW 2016-2025, malla de 10 m
    mask_bosque_ref_fijo.tif   bosque de referencia congelado de DW 2016-2025

Ninguna de las dos aparecia ya como numerador ni denominador de la serie
principal -esa es MapBiomas anual desde el 2026-12-01-, pero seguian entrando
por dos puertas:

  1. el DOMINIO geometrico de la referencia anual se ancla a `urbano_max` para
     la banda altitudinal y para el anillo de exclusion de 500 m
     (`build_bosque_ref_anual._dominio`), asi que la serie publicada dependia
     de DW aunque su test de bosque fuese MapBiomas;
  2. los productos de rejilla gruesa (MODIS/VIIRS a 1 km) y los nocturnos
     (ECOSTRESS, ASTER, Sentinel-3) leen las dos mascaras fijas tal cual.

DECISION del autor el 2026-12-09: ningun dato del estudio debe depender de
Dynamic World. Este script produce los equivalentes MapBiomas y la cadena pasa
a leerlos:

    mask_urbano_max_mb.tif        union de `mask_urbano_t_mb_<ano>.tif` de todos
                                  los anos disponibles (1985-2025)
    mask_bosque_ref_fijo_mb.tif   interseccion de `mask_bosque_ref_anual_<ano>`
                                  en la VENTANA MULTISENSOR (2000-2025): pixeles
                                  que MapBiomas da por bosque admisible en TODOS
                                  los anos en que hay sensores gruesos y
                                  nocturnos

Las definiciones no son traducciones de las de DW y conviene no fingir que lo
son. La urbana de DW era la envolvente de UN decenio a 10 m; esta es la
envolvente de CUATRO decenios a 30 m, de modo que es mas ancha en ciudades que
crecieron mucho y mas gruesa en el borde. La forestal de DW era un consenso
probabilistico de 2016-2025 proyectado hacia atras; esta exige bosque en cada
ano de 2000-2025, que es la condicion que la auditoria de persistencia
(`analiza_persistencia_ref_bosque.py`) encontro que la congelada NO cumplia.

Dos fases, porque hay una dependencia circular aparente
-------------------------------------------------------
La urbana se puede construir ya: las mascaras anuales MapBiomas estan en disco.
La forestal fija necesita la referencia ANUAL reconstruida, y esa necesita la
urbana nueva para su dominio. De ahi el orden:

    python build_mascaras_mapbiomas_fijas.py --fase urbano --todas
    python build_bosque_ref_anual.py --todas --force
    python build_mascaras_mapbiomas_fijas.py --fase fijo --todas

Salidas por ciudad
------------------
    mask_urbano_max_mb.tif        uint8, 1 = urbano alguna vez
    mask_bosque_ref_fijo_mb.tif   uint8, 1 = bosque en todos los anos de la ventana
    mascaras_fijas_mb.json        diagnostico: anos usados, pixeles, solape con
                                  las mascaras de DW que sustituyen
"""

from __future__ import annotations

import argparse
import functools
import json
import os
import time

import numpy as np
import rasterio
from rasterio.enums import Resampling

import config

print = functools.partial(print, flush=True)

NOMBRE_URBANO = "mask_urbano_max_mb.tif"
NOMBRE_IMPERMEABLE = "mask_impermeable_max_mb.tif"
NOMBRE_FIJO = "mask_bosque_ref_fijo_mb.tif"
NOMBRE_AGUA = "mask_agua_mb.tif"
# Agua ESTABLE: clase 33 (rio_lago) en al menos la mitad de los anos. El
# equivalente de DW era `water > 0.5` sobre el compuesto de estacion seca de
# 2016-2025, y servia para excluir los cuerpos de agua del UTFVI de 1 km. La
# mitad de los anos, y no todos, porque la llanura amazonica tiene cauces
# migratorios: exigir agua en los 41 anos dejaria fuera medio Ucayali.
AGUA_FRAC_ANIOS = 0.50
MB_CLASE_AGUA = 33
NOMBRE_JSON = "mascaras_fijas_mb.json"
# Ventana multisensor: MODIS y ASTER empiezan en 2000 y MapBiomas C4 acaba en
# 2025. ECOSTRESS (2018-) y VIIRS (2012-) caen dentro.
VENTANA_FIJA = (2000, config.MAPBIOMAS_YEAR_END)


def _rejilla(cdir):
    """Perfil de la malla de 30 m de la ciudad, que es la del DEM."""
    fp = os.path.join(cdir, "dem.tif")
    if not os.path.isfile(fp):
        return None, None
    with rasterio.open(fp) as s:
        return s.profile, s.shape


def _lee_alineada(fp, shape):
    with rasterio.open(fp) as s:
        return s.read(1, out_shape=shape, resampling=Resampling.nearest)


def _escribe(fp, mask, prof, descripcion):
    p = dict(prof)
    p.update(dtype="uint8", nodata=255, count=1, compress="deflate")
    with rasterio.open(fp, "w", **p) as d:
        d.write(np.where(mask, 1, 0).astype("uint8"), 1)
        d.set_band_description(1, descripcion)


def _solape(a, b):
    """Jaccard y fraccion de b cubierta por a, para declarar que cambia."""
    inter = int((a & b).sum())
    union = int((a | b).sum())
    return {"interseccion_px": inter,
            "jaccard": round(inter / union, 4) if union else None,
            "frac_de_la_de_dw_conservada": (round(inter / int(b.sum()), 4)
                                            if b.any() else None)}


def _union_anual(cdir, shape, patron):
    anios, acc = [], np.zeros(shape, dtype=bool)
    for y in range(config.MAPBIOMAS_YEAR_START, config.MAPBIOMAS_YEAR_END + 1):
        fp = os.path.join(cdir, str(y), patron % y)
        if not os.path.isfile(fp):
            continue
        acc |= (_lee_alineada(fp, shape) == 1)
        anios.append(y)
    return acc, anios


def fase_urbano(ciudad, force=False):
    """Las DOS envolventes urbanas: urbano_t (envolvente rellena) e impermeable.

    Se construyen juntas porque son el mismo gesto sobre dos mascaras distintas y
    cada consumidor usa la que le toca: el dominio de la referencia y los
    productos de 1 km usan `urbano_max`, y Sentinel-3 usa `impermeable_max`.
    """
    cdir = config.city_output_dir(ciudad)
    prof, shape = _rejilla(cdir)
    if prof is None:
        return None, "falta dem.tif"
    fp_out = os.path.join(cdir, NOMBRE_URBANO)
    if os.path.isfile(fp_out) and not force:
        return None, "ya existe (usa --force)"

    acc, anios = _union_anual(cdir, shape, "mask_urbano_t_mb_%d.tif")
    if not anios:
        return None, "sin mascaras urbanas MapBiomas por ano"
    if not acc.any():
        return None, "la union urbana MapBiomas sale vacia"

    _escribe(fp_out, acc, prof, "urbano_max_mb")
    diag = {"anios_usados": [min(anios), max(anios)], "n_anios": len(anios),
            "n_px_urbano_max_mb": int(acc.sum())}
    # Solape con la envolvente de DW que sustituye, para que el cambio quede
    # medido y no solo afirmado.
    fp_dw = os.path.join(cdir, "mask_urbano_max.tif")
    if os.path.isfile(fp_dw):
        dw = _lee_alineada(fp_dw, shape) == 1
        diag["n_px_urbano_max_dw"] = int(dw.sum())
        diag["solape_con_dw"] = _solape(acc, dw)

    imp, anios_i = _union_anual(cdir, shape, "mask_impermeable_mb_%d.tif")
    if anios_i and imp.any():
        _escribe(os.path.join(cdir, NOMBRE_IMPERMEABLE), imp, prof,
                 "impermeable_max_mb")
        diag["impermeable"] = {"n_anios": len(anios_i),
                               "n_px_impermeable_max_mb": int(imp.sum())}
        fp_dwi = os.path.join(cdir, "mask_impermeable_max.tif")
        if os.path.isfile(fp_dwi):
            dwi = _lee_alineada(fp_dwi, shape) == 1
            diag["impermeable"]["n_px_impermeable_max_dw"] = int(dwi.sum())
            diag["impermeable"]["solape_con_dw"] = _solape(imp, dwi)
    else:
        diag["impermeable"] = None
    return diag, None


def fase_fijo(ciudad, force=False):
    cdir = config.city_output_dir(ciudad)
    prof, shape = _rejilla(cdir)
    if prof is None:
        return None, "falta dem.tif"
    fp_out = os.path.join(cdir, NOMBRE_FIJO)
    if os.path.isfile(fp_out) and not force:
        return None, "ya existe (usa --force)"

    y0, y1 = VENTANA_FIJA
    anios, acc = [], None
    for y in range(y0, y1 + 1):
        fp = os.path.join(cdir, "mask_bosque_ref_anual_%d.tif" % y)
        if not os.path.isfile(fp):
            continue
        m = _lee_alineada(fp, shape) == 1
        acc = m if acc is None else (acc & m)
        anios.append(y)
    if not anios:
        return None, ("sin referencia anual en %d-%d: corre antes "
                      "build_bosque_ref_anual.py" % (y0, y1))
    if not acc.any():
        return None, "la interseccion forestal de la ventana sale vacia"

    _escribe(fp_out, acc, prof, "bosque_ref_fijo_mb")
    diag = {"ventana": [y0, y1], "anios_usados": len(anios),
            "anios_faltantes": [y for y in range(y0, y1 + 1) if y not in anios],
            "n_px_bosque_ref_fijo_mb": int(acc.sum())}
    fp_dw = os.path.join(cdir, "mask_bosque_ref_fijo.tif")
    if os.path.isfile(fp_dw):
        dw = _lee_alineada(fp_dw, shape) == 1
        diag["n_px_bosque_ref_fijo_dw"] = int(dw.sum())
        diag["solape_con_dw"] = _solape(acc, dw)
    return diag, None


def fase_agua(ciudad, force=False):
    """Agua estable MapBiomas, para excluirla del UTFVI de 1 km."""
    cdir = config.city_output_dir(ciudad)
    prof, shape = _rejilla(cdir)
    if prof is None:
        return None, "falta dem.tif"
    fp_out = os.path.join(cdir, NOMBRE_AGUA)
    if os.path.isfile(fp_out) and not force:
        return None, "ya existe (usa --force)"

    cuenta = np.zeros(shape, dtype="int16")
    anios = 0
    for y in range(config.MAPBIOMAS_YEAR_START, config.MAPBIOMAS_YEAR_END + 1):
        fp = os.path.join(cdir, str(y), "mb_label_%d.tif" % y)
        if not os.path.isfile(fp):
            continue
        cuenta += (_lee_alineada(fp, shape) == MB_CLASE_AGUA).astype("int16")
        anios += 1
    if not anios:
        return None, "sin mb_label por ano"
    agua = cuenta >= max(1, int(round(AGUA_FRAC_ANIOS * anios)))
    _escribe(fp_out, agua, prof, "agua_estable_mb")
    return {"n_anios": anios, "umbral_anios": int(round(AGUA_FRAC_ANIOS * anios)),
            "n_px_agua": int(agua.sum()),
            "frac_del_aoi": round(float(agua.mean()), 4)}, None


def _guarda_json(ciudad, clave, diag):
    cdir = config.city_output_dir(ciudad)
    fp = os.path.join(cdir, NOMBRE_JSON)
    d = {}
    if os.path.isfile(fp):
        try:
            with open(fp, encoding="utf-8") as fh:
                d = json.load(fh)
        except ValueError:
            d = {}
    d[clave] = diag
    d["fecha"] = time.strftime("%Y-%m-%d %H:%M")
    d["nota"] = ("mascaras fijas derivadas SOLO de MapBiomas Peru C4; "
                 "sustituyen a las de Dynamic World por decision del "
                 "2026-12-09")
    with open(fp, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fase", choices=("urbano", "fijo", "agua"), required=True)
    ap.add_argument("--ciudades", nargs="*")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    if a.todas:
        ciudades = sorted(config.ciudades_estudio("resumen_anual_mapbiomas.csv"))
    elif a.ciudades:
        ciudades = a.ciudades
    else:
        ap.error("da --ciudades o --todas")

    fn = {"urbano": fase_urbano, "fijo": fase_fijo, "agua": fase_agua}[a.fase]
    ok = 0
    for c in ciudades:
        t0 = time.time()
        diag, err = fn(c, force=a.force)
        if err:
            print("  [%-18s] %s" % (c, err))
            continue
        _guarda_json(c, a.fase, diag)
        ok += 1
        if a.fase == "urbano":
            s = diag.get("solape_con_dw") or {}
            im = diag.get("impermeable") or {}
            print("  [%-18s] %7d px (DW %7s, jaccard %s) %d anios | imp %s  %.1fs"
                  % (c, diag["n_px_urbano_max_mb"],
                     diag.get("n_px_urbano_max_dw", "s/d"),
                     s.get("jaccard", "s/d"), diag["n_anios"],
                     im.get("n_px_impermeable_max_mb", "s/d"), time.time() - t0))
        elif a.fase == "fijo":
            s = diag.get("solape_con_dw") or {}
            print("  [%-18s] %7d px (DW %7s, jaccard %s) %d anios  %.1fs"
                  % (c, diag["n_px_bosque_ref_fijo_mb"],
                     diag.get("n_px_bosque_ref_fijo_dw", "s/d"),
                     s.get("jaccard", "s/d"), diag["anios_usados"],
                     time.time() - t0))
        else:
            print("  [%-18s] agua %7d px (%.2f %% del AOI) en %d/%d anios  %.1fs"
                  % (c, diag["n_px_agua"], 100 * diag["frac_del_aoi"],
                     diag["umbral_anios"], diag["n_anios"], time.time() - t0))
    print("\n%d/%d ciudades con %s" % (ok, len(ciudades), a.fase))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
