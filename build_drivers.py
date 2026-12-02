"""Análisis de DRIVERS del SUHI: ¿qué variable está DIRECTAMENTE relacionada con el
aumento anual del SUHI? Por ciudad y global (2016-2025, era Dynamic World / impermeable).

Variables candidatas por año:
  - area_imperm_ha : área de superficie impermeable (EXPANSIÓN URBANA), de mask_impermeable_<año>.
  - ref_bosque_LST : temperatura del bosque de referencia (CLIMA), de resumen_anual_dw.csv.
  - anio           : tiempo.
Respuesta: SUHI_A_expansion (impermeable), de resumen_anual_dw.csv.

Método:
  - Por ciudad: Spearman de SUHI vs cada driver + tendencia (área y SUHI vs año).
  - Global: se agrupan las 15 ciudades por ANOMALÍAS (valor − media de la ciudad), y se ajusta una
    regresión múltiple estandarizada  SUHI ~ area_imperm + ref_bosque  (betas comparables) +
    correlaciones parciales, para separar el efecto urbano del climático.

Salida: drivers_stats.json + fig9_drivers.png + resumen en consola.
"""
from __future__ import annotations
import csv, json, os
import numpy as np
from scipy import stats
import rasterio
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import config

ROOT = config.OUTPUT_DIR
# Universo del estudio leido de DISCO (config.ciudades_estudio). Antes era una
# lista de 15 ciudades cableada a mano que incluia a Jaen, Bagua Grande y
# Chachapoyas -las tres incumplen C1, region natural Selva- y que no recogia
# ninguna de las 19 ampliaciones ya procesadas.
# Los drivers necesitan drivers_cobertura.csv (areas de impermeable y bosque),
# que solo existe para las 15 primeras: universo = las 12 amazonicas.
CITIES = config.ciudades_estudio("drivers_cobertura.csv")


def imperm_area_ha(city, year):
    """Área impermeable (ha) por lectura gruesa (rápida) de mask_impermeable_<año>."""
    fp = os.path.join(ROOT, city, str(year), f"mask_impermeable_{year}.tif")
    if not os.path.exists(fp):
        return None
    with rasterio.open(fp) as d:
        sc = max(1, d.width // 400)
        a = d.read(1, out_shape=(d.height // sc, d.width // sc),
                   resampling=rasterio.enums.Resampling.average)
        px = float((a == 1).sum()); res = d.res[0] * sc
    return px * res * res / 1e4


def load_city(city):
    fp = os.path.join(ROOT, city, "resumen_anual_dw.csv")
    if not os.path.exists(fp):
        return []
    recs = []
    for r in csv.DictReader(open(fp, encoding="utf-8")):
        if r.get("flag_calidad") not in config.FLAGS_UTILES:
            continue
        try:
            y = int(r["anio"]); suhi = float(r["SUHI_A_expansion_C"]); ref = float(r["ref_bosque_LST_C"])
        except (ValueError, KeyError):
            continue
        area = imperm_area_ha(city, y)
        if area is None:
            continue
        recs.append(dict(city=city, year=y, suhi=suhi, ref=ref, area=area))
    return recs


def _rho(x, y):
    if len(x) < 4:
        return (np.nan, np.nan)
    r, p = stats.spearmanr(x, y)
    return (round(float(r), 2), round(float(p), 4))


def main():
    per_city = {}
    allrecs = []
    print(f"{'ciudad':17} {'n':>2} {'SUHI~area':>12} {'SUHI~bosque':>12} {'area~año':>10}")
    for c in CITIES:
        recs = load_city(c)
        if len(recs) < 4:
            print(f"{c:17} {len(recs):>2}  (pocos años)"); per_city[c] = {"n": len(recs)}; continue
        yr = np.array([r["year"] for r in recs]); su = np.array([r["suhi"] for r in recs])
        ar = np.array([r["area"] for r in recs]); rf = np.array([r["ref"] for r in recs])
        ra = _rho(ar, su); rb = _rho(rf, su); rt = _rho(yr, ar)
        per_city[c] = {"n": len(recs), "SUHI_vs_area": ra, "SUHI_vs_bosque": rb, "area_vs_anio": rt}
        print(f"{c:17} {len(recs):>2} {str(ra[0]):>7}(p{ra[1]:.2f}) {str(rb[0]):>7}(p{rb[1]:.2f}) "
              f"{str(rt[0]):>6}(p{rt[1]:.2f})")
        # anomalías por ciudad para el pool global
        for r in recs:
            r["suhi_an"] = r["suhi"] - su.mean()
            r["area_an"] = r["area"] - ar.mean()
            r["ref_an"] = r["ref"] - rf.mean()
        allrecs += recs

    # GLOBAL: regresión múltiple estandarizada SUHI ~ area + bosque (anomalías)
    A = np.array([r["area_an"] for r in allrecs]); B = np.array([r["ref_an"] for r in allrecs])
    S = np.array([r["suhi_an"] for r in allrecs])
    def z(v): return (v - v.mean()) / v.std()
    Az, Bz, Sz = z(A), z(B), z(S)
    X = np.column_stack([np.ones_like(Az), Az, Bz])
    beta, *_ = np.linalg.lstsq(X, Sz, rcond=None)
    yhat = X @ beta; ss_res = ((Sz - yhat) ** 2).sum(); ss_tot = ((Sz - Sz.mean()) ** 2).sum()
    r2 = 1 - ss_res / ss_tot
    # correlaciones parciales (Spearman simple para el reporte)
    r_area = stats.spearmanr(A, S); r_ref = stats.spearmanr(B, S)
    glob = {
        "n": len(allrecs), "n_ciudades": len(set(r["city"] for r in allrecs)),
        "beta_area_estandarizada": round(float(beta[1]), 3),
        "beta_bosque_estandarizada": round(float(beta[2]), 3),
        "R2_modelo": round(float(r2), 3),
        "spearman_SUHI_vs_area": [round(float(r_area.statistic), 3), float(r_area.pvalue)],
        "spearman_SUHI_vs_bosque": [round(float(r_ref.statistic), 3), float(r_ref.pvalue)],
    }
    print("\n### GLOBAL (anomalías por ciudad, n=%d) ###" % glob["n"])
    print(f"  Regresión estandarizada SUHI ~ area + bosque:  beta_area={glob['beta_area_estandarizada']:+.2f}  "
          f"beta_bosque={glob['beta_bosque_estandarizada']:+.2f}  R2={glob['R2_modelo']:.2f}")
    print(f"  Spearman SUHI vs AREA impermeable : rho={glob['spearman_SUHI_vs_area'][0]:+.2f} p={glob['spearman_SUHI_vs_area'][1]:.4f}")
    print(f"  Spearman SUHI vs LST bosque       : rho={glob['spearman_SUHI_vs_bosque'][0]:+.2f} p={glob['spearman_SUHI_vs_bosque'][1]:.4f}")

    json.dump({"per_city": per_city, "global": glob},
              open(os.path.join(ROOT, "drivers_stats.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)

    # Figura: dispersión global de anomalías SUHI vs area y vs bosque
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.2))
    for ax, (xv, lab, rr) in zip(axes, [(A, "Área impermeable (anomalía, ha)", glob['spearman_SUHI_vs_area']),
                                        (B, "LST bosque (anomalía, °C)", glob['spearman_SUHI_vs_bosque'])]):
        ax.scatter(xv, S, s=22, c="#0072B2", alpha=0.6, edgecolor="none")
        b1 = np.polyfit(xv, S, 1)
        xs = np.linspace(xv.min(), xv.max(), 50)
        ax.plot(xs, np.polyval(b1, xs), color="#D55E00", lw=1.4)
        ax.axhline(0, color="#ccc", lw=0.6); ax.axvline(0, color="#ccc", lw=0.6)
        ax.set_xlabel(lab); ax.set_ylabel("SUHI (anomalía, °C)")
        ax.text(0.05, 0.95, f"ρ = {rr[0]:+.2f}\np = {rr[1]:.3f}", transform=ax.transAxes,
                va="top", fontsize=8, color="#444")
        for s in ("top", "right"): ax.spines[s].set_visible(False)
        ax.grid(True, color="#eee", lw=0.6)
    fig.suptitle("Drivers del SUHI (anomalias por ciudad, %d ciudades, 2016-2025)"
                 % len(CITIES),
                 fontsize=11, fontweight="bold")
    outdir = os.path.join(ROOT, "figuras_paper")
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(outdir, f"fig9_drivers.{ext}"), dpi=300, bbox_inches="tight")
    print("\n-> drivers_stats.json + figuras_paper/fig9_drivers.png")


if __name__ == "__main__":
    main()
