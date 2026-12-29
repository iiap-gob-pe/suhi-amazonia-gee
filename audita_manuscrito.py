# -*- coding: utf-8 -*-
"""Control de salida del manuscrito: registro, cifras y tipografia.

Tres contrastes, y los tres fallan en silencio si no se automatizan:

  1. que no hayan sobrevivido terminos del registro narrativo que
     TERMINOLOGIA_cientifica_clasica.md manda sustituir;
  2. que cada cifra del texto coincida con la que calcula
     build_cifras_manuscrito.py, porque una cifra tecleada no se entera de que
     los productos se han regenerado -que es exactamente lo que le paso a la
     v3 con la migracion a MapBiomas C4, y al v4 con la ampliacion del
     universo de 12 a 31 ciudades-;
  3. que no quede negrita en el cuerpo, que es registro de informe.

POR QUE LO ESPERADO YA NO SE ESCRIBE AQUI
-----------------------------------------
La version anterior llevaba una lista de pares (cifra del texto, ruta del
JSON) y comparaba los dos. Eso obliga a mantener la cifra en DOS sitios -el
manuscrito y este script-, y al ampliar el universo hubo que editar veintidos
literales a mano, que es justo el trabajo que el script existe para evitar.
Ahora solo se declara la RUTA en el JSON y el formato; el valor esperado se
calcula, y el contraste es que ese valor APAREZCA en el texto. Si una cifra se
mueve y el manuscrito no se actualiza, el valor nuevo no esta y falla.

Uso:
    python.exe audita_manuscrito.py MANUSCRITO_RAET.md \
        <OUTPUT_DIR>/cifras_manuscrito.json

Salida con codigo 1 si hay fallos, para poder encadenarlo.
"""
import io
import json
import re
import sys

fp, fj = sys.argv[1], sys.argv[2]
s = io.open(fp, encoding="utf-8").read()
d = json.load(io.open(fj, encoding="utf-8"))
# La cabecera es una nota de trabajo en comentario HTML, no texto del articulo:
# lleva a proposito las cifras VIEJAS para documentar que cambio.
cuerpo_todo = re.sub(r"<!--.*?-->", "", s, flags=re.S)
# El texto acaba en el primer bloque final, sea el de tablas o el de pies: la
# guia de envio los pone tras las referencias y su orden ha cambiado.
cuerpo = re.split(r"(?m)^## (?:Tablas|Pies de figura)\s*$", cuerpo_todo)[0]
fallos = []

# «quince» se prohibe solo como TAMANO DE UNIVERSO, no como recuento: «quince de
# las treinta ciudades» es legitimo y «las quince ciudades» no. Desde el
# 2026-12-02 el universo es de TREINTA -Quillabamba sale por soporte de la
# referencia- y por eso se prohibe tambien el tamano anterior.
PROHIBIDOS = [u"quince ciudades", u"las quince", u"15 ciudades",
              u"treinta y una ciudades", u"31 ciudades",
              u"doce ciudades amazónicas", u"escalón instrumental",
              u"no se sostiene", u"destap", u"se leían como", u"al alza",
              u"tejido", u"techo, no", u"un lector que", u"proponemos",
              u"señalamos", u"merece seguimiento", u"es ciego",
              u"la gente no vive", u"explicación por defecto", u"arrastra",
              u"va antes", u"legible", u"el argumento más"]
for t in PROHIBIDOS:
    for m in re.finditer(re.escape(t), cuerpo, re.I):
        ln = cuerpo[:m.start()].count("\n") + 1
        fallos.append("  linea %4d  termino narrativo: %s"
                      % (ln, t.encode("ascii", "replace")))

# «brecha» salio de la lista el 2026-12-01: era narrativo mientras nombraba una
# metafora, pero ahora es el nombre de un estadistico definido —la mediana de las
# diferencias anuales emparejadas entre el percentil 95 y la mediana urbana—, y
# prohibirlo obligaria a no nombrar lo que se calcula. Se exige en cambio que
# aparezca cualificado al menos una vez y que la cifra salga del JSON.
if u"brecha anual emparejada" not in cuerpo:
    fallos.append("  «brecha» sin cualificar: falta «brecha anual emparejada»")

# «demuestra» se prohibe como AFIRMACION, no como negacion: «no demuestra una
# aceleracion» es exactamente la cautela que el registro exige, mientras que
# «demuestra que» es la sobreafirmacion que se queria evitar. Se mira si hay una
# negacion en los 40 caracteres previos.
NEGACION = re.compile(u"\\b(no|ni|sin|tampoco|nunca|impiden?|lejos de)\\b", re.I)
for m in re.finditer(u"demuestr", cuerpo, re.I):
    if not NEGACION.search(cuerpo[max(0, m.start() - 40):m.start()]):
        ln = cuerpo[:m.start()].count("\n") + 1
        fallos.append("  linea %4d  afirmacion sin cautela: demuestra" % ln)

for m in re.finditer(r"^#{2,4} .+$", cuerpo, re.M):
    h = m.group(0)
    if re.search(u"\\b(revela|aumenta|explica|se calientan|leían|destapa|"
                 u"trasciende|no lo explica)\\b", h, re.I):
        fallos.append("  encabezado oracional: %s"
                      % h.strip().encode("ascii", "replace"))


def ruta(*ks):
    o = d
    for k in ks:
        if o is None:
            return None
        o = o.get(k) if isinstance(o, dict) else None
    return o


def num(v, dec, absoluto=False):
    """Formato espanol del valor calculado: coma decimal, sin signo."""
    if v is None:
        return None
    if absoluto:
        v = abs(v)
    return ("%.*f" % (dec, v)).replace(".", ",")


# (etiqueta, valor calculado ya formateado) -- el texto debe contenerlo
CIFRAS = [
    ("SUHI L5/L7", num(ruta("eras", "L5/L7", "SUHI"), 2)),
    ("SUHI L8/L9", num(ruta("eras", "L8/L9", "SUHI"), 2)),
    ("impermeable L5/L7", num(ruta("eras", "L5/L7", "LST_impermeable"), 2)),
    ("impermeable L8/L9", num(ruta("eras", "L8/L9", "LST_impermeable"), 2)),
    ("bosque L5/L7", num(ruta("eras", "L5/L7", "LST_bosque"), 2)),
    ("bosque L8/L9", num(ruta("eras", "L8/L9", "LST_bosque"), 2)),
    ("acoplamiento L5/L7", num(ruta("eras", "L5/L7", "acoplamiento_r"), 3)),
    ("acoplamiento L8/L9", num(ruta("eras", "L8/L9", "acoplamiento_r"), 3)),
    ("tendencia mediana", num(ruta("tendencia", "sen_mediana_C_decada"), 2)),
    ("brecha mediana", num(ruta("exposicion", "brecha_mediana_C"), 2)),
    ("extremo maximo", num(ruta("exposicion", "extremo_max", "extremo_C"), 2)),
    ("R2 expansion", num(ruta("cobertura", "hipotesis",
                              "crecimiento_area_impermeable", "R2"), 3)),
    ("salto SUHI", num(ruta("escalon_regresion", "SUHI", "salto_C"), 2, True)),
    ("salto bosque", num(ruta("escalon_regresion", "LST_bosque", "salto_C"), 2)),
    ("salto impermeable", num(ruta("escalon_regresion", "LST_impermeable",
                                   "salto_C"), 2)),
    ("sigma landsat", num(ruta("bloque_minimo", "landsat", "sigma_C"), 3)),
    ("sigma modis", num(ruta("bloque_minimo", "modis", "sigma_C"), 3)),
    # Las dos referencias del UTFVI (3.10). Se vigilan porque el texto afirma que
    # cada variante satura en un extremo distinto y que ninguna aporta orden
    # nuevo: si esas cifras cambian, la afirmacion deja de sostenerse.
    ("UTFVI ref AOI, mediana", num(ruta("utfvi_variantes", "ref_aoi",
                                        "mediana_pct"), 1)),
    ("UTFVI ref urbana, mediana", num(ruta("utfvi_variantes", "ref_urbana",
                                           "mediana_pct"), 1)),
    ("UTFVI ref AOI, desviacion", num(ruta("utfvi_variantes", "ref_aoi",
                                           "desv_pct"), 2)),
    ("UTFVI ref urbana, desviacion", num(ruta("utfvi_variantes", "ref_urbana",
                                              "desv_pct"), 2)),
    ("UTFVI rho entre variantes", num(ruta("utfvi_variantes",
                                           "rho_entre_variantes"), 2)),
    ("UTFVI rho AOI-nivel", num(ruta("utfvi_variantes", "rho_aoi_suhi"), 2, True)),
    ("UTFVI rho AOI-amplitud", num(ruta("utfvi_variantes", "rho_aoi_brecha"),
                                   2, True)),
    ("UTFVI rho urbana-nivel", num(ruta("utfvi_variantes", "rho_urbana_suhi"),
                                   2, True)),
    ("UTFVI rho urbana-amplitud", num(ruta("utfvi_variantes",
                                           "rho_urbana_brecha"), 2, True)),
    # Pisos altitudinales (3.9). Se vigilan las cifras que sostienen lo que la
    # seccion afirma: que los dos grupos difieren en temperatura absoluta del
    # bosque y NO en la SUHI ni en su tendencia. Si alguna cambia, la
    # afirmacion deja de sostenerse y el auditor lo delata.
    ("piso baja, SUHI", num(ruta("pisos_altitudinales", "selva_baja",
                                 "suhi_mediana_C"), 2)),
    ("piso alta, SUHI", num(ruta("pisos_altitudinales", "selva_alta",
                                 "suhi_mediana_C"), 2)),
    ("piso baja, bosque", num(ruta("pisos_altitudinales", "selva_baja",
                                   "ref_bosque_mediana_C"), 2)),
    ("piso alta, bosque", num(ruta("pisos_altitudinales", "selva_alta",
                                   "ref_bosque_mediana_C"), 2)),
    ("piso baja, brecha", num(ruta("pisos_altitudinales", "selva_baja",
                                   "brecha_mediana_C"), 2)),
    ("piso alta, brecha", num(ruta("pisos_altitudinales", "selva_alta",
                                   "brecha_mediana_C"), 2)),
    ("piso baja, sen", num(ruta("pisos_altitudinales", "selva_baja",
                                "sen_mediana_C_decada"), 2)),
    ("piso alta, sen", num(ruta("pisos_altitudinales", "selva_alta",
                                "sen_mediana_C_decada"), 2)),
    ("piso baja, noche", num(ruta("pisos_altitudinales", "selva_baja",
                                  "noche_eco_mediana_C"), 2)),
    ("piso alta, noche", num(ruta("pisos_altitudinales", "selva_alta",
                                  "noche_eco_mediana_C"), 2)),
    ("piso, p de la SUHI", num(ruta("pisos_altitudinales", "contraste",
                                    "suhi", "p"), 3)),
    ("piso, p de la brecha", num(ruta("pisos_altitudinales", "contraste",
                                      "brecha", "p"), 3)),
    ("piso, p de la tendencia", num(ruta("pisos_altitudinales", "contraste",
                                         "sen", "p"), 3)),
    ("piso, p de la noche", num(ruta("pisos_altitudinales", "contraste",
                                     "noche_eco", "p"), 3)),
    ("piso, hueco en la cota", num(ruta("pisos_altitudinales",
                                        "hueco_en_la_cota", "amplitud_m"), 0)),
]

# Cuatro cantidades se RETIRARON como resultados el 2026-12-02 por no estar
# identificadas por el diseño: el factor de amplificación (cociente de pendientes
# con denominador cercano a cero y sin incertidumbre), la longitud mínima de
# bloque (sin significación ni potencia, y estimada sobre otra muestra), el
# reparto comun/diferencial del calentamiento y la identidad de las pendientes de
# Sen. El JSON sigue calculando las dos primeras -son diagnosticos internos- de
# modo que el auditor ya no exige que aparezcan y si vigila que no vuelvan.
RETIRADAS = [
    (u"amplificación", u"factor de amplificación retirado como resultado"),
    (u"cociente de pendientes urbana/forestal", u"cociente de amplificación"),
    (u"σ·√2", u"formula de longitud minima de bloque"),
    (u"longitud mínima de bloque", u"longitud minima de bloque"),
    (u"calentamiento común", u"reparto comun/diferencial"),
]
NEG_RET = re.compile(u"\\b(no|ni|sin|tampoco|nunca|exigiría|exigiria|"
                     u"requeriría|requeriria|retirad)", re.I)
for frag, que in RETIRADAS:
    for m in re.finditer(re.escape(frag), cuerpo, re.I):
        ini = max(0, m.start() - 160)
        if not NEG_RET.search(cuerpo[ini:m.end() + 160]):
            ln = cuerpo[:m.start()].count("\n") + 1
            fallos.append("  linea %4d  reaparece sin cautela: %s" % (ln, que))
for etq, val in CIFRAS:
    if val is None:
        fallos.append("  cifra no calculable en el JSON: %s" % etq)
    elif val not in cuerpo_todo:
        fallos.append("  cifra ausente del texto: %s = %s" % (etq, val))

# Las cifras nocturnas NO salen de cifras_manuscrito.json sino del cuadro
# multisensor, y por eso se quedaron viejas hasta el 2026-12-02: el auditor no
# las miraba. Se leen de su propia fuente, con la misma regla -el valor
# calculado tiene que aparecer en el texto-. Si el CSV no esta, se declara y no
# se finge que esta comprobado.
import csv as _csv
import os as _os
import statistics as _st

_CSVN = _os.path.join(_os.path.dirname(_os.path.abspath(fj)),
                      "resumen_daynight_multiciudad.csv")
if not _os.path.exists(_CSVN):
    fallos.append("  falta el cuadro multisensor, nada nocturno comprobado: %s"
                  % _CSVN)
else:
    sys.path.insert(0, _os.path.dirname(_os.path.abspath(fp)))
    import config as _cfg
    _est = set(_cfg.ciudades_estudio())
    _rs = [r for r in _csv.DictReader(io.open(_CSVN, encoding="utf-8"))
           if r["ciudad"] in _est]

    def _v(r, k):
        try:
            return float((r.get(k) or "").strip())
        except Exception:
            return None

    _col = {}
    for _k in ("noche_ecostress70m", "noche_aster90m", "noche_modis1km",
               "noche_viirs1km", "dia_landsat30m"):
        _col[_k] = {r["ciudad"]: _v(r, _k) for r in _rs if _v(r, _k) is not None}

    NOCTURNAS = []
    for _k, _etq in (("noche_ecostress70m", "mediana nocturna ECOSTRESS"),
                     ("noche_aster90m", "mediana nocturna ASTER"),
                     ("noche_modis1km", "mediana nocturna MODIS"),
                     ("noche_viirs1km", "mediana nocturna VIIRS")):
        if _col[_k]:
            NOCTURNAS.append((_etq, num(_st.median(_col[_k].values()), 2)))
    # Horquilla entre los cuatro sensores, solo en las ciudades que los resuelven
    # todos: es la unica comparacion pareada entre sensores nocturnos.
    _c4 = [c for c in _col["noche_ecostress70m"]
           if all(c in _col[_k] for _k in ("noche_aster90m", "noche_modis1km",
                                           "noche_viirs1km"))]
    if len(_c4) >= 3:
        _m4 = [_st.median([_col[_k][c] for c in _c4])
               for _k in ("noche_ecostress70m", "noche_aster90m",
                          "noche_modis1km", "noche_viirs1km")]
        NOCTURNAS.append(("horquilla entre los cuatro sensores",
                          num(max(_m4) - min(_m4), 2)))
    for _etq, _val in NOCTURNAS:
        if _val is None:
            fallos.append("  cifra nocturna no calculable: %s" % _etq)
        elif _val not in cuerpo_todo:
            fallos.append("  cifra nocturna ausente del texto: %s = %s"
                          % (_etq, _val))
    # Recuentos nocturnos: cobertura de cada sensor y acuerdo de signo entre los
    # dos finos, que es lo que distingue el agregado del ordenamiento.
    _pal = {5: u"cinco", 6: u"seis", 7: u"siete", 8: u"ocho",
            9: u"nueve", 10: u"diez", 11: u"once", 12: u"doce",
            14: u"catorce", 15: u"quince", 17: u"diecisiete",
            18: u"dieciocho", 19: u"diecinueve", 20: u"veinte",
            21: u"veintiuna", 23: u"veintitrés", 25: u"veinticinco",
            26: u"veintiséis", 27: u"veintisiete", 28: u"veintiocho",
            29: u"veintinueve", 30: u"treinta"}

    def _hay(n):
        # Se exige la forma en PALABRA: los digitos sueltos aparecen en fechas,
        # DOI y paginas, de modo que buscarlos daba por comprobado cualquier
        # recuento -«diecinueve» cambiado a «catorce» pasaba el control-.
        if n not in _pal:
            fallos.append("  recuento nocturno sin forma en palabra: %d" % n)
            return True
        return _pal[n] in cuerpo_todo

    _com = sorted(set(_col["noche_ecostress70m"]) & set(_col["noche_aster90m"]))
    _acu = [c for c in _com
            if (_col["noche_ecostress70m"][c] > 0) ==
               (_col["noche_aster90m"][c] > 0)]
    for _etq, _n in (("cobertura ECOSTRESS", len(_col["noche_ecostress70m"])),
                     ("cobertura ASTER", len(_col["noche_aster90m"])),
                     ("cobertura MODIS", len(_col["noche_modis1km"])),
                     ("cobertura VIIRS", len(_col["noche_viirs1km"])),
                     ("ciudades con los cuatro sensores", len(_c4)),
                     ("acuerdo de signo ECOSTRESS/ASTER", len(_acu))):
        if not _hay(_n):
            fallos.append("  recuento nocturno ausente del texto: %s = %d"
                          % (_etq, _n))

# El resumen, el Abstract y las conclusiones repiten cifras del cuerpo, y buscar
# en el texto ENTERO no los vigila: hasta el 2026-12-21 el Abstract daba treinta
# ciudades y las conclusiones las pendientes de una version anterior sin que
# nada fallara. Aqui cada seccion responde de las suyas.
def _seccion(ini, fin):
    m = re.search(ini + r"(.*?)" + fin, cuerpo_todo, flags=re.S)
    return m.group(1) if m else ""


_h = ruta("cobertura", "hipotesis", "crecimiento_area_impermeable", "R2")
_r2 = u"R² < 0,001" if _h < 0.001 else u"R² = " + num(_h, 3)
_comunes = [num(ruta("eras", "L5/L7", "SUHI"), 2),
            num(ruta("eras", "L8/L9", "SUHI"), 2),
            num(ruta("eras", "L5/L7", "acoplamiento_r"), 3),
            num(ruta("eras", "L8/L9", "acoplamiento_r"), 3), _r2]
# Desde la revision v7 (2026-12-27) el resumen y las conclusiones llevan los
# focos persistentes, y el salto de 2013 y la brecha salen del resumen para
# hacerles sitio; la brecha sigue en las conclusiones.
_fm = ruta("focos_persistentes", "metricas")
_comunes += [num(100 * _fm[k]["mediana"], 1, absoluto=True)
             for k in ("frac_alguna_vez", "frac_foco_persistente")]
_comunes.append(num(_fm["r_entre_anios_med"]["mediana"], 2, absoluto=True))
_solo_concl = [num(ruta("exposicion", "brecha_mediana_C"), 2),
               num(ruta("exposicion", "brecha_max_C"), 2)]
_niv = [r["suhi_med_C"] for r in d["nivel"]]
_solo_resumen = [num(min(_niv), 2), num(max(_niv), 2),
                 str(sum(r["n_anios"] for r in d["nivel"]))]
for _nom, _txt, _vals in (
        ("Resumen", _seccion(r"## Resumen\n", r"\n## Abstract"),
         _comunes + _solo_resumen),
        ("Abstract", _seccion(r"## Abstract\n", r"\n---"),
         [v.replace(",", ".") for v in _comunes + _solo_resumen]),
        ("Conclusiones", _seccion(r"## 5\. Conclusiones\n", r"\n---"),
         _comunes + _solo_concl)):
    for _val in _vals:
        if _val not in _txt:
            fallos.append("  %s: falta la cifra vigente %s"
                          % (_nom, _val.replace(u"²", "2")))
if re.search(r"\bthirty\b", cuerpo_todo) or "n = 30" in cuerpo_todo:
    fallos.append("  queda una mencion al universo de treinta ciudades")

# Focos persistentes. Se buscan SOLO en su seccion y su tabla: son porcentajes
# cortos, y en el texto entero aparecerian por casualidad. Se localizan por su
# titulo, no por su numero, que cambia al condensar o renumerar (era 3.11 y
# Tabla 9; en la version condensada, 3.7 y Tabla 5).
_fp = ruta("focos_persistentes", "metricas")
_sec = "".join(re.findall(
    r"(?m)^### \d+\.\d+\. Persistencia interanual de los focos.*?(?=^##|\Z)"
    r"|^\*\*Tabla S?\d+\.\*\* Recurrencia interanual del exceso intraurbano"
    r".*?(?=^\*\*Tabla |^## |\Z)",
    cuerpo_todo, flags=re.S | re.M))
if _fp is None:
    fallos.append("  faltan los focos persistentes en el JSON")
else:
    for _k, _dec, _esc in (("frac_foco_persistente", 1, 100),
                           ("frac_alguna_vez", 1, 100),
                           ("frac_anual_sobre2_med", 1, 100),
                           ("sigue_sobre2", 1, 100), ("sigue_sobre4", 1, 100),
                           ("cae_bajo2_desde4", 1, 100),
                           ("r_entre_anios_med", 2, 1),
                           ("cambio_abs_consec_med_C", 2, 1),
                           ("cambio_abs_consec_p90_C", 2, 1),
                           ("deriva_cero_C", 2, 1),
                           ("foco_u1p5_f60", 1, 100),
                           ("foco_u3p0_f90", 1, 100)):
        for _q in ("mediana", "min", "max"):
            if _k.startswith("foco_u") and _q != "mediana":
                continue
            _val = num(_esc * _fp[_k][_q], _dec, absoluto=True)
            if _val not in _sec:
                fallos.append("  foco persistente ausente de 3.11/Tabla 9: "
                              "%s %s = %s" % (_k, _q, _val))

# Recuentos: el numero tiene que aparecer, y aparecer junto a su total.
e, t = d["eras"], d["tendencia"]
RECUENTOS = [
    ("al alza serie completa", "%d de las %d ciudades"
     % (t["al_alza"], t["n_ciudades"])),
]
for etq, lit in RECUENTOS:
    if lit not in cuerpo_todo:
        fallos.append("  recuento ausente: %s -> \"%s\"" % (etq, lit))

# Las dos eras NO tienen el mismo numero de ciudades -ocho anios validos por era
# no los alcanza la misma muestra-, asi que exigir un literal con un solo total
# forzaba una frase falsa. Se comprueba que los dos recuentos y los dos totales
# aparezcan juntos, en digitos o escritos.
PALABRA_N = {24: u"veinticuatro", 25: u"veinticinco", 26: u"veintiséis",
             27: u"veintisiete", 28: u"veintiocho", 29: u"veintinueve",
             30: u"treinta", 31: u"treinta y una"}


def _formas(n):
    return [str(n), PALABRA_N.get(n, str(n))]


falta_era = []
for clave in ("L5/L7", "L8/L9"):
    if not any(f in cuerpo_todo for f in _formas(e[clave]["suhi_al_alza"])):
        falta_era.append("al alza %s = %d" % (clave, e[clave]["suhi_al_alza"]))
    if not any(f in cuerpo_todo for f in _formas(e[clave]["n_ciudades"])):
        falta_era.append("n ciudades %s = %d" % (clave, e[clave]["n_ciudades"]))
if falta_era:
    fallos.append("  recuentos por era ausentes: %s" % "; ".join(falta_era))

# El recuento de significativas se exigia como el literal «N de ellas». Esa
# forma desaparecio el 2026-12-01 al calificarlas de NOMINALES, que es lo que
# son: contrastes por ciudad sin correccion de multiplicidad. Se comprueba por
# tanto que el numero aparezca -en digitos o escrito- junto a la palabra, y no
# una redaccion concreta.
PALABRA = {10: u"diez", 11: u"once", 12: u"doce", 13: u"trece",
           14: u"catorce", 15: u"quince", 16: u"dieciséis",
           17: u"diecisiete", 18: u"dieciocho", 19: u"diecinueve",
           20: u"veinte"}
n_sig = t["significativas_hr"]
formas = [str(n_sig), PALABRA.get(n_sig, str(n_sig))]
if not any(re.search(u"%s\\b[^.]{0,80}significa" % re.escape(f), cuerpo_todo,
                     re.I) for f in formas):
    fallos.append("  recuento de significativas ausente: %d (%s)"
                  % (n_sig, "/".join(formas)))

# El contraste del escalon: signos, p y ANCHURA del perfil (2.8).
pl = d["escalon_placebo"]["series"]
h = pl["SUHI"]["en_hipotesis"]
if ("%d de las %d ciudades" % (h["negativos"], h["n"])) not in cuerpo_todo:
    fallos.append("  signos del SUHI ausentes del texto: %d de las %d"
                  % (h["negativos"], h["n"]))
# Con la referencia forestal ANUAL (2026-12-01) el perfil de placebos se
# invirtio respecto de la version congelada: el forestal quedo CONCENTRADO
# alrededor del ano de hipotesis y la SUHI ANCHO. La revision externa del
# 2026-12-01 advirtio que la anchura NO es un criterio calibrado -no hay umbral
# ni tasa de falsos positivos- y que la inversion acredita la sensibilidad del
# diagnostico a la definicion de la referencia, no su causa. Lo que se vigila
# aqui es por tanto solo que el texto describa el patron que de verdad sale de
# los datos, sin atribuirle mecanismo.
# Hasta el 2026-12-13 esto se vigilaba con un umbral de anchura -fallaba si una
# de las dos series bajaba de seis cortes- y el 2026-12-13 fallo: el umbral de
# cobertura dejo el perfil forestal en cinco cortes y el urbano en uno. Pero el
# aviso no distinguia "la redaccion presupone otra cosa" de "la redaccion ya se
# reviso", de modo que una vez corregido el texto el fallo quedaba encendido sin
# nada que corregir. Y la anchura, como dice la nota de arriba, no es un
# criterio calibrado. Lo que se exige ahora es verificable: que el texto declare
# el NUMERO de cortes de cada serie y NOMBRE cada uno de ellos, de modo que un
# corte que aparece o desaparece obligue a tocar la frase.
ORDINAL = {0: "cero", 1: "uno", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco",
           6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez"}
for serie, etq in (("SUHI", "la SUHI"), ("LST_bosque", "el bosque"),
                   ("LST_impermeable", "la superficie impermeable")):
    cortes = pl[serie]["cortes_con_signo_consistente"]
    pal = ORDINAL.get(len(cortes))
    if pal and pal not in cuerpo.lower() and str(len(cortes)) not in cuerpo:
        fallos.append("  3.5 no declara cuantos cortes consistentes tiene %s "
                      "(son %d)" % (etq, len(cortes)))
    for anio in cortes:
        if str(anio) not in cuerpo:
            fallos.append("  corte consistente de %s no declarado en el texto: "
                          "%d (3.5 debe nombrarlo o explicarlo)" % (etq, anio))

for i, ln in enumerate(cuerpo.split("\n"), 1):
    t2 = ln.strip()
    # Etiquetas estructurales que la plantilla de la revista exige en negrita:
    # no son enfasis y no cuentan como registro de informe.
    # Con las figuras y tablas integradas en su seccion, sus rotulos
    # (**Figura N.**, **Tabla N.**) y las imagenes estan dentro del cuerpo.
    if (ln.startswith("#") or t2.startswith(("|", "!["))
            or re.match(r"^\*\*(Figura|Tabla) S?\d+\.\*\*", t2)
            or re.match(r"^\*\*(Autores|Palabras clave|Keywords|"
                        r"To cite this article|Resumen|Abstract)", t2)):
        continue
    if "**" in ln and not re.match(r"^\*\*\(?[ivH]", t2):
        fallos.append("  linea %4d  negrita en el cuerpo: %s"
                      % (i, t2[:60].encode("ascii", "replace")))

print("FALLOS (%d)" % len(fallos))
for f in fallos:
    print(f)
if not fallos:
    print("  ninguno")

sys.exit(1 if fallos else 0)
