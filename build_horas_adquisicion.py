# -*- coding: utf-8 -*-
"""HORA, DIA Y MES de cada adquisicion, para los CINCO sensores (§7.8).

§7.7 registra que dias componen el compuesto anual de Landsat. Aqui se extiende
a los cinco sensores y se anade la HORA, porque en un analisis termico la hora del
paso no es un metadato: es la variable que decide en que punto de la curva diurna
se mide la superficie. Dos observaciones del mismo dia a las 10:00 y a las 13:00
no son comparables, y la deriva orbital de MODIS (§10.1) demostro que ese sesgo
puede aparecer sin que nadie lo note.

TODAS las horas se dan en la ZONA HORARIA DE PERU (UTC-5), no en hora solar.
La distincion importa y obliga a tratar los sensores por separado:

  Landsat, ASTER, ECOSTRESS  el inventario guarda el instante UTC del paso, asi
                             que la hora civil es exacta: UTC - 5 h.
  MODIS y VIIRS              los productos entregan `Day/Night_view_time` y
                             `View_Time` en HORA SOLAR LOCAL, que no es la hora
                             civil: difieren por la separacion entre el meridiano
                             del lugar y el de la zona horaria. Se convierte con
                                 civil = solar - lon/15 - 5
                             usando la longitud del centroide del AOI. Para
                             Iquitos (lon -73.25) la correccion es de -7 min; para
                             una ciudad al oeste del meridiano -75 es positiva.
                             Sin esta correccion, comparar la hora de MODIS con la
                             de Landsat mezcla dos definiciones de "hora local".

Salidas:
  adquisiciones_multisensor.csv        una fila POR ADQUISICION (auditable)
  <ciudad>/horas_adquisicion_anual.csv resumen por ano x sensor x fase
  horas_adquisicion_multiciudad.csv    las 15 juntas
  horas_adquisicion_FUENTES.json       con la conversion y el sello de procedencia

Uso:
    python build_horas_adquisicion.py --todas
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import sys
import time
from collections import Counter

import numpy as np
import rasterio
from rasterio.warp import transform as warp_transform

import config
from procedencia import sello
# Universo del ESTUDIO, no la lista de procesamiento: las tres no
# amazonicas quedan fuera de todo analisis e informe (config, 2026-11-30).
TODAS = config.ciudades_estudio()

print = functools.partial(print, flush=True)

MESES = ["ene", "feb", "mar", "abr", "may", "jun",
         "jul", "ago", "sep", "oct", "nov", "dic"]
TZ_PERU_H = -5
# Por encima de este numero de observaciones al ano la lista explicita deja de ser
# legible en una celda: MODIS y VIIRS tienen cientos por ano y fase. Su detalle
# completo esta en adquisiciones_multisensor.csv.
MAX_LISTA = 60
# Sensores cuya hora viene de un instante UTC (conversion exacta a hora civil)
SENSOR_UTC = {"Landsat", "ASTER", "ECOSTRESS"}
# Sensores cuya hora viene como hora SOLAR local y hay que corregir por longitud
SENSOR_SOLAR = {"MODIS", "VIIRS"}

CAMPOS = ["ciudad", "anio", "sensor", "fase", "n_obs", "hora_min", "hora_max",
          "hora_mediana", "rango_horas", "base_horaria", "meses", "n_por_mes",
          "lista_hora_dia_mes"]


def longitud_aoi(city):
    """Longitud del centroide del AOI, para pasar de hora solar a hora civil."""
    root = config.city_output_dir(city)
    for anio in range(config.YEAR_END, 1984, -1):
        fp = os.path.join(root, str(anio), f"LST_landsat_{anio}.tif")
        if not os.path.isfile(fp):
            continue
        with rasterio.open(fp) as s:
            x = (s.bounds.left + s.bounds.right) / 2
            y = (s.bounds.bottom + s.bounds.top) / 2
            lon, _lat = warp_transform(s.crs, "EPSG:4326", [x], [y])
        return float(lon[0])
    return None


def _hhmm(h):
    """Hora decimal -> 'HH:MM' en 24 h."""
    h = h % 24
    hh = int(h)
    mm = int(round((h - hh) * 60))
    if mm == 60:
        hh, mm = (hh + 1) % 24, 0
    return f"{hh:02d}:{mm:02d}"


def _utc_a_civil(hhmmss):
    """'HH:MM:SS' o 'HH:MM...' en UTC -> hora decimal civil de Peru."""
    t = (hhmmss or "").strip()
    if len(t) < 5 or not (t[:2].isdigit() and t[3:5].isdigit()):
        return None
    return (int(t[:2]) + int(t[3:5]) / 60.0 + TZ_PERU_H) % 24


def carga_precisa(city):
    """Adquisiciones con precision de MINUTO, leidas de la fuente de cada sensor.

    El inventario multisensor normaliza `hora_local` a hora ENTERA, asi que
    tomarla de ahi para Landsat, ASTER y ECOSTRESS daria un rango horario de 0.0 h
    que es un artefacto de redondeo y no un paso realmente constante. Aqui se
    vuelve a la fuente de cada sensor, que si guarda los minutos.
    """
    root = config.city_output_dir(city)
    out = []

    # Landsat: instante UTC completo en el inventario de escenas
    fp = os.path.join(root, "inventario_escenas.csv")
    if os.path.isfile(fp):
        with open(fp, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                d, h = (r.get("date") or "")[:10], _utc_a_civil(r.get("time_utc"))
                if len(d) == 10 and h is not None:
                    out.append({"sensor": "Landsat",
                                "plataforma": r.get("sensor", ""), "fase": "dia",
                                "fecha": d, "hora": h, "base": "UTC-5 (exacta)"})

    # ASTER y ECOSTRESS: hora_utc en sus inventarios diurno y nocturno
    for sensor, plat in (("ASTER", "Terra"), ("ECOSTRESS", "ISS")):
        for fase, suf in (("dia", "day"), ("noche", "night")):
            fp = os.path.join(root, "lst_fina", f"{sensor}_{suf}_inventory.csv")
            if not os.path.isfile(fp):
                continue
            with open(fp, encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    d = (r.get("fecha") or "")[:10]
                    if len(d) != 10:
                        continue
                    h = _utc_a_civil(r.get("hora_utc"))
                    if h is None:
                        # el inventario nocturno antiguo de ECOSTRESS no guarda
                        # hora_utc; se cae a la hora entera, y se declara
                        hl = r.get("hora_local")
                        if hl in (None, ""):
                            continue
                        try:
                            h = float(hl) % 24
                        except ValueError:
                            continue
                        base = "UTC-5 (hora entera: la fuente no guarda minutos)"
                    else:
                        base = "UTC-5 (exacta)"
                    out.append({"sensor": sensor, "plataforma": plat, "fase": fase,
                                "fecha": d, "hora": h, "base": base})
    return out


def carga(city, lon):
    """Adquisiciones del AOI con la hora ya en zona horaria de Peru."""
    fp = os.path.join(config.OUTPUT_DIR, "inventario_multisensor_multiciudad.csv")
    out = []
    if not os.path.isfile(fp):
        return out
    # solar -> civil:  civil = solar - lon/15 - 5
    corr = (-lon / 15.0 + TZ_PERU_H) if lon is not None else None
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("ciudad") != city:
                continue
            f = (r.get("fecha") or "").strip()
            h = r.get("hora_local")
            if len(f) < 10 or h in (None, ""):
                continue
            try:
                hora, anio = float(h), int(f[:4])
                mes, dia = int(f[5:7]), int(f[8:10])
            except ValueError:
                continue
            sensor = r.get("sensor", "")
            # Solo MODIS y VIIRS salen de aqui: son los unicos cuya hora en el
            # inventario multisensor conserva resolucion sub-horaria. Los otros
            # tres se leen de su fuente con minutos (carga_precisa).
            if sensor not in SENSOR_SOLAR or corr is None:
                continue
            hora = (hora + corr) % 24
            out.append({"sensor": sensor, "plataforma": r.get("plataforma", ""),
                        "fase": r.get("fase", ""), "anio": anio, "mes": mes,
                        "dia": dia, "hora": hora,
                        "base": "solar->civil (corregida por longitud)",
                        "fecha": f[:10]})
    return out


def procesa(city):
    lon = longitud_aoi(city)
    obs = carga_precisa(city) + carga(city, lon)
    for o in obs:
        if "anio" not in o:
            o["anio"], o["mes"], o["dia"] = (int(o["fecha"][:4]),
                                             int(o["fecha"][5:7]),
                                             int(o["fecha"][8:10]))
    if not obs:
        print(f"  [{city}] sin adquisiciones -> omitido")
        return [], []

    grupos = {}
    for o in obs:
        grupos.setdefault((o["anio"], o["sensor"], o["fase"]), []).append(o)

    filas = []
    for (anio, sensor, fase), g in sorted(grupos.items()):
        h = np.array([x["hora"] for x in g], dtype=float)
        # Las fases nocturnas cruzan la medianoche: para el rango y la mediana se
        # trabaja en un eje continuo centrado en la noche, o el minimo saldria 0 h
        # y el maximo 23 h para un sensor que pasa siempre a la misma hora.
        if fase == "noche":
            h_c = np.where(h > 12, h - 24, h)
            hmin, hmax, hmed = h_c.min() % 24, h_c.max() % 24, np.median(h_c) % 24
            rango = float(h_c.max() - h_c.min())
        else:
            hmin, hmax, hmed = h.min(), h.max(), float(np.median(h))
            rango = float(h.max() - h.min())
        meses = [x["mes"] for x in g]
        cm = Counter(meses)
        lista = ""
        if len(g) <= MAX_LISTA:
            lista = ";".join(
                f"{_hhmm(x['hora'])},{x['dia']:02d},{x['mes']:02d}"
                for x in sorted(g, key=lambda z: (z["mes"], z["dia"])))
        else:
            lista = f"(omitida: {len(g)} obs > {MAX_LISTA}; ver adquisiciones_multisensor.csv)"
        filas.append({
            "ciudad": city, "anio": anio, "sensor": sensor, "fase": fase,
            "n_obs": len(g), "hora_min": _hhmm(hmin), "hora_max": _hhmm(hmax),
            "hora_mediana": _hhmm(hmed), "rango_horas": round(rango, 2),
            "base_horaria": g[0]["base"],
            "meses": ";".join(MESES[m - 1] for m in sorted(set(meses))),
            "n_por_mes": ";".join(f"{MESES[m - 1]}:{cm[m]}" for m in sorted(cm)),
            "lista_hora_dia_mes": lista,
        })

    root = config.city_output_dir(city)
    with open(os.path.join(root, "horas_adquisicion_anual.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        w.writeheader(); w.writerows(filas)

    largo = [{"ciudad": city, "sensor": o["sensor"], "plataforma": o["plataforma"],
              "fase": o["fase"], "fecha": o["fecha"], "anio": o["anio"],
              "mes": o["mes"], "dia": o["dia"],
              "hora_local_peru": _hhmm(o["hora"]),
              "hora_decimal": round(o["hora"], 3), "base_horaria": o["base"]}
             for o in obs]

    res = Counter((f["sensor"], f["fase"]) for f in filas)
    print(f"  [{city}] lon {lon:.2f}° · {len(obs)} adquisiciones · "
          + ", ".join(f"{s}/{f}:{n}a" for (s, f), n in sorted(res.items())))
    return filas, largo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0, todas, largo = time.time(), [], []
    for i, c in enumerate(ciudades, 1):
        print(f"[{i}/{len(ciudades)}] {c}")
        f, l = procesa(c)
        todas += f
        largo += l

    if not todas:
        raise SystemExit("sin resultados")
    out = os.path.join(config.OUTPUT_DIR, "horas_adquisicion_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        w.writeheader(); w.writerows(todas)
    out_l = os.path.join(config.OUTPUT_DIR, "adquisiciones_multisensor.csv")
    with open(out_l, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(largo[0]))
        w.writeheader(); w.writerows(largo)

    doc = {
        "producto": "hora, dia y mes de cada adquisicion, 5 sensores (§7.8)",
        "zona_horaria": "Peru, UTC-5 (sin horario de verano)",
        "conversion": {
            "Landsat/ASTER/ECOSTRESS": ("el inventario guarda el instante UTC; "
                                        "hora civil = UTC - 5 h (exacta)"),
            "MODIS/VIIRS": ("los productos entregan la hora SOLAR local "
                            "(Day/Night_view_time, View_Time); se convierte con "
                            "civil = solar - lon/15 - 5, usando la longitud del "
                            "centroide del AOI. Sin esta correccion se mezclarian "
                            "dos definiciones distintas de 'hora local'"),
        },
        "nota_fase_noche": ("para el rango y la mediana nocturnos las horas se "
                            "llevan a un eje continuo centrado en la medianoche; "
                            "si no, un sensor que pasa siempre a la misma hora "
                            "daria minimo 0 h y maximo 23 h"),
        "umbral_lista": MAX_LISTA,
        "campos": CAMPOS,
        "n_filas_resumen": len(todas), "n_adquisiciones": len(largo),
    }
    doc.update(sello("build_horas_adquisicion.py", argv=sys.argv,
                     insumos=[os.path.join(config.OUTPUT_DIR,
                                           "inventario_multisensor_multiciudad.csv")]))
    with open(os.path.join(config.OUTPUT_DIR, "horas_adquisicion_FUENTES.json"),
              "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} filas de resumen y {len(largo)} adquisiciones -> "
          f"{out}  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
