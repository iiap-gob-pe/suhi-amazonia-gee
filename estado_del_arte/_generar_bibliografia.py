# -*- coding: utf-8 -*-
"""Genera BIBLIOGRAFIA.md a partir de _reporte_descarga.json."""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
CATS = [
    ("01_conceptos_uhi_suhi", "1. Conceptos: isla de calor urbana (UHI) y su variante superficial (SUHI)"),
    ("02_referencia_rural_vs_natural", "2. La referencia: rural, no urbana o superficie natural (justificacion y sensibilidad)"),
    ("03_lst_sensores_algoritmos", "3. Temperatura superficial: sensores, algoritmos y productos"),
    ("04_tropico_amazonia_ciudades", "4. Tropico, Amazonia y ciudades de estudio"),
    ("05_revisiones_globales", "5. Revisiones globales e indices derivados (UTFVI)"),
    ("06_coberturas_datasets", "6. Coberturas del suelo y datasets auxiliares"),
    ("07_lst_fina_downscaling", "7. LST fina: downscaling termico y sensores complementarios"),
    ("08_indices_vulnerabilidad_sostenibilidad", "8. Indices de vulnerabilidad al calor, calidad ecologica y sostenibilidad urbana"),
]

rep = json.load(open(os.path.join(BASE, "_reporte_descarga.json"), encoding="utf-8"))

lines = [
    "# Bibliografia del estado del arte - SUHI Amazonia peruana",
    "",
    "Generado por `_generar_bibliografia.py` a partir de `_reporte_descarga.json`.",
    "Los PDF descargados estan en la subcarpeta indicada; los marcados **sin PDF abierto**",
    "estan tras muro de pago y se listan con su DOI para gestion via biblioteca institucional.",
    "",
]

tot = ok = 0
for cat, titulo in CATS:
    filas = [r for r in rep if r["categoria"] == cat]
    if not filas:
        continue
    filas.sort(key=lambda r: r["clave"])
    lines.append("## " + titulo)
    lines.append("")
    lines.append("| # | Referencia | DOI / fuente | PDF |")
    lines.append("|---|---|---|---|")
    for i, r in enumerate(filas, 1):
        tot += 1
        tiene = r["estado"] in ("descargado", "ya_estaba")
        ok += 1 if tiene else 0
        pdf = ("`%s/%s.pdf`" % (cat, r["clave"])) if tiene else "**sin PDF abierto**"
        doi = r["doi"]
        ref = "https://doi.org/" + doi if doi else (r.get("fuente") or "-")
        lines.append("| %d | %s | %s | %s |" % (i, r["titulo"].replace("|", "/"), ref, pdf))
    lines.append("")

lines.insert(6, "**Total de entradas: %d | con PDF local: %d | solo DOI: %d**\n" % (tot, ok, tot - ok))
open(os.path.join(BASE, "BIBLIOGRAFIA.md"), "w", encoding="utf-8").write("\n".join(lines))
print("BIBLIOGRAFIA.md: %d entradas, %d con PDF" % (tot, ok))
