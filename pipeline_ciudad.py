"""Driver: corre el pipeline COMPLETO para una o varias ciudades.

Ejecuta, por ciudad y en orden, todo lo desarrollado para Iquitos:
  1. run_pilot_iquitos.py --years 1985 2025  (mascaras fijas + serie completa +
     productos + reporte de calidad; descarga mb_label historico y moderno, MODIS)
  2. build_mapbiomas_series.py               (serie homogenea pura MapBiomas +
     impermeable_t; figura de comparacion de fuentes)
  3. build_dw_series.py                       (serie solo Dynamic World)
  4. analisis_historico.py                    (reporte hibrido)
  5. analisis_historico.py --suffix _mapbiomas (reporte MapBiomas homogeneo)
  6. analisis_historico.py --suffix _dw        (reporte Dynamic World)
  7. analisis_diurno_nocturno.py              (SUHI dia/noche MODIS)

Cada paso corre como subproceso aislado: si uno falla, se registra y se continua
con el siguiente (y con la siguiente ciudad). Los PDFs se generan aparte con Edge.

Uso:
  python pipeline_ciudad.py --ciudades pucallpa tarapoto ...
  python pipeline_ciudad.py --todas          # todas las que tengan aoi_fijo.gpkg
  python pipeline_ciudad.py --todas --solo-analisis   # omite el paso 1 (largo)
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

import config

PY = sys.executable
HERE = os.path.dirname(os.path.abspath(__file__))


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run(step, args, cont_on_fail=True):
    log(f"  -> {step}: {' '.join(args)}")
    t0 = time.time()
    r = subprocess.run([PY, "-u"] + args, cwd=HERE)
    dt = time.time() - t0
    ok = r.returncode == 0
    log(f"  <- {step}: {'OK' if ok else 'FALLO rc=%d' % r.returncode} ({dt/60:.1f} min)")
    if not ok and not cont_on_fail:
        raise RuntimeError(f"{step} fallo")
    return ok


EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def make_pdfs(ciudad):
    """Genera PDF de los 4 reportes con Edge headless."""
    if not os.path.exists(EDGE):
        log("  make_pdfs: Edge no encontrado, se omite")
        return False
    root = config.city_output_dir(ciudad)
    pdf_dir = os.path.join(root, "pdf")
    os.makedirs(pdf_dir, exist_ok=True)
    reports = ["reporte_historico", "reporte_historico_mapbiomas",
               "reporte_historico_dw", "reporte_diurno_nocturno"]
    made = 0
    for r in reports:
        html = os.path.join(root, r + ".html")
        if not os.path.exists(html):
            continue
        pdf = os.path.join(pdf_dir, r + ".pdf")
        try:
            subprocess.run([EDGE, "--headless", "--disable-gpu",
                            "--no-pdf-header-footer",
                            f"--print-to-pdf={pdf}", "file:///" + html.replace("\\", "/")],
                           timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if os.path.exists(pdf):
                made += 1
        except Exception as e:
            log(f"  pdf {r}: {e}")
    log(f"  make_pdfs: {made} PDFs")
    return made > 0


def cities_with_aoi():
    base = config.INTERIM_DIR
    out = []
    for c in sorted(os.listdir(base)):
        if os.path.exists(os.path.join(base, c, "aoi_fijo.gpkg")):
            out.append(c)
    return out


def run_city(ciudad, solo_analisis=False):
    log(f"===== CIUDAD: {ciudad} =====")
    ok = {}
    if not solo_analisis:
        ok["pilot"] = run("pilot", ["run_pilot_iquitos.py", "--ciudad", ciudad,
                                    "--years", "1985", "2025"])
    ok["mapbiomas_build"] = run("mapbiomas_build",
                                ["build_mapbiomas_series.py", "--ciudad", ciudad])
    ok["dw_build"] = run("dw_build", ["build_dw_series.py", "--ciudad", ciudad])
    ok["hibrido"] = run("hibrido", ["analisis_historico.py", "--ciudad", ciudad])
    ok["mapbiomas"] = run("mapbiomas", [
        "analisis_historico.py", "--ciudad", ciudad,
        "--csv", "resumen_anual_mapbiomas.csv",
        "--json", "reporte_calidad_mapbiomas.json",
        "--suffix", "_mapbiomas", "--mask-suffix", "_mb", "--homogeneo"])
    ok["dw"] = run("dw", [
        "analisis_historico.py", "--ciudad", ciudad,
        "--csv", "resumen_anual_dw.csv", "--json", "reporte_calidad_dw.json",
        "--suffix", "_dw", "--homogeneo"])
    ok["daynight"] = run("daynight", ["analisis_diurno_nocturno.py", "--ciudad", ciudad])
    ok["pdf"] = make_pdfs(ciudad)
    log(f"===== {ciudad} RESUMEN: " +
        ", ".join(f"{k}={'OK' if v else 'X'}" for k, v in ok.items()))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--excluir", nargs="+", default=["iquitos"])
    ap.add_argument("--solo-analisis", action="store_true",
                    help="omite el paso 1 (asume productos ya descargados)")
    opts = ap.parse_args()

    if opts.todas:
        ciudades = [c for c in cities_with_aoi() if c not in opts.excluir]
    else:
        ciudades = opts.ciudades or []
    if not ciudades:
        log("Sin ciudades. Usa --ciudades ... o --todas")
        return

    log(f"Pipeline para {len(ciudades)} ciudades: {', '.join(ciudades)}")
    resumen = {}
    for c in ciudades:
        try:
            resumen[c] = run_city(c, opts.solo_analisis)
        except Exception as e:
            log(f"  ERROR fatal en {c}: {e}")
            resumen[c] = {"error": str(e)}
    log("========== FIN ==========")
    for c, r in resumen.items():
        if "error" in r:
            log(f"  {c}: ERROR {r['error']}")
        else:
            log(f"  {c}: " + ", ".join(f"{k}={'OK' if v else 'X'}" for k, v in r.items()))


if __name__ == "__main__":
    main()
