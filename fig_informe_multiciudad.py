# -*- coding: utf-8 -*-
"""FIGURAS DE SINTESIS: las 15 ciudades en un solo grafico cada vez.

Los reportes por ciudad ya tienen la figura de cada una. Lo que falta para el
informe y la presentacion es lo contrario: poder comparar las quince de un
vistazo. Todas las figuras salen de los consolidados multiciudad que ya estan en
disco, sin recomputar nada.

Se generan las DOS series en paralelo donde tiene sentido (MapBiomas y Dynamic
World, §9.1) y NUNCA se mezclan en la misma barra.

Salidas en <OUTPUT_DIR>/informe/figuras/:
  f01_ranking_suhi.png        SUHI por ciudad, MapBiomas y DW lado a lado
  f02_series_todas.png        serie anual de las 15, un panel por ciudad
  f03_tendencias.png          pendiente de Sen por ciudad, con significacion
  f04_dia_noche.png           dia vs noche por sensor
  f05_terminos.png            los dos terminos del SUHI por ciudad
  f06_indices.png             ISU, RVC, ITC y capacidad de enfriamiento
  f07_clases_mapbiomas.png    contraste termico de cada clase MapBiomas usada
  f08_efecto_mes.png          mapa de calor ciudad x mes
  f09_rsei_eras.png           RSEI por era de sensor

Uso:
    python fig_informe_multiciudad.py
"""

from __future__ import annotations

import csv
import functools
import io
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import config
from procedencia import sello
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

D = config.OUTPUT_DIR
OUT = os.path.join(D, "informe", "figuras")
NOM = {"bagua_grande": "Bagua Grande", "chachapoyas": "Chachapoyas",
       "iquitos": "Iquitos", "jaen": "Jaén", "la_merced": "La Merced",
       "moyobamba": "Moyobamba", "nueva_cajamarca": "N. Cajamarca",
       "pucallpa": "Pucallpa", "puerto_maldonado": "Pto. Maldonado",
       "rioja": "Rioja", "satipo": "Satipo", "tarapoto": "Tarapoto",
       "tingo_maria": "Tingo María", "tocache": "Tocache",
       "yurimaguas": "Yurimaguas"}
C_MB, C_DW = "#c0392b", "#2874a6"
MESES = ["ene", "feb", "mar", "abr", "may", "jun",
         "jul", "ago", "sep", "oct", "nov", "dic"]


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def _csv(nombre, root=None):
    fp = os.path.join(root or D, nombre)
    if not os.path.isfile(fp):
        return []
    with io.open(fp, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _json(nombre, root=None):
    fp = os.path.join(root or D, nombre)
    if not os.path.isfile(fp):
        return {}
    with io.open(fp, encoding="utf-8") as fh:
        return json.load(fh)


def _estilo(ax):
    ax.grid(True, color="#e9e9e9", lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def _guarda(fig, nombre):
    os.makedirs(OUT, exist_ok=True)
    fp = os.path.join(OUT, nombre)
    fig.savefig(fp, dpi=130, bbox_inches="tight")
    plt.close(fig)
    print(f"  {nombre}")
    return fp


# ---------------------------------------------------------------------------
def serie_ciudad(city, serie):
    """{anio: SUHI} de la serie indicada, solo anios publicables."""
    fp = os.path.join(config.city_output_dir(city),
                      f"resumen_anual_{serie}.csv")
    out = {}
    for r in _csv(os.path.basename(fp), os.path.dirname(fp)):
        y, v = _num(r.get("anio")), _num(r.get("SUHI_A_expansion_C"))
        if y is None or v is None:
            continue
        # el control de calidad marca con 'flag_calidad'; se conservan los anios
        # utilizables (publicable y valido) y se descartan los descartados
        flag = (r.get("flag_calidad") or "").strip()
        if flag.startswith("descartado") or flag.startswith("insuficiente"):
            continue
        out[int(y)] = v
    return out


def f01_ranking():
    """SUHI mediano por ciudad, las dos series en paralelo."""
    filas = []
    for c in TODAS:
        mb = list(serie_ciudad(c, "mapbiomas").values())
        dw = list(serie_ciudad(c, "dw").values())
        filas.append((c, float(np.median(mb)) if mb else None,
                      float(np.median(dw)) if dw else None,
                      len(mb), len(dw)))
    filas = [f for f in filas if f[1] is not None or f[2] is not None]
    filas.sort(key=lambda t: -(t[1] if t[1] is not None else t[2]))
    y = np.arange(len(filas))
    fig, ax = plt.subplots(figsize=(10, 6.2))
    h = 0.38
    ax.barh(y + h / 2, [f[1] or 0 for f in filas], height=h, color=C_MB,
            label="MapBiomas C4 (1985–2025, 30 m)")
    ax.barh(y - h / 2, [f[2] or 0 for f in filas], height=h, color=C_DW,
            label="Dynamic World (2016–2025, 10 m)")
    for i, f in enumerate(filas):
        if f[1] is not None:
            ax.text(f[1] + 0.08, i + h / 2, f"{f[1]:.1f}", va="center",
                    fontsize=7.5, color=C_MB)
        if f[2] is not None:
            ax.text(f[2] + 0.08, i - h / 2, f"{f[2]:.1f}", va="center",
                    fontsize=7.5, color=C_DW)
    ax.set_yticks(y, [NOM[f[0]] for f in filas], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("SUHI diurna mediana (°C)")
    ax.set_title("Intensidad SUHI diurna por ciudad — las dos series, sin mezclar")
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    _estilo(ax)
    return _guarda(fig, "f01_ranking_suhi.png")


def f02_series():
    """Serie anual de las 15, un panel por ciudad y misma escala.

    Cuatro columnas y no tres: la lamina de la presentacion es 16:9, y con la
    reticula alta los paneles salian estrechos y las series ilegibles.
    """
    # 18 x 8.8 es la proporcion del hueco que deja la lamina 16:9 bajo el
    # titulo: con mas alto la figura se escala por altura y sobra margen lateral
    fig, axes = plt.subplots(4, 4, figsize=(18, 8.8), sharex=True, sharey=True)
    todos = []
    for c in TODAS:
        todos += list(serie_ciudad(c, "mapbiomas").values())
    lo, hi = (np.percentile(todos, 1), np.percentile(todos, 99)) if todos else (0, 10)
    for ax, c in zip(axes.ravel(), TODAS):
        mb, dw = serie_ciudad(c, "mapbiomas"), serie_ciudad(c, "dw")
        if mb:
            xs = sorted(mb)
            ax.plot(xs, [mb[x] for x in xs], "o-", color=C_MB, lw=1.4, ms=2.6,
                    label="MapBiomas")
        if dw:
            xs = sorted(dw)
            ax.plot(xs, [dw[x] for x in xs], "s-", color=C_DW, lw=1.4, ms=2.6,
                    label="Dynamic World")
        ax.set_title(NOM[c], fontsize=10)
        ax.set_ylim(max(0, lo - 1), hi + 1)
        _estilo(ax)
    for ax in axes.ravel()[len(TODAS):]:
        ax.set_visible(False)
    # leyenda propia: el primer panel puede no tener las dos series y entonces
    # legend() se queda sin nada que dibujar
    from matplotlib.lines import Line2D
    axes[0, 0].legend(handles=[
        Line2D([], [], color=C_MB, marker="o", ms=3, lw=1.4, label="MapBiomas C4"),
        Line2D([], [], color=C_DW, marker="s", ms=3, lw=1.4,
               label="Dynamic World")], fontsize=8, frameon=False,
        loc="upper left")
    # La reticula tiene un hueco (15 ciudades en 16 celdas): en esa columna el
    # eje de anos hay que devolverselo al panel de encima, que con sharex lo
    # tenia oculto por no ser el ultimo de su columna.
    nfil, ncol = axes.shape
    for j in range(ncol):
        for i in range(nfil - 1, -1, -1):
            if axes[i, j].get_visible():
                axes[i, j].set_xlabel("Año")
                axes[i, j].tick_params(labelbottom=True)
                break
    for ax in axes[:, 0]:
        ax.set_ylabel("SUHI (°C)")
    fig.suptitle("Serie anual de SUHI diurna — 15 ciudades, misma escala",
                 fontsize=13)
    fig.tight_layout()
    return _guarda(fig, "f02_series_todas.png")


def f03_tendencias():
    """Pendiente de Sen del SUHI por ciudad, MapBiomas."""
    filas = []
    for c in TODAS:
        d = _json("descomposicion_suhi.json", config.city_output_dir(c))
        b = ((d.get("series") or {}).get("mapbiomas") or {}).get("tendencias") or {}
        s = _num((b.get("SUHI") or {}).get("sen"))
        p = _num((b.get("SUHI") or {}).get("p"))
        if s is not None:
            filas.append((c, s, p))
    if not filas:
        return None
    filas.sort(key=lambda t: t[1])
    y = np.arange(len(filas))
    col = ["#c0392b" if (f[2] is not None and f[2] < 0.05 and f[1] > 0)
           else "#2874a6" if (f[2] is not None and f[2] < 0.05)
           else "#bbbbbb" for f in filas]
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    ax.barh(y, [f[1] for f in filas], color=col, height=0.62)
    ax.axvline(0, color="#555", lw=0.9)
    for i, f in enumerate(filas):
        sig = "" if (f[2] is None or f[2] >= 0.05) else " *"
        ax.text(f[1] + (0.002 if f[1] >= 0 else -0.002), i,
                f"{f[1]:+.3f}{sig}", va="center",
                ha="left" if f[1] >= 0 else "right", fontsize=7.5)
    ax.set_yticks(y, [NOM[f[0]] for f in filas], fontsize=9)
    ax.set_xlabel("Tendencia del SUHI (°C/año, pendiente de Sen)")
    ax.set_title("¿Se está intensificando la isla de calor? — serie MapBiomas")
    ax.text(0.99, 0.02, "* significativa (Mann-Kendall p<0.05) · gris: no significativa",
            transform=ax.transAxes, ha="right", fontsize=7.5, color="#666")
    _estilo(ax)
    return _guarda(fig, "f03_tendencias.png")


def f04_dia_noche():
    """Dia y noche por sensor: la nocturna es real pero un orden menor."""
    rs = {r["ciudad"]: r for r in _csv("resumen_daynight_multiciudad.csv")}
    cols = [("dia_landsat30m", "Día · Landsat 30 m", "#c0392b"),
            ("dia_modis1km", "Día · MODIS 1 km", "#e59866"),
            ("noche_modis1km", "Noche · MODIS 1 km", "#2874a6"),
            ("noche_ecostress70m", "Noche · ECOSTRESS 70 m", "#5f4b8b"),
            ("noche_aster90m", "Noche · ASTER 90 m", "#17a589")]
    ciudades = [c for c in TODAS if c in rs]
    x = np.arange(len(ciudades))
    w = 0.16
    fig, ax = plt.subplots(figsize=(13, 5.6))
    for j, (k, etq, col) in enumerate(cols):
        v = [_num(rs[c].get(k)) for c in ciudades]
        ax.bar(x + (j - 2) * w, [0 if q is None else q for q in v], width=w,
               color=col, label=etq)
    ax.axhline(0, color="#555", lw=0.9)
    ax.set_xticks(x, [NOM[c] for c in ciudades], rotation=35, ha="right",
                  fontsize=8.5)
    ax.set_ylabel("SUHI (°C)")
    ax.set_title("SUHI diurna y nocturna por sensor — la nocturna es real, "
                 "pero un orden de magnitud menor")
    ax.legend(fontsize=8, frameon=False, ncol=5, loc="upper center")
    _estilo(ax)
    return _guarda(fig, "f04_dia_noche.png")


def f05_terminos():
    """Los dos terminos: cuanto es ciudad caliente y cuanto bosque frio."""
    rs = _csv("descomposicion_suhi_multiciudad.csv")
    por_c = {}
    for r in rs:
        if r.get("serie") != "mapbiomas":
            continue
        u, b = _num(r.get("LST_impermeable_C")), _num(r.get("LST_bosque_C"))
        if None in (u, b):
            continue
        por_c.setdefault(r["ciudad"], []).append((u, b))
    filas = [(c, float(np.median([q[0] for q in v])),
              float(np.median([q[1] for q in v])))
             for c, v in por_c.items() if v]
    if not filas:
        return None
    filas.sort(key=lambda t: -(t[1] - t[2]))
    y = np.arange(len(filas))
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.hlines(y, [f[2] for f in filas], [f[1] for f in filas],
              color="#cccccc", lw=3, zorder=1)
    ax.scatter([f[2] for f in filas], y, s=42, color="#17a589", zorder=3,
               label="LST del bosque de referencia")
    ax.scatter([f[1] for f in filas], y, s=42, color="#c0392b", zorder=3,
               label="LST de la superficie impermeable")
    for i, f in enumerate(filas):
        ax.text(f[1] + 0.25, i, f"Δ{f[1]-f[2]:.1f}", va="center", fontsize=7.5,
                color="#555")
    ax.set_yticks(y, [NOM[f[0]] for f in filas], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("LST mediana (°C)")
    ax.set_title("Los dos términos del SUHI: la distancia entre ambos ES el SUHI")
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    _estilo(ax)
    return _guarda(fig, "f05_terminos.png")


def f06_indices():
    """Indices derivados comparables entre ciudades."""
    ind, cev = {}, {}
    for r in _csv("indices_suhi_multiciudad.csv"):
        ind.setdefault(r["ciudad"], []).append(r)
    for r in _csv("cev_multiciudad.csv"):
        cev.setdefault(r["ciudad"], []).append(_num(r.get("CEV_C")))
    paneles = [("ISU_pct", "Superficie urbana impermeable (%)", "#c0392b"),
               ("RVC", "Razón verde/construido", "#17a589"),
               ("ITC_C", "Índice térmico de la cobertura (°C)", "#e59866"),
               (None, "Enfriamiento del verde urbano (°C)", "#2874a6")]
    fig, axes = plt.subplots(1, 4, figsize=(15, 5.4))
    for ax, (k, etq, col) in zip(axes, paneles):
        vals = []
        for c in TODAS:
            if k is None:
                v = [q for q in cev.get(c, []) if q is not None]
                vals.append((c, float(np.median(v)) if v else None))
            else:
                v = [_num(r.get(k)) for r in ind.get(c, [])]
                v = [q for q in v if q is not None]
                vals.append((c, v[-1] if v else None))
        vals = [q for q in vals if q[1] is not None]
        vals.sort(key=lambda t: t[1])
        ax.barh(np.arange(len(vals)), [q[1] for q in vals], color=col,
                height=0.66)
        ax.set_yticks(np.arange(len(vals)), [NOM[q[0]] for q in vals],
                      fontsize=7.5)
        ax.set_title(etq, fontsize=10)
        _estilo(ax)
    fig.suptitle("Índices derivados por ciudad — estado más reciente", fontsize=13)
    fig.tight_layout()
    return _guarda(fig, "f06_indices.png")


def f07_clases():
    """Cuanto mas caliente que el bosque esta cada clase MapBiomas usada."""
    rs = _csv("leyenda_mapbiomas_c4_uso.csv")
    filas = [(r["nombre"].replace("_", " "), _num(r.get("contraste_vs_bosque_C")),
              _num(r.get("n_ciudades")), (r.get("uso_en_el_protocolo") or "")[:12])
             for r in rs]
    filas = [f for f in filas if f[1] is not None]
    filas.sort(key=lambda t: t[1])
    col = ["#c0392b" if f[3].startswith("NUMERADOR") else
           "#7f8c8d" if f[3].startswith("EXCLUIDA") else
           "#2874a6" if f[3].startswith("REFERENCIA") else "#e59866"
           for f in filas]
    fig, ax = plt.subplots(figsize=(10, 6.4))
    ax.barh(np.arange(len(filas)), [f[1] for f in filas], color=col, height=0.66)
    for i, f in enumerate(filas):
        ax.text(f[1] + 0.12, i, f"{f[1]:+.1f} °C  ({int(f[2])} ciudades)",
                va="center", fontsize=7.5, color="#555")
    ax.set_yticks(np.arange(len(filas)), [f[0] for f in filas], fontsize=8.5)
    ax.set_xlabel("Exceso de LST sobre el bosque de tierra firme (°C)")
    ax.set_title("Firma térmica de cada clase MapBiomas C4 presente en los AOI")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color="#c0392b", label="numerador del SUHI"),
                       Patch(color="#2874a6", label="referencia"),
                       Patch(color="#7f8c8d", label="excluida"),
                       Patch(color="#e59866", label="diagnóstico")],
              fontsize=8, frameon=False, loc="lower right")
    _estilo(ax)
    return _guarda(fig, "f07_clases_mapbiomas.png")


def f08_efecto_mes():
    """Mapa de calor ciudad x mes del efecto sobre la LST del impermeable."""
    rs = _csv("efecto_mes_multiciudad.csv")
    M = np.full((len(TODAS), 12), np.nan)
    for r in rs:
        if r["ciudad"] not in TODAS or r["mes"] not in MESES:
            continue
        v = _num(r.get("efecto_LST_impermeable_C_por_10pp"))
        if v is not None:
            M[TODAS.index(r["ciudad"]), MESES.index(r["mes"])] = v
    if np.isnan(M).all():
        return None
    lim = float(np.nanmax(np.abs(M)))
    fig, ax = plt.subplots(figsize=(10, 6.2))
    im = ax.imshow(M, cmap="RdBu_r", vmin=-lim, vmax=lim, aspect="auto")
    ax.set_xticks(range(12), [m.capitalize() for m in MESES], fontsize=9)
    ax.set_yticks(range(len(TODAS)), [NOM[c] for c in TODAS], fontsize=8.5)
    for i in range(len(TODAS)):
        for j in range(12):
            if not np.isnan(M[i, j]):
                ax.text(j, i, f"{M[i, j]:+.1f}", ha="center", va="center",
                        fontsize=6.2,
                        color="white" if abs(M[i, j]) > 0.6 * lim else "#333")
    fig.colorbar(im, ax=ax, label="°C por cada +10 pp de escenas del mes")
    ax.set_title("Efecto del mes de captura sobre la LST del impermeable\n"
                 "«julio enfría, octubre calienta» vale en el conjunto, "
                 "no en cada ciudad", fontsize=11)
    return _guarda(fig, "f08_efecto_mes.png")


def f09_rsei():
    """RSEI por era de sensor: la serie no cruza 2013."""
    filas = []
    for c in TODAS:
        d = _json("rsei.json", config.city_output_dir(c))
        if not d:
            continue
        a = (d.get("tendencia_aoi_era_TM_ETM") or {})
        b = (d.get("tendencia_aoi_era_OLI") or {})
        filas.append((c, _num(a.get("sen_por_anio")), _num(a.get("p_mann_kendall")),
                      _num(b.get("sen_por_anio")), _num(b.get("p_mann_kendall")),
                      _num((d.get("escalon_2013") or {}).get("salto"))))
    if not filas:
        return None
    filas.sort(key=lambda t: (t[1] if t[1] is not None else 0))
    y = np.arange(len(filas))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.8),
                                 gridspec_kw={"width_ratios": [2, 1]})
    w = 0.38
    for j, (i_s, i_p, etq, col) in enumerate(
            [(1, 2, "1985–2012 (TM/ETM+)", "#2874a6"),
             (3, 4, "2013–2025 (OLI)", "#c0392b")]):
        v = [f[i_s] or 0 for f in filas]
        al = [1.0 if (f[i_p] is not None and f[i_p] < 0.05) else 0.35
              for f in filas]
        for k, (vv, aa) in enumerate(zip(v, al)):
            a1.barh(k + (j - 0.5) * w, vv, height=w, color=col, alpha=aa)
    a1.axvline(0, color="#555", lw=0.9)
    a1.set_yticks(y, [NOM[f[0]] for f in filas], fontsize=8.5)
    a1.set_xlabel("Tendencia del RSEI (por año)")
    a1.set_title("Calidad ecológica: tendencia DENTRO de cada era de sensor")
    from matplotlib.patches import Patch
    a1.legend(handles=[Patch(color="#2874a6", label="1985–2012 (TM/ETM+)"),
                       Patch(color="#c0392b", label="2013–2025 (OLI)"),
                       Patch(color="#999999", alpha=0.35,
                             label="translúcido: no significativa")],
              fontsize=8, frameon=False, loc="lower left")
    _estilo(a1)
    a2.barh(y, [f[5] or 0 for f in filas], color="#e59866", height=0.62)
    a2.set_yticks(y, [])
    a2.set_xlabel("Escalón del cambio de sensor en 2013")
    a2.set_title("Por qué no hay tendencia\nde periodo completo", fontsize=10)
    a2.axvline(0, color="#555", lw=0.9)
    _estilo(a2)
    fig.tight_layout()
    return _guarda(fig, "f09_rsei_eras.png")


def f10_lineas_todas():
    """Las 15 series en UN solo grafico, con el efecto de las fechas debajo.

    Misma estructura que la Figura 1 de cada reporte -serie arriba, efecto de las
    fechas de captura abajo, eje X compartido- pero con las quince ciudades a la
    vez, para ver si los altibajos son de cada ciudad o del calendario comun.
    """
    ses = {}
    for r in _csv("sesgo_muestreo_multiciudad.csv"):
        v = _num(r.get("sesgo_SUHI_C"))
        y = _num(r.get("anio"))
        if v is not None and y is not None:
            ses.setdefault(int(y), []).append(v)

    fig = plt.figure(figsize=(13.5, 8.2))
    gs = fig.add_gridspec(2, 1, height_ratios=[3.1, 1.25], hspace=0.10)
    ax = fig.add_subplot(gs[0, 0])
    axb = fig.add_subplot(gs[1, 0], sharex=ax)

    cmap = plt.get_cmap("tab20")
    med_por_anio = {}
    for i, c in enumerate(TODAS):
        s = serie_ciudad(c, "mapbiomas")
        if not s:
            continue
        xs = sorted(s)
        ax.plot(xs, [s[x] for x in xs], "-", lw=1.5, ms=2.4, marker="o",
                color=cmap(i % 20), alpha=0.9, label=NOM[c])
        for x in xs:
            med_por_anio.setdefault(x, []).append(s[x])
    xs = sorted(med_por_anio)
    ax.plot(xs, [float(np.median(med_por_anio[x])) for x in xs], "-",
            color="black", lw=2.6, alpha=0.85, label="mediana de las 15")
    ax.set_ylabel("SUHI diurna (°C)")
    ax.set_title("Intensidad SUHI anual de las 15 ciudades y efecto de las "
                 "fechas de captura")
    ax.legend(fontsize=7.5, frameon=False, ncol=4, loc="upper left")
    plt.setp(ax.get_xticklabels(), visible=False)
    _estilo(ax)

    ys = sorted(ses)
    vs = [float(np.median(ses[y])) for y in ys]
    lo = [float(np.percentile(ses[y], 25)) for y in ys]
    hi = [float(np.percentile(ses[y], 75)) for y in ys]
    axb.fill_between(ys, lo, hi, color="#bbbbbb", alpha=0.45,
                     label="rango intercuartílico de las 15")
    axb.bar(ys, vs, width=0.8, lw=0,
            color=["#c0392b" if v > 0 else "#2874a6" for v in vs],
            label="mediana del efecto de las fechas")
    axb.axhline(0, color="#666", lw=0.8)
    axb.set_ylabel("Efecto de las FECHAS\nde captura (°C)", fontsize=8)
    axb.set_xlabel("Año")
    axb.legend(fontsize=7.5, frameon=False, ncol=2, loc="upper left")
    _estilo(axb)
    axb.text(0.995, 0.06,
             "▲ el año sale más caliente por sus fechas   ·   ▼ más frío",
             transform=axb.transAxes, ha="right", fontsize=7.5, color="#666")
    return _guarda(fig, "f10_lineas_todas.png")


def f11_crecimiento():
    """Expansion de la superficie impermeable y su huella maxima del periodo."""
    cob = {}
    for r in _csv("drivers_cobertura_multiciudad.csv"):
        y, v = _num(r.get("anio")), _num(r.get("impermeable_ha"))
        if y is not None and v is not None:
            cob.setdefault(r["ciudad"], {})[int(y)] = v
    if not cob:
        return None
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 6.0),
                                 gridspec_kw={"width_ratios": [1.35, 1]})
    cmap = plt.get_cmap("tab20")
    for i, c in enumerate(TODAS):
        d = cob.get(c) or {}
        if not d:
            continue
        xs = sorted(d)
        a1.plot(xs, [d[x] for x in xs], "-", lw=1.6, color=cmap(i % 20),
                label=NOM[c])
    a1.set_yscale("log")
    a1.set_xlabel("Año"); a1.set_ylabel("Superficie impermeable (ha, escala log)")
    a1.set_title("Expansión de la superficie impermeable (MapBiomas C4)")
    a1.legend(fontsize=7, frameon=False, ncol=3, loc="upper left")
    _estilo(a1)

    filas = []
    for c in TODAS:
        d = cob.get(c) or {}
        if len(d) < 5:
            continue
        y0, y1 = min(d), max(d)
        filas.append((c, d[y0], d[y1], y0, y1))
    filas.sort(key=lambda t: t[2] - t[1])
    y = np.arange(len(filas))
    a2.barh(y, [f[2] - f[1] for f in filas], color="#c0392b", height=0.62)
    for i, f in enumerate(filas):
        fac = (f[2] / f[1]) if f[1] else float("nan")
        a2.text(f[2] - f[1], i, f"  ×{fac:.1f}", va="center", fontsize=7.5,
                color="#555")
    a2.set_yticks(y, [NOM[f[0]] for f in filas], fontsize=8.5)
    a2.set_xlabel("Hectáreas impermeables ganadas en el periodo")
    a2.set_title(f"Crecimiento neto {filas[0][3]}–{filas[0][4]}\n"
                 f"(× = cuántas veces se multiplicó)", fontsize=10)
    _estilo(a2)
    fig.tight_layout()
    return _guarda(fig, "f11_crecimiento_urbano.png")


def f12_horarios():
    """A que hora mira cada satelite, ciudad por ciudad.

    La hora del paso decide en que punto de la curva diurna se mide la
    superficie: dos sensores con horas distintas NO son directamente
    comparables, y sin esta figura esa advertencia queda en abstracto.
    """
    def _hm(s):
        try:
            h, m = str(s).split(":")
            return int(h) + int(m) / 60.0
        except (ValueError, AttributeError):
            return None

    rs = _csv("horas_adquisicion_multiciudad.csv")
    if not rs:
        return None
    SENS = [("Landsat", "dia"), ("MODIS", "dia"), ("VIIRS", "dia"),
            ("ECOSTRESS", "dia"), ("ASTER", "dia"),
            ("MODIS", "noche"), ("VIIRS", "noche"),
            ("ECOSTRESS", "noche"), ("ASTER", "noche")]
    COL = {"Landsat": "#c0392b", "MODIS": "#e59866", "VIIRS": "#17a589",
           "ECOSTRESS": "#5f4b8b", "ASTER": "#2874a6"}
    d = {}
    for r in rs:
        k = (r.get("sensor"), r.get("fase"))
        if k not in SENS or r.get("ciudad") not in TODAS:
            continue
        for campo in ("hora_min", "hora_mediana", "hora_max"):
            v = _hm(r.get(campo))
            if v is not None:
                d.setdefault((r["ciudad"], k), {}).setdefault(campo, []).append(v)

    def _noc(h):
        """De noche el rango cruza medianoche: 22:00-02:00 se dibujaria como
        una barra de 2 a 22 h, que es justo lo contrario de lo que pasa. Se
        desplazan las horas de madrugada al otro lado del corte."""
        return h + 24.0 if h < 12.0 else h

    fig, axes = plt.subplots(1, 2, figsize=(15, 6.6), sharey=True)
    for ax, fase, tit in ((axes[0], "dia", "Día"), (axes[1], "noche", "Noche")):
        sens = [s for s in SENS if s[1] == fase]
        y = np.arange(len(TODAS))
        alto = 0.8 / max(len(sens), 1)
        for j, k in enumerate(sens):
            off = (j - (len(sens) - 1) / 2) * alto
            for i, c in enumerate(TODAS):
                v = d.get((c, k))
                if not v:
                    continue
                f = _noc if fase == "noche" else (lambda x: x)
                lo = float(np.min([f(x) for x in v.get("hora_min", [np.nan])]))
                hi = float(np.max([f(x) for x in v.get("hora_max", [np.nan])]))
                me = float(np.median([f(x) for x in
                                      v.get("hora_mediana", [np.nan])]))
                if not np.isfinite(lo) or not np.isfinite(hi):
                    continue
                ax.plot([lo, hi], [i + off, i + off], "-", color=COL[k[0]],
                        lw=3.2, alpha=0.45, solid_capstyle="round")
                ax.plot([me], [i + off], "|", color=COL[k[0]], ms=9, mew=2)
        ax.set_yticks(y, [NOM[c] for c in TODAS], fontsize=9)
        ax.invert_yaxis()
        ax.set_xlabel("Hora local de Perú (UTC−5)")
        ax.set_title(f"{tit} — rango de horas de paso y su mediana", fontsize=11)
        if fase == "noche":
            # el eje va de la tarde a la madrugada: se reetiqueta modulo 24
            t0, t1 = ax.get_xlim()
            tk = [t for t in range(int(t0) + 1, int(t1) + 1) if t % 2 == 0]
            ax.set_xticks(tk, [f"{t % 24:02d}" for t in tk])
        _estilo(ax)
        from matplotlib.lines import Line2D
        ax.legend(handles=[Line2D([], [], color=COL[s[0]], lw=3.2,
                                  label=s[0]) for s in sens],
                  fontsize=8, frameon=False, loc="lower right")
    fig.suptitle("¿A qué hora mira cada satélite? Rango sobre todo el periodo, "
                 "ciudad por ciudad", fontsize=13)
    fig.tight_layout()
    return _guarda(fig, "f12_horarios_captura.png")


def f13_mascaras():
    """Montaje de las mascaras fijas del periodo de las 15 ciudades.

    Es la figura que dice QUE se esta midiendo: en rojo `urbano_max`, la union de
    la superficie impermeable de todos los anos, y en verde `bosque_ref_fijo`, el
    bosque estable que hace de linea base. El SUHI es la diferencia entre la LST
    de esos dos dominios, asi que sin ver las mascaras no se puede juzgar el
    resultado.

    Se montan las figuras que ya genera cada reporte de ciudad, sin recalcular.
    """
    import matplotlib.image as mpimg
    fps = []
    for c in TODAS:
        fp = os.path.join(config.city_output_dir(c),
                          "reporte_historico_mapbiomas", "fig_mascaras_rgb.png")
        if os.path.isfile(fp):
            fps.append((c, fp))
    if not fps:
        return None
    # Se guardan las DOS proporciones: 3 columnas cabe en una pagina A4 del
    # informe, 5 columnas llena una lamina 16:9 de la presentacion.
    salida = None
    imgs = [(c, mpimg.imread(fp)) for c, fp in fps]
    for ncol, sufijo, escala in ((3, "", 5.4), (5, "h", 4.6)):
        nfil = (len(imgs) + ncol - 1) // ncol
        fig, axes = plt.subplots(nfil, ncol,
                                 figsize=(ncol * escala, nfil * escala * 0.74))
        for ax in np.ravel(axes):
            ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
        for ax, (c, im) in zip(np.ravel(axes), imgs):
            ax.imshow(im)
            ax.set_title(NOM[c], fontsize=11, pad=4)
        for ax in np.ravel(axes)[len(imgs):]:
            ax.set_visible(False)
        fig.suptitle("Máscaras fijas del periodo: urbano_max (rojo) y "
                     "bosque_ref_fijo (verde) sobre el RGB Landsat",
                     fontsize=14, y=0.995)
        fig.tight_layout()
        fp_out = _guarda(fig, f"f13{sufijo}_mascaras_15ciudades.png")
        salida = salida or fp_out
    return salida


def panel_ciudad(city, serie="mapbiomas"):
    """{anio: SUHI de panel} desde reporte_calidad_<serie>.json."""
    fp = os.path.join(config.city_output_dir(city),
                      f"reporte_calidad_{serie}.json")
    d = _json(os.path.basename(fp), os.path.dirname(fp))
    out = {}
    for y in d.get("anios", []):
        v = (y.get("suhi") or {}).get("A_panel")
        if isinstance(v, (int, float)) and np.isfinite(v):
            out[int(y["anio"])] = float(v)
    return out


def _sen(xs, ys):
    """Pendiente de Sen, para comparar la tendencia de los dos estimadores."""
    n = len(xs)
    if n < 5:
        return None
    p = [(ys[j] - ys[i]) / (xs[j] - xs[i])
         for i in range(n) for j in range(i + 1, n) if xs[j] != xs[i]]
    return float(np.median(p)) if p else None


def f14_panel():
    """Los dos estimadores: huella del ano frente a huella FIJA del periodo.

    El de EXPANSION mide sobre la superficie impermeable de cada ano, asi que su
    dominio crece con la ciudad; el de PANEL mide siempre sobre los MISMOS
    pixeles (`urbano_max`). Comparar sus tendencias separa dos cosas que de otro
    modo van juntas: que la ciudad se caliente, y que la ciudad crezca sobre
    terreno que ya era mas caliente.
    """
    filas = []
    for c in TODAS:
        exp = serie_ciudad(c, "mapbiomas")
        pan = panel_ciudad(c, "mapbiomas")
        com = sorted(set(exp) & set(pan))
        if len(com) < 8:
            continue
        x = [float(y) for y in com]
        filas.append((c, float(np.median([exp[y] for y in com])),
                      float(np.median([pan[y] for y in com])),
                      _sen(x, [exp[y] for y in com]),
                      _sen(x, [pan[y] for y in com])))
    if not filas:
        return None
    filas.sort(key=lambda t: -(t[1] or 0))
    y = np.arange(len(filas))

    # El informe y la presentacion citan estas cifras ciudad a ciudad: se dejan
    # en un CSV en vez de recalcularlas en cada consumidor.
    with io.open(os.path.join(D, "panel_vs_expansion.csv"), "w", newline="",
                 encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ciudad", "n_anios_comunes", "SUHI_expansion_C",
                    "SUHI_panel_C", "dif_panel_menos_expansion_C",
                    "sen_expansion_C_ano", "sen_panel_C_ano",
                    "dif_sen_panel_menos_expansion_C_ano"])
        for c, ex, pa, se, sp in filas:
            n = len(set(serie_ciudad(c, "mapbiomas")) &
                    set(panel_ciudad(c, "mapbiomas")))
            w.writerow([c, n, round(ex, 3), round(pa, 3), round(pa - ex, 3),
                        None if se is None else round(se, 4),
                        None if sp is None else round(sp, 4),
                        None if (se is None or sp is None)
                        else round(sp - se, 4)])

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 6.2),
                                 gridspec_kw={"width_ratios": [1, 1]})
    h = 0.38
    a1.barh(y + h / 2, [f[1] for f in filas], height=h, color="#c0392b",
            label="SUHI de expansión (huella del año)")
    a1.barh(y - h / 2, [f[2] for f in filas], height=h, color="#5f4b8b",
            label="SUHI de panel (huella fija del periodo)")
    a1.set_yticks(y, [NOM[f[0]] for f in filas], fontsize=9)
    a1.invert_yaxis()
    a1.set_xlabel("SUHI mediana (°C)")
    a1.set_title("Nivel: los dos estimadores")
    a1.legend(fontsize=8, frameon=False, loc="lower right")
    _estilo(a1)

    for i, f in enumerate(filas):
        if f[3] is None or f[4] is None:
            continue
        a2.plot([f[4], f[3]], [i, i], "-", color="#cccccc", lw=2.6, zorder=1)
        a2.scatter([f[4]], [i], s=40, color="#5f4b8b", zorder=3)
        a2.scatter([f[3]], [i], s=40, color="#c0392b", zorder=3)
    a2.axvline(0, color="#555", lw=0.9)
    a2.set_yticks(y, [])
    a2.set_xlabel("Tendencia del SUHI (°C/año, Sen)")
    a2.set_title("Tendencia: el punto morado casi siempre queda a la DERECHA,\n"
                 "es decir la ciudad consolidada se calienta más rápido de lo "
                 "que dice la serie de expansión", fontsize=10)
    _estilo(a2)
    fig.suptitle("SUHI de expansión frente a SUHI de panel — sobre los años "
                 "comunes de cada ciudad", fontsize=13)
    fig.tight_layout()
    return _guarda(fig, "f14_panel_vs_expansion.png")


def f15_decadal():
    """El cambio que SI se ve, y su explicacion en un mismo grafico.

    Izquierda: el SUHI de cada ciudad por decada. Promediar diez anos divide el
    ruido de muestreo por la raiz de diez, y solo entonces el aumento se separa
    del azar. Derecha: de donde sale ese aumento — cuanto sube la LST del
    impermeable frente a la del bosque en cada ciudad. La distancia entre los dos
    puntos ES el cambio del SUHI.
    """
    filas = _csv("cambio_decadal.csv")
    pares = _csv("cambio_decadal_pares.csv")
    if not filas or not pares:
        return None
    dec = {}
    for r in filas:
        v = _num(r.get("SUHI_C"))
        if v is not None:
            dec.setdefault(r["ciudad"], {})[r["decada"]] = v
    orden = sorted({d for v in dec.values() for d in v})

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 6.4),
                                 gridspec_kw={"width_ratios": [1.25, 1]})
    cmap = plt.get_cmap("tab20")
    x = np.arange(len(orden))
    for i, c in enumerate(TODAS):
        d = dec.get(c) or {}
        ys = [d.get(k) for k in orden]
        hay = [(j, q) for j, q in enumerate(ys) if q is not None]
        if len(hay) < 2:
            continue
        a1.plot([q[0] for q in hay], [q[1] for q in hay], "o-", lw=1.6, ms=5,
                color=cmap(i % 20), label=NOM[c])
    med = [float(np.median([d[k] for d in dec.values() if k in d]))
           for k in orden]
    a1.plot(x, med, "-", color="black", lw=3, alpha=0.85,
            label="mediana de las 15")
    a1.set_xticks(x, [k.replace("-", "–") for k in orden], fontsize=9)
    a1.set_ylabel("SUHI (°C)")
    a1.set_title("SUHI por década: +1.14 °C de mediana entre la primera\n"
                 "y la última, al alza en 13 de 15 ciudades", fontsize=11)
    a1.legend(fontsize=7, frameon=False, ncol=3, loc="upper left")
    _estilo(a1)

    # Se toma, de cada ciudad, el paso de decada de EXCESO mediano: asi los dos
    # extremos de la barra son valores de un mismo par -no dos medianas que
    # podrian venir de pares distintos- y la distancia entre ellos es
    # exactamente el estadistico pareado que se reporta en el texto.
    du, db, nom = [], [], []
    for c in TODAS:
        v = [(_num(p.get("d_LST_impermeable_C")), _num(p.get("d_LST_bosque_C")))
             for p in pares if p["ciudad"] == c]
        v = [q for q in v if q[0] is not None and q[1] is not None]
        if not v:
            continue
        v.sort(key=lambda q: q[0] - q[1])
        u, b = v[len(v) // 2] if len(v) % 2 else (
            (v[len(v) // 2 - 1][0] + v[len(v) // 2][0]) / 2,
            (v[len(v) // 2 - 1][1] + v[len(v) // 2][1]) / 2)
        du.append(float(u)); db.append(float(b))
        nom.append(NOM[c])
    o = np.argsort([a - b for a, b in zip(du, db)])
    y = np.arange(len(o))
    a2.hlines(y, [db[i] for i in o], [du[i] for i in o], color="#cccccc", lw=3,
              zorder=1)
    a2.scatter([db[i] for i in o], y, s=42, color="#17a589", zorder=3,
               label="Δ LST del bosque de referencia")
    a2.scatter([du[i] for i in o], y, s=42, color="#c0392b", zorder=3,
               label="Δ LST de la superficie impermeable")
    a2.axvline(0, color="#555", lw=0.9)
    a2.set_yticks(y, [nom[i] for i in o], fontsize=8.5)
    a2.set_xlabel("Calentamiento por paso de década (°C)")
    a2.set_title("Las dos superficies se calientan casi igual;\n"
                 "el SUHI es la pequeña diferencia entre ambas", fontsize=11)
    a2.legend(fontsize=8, frameon=False, loc="lower right")
    _estilo(a2)
    fig.tight_layout()
    return _guarda(fig, "f15_cambio_decadal.png")


def f16_enso():
    """Eventos climaticos superpuestos: la fase ENSO sobre los dos terminos.

    Izquierda: la anomalia de cada termino y del SUHI en El Nino, Neutral y La
    Nina. La lectura esta en comparar los tres bloques: si una fase moviera a la
    ciudad, se veria en el impermeable. Derecha: el contraste El Nino menos La Nina
    ciudad a ciudad, con el control de falsos positivos sobre las 15 pruebas.
    """
    filas = _csv("enso_anomalias.csv")
    doc = _json("enso_stats.json")
    if not filas or not doc:
        return None
    porc = {f["ciudad"]: f for f in (doc.get("por_ciudad") or [])}

    fases = ["el_nino", "neutral", "la_nina"]
    etq = ["El Niño", "Neutral", "La Niña"]
    col = {"el_nino": "#d1495b", "neutral": "#9aa0a6", "la_nina": "#2c7bb6"}
    series = [("imp_an", "LST de la\nsuperficie impermeable"),
              ("ref_an", "LST del bosque\nde referencia"),
              ("suhi_an", "SUHI")]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.0, 5.8),
                                 gridspec_kw={"width_ratios": [1.15, 1]})
    ancho, hueco = 0.24, 0.30
    for i, (clave, lab) in enumerate(series):
        for j, ph in enumerate(fases):
            v = [_num(r.get(clave)) for r in filas if r.get("phase") == ph]
            v = [q for q in v if q is not None]
            if not v:
                continue
            bp = a1.boxplot([v], positions=[i + (j - 1) * hueco], widths=ancho,
                            patch_artist=True, showfliers=False,
                            medianprops=dict(color="#222", lw=1.5))
            bp["boxes"][0].set_facecolor(col[ph])
            bp["boxes"][0].set_alpha(0.62)
            bp["boxes"][0].set_edgecolor("#333")
    a1.axhline(0, color="#bbb", lw=0.9, ls="--")
    a1.set_xticks(range(len(series)), [s[1] for s in series], fontsize=9.5)
    a1.set_xlim(-0.6, len(series) - 0.4)
    a1.set_ylabel("Anomalía respecto a la mediana de cada ciudad (°C)")
    ps = {k: (doc.get("results", {}).get(k) or {}).get("kruskal_p")
          for k, _ in series}
    a1.set_title("La fase ENSO apenas mueve la superficie impermeable;\n"
                 "entra en el SUHI por el bosque de referencia", fontsize=11)
    for i, (clave, _) in enumerate(series):
        if ps.get(clave) is not None:
            a1.text(i, a1.get_ylim()[1], f"Kruskal-Wallis p = {ps[clave]:.3f}",
                    ha="center", va="top", fontsize=8, color="#444")
    a1.legend([plt.Rectangle((0, 0), 1, 1, fc=col[p], alpha=0.62, ec="#333")
               for p in fases], etq, fontsize=9, frameon=False, ncol=3,
              loc="lower center")
    _estilo(a1)

    dat = [(NOM[c], porc[c].get("contraste_SUHI"), porc[c].get("solido_SUHI"))
           for c in TODAS if c in porc
           and porc[c].get("contraste_SUHI") is not None]
    dat.sort(key=lambda q: q[1])
    y = np.arange(len(dat))
    a2.barh(y, [q[1] for q in dat],
            color=["#c0392b" if q[2] else "#c9ccd1" for q in dat],
            edgecolor="#9aa0a6", lw=0.5)
    a2.axvline(0, color="#555", lw=0.9)
    a2.set_yticks(y, [q[0] for q in dat], fontsize=9)
    a2.set_xlabel("SUHI en El Niño menos SUHI en La Niña (°C)")
    n_sol = doc.get("n_ciudades_contraste_solido_SUHI", 0)
    a2.set_title(f"Ciudad a ciudad, ninguna diferencia se sostiene\n"
                 f"({n_sol} de {len(dat)} tras controlar falsos positivos)",
                 fontsize=11)
    _estilo(a2)
    fig.tight_layout()
    return _guarda(fig, "f16_enso.png")


def f17_drivers_decadal():
    """Por que se descarto que el crecimiento urbano explique el cambio decenal.

    Izquierda: el driver mas plausible -cuanta superficie impermeable gana la
    ciudad entre dos decadas- contra el cambio del SUHI. Si la hipotesis fuera
    cierta, la nube se ordenaria en una diagonal ascendente. Derecha: las seis
    variables de superficie, con su correlacion y la banda dentro de la cual una
    correlacion no se distingue del azar con esta n.
    """
    pares = _csv("cambio_decadal_pares.csv")
    doc = _json("cambio_decadal.json")
    if not pares or not doc:
        return None
    corr = doc.get("correlaciones") or {}

    x = [_num(p.get("d_impermeable_ha")) for p in pares]
    y = [_num(p.get("d_SUHI_C")) for p in pares]
    xy = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if len(xy) < 10:
        return None
    xs = np.array([q[0] for q in xy]); ys = np.array([q[1] for q in xy])

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 6.0),
                                 gridspec_kw={"width_ratios": [1, 1.05]})
    a1.scatter(xs, ys, s=46, color="#c0392b", alpha=0.62, edgecolor="white",
               linewidth=0.6)
    b, a = np.polyfit(xs, ys, 1)
    r = float(np.corrcoef(xs, ys)[0, 1])
    xx = np.linspace(xs.min(), xs.max(), 50)
    a1.plot(xx, a + b * xx, "--", color="#555", lw=1.4,
            label=f"ajuste lineal · R² = {r**2:.3f}")
    a1.axhline(0, color="#bbb", lw=0.9)
    a1.set_xlabel("Superficie impermeable ganada entre dos décadas (ha)")
    a1.set_ylabel("Cambio del SUHI entre esas dos décadas (°C)")
    a1.set_title("El driver más plausible, y no ordena nada:\n"
                 "la nube no tiene pendiente", fontsize=11)
    a1.legend(fontsize=9, frameon=False, loc="upper right")
    _estilo(a1)

    orden = sorted(corr.items(), key=lambda kv: kv[1].get("rho") or 0)
    etq = [v.get("etiqueta", k) for k, v in orden]
    rho = [v.get("rho") or 0 for _, v in orden]
    n = max((v.get("n") or 0) for _, v in orden) if orden else 45
    # umbral de |rho| significativo al 5 % para esta n (aproximacion de Fisher)
    lim = 1.96 / np.sqrt(max(n - 3, 1))
    yy = np.arange(len(orden))
    a2.axvspan(-lim, lim, color="#e9e9e9", zorder=0,
               label=f"zona no distinguible del azar (n = {n})")
    a2.barh(yy, rho, color=["#c0392b" if q > 0 else "#2874a6" for q in rho],
            height=0.6, zorder=2)
    for i, (k, v) in enumerate(orden):
        a2.text(rho[i] + (0.012 if rho[i] >= 0 else -0.012), i,
                f"ρ={rho[i]:+.3f}  p={v.get('p'):.2f}", va="center",
                ha="left" if rho[i] >= 0 else "right", fontsize=8.5,
                color="#444")
    a2.axvline(0, color="#555", lw=0.9, zorder=3)
    a2.set_yticks(yy, etq, fontsize=9.5)
    a2.set_xlim(-max(lim, max(abs(q) for q in rho)) * 2.0,
                max(lim, max(abs(q) for q in rho)) * 2.0)
    a2.set_xlabel("Correlación de Spearman con el cambio del SUHI")
    a2.set_title("Las seis variables de superficie caen dentro\n"
                 "de la banda del azar: ninguna es utilizable", fontsize=11)
    a2.legend(fontsize=9, frameon=False, loc="lower right")
    _estilo(a2)
    # sin titulo general: la lamina y el pie de figura ya lo dicen, y repetirlo
    # roba alto a los dos paneles
    fig.tight_layout()
    return _guarda(fig, "f17_drivers_decadal.png")


def f18_explicacion_interanual():
    """De que se compone el cambio de un ano al siguiente, y cuanto queda fuera.

    Izquierda: una ciudad como ejemplo, ano a ano, con las barras apiladas de
    cada familia y la linea negra del cambio observado. Derecha: la misma
    descomposicion resumida en las 15 -contribucion absoluta media de cada
    familia frente al cambio observado medio-, para ver que el hueco no es de
    una ciudad concreta.
    """
    filas = _csv("explicacion_interanual_multiciudad.csv")
    if not filas:
        return None
    fam = [("c_muestreo", "fechas de captura", "#c0392b"),
           ("c_meteo", "meteorología del paso", "#2874a6"),
           ("c_superficie", "cambio de superficie", "#17a589"),
           ("c_resto", "NO explicado", "#9aa0a6")]

    ejemplo = "iquitos"
    ej = sorted([r for r in filas if r.get("ciudad") == ejemplo],
                key=lambda r: _num(r.get("anio")) or 0)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15.0, 6.0),
                                 gridspec_kw={"width_ratios": [1.15, 1]})
    if ej:
        xs = np.arange(len(ej))
        pos = np.zeros(len(ej)); neg = np.zeros(len(ej))
        for k, etq, col in fam:
            v = np.array([_num(r.get(k)) or 0.0 for r in ej])
            base = np.where(v >= 0, pos, neg)
            a1.bar(xs, v, bottom=base, color=col, width=0.82, label=etq,
                   edgecolor="white", linewidth=0.3)
            pos += np.where(v >= 0, v, 0.0); neg += np.where(v < 0, v, 0.0)
        obs = [_num(r.get("d_SUHI")) or 0.0 for r in ej]
        a1.plot(xs, obs, "-o", color="black", lw=1.8, ms=4,
                label="cambio observado")
        a1.axhline(0, color="#777", lw=0.9)
        a1.set_xticks(xs, [str(int(_num(r.get("anio")))) for r in ej],
                      rotation=90, fontsize=7.5)
        a1.set_ylabel("Cambio del SUHI respecto al año anterior (°C)")
        a1.set_title(f"{NOM.get(ejemplo, ejemplo)}, año a año: las barras apilan "
                     f"lo que\naporta cada familia; la línea negra es lo observado",
                     fontsize=11)
        a1.legend(fontsize=8.5, frameon=True, framealpha=0.92, edgecolor="none",
                  ncol=2, loc="lower left")
        _estilo(a1)

    med, obs_m, nom = [], [], []
    for c in TODAS:
        rs = [r for r in filas if r.get("ciudad") == c]
        if len(rs) < 8:
            continue
        med.append([float(np.mean([abs(_num(r.get(k)) or 0.0) for r in rs]))
                    for k, _, _ in fam])
        obs_m.append(float(np.mean([abs(_num(r.get("d_SUHI")) or 0.0)
                                    for r in rs])))
        nom.append(NOM[c])
    if med:
        M = np.array(med)
        o = np.argsort(-np.array(obs_m))
        yy = np.arange(len(o))
        izq = np.zeros(len(o))
        for j, (k, etq, col) in enumerate(fam):
            a2.barh(yy, M[o, j], left=izq, color=col, height=0.68,
                    edgecolor="white", linewidth=0.3, label=etq)
            izq += M[o, j]
        pt = a2.scatter([obs_m[i] for i in o], yy, s=52, color="black", zorder=4,
                        label="|cambio observado| medio")
        a2.set_yticks(yy, [nom[i] for i in o], fontsize=9)
        a2.set_xlabel("Contribución absoluta media por año (°C)")
        a2.set_title("Las 15 ciudades: la franja gris —lo que ninguna familia\n"
                     "explica— es la mayor de las cuatro en todas", fontsize=11)
        # los colores ya estan explicados en el panel de la izquierda: aqui solo
        # hace falta decir que es el punto negro, y asi no tapa ninguna barra
        a2.legend(handles=[pt], fontsize=9, frameon=True, framealpha=0.92,
                  edgecolor="none", loc="lower right")
        _estilo(a2)
    fig.tight_layout()
    return _guarda(fig, "f18_explicacion_interanual.png")


def main():
    os.makedirs(OUT, exist_ok=True)
    print(f"figuras -> {OUT}")
    hechas = []
    for f in (f01_ranking, f02_series, f03_tendencias, f04_dia_noche,
              f05_terminos, f06_indices, f07_clases, f08_efecto_mes,
              f09_rsei, f10_lineas_todas, f11_crecimiento, f12_horarios,
              f13_mascaras, f14_panel, f15_decadal, f16_enso,
              f17_drivers_decadal, f18_explicacion_interanual):
        try:
            fp = f()
            if fp:
                hechas.append(os.path.basename(fp))
        except Exception as e:
            print(f"  ERROR en {f.__name__}: {type(e).__name__}: {e}")
    doc = {"producto": "figuras de sintesis multiciudad para informe y PPT",
           "figuras": hechas,
           "insumos": "consolidados multiciudad y <ciudad>/*.json en OUTPUT_DIR",
           "nota": ("MapBiomas y Dynamic World se dibujan como series paralelas "
                    "y nunca se combinan en la misma barra o linea (§9.1)")}
    doc.update(sello("fig_informe_multiciudad.py", argv=sys.argv))
    with io.open(os.path.join(OUT, "figuras_FUENTES.json"), "w",
                 encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(hechas)} figuras generadas")


if __name__ == "__main__":
    main()
