# -*- coding: utf-8 -*-
"""Convierte cualquier Markdown del proyecto a HTML autocontenido y a PDF.

Reutiliza el conversor y la impresion que ya usa el informe de las 15 ciudades,
en vez de duplicarlos: mismo subconjunto de Markdown, mismo CSS de pagina y misma
cadena de impresion con Edge headless. Las imagenes se embeben en base64, asi que
el HTML resultante es un unico fichero que se puede mover de sitio.

Uso:
    python md_a_pdf.py METODOLOGIA_GEE_variante.md
    python md_a_pdf.py METODOLOGIA_GEE_variante.md --destino X:\\ruta\\salida
"""

from __future__ import annotations

import argparse
import functools
import io
import os
import time

from build_informe_15ciudades import a_pdf, md_a_html

print = functools.partial(print, flush=True)


def convierte(md_fp, destino=None):
    md_fp = os.path.abspath(md_fp)
    if not os.path.isfile(md_fp):
        raise SystemExit(f"no existe: {md_fp}")
    base = destino or os.path.dirname(md_fp)
    os.makedirs(base, exist_ok=True)
    nombre = os.path.splitext(os.path.basename(md_fp))[0]

    with io.open(md_fp, encoding="utf-8") as fh:
        md = fh.read()
    # las rutas de imagen del Markdown son relativas a SU carpeta, no a la de
    # salida: se resuelven contra el origen
    html = md_a_html(md, os.path.dirname(md_fp))

    html_fp = os.path.join(base, nombre + ".html")
    with io.open(html_fp, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"  {html_fp}  ({os.path.getsize(html_fp)/1e6:.1f} MB)")

    pdf_fp = os.path.join(base, nombre + ".pdf")
    if a_pdf(html_fp, pdf_fp):
        print(f"  {pdf_fp}  ({os.path.getsize(pdf_fp)/1e6:.1f} MB)")
        return pdf_fp
    print("  PDF no generado")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("markdown", nargs="+")
    ap.add_argument("--destino", default=None,
                    help="carpeta de salida (por defecto, la del .md)")
    args = ap.parse_args()
    t0 = time.time()
    for fp in args.markdown:
        print(f"{os.path.basename(fp)}:")
        convierte(fp, args.destino)
    print(f"\nlisto en {time.time()-t0:.0f} s")


if __name__ == "__main__":
    main()
