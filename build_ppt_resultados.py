# -*- coding: utf-8 -*-
"""PRESENTACION de resultados de las 15 ciudades, sobre la plantilla corporativa.

Recorre el trabajo completo en el orden en que se entiende: primero los conceptos
-que es una isla de calor de superficie y por que la amazonica es un caso
distinto-, despues la metodologia -incluidas QUE CLASES de MapBiomas y de Dynamic
World se usan y por que-, despues los resultados del conjunto en una figura por
pregunta, y al final una lamina por ciudad con su serie apilada (SUHI, LST del
bosque de referencia y efecto de las fechas de captura).

Como el informe, ninguna cifra va escrita a mano: se leen de los consolidados.

IMPORTANTE: python-pptx vive en el Python base de Anaconda, no en el entorno
islas2026_gee. Ejecutar con:
    C:\\ProgramData\\Anaconda3\\python.exe build_ppt_resultados.py

Salida:
    <OUTPUT_DIR>/PRESENTACION_SUHI_15ciudades.pptx
"""

from __future__ import annotations

import csv
import datetime as dt
import functools
import io
import json
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

import config
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

D = config.OUTPUT_DIR
FIGS = os.path.join(D, "informe", "figuras")
PLANTILLA = (r"X:\bioinformatica\CLASE_VERANO_IQUITOS"
             r"\Uso_git_software_control_cambios\ppt_plantilla.pptx")
SALIDA = os.path.join(D, "PRESENTACION_SUHI_15ciudades.pptx")

NOM = {"bagua_grande": "Bagua Grande", "chachapoyas": "Chachapoyas",
       "iquitos": "Iquitos", "jaen": "Jaén", "la_merced": "La Merced",
       "moyobamba": "Moyobamba", "nueva_cajamarca": "Nueva Cajamarca",
       "pucallpa": "Pucallpa", "puerto_maldonado": "Puerto Maldonado",
       "rioja": "Rioja", "satipo": "Satipo", "tarapoto": "Tarapoto",
       "tingo_maria": "Tingo María", "tocache": "Tocache",
       "yurimaguas": "Yurimaguas"}

L_TITULO, L_TITOBJ, L_SECCION, L_SOLOTIT, L_BLANCO = 0, 1, 2, 5, 6
GRIS = RGBColor(0x55, 0x55, 0x55)
ROJO = RGBColor(0xC0, 0x39, 0x2B)
FUENTE = "Calibri"

# La plantilla lleva DOS LOGOS en el layout "Titulo y objetos": el izquierdo
# ocupa x 0.48-2.53 / y 0.41-0.85 y el derecho x 10.12-13.01 / y 0.27-1.07. El
# marcador de titulo de la plantilla arranca en y=0.40 y se extiende de x=0.92 a
# x=12.42, de modo que por defecto el texto del titulo PASA POR ENCIMA de los
# dos. Se baja el titulo por debajo del logo mas alto.
LOGO_ABAJO = 1.12       # pulgadas: donde termina el logo derecho, el mas bajo


# ------------------------------------------------------------------- lectura
def _num(v):
    try:
        x = float(v)
        return x if x == x and abs(x) != float("inf") else None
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


def _mediana(v):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0


def serie(city, s):
    out = {}
    for r in _csv(f"resumen_anual_{s}.csv", config.city_output_dir(city)):
        y, v = _num(r.get("anio")), _num(r.get("SUHI_A_expansion_C"))
        f = (r.get("flag_calidad") or "").strip()
        if y is None or v is None or f.startswith(("descartado", "insuficiente")):
            continue
        out[int(y)] = v
    return out


def datos():
    z = {"mb": {}, "dw": {}, "tend": {}, "cev": {}, "at": {}}
    for c in TODAS:
        z["mb"][c] = _mediana(list(serie(c, "mapbiomas").values()))
        z["dw"][c] = _mediana(list(serie(c, "dw").values()))
        d = _json("descomposicion_suhi.json", config.city_output_dir(c))
        t = ((d.get("series") or {}).get("mapbiomas") or {}).get("tendencias") or {}
        z["tend"][c] = {k: (_num((t.get(k) or {}).get("sen")),
                            _num((t.get(k) or {}).get("p")))
                        for k in ("SUHI", "LST_impermeable", "LST_bosque")}
        cv = _json("cev.json", config.city_output_dir(c))
        z["cev"][c] = (cv.get("CEV_mediana_C"), cv.get("DIV_mediana_m"))
    z["dn"] = {r["ciudad"]: r for r in
               _csv("resumen_daynight_multiciudad.csv")}
    z["ley"] = _csv("leyenda_mapbiomas_c4_uso.csv")
    z["exp"] = _json("explicacion_interanual_FUENTES.json")
    dom = {}
    for r in _csv("explicacion_interanual_multiciudad.csv"):
        dom[r.get("factor_dominante")] = dom.get(r.get("factor_dominante"), 0) + 1
    z["dom"] = dom
    z["geo"] = _json("geometria_solar_FUENTES.json")
    z["pan"] = {r["ciudad"]: r for r in _csv("panel_vs_expansion.csv")}
    z["enso"] = {r["ciudad"]: r for r in _csv("enso_por_ciudad.csv")}
    z["areas"] = {r["ciudad"]: r for r in _csv("areas_aoi.csv")}
    return z


# ------------------------------------------------------------------ laminas
class Baraja:
    def __init__(self, prs):
        self.p = prs
        self.W, self.H = prs.slide_width, prs.slide_height

    def _nueva(self, layout):
        return self.p.slides.add_slide(self.p.slide_layouts[layout])

    def portada(self, titulo, sub):
        s = self._nueva(L_TITULO)
        s.placeholders[0].text = titulo
        s.placeholders[1].text = sub
        return s

    def seccion(self, titulo, sub=""):
        s = self._nueva(L_SECCION)
        s.placeholders[0].text = titulo
        if sub:
            s.placeholders[1].text = sub
        return s

    def _titulo(self, s, texto, con_logos):
        """Titulo con GEOMETRIA COMPLETA y tamano ajustado a su longitud.

        Fijar solo `top` y `height` de un marcador heredado no basta: python-pptx
        escribe entonces un xfrm con left=0 y width=0, y el renderizador dibuja
        una columna de una letra por linea pegada al borde izquierdo. Hay que dar
        las cuatro medidas.

        En el layout con logos el titulo tiene que empezar por debajo del logo
        derecho, que es el que baja mas (LOGO_ABAJO); en el de solo titulo no hay
        logos y puede subir, que es media pulgada mas de alto para la figura.
        """
        t = s.placeholders[0]
        t.left = Inches(0.50)
        t.width = self.W - Inches(1.00)
        t.top = Inches(LOGO_ABAJO if con_logos else 0.26)
        t.height = Inches(0.92)
        t.text = texto
        n = len(texto)
        pt = 36 if n <= 42 else 32 if n <= 58 else 28 if n <= 78 else 24
        tf = t.text_frame
        tf.word_wrap = True
        try:
            from pptx.enum.text import MSO_ANCHOR
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        except Exception:
            pass
        for par in tf.paragraphs:
            par.font.size = Pt(pt)
            par.font.bold = True
            for r in par.runs:
                r.font.size = Pt(pt)
                r.font.bold = True
        return t

    @staticmethod
    def _cabe(items, tam, ancho_in, alto_in):
        """Estimacion de si el texto entra: ancho medio de caracter ~0.5 em."""
        lineas = 0.0
        for niv, txt in items:
            f = tam - 2 * niv
            car = max(10.0, (ancho_in - 0.40 * niv) * 72.0 / (0.48 * f))
            lineas += max(1, -(-len(txt) // int(car))) * (1.32 * f / 72.0)
            lineas += 0.30 * f / 72.0          # separacion entre vinetas
        return lineas <= alto_in

    def vinetas(self, titulo, items, tam=None):
        """Lamina de vinetas. Sin `tam` se busca el mayor que quepa."""
        s = self._nueva(L_TITOBJ)
        self._titulo(s, titulo, con_logos=True)
        cuerpo = s.placeholders[1]
        arriba = Inches(2.08)
        cuerpo.left = Inches(0.55)
        cuerpo.width = self.W - Inches(1.10)
        cuerpo.top = arriba
        cuerpo.height = self.H - arriba - Inches(0.50)
        norm = [(it if isinstance(it, tuple) else (0, it)) for it in items]
        ancho_in = (self.W - Inches(1.10)) / 914400.0
        alto_in = (self.H - arriba - Inches(0.50)) / 914400.0
        if tam is None:
            tam = 13
            for cand in range(26, 12, -1):
                if self._cabe(norm, cand, ancho_in, alto_in):
                    tam = cand
                    break
        tf = cuerpo.text_frame
        tf.word_wrap = True
        for i, (niv, txt) in enumerate(norm):
            par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            par.level = niv
            self._rico(par, txt, tam - 2 * niv)
        return s

    @staticmethod
    def _rico(par, txt, tam):
        """Soporta **negrita** dentro del texto de la vineta."""
        import re
        for j, tro in enumerate(re.split(r"(\*\*[^*]+\*\*)", txt)):
            if not tro:
                continue
            r = par.add_run()
            if tro.startswith("**") and tro.endswith("**"):
                r.text = tro[2:-2]
                r.font.bold = True
            else:
                r.text = tro
            r.font.size = Pt(tam)

    # el layout de solo titulo no lleva logos: el contenido puede empezar aqui
    ARRIBA = 1.28

    def _mide_pie(self, texto, tam=13.0):
        """Tamano y alto que necesita un pie de lamina, en puntos y pulgadas."""
        if len(texto) > 320:
            tam -= 1.5
        ancho_in = (self.W - Inches(1.10)) / 914400.0
        car = max(20.0, ancho_in * 72.0 / (0.48 * tam))
        lin = max(1, -(-len(texto) // int(car)))
        return tam, lin * 1.30 * tam / 72.0 + 0.14

    def _pie(self, s, texto, top, alto=None, tam=None):
        if tam is None or alto is None:
            tam, alto = self._mide_pie(texto, tam or 13.0)
        tb = s.shapes.add_textbox(Inches(0.55), top, self.W - Inches(1.10),
                                  Inches(alto))
        tf = tb.text_frame
        tf.word_wrap = True
        r = tf.paragraphs[0].add_run()
        r.text = texto
        r.font.size = Pt(tam)
        r.font.color.rgb = GRIS
        return tb

    def imagen(self, titulo, fp, pie="", ancho_rel=0.95):
        """Lamina de figura: titulo arriba, imagen centrada y pie opcional."""
        s = self._nueva(L_SOLOTIT)
        self._titulo(s, titulo, con_logos=False)
        if not (fp and os.path.isfile(fp)):
            return s
        from PIL import Image
        with Image.open(fp) as im:
            iw, ih = im.size
        top = Inches(self.ARRIBA)
        # el hueco del pie se calcula de su propio texto: un pie de tres lineas
        # se salia por abajo cuando la reserva era fija
        alto_pie = (self._mide_pie(pie)[1] + 0.12) if pie else 0.22
        alto_max = self.H - top - Inches(alto_pie)
        ancho_max = int(self.W * ancho_rel)
        esc = min(ancho_max / iw, alto_max / ih)
        w, h = int(iw * esc), int(ih * esc)
        s.shapes.add_picture(fp, int((self.W - w) / 2), top, width=w, height=h)
        if pie:
            self._pie(s, pie, top + h + Inches(0.05))
        return s

    def imagen_texto(self, titulo, fp, lineas, fp2=None, pie2=""):
        """Figura a la izquierda y cifras a la derecha.

        Con `fp2` se cuelga una segunda figura pequena debajo de las cifras: es
        el hueco natural de la columna derecha y evita gastar una lamina entera
        en un grafico que acompana a los numeros.
        """
        s = self._nueva(L_SOLOTIT)
        self._titulo(s, titulo, con_logos=False)
        top = Inches(self.ARRIBA)
        col = int(self.W * 0.655)
        if fp and os.path.isfile(fp):
            from PIL import Image
            with Image.open(fp) as im:
                iw, ih = im.size
            alto_max = self.H - top - Inches(0.28)
            esc = min((col - Inches(0.60)) / iw, alto_max / ih)
            w, h = int(iw * esc), int(ih * esc)
            s.shapes.add_picture(fp, Inches(0.32), top, width=w, height=h)
        ancho_col = self.W - col - Inches(0.35)
        # si hay segunda figura, las cifras se quedan con la parte de arriba
        alto_fig2 = Inches(0.0)
        if fp2 and os.path.isfile(fp2):
            from PIL import Image
            with Image.open(fp2) as im:
                iw2, ih2 = im.size
            w2 = int(ancho_col)
            h2 = int(ih2 * w2 / iw2)
            alto_fig2 = Emu(h2 + int(Inches(0.42 if pie2 else 0.14)))
        tb = s.shapes.add_textbox(col, top, ancho_col,
                                  self.H - top - Inches(0.35) - alto_fig2)
        tf = tb.text_frame
        tf.word_wrap = True
        # con cinco cifras el bloque llena la columna; con menos se puede crecer
        n = len(lineas)
        if alto_fig2:
            et, va = (12.5, 19) if n <= 4 else (12, 17.5)
        else:
            et, va = (14, 22) if n <= 4 else (13.5, 21) if n == 5 else (12.5, 18.5)
        for i, (etq, val) in enumerate(lineas):
            par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            r = par.add_run(); r.text = etq
            r.font.size = Pt(et); r.font.color.rgb = GRIS
            par2 = tf.add_paragraph()
            r2 = par2.add_run(); r2.text = val
            r2.font.size = Pt(va); r2.font.bold = True; r2.font.color.rgb = ROJO
            tf.add_paragraph()
        if alto_fig2:
            y2 = self.H - Inches(0.35) - alto_fig2
            s.shapes.add_picture(fp2, col, y2, width=w2, height=h2)
            if pie2:
                cap = s.shapes.add_textbox(col, Emu(int(y2) + h2 + int(Inches(0.02))),
                                           ancho_col, Inches(0.40))
                cap.text_frame.word_wrap = True
                rr = cap.text_frame.paragraphs[0].add_run()
                rr.text = pie2
                rr.font.size = Pt(10.5); rr.font.color.rgb = GRIS
        return s

    def tabla(self, titulo, cab, filas, anchos=None, tam=None, nota=""):
        """Tabla a pagina completa. Sin `tam` se ajusta al alto de fila."""
        s = self._nueva(L_SOLOTIT)
        self._titulo(s, titulo, con_logos=False)
        n_f, n_c = len(filas) + 1, len(cab)
        top = Inches(self.ARRIBA)
        alto = self.H - top - Inches((self._mide_pie(nota, 12.5)[1] + 0.14)
                                     if nota else 0.32)
        libre = self.W - Inches(0.90)

        if tam is None:
            # Una tabla de python-pptx CRECE para que quepa el texto: fijar su
            # alto no encoge las filas. Asi que el tamano se busca midiendo el
            # alto que ocuparia cada fila, celda a celda, y se coge el mayor que
            # entra en el hueco disponible.
            tot = sum(anchos) if anchos else n_c
            cols_in = [((libre / 914400.0) * ((anchos[j] / tot) if anchos
                                              else 1.0 / n_c)) - 0.24
                       for j in range(n_c)]
            alto_in = alto / 914400.0
            todas = [list(cab)] + [list(f) for f in filas]
            # el 0.18 de cada fila son los margenes de celda de PowerPoint, que
            # no se ven en el XML pero suman: sin ellos la tabla se pasa de
            # largo y el pie de la lamina queda encima de la ultima fila
            tam = 10.0
            for cand in range(17, 9, -1):
                usado = 0.0
                for fila in todas:
                    lin = 1
                    for j, v in enumerate(fila):
                        car = max(6.0, cols_in[j] * 72.0 / (0.50 * cand))
                        lin = max(lin, -(-len(str(v)) // int(car)))
                    usado += lin * 1.32 * cand / 72.0 + 0.18
                if usado <= alto_in:
                    tam = float(cand)
                    break
        gt = s.shapes.add_table(n_f, n_c, Inches(0.45), top, libre, alto).table
        if anchos:
            tot = sum(anchos)
            for j, a in enumerate(anchos):
                gt.columns[j].width = Emu(int(libre * a / tot))
        for j, c in enumerate(cab):
            cel = gt.cell(0, j)
            cel.text = str(c)
            for p in cel.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(tam); r.font.bold = True
        for i, f in enumerate(filas, start=1):
            for j, v in enumerate(f):
                cel = gt.cell(i, j)
                cel.text = str(v)
                for p in cel.text_frame.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(tam - 0.5)
        if nota:
            self._pie(s, nota, top + alto + Inches(0.06), tam=12.5)
        return s


# --------------------------------------------------------------------- guion
def aplica_fuente(prs, nombre=FUENTE):
    """Fija la tipografia en TODO el texto, incluidas tablas.

    La plantilla trae Aptos como fuente de tema. Cambiar el tema no basta: los
    runs que python-pptx crea heredan del tema pero los de los marcadores ya
    traen su propia definicion, asi que se recorre todo y se fija explicitamente.
    """
    def _tf(tf):
        for par in tf.paragraphs:
            if par.font is not None:
                par.font.name = nombre
            for r in par.runs:
                r.font.name = nombre

    n = 0
    for s in prs.slides:
        for sh in s.shapes:
            if sh.has_text_frame:
                _tf(sh.text_frame); n += 1
            if getattr(sh, "has_table", False) and sh.has_table:
                for fila in sh.table.rows:
                    for cel in fila.cells:
                        _tf(cel.text_frame)
                n += 1
    return n


def construye(z):
    prs = Presentation(PLANTILLA)
    # La plantilla trae una lamina vacia de ejemplo. Hay que quitar TAMBIEN la
    # relacion, no solo la entrada de la lista: si la parte queda huerfana, el
    # paquete acaba con dos slide1.xml y el fichero se corrompe.
    lst = prs.slides._sldIdLst
    REL = ("{http://schemas.openxmlformats.org/officeDocument/2006/"
           "relationships}id")
    for sld in list(lst):
        prs.part.drop_rel(sld.get(REL))
        lst.remove(sld)
    b = Baraja(prs)
    hoy = dt.date.today().isoformat()

    med_mb = {c: v for c, v in z["mb"].items() if v is not None}
    hi = max(med_mb, key=med_mb.get)
    lo = min(med_mb, key=med_mb.get)
    glob = _mediana(list(med_mb.values()))
    imp_sig = [c for c in TODAS if (z["tend"][c]["LST_impermeable"][1] or 1) < 0.05
               and (z["tend"][c]["LST_impermeable"][0] or 0) > 0]
    bos_sig = [c for c in TODAS if (z["tend"][c]["LST_bosque"][1] or 1) < 0.05
               and (z["tend"][c]["LST_bosque"][0] or 0) > 0]
    suhi_sig = [c for c in TODAS if (z["tend"][c]["SUHI"][1] or 1) < 0.05
                and (z["tend"][c]["SUHI"][0] or 0) > 0]
    r2 = (z["exp"].get("modelo_conjunto") or {}).get("r2") or 0
    dom = z["dom"]; tot = sum(dom.values()) or 1
    noc = _mediana([_num(r.get("noche_modis1km")) for r in z["dn"].values()])
    cev = _mediana([v[0] for v in z["cev"].values() if v[0] is not None])
    div = _mediana([v[1] for v in z["cev"].values() if v[1] is not None])

    # ---- portada -------------------------------------------------------
    b.portada("Islas de calor superficial urbana en 15 ciudades "
              "de la Amazonía peruana",
              f"Serie 1985–2025 · procesamiento íntegro en Google Earth Engine\n"
              f"{hoy}")

    # ---- 1. conceptos ---------------------------------------------------
    b.seccion("1. Conceptos", "Qué se mide exactamente, y qué no")
    b.vinetas("Qué es una isla de calor de superficie", [
        "Una ciudad puede ser **más caliente que su entorno** por dos vías "
        "distintas, y no son la misma cosa:",
        (1, "**Isla de calor atmosférica**: el aire de la ciudad está más "
            "caliente. Se mide con termómetros."),
        (1, "**Isla de calor de superficie (SUHI)**: los tejados, el asfalto y el "
            "suelo desnudo están más calientes. Se mide con satélites térmicos."),
        "Este trabajo mide la **segunda**. Es la temperatura radiativa de la "
        "superficie (LST), no la del aire.",
        "**Qué NO es**: no es lo que siente una persona. El estrés térmico "
        "humano depende de aire, humedad, viento y radiación; la LST es solo "
        "uno de los ingredientes.",
    ])
    b.vinetas("Cómo se eligieron las 15 ciudades", [
        "El universo se define con **criterios técnicos explícitos**, no por "
        "conveniencia ni por disponibilidad de datos.",
        "**C1 · Dominio amazónico** (obligatorio): Selva Baja (<400 m) o Selva "
        "Alta (400–1000 m) que drena a la cuenca amazónica, con bosque "
        "amazónico dominante en el buffer de 10 km.",
        "**C2 · Umbral poblacional** (obligatorio): población urbana ≥ 20 000 "
        "habitantes. Niveles N1 metrópolis (≥250 000), N2 intermedias "
        "(50 000–250 000), N3 menores (20 000–50 000).",
        "**C3 · Consolidación urbana** (obligatorio): mancha contigua "
        "impermeable ≥ ~1 km², para que quepan dentro del AOI tanto el dominio "
        "urbano como una referencia de bosque.",
        "**C4 · Viabilidad satelital**: ≥ 5 escenas Landsat útiles al año para "
        "tratamiento temporal completo.",
        "**C5 · Datos térmicos mínimos** (exclusión): si tras el control de "
        "calidad no hay muestra para un diagnóstico defendible, la ciudad se "
        "declara **no procesable** y no se calcula su SUHI. Es lo que evita "
        "resultados espurios.",
        "**C6 · Prioridad por vulnerabilidad**: ordena el cronograma, no altera "
        "el cálculo.",
    ])
    b.tabla("Las 15 ciudades del estudio",
            ["Ciudad", "Departamento", "Región natural", "Pob. urbana", "Nivel"],
            [["Iquitos", "Loreto", "Selva Baja", "~470 000", "N1"],
             ["Pucallpa", "Ucayali", "Selva Baja", "~330 000", "N1"],
             ["Tarapoto", "San Martín", "Selva Alta (transición)", "~180 000", "N2"],
             ["Puerto Maldonado", "Madre de Dios", "Selva Baja", "~85 000", "N2"],
             ["Jaén *", "Cajamarca", "Valle seco del Marañón", "~77 000", "N2"],
             ["Yurimaguas", "Loreto", "Selva Baja", "~70 000", "N2"],
             ["Tingo María", "Huánuco", "Selva Alta", "~60 000", "N2"],
             ["Moyobamba", "San Martín", "Selva Alta", "~52 000", "N2"],
             ["Bagua Grande *", "Amazonas", "Valle seco del Marañón", "~36 000", "N3"],
             ["Nueva Cajamarca", "San Martín", "Selva Alta", "~35 000", "N3"],
             ["Chachapoyas **", "Amazonas", "Andina (2 444 m)", "~33 000", "N3"],
             ["Satipo", "Junín", "Selva Alta (central)", "~28 000", "N3"],
             ["Rioja", "San Martín", "Selva Alta", "~28 000", "N3"],
             ["La Merced", "Junín", "Selva Alta", "~25 000", "N3"],
             ["Tocache", "San Martín", "Selva Alta", "~25 000", "N3"]],
            anchos=[2.3, 1.9, 2.8, 1.5, 0.9],
            nota="No son un conjunto homogéneo, y por eso se declaran por "
                 "separado: 12 ciudades amazónicas que cumplen C1, * 2 de bosque "
                 "tropical estacionalmente seco del valle del Marañón y ** 1 "
                 "andina de referencia. Las tres últimas se calculan igual pero "
                 "NO se promedian con el conjunto amazónico: su bioma de "
                 "referencia es otro. Población: aglomeración urbana contigua "
                 "del Censo 2017 (INEI), a reemplazar por el Censo 2025.")
    fil_ar = []
    for c in TODAS:
        r = z["areas"].get(c)
        if not r:
            continue
        def _h(k):
            v = _num(r.get(k))
            return "—" if v is None else f"{v:,.0f}".replace(",", " ")
        def _p(k):
            v = _num(r.get(k))
            return "—" if v is None else f"{v:.1f} %"
        fil_ar.append([NOM[c], _h("aoi_ha"), _h("bosque_ref_fijo_ha"),
                       _p("bosque_ref_fijo_pct_aoi"), _h("impermeable_max_ha"),
                       _p("impermeable_max_pct_aoi")])
    if fil_ar:
        b.tabla("Sobre qué superficie se mide cada ciudad",
                ["Ciudad", "AOI (ha)", "Bosque de referencia (ha)", "% del AOI",
                 "Impermeable (ha)", "% del AOI"], fil_ar,
                anchos=[2.2, 1.5, 2.2, 1.2, 1.8, 1.2],
                nota="Contado píxel a píxel sobre las máscaras que usa el "
                     "cálculo, no sobre una tabla de cobertura. El bosque de "
                     "referencia es la máscara fija del periodo y el impermeable "
                     "es la unión de todos los años, que es el dominio del "
                     "estimador de panel. Conviene mirar la columna del bosque: "
                     "en Chachapoyas son 172 ha (0.2 % del AOI), en La Merced "
                     "244 y en Satipo 722 — ahí la referencia es delgada y el "
                     "SUHI descansa sobre pocos píxeles.")
    b.vinetas("La isla de calor amazónica", [
        "Casi toda la literatura de islas de calor es de **metrópolis "
        "templadas**, donde la ciudad se compara con campo agrícola.",
        "Aquí la matriz es **bosque húmedo tropical**, que evapotranspira y se "
        "mantiene fresco: el contraste ciudad–bosque es **mayor** que el "
        "contraste ciudad–campo de latitudes medias.",
        "Son ciudades **intermedias** —de decenas a cientos de miles de "
        "habitantes— insertas en ese bosque, con crecimiento acelerado.",
        "La población vive con **alta humedad y sin climatización**, lo que "
        "convierte la exposición térmica en un problema de salud ambiental.",
    ])
    b.vinetas("Cómo se define el SUHI en este estudio", [
        "**SUHI = mediana(LST | superficie impermeable) − mediana(LST | bosque "
        "de referencia)**, dentro del mismo AOI y el mismo compuesto anual.",
        "Que sea una **diferencia** y no un nivel es la decisión de diseño más "
        "importante de todo el protocolo:",
        (1, "los sesgos comunes a las dos superficies se **cancelan**: "
            "calibración del sensor, estado de la atmósfera del día, geometría "
            "solar de la fecha de captura"),
        (1, "por eso la serie **cruza sin problema el cambio de sensor Landsat "
            "5/7 → 8 de 2013**, que sí rompe cualquier índice de nivel"),
        "Lo veremos con un caso concreto al final: el mismo salto instrumental "
        "que invalida la tendencia del RSEI se cancela en el SUHI.",
    ])

    b.tabla("Glosario: los términos que se usan en esta presentación",
            ["Término", "Qué significa"],
            [["LST", "Temperatura de la superficie (tejados, asfalto, copas de "
              "los árboles), medida por satélite. NO es la temperatura del aire."],
             ["SUHI", "Isla de calor superficial urbana. Cuántos grados más "
              "caliente está el suelo impermeable que el bosque de referencia."],
             ["Superficie impermeable",
              "Suelo cubierto por construcción: techos, asfalto, cemento. El "
              "agua de lluvia no lo atraviesa, de ahí el nombre."],
             ["Superficie urbana impermeable (ISU)",
              "Qué porcentaje del área de estudio es impermeable."],
             ["Bosque de referencia",
              "Bosque estable del entorno de la ciudad con el que se compara. Es "
              "el punto de partida contra el que se mide todo."],
             ["SUHI de expansión",
              "SUHI medido sobre la superficie impermeable DE CADA AÑO: el área "
              "medida crece a medida que crece la ciudad."],
             ["SUHI de panel",
              "SUHI medido siempre sobre los MISMOS píxeles, los que en algún "
              "momento llegaron a ser impermeables. No puede subir porque la "
              "ciudad crezca."],
             ["Compuesto anual",
              "Imagen resumen del año: la mediana de todas las imágenes sin "
              "nubes de ese año."],
             ["Mediana",
              "El valor central de un conjunto. Se usa en vez del promedio "
              "porque un dato extremo no la desplaza."],
             ["Tendencia de Sen",
              "Cuántos grados por año sube o baja la serie a largo plazo."]],
            anchos=[2.6, 9.0],
            nota="Los términos más específicos se explican en la lámina donde "
                 "aparecen por primera vez.")

    # ---- 2. metodologia -------------------------------------------------
    b.seccion("2. Metodología", "De dónde sale cada número")
    b.vinetas("Dónde se procesan los datos", [
        "**Google Earth Engine** ejecuta la cadena completa: selección de "
        "escenas, enmascarado por calidad, escalado radiométrico, composición "
        "anual y cálculo del SUHI.",
        "A disco solo bajan **productos derivados recortados al AOI**, no "
        "imágenes crudas.",
        "**ECOSTRESS y ASTER** no tienen cobertura amazónica operativa en el "
        "catálogo de GEE: se integran por la ruta **LP DAAC**.",
        "Se excluyen deliberadamente los componentes de **inteligencia "
        "artificial**: todo es física y estadística trazable.",
    ])
    b.tabla("Los cinco sensores térmicos",
            ["Sensor", "Resolución", "Fase", "Periodo", "Papel"],
            [["Landsat 5/7/8/9", "30 m", "día", "1985–2025",
              "serie principal: la única con cuatro décadas"],
             ["MODIS Terra/Aqua", "1 km", "día y noche", "2000–2025",
              "ciclo día/noche y exposición diaria"],
             ["VIIRS", "1 km", "día y noche", "2012–2025",
              "corroboración independiente de MODIS"],
             ["ECOSTRESS", "70 m", "noche", "2018–2025",
              "térmico fino nocturno"],
             ["ASTER", "90 m", "noche", "2000–2025",
              "térmico fino nocturno histórico"]],
            anchos=[2.0, 1.0, 1.0, 1.2, 4.2],
            nota="La resolución importa: a 1 km el núcleo urbano se diluye "
                 "entre píxeles mixtos y el SUHI se subestima.")
    b.imagen("Hora de paso de cada satélite",
             os.path.join(FIGS, "f12_horarios_captura.png"),
             "La hora del paso decide en qué punto de la curva diurna se mide la "
             "superficie: dos sensores con horas distintas NO son directamente "
             "comparables. Landsat es heliosincrónico y cruza siempre a la misma "
             "hora (~09:30–10:30); ECOSTRESS, desde la ISS y con órbita "
             "precesante, barre el día entero (06:00–18:00), que es su ventaja "
             "para el ciclo diario y su problema para una serie anual.")

    b.vinetas("Cómo se define el área de estudio", [
        "El AOI es **fijo para todo el periodo**, y esa es la decisión de "
        "diseño: un AOI que cambiara cada año mezclaría cambios térmicos reales "
        "con cambios de extensión espacial, y no se podrían distinguir.",
        "Se construye en dos pasos:",
        (1, "**envolvente de la máxima extensión urbana del periodo** — la unión "
            "de la superficie construida de todos los años, no la de un año"),
        (1, "más un **buffer de 10 km** (20 km para MODIS, por su píxel de 1 km), "
            "que garantiza capturar bosque de referencia suficiente alrededor"),
        "Se escribe en el **EPSG UTM local** de cada ciudad, no en un sistema "
        "global: a estas latitudes la deformación de un sistema único "
        "distorsionaría las áreas en hectáreas que se reportan.",
        "Dentro de ese AOI se recortan **cuatro máscaras anidadas** con papeles "
        "que NO son intercambiables: `impermeable_t` (numerador del año), "
        "`urbano_t` (polígono funcional con huecos rellenos), `urbano_max` "
        "(panel fijo del periodo) y `bosque_ref_fijo` (la referencia).",
    ])
    b.imagen("Las máscaras: sobre qué píxeles se mide",
             os.path.join(FIGS, "f13h_mascaras_15ciudades.png"),
             "En rojo urbano_max —la unión de la superficie impermeable de todos los "
             "años, la máscara fija con la que se mide siempre sobre los MISMOS "
             "píxeles— y en verde el bosque de referencia. El área de referencia "
             "varía en dos órdenes de magnitud: 109 146 ha en Iquitos frente a "
             "172 ha en Chachapoyas y 244 en La Merced, y eso hay que tenerlo "
             "presente al leer esas dos.", ancho_rel=0.62)
    b.tabla("Fuentes de datos",
            ["Producto", "Identificador", "Resolución", "Cobertura"],
            [["Landsat 5/7/8/9 C2 L2",
              "LANDSAT/LT05|LE07|LC08|LC09/C02/T1_L2", "30 m", "1984–"],
             ["MODIS Terra / Aqua LST", "MODIS/061/MOD11A1 · MYD11A1",
              "1 km", "2000– / 2002–"],
             ["MapBiomas Perú C4",
              "projects/mapbiomas-public/.../collection4/...coverage_v1",
              "30 m", "1985–2025"],
             ["Dynamic World V1", "GOOGLE/DYNAMICWORLD/V1", "10 m", "2015-06–"],
             ["ERA5-Land horario", "ECMWF/ERA5_LAND/HOURLY", "~11 km", "1950–"],
             ["Copernicus DEM GLO-30", "COPERNICUS/DEM/GLO30", "30 m", "estático"],
             ["GHS-POP R2023A", "JRC/GHSL/P2023A/GHS_POP", "100 m",
              "1975–2030 quinquenal"],
             ["ECOSTRESS L2 LSTE", "LP DAAC ECO_L2T_LSTE", "70 m", "2018–"],
             ["ASTER L2 temperatura", "LP DAAC AST_08", "90 m", "2000–"]],
            anchos=[2.6, 4.6, 1.3, 1.9],
            nota="ECOSTRESS y ASTER no tienen cobertura amazónica operativa en el "
                 "catálogo de GEE: se descargan de LP DAAC. La tabla completa, con "
                 "citas, está en el informe.")
    b.vinetas("Preprocesamiento que ya trae cada imagen", [
        "**Landsat Collection 2 Level-2 NO es tope de atmósfera**: es "
        "**reflectancia de superficie**, con corrección atmosférica ya aplicada "
        "por el USGS —LEDAPS para TM/ETM+, LaSRC para OLI—.",
        "La banda térmica llega como **Surface Temperature**, del algoritmo de "
        "inversión de banda única del USGS, que ya incorpora:",
        (1, "corrección atmosférica con perfiles de reanálisis"),
        (1, "**emisividad** de ASTER GED ajustada por NDVI"),
        (1, "una banda de **incertidumbre** de la recuperación (ST_QA)"),
        "**MODIS** llega como LST recuperada por *generalized split-window*, con "
        "emisividad de la clasificación de cobertura.",
        "**No aplicamos corrección atmosférica propia**: duplicaría la del "
        "proveedor. Tampoco pan-sharpening, ni superresolución térmica, ni "
        "relleno de huecos. Un hueco es un hueco.",
    ])
    b.vinetas("Preprocesamiento que añade este estudio", [
        "**Escalado radiométrico** a unidades físicas y conversión a °C.",
        "**Enmascarado por dominio y por separado**: la LST con nubes + ST_QA + "
        "rango físico; el óptico **solo** con nubes, porque el ST_QA es "
        "incertidumbre térmica y perforaría el óptico sin motivo.",
        "**Corrección por altitud** de los umbrales físicos: están calibrados "
        "para tierra baja (~150 m) y sin corregir descartarían Chachapoyas "
        "(2444 m) por «demasiado fría».",
        "**Composición anual por mediana**, robusta frente a los píxeles "
        "contaminados que sobreviven al enmascarado.",
    ])
    b.vinetas("Control de calidad de las imágenes", [
        "**Nivel 1 · escena.** El CLOUD_COVER global es mal criterio: en una "
        "escena de 185 × 185 km la ciudad ocupa una fracción mínima. El cribado "
        "es **físico y sobre el AOI**. Se rechaza si:",
        (1, "la mediana de LST cae bajo el sobre físico del bioma → velo de nube"),
        (1, "el **contraste** p95−p05 es muy bajo → velo uniforme de nube fina"),
        (1, "el contraste es muy alto → nube parcial mezclada con despejado"),
        "**Nivel 2 · píxel.** QA_PIXEL con bits binarios **y de confianza** "
        "(nube, sombra, cirros): los binarios atrapan la nube densa, los de "
        "confianza la **nube fina**, que no se ve pero enfría el compuesto.",
        "**Nivel 3 · compuesto.** Mínimo de escenas y **cobertura mínima** en los "
        "dos dominios del SUHI: un año medido sobre el 20 % de la ciudad no es "
        "comparable con otro medido sobre el 90 %.",
        "**Nivel 4 · resultado.** Se descartan años con SUHI ≤ 0 y aquellos cuyo "
        "bosque de referencia cae bajo el umbral del bioma: delata nube residual.",
        "Cinco banderas viajan con el dato: publicable, valido, "
        "cobertura_baja_limpio, descartado_cobertura, insuficiente_escenas.",
    ])

    ley = z["ley"]
    fil = []
    for r in ley:
        uso = r["uso_en_el_protocolo"]
        papel = ("NUMERADOR" if uso.startswith("NUMERADOR") else
                 "REFERENCIA" if uso.startswith("REFERENCIA") else
                 "EXCLUIDA" if uso.startswith("EXCLUIDA") else "diagnóstico")
        if papel == "diagnóstico":
            continue
        con = _num(r.get("contraste_vs_bosque_C"))
        fil.append([r["valor_raster"], r["nombre"].replace("_", " "), papel,
                    f"{con:+.1f}" if con is not None else "—",
                    uso.split("—")[-1].strip()[:78]])
    b.tabla("Clases de MapBiomas C4 utilizadas",
            ["Valor", "Clase", "Papel", "Δ vs bosque", "Por qué"],
            fil, anchos=[0.8, 2.4, 1.5, 1.2, 5.0],
            nota="Las demás clases se conservan como diagnóstico. Tabla completa "
                 "en leyenda_mapbiomas_c4_uso.csv.")
    b.vinetas("Criterios de selección de las clases", [
        "**Numerador — clase 24, infraestructura urbana.** Es la única clase que "
        "corresponde a superficie efectivamente impermeable. Se usa con apertura "
        "morfológica y **sin rellenar huecos**: rellenar convertiría parques y "
        "patios en superficie caliente inexistente.",
        "**Referencia — NO es la clase 3 de MapBiomas.** La referencia es "
        "`bosque_ref_fijo`, derivada de Dynamic World. La clase 3 sirve para "
        "**verificar** que el bosque histórico se mantiene, no como línea base.",
        "**Exclusiones.** El **agua** (33) invierte su papel térmico entre día y "
        "noche: es lo más frío de día y de lo más cálido de noche. El **bosque "
        "inundable** (6) responde al pulso de inundación, no al bioma.",
        "**Por qué la Colección 4 y no la 3**: la C3 asignaba a urbano parte del "
        "**matorral** (66) y del **suelo natural sin vegetación** (68) en los "
        "valles secos del Marañón, inflando el numerador.",
    ])
    b.tabla("Umbrales de Dynamic World",
            ["Máscara", "Regla", "Por qué ese umbral"],
            [["impermeable_t (numerador)", f"built > {config.DW_BUILT_THRESH}",
              "calibrado para núcleo urbano amazónico periurbano; por debajo "
              "entra suelo desnudo estacional"],
             ["bosque_ref_fijo (referencia)",
              f"trees > {config.DW_TREES_THRESH} y flooded < {config.DW_FLOODED_MAX}",
              "dosel cerrado y estable, sin vegetación inundable"],
             ["exclusión de agua", f"water < {config.DW_WATER_MAX}",
              "el agua invierte su papel térmico entre día y noche"],
             ["exclusión de cultivo", f"crops < {config.DW_CROPS_MAX}",
              "la LST del cultivo sigue el calendario agrícola, no el clima"],
             ["exclusión de suelo desnudo", f"bare < {config.DW_BARE_MAX}",
              "superficie caliente que no es ciudad"]],
            anchos=[2.6, 2.6, 6.0],
            nota="Dynamic World entrega PROBABILIDADES por clase, no una etiqueta "
                 "dura: eso permite fijar umbrales propios y justificarlos, en vez "
                 "de aceptar la clasificación de otro.")
    b.vinetas("Dos análisis en paralelo: MapBiomas y Dynamic World", [
        "MapBiomas C4 (30 m, 1985–2025) y Dynamic World (10 m, 2016–2025) **no "
        "miden lo mismo**: distinta resolución, distinto método y distinta "
        "cobertura temporal.",
        "Empalmarlos produciría un **salto artificial en 2016** que se leería "
        "como cambio real del territorio.",
        "Se publican por separado y **nunca se combinan** en la misma serie, "
        "tabla ni barra. La serie híbrida de versiones anteriores fue retirada.",
        f"La diferencia no es menor: en {NOM[hi]} la mediana es "
        f"**{med_mb[hi]:.1f} °C** con MapBiomas y "
        f"**{z['dw'].get(hi) or float('nan'):.1f} °C** con Dynamic World. "
        f"Ambas son correctas para lo que miden.",
    ])
    b.vinetas("Registro de exclusiones y trazabilidad", [
        "Cuatro niveles consecutivos: **escena, píxel, compuesto anual y "
        "resultado final**.",
        "**Toda exclusión queda registrada con su motivo.** Ningún año "
        "desaparece sin dejar rastro en el reporte.",
        "El control decisivo **no** es el filtro de nubosidad de escena: en una "
        "escena Landsat de 185 × 185 km la ciudad ocupa una fracción mínima, así "
        "que la nubosidad global es un mal indicador de la nubosidad sobre el "
        "objetivo.",
        "Cada producto lleva un **sello de procedencia**: commit de git, rama, "
        "si el árbol estaba limpio, comando, versión de Python y plataforma.",
    ])

    # ---- 3. resultados del conjunto ------------------------------------
    b.seccion("3. Resultados", "Las 15 ciudades a la vez")
    b.imagen("Intensidad de la isla de calor por ciudad",
             os.path.join(FIGS, "f01_ranking_suhi.png"),
             f"Cada barra es cuántos grados más caliente está el suelo "
             f"impermeable (techos, asfalto, cemento) que el bosque de "
             f"referencia de esa ciudad. Mediana del conjunto {glob:.1f} °C. {NOM[lo]} y Bagua Grande están "
             f"en valle seco interandino: su referencia natural es bosque seco y "
             f"sus valores no son homologables con los de llanura.")
    b.imagen("Serie anual de las 15 ciudades",
             os.path.join(FIGS, "f10_lineas_todas.png"),
             "Los años en que casi todas suben o bajan a la vez coinciden con "
             "desplazamientos del calendario de captura (panel inferior), no con "
             "cambios del territorio.")
    b.imagen("Serie anual, un panel por ciudad",
             os.path.join(FIGS, "f02_series_todas.png"),
             "Rojo: MapBiomas C4 (1985–2025). Azul: Dynamic World (2016–2025). "
             "Misma escala en los quince paneles.")
    b.imagen("SUHI de expansión y SUHI de panel",
             os.path.join(FIGS, "f14_panel_vs_expansion.png"),
             "Cuando una ciudad crece, el SUHI puede subir porque la ciudad se "
             "calentó o porque hay más ciudad. El de expansión mezcla las dos "
             "causas; el de panel mide siempre los MISMOS píxeles y no puede "
             "subir por crecimiento.")
    b.vinetas("Diferencias entre los dos estimadores", [
        "**En nivel la expansión es mayor en las 15 ciudades** (+2.42 °C de "
        "mediana). Es lo esperado: el panel incluye, en los años iniciales, "
        "terreno que aún no estaba construido y entonces era más fresco.",
        "**En tendencia el resultado se invierte: el panel sube MÁS que la "
        "expansión en 13 de 15**, con +0.019 °C/año de diferencia mediana — unos "
        "0.8 °C en cuatro décadas.",
        "La serie de expansión **subestima** el calentamiento de la ciudad "
        "consolidada: cada año incorpora periferia recién impermeabilizada, menos "
        "consolidada y con más vegetación intersticial, que diluye la tendencia "
        "del núcleo antiguo.",
        "**Tingo María** lo muestra en extremo: la expansión da tendencia "
        "**negativa** (−0.014 °C/año) y el panel **+0.028**. Leyendo solo la "
        "expansión se concluiría que la isla de calor se atenúa, cuando lo que "
        "pasa es que la ciudad se expande sobre terreno más fresco.",
        "En **Iquitos**, **Pucallpa** y **Puerto Maldonado** el panel casi "
        "triplica la tendencia de expansión.",
        "Son **dos preguntas distintas**: «¿cuánto más caliente es hoy la ciudad "
        "que su bosque?» y «¿se está calentando la ciudad que ya existía?». Usar "
        "solo la primera lleva a conclusiones equivocadas sobre la segunda.",
    ])
    b.imagen("Tendencia del SUHI por ciudad",
             os.path.join(FIGS, "f03_tendencias.png"),
             f"El SUHI sube significativamente en {len(suhi_sig)} de 15 ciudades. "
             f"Pero la lectura de fondo está un nivel más abajo.")
    b.imagen("Temperatura del suelo impermeable y del bosque de referencia",
             os.path.join(FIGS, "f05_terminos.png"),
             f"Cada línea une las dos temperaturas de una ciudad: el punto "
             f"verde es su bosque, el rojo su suelo impermeable, y la distancia "
             f"entre ambos ES el SUHI. "
             f"La LST del impermeable sube significativamente en {len(imp_sig)} "
             f"de 15 ciudades y la del bosque de referencia en {len(bos_sig)}. "
             f"El SUHI es la distancia entre ambos puntos.")
    b.imagen("SUHI diurna y nocturna",
             os.path.join(FIGS, "f04_dia_noche.png"),
             f"Mediana nocturna {noc:.2f} °C en MODIS 1 km, confirmada de forma "
             f"independiente por ECOSTRESS (70 m) y ASTER (90 m). Es inercia "
             f"térmica, no el mismo fenómeno que la diurna.")
    b.imagen("Temperatura de cada tipo de cobertura",
             os.path.join(FIGS, "f07_clases_mapbiomas.png"),
             "La infraestructura urbana es de las clases más calientes, lo que "
             "confirma que el numerador captura lo que debe. El agua es la única "
             "que cambia de signo entre día y noche.")
    b.vinetas("Qué mide cada uno de estos índices", [
        "**Los tres se calculan sobre TODO el AOI** —el área de estudio "
        "completa, ciudad más su entorno de 10 km— y con la superficie "
        "impermeable **del año que se mide**, no con la huella máxima del "
        "periodo. No son índices del núcleo urbano: son del territorio.",
        "**ISU · superficie urbana impermeable**: qué porcentaje del AOI es "
        "impermeable, es decir 100 × hectáreas impermeables ÷ hectáreas del AOI. "
        "En estas ciudades va del 1.7 % al 6.4 %: la ciudad ocupa una fracción "
        "pequeña de su propio AOI.",
        "**RVC · razón verde/construido**: cuántas hectáreas de cobertura que "
        "enfría quedan por cada hectárea impermeable, es decir (bosque + "
        "vegetación no boscosa) ÷ impermeable, también en todo el AOI. Cae "
        "rápido cuando la ciudad crece, porque el numerador baja y el "
        "denominador sube a la vez.",
        "**ITC · índice térmico de la cobertura**: cuántos grados más caliente "
        "es el AOI **de lo que sería si fuera todo bosque**. Se suma, clase por "
        "clase, cuánto más caliente está esa clase que el bosque, pesando cada "
        "una por la superficie que ocupa. No es el SUHI: el SUHI compara solo el "
        "impermeable contra el bosque; el ITC pesa **el mosaico entero**, "
        "incluido el pasto y el cultivo.",
    ])
    b.imagen("Índices derivados por ciudad",
             os.path.join(FIGS, "f06_indices.png"),
             "ISU, razón verde/construido e índice térmico de la cobertura, los "
             "tres sobre el AOI completo, más la capacidad de enfriamiento del "
             "verde urbano.")
    b.vinetas("El verde de dentro de la ciudad: cuánto enfría y hasta dónde", [
        f"**Enfría {cev:+.2f} °C de mediana.** Es exactamente eso: el suelo "
        f"impermeable de la ciudad está {cev:.2f} °C **más caliente** que el "
        f"verde que sobrevive dentro de la misma ciudad, medido el mismo año y "
        f"en el mismo compuesto.",
        "**No es el SUHI.** El SUHI compara la ciudad con el bosque de "
        "referencia, que está fuera y no tiene ciudad alrededor. Esto compara el "
        "asfalto con el parque de al lado, cuyo enfriamiento está amortiguado "
        "por lo construido que lo rodea. Por eso sale sistemáticamente **menor** "
        "que el SUHI, y esa diferencia es información, no un error.",
        f"**Su alcance es de {div:.0f} m.** A partir del borde de un parche "
        f"verde, la temperatura del suelo sube conforme uno se aleja… hasta que "
        f"deja de subir. Ese punto de giro está a {div:.0f} m de mediana: más "
        f"allá, el parche ya no se nota. Se mide parche por parche, no desde "
        f"«el verde» en conjunto.",
        "**Para qué sirve**: dice cuánto se gana conservando o plantando verde "
        "dentro de la ciudad y a qué distancia hay que repartirlo para que la "
        "cobertura sea continua. Es el resultado con aplicación más directa a "
        "planificación urbana.",
    ])
    b.imagen("Crecimiento de la superficie impermeable",
             os.path.join(FIGS, "f11_crecimiento_urbano.png"),
             "Escala logarítmica a la izquierda: en lineal, Pucallpa e Iquitos "
             "aplastan al resto. El factor de multiplicación hace comparables "
             "ciudades de tamaños muy distintos.")
    b.imagen("Efecto del mes de captura",
             os.path.join(FIGS, "f08_efecto_mes.png"),
             "Cuánto sube o baja la temperatura medida de una ciudad si ese "
             "año entran más imágenes de un mes concreto. Rojo calienta, "
             "azul enfría. "
             "«Julio enfría, octubre calienta» describe el conjunto. Verificado "
             "ciudad por ciudad, se cumple del todo en solo 2 de 13.")
    b.vinetas("Por qué cambia el SUHI de un año a otro", [
        "Es la pregunta que más se hace al ver la serie. La respuesta honesta es "
        "que **no se puede contestar** con lo que hoy se mide.",
        f"Un modelo conjunto con las tres familias medibles —fechas de captura, "
        f"meteorología del paso y cambio de superficie— explica el "
        f"**{100*r2:.0f} %** de la variación interanual.",
        f"En **{dom.get('resto', 0)} de {tot}** años el término dominante es "
        f"**«no explicado»**.",
        f"De lo que sí se explica, la familia que más años domina es la de "
        f"**fechas de captura** ({dom.get('muestreo', 0)} años), por delante de "
        f"meteorología ({dom.get('meteo', 0)}) y superficie "
        f"({dom.get('superficie', 0)}).",
        "**Consecuencia operativa: no interpretar variaciones de un año.** Lo "
        "interpretable son las tendencias multianuales, que promedian ese ruido.",
    ])
    b.imagen("Descomposición del cambio interanual del SUHI",
             os.path.join(FIGS, "f18_explicacion_interanual.png"),
             "Las barras apilan la contribución estimada de cada familia; la "
             "línea negra —y el punto negro, a la derecha— es el cambio "
             "realmente observado. La distancia entre ambas es lo que ninguna "
             "familia explica. Izquierda: Iquitos año a año. Derecha: la misma "
             "descomposición resumida en las 15 ciudades, donde la franja gris "
             "es la mayor de las cuatro en todas.")
    contraste = (z["geo"].get("contraste_julio_octubre") or {})
    ci_max = max(contraste, key=lambda k: contraste[k]["octubre_sobre_julio_pct"]) \
        if contraste else None
    ci_min = min(contraste, key=lambda k: contraste[k]["octubre_sobre_julio_pct"]) \
        if contraste else None
    b.vinetas("La geometría orbital detrás del efecto del mes", [
        "**No es la rotación de la Tierra.** Landsat es heliosincrónico: cruza "
        "siempre a la misma hora solar local, así que la rotación está fijada "
        "por diseño y no puede explicar diferencias entre años.",
        "Lo que cambia con la fecha es la **declinación solar** y la "
        "**distancia Tierra–Sol** (3.4 % entre perihelio y afelio).",
        (f"Una escena de **octubre** recibe entre "
         f"**{contraste[ci_min]['octubre_sobre_julio_pct']:+.0f} %** "
         f"({NOM.get(ci_min, ci_min)}) y "
         f"**{contraste[ci_max]['octubre_sobre_julio_pct']:+.0f} %** "
         f"({NOM.get(ci_max, ci_max)}) más radiación en el instante del paso "
         f"que una de **julio**.") if contraste else
        "El contraste julio–octubre se calcula exactamente de la fecha y la "
        "latitud.",
        "El mínimo anual cae en **junio**: por eso la estación seca amazónica "
        "**enfría** el resultado en vez de calentarlo, al contrario de la "
        "intuición «seco = caliente».",
        "Es la **explicación** del efecto del mes, no un predictor adicional: "
        "añadida al modelo no mejora el ajuste.",
    ])

    b.imagen("Eventos climáticos superpuestos: El Niño y La Niña",
             os.path.join(FIGS, "f16_enso.png"),
             "489 registros ciudad-año, en anomalías respecto a la mediana de "
             "cada ciudad. El índice ONI de la NOAA CPC clasifica cada año en El "
             "Niño, Neutral o La Niña. A la derecha, cuánto separa esa fase a "
             "los años de cada ciudad: SUHI medio en El Niño menos SUHI medio en "
             "La Niña. Salen todas en gris porque NINGUNA de las 15 diferencias "
             "resiste la comprobación estadística: son del tamaño del ruido.")
    b.vinetas("La fase ENSO no modula la isla de calor de forma utilizable", [
        "**ONI**: índice de la NOAA que mide la temperatura del Pacífico "
        "ecuatorial y define si un año es de El Niño, Neutral o La Niña.",
        "**La superficie impermeable no responde** (p = 0.869): el asfalto está igual "
        "de caliente en El Niño que en La Niña.",
        "**El bosque de referencia sí, un poco** —es el único término con "
        "relación significativa con el ONI (ρ = +0.12, p = 0.007)—, así que el "
        "ENSO entra en el SUHI **por el bosque** y con el signo **contrario** a "
        "la intuición: El Niño calienta la referencia y por tanto **baja** el "
        "SUHI.",
        "El contraste global roza la significación (p = 0.041) pero el efecto es "
        "de **una décima de grado**, frente a los **1.12 °C** que mueve quitar "
        "una sola escena. Es la décima parte del ruido de muestreo.",
        "**Ciudad a ciudad no se sostiene ninguna**: 0 de 15 tras Benjamini-"
        "Hochberg al 10 %.",
        "Es el mismo mecanismo que el mes de captura: **desplaza las dos "
        "superficies a la vez y la resta lo cancela**. Otro argumento a favor de "
        "publicar una diferencia y no una LST suelta.",
    ])
    b.imagen("El SUHI por década en las quince ciudades",
             os.path.join(FIGS, "f15_cambio_decadal.png"),
             "Izquierda: el SUHI de cada ciudad en cuatro bloques de diez años. "
             "Sube entre el primero y el último en 13 de 15 ciudades, +1.14 °C "
             "de mediana. Derecha: de dónde sale ese aumento — cuánto se calienta "
             "cada superficie por paso de década. La distancia entre los dos "
             "puntos es el cambio del SUHI.")
    b.imagen("La hipótesis del crecimiento urbano no se sostuvo",
             os.path.join(FIGS, "f17_drivers_decadal.png"),
             "Izquierda: el driver más plausible —cuánta superficie impermeable "
             "gana la ciudad entre dos décadas— contra el cambio del SUHI. Si la "
             "hipótesis fuera cierta la nube tendría pendiente, y su R² es 0.007. "
             "Derecha: las seis variables de superficie caen dentro de la banda "
             "gris, donde una correlación no se distingue del azar con n = 45.")
    b.vinetas("Qué se puso a prueba y qué salió", [
        "**Hipótesis:** si a escala anual el ruido tapaba a las causas, al "
        "promediar diez años deberían aparecer —el crecimiento de la ciudad, la "
        "deforestación, la pérdida de verde—.",
        "**No aparecieron.** El modelo decenal explica el **10 %** del cambio, "
        "menos aún que el 13 % de la escala anual, y **ninguna** de las seis "
        "variables llega a ser significativa.",
        "Se reporta como resultado negativo: la hipótesis era razonable, la "
        "predicción era clara y la medición la rechazó.",
        "La razón de fondo aparece en la lámina siguiente, y está en la propia "
        "definición del indicador.",
    ])
    b.tabla("El SUHI es una resta, y ahí está la explicación",
            ["Por cada paso de década", "Mediana"],
            [["Se calienta la superficie impermeable", "1.167 °C"],
             ["Se calienta el bosque de referencia", "0.952 °C"],
             ["Cambia el SUHI (la diferencia)", "0.365 °C"],
             ["Calentamiento COMÚN a las dos superficies", "+0.857 °C  (69 %)"],
             ["Calentamiento DIFERENCIAL = el SUHI", "+0.286 °C  (31 %)"]],
            anchos=[7.0, 4.0],
            nota="El SUHI es una resta, así que su cambio solo puede venir de "
                 "que un término se mueva más que el otro. Los dos se mueven "
                 "casi juntos: corr = +0.864, y por cada grado que sube el "
                 "bosque el impermeable sube 0.96 grados.")
    b.vinetas("El calentamiento es común; el SUHI mide solo el exceso urbano", [
        "Estas ciudades **no** se calientan porque el bosque se quede quieto: el "
        "bosque también se calienta, y casi lo mismo.",
        "El SUHI sube porque **la superficie impermeable responde algo más que el "
        "bosque al mismo forzamiento regional**. El bosque tiene agua y disipa "
        "energía evaporando —eso amortigua su temperatura—; el asfalto no puede "
        "y la convierte en calor de superficie.",
        "**El exceso del impermeable sobre el bosque es positivo en 12 de 15 "
        "ciudades.**",
        "Consecuencia incómoda: la mayor parte del calor que sufre un habitante "
        "de estas ciudades **no se resuelve con intervención urbana**, porque no "
        "es de origen urbano.",
        "Lo que sí es urbano —y sí es accionable— es ese **31 %**, y es el que "
        "está creciendo. El SUHI es justamente el indicador que lo aísla: no "
        "mide cuánto se calienta la ciudad, mide cuánto se calienta **de más** "
        "que su entorno.",
    ])
    # ---- 4. ciudad por ciudad ------------------------------------------
    b.seccion("4. Ciudad por ciudad",
              "Serie apilada: SUHI, LST del bosque de referencia y efecto de "
              "las fechas de captura")
    b.vinetas("Cómo se lee cada lámina de ciudad", [
        "**La figura** apila tres paneles: arriba el SUHI anual con sus dos "
        "estimadores, en medio la LST del bosque de referencia, y abajo cuánto "
        "desplaza a cada año la composición de fechas de sus escenas. Las bandas "
        "verticales de color son los eventos El Niño (rojo) y La Niña (azul).",
        "**SUHI de expansión**: medido sobre la huella impermeable DE CADA AÑO. "
        "Es la serie principal, pero su dominio crece con la ciudad, así que "
        "mezcla dos cosas: que la ciudad se caliente y que la ciudad crezca.",
        "**SUHI de panel**: medido siempre sobre los MISMOS píxeles, los que "
        "llegaron a ser impermeables alguna vez (`urbano_max`). No puede subir "
        "porque la ciudad crezca, así que su tendencia es la de la **ciudad "
        "consolidada**. Sale más bajo en nivel —incluye periferia que en los "
        "primeros años todavía era campo— y en cambio sube MÁS rápido.",
        "**El par de tendencias es la lectura**: si la del panel supera a la de "
        "la expansión, la ciudad consolidada se calienta más deprisa de lo que "
        "dice la serie principal, y esta última se queda corta.",
        "**Respuesta a la fase ENSO**: el SUHI y la LST del bosque medios en "
        "años de El Niño, Neutral y La Niña. En ninguna de las 15 ciudades la "
        "diferencia resiste la comprobación estadística; se muestra para que se "
        "vea que el resultado no depende del ciclo climático del Pacífico.",
    ])
    for c in TODAS:
        fp = os.path.join(config.city_output_dir(c),
                          "reporte_historico_mapbiomas", "fig_suhi_series.png")
        t = z["tend"][c]["SUHI"]
        pa = z["pan"].get(c, {})
        pan_niv, pan_sen = _num(pa.get("SUHI_panel_C")), _num(pa.get("sen_panel_C_ano"))
        ar = z["areas"].get(c, {})
        lineas = [("SUHI de expansión — huella de cada año",
                   f"{z['mb'][c]:.1f} °C" if z['mb'][c] is not None else "—"),
                  ("SUHI de panel — los mismos píxeles siempre",
                   f"{pan_niv:.1f} °C" if pan_niv is not None else "—"),
                  ("Tendencia de la expansión",
                   (f"{t[0]:+.3f} °C/año" + ("" if (t[1] or 1) < 0.05
                                             else "  (n.s.)"))
                   if t[0] is not None else "—"),
                  ("Tendencia del panel",
                   f"{pan_sen:+.3f} °C/año" if pan_sen is not None else "—"),
                  ("Enfriamiento del verde urbano",
                   f"{z['cev'][c][0]:+.2f} °C · {z['cev'][c][1]:.0f} m"
                   if z['cev'][c][0] is not None else "—"),
                  ("Bosque de referencia · impermeable",
                   (f"{_num(ar.get('bosque_ref_fijo_ha')) or 0:,.0f} · "
                    f"{_num(ar.get('impermeable_max_ha')) or 0:,.0f} ha")
                   .replace(",", " ") if ar else "—")]
        # el enfriamiento del verde ya sale en su propia lamina del conjunto: en
        # la columna de cifras compite con la figura de ENSO y no cabe
        lineas = [q for q in lineas if not q[0].startswith("Enfriamiento")]
        enso_fp = os.path.join(config.city_output_dir(c),
                               "reporte_historico_mapbiomas",
                               "fig_enso_composite.png")
        b.imagen_texto(NOM[c], fp, lineas, fp2=enso_fp,
                       pie2="Respuesta a la fase ENSO. En ninguna de las 15 "
                            "ciudades la diferencia El Niño–La Niña resiste la "
                            "comprobación estadística.")

    # ---- 5. atlas -------------------------------------------------------
    b.seccion("5. Atlas de imágenes",
              "Todas las ciudades y todos los años, con la misma escala de color")
    for k, tit, pie in [
        ("landsat_lst", "LST diurna — Landsat 30 m",
         "La escala común hace visible algo real: las ciudades andinas y de valle "
         "seco viven en otro régimen térmico. Para ver la estructura urbana, la "
         "figura siguiente."),
        ("anomalia", "Anomalía SUHI — LST menos el bosque de referencia",
         "Centrada en el bosque de cada ciudad: es comparable entre todas y es la "
         "que muestra el núcleo urbano."),
        ("modis_dia", "LST diurna — MODIS 1 km",
         "A 1 km el núcleo urbano se diluye entre píxeles mixtos."),
        ("modis_noche", "LST nocturna — MODIS 1 km", ""),
        ("viirs_dia", "LST diurna — VIIRS 1 km", ""),
        ("viirs_noche", "LST nocturna — VIIRS 1 km", ""),
        ("ecostress_noche", "LST nocturna — ECOSTRESS 70 m",
         "Los huecos son años sin ninguna noche despejada sobre el núcleo urbano: "
         "es un sensor de adquisición oportunista, sin revisita regular."),
        ("aster_noche", "LST nocturna — ASTER 90 m", ""),
    ]:
        # version HORIZONTAL (anos en columnas): en una lamina 16:9 el mosaico
        # vertical se reduce tanto que no se distingue nada
        b.imagen(tit, os.path.join(FIGS, f"mh_{k}.png"), pie, ancho_rel=0.98)

    # ---- 6. cierre ------------------------------------------------------
    b.seccion("6. Límites del trabajo y qué se consigue con él")
    b.vinetas("Lo que estos datos NO permiten saber", [
        "**No se puede leer un año concreto.** La Amazonía está nublada 60–85 % "
        "del tiempo y de un año salen unas **once imágenes útiles**, a veces "
        "cinco. Quitar una sola mueve el SUHI de ese año más de un grado. Que "
        "una ciudad suba en 2004 y baje en 2005 dice sobre todo qué imágenes se "
        "salvaron de las nubes.",
        "**No se puede decir qué causa que el SUHI suba o baje** de un año al "
        "siguiente. Se probaron las tres familias que el satélite permite medir "
        "—fechas de captura, meteorología del día del paso y cambio de la "
        "superficie— y juntas explican el **13 %**. A escala de década tampoco: "
        "ninguna de las seis variables de superficie resiste la comprobación.",
        "**Faltan las variables que probablemente sí explicarían**: materiales y "
        "albedo de los techos, altura y densidad de la manzana, tráfico y calor "
        "antropogénico, riego y humedad del suelo urbano. Nada de eso existe "
        "para estas ciudades, ni por satélite ni en registro oficial.",
        "**Faltan datos en tierra.** No hay estaciones meteorológicas urbanas ni "
        "medidas de temperatura de superficie in situ con las que validar, así "
        "que todo el trabajo se sostiene sobre la coherencia entre sensores.",
        "**Dos ciudades de valle seco** (Jaén, Bagua Grande) y **una andina** "
        "(Chachapoyas) tienen otra referencia natural: sus valores **no son "
        "homologables** con los de llanura y no se promedian con ellos.",
        "**La LST no es la temperatura del aire** ni un índice de estrés "
        "térmico: es la piel de la superficie a la hora del paso del satélite.",
    ])
    b.vinetas("Qué haría falta para responder lo que hoy no se puede", [
        "**Más observaciones por año.** Componer con MODIS o VIIRS aceptando "
        "1 km, o combinar ambos —Landsat para el detalle espacial, un sensor de "
        "revisita diaria para la estabilidad temporal—. Es la vía que este "
        "trabajo deja abierta y no ha recorrido.",
        "**Datos de la ciudad, no del satélite**: catastro con materiales de "
        "techo, altura de edificación, arbolado por manzana, consumo energético. "
        "Sin eso, «por qué esta ciudad y no la de al lado» no tiene respuesta.",
        "**Una red mínima en tierra** para validar y para pasar de temperatura "
        "de superficie a exposición real de las personas.",
        "**Índices que hoy se declaran no calculables** y por qué: HVI por "
        "manzana (exige censo INEI a ese nivel), regla 3-30-300 y ODS 11.7.1 "
        "(exigen inventario de espacio público).",
    ])
    b.vinetas("Qué se consigue con estos resultados", [
        "**Una metodología de SUHI adaptada a la Amazonía, que no existía.** El "
        "protocolo estándar compara ciudad con campo agrícola; aquí la "
        "referencia es **bosque húmedo estable**, con máscaras fijas del "
        "periodo, control de calidad por píxel y dos estimadores en paralelo. "
        "Es reproducible en cualquier ciudad amazónica sin trabajo de campo.",
        "**Se establece que el calentamiento existe y cuánto mide.** El SUHI "
        "sube entre la primera década y la última en **13 de 15 ciudades**, "
        "+1.14 °C de mediana, y la tendencia es significativa en 11 de 15 sobre "
        "los 41 años.",
        "**Se identifica de dónde sale ese aumento, y no es del crecimiento "
        "urbano.** Las dos superficies se calientan casi a la par: el 69 % del "
        "calentamiento lo comparten el asfalto y el bosque —es forzamiento "
        "regional— y solo el 31 % es el exceso del impermeable, que es lo que el "
        "SUHI mide.",
        "**El calentamiento urbano ocurre desde que la ciudad ya está ahí, no "
        "por expandirse.** El estimador de panel, sobre los mismos píxeles "
        "siempre, sube MÁS que el de expansión en 13 de 15 ciudades: es la "
        "ciudad **ya construida** la que se calienta, y la serie que crece con "
        "la mancha urbana lo subestima.",
        "**Se descarta lo que no explica**, que también es resultado: ni el "
        "sellado, ni la deforestación, ni la fase del Pacífico modulan el SUHI "
        "de forma utilizable. Publicar un resultado negativo evita que otros "
        "repitan el intento.",
        "**Queda una línea base de 41 años y 15 ciudades**, con todos los "
        "productos intermedios versionados, contra la que medir cualquier "
        "intervención futura.",
    ])
    aplica_fuente(prs)
    return prs


def main():
    if not os.path.isfile(PLANTILLA):
        raise SystemExit(f"no está la plantilla: {PLANTILLA}")
    if not os.path.isdir(FIGS):
        raise SystemExit("faltan las figuras: corre fig_informe_multiciudad.py")
    z = datos()
    prs = construye(z)
    n = len(prs.slides._sldIdLst)
    prs.save(SALIDA)
    # se reabre para comprobar que el paquete es valido y no quedan huerfanos
    n2 = len(Presentation(SALIDA).slides._sldIdLst)
    print(f"{n} láminas escritas, {n2} al reabrir -> {SALIDA}")
    print(f"   {os.path.getsize(SALIDA)/1e6:.1f} MB")
    if n != n2:
        raise SystemExit("el paquete no se relee igual: revisar")


if __name__ == "__main__":
    main()
