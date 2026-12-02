"""Reporte de trazabilidad y control de calidad (criterios 4.1.6 - 4.1.7, C5).

Documenta que imagenes se usaron, su nubosidad y hora, el procesamiento de nubes
aplicado, y la cobertura valida de LST sobre las mascaras urbana y de bosque por
ano. Genera JSON + CSV + un resumen Markdown legible.
"""

from __future__ import annotations

import csv
import json
import os
from typing import Dict, List

import ee

import config


def valid_coverage(lst_img: ee.Image, mask: ee.Image, region: ee.Geometry,
                   scale: float = config.SCALE_LANDSAT) -> float:
    """Fraccion de pixeles con LST finita dentro de la mascara (0-1)."""
    valid = lst_img.select("LST_C").mask().updateMask(mask)
    total = mask
    stats = ee.Image.cat([
        valid.rename("valid"), total.rename("total")
    ]).reduceRegion(reducer=ee.Reducer.sum(), geometry=region, scale=scale,
                    maxPixels=int(1e13), bestEffort=True, tileScale=4).getInfo()
    tot = stats.get("total") or 0
    val = stats.get("valid") or 0
    return float(val) / float(tot) if tot else 0.0


def quality_flag(cov_urban: float, cov_forest: float, n_scenes: int,
                 suhi: dict = None, ref_min_c: float = None,
                 suhi_min_c: float = None) -> str:
    if n_scenes < config.MIN_SCENES_YEAR:
        return "insuficiente_escenas"
    # Control de PLAUSIBILIDAD FISICA: la SUHI diurna (urbano-bosque) es positiva
    # por definicion; un valor <= 0 o una referencia de bosque implausiblemente
    # baja delatan nubes/sombra residuales no filtradas por QA_PIXEL (tipico en
    # anos con pocas escenas de temporada humeda, count/pixel = 1, sin mediana
    # temporal que descarte la mirada contaminada). Se descarta antes que la
    # cobertura porque el numero, aunque "cubierto", no es fisico.
    # `ref_min_c` es el umbral de LST de bosque AJUSTADO POR ALTITUD de la ciudad
    # (config.ref_lst_min_plausible); None => umbral base de tierra baja (27 C).
    if ref_min_c is None:
        ref_min_c = config.REF_LST_MIN_PLAUSIBLE_C
    # `suhi_min_c` es el piso de SUHI admisible segun el BIOMA
    # (config.suhi_min_plausible): 0 en bosque humedo, negativo en valle seco,
    # donde el contraste real ronda cero y el ruido lo cruza sin que eso sea
    # contaminacion. None => guardarrail general.
    if suhi_min_c is None:
        suhi_min_c = config.SUHI_MIN_PLAUSIBLE_C
    if suhi is not None:
        a = suhi.get("A_expansion")
        ref = suhi.get("ref_forest_median_C")
        if (a is not None and a <= suhi_min_c) or \
           (ref is not None and ref < ref_min_c):
            return "descartado_fisica"
    c = min(cov_urban, cov_forest)
    if c >= config.COVERAGE_PUBLISHABLE:
        return "publicable"
    if c >= config.COVERAGE_MIN:
        return "valido"
    # Nivel DIAGNOSTICO: cobertura por debajo del minimo pero el año YA paso los
    # controles fisicos (llego hasta aqui), asi que su valor es coherente aunque
    # se mida sobre menos area. Se distingue del descarte porque no es lo mismo
    # "hay dato limpio pero escaso" que "no hay dato o esta contaminado". Se
    # reporta con advertencia y NO entra en las tendencias formales.
    if c >= config.COVERAGE_DIAGNOSTIC:
        return "cobertura_baja_limpio"
    return "descartado_cobertura"


def cloud_processing_note() -> Dict:
    return {
        "landsat": {
            "seleccion_escena": f"CLOUD_COVER < {config.CLOUD_COVER_MAX}",
            "qa_pixel": "descarta bits nube dilatada(1), cirros(2, solo L8/9), nube(3), sombra(4)",
            "st_qa": f"descarta pixeles con ST_QA*0.01 >= {config.ST_QA_MAX_K} K (4.1.5)",
            "rango_fisico": "LST valida en (-5, 70) C",
            "composicion": "mediana anual (v4.6) + p90 + banda count por pixel",
        },
        "modis": {
            "qc": "bits 0-1 == 00 (buena) y bits 6-7 <= 01 (error LST <= 2 K)",
            "escala": "LST*0.02 - 273.15 (C); dia y noche separados",
            "buffer": f"AOI + {config.MODIS_BUFFER_M/1000:.0f} km (7.1)",
        },
        "sentinel2": {
            "seleccion": f"CLOUDY_PIXEL_PERCENTAGE < {config.S2_CLOUDY_PIXEL_MAX}",
            "mascara": f"QA60 + SCL + s2cloudless (prob < {config.S2_CLOUDPROB_MAX})",
        },
        "dynamic_world": {
            "compuesto_producto": "mediana anual de 9 probabilidades + label por argmax (9.2)",
            "umbral_urbano": f"BUILT > {config.DW_BUILT_THRESH} (compuesto anual)",
            "umbral_bosque": (f"TREES > {config.DW_TREES_THRESH}, "
                              f"FLOODED < {config.DW_FLOODED_MAX}"),
            "bosque_ref_anclaje": ("compuesto DW multianual de ESTACION SECA "
                                   "(9.6/18.4); define pixeles de bosque, no el "
                                   "periodo de la LST (anual)"),
        },
        "mapbiomas_historico": {
            "asset": config.COL_MAPBIOMAS,
            "periodo_uso": f"{config.HISTORIC_YEAR_START}-2015 (pre-Dynamic World)",
            "urbano_t": f"clase {config.MB_URBAN_CLASS} (infraestructura urbana) del ano t",
            "metodo_d": "label MapBiomas del ano (leyenda MB_NAMES)",
            "mascaras_fijas": ("urbano_max (panel) y bosque_ref_fijo siguen siendo las "
                               "DW 2016-2025 para toda la serie: panel = conjunto fijo "
                               "de pixeles; el bosque estable actual fue bosque en el "
                               "pasado (deforestacion unidireccional)"),
        },
    }


def _load_previous(out_dir: str):
    """Anios e inventario de corridas previas, para que una corrida PARCIAL
    (p.ej. solo el historico 1985-2015) no pise los anios ya reportados."""
    prev_years: Dict[int, Dict] = {}
    prev_inv: Dict[int, List[dict]] = {}
    jpath = os.path.join(out_dir, "reporte_calidad.json")
    if os.path.exists(jpath):
        try:
            with open(jpath, encoding="utf-8") as f:
                for y in json.load(f).get("anios", []):
                    prev_years[int(y["anio"])] = y
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            pass
    cpath = os.path.join(out_dir, "inventario_escenas.csv")
    if os.path.exists(cpath):
        with open(cpath, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                try:
                    prev_inv.setdefault(int(r.pop("anio")), []).append(r)
                except (KeyError, TypeError, ValueError):
                    pass
    return prev_years, prev_inv


def _elev_previa(out_dir: str):
    """Elevacion mediana del AOI guardada por una corrida anterior, si la hay."""
    fp = os.path.join(out_dir, "reporte_calidad.json")
    if not os.path.exists(fp):
        return None
    try:
        with open(fp, encoding="utf-8") as f:
            d = json.load(f)
        v = d.get("criterio_plausibilidad_fisica", {}).get("elevacion_aoi_mediana_m")
        return float(v) if v is not None else None
    except Exception:
        return None


def write_reports(ciudad: str, out_dir: str, per_year: List[Dict],
                  inventory: Dict[int, List[dict]],
                  elev_m: float = None, ref_min_c: float = None) -> None:
    os.makedirs(out_dir, exist_ok=True)

    # merge con corridas previas: los anios nuevos reemplazan, el resto persiste
    prev_years, prev_inv = _load_previous(out_dir)

    # Los METADATOS tambien persisten. Un llamador que no mide la elevacion
    # -reflag_fisico.py, cuyo criterio es relativo y por eso no necesita EE-
    # pasa elev_m=None, y escribir ese None BORRABA la elevacion del AOI, de la
    # que dependen el piso de LST nocturna y los umbrales por altitud. Es el
    # mismo principio que ya protege a los anios: lo que esta corrida no
    # aporta, se conserva en vez de pisarse con un hueco.
    if elev_m is None:
        elev_m = _elev_previa(out_dir)
    merged = dict(prev_years)
    # Un año que FALLO en esta corrida no debe pisar el dato previo: si se
    # fusionara su fila de error, un fallo transitorio de la plataforma (p. ej.
    # un 429) borraria una serie ya calculada. Verificado: una corrida con 429
    # dejo 21 años vacios en Iquitos. Los errores se registran aparte.
    nuevos = {}
    for y in per_year:
        k = int(y["anio"])
        if y.get("error") and k in prev_years:
            continue
        nuevos[k] = y
    merged.update(nuevos)
    per_year = [merged[k] for k in sorted(merged)]
    inv_merged: Dict[int, List[dict]] = dict(prev_inv)
    inv_merged.update(inventory)
    inventory = inv_merged

    report = {
        "ciudad": ciudad,
        "variante": "GEE (procesamiento server-side; sin IA; solo descarga de productos)",
        "protocolo": "SUHI Amazonia v4.5 + enmienda anual v4.6",
        "unidad_temporal": "ano calendario (v4.6)",
        "crs_salida": config.CRS_OUT,
        "procesamiento_nubes": cloud_processing_note(),
        "criterios_cobertura": {
            "cobertura_minima": config.COVERAGE_MIN,
            "cobertura_publicable": config.COVERAGE_PUBLISHABLE,
            "min_escenas_ano": config.MIN_SCENES_YEAR,
        },
        "criterio_plausibilidad_fisica": {
            "suhi_A_minimo_C": config.SUHI_MIN_PLAUSIBLE_C,
            "ref_bosque_minimo_base_C": config.REF_LST_MIN_PLAUSIBLE_C,
            "elevacion_aoi_mediana_m": (round(elev_m, 1) if elev_m is not None else None),
            "ref_bosque_minimo_aplicado_C": (round(ref_min_c, 2) if ref_min_c is not None
                                             else config.REF_LST_MIN_PLAUSIBLE_C),
            "correccion_altitud": (f"{config.REF_LST_MIN_PLAUSIBLE_C:.0f} C - "
                                   f"{config.LST_LAPSE_RATE_C_PER_M*1000:.1f} C/km * "
                                   f"max(0, elev - {config.REF_ELEV_BASELINE_M:.0f} m), "
                                   f"piso {config.REF_LST_MIN_FLOOR_C:.0f} C"),
        },
        "anios": per_year,
    }
    with open(os.path.join(out_dir, "reporte_calidad.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # CSV: resumen por ano
    with open(os.path.join(out_dir, "resumen_anual.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anio", "n_escenas_landsat", "cobertura_urbano", "cobertura_bosque",
                    "flag_calidad", "SUHI_A_expansion_C", "SUHI_C_expansion_C",
                    "ref_bosque_LST_C", "fuente_mascara_urbana"])
        for y in per_year:
            s = y.get("suhi") or {}
            fuente = y.get("fuente_mascara_urbana") or (
                "dynamic_world" if int(y["anio"]) >= 2016 else "mapbiomas_c4")
            w.writerow([y["anio"], y.get("n_escenas_landsat"),
                        _r(y.get("cobertura_urbano")), _r(y.get("cobertura_bosque")),
                        y.get("flag_calidad"), _r(s.get("A_expansion")),
                        _r(s.get("C_expansion")), _r(s.get("ref_forest_median_C")),
                        fuente])

    # CSV: inventario de escenas
    with open(os.path.join(out_dir, "inventario_escenas.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anio", "scene_id", "sensor", "date", "time_utc", "wrs_path",
                    "wrs_row", "cloud_cover", "cloud_cover_land"])
        for y, rows in sorted(inventory.items()):
            for r in rows:
                w.writerow([y, r.get("scene_id"), r.get("sensor"), r.get("date"),
                            r.get("time_utc"), r.get("wrs_path"), r.get("wrs_row"),
                            r.get("cloud_cover"), r.get("cloud_cover_land")])

    _write_markdown(ciudad, out_dir, per_year)


def _r(v, nd=3):
    try:
        return round(float(v), nd)
    except (TypeError, ValueError):
        return None


def _write_markdown(ciudad: str, out_dir: str, per_year: List[Dict]) -> None:
    lines = [
        f"# Reporte SUHI (variante GEE) — {ciudad.title()}",
        "",
        "Procesamiento **server-side en Google Earth Engine**; solo se descargan "
        "los productos recortados al AOI. Sin componentes de IA. Unidad de "
        "COMPOSICION: año calendario (enmienda v4.6). Unidad de REPORTE: el bloque "
        "plurianual; los valores anuales de este reporte son replicas internas "
        "para auditoria, no resultados interpretables uno a uno (8.3).",
        "",
        "## Resumen por año",
        "",
        "| Año | Escenas Landsat | Cob. urbano | Cob. bosque | Calidad | "
        "SUHI A (°C) | SUHI C (°C) | Ref. bosque (°C) |",
        "|----|----|----|----|----|----|----|----|",
    ]
    for y in per_year:
        s = y.get("suhi") or {}
        lines.append(
            f"| {y['anio']} | {y.get('n_escenas_landsat')} | "
            f"{_pct(y.get('cobertura_urbano'))} | {_pct(y.get('cobertura_bosque'))} | "
            f"{y.get('flag_calidad')} | {_r(s.get('A_expansion'),2)} | "
            f"{_r(s.get('C_expansion'),2)} | {_r(s.get('ref_forest_median_C'),2)} |")
    lines += [
        "",
        "## Notas de calidad",
        f"- Cobertura válida mínima exigida sobre ambas máscaras: "
        f"{int(config.COVERAGE_MIN*100)} % (criterio C5, §4.1.7).",
        f"- Cobertura publicable: {int(config.COVERAGE_PUBLISHABLE*100)} %.",
        "- Método B (gaussiano 2D de Streutker) no se calcula en la variante GEE "
        "(requiere ajuste por mínimos cuadrados local).",
        "- Años históricos (1985–2015): máscara urbana anual de MapBiomas Perú C3 "
        "(clase 24) con LST de Landsat 5/7; desde 2016, Dynamic World. Las máscaras "
        "fijas (panel urbano_max y bosque_ref) son las DW 2016–2025 en toda la serie; "
        "el cambio de fuente afecta solo a los métodos de expansión.",
        "- Excluidos por ser IA: downscaling XGBoost (P5), reconstrucción "
        "ECOSTRESS/CatBoost (P3), SHAP, HVI social (P11), LCZ reentrenado (P8).",
    ]
    with open(os.path.join(out_dir, "REPORTE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def _pct(v):
    try:
        return f"{float(v)*100:.0f}%"
    except (TypeError, ValueError):
        return "-"
