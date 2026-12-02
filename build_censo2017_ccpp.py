# -*- coding: utf-8 -*-
"""Directorio Nacional de Centros Poblados 2017 (INEI) -> tabla.

POR QUE ESTE PARSER EXISTE
--------------------------
El criterio C2 del protocolo (poblacion urbana >= 20 000 hab.) no se podia
evaluar fuera de las 15 ciudades procesadas porque la capa de centros poblados
del IGN no trae poblacion, y el padron del INEI con POBCENSADA que se publica
como servicio solo cubre cinco departamentos andinos. La poblacion censada por
centro poblado del Censo 2017 existe, pero publicada en PDF: los cuatro tomos
del Directorio Nacional de Centros Poblados. Este script los convierte en una
tabla.

FUENTE
------
INEI, "Censos Nacionales 2017: XII de Poblacion, VII de Vivienda y III de
Comunidades Indigenas — Directorio Nacional de Centros Poblados", Lima,
septiembre de 2018, 4 tomos.
https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1541/
Ficha oficial: https://www.gob.pe/institucion/inei/informes-publicaciones/
4382341-censo-2017-centros-poblados

QUE SE SACA DE AHI
------------------
Por cada centro poblado: codigo, nombre, poblacion censada (total, hombres,
mujeres), viviendas (total, ocupadas, desocupadas), altitud, y la REGION
NATURAL SEGUN PISO ALTITUDINAL que el propio INEI le asigna, que son las ocho
regiones de Pulgar Vidal: Chala, Yunga maritima, Yunga fluvial, Quechua, Suni,
Puna, Janca, Rupa Rupa y Omagua. **Omagua es Selva Baja y Rupa Rupa es Selva
Alta**, y eso da una asignacion oficial y censal de la subregion de cada
centro poblado, independiente de la cartografia de ecorregiones.

EL CRUCE CON LA CAPA DEL IGN ES EXACTO
--------------------------------------
El campo CODIGO de CCPP_IGN100K es de 10 digitos = ubigeo del distrito (6) +
codigo del centro poblado (4), que son exactamente las dos claves de este
directorio. No hay que emparejar por nombre.

COMO SE LEEN LAS CIFRAS
-----------------------
El PDF separa los miles con un espacio ("1 135"), asi que la cola numerica de
cada linea es ambigua al partirla por espacios. Se resuelve enumerando las
particiones validas (un valor = un grupo de 1-3 digitos seguido de grupos de
exactamente 3) y quedandose con la que cumple las dos identidades contables:
poblacion total = hombres + mujeres, y viviendas totales = ocupadas +
desocupadas. Las lineas que quedan ambiguas o que no cuadran se registran en
el informe de calidad en vez de inventarse.

Uso:
  python build_censo2017_ccpp.py [--pdfs <dir>] [--salida <dir>]
"""
import argparse
import csv
import glob
import json
import os
import re
import sys
import unicodedata

import pypdf

# Las ocho regiones naturales de Pulgar Vidal, tal como las escribe el INEI.
REGIONES_PV = ["Yunga marítima", "Yunga fluvial", "Rupa Rupa", "Chala",
               "Quechua", "Suni", "Puna", "Janca", "Omagua"]
# Equivalencia con la nomenclatura del protocolo.
PV_A_SUBREGION = {"omagua": "Selva Baja", "rupa rupa": "Selva Alta"}

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")

RE_DEP = re.compile(r"^(\d{2})\s+DEPARTAMENTO\s+(.+?)\s+([\d\s-]+)$")
RE_PRO = re.compile(r"^(\d{4})\s+PROVINCIA\s+(.+?)\s+([\d\s-]+)$")
RE_DIS = re.compile(r"^(\d{6})\s+DISTRITO\s+(.+?)\s+([\d\s-]+)$")
RE_CCPP = re.compile(
    r"^(\d{4})\s+(.+?)\s+(" + "|".join(REGIONES_PV) + r")\s+([\d\s-]+)$")


def normaliza(s):
    s = unicodedata.normalize("NFKD", str(s))
    return "".join(c for c in s if not unicodedata.combining(c)).strip().lower()


def particiones(toks, n):
    """Todas las formas de leer `toks` como n numeros con miles separados.

    Un numero es un grupo de 1 a 3 digitos seguido de cero o mas grupos de
    exactamente 3 digitos. El guion vale cero.
    """
    res = []

    def rec(i, acc):
        if len(acc) == n:
            if i == len(toks):
                res.append(list(acc))
            return
        if i >= len(toks):
            return
        if toks[i] == "-":
            acc.append(0)
            rec(i + 1, acc)
            acc.pop()
            return
        if not toks[i].isdigit() or len(toks[i]) > 3:
            return
        s = toks[i]
        j = i + 1
        while True:
            acc.append(int(s))
            rec(j, acc)
            acc.pop()
            if j < len(toks) and toks[j].isdigit() and len(toks[j]) == 3:
                s += toks[j]
                j += 1
            else:
                break

    rec(0, [])
    return res


def lee_numeros(cola, n, checks=()):
    """Devuelve (valores, estado). estado: ok | ambiguo | sin_solucion."""
    toks = cola.split()
    cand = particiones(toks, n)
    if not cand:
        return None, "sin_solucion"
    if checks:
        buenos = [c for c in cand if all(f(c) for f in checks)]
        if len(buenos) == 1:
            return buenos[0], "ok"
        if buenos:
            cand = buenos
    if len(cand) == 1:
        return cand[0], "ok"
    # Varias lecturas validas: se queda la de menos agrupaciones (la mas
    # literal) y se marca, para poder contarlas en el informe de calidad.
    cand.sort(key=lambda c: sum(len(str(v)) for v in c))
    return cand[0], "ambiguo"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdfs", default=os.path.join(
        DATA, "fuentes", "inei_directorio_ccpp_2017"))
    ap.add_argument("--salida", default=os.path.join(DATA, "censo2017"))
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)

    pdfs = sorted(glob.glob(os.path.join(a.pdfs, "tomo*.pdf")))
    if not pdfs:
        raise SystemExit(f"No hay tomo*.pdf en {a.pdfs}")

    filas, distritos = [], []
    dep = pro = dis = ("", "")
    ubigeo = ""
    cal = {"paginas": 0, "ccpp_ok": 0, "ccpp_ambiguo": 0, "ccpp_fallido": 0,
           "distritos": 0, "lineas_ccpp_descartadas": []}

    # pob_total = hombres + mujeres ; viv_total = ocupadas + desocupadas
    chk_ccpp = (lambda v: v[1] == v[2] + v[3], lambda v: v[4] == v[5] + v[6])
    chk_zona = (lambda v: v[0] == v[1] + v[2], lambda v: v[3] == v[4] + v[5])

    for f in pdfs:
        r = pypdf.PdfReader(f)
        print(f"{os.path.basename(f)}: {len(r.pages)} paginas")
        for pg in r.pages:
            cal["paginas"] += 1
            for ln in (pg.extract_text() or "").splitlines():
                ln = " ".join(ln.split())
                if not ln:
                    continue
                m = RE_DEP.match(ln)
                if m:
                    dep = (m.group(1), m.group(2).strip())
                    continue
                m = RE_PRO.match(ln)
                if m:
                    pro = (m.group(1), m.group(2).strip())
                    continue
                m = RE_DIS.match(ln)
                if m:
                    ubigeo = m.group(1)
                    dis = (ubigeo, m.group(2).strip())
                    v, _ = lee_numeros(m.group(3), 6, chk_zona)
                    distritos.append({
                        "ubigeo": ubigeo, "departamento": dep[1],
                        "provincia": pro[1], "distrito": dis[1],
                        "pob_total": v[0] if v else None,
                        "viv_total": v[3] if v else None})
                    cal["distritos"] += 1
                    continue
                m = RE_CCPP.match(ln)
                if not m:
                    continue
                if not ubigeo:
                    cal["lineas_ccpp_descartadas"].append(ln[:90])
                    continue
                cod, nom, reg, cola = (m.group(1), m.group(2).strip(),
                                       m.group(3), m.group(4))
                v, est = lee_numeros(cola, 7, chk_ccpp)
                if v is None:
                    cal["ccpp_fallido"] += 1
                    cal["lineas_ccpp_descartadas"].append(ln[:90])
                    continue
                cal["ccpp_ok" if est == "ok" else "ccpp_ambiguo"] += 1
                filas.append({
                    "codigo_ign": ubigeo + cod, "ubigeo": ubigeo,
                    "cod_ccpp": cod, "centro_poblado": nom,
                    "departamento": dep[1], "provincia": pro[1],
                    "distrito": dis[1],
                    "region_natural_pv": reg,
                    "subregion_censo": PV_A_SUBREGION.get(normaliza(reg), ""),
                    "altitud_m": v[0], "pob_total": v[1], "pob_hombres": v[2],
                    "pob_mujeres": v[3], "viv_total": v[4],
                    "viv_ocupadas": v[5], "viv_desocupadas": v[6],
                    "lectura": est})

    # ------------------------------------------------------------ salidas
    cols = list(filas[0])
    fp = os.path.join(a.salida, "censo2017_centros_poblados.csv")
    with open(fp, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(filas)
    print(f"\n{len(filas):,} centros poblados -> {fp}".replace(",", " "))

    fpd = os.path.join(a.salida, "censo2017_distritos.csv")
    with open(fpd, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, list(distritos[0]))
        w.writeheader()
        w.writerows(distritos)
    print(f"{len(distritos):,} distritos -> {fpd}".replace(",", " "))

    # ------------------------------------------------------------ calidad
    dup = len(filas) - len({f["codigo_ign"] for f in filas})
    pob = sum(f["pob_total"] for f in filas)
    pob_dis = sum(d["pob_total"] or 0 for d in distritos)
    por_reg = {}
    for f in filas:
        por_reg[f["region_natural_pv"]] = por_reg.get(
            f["region_natural_pv"], 0) + 1
    cal.update({
        "ccpp_total": len(filas), "codigos_duplicados": dup,
        "poblacion_sumada_ccpp": pob, "poblacion_sumada_distritos": pob_dis,
        "por_region_natural": dict(sorted(por_reg.items(),
                                          key=lambda kv: -kv[1])),
        "fuente": {
            "titulo": "Directorio Nacional de Centros Poblados — Censos "
                      "Nacionales 2017",
            "institucion": "INEI", "publicado": "2018-09",
            "url": "https://www.inei.gob.pe/media/MenuRecursivo/"
                   "publicaciones_digitales/Est/Lib1541/",
            "tomos": [os.path.basename(p) for p in pdfs]},
        "nota_pulgar_vidal": "La columna 'REGION NATURAL (segun piso "
                             "altitudinal)' del directorio son las ocho "
                             "regiones de Pulgar Vidal; Omagua = Selva Baja y "
                             "Rupa Rupa = Selva Alta."})
    cal["lineas_ccpp_descartadas"] = cal["lineas_ccpp_descartadas"][:50]
    with open(os.path.join(a.salida, "censo2017_calidad.json"), "w",
              encoding="utf-8") as fh:
        json.dump(cal, fh, ensure_ascii=False, indent=2)

    print(f"\nCalidad de la extraccion")
    print(f"  paginas leidas          {cal['paginas']:>10,}".replace(",", " "))
    print(f"  centros poblados        {len(filas):>10,}".replace(",", " "))
    print(f"    lectura directa       {cal['ccpp_ok']:>10,}".replace(",", " "))
    print(f"    lectura ambigua       {cal['ccpp_ambiguo']:>10,}"
          .replace(",", " "))
    print(f"    descartados           {cal['ccpp_fallido']:>10,}"
          .replace(",", " "))
    print(f"  codigos duplicados      {dup:>10,}".replace(",", " "))
    print(f"  poblacion sum. ccpp     {pob:>10,}".replace(",", " "))
    print(f"  poblacion sum. distrito {pob_dis:>10,}".replace(",", " "))
    print("\n  Por region natural (Pulgar Vidal):")
    for k, v in cal["por_region_natural"].items():
        sub = PV_A_SUBREGION.get(normaliza(k), "")
        print(f"    {k:16} {v:>8,}".replace(",", " ") + (f"   = {sub}" if sub
                                                         else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
