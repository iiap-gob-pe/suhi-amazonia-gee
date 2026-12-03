# -*- coding: utf-8 -*-
"""Figura 7 del articulo: sensibilidad del indicador a la composicion de la
referencia forestal.

Que dibuja
----------
Para cada ciudad amazonica, la diferencia respecto de la referencia ANUAL -la
vigente, MapBiomas del propio ano- del nivel mediano de la SUHI (panel
izquierdo) y de la pendiente de Sen (panel derecho), con tres denominadores
alternativos restringidos a pixeles persistentes:

  pers      bosque en TODOS los anos del registro
  pers_p95  bosque en al menos el 95 % de los anos
  pers_c3   ademas, exclusivamente clase 3 (tierra firme)

Los cuatro denominadores comparten numerador, escenas y anos, de modo que lo
unico que varia entre series es el conjunto de pixeles de referencia. El tamano
del marcador indica que fraccion de la referencia anual conserva el subconjunto,
que es el precio de la homogeneidad: la comparacion cambia composicion y soporte
a la vez y con estos datos ambos efectos no se separan.

Lo que la figura tiene que dejar ver, y por eso los dos paneles comparten el eje
de ciudades y no la escala: el NIVEL se desplaza de forma sistematica -casi todas
las ciudades al mismo lado- mientras la TENDENCIA se desplaza poco y sin
direccion comun, salvo en las ciudades de pendiente proxima a cero, donde
cambia de signo. Esa asimetria es el resultado de 3.8.

La variante congelada de Dynamic World existe en el producto como `orig` y NO se
dibuja: quedo retirada del articulo y se conserva solo como historico del
proyecto.

Insumo:  persistencia_efecto_suhi.csv  (analiza_persistencia_ref_bosque.py --agregar)
Salida:  fig8_sensibilidad_referencia.png / .pdf

Es la figura 8 desde el 2026-12-03: la 7 pasa a ser la isla de calor nocturna,
que se volvio resultado propio al completarse la cobertura de ECOSTRESS y ASTER.
La invoca `fig_articulo_raet.py`, que pasa la carpeta con --out.

Uso:
    python fig_sensibilidad_referencia.py [--out <carpeta>]
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config

CSV = "persistencia_efecto_suhi.csv"
SALIDA = "fig8_sensibilidad_referencia"
DIR_SALIDA = (sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv
              else config.OUTPUT_DIR)

# etiqueta, color y desplazamiento vertical dentro de la banda de cada ciudad
VARIANTES = [
    ("pers", u"bosque todos los años", "#1b6b3a", +0.22),
    ("pers_p95", u"bosque ≥ 95 % de los años", "#4f9d5d", 0.0),
    ("pers_c3", u"además tierra firme", "#8c6d1f", -0.22),
]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8,
    "axes.titlesize": 9, "axes.labelsize": 8.5,
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
})


def carga():
    fp = os.path.join(config.OUTPUT_DIR, CSV)
    if not os.path.isfile(fp):
        raise SystemExit(
            "falta %s\nCorre primero:\n"
            "  python analiza_persistencia_ref_bosque.py --agregar" % fp)
    d = pd.read_csv(fp)
    if "es_amazonica" in d.columns:
        d = d[d["es_amazonica"].astype(str).str.lower().isin(("true", "1"))]
    if d.empty:
        raise SystemExit("%s no trae ciudades amazonicas" % CSV)
    # se ordena por la pendiente de la referencia vigente: asi las ciudades de
    # pendiente proxima a cero -donde estan los cambios de signo- quedan juntas
    return d.sort_values("sen_anual").reset_index(drop=True)


def _tamanos(d, k):
    """Area del marcador segun la fraccion de la referencia anual conservada."""
    with np.errstate(divide="ignore", invalid="ignore"):
        fr = d["npx_%s" % k] / d["npx_anual"].replace(0, np.nan)
    fr = fr.clip(lower=0.05, upper=1.0).fillna(0.05)
    return 8 + 90 * fr.to_numpy()


def panel(ax, d, campo, titulo, etiqueta_x):
    y = np.arange(len(d))
    ax.axvline(0, color="#444444", lw=1.0, zorder=1)
    for k, etq, col, dy in VARIANTES:
        c = "d_%s_%s" % (campo, k)
        if c not in d.columns:
            continue
        v = pd.to_numeric(d[c], errors="coerce").to_numpy()
        ax.scatter(v, y + dy, s=_tamanos(d, k), facecolor=col,
                   edgecolor="white", linewidth=0.4, alpha=0.92,
                   label=etq, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels([config.nombre_ciudad(c) for c in d["ciudad"]])
    ax.set_ylim(-0.8, len(d) - 0.2)
    ax.set_xlabel(etiqueta_x)
    ax.set_title(titulo, loc="left")
    ax.grid(axis="x", color="#dddddd", lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)


def main():
    d = carga()
    fig, (a1, a2) = plt.subplots(
        1, 2, figsize=(8.6, 0.26 * len(d) + 1.9), sharey=True,
        gridspec_kw={"wspace": 0.08})

    panel(a1, d, "nivel", u"Nivel mediano de la SUHI",
          u"diferencia respecto de la referencia anual (°C)")
    panel(a2, d, "sen", u"Pendiente de Sen de la SUHI",
          u"diferencia respecto de la referencia anual (°C/década)")
    a2.tick_params(labelleft=False)

    # la leyenda explica el color (que subconjunto) y el tamano (que soporte)
    h, l = a1.get_legend_handles_labels()
    leg = fig.legend(h, l, loc="lower center", ncol=3, frameon=False,
                     bbox_to_anchor=(0.5, -0.012), markerscale=0.9,
                     handletextpad=0.4, columnspacing=1.6)
    for hh in leg.legend_handles:
        hh.set_sizes([34])
    fig.text(0.5, -0.045,
             u"El tamaño del marcador es la fracción de la referencia anual que "
             u"conserva el subconjunto (del 5 % al 100 %).",
             ha="center", fontsize=7.2, color="#555555")

    os.makedirs(DIR_SALIDA, exist_ok=True)
    out = os.path.join(DIR_SALIDA, SALIDA)
    fig.savefig(out + ".png")
    fig.savefig(out + ".pdf")
    # RAET pide TIFF a 300 ppp y por debajo de 10 MB, igual que las otras siete.
    from PIL import Image
    with Image.open(out + ".png") as im:
        im.save(out + ".tif", compression="tiff_lzw", dpi=(300, 300))
    mb = os.path.getsize(out + ".tif") / 1e6
    print("  %s: %.2f MB TIFF %s"
          % (SALIDA, mb, "OK" if mb < 10 else "EXCEDE 10 MB"))
    plt.close(fig)

    # resumen numerico de lo que la figura muestra, para cotejarlo con 3.8
    print("%d ciudades amazonicas" % len(d))
    for k, etq, _c, _dy in VARIANTES:
        sub = d.dropna(subset=["d_nivel_%s" % k, "d_sen_%s" % k])
        if sub.empty:
            continue
        dn, ds = sub["d_nivel_%s" % k], sub["d_sen_%s" % k]
        mismo = int(((sub["sen_anual"] > 0) == (sub["sen_%s" % k] > 0)).sum())
        print("  %-9s n=%2d  nivel %+0.2f C (sube en %2d)  sen %+0.3f C/dec "
              "(mismo signo %d/%d)  soporte %.0f %%"
              % (k, len(sub), dn.median(), int((dn > 0).sum()), ds.median(),
                 mismo, len(sub),
                 100 * (sub["npx_%s" % k] / sub["npx_anual"]).median()))
    print("  ->", out + ".png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
