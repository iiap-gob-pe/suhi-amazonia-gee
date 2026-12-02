# -*- coding: utf-8 -*-
"""Anexo N.o 1 del RATDUS: el SINCEP al ano 2025, de PDF a tabla.

QUE ES
------
El Reglamento de Acondicionamiento Territorial y Desarrollo Urbano Sostenible
(D.S. 022-2016-VIVIENDA) remata con un Anexo N.o 1 titulado "SISTEMA NACIONAL
DE CENTROS POBLADOS AL ANO 2025", que es el listado oficial de los centros
poblados dinamizadores del pais con, por cada uno:

  - POBLACION ESTIMADA AL 2,025
  - UNIDAD ESPACIAL              (sistema / subsistema al que pertenece)
  - JERARQUIA URBANA             (Metropoli Nacional, Ciudad Intermedia, ...)
  - RANGO                        (1er. a 9no.)
  - FUNCION                      (Centro Dinamizador Principal, Sustento a la
                                  Produccion Extractiva, ...)
  - TIPOLOGIA                    (Centro predominantemente Agricola y
                                  Comercial, ...)
  - FUNCION POLITICO-ADMINISTRATIVA  (Capital de Region, Municipalidad
                                      Provincial, Municipalidad Distrital)

Es la caracterizacion oficial de cada ciudad peruana, y da a la ficha de cada
mancha urbana del estudio algo que ninguna otra fuente aporta: que papel le
asigna el Estado a esa ciudad en su red urbana, mas alla de su tamano.

FUENTE
------
El Peruano, Normas Legales del sabado 24 de diciembre de 2016, paginas
607788-607809 (Anexo N.o 1 del D.S. 022-2016-VIVIENDA). Copia en
`data/fuentes/normativa/SINCEP_Anexo01_El_Peruano_2016.pdf`.

OJO CON LA POBLACION
--------------------
La columna es una **proyeccion hecha en 2016** para el ano 2025, no un dato
censal. No sustituye al Censo 2017 que evalua C3: se reporta al lado, y las
discrepancias entre las dos cifras son informacion util sobre que ciudades
crecieron mas o menos de lo que el Estado proyecto.

Uso:
  python build_sincep_anexo.py [--pdf <ruta>] [--salida <dir>]
"""
import argparse
import csv
import json
import os
import re
import sys
import unicodedata

import pypdf

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")

JERARQUIAS = [
    "Metrópoli Nacional", "Metrópoli Regional", "Ciudad Mayor Principal",
    "Ciudad Mayor", "Ciudad Intermedia Principal", "Ciudad Intermedia",
    "Ciudad Menor Principal", "Ciudad Menor", "Villa",
]
POLITICO = ["Capitales de Región", "Capital de Región",
            "Municipalidad Provincial", "Municipalidad Distrital",
            "Municipalidad de Centro Poblado", "Capital de Provincia",
            "Capital de Distrito"]
# Un renglon de ciudad: nombre + poblacion con miles separados por coma (o por
# apostrofo en los millones). NO se ancla al final de linea: el PDF deja a
# menudo el resto de la fila detras de la cifra ("IQUITOS 510,997 MACRO
# SISTEMA Metropoli Regional 2do."), y anclar hacia que esas ciudades (las
# grandes, justo las que interesan) se perdieran.
RE_FILA = re.compile(
    r"^[-–•\s]*([A-ZÁÉÍÓÚÑÜ][A-Za-zÁÉÍÓÚÑÜáéíóúñü .,'’\-/()]{2,60}?)\s+"
    r"(\d{1,3}(?:[’'][\d,]{3,}|(?:,\d{3})+))\b(.*)$")
# Cabeceras de agrupacion, que van ANTES de sus ciudades.
RE_MACRO = re.compile(r"^\s*MACRO\s*SISTEMA\b(.*)$", re.I)
RE_SIS = re.compile(r"^\s*SISTEMA\b(.*)$", re.I)
RE_SUB = re.compile(r"^\s*SUB\s*SISTEMA\b(.*)$", re.I)
RE_RANGO = re.compile(r"\b(\d{1,2})\s*(?:er|do|to|mo|vo|no|ro)\.")


def normaliza(s):
    s = unicodedata.normalize("NFKD", str(s))
    return " ".join("".join(c for c in s if not unicodedata.combining(c))
                    .lower().split())


def a_entero(s):
    return int(re.sub(r"[^\d]", "", s))


def busca_en(blob, opciones):
    """Primera de `opciones` que aparezca en el blob, ignorando saltos."""
    plano = " ".join(blob.split())
    pn = normaliza(plano)
    mejor, pos = "", 10 ** 9
    for o in opciones:
        i = pn.find(normaliza(o))
        if i >= 0 and i < pos:
            mejor, pos = o, i
    return mejor


def limpia(s, quitar):
    """Quita del blob los trozos ya asignados a otras columnas."""
    plano = " ".join(s.split())
    for q in quitar:
        if not q:
            continue
        plano = re.sub(re.escape(q), " ", plano, flags=re.I)
    plano = RE_RANGO.sub(" ", plano)
    plano = re.sub(r"\(\s*\)", " ", plano)
    return " ".join(plano.split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default=os.path.join(
        DATA, "fuentes", "normativa", "SINCEP_Anexo01_El_Peruano_2016.pdf"))
    ap.add_argument("--salida", default=os.path.join(DATA, "sincep"))
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)

    r = pypdf.PdfReader(a.pdf)
    # El anexo empieza donde aparece su titulo y acaba con los graficos.
    ini = fin = None
    for i, p in enumerate(r.pages):
        t = (p.extract_text() or "").upper()
        if ini is None and "ANEXO N° 1" in t and "SINCEP" in t:
            ini = i
        # El anexo acaba donde empieza el N.o 2 (zonificacion): sin este corte
        # se cuelan filas de las tablas de zonificacion como si fueran
        # ciudades ("CZ HASTA 300000").
        if ini is not None and i > ini and ("ANEXO N° 2" in t
                                            or "ANEXO Nº 2" in t):
            fin = i
            break
    if ini is None:
        raise SystemExit("No encuentro el Anexo N.o 1 en el PDF")
    fin = fin or len(r.pages)
    print(f"Anexo N.o 1: paginas {ini + 1} a {fin} del PDF")

    texto = "\n".join((r.pages[i].extract_text() or "")
                      for i in range(ini, fin))
    lineas = texto.splitlines()

    # Se recorren las lineas llevando la cuenta de en que macrosistema,
    # sistema y subsistema vamos: las cabeceras preceden a sus ciudades.
    marcas, macro, sis, sub = [], "", "", ""
    for i, l in enumerate(lineas):
        m = RE_SUB.match(l)
        if m:
            sub = m.group(1).strip()
            continue
        m = RE_MACRO.match(l)
        if m:
            macro, sis, sub = m.group(1).strip(), "", ""
            continue
        m = RE_SIS.match(l)
        if m and not RE_FILA.match(l):
            sis, sub = m.group(1).strip(), ""
            continue
        m = RE_FILA.match(l)
        if m:
            marcas.append((i, m.group(1).strip(), a_entero(m.group(2)),
                           m.group(3) or "", macro, sis, sub))
    print(f"{len(marcas)} renglones con nombre y poblacion")

    filas = []
    for k, (i, nombre, pob, cola, macro, sis, sub) in enumerate(marcas):
        j = marcas[k + 1][0] if k + 1 < len(marcas) else len(lineas)
        # La cola de la propia linea cuenta como atributo, y se descartan las
        # lineas de cabecera que caigan por medio.
        cuerpo = [x for x in lineas[i + 1:j]
                  if not (RE_MACRO.match(x) or RE_SUB.match(x)
                          or (RE_SIS.match(x) and not RE_FILA.match(x)))]
        blob = cola + "\n" + "\n".join(cuerpo)
        jer = busca_en(blob, JERARQUIAS)
        pol = busca_en(blob, POLITICO)
        mr = RE_RANGO.search(" ".join(blob.split()))
        rango = f"{mr.group(1)}.º" if mr else ""
        resto = limpia(blob, [jer, pol, "Centro Dinamizador", "(", ")",
                              "SISTEMA NACIONAL / MACROSISTEMA",
                              "MACRO SISTEMA", "MACROSISTEMA", "SUB SISTEMA",
                              "SISTEMA NACIONAL", "SISTEMA"])
        # La tipologia es la frase que empieza por "Centro"; lo demas, funcion.
        mt = re.search(r"(Centro\s+[Pp]redominantemente.*?)(?:$)", resto)
        tipologia = mt.group(1).strip() if mt else ""
        funcion = resto.replace(tipologia, "").strip(" ,;·") if tipologia \
            else resto
        if "dinamizador" in normaliza(blob):
            funcion = ("Centro Dinamizador "
                       + funcion).strip() if funcion else "Centro Dinamizador"
        filas.append({
            "centro_poblado": nombre, "pob_estimada_2025": pob,
            "macrosistema": macro, "sistema": sis, "unidad_espacial": sub,
            "jerarquia_urbana": jer, "rango": rango,
            "funcion": funcion[:200], "tipologia": tipologia[:200],
            "funcion_politico_administrativa": pol,
            "clave": normaliza(nombre)})

    fp = os.path.join(a.salida, "sincep_2025.csv")
    with open(fp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} centros poblados -> {fp}")

    cal = {"paginas_anexo": [ini + 1, fin], "filas": len(filas),
           "sin_jerarquia": sum(1 for x in filas if not x["jerarquia_urbana"]),
           "sin_rango": sum(1 for x in filas if not x["rango"]),
           "sin_tipologia": sum(1 for x in filas if not x["tipologia"]),
           "sin_politico": sum(1 for x in filas
                               if not x["funcion_politico_administrativa"]),
           "fuente": {
               "titulo": "Anexo N.o 1 — Sistema Nacional de Centros Poblados "
                         "al ano 2025",
               "norma": "D.S. 022-2016-VIVIENDA (RATDUS)",
               "publicacion": "El Peruano, Normas Legales, 24-12-2016, "
                              "pp. 607788-607809",
               "archivo": a.pdf},
           "aviso_poblacion": "La poblacion es una proyeccion hecha en 2016 "
                              "para 2025, no un dato censal; no sustituye al "
                              "Censo 2017 que evalua C3."}
    with open(os.path.join(a.salida, "sincep_2025_calidad.json"), "w",
              encoding="utf-8") as f:
        json.dump(cal, f, ensure_ascii=False, indent=2)
    print(f"  sin jerarquia {cal['sin_jerarquia']} · sin rango "
          f"{cal['sin_rango']} · sin tipologia {cal['sin_tipologia']} · "
          f"sin funcion pol. {cal['sin_politico']}")
    print("\nJerarquias encontradas:")
    cuenta = {}
    for x in filas:
        cuenta[x["jerarquia_urbana"] or "(vacia)"] = cuenta.get(
            x["jerarquia_urbana"] or "(vacia)", 0) + 1
    for k, v in sorted(cuenta.items(), key=lambda kv: -kv[1]):
        print(f"   {k or '(vacia)':32} {v:4}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
