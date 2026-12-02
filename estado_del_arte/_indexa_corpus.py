# -*- coding: utf-8 -*-
"""Indexa el corpus por DOI leido DENTRO de cada PDF, no por el nombre.

Existe porque BIBLIOGRAFIA.md se generaba desde `_reporte_descarga.json`, el
registro de UNA corrida del descargador, y por tanto marcaba «sin PDF abierto»
articulos que rondas posteriores -automaticas o manuales- ya habian guardado con
otro nombre. El 2 de diciembre de 2026 eso costo siete descargas manuales de
articulos que el corpus ya tenia. El indice que escribe este guion es la fuente
de verdad del estado real: lo que hay en disco.

Escribe `_indice_doi.json` con {doi: [rutas relativas]} y {sin_doi: [rutas]}.
"""
import io
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(BASE, "_indice_doi.json")
#   El parentesis NO se puede excluir del DOI: los de Elsevier anteriores a 2005
#   lo llevan dentro -10.1016/S0034-4257(03)00007-5-, y recortarlo ahi fundia en
#   una sola clave articulos distintos de la misma revista y anio.
RX = re.compile(r"(?:doi\.org/|doi:\s*|DOI:\s*|dx\.doi\.org/)(10\.\d{4,9}/[^\s,;\]>\"]+)",
                re.I)
CORTES = (".", ",", ";", "]", ">", ":")


def normaliza(d):
    d = d.strip().lower()
    while d:
        if d[-1] in CORTES:
            d = d[:-1]
        elif d[-1] == ")" and d.count(")") > d.count("("):
            d = d[:-1]          # parentesis de cierre del texto, no del DOI
        else:
            break
    return d


def dois_de(fp):
    try:
        from pypdf import PdfReader
        r = PdfReader(fp)
        tx = ""
        for p in r.pages[:3]:
            tx += (p.extract_text() or "") + "\n"
    except Exception as e:
        sys.stderr.write("  ! %s: %s\n" % (os.path.basename(fp), str(e)[:60]))
        return []
    vistos = []
    for d in RX.findall(tx):
        d = normaliza(d)
        if d and d not in vistos:
            vistos.append(d)
    return vistos


def main():
    idx, sin = {}, []
    for d, subs, fs in os.walk(BASE):
        # las carpetas que empiezan por _ son material apartado (copias repetidas
        # que se conservan por si acaso): no forman parte del corpus
        subs[:] = [s for s in subs if not s.startswith("_")]
        for f in sorted(fs):
            if not f.lower().endswith(".pdf"):
                continue
            fp = os.path.join(d, f)
            rel = os.path.relpath(fp, BASE).replace(os.sep, "/")
            ds = dois_de(fp)
            if not ds:
                sin.append(rel)
                continue
            # el primer DOI de las primeras paginas es, en la practica, el propio
            idx.setdefault(ds[0], []).append(rel)
    io.open(SALIDA, "w", encoding="utf-8").write(
        json.dumps({"por_doi": idx, "sin_doi": sin}, ensure_ascii=False,
                   indent=1, sort_keys=True))
    dup = {k: v for k, v in idx.items() if len(v) > 1}
    print("PDF indexados: %d con DOI, %d sin DOI legible"
          % (sum(len(v) for v in idx.values()), len(sin)))
    print("DOI distintos: %d   con copia repetida: %d" % (len(idx), len(dup)))
    for k in sorted(dup):
        print("  %s" % k)
        for v in dup[k]:
            print("      %s" % v)


if __name__ == "__main__":
    main()
