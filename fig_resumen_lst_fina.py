"""Figura-resumen del subproyecto LST fina (SUHI Iquitos): benchmark de métodos de
DÍA, reconciliación de sensores de NOCHE, y ciclo día/noche con el agua separada.
Lee los resultados ya generados (CSV/JSON) con fallback a los valores publicados.

Genera: <ciudad>/lst_fina/fig_resumen_suhi.png

Uso:  python fig_resumen_lst_fina.py --city iquitos --year 2020
"""

from __future__ import annotations

import argparse
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config

# Paleta Okabe-Ito (colorblind-safe)
AZUL, CIELO, NARANJA, VERMELL, VERDE, AMAR, GRIS = (
    "#0072B2", "#56B4E9", "#E69F00", "#D55E00", "#009E73", "#F0E442", "#666666")


def _load_day(outdir):
    """SUHI día por método desde benchmark_metodos_<year>.csv (fase=dia)."""
    fp = os.path.join(outdir, "benchmark_metodos_2020.csv")
    d = {}
    if os.path.exists(fp):
        for r in csv.DictReader(open(fp, encoding="utf-8")):
            if r.get("fase") == "dia" and r.get("suhi"):
                d[r["metodo"]] = float(r["suhi"])
    # fallback
    return {
        "E7 (S2+ambiental)": d.get("E7_s2_ambiental", 7.03),
        "E4 (AlphaEarth)":   d.get("E4_alphaearth", 6.28),
        "MODIS 1 km":        d.get("MODIS_1km", 4.68),
        "E3 (downsc. clásico)": d.get("E3_downscale_ML", 2.95),
    }, d.get("Landsat_30m_REF", 6.94)


def _load_modis(outdir):
    fp = os.path.join(outdir, "modis_suhi_horas_2020.json")
    if os.path.exists(fp):
        j = json.load(open(fp, encoding="utf-8"))
        p = {r["pass"]: r for r in j["por_overpass"]}
        return j, p
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--year", type=int, default=2020)
    args = ap.parse_args()
    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")

    day, ref_day = _load_day(outdir)
    mj, mp = _load_modis(outdir)
    eco_night = 0.46   # ECOSTRESS 70 m, cobertura urbana completa (modo anomalía)

    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.8))
    fig.suptitle(f"SUHI {args.city.title()} {args.year} — LST fina día/noche: "
                 f"métodos, sensores y ciclo (con agua separada)",
                 fontsize=12.5, fontweight="bold", y=1.02)

    # ---- Panel A: SUHI DÍA por método ----
    ax = axes[0]
    labels = list(day.keys()); vals = list(day.values())
    cols = [AZUL, CIELO, NARANJA, VERMELL]
    bars = ax.barh(labels[::-1], vals[::-1], color=cols[::-1])
    ax.axvline(ref_day, color="black", ls="--", lw=1.3)
    ax.text(ref_day, -0.6, f"Landsat ref\n{ref_day:.1f} °C", fontsize=8,
            ha="center", va="top", color="black")
    for b, v in zip(bars, vals[::-1]):
        ax.text(v + 0.1, b.get_y() + b.get_height()/2,
                f"{v:.1f} ({100*v/ref_day:.0f}%)", va="center", fontsize=8.5)
    ax.set_xlim(0, max(vals) * 1.25)
    ax.set_xlabel("SUHI diurno (°C)")
    ax.set_title("A. Día — benchmark de métodos\n(fino nativo > grueso > downsc. clásico)",
                 fontsize=10)

    # ---- Panel B: SUHI NOCHE por fuente ----
    ax = axes[1]
    if mp:
        nlab = ["MODIS Terra\n22:30", "MODIS Aqua\n01:30", "MODIS unido",
                "ECOSTRESS 70 m\n(cob. completa)"]
        nval = [mp["Terra_noche"]["suhi"], mp["Aqua_noche"]["suhi"],
                mj["unido_noche"]["suhi"], eco_night]
    else:
        nlab = ["MODIS Terra\n22:30", "MODIS Aqua\n01:30", "MODIS unido",
                "ECOSTRESS 70 m\n(cob. completa)"]
        nval = [0.73, 0.74, 0.76, eco_night]
    ncol = [NARANJA, NARANJA, GRIS, AZUL]
    bars = ax.bar(nlab, nval, color=ncol)
    for b, v in zip(bars, nval):
        ax.text(b.get_x()+b.get_width()/2, v+0.01, f"+{v:.2f}", ha="center",
                va="bottom", fontsize=9)
    # artefacto (cobertura parcial) como referencia tachada
    ax.axhline(-0.02, color=VERMELL, ls=":", lw=1.2)
    ax.text(3.4, -0.02, "−0.02 = artefacto\n(cobertura parcial)", color=VERMELL,
            fontsize=7.5, ha="right", va="top")
    ax.axhline(0, color="black", lw=0.8)
    ax.set_ylim(-0.15, 0.95)
    ax.set_ylabel("SUHI nocturno (°C)")
    ax.set_title("B. Noche — reconciliación de sensores\n(estable Terra≈Aqua; no es la hora)",
                 fontsize=10)
    ax.tick_params(axis="x", labelsize=8)

    # ---- Panel C: ciclo día/noche, urbano y AGUA vs bosque ----
    ax = axes[2]
    if mp:
        u_dia = mj["unido_dia"]["suhi"]; u_noc = mj["unido_noche"]["suhi"]
        ag_dia = mj["unido_dia"]["agua"] - mj["unido_dia"]["bos"]
        ag_noc = mj["unido_noche"]["agua"] - mj["unido_noche"]["bos"]
    else:
        u_dia, u_noc, ag_dia, ag_noc = 4.59, 0.76, -1.0, 0.4
    x = [0, 1]
    ax.plot(x, [u_dia, u_noc], "o-", color=VERMELL, lw=2, label="urbano − bosque")
    ax.plot(x, [ag_dia, ag_noc], "s-", color=VERDE, lw=2, label="agua − bosque")
    ax.axhline(0, color="black", lw=0.8)
    for xi, y in [(0, u_dia), (1, u_noc)]:
        ax.text(xi, y+0.15, f"{y:+.1f}", ha="center", color=VERMELL, fontsize=9)
    for xi, y in [(0, ag_dia), (1, ag_noc)]:
        ax.text(xi, y-0.35, f"{y:+.1f}", ha="center", color=VERDE, fontsize=9)
    ax.set_xticks(x); ax.set_xticklabels(["DÍA\n(~10:30–13:30)", "NOCHE\n(~22:30–01:30)"])
    ax.set_ylabel("Δ temperatura vs bosque (°C)")
    ax.set_title("C. Ciclo día/noche (MODIS)\nel agua VOLTEA: fría de día, cálida de noche",
                 fontsize=10)
    ax.legend(fontsize=8.5, loc="center right")
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    out = os.path.join(outdir, "fig_resumen_suhi.png")
    fig.savefig(out, dpi=130, bbox_inches="tight"); plt.close(fig)
    print(f"figura -> {out}")


if __name__ == "__main__":
    main()
