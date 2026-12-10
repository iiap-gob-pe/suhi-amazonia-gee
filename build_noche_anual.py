"""Compuestos NOCTURNOS ANUALES de ECOSTRESS (70 m) y ASTER (90 m), por año.

Hasta ahora la fase nocturna fina solo existia como producto CLIMATOLOGICO (un
compuesto de todo el periodo en `lst_fina/`). Este script la desagrega por año y
deja el GeoTIFF en la carpeta del año correspondiente, junto a los productos
Landsat y MODIS:

    <ciudad>/<año>/LST_ecostress_night_<año>.tif
    <ciudad>/<año>/LST_aster_night_<año>.tif

Aplica las MISMAS reglas robustas del producto climatologico (§10.3, §10.4):
hora coherente de noche profunda, mascara de nube, rango de mediana de escena
ajustado por altitud, y composicion por mediana. Con pocas noches por año la
normalizacion por anomalia no es aplicable, asi que se compone por mediana de
valores y se reporta el numero de noches, que es el dato que permite juzgar la
solidez de cada año.

Salidas adicionales: <ciudad>/lst_fina/noche_anual_<sensor>.csv con el SUHI
nocturno por año, y el conteo de noches usadas.

Uso:
    python build_noche_anual.py --city iquitos
    python build_noche_anual.py --todas --sensores ecostress aster
"""

from __future__ import annotations

import argparse
import csv
import functools
import glob
import os
import re

import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject

import config
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
TODAS = config.ciudades_estudio()

print = functools.partial(print, flush=True)

UTC_OFFSET = -5          # hora local de la Amazonia peruana
HORA_NOCHE = (22, 5)     # noche profunda (evita el atardecer, §10.3)


def _acq_eco(f):
    """(clave de adquisicion, año, hora local) de ECOv002_..._YYYYMMDDTHHMMSS_...

    La CLAVE agrupa las teselas de una misma adquisicion: los archivos ECOSTRESS
    son teselas MGRS, no escenas, y evaluarlas por separado rechaza teselas
    limpias que solo cubren una esquina calida del AOI. Hay que mosaicarlas por
    adquisicion ANTES de juzgar la escena.
    """
    m = re.search(r"_(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})_", f)
    if not m:
        return None, None, None
    y, mo, d, H, M, S = m.groups()
    return f"{y}{mo}{d}T{H}{M}{S}", int(y), (int(H) + UTC_OFFSET) % 24


def _acq_aster(f):
    """(clave, año, hora local) de AST_08_004MMDDYYYYHHMMSS_... (idem teselas)."""
    m = re.search(r"AST_08_\d{3}(\d{2})(\d{2})(\d{4})(\d{2})(\d{2})(\d{2})_", f)
    if not m:
        return None, None, None
    mm, dd, yyyy, HH, MM, SS = m.groups()
    return (f"{yyyy}{mm}{dd}T{HH}{MM}{SS}", int(yyyy),
            (int(HH) + UTC_OFFSET) % 24)


def _en_ventana(h):
    a, b = HORA_NOCHE
    return h is not None and (h >= a or h < b)


def _grid(ref_fp, res):
    with rasterio.open(ref_fp) as d:
        crs, b = d.crs, d.bounds
    w = int((b.right - b.left) / res)
    h = int((b.top - b.bottom) / res)
    tr = rasterio.transform.from_origin(b.left, b.top, res, res)
    return crs, tr, w, h


def _a_grid(fp, crs, tr, w, h, escala=None, nod_extra=None):
    with rasterio.open(fp) as d:
        a = d.read(1).astype("float64")
        nod, sc, st = d.nodata, d.crs, d.transform
    if nod is not None:
        a[a == nod] = np.nan
    if nod_extra is not None:
        a[a == nod_extra] = np.nan
    if escala:
        a = escala(a)
    dst = np.full((h, w), np.nan, "float32")
    reproject(a.astype("float32"), dst, src_transform=st, src_crs=sc,
              dst_transform=tr, dst_crs=crs, resampling=Resampling.average,
              src_nodata=np.nan, dst_nodata=np.nan)
    return dst


def _mask_grid(fp, crs, tr, w, h):
    if not os.path.isfile(fp):
        return None
    g = _a_grid(fp, crs, tr, w, h)
    return np.isfinite(g) & (g > 0.5)


def _mediana(a, m):
    if m is None:
        return None
    v = a[m & np.isfinite(a)]
    return float(np.median(v)) if v.size >= 30 else None


def procesar(city: str, sensor: str) -> list:
    root = config.city_output_dir(city)
    elev = config.elev_for_night_thresholds(city)
    if sensor == "ecostress":
        sdir, res = os.path.join(root, "ecostress"), 70.0
        lo, hi = config.night_scene_med_range(
            elev, base=config.ECOSTRESS_SCENE_MED_RANGE_C)
        patron, acq = "*_LST.tif", _acq_eco
    else:
        sdir, res = os.path.join(root, "aster"), 90.0
        lo, hi = config.night_scene_med_range(elev)
        patron, acq = "*_SKT.tif", _acq_aster
    if not os.path.isdir(sdir):
        print(f"[{city}/{sensor}] sin descargas")
        return []

    # Mascaras fijas MapBiomas (config, decision del 2026-12-09). Antes eran las
    # de Dynamic World; la urbana venia a 10 m y esta viene a 30 m, asi que la
    # rejilla de trabajo del sensor nocturno se deriva de una malla mas gruesa.
    ref = os.path.join(root, config.MASK_URBANO_MAX)
    if not os.path.isfile(ref):
        print(f"[{city}/{sensor}] falta {config.MASK_URBANO_MAX}")
        return []
    crs, tr, w, h = _grid(ref, res)
    um = _mask_grid(ref, crs, tr, w, h)
    br = _mask_grid(os.path.join(root, config.MASK_BOSQUE_REF_FIJO),
                    crs, tr, w, h)

    piso = config.night_lst_floor(elev)
    print(f"[{city}/{sensor}] elev={elev if elev is None else round(elev)} m  "
          f"mediana escena {lo:.1f}-{hi:.1f} C  piso {piso:.1f} C")

    # 1. agrupar TESELAS por adquisicion (una noche = varias teselas MGRS)
    por_adq = {}
    for fp in sorted(glob.glob(os.path.join(sdir, patron))):
        clave, y, hora = acq(os.path.basename(fp))
        if clave is None or not _en_ventana(hora):
            continue
        por_adq.setdefault((clave, y), []).append(fp)

    # 2. mosaicar cada adquisicion y juzgar la ESCENA COMPLETA
    por_anio, n_desc = {}, 0
    for (clave, y), fps in sorted(por_adq.items()):
        capas = []
        for fp in fps:
            if sensor == "ecostress":
                g = _a_grid(fp, crs, tr, w, h, escala=lambda a: a - 273.15)
                cl = fp.replace("_LST.tif", "_cloud.tif")
                if os.path.isfile(cl):
                    c = _a_grid(cl, crs, tr, w, h)
                    g = np.where(np.isfinite(c) & (c > 0.5), np.nan, g)
            else:
                g = _a_grid(fp, crs, tr, w, h, escala=lambda a: a * 0.1 - 273.15)
                g = np.where(g > piso, g, np.nan)
            capas.append(g)
        noche = np.nanmedian(np.stack(capas), axis=0) if len(capas) > 1 else capas[0]
        v = noche[np.isfinite(noche)]
        if v.size < 100:
            continue
        med = float(np.median(v))
        if not (lo <= med <= hi):          # escena velada / fuera de regimen
            n_desc += 1
            continue
        por_anio.setdefault(y, []).append(noche.astype("float32"))
    print(f"   adquisiciones en ventana: {len(por_adq)}  descartadas por "
          f"mediana: {n_desc}")

    filas = []
    for y in sorted(por_anio):
        pila = np.stack(por_anio[y])
        comp = np.nanmedian(pila, axis=0)
        ydir = os.path.join(root, str(y))
        os.makedirs(ydir, exist_ok=True)
        out = os.path.join(ydir, f"LST_{sensor}_night_{y}.tif")
        with rasterio.open(out, "w", driver="GTiff", height=h, width=w, count=1,
                           dtype="float32", crs=crs, transform=tr,
                           nodata=np.nan, compress="deflate") as d:
            d.write(comp, 1)
            d.update_tags(sensor=sensor, fase="noche", anio=str(y),
                          n_noches=str(len(por_anio[y])),
                          ventana_hora=f"{HORA_NOCHE[0]}-{HORA_NOCHE[1]}")
        u, b = _mediana(comp, um), _mediana(comp, br)
        suhi = round(u - b, 3) if (u is not None and b is not None) else None
        cob = float(np.mean(np.isfinite(comp)))
        n_noches = len(por_anio[y])
        # CALIDAD del año nocturno. Con pocas noches y cobertura parcial el SUHI
        # anual es ruidoso: verificado en Iquitos, los años con cobertura >=0.85
        # dan +0.5 a +0.8 C -coherentes con el producto climatologico (+0.46)-
        # mientras los de cobertura <0.55 se van a -2.3 y -2.4 C, que no son
        # señal sino falta de dato. Se marca en vez de presentarse como resultado.
        if suhi is None or cob < 0.55 or n_noches < 2:
            flag = "descartado_cobertura"
        elif cob >= 0.85 and n_noches >= 3:
            flag = "publicable"
        else:
            flag = "valido"
        filas.append({"anio": y, "n_noches": n_noches,
                      "urbano_C": None if u is None else round(u, 2),
                      "bosque_C": None if b is None else round(b, 2),
                      "SUHI_noche_C": suhi, "cobertura": round(cob, 3),
                      "flag_calidad": flag})
        print(f"   {y}: {n_noches:3d} noches  SUHI={suhi}  cob={cob:.2f}"
              f"  [{flag}]  -> {os.path.basename(out)}")

    if filas:
        fdir = os.path.join(root, "lst_fina")
        os.makedirs(fdir, exist_ok=True)
        fp = os.path.join(fdir, f"noche_anual_{sensor}.csv")
        with open(fp, "w", newline="", encoding="utf-8") as fh:
            w_ = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
            w_.writeheader(); w_.writerows(filas)
        print(f"   serie -> {fp}")
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--sensores", nargs="+", default=["ecostress", "aster"],
                    choices=["ecostress", "aster"])
    args = ap.parse_args()
    ciudades = TODAS if args.todas else [args.city]
    if not ciudades or ciudades == [None]:
        raise SystemExit("indica --city X o --todas")
    for c in ciudades:
        for s in args.sensores:
            try:
                procesar(c, s)
            except Exception as e:
                print(f"[{c}/{s}] FALLO: {str(e)[:100]}")


if __name__ == "__main__":
    main()
