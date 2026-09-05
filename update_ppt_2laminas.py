# -*- coding: utf-8 -*-
"""Actualiza el PPT de 2 laminas: figura SUHI vs eventos climaticos (datos vigentes),
cifras de tendencia recalculadas y pie de fuente de los datos en ambas laminas."""
import os, shutil, copy, csv
import numpy as np
from scipy import stats
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
PPT = os.path.join(ROOT, "reporte_ppt_2laminas_pucallpa_tarapoto_iquitos.pptx")
PNG = os.path.join(ROOT, "figuras_paper", "fig_ppt_suhi_eventos.png")

CIUDADES = [("TextBox 6", "pucallpa"), ("TextBox 7", "tarapoto"),
            ("TextBox 8", "iquitos")]

# Serie de la que salen las cifras. DEBE ser la misma que dibuja
# fig_ppt_suhi_eventos.py, o la lamina afirmaria una cosa y el grafico otra.
# Es la MapBiomas homogenea 1985-2025 (§9.1): la serie hibrida se retiro porque
# unir MapBiomas con Dynamic World mete un salto de fuente en 2016 que contamina
# la tendencia. SERIE_ALT es el otro analisis paralelo (DW, ventana 2016-2025),
# que se compara solo para avisar si difieren en significancia.
SERIE_CSV = "resumen_anual_mapbiomas.csv"
SERIE_ALT = "resumen_anual_dw.csv"   # el otro analisis paralelo, para el aviso


def _serie(ciudad, fn):
    """(anios, valores) de SUHI_A sobre anios publicables."""
    fp = os.path.join(ROOT, ciudad, fn)
    ys, vs = [], []
    if not os.path.isfile(fp):
        return ys, vs
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if (r.get("flag_calidad") or "").strip() != "publicable":
                continue
            v = r.get("SUHI_A_expansion_C")
            if v in (None, ""):
                continue
            ys.append(int(r["anio"])); vs.append(float(v))
    return ys, vs


def tendencia(ciudad, fn=SERIE_CSV):
    """Mann-Kendall + pendiente de Sen. Devuelve (sen, p, n) o (None, None, n).

    Se CALCULA del dato en cada corrida. Antes estaba escrita a mano en este
    fichero, de modo que al reprocesar las series la lamina seguia mostrando las
    cifras viejas sin que nada avisara: tras la migracion a MapBiomas C4 y la
    correccion del numerador impermeable, dos de las tres ciudades habian dejado
    de ser significativas y el PPT seguia afirmando que lo eran.
    """
    ys, vs = _serie(ciudad, fn)
    if len(ys) < 4:
        return None, None, len(ys)
    y, v = np.array(ys, dtype=float), np.array(vs, dtype=float)
    pend = [(v[j] - v[i]) / (y[j] - y[i])
            for i in range(len(y)) for j in range(i + 1, len(y)) if y[j] != y[i]]
    _tau, p = stats.kendalltau(y, v)
    return float(np.median(pend)), float(p), len(ys)


def _fmt(sen, p):
    if sen is None:
        return "serie insuficiente"
    marca = "" if p < 0.05 else "  n.s."
    return "%+.3f °C/año (p=%.3f)%s" % (sen, p, marca)


TREND, _res = {}, []
for _tb, _c in CIUDADES:
    _s, _p, _n = tendencia(_c)
    TREND[_tb] = _fmt(_s, _p)
    _res.append((_c, _s, _p, _n))
    _sa, _pa, _ = tendencia(_c, SERIE_ALT)
    if _s is not None and _sa is not None and (_p < 0.05) != (_pa < 0.05):
        print("  AVISO %s: %s da %+.3f (p=%.3f) y %s da %+.3f (p=%.3f) "
              "-> difieren en significancia (ver METODOLOGIA §9.1)"
              % (_c, SERIE_CSV, _s, _p, SERIE_ALT, _sa, _pa))

_sig = [c for c, s, p, _n in _res if s is not None and p < 0.05 and s > 0]
_pend = [s for _c, s, _p, _n in _res if s is not None]
if len(_sig) == len(_res):
    _cab = ("las tres ciudades calientan de forma sostenida y significativa "
            "(%+.3f a %+.3f °C/año; p<0.05), ~%.1f–%.1f °C en cuatro décadas. "
            % (min(_pend), max(_pend), 40 * min(_pend), 40 * max(_pend)))
elif _sig:
    _cab = ("la tendencia es significativa en %s (%s) y no alcanza significancia "
            "en las demás sobre esta serie. " % (
                " y ".join(c.replace("_", " ").title() for c in _sig),
                ", ".join("%+.3f °C/año" % s for c, s, p, _n in _res
                          if s is not None and p < 0.05)))
else:
    _cab = ("ninguna de las tres ciudades alcanza una tendencia significativa "
            "sobre esta serie. ")

LECTURA = (_cab + "Buena parte de los años más bajos "
           "coincide con pases tomados en condiciones frías o húmedas (franja inferior), no con caídas reales "
           "de la isla de calor; la fase ENSO no modula la señal (p=0.37).")

SUBTITULO = ("SUHI diurna (mediana urbano − mediana bosque) de Pucallpa, Tarapoto e Iquitos, cruzada con fases "
             "El Niño/La Niña (Índice ONI), sequías e inundaciones récord de la cuenca amazónica. "
             "Los círculos huecos marcan años de menor calidad (no publicables); 2025 es fase neutral.")

# Menciones del rango de la serie termica: se mueven de 2024 a 2025 a nivel de run,
# para no tocar el formato del texto que las rodea.
RANGO = [("1985–2024", "1985–2025")]

FUENTE_L2 = ("Fuente de los datos — LST diurna: Landsat 5 TM, 7 ETM+, 8 OLI/TIRS y 9 OLI-2/TIRS-2, "
             "Collection 2 Nivel 2 (bandas térmicas ST_B6 / ST_B10, 30 m) procesadas en Google Earth Engine  ·  "
             "Máscara urbana: MapBiomas Perú Colección 4 (clase 24) en TODOS los años 1985–2025, serie homogénea  ·  "
             "Bosque de referencia: Google Dynamic World V1 (TREES>0.7), fijo  ·  Fases El Niño / La Niña: Índice ONI v6, NOAA Climate Prediction Center "
             "(2025 verificado como fase neutral).")

FUENTE_L1 = ("Fuente de los datos — Compuestos de color real y superficie urbana: Landsat 5 TM, 7 ETM+, 8 OLI/TIRS "
             "y 9 OLI-2/TIRS-2, Collection 2 Nivel 2 (30 m), procesados en Google Earth Engine  ·  "
             "Superficie urbana: MapBiomas Perú Colección 4 (clase 24, 30 m), serie homogénea 1985–2025.")

GREY = RGBColor(0x57, 0x68, 0x6C)


def add_fuente(slide, text, top_in):
    # idempotente: quita la linea de fuente de una ejecucion anterior
    for shp in list(slide.shapes):
        if shp.has_text_frame and shp.text_frame.text.startswith("Fuente de los datos"):
            shp._element.getparent().remove(shp._element)
            print("  (linea de fuente previa reemplazada)")
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(top_in), Inches(12.2), Inches(0.30))
    tf = tb.text_frame
    tf.word_wrap = True
    r = tf.paragraphs[0].add_run()
    r.text = text
    r.font.size = Pt(7)
    r.font.name = "Calibri"
    r.font.color.rgb = GREY
    return tb


def main():
    bak = PPT.replace(".pptx", "_backup_2026-09-03.pptx")
    if not os.path.exists(bak):
        shutil.copy2(PPT, bak)
        print("backup:", bak)

    prs = Presentation(PPT)

    # -------------------------------------------------------------- lamina 2
    s = prs.slides[1]
    sh = {x.name: x for x in s.shapes}

    pic = sh["Picture 5"]
    _, rId = s.part.get_or_add_image_part(PNG)
    pic._element.blipFill.blip.rEmbed = rId
    print("figura reemplazada ->", os.path.basename(PNG))

    for name, txt in TREND.items():
        runs = sh[name].text_frame.paragraphs[0].runs
        runs[-1].text = txt                      # solo la cifra; conserva color/negrita
        print(name, "->", "".join(r.text for r in runs))

    sh["TextBox 9"].text_frame.paragraphs[0].runs[1].text = LECTURA
    sh["TextBox 4"].text_frame.paragraphs[0].runs[0].text = SUBTITULO
    sh["TextBox 9"].top = Inches(6.80)
    add_fuente(s, FUENTE_L2, 7.18)

    # -------------------------------------------------------------- lamina 1
    add_fuente(prs.slides[0], FUENTE_L1, 7.08)

    # ------------------------------------------------ rango de la serie 2025
    n = 0
    for sl in prs.slides:
        for shp in sl.shapes:
            if not shp.has_text_frame:
                continue
            for para in shp.text_frame.paragraphs:
                for run in para.runs:
                    for a, b in RANGO:
                        if a in run.text:
                            run.text = run.text.replace(a, b)
                            n += 1
    print(f"menciones del rango actualizadas a 2025: {n}")

    prs.save(PPT)
    print("guardado:", PPT)


if __name__ == "__main__":
    main()
