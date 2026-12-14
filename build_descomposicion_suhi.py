# -*- coding: utf-8 -*-
"""DESCOMPOSICION del SUHI en sus dos terminos, y drivers de cada uno (§12.4).

El SUHI es una RESTA:  SUHI = LST_impermeable - LST_bosque_referencia.
Analizarlo solo como un numero agregado esconde el hecho de que puede subir por
dos motivos opuestos -que la ciudad se caliente, o que el bosque se enfrie- y
ambos exigen explicaciones distintas y respuestas de politica distintas. Este
script separa los dos terminos, atribuye la tendencia del SUHI a cada uno y busca
los drivers de cada termino por separado.

  LST_bosque       viene en la serie como ref_bosque_LST_C
  LST_impermeable  se reconstruye: SUHI + ref_bosque_LST_C

QUE PUEDE MOVER CADA TERMINO (§12.4 lo desarrolla):

  LST del BOSQUE de referencia
    - forzamiento atmosferico: T del aire, VPD, radiacion recibida, humedad del
      suelo, lluvia reciente, fase ENSO/sequia
    - efecto de borde: si el bosque se fragmenta y se acerca a la matriz agricola,
      su LST sube sin que la ciudad haya cambiado
    - MEDIDA: agua precipitable en columna, principal termino de error de la
      correccion atmosferica del termico

  LST del IMPERMEABLE
    - el mismo forzamiento atmosferico, que afecta a AMBOS terminos y por eso se
      cancela en parte al restar
    - propiedades de la superficie: cuanta area impermeable hay, cuanta vegetacion
      queda dentro del dominio urbano, que mezcla de coberturas lo rodea
    - MEDIDA: los mismos terminos atmosfericos, mas la emisividad asumida

ATRIBUCION DE LA TENDENCIA. Como el SUHI es una resta, su pendiente es la resta de
pendientes:  sen(SUHI) = sen(LST_urb) - sen(LST_bos). Se reporta cuanto aporta
cada termino y su peso relativo, que es la respuesta directa a "por que sube o
baja el SUHI".

Es ASOCIACION, no causalidad (§12.1). Y ojo con una asimetria importante: el
forzamiento atmosferico afecta a los dos terminos a la vez, asi que una
correlacion fuerte con el SUHI *neto* es mas exigente -y mas informativa- que una
correlacion con cualquiera de los terminos por separado.

Salidas por ciudad:
  descomposicion_suhi.csv    anio, LST_urb, LST_bos, SUHI, por serie
  descomposicion_suhi.json   tendencias, atribucion y drivers de cada termino
  reporte_historico_{mapbiomas,dw}/fig_descomposicion_suhi.png
Global:
  descomposicion_suhi_multiciudad.csv  +  _FUENTES.json con sello de procedencia

Uso:
    python build_descomposicion_suhi.py --todas
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import sys
import time

import numpy as np
from scipy import stats

import config
from procedencia import sello
# Universo canonico desde disco (config.ciudades_estudio): la serie
# HOMOGENEA MapBiomas solo existe para las 15 primeras, y de ellas se
# excluyen Jaen, Bagua Grande y Chachapoyas por incumplir C1.
TODAS = config.ciudades_estudio("resumen_anual_mapbiomas.csv")

print = functools.partial(print, flush=True)

SERIES = [("mapbiomas", "resumen_anual_mapbiomas.csv"),
          ("dw", "resumen_anual_dw.csv")]

# Drivers ATMOSFERICOS / de medida, del contexto meteorologico de las escenas
# (§11.2). Signo esperado sobre una LST (no sobre el SUHI): el aire caliente y
# seco y la radiacion alta suben la LST de CUALQUIER superficie; la lluvia, la
# humedad del suelo y la nube la bajan.
DRV_ATM = {
    "t2m_C": ("Temperatura del aire a 2 m", "+"),
    "vpd_kPa": ("Déficit de presión de vapor", "+"),
    "rad_solar_hora_MJm2": ("Radiación solar en el paso", "+"),
    "cmf": ("Factor de modificación por nube", "+"),
    "swvl1_m3m3": ("Humedad del suelo 0–7 cm", "-"),
    "pp_24h_mm": ("Lluvia en las 24 h previas", "-"),
    "nub_era5_pct": ("Nubosidad ERA5 (independiente de la escena)", "-"),
    "blh_m": ("Altura de la capa límite", "+"),
    # Sin signo esperado: sube la LST real pero sesga a la baja la recuperada.
    "tcwv_kgm2": ("Agua precipitable (control de medida)", None),
}

# Drivers de SUPERFICIE (§12.2). Se esperan sobre la LST del impermeable.
DRV_SUP = {
    "impermeable_ha": ("Superficie impermeable", "+"),
    "bosque_ha": ("Bosque en el AOI", "-"),
    "deforestacion_acum_ha": ("Deforestación acumulada", "+"),
}


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def serie_terminos(root, fn):
    """{anio: (LST_urb, LST_bos, SUHI)} sobre anios UTILES (config.FLAGS_UTILES).

    Antes exigia `flag_calidad == "publicable"` y eso dejaba fuera ciudades
    enteras: Oxapampa tiene 35 anios `valido` y ninguno `publicable` -su
    cobertura queda entre COVERAGE_MIN y COVERAGE_PUBLISHABLE todos los anos-,
    de modo que su serie salia vacia y la ciudad se omitia sin que la omision
    se notara en ninguna cifra agregada. `valido` significa que el ano paso los
    controles fisicos y de cobertura minima; excluirlo de las tendencias es
    confundir "medido sobre menos area" con "no medido".
    """
    fp = os.path.join(root, fn)
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if (r.get("flag_calidad") or "").strip() not in config.FLAGS_UTILES:
                continue
            s, b = _num(r.get("SUHI_A_expansion_C")), _num(r.get("ref_bosque_LST_C"))
            if s is None or b is None:
                continue
            out[int(r["anio"])] = (round(s + b, 3), round(b, 3), round(s, 3))
    return out


def _sen_mk(x, y):
    """(pendiente de Sen, p de Mann-Kendall, n) o (None, None, n)."""
    if len(x) < 5:
        return None, None, len(x)
    p_pend = [(y[j] - y[i]) / (x[j] - x[i])
              for i in range(len(x)) for j in range(i + 1, len(x)) if x[j] != x[i]]
    _tau, p = stats.kendalltau(x, y)
    return round(float(np.median(p_pend)), 4), round(float(p), 4), len(x)


def _tabla_externa(fp, ciudad, campos):
    """{anio: {campo: valor}} de un CSV multiciudad o por ciudad."""
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if "ciudad" in r and r["ciudad"] != ciudad:
                continue
            try:
                y = int(r["anio"])
            except (TypeError, ValueError, KeyError):
                continue
            d = out.setdefault(y, {})
            for c in campos:
                # el agregado anual de meteo usa el sufijo _an para la mediana
                v = r.get(c, r.get(c + "_an"))
                if v not in (None, ""):
                    d[c] = _num(v)
    return out


def _corr(term_por_anio, drv_por_anio, defs):
    res = {}
    for k, (etq, esp) in defs.items():
        pares = [(drv_por_anio[y][k], term_por_anio[y])
                 for y in sorted(term_por_anio)
                 if y in drv_por_anio and drv_por_anio[y].get(k) is not None]
        if len(pares) < 6:
            res[k] = {"etiqueta": etq, "n": len(pares), "rho": None, "p": None,
                      "signo_esperado": esp}
            continue
        a = np.array([p[0] for p in pares], dtype=float)
        b = np.array([p[1] for p in pares], dtype=float)
        if np.all(a == a[0]):
            res[k] = {"etiqueta": etq, "n": len(pares), "rho": None, "p": None,
                      "signo_esperado": esp}
            continue
        rho, p = stats.spearmanr(a, b)
        coincide = None if esp is None else bool((rho > 0) == (esp == "+"))
        res[k] = {"etiqueta": etq, "n": len(pares), "rho": round(float(rho), 3),
                  "p": round(float(p), 4), "signo_esperado": esp,
                  "coincide": coincide,
                  "utilizable": bool(esp is not None and coincide and p < 0.05)}
    return res


def figura(city, datos, destinos):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ser = datos.get("mapbiomas") or datos.get("dw")
    if not ser:
        return
    ys = sorted(ser)
    urb = [ser[y][0] for y in ys]
    bos = [ser[y][1] for y in ys]
    suhi = [ser[y][2] for y in ys]

    fig, axes = plt.subplots(2, 1, figsize=(11, 6.2), sharex=True,
                             gridspec_kw={"height_ratios": [1.4, 1]})
    ax = axes[0]
    ax.plot(ys, urb, "-o", ms=3, lw=1.8, color="#b3282d",
            label="LST del impermeable (°C)")
    ax.plot(ys, bos, "-o", ms=3, lw=1.8, color="#2e7d32",
            label="LST del bosque de referencia (°C)")
    ax.fill_between(ys, bos, urb, color="#e8a33d", alpha=0.25, lw=0,
                    label="SUHI (diferencia)")
    ax.set_ylabel("LST (°C)")
    ax.set_title(f"Descomposición del SUHI en sus dos términos — "
                 f"{city.replace('_', ' ').title()}")
    ax.legend(fontsize=8, frameon=False, ncol=3)
    ax.grid(True, color="#e0e0e0", lw=0.7); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    ax2 = axes[1]
    ax2.plot(ys, suhi, "-o", ms=3, lw=1.8, color="#5f4b8b")
    ax2.set_ylabel("SUHI (°C)"); ax2.set_xlabel("Año")
    ax2.grid(True, color="#e0e0e0", lw=0.7); ax2.set_axisbelow(True)
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)
    fig.tight_layout()
    for d in destinos:
        os.makedirs(d, exist_ok=True)
        fig.savefig(os.path.join(d, "fig_descomposicion_suhi.png"), dpi=110,
                    bbox_inches="tight")
    plt.close(fig)


def procesa(city):
    root = config.city_output_dir(city)
    datos = {k: serie_terminos(root, fn) for k, fn in SERIES}
    datos = {k: v for k, v in datos.items() if v}
    if not datos:
        # Omitir no basta: el producto de la ultima corrida buena sobrevive en
        # disco y `config.ciudades_estudio` descubre las ciudades POR LA
        # EXISTENCIA del archivo, de modo que una ciudad que se queda sin anios
        # utiles vuelve a entrar en los agregados con su serie vieja. Le paso
        # a Nauta el 2026-12-13: conservaba 9 filas anteriores al reetiquetado
        # de cobertura y contaminaba la era L8/L9 de la Tabla 6 con pendientes
        # de -1.46 y -1.30 C/decada. Se retiran renombrando, no borrando: la
        # serie queda recuperable y el descubrimiento deja de verla.
        print(f"  [{city}] sin series -> omitido; retiro productos obsoletos")
        for fn in ("descomposicion_suhi.csv", "descomposicion_suhi.json"):
            fp = os.path.join(root, fn)
            if os.path.isfile(fp):
                dst = fp + ".obsoleto"
                if os.path.exists(dst):
                    os.remove(dst)
                os.rename(fp, dst)
                print(f"      {fn} -> {fn}.obsoleto")
        return []

    atm = _tabla_externa(os.path.join(config.OUTPUT_DIR,
                                      "meteo_anual_multiciudad.csv"),
                         city, list(DRV_ATM))
    sup = _tabla_externa(os.path.join(root, "drivers_cobertura.csv"), city,
                         list(DRV_SUP))

    out, filas = {}, []
    for k, ser in datos.items():
        ys = sorted(ser)
        x = np.array(ys, dtype=float)
        s_urb = _sen_mk(x, np.array([ser[y][0] for y in ys], dtype=float))
        s_bos = _sen_mk(x, np.array([ser[y][1] for y in ys], dtype=float))
        s_suhi = _sen_mk(x, np.array([ser[y][2] for y in ys], dtype=float))

        atrib = None
        if s_urb[0] is not None and s_bos[0] is not None:
            tot = abs(s_urb[0]) + abs(s_bos[0])
            atrib = {
                "tendencia_LST_impermeable_C_por_ano": s_urb[0],
                "tendencia_LST_bosque_C_por_ano": s_bos[0],
                "tendencia_SUHI_C_por_ano": s_suhi[0],
                "aporte_del_termino_urbano_pct": round(100 * abs(s_urb[0]) / tot, 1) if tot else None,
                "aporte_del_termino_bosque_pct": round(100 * abs(s_bos[0]) / tot, 1) if tot else None,
                "lectura": _lectura(s_urb[0], s_bos[0], s_suhi[0]),
            }
        # TENDENCIAS POR ERA INSTRUMENTAL. Las de la serie completa quedan
        # abajo por continuidad, pero para los TERMINOS no son fisicas: el
        # escalon de 2013 las infla (12.4). La del SUHI si cruza.
        por_era = {}
        for etq, y0, y1 in config.ERAS_LANDSAT:
            xs = [y for y in ys if y0 <= y <= y1]
            if len(xs) < 6:
                continue
            xe = np.array(xs, dtype=float)
            por_era[etq] = {
                "periodo": [xs[0], xs[-1]], "n_anios": len(xs),
                "LST_impermeable": _sen_mk(
                    xe, np.array([ser[y][0] for y in xs], dtype=float))[0],
                "LST_bosque": _sen_mk(
                    xe, np.array([ser[y][1] for y in xs], dtype=float))[0],
                "SUHI": _sen_mk(
                    xe, np.array([ser[y][2] for y in xs], dtype=float))[0]}

        out[k] = {
            "n_anios": len(ys), "periodo": [ys[0], ys[-1]],
            "tendencias_por_era": por_era,
            "aviso_niveles": (
                "Las tendencias de LST_impermeable y LST_bosque sobre la serie "
                "completa estan afectadas por el escalon instrumental de +1.02 C "
                "del cambio Landsat 7->8 en 2013 y NO son fisicas; usar "
                "tendencias_por_era. La del SUHI si cruza el escalon (+0.02 C)."),
            "tendencias": {"LST_impermeable": {"sen": s_urb[0], "p": s_urb[1], "n": s_urb[2]},
                           "LST_bosque": {"sen": s_bos[0], "p": s_bos[1], "n": s_bos[2]},
                           "SUHI": {"sen": s_suhi[0], "p": s_suhi[1], "n": s_suhi[2]}},
            "atribucion": atrib,
            "drivers_LST_impermeable": {
                "atmosfericos": _corr({y: ser[y][0] for y in ys}, atm, DRV_ATM),
                "superficie": _corr({y: ser[y][0] for y in ys}, sup, DRV_SUP)},
            "drivers_LST_bosque": {
                "atmosfericos": _corr({y: ser[y][1] for y in ys}, atm, DRV_ATM),
                "superficie": _corr({y: ser[y][1] for y in ys}, sup, DRV_SUP)},
            "drivers_SUHI_neto": {
                "atmosfericos": _corr({y: ser[y][2] for y in ys}, atm, DRV_ATM),
                "superficie": _corr({y: ser[y][2] for y in ys}, sup, DRV_SUP)},
        }
        for y in ys:
            filas.append({"ciudad": city, "serie": k, "anio": y,
                          "LST_impermeable_C": ser[y][0],
                          "LST_bosque_C": ser[y][1], "SUHI_C": ser[y][2]})

    with open(os.path.join(root, "descomposicion_suhi.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["ciudad", "serie", "anio",
                                           "LST_impermeable_C", "LST_bosque_C",
                                           "SUHI_C"])
        w.writeheader(); w.writerows(filas)
    with open(os.path.join(root, "descomposicion_suhi.json"), "w",
              encoding="utf-8") as fh:
        json.dump({"ciudad": city, "series": out}, fh, ensure_ascii=False, indent=2)

    figura(city, datos, [os.path.join(root, "reporte_historico_mapbiomas"),
                         os.path.join(root, "reporte_historico_dw")])

    pe = (out.get("mapbiomas") or {}).get("tendencias_por_era") or {}
    for etq, d in pe.items():
        if d.get("SUHI") is not None:
            print(f"  [{city}] {etq} {d['periodo'][0]}-{d['periodo'][1]}: "
                  f"SUHI {d['SUHI']:+.4f} · imperm "
                  f"{(d['LST_impermeable'] or 0):+.4f} · bosque "
                  f"{(d['LST_bosque'] or 0):+.4f} C/ano")
    a = (out.get("mapbiomas") or {}).get("atribucion")
    if a:
        print(f"  [{city}] SUHI {a['tendencia_SUHI_C_por_ano']:+.4f} C/ano = "
              f"urbano {a['tendencia_LST_impermeable_C_por_ano']:+.4f} - "
              f"bosque {a['tendencia_LST_bosque_C_por_ano']:+.4f}  "
              f"({a['aporte_del_termino_urbano_pct']:.0f} % urbano) | "
              f"{a['lectura']}")
    return filas


def _lectura(su, sb, ss):
    """Frase que dice de donde viene el cambio del SUHI."""
    if ss is None:
        return "sin tendencia estimable"
    if su > 0 and sb > 0:
        return ("ambas superficies se calientan; el SUHI "
                + ("sube porque la ciudad se calienta más rápido que el bosque"
                   if ss > 0 else
                   "baja porque el bosque se calienta más rápido que la ciudad"))
    if su > 0 and sb <= 0:
        return "la ciudad se calienta y el bosque no: ambos términos empujan el SUHI al alza"
    if su <= 0 and sb > 0:
        return "la ciudad no se calienta y el bosque sí: el SUHI baja por la referencia, no por la ciudad"
    return ("ambas superficies se enfrían; el SUHI "
            + ("sube porque el bosque se enfría más" if ss > 0
               else "baja porque la ciudad se enfría más"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0, todas = time.time(), []
    for i, c in enumerate(ciudades, 1):
        print(f"[{i}/{len(ciudades)}] {c}")
        todas += procesa(c)

    if not todas:
        raise SystemExit("sin resultados")
    out = os.path.join(config.OUTPUT_DIR, "descomposicion_suhi_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(todas[0]))
        w.writeheader(); w.writerows(todas)

    doc = {
        "producto": "descomposicion del SUHI en sus dos terminos (METODOLOGIA §12.4)",
        "identidad": "SUHI = LST_impermeable - LST_bosque_referencia",
        "reconstruccion": ("LST_bosque viene en la serie como ref_bosque_LST_C; "
                           "LST_impermeable se reconstruye como SUHI + ref"),
        "atribucion_de_tendencia": ("sen(SUHI) = sen(LST_urb) - sen(LST_bos); se "
                                    "reporta el aporte de cada termino"),
        "drivers_atmosfericos": {k: v[0] for k, v in DRV_ATM.items()},
        "drivers_superficie": {k: v[0] for k, v in DRV_SUP.items()},
        "criterio_utilizable": ("Spearman p<0.05 Y signo coincidente con el "
                                "esperado sobre una LST; asociacion, NO causalidad"),
        "nota_asimetria": ("el forzamiento atmosferico afecta a los DOS terminos y "
                           "se cancela en parte al restar, asi que una correlacion "
                           "con el SUHI neto es mas exigente que con cada termino"),
        "n_filas": len(todas),
    }
    doc.update(sello("build_descomposicion_suhi.py", argv=sys.argv,
                     insumos=[os.path.join(config.OUTPUT_DIR,
                                           "meteo_anual_multiciudad.csv")]))
    with open(os.path.join(config.OUTPUT_DIR, "descomposicion_suhi_FUENTES.json"),
              "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\n{len(todas)} filas -> {out}  ({(time.time()-t0)/60:.1f} min)")
    print("-> descomposicion_suhi_FUENTES.json")


if __name__ == "__main__":
    main()
