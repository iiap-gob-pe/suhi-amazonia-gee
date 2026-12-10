"""Serie SUHI HOMOGENEA pura MapBiomas Peru C4 (1985-2025).

Motivacion (ver METODOLOGIA §4bis): MapBiomas (Landsat 30 m, RF) y Dynamic World
(Sentinel-2 10 m, red neuronal) NO son directamente comparables en terminos
absolutos de "urbano". Unirlas en una sola curva mete un salto de fuente en
2015->2016 que contamina los metodos de EXPANSION -por eso la serie hibrida se
retiro (§9.1)-. Para una tendencia multidecadal
homogenea se recomputa la SUHI usando la mascara urbana de MapBiomas (clase 24)
en TODOS los anios, incluidos 2016-2025.

Es 100% LOCAL: reutiliza los productos ya descargados (LST_landsat, mb_label,
mascaras fijas). Para 1985-2015 la mascara mask_urbano_t ya ES MapBiomas y solo
se copia al nombre _mb; para 2016-2025 se deriva de mb_label (clase 24) y se
limpia con la misma morfologia (postproc.clean_urban_file).

REFERENCIA ANUAL (decision del 2026-12-01)
------------------------------------------
El denominador tambien es MapBiomas del ano t: `mask_bosque_ref_anual_<ano>.tif`,
que produce `build_bosque_ref_anual.py`. Antes era la mascara congelada de
Dynamic World 2016-2025 (`mask_bosque_ref_fijo.tif`), proyectada hacia atras
sobre un supuesto de deforestacion unidireccional que se midio y es falso: solo
el 34 % de sus pixeles es bosque en todos los anos y en siete ciudades no es
bosque ni al principio de la serie (Tocache 27 % -> 12 %). Con esto la serie es
homogenea en las DOS mascaras, no solo en la urbana, que era el proposito.

La congelada queda como historico del proyecto. Efecto medido en las 31
ciudades: el NIVEL de SUHI sube 0,14 C de mediana por ciudad -hasta 0,94 C en
Tocache-, la referencia se enfria 0,30 C al medir bosque de verdad, y la
TENDENCIA es mayormente robusta (r = 0,902 entre pendientes de Sen, cambio
mediano -0,005 C/decada; el numero de significativas no cambia, 18 de 30, pero
seis ciudades cruzan el umbral y cuatro cambian de signo con pendientes
proximas a cero).

Requiere haber corrido antes `build_bosque_ref_anual.py` para la ciudad.

Salidas: resumen_anual_mapbiomas.csv, reporte_calidad_mapbiomas.json,
mask_urbano_t_mb_<ano>.tif y mask_impermeable_mb_<ano>.tif por ano, y una figura
de comparacion fig_comparacion_fuentes.png (los dos analisis paralelos de §9.1:
MapBiomas homogenea vs Dynamic World).

TODOS los productos propios de esta serie llevan el sufijo _mb, incluido el
numerador `mask_impermeable_mb_<ano>.tif`. Es deliberado: el fichero sin sufijo
`mask_impermeable_<ano>.tif` es el numerador CANONICO de la ciudad, que en el
tramo moderno es Dynamic World a 10 m (run_impermeable_export.py /
fix_impermeable_dw.py) y lo leen rebuild_dw_series_local.py,
run_suhi_utfvi_fino.py y build_drivers.py. Escribir el impermeable MapBiomas de
30 m sobre ese nombre convertia la serie "Dynamic World" en MapBiomas sin que se
notara. En 1985-2015 no hay DW, asi que ahi el canonico SI se escribe desde aqui
(MapBiomas es la unica fuente posible).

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


# Columnas de COMPOSICION TEMPORAL: que dias y meses componen el ano (§7.7).
# Las produce build_serie_anual_escenas.py; se copian a la serie anual para que
# un ano pueda auditarse sin abrir otro fichero. Si falta, la serie sale igual
# que antes: son columnas anadidas, no requeridas.
COLS_ESCENAS = ["fechas_escenas", "meses_escenas", "doy_mediano",
                "frac_estacion_seca"]


def composicion_temporal(out_root):
    """{anio: {columna: valor}} desde serie_anual_escenas.csv."""
    fp = os.path.join(out_root, "serie_anual_escenas.csv")
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                y = int(r["anio"])
            except (TypeError, ValueError, KeyError):
                continue
            out[y] = {"fechas_escenas": r.get("fechas", ""),
                      "meses_escenas": r.get("meses", ""),
                      "doy_mediano": r.get("doy_mediano", ""),
                      "frac_estacion_seca": r.get("frac_estacion_seca", "")}
    return out


def read_scene_counts(out_root: str):
    """(n_escenas por ano, SUHI de la serie DW) para el grafico de comparacion.

    El n de escenas sale de reporte_calidad.json, que es salida de FASE 1 y no
    de ninguna serie derivada: antes se leia de resumen_anual.csv, la serie
    HIBRIDA, ya retirada (§9.1). La comparacion se hace ahora contra el OTRO
    analisis paralelo, Dynamic World, que es la comparacion legitima.
    """
    n_esc, dw_a = {}, {}
    jp = os.path.join(out_root, "reporte_calidad.json")
    if os.path.isfile(jp):
        with open(jp, encoding="utf-8") as f:
            for a in json.load(f).get("anios", []):
                if a.get("anio") is not None:
                    n_esc[int(a["anio"])] = int(a.get("n_escenas_landsat") or 0)
    fp = os.path.join(out_root, "resumen_anual_dw.csv")
    if os.path.isfile(fp):
        with open(fp, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("SUHI_A_expansion_C"):
                    dw_a[int(r["anio"])] = float(r["SUHI_A_expansion_C"])
    return n_esc, dw_a


def build_mb_urban(ydir: str, year: int, mb_label_path: str) -> str:
    """Devuelve la ruta de mask_urbano_t_mb_<ano>.tif (clase 24 limpia)."""
    dst = os.path.join(ydir, f"mask_urbano_t_mb_{year}.tif")
    src_hist = os.path.join(ydir, f"mask_urbano_t_{year}.tif")
    if year <= config.MAPBIOMAS_YEAR_END and year <= 2015 and os.path.exists(src_hist):
        # ya es MapBiomas (clase 24 limpia): copiar al nombre homogeneo.
        # La copia es INCONDICIONAL a proposito: si se condiciona a que el destino
        # no exista, un cambio de coleccion (C3 -> C4) deja el _mb viejo en disco y
        # la serie "homogenea" mezcla dos colecciones sin avisar.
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


DW_DESDE = 2016   # primer ano con Dynamic World, que es el impermeable canonico


def build_impermeable(ydir: str, year: int, mb_label_path: str) -> str:
    """impermeable_t = clase 24 SIN rellenar huecos (solo quita motas de 1 px).

    Es el NUMERADOR fisico de la SUHI segun la metodologia original (§1.4.4):
    superficies impermeables/construidas, distinto del poligono funcional
    urbano_t (que si se rellena). El relleno metia pixeles interiores de
    vegetacion/agua mas frios y diluia la SUHI ~0.5 C.

    Se escribe SIEMPRE en `mask_impermeable_mb_<ano>.tif` (producto propio de esta
    serie) y, SOLO en los anos sin Dynamic World (< 2016), tambien en el nombre
    canonico `mask_impermeable_<ano>.tif`, donde MapBiomas es la unica fuente
    posible. Ver la nota del encabezado: escribir el canonico en los anos modernos
    pisaba la mascara DW de 10 m que consumen la serie DW y el pipeline fino.
    """
    dst = os.path.join(ydir, f"mask_impermeable_mb_{year}.tif")
    with rasterio.open(mb_label_path) as ds:
        lab = ds.read(1)
        prof = ds.profile
    imp = ndimage.binary_opening(lab == config.MB_URBAN_CLASS, iterations=1)
    prof.update(dtype="uint8", nodata=255, count=1, compress="deflate")
    with rasterio.open(dst, "w", **prof) as d:
        d.write(np.where(imp, 1, 0).astype("uint8"), 1)
        d.set_band_description(1, "impermeable")
    if year < DW_DESDE:
        shutil.copyfile(dst, os.path.join(ydir, f"mask_impermeable_{year}.tif"))
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default="iquitos")
    opts = ap.parse_args()
    global CIUDAD_TITULO
    CIUDAD_TITULO = opts.ciudad.replace("_", " ").title()
    out_root = config.city_output_dir(opts.ciudad)
    # El panel A/C se mide sobre la envolvente urbana MapBiomas desde el
    # 2026-12-09 (config.MASK_URBANO_MAX): esas dos columnas no se publican,
    # pero tampoco deben depender de Dynamic World.
    urbmax = os.path.join(out_root, config.MASK_URBANO_MAX)
    # El denominador es la referencia ANUAL de MapBiomas, una por ano (ver
    # encabezado y build_bosque_ref_anual.py). La congelada ya no se usa.
    if not os.path.isfile(os.path.join(out_root, "bosque_ref_anual.json")):
        raise SystemExit(
            f"[{opts.ciudad}] falta la referencia anual. Corre primero:\n"
            f"  python build_bosque_ref_anual.py --ciudades {opts.ciudad}")
    n_esc, dw_a = read_scene_counts(out_root)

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
        bos = os.path.join(out_root, f"mask_bosque_ref_anual_{year}.tif")
        if not os.path.exists(bos):
            print(f"  {year}: falta mask_bosque_ref_anual_{year}.tif -> omitido")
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
        flag = R.quality_flag(cov_u, cov_f, n, suhi, ref_min_c=ref_min_c,
                              suhi_min_c=config.suhi_min_plausible(opts.ciudad))
        per_year.append({
            "anio": year, "n_escenas_landsat": n,
            "cobertura_urbano": cov_u, "cobertura_bosque": cov_f,
            "flag_calidad": flag, "suhi": suhi,
            "fuente_mascara_urbana": "mapbiomas_c4",
            "fuente_referencia_bosque": "mapbiomas_c4_anual",
            "n_px_bosque_ref": suhi.get("n_px_bosque"),
        })
        if suhi.get("A_expansion") is not None:
            pure_a[year] = suhi["A_expansion"]
        print(f"  {year}: A={suhi['A_expansion']} ref={suhi['ref_forest_median_C']} "
              f"cob_u={cov_u:.2f} [{flag}]")

    # CSV homogeneo
    csv_path = os.path.join(out_root, "resumen_anual_mapbiomas.csv")
    # La serie con referencia CONGELADA es el historico del proyecto: se guarda
    # una sola vez, la primera vez que se reescribe con la referencia anual, para
    # que el cambio de definicion sea auditable y no haya que recalcularla.
    hist = csv_path + ".ref_congelada"
    if os.path.isfile(csv_path) and not os.path.isfile(hist):
        shutil.copyfile(csv_path, hist)
        print(f"  historico guardado: {os.path.basename(hist)}")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anio", "n_escenas_landsat", "cobertura_urbano",
                    "cobertura_bosque", "flag_calidad", "SUHI_A_expansion_C",
                    "SUHI_C_expansion_C", "ref_bosque_LST_C",
                    "fuente_mascara_urbana", "fuente_referencia_bosque",
                    "n_px_bosque_ref"] + COLS_ESCENAS)
        comp = composicion_temporal(out_root)
        for y in per_year:
            s = y["suhi"] or {}
            ct = comp.get(y["anio"], {})
            w.writerow([y["anio"], y["n_escenas_landsat"],
                        _r(y["cobertura_urbano"]), _r(y["cobertura_bosque"]),
                        y["flag_calidad"], _r(s.get("A_expansion")),
                        _r(s.get("C_expansion")), _r(s.get("ref_forest_median_C")),
                        "mapbiomas_c4", "mapbiomas_c4_anual",
                        s.get("n_px_bosque")]
                       + [ct.get(k, "") for k in COLS_ESCENAS])
    # JSON con panel + metodo D (para analisis_historico)
    json_path = os.path.join(out_root, "reporte_calidad_mapbiomas.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"ciudad": opts.ciudad,
                   "serie": ("pura MapBiomas Peru C4 1985-2025: numerador "
                             "clase 24 y referencia forestal ANUAL clases 3+6"),
                   "referencia_bosque": {
                       "fuente": "mapbiomas_c4_anual",
                       "mascara": "mask_bosque_ref_anual_<ano>.tif",
                       "generador": "build_bosque_ref_anual.py",
                       "retirada": ("mask_bosque_ref_fijo.tif (Dynamic World "
                                    "2016-2025) queda como historico del "
                                    "proyecto; ver decision del 2026-12-01")},
                   "anios": per_year}, f, ensure_ascii=False, indent=2)

    _fig_comparacion(out_root, dw_a, pure_a, per_year)
    print(f"\nSerie pura MapBiomas: {len(per_year)} anios -> {csv_path}")


def _r(v, nd=3):
    try:
        return round(float(v), nd)
    except (TypeError, ValueError):
        return None


def _fig_comparacion(out_root, dw_a, pure_a, per_year):
    """Overlay SUHI A expansion: los DOS analisis paralelos de §9.1.

    MapBiomas homogenea (1985-2025, clase 24 a 30 m) frente a Dynamic World
    (2016-2025, BUILT>0.3 a 10 m). Antes se comparaba contra la serie HIBRIDA,
    que unia ambas en una sola curva y por tanto coincidia con MapBiomas en el
    tramo historico por construccion: el grafico no comparaba nada ahi. Con las
    dos series paralelas la figura ensena lo que importa, que es cuanto difieren
    las dos definiciones de "urbano" en el periodo en que ambas existen.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pub = {y["anio"] for y in per_year if y["flag_calidad"] == "publicable"}
    # excluir anios descartados (nube residual / pocas escenas) del overlay
    keep = {y["anio"] for y in per_year
            if y["flag_calidad"] in ("publicable", "valido")}
    dw_a = {y: v for y, v in dw_a.items() if y in keep}
    pure_a = {y: v for y, v in pure_a.items() if y in keep}
    yrs = sorted(set(dw_a) | set(pure_a))
    fig, ax = plt.subplots(figsize=(11, 4.6))
    xh = [y for y in yrs if y in dw_a]
    xp = [y for y in yrs if y in pure_a]
    ax.plot(xh, [dw_a[y] for y in xh], "o-", color="#5f4b8b", lw=1.8, ms=4,
            label="SUHI A Dynamic World (BUILT>0.3, 10 m; 2016-2025)")
    ax.plot(xp, [pure_a[y] for y in xp], "s-", color="#b5651d", lw=1.8, ms=4,
            label="SUHI A pura MapBiomas C4 (clase 24, 1985-2025)")
    # sombrear el solape 2016-2025 donde difieren las dos fuentes
    ax.axvspan(2015.5, 2025.5, color="#cccccc", alpha=0.25, lw=0,
               label="ventana nativa de Dynamic World (ambas disponibles)")
    ax.axvline(2015.5, color="#888", ls="--", lw=1)
    # offset medio en el solape (solo publicables comunes)
    common = [y for y in range(2016, 2026) if y in dw_a and y in pure_a and y in pub]
    if common:
        off = np.mean([dw_a[y] - pure_a[y] for y in common])
        ax.text(2020, ax.get_ylim()[1] * 0.97,
                f"offset medio DW−MapBiomas en el solape (2016-25): {off:+.2f} °C",
                ha="center", va="top", fontsize=9,
                bbox=dict(boxstyle="round", fc="white", ec="#888", alpha=0.85))
    ax.set_title(f"Los dos análisis paralelos (§9.1) — SUHI A expansión, {CIUDAD_TITULO}")
    ax.set_xlabel("Año"); ax.set_ylabel("SUHI A (°C)")
    ax.grid(True, color="#d9d9d9", lw=0.7); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    fig.tight_layout()
    # Va en la carpeta del reporte MapBiomas: antes se escribia en
    # reporte_historico/, que era la del reporte HIBRIDO y ya no existe.
    out = os.path.join(out_root, "reporte_historico_mapbiomas",
                       "fig_comparacion_fuentes.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    print("  figura comparacion:", out)


if __name__ == "__main__":
    main()
