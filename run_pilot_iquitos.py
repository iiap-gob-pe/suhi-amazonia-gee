"""Orquestador del caso piloto: Iquitos.

Variante GEE del protocolo SUHI Amazonia v4.5/v4.6: procesa en Google Earth
Engine todas las fuentes satelitales del AOI de interes y DESCARGA solo los
productos recortados (LST, RGB, indices, Dynamic World, MODIS, SUHI, UTFVI),
mas un reporte de trazabilidad y calidad. Sin componentes de IA.

Uso:
    python run_pilot_iquitos.py                 # rango de anios de config.py
    python run_pilot_iquitos.py --years 2020 2024
    python run_pilot_iquitos.py --no-sentinel --no-modis   # productos selectivos
"""

from __future__ import annotations

import argparse
import os
import shutil
import time
import traceback
from typing import Dict, List

import ee

import config
from suhi_gee import gee_common as gc
from suhi_gee import landsat as L
from suhi_gee import modis as M
from suhi_gee import sentinel as S
from suhi_gee import dynamicworld as DW
from suhi_gee import mapbiomas as MB
from suhi_gee import suhi as SUHI
from suhi_gee import postproc as PP
from suhi_gee import report as R


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def _f(v):
    return f"{v:.2f}" if isinstance(v, (int, float)) else "NA"


def landsat_sensors_for(year: int, historic: bool) -> List[str]:
    sensors = ["L8", "L9"]
    if historic and year < 2013:
        sensors = ["L5", "L7"]
    elif historic and year <= 2013:
        sensors = ["L5", "L7", "L8"]
    return sensors


def prepare_fixed_masks(ciudad: str, aoi: ee.Geometry, out_root: str, opts) -> Dict:
    """Calcula, descarga (teselado) y limpia una sola vez las mascaras FIJAS del
    periodo: urbano_max (union temporal) y bosque_ref_fijo (referencia natural).
    Devuelve rutas y estadistica de limpieza.
    """
    subregion = config.CITY_SUBREGION.get(ciudad, config.DEFAULT_SUBREGION)
    dry_months = config.DRY_SEASON_MONTHS[subregion]
    y0 = max(config.YEAR_START, 2015)
    log(f"Mascaras fijas del periodo {y0}-{config.YEAR_END} (subregion {subregion}, "
        f"seca={dry_months})...")
    urbmax_path = os.path.join(out_root, "mask_urbano_max.tif")
    bos_path = os.path.join(out_root, "mask_bosque_ref_fijo.tif")

    # Reutilizar si ya existen (son fijas del periodo; evita recomputo de ~17 min
    # y el bloqueo de archivo si estan abiertas en QGIS). Usar --rebuild-masks
    # para forzar el recomputo.
    if not opts.rebuild_masks and os.path.exists(urbmax_path) and os.path.exists(bos_path):
        log("  mascaras fijas ya existen -> se reutilizan (usar --rebuild-masks para recomputar)")
        return {"urbmax_path": urbmax_path, "bos_path": bos_path,
                "dry_months": dry_months, "reutilizadas": True}

    urbano_max, bosque_ref = DW.build_fixed_masks(aoi, y0, config.YEAR_END, dry_months,
                                                  city=ciudad)
    # min_grid alto: son compuestos multianuales pesados -> teselar el computo
    gc.download_image(urbano_max.unmask(0).rename("urbano_max"), aoi, config.SCALE_DW,
                      urbmax_path, as_byte=True, min_grid=3)
    # bosque_ref a 30 m (region amplia; compuesto seco multianual ~9x mas liviano)
    gc.download_image(bosque_ref.unmask(0).rename("bosque_ref"), aoi, config.SCALE_REF_M,
                      bos_path, as_byte=True, min_grid=2)
    # limpieza local: urbano_max sin huecos; bosque_ref con anillo de 500 m excluido
    cmax = PP.clean_urban_file(urbmax_path)
    edge = PP.apply_edge_exclusion(bos_path, urbmax_path, scale_m=config.SCALE_REF_M)
    log(f"  urbano_max: {cmax['area_ha']} ha ({cmax['componentes_despues']} comp, "
        f"huecos {cmax['huecos_px_antes']}->{cmax['huecos_px_despues']} px)")
    log(f"  bosque_ref: {edge['area_ha']} ha (anillo 500 m excluido)")
    return {"urbmax_path": urbmax_path, "bos_path": bos_path,
            "limpieza_urbano_max": cmax, "bosque_ref": edge, "dry_months": dry_months}


def process_year(ciudad: str, aoi: ee.Geometry, year: int, out_root: str,
                 fixed: Dict, opts, ref_min_c: float = None) -> Dict:
    log(f"=== {ciudad} {year} ===")
    ydir = os.path.join(out_root, str(year))
    os.makedirs(ydir, exist_ok=True)
    result: Dict = {"anio": year}

    sensors = landsat_sensors_for(year, config.INCLUDE_HISTORIC_L57)
    urbmax_path, bos_path = fixed["urbmax_path"], fixed["bos_path"]

    # Fuente de la mascara urbana anual: Dynamic World desde 2016; MapBiomas
    # Peru C4 para el historico. Las mascaras FIJAS (urbano_max panel y
    # bosque_ref_fijo, derivadas de DW 2016-2025) se comparten en toda la serie.
    use_dw = year >= 2016
    result["fuente_mascara_urbana"] = "dynamic_world" if use_dw else "mapbiomas_c4"

    # --- Inventario de escenas (trazabilidad) ---
    inv = L.scene_inventory(aoi, year, sensors)
    result["n_escenas_landsat"] = len(inv)
    log(f"  escenas Landsat utiles ({'+'.join(sensors)}): {len(inv)}")

    # --- Producto 1: LST Landsat + indices + RGB ---
    # cribado por escena activo (descarta veladas por nube fina ANTES de componer),
    # con el umbral de mediana ajustado a la altitud de la ciudad
    col = L.collection(aoi, year, sensors, elev_m=config.city_elev_m(ciudad))

    # Si el cribado rechaza TODAS las escenas del año, la coleccion queda vacia y
    # el compuesto no tiene bandas. No es un fallo: es el resultado -no hay ni una
    # escena limpia-, y hay que registrarlo como tal en vez de dejar que reviente
    # (o peor, conservar el valor contaminado de una corrida anterior).
    n_ok = col.size().getInfo()
    result["n_escenas_cribadas"] = n_ok
    if n_ok == 0:
        log(f"  cribado: 0 de {len(inv)} escenas superan el control fisico "
            f"-> año sin dato utilizable")
        result.update(flag_calidad="sin_escenas_utiles", suhi=None,
                      cobertura_urbano=None, cobertura_bosque=None)
        return result, inv
    if n_ok < len(inv):
        log(f"  cribado: {n_ok} de {len(inv)} escenas superan el control fisico")

    comp = L.annual_composite(col, aoi)

    # --- Producto 4 + mascara urbana del anio ---
    if use_dw:
        urbano_t = DW.urbano_t_mask(aoi, year)
        dw_comp = DW.dw_composite(aoi, year)
        scale_urb = config.SCALE_DW
        lab_names = None                      # leyenda DW (por defecto)
        lab_file = f"dw_label_{year}.tif"
    else:
        urbano_t = MB.urbano_t_mask(aoi, year)
        dw_comp = None
        scale_urb = config.SCALE_MAPBIOMAS
        lab_names = config.MB_NAMES
        lab_file = f"mb_label_{year}.tif"

    # UTFVI (server-side, no requiere mascara)
    ut = SUHI.utfvi(comp, aoi) if len(inv) >= config.MIN_SCENES_YEAR else None

    if opts.stats_only:
        result["suhi"] = None
        return result, inv

    # --- Descargas (solo productos, recortados al AOI) ---
    log("  descargando productos...")
    urb_path = os.path.join(ydir, f"mask_urbano_t_{year}.tif")
    lab_path = os.path.join(ydir, lab_file)
    gc.download_image(urbano_t.unmask(0).rename("urbano_t"), aoi, scale_urb,
                      urb_path, as_byte=True)
    if use_dw:
        gc.download_image(dw_comp.select("label_median"), aoi, scale_urb,
                          lab_path, as_byte=True)
        # label MapBiomas tambien en anos modernos (armonizacion de fuentes)
        mb_extra = os.path.join(ydir, f"mb_label_{year}.tif")
        if MB.available(year) and not os.path.exists(mb_extra):
            gc.download_image(MB.mb_label(aoi, year), aoi, config.SCALE_MAPBIOMAS,
                              mb_extra, as_byte=True)
    else:
        gc.download_image(MB.mb_label(aoi, year), aoi, scale_urb,
                          lab_path, as_byte=True)

    # --- impermeable_t (numerador FISICO de la SUHI, §1.4.4) para anos DW ---
    # impermeable_t = built>0.3 con SOLO apertura (quita speckle), SIN rellenar
    # huecos: es la superficie impermeable real. urbano_t (rellena) es el dominio.
    # Antes se calculaba la SUHI sobre urbano_t rellena -> subestimaba ~0.5 C.
    # Para anos historicos (MapBiomas) el impermeable lo genera build_mapbiomas_series.
    imp_path = None
    if use_dw:
        imp_path = os.path.join(ydir, f"mask_impermeable_{year}.tif")
        shutil.copyfile(urb_path, imp_path)   # copia el raw built>0.3 antes de rellenar

    # --- Limpieza morfologica local de urbano_t (poligonos sin huecos = dominio) ---
    cu = PP.clean_urban_file(urb_path, scale_m=scale_urb)
    result["limpieza_urbano_t"] = cu
    log(f"  urbano_t limpio: {cu['componentes_antes']}->{cu['componentes_despues']} comp, "
        f"huecos {cu['huecos_px_antes']}->{cu['huecos_px_despues']} px, {cu['area_ha']} ha")
    if imp_path:
        ci = PP.clean_urban_file(imp_path, close_iter=0, fill_holes=False, scale_m=scale_urb)
        log(f"  impermeable_t (sin rellenar): {ci['area_ha']} ha (numerador SUHI)")

    if len(inv) == 0:
        log("  sin escenas Landsat utiles -> solo mascara/label del anio")
        result["flag_calidad"] = "sin_escenas"
        result["suhi"] = None
        return result, inv

    lst_path = os.path.join(ydir, f"LST_landsat_{year}.tif")
    gc.download_image(comp.select("LST_C"), aoi, config.SCALE_LANDSAT, lst_path)
    gc.download_image(comp.select("LST_p90"), aoi, config.SCALE_LANDSAT,
                      os.path.join(ydir, f"LST_p90_landsat_{year}.tif"))
    gc.download_image(comp.select("count"), aoi, config.SCALE_LANDSAT,
                      os.path.join(ydir, f"LST_count_{year}.tif"))
    gc.download_image(comp.select(["red", "green", "blue"]), aoi, config.SCALE_LANDSAT,
                      os.path.join(ydir, f"RGB_landsat_{year}.tif"))
    gc.download_image(comp.select(["nir", "red_fcc", "green_fcc"]), aoi,
                      config.SCALE_LANDSAT, os.path.join(ydir, f"FCC_landsat_{year}.tif"))
    gc.download_image(comp.select(["NDVI", "NDBI", "NDWI", "BSI", "Albedo"]), aoi,
                      config.SCALE_LANDSAT, os.path.join(ydir, f"indices_landsat_{year}.tif"))

    # --- Cobertura de bosque_ref (local, sobre LST descargada) ---
    result["cobertura_bosque"] = PP.coverage_local(lst_path, bos_path)
    result["cobertura_urbano"] = PP.coverage_local(lst_path, urb_path)

    # --- Producto 6: SUHI local. Numerador = impermeable_t (§1.4.4) en anos DW;
    # urbano_t (dominio) solo para anos historicos (MapBiomas lo corrige aparte). ---
    suhi_num_path = imp_path if imp_path else urb_path
    if len(inv) >= config.MIN_SCENES_YEAR:
        vals = PP.zonal_suhi(lst_path, suhi_num_path, urbmax_path, bos_path, lab_path,
                             label_names=lab_names)
        result["suhi"] = vals
        result["flag_calidad"] = R.quality_flag(
            result["cobertura_urbano"], result["cobertura_bosque"], len(inv), vals,
            ref_min_c=ref_min_c, suhi_min_c=config.suhi_min_plausible(ciudad))
        log(f"  SUHI A_exp={_f(vals['A_expansion'])} C_exp={_f(vals['C_expansion'])} "
            f"ref={_f(vals['ref_forest_median_C'])} C")
        if vals["ref_forest_median_C"] is not None:
            PP.write_anomaly(lst_path, vals["ref_forest_median_C"],
                             os.path.join(ydir, f"SUHI_anomalia_{year}.tif"))
    else:
        log("  SUHI omitido (escenas < minimo)")
        result["suhi"] = None
        result["flag_calidad"] = R.quality_flag(
            result["cobertura_urbano"], result["cobertura_bosque"], len(inv),
            ref_min_c=ref_min_c)

    if ut is not None:
        gc.download_image(ut, aoi, config.SCALE_LANDSAT,
                          os.path.join(ydir, f"UTFVI_{year}.tif"))

    # MODIS Terra/Aqua solo existe desde 2000/2002
    if not opts.no_modis and year >= 2000:
        try:
            md = M.annual_daynight(aoi, year)
            gc.download_image(md.select(["LST_day", "LST_night", "LST_amp"]),
                              aoi.buffer(config.MODIS_BUFFER_M), config.SCALE_MODIS,
                              os.path.join(ydir, f"LST_modis_daynight_{year}.tif"))
        except Exception as e:
            log(f"  MODIS fallo: {e}")

    if not opts.no_sentinel and year >= 2016:
        try:
            s2 = S.annual_composite(aoi, year)
            gc.download_image(s2.select(["red", "green", "blue"]), aoi, config.SCALE_S2,
                              os.path.join(ydir, f"RGB_sentinel2_{year}.tif"))
        except Exception as e:
            log(f"  Sentinel-2 fallo: {e}")

    return result, inv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default="iquitos")
    ap.add_argument("--years", nargs=2, type=int, metavar=("START", "END"))
    ap.add_argument("--no-modis", action="store_true")
    ap.add_argument("--no-sentinel", action="store_true")
    ap.add_argument("--stats-only", action="store_true",
                    help="calcula estadistica/reporte sin descargar rasters")
    ap.add_argument("--rebuild-masks", action="store_true",
                    help="recomputa las mascaras fijas del periodo aunque existan")
    opts = ap.parse_args()

    gc.init_ee()
    ciudad = opts.ciudad
    y0, y1 = (opts.years if opts.years else (config.YEAR_START, config.YEAR_END))

    aoi = gc.load_aoi(ciudad)
    out_root = config.city_output_dir(ciudad)
    os.makedirs(out_root, exist_ok=True)
    log(f"AOI cargado; salida -> {out_root}; anios {y0}-{y1}")

    # Umbral fisico de LST de bosque AJUSTADO POR ALTITUD de la ciudad: el 27 C base
    # es de tierra baja; en ciudades de altura el bosque es genuinamente mas frio.
    elev_m = DW.city_ref_elev(aoi)
    ref_min_c = config.ref_lst_min_plausible(elev_m)
    log(f"Elevacion AOI mediana {elev_m:.0f} m -> umbral fisico ref_bosque >= "
        f"{ref_min_c:.1f} C (base {config.REF_LST_MIN_PLAUSIBLE_C:.0f} C)")

    # Mascaras fijas del periodo: se calculan/descargan/limpian una sola vez.
    fixed = None
    if not opts.stats_only:
        fixed = prepare_fixed_masks(ciudad, aoi, out_root, opts)
    else:
        fixed = {"urbmax_path": None, "bos_path": None}

    per_year: List[Dict] = []
    inventory: Dict[int, List[dict]] = {}
    # El reporte se escribe de forma INCREMENTAL, no solo al final. Una corrida de
    # 41 años dura horas y `write_reports` fusiona con lo previo (es idempotente),
    # asi que persistir cada pocos años convierte una caida en "se pierde el año en
    # curso" en vez de "se pierde la corrida entera". Verificado: una corrida que
    # murio en el año 41 perdio las 4 horas de computo de los 40 anteriores.
    def _persistir():
        try:
            R.write_reports(ciudad, out_root, per_year, inventory,
                            elev_m=elev_m, ref_min_c=ref_min_c)
        except Exception as e:                       # no abortar por el reporte
            log(f"  aviso: no se pudo persistir el reporte parcial: {e}")

    for i, year in enumerate(range(y0, y1 + 1), 1):
        try:
            res, inv = process_year(ciudad, aoi, year, out_root, fixed, opts, ref_min_c)
            per_year.append(res)
            inventory[year] = inv
        except Exception as e:
            log(f"  ERROR ano {year}: {e}")
            traceback.print_exc()
            per_year.append({"anio": year, "error": str(e)})
            inventory[year] = []
        if i % 5 == 0:
            _persistir()

    _persistir()
    log(f"Reportes escritos en {out_root}")


if __name__ == "__main__":
    main()
