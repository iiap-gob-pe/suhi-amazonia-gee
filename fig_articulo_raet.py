# -*- coding: utf-8 -*-
"""Las NUEVE figuras del manuscrito RAET.

RAET exige TIFF a 300 ppp y menos de 10 MB por figura, asi que cada una se
guarda en .tif con compresion LZW y ademas en .png para revisar a ojo.

Las pendientes van con Sen (mediana de las pendientes por pares), que es el
estimador del protocolo, y SIEMPRE dentro de una era instrumental: las de nivel
no pueden cruzar 2013 (8.8). Las de diferencia si podrian, pero se reportan por
era igual para que la figura sea comparable columna a columna.

UN SOLO GENERADOR
-----------------
Hasta el 2026-12-03 habia dos copias de este archivo -`fig_raet_revision.py` y
`fig_raet_unidad_analisis.py`- que diferian en ocho lineas: la carpeta de
salida, el modo de escribir el TIFF y tres titulos. Mantener dos copias de
figuras es la misma trampa que mantener una cifra en dos sitios, de modo que
quedan refundidas aqui y el destino se elige con --out.

Figura 8 la dibuja `fig_sensibilidad_referencia.py`, que tiene su propia carga
de datos de persistencia; este generador la invoca al final para que una sola
orden deje las ocho.

EL UNIVERSO NO SE LEE DEL CSV
-----------------------------
Los productos en disco contienen ciudades que el universo ya excluyo
-Quillabamba sale por soporte de la referencia desde el 2026-12-02- de modo que
cada carga filtra por `config.ciudades_estudio()`. Fiarse del CSV dibujaba
treinta y una ciudades en las figuras 2, 3 y 4.

Salida: <OUTPUT>/figuras_articulo/figN_*.tif y .png

Uso:
    python fig_articulo_raet.py [--out <carpeta>]
"""
from __future__ import annotations

import csv
import functools
import io
import itertools
import json
import os
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt       # noqa: E402
from PIL import Image
import numpy as np                     # noqa: E402

import config                          # noqa: E402

print = functools.partial(print, flush=True)

OUT = os.path.join(config.OUTPUT_DIR, "figuras_articulo")
if "--out" in sys.argv:
    OUT = sys.argv[sys.argv.index("--out") + 1]
ERAS = [("L5/L7\n1985-2012", 1985, 2012), ("L8/L9\n2013-2025", 2013, 2025)]
# El universo, una sola vez: ninguna figura vuelve a decidirlo por su cuenta.
ESTUDIO = frozenset(config.ciudades_estudio())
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
    """Filas del CSV, SOLO de las ciudades del universo (ver cabecera)."""
    fp = os.path.join(config.OUTPUT_DIR, nombre)
    if not os.path.exists(fp):
        return []
    with io.open(fp, encoding="utf-8") as fh:
        fs = list(csv.DictReader(fh))
    if fs and "ciudad" in fs[0]:
        fuera = {r["ciudad"] for r in fs} - ESTUDIO
        if fuera:
            print("  (fuera del universo, no se dibujan: %s)"
                  % ", ".join(sorted(fuera)))
        fs = [r for r in fs if r["ciudad"] in ESTUDIO]
    return fs


def cifras():
    """cifras_manuscrito.json: la fuente de las figuras 3 y 6."""
    fp = os.path.join(config.OUTPUT_DIR, "cifras_manuscrito.json")
    with io.open(fp, encoding="utf-8") as fh:
        return json.load(fh)


def co(v, dec=2):
    """Numero con coma decimal: el articulo esta en castellano y las figuras
    tambien, de modo que no conviven «4.09 °C» en la figura y «4,09 °C» en el
    texto que la cita."""
    return ("%.*f" % (dec, v)).replace(".", ",")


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


def pendientes_por_era(ser, idx, min_anios=8):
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
    """Esquema de ventanas nominales y rejillas de representación."""
    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    # Ventanas del manuscrito; no son observaciones horarias ni recuentos medidos.
    datos = [("Landsat", 1, 30, "#2980b9", (0, -20)),
             ("ECOSTRESS", 2, 70, "#8e44ad", (-20, -20)),
             ("ECOSTRESS", 3, 70, "#8e44ad", (0, -20)),
             ("ASTER", 2, 90, "#d35400", (20, 12)),
             ("MODIS", 1, 1000, "#16a085", (-20, 12)),
             ("VIIRS", 1, 1000, "#27ae60", (20, -20)),
             ("MODIS", 3, 1000, "#16a085", (-20, 12)),
             ("VIIRS", 3, 1000, "#27ae60", (20, -20)),
             ("Sentinel-3", 0, 1000, "#c0392b", (0, 12)),
             ("Sentinel-3", 2, 1000, "#c0392b", (0, 12))]
    for nombre, ventana, rejilla, color, offset in datos:
        ax.scatter(ventana + offset[0] / 400.0, rejilla, s=60, color=color, edgecolor="white", zorder=3)
        ax.annotate(nombre, (ventana, rejilla), xytext=offset,
                    textcoords="offset points", ha="center", fontsize=8.2, color=color)
    ax.set_yscale("log")
    ax.set_ylim(18, 2600)
    ax.set_xlim(-0.45, 3.45)
    ax.set_xticks(range(4))
    ax.set_xticklabels(["V1", "V2", "V3", "V4"])
    ax.set_yticks([30, 70, 90, 1000])
    ax.set_yticklabels(["30 m", "70 m", "90 m", "1 km"])
    ax.set_xlabel("Ventana nominal de adquisición")
    ax.set_ylabel("Rejilla de representación")
    ax.set_title("Ventanas nominales y rejillas de los productos empleados\n"
                 "La cadencia y la agregación temporal se describen en la Tabla 1", fontsize=10.5)
    ax.grid(alpha=0.25, linestyle=":")
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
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
        vi = [p_imp[c][k] * 10 if p_imp[c][k] is not None else np.nan for c in orden]
        vb = [p_bos[c][k] * 10 if p_bos[c][k] is not None else np.nan for c in orden]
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
    fig.suptitle("Pendientes urbana y forestal por ciudad\n"
                 "Estimaciones por era instrumental; las ausencias no son ceros",
                 fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    guarda(fig, "fig2_descomposicion_por_era")


# ------------------------------------------------------------------ figura 3
def fig3(_ser=None):
    """Perfil de cortes 2000-2020: el salto, los signos y su p nominal.

    La version anterior dibujaba la media de la serie con las medias por era a
    los lados de 2013, que es justo el estimador de dos ventanas que confundia
    salto con tendencia, y su subtitulo seguia diciendo «las 12 ciudades». Lo
    que el pie de figura declara, y lo que 3.5 reporta, es el PERFIL: el mismo
    modelo con el corte movido de 2000 a 2020. Un perfil ancho no identifica
    causa instrumental, y por eso se dibujan los veintiun cortes y no solo
    2013.
    """
    pl = cifras()["escalon_placebo"]
    hip = pl["hipotesis"]
    SER = [("LST_impermeable", "Temperatura urbana", C_IMP),
           ("LST_bosque", "Temperatura forestal", C_BOS),
           ("SUHI", "SUHI (diferencia)", C_SUHI)]

    fig, axes = plt.subplots(3, 1, figsize=(8.4, 8.2), sharex=True)
    for ax, (k, etq, col) in zip(axes, SER):
        pf = pl["series"][k]["perfil"]
        xs = [p["corte"] for p in pf]
        sal = [p["salto_mediano_C"] for p in pf]
        neg = [p["negativos"] for p in pf]
        n = [p["n"] for p in pf]
        # Coincidencia NOMINAL de signos: el 5 % sin corregir por 21 contrastes.
        coin = [i for i, p in enumerate(pf) if p["p_signos"] < 0.05]

        ax.axvspan(hip - 0.5, hip + 0.5, color="#e67e22", alpha=0.16, zorder=0)
        ax.axhline(0, color="#95a5a6", linewidth=0.9, zorder=1)
        ax.bar(xs, sal, width=0.72, color=col, alpha=0.85, zorder=2)
        for i in coin:
            ax.plot(xs[i], sal[i] + (0.06 if sal[i] >= 0 else -0.06), "v" if
                    sal[i] < 0 else "^", color="#b9770e", markersize=5.6,
                    zorder=3)
        ax.set_ylabel("Cambio de nivel\nmediano (°C)")
        ax.set_title(etq, fontsize=10, loc="left")
        ax.grid(axis="y", alpha=0.25, linestyle=":")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)

        gem = ax.twinx()
        frac = [100.0 * q / t for q, t in zip(neg, n)]
        gem.plot(xs, frac, "o:", color="#5d6d7e", markersize=3.2,
                 linewidth=1.0, zorder=4)
        gem.axhline(50, color="#5d6d7e", linewidth=0.7, linestyle="--",
                    alpha=0.6)
        gem.set_ylim(0, 100)
        gem.set_ylabel("ciudades con\ncoeficiente < 0 (%)", fontsize=8.4,
                       color="#5d6d7e")
        gem.tick_params(axis="y", labelsize=7.6, colors="#5d6d7e")
        for s in ("top", "left"):
            gem.spines[s].set_visible(False)

    axes[0].plot([], [], "^", color="#b9770e", markersize=5.6,
                 label="p nominal de la prueba de signos < 0,05")
    axes[0].plot([], [], "o:", color="#5d6d7e", markersize=3.2,
                 label="% de ciudades con coeficiente negativo (eje derecho)")
    axes[0].legend(loc="upper right", fontsize=8.0, frameon=False)
    axes[-1].set_xlabel("Año de corte del modelo de la ecuación (2)")
    axes[-1].set_xticks(list(range(2000, 2021, 2)))
    fig.suptitle("Perfil de cortes alternativos, 2000–2020\n"
                 "sombreado, el corte preespecificado de %d; los demás son "
                 "placebos y cualquier hallazgo en ellos es exploratorio"
                 % hip, fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    guarda(fig, "fig3_perfil_cortes")


# ------------------------------------------------------------------ figura 4
def fig4(ser):
    """La expansion no ordena las tendencias de la SUHI."""
    fuente = cifras()["cobertura"]["por_ciudad"]
    filas = [(c, r) for c, r in sorted(fuente.items())
             if c in ESTUDIO and r.get("factor_urb") is not None
             and r.get("sen_suhi") is not None]
    xs = np.array([r["factor_urb"] for c, r in filas])
    ys = np.array([r["sen_suhi"] for c, r in filas])
    et = [NOMBRE[c] for c, r in filas]
    cl = ["#c0392b"] * len(filas)

    fig, ax = plt.subplots(figsize=(8.0, 5.6))
    ax.scatter(xs, ys, s=72, c=cl, alpha=0.85, edgecolor="white", linewidth=1.2,
               zorder=3)
    # Rotular extremos; las treinta etiquetas se solapaban en el núcleo del gráfico.
    extremos = {int(np.argmin(xs)), int(np.argmax(xs)),
                int(np.argmin(ys)), int(np.argmax(ys))} if len(xs) else set()
    for i in sorted(extremos):
        ax.annotate(et[i], (xs[i], ys[i]), xytext=(6, 4), textcoords="offset points",
                    fontsize=8.1, color="#2c3e50")
    if len(xs) >= 3:
        b, a = np.polyfit(xs, ys, 1)
        gx = np.linspace(xs.min(), xs.max(), 50)
        ax.plot(gx, b * gx + a, "--", color="#34495e", linewidth=1.2, zorder=2)
        r2 = np.corrcoef(xs, ys)[0, 1] ** 2
        ax.text(0.97, 0.05, "R² = " + co(r2, 3), transform=ax.transAxes,
                ha="right", fontsize=11, color="#34495e", fontweight="bold")

    ax.axhline(0, color="#95a5a6", linewidth=0.9)
    ax.set_xlabel("Factor de crecimiento del área impermeable (último / primer año disponible)")
    ax.set_ylabel("Tendencia de la SUHI (°C/década)")
    ax.set_title("Área impermeable y tendencia de la SUHI\n"
                 "una ciudad por punto, sobre las %d del universo" % len(xs),
                 fontsize=10.5)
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
    # El limite nocturno estaba fijado en (-3, 2) de cuando la noche eran doce
    # ciudades con valores mas dispersos: se ajusta al dato, con margen.
    cols_noche = [c for c, _, _, _, _ in SENS if c.startswith("noche")]
    vn = [q for x in orden for q in (f(x.get(c)) for c in cols_noche)
          if q is not None]
    if vn:
        axes[1].set_xlim(min(vn) - 0.35, max(vn) + 0.35)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(
        [NOMBRE[x["ciudad"]] + ("  (control)" if x["ciudad"] in CONTROLES else "")
         for x in orden], fontsize=8.6)
    axes[0].invert_yaxis()
    fig.suptitle("Patrón multisensor de día y noche: contraste por ciudad, "
                 "ventana horaria y resolución", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    guarda(fig, "fig5_patron_multisensor")


# ------------------------------------------------------------------ figura 6
def fig6():
    """Distribucion intraurbana: mediana, p95 y fraccion UTFVI no degradada.

    La brecha se toma de `brecha_C`, que es la MEDIANA DE LAS DIFERENCIAS
    ANUALES EMPAREJADAS, y no se obtiene restando los dos niveles multianuales
    que la figura dibuja: restarlos da otro numero, porque la mediana de una
    diferencia no es la diferencia de medianas.
    """
    fs = [r for r in cifras()["nivel"] if r["ciudad"] in ESTUDIO]
    fs = [r for r in fs if r.get("suhi_med_C") is not None]
    fs.sort(key=lambda r: -(r["extremo_p95_med_C"] or -99))
    y = np.arange(len(fs))

    fig, axes = plt.subplots(1, 2, figsize=(10.2, 6.6), sharey=True,
                             gridspec_kw={"width_ratios": [2.3, 1]})
    ax = axes[0]
    for i, r in enumerate(fs):
        m, p = r["suhi_med_C"], r["extremo_p95_med_C"]
        ax.plot([m, p], [i, i], color="#bdc3c7", linewidth=2.6, zorder=1,
                solid_capstyle="round")
    ax.scatter([r["suhi_med_C"] for r in fs], y, s=46, color=C_SUHI,
               edgecolor="white", linewidth=0.9, zorder=3, label="mediana urbana")
    ax.scatter([r["extremo_p95_med_C"] for r in fs], y, s=46, color=C_IMP,
               marker="D", edgecolor="white", linewidth=0.9, zorder=3,
               label="percentil 95 urbano")
    ax.axvline(0, color="#95a5a6", linewidth=0.9)
    ax.set_xlabel("Exceso sobre el bosque de referencia (°C)")
    ax.legend(fontsize=8.4, frameon=False, loc="lower right")
    ax.grid(axis="x", alpha=0.25, linestyle=":")
    bm = float(np.median([r["brecha_C"] for r in fs
                          if r.get("brecha_C") is not None]))
    ax.set_title("La cola cálida intraurbana\n"
                 "brecha anual emparejada: %s °C en la ciudad típica"
                 % co(bm), fontsize=10)

    ax = axes[1]
    sd = [r.get("utfvi_sin_degradar") for r in fs]
    # Un producto AUSENTE no es un cero: se deja hueco y se dice cuantos faltan.
    hay = [(i, v) for i, v in enumerate(sd) if v is not None]
    ax.barh([i for i, _ in hay], [100.0 * v for _, v in hay], height=0.66,
            color="#16a085", alpha=0.85)
    ax.axvline(10, color="#c0392b", linewidth=1.1, linestyle="--")
    ax.text(10.6, -0.3, " 10 %", fontsize=8.2, color="#c0392b", va="bottom")
    ax.set_xlabel("Dominio urbano en clases UTFVI\nno degradadas (%)")
    ax.grid(axis="x", alpha=0.25, linestyle=":")
    falta = len(fs) - len(hay)
    ax.set_title("Clases UTFVI no degradadas\n%s"
                 % ("sin producto en %d ciudades" % falta if falta
                    else "producto disponible en todas"), fontsize=10)

    for a in axes:
        for s in ("top", "right", "left"):
            a.spines[s].set_visible(False)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels([NOMBRE[r["ciudad"]] for r in fs], fontsize=8.6)
    axes[0].invert_yaxis()
    fig.suptitle("Distribución intraurbana de la LST frente a la referencia "
                 "forestal", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    guarda(fig, "fig6_distribucion_intraurbana")


# ------------------------------------------------------------------ figura 7
def fig7():
    """La isla de calor nocturna, con su cobertura y su desacuerdo.

    Se dibuja el desacuerdo por ciudad a proposito: las medianas de los cuatro
    sensores caben en dos decimas, pero ECOSTRESS y ASTER coinciden en el signo
    en diecinueve de veintiocho ciudades. Una figura que solo mostrara las
    medianas sugeriria que el ordenamiento entre ciudades es interpretable, y
    no lo es con siete noches por ciudad.
    """
    r = lee("resumen_daynight_multiciudad.csv")
    SENS = [("noche_ecostress70m", "ECOSTRESS 70 m", "#8e44ad", "P"),
            ("noche_aster90m", "ASTER 90 m", "#d35400", "D"),
            ("noche_modis1km", "MODIS 1 km", "#16a085", "^"),
            ("noche_viirs1km", "VIIRS 1 km", "#27ae60", "v")]
    base = [x for x in r if f(x.get("noche_ecostress70m")) is not None]
    base.sort(key=lambda x: NOMBRE.get(x["ciudad"], x["ciudad"]).casefold())
    y = np.arange(len(base))

    fig = plt.figure(figsize=(10.2, 9.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[2.5, 1], width_ratios=[2.6, 1],
                          hspace=0.22, wspace=0.08)
    ax = fig.add_subplot(gs[0, 0])
    for col, etq, color, m in SENS:
        v = [f(x.get(col)) for x in base]
        ax.scatter([q for q in v if q is not None],
                   [i for i, q in enumerate(v) if q is not None],
                   s=48, color=color, marker=m, alpha=0.84,
                   edgecolor="white", linewidth=0.8, label=etq, zorder=3)
    for i, x in enumerate(base):
        e, a = f(x.get("noche_ecostress70m")), f(x.get("noche_aster90m"))
        if None not in (e, a):
            ax.plot([e, a], [i, i], color="#bdc3c7", linewidth=1.6, zorder=1)
    ax.axvline(0, color="#95a5a6", linewidth=1.0)
    ax.set_xlabel("SUHI nocturna (°C)")
    ax.set_yticks(y)
    ax.set_yticklabels([NOMBRE[x["ciudad"]] for x in base], fontsize=8.6)
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.25, linestyle=":")
    ax.legend(fontsize=8.2, frameon=False, loc="lower right")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    com = [(f(x["noche_ecostress70m"]), f(x.get("noche_aster90m")))
           for x in base if f(x.get("noche_aster90m")) is not None]
    ac = sum(1 for e, a in com if (e > 0) == (a > 0))
    ax.set_title("Nivel por ciudad y sensor\nECOSTRESS y ASTER coinciden en el "
                 "signo en %d de %d ciudades" % (ac, len(com)),
                 fontsize=10, loc="left")

    # Noches usables: el soporte que impide hablar de tendencia nocturna.
    axn = fig.add_subplot(gs[0, 1], sharey=ax)
    ne = [f(x.get("n_noches_eco")) or 0 for x in base]
    na = [f(x.get("n_noches_aster")) or 0 for x in base]
    axn.barh(y - 0.2, ne, height=0.38, color="#8e44ad", alpha=0.85)
    axn.barh(y + 0.2, na, height=0.38, color="#d35400", alpha=0.85)
    axn.set_xlabel("Noches usables")
    axn.grid(axis="x", alpha=0.25, linestyle=":")
    axn.tick_params(labelleft=False)
    for s in ("top", "right", "left"):
        axn.spines[s].set_visible(False)
    axn.set_title("Soporte temporal", fontsize=10, loc="left")

    # Panel inferior: dia contra noche, que es lo que niega la proporcionalidad.
    axd = fig.add_subplot(gs[1, :])
    xs = [f(x["dia_landsat30m"]) for x in base]
    ys = [f(x["noche_ecostress70m"]) for x in base]
    ok = [i for i, (p, q) in enumerate(zip(xs, ys)) if None not in (p, q)]
    xv = np.array([xs[i] for i in ok])
    yv = np.array([ys[i] for i in ok])
    axd.scatter(xv, yv, s=58, color="#8e44ad", alpha=0.84, edgecolor="white",
                linewidth=0.9, zorder=3)
    # Las ciudades se identifican en el panel superior; se evita solapar etiquetas.
    axd.axhline(0, color="#95a5a6", linewidth=0.9)
    if len(xv) >= 3:
        rr = float(np.corrcoef(xv, yv)[0, 1])
        b, a0 = np.polyfit(xv, yv, 1)
        gx = np.linspace(xv.min(), xv.max(), 50)
        axd.plot(gx, b * gx + a0, "--", color="#34495e", linewidth=1.1)
        axd.text(0.985, 0.08, "r = %s" % co(rr), transform=axd.transAxes,
                 ha="right", fontsize=11, color="#34495e", fontweight="bold")
    axd.set_xlabel("SUHI diurna, Landsat 30 m, mediana 1985-2025 (°C)")
    axd.set_ylabel("SUHI nocturna,\nECOSTRESS 70 m (°C)")
    axd.grid(alpha=0.25, linestyle=":")
    for s in ("top", "right"):
        axd.spines[s].set_visible(False)
    axd.set_title("Asociación descriptiva entre productos con distinto soporte temporal y espacial",
                  fontsize=10, loc="left")

    fig.suptitle("Isla de calor nocturna en las %d ciudades del universo"
                 % len(base), fontsize=11)
    guarda(fig, "fig7_isla_nocturna")


def tabla_hipotesis(_ser=None):
    """Tabla 7: las cuatro hipotesis de cobertura, LEIDAS del JSON.

    Esta funcion recalculaba los cuatro R2 por su cuenta y daba otros numeros
    que el manuscrito -0,002, 0,049, 0,117 y 0,116 sobre veintinueve ciudades,
    frente a 0,004, 0,015, 0,044 y 0,077 sobre treinta-, porque definia el
    factor de crecimiento contra 1985 en lugar de contra el primer ano con
    cobertura y perdia la ciudad sin 1985. Dos estimadores del mismo numero
    terminan contradiciendose, de modo que aqui queda uno: el de
    build_cifras_manuscrito.py, que es el que cita el articulo.
    """
    h = cifras()["cobertura"]["hipotesis"]
    ETQ = [("crecimiento_area_impermeable",
            "Crecimiento del área impermeable (factor último / primer año)"),
           ("cambio_decenal_area_impermeable",
            "Cambio decenal del área impermeable"),
           ("cambio_decenal_area_bosque", "Cambio decenal del área de bosque"),
           ("perdida_acumulada_de_bosque", "Pérdida acumulada de bosque")]
    print("\nTabla 7 · hipotesis de cobertura (R2 frente a la tendencia "
          "de la SUHI)")
    filas = []
    for k, etq in ETQ:
        v = h.get(k) or {}
        filas.append((etq, v.get("R2"), v.get("r"), v.get("n")))
        print("  %-58s R2 = %.3f  r = %+.3f  (n = %s)"
              % (etq, v.get("R2") or float("nan"), v.get("r") or float("nan"),
                 v.get("n")))
    fp = os.path.join(OUT, "tabla7_hipotesis_cobertura.csv")
    os.makedirs(OUT, exist_ok=True)
    with io.open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["hipotesis", "R2", "r", "n_ciudades"])
        for etq, r2, r, n in filas:
            w.writerow([etq, None if r2 is None else round(r2, 3),
                        None if r is None else round(r, 3), n])
    print("  -> %s" % fp)
    return filas

def fig8():
    """Figura 8: la dibuja fig_sensibilidad_referencia.py, con sus datos."""
    aqui = os.path.dirname(os.path.abspath(__file__))
    cmd = [sys.executable, os.path.join(aqui, "fig_sensibilidad_referencia.py"),
           "--out", OUT]
    r = subprocess.run(cmd, cwd=aqui)
    if r.returncode != 0:
        raise RuntimeError("fig_sensibilidad_referencia.py rc=%d" % r.returncode)


def fig9(ciudad="aguaytia", anios=(2022, 2023)):
    """Dos anos sueltos frente a la frecuencia multianual, y las 29 ciudades.

    Los mapas anuales usan el mismo cero que la frecuencia -la mediana del
    nucleo comun-, de modo que lo que cambia entre ellos no es el dominio.
    """
    import rasterio
    from matplotlib.colors import BoundaryNorm, ListedColormap
    base = os.path.join(config.OUTPUT_DIR, ciudad)
    with rasterio.open(os.path.join(base, "focos_persistentes.tif")) as ds:
        frec, nuc = ds.read(1), ds.read(2) == 1
    # Ventana: la mancha conexa mayor del nucleo, con margen.
    from scipy import ndimage as ndi
    et, _ = ndi.label(ndi.binary_dilation(nuc, iterations=12))
    mayor = np.bincount(et[nuc]).argmax()
    yy, xx = np.where(nuc & (et == mayor))
    v = (slice(max(yy.min() - 8, 0), yy.max() + 9),
         slice(max(xx.min() - 8, 0), xx.max() + 9))

    fig = plt.figure(figsize=(10.2, 9.6))
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 2.1], hspace=0.2, wspace=0.05)
    c_ex = ListedColormap(["#4575b4", "#ffffbf", "#feb24c", "#e34a33", "#7f0000"])
    c_fr = ListedColormap(["#4575b4", "#ffffbf", "#feb24c", "#bd0026"])
    for i, y in enumerate(anios):
        with rasterio.open(os.path.join(base, str(y),
                                        "LST_landsat_%d.tif" % y)) as ds:
            lst = ds.read(1).astype(float)
            lst[lst == ds.nodata] = np.nan
        ex = np.where(nuc, lst - np.nanmedian(lst[nuc]), np.nan)
        ax = fig.add_subplot(gs[0, i])
        m1 = ax.imshow(ex[v], cmap=c_ex, interpolation="nearest",
                       norm=BoundaryNorm([-99, 0, 1, 2, 4, 99], 5))
        ax.set_title("%s, exceso en %d" % (NOMBRE[ciudad], y), fontsize=10)
        ax.set_xticks([]), ax.set_yticks([])
    cb = fig.colorbar(m1, ax=fig.axes[:2], orientation="horizontal",
                      fraction=0.07, pad=0.04, ticks=[0, 1, 2, 4])
    cb.ax.set_xticklabels(["0", "+1", "+2", "+4"], fontsize=8)
    cb.set_label("Exceso sobre la mediana del núcleo (°C)", fontsize=8.6)
    ax = fig.add_subplot(gs[0, 2])
    m2 = ax.imshow(np.where(nuc, frec, np.nan)[v], cmap=c_fr,
                   interpolation="nearest",
                   norm=BoundaryNorm([0, 25, 50, 75, 100.1], 4))
    ax.set_title("Frecuencia, 2013-2025", fontsize=10)
    ax.set_xticks([]), ax.set_yticks([])
    cb = fig.colorbar(m2, ax=ax, orientation="horizontal", fraction=0.07,
                      pad=0.04, ticks=[0, 25, 50, 75, 100])
    cb.ax.set_xticklabels(["0", "25", "50", "75", "100"], fontsize=8)
    cb.set_label("Años con exceso ≥ 2 °C (%)", fontsize=8.6)

    fs = [r for r in lee("focos_persistentes_multiciudad.csv")
          if r["estado"] == "ok"]
    fs.sort(key=lambda r: -float(r["frac_foco_persistente"]))
    y = np.arange(len(fs))
    a = [100 * float(r["frac_alguna_vez"]) for r in fs]
    p = [100 * float(r["frac_foco_persistente"]) for r in fs]
    ax = fig.add_subplot(gs[1, :])
    ax.barh(y, a, height=0.72, color="#d5d8dc", label="al menos un año")
    ax.barh(y, p, height=0.72, color="#bd0026",
            label="al menos el 75 % de los años (foco persistente)")
    for i, q in enumerate(p):
        ax.text(q + 0.5, i, co(q, 1), va="center", fontsize=7.6)
    ax.set_yticks(y)
    ax.set_yticklabels([NOMBRE[r["ciudad"]] for r in fs], fontsize=8.4)
    ax.invert_yaxis()
    ax.set_xlabel("Núcleo impermeable común con exceso ≥ 2 °C (%)")
    ax.legend(fontsize=8.4, frameon=False, loc="lower center", ncol=2,
              bbox_to_anchor=(0.5, 0.965))
    ax.grid(axis="x", alpha=0.25, linestyle=":")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    guarda(fig, "fig9_focos_persistentes")


def main():
    ser = series_por_ciudad()
    print("serie larga: %d ciudades del universo (%d en total)"
          % (len(ser), len(ESTUDIO)))
    if not ser:
        print("sin descomposicion_suhi_multiciudad.csv: no se puede continuar")
        return 1
    # Un fallo ya NO se traga: antes se imprimia y se devolvia 0 igual, de modo
    # que una figura rota pasaba por buena en cualquier cadena que llamara aqui.
    fallos = []
    for nombre, fn in (("fig1", fig1), ("fig2", lambda: fig2(ser)),
                       ("fig3", fig3), ("fig4", lambda: fig4(ser)),
                       ("fig5", fig5), ("fig6", fig6), ("fig7", fig7),
                       ("fig8", fig8), ("fig9", fig9),
                       ("tabla7", lambda: tabla_hipotesis(ser))):
        try:
            fn()
        except Exception as e:                            # noqa: BLE001
            fallos.append(nombre)
            print("  %s FALLO: %s: %s" % (nombre, type(e).__name__, str(e)[:200]))
    print("\n-> %s" % OUT)
    if fallos:
        print("FALLARON: %s" % ", ".join(fallos))
        return 1
    print("las nueve figuras y la tabla 7, al dia")
    return 0


if __name__ == "__main__":
    sys.exit(main())
