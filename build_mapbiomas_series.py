"""Serie SUHI HOMOGENEA pura MapBiomas Peru C3 (1985-2024).

Motivacion (ver METODOLOGIA §4bis): MapBiomas (Landsat 30 m, RF) y Dynamic World
(Sentinel-2 10 m, red neuronal) NO son directamente comparables en terminos
absolutos de "urbano"; el reporte hibrido tiene un salto de fuente en 2015->2016
que contamina los metodos de EXPANSION. Para una tendencia multidecadal
homogenea se recomputa la SUHI usando la mascara urbana de MapBiomas (clase 24)
en TODOS los anios, incluidos 2016-2024.

Es 100% LOCAL: reutiliza los productos ya descargados (LST_landsat, mb_label,
mascaras fijas). Para 1985-2015 la mascara mask_urbano_t ya ES MapBiomas y solo
se copia al nombre _mb; para 2016-2024 se deriva de mb_label (clase 24) y se
limpia con la misma morfologia (postproc.clean_urban_file).

Salidas: resumen_anual_mapbiomas.csv, reporte_calidad_mapbiomas.json,
mask_urbano_t_mb_<ano>.tif por ano, y una figura de comparacion
fig_comparacion_fuentes.png (expansion DW-hibrida vs MapBiomas-pura).

Uso: python build_mapbiomas_series.py [--ciudad iquitos]
Luego: python analisis_historico.py --csv resumen_anual_mapbiomas.csv \
         --json reporte_calidad_mapbiomas.json --suffix _mapbiomas \
         --mask-suffix _mb --homogeneo
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import shutil

import numpy as np
import rasterio
from scipy import ndimage

import config
from suhi_gee import postproc as PP
from suhi_gee import report as R

CIUDAD_TITULO = "Iquitos"   # se fija en main()


def read_hybrid_summary(out_root: str):
    """n_escenas por ano desde la serie hibrida (mismas escenas Landsat)."""
    n_esc, hyb_a = {}, {}
    with open(os.path.join(out_root, "resumen_anual.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            y = int(r["anio"])
            n_esc[y] = int(r["n_escenas_landsat"]) if r["n_escenas_landsat"] else 0
            if r.get("SUHI_A_expansion_C"):
                hyb_a[y] = float(r["SUHI_A_expansion_C"])
    return n_esc, hyb_a


def build_mb_urban(ydir: str, year: int, mb_label_path: str) -> str:
    """Devuelve la ruta de mask_urbano_t_mb_<ano>.tif (clase 24 limpia)."""
    dst = os.path.join(ydir, f"mask_urbano_t_mb_{year}.tif")
    src_hist = os.path.join(ydir, f"mask_urbano_t_{year}.tif")
    if year <= config.MAPBIOMAS_YEAR_END and year <= 2015 and os.path.exists(src_hist):
        # ya es MapBiomas (clase 24 limpia): copiar al nombre homogeneo
        if not os.path.exists(dst):
            shutil.copyfile(src_hist, dst)
        return dst
    # derivar clase 24 desde el label MapBiomas y limpiar con la misma morfologia
    with rasterio.open(mb_label_path) as ds:
        lab = ds.read(1)
        prof = ds.profile
    urb = (lab == config.MB_URBAN_CLASS).astype("uint8")
    prof.update(dtype="uint8", nodata=255, count=1, compress="deflate")
    with rasterio.open(dst, "w", **prof) as d:
        d.write(urb, 1)
        d.set_band_description(1, "urbano")
    PP.clean_urban_file(dst, scale_m=config.SCALE_MAPBIOMAS)
    return dst


def build_impermeable(ydir: str, year: int, mb_label_path: str) -> str:
    """impermeable_t = clase 24 SIN rellenar huecos (solo quita motas de 1 px).

    Es el NUMERADOR fisico de la SUHI segun la metodologia original (§1.4.4):
    superficies impermeables/construidas, distinto del poligono funcional
    urbano_t (que si se rellena). El relleno metia pixeles interiores de
    vegetacion/agua mas frios y diluia la SUHI ~0.5 C.
    """
    dst = os.path.join(ydir, f"mask_impermeable_{year}.tif")
    with rasterio.open(mb_label_path) as ds:
        lab = ds.read(1)
        prof = ds.profile
    imp = ndimage.binary_opening(lab == config.MB_URBAN_CLASS, iterations=1)
    prof.update(dtype="uint8", nodata=255, count=1, compress="deflate")
    with rasterio.open(dst, "w", **prof) as d:
        d.write(np.where(imp, 1, 0).astype("uint8"), 1)
        d.set_band_description(1, "impermeable")
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default="iquitos")
    opts = ap.parse_args()
    global CIUDAD_TITULO
    CIUDAD_TITULO = opts.ciudad.replace("_", " ").title()
    out_root = config.city_output_dir(opts.ciudad)
    urbmax = os.path.join(out_root, "mask_urbano_max.tif")
    bos = os.path.join(out_root, "mask_bosque_ref_fijo.tif")
    n_esc, hyb_a = read_hybrid_summary(out_root)

    # Umbral fisico de ref_bosque AJUSTADO POR ALTITUD: se lee la elevacion mediana
    # del AOI ya calculada por el pilot en reporte_calidad.json (100% local, sin GEE).
    # Sin ese dato -> umbral base de tierra baja (27 C). Ver config.ref_lst_min_plausible.
    ref_min_c = config.REF_LST_MIN_PLAUSIBLE_C
    jpath = os.path.join(out_root, "reporte_calidad.json")
    if os.path.exists(jpath):
        try:
            with open(jpath, encoding="utf-8") as f:
                elev = json.load(f).get("criterio_plausibilidad_fisica", {}).get(
                    "elevacion_aoi_mediana_m")
            ref_min_c = config.ref_lst_min_plausible(elev)
        except (ValueError, KeyError, TypeError):
            pass
    print(f"  umbral fisico ref_bosque >= {ref_min_c:.1f} C "
          f"(base {config.REF_LST_MIN_PLAUSIBLE_C:.0f} C)")

    per_year, pure_a = [], {}
    years = range(config.MAPBIOMAS_YEAR_START, config.MAPBIOMAS_YEAR_END + 1)
    for year in years:
        ydir = os.path.join(out_root, str(year))
        lst = os.path.join(ydir, f"LST_landsat_{year}.tif")
        mb_label = os.path.join(ydir, f"mb_label_{year}.tif")
        if not (os.path.exists(lst) and os.path.exists(mb_label)):
            print(f"  {year}: falta LST o mb_label -> omitido")
            continue
        urb = build_mb_urban(ydir, year, mb_label)          # urbano_t (envolvente rellena)
        imp = build_impermeable(ydir, year, mb_label)       # impermeable_t (numerador)
        cov_u = PP.coverage_local(lst, urb)
        cov_f = PP.coverage_local(lst, bos)
        # SUHI expansion sobre impermeable_t (numerador fisico, §1.4.4);
        # el panel usa urbano_max (fijo) igual que antes
        suhi = PP.zonal_suhi(lst, imp, urbmax, bos, mb_label,
                             label_names=config.MB_NAMES)
        n = n_esc.get(year, 0)
        flag = R.quality_flag(cov_u, cov_f, n, suhi, ref_min_c=ref_min_c)
        per_year.append({
            "anio": year, "n_escenas_landsat": n,
            "cobertura_urbano": cov_u, "cobertura_bosque": cov_f,
            "flag_calidad": flag, "suhi": suhi,
            "fuente_mascara_urbana": "mapbiomas_c3",
        })
        if suhi.get("A_expansion") is not None:
            pure_a[year] = suhi["A_expansion"]
        print(f"  {year}: A={suhi['A_expansion']} ref={suhi['ref_forest_median_C']} "
              f"cob_u={cov_u:.2f} [{flag}]")

    # CSV homogeneo
    csv_path = os.path.join(out_root, "resumen_anual_mapbiomas.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anio", "n_escenas_landsat", "cobertura_urbano",
                    "cobertura_bosque", "flag_calidad", "SUHI_A_expansion_C",
                    "SUHI_C_expansion_C", "ref_bosque_LST_C", "fuente_mascara_urbana"])
        for y in per_year:
            s = y["suhi"] or {}
            w.writerow([y["anio"], y["n_escenas_landsat"],
                        _r(y["cobertura_urbano"]), _r(y["cobertura_bosque"]),
                        y["flag_calidad"], _r(s.get("A_expansion")),
                        _r(s.get("C_expansion")), _r(s.get("ref_forest_median_C")),
                        "mapbiomas_c3"])
    # JSON con panel + metodo D (para analisis_historico)
    json_path = os.path.join(out_root, "reporte_calidad_mapbiomas.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"ciudad": opts.ciudad,
                   "serie": "pura MapBiomas Peru C3 (clase 24) 1985-2024",
                   "anios": per_year}, f, ensure_ascii=False, indent=2)

    _fig_comparacion(out_root, hyb_a, pure_a, per_year)
    print(f"\nSerie pura MapBiomas: {len(per_year)} anios -> {csv_path}")


def _r(v, nd=3):
    try:
        return round(float(v), nd)
    except (TypeError, ValueError):
        return None


def _fig_comparacion(out_root, hyb_a, pure_a, per_year):
    """Overlay SUHI A expansion: hibrida (DW moderno) vs pura MapBiomas, para
    visualizar el salto de fuente en 2016 y la coherencia del solape."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pub = {y["anio"] for y in per_year if y["flag_calidad"] == "publicable"}
    # excluir anios descartados (nube residual / pocas escenas) del overlay
    keep = {y["anio"] for y in per_year
            if y["flag_calidad"] in ("publicable", "valido")}
    hyb_a = {y: v for y, v in hyb_a.items() if y in keep}
    pure_a = {y: v for y, v in pure_a.items() if y in keep}
    yrs = sorted(set(hyb_a) | set(pure_a))
    fig, ax = plt.subplots(figsize=(11, 4.6))
    xh = [y for y in yrs if y in hyb_a]
    xp = [y for y in yrs if y in pure_a]
    ax.plot(xh, [hyb_a[y] for y in xh], "o-", color="#5f4b8b", lw=1.8, ms=4,
            label="SUHI A híbrida (MapBiomas 1985-2015 + Dynamic World 2016+)")
    ax.plot(xp, [pure_a[y] for y in xp], "s-", color="#b5651d", lw=1.8, ms=4,
            label="SUHI A pura MapBiomas C3 (clase 24, 1985-2024)")
    # sombrear el solape 2016-2024 donde difieren las dos fuentes
    ax.axvspan(2015.5, 2024.5, color="#cccccc", alpha=0.25, lw=0,
               label="solape (ambas fuentes disponibles)")
    ax.axvline(2015.5, color="#888", ls="--", lw=1)
    # offset medio en el solape (solo publicables comunes)
    common = [y for y in range(2016, 2025) if y in hyb_a and y in pure_a and y in pub]
    if common:
        off = np.mean([hyb_a[y] - pure_a[y] for y in common])
        ax.text(2020, ax.get_ylim()[1] * 0.97,
                f"offset medio DW−MapBiomas (2016-24): {off:+.2f} °C",
                ha="center", va="top", fontsize=9,
                bbox=dict(boxstyle="round", fc="white", ec="#888", alpha=0.85))
    ax.set_title(f"Comparación de fuentes de máscara urbana — SUHI A expansión, {CIUDAD_TITULO}")
    ax.set_xlabel("Año"); ax.set_ylabel("SUHI A (°C)")
    ax.grid(True, color="#d9d9d9", lw=0.7); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    fig.tight_layout()
    out = os.path.join(out_root, "reporte_historico", "fig_comparacion_fuentes.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    print("  figura comparacion:", out)


if __name__ == "__main__":
    main()
