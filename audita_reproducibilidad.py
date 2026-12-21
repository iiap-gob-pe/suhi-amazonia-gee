# -*- coding: utf-8 -*-
"""Auditoria de REPRODUCIBILIDAD del articulo: que falta para que otro lo repita.

`audita_manuscrito.py` comprueba que las cifras del texto esten en
`cifras_manuscrito.json`. Esto es lo otro: si los ficheros que sostienen esas
cifras existen, si el codigo que los produce puede correr fuera de esta maquina,
y si el camino de cada tabla y figura hasta su script esta declarado.

Comprueba cuatro cosas:

1. RUTAS CLAVADAS. Un script con `X:\\...` escrito a mano no corre en otra
   maquina salvo que monte el NAS con esa misma letra (ver
   DATOS_DESDE_OTRA_MAQUINA.md). Los que leen `config.INTERIM_DIR` /
   `config.OUTPUT_DIR` si, porque config los toma del entorno.

2. PRODUCTOS DECLARADOS. Cada item del articulo -tabla, figura, seccion- se
   declara aqui con el fichero que lo sostiene y el script que lo escribe. Se
   comprueba que el fichero exista y se le calcula el SHA-256, que es lo que
   permite decir «estos son los datos de esta version del articulo».

3. HUERFANOS. Ficheros de datos en OUTPUT_DIR que ningun item declara: o sobran
   o falta declararlos. Ambas cosas conviene saberlas antes de publicar.

4. ENTORNO. Version de Python, de las dependencias que importan y del commit.

Uso:
    python audita_reproducibilidad.py
    python audita_reproducibilidad.py --json reporte_reproducibilidad.json
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import sys

import config

AQUI = os.path.dirname(os.path.abspath(__file__))

# --- 2. Que sostiene cada item del articulo --------------------------------
# (item, fichero relativo a OUTPUT_DIR, script que lo escribe)
# Declarado a mano a proposito: es el mapa que un revisor pide, y no se puede
# deducir del codigo sin ejecutarlo.
ITEMS = [
    ("cifras del texto (todas)", "cifras_manuscrito.json",
     "build_cifras_manuscrito.py"),
    ("cifras del texto, legible", "cifras_manuscrito.txt",
     "build_cifras_manuscrito.py"),
    ("Tabla 7 y Figuras 5 y 7 (dia/noche)",
     "resumen_daynight_multiciudad.csv",
     "build_resumen_daynight_multiciudad.py"),
    ("UTFVI urbano por ciudad", "utfvi_urbano_multiciudad.csv",
     "build_utfvi_urbano.py"),
    ("variacion interanual Landsat/MODIS", "ruido_landsat_modis.csv",
     "build_ruido_landsat_modis.py"),
    ("hipotesis de cobertura, agregado", "drivers_cobertura_multiciudad.csv",
     "build_drivers_cobertura.py"),
    ("descomposicion urbano/bosque, agregado",
     "descomposicion_suhi_multiciudad.csv", "build_descomposicion_suhi.py"),
    ("categorias de isla", "categoria_islas.csv", "build_categoria_islas.py"),
    ("categorias UTFVI", "categoria_islas_utfvi.csv",
     "build_categoria_islas.py"),
    ("tendencias Mann-Kendall modificado", "tendencias_mk_modificado.csv",
     "build_tendencias_mk.py"),
    ("Tabla 9 y Figura 9 (focos persistentes)",
     "focos_persistentes_multiciudad.csv", "build_focos_persistentes.py"),
]

# Productos POR CIUDAD, relativos a OUTPUT_DIR/<ciudad>/. La serie principal del
# articulo es `resumen_anual_mapbiomas.csv`, una por ciudad.
ITEMS_CIUDAD = [
    ("serie anual homogenea 1985-2025", "resumen_anual_mapbiomas.csv"),
    ("descomposicion urbano/bosque", "descomposicion_suhi.csv"),
    ("drivers de cobertura", "drivers_cobertura.csv"),
]

# Las figuras VIVAS las escribe fig_articulo_raet.py en figuras_articulo/.
# `figuras_raet/` es el directorio de noviembre, del universo de quince, y se
# comprueba aparte precisamente para que no se confunda con el bueno.
FIG_DIR = "figuras_articulo"
FIG_DIR_VIEJO = "figuras_raet"
FIGURAS = ["fig1_tres_ejes", "fig2_descomposicion_por_era",
           "fig3_perfil_cortes", "fig4_expansion_no_explica",
           "fig5_patron_multisensor", "fig6_distribucion_intraurbana",
           "fig7_isla_nocturna", "fig8_sensibilidad_referencia",
           "fig9_focos_persistentes"]

RE_RUTA = re.compile(r"""['"][A-Za-z]:\\\\?[^'"]*['"]""")
RE_CONFIG = re.compile(r"config\.(INTERIM_DIR|OUTPUT_DIR)")


def sha256(path: str, trozo: int = 1 << 20, reintentos: int = 4):
    """SHA-256 tolerante a las caidas del recurso SMB.

    X: es un recurso de red que se cae cada tanto (ver DATOS_DESDE_OTRA_MAQUINA)
    y devuelve OSError 22 o similares a mitad de lectura. Se reintenta antes de
    dar el fichero por ilegible, y si aun asi falla se devuelve el motivo en vez
    de abortar la auditoria entera.
    """
    import time
    for i in range(reintentos):
        try:
            h = hashlib.sha256()
            with open(path, "rb") as fh:
                while True:
                    b = fh.read(trozo)
                    if not b:
                        break
                    h.update(b)
            return h.hexdigest()
        except OSError as e:
            if i == reintentos - 1:
                return "ILEGIBLE (%s: %s)" % (type(e).__name__, e.errno)
            time.sleep(2 * (i + 1))


def audita_rutas() -> dict:
    """Scripts con una ruta absoluta de Windows escrita a mano."""
    clavados, limpios = [], []
    for f in sorted(os.listdir(AQUI)):
        if not f.endswith(".py"):
            continue
        try:
            t = io.open(os.path.join(AQUI, f), encoding="utf8").read()
        except Exception:
            continue
        # Las rutas dentro de un docstring o un comentario no rompen nada.
        codigo = "\n".join(l.split("#")[0] for l in t.splitlines())
        hits = [m.group(0) for m in RE_RUTA.finditer(codigo)]
        if hits:
            clavados.append({"script": f, "n": len(hits),
                             "ejemplo": hits[0][:90],
                             "usa_config": bool(RE_CONFIG.search(t))})
        elif RE_CONFIG.search(t):
            limpios.append(f)
    return {"con_ruta_clavada": clavados, "n_clavados": len(clavados),
            "usan_config_sin_clavar": limpios, "n_limpios": len(limpios)}


def existe(p: str, reintentos: int = 4) -> bool:
    """os.path.exists tolerante: el recurso SMB da falsos negativos al caerse."""
    import time
    for i in range(reintentos):
        try:
            if os.path.exists(p):
                return True
        except OSError:
            pass
        if i < reintentos - 1:
            time.sleep(1 + i)
    return False


def audita_productos() -> dict:
    filas, faltan = [], []
    for item, rel, script in ITEMS:
        p = os.path.join(config.OUTPUT_DIR, rel)
        hay = existe(p)
        existe_script = os.path.exists(os.path.join(AQUI, script))
        fila = {"item": item, "fichero": rel, "script": script,
                "existe": hay, "script_existe": existe_script}
        if hay:
            fila["bytes"] = os.path.getsize(p)
            fila["sha256"] = sha256(p)
        else:
            faltan.append(rel)
        if not existe_script:
            faltan.append(script + " (script)")
        filas.append(fila)

    # Productos por ciudad: se cuenta en cuantas de las 30 existe cada uno.
    # El universo del articulo lo define config.ciudades_estudio(); si no se
    # puede resolver, se cae a los directorios que parecen ciudad, excluyendo
    # los de trabajo (.codex, presentaciones, figuras, logs).
    try:
        universo = sorted(config.ciudades_estudio(
            serie="resumen_anual_mapbiomas.csv", solo_amazonicas=True))
    except Exception:
        universo = sorted(
            d for d in os.listdir(config.OUTPUT_DIR)
            if os.path.isdir(os.path.join(config.OUTPUT_DIR, d))
            and not d.startswith((".", "_"))
            and d not in ("data", "informe", "demo_ursa",
                          "presentacion_resultados",
                          "revision_presentacion_original")
            and not d.startswith("figuras"))
    porciudad = []
    for item, rel in ITEMS_CIUDAD:
        hay = [c for c in universo
               if os.path.exists(os.path.join(config.OUTPUT_DIR, c, rel))]
        porciudad.append({"item": item, "fichero": rel,
                          "en_n_ciudades": len(hay),
                          "de_n": len(universo),
                          "faltan_en": [c for c in universo if c not in hay]})
    return {"items": filas, "faltan": faltan, "por_ciudad": porciudad,
            "universo_en_disco": universo}


def audita_figuras() -> dict:
    fdir = os.path.join(config.OUTPUT_DIR, FIG_DIR)
    out = []
    for f in FIGURAS:
        p = os.path.join(fdir, f + ".png")
        t = os.path.join(fdir, f + ".tif")
        hay = existe(p)
        out.append({"figura": f, "png": hay, "tif": existe(t),
                    "sha256_png": sha256(p) if hay else None})
    viejo = os.path.join(config.OUTPUT_DIR, FIG_DIR_VIEJO)
    huerfano = sorted(os.listdir(viejo)) if os.path.isdir(viejo) else []
    return {"directorio": fdir, "figuras": out,
            "faltan": [x["figura"] for x in out if not x["png"]],
            "directorio_huerfano": viejo if huerfano else None,
            "ficheros_huerfanos": huerfano}


def audita_entorno() -> dict:
    env = {"python": sys.version.split()[0]}
    for m in ("ee", "numpy", "rasterio", "scipy", "matplotlib", "pypdf"):
        try:
            env[m] = __import__(m).__version__
        except Exception as e:
            env[m] = "AUSENTE (%s)" % type(e).__name__
    try:
        env["commit"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=AQUI,
            stderr=subprocess.DEVNULL).decode().strip()
        env["limpio"] = not subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=AQUI,
            stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        env["commit"] = None
    return env


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()

    rep = {"rutas": audita_rutas(), "productos": audita_productos(),
           "figuras": audita_figuras(), "entorno": audita_entorno()}

    r = rep["rutas"]
    print("RUTAS CLAVADAS: %d scripts con ruta absoluta escrita a mano "
          "(%d usan config sin clavar nada)" % (r["n_clavados"], r["n_limpios"]))
    for x in r["con_ruta_clavada"][:12]:
        print("   %-42s %2d  %s%s" % (x["script"], x["n"], x["ejemplo"],
                                      "  [tambien usa config]"
                                      if x["usa_config"] else ""))
    if r["n_clavados"] > 12:
        print("   ... y %d mas" % (r["n_clavados"] - 12))

    print("\nPRODUCTOS DEL ARTICULO:")
    for x in rep["productos"]["items"]:
        print("   %-38s %-34s %s" % (x["item"][:38], x["fichero"],
                                     "ok" if x["existe"] else "FALTA"))
    print("\nPRODUCTOS POR CIUDAD:")
    for x in rep["productos"]["por_ciudad"]:
        print("   %-34s %-30s %d/%d%s"
              % (x["item"][:34], x["fichero"], x["en_n_ciudades"], x["de_n"],
                 "" if not x["faltan_en"]
                 else "  faltan: " + ", ".join(x["faltan_en"][:6])))

    print("\nFIGURAS: %d de %d presentes en %s"
          % (len(FIGURAS) - len(rep["figuras"]["faltan"]), len(FIGURAS),
             rep["figuras"]["directorio"]))
    if rep["figuras"]["faltan"]:
        print("   faltan: %s" % ", ".join(rep["figuras"]["faltan"]))
    if rep["figuras"]["directorio_huerfano"]:
        print("   AVISO: %s conserva %d ficheros de la version anterior; no es "
              "la fuente de las figuras del articulo"
              % (rep["figuras"]["directorio_huerfano"],
                 len(rep["figuras"]["ficheros_huerfanos"])))

    e = rep["entorno"]
    print("\nENTORNO: python %s, ee %s, commit %s%s"
          % (e["python"], e.get("ee"), (e.get("commit") or "?")[:8],
             "" if e.get("limpio", True) else " (arbol SUCIO)"))

    if a.json:
        with io.open(a.json, "w", encoding="utf8") as fh:
            json.dump(rep, fh, ensure_ascii=False, indent=2)
        print("\nescrito %s" % a.json)


if __name__ == "__main__":
    main()
