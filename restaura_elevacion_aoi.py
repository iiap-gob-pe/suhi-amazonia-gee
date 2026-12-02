# -*- coding: utf-8 -*-
"""Restaura `elevacion_aoi_mediana_m` en los `reporte_calidad.json` que la
perdieron.

Que paso
--------
`report.write_reports` escribia `elevacion_aoi_mediana_m: null` siempre que el
llamador no le pasaba `elev_m`. `reflag_fisico.py` llega siempre con None -su
criterio es relativo y justamente por eso no necesita Earth Engine-, asi que el
reflag del 2026-11-19 dejo las 34 ciudades sin elevacion. Ya esta corregida la
causa (`report._elev_previa`); esto repara el dato.

Por que importa
---------------
`config.city_elev_m` lee ese campo, y de el dependen:
  - `night_lst_floor`: sin elevacion cae a 18.0 C para todas las ciudades,
    cuando a 2 444 m deberia ser 3.1 C. Un piso 15 C demasiado alto enmascara
    como nube pixeles nocturnos VALIDOS.
  - `night_scene_med_range` y `elev_for_night_thresholds`.
  - `resumen_daynight_multiciudad.csv`, que salia con elev_m = 0.

Como se mide
------------
Con la MISMA funcion que uso el pipeline (`dynamicworld.city_ref_elev` sobre el
AOI fijo), para que el valor restaurado sea identico al que habia, no una
aproximacion distinta. Un getInfo por ciudad.

Uso:
    python restaura_elevacion_aoi.py --todas
    python restaura_elevacion_aoi.py --todas --dry-run
"""

from __future__ import annotations

import argparse
import io
import json
import os
import time

import config

LOG = os.path.join(os.path.expanduser("~"), "restaura_elevacion.log")


def apunta(msg):
    linea = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(linea, flush=True)
    try:
        with io.open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except OSError:
        pass


def elev_actual(d):
    return (d.get("criterio_plausibilidad_fisica") or {}).get(
        "elevacion_aoi_mediana_m")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--dry-run", action="store_true",
                    help="mide y compara, pero no escribe")
    o = ap.parse_args()
    if not o.ciudad and not o.todas:
        ap.error("hace falta --ciudad o --todas")

    raiz = config.OUTPUT_DIR
    ciudades = o.ciudad or sorted(
        c for c in os.listdir(raiz)
        if not c.startswith(("_", "."))
        and os.path.exists(os.path.join(raiz, c, "reporte_calidad.json")))

    # Solo las que de verdad lo han perdido: no se reescribe lo que esta bien.
    pend = []
    for c in ciudades:
        fp = os.path.join(raiz, c, "reporte_calidad.json")
        d = json.load(io.open(fp, encoding="utf-8"))
        if elev_actual(d) is None:
            pend.append(c)
    apunta("%d ciudades con reporte, %d sin elevacion" % (len(ciudades), len(pend)))
    if not pend:
        apunta("nada que restaurar")
        return

    from suhi_gee import gee_common as gc
    from suhi_gee import dynamicworld as DW
    gc.init_ee()

    hechas, fallos = 0, []
    for i, c in enumerate(pend, 1):
        fp = os.path.join(raiz, c, "reporte_calidad.json")
        try:
            aoi = gc.load_aoi(c)
            ev = DW.city_ref_elev(aoi)
        except Exception as e:                      # noqa: BLE001
            fallos.append((c, str(e)[:90]))
            apunta("[%2d/%d] %-18s FALLO: %s" % (i, len(pend), c, str(e)[:90]))
            continue
        if ev is None:
            fallos.append((c, "city_ref_elev devolvio None"))
            apunta("[%2d/%d] %-18s sin elevacion medible" % (i, len(pend), c))
            continue

        piso = config.night_lst_floor(ev)
        apunta("[%2d/%d] %-18s %7.1f m  (piso LST nocturna %.1f C, antes 18.0)"
               % (i, len(pend), c, ev, piso))
        if o.dry_run:
            continue

        # Se escribe SOLO ese campo; el resto del JSON se deja intacto.
        d = json.load(io.open(fp, encoding="utf-8"))
        d.setdefault("criterio_plausibilidad_fisica", {})
        d["criterio_plausibilidad_fisica"]["elevacion_aoi_mediana_m"] = round(ev, 1)
        tmp = fp + ".tmp"
        with io.open(tmp, "w", encoding="utf-8", newline="") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        os.replace(tmp, fp)         # atomico: el NAS se cae y no debe dejar medio JSON
        hechas += 1

    apunta("restauradas %d de %d%s" % (hechas, len(pend),
                                       " (dry-run)" if o.dry_run else ""))
    for c, e in fallos:
        apunta("   FALLO %-18s %s" % (c, e))


if __name__ == "__main__":
    main()
