# -*- coding: utf-8 -*-
"""Regenera las tablas de cifras del manuscrito desde cifras_manuscrito.json.

Hasta el 2026-12-13 las tablas 3, 5, 6 y 7 se mantenian A MANO en el .md. Eso
significaba que cualquier reproceso las dejaba desincronizadas del texto sin que
nada avisara, y asi ocurrio al subir COVERAGE_MIN a 0,80: `audita_manuscrito.py`
vigila las cifras de la PROSA, pero no sabe si las celdas de una tabla escrita a
mano siguen siendo las vigentes. De hecho la Tabla 6 declaraba treinta ciudades
en la era L8/L9 y la Tabla 7 las declaraba en sus cuatro filas, cuando el
universo medido son veintinueve.

Ahora las cuatro se DERIVAN de los mismos bloques del JSON de los que sale el
texto, de modo que no pueden discrepar:

    Tabla 3  <- nivel                    (una fila por ciudad)
    Tabla 5  <- escalon, escalon_regresion, escalon_placebo
    Tabla 6  <- eras
    Tabla 7  <- cobertura.hipotesis

Lo que este script NO toca son los pies de tabla: son prosa y afirman cosas
(cuantas ciudades, que supone la prueba de signos) que hay que decidir, no
formatear. Si una cifra del pie cambia, el pie se reescribe a mano.

Uso:
    python build_tablas_manuscrito.py              # muestra las tablas nuevas
    python build_tablas_manuscrito.py --aplicar    # las escribe en el manuscrito
    python build_tablas_manuscrito.py --tabla 6    # solo una de ellas
"""

from __future__ import annotations

import argparse
import io
import json
import os
import sys

import config

AQUI = os.path.dirname(os.path.abspath(__file__))
MS = os.path.join(AQUI, "MANUSCRITO_RAET_v5_universo30.md")

NOMBRES = {
    "aguaytia": u"Aguaytía", "atalaya": u"Atalaya",
    "aucayacu": u"Aucayacu", "bellavista": u"Bellavista",
    "contamana": u"Contamana", "iquitos": u"Iquitos",
    "juanjui": u"Juanjuí", "la_merced": u"La Merced",
    "lamas": u"Lamas", "mazamari": u"Mazamari",
    "moyobamba": u"Moyobamba", "nauta": u"Nauta",
    "nueva_cajamarca": u"Nueva Cajamarca", "oxapampa": u"Oxapampa",
    "pangoa": u"Pangoa", "pichanaqui": u"Pichanaqui",
    "pichari": u"Pichari", "pucallpa": u"Pucallpa",
    "puerto_maldonado": u"Puerto Maldonado", "requena": u"Requena",
    "rioja": u"Rioja", "san_ramon": u"San Ramón",
    "satipo": u"Satipo", "segunda_jerusalen": u"Segunda Jerusalén",
    "soritor": u"Soritor", "tarapoto": u"Tarapoto",
    "tingo_maria": u"Tingo María", "tocache": u"Tocache",
    "villa_rica": u"Villa Rica", "yurimaguas": u"Yurimaguas",
}

SUBREG = {
    "loreto_ucayali": u"llanura",
    "selva_alta_norte": u"selva alta norte",
    "selva_alta_central": u"selva alta central",
    "selva_sur": u"selva sur",
}

# Las tres series de la Tabla 5, con la clave que usa cada bloque: el de
# ventanas las abrevia y los otros dos no.
SERIES_5 = (
    (u"LST impermeable", "imp", "LST_impermeable"),
    (u"LST bosque de referencia", "bos", "LST_bosque"),
    (u"SUHI", "suhi", "SUHI"),
)


def coma(v, dec=2, signo=False):
    """Coma decimal y signo menos tipografico.

    Una pendiente que redondea a cero se escribe sin signo: "-0,00" sugiere un
    descenso que el dato no sostiene (caso Aguaytia, -0,0042 C/decada).
    """
    if v is None:
        return u"—"
    if signo and abs(v) < 0.5 * 10 ** (-dec):
        return ("%.*f" % (dec, 0.0)).replace(".", ",")
    s = ("%+.*f" if signo else "%.*f") % (dec, v)
    return s.replace(".", ",").replace("-", u"−")


def pval(p):
    if p is None:
        return u"—"
    if p < 0.001:
        return u"< 0,001"
    return ("%.3f" % p).replace(".", ",")


# --------------------------------------------------------------------------
# una funcion por tabla; cada una devuelve (cabecera, texto completo)

def tabla3(d):
    cab = (u"| Ciudad | Subregión | n años | SUHI (°C) | "
           u"*P*₉₅ sobre bosque (°C) | "
           u"Brecha anual emparejada (°C) | Sen (°C/década) | "
           u"*p* nominal (MK mod.) |")
    lin = [cab, u"|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in d["nivel"]:
        lin.append(u"| %s | %s | %d | %s | %s | %s | %s | %s |" % (
            NOMBRES.get(r["ciudad"], r["ciudad"].replace("_", " ").title()),
            SUBREG.get(r.get("subregion"), r.get("subregion") or u"—"),
            int(r["n_anios"]),
            coma(r.get("suhi_med_C")),
            coma(r.get("extremo_p95_med_C")),
            coma(r.get("brecha_C")),
            coma(r.get("sen_C_decada"), signo=True),
            pval(r.get("p_hr"))))
    return cab, u"\n".join(lin)


def tabla5(d):
    cab = (u"| Serie | Ventanas (°C) | Salto en 2013, ec. (2) (°C) | "
           u"Tendencia, ec. (2) (°C/década) | Signos negativos | *p* | "
           u"Otros cortes con signo consistente |")
    lin = [cab, u"|---|---:|---:|---:|---:|---:|---|"]
    ven, reg, pla = d["escalon"], d["escalon_regresion"], d["escalon_placebo"]
    corte = reg.get("corte", 2013)
    for etq, k_ven, k_reg in SERIES_5:
        s = pla["series"][k_reg]
        # El recuento de signos y su p salen del perfil placebo EN EL ANO DE
        # HIPOTESIS, no de un corte cualquiera: son el mismo contraste que la
        # columna del salto.
        fila = next((x for x in s["perfil"] if x["corte"] == corte), None)
        # "Otros" excluye el ano de hipotesis: 2013 esta preespecificado y su
        # contraste ocupa ya las columnas del salto y de la p. Dejarlo aqui lo
        # contaria dos veces y haria pasar por placebo el corte que no lo es.
        otros = [c for c in (s.get("cortes_con_signo_consistente") or [])
                 if c != corte]
        lin.append(u"| %s | %s | %s | %s | %s | %s | %s |" % (
            etq,
            coma(ven[k_ven]["salto_C"], signo=True),
            coma(reg[k_reg]["salto_C"], signo=True),
            coma(reg[k_reg]["tendencia_C_decada"], signo=True),
            (u"%d / %d" % (fila["negativos"], fila["n"])) if fila else u"—",
            pval(fila["p_signos"]) if fila else u"—",
            u", ".join(str(c) for c in otros) or u"ninguno"))
    return cab, u"\n".join(lin)


def tabla6(d):
    e = d["eras"]
    etqs = list(e.keys())
    cab = u"| | %s |" % u" | ".join(
        u"%s (%d–%d)" % (k, e[k]["periodo"][0], e[k]["periodo"][1])
        for k in etqs)
    lin = [cab, u"|---|" + u"|".join(u"---:" for _ in etqs) + u"|"]

    def fila(etq, f):
        return u"| %s | %s |" % (etq, u" | ".join(f(e[k]) for k in etqs))

    lin.append(fila(u"LST impermeable",
                    lambda v: coma(v["LST_impermeable"], signo=True) + u" °C/década"))
    lin.append(fila(u"LST bosque de referencia",
                    lambda v: coma(v["LST_bosque"], signo=True)))
    lin.append(fila(u"SUHI", lambda v: coma(v["SUHI"], signo=True)))
    lin.append(fila(u"Cociente de medianas de pendientes forestal/urbana (descriptivo)",
                    lambda v: u"%.0f %%" % (100 * v["bosque_sobre_impermeable"])
                    if v.get("bosque_sobre_impermeable") is not None else u"—"))
    lin.append(fila(u"Acoplamiento impermeable–bosque",
                    lambda v: u"r = %s" % coma(v["acoplamiento_r"], 3)))
    lin.append(fila(u"Ciudades con tendencia positiva de la SUHI",
                    lambda v: u"%d / %d" % (v["suhi_al_alza"], v["n_ciudades"])))
    return cab, u"\n".join(lin)


def tabla7(d):
    cab = u"| Hipótesis contrastada | R² | r | n |"
    lin = [cab, u"|---|---:|---:|---:|"]
    h = d["cobertura"]["hipotesis"]
    orden = (
        ("perdida_acumulada_de_bosque", u"Pérdida acumulada de bosque"),
        ("crecimiento_area_impermeable",
         u"Crecimiento del área impermeable (factor último / primer año "
         u"disponible de cobertura)"),
        ("cambio_decenal_area_impermeable", u"Cambio decenal del área impermeable"),
        ("cambio_decenal_area_bosque", u"Cambio decenal del área de bosque"),
    )
    for k, etq in orden:
        v = h.get(k)
        if not v:
            continue
        # Un R2 por debajo de la milesima se escribe "< 0,001", como las p:
        # "0,000" se lee como ausencia de asociacion medida y no como una
        # asociacion medida y nula.
        r2 = u"< 0,001" if v["R2"] < 0.0005 else coma(v["R2"], 3)
        lin.append(u"| %s | %s | %s | %d |"
                   % (etq, r2, coma(v["r"], 3, signo=True), int(v["n"])))
    return cab, u"\n".join(lin)


TABLAS = {3: tabla3, 5: tabla5, 6: tabla6, 7: tabla7}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--tabla", type=int, action="append",
                    choices=sorted(TABLAS), help="solo estas (por defecto, todas)")
    a = ap.parse_args()
    cuales = sorted(a.tabla) if a.tabla else sorted(TABLAS)

    fp = os.path.join(config.OUTPUT_DIR, "cifras_manuscrito.json")
    with io.open(fp, encoding="utf8") as fh:
        d = json.load(fh)

    nuevas = {}
    for n in cuales:
        cab, txt = TABLAS[n](d)
        nuevas[n] = (cab, txt)
        print(u"--- Tabla %d (%d filas)" % (n, txt.count(u"\n") - 1))
        if not a.aplicar:
            print()
            print(txt)
            print()
    if not a.aplicar:
        print(u"(nada escrito; use --aplicar)")
        return

    texto = io.open(MS, encoding="utf8").read()
    for n in cuales:
        cab, txt = nuevas[n]
        i = texto.find(cab)
        if i < 0:
            sys.exit(u"no encuentro la cabecera de la Tabla %d en el manuscrito" % n)
        if texto.find(cab, i + 1) >= 0:
            sys.exit(u"la cabecera de la Tabla %d aparece mas de una vez" % n)
        j = texto.find(u"\n\n", i)
        if j < 0:
            sys.exit(u"no encuentro el final de la Tabla %d" % n)
        viejas = texto[i:j].count(u"\n") - 1
        texto = texto[:i] + txt + texto[j:]
        print(u"Tabla %d: %d filas -> %d" % (n, viejas, txt.count(u"\n") - 1))
    io.open(MS, "w", encoding="utf8", newline="").write(texto)
    print(u"escrito %s" % os.path.basename(MS))


if __name__ == "__main__":
    main()
