# -*- coding: utf-8 -*-
"""Genera BIBLIOGRAFIA.md a partir de _reporte_descarga.json y del disco.

El reporte de descarga dice que ocurrio en UNA corrida; lo que hay en la carpeta
dice que tenemos. Hasta el 2 de diciembre de 2026 esta tabla se generaba solo
con lo primero y marcaba «sin PDF abierto» articulos ya descargados en rondas
posteriores, lo que mando a buscar a mano siete PDF que ya estaban. Ahora la
columna se resuelve en este orden: el DOI leido dentro de los PDF del corpus
(`_indice_doi.json`, que escribe `_indexa_corpus.py`), luego la ruta canonica
`<categoria>/<clave>.pdf` si existe, y solo entonces se declara ausente.
"""
import io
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

rep = json.load(io.open(os.path.join(BASE, "_reporte_descarga.json"),
                        encoding="utf-8"))

fidx = os.path.join(BASE, "_indice_doi.json")
POR_DOI = {}
if os.path.exists(fidx):
    POR_DOI = json.load(io.open(fidx, encoding="utf-8")).get("por_doi") or {}
else:
    print("AVISO: falta _indice_doi.json; ejecuta _indexa_corpus.py primero")


def pdf_local(cat, clave, doi):
    """Ruta relativa del PDF de esta entrada, o None. Primero por DOI."""
    rutas = POR_DOI.get((doi or "").strip().lower()) or []
    if rutas:
        # si hay varias copias, la de la carpeta tematica que le toca
        prop = [r for r in rutas if r.startswith(cat + "/")]
        return (prop or rutas)[0]
    cand = "%s/%s.pdf" % (cat, clave)
    return cand if os.path.exists(os.path.join(BASE, cand.replace("/", os.sep))) else None


lines = [
    "# Bibliografia del estado del arte - SUHI Amazonia peruana",
    "",
    "Generado por `_generar_bibliografia.py` a partir de `_reporte_descarga.json`",
    "y del indice de DOI del corpus en disco (`_indexa_corpus.py`). La columna PDF",
    "dice lo que hay en la carpeta, no lo que bajo una corrida concreta: los",
    "marcados **sin PDF abierto** no estan en el corpus y se listan con su DOI para",
    "gestion via biblioteca institucional (el detalle, en `PENDIENTES_descarga.md`).",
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
        doi = r["doi"]
        rel = pdf_local(cat, r["clave"], doi)
        ok += 1 if rel else 0
        pdf = ("`%s`" % rel) if rel else "**sin PDF abierto**"
        ref = "https://doi.org/" + doi if doi else (r.get("fuente") or "-")
        lines.append("| %d | %s | %s | %s |" % (i, r["titulo"].replace("|", "/"),
                                                ref, pdf))
    lines.append("")

lines.insert(8, "**Total de entradas: %d | con PDF local: %d | solo DOI: %d**\n"
             % (tot, ok, tot - ok))
io.open(os.path.join(BASE, "BIBLIOGRAFIA.md"), "w",
        encoding="utf-8").write("\n".join(lines))
print("BIBLIOGRAFIA.md: %d entradas, %d con PDF" % (tot, ok))
