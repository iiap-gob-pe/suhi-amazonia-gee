# -*- coding: utf-8 -*-
"""Paneles de LST y de isla de calor en los anos de sequia, para la charla.

Monta, por ciudad, una fila de mapas de LST Landsat y otra de anomalia SUHI en
los anos que la literatura documenta como sequia amazonica, con su motor
oceanico anotado. Es la lamina que hace visible lo que las tablas dicen en
numeros.

La escala de color es COMUN a todos los anos de una misma ciudad: sin eso los
mapas no se pueden comparar entre si, que es justo lo que se quiere hacer.

Uso:
  python build_ppt_mapas_sequia.py [--ciudades iquitos pucallpa] \
      [--anios 1998 2005 2010 2016 2023 2024]
"""
import argparse
import os
import sys

import matplotlib
import numpy as np
import rasterio

matplotlib.use("Agg")
import matplotlib.pyplot as plt                              # noqa: E402
from matplotlib.colors import TwoSlopeNorm                   # noqa: E402

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")
PRODUCTOS = os.path.dirname(DATA.rstrip("\\/"))

MOTOR = {1998: "Pacífico", 2005: "Atlántico", 2010: "ambos",
         2016: "Pacífico", 2023: "ambos", 2024: "Atlántico"}
COL_MOTOR = {"Pacífico": "#d73027", "Atlántico": "#4575b4",
             "ambos": "#762a83", "": "#777777"}


def lee(fp):
    if not os.path.exists(fp):
        return None
    with rasterio.open(fp) as d:
        a = d.read(1).astype("float32")
        nod = d.nodata
    if nod is not None:
        a[a == nod] = np.nan
    a[a <= -9000] = np.nan
    return a


def panel(ciudad, anios, salida):
    lst, suhi, usados = {}, {}, []
    for y in anios:
        b = os.path.join(PRODUCTOS, ciudad, str(y))
        l = lee(os.path.join(b, f"LST_landsat_{y}.tif"))
        s = lee(os.path.join(b, f"SUHI_anomalia_{y}.tif"))
        if l is None:
            continue
        lst[y], suhi[y], _ = l, s, usados.append(y)
    if not usados:
        print(f"  {ciudad}: sin rasteres para esos anos")
        return None

    # Escala comun, recortada a percentiles para que un pixel raro no la rompa
    todo = np.concatenate([lst[y][np.isfinite(lst[y])] for y in usados])
    v0, v1 = np.percentile(todo, [2, 98])
    hay_suhi = any(suhi[y] is not None for y in usados)
    if hay_suhi:
        ts = np.concatenate([suhi[y][np.isfinite(suhi[y])] for y in usados
                             if suhi[y] is not None])
        sv = float(np.percentile(np.abs(ts), 97))

    n = len(usados)
    filas = 2 if hay_suhi else 1
    fig, axs = plt.subplots(filas, n, figsize=(2.55 * n, 2.9 * filas),
                            squeeze=False)
    for j, y in enumerate(usados):
        im = axs[0][j].imshow(lst[y], cmap="inferno", vmin=v0, vmax=v1)
        m = MOTOR.get(y, "")
        axs[0][j].set_title(f"{y}\n{m}", fontsize=9,
                            color=COL_MOTOR.get(m, "#555"), fontweight="bold")
        axs[0][j].axis("off")
        if hay_suhi and suhi[y] is not None:
            im2 = axs[1][j].imshow(suhi[y], cmap="RdBu_r",
                                   norm=TwoSlopeNorm(0, -sv, sv))
            axs[1][j].axis("off")
        elif hay_suhi:
            axs[1][j].axis("off")
    axs[0][0].set_ylabel("LST")
    fig.colorbar(im, ax=axs[0].tolist(), fraction=.022, pad=.01,
                 label="LST Landsat (°C)")
    if hay_suhi:
        fig.colorbar(im2, ax=axs[1].tolist(), fraction=.022, pad=.01,
                     label="anomalía SUHI (°C)")
    fig.suptitle(f"{ciudad.replace('_', ' ').title()} — temperatura de "
                 "superficie e isla de calor en las sequías amazónicas",
                 fontsize=11.5, x=.01, ha="left")
    fp = os.path.join(salida, f"mapas_sequia_{ciudad}.png")
    fig.savefig(fp, dpi=190, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"  {ciudad:18} {len(usados)} años -> {os.path.basename(fp)}")
    return fp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+",
                    default=["iquitos", "pucallpa", "yurimaguas",
                             "puerto_maldonado", "tarapoto", "tingo_maria"])
    ap.add_argument("--anios", nargs="+", type=int,
                    default=[1998, 2005, 2010, 2016, 2023, 2024])
    ap.add_argument("--salida", default=os.path.join(DATA, "ppt_enso"))
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    print(f"Paneles de sequía — años {a.anios}")
    for c in a.ciudades:
        try:
            panel(c, a.anios, a.salida)
        except Exception as e:                               # noqa: BLE001
            print(f"  {c}: error {str(e)[:70]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
