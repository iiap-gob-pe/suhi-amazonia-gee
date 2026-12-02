# -*- coding: utf-8 -*-
"""Las cinco figuras del manuscrito RAET sobre la unidad de analisis.

RAET exige TIFF a 300 ppp y menos de 10 MB por figura, asi que cada una se
guarda en .tif con compresion LZW y ademas en .png para revisar a ojo.

Las pendientes van con Sen (mediana de las pendientes por pares), que es el
estimador del protocolo, y SIEMPRE dentro de una era instrumental: las de nivel
no pueden cruzar 2013 (8.8). Las de diferencia si podrian, pero se reportan por
era igual para que la figura sea comparable columna a columna.

Salida: <OUTPUT>/figuras_raet/figN_*.tif y .png

Uso:
    python fig_raet_unidad_analisis.py
"""
from __future__ import annotations

import csv
import functools
import io
import itertools
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt       # noqa: E402
from PIL import Image
import numpy as np                     # noqa: E402

import config                          # noqa: E402

print = functools.partial(print, flush=True)

OUT = os.path.join(os.path.dirname(__file__), "envio_RAET", "revision_2026-11-17", "figuras")
ERAS = [("L5/L7\n1985-2012", 1985, 2012), ("L8/L9\n2013-2025", 2013, 2025)]
# las tres de control negativo no se promedian con las demas (2.1)
# Las tres no amazonicas ya no se dibujan: salen del universo en origen
# (ver config, decision 2026-11-30). El conjunto se deja VACIO para que
# las ramas que distinguian "(control)" queden sin efecto en vez de
# reordenar el codigo de cada figura.
CONTROLES = frozenset()

# Las etiquetas viven en config.CITY_NOMBRE, una sola vez para todo
# el repositorio: este diccionario estaba congelado en 15 ciudades.
NOMBRE = dict(config.CITY_NOMBRE)

C_IMP, C_BOS, C_SUHI = "#c0392b", "#27ae60", "#2c3e50"


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def lee(nombre):
    fp = os.path.join(config.OUTPUT_DIR, nombre)
    if not os.path.exists(fp):
        return []
    with io.open(fp, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def sen(xs, ys):
    """Pendiente de Sen: mediana de las pendientes entre todos los pares."""
    p = [(ys[j] - ys[i]) / (xs[j] - xs[i])
         for i, j in itertools.combinations(range(len(xs)), 2)
         if xs[j] != xs[i]]
    return float(np.median(p)) if p else None


def guarda(fig, nombre):
    os.makedirs(OUT, exist_ok=True)
    png = os.path.join(OUT, nombre + ".png")
    tif = os.path.join(OUT, nombre + ".tif")
    fig.savefig(png, dpi=300, bbox_inches="tight", facecolor="white")
    with Image.open(png) as im:
        im.save(tif, compression="tiff_lzw", dpi=(300, 300))
    plt.close(fig)
    mb = os.path.getsize(tif) / 1e6
    print(f"  {nombre}: {mb:.2f} MB TIFF {'OK' if mb < 10 else 'EXCEDE 10 MB'}")


# ------------------------------------------------------------------ series
def series_por_ciudad():
    """{ciudad: {anio: (imp, bos, suhi)}} de la serie larga MapBiomas."""
    d = {}
    for r in lee("descomposicion_suhi_multiciudad.csv"):
        if r.get("serie") != "mapbiomas":
            continue
        a = f(r["anio"])
        imp, bos, s = (f(r["LST_impermeable_C"]), f(r["LST_bosque_C"]),
                       f(r["SUHI_C"]))
        if None in (a, imp, bos, s):
            continue
        d.setdefault(r["ciudad"], {})[int(a)] = (imp, bos, s)
    return d


def pendientes_por_era(ser, idx, min_anios=6):
    """Sen por ciudad y era para el termino idx (0 imp, 1 bos, 2 suhi)."""
    out = {}
    for ciudad, por_anio in ser.items():
        out[ciudad] = []
        for _, y0, y1 in ERAS:
            xs = [a for a in sorted(por_anio) if y0 <= a <= y1]
            if len(xs) < min_anios:
                out[ciudad].append(None)
                continue
            out[ciudad].append(sen(xs, [por_anio[a][idx] for a in xs]))
    return out


# ------------------------------------------------------------------ figura 1
def fig1():
    """Los tres ejes de la unidad de analisis y lo que no existe."""
    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    # (etiqueta, hora central, resolucion m, pasadas utiles/decada, color)
    S = [("Landsat 5/7/8/9", 10.2, 30, 85, "#2980b9"),
         ("ECOSTRESS", 23.0, 70, 90, "#8e44ad"),
         ("ASTER", 22.0, 90, 60, "#d35400"),
         ("MODIS Terra/Aqua", 13.2, 1000, 3000, "#16a085"),
         ("VIIRS", 13.4, 1000, 3000, "#27ae60"),
         ("Sentinel-3 SLSTR", 9.3, 1000, 3000, "#c0392b"),
         ("Sentinel-3 SLSTR ", 21.6, 1000, 3000, "#c0392b")]

    # region imposible: cadencia alta y resolucion fina a la vez
    ax.axhspan(20, 150, xmin=0, xmax=1, color="#bdc3c7", alpha=0.22, zorder=0)
    ax.text(16.6, 55, "sin sensor con cadencia diaria\na esta resolución",
            fontsize=8.5, color="#5d6d7e", ha="center", style="italic",
            zorder=1)

    for etq, h, res, cad, col in S:
        ax.scatter(h, res, s=18 + cad / 6.0, color=col, alpha=0.78,
                   edgecolor="white", linewidth=1.1, zorder=3)
        ax.annotate(etq.strip(), (h, res), xytext=(0, -17 if res > 150 else 13),
                    textcoords="offset points", ha="center", fontsize=8.2,
                    color=col, fontweight="semibold", zorder=4)

    for x0, x1, etq in ((9.0, 10.6, "V1"), (12.8, 13.8, "V2"),
                        (21.0, 23.6, "V3"), (0.0, 2.0, "V4")):
        if x1 <= 2.5:
            continue
        ax.axvspan(x0, x1, color="#f39c12", alpha=0.08, zorder=0)
        ax.text((x0 + x1) / 2, 2100, etq, ha="center", fontsize=9.5,
                color="#b9770e", fontweight="bold")

    ax.set_yscale("log")
    ax.set_ylim(18, 2600)
    ax.set_xlim(8, 24.5)
    ax.set_yticks([30, 70, 90, 1000])
    ax.set_yticklabels(["30 m", "70 m", "90 m", "1 km"])
    ax.set_xlabel("Hora local de paso")
    ax.set_ylabel("Resolución espacial")
    ax.set_title("Los tres ejes de la unidad de análisis\n"
                 "(el tamaño del símbolo es la cadencia: pasadas útiles por década)",
                 fontsize=10.5)
    ax.grid(alpha=0.25, linestyle=":")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    guarda(fig, "fig1_tres_ejes")


# ------------------------------------------------------------------ figura 2
def fig2(ser):
    """Descomposicion: Sen de cada termino, por ciudad y era."""
    p_imp = pendientes_por_era(ser, 0)
    p_bos = pendientes_por_era(ser, 1)
    orden = sorted((c for c in ser if c not in CONTROLES),
                   key=lambda c: -(p_imp[c][0] or -9))
    orden += sorted(c for c in ser if c in CONTROLES)

    fig, axes = plt.subplots(1, 2, figsize=(9.6, 6.0), sharey=True)
    y = np.arange(len(orden))
    for k, (ax, (etq, _, _)) in enumerate(zip(axes, ERAS)):
        vi = [(p_imp[c][k] or 0) * 10 for c in orden]
        vb = [(p_bos[c][k] or 0) * 10 for c in orden]
        ax.barh(y - 0.2, vi, height=0.38, color=C_IMP, label="LST impermeable")
        ax.barh(y + 0.2, vb, height=0.38, color=C_BOS,
                label="LST bosque de referencia")
        ax.axvline(0, color="#34495e", linewidth=0.9)
        ax.set_title(etq, fontsize=10)
        ax.grid(axis="x", alpha=0.25, linestyle=":")
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.set_xlabel("Pendiente de Sen (°C/década)")

    axes[0].set_yticks(y)
    axes[0].set_yticklabels(
        [NOMBRE[c] + ("  (control)" if c in CONTROLES else "") for c in orden],
        fontsize=8.6)
    axes[0].invert_yaxis()
    axes[0].legend(loc="lower right", fontsize=8.4, frameon=False)
    fig.suptitle("Las dos superficies se calientan, y lo hacen acopladas\n"
                 "Pendientes estimadas DENTRO de cada era instrumental",
                 fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    guarda(fig, "fig2_descomposicion_por_era")


# ------------------------------------------------------------------ figura 3
def fig3(ser):
    """El escalon de 2013: visible en el nivel, ausente en la diferencia."""
    anios = range(1985, 2026)
    homo = [c for c in ser if c not in CONTROLES]
    bos, suhi, xs = [], [], []
    for a in anios:
        b = [ser[c][a][1] for c in homo if a in ser[c]]
        s = [ser[c][a][2] for c in homo if a in ser[c]]
        if len(b) >= 4:
            xs.append(a)
            bos.append(np.mean(b))
            suhi.append(np.mean(s))

    fig, axes = plt.subplots(2, 1, figsize=(8.2, 6.4), sharex=True)
    for ax, v, col, etq in ((axes[0], bos, C_BOS,
                             "LST del bosque de referencia (nivel)"),
                            (axes[1], suhi, C_SUHI, "SUHI (diferencia)")):
        ax.plot(xs, v, "o-", color=col, markersize=3.6, linewidth=1.3)
        for _, y0, y1 in ERAS:
            sel = [(x, y) for x, y in zip(xs, v) if y0 <= x <= y1]
            if len(sel) >= 6:
                sx = [p[0] for p in sel]
                m = np.mean([p[1] for p in sel])
                ax.hlines(m, min(sx), max(sx), color=col, linestyle="--",
                          linewidth=1.5, alpha=0.75)
                ax.text(np.mean(sx), m, f"  media {m:.2f} °C", fontsize=8.4,
                        color=col, va="bottom")
        ax.axvline(2012.5, color="#e67e22", linewidth=1.6)
        ax.set_ylabel("°C")
        ax.set_title(etq, fontsize=10, loc="left")
        ax.grid(alpha=0.25, linestyle=":")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)

    axes[0].text(2012.9, max(bos), " Landsat 7 → 8", fontsize=9,
                 color="#e67e22", va="top", fontweight="semibold")
    axes[1].set_xlabel("Año")
    fig.suptitle("Cambio de nivel alrededor de 2013\n"
                 "La media de las 12 ciudades de referencia forestal homologable",
                 fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    guarda(fig, "fig3_escalon_2013")


# ------------------------------------------------------------------ figura 4
def fig4(ser):
    """La expansion no ordena las tendencias de la SUHI."""
    imp = {}
    for r in lee("drivers_cobertura_multiciudad.csv"):
        a, v = f(r["anio"]), f(r["impermeable_ha"])
        if None not in (a, v):
            imp.setdefault(r["ciudad"], {})[int(a)] = v

    xs, ys, et, cl = [], [], [], []
    for c, por_anio in imp.items():
        if c not in ser or not por_anio:
            continue
        a0, a1 = min(por_anio), max(por_anio)
        if por_anio[a0] <= 0:
            continue
        # Tendencia de la SUHI sobre la SERIE COMPLETA, que es la definicion del
        # protocolo: por ser una DIFERENCIA, la SUHI si puede cruzar el escalon
        # instrumental de 2013 (+0.02 C), al contrario que las de nivel (8.8).
        a = sorted(ser[c])
        if len(a) < 10:
            continue
        s = sen([float(y) for y in a], [ser[c][y][2] for y in a])
        if s is None:
            continue
        xs.append(por_anio[a1] / por_anio[a0])
        ys.append(s * 10)
        et.append(NOMBRE[c])
        cl.append("#7f8c8d" if c in CONTROLES else "#c0392b")

    xs, ys = np.array(xs), np.array(ys)
    fig, ax = plt.subplots(figsize=(8.0, 5.6))
    ax.scatter(xs, ys, s=72, c=cl, alpha=0.85, edgecolor="white", linewidth=1.2,
               zorder=3)
    for x, y, e in zip(xs, ys, et):
        ax.annotate(e, (x, y), xytext=(6, 4), textcoords="offset points",
                    fontsize=8.1, color="#2c3e50")
    if len(xs) >= 3:
        b, a = np.polyfit(xs, ys, 1)
        gx = np.linspace(xs.min(), xs.max(), 50)
        ax.plot(gx, b * gx + a, "--", color="#34495e", linewidth=1.2, zorder=2)
        r2 = np.corrcoef(xs, ys)[0, 1] ** 2
        ax.text(0.97, 0.05, f"R² = {r2:.3f}", transform=ax.transAxes,
                ha="right", fontsize=11, color="#34495e", fontweight="bold")

    ax.axhline(0, color="#95a5a6", linewidth=0.9)
    ax.set_xlabel("Factor de crecimiento del área impermeable (último año / 1985)")
    ax.set_ylabel("Tendencia de la SUHI (°C/década)")
    ax.set_title("Área impermeable y tendencia de la SUHI\n"
                 "en gris, las tres ciudades de control negativo", fontsize=10.5)
    ax.grid(alpha=0.25, linestyle=":")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    guarda(fig, "fig4_expansion_no_explica")


# ------------------------------------------------------------------ figura 5
def fig5():
    """Patron multisensor: la noche converge, el dia depende de la escala."""
    r = lee("resumen_daynight_multiciudad.csv")
    SENS = [("dia_landsat30m", "Landsat 30 m", "V2", "#2980b9", "o"),
            ("dia_s3_1km", "Sentinel-3 1 km", "V1", "#c0392b", "s"),
            ("dia_modis1km", "MODIS 1 km", "V2", "#16a085", "^"),
            ("dia_viirs1km", "VIIRS 1 km", "V2", "#27ae60", "v"),
            ("noche_aster90m", "ASTER 90 m", "V3", "#d35400", "D"),
            ("noche_ecostress70m", "ECOSTRESS 70 m", "V3", "#8e44ad", "P"),
            ("noche_s3_1km", "Sentinel-3 1 km", "V3", "#c0392b", "s"),
            ("noche_modis1km", "MODIS 1 km", "V4", "#16a085", "^"),
            ("noche_viirs1km", "VIIRS 1 km", "V4", "#27ae60", "v")]
    orden = sorted((x for x in r if x["ciudad"] not in CONTROLES),
                   key=lambda x: -(f(x["dia_landsat30m"]) or -9))
    orden += [x for x in r if x["ciudad"] in CONTROLES]
    y = np.arange(len(orden))

    fig, axes = plt.subplots(1, 2, figsize=(10.4, 6.2), sharey=True,
                             gridspec_kw={"width_ratios": [2.1, 1]})
    for ax, fase in zip(axes, ("dia", "noche")):
        visto = set()
        for col, etq, v, color, m in SENS:
            if not col.startswith(fase):
                continue
            vals = [f(x.get(col)) for x in orden]
            lab = f"{etq} · {v}"
            ax.scatter([q for q in vals if q is not None],
                       [i for i, q in enumerate(vals) if q is not None],
                       s=44, color=color, marker=m, alpha=0.82,
                       edgecolor="white", linewidth=0.8,
                       label=None if lab in visto else lab, zorder=3)
            visto.add(lab)
        ax.axvline(0, color="#95a5a6", linewidth=0.9)
        ax.grid(axis="x", alpha=0.25, linestyle=":")
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.set_xlabel("SUHI (°C)")
        ax.legend(fontsize=7.6, frameon=False, loc="lower right")
    axes[0].set_title("Día (V1, V2)", fontsize=10)
    axes[1].set_title("Noche (V3, V4)", fontsize=10)
    axes[1].set_xlim(-3, 2)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(
        [NOMBRE[x["ciudad"]] + ("  (control)" if x["ciudad"] in CONTROLES else "")
         for x in orden], fontsize=8.6)
    axes[0].invert_yaxis()
    fig.suptitle("Patrón multisensor de día y noche: contraste por ciudad, "
                 "ventana horaria y resolución", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    guarda(fig, "fig5_patron_multisensor")


def tabla_hipotesis(ser):
    """Las cuatro hipotesis de cobertura de la Tabla 7, reproducibles.

    y = pendiente de Sen de la SUHI sobre la SERIE COMPLETA (es una diferencia,
    puede cruzar el escalon de 2013). x = cada predictor de cobertura.
    """
    cob = {}
    for r in lee("drivers_cobertura_multiciudad.csv"):
        a = f(r["anio"])
        if a is None:
            continue
        cob.setdefault(r["ciudad"], {})[int(a)] = r

    y = {}
    for c, por_anio in ser.items():
        a = sorted(por_anio)
        if len(a) >= 10:
            s = sen([float(q) for q in a], [por_anio[q][2] for q in a])
            if s is not None:
                y[c] = s * 10

    def predictor(c, cual):
        d = cob.get(c) or {}
        if not d:
            return None
        a0, a1 = min(d), max(d)
        if cual == "factor_impermeable":
            v0, v1 = f(d[a0]["impermeable_ha"]), f(d[a1]["impermeable_ha"])
            return v1 / v0 if v0 else None
        if cual == "cambio_decenal_impermeable":
            v0, v1 = f(d[a0]["impermeable_ha"]), f(d[a1]["impermeable_ha"])
            return (v1 - v0) / (a1 - a0) * 10 if None not in (v0, v1) else None
        if cual == "cambio_decenal_bosque":
            v0, v1 = f(d[a0]["bosque_ha"]), f(d[a1]["bosque_ha"])
            return (v1 - v0) / (a1 - a0) * 10 if None not in (v0, v1) else None
        if cual == "deforestacion_acum":
            return f(d[a1]["deforestacion_acum_ha"])
        return None

    print("\nTabla 7 · hipotesis de cobertura (R2 frente a la tendencia de la SUHI)")
    filas = []
    for cual, etq in (("factor_impermeable",
                       "Crecimiento del área impermeable (factor 1985→último año)"),
                      ("cambio_decenal_impermeable",
                       "Cambio decenal del área impermeable"),
                      ("cambio_decenal_bosque", "Cambio decenal del área de bosque"),
                      ("deforestacion_acum", "Deforestación acumulada")):
        xs, ys = [], []
        for c in y:
            v = predictor(c, cual)
            if v is not None:
                xs.append(v)
                ys.append(y[c])
        r2 = float(np.corrcoef(xs, ys)[0, 1] ** 2) if len(xs) > 2 else float("nan")
        filas.append((etq, r2, len(xs)))
        print(f"  {etq:58} R2 = {r2:.3f}  (n = {len(xs)})")

    fp = os.path.join(OUT, "tabla7_hipotesis_cobertura.csv")
    os.makedirs(OUT, exist_ok=True)
    with io.open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["hipotesis", "R2", "n_ciudades"])
        for etq, r2, n in filas:
            w.writerow([etq, round(r2, 3), n])
    print(f"  -> {fp}")
    return filas


def main():
    ser = series_por_ciudad()
    print(f"serie larga: {len(ser)} ciudades")
    if not ser:
        print("sin descomposicion_suhi_multiciudad.csv: no se puede continuar")
        return 1
    for nombre, fn in (("fig1", lambda: fig1()), ("fig2", lambda: fig2(ser)),
                       ("fig3", lambda: fig3(ser)), ("fig4", lambda: fig4(ser)),
                       ("fig5", lambda: fig5())):
        try:
            fn()
        except Exception as e:                            # noqa: BLE001
            print(f"  {nombre} FALLO: {type(e).__name__}: {str(e)[:200]}")
    try:
        tabla_hipotesis(ser)
    except Exception as e:                                # noqa: BLE001
        print(f"  tabla_hipotesis FALLO: {type(e).__name__}: {str(e)[:200]}")
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
