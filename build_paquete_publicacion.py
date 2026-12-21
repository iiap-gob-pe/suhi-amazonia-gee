# -*- coding: utf-8 -*-
"""PAQUETE DE PUBLICACION: datos tabulares, codigo y manifiesto, para deposito.

Arma el paquete LIGERO que acompana al articulo: los ficheros tabulares que
sostienen cada tabla y cada figura, el codigo de la cadena que los regenera
desde Google Earth Engine, las figuras publicadas y un manifiesto con la suma
de verificacion de todo. No incluye rasteres; esos los sirve el visor
(`servidor_capas.py`) y no caben en un deposito tipo Zenodo.

Lo que hace reproducible al paquete es que la CADENA esta limpia de rutas
absolutas: `audita_reproducibilidad.py` comprueba que ninguno de sus scripts
lleve `X:\\...` escrito a mano, de modo que corren en cualquier maquina sin mas
que exportar SUHI_INTERIM_DIR y SUHI_OUTPUT_DIR. Treinta y cuatro scripts del
repositorio SI las llevan, pero ninguno de ellos esta en la cadena y por eso no
entran aqui: son generadores de presentaciones, analisis puntuales y utilidades
de censo.

Uso:
    python build_paquete_publicacion.py
    python build_paquete_publicacion.py --salida D:\\paquete --zip
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import shutil
import subprocess
import sys

import config
import audita_reproducibilidad as AR

AQUI = os.path.dirname(os.path.abspath(__file__))

# --- La cadena, en orden de ejecucion --------------------------------------
# (script, que hace, como se invoca). Es la receta que va en el LEEME y a la vez
# la lista de ficheros de codigo que entran en el paquete.
CADENA = [
    ("build_mapbiomas_series.py",
     "mascaras anuales y serie por ciudad desde MapBiomas Peru C4 y Landsat, "
     "en Google Earth Engine",
     "python build_mapbiomas_series.py --todas"),
    ("build_bosque_ref_anual.py",
     "bosque de referencia de cada ano y dominio geometrico",
     "python build_bosque_ref_anual.py --todas"),
    ("build_mascaras_mapbiomas_fijas.py",
     "envolventes fijas: urbano_max, impermeable_max, bosque persistente",
     "python build_mascaras_mapbiomas_fijas.py --todas"),
    ("build_descomposicion_suhi.py",
     "descomposicion en termino urbano y termino forestal, por era",
     "python build_descomposicion_suhi.py --todas"),
    ("build_drivers_cobertura.py",
     "hipotesis de cobertura y expansion urbana",
     "python build_drivers_cobertura.py --todas"),
    ("build_utfvi_urbano.py",
     "UTFVI urbano y sus variantes",
     "python build_utfvi_urbano.py --todas"),
    ("build_ruido_landsat_modis.py",
     "variacion interanual comparada entre Landsat y MODIS",
     "python build_ruido_landsat_modis.py"),
    ("build_resumen_daynight_multiciudad.py",
     "resumen dia/noche con los cuatro sensores nocturnos",
     "python build_resumen_daynight_multiciudad.py"),
    ("build_categoria_islas.py",
     "categorias de isla y de UTFVI",
     "python build_categoria_islas.py"),
    ("build_tendencias_mk.py",
     "tendencias de Sen con Mann-Kendall modificado (Hamed y Rao)",
     "python build_tendencias_mk.py"),
    ("build_focos_persistentes.py",
     "persistencia interanual de los focos intraurbanos, 2013-2025",
     "python build_focos_persistentes.py"),
    ("build_cifras_manuscrito.py",
     "reune TODAS las cifras del texto en cifras_manuscrito.json",
     "python build_cifras_manuscrito.py"),
    ("fig_articulo_raet.py",
     "las nueve figuras y la Tabla 7",
     "python fig_articulo_raet.py"),
    ("fig_sensibilidad_referencia.py",
     "figura de sensibilidad a la referencia",
     "python fig_sensibilidad_referencia.py"),
    ("audita_manuscrito.py",
     "comprueba que cada cifra del texto este en el JSON",
     "python audita_manuscrito.py MANUSCRITO_RAET_v5.md "
     "$SUHI_OUTPUT_DIR/cifras_manuscrito.json"),
    ("audita_reproducibilidad.py",
     "comprueba productos, figuras, rutas clavadas y entorno",
     "python audita_reproducibilidad.py"),
]

# Modulos de apoyo que la cadena importa.
APOYO = ["config.py", "suhi_gee"]

# Productos agregados: se toman de audita_reproducibilidad.ITEMS, mas los
# FUENTES.json que el proyecto ya escribe al lado de cada producto.
EXTRA_AGREGADOS = [
    "resumen_SUHI_multiciudad.csv",
    "persistencia_referencia_multiciudad.csv",
    "persistencia_efecto_suhi.csv",
    "tendencias_mk_modificado.json",
    "reporte_reproducibilidad.json",
]


def copia(src: str, dst: str) -> bool:
    if not AR.existe(src):
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.isdir(src):
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    else:
        shutil.copy2(src, dst)
    return True


def anota(manif: list, raiz: str, rel: str, item: str, script: str) -> None:
    p = os.path.join(raiz, rel)
    if os.path.isdir(p):
        for d, _, fs in os.walk(p):
            for f in sorted(fs):
                q = os.path.join(d, f)
                manif.append({"fichero": os.path.relpath(q, raiz).replace("\\", "/"),
                              "item": item, "script": script,
                              "bytes": os.path.getsize(q),
                              "sha256": AR.sha256(q)})
    else:
        manif.append({"fichero": rel.replace("\\", "/"), "item": item,
                      "script": script, "bytes": os.path.getsize(p),
                      "sha256": AR.sha256(p)})


LEEME = u"""# Paquete de datos y codigo

Acompana al articulo sobre la isla de calor superficial de veintinueve ciudades
amazonicas peruanas (1985-2025). Contiene los datos tabulares que sostienen
cada tabla y cada figura, el codigo que los regenera desde Google Earth Engine,
las figuras publicadas y un manifiesto con la suma de verificacion de todo.

Commit del repositorio: `%(commit)s`
Generado el %(fecha)s con `build_paquete_publicacion.py`.

## Que hay aqui

    codigo/       la cadena de proceso y sus modulos de apoyo
    datos/        agregados/ (una fila por ciudad) y por_ciudad/ (series anuales)
    figuras/      las nueve figuras en PNG y TIFF a 300 ppp, y la Tabla 7
    MANIFIESTO.csv, MANIFIESTO.json   cada fichero con su SHA-256
    reporte_reproducibilidad.json     estado de la auditoria al empaquetar

## Que NO hay, y donde esta

No hay rasteres. Las mascaras anuales, los compuestos de LST y los productos
por ciudad son cientos de ficheros por ciudad y decenas de gigabytes; no caben
en un deposito tabular. Se regeneran con el primer paso de la cadena, que es el
que habla con Earth Engine, y se sirven aparte para consulta interactiva.

Tampoco hay datos primarios: Landsat y MODIS son del USGS y la NASA, VIIRS de
la NOAA y la NASA, ECOSTRESS y ASTER del NASA LP DAAC, Sentinel-3 de la ESA y
la cobertura de MapBiomas Peru. Todos son publicos y el codigo los lee de sus
colecciones oficiales.

## Como reproducir

Hace falta una cuenta de Google Earth Engine y, para los sensores nocturnos,
credenciales de NASA Earthdata en `~/.netrc`. Las rutas se toman del entorno:

    export SUHI_INTERIM_DIR=/ruta/a/interim
    export SUHI_OUTPUT_DIR=/ruta/a/salida
    export GEE_PROJECT=tu-proyecto-de-earth-engine

Despues, en este orden:

%(cadena)s

El ultimo paso comprueba el resultado: `audita_manuscrito.py` verifica que cada
cifra del texto este en `cifras_manuscrito.json`, y `audita_reproducibilidad.py`
que los productos y las figuras existan y que ningun script de la cadena lleve
una ruta absoluta escrita a mano.

## Limites declarados

La reproduccion exacta de las series nocturnas depende de que los inventarios
de escenas de ECOSTRESS y ASTER sigan disponibles en el LP DAAC con las mismas
fechas; el articulo documenta cuantas noches sostienen cada ciudad.

El repositorio completo contiene ademas %(n_clavados)d scripts con rutas
absolutas escritas a mano -generadores de presentaciones, analisis puntuales y
utilidades de censo- que NO forman parte de la cadena y no se incluyen aqui
justamente por eso.
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--salida", default=os.path.join(
        config.OUTPUT_DIR, "paquete_publicacion"))
    ap.add_argument("--zip", action="store_true")
    a = ap.parse_args()

    raiz = a.salida
    if os.path.exists(raiz):
        shutil.rmtree(raiz)
    os.makedirs(raiz)

    manif, faltan = [], []

    # 1. Codigo
    for script, _, _ in CADENA:
        if copia(os.path.join(AQUI, script),
                 os.path.join(raiz, "codigo", script)):
            anota(manif, raiz, os.path.join("codigo", script),
                  "codigo de la cadena", script)
        else:
            faltan.append(script)
    for m in APOYO:
        if copia(os.path.join(AQUI, m), os.path.join(raiz, "codigo", m)):
            anota(manif, raiz, os.path.join("codigo", m), "modulo de apoyo", "-")
        else:
            faltan.append(m)

    # 2. Datos agregados, con su FUENTES.json si existe
    for item, rel, script in AR.ITEMS:
        if copia(os.path.join(config.OUTPUT_DIR, rel),
                 os.path.join(raiz, "datos", "agregados", rel)):
            anota(manif, raiz, os.path.join("datos", "agregados", rel),
                  item, script)
        else:
            faltan.append(rel)
        f = rel.rsplit(".", 1)[0] + "_FUENTES.json"
        if copia(os.path.join(config.OUTPUT_DIR, f),
                 os.path.join(raiz, "datos", "agregados", f)):
            anota(manif, raiz, os.path.join("datos", "agregados", f),
                  "procedencia de " + rel, script)
    for rel in EXTRA_AGREGADOS:
        if copia(os.path.join(config.OUTPUT_DIR, rel),
                 os.path.join(raiz, "datos", "agregados", rel)):
            anota(manif, raiz, os.path.join("datos", "agregados", rel),
                  "producto de apoyo", "-")

    # 3. Datos por ciudad
    universo = AR.audita_productos()["universo_en_disco"]
    for c in universo:
        for item, rel in AR.ITEMS_CIUDAD:
            if copia(os.path.join(config.OUTPUT_DIR, c, rel),
                     os.path.join(raiz, "datos", "por_ciudad", c, rel)):
                anota(manif, raiz,
                      os.path.join("datos", "por_ciudad", c, rel),
                      "%s (%s)" % (item, c), "-")
            else:
                faltan.append("%s/%s" % (c, rel))

    # 4. Figuras
    fdir = os.path.join(config.OUTPUT_DIR, AR.FIG_DIR)
    for f in AR.FIGURAS:
        for ext in (".png", ".tif"):
            if copia(os.path.join(fdir, f + ext),
                     os.path.join(raiz, "figuras", f + ext)):
                anota(manif, raiz, os.path.join("figuras", f + ext),
                      "figura publicada", "fig_articulo_raet.py")
    if copia(os.path.join(fdir, "tabla7_hipotesis_cobertura.csv"),
             os.path.join(raiz, "figuras", "tabla7_hipotesis_cobertura.csv")):
        anota(manif, raiz,
              os.path.join("figuras", "tabla7_hipotesis_cobertura.csv"),
              "Tabla 7", "fig_articulo_raet.py")

    # 5. Informe de reproducibilidad y manifiesto
    rp = os.path.join(config.OUTPUT_DIR, "reporte_reproducibilidad.json")
    if copia(rp, os.path.join(raiz, "reporte_reproducibilidad.json")):
        anota(manif, raiz, "reporte_reproducibilidad.json",
              "auditoria al empaquetar", "audita_reproducibilidad.py")

    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=AQUI,
            stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        commit = "desconocido"
    import datetime
    cadena_txt = "\n".join(
        "%d. `%s` — %s\n\n       %s\n" % (i + 1, s, q, cmd)
        for i, (s, q, cmd) in enumerate(CADENA))
    with io.open(os.path.join(raiz, "LEEME.md"), "w", encoding="utf8") as fh:
        # El numero de scripts con ruta clavada se CUENTA al empaquetar: escrito
        # a mano decia treinta y cuatro cuando ya eran treinta y cinco.
        fh.write(LEEME % {"commit": commit, "cadena": cadena_txt,
                          "fecha": datetime.date.today().isoformat(),
                          "n_clavados": AR.audita_rutas()["n_clavados"]})

    with io.open(os.path.join(raiz, "MANIFIESTO.json"), "w",
                 encoding="utf8") as fh:
        json.dump({"commit": commit, "n_ficheros": len(manif),
                   "faltan": faltan, "ficheros": manif}, fh,
                  ensure_ascii=False, indent=2)
    with io.open(os.path.join(raiz, "MANIFIESTO.csv"), "w", encoding="utf8",
                 newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["fichero", "item", "script",
                                           "bytes", "sha256"])
        w.writeheader()
        for x in manif:
            w.writerow(x)

    total = sum(x["bytes"] for x in manif)
    print("paquete en %s" % raiz)
    print("  %d ficheros, %.1f MB" % (len(manif), total / 1048576.0))
    print("  ciudades: %d" % len(universo))
    if faltan:
        print("  FALTAN %d: %s" % (len(faltan), ", ".join(faltan[:8])))
    else:
        print("  no falta nada de lo declarado")

    if a.zip:
        z = shutil.make_archive(raiz, "zip", raiz)
        print("  zip: %s (%.1f MB)" % (z, os.path.getsize(z) / 1048576.0))


if __name__ == "__main__":
    main()
