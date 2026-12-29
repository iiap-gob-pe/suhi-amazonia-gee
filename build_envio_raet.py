# -*- coding: utf-8 -*-
"""Comprueba los limites de la plantilla RAET y genera los dos .docx.

1. verifica titulo, highlights, resumenes y palabras clave contra los limites
   de la guia y de la plantilla (ver las constantes y su nota mas abajo);
2. convierte el .md con pandoc usando la plantilla oficial como reference-doc;
3. asigna a cada parrafo el estilo de la plantilla que le corresponde por su
   funcion (titulo, seccion, subseccion, resumen, referencias, declaraciones,
   pies, tablas) y pone las ecuaciones con su numero alineado a la derecha;
4. inserta las figuras al final, tras tablas y pies, como pide la guia;
5. activa la numeracion de linea continua;
6. produce ademas la copia anonimizada para la revision ciega.

El manuscrito por defecto es MANUSCRITO_RAET.md; RAET_MD elige otro (p. ej. la
version condensada) sin tocar el guion.
"""
import io
import os
import re
import shutil
import subprocess
import sys

import docx
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.shared import Cm

AQUI = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(AQUI, os.environ.get("RAET_MD", "MANUSCRITO_RAET.md"))
# La plantilla oficial se descarga de la revista; vivia en %TEMP% y el borrado
# periodico se la lleva, asi que se acepta junto al codigo o por variable.
PLANTILLA = os.environ.get("RAET_PLANTILLA") or os.path.join(
    AQUI, "plantilla", "raet_plantilla.docx")
# RAET_SALIDA permite generar una version en otra carpeta sin pisar el
# paquete vigente.
SALIDA = os.path.join(AQUI, os.environ.get("RAET_SALIDA", "envio_RAET"))
PANDOC = os.environ.get("RAET_PANDOC") or r"C:\ProgramData\Anaconda3\Scripts\pandoc.exe"
# Las figuras y la tabla 7 las deja `fig_articulo_raet.py` aqui.
FIGURAS = "figuras_articulo"

if not os.path.exists(MD):
    sys.exit("No existe el manuscrito %s" % MD)
texto = io.open(MD, encoding="utf-8").read()
print("Manuscrito:", os.path.basename(MD))

# ---------------------------------------------------------------- 1. controles
print("=" * 72)
print("CONTROLES DE LA PLANTILLA")
print("=" * 72)

# Fuentes, revisadas el 2026-12-29:
#  - guia detallada (https://polipapers.upv.es/index.php/raet/Guidelines):
#    titulo <= 15 palabras, resumen <= 250, 3-6 highlights, 4-6 palabras clave;
#  - pagina de envios (/about/submissions): "at least 5" palabras clave;
#  - plantilla oficial (raet_plantilla.docx): "Please include 3 to 5 short
#    bullet points (each containing 85 to 125 characters including spaces)".
# Se aplica la interseccion de las tres: 3-5 highlights de 85-125 caracteres y
# 5-6 palabras clave. Hasta esta fecha se admitian 6 highlights y 4 claves.
PALABRAS_RESUMEN = 250     # la guia pide 200 como objetivo y 250 como maximo
PALABRAS_TITULO = 15
HIGHLIGHTS = (3, 5)
CARACTERES_HL = (85, 125)
CLAVES = (5, 6)
RE_HL = r"(?m)^## (?:Highlights|Resultados destacados)[ \t]*$"

ok = True

titulos = [l[2:].strip() for l in texto.splitlines() if l.startswith("# ")]
if len(titulos) != 2:
    ok = False
    print(f"[FUERA] Se esperan dos titulos (ingles y espanol) y hay {len(titulos)}")
for t in titulos[:2]:
    n = len(re.findall(r"\S+", t))
    marca = "OK " if n <= PALABRAS_TITULO else "FUERA"
    if n > PALABRAS_TITULO:
        ok = False
    print(f"[{marca:5}] Titulo: {n} palabras (max {PALABRAS_TITULO}) · {t[:60]}")

partes = re.split(RE_HL, texto, maxsplit=1)
bloque = re.split(r"(?m)^## ", partes[1], maxsplit=1)[0] if len(partes) == 2 else ""
hl = [l[2:].strip() for l in bloque.splitlines() if l.startswith("- ")]
marca = "OK " if HIGHLIGHTS[0] <= len(hl) <= HIGHLIGHTS[1] else "FUERA"
if not HIGHLIGHTS[0] <= len(hl) <= HIGHLIGHTS[1]:
    ok = False
print(f"\n[{marca:5}] Highlights: {len(hl)} (la plantilla pide %d-%d)" % HIGHLIGHTS)
for h in hl:
    n = len(h)
    dentro = CARACTERES_HL[0] <= n <= CARACTERES_HL[1]
    if not dentro:
        ok = False
    print(f"  [{'ok ' if dentro else 'largo' if n > CARACTERES_HL[1] else 'corto'}]"
          f" {n:3} car. · {h}")

for titulo, etiqueta in (("Resumen", "Palabras clave"), ("Abstract", "Keywords")):
    m = re.search(rf"(?ms)^## {titulo}[ \t]*\n(.+?)(?=^\*\*{etiqueta}:\*\*)", texto)
    cuerpo = m[1] if m else ""
    pal = len(re.findall(r"\S+", re.sub(r"[*_>]", "", cuerpo)))
    dentro = 0 < pal <= PALABRAS_RESUMEN
    if not dentro:
        ok = False
    print(f"\n[{'OK ' if dentro else 'FUERA':5}] {titulo}: {pal} palabras "
          f"(max {PALABRAS_RESUMEN})")

for titulo, clave in (("Palabras clave", "**Palabras clave:**"),
                      ("Keywords", "**Keywords:**")):
    linea = texto.partition(clave)[2].split("\n\n", 1)[0]
    n = len([x for x in linea.replace("\n", " ").split(";") if x.strip()])
    marca = "OK " if CLAVES[0] <= n <= CLAVES[1] else "FUERA"
    if not CLAVES[0] <= n <= CLAVES[1]:
        ok = False
    print(f"[{marca:5}] {titulo}: {n} terminos (se aplica %d-%d)" % CLAVES)

print("\nControles:", "TODOS OK" if ok else "HAY ALGUNO FUERA DE RANGO")

# ---------------------------------------------------------- 2. figuras a usar
sys.path.insert(0, AQUI)
import config  # noqa: E402

import figuras_manuscrito as fm  # noqa: E402

src_fig = os.path.join(config.OUTPUT_DIR, FIGURAS)
disponibles = sorted(os.listdir(src_fig)) if os.path.isdir(src_fig) else []


def figuras(doc, pref=""):
    """Numeros de figura y archivo base de cada una, en cualquiera de los dos
    formatos del manuscrito (ver figuras_manuscrito.py).

    El numero sale de los pies, no de una constante: un N_FIGURAS fijo se quedo
    en 8 cuando entro la novena. Devuelve (numeros, {n: base}, ok).
    """
    if fm.en_bloques(doc):
        nums, arch, avisos = fm.figuras_en_bloques(doc, src_fig, pref)
    else:
        nums, rutas, avisos = fm.figuras_integradas(doc, pref)
        arch = {}
        for n, r in rutas.items():
            png = os.path.normpath(os.path.join(AQUI, r))
            if os.path.exists(png):
                arch[n] = os.path.splitext(os.path.basename(png))[0]
            else:
                avisos.append(f"Figura {n}: no existe {r}")
    bien = not avisos
    for a in avisos:
        print("[FUERA]", a)
    esperado = [f"{pref}{i}" for i in range(1, len(nums) + 1)]
    if sorted(nums, key=lambda x: int(x.lstrip("S"))) != esperado:
        bien = False
        print(f"[FUERA] Faltan o sobran figuras en {pref}1..N: {nums}")
    elif nums != esperado:
        # Integradas, aparecen por orden de cita: la revista pide numerarlas
        # en ese orden. Se avisa sin detener el paquete.
        print(f"[AVISO] Las figuras no aparecen en orden consecutivo: {nums}; "
              "conviene renumerarlas por orden de primera cita")
    print(f"Figuras {pref or 'del articulo'} con imagen: {len(arch)} de {len(nums)}")
    return nums, arch, bien


def ruta_absoluta(png):
    return png.replace(os.sep, "/")


def anexar_figuras(doc, nums, arch):
    """Bloque final de figuras, tras tablas y pies (solo formato en bloques)."""
    if not nums:
        return doc
    bloque = ["## Figuras", ""]
    for n in nums:
        ruta = ruta_absoluta(os.path.join(src_fig, arch[n] + ".png"))
        bloque += [f"Figura {n}.", "", f"![](<{ruta}>){{width=16cm}}", ""]
    return doc.rstrip() + "\n\n" + "\n".join(bloque) + "\n"


def disponer(doc, nums, arch, pref=""):
    """Deja el documento con las figuras en su sitio y rutas absolutas.

    - formato integrado: ya estan en su seccion; solo se hacen absolutas las
      rutas, que en el .md son relativas al repositorio;
    - formato en bloques: se integran (o, con RAET_FIGURAS_AL_FINAL=1, se
      anaden al final como pide la guia para el envio).
    """
    if not fm.en_bloques(doc):
        if AL_FINAL:
            print("  OJO: el manuscrito ya esta integrado; se ignora "
                  "RAET_FIGURAS_AL_FINAL")
        return fm.RE_IMG.sub(
            lambda m: "![](<%s>)" % ruta_absoluta(
                os.path.normpath(os.path.join(AQUI, m[1]))), doc)
    if AL_FINAL:
        return anexar_figuras(doc, nums, arch)
    doc, sueltas = fm.integrar(doc, src_fig, arch, pref,
                               ruta=lambda p: "<%s>" % ruta_absoluta(p))
    if sueltas:
        print("  OJO: sin llamada en el texto, al final:", ", ".join(sueltas))
    return doc


# RAET_FIGURAS_AL_FINAL=1 vuelve a la disposicion que pide la guia para el
# envio (tablas, pies y figuras tras las referencias), solo si el manuscrito
# esta en bloques. Por defecto se integran.
AL_FINAL = os.environ.get("RAET_FIGURAS_AL_FINAL") == "1"

numeros, archivos, bien = figuras(texto)
ok = ok and bien
# El suplementario solo se genera si se pide (RAET_SUPL): corresponde a una
# version concreta del articulo y no debe colarse en el paquete de otra.
SUPL = os.environ.get("RAET_SUPL")
if SUPL:
    SUPL = os.path.join(AQUI, SUPL)
    if not os.path.exists(SUPL):
        sys.exit("No existe el suplementario %s" % SUPL)
    texto_supl = io.open(SUPL, encoding="utf-8").read()
    numeros_s, archivos_s, bien = figuras(texto_supl, "S")
    ok = ok and bien

if not ok:
    sys.exit("\nCorrige lo que esta fuera de rango antes de generar el paquete.")

# ---------------------------------------------------- 3. preparar los dos .md
os.makedirs(SALIDA, exist_ok=True)
limpio = re.sub(r"<!--.*?-->\s*", "", texto, flags=re.S)
limpio = re.sub(r"(?m)^---[ \t]*$", "", limpio)
# El recuadro de cita lo compone la revista al publicar.
limpio = re.sub(r"(?ms)^\*\*To cite this article:\*\*.*?(?=^## |\Z)", "", limpio)

# Ficha de autoria: la guia pide DOS archivos, el manuscrito anonimizado y
# "a separate document with the title and complete author details (names,
# affiliations, and funding)". Se arma antes de anadir las figuras.
titulos_md = "\n\n".join("# " + t for t in titulos)
autoria = re.search(r"(?ms)^\*\*Autores:\*\*.*?(?=^## )", limpio)
if autoria is None:
    sys.exit("No se encontro el bloque de autoria.")
ficha = [titulos_md, autoria[0].strip()]
for sec in ("Financiación", "Agradecimientos", "Contribuciones de los autores",
            "Conflictos de interés"):
    m = re.search(rf"(?ms)^## {sec}[ \t]*\n.*?(?=^## |\Z)", limpio)
    if m:
        ficha.append(m[0].strip())
ficha = "\n\n".join(ficha) + "\n"

limpio = disponer(limpio, numeros, archivos)

anon = limpio
# Se borra hasta el siguiente encabezado, sea cual sea: atado a
# "## Highlights", el bloque de autoria sobrevivia en cuanto el encabezado
# paso a llamarse "Resultados destacados".
anon, n_aut = re.subn(r"(?ms)^\*\*Autores:\*\*.*?(?=^## )",
                      "**[Autoría retirada para la revisión anónima]**\n\n", anon)
if n_aut != 1:
    sys.exit("No se encontro el bloque de autoria para anonimizar.")
for sec in ("Agradecimientos", "Financiación", "Contribuciones de los autores"):
    anon = re.sub(rf"(?ms)(^## {sec}[ \t]*\n).*?(?=^## )",
                  r"\1\n[Retirado para la revisión anónima]\n\n", anon)
anon = anon.replace("Instituto de Investigaciones de la Amazonía Peruana (IIAP)",
                    "[institución]")
anon = anon.replace("el autor utilizó", "los autores utilizaron")
for delator in ("IIAP", "Apellido", "orcid.org"):
    if delator in anon:
        sys.exit(f"La copia anonimizada aun contiene «{delator}».")

# Se suben el anonimizado y la ficha. El completo queda como copia de trabajo,
# para leer el articulo entero con autores; no es uno de los archivos de envio.
versiones = {"MANUSCRITO_RAET_completo": limpio,
             "MANUSCRITO_RAET_anonimizado": anon,
             "FICHA_AUTORIA_RAET": ficha}
if SUPL:
    supl = re.sub(r"<!--.*?-->\s*", "", texto_supl, flags=re.S)
    supl = re.sub(r"(?m)^---[ \t]*$", "", supl)
    for delator in ("IIAP", "Apellido", "orcid.org"):
        if delator in supl:
            sys.exit(f"El material suplementario contiene «{delator}».")
    supl = disponer(supl, numeros_s, archivos_s, "S")
    versiones["MATERIAL_SUPLEMENTARIO_RAET"] = supl

# -------------------------------------------------- 4. conversion y estilado
DECLARACIONES = ("Agradecimientos", "Financiación", "Contribuciones de los autores",
                 "Conflictos de interés", "Declaración sobre el uso de IA",
                 "Disponibilidad de datos")
ESTRUCTURA = ("Resultados destacados", "Highlights", "Referencias", "Tablas",
              "Pies de figura", "Figuras")
CUERPO = ("Normal", "Body Text", "First Paragraph", "Compact")


def estilizar(d):
    """Estilo de plantilla por funcion del parrafo; devuelve cuantos cambio.

    El guion anterior traducia nombres de estilo de pandoc a ciegas: los dos
    titulos (`#`) quedaban como secciones, las secciones (`##`) como
    subsecciones y las subsecciones con el Heading 3 generico de Word.
    """
    s = d.styles
    sec = d.sections[0]
    ancho = sec.page_width - sec.left_margin - sec.right_margin
    cambios = 0
    bloque = ""
    anterior = None
    for p in list(d.paragraphs):
        t = p.text.strip()
        nombre = p.style.name
        nuevo = None
        if nombre == "Heading 1":
            nuevo = "Paper Title"
        elif nombre == "Heading 2":
            bloque = t
            if t in ("Resumen", "Abstract"):
                nuevo = "Abstract title"
            elif t.startswith(DECLARACIONES):
                nuevo = "Declarations Header"
            else:
                nuevo = "Heading"
                if t == "Referencias":
                    p.paragraph_format.page_break_before = True
        elif nombre == "Heading 3":
            nuevo = "Subheading_"
        elif t.startswith(("Palabras clave:", "Keywords:")):
            nuevo = "Keywords"
        elif t.startswith(("Autores:", "[Autoría retirada")):
            nuevo = "Authors"
        elif (t[:1] in ("¹", "²", "³", "*")
              or t.startswith("Correos electrónicos:")) and bloque == "":
            nuevo = "Affiliation"
        elif re.match(r"^Tabla S?\d+\.", t):
            nuevo = "Table caption"
            p.paragraph_format.keep_with_next = True
        elif re.match(r"^Figura S?\d+\.", t):
            nuevo = "Figurecaption"
            if bloque == "Figuras":
                p.paragraph_format.keep_with_next = True
        elif nombre in CUERPO:
            if bloque == "Referencias":
                nuevo = "References"
            elif bloque.startswith(DECLARACIONES):
                nuevo = "Declarations text"
            else:
                nuevo = "Bodytext"
        if nuevo and nuevo != nombre:
            p.style = s[nuevo]
            cambios += 1
        # Imagen: centrada, sin sangria y pegada a su pie, que va debajo.
        if p._p.findall(".//" + qn("w:drawing")):
            pf = p.paragraph_format
            pf.alignment = 1
            pf.first_line_indent = Cm(0)
            pf.keep_with_next = True
        # Ecuacion: pandoc deja la formula en su parrafo y "(n)" en el
        # siguiente; se unen con el numero en un tabulador al margen derecho.
        # Sin tabulador central: las dos formulas ocupan casi todo el ancho y,
        # centradas, empujaban el numero hasta pegarlo al final de la formula.
        if re.fullmatch(r"\(\d+\)", t) and anterior is not None:
            omp = anterior._p.find(qn("m:oMathPara"))
            om = omp.find(qn("m:oMath")) if omp is not None else None
            if om is not None:
                anterior._p.remove(omp)
                pf = anterior.paragraph_format
                pf.first_line_indent = Cm(0)
                pf.left_indent = Cm(0)
                pf.tab_stops.add_tab_stop(ancho, WD_TAB_ALIGNMENT.RIGHT)
                anterior._p.append(om)
                anterior.add_run("\t" + t)
                p._p.getparent().remove(p._p)
                continue
        anterior = p
    for tabla in d.tables:
        tabla.style = s["Table Grid"] if "Table Grid" in [x.name for x in s] else tabla.style
        for fila in tabla.rows:
            for celda in fila.cells:
                for q in celda.paragraphs:
                    q.style = s["Table text"]
    return cambios


def numeracion_continua(d):
    """lnNumType en el sectPr: numeracion de linea continua en todo el documento."""
    for sec in d.sections:
        sectPr = sec._sectPr
        for viejo in sectPr.findall(qn("w:lnNumType")):
            sectPr.remove(viejo)
        ln = sectPr.makeelement(qn("w:lnNumType"), {})
        ln.set(qn("w:countBy"), "1")
        ln.set(qn("w:restart"), "continuous")
        ln.set(qn("w:distance"), "360")
        sectPr.append(ln)


print("\n" + "=" * 72)
print("CONVERSION")
print("=" * 72)
hay_plantilla = os.path.exists(PLANTILLA)
if not hay_plantilla:
    print("  FALTA la plantilla oficial en %s." % PLANTILLA)
    print("  Descargala de la revista y dejala ahi, o apunta RAET_PLANTILLA a")
    print("  su ruta. Sin ella pandoc produciria un .docx sin los estilos con")
    print("  nombre propio que exige la guia, de modo que no se convierte.")
    print("  Los .md del paquete si se regeneran.")

# Los .md se escriben siempre: son la version limpia y la anonimizada del texto
# de hoy, y dejarlos sin tocar seria dejar en el paquete los de la corrida
# anterior. El .docx, en cambio, exige la plantilla; sin ella se RETIRA el de
# antes, porque un .docx viejo en el paquete es lo que se acaba enviando.
for nombre, cuerpo in versiones.items():
    io.open(os.path.join(SALIDA, nombre + ".md"),
            "w", encoding="utf-8").write(cuerpo)
    if not hay_plantilla:
        viejo = os.path.join(SALIDA, nombre + ".docx")
        if os.path.exists(viejo):
            os.remove(viejo)
            print("  retirado el .docx anterior %s.docx" % nombre)

for nombre, cuerpo in (versiones.items() if hay_plantilla else ()):
    md_tmp = os.path.join(SALIDA, nombre + ".md")
    docx_out = os.path.join(SALIDA, nombre + ".docx")
    # Sin implicit_figures: la imagen va sola y su pie esta en "Pies de figura".
    cmd = [PANDOC, md_tmp, "-f", "markdown-implicit_figures", "-o", docx_out,
           "--reference-doc", PLANTILLA]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  [{nombre}] pandoc fallo: {r.stderr[:300]}")
        continue

    d = docx.Document(docx_out)
    cambiados = estilizar(d)
    numeracion_continua(d)
    # La guia pide revisar las propiedades del archivo: van a revision ciega
    # el anonimizado y el suplementario.
    if nombre.endswith("_anonimizado") or nombre.startswith("MATERIAL_SUPL"):
        cp = d.core_properties
        cp.author = cp.last_modified_by = cp.comments = ""
    d.save(docx_out)
    print(f"  [{nombre}] {len(d.paragraphs)} parrafos · {cambiados} reestilados · "
          f"{len(d.inline_shapes)} figuras · numeracion de linea activada")
    print(f"      -> {docx_out}")

# --------------------------------------------- 5. figuras en TIFF al paquete
# Se entregan con el numero que tienen en el manuscrito, que puede no ser el
# del archivo de origen si se ha renumerado por orden de cita.
dst = os.path.join(SALIDA, "figuras_TIFF_300ppp")
if os.path.isdir(dst):
    # Se vacia antes de copiar: una figura renombrada dejaba aqui la version
    # con el nombre viejo y el paquete terminaba con dos figuras 3.
    shutil.rmtree(dst)
os.makedirs(dst, exist_ok=True)
n_tif = 0
todas = dict(archivos)
if SUPL:
    todas.update(archivos_s)
for n, base in todas.items():
    tif = os.path.join(src_fig, base + ".tif")
    if os.path.exists(tif):
        resto = re.sub(r"^fig\d+_", "", base)
        shutil.copy2(tif, os.path.join(dst, f"figura{n}_{resto}.tif"))
        n_tif += 1
    else:
        print(f"  OJO: falta el TIFF de la Figura {n} ({base}.tif)")
for fn in disponibles:
    if fn.lower().endswith(".csv"):
        shutil.copy2(os.path.join(src_fig, fn), os.path.join(dst, fn))
print(f"\n{n_tif} figuras TIFF copiadas a {dst}")

print("\nContenido del paquete de envio:")
for raiz, _, ficheros in os.walk(SALIDA):
    for fn in sorted(ficheros):
        fp = os.path.join(raiz, fn)
        print(f"  {os.path.relpath(fp, SALIDA):52} {os.path.getsize(fp)/1e6:6.2f} MB")
