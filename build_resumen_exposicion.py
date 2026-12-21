"""Consolida la exposicion termica de superficie y la poblacion expuesta de las
ciudades del universo medido (metodologia §6.3).

Entradas por ciudad (las genera run_exposicion_calor.py):
  <ciudad>/exposicion/exposicion_superficie_modis.csv
  <ciudad>/exposicion/poblacion_expuesta.csv

Salidas: <OUTPUT>/resumen_exposicion_multiciudad.csv (+ .md legible)

Uso:
    python build_resumen_exposicion.py [--y0 2016 --y1 2024]
"""
from __future__ import annotations

import argparse
import csv
import os
import statistics as st

import config
# Universo del estudio, no la lista de procesamiento: las no amazonicas
# (Chachapoyas, Bagua Grande, Jaen) quedan fuera de todo informe final.
# Universo MEDIDO (config.ciudades_analizadas): este producto se cita
# como resultado, de modo que no puede incluir una ciudad sin ningun
# ano util. Ver la nota de ciudades_analizadas en config.py.
TODAS = config.ciudades_analizadas()

ROOT = config.OUTPUT_DIR


def _leer(fp):
    if not os.path.isfile(fp):
        return []
    with open(fp, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _media(vals):
    vals = [v for v in vals if v is not None]
    return round(st.mean(vals), 3) if vals else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--y0", type=int, default=2016)
    ap.add_argument("--y1", type=int, default=2024)
    args = ap.parse_args()

    filas = []
    for city in TODAS:
        d = os.path.join(ROOT, city, "exposicion")
        sup = [r for r in _leer(os.path.join(d, "exposicion_superficie_modis.csv"))
               if args.y0 <= int(r["year"]) <= args.y1]
        pob = _leer(os.path.join(d, "poblacion_expuesta.csv"))
        row = {"ciudad": city, "n_anios": len(sup)}
        if sup:
            row.update({
                "imp_lst_dia_C": _media([_num(r["impermeable_lst_dia_media"]) for r in sup]),
                "bos_lst_dia_C": _media([_num(r["bosque_ref_lst_dia_media"]) for r in sup]),
                "exceso_dia_C": _media([_num(r["exceso_lst_dia_media"]) for r in sup]),
                "exceso_noche_C": _media([_num(r["exceso_lst_noche_media"]) for r in sup]),
                "frac_dia_ge35_imp": _media([_num(r["impermeable_frac_dia_ge35"]) for r in sup]),
                "frac_dia_ge35_bos": _media([_num(r["bosque_ref_frac_dia_ge35"]) for r in sup]),
                "frac_dia_ge40_imp": _media([_num(r["impermeable_frac_dia_ge40"]) for r in sup]),
                "frac_noche_ge24_imp": _media([_num(r["impermeable_frac_noche_ge24"]) for r in sup]),
                "frac_noche_ge24_bos": _media([_num(r["bosque_ref_frac_noche_ge24"]) for r in sup]),
            })
        # poblacion: se prioriza el ano mas reciente disponible por fuente
        for fuente in ("ghs_pop", "worldpop", "gpw"):
            rs = [r for r in pob if r["fuente_poblacion"] == fuente]
            if not rs:
                continue
            r = max(rs, key=lambda x: int(x["year"]))
            row[f"pob_{fuente}"] = _num(r["pob_total_aoi"])
            row[f"pob_imp_{fuente}"] = _num(r["pob_impermeable"])
            row[f"pct_imp_{fuente}"] = _num(r["pct_pob_impermeable"])
            row[f"anom_pond_{fuente}_C"] = _num(r["anomalia_media_pond_C"])
            row[f"persona_grados_{fuente}"] = _num(r["persona_grados_C"])
            row[f"pct_estres_{fuente}"] = _num(r["pct_pob_estres"])
            row[f"anio_pob_{fuente}"] = r["year"]
        filas.append(row)

    cols = sorted({k for r in filas for k in r},
                  key=lambda k: (k != "ciudad", k))
    fp = os.path.join(ROOT, "resumen_exposicion_multiciudad.csv")
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(filas)

    def f(v, dec=2):
        return "  -  " if v is None else f"{v:.{dec}f}"

    lines = [f"# Exposición térmica de superficie y población expuesta "
             f"({args.y0}–{args.y1})", "",
             "Máscaras de ciudad y de bosque: MapBiomas Perú C4, las mismas de la "
             "serie principal.", "",
             "Superficie MODIS 1 km (día y noche). `frac` = días sobre umbral ÷ "
             "observaciones válidas; el conteo crudo depende de la nubosidad y no "
             "es comparable entre ciudades.", "",
             "| Ciudad | LST día imp | LST día bosque | exceso día | exceso noche | "
             "frac≥35 imp | frac≥35 bosque | frac noche≥24 imp |",
             "|---|---|---|---|---|---|---|---|"]
    for r in filas:
        lines.append(
            f"| {r['ciudad']} | {f(r.get('imp_lst_dia_C'))} | {f(r.get('bos_lst_dia_C'))} | "
            f"{f(r.get('exceso_dia_C'))} | {f(r.get('exceso_noche_C'))} | "
            f"{f(r.get('frac_dia_ge35_imp'), 3)} | {f(r.get('frac_dia_ge35_bos'), 3)} | "
            f"{f(r.get('frac_noche_ge24_imp'), 3)} |")

    lines += ["", "## Población expuesta (año más reciente por fuente)", "",
              "Las tres fuentes se publican juntas: su divergencia es de método de "
              "desagregación y resolución, no un error de cálculo (§6.3).", "",
              "| Ciudad | GHS-POP | WorldPop | GPW | % sobre impermeable (GHS) | "
              "anomalía ponderada GHS (°C) | % población en estrés UTFVI (GHS) |",
              "|---|---|---|---|---|---|---|"]
    for r in filas:
        lines.append(
            f"| {r['ciudad']} | {f(r.get('pob_ghs_pop'), 0)} | {f(r.get('pob_worldpop'), 0)} | "
            f"{f(r.get('pob_gpw'), 0)} | {f(r.get('pct_imp_ghs_pop'), 1)} | "
            f"{f(r.get('anom_pond_ghs_pop_C'))} | {f(r.get('pct_estres_ghs_pop'), 1)} |")

    # Todas las filas son ya del universo amazonico: no hay nada que excluir.
    # Pero el titulo contaba FILAS, no ciudades con medida. La tabla trae una
    # fila por ciudad del universo medido, y la exposicion solo se ha corrido
    # en algunas: al resto se le escribe la fila con el numero de anos y nada
    # mas. Las medianas de abajo siempre fueron correctas, porque se calculan
    # sobre los valores no nulos, pero el encabezado prometia veintinueve
    # ciudades detras de una mediana de doce, que es exactamente la clase de
    # rotulo que un auditor de cifras no atrapa: el numero existe, solo que
    # cuenta otra cosa. Ahora se cuenta lo que de verdad entra, se nombran las
    # que faltan, y cada metrica declara su propio n, porque no tienen por que
    # coincidir entre si.
    homolog = list(filas)
    con_dato = sorted(r["ciudad"] for r in homolog
                      if r.get("exceso_dia_C") is not None)
    faltan = sorted(set(r["ciudad"] for r in homolog) - set(con_dato))
    lines += ["", "## Agregado amazónico (superficie MODIS: %d de %d ciudades)"
              % (len(con_dato), len(homolog)), ""]
    # Una fila vacia puede ser dos cosas y no se deben confundir: que no se haya
    # corrido, o que se haya corrido y MODIS no resuelva la ciudad a 1 km.
    sin_correr = [c for c in faltan if not any(
        r["ciudad"] == c and r["n_anios"] for r in homolog)]
    no_resuelve = [c for c in faltan if c not in sin_correr]
    if no_resuelve:
        lines += ["MODIS no resuelve %d ciudades a 1 km: tienen menos de %d "
                  "celdas con al menos la mitad de su área en ciudad o en "
                  "bosque de referencia, y su exposición de superficie queda "
                  "vacía. La población expuesta sí se mide, porque usa Landsat "
                  "a 30 m. Son %s."
                  % (len(no_resuelve), config.MIN_PX_1KM,
                     ", ".join(no_resuelve)), ""]
    if sin_correr:
        lines += ["Sin calcular todavía: %s." % ", ".join(sin_correr), ""]
    lines += ["| Métrica | Mediana | n |", "|---|---|---|"]
    for etq, k in [("Exceso LST día (°C)", "exceso_dia_C"),
                   ("Exceso LST noche (°C)", "exceso_noche_C"),
                   ("Fracción días ≥35 °C sobre impermeable", "frac_dia_ge35_imp"),
                   ("Fracción días ≥35 °C sobre bosque", "frac_dia_ge35_bos"),
                   ("Fracción noches ≥24 °C sobre impermeable", "frac_noche_ge24_imp"),
                   ("Anomalía ponderada por población GHS-POP (°C)", "anom_pond_ghs_pop_C"),
                   ("% población sobre impermeable (GHS-POP)", "pct_imp_ghs_pop")]:
        vals = sorted(v for v in (r.get(k) for r in homolog) if v is not None)
        med = (vals[len(vals) // 2] if len(vals) % 2
               else (vals[len(vals) // 2 - 1] + vals[len(vals) // 2]) / 2) if vals else None
        lines.append("| %s | %s | %d |" % (
            etq, '-' if med is None else round(med, 3), len(vals)))

    md = os.path.join(ROOT, "resumen_exposicion_multiciudad.md")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\n-> {fp}\n-> {md}")


if __name__ == "__main__":
    main()
