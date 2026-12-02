# -*- coding: utf-8 -*-
"""CAPACIDAD DE ENFRIAMIENTO del verde urbano y su distancia de influencia (§6.5).

Pregunta de gestion, no de diagnostico: si se planta o se conserva verde dentro
de la ciudad, cuanto enfria y hasta donde llega ese enfriamiento. Es el producto
de esta seccion con aplicacion mas directa a planificacion -arbolado, parques,
areas prioritarias- y se calcula entero con lo que ya esta en disco.

DEFINICIONES, que en la literatura se usan con nombres parecidos y sentidos
distintos, asi que aqui van explicitas:

  CEV   Capacidad de Enfriamiento del Verde (C). Diferencia entre la LST mediana
        del dominio IMPERMEABLE y la del VERDE INTRAURBANO, ambos dentro de la
        huella urbana del ano. Positivo = el verde esta mas frio.

        Verde intraurbano NO es el bosque de referencia: la referencia esta fuera
        de la ciudad y su contraste ya es el SUHI. Aqui se compara con el verde
        que sobrevive DENTRO, que es el que un municipio puede conservar o
        ampliar, y cuyo enfriamiento esta amortiguado por el entorno construido.
        Por eso la CEV es sistematicamente MENOR que el SUHI, y esa diferencia es
        informacion, no error.

  DIV   Distancia de Influencia del Verde (m). Hasta que distancia del borde de
        un PARCHE verde se sigue notando su enfriamiento: el punto de giro de la
        curva LST-distancia, donde la temperatura deja de subir.

        Se calcula POR PARCHE y no desde "el verde" en conjunto. Medir la
        distancia al pixel verde mas cercano sea cual sea produce una curva que
        crece sin aplanarse -comprobado: en Iquitos sube de forma monotona hasta
        900 m-, porque alejarse de todo lo verde es lo mismo que adentrarse en el
        nucleo denso, y lo que se acaba midiendo es el gradiente de densidad
        urbana, no el efecto del parche. Asignando cada pixel a su parche mas
        cercano, la curva de cada parche si tiene punto de giro.

  AMP   Amplitud de enfriamiento del parche (C). Cuanto sube la LST entre el
        borde del parche y su punto de giro.

METODO. Por ano, sobre la grilla Landsat de 30 m:
  1. huella urbana del ano = mascara impermeable dilatada, para acotar "dentro
     de la ciudad" sin depender de un limite administrativo;
  2. verde intraurbano = pixeles de la huella que NO son impermeables y tienen
     NDVI por encima de un umbral;
  3. parches verdes conexos de al menos 1 ha, que es lo minimo que sostiene una
     curva; una transformada de distancia con indices da a la vez la distancia y
     el parche mas cercano de cada pixel impermeable;
  4. medianas de LST por anillo y parche, y punto de giro de cada curva;
  5. se agrega por ano ponderando por el tamano del parche.

Se exige un minimo de pixeles por dominio, por parche y por anillo: un parque de
cuatro pixeles no sostiene una curva de enfriamiento.

Salidas:
  <ciudad>/cev.csv          un ano por fila: CEV, DIV, gradiente y tamanos
  <ciudad>/cev_perfil.csv   perfil LST por anillo de distancia, un ano por bloque
  <ciudad>/cev.json         definiciones, umbrales y tendencia
  cev_multiciudad.csv       las 15 juntas
  cev_FUENTES.json          parametros y sello de procedencia

Uso:
    python build_cev.py --todas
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
from scipy import ndimage

import config
from procedencia import sello
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
TODAS = config.ciudades_estudio()

print = functools.partial(print, flush=True)

NDVI_VERDE = 0.35        # por debajo no es vegetacion funcional en 30 m
DILATA_PX = 10           # 300 m: margen de la huella urbana alrededor de la superficie impermeable
ANILLOS_M = [0, 30, 60, 90, 120, 150, 210, 270, 330, 390, 450, 600, 750, 900]
MIN_PIX_DOM = 100        # por dominio (impermeable / verde)
MIN_PIX_ANILLO = 30
MIN_PIX_PARCHE = 11      # ~1 ha a 30 m: por debajo no sostiene una curva
RUIDO_C = 0.05           # incremento por anillo por debajo del cual es meseta


def lee(root, year):
    """LST, NDVI y mascara impermeable de un ano, en la misma grilla."""
    yd = os.path.join(root, str(year))
    fl = os.path.join(yd, f"LST_landsat_{year}.tif")
    fi = os.path.join(yd, f"indices_landsat_{year}.tif")
    if not (os.path.isfile(fl) and os.path.isfile(fi)):
        return None
    with rasterio.open(fl) as s:
        lst = s.read(1, masked=True).astype("float32")
        res = abs(s.res[0])
    with rasterio.open(fi) as s:
        idx = {d: i + 1 for i, d in enumerate(s.descriptions)}
        if "NDVI" not in idx or s.shape != lst.shape:
            return None
        ndvi = s.read(idx["NDVI"], masked=True).astype("float32")
    imp = None
    for pat in (f"mask_impermeable_mb_{year}.tif", f"mask_impermeable_{year}.tif"):
        fp = os.path.join(yd, pat)
        if os.path.isfile(fp):
            with rasterio.open(fp) as s:
                if s.shape == lst.shape:
                    imp = np.ma.filled(s.read(1, masked=True), 0).astype(bool)
            if imp is not None:
                break
    if imp is None or imp.sum() < MIN_PIX_DOM:
        return None
    val = (~np.ma.getmaskarray(lst) & ~np.ma.getmaskarray(ndvi)
           & np.isfinite(np.ma.filled(lst, np.nan)))
    return (np.ma.filled(lst, np.nan), np.ma.filled(ndvi, np.nan), imp, val, res)


def un_anio(root, year):
    d = lee(root, year)
    if d is None:
        return None, None
    lst, ndvi, imp, val, res = d

    huella = ndimage.binary_dilation(imp, iterations=DILATA_PX)
    verde = huella & ~imp & (ndvi >= NDVI_VERDE) & val
    imp_v = imp & val
    if verde.sum() < MIN_PIX_DOM or imp_v.sum() < MIN_PIX_DOM:
        return None, None

    cev = float(np.median(lst[imp_v]) - np.median(lst[verde]))

    # Una sola transformada de distancia con indices: da a la vez la distancia al
    # verde mas cercano y CUAL es ese pixel, con lo que cada pixel impermeable
    # queda asignado al parche que de verdad lo influye.
    dist, ind = ndimage.distance_transform_edt(~verde, sampling=(res, res),
                                               return_indices=True)
    etq, n_par = ndimage.label(verde, structure=np.ones((3, 3), dtype=int))
    tam = np.bincount(etq.ravel())
    tam[0] = 0
    min_par = max(MIN_PIX_PARCHE, 1)
    grandes = np.where(tam >= min_par)[0]
    cerca = etq[ind[0], ind[1]]            # parche mas cercano de cada pixel

    # Agrupacion vectorizada: recorrer parche por parche con mascaras del tamano
    # de la imagen es inviable -cientos de parches por ano y 41 anos-. Se pasa a
    # vectores 1-D sobre el impermeable y se agrupa por clave (parche, anillo).
    sel_imp = imp_v
    pid_v = cerca[sel_imp].astype("int64")
    d_v = dist[sel_imp]
    lst_v = lst[sel_imp]
    anillo_v = np.digitize(d_v, ANILLOS_M[1:], right=True)   # 0..len-2
    dentro = (anillo_v < len(ANILLOS_M) - 1) & np.isin(pid_v, grandes)
    pid_v, anillo_v, lst_v = pid_v[dentro], anillo_v[dentro], lst_v[dentro]

    n_an = len(ANILLOS_M) - 1
    clave = pid_v * n_an + anillo_v
    orden = np.argsort(clave, kind="stable")
    clave, lst_ord = clave[orden], lst_v[orden]
    cortes = np.flatnonzero(np.diff(clave)) + 1
    grupos = np.split(np.arange(len(clave)), cortes)

    por_parche = {}
    for g in grupos:
        if len(g) < MIN_PIX_ANILLO:
            continue
        k = int(clave[g[0]])
        pid, ia = divmod(k, n_an)
        por_parche.setdefault(pid, []).append(
            (ANILLOS_M[ia + 1], float(np.median(lst_ord[g])), len(g)))

    perfil, res_par = [], []
    for pid, curva in por_parche.items():
        curva.sort()
        if len(curva) < 3:
            continue
        # punto de giro: primer anillo que ya no sube por encima del ruido
        giro = None
        for i in range(1, len(curva)):
            if curva[i][1] - curva[i - 1][1] < RUIDO_C:
                giro = i - 1
                break
        censurado = giro is None
        if censurado:
            giro = len(curva) - 1          # sigue subiendo: DIV es una cota
        res_par.append({"pid": int(pid), "area_ha": float(tam[pid]) * res * res / 1e4,
                        "div_m": curva[giro][0],
                        "amp_C": curva[giro][1] - curva[0][1],
                        "censurado": bool(censurado)})
        for b, v, n in curva:
            perfil.append({"anio": year, "parche": int(pid),
                           "area_parche_ha": round(float(tam[pid]) * res * res / 1e4, 2),
                           "d_max_m": b, "n_pix": n,
                           "LST_mediana_C": round(v, 3)})

    div = amp = None
    n_cens = 0
    if res_par:
        pesos = np.array([p["area_ha"] for p in res_par])
        dd = np.array([p["div_m"] for p in res_par], dtype="float64")
        aa = np.array([p["amp_C"] for p in res_par], dtype="float64")
        orden = np.argsort(dd)
        acum = np.cumsum(pesos[orden]) / pesos.sum()
        div = float(dd[orden][np.searchsorted(acum, 0.5)])   # mediana ponderada
        amp = float(np.median(aa))
        n_cens = sum(1 for p in res_par if p["censurado"])

    fila = {"anio": year, "CEV_C": round(cev, 3),
            "DIV_m": div,
            "amplitud_C": (round(amp, 3) if amp is not None else None),
            "n_parches": len(res_par), "n_parches_sin_giro": n_cens,
            "LST_verde_intraurbano_C": round(float(np.median(lst[verde])), 3),
            "LST_impermeable_C": round(float(np.median(lst[imp_v])), 3),
            "n_pix_verde": int(verde.sum()), "n_pix_impermeable": int(imp_v.sum())}
    return fila, perfil


def sen_mk(xs, ys):
    if len(xs) < 5:
        return None, None
    from scipy import stats as st
    n = len(xs)
    pend = [(ys[j] - ys[i]) / (xs[j] - xs[i])
            for i in range(n) for j in range(i + 1, n) if xs[j] != xs[i]]
    s = sum(np.sign(ys[j] - ys[i]) for i in range(n) for j in range(i + 1, n))
    var = n * (n - 1) * (2 * n + 5) / 18.0
    z = (s - np.sign(s)) / np.sqrt(var) if var > 0 else 0.0
    return float(np.median(pend)), float(2 * (1 - st.norm.cdf(abs(z))))


def analiza(city):
    root = config.city_output_dir(city)
    anios = sorted({int(os.path.basename(p)[-8:-4])
                    for p in glob.glob(os.path.join(root, "*",
                                                    "LST_landsat_*.tif"))
                    if os.path.basename(p)[-8:-4].isdigit()})
    filas, perfiles = [], []
    for y in anios:
        f, p = un_anio(root, y)
        if f is None:
            continue
        f["ciudad"] = city
        filas.append(f)
        perfiles += [dict(ciudad=city, **q) for q in p]
    if len(filas) < 5:
        return None
    xs = [f["anio"] for f in filas]
    ys = [f["CEV_C"] for f in filas]
    s, pv = sen_mk(xs, ys)
    divs = [f["DIV_m"] for f in filas if f["DIV_m"] is not None]
    doc = {"ciudad": city, "n_anios": len(filas),
           "definiciones": {
               "CEV_C": ("LST mediana del impermeable menos la del verde "
                         "intraurbano, dentro de la huella urbana del ano; "
                         "positivo = el verde enfria"),
               "DIV_m": ("distancia desde el borde del verde hasta donde el "
                         "calentamiento se aplana"),
               "gradiente_C_por_100m": "pendiente media dentro de esa distancia"},
           "umbrales": {"ndvi_verde": NDVI_VERDE,
                        "dilatacion_huella_px": DILATA_PX,
                        "anillos_m": ANILLOS_M,
                        "min_pix_dominio": MIN_PIX_DOM,
                        "min_pix_parche": MIN_PIX_PARCHE,
                        "min_pix_anillo": MIN_PIX_ANILLO,
                        "ruido_meseta_C": RUIDO_C},
           "CEV_mediana_C": round(float(np.median(ys)), 3),
           "DIV_mediana_m": (float(np.median(divs)) if divs else None),
           "tendencia_CEV": {"sen_C_por_anio": (round(s, 4) if s else s),
                             "p_mann_kendall": (round(pv, 4) if pv else pv),
                             "n": len(ys)},
           "advertencia": ("no es el SUHI: el SUHI compara la ciudad con el "
                           "bosque de referencia EXTERIOR, y la CEV compara el "
                           "impermeable con el verde que queda DENTRO, cuyo "
                           "enfriamiento esta amortiguado por el entorno "
                           "construido. La CEV es por eso sistematicamente menor")}
    return filas, perfiles, doc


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
        filas, perfiles, doc = r
        root = config.city_output_dir(c)
        for nom, datos in (("cev.csv", filas), ("cev_perfil.csv", perfiles)):
            with open(os.path.join(root, nom), "w", newline="",
                      encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(datos[0]))
                w.writeheader(); w.writerows(datos)
        with open(os.path.join(root, "cev.json"), "w", encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2)
        todas += filas
        t = doc["tendencia_CEV"]
        print(f"    {len(filas)} años · CEV mediana {doc['CEV_mediana_C']:+.2f} °C · "
              f"influencia {doc['DIV_mediana_m']} m · "
              f"Sen {t['sen_C_por_anio']}/año (p={t['p_mann_kendall']})")

    if not todas:
        raise SystemExit("ninguna ciudad con datos")
    out = os.path.join(config.OUTPUT_DIR, "cev_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(todas[0]))
        w.writeheader(); w.writerows(todas)

    doc = {"producto": ("capacidad de enfriamiento del verde urbano y su "
                        "distancia de influencia (§6.5)"),
           "insumos": ("LST_landsat_<ano>.tif, indices_landsat_<ano>.tif (NDVI) "
                       "y mask_impermeable[_mb]_<ano>.tif, todos ya en disco"),
           "umbrales": {"ndvi_verde": NDVI_VERDE, "dilatacion_huella_px": DILATA_PX,
                        "anillos_m": ANILLOS_M, "ruido_meseta_C": RUIDO_C},
           "advertencia": ("es asociacion espacial, no un experimento: un parque "
                           "grande suele estar donde ya habia condiciones "
                           "distintas (agua, topografia, menor densidad), y parte "
                           "del contraste puede venir de ahi y no del verde"),
           "n_ciudad_anio": len(todas)}
    doc.update(sello("build_cev.py", argv=sys.argv))
    with open(os.path.join(config.OUTPUT_DIR, "cev_FUENTES.json"), "w",
              encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} ciudad-año -> {out}  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
