"""Serie SUHI SOLO Dynamic World (2016-2025) — análisis independiente.

Dynamic World solo existe desde 2015-06-27, así que su ventana nativa es
2016-2025. Este script NO recalcula nada: filtra los años de fuente
`dynamic_world` de la serie híbrida ya generada (resumen_anual.csv /
reporte_calidad.json) a archivos propios, para poder correr un análisis y un
gráfico exclusivos de Dynamic World, en paralelo al de MapBiomas puro.

Salidas: resumen_anual_dw.csv, reporte_calidad_dw.json.
Luego: python analisis_historico.py --csv resumen_anual_dw.csv \
         --json reporte_calidad_dw.json --suffix _dw --homogeneo
"""

from __future__ import annotations

import argparse
import csv
import json
import os

import config


def main():
    raise SystemExit(
        "SUPERADO por rebuild_dw_series_local.py. Este script no recalculaba: "
        "filtraba los anos DW de la serie HIBRIDA, que se retiro (METODOLOGIA "
        "§9.1). Como resumen_anual.csv es hoy solo salida de FASE 1, seguir "
        "usandolo aqui copiaria valores obsoletos sobre la serie DW recomputada.")


def _main_superado():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default="iquitos")
    opts = ap.parse_args()
    out_root = config.city_output_dir(opts.ciudad)

    # CSV: conservar solo filas de fuente Dynamic World
    src_csv = os.path.join(out_root, "resumen_anual.csv")
    dst_csv = os.path.join(out_root, "resumen_anual_dw.csv")
    n = 0
    with open(src_csv, encoding="utf-8") as f, \
         open(dst_csv, "w", newline="", encoding="utf-8") as g:
        r = csv.DictReader(f)
        w = csv.DictWriter(g, fieldnames=r.fieldnames)
        w.writeheader()
        for row in r:
            if (row.get("fuente_mascara_urbana") or "").strip() == "dynamic_world":
                w.writerow(row); n += 1

    # JSON: conservar solo los años Dynamic World (>= 2016)
    src_json = os.path.join(out_root, "reporte_calidad.json")
    dst_json = os.path.join(out_root, "reporte_calidad_dw.json")
    if os.path.exists(src_json):
        rep = json.load(open(src_json, encoding="utf-8"))
        rep["anios"] = [y for y in rep.get("anios", [])
                        if (y.get("fuente_mascara_urbana") == "dynamic_world"
                            or int(y["anio"]) >= 2016)]
        rep["serie"] = "solo Dynamic World 2016-2025"
        with open(dst_json, "w", encoding="utf-8") as g:
            json.dump(rep, g, ensure_ascii=False, indent=2)

    print(f"Serie Dynamic World: {n} años -> {dst_csv}")


if __name__ == "__main__":
    main()
