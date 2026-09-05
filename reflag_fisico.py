"""Re-evalua el flag de PLAUSIBILIDAD FISICA (descartado_fisica) desde el reporte
ya calculado, aplicando el umbral de LST de bosque AJUSTADO POR ALTITUD de la
ciudad (config.ref_lst_min_plausible). NO recomputa SUHI ni re-descarga rasters:
el flag fisico depende solo de valores ya guardados en reporte_calidad.json
(ref_forest_median_C, A_expansion, coberturas, n_escenas), asi que reusar esos
numeros es 100% fiel a la corrida original (SUHI de anos DW basada en impermeable_t)
y evita el desperdicio de re-bajar productos.

Motivo: el umbral fisico base (27 C) es de TIERRA BAJA; en ciudades andinas /
de altura (Chachapoyas ~2300 m, La Merced) el bosque es genuinamente mas frio por
el gradiente ambiental y el umbral fijo descartaba TODA la serie valida. Ver
config.ref_lst_min_plausible y METODOLOGIA_GEE_variante.md.

Uso:
    python reflag_fisico.py --ciudad chachapoyas
    python reflag_fisico.py --ciudad chachapoyas la_merced
"""

from __future__ import annotations

import argparse
import json
import os

import config
from suhi_gee import gee_common as gc
from suhi_gee import dynamicworld as DW
from suhi_gee import report as R


def reflag_ciudad(ciudad: str) -> None:
    out_root = config.city_output_dir(ciudad)
    jpath = os.path.join(out_root, "reporte_calidad.json")
    if not os.path.exists(jpath):
        print(f"[{ciudad}] sin reporte_calidad.json -> se omite")
        return

    aoi = gc.load_aoi(ciudad)
    elev_m = DW.city_ref_elev(aoi)
    ref_min_c = config.ref_lst_min_plausible(elev_m)
    print(f"[{ciudad}] elevacion AOI mediana {elev_m:.0f} m -> umbral ref_bosque >= "
          f"{ref_min_c:.1f} C (base {config.REF_LST_MIN_PLAUSIBLE_C:.0f} C)")

    with open(jpath, encoding="utf-8") as f:
        anios = json.load(f).get("anios", [])

    cambios = []
    for y in anios:
        old = y.get("flag_calidad")
        if old == "sin_escenas":            # no fisico: se preserva tal cual
            continue
        suhi = y.get("suhi")
        cov_u = y.get("cobertura_urbano") or 0.0
        cov_f = y.get("cobertura_bosque") or 0.0
        n = y.get("n_escenas_landsat") or 0
        new = R.quality_flag(cov_u, cov_f, n, suhi, ref_min_c=ref_min_c)
        if new != old:
            ref = (suhi or {}).get("ref_forest_median_C")
            cambios.append((y["anio"], old, new, ref))
            y["flag_calidad"] = new

    # write_reports fusiona con el JSON previo (anios nuevos reemplazan) y preserva
    # el inventario de escenas desde el CSV; pasar {} de inventario no lo borra.
    R.write_reports(ciudad, out_root, anios, {}, elev_m=elev_m, ref_min_c=ref_min_c)

    print(f"[{ciudad}] {len(cambios)} anios reclasificados:")
    for anio, old, new, ref in cambios:
        rtxt = f"{ref:.1f} C" if isinstance(ref, (int, float)) else "NA"
        print(f"    {anio}: {str(old):>22s} -> {str(new):<12s} (ref_bosque {rtxt})")
    pub = sum(1 for y in anios if y.get("flag_calidad") in ("publicable", "valido"))
    print(f"[{ciudad}] ahora {pub} anios utilizables (publicable/valido) de {len(anios)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", nargs="+", required=True)
    opts = ap.parse_args()
    gc.init_ee()
    for c in opts.ciudad:
        reflag_ciudad(c)


if __name__ == "__main__":
    main()
