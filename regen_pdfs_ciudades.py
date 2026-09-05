# -*- coding: utf-8 -*-
"""Regenera los PDF por ciudad desde el HTML vigente (Edge headless).

Los HTML de <ciudad>/reporte_historico*.html se reconstruyeron el 18/08/2026 y ya
incluyen 2025, pero los PDF de <ciudad>/pdf/ seguian siendo del 11/07/2026, con
figuras que solo llegaban a 2020-2021. Esto los pone al dia.

Misma logica que pipeline_ciudad.make_pdfs(), pero sin importar el pipeline (que
arrastra dependencias de Earth Engine que aqui no hacen falta).
"""
from __future__ import annotations
import os, sys, shutil, subprocess, time

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
REPORTES = ["reporte_historico", "reporte_historico_mapbiomas",
            "reporte_historico_dw", "reporte_diurno_nocturno"]
CIUDADES = ["iquitos", "pucallpa", "yurimaguas", "puerto_maldonado", "jaen",
            "bagua_grande", "la_merced", "rioja", "tarapoto", "moyobamba",
            "nueva_cajamarca", "satipo", "tocache", "tingo_maria", "chachapoyas"]


def main():
    if not os.path.exists(EDGE):
        sys.exit(f"Edge no encontrado en {EDGE}")

    total, saltados, fallidos = 0, 0, []
    for ciudad in CIUDADES:
        root = os.path.join(ROOT, ciudad)
        pdf_dir = os.path.join(root, "pdf")
        os.makedirs(pdf_dir, exist_ok=True)
        hechos = []
        for r in REPORTES:
            html = os.path.join(root, r + ".html")
            if not os.path.exists(html):
                saltados += 1
                continue
            pdf = os.path.join(pdf_dir, r + ".pdf")
            # conservar el PDF viejo una sola vez, por si hay que comparar
            viejo = os.path.join(pdf_dir, r + "_pre2025.pdf")
            if os.path.exists(pdf) and not os.path.exists(viejo):
                shutil.copy2(pdf, viejo)
            antes = os.path.getmtime(pdf) if os.path.exists(pdf) else 0
            try:
                subprocess.run([EDGE, "--headless", "--disable-gpu",
                                "--no-pdf-header-footer",
                                f"--print-to-pdf={pdf}",
                                "file:///" + html.replace("\\", "/")],
                               timeout=300, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
            except Exception as e:
                fallidos.append(f"{ciudad}/{r}: {e}")
                continue
            if os.path.exists(pdf) and os.path.getmtime(pdf) > antes:
                hechos.append(f"{r} ({os.path.getsize(pdf)//1024} KB)")
                total += 1
            else:
                fallidos.append(f"{ciudad}/{r}: no se regenero")
        print(f"{ciudad:18} {len(hechos)} PDF  ->  {', '.join(hechos)}", flush=True)

    print(f"\nregenerados: {total} | sin HTML: {saltados} | fallidos: {len(fallidos)}")
    for f in fallidos:
        print("  !!", f)


if __name__ == "__main__":
    main()
