# -*- coding: utf-8 -*-
"""INVENTARIO DIURNO de ECOSTRESS y ASTER (los dos sensores que no estan en GEE).

Hasta ahora el proyecto solo tenia granulos NOCTURNOS de estos dos sensores
(22h-04h local) y, por tanto, solo inventario nocturno. Este script cierra ese
hueco: cataloga las adquisiciones DIURNAS ya descargadas en
`<ciudad>/ecostress_dia` y `<ciudad>/aster_dia` con **el mismo esquema** que los
inventarios nocturnos (`ECOSTRESS_night_inventory.csv`,
`ASTER_night_inventory.csv`), de modo que `build_inventario_multisensor.py` los
integra sin cambiar de formato.

Es un INVENTARIO, no un producto: cuenta y caracteriza adquisiciones (cuantas hay,
cuando, cuanto AOI despejado, con que mediana y que SUHI daria), y no compone
ningun raster. Los criterios de estado replican los del producto nocturno, con los
umbrales DIURNOS que ya define config (`scene_lst_med_min` / `SCENE_LST_MED_MAX_C`,
seccion 7.1bis de la metodologia), ajustados por altitud de la ciudad.

Salidas por ciudad, en `<ciudad>/lst_fina/`:
  ECOSTRESS_day_inventory.csv   una fila por adquisicion diurna (mismo esquema)
  ASTER_day_inventory.csv       idem

Salida global, en la raiz de datos:
  inventario_diurno_lpdaac_FUENTES.json   productos, bandas, criterios y citas

Con `--descargar` baja antes los granulos que falten (LP DAAC / earthaccess):
  run_ecostress_lpdaac.py --day   ->  <ciudad>/ecostress_dia
  run_aster_lpdaac.py --day       ->  <ciudad>/aster_dia

Uso:
    python build_inventario_diurno_lpdaac.py --todas --descargar
    python build_inventario_diurno_lpdaac.py --ciudades iquitos      # solo catalogar
"""

from __future__ import annotations

import argparse
import csv
import functools
import glob
import json
import os
import re
import subprocess
import sys
import time
import warnings

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

import config
from run_todas_ciudades import TODAS
from run_ecostress_validar import _target_grid, _local_hour
from run_ecostress_producto_noche import _mask_to_grid

print = functools.partial(print, flush=True)

UTC_OFFSET = -5
DIA_HORAS = (6, 18)          # ventana de hora local que se considera diurna
MIN_PX_CLAROS = 5000         # mismo minimo que el inventario nocturno
# Superset de las columnas de los dos inventarios nocturnos (ASTER trae ademas
# hora_utc, urb_px y bos_px), para que la fase dia no pierda informacion respecto
# de la noche y build_inventario_multisensor.py lea ambos con el mismo lector.
COLS = ["fecha", "hora_utc", "hora_local", "n_tiles", "px_claros",
        "frac_clara_aoi", "mediana_C", "cob_urbana", "urb_px", "bos_px",
        "suhi_C", "estado", "motivo"]

# --- ECOSTRESS: ECOv002_L2T_LSTE, 70 m, banda _LST.tif en KELVIN + _cloud.tif ---
ECO_K_MIN, ECO_K_MAX = 275.0, 345.0     # dia: 2 - 72 C, deja fuera topes de nube
# --- ASTER: AST_08 v004, 90 m, banda _SKT.tif en DN x 0.1 K ---
ASTER_C_MIN, ASTER_C_MAX = 5.0, 70.0


def _en_dia(h):
    return h is not None and DIA_HORAS[0] <= h < DIA_HORAS[1]


def _aster_acq(fname):
    """(YYYYMMDD, hh:mm:ss UTC, hora_local) de AST_08_004MMDDYYYYHHMMSS_..._SKT.tif."""
    m = re.search(r"AST_08_\d{3}(\d{2})(\d{2})(\d{4})(\d{2})(\d{2})(\d{2})_", fname)
    if not m:
        return None, None, None
    mm, dd, yyyy, HH, MM, SS = m.groups()
    return (f"{yyyy}{mm}{dd}", f"{HH}:{MM}:{SS}", (int(HH) + UTC_OFFSET) % 24)


def _eco_acq(fname):
    """(YYYYMMDD, hh:mm:ss UTC) de ..._YYYYMMDDTHHMMSS_..._LST.tif."""
    m = re.search(r"_(\d{8})T(\d{2})(\d{2})(\d{2})_", fname)
    if not m:
        return None, None
    return m.group(1), f"{m.group(2)}:{m.group(3)}:{m.group(4)}"


def _a_grilla(a, st, sc, crs, tr, w, h):
    dst = np.full((h, w), np.nan, "float32")
    reproject(a, dst, src_transform=st, src_crs=sc, dst_transform=tr, dst_crs=crs,
              resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
    return dst


def _lee_ecostress(fp, crs, tr, w, h):
    """LST diurna en C sobre la grilla del AOI, con la mascara de nube del producto."""
    with rasterio.open(fp) as d:
        lst = d.read(1).astype("float32")
        st, sc = d.transform, d.crs
    m = np.isfinite(lst) & (lst > ECO_K_MIN) & (lst < ECO_K_MAX)
    cf = fp.replace("_LST.tif", "_cloud.tif")
    if os.path.exists(cf):
        with rasterio.open(cf) as d:
            m &= (d.read(1) != 1)
    if m.sum() < 500:
        return None
    return _a_grilla(np.where(m, lst - 273.15, np.nan).astype("float32"),
                     st, sc, crs, tr, w, h)


def _lee_aster(fp, crs, tr, w, h):
    """SKT diurna (DN x 0.1 K) en C sobre la grilla del AOI."""
    with rasterio.open(fp) as d:
        raw = d.read(1).astype("float32")
        nod = d.nodata
        st, sc = d.transform, d.crs
    val = np.isfinite(raw)
    if nod is not None:
        val &= (raw != nod)
    if not val.any():
        return None
    med = float(np.nanmedian(raw[val]))
    k = raw * 0.1 if med > 1000 else raw
    c = k - 273.15
    m = val & np.isfinite(c) & (c > ASTER_C_MIN) & (c < ASTER_C_MAX)
    if m.sum() < 500:
        return None
    return _a_grilla(np.where(m, c, np.nan).astype("float32"), st, sc, crs, tr, w, h)


def inventario(city, sensor, granulos, lector, res_m, med_range, min_urban_cov):
    """Una fila por adquisicion, con el esquema del inventario nocturno."""
    cdir = config.city_output_dir(city)
    outdir = os.path.join(cdir, "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    ref = os.path.join(cdir, config.MASK_URBANO_MAX)
    if not os.path.exists(ref):
        print(f"  [{city}] falta {config.MASK_URBANO_MAX} -> {sensor} omitido")
        return []
    crs, tr, w, h = _target_grid(ref, res_m)
    um = _mask_to_grid(ref, crs, tr, w, h)
    br_fp = os.path.join(cdir, config.MASK_BOSQUE_REF_FIJO)
    br = _mask_to_grid(br_fp, crs, tr, w, h) if os.path.exists(br_fp) else None

    por_fecha, horas, utc = {}, {}, {}
    for fp, fecha, hora, h_utc in granulos:
        g = lector(fp, crs, tr, w, h)
        if g is None:
            continue
        por_fecha.setdefault(fecha, []).append(g)
        horas.setdefault(fecha, hora)
        utc.setdefault(fecha, h_utc)

    npix = w * h
    filas = []
    for fecha, gs in sorted(por_fecha.items()):
        with warnings.catch_warnings():               # columnas todo-NaN -> NaN
            warnings.simplefilter("ignore", RuntimeWarning)
            g = np.nanmean(np.stack(gs), axis=0)
        claros = int(np.isfinite(g).sum())
        rec = {"fecha": f"{fecha[0:4]}-{fecha[4:6]}-{fecha[6:8]}",
               "hora_utc": utc.get(fecha), "hora_local": horas.get(fecha),
               "n_tiles": len(gs), "px_claros": claros,
               "frac_clara_aoi": round(claros / npix, 3),
               "mediana_C": None, "cob_urbana": None, "urb_px": None,
               "bos_px": None, "suhi_C": None}
        if claros < MIN_PX_CLAROS:
            rec.update(estado="excluida", motivo="cobertura_clara_baja")
            filas.append(rec)
            continue
        smed = float(np.nanmedian(g))
        rec["mediana_C"] = round(smed, 2)
        cov = float((um & np.isfinite(g)).sum() / max(um.sum(), 1))
        rec["cob_urbana"] = round(cov, 2)
        if br is not None:
            u = g[um & np.isfinite(g)]
            b = g[br & np.isfinite(g)]
            rec["urb_px"], rec["bos_px"] = int(u.size), int(b.size)
            if u.size > 30 and b.size > 100:
                rec["suhi_C"] = round(float(np.median(u) - np.median(b)), 2)
        if not (med_range[0] <= smed <= med_range[1]):
            rec.update(estado="excluida", motivo="mediana_anomala_nube/haze")
        elif cov < min_urban_cov:
            rec.update(estado="parcial", motivo="cobertura_urbana_insuficiente")
        else:
            rec.update(estado="usada", motivo="ok")
        filas.append(rec)

    fp_out = os.path.join(outdir, f"{sensor}_day_inventory.csv")
    with open(fp_out, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(filas)
    usadas = sum(1 for r in filas if r["estado"] == "usada")
    print(f"  [{city}] {sensor:9s} {len(filas):4d} adquisiciones diurnas "
          f"({usadas} usadas) -> {os.path.basename(fp_out)}")
    return filas


def descarga(city, y0, y1):
    py = sys.executable
    for script, etq in ((["run_ecostress_lpdaac.py", "--city", city, "--day",
                          "--start", f"{y0}-01-01", "--end", f"{y1}-12-31"], "ECOSTRESS"),
                        (["run_aster_lpdaac.py", "--city", city, "--day",
                          "--start", f"{y0}-01-01", "--end", f"{y1}-12-31"], "ASTER")):
        t0 = time.time()
        r = subprocess.run([py] + script, capture_output=True, text=True)
        cola = (r.stdout or "").strip().splitlines()[-1:] or [(r.stderr or "").strip()[-200:]]
        print(f"  [{city}] descarga {etq:9s} rc={r.returncode} "
              f"({(time.time()-t0)/60:.1f} min) {cola[0][:110]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--descargar", action="store_true",
                    help="baja antes los granulos diurnos que falten (LP DAAC)")
    ap.add_argument("--y0", type=int, default=2000)
    ap.add_argument("--y1", type=int, default=config.YEAR_END)
    ap.add_argument("--min-urban-cov", type=float, default=0.60)
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0 = time.time()
    total = {"ECOSTRESS": [], "ASTER": []}
    for i, city in enumerate(ciudades, 1):
        print(f"[{i}/{len(ciudades)}] {city}")
        if args.descargar:
            descarga(city, args.y0, args.y1)
        cdir = config.city_output_dir(city)
        elev = config.city_elev_m(city)
        med_range = (config.scene_lst_med_min(elev), config.SCENE_LST_MED_MAX_C)

        eco = []
        for fp in sorted(glob.glob(os.path.join(cdir, "ecostress_dia", "*_LST.tif"))):
            hora = _local_hour(fp)
            fecha, h_utc = _eco_acq(os.path.basename(fp))
            if fecha and _en_dia(hora):
                eco.append((fp, fecha, hora, h_utc))
        ast = []
        for fp in sorted(glob.glob(os.path.join(cdir, "aster_dia", "*_SKT.tif"))):
            fecha, h_utc, hora = _aster_acq(os.path.basename(fp))
            if fecha and _en_dia(hora):
                ast.append((fp, fecha, hora, h_utc))

        if eco:
            total["ECOSTRESS"] += inventario(city, "ECOSTRESS", eco, _lee_ecostress,
                                             70.0, med_range, args.min_urban_cov)
        else:
            print(f"  [{city}] sin granulos diurnos ECOSTRESS en ecostress_dia/")
        if ast:
            total["ASTER"] += inventario(city, "ASTER", ast, _lee_aster,
                                         90.0, med_range, args.min_urban_cov)
        else:
            print(f"  [{city}] sin granulos diurnos ASTER en aster_dia/")

    doc = {
        "generado": time.strftime("%Y-%m-%d %H:%M"),
        "script": "build_inventario_diurno_lpdaac.py",
        "motivo": ("el proyecto solo tenia granulos nocturnos de ECOSTRESS y ASTER "
                   "(22h-04h local) y sus inventarios eran solo de noche; esto "
                   "cataloga la fase DIURNA con el mismo esquema"),
        "ventana_hora_local_dia": list(DIA_HORAS),
        "productos": {
            "ECOSTRESS": {
                "producto": "ECOv002_L2T_LSTE (ECOSTRESS Tiled Land Surface Temperature)",
                "proveedor": "NASA LP DAAC (via earthaccess / NASA Earthdata)",
                "resolucion_m": 70, "banda": "_LST.tif (Kelvin) + _cloud.tif",
                "plataforma": "ISS", "cobertura_temporal": "2018 en adelante",
                "cita": ("Hook, S. & Hulley, G. (2019). ECOSTRESS Land Surface "
                         "Temperature and Emissivity Daily L2 Global 70 m V002. "
                         "NASA LP DAAC. doi:10.5067/ECOSTRESS/ECO_L2T_LSTE.002"),
            },
            "ASTER": {
                "producto": "AST_08 Surface Kinetic Temperature v004",
                "proveedor": "NASA LP DAAC (via earthaccess / NASA Earthdata)",
                "resolucion_m": 90, "banda": "_SKT.tif (DN x 0.1 K)",
                "plataforma": "Terra", "cobertura_temporal": "2000 en adelante",
                "cita": ("NASA/METI/AIST/Japan Spacesystems and U.S./Japan ASTER "
                         "Science Team (2001). ASTER Surface Kinetic Temperature "
                         "AST_08 V004. NASA LP DAAC. doi:10.5067/ASTER/AST_08.003"),
            },
        },
        "criterios_estado": {
            "excluida/cobertura_clara_baja": f"px_claros < {MIN_PX_CLAROS}",
            "excluida/mediana_anomala_nube_haze":
                ("mediana de la adquisicion fuera de [scene_lst_med_min(elev), "
                 f"{config.SCENE_LST_MED_MAX_C}] C, el mismo criterio diurno de la "
                 "seccion 7.1bis, ajustado por altitud de la ciudad"),
            "parcial/cobertura_urbana_insuficiente":
                "la adquisicion no cubre la fraccion minima de mask_urbano_max",
            "usada": "supera todos los controles",
        },
        "esquema": ("identico al de ECOSTRESS_night_inventory.csv / "
                    "ASTER_night_inventory.csv: " + ", ".join(COLS)),
        "n_adquisiciones": {k: len(v) for k, v in total.items()},
        "n_usadas": {k: sum(1 for r in v if r["estado"] == "usada")
                     for k, v in total.items()},
    }
    fj = os.path.join(config.OUTPUT_DIR, "inventario_diurno_lpdaac_FUENTES.json")
    with open(fj, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
    print(f"\nECOSTRESS dia: {len(total['ECOSTRESS'])} adquisiciones | "
          f"ASTER dia: {len(total['ASTER'])}  ({(time.time()-t0)/60:.1f} min)")
    print(f"-> {fj}")
    print("Siguiente: python build_inventario_multisensor.py (integra la fase dia)")


if __name__ == "__main__":
    main()
