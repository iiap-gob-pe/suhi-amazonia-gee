# -*- coding: utf-8 -*-
"""Bosque de referencia ANUAL desde MapBiomas Peru C4 (1985-2025).

DECISION del 2026-12-01: la referencia forestal de la SUHI deja de ser una
mascara congelada y pasa a derivarse del MapBiomas del PROPIO ano t. La
congelada (`mask_bosque_ref_fijo.tif`, Dynamic World 2016-2025) queda como
historico del proyecto y no se cita en el articulo.

Por que
-------
La referencia congelada se proyectaba hacia atras sobre el supuesto de que la
deforestacion amazonica es unidireccional, de modo que el bosque de 2016-2025
tambien fue bosque en 1985-2015. Se midio contra MapBiomas y es falso: solo el
34 % de sus pixeles es bosque admisible en TODOS los anos, y en siete ciudades
la mascara congelada no es bosque para MapBiomas ni al principio de la serie
(Tocache 27 % cayendo a 12 %, Lamas 27 %, Soritor 31 %, Bellavista 43 %,
Juanjui 44 %, Tingo Maria 45 %, Tarapoto 49 %). Ahi la referencia publicada
estaba simplemente mal puesta: el nivel de SUHI salia hasta 0,94 C bajo
(Tocache) y la LST de referencia hasta 1,38 C mas calida de lo que es el
bosque realmente existente (Lamas).

Con referencia anual el numerador (impermeable_t, clase 24) y el denominador
salen del MISMO producto y del MISMO ano, que es lo que hace la literatura
proxima (Carrillo-Niquete et al., 2022, usa "la LST media del bosque de cada
ano de analisis como valor de referencia"; Yang et al., 2024, cobertura anual).

Riesgo conocido y acotado
-------------------------
Si el conjunto de pixeles cambia cada ano, un cambio en el clasificador se
colaria en la serie como senal termica. Se midio sobre las 31 ciudades, contra
la serie congelada que se conserva en `.ref_congelada`:

  nivel       mediana del conjunto 5,40 -> 5,50 C; cambio mediano por ciudad
              +0,14 C (rango -0,35 a +0,94), sube en 24 y baja en 7
  referencia  LST mediana 28,25 -> 27,74 C (-0,30): mide bosque de verdad
  tendencia   r = 0,902 entre pendientes de Sen, cambio mediano -0,005
              C/decada, maximo 0,31, y 8 de 30 ciudades se mueven mas de 0,15
  anos        1016 -> 1073 anos-ciudad admitidos (+57)

El numero de tendencias significativas no cambia (18 de 30), pero seis ciudades
cruzan el umbral en un sentido o en otro y cuatro cambian de signo -Aguaytia,
Bellavista, Mazamari y Pangoa-, todas con pendientes proximas a cero. La
tendencia es por tanto MAYORMENTE robusta al cambio de referencia, no
indiferente: el conjunto de ciudades con tendencia significativa se conserva en
tamano pero no en composicion, y eso debe reportarse.

Definicion
----------
El DOMINIO geometrico es el mismo que el de 9.6 y se reconstruye en local a
partir de `dem.tif` (bandas elev / pendiente, misma malla de 30 m):

    banda altitudinal   |elev - elev_mediana(urbano_max_mb)| <= REF_BANDA_ELEV_M
    pendiente           < REF_SLOPE_MAX_DEG
    anillo urbano       fuera de la dilatacion de URBAN_EDGE_BUFFER_M de
                        urbano_max_mb (misma estructura y radio que
                        postproc.apply_edge_exclusion)

ENMIENDA del 2026-12-09: el anclaje urbano del dominio era `mask_urbano_max.tif`,
la envolvente de Dynamic World 2016-2025 a 10 m. Pasa a ser
`mask_urbano_max_mb.tif`, la union de las mascaras urbanas MapBiomas de
1985-2025 a 30 m, para que ningun dato del estudio dependa de DW. No es la misma
mancha: cubre cuatro decenios en vez de uno y en ciudades donde DW sobredetecta
urbano es bastante menor (Tocache 12 943 px frente a 21 438). Desplaza por tanto
la mediana altitudinal y el anillo, y con ellos el dominio de la referencia.

Lo que cambia respecto de la congelada es el TEST DE BOSQUE: en vez de las
probabilidades de Dynamic World del decenio 2016-2025 se exige que MapBiomas
clasifique el pixel como bosque EN EL ANO t. Se admiten las clases 3 (bosque de
tierra firme) y 6 (bosque inundable), que es el conjunto `amplia` ya usado por
`analiza_persistencia_ref_bosque.py`: excluir la 6 vacia la referencia en la
llanura, donde la varzea es el bosque dominante del entorno.

El dominio NO lleva el test de bosque de DW, asi que la referencia anual puede
incluir pixeles que DW no dio por bosque. Eso es deliberado: en las siete
ciudades de arriba el problema era justamente la colocacion espacial de DW.

Limite de la fuente
-------------------
MapBiomas Peru C4 termina en 2025 (`config.MAPBIOMAS_YEAR_END`) y las series
Landsat llegan a 2026. El ano 2026 queda sin referencia anual y se declara.

Salidas por ciudad
------------------
    mask_bosque_ref_anual_<ano>.tif   referencia del ano (uint8, 1 = bosque)
    mask_bosque_ref_dominio.tif       dominio geometrico, sin test de bosque
    bosque_ref_anual.json             diagnostico por ano y solapes

Uso
---
    python build_bosque_ref_anual.py --todas
    python build_bosque_ref_anual.py --ciudades iquitos tocache
    python build_bosque_ref_anual.py --todas --force
"""

from __future__ import annotations

import argparse
import functools
import json
import os
import time

import numpy as np
import rasterio
from scipy import ndimage

import config

print = functools.partial(print, flush=True)

CLASES_BOSQUE = (3, 6)          # tierra firme + inundable ("amplia")
MIN_PX_REF = 1000               # mismo piso que analiza_persistencia_ref_bosque
NOMBRE_ANUAL = "mask_bosque_ref_anual_%d.tif"
NOMBRE_DOMINIO = "mask_bosque_ref_dominio.tif"
NOMBRE_JSON = "bosque_ref_anual.json"


def _leer(fp, banda=1):
    with rasterio.open(fp) as s:
        return s.read(banda), s.profile, s.nodata


def _bandas_dem(fp):
    """Devuelve (elev, pendiente) con nodata puesto a NaN."""
    with rasterio.open(fp) as s:
        nombres = [s.descriptions[i] or "" for i in range(s.count)]
        try:
            i_e = nombres.index("elev") + 1
            i_p = nombres.index("pendiente") + 1
        except ValueError:
            i_e, i_p = 1, 2
        elev = s.read(i_e).astype("float64")
        pend = s.read(i_p).astype("float64")
        nod = s.nodata
    for a in (elev, pend):
        if nod is not None:
            a[a == nod] = np.nan
        a[~np.isfinite(a)] = np.nan
    return elev, pend


def dominio_geometrico(cdir):
    """Dominio fijo de la referencia: banda altitudinal, pendiente y anillo.

    Reproduce en local la geometria de `dynamicworld.forest_ref_candidate` +
    `postproc.apply_edge_exclusion`, sin su test de bosque de DW.

    El «anillo de 500 m» no es euclidiano y conviene saberlo: son 17 iteraciones
    de dilatacion con conectividad de cuatro vecinos sobre la rejilla de 30 m, es
    decir un rombo, cuyo alcance medido es de 510 m sobre los ejes y 339 m en la
    diagonal. Su SUPERFICIE si equivale a la declarada -613 celdas frente a las
    609 del disco de 500 m, menos del 1 %-, asi que la discrepancia es de forma.
    Se conserva tal cual, en lugar de pasar a una distancia euclidiana, porque
    cambiarla obligaria a reprocesar las 31 ciudades y ninguna cifra del analisis
    depende de la diferencia; queda declarada en la metodologia y en 2.2.
    """
    f_dem = os.path.join(cdir, "dem.tif")
    # ANCLAJE URBANO: desde el 2026-12-09 es la envolvente MapBiomas
    # (`mask_urbano_max_mb.tif`, build_mascaras_mapbiomas_fijas.py --fase urbano)
    # y no la de Dynamic World. Era la ultima puerta por la que DW entraba en la
    # serie publicada: el test de bosque ya era MapBiomas, pero la banda
    # altitudinal y el anillo de 500 m se median sobre la mancha de DW.
    f_urb = os.path.join(cdir, "mask_urbano_max_mb.tif")
    for fp in (f_dem, f_urb):
        if not os.path.isfile(fp):
            return None, f"falta {os.path.basename(fp)}"
    elev, pend = _bandas_dem(f_dem)
    with rasterio.open(f_dem) as s:
        prof = s.profile
    # La envolvente MapBiomas ya esta en la malla de 30 m; se remuestrea igual
    # por si su extension no coincide pixel a pixel con el DEM, como hacia con
    # la de 10 m de DW y como hace postproc._read_aligned en toda la cadena.
    with rasterio.open(f_urb) as s:
        urb = s.read(1, out_shape=elev.shape,
                     resampling=rasterio.enums.Resampling.nearest)
    urbm = (urb == 1)
    if not urbm.any():
        return None, "urbano_max vacio"

    ev = elev[urbm & np.isfinite(elev)]
    if not ev.size:
        return None, "sin elevacion bajo urbano_max"
    urb_elev = float(np.median(ev))

    lo = urb_elev - config.REF_BANDA_ELEV_M
    hi = urb_elev + config.REF_BANDA_ELEV_M
    banda = np.isfinite(elev) & (elev >= lo) & (elev <= hi)
    llano = np.isfinite(pend) & (pend < config.REF_SLOPE_MAX_DEG)

    # Mismo radio y misma estructura que postproc.apply_edge_exclusion, que es
    # lo que se aplico a la mascara congelada: conectividad 1 iterada, no disco.
    rad = int(round(config.URBAN_EDGE_BUFFER_M / config.SCALE_REF_M))
    est = ndimage.generate_binary_structure(2, 1)
    anillo = ndimage.binary_dilation(urbm, structure=est, iterations=rad)

    dom = banda & llano & (~anillo)
    diag = {"elev_mediana_urbano_m": round(urb_elev, 1),
            "banda_elev_m": [round(lo, 1), round(hi, 1)],
            "pendiente_max_deg": config.REF_SLOPE_MAX_DEG,
            "anillo_urbano_m": config.URBAN_EDGE_BUFFER_M,
            "anillo_px": rad,
            "n_px_banda": int(banda.sum()),
            "n_px_llano": int(llano.sum()),
            "n_px_dominio": int(dom.sum())}
    return (dom, prof, diag), None


def _escribe(fp, mask, prof):
    p = dict(prof)
    p.update(dtype="uint8", nodata=255, count=1, compress="deflate")
    with rasterio.open(fp, "w", **p) as d:
        d.write(np.where(mask, 1, 0).astype("uint8"), 1)
        d.set_band_description(1, "bosque_ref")


def una_ciudad(ciudad, force=False):
    cdir = config.city_output_dir(ciudad)
    fj = os.path.join(cdir, NOMBRE_JSON)
    if os.path.isfile(fj) and not force:
        print(f"[{ciudad}] ya calculado -> se omite (--force para rehacer)")
        return None

    r, err = dominio_geometrico(cdir)
    if err:
        print(f"[{ciudad}] SIN DOMINIO: {err}")
        return {"ciudad": ciudad, "error": err}
    dom, prof, diag = r
    _escribe(os.path.join(cdir, NOMBRE_DOMINIO), dom, prof)

    # Solape con la congelada, para trazabilidad del cambio de definicion.
    f_fijo = os.path.join(cdir, "mask_bosque_ref_fijo.tif")
    fijo = None
    if os.path.isfile(f_fijo):
        a, _, _ = _leer(f_fijo)
        if a.shape == dom.shape:
            fijo = (a == 1)

    anios, pobres = [], []
    for y in range(config.MAPBIOMAS_YEAR_START, config.MAPBIOMAS_YEAR_END + 1):
        flab = os.path.join(cdir, str(y), f"mb_label_{y}.tif")
        if not os.path.isfile(flab):
            continue
        lab, _, _ = _leer(flab)
        if lab.shape != dom.shape:
            print(f"[{ciudad}] {y}: mb_label {lab.shape} != dominio {dom.shape}"
                  " -> ano omitido")
            continue
        bos = np.isin(lab, CLASES_BOSQUE)
        ref = dom & bos
        _escribe(os.path.join(cdir, NOMBRE_ANUAL % y), ref, prof)
        n = int(ref.sum())
        fila = {"anio": y, "n_px": n,
                "frac_dominio": round(n / max(1, diag["n_px_dominio"]), 5)}
        if fijo is not None:
            inter = int((ref & fijo).sum())
            fila["frac_del_fijo_recuperada"] = round(
                inter / max(1, int(fijo.sum())), 5)
            fila["frac_nueva_fuera_del_fijo"] = round(
                (n - inter) / max(1, n), 5) if n else None
        if n < MIN_PX_REF:
            pobres.append(y)
        anios.append(fila)
        del lab, bos, ref

    res = {"ciudad": ciudad,
           "fuente": "mapbiomas_peru_c4",
           "clases_bosque": list(CLASES_BOSQUE),
           "periodo": [config.MAPBIOMAS_YEAR_START, config.MAPBIOMAS_YEAR_END],
           "limite_fuente": ("MapBiomas C4 termina en %d; 2026 queda sin "
                             "referencia anual" % config.MAPBIOMAS_YEAR_END),
           "dominio": diag,
           "n_px_fijo": (int(fijo.sum()) if fijo is not None else None),
           "MIN_PX_REF": MIN_PX_REF,
           "anios_por_debajo_del_minimo": pobres,
           "anios": anios}
    with open(fj, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)

    if anios:
        n0, n1 = anios[0], anios[-1]
        print("[%s] dominio %d px (%.0f-%.0f m, pend<%.0f)  bosque %.2f->%.2f"
              "  px %d->%d%s"
              % (ciudad, diag["n_px_dominio"], diag["banda_elev_m"][0],
                 diag["banda_elev_m"][1], config.REF_SLOPE_MAX_DEG,
                 n0["frac_dominio"], n1["frac_dominio"], n0["n_px"], n1["n_px"],
                 ("  OJO %d anos < %d px" % (len(pobres), MIN_PX_REF))
                 if pobres else ""))
    return res


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--ciudades", nargs="+")
    g.add_argument("--todas", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cs = sorted(config.ciudades_estudio()) if a.todas else a.ciudades

    ok, err = 0, []
    t0 = time.time()
    for c in cs:
        try:
            r = una_ciudad(c, force=a.force)
        except (OSError, ValueError, RuntimeError) as e:
            print(f"[{c}] FALLA {type(e).__name__}: {e}")
            err.append(c)
            continue
        if r is None or not r.get("error"):
            ok += 1
        else:
            err.append(c)
    print("\n%d ciudades OK, %d con problema%s  (%.1f min)"
          % (ok, len(err), (": " + ", ".join(err)) if err else "",
             (time.time() - t0) / 60))


if __name__ == "__main__":
    main()
