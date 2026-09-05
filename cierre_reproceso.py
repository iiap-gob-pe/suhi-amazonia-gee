"""CIERRE del reproceso: deja las 15 ciudades consistentes bajo el mismo filtro.

Se ejecuta cuando termina la FASE 1 con el cribado por escena. Encadena, en el
orden de dependencias documentado en §9.4 —que importa, porque cada eslabon lee
del anterior—:

  1. re-etiquetado global con el piso de SUHI POR BIOMA (§4.5) y el nivel
     diagnostico de cobertura (§7.5). No recalcula nada: solo reevalua banderas.
  2. serie MapBiomas (recomputa SUHI local) y serie DW (idem), por ciudad.
     Son los DOS analisis PARALELOS de §9.1 y NO se unen: la serie hibrida
     que antes se ensamblaba aqui quedo retirada.
  3. reportes historicos (MapBiomas y DW).
  4. sintesis multi-ciudad: cuadro dia/noche multisensor y tablas del paper.

Es idempotente: puede repetirse sin efectos secundarios.

Uso:
    python cierre_reproceso.py                 # las 15
    python cierre_reproceso.py --ciudades iquitos jaen
"""

from __future__ import annotations

import argparse
import functools
import subprocess
import sys
import time

import config
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)


def _run(cmd, etiqueta, timeout=5400):
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable] + cmd, capture_output=True,
                           text=True, timeout=timeout)
        ok = r.returncode == 0
    except subprocess.TimeoutExpired:
        ok, r = False, None
    print(f"    {etiqueta:34s} {'OK' if ok else 'FALLO'} ({(time.time()-t0)/60:.1f} min)")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+", default=None)
    ap.add_argument("--saltar-series", action="store_true",
                    help="solo re-etiquetar y sintetizar (sin recomputar series)")
    args = ap.parse_args()
    ciudades = args.ciudades or TODAS
    t0 = time.time()

    print("=== 1. RE-ETIQUETADO GLOBAL (piso de SUHI por bioma + nivel diagnostico) ===")
    _run(["reflag_cobertura_diagnostico.py", "--todas"], "reflag global", 3600)

    if not args.saltar_series:
        print("\n=== 2-4. SERIES Y REPORTES POR CIUDAD ===")
        for i, c in enumerate(ciudades, 1):
            print(f"  [{i}/{len(ciudades)}] {c}")
            _run(["build_mapbiomas_series.py", "--ciudad", c], "serie MapBiomas")
            _run(["rebuild_dw_series_local.py", "--ciudad", c], "serie Dynamic World")
            _run(["run_series_reportes.py", "--ciudades", c], "reportes historicos")

    print("\n=== 5. SINTESIS MULTI-CIUDAD ===")
    for script, etq in [("build_resumen_daynight_multiciudad.py", "cuadro dia/noche"),
                        ("build_resumen_multiciudad_v2.py", "resumen SUHI v2"),
                        ("build_tabla_maestra_paper.py", "tabla maestra"),
                        ("build_tabla_suplementaria.py", "tabla suplementaria"),
                        ("compara_correccion_numerador.py", "efecto de correcciones")]:
        _run([script], etq)

    print(f"\nCIERRE COMPLETO en {(time.time()-t0)/60:.0f} min")


if __name__ == "__main__":
    main()
