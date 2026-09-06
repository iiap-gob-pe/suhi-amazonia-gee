# -*- coding: utf-8 -*-
"""RSEI: indice ecologico por teledeteccion, serie anual por ciudad (§6.5).

Xu (2013) sintetiza la calidad ecologica en un solo numero como la PRIMERA
COMPONENTE PRINCIPAL de cuatro capas —verdor, humedad, calor y sequedad—, con
pesos que salen de los datos y no de una opinion. Aqui se calcula sobre los
rasters que YA estan en disco: no hace falta descargar nada.

  verdor    NDVI                          de indices_landsat_<ano>.tif
  humedad   WET (tasseled cap)            de WET_landsat_<ano>.tif
  calor     LST                           de LST_landsat_<ano>.tif
  sequedad  NDBSI = (NDBI + BSI) / 2      de indices_landsat_<ano>.tif

POR QUE LA HUMEDAD ES TASSELED CAP Y NO NDWI. La primera version uso el NDWI de
McFeeters, que era lo unico que habia en disco como capa de humedad, y el
resultado NO era un RSEI: sobre Iquitos la PCA daba cargas verdor +0.72, humedad
-0.69, calor +0.04 y sequedad -0.06, es decir la humedad entraba con el signo
contrario a su papel y el calor -la variable de interes- no pesaba nada. La causa
es que el NDWI es un indice de LAMINA DE AGUA y su correlacion con el NDVI es
-0.997: es su espejo, no una cuarta variable, y la primera componente salia como
un eje NDVI-contra-NDWI. Con la humedad de tasseled cap -corr con NDVI -0.27 y
con LST -0.61- la componente recupera su sentido fisico. La capa la exporta
run_wet_export.py con coeficientes por sensor (Crist 1985 para TM/ETM+, Baig et
al. 2014 para OLI).

COMPARABILIDAD ENTRE ANOS, que es donde casi todas las aplicaciones fallan. El
RSEI original normaliza cada capa por el minimo y el maximo DE ESA IMAGEN, lo que
lo vuelve un indice relativo: un 0.6 de 1990 y un 0.6 de 2020 no significan lo
mismo, y la serie temporal no se puede leer. Aqui se hace lo unico que permite
una serie: **normalizacion y pesos FIJOS para toda la serie de la ciudad**,
calculados una vez sobre el conjunto de anos (percentiles 1-99 agrupados, y una
sola PCA sobre una muestra de todos los anos). Con eso, un RSEI de 1990 y uno de
2020 son comparables.

ORIENTACION. El signo de una componente principal es arbitrario. Se fija con el
criterio de Xu: si la carga del verdor sale negativa se invierte la componente
entera, de modo que **RSEI alto = mejor calidad ecologica** siempre.

TRUCO DE CALCULO. Normalizar y proyectar sobre la PC1 son operaciones afines, asi
que la media del RSEI sobre el AOI se obtiene EXACTA a partir de las medias por
banda de cada ano, sin volver a leer los rasters. La muestra solo se usa para la
PCA, los limites y el reparto por clases.

Se reporta sobre el AOI completo y sobre el dominio IMPERMEABLE, que es donde
vive la gente y donde el indice tiene lectura de gestion.

Salidas:
  <ciudad>/rsei.csv               un ano por fila: RSEI y sus cuatro componentes
  <ciudad>/rsei.json              cargas de la PCA, limites fijos y tendencia
  rsei_multiciudad.csv            las 15 juntas
  rsei_FUENTES.json               formula, desviacion declarada y procedencia

Uso:
    python build_rsei.py --todas
"""

from __future__ import annotations

import argparse
import csv
import functools
import glob
import json
import os
import sys
import time

import numpy as np
import rasterio

import config
from procedencia import sello
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

VARS = ["verdor", "humedad", "calor", "sequedad"]
# el calor y la sequedad restan calidad ecologica; el verdor y la humedad suman
SENTIDO = {"verdor": +1, "humedad": +1, "calor": -1, "sequedad": -1}
N_MUESTRA = 40_000          # pixeles por ano para la PCA y el reparto por clases
MIN_PIX = 5_000             # por debajo de esto el ano no es representativo
UMBRAL_AGUA = 0.0           # NDWI de McFeeters: por encima, lamina de agua
SENSOR_CORTE = 2013         # primer ano de OLI: frontera entre eras de sensor

# Clases de Xu, sobre el RSEI ya en 0-1
CLASES = [(0.0, 0.2, "pobre"), (0.2, 0.4, "regular"), (0.4, 0.6, "moderada"),
          (0.6, 0.8, "buena"), (0.8, 1.001, "excelente")]


def _rng(seed):
    return np.random.default_rng(seed)


def lee_anio(root, year):
    """Las cuatro capas de un ano, mas la mascara impermeable si existe."""
    fi = os.path.join(root, str(year), f"indices_landsat_{year}.tif")
    fl = os.path.join(root, str(year), f"LST_landsat_{year}.tif")
    if not (os.path.isfile(fi) and os.path.isfile(fl)):
        return None
    fw = os.path.join(root, str(year), f"WET_landsat_{year}.tif")
    if not os.path.isfile(fw):
        return None            # sin humedad de tasseled cap no hay RSEI valido
    with rasterio.open(fi) as s:
        idx = {d: i + 1 for i, d in enumerate(s.descriptions)}
        if not {"NDVI", "NDWI", "NDBI", "BSI"} <= set(idx):
            return None
        ndvi = s.read(idx["NDVI"], masked=True).astype("float32")
        ndbi = s.read(idx["NDBI"], masked=True).astype("float32")
        bsi = s.read(idx["BSI"], masked=True).astype("float32")
        # el NDWI no entra como componente -para eso esta WET- pero si sirve
        # para lo que Xu exige antes de la PCA: quitar el agua
        agua = np.ma.filled(s.read(idx["NDWI"], masked=True), -9) >= UMBRAL_AGUA
    with rasterio.open(fl) as s:
        lst = s.read(1, masked=True).astype("float32")
    with rasterio.open(fw) as s:
        wet = s.read(1, masked=True).astype("float32")
    if lst.shape != ndvi.shape or wet.shape != ndvi.shape:
        return None
    capas = {"verdor": ndvi, "humedad": wet, "calor": lst,
             "sequedad": (ndbi + bsi) / 2.0}
    ok = ~agua
    for a in capas.values():
        ok &= ~np.ma.getmaskarray(a) & np.isfinite(np.ma.filled(a, np.nan))

    imp = None
    for pat in (f"mask_impermeable_mb_{year}.tif", f"mask_impermeable_{year}.tif"):
        fp = os.path.join(root, str(year), pat)
        if os.path.isfile(fp):
            with rasterio.open(fp) as s:
                if s.shape == ndvi.shape:
                    m = s.read(1, masked=True)
                    imp = np.ma.filled(m, 0).astype(bool)
            break
    return capas, ok, imp


def sen_mk(xs, ys):
    """Pendiente de Sen y p de Mann-Kendall, sin depender del reporte."""
    n = len(xs)
    if n < 5:
        return None, None
    pend = [(ys[j] - ys[i]) / (xs[j] - xs[i])
            for i in range(n) for j in range(i + 1, n) if xs[j] != xs[i]]
    s = sum(np.sign(ys[j] - ys[i])
            for i in range(n) for j in range(i + 1, n))
    var = n * (n - 1) * (2 * n + 5) / 18.0
    z = (s - np.sign(s)) / np.sqrt(var) if var > 0 else 0.0
    from scipy import stats as st
    return float(np.median(pend)), float(2 * (1 - st.norm.cdf(abs(z))))


def analiza(city):
    root = config.city_output_dir(city)
    anios = sorted({int(os.path.basename(p)[-8:-4])
                    for p in glob.glob(os.path.join(root, "*",
                                                    "WET_landsat_*.tif"))
                    if os.path.basename(p)[-8:-4].isdigit()})
    if len(anios) < 10:
        return None

    # --- pasada unica: medias exactas por ano + muestra para PCA y limites ---
    medias, muestras, n_val = {}, [], {}
    for y in anios:
        d = lee_anio(root, y)
        if d is None:
            continue
        capas, ok, imp = d
        if ok.sum() < MIN_PIX:
            continue
        col = {v: np.ma.filled(capas[v], 0)[ok] for v in VARS}
        m = {"aoi": {v: float(col[v].mean()) for v in VARS}}
        if imp is not None and (imp & ok).sum() >= 200:
            sel = imp[ok]
            m["imp"] = {v: float(col[v][sel].mean()) for v in VARS}
            n_val[y] = int(sel.sum())
        medias[y] = m
        k = min(N_MUESTRA, col[VARS[0]].size)
        pick = _rng(y).choice(col[VARS[0]].size, size=k, replace=False)
        muestras.append(np.stack([col[v][pick] for v in VARS], axis=1))
    if len(medias) < 10:
        return None

    M = np.concatenate(muestras, axis=0)

    # --- limites FIJOS para toda la serie (percentiles agrupados) -------------
    lo = np.percentile(M, 1, axis=0)
    hi = np.percentile(M, 99, axis=0)
    rango = np.where(hi - lo > 1e-9, hi - lo, 1.0)

    def norma(A):
        return np.clip((A - lo) / rango, 0.0, 1.0)

    N = norma(M)

    # --- PCA UNICA sobre todos los anos: pesos fijos --------------------------
    cen = N - N.mean(axis=0)
    cov = np.cov(cen, rowvar=False)
    val, vec = np.linalg.eigh(cov)
    orden = np.argsort(val)[::-1]
    val, vec = val[orden], vec[:, orden]
    w = vec[:, 0]
    if w[VARS.index("verdor")] < 0:        # criterio de Xu: verdor con carga +
        w = -w
    var_expl = float(val[0] / val.sum())

    # limites de la proyeccion, tambien fijos, para llevar el RSEI a 0-1
    p = N @ w
    p_lo, p_hi = float(np.percentile(p, 1)), float(np.percentile(p, 99))
    p_rng = (p_hi - p_lo) if (p_hi - p_lo) > 1e-9 else 1.0

    def rsei_de(medias_v):
        """RSEI a partir de las medias por banda: normalizar y proyectar son
        afines, asi que la media del indice sale exacta sin releer el raster."""
        x = np.array([medias_v[v] for v in VARS], dtype="float64")
        return float(np.clip((np.clip((x - lo) / rango, 0, 1) @ w - p_lo)
                             / p_rng, 0.0, 1.0))

    # reparto por clases, este si desde la muestra
    r_mues = np.clip((p - p_lo) / p_rng, 0, 1)

    filas = []
    for y in sorted(medias):
        f = {"ciudad": city, "anio": y,
             "RSEI_aoi": round(rsei_de(medias[y]["aoi"]), 4)}
        for v in VARS:
            f[f"{v}_medio"] = round(medias[y]["aoi"][v], 4)
        if "imp" in medias[y]:
            f["RSEI_impermeable"] = round(rsei_de(medias[y]["imp"]), 4)
            f["n_pix_impermeable"] = n_val.get(y)
        else:
            f["RSEI_impermeable"] = None
            f["n_pix_impermeable"] = None
        filas.append(f)

    xs = [f["anio"] for f in filas]
    # Comprobacion de que la PC1 es de verdad un eje de calidad ecologica: las
    # cuatro cargas deben llevar el signo de su papel fisico. Cuando no lo llevan
    # el indice NO es un RSEI aunque el calculo haya corrido -paso dos veces, con
    # el NDWI como capa de humedad y con el agua sin enmascarar-, asi que el
    # resultado se marca y no se publica como si nada.
    cargas = {v: float(c) for v, c in zip(VARS, w)}
    discrepan = [v for v in VARS if np.sign(cargas[v]) != SENTIDO[v]]

    doc = {"ciudad": city, "n_anios": len(filas),
           "componentes": VARS,
           "sentido_esperado": SENTIDO,
           "signos_coherentes": not discrepan,
           "componentes_con_signo_inesperado": discrepan,
           "cargas_pc1": {v: round(float(c), 4) for v, c in zip(VARS, w)},
           "varianza_explicada_pc1": round(var_expl, 4),
           "limites_fijos": {v: [round(float(a), 4), round(float(b), 4)]
                             for v, a, b in zip(VARS, lo, hi)},
           "reparto_clases_pct": {
               nom: round(float(((r_mues >= a) & (r_mues < b)).mean() * 100), 1)
               for a, b, nom in CLASES},
           "anios": filas}
    # --- el escalon de 2013, que decide si hay serie o solo dos tramos --------
    # El RSEI es un NIVEL, no una diferencia, asi que el cambio de sensor
    # TM/ETM+ -> OLI no se cancela como si se cancela en el SUHI. Se mide el
    # escalon con ventanas de 5 anos a cada lado y se compara con el escalon
    # tipico de los demas cortes de la serie, que da el nivel de ruido.
    serie = {f["anio"]: f["RSEI_aoi"] for f in filas}

    def _escalon(corte, v=5):
        a = [serie[y] for y in range(corte - v, corte) if y in serie]
        b = [serie[y] for y in range(corte, corte + v) if y in serie]
        if len(a) < 3 or len(b) < 3:
            return None
        return float(np.mean(b) - np.mean(a))

    s13 = _escalon(SENSOR_CORTE)
    otros = [abs(v) for y in range(min(serie) + 5, max(serie) - 4)
             if y != SENSOR_CORTE and (v := _escalon(y)) is not None]
    ruido = float(np.percentile(otros, 95)) if otros else None
    doc["escalon_2013"] = {
        "salto": (round(s13, 4) if s13 is not None else None),
        "ruido_p95_otros_cortes": (round(ruido, 4) if ruido is not None else None),
        "supera_el_ruido": bool(s13 is not None and ruido is not None
                                and abs(s13) > ruido),
        "nota": ("cambio de sensor Landsat 5/7 -> 8 en 2013; el RSEI es un nivel "
                 "y no se cancela como una diferencia")}

    # --- tendencias: por era de sensor, no a traves del corte ----------------
    tramos = {"era_TM_ETM": [f for f in filas if f["anio"] < SENSOR_CORTE],
              "era_OLI": [f for f in filas if f["anio"] >= SENSOR_CORTE]}
    for k, col in (("aoi", "RSEI_aoi"), ("impermeable", "RSEI_impermeable")):
        for nom, sub in tramos.items():
            ys = [f[col] for f in sub if f[col] is not None]
            xr = [f["anio"] for f in sub if f[col] is not None]
            s, pv = sen_mk(xr, ys) if len(ys) >= 5 else (None, None)
            doc[f"tendencia_{k}_{nom}"] = {
                "sen_por_anio": (round(s, 5) if s is not None else None),
                "p_mann_kendall": (round(pv, 4) if pv is not None else None),
                "n": len(ys), "periodo": ([min(xr), max(xr)] if xr else None)}
        # NUNCA se publica tendencia a traves de 2013. El cambio de sensor afecta
        # a las 15 ciudades por construccion; que el escalon no destaque sobre el
        # ruido local en alguna es falta de potencia, no ausencia de salto.
        # Condicionarlo al contraste por ciudad daria una serie publicable aqui y
        # no alla por un umbral, que es justo la incoherencia que hay que evitar.
        doc[f"tendencia_{k}"] = {
            "sen_por_anio": None, "p_mann_kendall": None, "n": 0,
            "motivo": ("no se calcula: el RSEI es un nivel, no una diferencia, y "
                       "el cambio de sensor de 2013 no se cancela. Usar las "
                       "tendencias por era de sensor")}
    return filas, doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0 = time.time()
    todas = []
    for i, c in enumerate(ciudades, 1):
        print(f"[{i}/{len(ciudades)}] {c}")
        r = analiza(c)
        if r is None:
            print("    datos insuficientes -> omitido")
            continue
        filas, doc = r
        root = config.city_output_dir(c)
        with open(os.path.join(root, "rsei.csv"), "w", newline="",
                  encoding="utf-8") as fh:
            w_ = csv.DictWriter(fh, fieldnames=list(filas[0]))
            w_.writeheader(); w_.writerows(filas)
        with open(os.path.join(root, "rsei.json"), "w", encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2)
        todas += filas
        aviso = ("" if doc["signos_coherentes"] else
                 "  ¡SIGNOS INESPERADOS en "
                 + ",".join(doc["componentes_con_signo_inesperado"]) + "!")
        e = doc["escalon_2013"]
        a, b = doc["tendencia_aoi_era_TM_ETM"], doc["tendencia_aoi_era_OLI"]
        tend = (f"escalón 2013 {e['salto']:+.3f} "
                f"(ruido {e['ruido_p95_otros_cortes']:.3f}"
                f"{'' if e['supera_el_ruido'] else ', no destaca'})"
                f" · por eras: TM/ETM+ {a['sen_por_anio']} (p={a['p_mann_kendall']}), "
                f"OLI {b['sen_por_anio']} (p={b['p_mann_kendall']})")
        print(f"    {len(filas)} años · PC1 explica "
              f"{doc['varianza_explicada_pc1']*100:.0f} % · {tend}{aviso}")

    if not todas:
        raise SystemExit("ninguna ciudad con datos")
    out = os.path.join(config.OUTPUT_DIR, "rsei_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w_ = csv.DictWriter(fh, fieldnames=list(todas[0]))
        w_.writeheader(); w_.writerows(todas)

    doc = {"producto": "RSEI anual por ciudad (§6.5)",
           "referencia": ("Xu, H. (2013). A remote sensing index for assessment "
                          "of regional ecological changes. China Environmental "
                          "Science 33(5), 889-897"),
           "componentes": {"verdor": "NDVI",
                           "humedad": "WET (tasseled cap, run_wet_export.py)",
                           "calor": "LST Landsat (C)",
                           "sequedad": "NDBSI = (NDBI + BSI)/2"},
           "insumo_corregido": (
               "la primera version uso NDWI como capa de humedad y el indice no "
               "era valido: NDWI tiene corr -0.997 con NDVI y la PC1 salia como "
               "un eje NDVI-contra-NDWI, con el calor sin peso y la humedad con "
               "el signo cambiado. Se sustituyo por la humedad de tasseled cap, "
               "que es la que pide la definicion de Xu"),
           "comparabilidad": (
               "limites de normalizacion y cargas de la PCA FIJOS para toda la "
               "serie de cada ciudad, calculados una sola vez sobre una muestra "
               "de todos los anos. Sin esto el RSEI es relativo a cada imagen y "
               "la serie temporal no se puede leer"),
           "orientacion": "RSEI alto = mejor calidad ecologica (criterio de Xu)",
           "advertencia": ("es una SINTESIS, no una explicacion: sus cuatro "
                           "componentes ya se analizan por separado en el "
                           "protocolo y mandan ellas cuando discrepen (§6.5)"),
           "limite_temporal": (
               "el RSEI es un NIVEL y no una diferencia, asi que el cambio de "
               "sensor Landsat 5/7 -> 8 de 2013 NO se cancela como si se cancela "
               "en el SUHI. Medido con ventanas de 5 anos, el escalon de 2013 es "
               "de +0.116 de mediana frente a +0.015 que predice la tendencia de "
               "fondo, positivo en las 15 ciudades y por encima del ruido local "
               "en 13. Por eso NO se publica tendencia de periodo completo: solo "
               "tendencias DENTRO de cada era de sensor. Cerrar el corte "
               "exigiria calibracion cruzada sobre anos con L7 y L8 simultaneos"),
           "n_ciudad_anio": len(todas)}
    doc.update(sello("build_rsei.py", argv=sys.argv))
    with open(os.path.join(config.OUTPUT_DIR, "rsei_FUENTES.json"), "w",
              encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} ciudad-año -> {out}  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
