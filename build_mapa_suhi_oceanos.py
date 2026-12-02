# -*- coding: utf-8 -*-
"""El mapa de intensidad del SUHI, con el Atlantico y la humedad encima.

QUE ANADE AL MAPA QUE YA HABIA
------------------------------
`fig_paper_suhi.py:fig_mapa` dibuja un mapa de puntos: cada ciudad en su
longitud y latitud, con el color segun su SUHI diurno. Este script mantiene
EXACTAMENTE ese estilo -misma proyeccion de puntos, misma manera de
desplazar las etiquetas, misma escala secuencial para magnitud y divergente
para polaridad, 300 dpi y PDF vectorial- y le anade dos paneles mas:

  (a) intensidad del SUHI          lo que ya habia, recalculado desde la serie
                                   homogenea de MapBiomas y los anos validos
  (b) sensibilidad al Atlantico    pendiente del SUHI de cada ciudad frente al
                                   gradiente meridional del Atlantico
                                   (TNA-TSA), en °C por desviacion tipica
  (c) sensibilidad a la humedad    lo mismo frente al VPD de la cuenca en
                                   estacion seca

Las dos sensibilidades son bivariadas a proposito: el mapa tiene que poder
leerse, y un coeficiente parcial de un modelo de siete predictores no es
legible en un punto de color. El modelo completo esta en
`build_modelo_conjunto_oceanos.py`; esto es su cara espacial.

COMO SE MARCA LO QUE NO ES SIGNIFICATIVO
----------------------------------------
Las ciudades cuya pendiente NO sobrevive a Benjamini-Hochberg al 10 % entre
ciudades se dibujan con el borde gris y fino, y las que si, con borde negro y
grueso. No se omiten ni se blanquean: un mapa en el que solo aparecen las
ciudades significativas es un mapa que miente por seleccion. La leyenda lo dice.

Las coordenadas salen del centroide del `aoi_fijo.gpkg` de cada ciudad, no de
una tabla escrita a mano: si manana se reajusta un AOI, el mapa se mueve con el.

Salidas:
  figuras_oceanos/fig_mapa_suhi_oceanos.png / .pdf
  figuras_oceanos/fig_dispersion_oceanos.png / .pdf
  mapa_suhi_oceanos.csv           los numeros de cada punto del mapa
  mapa_suhi_oceanos_FUENTES.json  procedencia

Uso:
  python build_mapa_suhi_oceanos.py [--salida <dir>]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt                              # noqa: E402

import config                                                # noqa: E402
from procedencia import sello                                # noqa: E402

D = config.OUTPUT_DIR
FIGS = os.path.join(D, "figuras_oceanos")
PANEL = os.path.join(D, "modelo_conjunto_panel.csv")
SERIE_REF = "resumen_anual_mapbiomas.csv"

# El mismo vocabulario de subregiones y los mismos colores Okabe-Ito que
# fig_paper_suhi.py, para que las dos figuras se puedan poner juntas.
SUBREG_COL = {"loreto_ucayali": "#0072B2", "selva_sur": "#D55E00",
              "selva_alta_norte": "#009E73", "selva_alta_central": "#E69F00"}
SUBREG_LAB = {"loreto_ucayali": "Llanura amazónica", "selva_sur": "Selva sur",
              "selva_alta_norte": "Selva alta norte",
              "selva_alta_central": "Selva alta central"}
NOMBRE = {"puerto_maldonado": "Pto. Maldonado",
          "nueva_cajamarca": "N. Cajamarca", "tingo_maria": "Tingo María",
          "la_merced": "La Merced"}
# Desplazamiento de etiqueta (dx, dy en puntos, alineacion), igual que en
# fig_paper_suhi.py: con doce ciudades y cuatro casi encimadas en San Martin,
# dejar que matplotlib las coloque produce un amontonamiento ilegible.
LBLOFF = {
    "iquitos": (10, 0, "left"), "pucallpa": (10, -2, "left"),
    "yurimaguas": (12, 9, "left"),
    "puerto_maldonado": (-10, -12, "right"),
    "tarapoto": (20, -14, "left"), "moyobamba": (-2, -24, "center"),
    "rioja": (-14, 2, "right"), "nueva_cajamarca": (-16, 15, "right"),
    "satipo": (12, -4, "left"), "tocache": (12, 4, "left"),
    "la_merced": (-6, 14, "center"), "tingo_maria": (12, -2, "left"),
}
# (columna del panel, nombre largo para el eje, cola del titulo del panel)
PREDS = [("grad_atl_mjja_z", "gradiente del Atlántico (TNA−TSA)",
          "al Atlántico"),
         ("vpd_cuenca_z", "VPD de la cuenca amazónica (estación seca)",
          "a la humedad del bosque")]


def nm(c):
    return NOMBRE.get(c, c.replace("_", " ").capitalize())


def centroides(ciudades):
    """Centroide del AOI de cada ciudad, en grados. De disco, no cableado."""
    import geopandas as gpd
    out = {}
    for c in ciudades:
        fp = os.path.join(config.INTERIM_DIR, c, "aoi_fijo.gpkg")
        if not os.path.isfile(fp):
            continue
        g = gpd.read_file(fp, engine="pyogrio").to_crs(4326)
        p = g.geometry.union_all().centroid
        out[c] = (float(p.x), float(p.y))
    return out


def intensidad(ciudades):
    """SUHI mediano de cada ciudad sobre los anos validos de la serie homogenea."""
    filas = []
    for c in ciudades:
        fp = os.path.join(D, c, SERIE_REF)
        if not os.path.isfile(fp):
            continue
        d = pd.read_csv(fp)
        if "flag_calidad" not in d.columns:
            continue
        d = d[d.flag_calidad.isin(config.FLAGS_UTILES)]
        v = pd.to_numeric(d.SUHI_A_expansion_C, errors="coerce").dropna()
        if v.empty:
            continue
        filas.append({"ciudad": c, "suhi_mediano_C": float(v.median()),
                      "n_anios": int(len(v)),
                      "subregion": config.CITY_SUBREGION.get(
                          c, config.DEFAULT_SUBREGION)})
    return pd.DataFrame(filas)


def sensibilidades(panel):
    """Pendiente bivariada del SUHI de cada ciudad frente a cada predictor.

    Sobre la anomalia sin tendencia que ya trae el panel, de modo que la
    pendiente no recoge el calentamiento de fondo compartido.
    """
    filas = []
    for c, g in panel.groupby("ciudad"):
        f = {"ciudad": c}
        for v, _, _ in PREDS:
            if v not in g.columns:
                continue
            w = g[["suhi_an", v]].dropna()
            if len(w) < 12:
                f[f"b_{v}"] = np.nan
                f[f"p_{v}"] = np.nan
                f[f"n_{v}"] = len(w)
                continue
            r = sm.OLS(w.suhi_an.to_numpy(float),
                       sm.add_constant(w[v].to_numpy(float))).fit()
            f[f"b_{v}"] = float(r.params[1])
            f[f"p_{v}"] = float(r.pvalues[1])
            f[f"n_{v}"] = int(len(w))
        filas.append(f)
    d = pd.DataFrame(filas)
    # Benjamini-Hochberg al 10 % por predictor, entre ciudades. Es el mismo
    # procedimiento que uso build_enso_stats.py, para que los dos resultados
    # sean comparables.
    for v, _, _ in PREDS:
        col = f"p_{v}"
        if col not in d.columns:
            continue
        o = d[d[col].notna()].sort_values(col).reset_index()
        o["umbral"] = (o.index + 1) / max(len(o), 1) * 0.10
        o["sig"] = o[col] <= o.umbral
        if o.sig.any():
            corte = o.index[o.sig].max()
            o.loc[o.index > corte, "sig"] = False
        d[f"sig_BH10_{v}"] = d.ciudad.map(dict(zip(o.ciudad, o.sig)))
    return d


def estilo():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#444444", "axes.linewidth": 0.8,
        "axes.titlesize": 10, "axes.titleweight": "bold",
        "xtick.color": "#444444", "ytick.color": "#444444",
        "text.color": "#222222", "axes.labelcolor": "#222222",
        "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight"})


def panel_mapa(ax, d, col, cmap, vmin, vmax, titulo, cb_label, sig_col=None,
               etiqueta_valor="{:.1f}", lim=None):
    q = d[d[col].notna()]
    bordes = ["#111111" if (sig_col and bool(x.get(sig_col)))
              else "#BBBBBB" for _, x in q.iterrows()]
    anchos = [1.5 if (sig_col and bool(x.get(sig_col))) else 0.5
              for _, x in q.iterrows()]
    sc = ax.scatter(q.lon, q.lat, c=q[col], s=115, cmap=cmap, vmin=vmin,
                    vmax=vmax, edgecolor=bordes, linewidth=anchos, zorder=3)
    for _, x in q.iterrows():
        dx, dy, ha = LBLOFF.get(x.ciudad, (10, 0, "left"))
        ax.annotate(f"{nm(x.ciudad)} ({etiqueta_valor.format(x[col])})",
                    (x.lon, x.lat), textcoords="offset points",
                    xytext=(dx, dy), fontsize=5.8, va="center", ha=ha,
                    color="#222222",
                    arrowprops=dict(arrowstyle="-", lw=0.4, color="#AAAAAA",
                                    shrinkA=0, shrinkB=4))
    ax.set_xlabel("Longitud (°)")
    ax.set_title(titulo)
    if lim:
        # Los limites se FIJAN y es el RECUADRO el que se ajusta para cuadrar
        # la proporcion. Con el ajuste por datos, que es lo natural de
        # escribir, matplotlib estira o encoge los LIMITES, y con tres paneles
        # compartiendo el eje y acababa recortando Puerto Maldonado por el este
        # y las tres de San Martin por el oeste: cuatro de doce ciudades
        # desaparecian del mapa sin aviso ninguno.
        ax.set_xlim(lim[0], lim[1])
        ax.set_ylim(lim[2], lim[3])
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, color="#EEEEEE", linewidth=0.6, zorder=0)
    cb = plt.gcf().colorbar(sc, ax=ax, shrink=0.52, pad=0.02)
    cb.set_label(cb_label, fontsize=7.4)
    cb.outline.set_linewidth(0.5)
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=D)
    a = ap.parse_args()
    os.makedirs(FIGS, exist_ok=True)
    estilo()

    if not os.path.isfile(PANEL):
        print(f"ERROR: falta {PANEL}. Corre primero "
              "build_modelo_conjunto_oceanos.py")
        return 2
    panel = pd.read_csv(PANEL)
    ciudades = sorted(panel.ciudad.unique())
    print(f"{len(ciudades)} ciudades · {len(panel)} filas ciudad-año")

    d = intensidad(ciudades)
    cen = centroides(ciudades)
    d["lon"] = d.ciudad.map(lambda c: cen.get(c, (np.nan, np.nan))[0])
    d["lat"] = d.ciudad.map(lambda c: cen.get(c, (np.nan, np.nan))[1])
    sin_coord = d[d.lon.isna()].ciudad.tolist()
    if sin_coord:
        print(f"  AVISO: sin aoi_fijo.gpkg, fuera del mapa: {sin_coord}")
    d = d.merge(sensibilidades(panel), on="ciudad", how="left")
    d = d.dropna(subset=["lon"])

    fp = os.path.join(a.salida, "mapa_suhi_oceanos.csv")
    d.round(5).to_csv(fp, index=False, encoding="utf-8")
    print(f"\n{'ciudad':18} {'SUHI':>6} "
          + " ".join(f"{et:>26}" for _, _, et in PREDS))
    for _, x in d.sort_values("suhi_mediano_C", ascending=False).iterrows():
        tro = []
        for v, _, _ in PREDS:
            b, p = x.get(f"b_{v}"), x.get(f"p_{v}")
            s = "si" if x.get(f"sig_BH10_{v}") else "no"
            tro.append(f"{b:+8.3f} p={p:6.4f} BH:{s:>2}"
                       if pd.notna(b) else f"{'sin serie':>26}")
        print(f"{x.ciudad:18} {x.suhi_mediano_C:6.2f} " + " ".join(tro))
    for v, nom, _ in PREDS:
        n = int(d.get(f"sig_BH10_{v}", pd.Series(dtype=bool)).fillna(False)
                .sum())
        print(f"  {nom}: {n} de {len(d)} ciudades con pendiente significativa "
              "tras BH al 10 %")

    # ---------------------------------------------- figura de mapas
    # Margen del 12 % del rango, para que las etiquetas quepan dentro.
    mx = (d.lon.max() - d.lon.min()) * 0.20 + 0.3
    my = (d.lat.max() - d.lat.min()) * 0.12 + 0.3
    lim = (d.lon.min() - mx, d.lon.max() + mx,
           d.lat.min() - my, d.lat.max() + my)
    fig, axs = plt.subplots(1, 3, figsize=(14.5, 6.4), sharey=True)
    panel_mapa(axs[0], d, "suhi_mediano_C", "YlOrRd",
               float(np.floor(d.suhi_mediano_C.min())),
               float(np.ceil(d.suhi_mediano_C.max())),
               "(a) Intensidad de la SUHI",
               "SUHI diurna Landsat 30 m, mediana de años válidos (°C)",
               lim=lim)
    axs[0].set_ylabel("Latitud (°)")
    for k, (v, nom, et) in enumerate(PREDS, start=1):
        col = f"b_{v}"
        if col not in d.columns or d[col].isna().all():
            axs[k].text(.5, .5, f"sin datos: sensibilidad {et}", ha="center",
                        transform=axs[k].transAxes, color="#888888")
            axs[k].axis("off")
            continue
        # OJO: `vlim` es el limite de COLOR y `lim` el geografico. Llamar a los
        # dos igual pisaba el segundo y dejaba el mapa sin extension fijada.
        vlim = float(np.nanmax(np.abs(d[col]))) or 1.0
        panel_mapa(axs[k], d, col, "RdBu_r", -vlim, vlim,
                   f"({'bc'[k - 1]}) Sensibilidad {et}",
                   f"°C de SUHI por σ de\n{nom}",
                   sig_col=f"sig_BH10_{v}", etiqueta_valor="{:+.2f}",
                   lim=lim)
    fig.suptitle("La isla de calor de las ciudades amazónicas del Perú y su "
                 "respuesta al Atlántico y al agua del bosque",
                 fontsize=11.5, x=.01, ha="left")
    fig.text(.01, .005, "Borde negro y grueso: pendiente significativa tras "
             "Benjamini-Hochberg al 10 % entre ciudades. Borde gris y fino: "
             "no significativa — se dibuja igual, para no seleccionar el mapa. "
             "Rojo: el SUHI se ensancha cuando el predictor sube. "
             "La respuesta es la anomalía de SUHI sin tendencia.",
             fontsize=6, color="#888888")
    fig.tight_layout(rect=(0, .02, 1, .95))
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIGS, f"fig_mapa_suhi_oceanos.{ext}"))
    plt.close(fig)

    # ---------------------------------------------- figura de dispersion
    fig, axs = plt.subplots(1, len(PREDS), figsize=(5.4 * len(PREDS), 4.3),
                            sharey=True, squeeze=False)
    res_disp = {}
    for k, (v, nom, et) in enumerate(PREDS):
        ax = axs[0][k]
        if v not in panel.columns:
            ax.axis("off")
            continue
        for sr, col in SUBREG_COL.items():
            q = panel[(panel.subregion == sr)][[v, "suhi_an"]].dropna()
            if q.empty:
                continue
            ax.scatter(q[v], q.suhi_an, s=12, alpha=.42, color=col,
                       label=SUBREG_LAB.get(sr, sr), edgecolor="none")
            if len(q) > 15:
                b, a0 = np.polyfit(q[v], q.suhi_an, 1)
                xs = np.linspace(q[v].min(), q[v].max(), 20)
                ax.plot(xs, a0 + b * xs, color=col, lw=2)
        q = panel[[v, "suhi_an"]].dropna()
        rho, p = stats.spearmanr(q[v], q.suhi_an)
        # n honesto: anos, no filas (el predictor es anual)
        na = panel.loc[q.index, "anio"].nunique()
        t = rho * np.sqrt(max(na - 2, 1) / max(1 - rho ** 2, 1e-9))
        p_an = float(2 * stats.t.sf(abs(t), max(na - 2, 1)))
        res_disp[v] = {"rho": round(float(rho), 4),
                       "p_con_n_de_anos": round(p_an, 5),
                       "n_filas": int(len(q)), "n_anios": int(na)}
        ax.axhline(0, color="k", lw=.7)
        ax.axvline(0, color="#888", lw=.6, ls=":")
        ax.set_xlabel(f"{nom}\n(σ, sin tendencia)")
        ax.set_title(f"SUHI frente {et}\nρ = {rho:+.3f}, p = {p_an:.3f} "
                     f"(n = {na} años)")
    axs[0][0].set_ylabel("anomalía de SUHI sin tendencia (°C)")
    axs[0][0].legend(frameon=False, fontsize=7.4)
    fig.text(.01, -.02, "El p usa el número de AÑOS y no de filas: el "
             "predictor vale lo mismo para todas las ciudades de un año, así "
             "que las filas no son observaciones independientes de él.",
             fontsize=6, color="#888888")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIGS, f"fig_dispersion_oceanos.{ext}"))
    plt.close(fig)

    doc = {"producto": "mapa_suhi_oceanos",
           "descripcion": "mapa de intensidad del SUHI con paneles de "
                          "sensibilidad al Atlantico y a la humedad del bosque",
           "estilo": "el de fig_paper_suhi.py:fig_mapa (puntos por ciudad, "
                     "Okabe-Ito por subregion, secuencial para magnitud y "
                     "divergente para polaridad, 300 dpi + PDF)",
           "coordenadas": "centroide de INTERIM_DIR/<ciudad>/aoi_fijo.gpkg",
           "intensidad": f"mediana de SUHI_A_expansion_C en {SERIE_REF} sobre "
                         f"los anos con flag {config.FLAGS_UTILES}",
           "sensibilidad": "pendiente OLS bivariada de la anomalia de SUHI sin "
                           "tendencia frente al predictor estandarizado, con "
                           "Benjamini-Hochberg al 10 % entre ciudades",
           "correlaciones_panel": res_disp,
           "ciudades_sin_coordenada": sin_coord,
           "salidas": ["figuras_oceanos/fig_mapa_suhi_oceanos.png/.pdf",
                       "figuras_oceanos/fig_dispersion_oceanos.png/.pdf",
                       "mapa_suhi_oceanos.csv"]}
    doc.update(sello("build_mapa_suhi_oceanos.py", argv=sys.argv,
                     insumos=[PANEL],
                     parametros={"predictores": [v for v, _, _ in PREDS],
                                 "serie": SERIE_REF,
                                 "flags": list(config.FLAGS_UTILES)}))
    with open(os.path.join(a.salida, "mapa_suhi_oceanos_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(f"\n-> {FIGS}\n-> {fp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
