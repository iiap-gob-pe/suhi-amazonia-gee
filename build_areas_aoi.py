# -*- coding: utf-8 -*-
"""CUANTO MIDE CADA COSA: el AOI, el bosque de referencia y el impermeable.

Las cifras de SUHI se leen mal sin saber sobre que superficie estan medidas: un
bosque de referencia de 100 000 ha y un dominio urbano de 3 000 ha no dan la
misma confianza que 500 y 200. Este producto mide las tres superficies
directamente de las MASCARAS que usa el calculo, contando pixeles, en vez de
tomarlas de una tabla de cobertura anual:

  AOI                  todo el dominio con dato de la mascara
  bosque_ref_fijo      la referencia natural, fija en todo el periodo (§4)
  impermeable_max      la union de la superficie impermeable de todos los anos,
                       que es el dominio del estimador de PANEL (§5)

Se anaden, del ultimo ano publicable, la superficie impermeable y el bosque de
ese ano, para poder comparar la huella actual con la maxima del periodo.

Salidas:
  areas_aoi.csv          una fila por ciudad
  areas_aoi_FUENTES.json sello de procedencia

Uso:
    python build_areas_aoi.py
"""

from __future__ import annotations

import csv
import functools
import io
import json
import os
import sys

import numpy as np
import rasterio

import config
from procedencia import sello
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

MASCARAS = [("bosque_ref_fijo_ha", config.MASK_BOSQUE_REF_FIJO),
            ("impermeable_max_ha", config.MASK_IMPERMEABLE_MAX)]


def area_mascara(fp):
    """(hectareas de la mascara, hectareas con dato) de un raster binario."""
    if not os.path.isfile(fp):
        return None, None
    with rasterio.open(fp) as src:
        a = src.read(1)
        px_ha = abs(src.transform.a * src.transform.e) / 10000.0
        con_dato = np.ones(a.shape, dtype=bool)
        if src.nodata is not None:
            con_dato &= (a != src.nodata)
        if a.dtype.kind == "f":
            con_dato &= np.isfinite(a)
        return float((a[con_dato] > 0).sum() * px_ha), float(con_dato.sum() * px_ha)


def ultimo_anio(city):
    """Ultima fila de drivers_cobertura.csv: impermeable y bosque de ese ano."""
    fp = os.path.join(config.city_output_dir(city), "drivers_cobertura.csv")
    if not os.path.isfile(fp):
        return {}
    filas = list(csv.DictReader(io.open(fp, encoding="utf-8")))
    if not filas:
        return {}
    r = filas[-1]

    def f(k):
        try:
            return float(r[k])
        except (TypeError, ValueError, KeyError):
            return None

    return {"anio_ultimo": r.get("anio"), "impermeable_ultimo_ha": f("impermeable_ha"),
            "bosque_aoi_ultimo_ha": f("bosque_ha"), "aoi_ha_tabla": f("aoi_ha")}


def main():
    filas = []
    for c in TODAS:
        root = config.city_output_dir(c)
        d = {"ciudad": c}
        aoi = None
        for clave, nombre in MASCARAS:
            ha, dominio = area_mascara(os.path.join(root, nombre))
            d[clave] = None if ha is None else round(ha, 1)
            if dominio is not None:
                aoi = dominio if aoi is None else max(aoi, dominio)
        d["aoi_ha"] = None if aoi is None else round(aoi, 1)
        for clave in ("bosque_ref_fijo_ha", "impermeable_max_ha"):
            v = d.get(clave)
            d[clave.replace("_ha", "_pct_aoi")] = (
                None if (v is None or not aoi) else round(100.0 * v / aoi, 2))
        d.update(ultimo_anio(c))
        filas.append(d)
        print(f"  [{c:18}] AOI {d['aoi_ha'] or 0:>9,.0f} ha · bosque ref "
              f"{d['bosque_ref_fijo_ha'] or 0:>9,.0f} ha "
              f"({d.get('bosque_ref_fijo_pct_aoi') or 0:>5.1f} %) · impermeable "
              f"{d['impermeable_max_ha'] or 0:>8,.0f} ha "
              f"({d.get('impermeable_max_pct_aoi') or 0:>4.1f} %)")

    root = config.OUTPUT_DIR
    cols = ["ciudad", "aoi_ha", "bosque_ref_fijo_ha", "bosque_ref_fijo_pct_aoi",
            "impermeable_max_ha", "impermeable_max_pct_aoi", "anio_ultimo",
            "impermeable_ultimo_ha", "bosque_aoi_ultimo_ha", "aoi_ha_tabla"]
    with io.open(os.path.join(root, "areas_aoi.csv"), "w", newline="",
                 encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(filas)

    doc = {"producto": "superficie del AOI, del bosque de referencia y del "
                       "dominio impermeable, medida sobre las mascaras",
           "n_ciudades": len(filas),
           "mascaras": {k: v for k, v in MASCARAS},
           "nota": ("el AOI se toma como el numero de pixeles CON DATO de las "
                    "mascaras de 30 m; la columna aoi_ha_tabla es el AOI que "
                    "declara drivers_cobertura.csv y sirve de comprobacion cruzada"),
           "filas": filas}
    doc.update(sello("build_areas_aoi.py", argv=sys.argv))
    with io.open(os.path.join(root, "areas_aoi_FUENTES.json"), "w",
                 encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(filas)} ciudades -> {root}")


if __name__ == "__main__":
    main()
