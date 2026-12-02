# -*- coding: utf-8 -*-
"""GEOMETRIA SOLAR del muestreo: lo que hay DETRAS del efecto del mes (§12.6).

§12.5 establecio que la composicion mensual del muestreo desplaza el valor anual,
y que el efecto se concentra en julio (enfria) y octubre (calienta). Este producto
pone el mecanismo fisico debajo de ese hallazgo.

QUE NO ES. No es la rotacion de la Tierra. Landsat es HELIOSINCRONICO: cruza
siempre a la misma hora solar local (~10:00), de modo que la rotacion esta fijada
por diseno y no puede explicar diferencias entre anos.

QUE SI ES. La geometria ORBITAL, que si cambia con la fecha:
  * la DECLINACION solar decide la altura del Sol sobre el horizonte en el
    instante del paso, y por tanto el coseno del angulo cenital;
  * la DISTANCIA Tierra-Sol varia un 3.4 % entre perihelio (principios de enero)
    y afelio (principios de julio), lo que mueve la irradiancia un ~6.9 %.

Ambas se calculan EXACTAMENTE a partir de la fecha de cada escena y la latitud
del AOI, con las series de Spencer (1971). La irradiancia en el tope de la
atmosfera en el momento del paso es

    I_TOA = 1367 * E0(doy) * cos(theta_z)
    cos(theta_z) = sin(lat) sin(dec) + cos(lat) cos(dec) cos(omega)

y se promedia sobre las escenas que componen el ano. A diferencia de todos los
demas drivers del protocolo, este NO se mide: se calcula, y no arrastra
incertidumbre de reanalisis ni de sensor.

POR QUE IMPORTA. En la latitud mediana de las 15 ciudades (-6.5) octubre recibe
un 19 % mas de irradiancia en el paso que julio; en Puerto Maldonado (-12.6) un
28 %, y en Iquitos (-3.8) un 15 %. Ese contraste es el mecanismo que explica el
signo del efecto mensual, y desmonta la intuicion "estacion seca = caliente": la
seca amazonica de junio a septiembre cae en el MINIMO anual de irradiancia.

Salidas:
  <ciudad>/geometria_solar.csv        un ano por fila
  geometria_solar_multiciudad.csv     las 15 juntas
  geometria_solar_FUENTES.json        formulas, latitudes, cita y procedencia

Uso:
    python build_geometria_solar.py --todas
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import functools
import json
import math
import os
import sys
import time

import numpy as np

import config
from procedencia import sello
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
TODAS = config.ciudades_estudio()
from suhi_gee.gee_common import gpkg_polygons_wgs84

print = functools.partial(print, flush=True)

GSC = 1367.0            # constante solar, W/m2
# Landsat es heliosincronico: la hora solar local del paso es practicamente
# constante a lo largo de toda la serie y de todas las ciudades.
HORA_SOLAR_PASO = 10.0


def geometria(doy, lat_deg, hora_solar=HORA_SOLAR_PASO):
    """Declinacion (grados), factor de distancia, cos(cenital) e irradiancia."""
    g = 2.0 * math.pi * (doy - 1) / 365.0
    # Spencer (1971), series de Fourier para declinacion y distancia
    dec = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g)
           - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
           - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    e0 = (1.000110 + 0.034221 * math.cos(g) + 0.001280 * math.sin(g)
          + 0.000719 * math.cos(2 * g) + 0.000077 * math.sin(2 * g))
    lat = math.radians(lat_deg)
    w = math.radians(15.0 * (hora_solar - 12.0))
    cosz = max(math.sin(lat) * math.sin(dec)
               + math.cos(lat) * math.cos(dec) * math.cos(w), 0.0)
    return math.degrees(dec), e0, cosz, GSC * e0 * cosz


def latitud(city):
    """Latitud del centro del AOI. El gpkg ya viene en WGS84 y pesa kilobytes."""
    p = os.path.join(config.INTERIM_DIR, city, "aoi_fijo.gpkg")
    if not os.path.isfile(p):
        return None
    ls = [q[1] for anillo in gpkg_polygons_wgs84(p, "aoi_fijo") for q in anillo]
    return (min(ls) + max(ls)) / 2.0 if ls else None


def escenas(city):
    """{anio: [fechas]} del inventario de escenas Landsat."""
    fp = os.path.join(config.city_output_dir(city), "inventario_escenas.csv")
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = (r.get("date") or "")[:10]
            if len(d) != 10:
                continue
            try:
                f = dt.date.fromisoformat(d)
            except ValueError:
                continue
            out.setdefault(f.year, []).append(f)
    return out


def analiza(city):
    lat = latitud(city)
    if lat is None:
        return None, None
    filas = []
    for y, ds in sorted(escenas(city).items()):
        if not ds:
            continue
        g = [geometria(d.timetuple().tm_yday, lat) for d in ds]
        filas.append({
            "ciudad": city, "anio": y, "lat_aoi": round(lat, 4),
            "n_escenas": len(ds),
            "declinacion_grados": round(float(np.mean([q[0] for q in g])), 3),
            "dist_tierra_sol_factor": round(float(np.mean([q[1] for q in g])), 5),
            "cos_cenital": round(float(np.mean([q[2] for q in g])), 4),
            "irrad_toa_Wm2": round(float(np.mean([q[3] for q in g])), 1),
            "irrad_toa_sd_Wm2": (round(float(np.std([q[3] for q in g], ddof=1)), 1)
                                 if len(g) > 1 else None),
        })
    return filas, lat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0 = time.time()
    todas, lats = [], {}
    for i, c in enumerate(ciudades, 1):
        filas, lat = analiza(c)
        if not filas:
            print(f"  [{c}] sin AOI o sin inventario -> omitido")
            continue
        lats[c] = round(lat, 4)
        root = config.city_output_dir(c)
        with open(os.path.join(root, "geometria_solar.csv"), "w", newline="",
                  encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(filas[0]))
            w.writeheader(); w.writerows(filas)
        todas += filas
        v = [f["irrad_toa_Wm2"] for f in filas]
        print(f"  [{i}/{len(ciudades)}] {c:18} lat {lat:+7.2f}  "
              f"irradiancia {min(v):.0f}–{max(v):.0f} W/m² en {len(filas)} años")

    if not todas:
        raise SystemExit("ninguna ciudad con datos")
    out = os.path.join(config.OUTPUT_DIR, "geometria_solar_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(todas[0]))
        w.writeheader(); w.writerows(todas)

    # contraste julio-octubre por latitud, que es la lectura fisica del producto
    contraste = {}
    for c, lat in lats.items():
        ij = geometria(dt.date(2001, 7, 15).timetuple().tm_yday, lat)[3]
        io_ = geometria(dt.date(2001, 10, 15).timetuple().tm_yday, lat)[3]
        contraste[c] = {"lat": lat, "julio_Wm2": round(ij, 1),
                        "octubre_Wm2": round(io_, 1),
                        "octubre_sobre_julio_pct": round(100 * (io_ - ij) / ij, 1)}

    doc = {"producto": "geometria solar del muestreo (§12.6)",
           "formulas": {
               "declinacion_y_distancia": ("series de Fourier de Spencer, J.W. "
                                           "(1971), Search 2(5), 172"),
               "irradiancia_toa": "I = 1367 * E0(doy) * cos(theta_z)",
               "cos_cenital": ("sin(lat)sin(dec) + cos(lat)cos(dec)cos(omega), "
                               "con omega el angulo horario")},
           "hora_solar_del_paso": HORA_SOLAR_PASO,
           "por_que_hora_fija": (
               "Landsat es heliosincronico y cruza siempre a la misma hora solar "
               "local: la rotacion de la Tierra esta fijada por diseno y no "
               "explica diferencias entre anos. Lo que varia es la geometria "
               "ORBITAL, declinacion y distancia al Sol"),
           "no_es_medido": ("se CALCULA a partir de la fecha de cada escena y la "
                            "latitud del AOI: no arrastra incertidumbre de "
                            "reanalisis ni de sensor, a diferencia del resto de "
                            "drivers atmosfericos del protocolo"),
           "contraste_julio_octubre": contraste,
           "latitudes_aoi": lats,
           "n_ciudad_anio": len(todas)}
    doc.update(sello("build_geometria_solar.py", argv=sys.argv))
    with open(os.path.join(config.OUTPUT_DIR, "geometria_solar_FUENTES.json"),
              "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} ciudad-año -> {out}  ({time.time()-t0:.0f} s)")


if __name__ == "__main__":
    main()
