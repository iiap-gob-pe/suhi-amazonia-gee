# -*- coding: utf-8 -*-
"""Sello de PROCEDENCIA para los productos derivados: sin esto, un CSV en disco
no permite saber con que codigo ni con que parametros se genero.

Un fichero de resultados es reproducible solo si lleva consigo tres cosas: con que
version del codigo se hizo, con que parametros, y sobre que insumos. Este modulo
las reune en un bloque que cada script incrusta en su JSON de fuentes.

Uso:
    from procedencia import sello
    doc = {"indices": ...}
    doc.update(sello("build_indices_suhi.py", argv=sys.argv,
                     insumos=[fp1, fp2], parametros={"min_px_clase": 200}))
"""

from __future__ import annotations

import hashlib
import os
import platform
import subprocess
import sys
import time

import config

RAIZ_CODIGO = os.path.dirname(os.path.abspath(__file__))


def _git(*args):
    try:
        r = subprocess.run(["git"] + list(args), cwd=RAIZ_CODIGO,
                           capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def _sha1(fp, limite_mb=200):
    """SHA-1 del fichero. Se omite en ficheros muy grandes: el objetivo es
    identificar tablas y configuraciones, no rasters de varios GB."""
    try:
        if os.path.getsize(fp) > limite_mb * 1e6:
            return f"omitido (>{limite_mb} MB)"
        h = hashlib.sha1()
        with open(fp, "rb") as fh:
            for b in iter(lambda: fh.read(1 << 20), b""):
                h.update(b)
        return h.hexdigest()
    except OSError:
        return None


def sello(script, argv=None, insumos=(), parametros=None):
    """Bloque de procedencia listo para volcar a JSON."""
    sucio = _git("status", "--porcelain")
    return {
        "procedencia": {
            "script": script,
            "comando": " ".join(argv) if argv else None,
            "generado": time.strftime("%Y-%m-%d %H:%M:%S"),
            "commit": _git("rev-parse", "--short", "HEAD"),
            "rama": _git("rev-parse", "--abbrev-ref", "HEAD"),
            # Si el arbol esta sucio, el commit NO identifica el codigo que corrio:
            # se avisa en vez de dar una trazabilidad falsa.
            "arbol_limpio": (sucio == "") if sucio is not None else None,
            "aviso": (None if sucio == "" else
                      "arbol de trabajo con cambios sin commitear: el commit no "
                      "identifica exactamente el codigo ejecutado"),
            # Listar QUE esta sucio hace el aviso accionable: no es lo mismo un
            # documento suelto que un modulo que el propio pipeline importa.
            "sin_commitear": ([l[3:] for l in sucio.splitlines()][:40]
                              if sucio else []),
            "python": sys.version.split()[0],
            "plataforma": platform.platform(),
            "directorio_datos": config.OUTPUT_DIR,
            "parametros": parametros or {},
            "insumos": [{"ruta": os.path.relpath(f, config.OUTPUT_DIR)
                         if f.startswith(config.OUTPUT_DIR) else f,
                         "sha1": _sha1(f),
                         "bytes": os.path.getsize(f) if os.path.isfile(f) else None}
                        for f in insumos if f],
        }
    }
