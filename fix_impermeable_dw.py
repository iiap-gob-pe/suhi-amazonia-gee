"""Reproceso LIGERO: recalcula el SUHI de los años Dynamic World (2016-2025) usando
impermeable_t (numerador físico §1.4.4) en vez de urbano_t rellena, SIN re-bajar los
productos pesados (reutiliza LST_landsat, mb/dw_label, máscaras fijas ya en disco).

Idéntico a un reproceso completo para el SUHI: la LST anual es determinista (ya en
disco = re-bajada), impermeable se deriva igual, y las máscaras fijas no cambian.
Solo baja de GEE la máscara built>0.3 (pequeña, 10 m del área urbana).

Actualiza en cada ciudad:
  - mask_impermeable_<año>.tif  (nuevo)
  - SUHI_A_expansion_C / SUHI_C_expansion_C en resumen_anual.csv (recalculados)
  - reporte_calidad.json (SUHI de los años DW)

Uso:
    python fix_impermeable_dw.py --ciudad iquitos              # una ciudad
    python fix_impermeable_dw.py --ciudad iquitos --year 2020  # un año (validación)
    python fix_impermeable_dw.py --todas
"""

from __future__ import annotations

import argparse
import csv
import json
import os

import config
from suhi_gee import gee_common as gc
from suhi_gee import dynamicworld as DW
from suhi_gee import postproc as PP


def _ya_es_dw(fp, tol=0.51):
    """True si mask_impermeable_<ano> ya esta en la rejilla de 10 m de Dynamic
    World. Sirve para reanudar: la version pisada por la serie MapBiomas esta a
    30 m, asi que la resolucion del raster distingue una de otra sin recalcular."""
    if not os.path.exists(fp):
        return False
    try:
        import rasterio
        with rasterio.open(fp) as d:
            return abs(abs(d.transform.a) - config.SCALE_DW) <= tol
    except Exception:                                   # noqa: BLE001
        return False


def reproc_city(ciudad, year_filter=None, verbose=True, solo_mascaras=False,
                saltar_hechas=False):
    """solo_mascaras: regenera mask_impermeable_<ano> y NO toca resumen_anual.csv
    ni reporte_calidad.json. Se usa cuando la serie se recomputa despues aguas
    abajo (cierre_reproceso.py) y aqui solo hace falta restaurar la mascara."""
    out_root = config.city_output_dir(ciudad)
    aoi = gc.load_aoi(ciudad)
    urbmax = os.path.join(out_root, "mask_urbano_max.tif")
    bos = os.path.join(out_root, "mask_bosque_ref_fijo.tif")
    if not (os.path.exists(urbmax) and os.path.exists(bos)):
        print(f"  {ciudad}: faltan máscaras fijas -> omitido"); return {}
    updates = {}
    y0 = max(config.YEAR_START, 2016)
    for year in range(y0, config.YEAR_END + 1):
        if year_filter and year != year_filter:
            continue
        ydir = os.path.join(out_root, str(year))
        lst = os.path.join(ydir, f"LST_landsat_{year}.tif")
        lab = os.path.join(ydir, f"dw_label_{year}.tif")
        if not os.path.exists(lst):
            continue
        # impermeable = built>0.3 crudo, solo apertura (sin rellenar)
        imp_path = os.path.join(ydir, f"mask_impermeable_{year}.tif")
        if saltar_hechas and _ya_es_dw(imp_path):
            if verbose:
                print(f"  {ciudad} {year}: ya a 10 m -> saltado")
            continue
        urbano_t = DW.urbano_t_mask(aoi, year)
        gc.download_image(urbano_t.unmask(0).rename("impermeable"), aoi, config.SCALE_DW,
                          imp_path, as_byte=True)
        PP.clean_urban_file(imp_path, close_iter=0, fill_holes=False, scale_m=config.SCALE_DW)
        if solo_mascaras:
            if verbose:
                print(f"  {ciudad} {year}: mask_impermeable regenerada (DW 10 m)")
            continue
        lab_use = lab if os.path.exists(lab) else imp_path
        suhi = PP.zonal_suhi(lst, imp_path, urbmax, bos, lab_use)
        updates[year] = suhi
        if verbose:
            print(f"  {ciudad} {year}: A_exp={_r(suhi['A_expansion'])} "
                  f"C_exp={_r(suhi['C_expansion'])} (sobre impermeable) ref={_r(suhi['ref_forest_median_C'])}")
    _update_csv(out_root, updates)
    _update_json(out_root, updates)
    return updates


def _r(v, nd=2):
    try: return round(float(v), nd)
    except (TypeError, ValueError): return None


def _update_csv(out_root, updates):
    fp = os.path.join(out_root, "resumen_anual.csv")
    if not os.path.exists(fp) or not updates:
        return
    rows = list(csv.DictReader(open(fp, encoding="utf-8")))
    hdr = rows[0].keys() if rows else []
    for r in rows:
        y = int(r["anio"])
        if y in updates and updates[y].get("A_expansion") is not None:
            r["SUHI_A_expansion_C"] = _r(updates[y]["A_expansion"], 3)
            r["SUHI_C_expansion_C"] = _r(updates[y]["C_expansion"], 3)
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(hdr))
        w.writeheader(); w.writerows(rows)


def _update_json(out_root, updates):
    fp = os.path.join(out_root, "reporte_calidad.json")
    if not os.path.exists(fp) or not updates:
        return
    rep = json.load(open(fp, encoding="utf-8"))
    for y in rep.get("anios", []):
        yr = int(y["anio"])
        if yr in updates:
            y["suhi"] = updates[yr]
    json.dump(rep, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default="iquitos")
    ap.add_argument("--year", type=int, default=None)
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--solo-mascaras", action="store_true",
                    help="regenera mask_impermeable_<ano> sin tocar CSV/JSON")
    ap.add_argument("--saltar-hechas", action="store_true",
                    help="reanudable: omite los anos cuya mascara ya esta a 10 m")
    args = ap.parse_args()
    gc.init_ee()
    if args.todas:
        from run_todas_ciudades import TODAS
        fallos = []
        for c in TODAS:
            print(f"=== {c} ===", flush=True)
            # Una caida de red en una ciudad no debe tirar el reproceso entero:
            # se anota y se sigue; al final se listan las que hay que repetir.
            try:
                reproc_city(c, solo_mascaras=args.solo_mascaras,
                            saltar_hechas=args.saltar_hechas)
            except Exception as e:                      # noqa: BLE001
                fallos.append(c)
                print(f"  {c}: FALLO {type(e).__name__}: {e}", flush=True)
        if fallos:
            print(f"\nciudades con fallo (repetir con --saltar-hechas): {fallos}",
                  flush=True)
            raise SystemExit(1)
    else:
        reproc_city(args.ciudad, args.year, solo_mascaras=args.solo_mascaras,
                    saltar_hechas=args.saltar_hechas)


if __name__ == "__main__":
    main()
