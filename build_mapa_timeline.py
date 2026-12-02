# -*- coding: utf-8 -*-
"""El mapa en modo linea de tiempo: los 42 anos, no la mediana de los 42.

QUE ANADE A LOS MAPAS QUE YA HABIA
----------------------------------
`fig_paper_suhi.py:fig_mapa` y `build_mapa_suhi_oceanos.py` dibujan UN mapa con
UN numero por ciudad: la mediana de todos los anos validos. Eso es lo correcto
para el articulo, pero esconde justamente lo que este estudio mide, que es el
CAMBIO: una ciudad que paso de +3 a +7 C y otra que lleva 40 anos en +5 C
salen del mismo color.

Este script mantiene el mismo estilo -mismos colores Okabe-Ito por subregion,
mismo desplazamiento de etiquetas, misma escala secuencial, 300 dpi- y lo
despliega en el tiempo, en cuatro salidas que responden a preguntas distintas:

  (a) GIF animado          un fotograma por ano. Para ver el avance.
  (b) hoja de contactos    los mismos fotogramas en una rejilla estatica, que
                           es lo unico que se puede imprimir y meter en un PDF.
  (c) mapa de decadas      un panel por decada, con la mediana de la decada.
                           Menos ruido que el ano a ano y es lo que el texto
                           del articulo discute.
  (d) inventario           mapa de calor ciudad x ano de lo que HAY generado,
                           con el flag de calidad de cada ano. Es la lectura
                           literal de "todo lo generado en modo timeline": de
                           un vistazo se ve que ano falta en que ciudad y por
                           que (fisica, cobertura, escenas o nada).

LO QUE NO SE DIBUJA, SE DIBUJA VACIO
------------------------------------
Un ano sin dato valido en una ciudad NO se omite: el punto se dibuja como un
anillo gris hueco. Un mapa animado en el que las ciudades aparecen y
desaparecen sin aviso hace creer que la isla de calor se apago, cuando lo que
falto fue la escena. El contador de cada fotograma dice cuantas ciudades
aportan dato ese ano.

ESCALA DE COLOR FIJA
--------------------
Los 42 fotogramas comparten vmin/vmax, calculados una vez sobre toda la serie.
Con escala por fotograma la animacion parpadea y, peor, un ano frio se ve igual
de rojo que uno calido: la animacion mentiria sobre la tendencia, que es
precisamente lo que se quiere ver.

UNIVERSOS
---------
  (a)-(c) serie HOMOGENEA (`resumen_anual_mapbiomas.csv`), 12 ciudades
          amazonicas: es la unica sin el salto de mascara de 2016, y una
          animacion con un escalon de sensor a mitad es una animacion que
          enguena.
  (d)     las dos series, una debajo de la otra, para que el salto de 2016 de
          la serie base se VEA en vez de explicarse.

Salidas (en OUTPUT_DIR/figuras_timeline/)
-----------------------------------------
  timeline_suhi.gif
  fig_timeline_contactos.png / .pdf
  fig_timeline_decadas.png / .pdf
  fig_timeline_inventario.png / .pdf
  timeline_suhi.csv                 el numero de cada punto de cada fotograma
  timeline_suhi_FUENTES.json        procedencia

Uso:
  python build_mapa_timeline.py
  python build_mapa_timeline.py --sin-gif      # solo las estaticas
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.patches as mpatches                        # noqa: E402
import matplotlib.pyplot as plt                              # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402

import config                                                # noqa: E402
from procedencia import sello                                # noqa: E402

D = config.OUTPUT_DIR
FIGS = os.path.join(D, "figuras_timeline")
SERIE_HOM = "resumen_anual_mapbiomas.csv"
SERIE_BASE = "resumen_anual.csv"
OCEANOS = os.path.join(D, "indices_oceanicos.csv")

# Las etiquetas viven en config.CITY_NOMBRE, una sola vez para todo
# el repositorio: este diccionario estaba congelado en 15 ciudades.
NOMBRE = dict(config.CITY_NOMBRE)
LBLOFF = {
    "iquitos": (10, 0, "left"), "pucallpa": (10, -2, "left"),
    "yurimaguas": (12, 9, "left"),
    "puerto_maldonado": (-10, -12, "right"),
    "tarapoto": (20, -14, "left"), "moyobamba": (-2, -24, "center"),
    "rioja": (-14, 2, "right"), "nueva_cajamarca": (-16, 15, "right"),
    "satipo": (12, -4, "left"), "tocache": (12, 4, "left"),
    "la_merced": (-6, 14, "center"), "tingo_maria": (12, -2, "left"),
}
# Colores del inventario. El criterio: lo utilizable en VERDE (dos tonos,
# porque publicable y valido no son lo mismo), lo descartado en ROJO/NARANJA
# segun el motivo, y lo que nunca existio en gris. Asi el inventario se lee sin
# leyenda: verde = hay dato, calido = hay dato pero no sirve, gris = no hay.
FLAG_COL = [
    ("publicable",            "#1B7837", "Publicable (cobertura ≥ 90 %)"),
    ("valido",                "#7FBC41", "Válido (cobertura 60–90 %)"),
    ("cobertura_baja_limpio", "#FEE08B", "Cobertura baja, sin descartar"),
    ("descartado_fisica",     "#D73027", "Descartado por física"),
    ("descartado_cobertura",  "#F46D43", "Descartado por cobertura"),
    ("insuficiente_escenas",  "#C2A5CF", "Escenas insuficientes"),
]
GRIS = "#E8E8E8"          # el ano no existe en la serie


def nm(c):
    return NOMBRE.get(c, c.replace("_", " ").capitalize())


def estilo():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#444444", "axes.linewidth": 0.8,
        "axes.titlesize": 10, "axes.titleweight": "bold",
        "xtick.color": "#444444", "ytick.color": "#444444",
        "text.color": "#222222", "axes.labelcolor": "#222222",
        "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight"})


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
def centroides(ciudades):
    """Centroide del AOI de cada ciudad. De disco, igual que los otros mapas:
    si manana se reajusta un AOI, el mapa se mueve con el."""
    import geopandas as gpd
    out = {}
    for c in ciudades:
        fp = os.path.join(config.INTERIM_DIR, c, "aoi_fijo.gpkg")
        if not os.path.isfile(fp):
            continue
        try:
            g = gpd.read_file(fp, engine="pyogrio").to_crs(4326)
            p = g.geometry.union_all().centroid
            out[c] = (float(p.x), float(p.y))
        except Exception as e:                               # noqa: BLE001
            print("  AVISO: %s sin centroide legible (%s)" % (c, str(e)[:60]))
    return out


def panel_anual(ciudades, serie, solo_utiles=True):
    """Tabla larga ciudad-ano con el SUHI y el flag. Sin promediar nada."""
    filas = []
    for c in ciudades:
        fp = os.path.join(D, c, serie)
        if not os.path.isfile(fp):
            continue
        d = pd.read_csv(fp)
        if "anio" not in d.columns or "flag_calidad" not in d.columns:
            continue
        d["ciudad"] = c
        d["suhi"] = pd.to_numeric(d.get("SUHI_A_expansion_C"), errors="coerce")
        if solo_utiles:
            d.loc[~d.flag_calidad.isin(config.FLAGS_UTILES), "suhi"] = np.nan
        filas.append(d[["ciudad", "anio", "suhi", "flag_calidad"]])
    if not filas:
        return pd.DataFrame(columns=["ciudad", "anio", "suhi", "flag_calidad"])
    return pd.concat(filas, ignore_index=True)


def oceanos():
    """ONI y gradiente del Atlantico por ano, si estan. El panel inferior de la
    animacion los lleva para que el ano frio se pueda leer en su contexto."""
    if not os.path.isfile(OCEANOS):
        return None
    d = pd.read_csv(OCEANOS)
    cols = [c for c in ("oni_mjja", "grad_atl_mjja") if c in d.columns]
    if "anio" not in d.columns or not cols:
        return None
    return d[["anio"] + cols].copy()


# ---------------------------------------------------------------------------
# (a) y (b): el fotograma
# ---------------------------------------------------------------------------
def dibuja_frame(ax, sub, cen, vmin, vmax, lim, anio, titulo=True,
                 etiquetas=True, tam=115):
    """Un fotograma: las ciudades con dato en color, las que no en anillo hueco."""
    con = sub[sub.suhi.notna()]
    sin = sub[sub.suhi.isna()]

    if len(sin):
        ax.scatter([cen[c][0] for c in sin.ciudad], [cen[c][1] for c in sin.ciudad],
                   s=tam, facecolor="none", edgecolor="#BBBBBB", linewidth=0.8,
                   zorder=2)
    sc = None
    if len(con):
        sc = ax.scatter([cen[c][0] for c in con.ciudad],
                        [cen[c][1] for c in con.ciudad],
                        c=con.suhi, s=tam, cmap="YlOrRd", vmin=vmin, vmax=vmax,
                        edgecolor="#111111", linewidth=0.7, zorder=3)
        if etiquetas:
            for _, x in con.iterrows():
                dx, dy, ha = LBLOFF.get(x.ciudad, (10, 0, "left"))
                ax.annotate("%s (%.1f)" % (nm(x.ciudad), x.suhi),
                            cen[x.ciudad], textcoords="offset points",
                            xytext=(dx, dy), fontsize=5.8, va="center", ha=ha,
                            color="#222222",
                            arrowprops=dict(arrowstyle="-", lw=0.4,
                                            color="#AAAAAA", shrinkA=0,
                                            shrinkB=4))
    ax.set_xlim(lim[0], lim[1])
    ax.set_ylim(lim[2], lim[3])
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, color="#EEEEEE", linewidth=0.6, zorder=0)
    if titulo:
        ax.set_title("%d  ·  %d de %d ciudades con dato válido"
                     % (anio, len(con), len(sub)))
    return sc


def limites(cen, margen=1.9):
    # El margen es ancho a proposito: las etiquetas salen del punto hacia
    # fuera y, con margen justo, las de las ciudades del borde -Rioja al
    # oeste, Pto. Maldonado al sureste- se montan sobre el eje.
    xs = [v[0] for v in cen.values()]
    ys = [v[1] for v in cen.values()]
    return (min(xs) - margen, max(xs) + margen,
            min(ys) - margen, max(ys) + margen)


def hace_gif(pan, cen, anios, vmin, vmax, lim, oce, fp):
    fig = plt.figure(figsize=(7.0, 7.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[3.1, 1.0], hspace=0.22)
    axm = fig.add_subplot(gs[0])
    axs = fig.add_subplot(gs[1])

    # El panel inferior es FIJO: la serie completa de la mediana entre ciudades
    # y, si estan, los indices oceanicos. Lo unico que se mueve es la linea
    # vertical del ano. Asi se ve donde esta el fotograma dentro de los 42.
    med = pan.groupby("anio").suhi.median()
    axs.plot(med.index, med.values, color="#D73027", lw=1.4,
             label="SUHI mediano entre ciudades")
    axs.set_ylabel("SUHI (°C)", fontsize=8)
    axs.set_xlabel("Año", fontsize=8)
    axs.set_xlim(min(anios) - 0.6, max(anios) + 0.6)
    axs.grid(True, color="#EEEEEE", linewidth=0.6)
    hs, ls = axs.get_legend_handles_labels()
    if oce is not None and "oni_mjja" in oce.columns:
        ax2 = axs.twinx()
        ax2.spines["right"].set_visible(True)
        ax2.axhline(0, color="#CCCCCC", lw=0.6)
        ax2.plot(oce.anio, oce.oni_mjja, color="#0072B2", lw=0.9, alpha=0.75,
                 label="ONI (MJJA)")
        ax2.set_ylabel("ONI (°C)", fontsize=8, color="#0072B2")
        ax2.tick_params(axis="y", colors="#0072B2", labelsize=7)
        h2, l2 = ax2.get_legend_handles_labels()
        hs, ls = hs + h2, ls + l2
    axs.legend(hs, ls, fontsize=6.6, frameon=False, loc="upper left", ncol=2)

    cb_hecha = {"v": False}

    def frame(i):
        anio = anios[i]
        axm.clear()
        sub = pan[pan.anio == anio]
        sc = dibuja_frame(axm, sub, cen, vmin, vmax, lim, anio)
        axm.set_xlabel("Longitud (°)")
        axm.set_ylabel("Latitud (°)")
        if sc is not None and not cb_hecha["v"]:
            cb = fig.colorbar(sc, ax=axm, shrink=0.55, pad=0.02)
            cb.set_label("SUHI diurno (°C)", fontsize=7.4)
            cb.outline.set_linewidth(0.5)
            cb_hecha["v"] = True
        for ln in list(axs.lines):
            if getattr(ln, "_es_cursor", False):
                ln.remove()
        v = axs.axvline(anio, color="#222222", lw=1.1)
        v._es_cursor = True
        return []

    an = FuncAnimation(fig, frame, frames=len(anios), blit=False)
    an.save(fp, writer=PillowWriter(fps=2.5))
    plt.close(fig)


def hoja_contactos(pan, cen, anios, vmin, vmax, lim, fp):
    """Los mismos fotogramas en rejilla. Sin etiquetas de ciudad: a este tamano
    no caben y el mapa se vuelve ilegible; la rejilla es para ver el PATRON."""
    ncol = 7
    nfil = int(np.ceil(len(anios) / ncol))
    fig, axs = plt.subplots(nfil, ncol, figsize=(ncol * 1.62, nfil * 1.78))
    axs = np.atleast_2d(axs)
    sc = None
    for k, ax in enumerate(axs.ravel()):
        if k >= len(anios):
            ax.axis("off")
            continue
        anio = anios[k]
        sub = pan[pan.anio == anio]
        s = dibuja_frame(ax, sub, cen, vmin, vmax, lim, anio, titulo=False,
                         etiquetas=False, tam=16)
        sc = s if s is not None else sc
        n = int(sub.suhi.notna().sum())
        ax.set_title("%d  (%d)" % (anio, n), fontsize=7, pad=2)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color("#DDDDDD")
    fig.suptitle("SUHI diurno año a año · el número entre paréntesis es cuántas "
                 "ciudades aportan dato ese año", fontsize=9, y=0.93)
    if sc is not None:
        cb = fig.colorbar(sc, ax=axs, shrink=0.35, pad=0.012)
        cb.set_label("SUHI diurno (°C)", fontsize=7.4)
        cb.outline.set_linewidth(0.5)
    fig.savefig(fp + ".png")
    fig.savefig(fp + ".pdf")
    plt.close(fig)


def mapa_decadas(pan, cen, vmin, vmax, lim, fp):
    """Un panel por decada con la MEDIANA de la decada: es lo que el texto
    discute, y promediar diez anos quita el ruido interanual (±1.07 C) que en
    el fotograma anual tapa la tendencia."""
    pan = pan.copy()
    pan["dec"] = (pan.anio // 10) * 10
    decs = sorted(pan.dec.unique())
    fig, axs = plt.subplots(1, len(decs), figsize=(2.55 * len(decs), 3.5),
                            sharey=True)
    axs = np.atleast_1d(axs)
    sc = None
    for ax, dec in zip(axs, decs):
        g = (pan[pan.dec == dec].groupby("ciudad").suhi
             .median().reset_index())
        g = g[g.ciudad.isin(cen)]
        s = dibuja_frame(ax, g.assign(anio=dec), cen, vmin, vmax, lim, dec,
                         titulo=False, etiquetas=False, tam=52)
        sc = s if s is not None else sc
        n = int(g.suhi.notna().sum())
        # El rango REAL, no "1980s": la primera decada son 5 anos (1985-89) y
        # la ultima 6 (2020-25). Rotular "1980s" insinua diez anos que no hay.
        aa = sorted(pan[(pan.dec == dec) & pan.suhi.notna()].anio.unique())
        ax.set_title("%d–%d  (%d ciudades, %d años)"
                     % (min(aa), max(aa), n, len(aa)), fontsize=9)
        ax.set_xlabel("Longitud (°)", fontsize=8)
    axs[0].set_ylabel("Latitud (°)", fontsize=8)
    if sc is not None:
        cb = fig.colorbar(sc, ax=axs, shrink=0.62, pad=0.015)
        cb.set_label("SUHI diurno mediano de la década (°C)", fontsize=7.4)
        cb.outline.set_linewidth(0.5)
    fig.savefig(fp + ".png")
    fig.savefig(fp + ".pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# (d) inventario
# ---------------------------------------------------------------------------
def inventario(fp):
    """Mapa de calor ciudad x ano del flag de calidad, en las DOS series.

    Arriba la serie base (34 ciudades, mascara hibrida con el salto de 2016);
    abajo la homogenea de MapBiomas. Puestas una sobre otra se ve de un vistazo
    cuanto del universo NO tiene serie homogenea todavia, que es la deuda de
    computo que queda.
    """
    col = {k: c for k, c, _l in FLAG_COL}
    paneles = []
    for serie, titulo in ((SERIE_BASE, "Serie base (máscara híbrida: MapBiomas "
                                       "hasta 2015, Dynamic World desde 2016)"),
                          (SERIE_HOM, "Serie homogénea (MapBiomas 1985–2025), "
                                      "la que usa el artículo")):
        ciud = config.ciudades_estudio(serie)
        p = panel_anual(ciud, serie, solo_utiles=False)
        if p.empty:
            continue
        paneles.append((titulo, p, serie))
    if not paneles:
        print("  sin series que inventariar")
        return None

    anios = sorted(set(int(a) for _t, p, _s in paneles for a in p.anio))
    alturas = [len(p.ciudad.unique()) for _t, p, _s in paneles]
    fig, axs = plt.subplots(len(paneles), 1, figsize=(10.2, 0.21 * sum(alturas) + 2.4),
                            height_ratios=alturas)
    axs = np.atleast_1d(axs)
    resumen = {}
    for ax, (titulo, p, serie) in zip(axs, paneles):
        ciud = sorted(p.ciudad.unique())
        # Ordenadas por cuantos anos utiles tienen: la lectura inmediata es
        # "quien tiene serie y quien no".
        utiles = (p[p.flag_calidad.isin(config.FLAGS_UTILES)]
                  .groupby("ciudad").size())
        ciud = sorted(ciud, key=lambda c: -int(utiles.get(c, 0)))
        M = np.full((len(ciud), len(anios)), -1, dtype=int)
        claves = [k for k, _c, _l in FLAG_COL]
        for _, r in p.iterrows():
            try:
                i, j = ciud.index(r.ciudad), anios.index(int(r.anio))
            except ValueError:
                continue
            f = str(r.flag_calidad or "")
            M[i, j] = claves.index(f) if f in claves else -1
        for i, c in enumerate(ciud):
            for j, _a in enumerate(anios):
                k = M[i, j]
                ax.add_patch(mpatches.Rectangle(
                    (j, i), 1, 1,
                    facecolor=(GRIS if k < 0 else col[claves[k]]),
                    edgecolor="white", linewidth=0.35))
        ax.set_xlim(0, len(anios))
        ax.set_ylim(len(ciud), 0)
        ax.set_yticks(np.arange(len(ciud)) + 0.5)
        ax.set_yticklabels([nm(c) for c in ciud], fontsize=6.4)
        paso = 5
        tk = [j for j, a in enumerate(anios) if a % paso == 0]
        ax.set_xticks([j + 0.5 for j in tk])
        ax.set_xticklabels([anios[j] for j in tk], fontsize=7)
        ax.set_title("%s · %d ciudades" % (titulo, len(ciud)), fontsize=8.6)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.tick_params(length=0)
        resumen[serie] = {
            "ciudades": len(ciud),
            "anios": [min(anios), max(anios)],
            "celdas_utiles": int(p.flag_calidad.isin(config.FLAGS_UTILES).sum()),
            "celdas_con_dato": int(len(p)),
        }
    axs[-1].set_xlabel("Año", fontsize=8.6)
    hs = [mpatches.Patch(facecolor=c, edgecolor="white", label=l)
          for _k, c, l in FLAG_COL]
    hs.append(mpatches.Patch(facecolor=GRIS, edgecolor="white",
                             label="El año no existe en la serie"))
    axs[0].legend(handles=hs, fontsize=6.6, frameon=False, ncol=4,
                  loc="lower center", bbox_to_anchor=(0.5, 1.12))
    fig.savefig(fp + ".png")
    fig.savefig(fp + ".pdf")
    plt.close(fig)
    return resumen


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-gif", action="store_true")
    a = ap.parse_args()
    os.makedirs(FIGS, exist_ok=True)
    estilo()

    ciudades = config.ciudades_estudio(SERIE_HOM)
    print("universo homogeneo: %d ciudades" % len(ciudades))
    cen = centroides(ciudades)
    falta = [c for c in ciudades if c not in cen]
    if falta:
        print("  AVISO: sin aoi_fijo.gpkg, fuera del mapa: %s" % ", ".join(falta))
    ciudades = [c for c in ciudades if c in cen]
    if not ciudades:
        print("ninguna ciudad con centroide: no hay mapa que hacer")
        return 1

    pan = panel_anual(ciudades, SERIE_HOM)
    pan = pan[pan.ciudad.isin(cen)]
    # La rejilla ciudad x ano COMPLETA: si un ano no esta en el CSV de una
    # ciudad, tiene que salir como anillo hueco, no desaparecer del fotograma.
    anios = sorted(int(x) for x in pan.anio.unique())
    pan = (pan.set_index(["ciudad", "anio"])
           .reindex(pd.MultiIndex.from_product([ciudades, anios],
                                               names=["ciudad", "anio"]))
           .reset_index())

    v = pan.suhi.dropna()
    if v.empty:
        print("sin SUHI valido en la serie homogenea")
        return 1
    # Escala robusta: los percentiles 2/98, no el min/max, para que un ano
    # atipico no aplaste el contraste de los otros 41.
    vmin, vmax = float(np.percentile(v, 2)), float(np.percentile(v, 98))
    lim = limites(cen)
    print("anos %d-%d, escala %.2f a %.2f C, %d puntos con dato"
          % (anios[0], anios[-1], vmin, vmax, len(v)))

    oce = oceanos()
    if oce is None:
        print("  AVISO: sin indices_oceanicos.csv, el panel inferior va sin ONI")

    if not a.sin_gif:
        fp = os.path.join(FIGS, "timeline_suhi.gif")
        hace_gif(pan, cen, anios, vmin, vmax, lim, oce, fp)
        print("  %s (%.1f MB)" % (fp, os.path.getsize(fp) / 1e6))

    hoja_contactos(pan, cen, anios, vmin, vmax, lim,
                   os.path.join(FIGS, "fig_timeline_contactos"))
    print("  fig_timeline_contactos.png/.pdf")
    mapa_decadas(pan, cen, vmin, vmax, lim,
                 os.path.join(FIGS, "fig_timeline_decadas"))
    print("  fig_timeline_decadas.png/.pdf")
    inv = inventario(os.path.join(FIGS, "fig_timeline_inventario"))
    print("  fig_timeline_inventario.png/.pdf")

    pan.to_csv(os.path.join(FIGS, "timeline_suhi.csv"), index=False)
    doc = sello(
        "build_mapa_timeline.py", sys.argv,
        insumos=[os.path.join(D, c, SERIE_HOM) for c in ciudades] + [OCEANOS],
        parametros={
            "serie_animada": SERIE_HOM,
            "flags_utiles": list(config.FLAGS_UTILES),
            "n_ciudades": len(ciudades),
            "anios": [anios[0], anios[-1]],
            "escala_color_C": {"vmin": vmin, "vmax": vmax,
                               "regla": "percentiles 2 y 98 de toda la serie, "
                                        "FIJA en los 42 fotogramas"},
            "anos_sin_dato": "anillo gris hueco, nunca omitidos",
            "inventario": inv,
        })
    with open(os.path.join(FIGS, "timeline_suhi_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    print("  timeline_suhi.csv y timeline_suhi_FUENTES.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
