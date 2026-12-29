# -*- coding: utf-8 -*-
"""Prepara el paquete local y autocontenido para una revision con Codex.

Por que existe
--------------
El sandbox de Codex no monta la unidad `X:` ni alcanza la ruta UNC del NAS, de
modo que no puede abrir ni el repositorio ni los productos. Hay que copiarle a
`C:` lo que vaya a necesitar, y lo que se le omita no lo puede verificar: lo deja
como pendiente en vez de comprobarlo. Las dos primeras rondas se empaquetaron a
mano, con el resultado previsible de que cada una llevaba un conjunto distinto y
no quedaba registro de cual.

Qué copia
---------
documentos/  el manuscrito y los documentos de metodo, enfoque y decisiones
codigo/      todos los .py de la raiz del repositorio y el paquete suhi_gee
productos/   los agregados multiciudad y el JSON de cifras del auditor
series/      <ciudad>.csv, que es el resumen_anual_mapbiomas.csv de cada ciudad

Deja en la raiz del paquete un MANIFIESTO.md con lo copiado y su fecha, para que
la siguiente ronda sepa sobre que se reviso.

Uso:
    python build_paquete_codex.py [destino]
"""
import datetime as dt
import os
import shutil
import sys

import config

DESTINO_POR_DEFECTO = os.path.join(
    os.path.expanduser("~"), "revision_codex_v6")

DOCUMENTOS = [
    "MANUSCRITO_RAET_v5.md",
    "ENFOQUE_articulo_raet.md",
    "METODOLOGIA_articulo_diurno.md",
    "METODOLOGIA_GEE_variante.md",
    "DECISIONES_universo_criterios.md",
    "JUSTIFICACION_CRITERIOS.md",
    "PERSISTENCIA_referencia_forestal.md",
    "TENDENCIAS_mann_kendall_modificado.md",
    "TERMINOLOGIA_cientifica_clasica.md",
    "PROPUESTA_definicion_ciudad_amazonica.md",
    os.path.join("estado_del_arte", "BIBLIOGRAFIA.md"),
    os.path.join("estado_del_arte", "REFERENCIAS_pendientes.md"),
]

PRODUCTOS = [
    "cifras_manuscrito.json",
    "cifras_manuscrito.txt",
    "descomposicion_suhi_multiciudad.csv",
    "tendencias_mk_modificado.csv",
    "persistencia_referencia_multiciudad.csv",
    "persistencia_efecto_suhi.csv",
    "resumen_daynight_multiciudad.csv",
    "resumen_exposicion_multiciudad.csv",
    "resumen_SUHI_multiciudad_v2.csv",
    "utfvi_urbano_multiciudad.csv",
    "tabla_maestra_paper.csv",
    "tabla_suplementaria.csv",
    "cambio_decadal.csv",
    "categoria_islas.csv",
    "focos_persistentes_multiciudad.csv",
]

AQUI = os.path.dirname(os.path.abspath(__file__))


def copia(src, dst, registro, etiqueta):
    if not os.path.exists(src):
        registro.append("  FALTA  %s (%s)" % (os.path.basename(src), etiqueta))
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    registro.append("  %-52s %8.1f KB" % (
        os.path.relpath(dst, os.path.dirname(os.path.dirname(dst))),
        os.path.getsize(dst) / 1024.0))
    return True


def main():
    destino = sys.argv[1] if len(sys.argv) > 1 else DESTINO_POR_DEFECTO
    reg = []

    reg.append("## documentos")
    for rel in DOCUMENTOS:
        copia(os.path.join(AQUI, rel),
              os.path.join(destino, "documentos", os.path.basename(rel)),
              reg, "documento")

    reg.append("\n## codigo")
    n = 0
    for fn in sorted(os.listdir(AQUI)):
        if fn.endswith(".py"):
            copia(os.path.join(AQUI, fn),
                  os.path.join(destino, "codigo", fn), reg, "guion")
            n += 1
    paq = os.path.join(AQUI, "suhi_gee")
    if os.path.isdir(paq):
        for fn in sorted(os.listdir(paq)):
            if fn.endswith(".py"):
                copia(os.path.join(paq, fn),
                      os.path.join(destino, "codigo", "suhi_gee", fn),
                      reg, "guion")
                n += 1
    reg.append("  (%d guiones)" % n)

    reg.append("\n## productos")
    for fn in PRODUCTOS:
        copia(os.path.join(config.OUTPUT_DIR, fn),
              os.path.join(destino, "productos", fn), reg, "producto")

    reg.append("\n## series")
    ciudades = config.ciudades_estudio()
    hechas = 0
    for c in ciudades:
        if copia(os.path.join(config.OUTPUT_DIR, c,
                              "resumen_anual_mapbiomas.csv"),
                 os.path.join(destino, "series", c + ".csv"), reg, "serie"):
            hechas += 1
    reg.append("  (%d de %d ciudades)" % (hechas, len(ciudades)))

    cab = ("# Paquete de revision para Codex\n\nGenerado el %s por "
           "`build_paquete_codex.py`. El sandbox de Codex no monta `X:`: las "
           "rutas absolutas que aparezcan dentro de estos ficheros no se "
           "pueden abrir y no deben seguirse.\n\n"
           % dt.date.today().isoformat())
    with open(os.path.join(destino, "MANIFIESTO.md"), "w",
              encoding="utf-8") as f:
        f.write(cab + "\n".join(reg) + "\n")

    faltan = [l for l in reg if l.strip().startswith("FALTA")]
    print("\n".join(reg[-3:]))
    print("\nFaltan %d ficheros" % len(faltan))
    for l in faltan:
        print(l)
    print("->", destino)
    return 0


if __name__ == "__main__":
    sys.exit(main())
