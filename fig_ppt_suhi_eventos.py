# -*- coding: utf-8 -*-
"""Lamina 2 del reporte PPT: SUHI diurna anual vs eventos climaticos, 1985-2025.

Regenera <OUTPUT>/figuras_paper/fig_ppt_suhi_eventos.png a partir de las series
anuales vigentes (<ciudad>/resumen_anual_mapbiomas.csv: la serie homogenea de
§9.1, NO la hibrida, que se retiro).

Eventos ENSO/sequia/inundacion/volcanico: catalogo config.CLIMATE_EVENTS.
"""
from __future__ import annotations
import os, csv
import numpy as np
from scipy import stats
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
OUT_PNG = os.path.join(ROOT, "figuras_paper", "fig_ppt_suhi_eventos.png")

Y0, Y1 = 1985, 2025
CITIES = [("pucallpa", "Pucallpa", "#2AA98B"),
          ("tarapoto", "Tarapoto", "#EFA429"),
          ("iquitos",  "Iquitos",  "#5D4EA8")]

# --- catalogo de eventos (copia verbatim de config.CLIMATE_EVENTS) -----------
CLIMATE_EVENTS = [
    dict(kind="el_nino", y0=1986, y1=1987, oni=+1.6),
    dict(kind="el_nino", y0=1991, y1=1992, oni=+1.7),
    dict(kind="el_nino", y0=1997, y1=1998, oni=+2.4),
    dict(kind="el_nino", y0=2002, y1=2003, oni=+1.3),
    dict(kind="el_nino", y0=2009, y1=2010, oni=+1.6),
    dict(kind="el_nino", y0=2015, y1=2016, oni=+2.6),
    dict(kind="el_nino", y0=2023, y1=2024, oni=+2.0),
    dict(kind="la_nina", y0=1988, y1=1989, oni=-1.9),
    dict(kind="la_nina", y0=1999, y1=2000, oni=-1.7),
    dict(kind="la_nina", y0=2007, y1=2008, oni=-1.6),
    dict(kind="la_nina", y0=2010, y1=2012, oni=-1.6),
    dict(kind="la_nina", y0=2020, y1=2022, oni=-1.3),
    dict(kind="sequia", y0=2005, y1=2005),
    dict(kind="sequia", y0=2010, y1=2010),
    dict(kind="sequia", y0=2016, y1=2016),
    dict(kind="sequia", y0=2023, y1=2024),
    dict(kind="inundacion", y0=2012, y1=2012),
    dict(kind="inundacion", y0=2015, y1=2015),
    dict(kind="inundacion", y0=2021, y1=2021),
    dict(kind="volcanico", y0=1991, y1=1993),
]

C_NINO, C_NINA = "#E9B7B7", "#B9CFE8"
C_SEQ, C_INU, C_PINA = "#A0522D", "#1F7A6E", "#6E6E6E"
BG = "#F7F7F5"

# --- escala temporal del eje x ----------------------------------------------
# El ano y ocupa [y-0.5, y+0.5]: la marca del eje es el CENTRO del ano (~1 julio),
# no su inicio. Una fecha dentro del ano y se situa en y - 0.5 + (dias transcurridos
# / 365).  Comprobacion: 1 ene 2010 -> 2009.500 ; 31 dic 2010 -> 2010.497.
def x_de_fecha(anio, dia_del_anio):
    return anio - 0.5 + (dia_del_anio - 1) / 365.0


# El Nino 2009-10 y La Nina 2010-12 comparten el ano 2010 en config.CLIMATE_EVENTS y
# se solapaban en un malva que no figura en la leyenda. Segun el ONI (NOAA CPC) la
# ultima temporada por encima de +0.5 fue MAM 2010 y la primera por debajo de -0.5 fue
# JJA 2010: la transicion cae entre mayo y junio de 2010. Se corta en el 1 de junio.
X_JUN_2010 = x_de_fecha(2010, 152)          # 1 jun 2010 -> x = 2009.914
BAND_EDGES = {
    ("el_nino", 2009, 2010): (2008.5, X_JUN_2010),   # ene 2009 - may 2010
    ("la_nina", 2010, 2012): (X_JUN_2010, 2012.5),   # jun 2010 - dic 2012
}

FUENTE = "\n".join([
    "Fuente de los datos — Temperatura superficial (LST) diurna: Landsat 5 TM, 7 ETM+, 8 OLI/TIRS y 9 OLI-2/TIRS-2, "
    "Collection 2 Nivel 2 (bandas térmicas ST_B6 / ST_B10, 30 m), procesadas en Google Earth Engine.",
    "Máscara urbana: MapBiomas Perú Colección 4 (clase 24, infraestructura urbana, 30 m) en TODOS los años "
    "1985–2025 — serie homogénea, sin cambio de fuente  ·  Bosque de referencia: Google Dynamic World V1 "
    "(TREES>0.7), fijo para todo el periodo.",
    "Fases El Niño / La Niña: Índice ONI v6 (NOAA CPC); 2010 se reparte en mayo/junio y 2025 queda verificado como "
    "neutral (3 temporadas bajo −0.5; el criterio oficial exige 5)  ·  Sequías, inundaciones y Pinatubo: catálogo "
    "del proyecto.",
    "Franja inferior — condiciones en el instante de cada paso del satélite: ERA5-Land horario (ECMWF / Copernicus C3S, "
    "~11 km) y CHIRPS v2.0 diario (Climate Hazards Center, UCSB, ~5.5 km).",
    "Cuenta cuántos de los 6 indicadores validados (T del aire, VPD, radiación solar, humedad del suelo, lluvia en 24 h "
    "y fracción de escenas con lluvia) están en su extremo de enfriamiento. Método y citas en "
    "METODOLOGIA_GEE_variante.md §11.2–11.5.",
])


# Serie de la lamina: MapBiomas homogenea 1985-2025 (§9.1). NO la hibrida:
# MapBiomas y Dynamic World son analisis paralelos y unirlos mete un salto de
# fuente en 2016 que contamina cualquier tendencia de expansion.
SERIE_CSV = "resumen_anual_mapbiomas.csv"


def load_city(slug):
    """Devuelve (anios, suhi, es_publicable) descartando anios sin dato valido."""
    fp = os.path.join(ROOT, slug, SERIE_CSV)
    yrs, val, pub = [], [], []
    for r in csv.DictReader(open(fp, encoding="utf-8")):
        y = int(r["anio"])
        if not (Y0 <= y <= Y1):
            continue
        flag = r.get("flag_calidad", "")
        if flag in ("descartado_cobertura", "sin_escenas_utiles"):
            continue
        try:
            v = float(r["SUHI_A_expansion_C"])
        except (TypeError, ValueError):
            continue
        if not np.isfinite(v):
            continue
        yrs.append(y); val.append(v); pub.append(flag == "publicable")
    return np.array(yrs), np.array(val), np.array(pub)


def trend(yrs, val):
    lr = stats.linregress(yrs, val)
    return lr.slope, lr.pvalue


def indicadores_frios():
    """Nº de indicadores meteorologicos en su extremo de enfriamiento, por ciudad-anio.

    Lo produce analiza_meteo_suhi.py a partir del contexto de cada escena (ERA5-Land
    y CHIRPS en el instante del paso). Sirve para leer si un anio bajo coincide con
    pases tomados en condiciones frias/humedas, en vez de con una senal urbana real.
    """
    fp = os.path.join(ROOT, "meteo_anual_multiciudad.csv")
    if not os.path.exists(fp):
        return {}
    out = {}
    for r in csv.DictReader(open(fp, encoding="utf-8")):
        n = r.get("n_indic_frios", "")
        if n not in ("", "None"):
            out[(r["ciudad"], int(r["anio"]))] = int(n)
    return out


def main():
    data = {slug: load_city(slug) for slug, _, _ in CITIES}

    ind = indicadores_frios()

    # Panel principal + franja inferior con la posible causa meteorologica del valor
    fig = plt.figure(figsize=(12.97, 6.0), dpi=200)
    gs = fig.add_gridspec(2, 1, height_ratios=[3.5, 1.0], hspace=0.10)
    ax = fig.add_subplot(gs[0])
    axm = fig.add_subplot(gs[1], sharex=ax)
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG); axm.set_facecolor(BG)

    # --- bandas de fase ENSO ------------------------------------------------
    # El forzamiento volcanico NO se pinta como banda: la SUHI es una resta
    # (urbano - bosque) y el velo de aerosol enfria ambas superficies, asi que el
    # efecto se cancela en primer orden. Queda solo la marca de la erupcion.
    for ev in CLIMATE_EVENTS:
        k = ev["kind"]
        if k not in ("el_nino", "la_nina"):
            continue
        xa, xb = BAND_EDGES.get((k, ev["y0"], ev["y1"]),
                                (ev["y0"] - 0.5, ev["y1"] + 0.5))
        ax.axvspan(max(xa, Y0 - 0.5), min(xb, Y1 + 0.5),
                   color=C_NINO if k == "el_nino" else C_NINA,
                   alpha=0.55, lw=0, zorder=0)

    # --- escala vertical ---------------------------------------------------
    ymax = max(v.max() for _, v, _ in data.values())
    ymin = min(v.min() for _, v, _ in data.values())
    top = ymax + 0.30 * (ymax - ymin)          # banda de marcadores de evento
    ax.set_ylim(ymin - 0.45, top + 0.55)

    # --- series ------------------------------------------------------------
    for slug, label, col in CITIES:
        yrs, val, pub = data[slug]
        ax.plot(yrs, val, color=col, lw=2.0, zorder=3, solid_capstyle="round")
        ax.scatter(yrs[pub], val[pub], s=26, color=col, zorder=4, lw=0)
        ax.scatter(yrs[~pub], val[~pub], s=30, facecolor=BG, edgecolor=col,
                   lw=1.6, zorder=4)                      # anio de calidad menor

    # Etiquetas del extremo derecho, separadas para que no se pisen: en 2025 las
    # tres series convergen (7.93 / 7.75 / 7.29) y los rotulos se solapaban.
    ends = sorted(((data[s][1][-1], lab, col) for s, lab, col in CITIES), reverse=True)
    gap = 0.058 * (ax.get_ylim()[1] - ax.get_ylim()[0])   # separacion minima
    y_lab = []
    for k, (v, _, _) in enumerate(ends):
        y_lab.append(v if k == 0 else min(v, y_lab[-1] - gap))
    for (v, lab, col), y in zip(ends, y_lab):
        # linea guia corta del ultimo punto hasta la etiqueta desplazada
        ax.plot([Y1, Y1 + 0.45], [v, y], color=col, lw=0.9, alpha=0.55,
                zorder=3, clip_on=False)
        ax.annotate(lab, xy=(Y1 + 0.45, y), xytext=(5, 0),
                    textcoords="offset points", color=col, fontsize=12.5,
                    fontweight="bold", va="center", annotation_clip=False)

    # --- marcadores de sequia / inundacion / Pinatubo ----------------------
    for ev in CLIMATE_EVENTS:
        if ev["kind"] == "sequia":
            for y in range(ev["y0"], ev["y1"] + 1):
                ax.plot(y, top, marker="v", ms=9, color=C_SEQ, zorder=5, clip_on=False)
        elif ev["kind"] == "inundacion":
            ax.plot(ev["y0"], top, marker="^", ms=9, color=C_INU, zorder=5, clip_on=False)
        elif ev["kind"] == "volcanico":
            ax.axvline(1991, color=C_PINA, ls=":", lw=1.4, zorder=2)
            ax.plot(1991, top, marker="*", ms=15, color=C_PINA, zorder=5, clip_on=False)

    # --- ejes / estetica ---------------------------------------------------
    ax.set_xlim(Y0 - 0.6, Y1 + 0.6)
    ax.set_ylabel("SUHI A \u00b7 urbano \u2212 bosque (\u00b0C)", fontsize=10.5)
    ax.set_title("SUHI diurna anual (mediana urbano \u2212 mediana bosque) \u2014 "
                 "Pucallpa, Tarapoto e Iquitos, 1985\u20132025",
                 fontsize=14, fontweight="bold", loc="left", pad=12)
    ax.grid(axis="y", color="#FFFFFF", lw=1.1, zorder=1)
    ax.set_axisbelow(True)
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#9A9A9A")
    ax.tick_params(labelsize=11, color="#9A9A9A", labelbottom=False, bottom=False)

    # --- franja inferior: posible causa meteorologica del valor de cada anio ---
    CMAP = plt.get_cmap("Blues")
    for fila, (slug, label, col) in enumerate(CITIES):
        y = len(CITIES) - 1 - fila
        for anio in range(Y0, Y1 + 1):
            n = ind.get((slug, anio))
            if n is None:
                continue                       # anio no publicable: sin diagnostico
            axm.add_patch(plt.Rectangle((anio - 0.42, y - 0.36), 0.84, 0.72,
                                        facecolor=CMAP(0.10 + 0.145 * n),
                                        edgecolor="none", zorder=2))
        axm.text(Y0 - 0.9, y, label, ha="right", va="center", fontsize=9.5,
                 color=col, fontweight="bold")
    axm.set_ylim(-0.65, len(CITIES) - 0.35)
    axm.set_yticks([])
    axm.set_xticks(list(range(1985, 2026, 5)) + [2025])
    axm.tick_params(labelsize=11, color="#9A9A9A")
    for s in ("top", "right", "left"):
        axm.spines[s].set_visible(False)
    axm.spines["bottom"].set_color("#9A9A9A")
    axm.set_title("Posible causa del valor — indicadores de enfriamiento en las condiciones de cada paso",
                  fontsize=9.5, color="#57686C", loc="left", pad=6)

    # escala de la franja, arriba a la derecha en coordenadas del eje
    axm.text(0.792, 1.16, "ninguno", transform=axm.transAxes, ha="right", va="center",
             fontsize=8, color="#57686C")
    for k in range(7):
        axm.add_patch(plt.Rectangle((0.80 + k * 0.0235, 1.10), 0.021, 0.12,
                                    transform=axm.transAxes, facecolor=CMAP(0.10 + 0.145 * k),
                                    edgecolor="none", clip_on=False, zorder=3))
    axm.text(0.975, 1.16, "los 6", transform=axm.transAxes, ha="left", va="center",
             fontsize=8, color="#57686C")

    handles = [
        Patch(facecolor=C_NINO, alpha=0.55, label="El Ni\u00f1o (ONI+)"),
        Patch(facecolor=C_NINA, alpha=0.55, label="La Ni\u00f1a (ONI\u2212)"),
        Line2D([], [], ls="", marker="v", ms=8, color=C_SEQ, label="Sequ\u00eda amaz\u00f3nica"),
        Line2D([], [], ls="", marker="^", ms=8, color=C_INU, label="Inundaci\u00f3n r\u00e9cord"),
        Line2D([], [], ls="", marker="*", ms=13, color=C_PINA, label="Erupci\u00f3n Pinatubo"),
        Line2D([], [], ls="", marker="o", ms=7, mfc=BG, mec="#6E6E6E", mew=1.5,
               label="A\u00f1o de menor calidad (no publicable)"),
    ]
    leg = ax.legend(handles=handles, loc="upper left", fontsize=10.5,
                    frameon=False, handlelength=1.6, labelspacing=0.42, ncol=2,
                    columnspacing=1.6)
    leg.set_zorder(6)

    fig.text(0.006, 0.010, FUENTE, fontsize=7.0, color="#5A5A5A", ha="left", va="bottom",
             linespacing=1.45)
    fig.subplots_adjust(left=0.075, right=0.905, top=0.925, bottom=0.215)
    fig.savefig(OUT_PNG, dpi=200, facecolor=BG)
    plt.close(fig)

    print("figura:", OUT_PNG)
    for slug, label, _ in CITIES:
        yrs, val, pub = data[slug]
        s, p = trend(yrs, val)
        sp, pp = trend(yrs[pub], val[pub])
        print(f"{label:9s} n={len(yrs):2d} tendencia={s:+.3f} C/anio p={p:.2g} | "
              f"solo publicables n={pub.sum():2d} {sp:+.3f} p={pp:.2g} | "
              f"{yrs[0]}={val[0]:.2f} {yrs[-1]}={val[-1]:.2f}")

    # ENSO: comparacion de fases sobre las 3 ciudades (anomalia por ciudad)
    an, ph = [], []
    for slug, _, _ in CITIES:
        yrs, val, pub = data[slug]
        med = np.median(val[pub])
        for y, v in zip(yrs, val):
            k = "neutral"          # misma regla que las bandas: fase que contiene el ano
            for ev in CLIMATE_EVENTS:
                if ev["kind"] not in ("el_nino", "la_nina"):
                    continue
                xa, xb = BAND_EDGES.get((ev["kind"], ev["y0"], ev["y1"]),
                                        (ev["y0"] - 0.5, ev["y1"] + 0.5))
                if xa <= y < xb:
                    k = ev["kind"]
            an.append(v - med); ph.append(k)
    an, ph = np.array(an), np.array(ph)
    g = {k: an[ph == k] for k in ("el_nino", "neutral", "la_nina")}
    H, pk = stats.kruskal(*g.values())
    print("ENSO medianas anomalia (C):",
          {k: round(float(np.median(v)), 3) for k, v in g.items()},
          f"Kruskal H={H:.2f} p={pk:.3f}")
    # anio mas frio de cada ciudad
    for slug, label, _ in CITIES:
        yrs, val, pub = data[slug]
        i = int(np.argmin(val))
        print(f"  minimo {label}: {yrs[i]} = {val[i]:.2f} C")


if __name__ == "__main__":
    main()
