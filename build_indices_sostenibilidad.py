# -*- coding: utf-8 -*-
"""AREA VERDE POR HABITANTE y ODS 11.3.1, que necesitan poblacion (§6.5).

Los indices de §12.3 se calculan solo con satelite. Estos dos no: cruzan la serie
de cobertura con la de poblacion, y por eso estaban pendientes. Con
build_poblacion_serie.py ya hay serie quinquenal, asi que se cierran.

  AVH   Area verde por habitante (m2/hab). Superficie de bosque mas vegetacion no
        boscosa dentro del AOI, dividida entre la poblacion del AOI. Se compara
        con el minimo de referencia que suele citarse a la OMS, ~9 m2/hab.

        AVISO SOBRE ESTE INDICADOR EN CIUDADES AMAZONICAS. El numerador incluye
        el bosque del AOI, que no es area verde URBANA: no esta accesible, no
        esta acondicionado y en su mayor parte no es publico. El resultado es de
        cientos o miles de m2/hab y comparado con los 9 m2/hab de la OMS diria
        que estas ciudades sobran de verde, lo cual es falso en el sentido que
        el indicador pretende medir. Por eso se reporta TAMBIEN la version
        INTRAURBANA -solo el verde dentro de la huella impermeable, que es el
        comparable con el estandar- y es esa la que debe leerse. La version
        con todo el AOI se conserva para trazabilidad, no para interpretarla.

  LCRPGR  Land Consumption Rate to Population Growth Rate, indicador ODS 11.3.1.
        Razon entre la tasa de consumo de suelo y la tasa de crecimiento
        poblacional, ambas como tasas anuales compuestas sobre el MISMO periodo:

            TCS  = (imp_t1 / imp_t0)^(1/n) - 1
            TCP  = (pob_t1 / pob_t0)^(1/n) - 1
            LCRPGR = TCS / TCP

        Mayor que 1 significa que la ciudad consume suelo mas rapido de lo que
        crece su poblacion: se expande perdiendo densidad. Es la unica dimension
        que ningun otro indicador de este protocolo aporta, y conecta
        directamente con la SUHI, porque la superficie impermeable es su numerador.

        Se calcula sobre los intervalos entre epocas de poblacion y sobre el
        periodo completo. Si la poblacion decrece el cociente cambia de signo y
        deja de ser interpretable: en ese caso se marca y no se publica el ratio.

INCERTIDUMBRE DE LA POBLACION, que aqui no es un detalle. GHS-POP, WorldPop y GPW
difieren hasta un factor 2 sobre el mismo AOI. Todo lo que se divide por
poblacion se reporta POR FUENTE y nunca como cifra unica.

Salidas:
  <ciudad>/indices_sostenibilidad.csv    una fila por epoca y fuente
  <ciudad>/indices_sostenibilidad.json   periodo completo, avisos y definiciones
  indices_sostenibilidad_multiciudad.csv
  indices_sostenibilidad_FUENTES.json

Uso:
    python build_indices_sostenibilidad.py --todas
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
from build_cev import DILATA_PX, NDVI_VERDE
from procedencia import sello
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

OMS_M2_HAB = 9.0          # minimo citado habitualmente a la OMS


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def cobertura(city):
    """{anio: fila} de drivers_cobertura.csv."""
    fp = os.path.join(config.city_output_dir(city), "drivers_cobertura.csv")
    if not os.path.isfile(fp):
        return {}
    out = {}
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out[int(r["anio"])] = {k: _num(v) for k, v in r.items()
                                   if k not in ("ciudad", "anio")}
    return out


def poblacion(city):
    """{fuente: {epoca: pob}} de poblacion_serie.csv."""
    fp = os.path.join(config.city_output_dir(city), "poblacion_serie.csv")
    if not os.path.isfile(fp):
        return {}
    out = {}
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            p = _num(r.get("pob_total_aoi"))
            if p:
                out.setdefault(r["fuente_poblacion"], {})[int(r["epoca"])] = p
    return out


def verde_intraurbano_ha(city, year):
    """Hectareas de verde DENTRO de la huella urbana, que es el comparable."""
    root = config.city_output_dir(city)
    yd = os.path.join(root, str(year))
    fi = os.path.join(yd, f"indices_landsat_{year}.tif")
    if not os.path.isfile(fi):
        return None
    imp = None
    for pat in (f"mask_impermeable_mb_{year}.tif", f"mask_impermeable_{year}.tif"):
        fp = os.path.join(yd, pat)
        if os.path.isfile(fp):
            with rasterio.open(fp) as s:
                imp = np.ma.filled(s.read(1, masked=True), 0).astype(bool)
                res = abs(s.res[0])
            break
    if imp is None or imp.sum() < 50:
        return None
    with rasterio.open(fi) as s:
        idx = {d: i + 1 for i, d in enumerate(s.descriptions)}
        if "NDVI" not in idx or s.shape != imp.shape:
            return None
        ndvi = s.read(idx["NDVI"], masked=True).astype("float32")
    huella = ndimage.binary_dilation(imp, iterations=DILATA_PX)
    verde = (huella & ~imp
             & (np.ma.filled(ndvi, -9) >= NDVI_VERDE)
             & ~np.ma.getmaskarray(ndvi))
    return float(verde.sum()) * res * res / 1e4


def tasa(v0, v1, n):
    """Tasa anual compuesta, o None si no se puede calcular."""
    if not v0 or not v1 or v0 <= 0 or v1 <= 0 or n <= 0:
        return None
    return (v1 / v0) ** (1.0 / n) - 1.0


def analiza(city):
    cob = cobertura(city)
    pob = poblacion(city)
    if not cob or not pob:
        return None

    verdes = {}
    filas = []
    for fuente, serie in sorted(pob.items()):
        epocas = sorted(serie)
        for y in epocas:
            if y not in cob:
                continue
            c = cob[y]
            if y not in verdes:
                verdes[y] = verde_intraurbano_ha(city, y)
            vi = verdes[y]
            verde_aoi = (c.get("bosque_ha") or 0) + (c.get("veg_no_boscosa_ha") or 0)
            p = serie[y]
            filas.append({
                "ciudad": city, "epoca": y, "fuente_poblacion": fuente,
                "poblacion_aoi": round(p),
                "AVH_intraurbano_m2_hab": (round(vi * 1e4 / p, 1)
                                           if vi is not None else None),
                "AVH_aoi_m2_hab": round(verde_aoi * 1e4 / p, 1),
                # no hay veredicto de cumplimiento: ver aviso_OMS
                "veces_referencia_OMS": (round(vi * 1e4 / p / OMS_M2_HAB, 1)
                                         if vi is not None else None),
                "verde_intraurbano_ha": (round(vi, 1) if vi is not None else None),
                "verde_aoi_ha": round(verde_aoi, 1),
                "impermeable_ha": c.get("impermeable_ha"),
            })

    # --- ODS 11.3.1 por intervalo y para el periodo completo ------------------
    ods = {}
    for fuente, serie in sorted(pob.items()):
        eps = [y for y in sorted(serie) if y in cob and cob[y].get("impermeable_ha")]
        if len(eps) < 2:
            continue
        tramos = []
        for a, b in zip(eps[:-1], eps[1:]):
            n = b - a
            tcs = tasa(cob[a]["impermeable_ha"], cob[b]["impermeable_ha"], n)
            tcp = tasa(serie[a], serie[b], n)
            ratio, nota = None, None
            if tcs is None or tcp is None:
                nota = "sin datos"
            elif tcp <= 0:
                nota = ("poblacion estancada o decreciente: el cociente no es "
                        "interpretable")
            else:
                ratio = tcs / tcp
            tramos.append({"desde": a, "hasta": b,
                           "TCS_pct_anual": (round(tcs * 100, 3) if tcs else tcs),
                           "TCP_pct_anual": (round(tcp * 100, 3) if tcp else tcp),
                           "LCRPGR": (round(ratio, 3) if ratio else ratio),
                           "nota": nota})
        a, b = eps[0], eps[-1]
        n = b - a
        tcs = tasa(cob[a]["impermeable_ha"], cob[b]["impermeable_ha"], n)
        tcp = tasa(serie[a], serie[b], n)
        ods[fuente] = {
            "periodo": [a, b],
            "TCS_pct_anual": (round(tcs * 100, 3) if tcs else tcs),
            "TCP_pct_anual": (round(tcp * 100, 3) if tcp else tcp),
            "LCRPGR": (round(tcs / tcp, 3) if (tcs and tcp and tcp > 0) else None),
            "interpretacion": (
                "consume suelo más rápido de lo que crece su población: se "
                "expande perdiendo densidad"
                if (tcs and tcp and tcp > 0 and tcs / tcp > 1) else
                "la población crece al menos tan rápido como el suelo consumido"
                if (tcs and tcp and tcp > 0) else
                "no interpretable con esta fuente de población"),
            "tramos": tramos}

    doc = {"ciudad": city,
           "referencia_OMS_m2_hab": OMS_M2_HAB,
           "ods_11_3_1": ods,
           "aviso_AVH": (
               "el AVH del AOI incluye el bosque circundante, que no es area "
               "verde urbana accesible: da cientos o miles de m2/hab. Leer el "
               "AVH INTRAURBANO, que es la vegetacion dentro de la huella "
               "impermeable mas 300 m"),
           "aviso_OMS": (
               "NO es un veredicto de cumplimiento. El estandar de ~9 m2/hab se "
               "refiere a area verde publica ACCESIBLE, y aqui se mide "
               "vegetacion de cualquier tipo y titularidad: separar una de otra "
               "exige un inventario de espacio publico que no existe para estas "
               "15 ciudades, el mismo motivo por el que el ODS 11.7.1 queda "
               "fuera de alcance. La razon frente a los 9 m2/hab se da como "
               "orden de magnitud, no como conformidad"),
           "aviso_poblacion": (
               "GHS-POP, WorldPop y GPW difieren hasta un factor 2 sobre el mismo "
               "AOI; todo indicador per capita se reporta por fuente"),
           "epocas": filas}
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
            print("    faltan cobertura o poblacion -> omitido")
            continue
        filas, doc = r
        root = config.city_output_dir(c)
        with open(os.path.join(root, "indices_sostenibilidad.csv"), "w",
                  newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(filas[0]))
            w.writeheader(); w.writerows(filas)
        with open(os.path.join(root, "indices_sostenibilidad.json"), "w",
                  encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2)
        todas += filas
        g = doc["ods_11_3_1"].get("ghs_pop", {})
        ult = [f for f in filas if f["fuente_poblacion"] == "ghs_pop"]
        print(f"    ODS 11.3.1 (GHS-POP) = {g.get('LCRPGR')}  "
              f"[TCS {g.get('TCS_pct_anual')} %/año vs TCP "
              f"{g.get('TCP_pct_anual')} %/año] · AVH intraurbano "
              f"{ult[-1]['AVH_intraurbano_m2_hab'] if ult else '—'} m²/hab")

    if not todas:
        raise SystemExit("ninguna ciudad con datos")
    out = os.path.join(config.OUTPUT_DIR,
                       "indices_sostenibilidad_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(todas[0]))
        w.writeheader(); w.writerows(todas)

    doc = {"producto": "area verde por habitante y ODS 11.3.1 (§6.5)",
           "definiciones": {
               "AVH_intraurbano_m2_hab": ("verde dentro de la huella urbana "
                                          "dividido entre poblacion del AOI"),
               "AVH_aoi_m2_hab": ("todo el verde del AOI, bosque incluido: "
                                  "trazabilidad, NO interpretable como area "
                                  "verde urbana"),
               "LCRPGR": ("tasa de consumo de suelo dividida entre tasa de "
                          "crecimiento poblacional, ambas anuales compuestas "
                          "sobre el mismo periodo; >1 = expansion mas rapida "
                          "que la poblacion")},
           "insumos": ("drivers_cobertura.csv, poblacion_serie.csv, "
                       "indices_landsat y mascaras impermeables en disco"),
           "referencia_OMS_m2_hab": OMS_M2_HAB,
           "n_filas": len(todas)}
    doc.update(sello("build_indices_sostenibilidad.py", argv=sys.argv))
    with open(os.path.join(config.OUTPUT_DIR,
                           "indices_sostenibilidad_FUENTES.json"), "w",
              encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} filas -> {out}  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
