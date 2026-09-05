"""Serie temporal del SUHI MODIS día/noche (2000-2025) sobre Iquitos, con eventos
climáticos de contexto (ENSO/sequías) y tendencia diurna.

Genera: <ciudad>/lst_fina/fig_modis_series_suhi.png
"""

from __future__ import annotations

import argparse
import csv
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config

ROJO, AZUL, GRIS = "#D55E00", "#0072B2", "#999999"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    args = ap.parse_args()
    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    rows = list(csv.DictReader(open(os.path.join(outdir, "modis_suhi_utfvi_series.csv"),
                                    encoding="utf-8")))
    yr = np.array([int(r["year"]) for r in rows])
    sd = np.array([float(r["suhi_day"]) for r in rows])
    sn = np.array([float(r["suhi_night"]) for r in rows])
    nobs = np.array([float(r["n_obs_day"] or 0) for r in rows])
    conf = nobs >= 100     # años con muestreo fiable (Terra+Aqua, >=100 obs)

    fig, ax = plt.subplots(figsize=(11, 5.2))
    fig.suptitle(f"SUHI MODIS 1 km día y noche — {args.city.title()} 2000–2025 "
                 f"(requisito: ambas fases)", fontsize=12.5, fontweight="bold")

    # eventos climaticos de contexto (El Nino/sequias) como bandas
    for ev in config.CLIMATE_EVENTS:
        if ev["kind"] in ("el_nino", "sequia") and ev["y1"] >= 2000:
            c = "#f4a58260" if ev["kind"] == "el_nino" else "#d7191c30"
            ax.axvspan(ev["y0"] - 0.4, ev["y1"] + 0.4, color=c, lw=0, zorder=0)

    ax.plot(yr, sd, "o-", color=ROJO, lw=2, label="SUHI día (~10:30–13:30)")
    ax.plot(yr, sn, "s-", color=AZUL, lw=2, label="SUHI noche (~22:30–01:30)")
    # años poco fiables (muestreo escaso, 2000-2002 Terra-solo)
    ax.scatter(yr[~conf], sd[~conf], s=90, facecolors="none", edgecolors=GRIS,
               lw=1.5, zorder=5)
    ax.scatter(yr[~conf], sn[~conf], s=90, facecolors="none", edgecolors=GRIS,
               lw=1.5, zorder=5, label="muestreo escaso (baja confianza)")

    # tendencia diurna (solo años fiables)
    z = np.polyfit(yr[conf], sd[conf], 1)
    ax.plot(yr, np.polyval(z, yr), "--", color=ROJO, alpha=0.6, lw=1.3,
            label=f"tendencia día: {z[0]*10:+.2f} °C/década")

    ax.axhline(0, color="black", lw=0.7)
    ax.set_xlabel("Año"); ax.set_ylabel("SUHI urbano − bosque (°C)")
    ax.set_ylim(-0.3, sd.max() + 0.8)
    ax.legend(fontsize=8.5, loc="upper left", ncol=2, framealpha=0.9)
    ax.grid(alpha=0.25)
    ax.text(0.99, 0.02, "bandas: El Niño (naranja) / sequías (rojo)",
            transform=ax.transAxes, fontsize=7.5, ha="right", va="bottom", color=GRIS)

    fig.tight_layout()
    out = os.path.join(outdir, "fig_modis_series_suhi.png")
    fig.savefig(out, dpi=130, bbox_inches="tight"); plt.close(fig)
    print(f"figura -> {out}")
    print(f"día: media={sd[conf].mean():.2f} tendencia={z[0]*10:+.2f} C/decada")
    print(f"noche: media(fiables)={sn[conf].mean():.2f} C")


if __name__ == "__main__":
    main()
