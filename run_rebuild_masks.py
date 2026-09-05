"""Regenera SOLO las máscaras fijas (urbano_max + bosque_ref_fijo) de una ciudad.

Se usa cuando cambia la REGLA de la máscara pero no los datos térmicos: p. ej. al
adoptar la referencia de valle seco (vegetación leñosa nativa, §4.4) en Jaén y
Bagua Grande. Evita relanzar toda la FASE 1 (que re-descargaría la LST de 41 años):
las series anuales se recomputan después en local con `build_dw_series.py` /
`build_mapbiomas_series.py`, que reutilizan la LST ya descargada.

Hace copia de seguridad de las máscaras anteriores (sufijo `.prev`) para poder
comparar el efecto del cambio.

Uso:
    python run_rebuild_masks.py --ciudades jaen bagua_grande
"""

from __future__ import annotations

import argparse
import functools
import os
import shutil
import types

import config
import run_pilot_iquitos as P
from suhi_gee import gee_common as gc

print = functools.partial(print, flush=True)


def _backup(fp):
    if os.path.exists(fp) and not os.path.exists(fp + ".prev"):
        shutil.copy2(fp, fp + ".prev")


def _area_ha(fp):
    try:
        import numpy as np
        import rasterio
        with rasterio.open(fp) as d:
            a = d.read(1)
            px = abs(d.transform.a * d.transform.e)
        return round(float((a > 0).sum()) * px / 1e4, 1)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+", required=True)
    args = ap.parse_args()

    gc.init_ee()
    for city in args.ciudades:
        aoi = gc.load_aoi(city)
        out_root = config.city_output_dir(city)
        bos = os.path.join(out_root, "mask_bosque_ref_fijo.tif")
        urb = os.path.join(out_root, "mask_urbano_max.tif")
        antes = {"bosque_ref_ha": _area_ha(bos), "urbano_max_ha": _area_ha(urb)}
        _backup(bos); _backup(urb)

        regla = ("lenosa nativa trees+shrub>%.1f (valle seco)"
                 % config.DW_DRY_VALLEY_WOODY_THRESH) if city in config.DRY_VALLEY_CITIES \
            else "bosque humedo TREES>%.1f" % config.DW_TREES_THRESH
        print(f"\n=== {city} — regla de referencia: {regla} ===")
        print(f"  antes: bosque_ref={antes['bosque_ref_ha']} ha, "
              f"urbano_max={antes['urbano_max_ha']} ha")

        P.prepare_fixed_masks(city, aoi, out_root,
                              types.SimpleNamespace(rebuild_masks=True))

        despues = {"bosque_ref_ha": _area_ha(bos), "urbano_max_ha": _area_ha(urb)}
        print(f"  despues: bosque_ref={despues['bosque_ref_ha']} ha, "
              f"urbano_max={despues['urbano_max_ha']} ha")
        if antes["bosque_ref_ha"] and despues["bosque_ref_ha"]:
            f = despues["bosque_ref_ha"] / antes["bosque_ref_ha"]
            print(f"  referencia de bosque x{f:.1f}")


if __name__ == "__main__":
    main()
