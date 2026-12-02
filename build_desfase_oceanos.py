# -*- coding: utf-8 -*-
"""Cuando empieza a notarse cada oceano en la isla de calor.

LA PREGUNTA
-----------
No es solo SI el Pacifico y el Atlantico mueven el SUHI, sino CUANDO: cuantos
meses pasan desde que el oceano se calienta hasta que la diferencia entre la
ciudad y el bosque se ensancha. Y, sobre todo, **cual de las dos superficies
se mueve primero**, porque el SUHI es una resta: si el bosque y la ciudad
responden a la vez y por igual, el SUHI no cambia aunque las dos se calienten.

COMO SE MIDE
------------
Correlacion cruzada por retardo. El compuesto anual de LST se construye sobre
todo con escenas de la estacion seca, asi que se ancla el ano en **agosto** y
se barre el indice oceanico en ventanas de tres meses desde 24 meses antes
hasta 6 meses despues:

    retardo  0  = el indice en jun-jul-ago del mismo ano
    retardo -6  = dic-ene-feb previos (el pico tipico de El Nino)
    retardo -12 = jun-jul-ago del ano anterior

Para cada retardo se correlaciona (Spearman) el indice con tres anomalias:
LST de la superficie impermeable, LST del bosque de referencia y el SUHI, que
es su diferencia. Por subregion, porque ya sabemos que ahi esta la estructura.

QUE SE ESPERA VER, Y QUE SIGNIFICA
----------------------------------
- Si la correlacion del SUHI pica en un retardo negativo, el oceano avisa con
  meses de antelacion y el efecto es util para alertar.
- Si el bosque pica antes que la ciudad, el ensanchamiento viene de que el
  bosque deja de refrescar (pierde evapotranspiracion), no de que la ciudad
  se caliente mas. Eso es un mecanismo distinto y se puede decir con esto.

Uso:
  python build_desfase_oceanos.py [--salida <dir>]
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

MES_ANCLA = 8               # agosto: centro de la estacion seca amazonica
RETARDOS = list(range(-24, 7))
VENTANA = 3                 # meses que se promedian en cada retardo

SUBREG = {
    "Selva Baja": ["iquitos", "pucallpa", "yurimaguas", "puerto_maldonado"],
    "Selva Alta": ["tarapoto", "moyobamba", "tingo_maria", "nueva_cajamarca",
                   "la_merced", "satipo", "rioja", "tocache"],
}
VARS = [("LST_impermeable_C_an", "ciudad (impermeable)", "#b2182b"),
        ("LST_bosque_C_an", "bosque de referencia", "#1b7837"),
        ("SUHI_C_an", "SUHI (su diferencia)", "#000000")]


def lee_indice(fp):
    filas = []
    with open(fp, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            p = ln.split()
            if len(p) == 13 and p[0].isdigit() and len(p[0]) == 4:
                filas.append([int(p[0])] + [np.nan if float(x) <= -99
                                            else float(x) for x in p[1:]])
    d = pd.DataFrame(filas, columns=["anio"] + list(range(1, 13)))
    # A serie mensual continua: clave (anio, mes) -> valor
    serie = {}
    for _, r in d.iterrows():
        for m in range(1, 13):
            serie[(int(r.anio), m)] = r[m]
    return serie


def valor_retardado(serie, anio, retardo):
    """Media de `VENTANA` meses terminando en el mes del retardo dado."""
    vals = []
    for k in range(VENTANA):
        off = retardo - k
        m = MES_ANCLA + off
        y = anio + (m - 1) // 12
        m = (m - 1) % 12 + 1
        vals.append(serie.get((y, m), np.nan))
    v = [x for x in vals if np.isfinite(x)]
    return float(np.mean(v)) if len(v) == VENTANA else np.nan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=os.path.join(DATA, "ppt_enso"))
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    clima = os.path.join(DATA, "fuentes", "clima")
    idx = {"Pacífico (ONI)": lee_indice(os.path.join(clima, "oni.data")),
           "Atlántico (TNA)": lee_indice(os.path.join(clima, "tna.data"))}

    s = pd.read_csv(os.path.join(PRODUCTOS,
                                 "descomposicion_suhi_multiciudad.csv"))
    s = s[s.serie == "mapbiomas"].copy()
    sub = {c: k for k, v in SUBREG.items() for c in v}
    s["subregion"] = s.ciudad.map(sub)
    s = s.dropna(subset=["subregion"])
    for c in ("SUHI_C", "LST_impermeable_C", "LST_bosque_C"):
        s[c + "_an"] = s[c] - s.groupby("ciudad")[c].transform("mean")
    print(f"{len(s)} filas ciudad-año · {s.ciudad.nunique()} ciudades")
    print(f"Ancla: mes {MES_ANCLA} · ventana {VENTANA} meses · retardos "
          f"{RETARDOS[0]}..{RETARDOS[-1]}\n")

    # ------------------------------------------------------------------
    # SIN TENDENCIA, y esto no es opcional.
    # El TNA sube desde 1985 y el SUHI tambien. Correlacionarlos en bruto da
    # significacion a TODOS los retardos, incluido -24 meses, que es la firma
    # de una tendencia compartida y no de un acoplamiento. Se quita a los dos
    # su recta en el tiempo y se vuelve a medir: lo que sobreviva es
    # covariacion interanual de verdad.
    # ------------------------------------------------------------------
    def sin_tendencia(y, v):
        m = np.isfinite(v)
        if m.sum() < 10:
            return v
        b, a0 = np.polyfit(y[m], v[m], 1)
        return v - (a0 + b * y)

    filas = []
    for ocean, serie in idx.items():
        for sr in SUBREG:
            q = s[s.subregion == sr]
            for ret in RETARDOS:
                x = q.anio.map(lambda y: valor_retardado(serie, y, ret))
                xv = x.to_numpy(float)
                yv = q.anio.to_numpy(float)
                xd = sin_tendencia(yv, xv)
                for col, etiq, _ in VARS:
                    cv = q[col].to_numpy(float)
                    cd = sin_tendencia(yv, cv)
                    m = np.isfinite(xv) & np.isfinite(cv)
                    if m.sum() < 30:
                        continue
                    r, p = stats.spearmanr(xv[m], cv[m])
                    rd, pd_ = stats.spearmanr(xd[m], cd[m])
                    filas.append({"oceano": ocean, "subregion": sr,
                                  "retardo_meses": ret, "variable": etiq,
                                  "rho": round(float(r), 4),
                                  "p": round(float(p), 5),
                                  "rho_sin_tendencia": round(float(rd), 4),
                                  "p_sin_tendencia": round(float(pd_), 5),
                                  "n": int(m.sum())})
    d = pd.DataFrame(filas)
    d.to_csv(os.path.join(a.salida, "desfase_oceanos.csv"), index=False,
             encoding="utf-8")

    # ---------------------------------------------- el maximo de cada curva
    print("=" * 78)
    print("RETARDO DE MAXIMA CORRELACION (meses respecto de agosto)")
    print("=" * 78)
    res = {}
    for ocean in idx:
        for sr in SUBREG:
            print(f"\n{ocean} · {sr}")
            for col, etiq, _ in VARS:
                q = d[(d.oceano == ocean) & (d.subregion == sr)
                      & (d.variable == etiq)]
                if q.empty:
                    continue
                i = q.rho_sin_tendencia.abs().idxmax()
                r = q.loc[i]
                sig = q[q.p_sin_tendencia < 0.05]
                rango = (f"{int(sig.retardo_meses.min()):+d} a "
                         f"{int(sig.retardo_meses.max()):+d}"
                         if not sig.empty else "ninguno")
                ib = q.rho.abs().idxmax()
                print(f"   {etiq:24} pico {int(r.retardo_meses):+3d} m · "
                      f"sin tend. rho={r.rho_sin_tendencia:+.3f} "
                      f"p={r.p_sin_tendencia:.4f} · en bruto "
                      f"rho={q.loc[ib].rho:+.3f} · signif.: {rango}")
                res[f"{ocean}|{sr}|{etiq}"] = {
                    "retardo_pico": int(r.retardo_meses),
                    "rho_sin_tendencia": float(r.rho_sin_tendencia),
                    "p_sin_tendencia": float(r.p_sin_tendencia),
                    "rho_bruto_max": float(q.loc[ib].rho),
                    "retardos_significativos_sin_tendencia": rango}

    with open(os.path.join(a.salida, "desfase_resultados.json"), "w",
              encoding="utf-8") as f:
        json.dump({"ancla_mes": MES_ANCLA, "ventana_meses": VENTANA,
                   "resultados": res}, f, ensure_ascii=False, indent=2)

    # ---------------------------------------------- figura
    fig, axs = plt.subplots(2, 2, figsize=(11.5, 7), sharex=True, sharey=True)
    for i, ocean in enumerate(idx):
        for j, sr in enumerate(SUBREG):
            ax = axs[j][i]
            for col, etiq, color in VARS:
                q = (d[(d.oceano == ocean) & (d.subregion == sr)
                       & (d.variable == etiq)].sort_values("retardo_meses"))
                if q.empty:
                    continue
                lw = 2.6 if "SUHI" in etiq else 1.7
                ax.plot(q.retardo_meses, q.rho, ":", color=color, lw=1.0,
                        alpha=.55, zorder=1)
                ax.plot(q.retardo_meses, q.rho_sin_tendencia, "-",
                        color=color, lw=lw, label=etiq,
                        zorder=3 if "SUHI" in etiq else 2)
                sig = q[q.p_sin_tendencia < 0.05]
                ax.plot(sig.retardo_meses, sig.rho_sin_tendencia, "o",
                        color=color, ms=4.2, zorder=4)
            # banda de no significacion aproximada para el n tipico
            n = q.n.median() if not q.empty else 100
            lim = 1.96 / np.sqrt(max(n - 3, 10))
            ax.axhspan(-lim, lim, color="#cccccc", alpha=.35, zorder=1)
            ax.axvline(0, color="#888", lw=.8, ls=":")
            ax.axhline(0, color="k", lw=.6)
            ax.set_title(f"{ocean} · {sr}", fontsize=10)
            if j == 1:
                ax.set_xlabel("retardo (meses respecto de ago.; "
                              "negativo = el océano va por delante)")
            if i == 0:
                ax.set_ylabel("ρ de Spearman")
    axs[0][0].legend(fontsize=8, frameon=False, loc="upper left")
    fig.suptitle("¿Cuándo se nota cada océano? Línea gruesa: sin tendencia. "
                 "Punteada: en bruto. Puntos: p < 0,05",
                 fontsize=11.5, x=.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, .96))
    fp = os.path.join(a.salida, "fig6_desfase.png")
    fig.savefig(fp, dpi=200, facecolor="white")
    plt.close(fig)
    print(f"\n-> {fp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
