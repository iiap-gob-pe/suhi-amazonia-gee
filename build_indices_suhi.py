# -*- coding: utf-8 -*-
"""INDICES DERIVADOS que explican el SUHI, su causa y su impacto (METODOLOGIA §12.3).

§12.2 mide variables de cobertura en hectareas. Una hectarea no es comparable
entre ciudades de tamano distinto ni dice por si sola que proceso esta detras, asi
que aqui se derivan **indices**: cocientes y tasas normalizados, cada uno con una
pregunta explicita detras. Todos salen de `drivers_cobertura.csv`, salvo el ITC,
que necesita ademas la LST del ano.

CAUSA — que proceso transforma el territorio
  TCS  Tasa de Consumo de Suelo (%/ano). Crecimiento anual compuesto del area
       impermeable: 100*((imp_t/imp_0)^(1/n) - 1). Es el numerador del indicador
       ODS 11.3.1; sin la tasa de crecimiento poblacional no se cierra el
       indicador, y por eso se reporta la tasa sola y no el cociente (§6.5).
  TDB  Tasa de Deforestacion (%/ano) respecto al bosque del primer ano.
  PCU  Presion de Conversion Urbana (%). De todo el bosque perdido en el periodo,
       que fraccion se convirtio DIRECTAMENTE en superficie urbana. Distingue una
       ciudad que se come su bosque de otra que se expande sobre pasto ya
       deforestado: dos historias con la misma perdida de bosque y politicas
       publicas distintas.

ESTADO — como esta el territorio ahora
  ISU  Indice de Superficie Urbana impermeable (%). impermeable / AOI.
  RVC  Razon Verde-Construido. (bosque + vegetacion no boscosa) / impermeable:
       cuanta cobertura potencialmente enfriante queda por unidad de superficie
       impermeable. Cae mucho mas rapido que este porque numerador y
       denominador se mueven en sentidos opuestos.

EXPLICACION — cuanto exceso termico predice la propia composicion de coberturas
  ITC  Indice Termico de la Cobertura (C). Suma ponderada por area del exceso de
       LST de cada clase sobre el bosque de tierra firme del MISMO ano y AOI:
         ITC = SUM_k  frac_k * (LST_mediana_k - LST_mediana_bosque)
       Responde a: dada la mezcla de coberturas que hay, cuanto mas caliente es
       el AOI que un AOI enteramente boscoso. NO es el SUHI -que compara solo el
       dominio impermeable contra el bosque- sino la carga termica del mosaico
       completo, y por eso son complementarios: el SUHI dice cuanto calienta la
       ciudad, el ITC cuanto calienta el territorio.

Se contrastan con las TRES series de SUHI sin mezclarlas (§9.1): diurna MapBiomas,
diurna Dynamic World y nocturna MODIS. Asociacion, NO causalidad (§12.1).

DATOS GUARDADOS para replicar y verificar:
  <ciudad>/indices_suhi.csv            una fila por ano, con los insumos crudos
  <ciudad>/indices_suhi.json           correlaciones por serie + definiciones
  <ciudad>/reporte_historico_{mapbiomas,dw}/fig_indices_suhi.png
  indices_suhi_multiciudad.csv         las 15 juntas
  indices_suhi_FUENTES.json            formulas, unidades, insumos y criterios

Uso:
    python build_indices_suhi.py --todas
    python build_indices_suhi.py --todas --sin-itc   # sin leer rasters de LST
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import time

import sys

import numpy as np
import rasterio
from scipy import stats

import config
from procedencia import sello
from run_todas_ciudades import TODAS
from build_drivers_cobertura import (G_BOSQUE, G_AGRO, G_VEG_NB, G_SUELO, G_AGUA,
                                     URB, _suhi_csv, _suhi_noche)

print = functools.partial(print, flush=True)

INDICES = ["TCS_pct_anual", "TDB_pct_anual", "PCU_pct", "ISU_pct", "RVC", "ITC_C"]

ETIQUETA = {
    "TCS_pct_anual": "TCS — Tasa de Consumo de Suelo (%/año)",
    "TDB_pct_anual": "TDB — Tasa de Deforestación (%/año)",
    "PCU_pct": "PCU — Presión de Conversión Urbana (%)",
    "ISU_pct": "ISU — Índice de Superficie Urbana impermeable (%)",
    "RVC": "RVC — Razón Verde/Construido",
    "ITC_C": "ITC — Índice Térmico de la Cobertura (°C)",
}
SIGNO_ESPERADO = {"TCS_pct_anual": "+", "TDB_pct_anual": "+", "PCU_pct": "+",
                  "ISU_pct": "+", "RVC": "-", "ITC_C": "+"}

# Clases con soporte suficiente para una mediana de LST fiable
MIN_PX_CLASE = 200


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def itc_del_anio(root, year):
    """Indice Termico de la Cobertura del ano, o None si falta soporte."""
    lab_fp = os.path.join(root, str(year), f"mb_label_{year}.tif")
    lst_fp = os.path.join(root, str(year), f"LST_landsat_{year}.tif")
    if not (os.path.isfile(lab_fp) and os.path.isfile(lst_fp)):
        return None
    with rasterio.open(lab_fp) as d:
        lab = d.read(1)
    with rasterio.open(lst_fp) as d:
        if (d.width, d.height) != (lab.shape[1], lab.shape[0]):
            return None          # rejillas distintas: no se fuerza remuestreo
        lst = d.read(1, masked=True)
    val = (lab > 0) & (~lst.mask)
    if val.sum() < 1000:
        return None
    mb = np.isin(lab, (config.MB_FOREST_CLASS,)) & (~lst.mask)
    if mb.sum() < MIN_PX_CLASE:
        return None
    ref = float(np.ma.median(lst[mb]))
    tot = float(val.sum())
    itc = 0.0
    for k in np.unique(lab[lab > 0]):
        m = (lab == k) & (~lst.mask)
        n = int(m.sum())
        if n < MIN_PX_CLASE:
            continue
        itc += (n / tot) * (float(np.ma.median(lst[m])) - ref)
    return round(itc, 3)


def indices_ciudad(city, con_itc=True):
    root = config.city_output_dir(city)
    fp = os.path.join(root, "drivers_cobertura.csv")
    if not os.path.isfile(fp):
        print(f"  [{city}] falta drivers_cobertura.csv "
              f"(correr antes build_drivers_cobertura.py) -> omitido")
        return []
    base = list(csv.DictReader(open(fp, encoding="utf-8")))
    if not base:
        return []

    y0 = int(base[0]["anio"])
    imp0 = _f(base[0]["impermeable_ha"])
    bos0 = _f(base[0]["bosque_ha"])
    defo_acum_final = _f(base[-1]["deforestacion_acum_ha"]) or 0.0
    b2u_total = sum((_f(r["bosque_a_urbano_ha"]) or 0.0) for r in base)
    # PCU es del PERIODO, no de un ano: la conversion anual es ruidosa y una
    # fraccion anual con denominador ~0 se dispara sin significar nada.
    pcu = (100.0 * b2u_total / defo_acum_final) if defo_acum_final > 0 else None

    filas = []
    for r in base:
        y = int(r["anio"])
        imp = _f(r["impermeable_ha"])
        bos = _f(r["bosque_ha"])
        aoi = _f(r["aoi_ha"])
        vnb = _f(r["veg_no_boscosa_ha"])
        n = y - y0
        tcs = (100.0 * ((imp / imp0) ** (1.0 / n) - 1.0)
               if (n > 0 and imp0 and imp and imp > 0) else None)
        tdb = (100.0 * ((bos0 - bos) / bos0) / n
               if (n > 0 and bos0 and bos is not None) else None)
        fila = {
            "ciudad": city, "anio": y,
            "TCS_pct_anual": round(tcs, 4) if tcs is not None else None,
            "TDB_pct_anual": round(tdb, 4) if tdb is not None else None,
            "PCU_pct": round(pcu, 2) if pcu is not None else None,
            "ISU_pct": round(100.0 * imp / aoi, 3) if (aoi and imp is not None) else None,
            "RVC": round((bos + vnb) / imp, 3) if (imp and imp > 0) else None,
            "ITC_C": itc_del_anio(root, y) if con_itc else None,
            # insumos crudos, para poder rehacer el calculo sin volver a los rasters
            "impermeable_ha": imp, "bosque_ha": bos, "veg_no_boscosa_ha": vnb,
            "aoi_ha": aoi, "deforestacion_acum_ha": _f(r["deforestacion_acum_ha"]),
            "bosque_a_urbano_ha": _f(r["bosque_a_urbano_ha"]),
        }
        filas.append(fila)
    return filas


def correlaciona(filas, suhi):
    res = {}
    for k in INDICES:
        pares = [(f[k], suhi[f["anio"]]) for f in filas
                 if f.get(k) is not None and f["anio"] in suhi]
        if len(pares) < 6:
            res[k] = {"n": len(pares), "rho": None, "p": None,
                      "signo_esperado": SIGNO_ESPERADO[k]}
            continue
        x = np.array([p[0] for p in pares], dtype=float)
        y = np.array([p[1] for p in pares], dtype=float)
        if np.all(x == x[0]):
            res[k] = {"n": len(pares), "rho": None, "p": None,
                      "signo_esperado": SIGNO_ESPERADO[k]}
            continue
        rho, p = stats.spearmanr(x, y)
        esp = SIGNO_ESPERADO[k]
        coincide = bool((rho > 0) == (esp == "+"))
        res[k] = {"n": len(pares), "rho": round(float(rho), 3),
                  "p": round(float(p), 4), "signo_esperado": esp,
                  "coincide": coincide,
                  "utilizable": bool(coincide and p < 0.05)}
    return res


def figura(city, filas, destinos):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ys = [f["anio"] for f in filas]
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 3.9))
    for ax, (ks, tit, ylab) in zip(axes, [
            (["ISU_pct"], "Superficie urbana impermeable", "% del AOI"),
            (["RVC"], "Razón Verde/Construido", "ha verde / ha impermeable"),
            (["ITC_C"], "Índice Térmico de la Cobertura", "°C sobre bosque")]):
        for k in ks:
            v = [f.get(k) for f in filas]
            xs = [a for a, b in zip(ys, v) if b is not None]
            vv = [b for b in v if b is not None]
            if xs:
                ax.plot(xs, vv, "-", lw=1.9, color="#2f6f4f")
        ax.set_title(tit, fontsize=10)
        ax.set_ylabel(ylab, fontsize=8)
        ax.set_xlabel("Año", fontsize=8)
        ax.grid(True, color="#e0e0e0", lw=0.7)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.suptitle(f"Índices derivados — {city.replace('_', ' ').title()}", fontsize=11)
    fig.tight_layout()
    for d in destinos:
        os.makedirs(d, exist_ok=True)
        fig.savefig(os.path.join(d, "fig_indices_suhi.png"), dpi=110,
                    bbox_inches="tight")
    plt.close(fig)


def procesa(city, con_itc):
    filas = indices_ciudad(city, con_itc)
    if not filas:
        return []
    root = config.city_output_dir(city)
    series = {
        "dia_mapbiomas": _suhi_csv(os.path.join(root, "resumen_anual_mapbiomas.csv")),
        "dia_dw": _suhi_csv(os.path.join(root, "resumen_anual_dw.csv")),
        "noche_modis": _suhi_noche(root),
    }
    corr = {k: correlaciona(filas, v) for k, v in series.items() if v}

    cols = ["ciudad", "anio"] + INDICES + [
        "impermeable_ha", "bosque_ha", "veg_no_boscosa_ha", "aoi_ha",
        "deforestacion_acum_ha", "bosque_a_urbano_ha"]
    with open(os.path.join(root, "indices_suhi.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(filas)
    with open(os.path.join(root, "indices_suhi.json"), "w", encoding="utf-8") as fh:
        json.dump({"ciudad": city, "n_anios": len(filas),
                   "periodo": [filas[0]["anio"], filas[-1]["anio"]],
                   "correlaciones": corr, "etiquetas": ETIQUETA},
                  fh, ensure_ascii=False, indent=2)
    figura(city, filas, [os.path.join(root, "reporte_historico_mapbiomas"),
                         os.path.join(root, "reporte_historico_dw")])

    ult = filas[-1]
    print(f"  [{city}] ISU {ult['ISU_pct']} %  RVC {ult['RVC']}  "
          f"ITC {ult['ITC_C']} C  PCU {ult['PCU_pct']} %  "
          f"TCS {ult['TCS_pct_anual']} %/ano")
    for k, c in corr.items():
        u = [i for i, v in c.items() if v.get("utilizable")]
        print(f"      {k:14} indices utilizables: {', '.join(u) if u else 'ninguno'}")
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--sin-itc", action="store_true",
                    help="no calcula el ITC (evita leer los rasters de LST)")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0, todas = time.time(), []
    for i, c in enumerate(ciudades, 1):
        print(f"[{i}/{len(ciudades)}] {c}")
        todas += procesa(c, not args.sin_itc)

    if not todas:
        raise SystemExit("sin resultados")
    cols = ["ciudad", "anio"] + INDICES + [
        "impermeable_ha", "bosque_ha", "veg_no_boscosa_ha", "aoi_ha",
        "deforestacion_acum_ha", "bosque_a_urbano_ha"]
    out = os.path.join(config.OUTPUT_DIR, "indices_suhi_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(todas)

    doc = {
        "generado": time.strftime("%Y-%m-%d %H:%M:%S"),
        "script": "build_indices_suhi.py",
        "insumo": ("<ciudad>/drivers_cobertura.csv (build_drivers_cobertura.py, "
                   "serie anual MapBiomas C4) y, para el ITC, "
                   "<ciudad>/<anio>/LST_landsat_<anio>.tif + mb_label_<anio>.tif"),
        "n_ciudad_anio": len(todas),
        "indices": {
            "TCS_pct_anual": {
                "nombre": "Tasa de Consumo de Suelo", "unidad": "%/ano",
                "formula": "100*((impermeable_t/impermeable_t0)^(1/n) - 1)",
                "familia": "causa",
                "nota": ("numerador del ODS 11.3.1; el indicador completo exige la "
                         "tasa de crecimiento poblacional, que no se calcula aqui")},
            "TDB_pct_anual": {
                "nombre": "Tasa de Deforestacion", "unidad": "%/ano",
                "formula": "100*((bosque_t0 - bosque_t)/bosque_t0)/n",
                "familia": "causa"},
            "PCU_pct": {
                "nombre": "Presion de Conversion Urbana", "unidad": "%",
                "formula": ("100*suma(bosque_a_urbano_ha) / "
                            "deforestacion_acumulada_del_periodo"),
                "familia": "causa",
                "nota": ("se calcula sobre el PERIODO y no por ano: la conversion "
                         "anual es ruidosa y con denominador cercano a cero la "
                         "fraccion se dispara sin significar nada")},
            "ISU_pct": {
                "nombre": "Indice de Superficie Urbana impermeable", "unidad": "% del AOI",
                "formula": "100*impermeable_ha/aoi_ha", "familia": "estado"},
            "RVC": {
                "nombre": "Razon Verde-Construido", "unidad": "adimensional",
                "formula": "(bosque_ha + veg_no_boscosa_ha)/impermeable_ha",
                "familia": "estado"},
            "ITC_C": {
                "nombre": "Indice Termico de la Cobertura", "unidad": "C",
                "formula": ("SUMA_k frac_area_k * (LST_mediana_k - "
                            "LST_mediana_bosque), clases con >= 200 px"),
                "familia": "explicacion",
                "nota": ("NO es el SUHI: mide la carga termica del mosaico completo "
                         "frente a un AOI enteramente boscoso, mientras el SUHI "
                         "compara solo el dominio impermeable contra el bosque")},
        },
        "criterio_utilizable": ("Spearman con p<0.05 Y signo coincidente con el "
                               "esperado por la fisica; asociacion, NO causalidad"),
        "series_contrastadas": ["resumen_anual_mapbiomas.csv (dia, 1985-2025)",
                                "resumen_anual_dw.csv (dia, 2016-2025)",
                                "lst_fina/modis_suhi_utfvi_series.csv (noche, 2000-2025)"],
    }
    doc.update(sello(
        "build_indices_suhi.py", argv=sys.argv,
        insumos=[os.path.join(config.city_output_dir(c), "drivers_cobertura.csv")
                 for c in ciudades],
        parametros={"min_px_clase": MIN_PX_CLASE, "con_itc": not args.sin_itc,
                    "coleccion_cobertura": config.COL_MAPBIOMAS,
                    "clase_bosque_referencia_itc": config.MB_FOREST_CLASS,
                    "agrupaciones_de_clases": {
                        "bosque": list(G_BOSQUE), "agropecuario": list(G_AGRO),
                        "veg_no_boscosa": list(G_VEG_NB),
                        "suelo_desnudo": list(G_SUELO), "agua": list(G_AGUA),
                        "urbano": [URB]}}))
    with open(os.path.join(config.OUTPUT_DIR, "indices_suhi_FUENTES.json"), "w",
              encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} ciudad-anio -> {out}  ({(time.time()-t0)/60:.1f} min)")
    print(f"-> indices_suhi_FUENTES.json")


if __name__ == "__main__":
    main()
