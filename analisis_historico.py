"""Analisis historico e interpretacion de la serie SUHI 1985-2025 (Iquitos).

Lee los productos ya generados (variante GEE) y produce:
  - Estadistica de tendencia: Mann-Kendall (tau, p) + pendiente de Sen (por ano).
  - Series: SUHI (metodos A y C), LST de referencia de bosque, area urbana,
    clases UTFVI.
  - Figuras y mapas (PNG) en <ciudad>/reporte_historico/.
  - Reporte interpretativo: interpretacion_historica.md y reporte_historico.html
    (autocontenido, con imagenes embebidas).

Uso: python analisis_historico.py [--ciudad iquitos]

Nota: la SUHI de esta variante es DIURNA (Landsat ~10:30 local) y anual (v4.6);
la fase nocturna requeriria MODIS noche (P2), no incluida en esta interpretacion.
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import os
from typing import Dict, List

import numpy as np
import rasterio
from scipy import stats

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm
from matplotlib.colors import TwoSlopeNorm, ListedColormap, BoundaryNorm

import config

# Paleta coherente
C_A = "#d1495b"      # SUHI A (rojo)
C_C = "#edae49"      # SUHI C (ambar)
C_REF = "#00798c"    # bosque (verde-azul)
C_URB = "#8c1c13"    # urbano
GRID = "#d9d9d9"
UTFVI_LABELS = ["Excelente", "Bueno", "Normal", "Malo", "Peor", "El peor"]
UTFVI_COLORS = ["#2c7bb6", "#abd9e9", "#ffffbf", "#fdae61", "#e34a33", "#a50026"]

# Colores de eventos climaticos (para overlays)
EV_COLORS = {
    "el_nino": "#d1495b",     # rojo (calido/seco en Amazonia)
    "la_nina": "#2c7bb6",     # azul (frio/humedo)
    "sequia": "#b5651d",      # marron
    "inundacion": "#00798c",  # verde-azul
    "volcanico": "#6a4c93",   # violeta
}
EV_KIND_LABEL = {
    "el_nino": "El Nino", "la_nina": "La Nina", "sequia": "Sequia amazonica",
    "inundacion": "Inundacion record", "volcanico": "Erupcion volcanica",
}


# ---------------------------------------------------------------------------
# Eventos climaticos: fase ENSO por anio y estadistica por fase
# ---------------------------------------------------------------------------
def enso_phase_of(year: int) -> str:
    """Fase ENSO dominante del anio calendario: 'el_nino' | 'la_nina' | 'neutral'."""
    for ev in config.CLIMATE_EVENTS:
        if ev["kind"] in ("el_nino", "la_nina") and ev["y0"] <= year <= ev["y1"]:
            return ev["kind"]
    return "neutral"


def enso_composite(rows) -> Dict[str, Dict[str, float]]:
    """Media de SUHI A y de LST de bosque por fase ENSO, solo anios publicables."""
    acc: Dict[str, Dict[str, list]] = {}
    for r in rows:
        if r["flag"] != "publicable":
            continue
        ph = enso_phase_of(r["anio"])
        d = acc.setdefault(ph, {"suhi_a": [], "ref": [], "anios": []})
        d["suhi_a"].append(r["suhi_a"]); d["ref"].append(r["ref"]); d["anios"].append(r["anio"])
    out = {}
    for ph, d in acc.items():
        out[ph] = {
            "suhi_a": float(np.mean(d["suhi_a"])),
            "ref": float(np.mean(d["ref"])),
            "n": len(d["anios"]),
        }
    return out


def draw_climate_events(ax, y0: int, y1: int, markers_top: bool = True) -> None:
    """Sombrea fases ENSO como bandas verticales y marca sequias/inundaciones/
    volcanismo con simbolos en el borde superior del eje."""
    ymin, ymax = ax.get_ylim()
    for ev in config.CLIMATE_EVENTS:
        a, b = max(ev["y0"], y0), min(ev["y1"], y1)
        if a > b:
            continue
        col = EV_COLORS[ev["kind"]]
        if ev["kind"] in ("el_nino", "la_nina"):
            alpha = 0.06 + 0.045 * ev["intensidad"]   # mas intenso = mas opaco
            ax.axvspan(a - 0.5, b + 0.5, color=col, alpha=alpha, lw=0, zorder=0)
        elif ev["kind"] == "volcanico":
            ax.axvspan(a - 0.5, b + 0.5, color=col, alpha=0.10, lw=0, zorder=0)
            ax.axvline(ev["y0"], color=col, ls=":", lw=1.2, zorder=1)
    if not markers_top:
        return
    # marcadores puntuales (sequia = triangulo abajo; inundacion = triangulo arriba)
    span = ymax - ymin
    for ev in config.CLIMATE_EVENTS:
        if ev["kind"] not in ("sequia", "inundacion", "volcanico"):
            continue
        yc = (ev["y0"] + ev["y1"]) / 2
        if not (y0 <= yc <= y1):
            continue
        col = EV_COLORS[ev["kind"]]
        if ev["kind"] == "sequia":
            ax.plot(yc, ymax - 0.02 * span, marker="v", color=col, ms=8,
                    mec="white", mew=0.6, zorder=5, clip_on=False)
        elif ev["kind"] == "inundacion":
            ax.plot(yc, ymax - 0.02 * span, marker="^", color=col, ms=8,
                    mec="white", mew=0.6, zorder=5, clip_on=False)
        else:  # volcanico
            ax.plot(ev["y0"], ymax - 0.02 * span, marker="*", color=col, ms=11,
                    mec="white", mew=0.5, zorder=5, clip_on=False)
    ax.set_ylim(ymin, ymax)


def _events_legend_handles():
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    return [
        Patch(facecolor=EV_COLORS["el_nino"], alpha=0.5, label="El Nino (ONI+)"),
        Patch(facecolor=EV_COLORS["la_nina"], alpha=0.5, label="La Nina (ONI-)"),
        Line2D([0], [0], marker="v", color="w", mfc=EV_COLORS["sequia"],
               ms=8, label="Sequia amazonica"),
        Line2D([0], [0], marker="^", color="w", mfc=EV_COLORS["inundacion"],
               ms=8, label="Inundacion record"),
        Line2D([0], [0], marker="*", color="w", mfc=EV_COLORS["volcanico"],
               ms=11, label="Erupcion Pinatubo"),
    ]


# ---------------------------------------------------------------------------
# Estadistica de tendencia
# ---------------------------------------------------------------------------
def sen_slope(years: np.ndarray, vals: np.ndarray) -> float:
    slopes = []
    n = len(years)
    for i in range(n):
        for j in range(i + 1, n):
            if years[j] != years[i]:
                slopes.append((vals[j] - vals[i]) / (years[j] - years[i]))
    return float(np.median(slopes)) if slopes else float("nan")


def mann_kendall(years: np.ndarray, vals: np.ndarray) -> Dict:
    m = np.isfinite(vals)
    y, v = years[m], vals[m]
    if len(v) < 4:
        return {"tau": None, "p": None, "sen": None, "n": int(len(v))}
    tau, p = stats.kendalltau(y, v)
    return {"tau": float(tau), "p": float(p), "sen": sen_slope(y, v), "n": int(len(v))}


def trend_label(mk: Dict, unidad: str) -> str:
    if mk["p"] is None:
        return "serie insuficiente"
    signif = "significativa" if mk["p"] < 0.05 else "no significativa (p>=0.05)"
    signo = "ascendente" if (mk["sen"] or 0) > 0 else "descendente"
    return (f"{signo} {mk['sen']:+.3f} {unidad} (Sen), "
            f"tau={mk['tau']:+.2f}, p={mk['p']:.3f} -> {signif}")



# ---------------------------------------------------------------------------
# Drivers de COBERTURA (§12.2): que cambios del territorio acompanan al SUHI.
# Los calcula build_drivers_cobertura.py desde la serie anual de MapBiomas C4.
# ---------------------------------------------------------------------------
# Indices derivados (§12.3), calculados por build_indices_suhi.py.
INDICE_FAMILIA = {
    "TCS_pct_anual": ("causa", "Tasa de Consumo de Suelo (%/año)",
                      "crecimiento anual compuesto de la superficie impermeable"),
    "TDB_pct_anual": ("causa", "Tasa de Deforestación (%/año)",
                      "pérdida de bosque anualizada sobre el bosque inicial"),
    "PCU_pct": ("causa", "Presión de Conversión Urbana (%)",
                "qué fracción del bosque perdido pasó directamente a urbano"),
    "ISU_pct": ("estado", "Índice de Superficie Urbana impermeable (%)",
                "superficie impermeable sobre el AOI"),
    "RVC": ("estado", "Razón Verde/Construido",
            "hectáreas de cobertura enfriante por hectárea impermeable"),
    "ITC_C": ("explicación", "Índice Térmico de la Cobertura (°C)",
              "exceso térmico que predice la mezcla de coberturas del AOI"),
}


def tabla_composicion_temporal(out_root, ciudad):
    """Que imagenes componen cada ano: hora, dia y mes de cada escena (§7.7/ter).

    Las columnas ya estaban en los CSV, pero no llegaban al reporte: sin esto hay
    que abrir otro fichero para saber con que imagenes se construyo un ano.
    """
    fp = os.path.join(out_root, "serie_anual_escenas.csv")
    if not os.path.exists(fp):
        return ""
    filas = []
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            lista = (r.get("lista_hora_dia_mes") or "").split(";")
            # "HH:MM,DD,MM" -> "HH:MM del DD/MM", legible y compacto
            det = ", ".join(
                f"{p.split(',')[0]} del {p.split(',')[1]}/{p.split(',')[2]}"
                for p in lista if p.count(",") == 2)
            hmin, hmax = r.get("hora_local_min", ""), r.get("hora_local_max", "")
            rango = f"{hmin}–{hmax}" if hmin and hmax and hmin != hmax else (hmin or "—")
            filas.append(
                f"<tr><td>{r.get('anio','')}</td><td>{r.get('n_escenas','')}</td>"
                f"<td>{(r.get('meses') or '').replace(';', ' ')}</td>"
                f"<td>{rango}</td>"
                f"<td>{r.get('frac_estacion_seca','')}</td>"
                f"<td><small>{det}</small></td></tr>")
    if not filas:
        return ""
    return ("<h3>2b. Con qué imágenes se compone cada año</h3>"
            "<p>El compuesto anual no se hace con «el año» sino con las escenas "
            "concretas que superaron la cascada de filtros (§7). Un año formado "
            "sobre todo por escenas de julio y otro por escenas de febrero no son "
            "directamente comparables, de modo que la lista es parte del "
            "resultado, no un anexo. <b>Todas las horas están en hora de Perú "
            "(UTC−5)</b>, convertidas desde el instante UTC del metadato.</p>"
            "<table><thead><tr><th>Año</th><th>Escenas</th><th>Meses</th>"
            "<th>Hora (mín–máx)</th><th>Frac. est. seca</th>"
            "<th>Hora y fecha de cada escena</th></tr></thead>"
            f"<tbody>{''.join(filas)}</tbody></table>")


def tabla_horas_sensores(out_root):
    """Rango horario por sensor y fase, sobre todo el periodo (§7.8)."""
    fp = os.path.join(out_root, "horas_adquisicion_anual.csv")
    if not os.path.exists(fp):
        return ""
    acum = {}
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            k = (r.get("sensor", ""), r.get("fase", ""))
            d = acum.setdefault(k, {"n": 0, "min": [], "max": [], "base": ""})
            try:
                d["n"] += int(r.get("n_obs") or 0)
            except ValueError:
                pass
            if r.get("hora_min"):
                d["min"].append(r["hora_min"])
            if r.get("hora_max"):
                d["max"].append(r["hora_max"])
            d["base"] = r.get("base_horaria", "")
    if not acum:
        return ""
    filas = []
    for (s, f_), d in sorted(acum.items()):
        if not d["min"]:
            continue
        filas.append(f"<tr><td>{s}</td><td>{f_}</td><td>{d['n']}</td>"
                     f"<td>{min(d['min'])}</td><td>{max(d['max'])}</td>"
                     f"<td><small>{d['base']}</small></td></tr>")
    if not filas:
        return ""
    return ("<h3>2c. Hora de paso de todos los sensores</h3>"
            "<p>La hora del paso decide en qué punto de la curva diurna se mide la "
            "superficie, así que dos sensores con horas distintas no son "
            "directamente comparables. Rango sobre todo el periodo, en hora de "
            "Perú. <b>MODIS y VIIRS</b> entregan hora <i>solar</i> local y se "
            "convierten con la longitud del AOI; los demás traen el instante UTC "
            "y la conversión es exacta (§7.8).</p>"
            "<table><thead><tr><th>Sensor</th><th>Fase</th><th>Obs.</th>"
            "<th>Hora mín.</th><th>Hora máx.</th><th>Base horaria</th></tr></thead>"
            f"<tbody>{''.join(filas)}</tbody></table>")


def tabla_modis_viirs_anual(out_root):
    """Hora y reparto por mes de MODIS y VIIRS, año a año (§7.8).

    La 2d lista cada adquisición, pero MODIS y VIIRS tienen entre 100 y 700
    observaciones al año y esa lista no cabe en un reporte. Aquí van al nivel que
    sí es legible y responde la misma pregunta —cuándo se midió cada año—: rango
    horario del paso y cuántas escenas aportó cada mes.
    """
    fp = os.path.join(out_root, "horas_adquisicion_anual.csv")
    if not os.path.exists(fp):
        return ""
    # dos letras: con una sola, marzo/mayo, abril/agosto y junio/julio
    # colisionan justo en los meses que mas importan
    MES = {"ene": "En", "feb": "Fe", "mar": "Mr", "abr": "Ab", "may": "My",
           "jun": "Jn", "jul": "Jl", "ago": "Ag", "sep": "Se", "oct": "Oc",
           "nov": "No", "dic": "Di"}
    ORD = list(MES)
    filas, bases = [], set()
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("sensor") not in ("MODIS", "VIIRS"):
                continue
            cuenta = {}
            for p in (r.get("n_por_mes") or "").split(";"):
                if ":" in p:
                    k, _s, v = p.partition(":")
                    cuenta[k.strip()] = v.strip()
            rep = " ".join(f"<span title='{m}'>{MES[m]}{cuenta[m]}</span>"
                           for m in ORD if m in cuenta) or "—"
            if r.get("base_horaria"):
                bases.add(r["base_horaria"])
            filas.append(
                (r.get("sensor", ""), r.get("fase", ""), r.get("anio", ""),
                 f"<tr><td>{r.get('sensor','')}</td><td>{r.get('fase','')}</td>"
                 f"<td>{r.get('anio','')}</td><td>{r.get('n_obs','')}</td>"
                 f"<td>{r.get('hora_min','')}</td>"
                 f"<td><b>{r.get('hora_mediana','')}</b></td>"
                 f"<td>{r.get('hora_max','')}</td>"
                 f"<td><small>{rep}</small></td></tr>"))
    if not filas:
        return ""
    filas.sort(key=lambda t: (t[0], t[1], t[2]))
    nota = ""
    if bases:
        nota = ("<p><small>Base horaria: " + "; ".join(sorted(bases)) +
                ". MODIS y VIIRS entregan hora <i>solar</i> local, que se "
                "convierte a hora de Perú con la longitud del AOI; el residuo "
                "de esa conversión es de minutos y no afecta a la lectura "
                "(§7.8).</small></p>")
    return ("<h3>2e. MODIS y VIIRS: hora del paso y reparto por mes, año a año"
            "</h3>"
            "<p>Estos dos sensores aportan entre cien y setecientas "
            "observaciones al año, así que su lista completa no cabe en la tabla "
            "2d. Este es el nivel que sí se lee: en qué franja horaria se midió "
            "cada año —mínima, <b>mediana</b> y máxima, en hora de Perú— y "
            "cuántas escenas puso cada mes (dos letras para el mes y el número "
            "de escenas: <code>Jl14</code> son catorce escenas de julio). El "
            "detalle adquisición a adquisición, con su día exacto, está en "
            "<code>adquisiciones_multisensor.csv</code>.</p>" + nota +
            "<table><thead><tr><th>Sensor</th><th>Fase</th><th>Año</th>"
            "<th>Obs.</th><th>Hora mín.</th><th>Hora mediana</th>"
            "<th>Hora máx.</th><th>Escenas por mes</th></tr></thead>"
            f"<tbody>{''.join(f[3] for f in filas)}</tbody></table>")


def tabla_adquisiciones_sensores(out_root):
    """Hora, dia y mes de CADA adquisicion de los sensores distintos de Landsat.

    La 2c da solo el rango; esta da el detalle, que es lo que permite auditar una
    noche concreta. MODIS y VIIRS tienen cientos de observaciones al ano y su
    lista no cabe en una celda: para ellos se remite al fichero largo.
    """
    fp = os.path.join(out_root, "horas_adquisicion_anual.csv")
    if not os.path.exists(fp):
        return ""
    filas, remite = [], set()
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            s = r.get("sensor", "")
            if s == "Landsat":
                continue                      # ya esta en la 2b
            lista = r.get("lista_hora_dia_mes", "") or ""
            if lista.startswith("(omitida"):
                remite.add(s)
                continue
            det = ", ".join(
                f"{p.split(',')[0]} del {p.split(',')[1]}/{p.split(',')[2]}"
                for p in lista.split(";") if p.count(",") == 2)
            if not det:
                continue
            filas.append(f"<tr><td>{s}</td><td>{r.get('fase','')}</td>"
                         f"<td>{r.get('anio','')}</td><td>{r.get('n_obs','')}</td>"
                         f"<td><small>{det}</small></td></tr>")
    if not filas:
        return ""
    nota = ""
    if remite:
        nota = (f"<p><small>{' y '.join(sorted(remite))} no se listan aquí: "
                f"tienen cientos de observaciones al año. Su detalle completo, una "
                f"fila por adquisición, está en "
                f"<code>adquisiciones_multisensor.csv</code>.</small></p>")
    return ("<h3>2d. Cada adquisición de los demás sensores</h3>"
            "<p>Hora, día y mes de cada observación de los sensores distintos de "
            "Landsat, en hora de Perú. Permite auditar una noche concreta sin "
            "salir del reporte.</p>" + nota +
            "<table><thead><tr><th>Sensor</th><th>Fase</th><th>Año</th>"
            "<th>Obs.</th><th>Hora y fecha de cada adquisición</th></tr></thead>"
            f"<tbody>{''.join(filas)}</tbody></table>")


def load_descomposicion(out_root, clave):
    """Bloque de descomposicion (§12.4) de la serie indicada."""
    fp = os.path.join(out_root, "descomposicion_suhi.json")
    if not os.path.exists(fp):
        return {}
    with open(fp, encoding="utf-8") as fh:
        return json.load(fh).get("series", {}).get(clave, {})


def tabla_descomposicion(d):
    """Tendencia de cada termino, atribucion y drivers de cada uno."""
    if not d or not d.get("atribucion"):
        return ""
    t, a = d["tendencias"], d["atribucion"]

    def tr(x):
        if x.get("sen") is None:
            return "—"
        sig = "" if (x.get("p") or 1) < 0.05 else " <small>n.s.</small>"
        return f"{x['sen']:+.4f} °C/año (p={x['p']:.3f}, n={x['n']}){sig}"

    tend = (f"<table><tr><th>Término</th><th>Tendencia</th></tr>"
            f"<tr><td>LST de la superficie <b>impermeable</b></td>"
            f"<td>{tr(t['LST_impermeable'])}</td></tr>"
            f"<tr><td>LST del <b>bosque de referencia</b></td>"
            f"<td>{tr(t['LST_bosque'])}</td></tr>"
            f"<tr><td><b>SUHI</b> (la diferencia)</td>"
            f"<td>{tr(t['SUHI'])}</td></tr></table>")

    lect = (f"<p><b>De dónde viene el cambio del SUHI.</b> "
            f"{a['tendencia_SUHI_C_por_ano']:+.4f} = "
            f"{a['tendencia_LST_impermeable_C_por_ano']:+.4f} (impermeable) − "
            f"{a['tendencia_LST_bosque_C_por_ano']:+.4f} (bosque). "
            f"El término urbano pesa un {a['aporte_del_termino_urbano_pct']:.0f} % "
            f"y el de la referencia un {a['aporte_del_termino_bosque_pct']:.0f} %. "
            f"Lectura: {a['lectura']}.</p>")

    filas = []
    for fam, titulo in (("atmosfericos", "Atmosféricos y de medida"),
                        ("superficie", "Superficie y cobertura")):
        vistos = set()
        for term in ("drivers_LST_impermeable", "drivers_LST_bosque",
                     "drivers_SUHI_neto"):
            vistos |= set(d.get(term, {}).get(fam, {}))
        for k in sorted(vistos):
            cel, etq, alguno = "", k, False
            for term in ("drivers_LST_impermeable", "drivers_LST_bosque",
                         "drivers_SUHI_neto"):
                v = d.get(term, {}).get(fam, {}).get(k, {})
                etq = v.get("etiqueta", etq)
                rho, p, n = v.get("rho"), v.get("p"), v.get("n", 0)
                if rho is None:
                    cel += f"<td>—</td>"
                    continue
                alguno = True
                b = "<b>" if v.get("utilizable") else ""
                c = "</b>" if v.get("utilizable") else ""
                cel += f"<td>{b}{rho:+.2f}{c} <small>p={p:.3f} n={n}</small></td>"
            if alguno:
                filas.append(f"<tr><td><small>{titulo}</small><br>{etq}</td>{cel}</tr>")
    if not filas:
        return tend + lect
    tabla = ("<table><tr><th>Variable</th><th>vs LST impermeable</th>"
             "<th>vs LST bosque</th><th>vs SUHI neto</th></tr>"
             + "".join(filas) + "</table>")
    return tend + lect + tabla


def load_indices_suhi(out_root):
    """(ultima fila, primera fila, correlaciones) de build_indices_suhi.py."""
    fc = os.path.join(out_root, "indices_suhi.csv")
    fj = os.path.join(out_root, "indices_suhi.json")
    filas, corr = [], {}
    if os.path.exists(fc):
        with open(fc, encoding="utf-8") as fh:
            filas = list(csv.DictReader(fh))
    if os.path.exists(fj):
        with open(fj, encoding="utf-8") as fh:
            corr = json.load(fh).get("correlaciones", {})
    return filas, corr


def tabla_indices_suhi(filas, corr, claves):
    """Valor inicial/final de cada indice y su asociacion con las series SUHI."""
    if not filas:
        return ""

    def val(f, k):
        v = f.get(k)
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    ini, fin = filas[0], filas[-1]
    presentes = [(k, t) for k, t in claves if k in corr]
    th = "".join(f"<th colspan=2>{t}</th>" for _k, t in presentes)
    sub = "".join("<th>ρ</th><th>p (n)</th>" for _ in presentes)
    out = []
    for k, (fam, nom, expl) in INDICE_FAMILIA.items():
        vi, vf = val(ini, k), val(fin, k)
        celdas = ""
        for sk, _t in presentes:
            v = corr[sk].get(k, {})
            rho, p, n = v.get("rho"), v.get("p"), v.get("n", 0)
            if rho is None:
                celdas += f"<td>—</td><td>n={n}</td>"
            else:
                b = "<b>" if v.get("utilizable") else ""
                c = "</b>" if v.get("utilizable") else ""
                celdas += f"<td>{b}{rho:+.2f}{c}</td><td>{p:.3f} (n={n})</td>"
        ini_txt = f"{vi:,.2f}" if vi is not None else "—"
        # Un indice sin valor NO se oculta: se muestra con su motivo. La PCU
        # queda indefinida cuando el bosque no disminuyo en el periodo -no hay
        # denominador-, y esconder la fila borraria justamente ese hallazgo.
        if vf is None:
            fin_txt = ("<b>n/a</b><br><small>el bosque no disminuyó "
                       "en el periodo</small>" if k == "PCU_pct"
                       else "<b>n/a</b><br><small>sin dato suficiente</small>")
        else:
            fin_txt = f"<b>{vf:,.2f}</b>"
        out.append(f"<tr><td><b>{nom}</b><br><small>{fam} · {expl}</small></td>"
                   f"<td>{ini_txt}</td><td>{fin_txt}</td>{celdas}</tr>")
    if not out:
        return ""
    return (f"<table><tr><th rowspan=2>Índice derivado</th>"
            f"<th rowspan=2>{ini.get('anio', '')}</th>"
            f"<th rowspan=2>{fin.get('anio', '')}</th>{th}</tr>"
            f"<tr>{sub}</tr>{''.join(out)}</table>")

DRIVER_ETIQUETA = {
    "bosque_ha": "Bosque (ha)",
    "bosque_frac": "Fracción de bosque en el AOI",
    "deforestacion_ha": "Pérdida de bosque anual (ha/año)",
    "deforestacion_acum_ha": "Pérdida de bosque acumulada (ha)",
    "impermeable_ha": "Superficie impermeable (ha)",
    "agropecuario_ha": "Cobertura agropecuaria (ha)",
    "veg_no_boscosa_ha": "Vegetación no boscosa (ha)",
    "suelo_desnudo_ha": "Suelo desnudo (ha)",
    "agua_ha": "Agua (ha)",
    "bosque_a_urbano_ha": "Conversión bosque → urbano (ha/año)",
    "bosque_a_agro_ha": "Conversión bosque → agropecuario (ha/año)",
}


def load_drivers_cobertura(out_root):
    """(filas anuales, correlaciones) de build_drivers_cobertura.py."""
    fc = os.path.join(out_root, "drivers_cobertura.csv")
    fj = os.path.join(out_root, "drivers_cobertura.json")
    filas, corr = [], {}
    if os.path.exists(fc):
        with open(fc, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                filas.append(r)
    if os.path.exists(fj):
        with open(fj, encoding="utf-8") as fh:
            corr = json.load(fh).get("correlaciones", {})
    return filas, corr


def tabla_drivers_cobertura(corr, claves):
    """Tabla HTML de asociacion driver vs SUHI, para las series indicadas."""
    if not corr:
        return ""
    presentes = [(k, t) for k, t in claves if k in corr]
    if not presentes:
        return ""
    th = "".join(f"<th colspan=2>{t}</th>" for _k, t in presentes)
    sub = "".join("<th>ρ</th><th>p (n)</th>" for _ in presentes)
    filas = []
    for d, etq in DRIVER_ETIQUETA.items():
        celdas = ""
        alguno = False
        for k, _t in presentes:
            v = corr[k].get(d, {})
            rho, p, n = v.get("rho"), v.get("p"), v.get("n", 0)
            if rho is None:
                celdas += f"<td>—</td><td>n={n}</td>"
                continue
            alguno = True
            fuerte = v.get("utilizable")
            marca = "<b>" if fuerte else ""
            cierra = "</b>" if fuerte else ""
            celdas += (f"<td>{marca}{rho:+.2f}{cierra}</td>"
                       f"<td>{p:.3f} (n={n})</td>")
        if alguno:
            filas.append(f"<tr><td>{etq}</td>{celdas}</tr>")
    if not filas:
        return ""
    return (f"<table><tr><th rowspan=2>Variable de cobertura</th>{th}</tr>"
            f"<tr>{sub}</tr>{''.join(filas)}</table>")

# ---------------------------------------------------------------------------
# Lectura de datos
# ---------------------------------------------------------------------------
EXCLUDE_FLAGS = {"descartado_cobertura", "insuficiente_escenas", "sin_escenas",
                 "descartado_fisica",
                 # ninguna escena del año supera el cribado fisico (§7.2):
                 # no hay dato utilizable, distinto de haberlo y ser malo
                 "sin_escenas_utiles"}

# Configuracion de serie (se fija en main): permite correr una serie alterna
# (p.ej. pura MapBiomas) con su propio CSV, sufijo de salida y mascara.
SERIE = {"csv": "resumen_anual.csv", "json": "reporte_calidad.json",
         "suffix": "", "mask_suffix": "", "homogeneo": False}
CIUDAD = "iquitos"   # se fija en main(); usado en titulos de figuras


def _ct():
    return CIUDAD.replace("_", " ").title()


def load_series(out_root: str, csv_name: str = None):
    """Serie anual filtrada por calidad (C5). Devuelve (rows, excluidos):
    rows conserva 'publicable' y 'valido'; excluidos lista (anio, flag) de los
    anios descartados para documentarlos en el reporte."""
    rows, excluded = [], []
    csv_name = csv_name or SERIE["csv"]
    with open(os.path.join(out_root, csv_name), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            flag = (r.get("flag_calidad") or "").strip()
            if not r.get("SUHI_A_expansion_C") or flag in EXCLUDE_FLAGS:
                excluded.append((int(r["anio"]), flag or "sin_datos"))
                continue
            rows.append({
                "anio": int(r["anio"]),
                "escenas": int(r["n_escenas_landsat"]) if r["n_escenas_landsat"] else None,
                "suhi_a": float(r["SUHI_A_expansion_C"]),
                "suhi_c": float(r["SUHI_C_expansion_C"]),
                "ref": float(r["ref_bosque_LST_C"]),
                "cob_u": float(r["cobertura_urbano"]) if r["cobertura_urbano"] else None,
                "cob_f": float(r["cobertura_bosque"]) if r["cobertura_bosque"] else None,
                "flag": flag,
                "fuente": (r.get("fuente_mascara_urbana") or "").strip(),
            })
    rows.sort(key=lambda x: x["anio"])
    return rows, excluded


def load_panel_series(out_root: str) -> Dict[int, float]:
    """SUHI A 'panel' (mediana LST sobre urbano_max FIJO - bosque) por anio,
    desde reporte_calidad.json. Al usar el mismo conjunto de pixeles en toda la
    serie, es inmune al cambio de fuente de la mascara anual (MapBiomas -> DW)."""
    p = os.path.join(out_root, SERIE["json"])
    if not os.path.exists(p):
        return {}
    rep = json.load(open(p, encoding="utf-8"))
    out = {}
    for y in rep.get("anios", []):
        v = (y.get("suhi") or {}).get("A_panel")
        if isinstance(v, (int, float)):
            out[int(y["anio"])] = float(v)
    return out


def urban_area_ha(out_root: str, year: int) -> float:
    ms = SERIE["mask_suffix"]
    p = os.path.join(out_root, str(year), f"mask_urbano_t{ms}_{year}.tif")
    if not os.path.exists(p):
        p = os.path.join(out_root, str(year), f"mask_urbano_t_{year}.tif")
    if not os.path.exists(p):
        return float("nan")
    with rasterio.open(p) as ds:
        a = ds.read(1)
        px = float((a == 1).sum())
        res = ds.res[0]
    return px * (res ** 2) / 1e4


def utfvi_fractions(out_root: str, year: int) -> Dict[int, float]:
    p = os.path.join(out_root, str(year), f"UTFVI_{year}.tif")
    if not os.path.exists(p):
        return {}
    with rasterio.open(p) as ds:
        if ds.count < 2:
            return {}
        cls = ds.read(2)
    valid = cls[(cls >= 1) & (cls <= 6)]
    tot = valid.size
    if not tot:
        return {}
    return {c: float((valid == c).sum()) / tot for c in range(1, 7)}


def d_by_class_mean(out_root: str) -> Dict[str, float]:
    """Promedio del metodo D por clase, SOLO anios publicables (evita que los
    compuestos contaminados por nubes distorsionen las medias)."""
    p = os.path.join(out_root, SERIE["json"])
    if not os.path.exists(p):
        return {}
    rep = json.load(open(p, encoding="utf-8"))
    acc: Dict[str, List[float]] = {}
    for y in rep.get("anios", []):
        if (y.get("flag_calidad") or "") != "publicable":
            continue
        d = (y.get("suhi") or {}).get("D_by_class") or {}
        for k, v in d.items():
            if isinstance(v, (int, float)):
                acc.setdefault(k, []).append(v)
    return {k: float(np.mean(v)) for k, v in acc.items() if v}


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------
def _style(ax):
    ax.grid(True, color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)


def _era_line(ax, yr):
    """Marca el cambio de fuente de la mascara anual (MapBiomas -> DW) en 2016."""
    if SERIE["homogeneo"]:
        return
    if yr.min() < 2016 <= yr.max():
        ax.axvline(2015.5, color="#888", ls="--", lw=1)
        ax.text(2015.2, ax.get_ylim()[1], "MapBiomas ", ha="right", va="top",
                fontsize=7, color="#666")
        ax.text(2015.9, ax.get_ylim()[1], " Dynamic World", ha="left", va="top",
                fontsize=7, color="#666")


def load_modis_series(out_root):
    """Serie SUHI MODIS día/noche 2000-2025 (run_modis_suhi_utfvi_series.py)."""
    fp = os.path.join(out_root, "lst_fina", "modis_suhi_utfvi_series.csv")
    if not os.path.exists(fp):
        return []
    rows = []
    for r in csv.DictReader(open(fp, encoding="utf-8")):
        try:
            rows.append({"anio": int(r["year"]), "sd": float(r["suhi_day"]),
                         "sn": float(r["suhi_night"]), "nobs": float(r["n_obs_day"] or 0)})
        except (ValueError, KeyError, TypeError):
            continue
    return rows


def load_noche_fina(out_root, sensor):
    """Serie NOCTURNA ANUAL de un sensor fino (ECOSTRESS 70 m / ASTER 90 m),
    generada por build_noche_anual.py. Solo años que pasaron el control de
    calidad: con pocas noches y cobertura parcial el SUHI anual es ruido."""
    fp = os.path.join(out_root, "lst_fina", f"noche_anual_{sensor}.csv")
    if not os.path.exists(fp):
        return []
    rows = []
    for r in csv.DictReader(open(fp, encoding="utf-8")):
        flag = (r.get("flag_calidad") or "").strip()
        if flag in ("descartado_cobertura", ""):
            continue
        try:
            rows.append({"anio": int(r["anio"]), "suhi": float(r["SUHI_noche_C"]),
                         "n": int(r["n_noches"]), "cob": float(r["cobertura"]),
                         "flag": flag})
        except (ValueError, KeyError, TypeError):
            continue
    return sorted(rows, key=lambda r: r["anio"])


def modis_trends(ms):
    """Devuelve (mk_dia, mk_noche) sobre años fiables (>=100 obs diurnas)."""
    if not ms:
        return None, None
    yr = np.array([r["anio"] for r in ms])
    sd = np.array([r["sd"] for r in ms]); sn = np.array([r["sn"] for r in ms])
    conf = np.array([r["nobs"] >= 100 for r in ms])
    return mann_kendall(yr[conf], sd[conf]), mann_kendall(yr[conf], sn[conf])


def fig_modis_daynight(out_root, fig_dir):
    """SUHI MODIS 1 km DÍA y NOCHE por año, con eventos climáticos (nueva fase
    nocturna que la serie Landsat no cubre)."""
    ms = load_modis_series(out_root)
    if not ms:
        return None
    yr = np.array([r["anio"] for r in ms])
    sd = np.array([r["sd"] for r in ms]); sn = np.array([r["sn"] for r in ms])
    conf = np.array([r["nobs"] >= 100 for r in ms])
    fig, ax = plt.subplots(figsize=(9.6, 4.4))
    ax.plot(yr, sd, "o-", color="#D55E00", lw=2, ms=4,
            label="SUHI DÍA (Terra/Aqua ~10:30–13:30)")
    ax.plot(yr, sn, "s-", color="#0072B2", lw=2, ms=4,
            label="SUHI NOCHE (~22:30–01:30)")
    if (~conf).any():   # años de muestreo escaso (2000-2002 Terra-solo)
        ax.plot(yr[~conf], sd[~conf], "o", mfc="white", mec="#D55E00", ms=6, lw=0)
        ax.plot(yr[~conf], sn[~conf], "s", mfc="white", mec="#0072B2", ms=6, lw=0)
    mk_d = mann_kendall(yr[conf], sd[conf])
    if mk_d["sen"] is not None:
        ax.plot(yr, np.median(sd[conf]) + mk_d["sen"] * (yr - np.median(yr[conf])),
                ":", color="#D55E00", lw=1, alpha=0.7)
    ax.axhline(0, color="black", lw=0.7)
    ax.set_title(f"SUHI MODIS 1 km — DÍA y NOCHE — {_ct()} {yr.min()}–{yr.max()}")
    ax.set_ylabel("SUHI urbano−bosque (°C)"); ax.set_xlabel("Año")
    _style(ax); _era_line(ax, yr)
    draw_climate_events(ax, int(yr.min()), int(yr.max()))
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    fig.tight_layout()
    out = os.path.join(fig_dir, "fig_suhi_modis_daynight.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out


def load_explicacion(out_root):
    """Filas de explicacion_interanual.csv (§12.6) de esta ciudad."""
    fp = os.path.join(out_root, "explicacion_interanual.csv")
    if not os.path.exists(fp):
        return []
    with open(fp, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def tabla_explicacion(filas):
    """Anos ordenados por magnitud del cambio, con su factor dominante."""
    if not filas:
        return ""
    ETQ = {"muestreo": "fechas de captura", "meteo": "meteorología del paso",
           "superficie": "cambio de la superficie", "resto": "no explicado",
           "sin_datos_suficientes": "sin datos suficientes"}

    def f(r, k):
        try:
            return float(r[k])
        except (TypeError, ValueError, KeyError):
            return None

    con = [r for r in filas if f(r, "d_SUHI") is not None]
    con.sort(key=lambda r: -abs(f(r, "d_SUHI")))
    top = con[:12]
    fil = []
    for r in top:
        d = f(r, "d_SUHI")
        cel = ""
        for k in ("muestreo", "meteo", "superficie", "resto"):
            v = f(r, "c_" + k)
            dom = r.get("factor_dominante") == k
            cel += (f"<td>{'<b>' if dom else ''}{v:+.2f}{'</b>' if dom else ''}</td>"
                    if v is not None else "<td>—</td>")
        fil.append(f"<tr><td>{r['anio']}</td>"
                   f"<td>{'▲' if d > 0 else '▼'} {d:+.2f}</td>{cel}"
                   f"<td>{ETQ.get(r.get('factor_dominante'), '—')}</td></tr>")
    cuenta = {}
    for r in filas:
        k = r.get("factor_dominante")
        cuenta[k] = cuenta.get(k, 0) + 1
    res = ", ".join(f"{ETQ.get(k, k)}: {v}" for k, v in
                    sorted(cuenta.items(), key=lambda kv: -kv[1]))
    return ("<table><thead><tr><th>Año</th><th>ΔSUHI (°C)</th>"
            "<th>Fechas</th><th>Meteo</th><th>Superficie</th><th>No expl.</th>"
            "<th>Factor dominante</th></tr></thead>"
            f"<tbody>{''.join(fil)}</tbody></table>"
            f"<p><small>Los 12 años con mayor cambio, de {len(filas)} con par "
            f"consecutivo. Factor dominante en el conjunto de la ciudad — "
            f"{res}.</small></p>")


def _jload(out_root, nombre):
    fp = os.path.join(out_root, nombre)
    if not os.path.exists(fp):
        return {}
    with open(fp, encoding="utf-8") as fh:
        return json.load(fh)


def tabla_cev(out_root):
    """Capacidad de enfriamiento del verde urbano y su alcance (§6.5.2)."""
    d = _jload(out_root, "cev.json")
    if not d:
        return ""
    fp = os.path.join(out_root, "cev.csv")
    filas = []
    if os.path.exists(fp):
        with open(fp, encoding="utf-8") as fh:
            filas = list(csv.DictReader(fh))
    if not filas:
        return ""

    def f(r, k):
        try:
            return float(r[k])
        except (TypeError, ValueError, KeyError):
            return None

    def cel(v, fmt):
        return "<td>—</td>" if v is None else f"<td>{v:{fmt}}</td>"

    cuerpo = ""
    for r in filas[-8:]:
        cuerpo += ("<tr>"
                   f"<td>{r['anio']}</td>"
                   + cel(f(r, "CEV_C"), "+.2f")
                   + cel(f(r, "DIV_m"), ".0f")
                   + cel(f(r, "amplitud_C"), "+.2f")
                   + f"<td>{r.get('n_parches', '')}</td>"
                   + f"<td>{r.get('n_parches_sin_giro', '')}</td>"
                   + cel(f(r, "LST_verde_intraurbano_C"), ".1f")
                   + cel(f(r, "LST_impermeable_C"), ".1f")
                   + "</tr>")
    t = d.get("tendencia_CEV", {})
    sen, p = t.get("sen_C_por_anio"), t.get("p_mann_kendall")
    tend = "sin tendencia calculable"
    if sen is not None and p is not None:
        tend = (f"la capacidad de enfriamiento <b>{'crece' if sen > 0 else 'cae'} "
                f"{abs(sen):.3f} °C/año</b> (Mann-Kendall p={p:.3f})"
                if p < 0.05 else
                f"la tendencia ({sen:+.3f} °C/año) no es significativa "
                f"(p={p:.3f})")
    return (f"<p>Mediana de la serie: <b>{d.get('CEV_mediana_C'):+.2f} °C</b> de "
            f"enfriamiento y <b>{d.get('DIV_mediana_m'):.0f} m</b> de alcance; "
            f"sobre {d.get('n_anios')} años, {tend}.</p>"
            "<table><thead><tr><th>Año</th><th>Enfriamiento (°C)</th>"
            "<th>Alcance (m)</th><th>Amplitud (°C)</th><th>Parches</th>"
            "<th>Sin punto de giro</th><th>LST verde</th>"
            "<th>LST impermeable</th></tr></thead>"
            f"<tbody>{cuerpo}</tbody></table>"
            "<p><small>Últimos 8 años de la serie; el histórico completo está en "
            "<code>cev.csv</code> y la curva por parche en "
            "<code>cev_perfil.csv</code>.</small></p>")


def tabla_sostenibilidad(out_root):
    """ODS 11.3.1 y area verde por habitante, por fuente de poblacion (§6.5.3)."""
    d = _jload(out_root, "indices_sostenibilidad.json")
    if not d:
        return ""
    ods = d.get("ods_11_3_1") or {}
    fil = ""
    for fu in sorted(ods):
        o = ods[fu]
        r = o.get("LCRPGR")
        cel = ("<td><i>no interpretable</i></td>" if r is None
               else f"<td><b>{r:.2f}</b></td>" if r > 1 else f"<td>{r:.2f}</td>")
        fil += (f"<tr><td>{fu}</td>"
                f"<td>{o['periodo'][0]}–{o['periodo'][1]}</td>"
                f"<td>{o.get('TCS_pct_anual')}</td>"
                f"<td>{o.get('TCP_pct_anual')}</td>{cel}"
                f"<td><small>{o.get('interpretacion','')}</small></td></tr>")
    ep = d.get("epocas") or []
    avh = ""
    for fu in sorted({e["fuente_poblacion"] for e in ep}):
        ee = [e for e in ep if e["fuente_poblacion"] == fu]
        if not ee:
            continue
        u = ee[-1]
        avh += (f"<tr><td>{fu}</td><td>{u['epoca']}</td>"
                f"<td>{u['poblacion_aoi']:,}</td>"
                f"<td>{u.get('AVH_intraurbano_m2_hab')}</td>"
                f"<td>{u.get('AVH_aoi_m2_hab')}</td></tr>").replace(",", " ")
    return ("<h3>ODS 11.3.1: ¿la ciudad se expande más rápido de lo que crece su "
            "gente?</h3>"
            "<table><thead><tr><th>Fuente de población</th><th>Periodo</th>"
            "<th>Suelo (%/año)</th><th>Población (%/año)</th><th>Razón</th>"
            "<th>Lectura</th></tr></thead>"
            f"<tbody>{fil}</tbody></table>"
            "<p><small>Razón por encima de 1 = la ciudad consume suelo más "
            "rápido de lo que crece su población, es decir se expande perdiendo "
            "densidad.</small></p>"
            "<p class=\"cav\"><b>El indicador depende de qué fuente de población "
            "se use, y no poco.</b> Sobre las 15 ciudades, GHS-POP y WorldPop "
            "coinciden en el veredicto —por encima o por debajo de 1— en 12, "
            "pero lo invierten en 2 (Iquitos y Pucallpa) y la magnitud puede "
            "diferir en un factor 4 incluso cuando coinciden (Pucallpa: 3.77 "
            "frente a 0.90). El numerador, la superficie impermeable, se mide aquí "
            "y es firme; la incertidumbre está toda en el denominador. Lo "
            "defendible es la lectura conjunta de las dos filas, no una de "
            "ellas.</p>"
            "<h3>Área verde por habitante</h3>"
            "<table><thead><tr><th>Fuente</th><th>Época</th><th>Población AOI</th>"
            "<th>Intraurbana (m²/hab)</th><th>Todo el AOI (m²/hab)</th></tr>"
            "</thead>"
            f"<tbody>{avh}</tbody></table>"
            "<p class=\"cav\"><b>Ninguna de estas cifras es un veredicto de "
            "cumplimiento.</b> El estándar de ~9 m²/hab que suele citarse se "
            "refiere a área verde <b>pública y accesible</b>, y aquí se mide "
            "vegetación de cualquier tipo y titularidad: separarlas exige un "
            "inventario de espacio público que no existe para estas ciudades. "
            "La columna del AOI incluye además el bosque circundante y no es "
            "área verde urbana: se da para trazabilidad. Y las tres fuentes de "
            "población difieren hasta un factor 2 sobre el mismo AOI, así que "
            "todo lo que se divide por población se lee por fuente, nunca como "
            "cifra única (§6.5.3).</p>")


def tabla_rsei(out_root):
    """RSEI: calidad ecologica sintetica, serie comparable entre anos (§6.5.4)."""
    d = _jload(out_root, "rsei.json")
    if not d:
        return ""
    an = d.get("anios") or []
    if len(an) < 5:
        return ""
    car = d.get("cargas_pc1", {})
    cuerpo = "".join(
        f"<tr><td>{a['anio']}</td><td>{a['RSEI_aoi']:.3f}</td>"
        f"<td>{a['RSEI_impermeable'] if a['RSEI_impermeable'] is not None else '—'}"
        f"</td><td>{a['verdor_medio']}</td><td>{a['humedad_medio']}</td>"
        f"<td>{a['calor_medio']}</td><td>{a['sequedad_medio']}</td></tr>"
        for a in an[-8:])
    def _frase(t):
        s, p = t.get("sen_por_anio"), t.get("p_mann_kendall")
        if s is None:
            return "sin tendencia calculable"
        if p is not None and p < 0.05:
            return (f"<b>{'mejora' if s > 0 else 'empeora'} {abs(s):.4f}/año</b> "
                    f"(p={p:.3f})")
        return f"{s:+.4f}/año, no significativa (p={p:.3f})"

    e = d.get("escalon_2013") or {}
    a, b = (d.get("tendencia_aoi_era_TM_ETM", {}),
            d.get("tendencia_aoi_era_OLI", {}))
    salto = e.get("salto")
    tend = (f"<b>no se publica tendencia de periodo completo.</b> El cambio de "
            f"sensor Landsat 5/7 → 8 de 2013 mete aquí un escalón de "
            f"<b>{salto:+.3f}</b>"
            + (f" (el ruido de los demás cortes de la serie es "
               f"{e.get('ruido_p95_otros_cortes'):.3f})"
               if e.get("ruido_p95_otros_cortes") is not None else "")
            + ", y el RSEI es un nivel: a diferencia del SUHI, que es una "
              "diferencia, ese salto no se cancela. Dentro de cada era: "
              f"1985–2012 {_frase(a)}; 2013–2025 {_frase(b)}"
            if salto is not None else
            "no se publica tendencia de periodo completo por el cambio de sensor "
            f"de 2013. Dentro de cada era: 1985–2012 {_frase(a)}; "
            f"2013–2025 {_frase(b)}")
    cargas = ", ".join(f"{k} {v:+.2f}" for k, v in car.items())
    return (f"<p>La primera componente explica el "
            f"<b>{d.get('varianza_explicada_pc1', 0)*100:.0f} %</b> de la "
            f"varianza, con cargas {cargas}; los cuatro signos son los que exige "
            f"su papel físico"
            f"{'' if d.get('signos_coherentes', True) else ' <b>SALVO ' + ','.join(d.get('componentes_con_signo_inesperado', [])) + '</b>'}"
            f". Sobre {d.get('n_anios')} años, {tend}.</p>"
            "<table><thead><tr><th>Año</th><th>RSEI (AOI)</th>"
            "<th>RSEI (impermeable)</th><th>Verdor</th><th>Humedad</th>"
            "<th>Calor (°C)</th><th>Sequedad</th></tr></thead>"
            f"<tbody>{cuerpo}</tbody></table>"
            "<p><small>Últimos 8 años; serie completa en <code>rsei.csv</code>. "
            "RSEI alto = mejor calidad ecológica. Los límites de normalización y "
            "las cargas son <b>fijos para toda la serie</b>: sin eso el índice "
            "sería relativo a cada imagen y no habría serie en absoluto. Es "
            "condición necesaria pero no suficiente — la comparación sigue sin "
            "cruzar 2013, por el motivo que explica el párrafo siguiente "
            "(§6.5.4).</small></p>")


def bloque_geometria(out_root, ciudad):
    """Por que octubre calienta y julio enfria EN ESTA CIUDAD (§12.5)."""
    fp = os.path.join(os.path.dirname(out_root), "geometria_solar_FUENTES.json")
    if not os.path.exists(fp):
        return ""
    with open(fp, encoding="utf-8") as fh:
        d = json.load(fh)
    clave = (ciudad or "").strip().lower()
    c = (d.get("contraste_julio_octubre") or {}).get(clave)
    if not c:
        return ""
    return ("<p class=\"cav\"><b>¿Y por qué el mes importa?</b> No es la rotación "
            "de la Tierra: Landsat es heliosincrónico y cruza siempre a la misma "
            "hora solar, así que eso está fijado por diseño. Es la <b>geometría "
            "orbital</b> —la declinación solar y la distancia Tierra-Sol—, que se "
            "calcula exactamente de la fecha y la latitud. En esta ciudad "
            f"(latitud {c['lat']:+.2f}°) una escena de <b>octubre</b> recibe "
            f"<b>{c['octubre_sobre_julio_pct']:+.1f} %</b> más radiación en el "
            f"instante del paso que una de <b>julio</b> "
            f"({c['octubre_Wm2']:.0f} frente a {c['julio_Wm2']:.0f} W/m² en el "
            "tope de la atmósfera). Por eso la estación seca amazónica, de junio "
            "a septiembre, <b>enfría</b> el resultado en vez de calentarlo: "
            "coincide con el mínimo anual de irradiancia, no con el máximo "
            "(§12.5).</p>")


def bloque_decadal(out_root, ciudad):
    """El cambio de ESTA ciudad a escala decenal, y de donde sale (§12.8).

    El ano no es interpretable (§12.6-12.8). La decada si se presenta, y aqui se
    muestra la de esta ciudad junto con la descomposicion que explica el cambio:
    cuanto se calienta el impermeable frente al bosque de referencia.
    """
    cab = ("<h2>Si el año no se puede leer, ¿qué sí? La década</h2>\n"
           "<p>La sección anterior termina en una conclusión incómoda: el valor "
           "de un año concreto no es interpretable. La salida no es dejar de "
           "medir, es <b>cambiar la escala de lectura</b>. Promediar diez años "
           "divide el ruido de muestreo por la raíz del número de años, y a esa "
           "escala el cambio sí se sostiene.</p>")

    # La serie de Dynamic World empieza en 2016: no hay dos decadas que comparar,
    # y el analisis decenal es de la serie homogenea MapBiomas (§9.1, §12.8).
    if SERIE.get("suffix") == "_dw":
        return (cab + "<p class=\"cav\">Este análisis necesita la serie completa "
                "1985–2025 y por tanto <b>solo existe en el reporte MapBiomas</b> "
                "de esta ciudad: Dynamic World arranca en 2016 y no llega a dos "
                "décadas. Las dos series no se mezclan (§9.1).</p>")

    root = os.path.dirname(out_root)
    clave = (ciudad or "").strip().lower()

    def _csv(nombre):
        fp = os.path.join(root, nombre)
        if not os.path.exists(fp):
            return []
        with open(fp, encoding="utf-8") as fh:
            return [r for r in csv.DictReader(fh)
                    if (r.get("ciudad") or "").strip().lower() == clave]

    filas, pares = _csv("cambio_decadal.csv"), _csv("cambio_decadal_pares.csv")
    if len(filas) < 2:
        return ""      # sin dos decadas no hay nada que comparar
    glob = _jload(root, "cambio_decadal.json")

    def f(r, k):
        try:
            return float(r[k])
        except (TypeError, ValueError, KeyError):
            return None

    def cel(v, fmt):
        return "<td>—</td>" if v is None else f"<td>{v:{fmt}}</td>"

    filas.sort(key=lambda r: r.get("decada", ""))
    cuerpo = ""
    for r in filas:
        cuerpo += ("<tr>"
                   f"<td>{r.get('decada', '').replace('-', '–')}</td>"
                   + cel(f(r, "SUHI_C"), ".2f")
                   + cel(f(r, "LST_impermeable_C"), ".1f")
                   + cel(f(r, "LST_bosque_C"), ".1f")
                   + f"<td>{r.get('n_anios', '')}</td></tr>")

    pri, ult = f(filas[0], "SUHI_C"), f(filas[-1], "SUHI_C")
    if pri is None or ult is None:
        return ""
    d = ult - pri
    dec_pri = filas[0].get("decada", "").replace("-", "–")
    dec_ult = filas[-1].get("decada", "").replace("-", "–")
    verbo = "sube" if d > 0 else "baja"

    # descomposicion pareada de esta ciudad
    exc = [(f(p, "d_LST_impermeable_C"), f(p, "d_LST_bosque_C")) for p in pares]
    exc = [q for q in exc if q[0] is not None and q[1] is not None]
    txt_exc = ""
    if exc:
        du = float(np.median([q[0] for q in exc]))
        db = float(np.median([q[1] for q in exc]))
        dd = float(np.median([q[0] - q[1] for q in exc]))
        cual = ("el impermeable se calienta <b>más</b> que el bosque"
                if dd > 0 else "el bosque se calienta <b>más</b> que el impermeable")
        txt_exc = (f"<p><b>De dónde sale ese cambio.</b> Por cada paso de década, "
                   f"en esta ciudad la LST del suelo impermeable se mueve "
                   f"<b>{du:+.2f} °C</b> y la del bosque de referencia "
                   f"<b>{db:+.2f} °C</b>. La diferencia entre ambas, "
                   f"<b>{dd:+.2f} °C</b>, es exactamente el cambio del SUHI: aquí "
                   f"{cual}. Las dos superficies se calientan casi a la par —en el "
                   f"conjunto de las 15 ciudades el <b>69 %</b> del calentamiento "
                   f"es común a ambas y solo el <b>31 %</b> es el diferencial que "
                   f"el SUHI mide—, así que el SUHI no dice cuánto se calienta "
                   f"esta ciudad, dice cuánto se calienta <b>de más</b> que su "
                   f"entorno (§12.8).</p>")

    ctx = ""
    if glob:
        largo = glob.get("primera_vs_ultima_decada") or {}
        mini = (glob.get("bloque_minimo_con_senal") or {}).get("Landsat 30 m")
        if largo:
            ctx = (f"<p class=\"cav\"><b>Cómo leer esta tabla.</b> Un salto suelto "
                   f"de una década a la siguiente <b>no se distingue del ruido</b>: "
                   f"con la cadencia de Landsat ningún bloque por debajo de "
                   f"<b>{mini or 20} años</b> alcanza una razón señal/ruido de 1 "
                   f"(el quinquenio da 0.58 y la década 0.69). Lo que sí se "
                   f"sostiene es el recorrido completo: en el conjunto de las 15 "
                   f"ciudades el SUHI sube entre la primera década y la última en "
                   f"<b>{largo.get('ciudades_al_alza', '')} de "
                   f"{largo.get('n_ciudades', '')}</b>, con "
                   f"<b>{largo.get('cambio_mediano_C', 0):+.2f} °C</b> de mediana y "
                   f"una razón señal/ruido de "
                   f"<b>{largo.get('senal_sobre_ruido', '')}</b>. La significación "
                   f"de la tendencia de esta ciudad viene de la serie anual "
                   f"completa (Mann-Kendall), no de comparar dos bloques.</p>")

    return (cab +
            f"<p>Agregando la serie de esta ciudad en bloques de diez años, el "
            f"SUHI {verbo} de <b>{pri:.2f} °C</b> en {dec_pri} a "
            f"<b>{ult:.2f} °C</b> en {dec_ult}: <b>{d:+.2f} °C</b>.</p>"
            "<table><thead><tr><th>Década</th><th>SUHI (°C)</th>"
            "<th>LST impermeable (°C)</th><th>LST bosque ref. (°C)</th>"
            "<th>Años con dato</th></tr></thead>"
            f"<tbody>{cuerpo}</tbody></table>"
            + txt_exc + ctx +
            "<p><small>Medianas de los años publicables de cada bloque, con un "
            "mínimo de 4 años por década. Serie completa en "
            "<code>cambio_decadal.csv</code> y "
            "<code>cambio_decadal_pares.csv</code>.</small></p>")


def bloque_panel(rows, panel, mk_a, mk_ap, ciudad):
    """Los dos estimadores de ESTA ciudad, con su lectura (§5.4).

    Expansion mide sobre la huella impermeable de cada ano; panel siempre sobre
    los mismos pixeles (`urbano_max`). Comparar sus tendencias separa dos cosas
    que de otro modo van juntas: que la ciudad se caliente, y que la ciudad
    crezca sobre terreno que ya era mas caliente.
    """
    exp = {int(r["anio"]): r["suhi_a"] for r in rows
           if r.get("suhi_a") is not None}
    com = sorted(set(exp) & set(panel or {}))
    if len(com) < 8:
        return ""
    n_ex = float(np.median([exp[y] for y in com]))
    n_pa = float(np.median([panel[y] for y in com]))
    s_ex = mk_a.get("sen") if mk_a else None
    s_pa = mk_ap.get("sen") if mk_ap else None

    if s_ex is None or s_pa is None:
        lectura = ("<p>No hay tendencia calculable para los dos estimadores en "
                   "esta ciudad, así que solo se comparan los niveles.</p>")
    elif s_pa > s_ex:
        extra = ""
        if s_ex < 0 <= s_pa:
            extra = (" <b>Y aquí importa mucho:</b> la serie de expansión da una "
                     "tendencia <b>negativa</b> y el panel una <b>positiva</b>. "
                     "Leyendo solo la primera se concluiría que esta ciudad se "
                     "está enfriando, y lo que ocurre es que crece sobre terreno "
                     "relativamente más fresco.")
        lectura = (f"<p><b>La tendencia del panel supera a la de la expansión</b> "
                   f"({s_pa:+.3f} frente a {s_ex:+.3f} °C/año, "
                   f"{s_pa - s_ex:+.3f} de diferencia): la ciudad <b>ya "
                   f"construida</b> se calienta más deprisa de lo que dice la "
                   f"serie principal, porque el crecimiento incorpora periferia "
                   f"menos consolidada que tira del promedio hacia abajo.{extra}"
                   f"</p>")
    else:
        lectura = (f"<p><b>Aquí la expansión sube más que el panel</b> "
                   f"({s_ex:+.3f} frente a {s_pa:+.3f} °C/año): el crecimiento de "
                   f"esta ciudad ocurrió sobre terreno <b>más caliente</b> que su "
                   f"núcleo antiguo, de modo que parte del aumento de la serie "
                   f"principal es dónde creció y no cuánto se calentó lo que ya "
                   f"había.</p>")

    return (
        "<h2>Los dos estimadores: ¿se calienta la ciudad, o es que hay más "
        "ciudad?</h2>"
        "<p>Cuando una ciudad crece, el SUHI puede subir por dos razones que se "
        "confunden: porque la superficie construida se calienta, o simplemente "
        "porque hay más superficie construida. Se separan midiendo el mismo año "
        "de dos maneras.</p>"
        "<ul>"
        "<li><b>SUHI de expansión</b> — sobre la huella impermeable <b>de cada "
        "año</b>. Es la serie principal, la que aparece en rojo en la Figura 1. "
        "Su dominio crece con la ciudad, así que mezcla las dos causas.</li>"
        "<li><b>SUHI de panel</b> — siempre sobre los <b>mismos píxeles</b>, los "
        "que llegaron a ser impermeables alguna vez (<code>urbano_max</code>). "
        "Es la línea morada. No puede subir porque la ciudad crezca: su "
        "tendencia es la de la <b>ciudad consolidada</b>.</li>"
        "</ul>"
        "<table><thead><tr><th>Estimador</th><th>Nivel (mediana)</th>"
        "<th>Tendencia de Sen</th></tr></thead><tbody>"
        f"<tr><td>Expansión — huella de cada año</td><td>{n_ex:.2f} °C</td>"
        f"<td>{trend_label(mk_a, '°C/año') if mk_a else '—'}</td></tr>"
        f"<tr><td>Panel — píxeles fijos del periodo</td><td>{n_pa:.2f} °C</td>"
        f"<td>{trend_label(mk_ap, '°C/año') if mk_ap else '—'}</td></tr>"
        f"</tbody></table>"
        f"<p>Sobre los {len(com)} años en que existen los dos, el panel queda "
        f"<b>{n_pa - n_ex:+.2f} °C</b> respecto de la expansión. Que el nivel del "
        f"panel sea menor es lo esperado y no es un defecto: el panel incluye, en "
        f"los años iniciales, píxeles de periferia que entonces todavía no eran "
        f"ciudad.</p>"
        + lectura +
        "<p class=\"cav\"><b>Los dos se publican juntos porque responden a "
        "preguntas distintas</b> —«¿cuánto más caliente está hoy la ciudad que su "
        "bosque?» y «¿se está calentando la ciudad que ya existía?»— y usar solo "
        "la primera lleva a conclusiones equivocadas sobre la segunda. El panel "
        "es además <b>inmune al cambio de fuente de la máscara</b>, porque el "
        "conjunto de píxeles no cambia en toda la serie (§5.4).</p>")


MESES_ES = [("ene", "Enero"), ("feb", "Febrero"), ("mar", "Marzo"),
            ("abr", "Abril"), ("may", "Mayo"), ("jun", "Junio"),
            ("jul", "Julio"), ("ago", "Agosto"), ("sep", "Septiembre"),
            ("oct", "Octubre"), ("nov", "Noviembre"), ("dic", "Diciembre")]


def tabla_meses_agrupada(out_root):
    """Coeficientes mensuales AGRUPANDO las 15 ciudades (§12.5).

    Es de aqui de donde sale la frase «julio enfria, octubre calienta»: son los
    coeficientes del modelo agrupado de build_sesgo_muestreo.py, y sin mostrarlos
    esa afirmacion no es verificable desde el reporte.
    """
    fp = os.path.join(os.path.dirname(out_root), "sesgo_muestreo_FUENTES.json")
    if not os.path.exists(fp):
        return ""
    with open(fp, encoding="utf-8") as fh:
        d = json.load(fh)
    mod = d.get("modelo") or {}
    RESP = [("LST_impermeable", "Δ LST impermeable"),
            ("LST_bosque", "Δ LST bosque"), ("SUHI", "Δ SUHI")]
    if not all(k in mod for k, _e in RESP):
        return ""
    # el beta es por unidad de fraccion; se muestra por +10 pp, la misma unidad
    # que la tabla por ciudad, para que ambas sean comparables de un vistazo
    vals = {k: {m: (mod[k]["beta"].get(m) or 0.0) * 0.10 for m, _n in MESES_ES}
            for k, _e in RESP}
    ext = max(abs(v) for k in vals for v in vals[k].values()) or 1.0
    fil = ""
    for m, nom in MESES_ES:
        cel = ""
        for k, _e in RESP:
            v = vals[k][m]
            fuerte = abs(v) >= 0.6 * ext
            col = "#c0392b" if v > 0 else "#2874a6"
            cel += (f"<td><b style='color:{col}'>{v:+.2f}</b></td>" if fuerte
                    else f"<td><span style='color:#888'>{v:+.2f}</span></td>")
        fil += f"<tr><td>{nom}</td>{cel}</tr>"
    n = mod["SUHI"].get("n", "")
    r2 = ", ".join(f"{e}: R²={mod[k].get('r2', 0):.3f}" for k, e in RESP)
    return ("<h3>De dónde sale «julio enfría, octubre calienta»</h3>"
            "<p>Esta tabla es el origen de esa frase, y no es un promedio de las "
            "ciudades sino un <b>ajuste único agrupando las 15</b>: una regresión "
            "de la variación interanual de cada término sobre las variaciones de "
            "las doce fracciones mensuales. Los coeficientes son el efecto "
            "marginal de cada mes, en °C por cada <b>+10 puntos porcentuales</b> "
            "de escenas de ese mes — la misma unidad que la tabla por ciudad de "
            "más abajo, para poder compararlas.</p>"
            "<table><thead><tr><th>Mes</th>"
            + "".join(f"<th>{e}</th>" for _k, e in RESP) + "</tr></thead>"
            f"<tbody>{fil}</tbody></table>"
            f"<p><small>Ajustado sobre {n} pares de años consecutivos de las 15 "
            f"ciudades ({r2}). En color, los meses de mayor efecto absoluto; en "
            f"gris, los que no destacan. Rojo calienta, azul enfría. <b>En el "
            f"ajuste agrupado julio y octubre son los dos extremos, y con signos "
            f"opuestos</b>: de ahí la frase.</small></p>"
            "<p class=\"cav\"><b>Y esa frase describe el conjunto, no a cada "
            "ciudad: conviene comprobarlo antes de aplicarla aquí.</b> "
            "Verificando ciudad por ciudad con la tabla siguiente, sobre las 13 "
            "que tienen datos suficientes: julio es el mes más frío en solo "
            "<b>4</b>, octubre el más caliente en <b>4</b>, y ambas cosas a la "
            "vez en <b>2</b> (Moyobamba y Rioja). Sobre el SUHI no se cumple en "
            "<b>ninguna</b>. Lo que sí generaliza es el <b>signo</b> —julio "
            "enfría y octubre calienta en 10 de 13—, no que sean los extremos: "
            "en la mayoría de ciudades los meses extremos son otros (marzo, "
            "mayo, noviembre o enero según el caso). Use la tabla de abajo, que "
            "es la de esta ciudad, y no esta (§12.5).</p>")


def load_efecto_mes(out_root):
    """efecto_mes.json de esta ciudad (§12.5), o {} si no se generó."""
    fp = os.path.join(out_root, "efecto_mes.json")
    if not os.path.exists(fp):
        return {}
    with open(fp, encoding="utf-8") as fh:
        return json.load(fh)


def tabla_efecto_mes(d):
    """Un mes por fila: cuánto desplaza a la LST y al SUHI DE ESTA CIUDAD."""
    meses = (d or {}).get("meses") or []
    if not meses:
        return ""
    RESP = [("LST_impermeable", "Δ LST impermeable"),
            ("LST_bosque", "Δ LST bosque"), ("SUHI", "Δ SUHI")]
    filas = []
    for m in meses:
        cel = ""
        hay = False
        for k, _e in RESP:
            v, p = m.get(f"efecto_{k}_C_por_10pp"), m.get(f"p_{k}")
            if v is None:
                cel += "<td class=\"na\">—</td>"
                continue
            hay = True
            sol = m.get("solido_" + k)
            col = "#c0392b" if v > 0 else "#2874a6"
            ini = f"<b style='color:{col}'>" if sol else "<span style='color:#888'>"
            fin = "</b>" if sol else "</span>"
            cel += f"<td>{ini}{v:+.2f}{fin} <small>p={p:.3f}</small></td>"
        if not hay:
            cel = "<td colspan='3'><small>sin variación suficiente para "\
                  "evaluarlo</small></td>"
        filas.append(f"<tr><td>{m['mes_nombre'].capitalize()}</td>"
                     f"<td>{m.get('n_anios_con_escenas', '')}</td>"
                     f"<td>{m.get('frac_media_pct', '')} %</td>{cel}</tr>")
    n = meses[0].get("n_pares", "")
    fdr = int(round((d.get("fdr") or 0.10) * 100))
    return ("<table><thead><tr><th>Mes de captura</th><th>Años con escenas</th>"
            "<th>Peso medio</th>"
            + "".join(f"<th>{e}</th>" for _k, e in RESP) + "</tr></thead>"
            f"<tbody>{''.join(filas)}</tbody></table>"
            f"<p><small>Efecto en °C por cada <b>+10 puntos porcentuales</b> de "
            f"escenas de ese mes, sobre {n} pares de años consecutivos y "
            f"publicables de esta ciudad. <b>En negrita</b> los que superan el "
            f"control de falsos positivos (Benjamini-Hochberg, FDR {fdr} %) "
            f"aplicado a los 12 meses; en gris, indicios que no lo superan y no "
            f"deben leerse como resultado. Rojo calienta, azul enfría.</small>"
            "</p>")


def load_sesgo_muestreo(out_root, termino="SUHI"):
    """{anio: sesgo en C} estimado por la composicion mensual (§12.5).

    Lo calcula build_sesgo_muestreo.py. Positivo = las fechas de captura de ese
    ano lo empujan al alza respecto del muestreo tipico de la ciudad.
    """
    fp = os.path.join(out_root, "sesgo_muestreo.csv")
    out = {}
    if not os.path.exists(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            v = r.get(f"sesgo_{termino}_C")
            if v not in (None, ""):
                try:
                    out[int(r["anio"])] = float(v)
                except ValueError:
                    pass
    return out


def fig_suhi_series(rows, fig_dir, mk_a, mk_c, mk_ref, panel=None, sesgo=None):
    yr = np.array([r["anio"] for r in rows])
    a = np.array([r["suhi_a"] for r in rows])
    c = np.array([r["suhi_c"] for r in rows])
    ref = np.array([r["ref"] for r in rows])
    pub = np.array([r["flag"] == "publicable" for r in rows])
    # Paneles APILADOS y con el eje X compartido: SUHI arriba, LST de referencia
    # debajo y, si la hay, la franja de sesgo de muestreo (§12.5) al pie. Uno
    # encima de otro y no lado a lado, para poder bajar la vista sobre un mismo
    # ano y ver a la vez si el SUHI flojea, si el bosque de referencia esta
    # anormalmente caliente y si las fechas de captura desplazan ese ano. Cada
    # panel conserva su propia escala: la referencia se mueve entre 28 y 36 C y
    # el SUHI entre 1 y 6, y meterlos en un eje gemelo obliga a leer dos escalas
    # superpuestas.
    if sesgo:
        fig = plt.figure(figsize=(13, 8.0))
        gs = fig.add_gridspec(3, 1, height_ratios=[3.0, 1.7, 1.2], hspace=0.12)
        ax = [fig.add_subplot(gs[0, 0])]
        ax_ref = fig.add_subplot(gs[1, 0], sharex=ax[0])
        ax_ses = fig.add_subplot(gs[2, 0], sharex=ax[0])
    else:
        fig = plt.figure(figsize=(13, 6.6))
        gs = fig.add_gridspec(2, 1, height_ratios=[3.0, 1.7], hspace=0.12)
        ax = [fig.add_subplot(gs[0, 0])]
        ax_ref = fig.add_subplot(gs[1, 0], sharex=ax[0])
        ax_ses = None
    ax[0].plot(yr, a, "o-", color=C_A, lw=2, ms=4,
               label="SUHI A expansión (mediana urbano_t−bosque)")
    ax[0].plot(yr, c, "s--", color=C_C, lw=2, ms=4,
               label="SUHI C expansión (P95 urbano_t−P50 bosque)")
    if panel:
        # solo anios que pasaron el control de calidad (mismos que la serie)
        yp = np.array(sorted(set(panel) & set(yr.tolist())))
        ax[0].plot(yp, [panel[y] for y in yp], "-", color="#5f4b8b", lw=1.4,
                   alpha=0.9, label="SUHI A panel (píxeles fijos urbano_max)")
    # marcador hueco = leer con cautela y NO entra al Mann-Kendall: agrupa los
    # anios 'valido' (cobertura 60-90 %) y 'cobertura_baja_limpio' (40-60 %,
    # controles fisicos superados pero medido sobre menos area)
    if (~pub).any():
        ax[0].plot(yr[~pub], a[~pub], "o", mfc="white", mec=C_A, ms=6, lw=0)
        ax[0].plot(yr[~pub], c[~pub], "s", mfc="white", mec=C_C, ms=6, lw=0)
    # lineas de tendencia Sen (calculadas sobre anios publicables)
    for vals, mk, col in [(a, mk_a, C_A), (c, mk_c, C_C)]:
        if mk["sen"] is not None:
            ax[0].plot(yr, np.median(vals[pub]) + mk["sen"] * (yr - np.median(yr[pub])),
                       ":", color=col, lw=1, alpha=0.7)
    ax[0].set_title(f"Intensidad SUHI diurna anual — {_ct()} "
                    f"{yr.min()}–{yr.max()}")
    ax[0].set_ylabel("SUHI (°C)")
    ax[0].set_xlabel("")
    plt.setp(ax[0].get_xticklabels(), visible=False)
    _style(ax[0]); _era_line(ax[0], yr)
    draw_climate_events(ax[0], int(yr.min()), int(yr.max()))
    ax[0].legend(fontsize=7.5, frameon=False, loc="upper left")

    # Panel propio para la referencia de bosque, justo debajo y alineado en X.
    ax_ref.plot(yr, ref, "^-", color=C_REF, lw=1.8, ms=4,
                label="LST de referencia (bosque estable)")
    if (~pub).any():
        ax_ref.plot(yr[~pub], ref[~pub], "^", mfc="white", mec=C_REF, ms=6, lw=0)
    ax_ref.set_ylabel("LST bosque (°C)")
    ax_ref.margins(y=0.10)      # sin esto el minimo de la serie toca el borde
    _style(ax_ref); _era_line(ax_ref, yr)
    draw_climate_events(ax_ref, int(yr.min()), int(yr.max()), markers_top=False)
    ax_ref.legend(fontsize=7.5, frameon=False, loc="upper left")
    if ax_ses is None:
        ax_ref.set_xlabel("Año")
    else:
        ax_ref.set_xlabel("")
        plt.setp(ax_ref.get_xticklabels(), visible=False)

    # La leyenda de eventos va al PIE DE LA FIGURA: dentro de cualquier panel
    # tapa la serie.
    fig.legend(handles=_events_legend_handles(), fontsize=7, frameon=False,
               loc="lower center", ncol=6, bbox_to_anchor=(0.5, -0.04))
    if ax_ses is not None:
        ys = [y for y in yr.tolist() if y in sesgo]
        vs = [sesgo[y] for y in ys]
        if ys:
            lim = max(0.25, max(abs(v) for v in vs))
            cols = ["#c0392b" if v > 0 else "#2874a6" for v in vs]
            ax_ses.bar(ys, vs, color=cols, width=0.8, lw=0)
            ax_ses.axhline(0, color="#666", lw=0.8)
            # holgura amplia: el encabezado y las anotaciones van dentro del eje
            ax_ses.set_ylim(-lim * 1.75, lim * 1.75)
            ax_ses.set_ylabel("Efecto de las FECHAS\nde captura (°C)",
                              fontsize=7.5)
            ax_ses.set_xlabel("Año")
            ax_ses.tick_params(labelsize=7)
            ax_ses.grid(True, axis="y", color="#e8e8e8", lw=0.6)
            ax_ses.set_axisbelow(True)
            for s in ("top", "right"):
                ax_ses.spines[s].set_visible(False)
            # Etiquetas DENTRO del eje, a la derecha: fuera chocaban con el
            # rotulo del eje Y.
            ax_ses.text(0.997, 0.90, "▲ el año sale más CALIENTE",
                        transform=ax_ses.transAxes, fontsize=6, va="top",
                        ha="right", color="#c0392b")
            ax_ses.text(0.997, 0.10, "▼ el año sale más FRÍO",
                        transform=ax_ses.transAxes, fontsize=6, va="bottom",
                        ha="right", color="#2874a6")
            ax_ses.text(0.003, 0.985,
                        "Cuánto desplaza a cada año la composición mensual de sus "
                        "escenas (julio enfría, octubre calienta) · estimación, "
                        "NO corregida en la serie (§12.5)",
                        transform=ax_ses.transAxes, fontsize=6.2, va="top",
                        color="#666")
            # Se anota el ano mas desplazado en cada sentido -lo que el lector
            # busca: que ano mirar con recelo-, con el texto siempre HACIA DENTRO
            # para no invadir las etiquetas del eje X.
            i_max, i_min = int(np.argmax(vs)), int(np.argmin(vs))
            for i, col in ((i_max, "#c0392b"), (i_min, "#2874a6")):
                if abs(vs[i]) > 0.15:
                    ax_ses.annotate(f"{ys[i]}: {vs[i]:+.2f} °C",
                                    xy=(ys[i], vs[i]),
                                    xytext=(0, 7 if vs[i] > 0 else -7),
                                    textcoords="offset points", fontsize=6.2,
                                    ha="center", color=col,
                                    va="bottom" if vs[i] > 0 else "top")
        ax[0].set_xlabel("")
        plt.setp(ax[0].get_xticklabels(), visible=False)
    fig.tight_layout()
    out = os.path.join(fig_dir, "fig_suhi_series.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out


def fig_enso_composite(rows, fig_dir):
    """Barras: media de SUHI A y de LST de bosque por fase ENSO (anios publicables)."""
    comp = enso_composite(rows)
    order = [p for p in ("el_nino", "neutral", "la_nina") if p in comp]
    if len(order) < 2:
        return None
    labels = {"el_nino": "El Niño", "neutral": "Neutral", "la_nina": "La Niña"}
    cols = {"el_nino": EV_COLORS["el_nino"], "neutral": "#9aa0a6",
            "la_nina": EV_COLORS["la_nina"]}
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    x = np.arange(len(order))
    for k, (metric, title, ylab) in enumerate([
        ("suhi_a", "SUHI A media por fase ENSO", "SUHI A (°C)"),
        ("ref", "LST de bosque media por fase ENSO", "LST bosque (°C)")]):
        vals = [comp[p][metric] for p in order]
        bars = ax[k].bar(x, vals, color=[cols[p] for p in order], alpha=0.85, width=0.6)
        for p, b, v in zip(order, bars, vals):
            ax[k].text(b.get_x() + b.get_width() / 2, v, f"{v:.1f}\n(n={comp[p]['n']})",
                       ha="center", va="bottom", fontsize=8)
        ax[k].set_xticks(x); ax[k].set_xticklabels([labels[p] for p in order])
        ax[k].set_title(title); ax[k].set_ylabel(ylab); _style(ax[k])
        lo = min(vals); hi = max(vals)
        ax[k].set_ylim(lo - 0.35 * (hi - lo) - 0.5, hi + 0.5 * (hi - lo) + 0.6)
    fig.suptitle(f"Respuesta térmica de {_ct()} a la fase ENSO (años publicables)",
                 y=1.02, fontsize=12)
    fig.tight_layout()
    out = os.path.join(fig_dir, "fig_enso_composite.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out


def fig_urban(rows, areas, fig_dir, mk_u):
    yr = np.array([r["anio"] for r in rows])
    ar = np.array([areas[r["anio"]] for r in rows])
    fig, ax = plt.subplots(figsize=(7, 4.3))
    ax.bar(yr, ar, color=C_URB, alpha=0.85, width=0.6)
    ax.set_title("Expansión de superficie impermeable/construida (urbano_t)")
    ax.set_ylabel("Área urbana (ha)"); ax.set_xlabel("Año"); _style(ax)
    out = os.path.join(fig_dir, "fig_urban_expansion.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out


def fig_utfvi(rows, utfvi, fig_dir):
    yr = [r["anio"] for r in rows]
    frac = np.zeros((6, len(yr)))
    for j, y in enumerate(yr):
        f = utfvi.get(y, {})
        for c in range(1, 7):
            frac[c - 1, j] = 100 * f.get(c, 0)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    bottom = np.zeros(len(yr))
    for c in range(6):
        ax.bar(yr, frac[c], bottom=bottom, color=UTFVI_COLORS[c],
               label=UTFVI_LABELS[c], width=0.7, edgecolor="white", lw=0.3)
        bottom += frac[c]
    ax.set_title("Distribución de clases UTFVI (% del AOI) por año")
    ax.set_ylabel("% del área"); ax.set_xlabel("Año"); ax.set_ylim(0, 100)
    ax.legend(fontsize=7, ncol=6, frameon=False, loc="lower center",
              bbox_to_anchor=(0.5, -0.22)); _style(ax)
    out = os.path.join(fig_dir, "fig_utfvi_series.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out


def fig_dclass(dcls, fig_dir):
    if not dcls:
        return None
    dw_order = ["built", "bare", "crops", "grass", "shrub_and_scrub",
                "flooded_vegetation", "trees", "water"]
    dw_items = [(k, dcls[k]) for k in dw_order if k in dcls]
    mb_items = sorted(((k, v) for k, v in dcls.items()
                       if k in set(config.MB_NAMES.values())),
                      key=lambda kv: kv[1])
    mb_periodo = "1985–2025" if SERIE["homogeneo"] else "1985–2015"
    panels = [p for p in [
        ("Dynamic World (2016–2025)", dw_items),
        (f"MapBiomas Perú C4 ({mb_periodo})", mb_items),
    ] if p[1]]
    fig, axes = plt.subplots(1, len(panels), figsize=(7.5 * len(panels), 4.3))
    axes = np.atleast_1d(axes)
    for ax, (sub, items) in zip(axes, panels):
        labels = [k for k, _ in items]; vals = [v for _, v in items]
        cols = [C_A if v > 0 else C_REF for v in vals]
        ax.barh(labels, vals, color=cols, alpha=0.85)
        ax.axvline(0, color="k", lw=0.8)
        ax.set_title(f"SUHI medio por clase — {sub}\n(ΔLST vs mediana bosque, °C, años publicables)")
        ax.set_xlabel("ΔLST vs bosque (°C)"); _style(ax)
    fig.tight_layout()
    out = os.path.join(fig_dir, "fig_suhi_por_clase.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out


def _read_masked(path, band=1):
    with rasterio.open(path) as ds:
        a = ds.read(band).astype("float32")
        nd = ds.nodata
    a[a == nd] = np.nan
    a[~np.isfinite(a)] = np.nan
    return a


def fig_lst_multisensor(out_root, fig_dir):
    """LST de TODOS los sensores usados, lado a lado, para un mismo año.

    Landsat y MODIS/VIIRS diurnos comparten escala de color; los nocturnos usan la
    suya, porque de noche la LST es ~10 C mas baja y con la escala diurna se veria
    plana. Cada panel rotula su resolucion nativa, que es lo que explica la
    diferencia de detalle: el nucleo urbano que Landsat resuelve a 30 m se diluye
    en el pixel de 1 km.
    """
    # sensor -> (archivo, banda, fase, resolucion)
    CAPAS = [("Landsat", "LST_landsat_{y}.tif", 1, "dia", "30 m"),
             ("MODIS", "LST_modis_daynight_{y}.tif", 1, "dia", "1 km"),
             ("VIIRS", "LST_viirs_daynight_{y}.tif", 1, "dia", "1 km"),
             ("MODIS", "LST_modis_daynight_{y}.tif", 2, "noche", "1 km"),
             ("VIIRS", "LST_viirs_daynight_{y}.tif", 2, "noche", "1 km"),
             ("ECOSTRESS", "LST_ecostress_night_{y}.tif", 1, "noche", "70 m"),
             ("ASTER", "LST_aster_night_{y}.tif", 1, "noche", "90 m")]

    # año con mas sensores disponibles (se prefiere el mas reciente)
    mejor, n_mejor = None, 0
    for y in range(config.YEAR_END, 2011, -1):
        d = os.path.join(out_root, str(y))
        n = sum(1 for _, f, _, _, _ in CAPAS
                if os.path.isfile(os.path.join(d, f.format(y=y))))
        if n > n_mejor:
            mejor, n_mejor = y, n
    if not mejor or n_mejor < 2:
        return None

    paneles = []
    for nombre, patron, banda, fase, res in CAPAS:
        fp = os.path.join(out_root, str(mejor), patron.format(y=mejor))
        if not os.path.isfile(fp):
            continue
        try:
            a = _read_masked(fp, banda)
        except Exception:
            continue
        if not np.isfinite(a).any():
            continue
        paneles.append((f"{nombre} {res}", fase, a))
    if not paneles:
        return None

    # Cada panel con su PROPIA escala (percentiles 2-98) y el rango rotulado.
    # Compartir una escala entre sensores aplasta a los mas frios: MODIS mide ~4 C
    # por debajo de Landsat por sesgo instrumental (§10.6), asi que con escala comun
    # su panel sale plano y no se ve nada. Lo comparable aqui es el PATRON espacial
    # -si el sensor resuelve o no el nucleo urbano-, no el valor absoluto, que
    # difiere por sensor y hora de paso.
    n = len(paneles)
    ncol = min(4, n)
    nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(3.6 * ncol, 4.0 * nrow))
    axes = np.atleast_1d(axes).ravel()
    for k, (etq, fase, a) in enumerate(paneles):
        v = a[np.isfinite(a)]
        vmin, vmax = float(np.percentile(v, 2)), float(np.percentile(v, 98))
        im = axes[k].imshow(a, cmap="inferno", vmin=vmin, vmax=vmax)
        axes[k].set_title(f"{etq} · {fase.upper()}\n{vmin:.1f}–{vmax:.1f} °C",
                          fontsize=9.5)
        axes[k].axis("off")
        cb = fig.colorbar(im, ax=axes[k], fraction=0.046, pad=0.02)
        cb.ax.tick_params(labelsize=7)
    for k in range(n, len(axes)):
        axes[k].axis("off")
    fig.suptitle(f"LST observada por cada sensor — {mejor}\n"
                 f"(escala propia por panel: se compara el patrón espacial, "
                 f"no el valor absoluto)", y=1.02, fontsize=12)
    out = os.path.join(fig_dir, "fig_lst_multisensor.png")
    fig.savefig(out, dpi=105, bbox_inches="tight")
    plt.close(fig)
    return out


# Sensores con raster anual: etiqueta, patron de archivo, banda, fase, resolucion
SENSORES_ANUALES = [
    ("MODIS día", "LST_modis_daynight_{y}.tif", 1, "1 km"),
    ("MODIS noche", "LST_modis_daynight_{y}.tif", 2, "1 km"),
    ("VIIRS día", "LST_viirs_daynight_{y}.tif", 1, "1 km"),
    ("VIIRS noche", "LST_viirs_daynight_{y}.tif", 2, "1 km"),
    ("ECOSTRESS noche", "LST_ecostress_night_{y}.tif", 1, "70 m"),
    ("ASTER noche", "LST_aster_night_{y}.tif", 1, "90 m"),
]


def fig_maps_sensor(out_root, fig_dir, etiqueta, patron, banda, res):
    """Patron espacial ANUAL de un sensor concreto (una lamina por sensor).

    Escala comun a todos los años del MISMO sensor -para que los años sean
    comparables entre si- pero propia de ese sensor, porque cada uno tiene su
    sesgo absoluto y su hora de paso (§10.6).
    """
    años, capas = [], []
    for y in range(config.YEAR_START, config.YEAR_END + 1):
        fp = os.path.join(out_root, str(y), patron.format(y=y))
        if not os.path.isfile(fp):
            continue
        try:
            a = _read_masked(fp, banda)
        except Exception:
            continue
        if np.isfinite(a).any():
            años.append(y); capas.append(a)
    if len(años) < 2:
        return None

    v = np.concatenate([c[np.isfinite(c)].ravel() for c in capas])
    vmin, vmax = float(np.percentile(v, 2)), float(np.percentile(v, 98))
    n = len(años)
    ncol = 5 if n <= 15 else 7
    nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(2.9 * ncol, 3.0 * nrow))
    axes = np.atleast_1d(axes).ravel()
    im = None
    for k, (y, a) in enumerate(zip(años, capas)):
        im = axes[k].imshow(a, cmap="inferno", vmin=vmin, vmax=vmax)
        axes[k].set_title(str(y), fontsize=9)
        axes[k].axis("off")
    for k in range(n, len(axes)):
        axes[k].axis("off")
    fig.suptitle(f"{etiqueta} ({res}) — LST anual, {años[0]}–{años[-1]}",
                 y=1.005, fontsize=12)
    if im is not None:
        cb = fig.colorbar(im, ax=axes.tolist(), fraction=0.02, pad=0.01)
        cb.set_label("LST (°C)", fontsize=9)
    # nombre de archivo sin acentos ni espacios (portabilidad entre sistemas)
    slug = etiqueta.lower().replace(" ", "_")
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u")):
        slug = slug.replace(a, b)
    out = os.path.join(fig_dir, f"fig_maps_{slug}.png")
    fig.savefig(out, dpi=100, bbox_inches="tight")
    plt.close(fig)
    return out


def series_por_sensor(out_root):
    """Serie anual de SUHI de CADA sensor, para tabla y grafico comparativos.

    Devuelve {etiqueta: {año: suhi}}. Cada sensor aporta lo que puede medir:
    Landsat solo dia, MODIS y VIIRS ambas fases, ECOSTRESS y ASTER solo noche.
    """
    out = {}

    def _csv(fp, col_año, col_val, filtro=None):
        d = {}
        if not os.path.isfile(fp):
            return d
        with open(fp, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if filtro and not filtro(r):
                    continue
                try:
                    d[int(r[col_año])] = float(r[col_val])
                except (TypeError, ValueError, KeyError):
                    pass
        return d

    out["Landsat día 30 m"] = _csv(
        os.path.join(out_root, "resumen_anual.csv"), "anio", "SUHI_A_expansion_C",
        lambda r: (r.get("flag_calidad") or "") in ("publicable", "valido"))
    ms = os.path.join(out_root, "lst_fina", "modis_suhi_utfvi_series.csv")
    out["MODIS día 1 km"] = _csv(ms, "year", "suhi_day")
    out["MODIS noche 1 km"] = _csv(ms, "year", "suhi_night")
    vs = os.path.join(out_root, "lst_fina", "viirs_suhi_series.csv")
    out["VIIRS día 1 km"] = _csv(vs, "year", "suhi_day")
    out["VIIRS noche 1 km"] = _csv(vs, "year", "suhi_night")
    for s, etq in (("ecostress", "ECOSTRESS noche 70 m"),
                   ("aster", "ASTER noche 90 m")):
        out[etq] = _csv(
            os.path.join(out_root, "lst_fina", f"noche_anual_{s}.csv"),
            "anio", "SUHI_noche_C",
            lambda r: (r.get("flag_calidad") or "") != "descartado_cobertura")
    return {k: v for k, v in out.items() if v}


def fig_series_sensores(series, fig_dir):
    """SUHI anual de todos los sensores en un grafico, dia y noche separados."""
    if not series:
        return None
    dia = {k: v for k, v in series.items() if "día" in k}
    noche = {k: v for k, v in series.items() if "noche" in k}
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
    for ax, grupo, titulo in ((axes[0], dia, "DÍA"), (axes[1], noche, "NOCHE")):
        for etq, d in sorted(grupo.items()):
            ys = sorted(d)
            ax.plot(ys, [d[y] for y in ys], "o-", ms=3.5, lw=1.5, label=etq)
        ax.axhline(0, color="0.6", lw=0.8, ls=":")
        ax.set_title(f"SUHI {titulo} por sensor", fontsize=11)
        ax.set_xlabel("año"); ax.set_ylabel("SUHI (°C)")
        ax.grid(alpha=0.25)
        if grupo:
            ax.legend(fontsize=7.5, ncol=1)
    fig.tight_layout()
    out = os.path.join(fig_dir, "fig_series_sensores.png")
    fig.savefig(out, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return out


def tabla_series_sensores(series):
    """Tabla HTML: una fila por año, una columna por sensor."""
    if not series:
        return ""
    cols = list(series.keys())
    años = sorted({y for d in series.values() for y in d})
    filas = []
    for y in años:
        celdas = "".join(
            f"<td>{series[c][y]:+.2f}</td>" if y in series[c] else "<td>—</td>"
            for c in cols)
        filas.append(f"<tr><td>{y}</td>{celdas}</tr>")
    enc = "".join(f"<th>{c}</th>" for c in cols)
    return (f'<table class="t"><tr><th>Año</th>{enc}</tr>'
            f'{"".join(filas)}</table>')


def fig_maps(out_root, rows, fig_dir, kind):
    yrs = [r["anio"] for r in rows]
    n = len(yrs)
    ncol = 5 if n <= 15 else 7
    nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(3 * ncol, 3 * nrow))
    axes = np.atleast_1d(axes).ravel()
    if kind == "lst":
        fname = "LST_landsat_{y}.tif"; cmap = "inferno"; vmin, vmax = 24, 44
        norm = None; title = "LST anual (°C)"; band = 1
    else:
        fname = "SUHI_anomalia_{y}.tif"; cmap = "RdBu_r"
        norm = TwoSlopeNorm(vmin=-8, vcenter=0, vmax=12); vmin = vmax = None
        title = "Anomalía SUHI = LST − mediana(bosque) (°C)"; band = 1
    im = None
    for k, y in enumerate(yrs):
        p = os.path.join(out_root, str(y), fname.format(y=y))
        ax = axes[k]
        if os.path.exists(p):
            a = _read_masked(p, band)
            im = ax.imshow(a, cmap=cmap, vmin=vmin, vmax=vmax, norm=norm)
        ax.set_title(str(y), fontsize=10); ax.axis("off")
    for k in range(n, len(axes)):
        axes[k].axis("off")
    fig.suptitle(title, y=1.005, fontsize=13)
    if im is not None:
        cbar = fig.colorbar(im, ax=axes.tolist(), fraction=0.02, pad=0.01)
    out = os.path.join(fig_dir, f"fig_maps_{kind}.png")
    fig.savefig(out, dpi=105, bbox_inches="tight"); plt.close(fig)
    return out


def fig_urban_growth(out_root, rows, fig_dir):
    y0, y1 = rows[0]["anio"], rows[-1]["anio"]
    rgb_p = os.path.join(out_root, str(y1), f"RGB_landsat_{y1}.tif")
    with rasterio.open(rgb_p) as ds:
        rgb = np.transpose(ds.read([1, 2, 3]).astype("float32"), (1, 2, 0))
        H, W = ds.shape
    rgb = np.clip(rgb / 0.3, 0, 1)
    from rasterio.enums import Resampling

    def mask(y):
        ms = SERIE["mask_suffix"]
        p = os.path.join(out_root, str(y), f"mask_urbano_t{ms}_{y}.tif")
        if not os.path.exists(p):
            p = os.path.join(out_root, str(y), f"mask_urbano_t_{y}.tif")
        with rasterio.open(p) as ds:
            return ds.read(1, out_shape=(H, W), resampling=Resampling.nearest) == 1
    m0, m1 = mask(y0), mask(y1)
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.imshow(rgb)
    ov = np.zeros((H, W, 4))
    ov[m1 & ~m0] = [0.9, 0.1, 0.1, 0.75]   # nuevo urbano
    ov[m0] = [1, 0.8, 0.1, 0.75]           # urbano ya en y0
    ax.imshow(ov)
    ax.set_title(f"Crecimiento urbano {y0}→{y1}\n(amarillo: existente en {y0}; rojo: nuevo a {y1})")
    ax.axis("off")
    out = os.path.join(fig_dir, "fig_crecimiento_urbano.png")
    fig.savefig(out, dpi=110, bbox_inches="tight"); plt.close(fig)
    return out


# ---------------------------------------------------------------------------
# Reporte
# ---------------------------------------------------------------------------
def _b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def _enso_paragraph(enso):
    """Frase interpretativa del contraste termico por fase ENSO."""
    if not enso or "el_nino" not in enso or "la_nina" not in enso:
        return ""
    en, ln = enso["el_nino"], enso["la_nina"]
    neu = enso.get("neutral")
    base = neu["ref"] if neu else ln["ref"]
    d_en = en["ref"] - base
    d_su = en["suhi_a"] - (neu["suhi_a"] if neu else ln["suhi_a"])
    neu_txt = (f", neutral <b>{neu['ref']:.1f} °C</b> (n={neu['n']})" if neu else "")
    return (
        f"<p><b>Modulación por El Niño–Oscilación del Sur (ENSO).</b> "
        f"La LST del bosque de referencia es más alta en años de El Niño "
        f"(<b>{en['ref']:.1f} °C</b>, n={en['n']}){neu_txt} y en La Niña "
        f"({ln['ref']:.1f} °C, n={ln['n']}). El Niño supera al estado neutral en "
        f"<b>{d_en:+.1f} °C</b>, consistente con las sequías y el cielo despejado "
        f"que induce en la Amazonía. En cambio la intensidad SUHI (diferencia "
        f"urbano−bosque) apenas cambia entre fases ({d_su:+.1f} °C El Niño vs "
        f"neutral): es <b>robusta al forzamiento ENSO</b> porque el "
        f"calentamiento/enfriamiento regional afecta a ciudad y bosque por igual y "
        f"la SUHI los cancela. <i>Advertencia:</i> el contraste entre fases está "
        f"parcialmente confundido con la tendencia de fondo (varios eventos La Niña "
        f"caen en la década reciente, más cálida), por lo que estas medias no "
        f"detienen el efecto del calentamiento a largo plazo. Las bandas rojas "
        f"(El Niño) y azules (La Niña) de la Figura 1, con los marcadores de "
        f"sequías (▼), inundaciones (▲) y la erupción del Pinatubo (★, jun 1991), "
        f"permiten leer los picos interanuales como respuesta a forzamientos "
        f"climáticos y no a cambios urbanos.</p>")


def build_html(out_root, ciudad, rows, areas, mk_a, mk_c, mk_ref, mk_u,
               figs, dcls, panel=None, mk_ap=None, excluded=None, enso=None):
    yr = [r["anio"] for r in rows]
    # estadisticas descriptivas solo sobre anios publicables (>=90 % cobertura)
    a = [r["suhi_a"] for r in rows if r["flag"] == "publicable"]
    c_pub = [r["suhi_c"] for r in rows if r["flag"] == "publicable"]
    periodo = f"{yr[0]}–{yr[-1]}"
    # metadatos del AOI / fuente urbana para el anexo metodologico
    crs = config.CRS_OUT
    aoi_km = "40×40"
    try:
        aoi_p = os.path.join(config.INTERIM_DIR, ciudad, "aoi_fijo.gpkg")
        import rasterio as _rio  # noqa
        rp = os.path.join(out_root, str(yr[-1]), f"RGB_landsat_{yr[-1]}.tif")
        with _rio.open(rp) as _ds:
            _b = _ds.bounds
            aoi_km = f"{(_b.right-_b.left)/1000:.0f}×{(_b.top-_b.bottom)/1000:.0f}"
    except Exception:
        pass
    if SERIE["suffix"] == "_mapbiomas":
        fuente_urb = "MapBiomas Perú C4 (clase 24, infraestructura urbana) en todos los años"
    elif SERIE["suffix"] == "_dw":
        fuente_urb = "Dynamic World (BUILT&gt;0.3, 10 m)"
    else:
        fuente_urb = ("MapBiomas Perú C4 (clase 24) para 1985–2015 y Dynamic World "
                      "(BUILT&gt;0.3) desde 2016")
    ga = areas[yr[-1]] - areas[yr[0]]
    ga_pct = 100 * ga / areas[yr[0]] if areas[yr[0]] else float("nan")
    def img(tag, cap):
        if not tag or not os.path.exists(tag):
            return ""
        return (f'<figure><img src="data:image/png;base64,{_b64(tag)}"/>'
                f'<figcaption>{cap}</figcaption></figure>')
    rows_html = "".join(
        f"<tr><td>{r['anio']}</td><td>{r['escenas']}</td>"
        f"<td>{r['suhi_a']:.2f}</td><td>{r['suhi_c']:.2f}</td>"
        f"<td>{r['ref']:.2f}</td><td>{areas[r['anio']]:.0f}</td>"
        f"<td>{r['flag']}</td>"
        f"<td>{'DW' if r['fuente'] == 'dynamic_world' else 'MapBiomas'}</td></tr>"
        for r in rows)
    excl_txt = ("Ninguno." if not excluded else "; ".join(
        f"{y} ({f.replace('_', ' ')})" for y, f in excluded) + ".")
    # Drivers de cobertura: cada reporte muestra SU serie diurna (§9.1, no se
    # mezclan) y la nocturna MODIS, que es comun a los dos.
    _dia = ("dia_dw", "SUHI día (Dynamic World)") if SERIE["suffix"] == "_dw" \
        else ("dia_mapbiomas", "SUHI día (MapBiomas)")
    _, _corr_cob = load_drivers_cobertura(out_root)
    drivers_tab = tabla_drivers_cobertura(
        _corr_cob, [_dia, ("noche_modis", "SUHI noche (MODIS)")])
    comp_temporal_tab = tabla_composicion_temporal(out_root, ciudad)
    horas_sensores_tab = tabla_horas_sensores(out_root)
    adquisiciones_tab = tabla_adquisiciones_sensores(out_root)
    modis_viirs_tab = tabla_modis_viirs_anual(out_root)
    explicacion_tab = tabla_explicacion(load_explicacion(out_root))
    _efm = load_efecto_mes(out_root)
    efecto_mes_tab = tabla_efecto_mes(_efm)
    efecto_mes_txt = _efm.get("resumen", "")
    geometria_bloque = bloque_geometria(out_root, ciudad)
    decadal_bloque = bloque_decadal(out_root, ciudad)
    panel_bloque = bloque_panel(rows, panel, mk_a, mk_ap, ciudad)
    meses_agrupada_tab = tabla_meses_agrupada(out_root)
    cev_tab = tabla_cev(out_root)
    sostenibilidad_tab = tabla_sostenibilidad(out_root)
    rsei_tab = tabla_rsei(out_root)
    _clave_desc = "dw" if SERIE["suffix"] == "_dw" else "mapbiomas"
    descomp_tab = tabla_descomposicion(load_descomposicion(out_root, _clave_desc))
    _fil_idx, _corr_idx = load_indices_suhi(out_root)
    indices_tab = tabla_indices_suhi(
        _fil_idx, _corr_idx, [_dia, ("noche_modis", "SUHI noche (MODIS)")])
    panel_li = ""
    if mk_ap and mk_ap.get("p") is not None:
        panel_li = (f"<li><b>Tendencia SUHI A panel</b> (píxeles urbanos fijos, "
                    f"robusta al cambio de máscara): {trend_label(mk_ap, '°C/año')}.</li>")
    if SERIE["suffix"] == "_mapbiomas":
        fuente_sub = "máscara urbana: MapBiomas Perú C4 (clase 24) homogénea 1985–2025"
        titulo = "Isla de Calor Urbana Superficial (SUHI) — serie MapBiomas Perú C4"
    elif SERIE["suffix"] == "_dw":
        fuente_sub = ("máscara urbana: Dynamic World (BUILT>0.3, 10 m), "
                      "ventana nativa 2016–2025")
        titulo = "Isla de Calor Urbana Superficial (SUHI) — serie Dynamic World"
    else:
        fuente_sub = ("máscara urbana anual: MapBiomas Perú C4 (1985–2015) / "
                      "Dynamic World (2016+)")
        titulo = "Isla de Calor Urbana Superficial (SUHI)"
    # --- Fase NOCTURNA vía MODIS (la serie Landsat es solo diurna) ---
    ms = load_modis_series(out_root)
    modis_sec = ""
    md_day = md_night = None
    if ms:
        mk_md, mk_mn = modis_trends(ms)
        confr = [r for r in ms if r["nobs"] >= 100]
        md_day = np.mean([r["sd"] for r in confr]) if confr else float("nan")
        md_night = np.mean([r["sn"] for r in confr]) if confr else float("nan")
        ratio = (md_day / md_night) if md_night else float("nan")
        my0, my1 = ms[0]["anio"], ms[-1]["anio"]
        modis_sec = f"""
<h2>2c. Ciclo día/noche — MODIS 1 km ({my0}–{my1})</h2>
{img(figs.get('modis'), f"Figura 4b. SUHI MODIS diurno y nocturno anual ({my0}–{my1}). El pase Landsat solo cubre el día (~10:30); MODIS añade la fase NOCTURNA (~22:30–01:30). Marcadores huecos = años de muestreo escaso (2000–2002, Terra-solo, baja confianza).")}
<p>La serie MODIS 1 km cubre las <b>dos fases</b> que Landsat no puede: el SUHI
<b>diurno</b> promedia <b>{md_day:.1f} °C</b> ({trend_label(mk_md, '°C/año')}) y el
<b>nocturno</b> <b>{md_night:.2f} °C</b> ({trend_label(mk_mn, '°C/año')}). La isla de
calor nocturna es ~{ratio:.0f}× más débil que la diurna pero <b>positiva y
persistente</b>: de noche el núcleo urbano sigue liberando el calor almacenado
mientras el bosque se enfría rápido. MODIS 1 km <b>subestima</b> la magnitud absoluta
por dilución del núcleo urbano en el píxel grueso.</p>"""

        # --- fase nocturna FINA: ECOSTRESS 70 m y ASTER 90 m, por año ---
        finos = []
        for sensor, etq, res in [("ecostress", "ECOSTRESS", "70 m"),
                                 ("aster", "ASTER", "90 m")]:
            rs = load_noche_fina(out_root, sensor)
            if not rs:
                continue
            pub = [r for r in rs if r["flag"] == "publicable"]
            base = pub or rs
            med = float(np.median([r["suhi"] for r in base]))
            finos.append(
                f"<tr><td><b>{etq}</b> ({res})</td>"
                f"<td>{rs[0]['anio']}–{rs[-1]['anio']}</td>"
                f"<td>{len(rs)} ({len(pub)} publicables)</td>"
                f"<td>{sum(r['n'] for r in rs)}</td>"
                f"<td><b>{med:+.2f} °C</b></td></tr>")
        if finos:
            modis_sec += f"""
{img(figs.get('multi'), "Figura 4c. Temperatura superficial observada por cada sensor en un mismo año, a su resolución nativa. Las escalas de día y de noche son independientes: de noche la LST es ~10 °C más baja y con la escala diurna el mapa se vería plano. La diferencia de detalle entre paneles es exactamente lo que justifica el enfoque multisensor — el núcleo urbano que Landsat resuelve a 30 m se diluye en el píxel de 1 km, y de noche solo ECOSTRESS (70 m) y ASTER (90 m) lo resuelven.") if figs.get('multi') else ''}

<h3>Fase nocturna fina — ECOSTRESS y ASTER, por año</h3>
<table class="t">
<tr><th>Sensor</th><th>Periodo</th><th>Años con dato</th><th>Noches</th>
<th>SUHI nocturno (mediana)</th></tr>
{''.join(finos)}
</table>
<p>Los sensores térmicos <b>finos de noche</b> resuelven el núcleo urbano que el
píxel de 1 km diluye. Sus compuestos anuales están en la carpeta de cada año
(<code>LST_ecostress_night_&lt;año&gt;.tif</code>,
<code>LST_aster_night_&lt;año&gt;.tif</code>), junto a los productos Landsat y MODIS.
Con pocas noches por año el SUHI anual es <b>ruidoso</b> —la señal nocturna ronda
0,5 °C y la dispersión entre noches es comparable—, así que solo se resumen los
años que superan el control de cobertura; los demás quedan registrados pero no se
interpretan. Para una cifra estable de la fase nocturna se usa el producto
<b>climatológico</b> multianual, no un año suelto.</p>
<p><b>Nota de comparabilidad:</b> ASTER pasa a hora fija (~22:30) y ECOSTRESS en
órbita precesante (22–05 h). El compuesto se restringe a la ventana de noche
profunda para no mezclar fases de enfriamiento, pero una diferencia residual entre
ambos sensores es esperable por la hora de observación, no solo por la
resolución.</p>"""

    html = f"""<h1>{titulo} — {ciudad.title()}</h1>
<p class="sub">Interpretación histórica {periodo} · Variante Google Earth Engine ·
SUHI diurna, compuesto anual (v4.6) · referencia: bosque amazónico estable ·
{fuente_sub}</p>

<h2>1. Síntesis</h2>
<ul>
<li><b>SUHI diurna media (método A):</b> {np.mean(a):.1f} °C
(rango {min(a):.1f}–{max(a):.1f} °C). La ciudad es sistemáticamente más
caliente que el bosque circundante en todos los años.</li>
<li><b>Tendencia SUHI A:</b> {trend_label(mk_a, "°C/año")}.</li>
{panel_li}
<li><b>Tendencia SUHI C (P95):</b> {trend_label(mk_c, "°C/año")}.</li>
<li><b>Referencia de bosque:</b> {trend_label(mk_ref, "°C/año")}.</li>
<li><b>Expansión urbana:</b> {areas[yr[0]]:.0f} ha ({yr[0]}) →
{areas[yr[-1]]:.0f} ha ({yr[-1]}), {ga:+.0f} ha ({ga_pct:+.1f} %);
tendencia {trend_label(mk_u, "ha/año")}.</li>
</ul>

<h2>2. Serie anual</h2>
<p>Años excluidos por control de calidad (C5): {excl_txt}</p>
<table><thead><tr><th>Año</th><th>Escenas</th><th>SUHI A (°C)</th>
<th>SUHI C (°C)</th><th>Ref. bosque (°C)</th><th>Urbano (ha)</th>
<th>Calidad</th><th>Máscara</th></tr></thead>
<tbody>{rows_html}</tbody></table>
{comp_temporal_tab}
{horas_sensores_tab}
{adquisiciones_tab}
{modis_viirs_tab}
{img(figs.get('suhi'), "Figura 1. Tres paneles alineados en el mismo eje de años. Arriba, intensidad SUHI anual (métodos A y C, y panel de píxeles fijos). En medio, la LST de referencia de bosque, en panel propio y con su propia escala. Abajo, el efecto de las fechas de captura. Se leen bajando la vista sobre un mismo año: si el SUHI flojea, si el bosque de referencia está anormalmente cálido y si ese año está desplazado por sus fechas. Eventos climáticos superpuestos: bandas El Niño (rojo) / La Niña (azul) por índice ONI de NOAA, sequías amazónicas (▼), inundaciones récord (▲) y la erupción del Pinatubo (★). La franja inferior estima cuánto desplaza a cada año la composición mensual de sus escenas: en rojo, las fechas de captura empujan el valor al alza; en azul, a la baja. Es una estimación para leer la serie con criterio, no una corrección aplicada (§12.5).")}
{img(figs.get('enso'), f"Figura 2. Composición de la respuesta térmica de {ciudad.replace('_',' ').title()} por fase ENSO (años publicables): SUHI A y LST de bosque medias en El Niño, Neutral y La Niña.")}
{img(figs.get('compare'), "Figura 2b. Los dos análisis paralelos (§9.1): SUHI A de la serie homogénea MapBiomas (clase 24, 30 m, 1985–2025) frente a la de Dynamic World (BUILT&gt;0.3, 10 m), que solo existe desde 2016. La diferencia en la ventana común mide cuánto separan las dos definiciones de «urbano»: es un artefacto de definición, no una señal física, y por eso las dos series se reportan por separado en vez de unirse.") if SERIE["suffix"] == "_mapbiomas" else ""}
{img(figs.get('urban'), "Figura 3. Expansión de la superficie impermeable/construida.")}
{img(figs.get('growth'), "Figura 4. Crecimiento urbano en el periodo sobre RGB Landsat.")}
{modis_sec}
<h2>3. Estructura térmica</h2>
{img(figs.get('utfvi'), "Figura 5. Distribución anual de clases UTFVI (varianza del campo térmico urbano).")}
{img(figs.get('dclass'), "Figura 6. Contraste térmico medio por clase de cobertura (método D).")}

<h2>4. Patrones espaciales</h2>
{img(figs.get('lst'), "Figura 7. LST anual (°C) por año, Landsat 30 m (fase día, paso ~10:30). Escala común 24–44 °C para que los años sean comparables entre sí; los huecos blancos son píxeles que ninguna escena del año pudo cubrir tras el enmascarado de nubes.")}
{img(figs.get('anom'), "Figura 8. Anomalía SUHI por año (LST − mediana del bosque).")}

<h3>4b. Patrón espacial anual de cada sensor</h3>
<p>La figura 7 es solo Landsat, que mide únicamente de día. Cada sensor aporta una
combinación distinta de resolución, hora de paso y periodo disponible, así que su
patrón espacial anual se muestra por separado. Dentro de cada lámina la escala es
común a todos sus años —para comparar años entre sí— pero <b>propia de ese
sensor</b>: los valores absolutos no son comparables entre sensores por su sesgo
instrumental y su hora de observación (§10.6).</p>
{"".join(img(v, f"Patrón espacial anual — {k}.") for k, v in (figs.get('sensores') or {}).items() if v)}

<h3>4c. Serie anual de SUHI por sensor</h3>
{img(figs.get('series_sens'), "Figura 8b. SUHI anual medido por cada sensor, separando día y noche. Landsat solo cubre el día; ECOSTRESS y ASTER solo la noche; MODIS y VIIRS ambas fases. Las diferencias de nivel entre sensores responden a resolución y hora de paso, no a discrepancias del fenómeno.") if figs.get('series_sens') else ''}
{figs.get('tabla_sens') or ''}
<p>La tabla recoge el SUHI anual de cada sensor sobre los años que superaron su
propio control de calidad; un guion indica que ese sensor no midió ese año, sea
porque su periodo no lo cubre o porque el año no pasó el control.</p>

<h2>5. Interpretación</h2>
<p>{ciudad.replace('_',' ').title()} presenta una isla de calor superficial diurna persistente frente al
bosque amazónico estable, con una intensidad media (método A) de
{np.mean(a):.1f} °C. El método C (percentil 95, superficies más calientes)
alcanza {np.mean(c_pub):.1f} °C en promedio, reflejando
techos y explanadas impermeables muy por encima del dosel.</p>
{('<p><b>¿MapBiomas es comparable con Dynamic World?</b> Solo parcialmente. Son '
  'productos distintos (MapBiomas: Landsat 30 m, Random Forest, anual; Dynamic '
  'World: Sentinel-2 10 m, red neuronal por escena) con definiciones de "urbano" '
  'diferentes. Esta serie usa MapBiomas Perú C4 (clase 24) en TODOS los años '
  '(1985–2025), por lo que la tendencia de expansión es homogénea y sin el salto '
  'de fuente que tendría unirlas. En la ventana común 2016–2025 la máscara Dynamic World '
  'da un SUHI A sistemáticamente más alto (ver Figura 2b): parte del "aumento" '
  'moderno que se obtendría al unirlas sería artefacto de definición. La tendencia de '
  'expansión homogénea aquí (más conservadora) y la del panel de píxeles fijos '
  '(idéntica en ambas series) son las cifras defendibles para el cambio a largo '
  'plazo.</p>') if SERIE["suffix"] == "_mapbiomas" else ""}
{('<p><b>Alcance de esta serie.</b> Dynamic World (Sentinel-2, 10 m) solo existe '
  'desde 2015-06-27, por lo que este análisis cubre su ventana nativa 2016–2025 '
  '(10 años). Aporta mayor detalle espacial de la mancha urbana que MapBiomas '
  '(30 m), pero no permite el análisis multidecadal; para tendencias de largo '
  'plazo use la serie MapBiomas Perú C4 (1985–2025). La máscara urbana usa el '
  'umbral BUILT&gt;0.3 sobre el compuesto anual de probabilidades.</p>')
 if SERIE["suffix"] == "_dw" else ""}
{_enso_paragraph(enso)}
<p>La superficie impermeable/construida creció {ga_pct:+.1f} % en el periodo,
coherente con la expansión de la mancha urbana. La LST de referencia del bosque
{'muestra' if (mk_ref['p'] and mk_ref['p']<0.05) else 'no muestra'} una tendencia
estadísticamente significativa, lo que indica que los cambios de SUHI responden
principalmente a la transformación de la superficie urbana y a la variabilidad
interanual (nubosidad, régimen de lluvias) más que a un calentamiento del fondo
natural.</p>
<p class="cav"><b>Advertencias.</b> (i) La SUHI FINA (Landsat) es DIURNA (sobrepaso
~10:30 local); la fase NOCTURNA se añade con MODIS 1 km (§2c, ~22:30–01:30): resulta
positiva y ~5× más débil que la diurna. Las magnitudes MODIS son gruesas (1 km, que
subestima el SUHI); el detalle fino día/noche está en el subproyecto LST fina.
(ii) El compuesto es anual (mezcla estación seca y lluviosa,
enmienda v4.6). (iii) El número de escenas útiles varía por año (nubosidad), lo
que introduce ruido interanual; las pruebas de tendencia usan Mann-Kendall y
pendiente de Sen, robustas a valores atípicos, y se calculan SOLO sobre años
publicables (cobertura ≥ 90 %); los años "valido" (60–90 %, marcador hueco en
las figuras) se muestran pero no entran a la estadística. (iv) La referencia de
bosque se ancló a compuestos Dynamic World de estación seca (jun–sep, llanura de
Loreto); al ser bosque ESTABLE 2016–2025 es válida hacia atrás (la deforestación
amazónica es esencialmente unidireccional). (v) La máscara urbana anual cambia
de fuente en 2016 (MapBiomas Perú C4 → Dynamic World, línea discontinua en las
figuras): las definiciones de "urbano" difieren, por lo que el salto 2015→2016
de los métodos de EXPANSIÓN no debe leerse como señal física; la serie
"A panel" (píxeles fijos) es la comparable a lo largo de toda la serie.</p>

<h2>Drivers de cobertura: qué cambios del territorio acompañan al SUHI</h2>
<p>La SUHI no ocurre sobre un territorio quieto. Esta sección mide, con la serie
anual de MapBiomas C4 (§9.2), <b>cuánto bosque se pierde, a qué se convierte y qué
reparto de coberturas queda</b> dentro del AOI, y contrasta cada variable con la
SUHI. Las dos variables de <b>conversión</b> son transiciones píxel a píxel, no
diferencias de totales: distinguen que la ciudad crezca sobre bosque de que crezca
sobre pasto ya deforestado, algo que una resta de áreas no puede separar.</p>
{img(figs.get('drivers_cob'), "Figura 9. Cobertura del suelo y conversión anual dentro del AOI (MapBiomas C4). Arriba, superficie por gran tipo de cobertura; abajo, pérdida de bosque y fracción de esa pérdida que va directamente a superficie urbana.")}
{drivers_tab}
<p class="cav"><b>Cómo leer esta tabla.</b> Es <b>asociación, no causalidad</b>
(§12.1): una correlación alta no demuestra que la variable cause el cambio de
SUHI. En <b>negrita</b> las asociaciones que además de ser significativas
(p&lt;0.05) tienen el <b>signo que predice la física</b> —más bosque enfría, más
impermeable y más suelo desnudo calientan—; exigir el signo evita dar por buena una
correlación que apunte al revés. El <b>n</b> importa tanto como ρ: la ventana
Dynamic World (2016–2025) y la nocturna MODIS (2000–2025) tienen pocos años, así
que ahí un ρ alto no es evidencia fuerte. Ojo además con la <b>colinealidad</b>:
pérdida de bosque, expansión impermeable y tiempo avanzan juntos, de modo que sus
correlaciones no son efectos independientes.</p>

<h2>Índices derivados: causa, estado y explicación</h2>
<p>Las variables de la sección anterior están en hectáreas, y una hectárea no es
comparable entre ciudades de distinto tamaño ni dice por sí sola qué proceso hay
detrás. Estos <b>índices</b> normalizan esas magnitudes y cada uno responde a una
pregunta concreta: <b>causa</b> (qué proceso transforma el territorio),
<b>estado</b> (cómo está hoy) y <b>explicación</b> (cuánto exceso térmico predice
la propia mezcla de coberturas).</p>
{indices_tab}
{img(figs.get('indices'), "Figura 10. Índices derivados: superficie urbana impermeable, razón verde/construido e índice térmico de la cobertura.")}
<p class="cav"><b>Dos lecturas que conviene no confundir.</b> El <b>ITC</b> no es
el SUHI: el SUHI compara el dominio impermeable contra el bosque, mientras que el
ITC pondera por área el exceso térmico de <i>todas</i> las coberturas del AOI
frente a un AOI enteramente boscoso. El SUHI dice cuánto calienta la ciudad; el
ITC, cuánto calienta el territorio. Y la <b>PCU</b> separa dos historias que una
simple pérdida de bosque confunde: una ciudad que se expande <i>sobre</i> su
bosque y otra que lo hace sobre pasto deforestado décadas atrás — misma cifra de
deforestación, políticas públicas distintas. Como en la sección anterior, todo es
<b>asociación y no causalidad</b> (§12.1), la negrita marca las asociaciones
significativas con el signo físicamente esperado, y el <i>n</i> pesa tanto como ρ.</p>

{panel_bloque}

<h2>Por qué sube o baja el SUHI: sus dos términos</h2>
<p>El SUHI es una <b>resta</b>: LST de la superficie impermeable menos LST del
bosque de referencia. Puede subir porque la ciudad se caliente <i>o</i> porque el
bosque se enfríe, y son diagnósticos opuestos. Esta sección separa los dos
términos, atribuye la tendencia del SUHI a cada uno y busca sus drivers por
separado.</p>
{img(figs.get('descomp'), "Figura 11. Los dos términos del SUHI. Arriba, LST del impermeable y del bosque de referencia; la banda entre ambas curvas es el SUHI. Abajo, el SUHI resultante.")}
{descomp_tab}
<p class="cav"><b>Una asimetría que conviene tener presente.</b> El forzamiento
atmosférico —aire cálido y seco, radiación, nubosidad— actúa sobre <b>los dos
términos a la vez</b> y por tanto se cancela en buena parte al restar. Eso hace
que una correlación fuerte con el <b>SUHI neto</b> sea mucho más exigente, y más
informativa, que la misma correlación contra cualquiera de los términos por
separado: contra un término aislado casi cualquier variable meteorológica
correlaciona. Los signos esperados de esta tabla son sobre una <b>LST</b>, no
sobre el SUHI. El <b>agua precipitable</b> se reporta sin signo esperado a
propósito: sube la LST real pero sesga a la baja la recuperada por la corrección
atmosférica, así que es una variable de control de medida y no un driver físico
(§12.4).</p>

<h2>¿Qué mes de captura calienta esta ciudad y qué mes la enfría?</h2>
<p>El compuesto de un año no se toma en las mismas fechas que el del anterior, y
esa es la causa candidata más concreta de que un año salga por encima o por debajo
del anterior. Esta sección la mide de dos formas complementarias: primero el
efecto de <b>cada mes por separado</b>, y después el de <b>todas las causas
candidatas juntas</b>, para ver cuánto llega a explicar el conjunto.</p>

{meses_agrupada_tab}

<h3>Mes a mes, y solo con los años de esta ciudad</h3>
<p>Se mide cuánto se desplaza cada término cuando sube el peso de un mes en el
muestreo, comparando la <b>variación respecto al año anterior</b> —misma ciudad,
años consecutivos—, con lo que se cancelan la tendencia y el nivel de la ciudad.
Con doce meses puestos a prueba y unas decenas de pares, la mitad de los
«hallazgos» a p&lt;0,05 serían azar: se aplica un control de falsos positivos y
solo lo que lo supera se marca en negrita.</p>
{efecto_mes_tab}
<p class="cav">{efecto_mes_txt}</p>
{geometria_bloque}

<h3>Y cuando se juntan todas las causas candidatas</h3>
<p>El mismo par de años consecutivos, ahora con las tres familias que el protocolo
puede medir —fechas de captura, meteorología del día del paso (§11.2–11.4) y
cambio de la superficie (§12.2–12.3)— en <b>un solo modelo</b>, para repartir la
variación observada entre ellas. Ajustar una familia a la vez y restar no sería
una descomposición: cada modelo se llevaría también la parte que comparte con las
otras.</p>
{img(figs.get('explic'), "Figura 12. Descomposición del cambio interanual del SUHI. Las barras apilan la contribución estimada de cada familia; la línea negra es el cambio realmente observado. La distancia entre ambas es lo que ninguna familia explica.")}
{explicacion_tab}
<p class="cav"><b>Lo que este análisis dice de verdad, y conviene no exagerarlo.</b>
El modelo conjunto explica solo el <b>13 %</b> de la variación interanual del SUHI,
y en la mayoría de los años el término dominante es <b>«no explicado»</b>. De lo
que sí se explica, las fechas de captura son con diferencia la familia que más
años domina —muy por delante de la meteorología y de la superficie—, que es la
razón de que esta sección empiece por ellas. Aun así la consecuencia operativa es
clara: <b>el cambio de un año concreto no es interpretable</b> con lo que hoy se
mide; lo interpretable son las tendencias multianuales, que promedian ese ruido.
Cuando en un año domina «fechas de captura», la lectura correcta es «hay motivo
para desconfiar de ese punto», no «la causa está identificada».</p>
<p class="cav">Todo esto es <b>atribución estadística, no causal</b>: que un mes
coincida con años más calientes no prueba que la fecha sea la causa —el mes
arrastra consigo radiación, humedad y estado de la vegetación—, y por eso mismo
las tres familias se solapan y sus contribuciones <b>no deben sumarse</b> como
efectos separados. Nada de esto se resta de la serie publicada: sirve para juzgar
qué años merecen desconfianza, no para corregirlos. Que el muestreo mueva un año
concreto y que la pendiente de cuatro décadas esté limpia son compatibles: §7.7
comprobó que la composición del muestreo <b>no deriva</b> a lo largo de la serie
(§12.5, §12.6).</p>

{decadal_bloque}

<h2>Productos derivados: enfriamiento del verde, sostenibilidad y calidad ecológica</h2>
<p>Los índices de §12.3 se derivan solo de cobertura y temperatura. Estos tres
responden preguntas distintas —de gestión, de planificación urbana y de calidad
ambiental— y cierran los productos derivados que la metodología define en §6.5.</p>

<h3>¿Cuánto enfría el verde que queda dentro de la ciudad, y hasta dónde llega?</h3>
<p>Se compara la LST del suelo impermeable con la del verde <b>intraurbano</b>, y se
mide hasta qué distancia de cada parche verde se sigue notando su efecto. <b>No es
el SUHI</b>: el SUHI contrasta la ciudad con el bosque de referencia exterior,
mientras que esto contrasta el impermeable con el verde que sobrevive dentro, cuyo
enfriamiento está amortiguado por el entorno construido; por eso sale
sistemáticamente menor, y esa diferencia es información.</p>
{cev_tab}
<p class="cav">Es <b>asociación espacial, no un experimento</b>: un parche grande
suele estar donde ya había condiciones distintas —agua, topografía, menor
densidad— y parte del contraste puede venir de ahí y no del verde. La columna
«sin punto de giro» cuenta los parches cuyo alcance no llega a estabilizarse
dentro de los 900 m evaluados: su distancia está censurada y no se rellena con la
cota (§6.5.2).</p>

<h2>Suelo consumido frente a población, y verde por habitante</h2>
{sostenibilidad_tab}

<h2>Calidad ecológica sintética (RSEI)</h2>
<p>Resume en un número el verdor, la humedad, el calor y la sequedad del
territorio, con pesos que salen de los propios datos por análisis de componentes
principales.</p>
{rsei_tab}
<p class="cav">Es una <b>síntesis, no una explicación</b>: sus cuatro componentes
ya se analizan por separado en este reporte y mandan ellas cuando discrepen. Para
que el índice signifique lo que dice hicieron falta dos cosas que no son opcionales:
la capa de humedad tiene que ser la de la transformación <i>tasseled cap</i> —el
NDWI resultó ser el espejo del NDVI, correlación −0.997— y hay que <b>excluir las
láminas de agua</b> antes del análisis de componentes, porque en un AOI amazónico
el agua domina la primera componente y la convierte en un eje agua-tierra. Con
ambas correcciones las cuatro cargas salen con el signo que exige la física, y el
reporte lo verifica en cada ciudad (§6.5.4).</p>
<p class="cav"><b>Y una limitación que conviene tener presente al leer la
columna.</b> El RSEI mide un <b>nivel</b>, no una diferencia, así que el cambio de
sensor de 2013 no se cancela como sí se cancela en el SUHI. Medido sobre las 15
ciudades, ese escalón vale <b>+0.116</b> de mediana frente a los +0.015 que
predice la tendencia de fondo, y es positivo en <b>todas</b>. Dentro de cada era
de sensor las tendencias son planas: la aparente mejora de la calidad ecológica
era instrumental. Cerrar el corte exigiría calibración cruzada sobre años con
Landsat 7 y 8 simultáneos, que no está hecha (§6.5.4).</p>

<h2>Anexo A. Área de estudio (AOI) y máscaras</h2>
{img(figs.get('aoi'), f"Figura A1. AOI fijo de {ciudad.replace('_',' ').title()} sobre RGB Landsat.")}
{img(figs.get('mascaras'), "Figura A2. Máscaras fijas del periodo: urbano_max (rojo) y bosque_ref_fijo (verde) sobre el RGB Landsat.")}
<p><b>¿Por qué este AOI?</b> El AOI_fijo es un rectángulo de ~{aoi_km} km en
{crs} que envuelve la máxima extensión urbana esperada del periodo (≈urbano_max)
más un buffer de entorno natural (≥10 km en la metodología), suficiente para
delimitar simultáneamente la ciudad y una referencia de bosque comparable dentro
del mismo dominio. Se fija una sola vez para que todos los años se midan sobre
exactamente la misma región (comparabilidad temporal) y se lee del GeoPackage
<code>aoi_fijo.gpkg</code> ya validado.</p>
<p><b>¿Por qué bosque de referencia (bosque_ref_fijo) y no "lo rural"?</b> La SUHI
se define como el contraste entre superficies impermeables/construidas y
<i>superficies naturales estables</i>, no "ciudad vs todo lo rural" (NASA ARSET
2022; Imhoff et al. 2010: el bosque maximiza el contraste urbano-natural en la
Amazonía). Por eso la referencia es bosque amazónico de tierra firme, estable y
térmicamente representativo: se define sobre un compuesto Dynamic World de
<b>estación seca</b> (jun–sep, clasificación más limpia) con TREES&gt;0.7,
excluyendo agua, vegetación inundable, cultivo y suelo, dentro de una banda
altitudinal de ±150 m respecto de la mediana urbana y pendiente &lt;15°, y
retirando un anillo de transición de 500 m alrededor de lo urbano. Es una
máscara FIJA: fija los píxeles de bosque, no el periodo de la LST (anual).</p>
<p><b>¿Cómo se calculó lo urbano?</b> La metodología original distingue dos
capas: <b>impermeable_t</b> (superficies impermeables/construidas del año — el
numerador físico de la SUHI) y <b>urbano_t</b> (el polígono urbano funcional
continuo y sin huecos, derivado por morfología de impermeable_t, usado como
envolvente/dominio). En esta variante GEE, impermeable_t se deriva de
{fuente_urb}; <b>urbano_max</b> es la unión temporal de todos los años (panel
espacial fijo). La limpieza morfológica local (apertura + relleno de huecos con
scipy) produce el polígono funcional urbano_t. """ + (
  '<b>Esta serie MapBiomas mide la SUHI de EXPANSIÓN sobre impermeable_t '
  '(clase 24 sin rellenar), el numerador físico correcto §1.4.4</b>; el relleno '
  'de huecos define urbano_t (dominio) y el área urbana reportada, no el '
  'numerador. Usar la envolvente rellena subestimaba la SUHI ~0.5 °C al incluir '
  'vegetación/agua interior de la ciudad.'
  if SERIE["suffix"] == "_mapbiomas" else
  '<i>Nota de precisión:</i> el método de EXPANSIÓN debería medirse sobre '
  'impermeable_t (sin rellenar); esta serie usa la envolvente urbano_t rellena '
  'como simplificación (subestima ~0.5 °C). La serie MapBiomas '
  '(reporte_historico_mapbiomas) aplica el numerador impermeable_t correcto.'
 ) + """</p>
"""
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
    sfx = SERIE["suffix"]
    fuente_txt = ("MapBiomas Perú C4 (clase 24) en TODOS los años — serie homogénea"
                  if SERIE["homogeneo"]
                  else "MapBiomas Perú C4 (1985–2015), Dynamic World (2016+)")
    out = os.path.join(out_root, f"reporte_historico{sfx}.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(css + html)
    # markdown minimo
    md = [f"# SUHI {ciudad.replace('_',' ').title()} — interpretación histórica {periodo}", "",
          f"- SUHI A media: {np.mean(a):.1f} °C (rango {min(a):.1f}–{max(a):.1f})",
          f"- Tendencia SUHI A (expansión): {trend_label(mk_a,'°C/año')}",
          (f"- Tendencia SUHI A (panel, píxeles fijos): {trend_label(mk_ap,'°C/año')}"
           if mk_ap and mk_ap.get("p") is not None else ""),
          f"- Tendencia SUHI C: {trend_label(mk_c,'°C/año')}",
          f"- Ref. bosque: {trend_label(mk_ref,'°C/año')}",
          (f"- SUHI MODIS 1 km DÍA (media): {md_day:.1f} °C · "
           f"NOCHE (media): {md_night:.2f} °C (fase nocturna, §2c)"
           if md_day is not None else ""),
          f"- Expansión urbana: {areas[yr[0]]:.0f}→{areas[yr[-1]]:.0f} ha "
          f"({ga_pct:+.1f} %), {trend_label(mk_u,'ha/año')}",
          f"- Años excluidos por calidad: {excl_txt}",
          f"- Máscara urbana anual: {fuente_txt}; tendencias solo sobre años publicables.",
          "", f"Figuras y mapas en reporte_historico{sfx}/. "
          f"Reporte completo: reporte_historico{sfx}.html"]
    with open(os.path.join(out_root, f"interpretacion_historica{sfx}.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(md))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default="iquitos")
    ap.add_argument("--csv", default="resumen_anual.csv",
                    help="CSV de la serie (p.ej. resumen_anual_mapbiomas.csv)")
    ap.add_argument("--json", default="reporte_calidad.json",
                    help="JSON con suhi por año (panel + método D)")
    ap.add_argument("--suffix", default="",
                    help="sufijo de salida (p.ej. _mapbiomas)")
    ap.add_argument("--mask-suffix", default="", dest="mask_suffix",
                    help="sufijo de la máscara urbana (p.ej. _mb)")
    ap.add_argument("--homogeneo", action="store_true",
                    help="serie de una sola fuente (sin línea de cambio DW/MapBiomas)")
    opts = ap.parse_args()
    SERIE.update(csv=opts.csv, json=opts.json, suffix=opts.suffix,
                 mask_suffix=opts.mask_suffix, homogeneo=opts.homogeneo)
    global CIUDAD
    CIUDAD = opts.ciudad
    ciudad = opts.ciudad
    out_root = config.city_output_dir(ciudad)
    fig_dir = os.path.join(out_root, f"reporte_historico{opts.suffix}")
    os.makedirs(fig_dir, exist_ok=True)

    rows, excluded = load_series(out_root)
    panel = load_panel_series(out_root)
    yr = np.array([r["anio"] for r in rows])
    areas = {r["anio"]: urban_area_ha(out_root, r["anio"]) for r in rows}
    utfvi = {r["anio"]: utfvi_fractions(out_root, r["anio"]) for r in rows}
    dcls = d_by_class_mean(out_root)

    # Tendencias SOLO sobre anios publicables (cobertura >= 90 %): los 'valido'
    # (60-90 %) se grafican pero no entran al Mann-Kendall.
    pub = [r for r in rows if r["flag"] == "publicable"]
    ypub = np.array([r["anio"] for r in pub])
    mk_a = mann_kendall(ypub, np.array([r["suhi_a"] for r in pub]))
    mk_c = mann_kendall(ypub, np.array([r["suhi_c"] for r in pub]))
    mk_ref = mann_kendall(ypub, np.array([r["ref"] for r in pub]))
    # el area urbana sale de la mascara anual (no depende de la cobertura LST)
    mk_u = mann_kendall(yr, np.array([areas[r["anio"]] for r in rows]))
    ypan = np.array([r["anio"] for r in pub if r["anio"] in panel])
    mk_ap = mann_kendall(ypan, np.array([panel[y] for y in ypan]))

    figs = {
        "suhi": fig_suhi_series(rows, fig_dir, mk_a, mk_c, mk_ref, panel=panel,
                                sesgo=load_sesgo_muestreo(out_root)),
        "enso": fig_enso_composite(rows, fig_dir),
        "urban": fig_urban(rows, areas, fig_dir, mk_u),
        "utfvi": fig_utfvi(rows, utfvi, fig_dir),
        "dclass": fig_dclass(dcls, fig_dir),
        "lst": fig_maps(out_root, rows, fig_dir, "lst"),
        "anom": fig_maps(out_root, rows, fig_dir, "anom"),
        "growth": fig_urban_growth(out_root, rows, fig_dir),
        "modis": fig_modis_daynight(out_root, fig_dir),   # fase día/noche MODIS
        "multi": fig_lst_multisensor(out_root, fig_dir),  # LST de todos los sensores
    }
    # patron espacial anual de CADA sensor (una lamina por sensor)
    figs["sensores"] = {
        etq: fig_maps_sensor(out_root, fig_dir, etq, pat, banda, res)
        for etq, pat, banda, res in SENSORES_ANUALES
    }
    # serie anual de SUHI por sensor: tabla + grafico comparativo
    series_sens = series_por_sensor(out_root)
    figs["series_sens"] = fig_series_sensores(series_sens, fig_dir)
    figs["tabla_sens"] = tabla_series_sensores(series_sens)
    # figura de comparacion de fuentes (la genera build_mapbiomas_series);
    # solo se incrusta en el reporte MapBiomas puro (donde la comparacion aplica)
    cmp_fig = os.path.join(out_root, "reporte_historico_mapbiomas",
                           "fig_comparacion_fuentes.png")
    if SERIE["suffix"] == "_mapbiomas" and os.path.exists(cmp_fig):
        figs["compare"] = cmp_fig

    # drivers de cobertura (§12.2): figura y tabla de asociacion. La serie
    # nocturna se muestra en AMBOS reportes porque es la misma para los dos; la
    # diurna, solo la que corresponde a cada uno (§9.1: no se mezclan).
    dcob_fig = os.path.join(fig_dir, "fig_drivers_cobertura.png")
    if os.path.exists(dcob_fig):
        figs["drivers_cob"] = dcob_fig
    idx_fig = os.path.join(fig_dir, "fig_indices_suhi.png")
    if os.path.exists(idx_fig):
        figs["indices"] = idx_fig
    dsc_fig = os.path.join(fig_dir, "fig_descomposicion_suhi.png")
    if os.path.exists(dsc_fig):
        figs["descomp"] = dsc_fig
    exp_fig = os.path.join(fig_dir, "fig_explicacion_interanual.png")
    if os.path.exists(exp_fig):
        figs["explic"] = exp_fig

    # figuras de contexto (AOI + mascaras sobre RGB) para el anexo metodologico
    import figuras_contexto
    ctx = figuras_contexto.generar(out_root, fig_dir, int(yr.max()), ciudad)
    figs["aoi"] = ctx.get("aoi"); figs["mascaras"] = ctx.get("mascaras")

    enso = enso_composite(rows)
    html = build_html(out_root, ciudad, rows, areas, mk_a, mk_c, mk_ref, mk_u,
                      figs, dcls, panel=panel, mk_ap=mk_ap, excluded=excluded,
                      enso=enso)
    print("Tendencias (anios publicables):")
    print("  SUHI A exp  :", trend_label(mk_a, "C/ano"))
    print("  SUHI A panel:", trend_label(mk_ap, "C/ano"))
    print("  SUHI C exp  :", trend_label(mk_c, "C/ano"))
    print("  Bosque      :", trend_label(mk_ref, "C/ano"))
    print("  Urbano      :", trend_label(mk_u, "ha/ano"))
    if excluded:
        print("Anios excluidos por calidad:", ", ".join(f"{y}({f})" for y, f in excluded))
    print("Figuras en:", fig_dir)
    print("Reporte:", html)


if __name__ == "__main__":
    main()
