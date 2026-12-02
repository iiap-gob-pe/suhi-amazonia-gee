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
    python.exe audita_manuscrito.py MANUSCRITO_RAET_v5_universo31.md \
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
cuerpo = cuerpo_todo.split("## Pies de figura")[0]
fallos = []

# «quince» se prohibe solo como TAMANO DE UNIVERSO, no como recuento: «quince de
# las treinta y una ciudades» es legitimo y «las quince ciudades» no.
PROHIBIDOS = [u"quince ciudades", u"las quince", u"15 ciudades",
              u"doce ciudades amazónicas", u"escalón instrumental",
              u"no se sostiene", u"destap", u"se leían como", u"al alza",
              u"tejido", u"brecha", u"techo, no", u"un lector que", u"proponemos",
              u"señalamos", u"merece seguimiento", u"es ciego",
              u"la gente no vive", u"explicación por defecto", u"arrastra",
              u"va antes", u"legible", u"el argumento más", u"demuestra"]
for t in PROHIBIDOS:
    for m in re.finditer(re.escape(t), cuerpo, re.I):
        ln = cuerpo[:m.start()].count("\n") + 1
        fallos.append("  linea %4d  termino narrativo: %s"
                      % (ln, t.encode("ascii", "replace")))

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
    ("amplificacion L5/L7", num(ruta("eras", "L5/L7", "amplificacion"), 2)),
    ("amplificacion L8/L9", num(ruta("eras", "L8/L9", "amplificacion"), 2)),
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
    ("bloque landsat", num(ruta("bloque_minimo", "landsat", "B_anios"), 1)),
    ("bloque modis", num(ruta("bloque_minimo", "modis", "B_anios"), 1)),
]
for etq, val in CIFRAS:
    if val is None:
        fallos.append("  cifra no calculable en el JSON: %s" % etq)
    elif val not in cuerpo_todo:
        fallos.append("  cifra ausente del texto: %s = %s" % (etq, val))

# Recuentos: el numero tiene que aparecer, y aparecer junto a su total.
e, t = d["eras"], d["tendencia"]
RECUENTOS = [
    ("al alza por era", "%d y %d de las %d"
     % (e["L5/L7"]["suhi_al_alza"], e["L8/L9"]["suhi_al_alza"],
        e["L5/L7"]["n_ciudades"])),
    ("al alza serie completa", "%d de las %d ciudades"
     % (t["al_alza"], t["n_ciudades"])),
    ("significativas", "%d de ellas" % t["significativas_hr"]),
]
for etq, lit in RECUENTOS:
    if lit not in cuerpo_todo:
        fallos.append("  recuento ausente: %s -> \"%s\"" % (etq, lit))

# El contraste del escalon: signos, p y ANCHURA del perfil (2.8).
pl = d["escalon_placebo"]["series"]
h = pl["SUHI"]["en_hipotesis"]
if ("%d de las %d ciudades" % (h["negativos"], h["n"])) not in cuerpo_todo:
    fallos.append("  signos del SUHI ausentes del texto: %d de las %d"
                  % (h["negativos"], h["n"]))
# Con la referencia forestal ANUAL (2026-12-01) el diagnostico de 2.8 se
# invirtio respecto de la version congelada: el termino forestal pasa a tener un
# perfil CONCENTRADO alrededor del ano de hipotesis -escalon genuino- y la SUHI
# uno ANCHO -tendencia absorbida por el termino de salto-. Era de esperar: con
# el denominador congelado, su degradacion progresiva entraba como tendencia
# espuria en el termino forestal. La redaccion de 3.5 presupone el patron
# ACTUAL, asi que es ese el que hay que vigilar.
anchura = {k: len(v["cortes_con_signo_consistente"]) for k, v in pl.items()}
if anchura["SUHI"] <= 5:
    fallos.append("  el perfil de la SUHI ya no es ancho (%d cortes): "
                  "la redaccion de 3.5 presupone que lo es" % anchura["SUHI"])
if anchura["LST_bosque"] > 5:
    fallos.append("  el perfil del bosque ya no es concentrado (%d cortes): "
                  "la redaccion de 3.5 presupone que lo es"
                  % anchura["LST_bosque"])

# Cada ano de corte consistente de la SUHI tiene que estar NOMBRADO en el texto.
# Sin esto, un corte nuevo -2007 aparecio al corregir el filtro de anios- pasa
# inadvertido mientras el recuento siga por debajo del tope, y el texto queda
# afirmando que el perfil esta limpio cuando ya no lo esta.
for anio in pl["SUHI"]["cortes_con_signo_consistente"]:
    if str(anio) not in cuerpo:
        fallos.append("  corte consistente de la SUHI no declarado en el texto: "
                      "%d (3.5 debe nombrarlo o explicarlo)" % anio)

for i, ln in enumerate(cuerpo.split("\n"), 1):
    t2 = ln.strip()
    # Etiquetas estructurales que la plantilla de la revista exige en negrita:
    # no son enfasis y no cuentan como registro de informe.
    if (ln.startswith("#") or t2.startswith("|")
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
