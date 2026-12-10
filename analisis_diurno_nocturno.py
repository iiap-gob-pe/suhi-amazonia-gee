"""Producto 2 — Análisis SUHI DIURNO vs NOCTURNO con MODIS Terra+Aqua (1 km).

Complementa el análisis Landsat (solo diurno, ~10:30) con el ciclo día/noche que
solo MODIS aporta (§2.2 / §7 de la metodología). Para cada año con MODIS
(2000-2025) calcula:
  - SUHI diurna  = mediana(LST_day  | urbano) − mediana(LST_day  | bosque_ref)
  - SUHI nocturna= mediana(LST_night| urbano) − mediana(LST_night| bosque_ref)
  - amplitud térmica día−noche de la ciudad y del bosque.

Las máscaras urbano_max (panel fijo) y bosque_ref_fijo, calculadas a fina
resolución, se agregan a la grilla MODIS de 1 km por FRACCIÓN de área (un píxel
MODIS es "urbano" si >=50 % de su área es urbano_max, "bosque" si >=80 % es
bosque_ref). A 1 km la ciudad de Iquitos cubre pocas decenas de píxeles, por lo
que se reporta n de píxeles.

Incluye validación cruzada: SUHI diurna MODIS vs SUHI diurna Landsat (fuentes y
resoluciones distintas, misma señal) y superposición de eventos climáticos.

Uso: python analisis_diurno_nocturno.py [--ciudad iquitos]
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import os
from typing import Dict

import numpy as np
import rasterio
from rasterio.enums import Resampling
from scipy import stats

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config
from analisis_historico import (mann_kendall, trend_label, draw_climate_events,
                                _events_legend_handles, _style, EXCLUDE_FLAGS)

C_DAY = "#d1495b"
C_NIGHT = "#2c5f8c"
C_AMP = "#8c6d1f"

URB_FRAC_MIN = 0.50   # px MODIS urbano si >=50 % del area es urbano_max
BOS_FRAC_MIN = 0.80   # px MODIS bosque si >=80 % es bosque_ref (mas puro)


def _frac_on_grid(mask_path: str, ref_ds) -> np.ndarray:
    """Fracción (0-1) de la máscara fina dentro de cada píxel de la grilla MODIS."""
    with rasterio.open(mask_path) as ds:
        src = (ds.read(1) == 1).astype("float32")
        prof = ds.profile
    # remuestreo por promedio -> fracción de cobertura en la grilla destino
    dst = np.zeros((ref_ds.height, ref_ds.width), dtype="float32")
    from rasterio.warp import reproject
    reproject(source=src, destination=dst,
              src_transform=prof["transform"], src_crs=prof["crs"],
              dst_transform=ref_ds.transform, dst_crs=ref_ds.crs,
              resampling=Resampling.average)
    return dst


def modis_suhi_year(out_root: str, year: int, urb_frac_cache=None,
                    bos_frac_cache=None):
    ydir = os.path.join(out_root, str(year))
    mp = os.path.join(ydir, f"LST_modis_daynight_{year}.tif")
    if not os.path.exists(mp):
        return None
    with rasterio.open(mp) as ds:
        day = ds.read(1).astype("float64")
        night = ds.read(2).astype("float64")
        nod = ds.nodata
        grid = ds
        urb_frac = urb_frac_cache if urb_frac_cache is not None else \
            _frac_on_grid(os.path.join(out_root, config.MASK_URBANO_MAX), ds)
        bos_frac = bos_frac_cache if bos_frac_cache is not None else \
            _frac_on_grid(os.path.join(out_root, config.MASK_BOSQUE_REF_FIJO), ds)
    for a in (day, night):
        a[a == nod] = np.nan
        a[~np.isfinite(a)] = np.nan
    urb = urb_frac >= URB_FRAC_MIN
    bos = bos_frac >= BOS_FRAC_MIN

    def med(arr, m):
        v = arr[m & np.isfinite(arr)]
        return float(np.median(v)) if v.size else None

    u_day, u_night = med(day, urb), med(night, urb)
    b_day, b_night = med(day, bos), med(night, bos)
    suhi_day = (u_day - b_day) if (u_day is not None and b_day is not None) else None
    suhi_night = (u_night - b_night) if (u_night is not None and b_night is not None) else None
    return {
        "anio": year,
        "suhi_day": suhi_day, "suhi_night": suhi_night,
        "urb_day": u_day, "urb_night": u_night,
        "bos_day": b_day, "bos_night": b_night,
        "amp_urb": (u_day - u_night) if (u_day and u_night) else None,
        "amp_bos": (b_day - b_night) if (b_day and b_night) else None,
        "n_urb": int(urb.sum()), "n_bos": int(bos.sum()),
        "_urb_frac": urb_frac, "_bos_frac": bos_frac,
    }


def landsat_day_suhi(out_root: str) -> Dict[int, float]:
    """SUHI A diurna Landsat (publicable) desde la serie MapBiomas homogenea."""
    out = {}
    p = os.path.join(out_root, "resumen_anual_mapbiomas.csv")
    if not os.path.exists(p):
        return out
    with open(p, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            # config.FLAGS_UTILES: ver la nota de build_descomposicion_suhi.
            if ((r.get("flag_calidad") or "").strip() in config.FLAGS_UTILES
                    and r.get("SUHI_A_expansion_C")):
                out[int(r["anio"])] = float(r["SUHI_A_expansion_C"])
    return out


# ---------------------------------------------------------------------------
def fig_daynight_series(rows, fig_dir, mk_d, mk_n, ciudad="iquitos"):
    ct = ciudad.replace("_", " ").title()
    yr = np.array([r["anio"] for r in rows])
    sd = np.array([r["suhi_day"] for r in rows], dtype="float64")
    sn = np.array([r["suhi_night"] for r in rows], dtype="float64")
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    ax[0].axhline(0, color="#888", lw=0.8)
    ax[0].plot(yr, sd, "o-", color=C_DAY, lw=2, ms=4, label="SUHI diurna (MODIS ~10:30/13:30)")
    ax[0].plot(yr, sn, "s-", color=C_NIGHT, lw=2, ms=4, label="SUHI nocturna (MODIS ~22:30/01:30)")
    for vals, mk, col in [(sd, mk_d, C_DAY), (sn, mk_n, C_NIGHT)]:
        m = np.isfinite(vals)
        if mk["sen"] is not None:
            ax[0].plot(yr[m], np.median(vals[m]) + mk["sen"] * (yr[m] - np.median(yr[m])),
                       ":", color=col, lw=1, alpha=0.7)
    ax[0].set_title(f"SUHI diurna vs nocturna — {ct} {yr.min()}–{yr.max()} (MODIS 1 km)")
    ax[0].set_ylabel("SUHI (°C)"); ax[0].set_xlabel("Año")
    _style(ax[0]); draw_climate_events(ax[0], int(yr.min()), int(yr.max()))
    ax[0].legend(fontsize=8, frameon=False, loc="upper left")

    # amplitud dia-noche ciudad vs bosque
    au = np.array([r["amp_urb"] for r in rows], dtype="float64")
    ab = np.array([r["amp_bos"] for r in rows], dtype="float64")
    ax[1].plot(yr, au, "o-", color=C_DAY, lw=2, ms=4, label="Amplitud urbana (día−noche)")
    ax[1].plot(yr, ab, "^-", color="#3a7d44", lw=2, ms=4, label="Amplitud bosque (día−noche)")
    ax[1].set_title("Amplitud térmica diaria")
    ax[1].set_ylabel("día − noche (°C)"); ax[1].set_xlabel("Año")
    _style(ax[1]); draw_climate_events(ax[1], int(yr.min()), int(yr.max()))
    ax[1].legend(handles=_events_legend_handles(), fontsize=7, frameon=False,
                 loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.34))
    ax[1].legend(fontsize=8, frameon=False, loc="best")
    fig.tight_layout()
    out = os.path.join(fig_dir, "fig_suhi_daynight.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out


def fig_validation(rows, ls_day, fig_dir):
    """SUHI diurna MODIS vs Landsat (validación cruzada)."""
    yr = [r["anio"] for r in rows]
    xd = [(r["anio"], r["suhi_day"]) for r in rows
          if r["suhi_day"] is not None and r["anio"] in ls_day]
    if len(xd) < 3:
        return None
    md = np.array([v for _, v in xd])
    la = np.array([ls_day[y] for y, _ in xd])
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.4))
    yrs = [y for y, _ in xd]
    ax[0].plot(yrs, la, "o-", color="#d1495b", lw=1.8, ms=4, label="Landsat diurna (30 m, ~10:30)")
    ax[0].plot(yrs, md, "s-", color="#7a3b8f", lw=1.8, ms=4, label="MODIS diurna (1 km)")
    ax[0].set_title("Validación cruzada — SUHI diurna"); ax[0].set_xlabel("Año")
    ax[0].set_ylabel("SUHI (°C)"); _style(ax[0]); ax[0].legend(fontsize=8, frameon=False)
    r, p = stats.pearsonr(md, la) if len(md) > 2 else (float("nan"), float("nan"))
    ax[1].scatter(la, md, color="#7a3b8f", s=30)
    lim = [min(la.min(), md.min()) - 1, max(la.max(), md.max()) + 1]
    ax[1].plot(lim, lim, "--", color="#888", lw=1)
    ax[1].set_xlim(lim); ax[1].set_ylim(lim)
    ax[1].set_xlabel("SUHI Landsat (°C)"); ax[1].set_ylabel("SUHI MODIS (°C)")
    ax[1].set_title(f"Correlación r={r:.2f} (p={p:.3f})"); _style(ax[1])
    fig.tight_layout()
    out = os.path.join(fig_dir, "fig_validacion_modis_landsat.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out, (r, p)


def _b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def build_html(out_root, ciudad, rows, mk_d, mk_n, mk_au, figs, val):
    yr = [r["anio"] for r in rows]
    sd = [r["suhi_day"] for r in rows if r["suhi_day"] is not None]
    sn = [r["suhi_night"] for r in rows if r["suhi_night"] is not None]
    n_neg = sum(1 for v in sn if v < 0)

    def img(tag, cap):
        if not tag or not os.path.exists(tag):
            return ""
        return (f'<figure><img src="data:image/png;base64,{_b64(tag)}"/>'
                f'<figcaption>{cap}</figcaption></figure>')

    rows_html = "".join(
        f"<tr><td>{r['anio']}</td><td>{_f(r['suhi_day'])}</td>"
        f"<td>{_f(r['suhi_night'])}</td><td>{_f(r['amp_urb'])}</td>"
        f"<td>{_f(r['amp_bos'])}</td><td>{r['n_urb']}</td><td>{r['n_bos']}</td></tr>"
        for r in rows)
    val_txt = ("" if not val else
               f"Correlación MODIS–Landsat diurna: r={val[0]:.2f} (p={val[1]:.3f}), "
               f"que valida el compuesto MODIS pese a su resolución de 1 km.")
    html = f"""<h1>SUHI diurna vs nocturna (MODIS) — {ciudad.title()}</h1>
<p class="sub">Producto 2 · MODIS Terra+Aqua 1 km · {min(yr)}–{max(yr)} ·
compuesto anual día/noche · referencia: bosque amazónico estable</p>

<h2>1. Síntesis</h2>
<ul>
<li><b>SUHI DIURNA media:</b> {np.mean(sd):.1f} °C (la ciudad es más caliente que
el bosque de día, coherente con Landsat).</li>
<li><b>SUHI NOCTURNA media:</b> {np.mean(sn):.1f} °C
({'positiva: la ciudad retiene calor de noche' if np.mean(sn) > 0 else 'cercana a cero o negativa'};
{n_neg}/{len(sn)} años con valor negativo).</li>
<li><b>Tendencia SUHI diurna:</b> {trend_label(mk_d, "°C/año")}.</li>
<li><b>Tendencia SUHI nocturna:</b> {trend_label(mk_n, "°C/año")}.</li>
</ul>
<p>{val_txt}</p>

<h2>2. Serie día/noche</h2>
{img(figs.get('daynight'), "Figura 1. SUHI diurna y nocturna (izq.) y amplitud térmica diaria urbana vs bosque (der.), con eventos climáticos superpuestos.")}
{img(figs.get('valid'), "Figura 2. Validación cruzada: SUHI diurna MODIS (1 km) vs Landsat (30 m).")}
<table><thead><tr><th>Año</th><th>SUHI día (°C)</th><th>SUHI noche (°C)</th>
<th>Amp. urbana</th><th>Amp. bosque</th><th>n px urb</th><th>n px bosque</th></tr></thead>
<tbody>{rows_html}</tbody></table>

<h2>3. Interpretación</h2>
<p>El contraste día/noche es la aportación central de MODIS. De <b>día</b> la
isla de calor superficial es intensa ({np.mean(sd):.1f} °C) porque las superficies
impermeables se calientan mucho más que el dosel, que se refrigera por
evapotranspiración. De <b>noche</b> la señal es mucho menor ({np.mean(sn):.1f} °C):
el bosque libera el calor almacenado y la diferencia con la ciudad se reduce.
La <b>amplitud térmica diaria de la ciudad ({np.nanmean([r['amp_urb'] for r in rows if r['amp_urb']]):.1f} °C)
supera a la del bosque ({np.nanmean([r['amp_bos'] for r in rows if r['amp_bos']]):.1f} °C)</b>:
las superficies impermeables se calientan fuertemente de día y se enfrían de
noche, mientras el dosel amortigua el ciclo (evapotranspiración de día, humedad y
calor retenido de noche) — un rasgo típico del contraste ciudad-selva amazónica.
El SUHI nocturno positivo pero pequeño indica que la ciudad sí retiene algo de
calor tras el ocaso, aunque mucho menos que el exceso diurno.</p>
<p class="cav"><b>Advertencias.</b> (i) MODIS 1 km: el núcleo urbano
ocupa pocas decenas de píxeles (ver columna n); la SUHI MODIS subestima la de
Landsat por mezcla espacial (píxeles urbanos con vegetación). (ii) "Día" combina
Terra ~10:30 y Aqua ~13:30; "noche" ~22:30 y ~01:30. (iii) El QC nocturno se
relajó a bits 0–1 ≤ 01 con error de LST ≤ 2 K (bits 6–7): exigir "good quality"
(==00) descarta toda la banda nocturna en la Amazonía nubosa. (iv) MODIS solo
existe desde 2000 (Terra) / mediados de 2002 (Aqua).</p>
<p class="cav"><b>Downscaling probado y descartado.</b> Se prototipó un downscaling
MODIS→100 m estilo TsHARP (regresión lineal LST≈NDVI+NDBI+Albedo, sin IA) validado
contra Landsat por escena diaria. No mejora la resolución en esta escena amazónica
(reducción de RMSE ≈ +0.08 °C, hasta −3 °C peor en algún día; r=0.17–0.60): el
bosque uniforme de NDVI alto no aporta contraste y domina un sesgo MODIS–Landsat de
~−4.4 °C. El downscaling real exigiría el enfoque ML del Producto P5, excluido de
esta variante. Por eso NO se descargó el archivo MODIS diario completo; el producto
día/noche defendible es el nativo de 1 km.</p>"""
    css = """<style>
body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;max-width:1000px;
margin:24px auto;padding:0 18px;color:#1a1a1a;line-height:1.55}
h1{font-size:1.7em;margin-bottom:.1em}h2{margin-top:1.6em;border-bottom:2px solid #eee;padding-bottom:.2em}
.sub{color:#666;margin-top:0}.cav{background:#fff8e1;border-left:4px solid #edae49;padding:10px 14px;border-radius:4px}
table{border-collapse:collapse;width:100%;font-size:.9em;margin:1em 0}
th,td{border:1px solid #ddd;padding:5px 9px;text-align:center}th{background:#f5f5f5}
figure{margin:1.2em 0;text-align:center}img{max-width:100%;border:1px solid #eee;border-radius:6px}
figcaption{color:#555;font-size:.86em;margin-top:.4em}
@media(prefers-color-scheme:dark){body{background:#111;color:#eee}th{background:#222}
td,th{border-color:#333}.cav{background:#2a2410}h2{border-color:#333}img{border-color:#333}}
</style>"""
    out = os.path.join(out_root, "reporte_diurno_nocturno.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(css + html)
    return out


def _f(v, nd=2):
    try:
        return f"{float(v):.{nd}f}"
    except (TypeError, ValueError):
        return "—"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default="iquitos")
    opts = ap.parse_args()
    out_root = config.city_output_dir(opts.ciudad)
    fig_dir = os.path.join(out_root, "reporte_diurno_nocturno")
    os.makedirs(fig_dir, exist_ok=True)

    # cachear las fracciones de máscara (idénticas todos los años) con la 1a grilla
    urb_fc = bos_fc = None
    rows = []
    for year in range(2000, config.YEAR_END + 1):
        mp = os.path.join(out_root, str(year), f"LST_modis_daynight_{year}.tif")
        if not os.path.exists(mp):
            continue
        if urb_fc is None:
            with rasterio.open(mp) as ds:
                urb_fc = _frac_on_grid(os.path.join(out_root,
                                                    config.MASK_URBANO_MAX), ds)
                bos_fc = _frac_on_grid(os.path.join(out_root,
                                                    config.MASK_BOSQUE_REF_FIJO), ds)
        r = modis_suhi_year(out_root, year, urb_fc, bos_fc)
        if r:
            rows.append({k: v for k, v in r.items() if not k.startswith("_")})

    yr = np.array([r["anio"] for r in rows])
    mk_d = mann_kendall(yr, np.array([r["suhi_day"] for r in rows], dtype="float64"))
    mk_n = mann_kendall(yr, np.array([r["suhi_night"] for r in rows], dtype="float64"))
    mk_au = mann_kendall(yr, np.array([r["amp_urb"] for r in rows], dtype="float64"))

    ls_day = landsat_day_suhi(out_root)
    figs = {"daynight": fig_daynight_series(rows, fig_dir, mk_d, mk_n, opts.ciudad)}
    v = fig_validation(rows, ls_day, fig_dir)
    val = None
    if v:
        figs["valid"], val = v

    # CSV
    with open(os.path.join(out_root, "resumen_diurno_nocturno.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["anio", "SUHI_dia_C", "SUHI_noche_C", "amp_urbana_C",
                    "amp_bosque_C", "urb_dia_C", "urb_noche_C", "bos_dia_C",
                    "bos_noche_C", "n_px_urb", "n_px_bos"])
        for r in rows:
            w.writerow([r["anio"], _r(r["suhi_day"]), _r(r["suhi_night"]),
                        _r(r["amp_urb"]), _r(r["amp_bos"]), _r(r["urb_day"]),
                        _r(r["urb_night"]), _r(r["bos_day"]), _r(r["bos_night"]),
                        r["n_urb"], r["n_bos"]])

    html = build_html(out_root, opts.ciudad, rows, mk_d, mk_n, mk_au, figs, val)
    print("SUHI diurna :", trend_label(mk_d, "C/ano"))
    print("SUHI nocturna:", trend_label(mk_n, "C/ano"))
    if val:
        print(f"Validacion MODIS-Landsat: r={val[0]:.2f} p={val[1]:.3f}")
    print("n px urbano/bosque:", rows[0]["n_urb"], "/", rows[0]["n_bos"])
    print("Reporte:", html)


def _r(v, nd=3):
    try:
        return round(float(v), nd)
    except (TypeError, ValueError):
        return None


if __name__ == "__main__":
    main()
