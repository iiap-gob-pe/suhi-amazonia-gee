# -*- coding: utf-8 -*-
"""Comprueba los limites de la plantilla RAET y genera los dos .docx.

1. verifica titulo, highlights, resumenes y palabras clave contra los limites
   reales de la guia (ver las constantes y su nota de verificacion mas abajo);
2. convierte el .md con pandoc usando la plantilla oficial como reference-doc;
3. reasigna los estilos con nombre propio de la plantilla (PaperTitle, Bodytext...);
4. activa la numeracion de linea continua que exige la guia;
5. produce ademas la copia anonimizada para la revision ciega.
"""
import io
import os
import re
import shutil
import subprocess
import sys

import docx
from docx.oxml.ns import qn

AQUI = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(AQUI, "MANUSCRITO_RAET_v5_universo30.md")
# La plantilla oficial se descarga de la revista; vivia en %TEMP% y el borrado
# periodico se la lleva, asi que se acepta junto al codigo o por variable.
PLANTILLA = os.environ.get("RAET_PLANTILLA") or os.path.join(
    AQUI, "plantilla", "raet_plantilla.docx")
SALIDA = os.path.join(AQUI, "envio_RAET")
PANDOC = r"C:\ProgramData\Anaconda3\Scripts\pandoc.exe"
# Las ocho figuras y la tabla las deja `fig_articulo_raet.py` aqui.
FIGURAS = "figuras_articulo"
N_FIGURAS = 8

if not os.path.exists(MD):
    sys.exit("No existe el manuscrito %s" % MD)
texto = io.open(MD, encoding="utf-8").read()
print("Manuscrito:", os.path.basename(MD))

# ---------------------------------------------------------------- 1. controles
print("=" * 72)
print("CONTROLES DE LA PLANTILLA")
print("=" * 72)

# Limites verificados el 2026-12-07 contra la guia de la revista
# (https://polipapers.upv.es/index.php/raet/Guidelines). Los que traia el guion
# no estaban: el resumen admitia 300 palabras cuando el maximo es 250, las
# palabras clave pedian un minimo de cinco cuando la regla es de cuatro a seis
# -de modo que no avisaba de que hubiera siete-, los highlights se limitaban a
# cinco cuando se admiten seis, y no habia control del titulo, que tiene maximo.
PALABRAS_RESUMEN = 250     # la guia pide 200 como objetivo y 250 como maximo
PALABRAS_TITULO = 15
HIGHLIGHTS = (3, 6)
CLAVES = (4, 6)

ok = True

titulos = [l[2:].strip() for l in texto.splitlines() if l.startswith("# ")]
for t in titulos[:2]:
    n = len(re.findall(r"\S+", t))
    marca = "OK " if n <= PALABRAS_TITULO else "FUERA"
    if n > PALABRAS_TITULO:
        ok = False
    print(f"[{marca:5}] Titulo: {n} palabras (max {PALABRAS_TITULO}) · {t[:60]}")

bloque = texto.split("## Highlights", 1)[1].split("---", 1)[0]
hl = [l[2:].strip() for l in bloque.splitlines() if l.startswith("- ")]
marca = "OK " if HIGHLIGHTS[0] <= len(hl) <= HIGHLIGHTS[1] else "FUERA"
if not HIGHLIGHTS[0] <= len(hl) <= HIGHLIGHTS[1]:
    ok = False
print(f"\n[{marca:5}] Highlights: {len(hl)} (la guia pide %d-%d)"
      % HIGHLIGHTS)
for h in hl:
    n = len(h)
    # La guia no fija longitud por highlight; el intervalo es criterio propio
    # para que quepan en una linea y digan algo, y por eso no hace fallar.
    print(f"  [{'ok ' if 85 <= n <= 125 else 'largo' if n > 125 else 'corto'}]"
          f" {n:3} car. · {h}")

for titulo, limite in (("Resumen", PALABRAS_RESUMEN),
                       ("Abstract", PALABRAS_RESUMEN)):
    cuerpo = texto.split(f"## {titulo}", 1)[1].split("**Palabras clave", 1)[0]
    cuerpo = cuerpo.split("**Keywords", 1)[0]
    pal = len(re.findall(r"\S+", re.sub(r"[*_>]", "", cuerpo)))
    marca = "OK " if pal <= limite else "FUERA"
    if pal > limite:
        ok = False
    print(f"\n[{marca:5}] {titulo}: {pal} palabras (max {limite})")

for titulo, clave in (("Palabras clave", "**Palabras clave:**"),
                      ("Keywords", "**Keywords:**")):
    linea = texto.split(clave, 1)[1].split("\n\n", 1)[0]
    n = len([x for x in linea.replace("\n", " ").split(";") if x.strip()])
    marca = "OK " if CLAVES[0] <= n <= CLAVES[1] else "FUERA"
    if not CLAVES[0] <= n <= CLAVES[1]:
        ok = False
    print(f"[{marca:5}] {titulo}: {n} terminos (la guia pide %d-%d)" % CLAVES)

print("\nControles:", "TODOS OK" if ok else "HAY ALGUNO FUERA DE RANGO")

# ---------------------------------------------------- 2. preparar los dos .md
os.makedirs(SALIDA, exist_ok=True)
limpio = re.sub(r"<!--.*?-->\s*", "", texto, flags=re.S)
limpio = re.sub(r"(?m)^---\s*$", "", limpio)

anon = limpio
anon = re.sub(
    r"\*\*Autores:\*\*.*?(?=\n## Highlights)",
    "**[Autoría retirada para la revisión anónima]**\n\n", anon, flags=re.S)
for sec in ("Agradecimientos", "Financiación", "Contribuciones de los autores"):
    anon = re.sub(rf"(## {sec}\n\n).*?(?=\n## )",
                  rf"\1[Retirado para la revisión anónima]\n\n", anon, flags=re.S)
anon = anon.replace("Instituto de Investigaciones de la Amazonía Peruana (IIAP)",
                    "[institución]")
anon = anon.replace("el autor utilizó", "los autores utilizaron")

versiones = {"MANUSCRITO_RAET_completo": limpio,
             "MANUSCRITO_RAET_anonimizado": anon}

# -------------------------------------------------- 3. conversion y estilado
MAPA = {"Title": "PaperTitle", "Heading 1": "Heading", "Heading 2": "Subheading",
        "Heading 3": "Subheading", "Normal": "Bodytext",
        "First Paragraph": "Bodytext", "Body Text": "Bodytext",
        "Compact": "Bodytext"}


def estilos_disponibles(d):
    return {s.name for s in d.styles}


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
    cmd = [PANDOC, md_tmp, "-f", "markdown", "-o", docx_out,
           "--reference-doc", PLANTILLA]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  [{nombre}] pandoc fallo: {r.stderr[:300]}")
        continue

    d = docx.Document(docx_out)
    disp = estilos_disponibles(d)
    cambiados = 0
    for p in d.paragraphs:
        destino = MAPA.get(p.style.name)
        if destino and destino in disp:
            p.style = d.styles[destino]
            cambiados += 1
    numeracion_continua(d)
    d.save(docx_out)
    print(f"  [{nombre}] {len(d.paragraphs)} parrafos · "
          f"{cambiados} reestilados · numeracion de linea activada")
    print(f"      -> {docx_out}")

# --------------------------------------------- 4. figuras en TIFF al paquete
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402

src = os.path.join(config.OUTPUT_DIR, FIGURAS)
dst = os.path.join(SALIDA, "figuras_TIFF_300ppp")
if os.path.isdir(src):
    # Se vacia antes de copiar: una figura renombrada dejaba aqui la version
    # con el nombre viejo y el paquete terminaba con dos figuras 3.
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    os.makedirs(dst, exist_ok=True)
    n = 0
    for fn in sorted(os.listdir(src)):
        if fn.lower().endswith((".tif", ".csv")):
            shutil.copy2(os.path.join(src, fn), os.path.join(dst, fn))
            n += 1 if fn.lower().endswith(".tif") else 0
    print(f"\n{n} figuras TIFF copiadas a {dst}")
    if n != N_FIGURAS:
        print(f"  OJO: el manuscrito cita {N_FIGURAS} figuras y hay {n}; "
              f"vuelve a ejecutar fig_articulo_raet.py")
else:
    print(f"\nNo existe {src}: ejecuta antes fig_articulo_raet.py")

print("\nContenido del paquete de envio:")
for raiz, _, ficheros in os.walk(SALIDA):
    for fn in sorted(ficheros):
        fp = os.path.join(raiz, fn)
        print(f"  {os.path.relpath(fp, SALIDA):52} {os.path.getsize(fp)/1e6:6.2f} MB")
