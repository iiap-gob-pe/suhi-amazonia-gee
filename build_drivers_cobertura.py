# -*- coding: utf-8 -*-
"""DRIVERS DE COBERTURA del SUHI: que cambios del territorio acompanan al SUHI.

Responde al objetivo 6 de §1.3 e implementa §12.2. `build_drivers.py` ya mide dos
variables (area impermeable y LST del bosque de referencia); aqui se anade la
dimension que faltaba: **como cambia la cobertura del suelo** — cuanto bosque se
pierde, a que se convierte y que reparto de coberturas queda — usando la serie
anual de MapBiomas C4, que cubre 1985-2025 con el mismo esquema de clases (§9.2).

Variables por ciudad y ano, dentro del AOI_fijo:

  bosque_ha            clases 3 + 4 + 6 (tierra firme, seco, inundable): formacion
                       boscosa natural, sea cual sea el bioma de la ciudad
  bosque_frac          bosque_ha / area del AOI
  deforestacion_ha     bosque_ha(t-1) - bosque_ha(t); positivo = perdida
  deforestacion_acum_ha  bosque del primer ano - bosque del ano t
  impermeable_ha       clase 24
  agropecuario_ha      clases 21, 15, 40, 35, 9 (mosaico, pasto, arroz, palma,
                       plantacion): cobertura antropica NO impermeable
  veg_no_boscosa_ha    clases 12, 66, 51, 11, 82
  suelo_desnudo_ha     clases 25, 68, 23, 30, 92
  agua_ha              clase 33
  bosque_a_urbano_ha   pixeles que eran bosque en t-1 y son clase 24 en t
  bosque_a_agro_ha     idem hacia cobertura agropecuaria

Las dos ultimas son TRANSICIONES pixel a pixel, no diferencias de area: distinguen
"la ciudad crecio sobre bosque" de "la ciudad crecio sobre pasto ya deforestado",
que es justo lo que una diferencia de totales no puede separar.

Se asocian con las TRES series de SUHI, sin mezclarlas (§9.1):
  SUHI dia MapBiomas   resumen_anual_mapbiomas.csv   1985-2025
  SUHI dia DW          resumen_anual_dw.csv          2016-2025
  SUHI noche MODIS     lst_fina/modis_suhi_utfvi_series.csv  2000-2025

Se reporta **asociacion, no causalidad** (§12.1): Spearman sobre anios publicables,
con su n y su p. Con n pequeno -sobre todo en la ventana DW- una correlacion alta
no significa gran cosa, y por eso el n va siempre al lado.

Salidas:
  <ciudad>/drivers_cobertura.csv        una fila por ano
  <ciudad>/drivers_cobertura.json       correlaciones por serie de SUHI
  <ciudad>/reporte_historico_{mapbiomas,dw}/fig_drivers_cobertura.png
  drivers_cobertura_multiciudad.csv     las 15 juntas

Uso:
    python build_drivers_cobertura.py --todas
    python build_drivers_cobertura.py --ciudades iquitos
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
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
# Universo MEDIDO (config.ciudades_analizadas): este producto se cita
# como resultado, de modo que no puede incluir una ciudad sin ningun
# ano util. Ver la nota de ciudades_analizadas en config.py.
TODAS = config.ciudades_analizadas("resumen_anual.csv")

print = functools.partial(print, flush=True)

# Agrupaciones de clases MapBiomas C4 (§9.2). El bosque incluye la clase 4
# (bosque seco) para que Jaen y Bagua Grande no aparezcan como ciudades "sin
# bosque": su formacion boscosa natural es otra, no inexistente.
G_BOSQUE = (3, 4, 6)
G_AGRO = (21, 15, 40, 35, 9)
G_VEG_NB = (12, 66, 51, 11, 82)
G_SUELO = (25, 68, 23, 30, 92)
G_AGUA = (33,)
URB = 24

DRIVERS = ["bosque_ha", "bosque_frac", "deforestacion_ha", "deforestacion_acum_ha",
           "impermeable_ha", "agropecuario_ha", "veg_no_boscosa_ha",
           "suelo_desnudo_ha", "agua_ha", "bosque_a_urbano_ha", "bosque_a_agro_ha"]

# Signo que predice la fisica, para no dar por buena una correlacion que apunte
# al reves (mismo criterio que §11.2). None = sin expectativa direccional clara.
SIGNO_ESPERADO = {
    "bosque_ha": "-", "bosque_frac": "-", "deforestacion_ha": "+",
    "deforestacion_acum_ha": "+", "impermeable_ha": "+", "agropecuario_ha": "+",
    "veg_no_boscosa_ha": None, "suelo_desnudo_ha": "+", "agua_ha": "-",
    "bosque_a_urbano_ha": "+", "bosque_a_agro_ha": "+",
}


def _areas(lab, px_ha):
    def ha(clases):
        return round(float(np.isin(lab, clases).sum()) * px_ha, 1)
    return {
        "bosque_ha": ha(G_BOSQUE), "impermeable_ha": ha((URB,)),
        "agropecuario_ha": ha(G_AGRO), "veg_no_boscosa_ha": ha(G_VEG_NB),
        "suelo_desnudo_ha": ha(G_SUELO), "agua_ha": ha(G_AGUA),
    }


def cobertura_por_anio(city, y0, y1):
    root = config.city_output_dir(city)
    filas, prev, prev_lab = [], None, None
    for year in range(y0, y1 + 1):
        fp = os.path.join(root, str(year), f"mb_label_{year}.tif")
        if not os.path.isfile(fp):
            continue
        with rasterio.open(fp) as d:
            lab = d.read(1)
            px_ha = abs(d.transform.a * d.transform.e) / 1e4
        aoi_ha = round(float((lab > 0).sum()) * px_ha, 1)
        f = {"ciudad": city, "anio": year, "aoi_ha": aoi_ha}
        f.update(_areas(lab, px_ha))
        f["bosque_frac"] = round(f["bosque_ha"] / aoi_ha, 4) if aoi_ha else None

        if prev is not None and prev_lab is not None and prev_lab.shape == lab.shape:
            f["deforestacion_ha"] = round(prev["bosque_ha"] - f["bosque_ha"], 1)
            era_bosque = np.isin(prev_lab, G_BOSQUE)
            f["bosque_a_urbano_ha"] = round(
                float((era_bosque & (lab == URB)).sum()) * px_ha, 1)
            f["bosque_a_agro_ha"] = round(
                float((era_bosque & np.isin(lab, G_AGRO)).sum()) * px_ha, 1)
        else:
            f["deforestacion_ha"] = None
            f["bosque_a_urbano_ha"] = None
            f["bosque_a_agro_ha"] = None
        filas.append(f)
        prev, prev_lab = f, lab

    if filas:
        b0 = filas[0]["bosque_ha"]
        for f in filas:
            f["deforestacion_acum_ha"] = round(b0 - f["bosque_ha"], 1)
    return filas


def _suhi_csv(fp, col="SUHI_A_expansion_C"):
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            # config.FLAGS_UTILES, no solo "publicable": un ano `valido` paso
            # los controles fisicos y de cobertura minima, y exigir publicable
            # borraba ciudades completas (Oxapampa no tiene ningun publicable).
            if (r.get("flag_calidad") or "").strip() not in config.FLAGS_UTILES:
                continue
            v = r.get(col)
            if v not in (None, ""):
                out[int(r["anio"])] = float(v)
    return out


def _suhi_noche(root):
    fp = os.path.join(root, "lst_fina", "modis_suhi_utfvi_series.csv")
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                out[int(r["year"])] = float(r["suhi_night"])
            except (TypeError, ValueError, KeyError):
                continue
    return out


def correlaciona(filas, suhi):
    """Spearman de cada driver contra la serie de SUHI dada."""
    res = {}
    for d in DRIVERS:
        pares = [(f[d], suhi[f["anio"]]) for f in filas
                 if f.get(d) is not None and f["anio"] in suhi]
        if len(pares) < 6:
            res[d] = {"n": len(pares), "rho": None, "p": None,
                      "signo_esperado": SIGNO_ESPERADO[d], "coincide": None}
            continue
        x = np.array([p[0] for p in pares], dtype=float)
        y = np.array([p[1] for p in pares], dtype=float)
        if np.all(x == x[0]):
            res[d] = {"n": len(pares), "rho": None, "p": None,
                      "signo_esperado": SIGNO_ESPERADO[d], "coincide": None}
            continue
        rho, p = stats.spearmanr(x, y)
        esp = SIGNO_ESPERADO[d]
        # bool() explicito: spearmanr devuelve numpy, y numpy.bool_ no es
        # serializable a JSON.
        coincide = None if esp is None else bool((rho > 0) == (esp == "+"))
        res[d] = {"n": len(pares), "rho": round(float(rho), 3),
                  "p": round(float(p), 4), "signo_esperado": esp,
                  "coincide": coincide,
                  "utilizable": bool(esp is not None and coincide and p < 0.05)}
    return res


def figura(city, filas, corr, destinos):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ys = [f["anio"] for f in filas]
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.4), sharex=True,
                             gridspec_kw={"height_ratios": [1.35, 1]})
    ax = axes[0]
    ax.plot(ys, [f["bosque_ha"] / 1000 for f in filas], "-", color="#2e7d32",
            lw=2, label="bosque (miles de ha)")
    ax.plot(ys, [f["agropecuario_ha"] / 1000 for f in filas], "-", color="#b5651d",
            lw=1.6, label="agropecuario (miles de ha)")
    ax.plot(ys, [f["impermeable_ha"] / 1000 for f in filas], "-", color="#7b1fa2",
            lw=1.8, label="impermeable (miles de ha)")
    ax.set_ylabel("Superficie (miles de ha)")
    ax.set_title(f"Cobertura del suelo y conversión — {city.replace('_', ' ').title()} "
                 f"(MapBiomas C4)")
    ax.legend(fontsize=8, frameon=False, ncol=3)
    ax.grid(True, color="#e0e0e0", lw=0.7); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    ax2 = axes[1]
    d = [f.get("deforestacion_ha") or 0 for f in filas]
    ax2.bar(ys, d, color="#c62828", width=0.8, label="pérdida de bosque (ha/año)")
    bu = [f.get("bosque_a_urbano_ha") or 0 for f in filas]
    ax2.bar(ys, bu, color="#4527a0", width=0.8, label="bosque → urbano (ha/año)")
    ax2.axhline(0, color="#666", lw=0.8)
    ax2.set_ylabel("ha / año"); ax2.set_xlabel("Año")
    ax2.legend(fontsize=8, frameon=False, ncol=2)
    ax2.grid(True, color="#e0e0e0", lw=0.7); ax2.set_axisbelow(True)
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)

    fig.tight_layout()
    for dst in destinos:
        os.makedirs(dst, exist_ok=True)
        fig.savefig(os.path.join(dst, "fig_drivers_cobertura.png"), dpi=110,
                    bbox_inches="tight")
    plt.close(fig)


def procesa(city, y0, y1):
    root = config.city_output_dir(city)
    filas = cobertura_por_anio(city, y0, y1)
    if not filas:
        print(f"  [{city}] sin mb_label -> omitido")
        return []

    series = {
        "dia_mapbiomas": _suhi_csv(os.path.join(root, "resumen_anual_mapbiomas.csv")),
        "dia_dw": _suhi_csv(os.path.join(root, "resumen_anual_dw.csv")),
        "noche_modis": _suhi_noche(root),
    }
    corr = {k: correlaciona(filas, v) for k, v in series.items() if v}

    cols = ["ciudad", "anio", "aoi_ha"] + DRIVERS
    with open(os.path.join(root, "drivers_cobertura.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)
    with open(os.path.join(root, "drivers_cobertura.json"), "w",
              encoding="utf-8") as fh:
        json.dump({"ciudad": city, "periodo": [filas[0]["anio"], filas[-1]["anio"]],
                   "n_anios": len(filas), "correlaciones": corr,
                   "nota": ("Spearman sobre anios publicables; asociacion, NO "
                            "causalidad (§12.1). 'utilizable' exige p<0.05 Y que "
                            "el signo coincida con el esperado por la fisica.")},
                  fh, ensure_ascii=False, indent=2)

    figura(city, filas, corr,
           [os.path.join(root, "reporte_historico_mapbiomas"),
            os.path.join(root, "reporte_historico_dw")])

    b0, b1 = filas[0]["bosque_ha"], filas[-1]["bosque_ha"]
    perd = 100 * (b0 - b1) / b0 if b0 else float("nan")
    u0, u1 = filas[0]["impermeable_ha"], filas[-1]["impermeable_ha"]
    cre = 100 * (u1 - u0) / u0 if u0 else float("nan")
    util = {k: [d for d, v in c.items() if v.get("utilizable")]
            for k, c in corr.items()}
    print(f"  [{city}] bosque {b0:,.0f}->{b1:,.0f} ha "
          f"({'perdida' if perd > 0 else 'ganancia'} {abs(perd):.1f} %), "
          f"impermeable {u0:,.0f}->{u1:,.0f} ha ({cre:+.1f} %)")
    for k, v in util.items():
        print(f"      {k:14} drivers utilizables: {', '.join(v) if v else 'ninguno'}")
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--y0", type=int, default=config.MAPBIOMAS_YEAR_START)
    ap.add_argument("--y1", type=int, default=config.MAPBIOMAS_YEAR_END)
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0, todas = time.time(), []
    for i, c in enumerate(ciudades, 1):
        print(f"[{i}/{len(ciudades)}] {c}")
        todas += procesa(c, args.y0, args.y1)

    if todas:
        out = os.path.join(config.OUTPUT_DIR, "drivers_cobertura_multiciudad.csv")
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["ciudad", "anio", "aoi_ha"] + DRIVERS,
                               extrasaction="ignore")
            w.writeheader()
            w.writerows(todas)
        doc = {
            "producto": "drivers de cobertura del SUHI (METODOLOGIA §12.2)",
            "n_ciudad_anio": len(todas),
            "variables": DRIVERS,
            "signo_esperado": SIGNO_ESPERADO,
            "agrupaciones_de_clases": {
                "bosque": list(G_BOSQUE), "agropecuario": list(G_AGRO),
                "veg_no_boscosa": list(G_VEG_NB), "suelo_desnudo": list(G_SUELO),
                "agua": list(G_AGUA), "urbano": [URB]},
            "criterio_utilizable": ("Spearman p<0.05 Y signo coincidente con el "
                                   "esperado; asociacion, NO causalidad (§12.1)"),
            "series_contrastadas": [
                "resumen_anual_mapbiomas.csv (dia, 1985-2025)",
                "resumen_anual_dw.csv (dia, 2016-2025)",
                "lst_fina/modis_suhi_utfvi_series.csv (noche, 2000-2025)"],
        }
        doc.update(sello(
            "build_drivers_cobertura.py", argv=sys.argv,
            parametros={"coleccion_cobertura": config.COL_MAPBIOMAS,
                        "anios": [args.y0, args.y1]}))
        with open(os.path.join(config.OUTPUT_DIR,
                               "drivers_cobertura_FUENTES.json"), "w",
                  encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2)
        print(f"\n{len(todas)} ciudad-anio -> {out}  ({(time.time()-t0)/60:.1f} min)")
        print("-> drivers_cobertura_FUENTES.json")


if __name__ == "__main__":
    main()
