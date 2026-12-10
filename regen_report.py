"""Regenera los reportes (JSON/CSV/MD) desde los productos ya descargados, sin
volver a bajar rasters. Recalcula SUHI y cobertura localmente sobre cada anio
disponible y reconstruye el inventario de escenas desde GEE.

Uso: python regen_report.py [--ciudad iquitos]
"""

from __future__ import annotations

import argparse
import os

import config
from suhi_gee import gee_common as gc
from suhi_gee import landsat as L
from suhi_gee import dynamicworld as DW
from suhi_gee import postproc as PP
from suhi_gee import report as R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default="iquitos")
    opts = ap.parse_args()
    gc.init_ee()
    ciudad = opts.ciudad
    out_root = config.city_output_dir(ciudad)
    aoi = gc.load_aoi(ciudad)

    # Mascaras fijas MapBiomas (config, 2026-12-09), no las de Dynamic World.
    urbmax_path = os.path.join(out_root, config.MASK_URBANO_MAX)
    bos_path = os.path.join(out_root, config.MASK_BOSQUE_REF_FIJO)

    elev_m = DW.city_ref_elev(aoi)
    ref_min_c = config.ref_lst_min_plausible(elev_m)
    print(f"Elevacion AOI mediana {elev_m:.0f} m -> umbral fisico ref_bosque >= "
          f"{ref_min_c:.1f} C (base {config.REF_LST_MIN_PLAUSIBLE_C:.0f} C)")

    years = sorted(int(d) for d in os.listdir(out_root)
                   if d.isdigit() and os.path.isdir(os.path.join(out_root, d)))
    per_year, inventory = [], {}
    for year in years:
        ydir = os.path.join(out_root, str(year))
        use_dw = year >= 2016
        lst_path = os.path.join(ydir, f"LST_landsat_{year}.tif")
        urb_path = os.path.join(ydir, f"mask_urbano_t_{year}.tif")
        lab_path = os.path.join(
            ydir, f"dw_label_{year}.tif" if use_dw else f"mb_label_{year}.tif")
        if not all(os.path.exists(p) for p in [lst_path, urb_path, lab_path]):
            print(f"  {year}: incompleto, se omite")
            continue

        if year < 2013:
            sensors = ["L5", "L7"]
        elif year == 2013:
            sensors = ["L5", "L7", "L8"]
        else:
            sensors = ["L8", "L9"]
        inv = L.scene_inventory(aoi, year, sensors)
        inventory[year] = inv

        cov_u = PP.coverage_local(lst_path, urb_path)
        cov_f = PP.coverage_local(lst_path, bos_path)
        suhi = PP.zonal_suhi(lst_path, urb_path, urbmax_path, bos_path, lab_path,
                             label_names=None if use_dw else config.MB_NAMES)
        per_year.append({
            "anio": year,
            "n_escenas_landsat": len(inv),
            "cobertura_urbano": cov_u,
            "cobertura_bosque": cov_f,
            "flag_calidad": R.quality_flag(cov_u, cov_f, len(inv), suhi, ref_min_c=ref_min_c),
            "suhi": suhi,
            "fuente_mascara_urbana": "dynamic_world" if use_dw else "mapbiomas_c4",
        })
        print(f"  {year}: SUHI A={suhi['A_expansion']:.2f} C={suhi['C_expansion']:.2f} "
              f"ref={suhi['ref_forest_median_C']:.2f} cob_u={cov_u:.2f} cob_f={cov_f:.2f}")

    R.write_reports(ciudad, out_root, per_year, inventory, elev_m=elev_m, ref_min_c=ref_min_c)
    print(f"Reportes regenerados en {out_root} ({len(per_year)} anios)")


if __name__ == "__main__":
    main()
