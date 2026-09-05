# -*- coding: utf-8 -*-
"""Anade (o reemplaza) la lamina 3 del reporte: mapas 2025 de LST Landsat y SUHI.

Reutiliza el lenguaje visual de las dos laminas existentes: barra superior de
color, antetitulo, titulo, subtitulo, cifras por ciudad y linea de fuente.
Idempotente: si la lamina 3 ya existe, se borra y se vuelve a crear.
"""
from __future__ import annotations
import os, shutil, json
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
PPT = os.path.join(ROOT, "reporte_ppt_2laminas_pucallpa_tarapoto_iquitos.pptx")
PNG = os.path.join(ROOT, "figuras_paper", "fig_ppt_mapas_2025.png")
MARCA = "Mapas 2025"            # marca de la lamina, para poder rehacerla

CITIES = [("pucallpa", "Pucallpa", "UCAYALI", RGBColor(0x0F, 0x8F, 0x5C)),
          ("tarapoto", "Tarapoto", "SAN MARTÍN", RGBColor(0xC9, 0x85, 0x00)),
          ("iquitos",  "Iquitos",  "LORETO", RGBColor(0x4A, 0x3A, 0xA7))]

TINTA = RGBColor(0x14, 0x19, 0x1B)
GRIS = RGBColor(0x57, 0x68, 0x6C)
ACENTO = RGBColor(0x0F, 0x8F, 0x5C)

FUENTE = ("Fuente de los datos — Landsat 8 OLI/TIRS y 9 OLI-2/TIRS-2, Collection 2 Nivel 2 (banda térmica ST_B10, "
          "30 m), compuesto anual 2025 procesado en Google Earth Engine  ·  SUHI = LST del píxel − mediana de la LST "
          "del bosque de referencia del mismo año  ·  Máscara urbana: Google Dynamic World V1 (2025).")


def caja(slide, x, y, w, h, texto, size, color, bold=False, espacio=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = texto
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = "Calibri"
    r.font.color.rgb = color
    if espacio is not None:
        p.space_after = Pt(espacio)
    return tb


def stats_2025():
    """Cifras calculadas por fig_ppt_mapas_2025.py (entorno con rasterio)."""
    fj = os.path.join(ROOT, "figuras_paper", "stats_mapas_2025.json")
    with open(fj, encoding="utf-8") as f:
        return json.load(f)


def main():
    bak = PPT.replace(".pptx", "_backup_pre_lamina2025.pptx")
    if not os.path.exists(bak):
        shutil.copy2(PPT, bak)
        print("backup:", bak)

    prs = Presentation(PPT)

    # --- idempotencia: eliminar una lamina 'Mapas 2025' previa --------------
    xml_slides = prs.slides._sldIdLst
    for sld_id, slide in list(zip(list(xml_slides), prs.slides)):
        if any(sh.has_text_frame and MARCA in sh.text_frame.text for sh in slide.shapes):
            prs.part.drop_rel(sld_id.rId)
            xml_slides.remove(sld_id)
            print("lamina 'Mapas 2025' previa eliminada")

    layout = prs.slides[1].slide_layout
    s = prs.slides.add_slide(layout)

    # barra superior, igual que las otras laminas
    from pptx.enum.shapes import MSO_SHAPE
    barra = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0,
                               prs.slide_width, Inches(0.09))
    barra.fill.solid(); barra.fill.fore_color.rgb = ACENTO
    barra.line.fill.background()
    barra.shadow.inherit = False

    caja(s, 0.55, 0.30, 12.2, 0.30, "DIAGNÓSTICO 2025 · TEMPERATURA SUPERFICIAL E ISLA DE CALOR",
         11, ACENTO, bold=True)
    caja(s, 0.55, 0.58, 12.2, 0.55, f"{MARCA} — LST Landsat y SUHI", 26, TINTA, bold=True)
    caja(s, 0.55, 1.12, 12.2, 0.40,
         "Arriba: temperatura superficial diurna del compuesto anual Landsat 2025, en escala común a las tres "
         "ciudades. Abajo: SUHI 2025, diferencia de cada píxel respecto a la mediana del bosque de referencia "
         "(azul = más frío que el bosque, rojo = más caliente).", 11.5, GRIS)

    # figura de mapas: 9.0 x 5.5 in -> ratio 1.636
    w = 8.30
    h = w * 5.5 / 9.0
    s.shapes.add_picture(PNG, Inches(0.42), Inches(1.58), Inches(w), Inches(h))

    # columna derecha con las cifras de 2025
    st = stats_2025()
    x = 9.05
    caja(s, x, 1.62, 3.85, 0.28, "CIFRAS DE 2025", 10, GRIS, bold=True)
    y = 1.98
    for slug, nombre, region, col in CITIES:
        d = st[slug]
        caja(s, x, y, 3.85, 0.26, f"● {nombre}", 14, col, bold=True)
        caja(s, x, y + 0.30, 3.85, 0.75,
             f"LST mediana {d['lst_mediana']:.1f} °C   ·   máx. (p98) {d['lst_p98']:.1f} °C\n"
             f"SUHI p98 {d['suhi_p98']:.1f} °C sobre el bosque", 10.5, GRIS)
        y += 1.18

    caja(s, x, y + 0.02, 3.85, 1.05,
         "El núcleo urbano aparece como una mancha continua por encima del bosque circundante en las tres "
         "ciudades. 2025 es fase ENSO neutral, así que el contraste no está inflado por El Niño.",
         10.5, TINTA)

    caja(s, 0.55, 7.08, 12.2, 0.30, FUENTE, 7, GRIS)

    prs.save(PPT)
    print(f"lamina anadida. total laminas: {len(prs.slides.__iter__.__self__._sldIdLst)}")


if __name__ == "__main__":
    main()
