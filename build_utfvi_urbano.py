# -*- coding: utf-8 -*-
"""UTFVI con la media restringida al dominio impermeable, ademas de la del AOI.

Por que
-------
El indice de Zhang et al. (2006) -ecuacion (11) y Tabla 1, verificadas contra el
original en `estado_del_arte/01_conceptos_uhi_suhi/`- toma como referencia la
media de la LST de la IMAGEN. Eso es lo que calcula `suhi_gee/suhi.py::utfvi` y
lo que esta en los rasteres `UTFVI_<anio>.tif` del NAS.

En una ciudad amazonica el AOI es casi todo bosque, de modo que esa media cae
muy por debajo de cualquier pixel urbano y practicamente toda la mancha aterriza
en las clases desfavorables: trece de las treinta ciudades quedan por debajo del
10 % de superficie no degradada y la columna deja de distinguir entre ciudades.
No es una fatalidad del tropico sino una decision metodologica con alternativa
establecida: Sakretz et al. (2026), siguiendo a Sobrino e Irakulis (2020),
calculan la media SOLO sobre el area urbana, y lo justifican exactamente asi
-«de otro modo grandes partes del area urbana apareceran como muy calidas y las
diferencias de pequena escala dejaran de ser medibles»-.

Este guion mide las dos variantes sobre los MISMOS pixeles y los mismos anos,
partiendo de los rasteres locales (`LST_landsat_<anio>.tif` y
`mask_impermeable_mb_<anio>.tif`), sin volver a GEE. Lo unico que cambia entre
ambas es el denominador.

Control de que el camino local es el del producto
-------------------------------------------------
La variante del AOI se recalcula aqui y se compara pixel a pixel con la banda
`UTFVI_class` del raster ya publicado: la columna `coincide_raster` es la
fraccion de pixeles impermeables en que ambas clasificaciones coinciden. Si no
sale ~1, el camino local NO reproduce el producto y la variante urbana tampoco
es creible.

Unidades: el indice es un cociente y no es invariante al origen de la escala.
La fuente trabaja en kelvin y aqui tambien, igual que el codigo de GEE. Nunca
mezclar con umbrales de trabajos que lo aplican en grados Celsius.

Salida: utfvi_urbano_multiciudad.csv (una fila por ciudad y ano).
REANUDABLE: relee el CSV y salta lo ya medido, porque el SMB del NAS se cae.

Uso:
    python build_utfvi_urbano.py [--ciudad iquitos] [--rehacer]
"""
import csv
import io
import os
import sys
from typing import Dict, List, Optional

import numpy as np
import rasterio

import config

CSV_SALIDA = "utfvi_urbano_multiciudad.csv"
CERO_ABS = 273.15


def campos() -> List[str]:
    f = ["ciudad", "anio", "px_aoi", "px_imp",
         "media_aoi_C", "media_imp_C", "coincide_raster"]
    f += ["aoi_c%d" % c for c, *_ in config.UTFVI_CLASSES]
    f += ["urb_c%d" % c for c, *_ in config.UTFVI_CLASSES]
    return f


def clasifica(idx: np.ndarray) -> np.ndarray:
    """Clases 1-6 de la Tabla 1 de Zhang; 0 donde no hay indice."""
    out = np.zeros(idx.shape, dtype="uint8")
    for c, _lab, lo, hi in config.UTFVI_CLASSES:
        out[(idx >= lo) & (idx < hi)] = c
    return out


def _lee(fp: str, banda: int = 1):
    with rasterio.open(fp) as ds:
        a = ds.read(banda).astype("float64")
        nd = ds.nodata
    if nd is not None:
        a = np.where(a == nd, np.nan, a)
    return a


def mide(ciudad: str, anio: int) -> Optional[Dict]:
    d = os.path.join(config.OUTPUT_DIR, ciudad, str(anio))
    f_lst = os.path.join(d, "LST_landsat_%d.tif" % anio)
    f_msk = os.path.join(d, "mask_impermeable_mb_%d.tif" % anio)
    if not (os.path.exists(f_lst) and os.path.exists(f_msk)):
        return None

    lst_c = _lee(f_lst)
    msk = _lee(f_msk)
    if msk.shape != lst_c.shape:
        # La otra mascara del directorio va a 10 m y no cuadra con la rejilla
        # de la LST; no se remuestrea aqui, se deja constancia y se omite.
        print("   %s %d mascara %s != LST %s, se omite"
              % (ciudad, anio, msk.shape, lst_c.shape))
        return None

    val = np.isfinite(lst_c)
    imp = val & (msk == 1)
    if not val.any() or not imp.any():
        return None

    lst_k = lst_c + CERO_ABS
    media_aoi = float(np.nanmean(lst_k[val]))
    media_imp = float(np.nanmean(lst_k[imp]))

    idx_aoi = (lst_k - media_aoi) / media_aoi
    idx_urb = (lst_k - media_imp) / media_imp
    cls_aoi = clasifica(np.where(val, idx_aoi, np.nan))
    cls_urb = clasifica(np.where(imp, idx_urb, np.nan))

    fila = {"ciudad": ciudad, "anio": anio,
            "px_aoi": int(val.sum()), "px_imp": int(imp.sum()),
            "media_aoi_C": round(media_aoi - CERO_ABS, 3),
            "media_imp_C": round(media_imp - CERO_ABS, 3),
            "coincide_raster": ""}
    n = float(imp.sum())
    for c, _lab, _lo, _hi in config.UTFVI_CLASSES:
        fila["aoi_c%d" % c] = round(float((cls_aoi[imp] == c).sum()) / n, 6)
        fila["urb_c%d" % c] = round(float((cls_urb[imp] == c).sum()) / n, 6)

    # Control: la variante del AOI tiene que reproducir el raster publicado.
    f_ut = os.path.join(d, "UTFVI_%d.tif" % anio)
    if os.path.exists(f_ut):
        try:
            with rasterio.open(f_ut) as ds:
                pub = ds.read(2) if ds.count >= 2 else None
            if pub is not None and pub.shape == cls_aoi.shape:
                fila["coincide_raster"] = round(
                    float((pub[imp] == cls_aoi[imp]).sum()) / n, 6)
        except Exception as e:                                   # noqa: BLE001
            print("   %s %d raster publicado ilegible: %s"
                  % (ciudad, anio, str(e)[:70]))
    return fila


def hechas(fp: str) -> set:
    if not os.path.exists(fp):
        return set()
    with io.open(fp, encoding="utf-8") as f:
        return {(r["ciudad"], int(r["anio"])) for r in csv.DictReader(f)
                if r.get("anio", "").isdigit()}


def anios_de(ciudad: str) -> List[int]:
    d = os.path.join(config.OUTPUT_DIR, ciudad)
    if not os.path.isdir(d):
        return []
    return sorted(int(n) for n in os.listdir(d)
                  if n.isdigit() and len(n) == 4
                  and os.path.isdir(os.path.join(d, n)))


def main() -> int:
    # Universo MEDIDO (config.ciudades_analizadas): este producto se cita
    # como resultado, de modo que no puede incluir una ciudad sin ningun
    # ano util. Ver la nota de ciudades_analizadas en config.py.
    ciudades = config.ciudades_analizadas("resumen_anual.csv")
    if "--ciudad" in sys.argv:
        ciudades = [sys.argv[sys.argv.index("--ciudad") + 1]]
    fp = os.path.join(config.OUTPUT_DIR, CSV_SALIDA)
    if "--rehacer" in sys.argv and os.path.exists(fp):
        os.remove(fp)
    ya = hechas(fp)
    nuevo = not os.path.exists(fp)

    with io.open(fp, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos())
        if nuevo:
            w.writeheader()
            f.flush()
        for ciudad in ciudades:
            aa = [a for a in anios_de(ciudad) if (ciudad, a) not in ya]
            if not aa:
                continue
            print("%s: %d anos por medir" % (ciudad, len(aa)))
            for a in aa:
                fila = mide(ciudad, a)
                if fila is None:
                    continue
                w.writerow(fila)
                f.flush()
    print("->", fp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
