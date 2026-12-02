# -*- coding: utf-8 -*-
"""Los dos oceanos que secan la Amazonia, y lo que le hacen al SUHI.

POR QUE ESTE ANALISIS SUSTITUYE AL ANTERIOR
--------------------------------------------
El analisis ENSO del proyecto clasifica cada ano solo por el ONI, el indice
del Pacifico. Eso mete en el grupo "neutro" las dos sequias amazonicas mas
severas que NO fueron de El Nino:

  2005  sequia extrema sin El Nino, causada por el calentamiento anomalo del
        Atlantico tropical norte, que desplaza la ZCIT al norte (Marengo et
        al. 2008; Zeng et al. 2008).
  2024  segunda fase de la sequia historica, de nuevo por el Atlantico.

Y degrada 2010, que empezo con El Nino y se agravo con un Atlantico aun mas
calido que el de 2005 (Marengo et al. 2011).

Clasificar por un solo oceano no es un detalle: mete anos de sequia severa en
el grupo de control y diluye justo el contraste que se quiere medir. Los dos
mecanismos son distintos y dejan huellas espaciales distintas: el Pacifico
actua por la circulacion de Walker (este-oeste) y el Atlantico por la
migracion norte-sur de la ZCIT.

LO QUE HACE ESTE SCRIPT
-----------------------
1. Clasifica cada ano por los DOS oceanos: ONI de DEF (el pico de El Nino
   precede a la estacion seca amazonica) y TNA de MAM-JJA (cuando el Atlantico
   manda sobre la estacion seca).
2. Cruza con la serie anual de SUHI, LST impermeable y LST de bosque.
3. Separa por subregion natural, que es donde el efecto aparece.
4. Analiza por decadas.
5. Mide que pasa en los anos de sequia extrema documentados.
6. Saca las figuras para la presentacion.

FUENTES DE LOS INDICES
----------------------
NOAA PSL Climate Indices, ficheros mensuales descargados a
`data/fuentes/clima/`:
  oni.data  Oceanic Nino Index (Pacifico ecuatorial, region Nino 3.4)
  tna.data  Tropical Northern Atlantic index (Enfield et al. 1999)
  amon.us.data  Atlantic Multidecadal Oscillation, de contexto

Uso:
  python build_enso_atlantico.py [--salida <dir>]
"""
import argparse
import json
import os
import sys

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt                              # noqa: E402

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")
PRODUCTOS = os.path.dirname(DATA.rstrip("\\/"))

# Umbrales. El del ONI es el oficial de la NOAA. El del TNA es el percentil 75
# de 1985-2025, que se calcula abajo y se declara en la salida.
ONI_UMBRAL = 0.5

# Anos de sequia amazonica documentados en la literatura, con su motor.
SEQUIAS = {
    1983: ("Pacífico", "fuerte"), 1998: ("Pacífico", "extrema"),
    2005: ("Atlántico", "extrema"), 2010: ("ambos", "extrema"),
    2016: ("Pacífico", "extrema"), 2023: ("ambos", "histórica"),
    2024: ("Atlántico", "histórica"),
}

SUBREG = {
    "Selva Baja": ["iquitos", "pucallpa", "yurimaguas", "puerto_maldonado"],
    "Selva Alta": ["tarapoto", "moyobamba", "tingo_maria", "nueva_cajamarca",
                   "la_merced", "satipo", "rioja", "tocache"],
}
# Jaen, Bagua Grande y Chachapoyas NO entran: caen en region natural Sierra,
# no cumplen C1 y su bioma de referencia es otro (bosque seco del Maranon y
# andino). Promediarlas con las amazonicas daria una cifra sin significado
# fisico. Se excluyen de todo este analisis por decision del 2026-11-18.
FUERA_C1 = []

COL = {"Selva Baja": "#1b7837", "Selva Alta": "#7fbc41",
       "fuera de C1": "#999999"}
COL_OCE = {"ninguno": "#bdbdbd", "Pacífico": "#d73027",
           "Atlántico": "#4575b4", "ambos": "#762a83"}


def lee_indice(fp):
    """Lee un fichero mensual de NOAA PSL -> DataFrame anio x mes."""
    filas = []
    with open(fp, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            p = ln.split()
            if len(p) == 13 and p[0].isdigit() and len(p[0]) == 4:
                v = [float(x) for x in p[1:]]
                filas.append([int(p[0])] + [np.nan if x <= -99 else x
                                            for x in v])
    d = pd.DataFrame(filas, columns=["anio"] + list(range(1, 13)))
    return d.set_index("anio")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=os.path.join(DATA, "ppt_enso"))
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    clima = os.path.join(DATA, "fuentes", "clima")

    # ------------------------------------------------ 1. los dos indices
    oni = lee_indice(os.path.join(clima, "oni.data"))
    tna = lee_indice(os.path.join(clima, "tna.data"))
    anios = list(range(1985, 2026))
    # ONI de diciembre-enero-febrero: el pico de El Nino precede a la estacion
    # seca amazonica del ano siguiente.
    oni_def = {y: np.nanmean([oni.loc[y - 1, 12] if y - 1 in oni.index
                              else np.nan,
                              oni.loc[y, 1] if y in oni.index else np.nan,
                              oni.loc[y, 2] if y in oni.index else np.nan])
               for y in anios}
    # TNA de marzo a agosto: cuando el Atlantico gobierna la estacion seca.
    tna_mjja = {y: np.nanmean([tna.loc[y, m] for m in (3, 4, 5, 6, 7, 8)])
                if y in tna.index else np.nan for y in anios}
    tna_u = float(np.nanpercentile(list(tna_mjja.values()), 75))

    clasif = []
    for y in anios:
        p = oni_def[y] >= ONI_UMBRAL
        at = tna_mjja[y] >= tna_u
        g = ("ambos" if p and at else "Pacífico" if p
             else "Atlántico" if at else "ninguno")
        clasif.append({"anio": y, "oni_def": round(oni_def[y], 2),
                       "tna_mjja": round(tna_mjja[y], 3), "grupo": g,
                       "sequia": SEQUIAS.get(y, ("", ""))[1],
                       "motor_literatura": SEQUIAS.get(y, ("", ""))[0]})
    cl = pd.DataFrame(clasif)
    cl.to_csv(os.path.join(a.salida, "clasificacion_anios.csv"), index=False,
              encoding="utf-8")
    print(f"Umbral TNA (p75 de 1985-2025): {tna_u:+.3f} C")
    print(cl.grupo.value_counts().to_string())
    print("\nAnos de sequia documentada y como los clasifica cada indice:")
    print(cl[cl.sequia != ""].to_string(index=False))

    # ------------------------------------------------ 2. la serie de SUHI
    s = pd.read_csv(os.path.join(PRODUCTOS,
                                 "descomposicion_suhi_multiciudad.csv"))
    s = s[s.serie == "mapbiomas"].copy()
    sub = {c: k for k, v in SUBREG.items() for c in v}
    s["subregion"] = s.ciudad.map(sub).fillna(
        s.ciudad.map(lambda c: "fuera de C1" if c in FUERA_C1 else np.nan))
    s = s.dropna(subset=["subregion"])
    s = s.merge(cl, on="anio", how="left")
    # Anomalia de cada ciudad respecto de su propia media. Y SIN SU TENDENCIA:
    # el SUHI sube desde 1985 y el TNA tambien, asi que comparar grupos con
    # anomalias en bruto premia a los grupos cuyos anos son mas recientes. Los
    # anos de Atlantico calido lo son, de modo que sin quitar la tendencia el
    # contraste mide en parte el calentamiento de fondo y no el efecto
    # oceanico. Se guardan las dos versiones para poder ensenar la diferencia.
    def sin_tendencia(g, col):
        y = g.anio.to_numpy(float)
        v = g[col].to_numpy(float)
        m = np.isfinite(v)
        if m.sum() < 10:
            return pd.Series(v - np.nanmean(v), index=g.index)
        b, a0 = np.polyfit(y[m], v[m], 1)
        return pd.Series(v - (a0 + b * y), index=g.index)

    for c in ("SUHI_C", "LST_impermeable_C", "LST_bosque_C"):
        s[c + "_bruto_an"] = s[c] - s.groupby("ciudad")[c].transform("mean")
        s[c + "_an"] = pd.concat(
            [sin_tendencia(g, c) for _, g in s.groupby("ciudad")]
        ).sort_index()
    tend = (s.groupby("ciudad")
            .apply(lambda g: np.polyfit(g.anio, g.SUHI_C, 1)[0] * 10,
                   include_groups=False))
    print(f"\nTendencia del SUHI (C/decada): mediana "
          f"{tend.median():+.3f}, rango [{tend.min():+.2f}, "
          f"{tend.max():+.2f}]")
    s.to_csv(os.path.join(a.salida, "serie_suhi_oceanos.csv"), index=False,
             encoding="utf-8")
    print(f"\nSerie: {len(s)} filas ciudad-ano, "
          f"{s.ciudad.nunique()} ciudades, {s.anio.min()}-{s.anio.max()}")

    res = {"umbral_tna_p75": round(tna_u, 3), "umbral_oni": ONI_UMBRAL,
           "n_filas": int(len(s))}

    # ------------------------------------------------ 3. por oceano y subregion
    print("\n" + "=" * 72)
    print("ANOMALIA DE SUHI POR GRUPO OCEANICO Y SUBREGION (C)")
    print("=" * 72)
    piv = s.pivot_table(index="grupo", columns="subregion",
                        values="SUHI_C_an", aggfunc=["mean", "count"])
    print(piv.round(3).to_string())
    res["suhi_an_por_grupo"] = {}
    for g in ("ninguno", "Pacífico", "Atlántico", "ambos"):
        res["suhi_an_por_grupo"][g] = {}
        for sr in ("Selva Baja", "Selva Alta"):
            v = s[(s.grupo == g) & (s.subregion == sr)]["SUHI_C_an"]
            res["suhi_an_por_grupo"][g][sr] = {
                "media": round(float(v.mean()), 3), "n": int(len(v))}

    print("\nContraste 'con sequia oceanica' vs 'ninguno', por subregion:")
    res["contraste_sequia"] = {}
    for sr in ("Selva Baja", "Selva Alta", "fuera de C1"):
        q = s[s.subregion == sr]
        con = q[q.grupo != "ninguno"]["SUHI_C_an"].dropna()
        sin = q[q.grupo == "ninguno"]["SUHI_C_an"].dropna()
        if len(con) < 5 or len(sin) < 5:
            continue
        u, p = stats.mannwhitneyu(con, sin, alternative="two-sided")
        d = (con.mean() - sin.mean()) / np.sqrt(
            (con.var(ddof=1) + sin.var(ddof=1)) / 2)
        print(f"  {sr:13} con {con.mean():+.3f} (n={len(con)})  "
              f"sin {sin.mean():+.3f} (n={len(sin)})  "
              f"dif {con.mean() - sin.mean():+.3f} C  p={p:.4f}  d={d:+.2f}")
        res["contraste_sequia"][sr] = {
            "con": round(float(con.mean()), 3),
            "sin": round(float(sin.mean()), 3),
            "diferencia": round(float(con.mean() - sin.mean()), 3),
            "p": round(float(p), 4), "cohen_d": round(float(d), 2),
            "n_con": int(len(con)), "n_sin": int(len(sin))}

    # ------------------------------------------------ 4. por decadas
    print("\n" + "=" * 72)
    print("POR DECADAS: SUHI medio (C)")
    print("=" * 72)
    s["decada"] = (s.anio // 10) * 10
    dec = s.pivot_table(index="decada", columns="subregion", values="SUHI_C",
                        aggfunc=["mean", "count"])
    print(dec.round(2).to_string())
    dec.to_csv(os.path.join(a.salida, "suhi_por_decada.csv"))
    res["por_decada"] = {
        str(int(k)): {sr: round(float(v), 3) for sr, v in row.items()}
        for k, row in s.pivot_table(index="decada", columns="subregion",
                                    values="SUHI_C", aggfunc="mean").iterrows()}

    # ------------------------------------------------ 5. anos de sequia
    print("\n" + "=" * 72)
    print("LOS ANOS DE SEQUIA DOCUMENTADA (anomalias, C)")
    print("=" * 72)
    filas = []
    for y, (motor, sev) in sorted(SEQUIAS.items()):
        q = s[s.anio == y]
        if q.empty:
            continue
        for sr in ("Selva Baja", "Selva Alta"):
            w = q[q.subregion == sr]
            if w.empty:
                continue
            filas.append({"anio": y, "motor": motor, "severidad": sev,
                          "subregion": sr, "n": len(w),
                          "SUHI_an": round(float(w.SUHI_C_an.mean()), 3),
                          "LST_imp_an": round(
                              float(w.LST_impermeable_C_an.mean()), 3),
                          "LST_bosque_an": round(
                              float(w.LST_bosque_C_an.mean()), 3)})
    sq = pd.DataFrame(filas)
    print(sq.to_string(index=False))
    sq.to_csv(os.path.join(a.salida, "anios_sequia.csv"), index=False,
              encoding="utf-8")

    # ------------------------------------------------ 6. correlaciones
    print("\n" + "=" * 72)
    print("CORRELACIONES (Spearman) de la anomalia de SUHI")
    print("=" * 72)
    res["correlaciones"] = {}
    for sr in ("Selva Baja", "Selva Alta"):
        q = s[s.subregion == sr].dropna(subset=["SUHI_C_an", "oni_def",
                                                "tna_mjja"])
        for nombre, col in (("ONI (DEF)", "oni_def"), ("TNA (MJJA)",
                                                       "tna_mjja")):
            r, p = stats.spearmanr(q[col], q.SUHI_C_an)
            print(f"  {sr:12} vs {nombre:12} rho={r:+.3f}  p={p:.4f}  "
                  f"n={len(q)}")
            res["correlaciones"][f"{sr} vs {nombre}"] = {
                "rho": round(float(r), 3), "p": round(float(p), 4),
                "n": int(len(q))}

    with open(os.path.join(a.salida, "resultados.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)

    # ------------------------------------------------ 7. figuras
    figuras(s, cl, sq, a.salida)
    print(f"\n-> todo en {a.salida}")
    return 0


def figuras(s, cl, sq, salida):
    plt.rcParams.update({"font.size": 9, "axes.grid": True,
                         "grid.alpha": .25, "axes.spines.top": False,
                         "axes.spines.right": False})

    # --- F1: serie temporal por subregion con los eventos marcados
    fig, ax = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True,
                           height_ratios=[1, 2.2])
    ax[0].bar(cl.anio, cl.oni_def, color=[COL_OCE["Pacífico"] if v >= 0.5
                                          else "#cccccc" for v in cl.oni_def],
              width=.8, label="ONI (DEF)")
    ax[0].plot(cl.anio, cl.tna_mjja * 3, color=COL_OCE["Atlántico"], lw=1.6,
               label="TNA (MJJA) ×3")
    ax[0].axhline(0, color="k", lw=.6)
    ax[0].legend(fontsize=7.5, ncol=2, frameon=False)
    ax[0].set_ylabel("índice")
    ax[0].set_title("Los dos océanos y la isla de calor de las ciudades "
                    "amazónicas del Perú", fontsize=11.5, loc="left")

    for sr in ("Selva Baja", "Selva Alta"):
        q = s[s.subregion == sr].groupby("anio").SUHI_C_an.agg(["mean", "sem"])
        ax[1].plot(q.index, q["mean"], "-o", ms=3, lw=1.6, color=COL[sr],
                   label=f"{sr} (n={len(SUBREG[sr])})")
        ax[1].fill_between(q.index, q["mean"] - q["sem"],
                           q["mean"] + q["sem"], color=COL[sr], alpha=.18)
    for y, (motor, sev) in SEQUIAS.items():
        ax[1].axvline(y, color=COL_OCE.get(motor, "#999"), lw=1.1, ls="--",
                      alpha=.65)
        ax[1].text(y, ax[1].get_ylim()[1], str(y), rotation=90, fontsize=6.5,
                   va="top", ha="right", color=COL_OCE.get(motor, "#999"))
    ax[1].axhline(0, color="k", lw=.6)
    ax[1].set_ylabel("anomalía de SUHI (°C)")
    ax[1].set_xlabel("año")
    ax[1].legend(fontsize=8, frameon=False)
    fig.text(.01, .005, "Líneas verticales: sequías amazónicas documentadas; "
             "color según su motor (rojo Pacífico, azul Atlántico, morado "
             "ambos).", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, .025, 1, 1))
    fig.savefig(os.path.join(salida, "fig1_serie_oceanos.png"), dpi=200,
                facecolor="white")
    plt.close(fig)

    # --- F2: anomalia de SUHI por grupo oceanico y subregion
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    grupos = ["ninguno", "Pacífico", "Atlántico", "ambos"]
    w = 0.38
    for i, sr in enumerate(("Selva Baja", "Selva Alta")):
        m = [s[(s.grupo == g) & (s.subregion == sr)].SUHI_C_an.mean()
             for g in grupos]
        e = [s[(s.grupo == g) & (s.subregion == sr)].SUHI_C_an.sem()
             for g in grupos]
        ax.bar(np.arange(len(grupos)) + (i - .5) * w, m, w, yerr=e,
               color=COL[sr], label=sr, capsize=3, alpha=.9)
    ax.axhline(0, color="k", lw=.7)
    ax.set_xticks(range(len(grupos)))
    ax.set_xticklabels(["ninguno", "solo Pacífico\n(El Niño)",
                        "solo Atlántico\n(TNA cálido)", "ambos"])
    ax.set_ylabel("anomalía de SUHI (°C)")
    ax.set_title("El efecto depende del océano y de la subregión",
                 fontsize=11, loc="left")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(salida, "fig2_grupo_oceanico.png"), dpi=200,
                facecolor="white")
    plt.close(fig)

    # --- F3: en los anos de sequia, que se mueve, la ciudad o el bosque
    if not sq.empty:
        fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2), sharey=True)
        for k, sr in enumerate(("Selva Baja", "Selva Alta")):
            q = sq[sq.subregion == sr]
            x = np.arange(len(q))
            axs[k].bar(x - .22, q.LST_imp_an, .44, label="LST ciudad",
                       color="#b2182b")
            axs[k].bar(x + .22, q.LST_bosque_an, .44, label="LST bosque",
                       color="#1b7837")
            axs[k].plot(x, q.SUHI_an, "ko-", ms=5, lw=1.4, label="SUHI")
            axs[k].set_xticks(x)
            axs[k].set_xticklabels([f"{r.anio}\n{r.motor}"
                                    for _, r in q.iterrows()], fontsize=7.5)
            axs[k].axhline(0, color="k", lw=.7)
            axs[k].set_title(sr, fontsize=10)
        axs[0].set_ylabel("anomalía (°C)")
        axs[0].legend(fontsize=8, frameon=False)
        fig.suptitle("Qué se calienta en una sequía: la ciudad, el bosque, "
                     "o los dos", fontsize=11.5, x=.01, ha="left")
        fig.tight_layout(rect=(0, 0, 1, .95))
        fig.savefig(os.path.join(salida, "fig3_sequias.png"), dpi=200,
                    facecolor="white")
        plt.close(fig)

    # --- F4: por decadas
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for sr in ("Selva Baja", "Selva Alta"):
        q = s[s.subregion == sr].groupby("decada").SUHI_C.agg(["mean", "sem"])
        ax.errorbar(q.index + (0 if sr == "Selva Baja" else 1), q["mean"],
                    yerr=q["sem"], fmt="-o", color=COL[sr], label=sr,
                    capsize=3, lw=1.8, ms=6)
    ax.set_xlabel("década")
    ax.set_ylabel("SUHI (°C)")
    ax.set_title("SUHI por década y subregión", fontsize=11, loc="left")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(salida, "fig4_decadas.png"), dpi=200,
                facecolor="white")
    plt.close(fig)

    # --- F5: dispersion contra los dos indices
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for k, (nombre, col) in enumerate((("ONI (DEF) — Pacífico", "oni_def"),
                                       ("TNA (MJJA) — Atlántico",
                                        "tna_mjja"))):
        for sr in ("Selva Baja", "Selva Alta"):
            q = s[s.subregion == sr]
            axs[k].scatter(q[col], q.SUHI_C_an, s=11, alpha=.45,
                           color=COL[sr], label=sr)
            if len(q) > 5:
                b, aa = np.polyfit(q[col], q.SUHI_C_an, 1)
                xs = np.linspace(q[col].min(), q[col].max(), 20)
                axs[k].plot(xs, aa + b * xs, color=COL[sr], lw=2)
        axs[k].axhline(0, color="k", lw=.6)
        axs[k].set_xlabel(nombre)
        axs[k].set_title(nombre, fontsize=10)
    axs[0].set_ylabel("anomalía de SUHI (°C)")
    axs[0].legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(salida, "fig5_dispersion.png"), dpi=200,
                facecolor="white")
    plt.close(fig)
    print("  figuras: fig1..fig5")


if __name__ == "__main__":
    sys.exit(main())
