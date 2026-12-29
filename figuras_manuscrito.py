# -*- coding: utf-8 -*-
"""Coloca figuras y tablas de un manuscrito en la seccion que las cita.

Formato "integrado": cada figura va justo despues del parrafo que la cita por
primera vez, como imagen seguida de su pie (**Figura N.** ...), y cada tabla
con su titulo encima (**Tabla N.** ...), que es como maqueta la revista.

Formato "en bloques": tablas y pies reunidos tras las referencias en
'## Tablas' y '## Pies de figura', sin imagenes, como estaba el manuscrito
hasta el 2026-12-29. `integrar` pasa del segundo al primero.

Uso como guion, para convertir un .md en bloques al formato integrado:

    python figuras_manuscrito.py MANUSCRITO.md [S]

El segundo argumento, "S", indica el suplementario (Figura S1, Tabla S1...).
El archivo de cada figura sale del comentario `<!-- archivos_figura: 1=...;
2=... -->` del manuscrito o, si no lo hay, de figN_*.png.
"""
import io
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
FIGURAS = "figuras_articulo"
RE_IMG = re.compile(r"^!\[[^\]]*\]\(<?([^)>]+)>?\)", re.M)


def carpeta_figuras():
    sys.path.insert(0, AQUI)
    import config
    return os.path.join(config.OUTPUT_DIR, FIGURAS)


def ruta_md(png):
    """Ruta de la imagen relativa al repositorio, con barras normales.

    Relativa para que la vista previa del editor la muestre; el guion de envio
    la vuelve absoluta antes de llamar a pandoc.
    """
    return os.path.relpath(png, AQUI).replace(os.sep, "/")


def en_bloques(doc):
    return re.search(r"(?m)^## Pies de figura[ \t]*$", doc) is not None


def _bloque_final(doc, titulo):
    return re.search(rf"(?ms)^## {titulo}[ \t]*\n(.*?)(?=^## |\Z)", doc)


def reparto_declarado(doc):
    reparto = {}
    m = re.search(r"<!--\s*archivos_figura:(.*?)-->", doc, re.S)
    if m:
        for par in m[1].split(";"):
            if "=" in par:
                k, v = par.split("=", 1)
                reparto[k.strip()] = v.strip()
    return reparto


def figuras_en_bloques(doc, src_fig, pref=""):
    """(numeros, {n: base}, avisos) de un .md en bloques."""
    avisos = []
    m = _bloque_final(doc, "Pies de figura")
    pies = m[1] if m else ""
    nums = [pref + n for n in
            re.findall(rf"(?m)^\*\*Figura {pref}(\d+)\.\*\*", pies)]
    reparto = reparto_declarado(doc)
    disponibles = sorted(os.listdir(src_fig)) if os.path.isdir(src_fig) else []
    arch = {}
    for n in nums:
        base = reparto.get(n)
        if base is None and not pref:
            cand = [f[:-4] for f in disponibles
                    if re.match(rf"fig{n}_.*\.png$", f, re.I)]
            base = cand[0] if len(cand) == 1 else None
        if base and os.path.exists(os.path.join(src_fig, base + ".png")):
            arch[n] = base
        else:
            avisos.append(f"Figura {n}: no hay imagen ({base or 'sin archivo'})")
    return nums, arch, avisos


def figuras_integradas(doc, pref=""):
    """(numeros, {n: ruta de la imagen}, avisos) de un .md integrado.

    La imagen de cada figura es la que precede a su pie.
    """
    avisos = []
    nums, arch = [], {}
    ultima = None
    for linea in doc.splitlines():
        img = RE_IMG.match(linea.strip())
        if img:
            ultima = img[1]
            continue
        pie = re.match(rf"^\*\*Figura ({pref}\d+)\.\*\*", linea)
        if pie:
            nums.append(pie[1])
            if ultima:
                arch[pie[1]] = ultima
            else:
                avisos.append(f"Figura {pie[1]}: el pie no lleva imagen encima")
            ultima = None
        elif linea.strip():
            ultima = None
    return nums, arch, avisos


def integrar(doc, src_fig, arch, pref="", ruta=ruta_md):
    """Del formato en bloques al integrado. Devuelve (doc, piezas sin llamada).

    `arch` da el archivo base de cada figura y `ruta(png)` la ruta que se
    escribe en el enlace de la imagen.
    """
    piezas = {}
    m = _bloque_final(doc, "Pies de figura")
    if m:
        for p in re.finditer(rf"(?ms)^\*\*Figura ({pref}\d+)\.\*\*.*?(?=^\*\*Figura |\Z)",
                             m[1]):
            n = p[1]
            img = ""
            if n in arch:
                img = f"![]({ruta(os.path.join(src_fig, arch[n] + '.png'))}){{width=16cm}}\n\n"
            piezas[("Figura", n)] = img + p[0].strip()
    m = _bloque_final(doc, "Tablas")
    if m:
        for t in re.finditer(rf"(?ms)^\*\*Tabla ({pref}\d+)\.\*\*.*?(?=^\*\*Tabla |\Z)",
                             m[1]):
            piezas[("Tabla", t[1])] = t[0].strip()
    for titulo in ("Tablas", "Pies de figura"):
        mm = _bloque_final(doc, titulo)
        if mm:
            doc = doc[:mm.start()] + doc[mm.end():]
    # El reparto de archivos ya no hace falta: la imagen va en su enlace.
    doc = re.sub(r"<!--\s*archivos_figura:.*?-->\s*", "", doc, flags=re.S)
    # Separadores '---' que quedan colgando al final, donde estaban los
    # bloques retirados. Los del cuerpo se conservan: la auditoria delimita
    # algunas secciones con ellos.
    doc = re.sub(r"(\s*\n---[ \t]*)+\s*\Z", "\n", doc)

    ini = re.search(r"(?m)^## (?:1\. |S1\. )", doc)
    fin = re.search(r"(?m)^## Referencias", doc)
    a, b = (ini.start() if ini else 0), (fin.start() if fin else len(doc))
    pendientes = dict(piezas)
    salida = []
    for p in re.split(r"(\n\s*\n)", doc[a:b]):
        salida.append(p)
        if not p.strip() or p.lstrip().startswith(("#", "|", "![", "**Figura", "**Tabla")):
            continue
        texto_p = re.sub(r"[*_]", "", p)
        aqui = []
        for clase in ("Figura", "Tabla"):
            for g in re.finditer(
                    rf"{clase}s? ((?:{pref}\d+)(?:(?:, | y |–|-)(?:{pref}\d+))*)", texto_p):
                partes = re.split(r", | y |–|-", g[1])
                if "–" in g[1] or "-" in g[1]:
                    i0, i1 = (int(re.sub(r"\D", "", x)) for x in partes[:2])
                    partes = [f"{pref}{i}" for i in range(i0, i1 + 1)]
                for n in partes:
                    if (clase, n) in pendientes and (clase, n) not in aqui:
                        aqui.append((clase, n))
        for clave in aqui:
            salida.append("\n\n" + pendientes.pop(clave))
    doc = doc[:a] + "".join(salida) + doc[b:]
    if pendientes:
        doc = (doc.rstrip() + "\n\n## Figuras y tablas sin llamada\n\n"
               + "\n\n".join(pendientes.values()) + "\n")
    return doc, [f"{c} {n}" for c, n in pendientes]


if __name__ == "__main__":
    fp = sys.argv[1]
    pref = sys.argv[2] if len(sys.argv) > 2 else ""
    doc = io.open(fp, encoding="utf-8").read()
    if not en_bloques(doc):
        sys.exit(f"{fp} ya esta en formato integrado.")
    src = carpeta_figuras()
    nums, arch, avisos = figuras_en_bloques(doc, src, pref)
    for a in avisos:
        print("OJO:", a)
    nuevo, sueltas = integrar(doc, src, arch, pref)
    if sueltas:
        print("OJO, sin llamada en el texto (van al final):", ", ".join(sueltas))
    io.open(fp, "w", encoding="utf-8", newline="\n").write(nuevo)
    n_tab = len(re.findall(r"(?m)^\*\*Tabla " + pref + r"\d+\.\*\*", nuevo))
    print(f"{fp}: {len(nums)} figuras y {n_tab} tablas integradas")
