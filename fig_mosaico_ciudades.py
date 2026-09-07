# -*- coding: utf-8 -*-
"""MOSAICOS ciudad x ano: una sola imagen por producto, columnas = ciudad.

Los reportes por ciudad ya traen la reticula de anos de esa ciudad. Lo que falta
para el informe es la vista de conjunto: TODAS las ciudades en columnas y TODOS
los anos en filas, para poder recorrer con la vista la evolucion de las quince a
la vez.

Cada panel se lee ya reducido (`out_shape` de rasterio), asi que no se cargan
rasters completos: son mas de seiscientos por producto.

ESCALA COMUN Y POR QUE. Todos los paneles de un mismo mosaico comparten escala de
color, calculada con percentiles robustos sobre una muestra de todos los anos y
ciudades. Sin eso cada panel se autoescala y el mosaico deja de ser comparable,
que es justo su unico motivo de existir.

Productos:
  landsat_lst      LST diurna Landsat 30 m (1985-2025)
  anomalia         anomalia SUHI = LST - mediana del bosque de referencia
  modis_dia        LST diurna MODIS 1 km
  modis_noche      LST nocturna MODIS 1 km
  viirs_dia        LST diurna VIIRS 1 km
  viirs_noche      LST nocturna VIIRS 1 km
  ecostress_noche  LST nocturna ECOSTRESS 70 m
  aster_noche      LST nocturna ASTER 90 m

Salidas en <OUTPUT_DIR>/informe/figuras/m_<producto>.png

Uso:
    python fig_mosaico_ciudades.py                # todos
    python fig_mosaico_ciudades.py --productos landsat_lst anomalia
"""

from __future__ import annotations

import argparse
import functools
import glob
import io
import json
import os
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio

import config
from procedencia import sello
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

OUT = os.path.join(config.OUTPUT_DIR, "informe", "figuras")
NOM = {"bagua_grande": "Bagua\nGrande", "chachapoyas": "Chacha-\npoyas",
       "iquitos": "Iquitos", "jaen": "Jaén", "la_merced": "La\nMerced",
       "moyobamba": "Moyo-\nbamba", "nueva_cajamarca": "Nueva\nCajamarca",
       "pucallpa": "Pucallpa", "puerto_maldonado": "Puerto\nMaldonado",
       "rioja": "Rioja", "satipo": "Satipo", "tarapoto": "Tarapoto",
       "tingo_maria": "Tingo\nMaría", "tocache": "Tocache",
       "yurimaguas": "Yuri-\nmaguas"}

LADO = 110          # pixeles por panel tras la reduccion
N_MUESTRA = 60      # rasters muestreados para fijar la escala de color

# producto -> (patron, banda, titulo, cmap, unidad, centrado_en_cero)
PRODUCTOS = {
    "landsat_lst": ("LST_landsat_{y}.tif", 1,
                    "LST diurna — Landsat 30 m", "inferno", "°C", False),
    "anomalia": ("SUHI_anomalia_{y}.tif", 1,
                 "Anomalía SUHI — LST menos la mediana del bosque de referencia",
                 "RdBu_r", "°C", True),
    "modis_dia": ("LST_modis_daynight_{y}.tif", 1,
                  "LST diurna — MODIS 1 km", "inferno", "°C", False),
    "modis_noche": ("LST_modis_daynight_{y}.tif", 2,
                    "LST nocturna — MODIS 1 km", "magma", "°C", False),
    "viirs_dia": ("LST_viirs_daynight_{y}.tif", 1,
                  "LST diurna — VIIRS 1 km", "inferno", "°C", False),
    "viirs_noche": ("LST_viirs_daynight_{y}.tif", 2,
                    "LST nocturna — VIIRS 1 km", "magma", "°C", False),
    "ecostress_noche": ("LST_ecostress_night_{y}.tif", 1,
                        "LST nocturna — ECOSTRESS 70 m", "magma", "°C", False),
    "aster_noche": ("LST_aster_night_{y}.tif", 1,
                    "LST nocturna — ASTER 90 m", "magma", "°C", False),
}


def rutas(patron):
    """{ciudad: {anio: ruta}} de los rasters que existen."""
    out = {}
    for c in TODAS:
        root = config.city_output_dir(c)
        d = {}
        for p in glob.glob(os.path.join(root, "*", patron.format(y="*"))):
            y = os.path.basename(p).rsplit("_", 1)[-1][:4]
            if y.isdigit():
                d[int(y)] = p
        if d:
            out[c] = d
    return out


def lee(fp, banda):
    """Panel reducido a LADO x LADO, con nodata como NaN."""
    try:
        with rasterio.open(fp) as s:
            if banda > s.count:
                return None
            a = s.read(banda, masked=True,
                       out_shape=(LADO, LADO),
                       resampling=rasterio.enums.Resampling.average)
    except Exception:
        return None
    a = np.ma.filled(a.astype("float32"), np.nan)
    a[~np.isfinite(a)] = np.nan
    if np.isnan(a).all():
        return None
    return a


def escala(mapa, banda, centrado, rng):
    """Limites de color comunes, de una muestra de todos los anos y ciudades."""
    todos = [(c, y) for c, d in mapa.items() for y in d]
    if not todos:
        return None, None
    idx = rng.choice(len(todos), size=min(N_MUESTRA, len(todos)), replace=False)
    vals = []
    for i in idx:
        c, y = todos[int(i)]
        a = lee(mapa[c][y], banda)
        if a is not None:
            vals.append(a[np.isfinite(a)])
    if not vals:
        return None, None
    v = np.concatenate(vals)
    if centrado:
        lim = float(np.percentile(np.abs(v), 98))
        return -lim, lim
    return float(np.percentile(v, 2)), float(np.percentile(v, 98))


def mosaico(clave):
    patron, banda, titulo, cmap, uni, centrado = PRODUCTOS[clave]
    mapa = rutas(patron)
    if not mapa:
        print(f"  [{clave}] sin rasters -> omitido")
        return None
    ciudades = [c for c in TODAS if c in mapa]
    anios = sorted({y for d in mapa.values() for y in d})
    rng = np.random.default_rng(7)
    vmin, vmax = escala(mapa, banda, centrado, rng)
    if vmin is None:
        print(f"  [{clave}] sin valores validos -> omitido")
        return None

    nf, nc = len(anios), len(ciudades)
    fig, axes = plt.subplots(nf, nc, figsize=(nc * 0.78, nf * 0.78),
                             squeeze=False)
    fig.subplots_adjust(left=0.055, right=0.985, top=0.965, bottom=0.03,
                        wspace=0.04, hspace=0.04)
    n_ok = 0
    for i, y in enumerate(anios):
        for j, c in enumerate(ciudades):
            ax = axes[i][j]
            ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_edgecolor("#dddddd"); s.set_linewidth(0.4)
            fp = mapa[c].get(y)
            a = lee(fp, banda) if fp else None
            if a is not None:
                ax.imshow(a, cmap=cmap, vmin=vmin, vmax=vmax,
                          interpolation="nearest")
                n_ok += 1
            else:
                ax.set_facecolor("#f4f4f4")
            if i == 0:
                ax.set_title(NOM[c], fontsize=6.2, pad=3)
            if j == 0:
                ax.set_ylabel(str(y), fontsize=6.2, rotation=0, ha="right",
                              va="center", labelpad=10)
    sm = plt.cm.ScalarMappable(cmap=cmap,
                               norm=plt.Normalize(vmin=vmin, vmax=vmax))
    cax = fig.add_axes([0.30, 0.012, 0.42, 0.006])
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
    cb.set_label(f"{titulo.split('—')[0].strip()} ({uni})", fontsize=7)
    cb.ax.tick_params(labelsize=6)
    fig.suptitle(f"{titulo} · columnas = ciudad, filas = año · "
                 f"escala de color común", fontsize=10, y=0.992)
    os.makedirs(OUT, exist_ok=True)
    fp_out = os.path.join(OUT, f"m_{clave}.png")
    fig.savefig(fp_out, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  m_{clave}.png  {nc} ciudades x {nf} años · {n_ok} paneles con dato "
          f"· escala {vmin:.1f}–{vmax:.1f} {uni}")
    return {"producto": clave, "figura": f"m_{clave}.png", "ciudades": nc,
            "anios": [anios[0], anios[-1]], "paneles_con_dato": n_ok,
            "escala": [round(vmin, 2), round(vmax, 2)]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--productos", nargs="+", default=list(PRODUCTOS))
    args = ap.parse_args()
    t0 = time.time()
    hechos = []
    for k in args.productos:
        if k not in PRODUCTOS:
            print(f"  producto desconocido: {k}")
            continue
        try:
            r = mosaico(k)
            if r:
                hechos.append(r)
        except Exception as e:
            print(f"  ERROR en {k}: {type(e).__name__}: {e}")
    doc = {"producto": "mosaicos ciudad x ano por sensor",
           "lado_panel_px": LADO,
           "escala_de_color": ("comun a todo el mosaico, percentiles 2-98 sobre "
                               "una muestra de todos los anos y ciudades; sin "
                               "escala comun el mosaico no seria comparable"),
           "mosaicos": hechos}
    doc.update(sello("fig_mosaico_ciudades.py", argv=sys.argv))
    os.makedirs(OUT, exist_ok=True)
    with io.open(os.path.join(OUT, "mosaicos_FUENTES.json"), "w",
                 encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(hechos)} mosaicos en {(time.time()-t0)/60:.1f} min")


if __name__ == "__main__":
    main()
