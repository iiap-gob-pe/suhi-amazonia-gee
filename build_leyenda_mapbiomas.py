# -*- coding: utf-8 -*-
"""Inventario REAL de clases MapBiomas C4 presentes en los 15 AOI del proyecto.

No es un volcado de la leyenda del catalogo: recorre los rasters `mb_label_<ano>`
ya descargados y mide que clases aparecen de verdad, en cuantas ciudades, con
cuanta superficie y con que firma termica. Asi la tabla de la metodologia (§9)
documenta el valor que realmente toma el raster y no una lista teorica.

La firma termica se calcula contra el bosque de tierra firme (clase 3) del mismo
AOI y ano, que es la referencia conceptual del protocolo: dice cuanto mas caliente
esta cada cobertura que el bosque, y es lo que permite ver, por ejemplo, que en
valle seco el matorral (66) es termicamente indistinguible del asfalto (24).

Salida: leyenda_mapbiomas_c4_uso.csv en la raiz de datos.

Uso:
    python build_leyenda_mapbiomas.py [--anio 2024]
"""

from __future__ import annotations

import argparse
import csv
import functools
import os

import numpy as np
import rasterio

import config
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

# Papel de cada clase en el protocolo. Solo tres se usan para calcular; el resto
# entra en el metodo D (diagnostico termico por cobertura) o solo como contexto.
USO = {
    24: "NUMERADOR — impermeable_t y urbano_t del tramo historico (§9.3)",
    3:  "REFERENCIA de verificacion — bosque de tierra firme; la referencia del "
        "SUHI es bosque_ref_fijo de Dynamic World (§4.4), la clase 3 solo "
        "comprueba la estabilidad del bosque historico",
    4:  "DIAGNOSTICO CLAVE en valle seco — bosque seco caducifolio; NO es "
        "sustituible por la clase 3 como linea base (§4.5)",
    9:  "DIAGNOSTICO — plantacion forestal; cobertura arborea antropica, no "
        "sirve de referencia natural (§4.4)",
    35: "DIAGNOSTICO — palma aceitera; dosel cerrado pero antropico",
    40: "DIAGNOSTICO — arroz (beta); su LST depende del calendario de inundacion",
    6:  "EXCLUIDA de la referencia — bosque inundable: su LST responde al pulso "
        "de inundacion, no al bioma de fondo (§4.4)",
    33: "EXCLUIDA — agua; invierte su rol termico entre dia y noche (§10.5)",
    66: "DIAGNOSTICO CLAVE en valle seco — matorral y otros arbustales; la C3 "
        "asignaba parte de esta clase a urbano (§9)",
    68: "DIAGNOSTICO — otra area natural sin vegetacion; junto a la 66 absorbe "
        "lo que la C3 llamaba urbano en los valles secos",
    25: "DIAGNOSTICO — otra area antropica sin vegetacion; no entra al numerador "
        "por no ser necesariamente impermeable",
    15: "DIAGNOSTICO (metodo D) — pasto",
    21: "DIAGNOSTICO (metodo D) — mosaico agropecuario",
    23: "DIAGNOSTICO — playa; superficie natural sin vegetacion, muy caliente",
    30: "DIAGNOSTICO — mineria; superficie desnuda antropica",
    51: "DIAGNOSTICO — herbazal inundable de tierras bajas (clase NUEVA de la C4; "
        "en la C3 formaba parte de la 11)",
    11: "DIAGNOSTICO — formacion herbacea inundable",
    12: "DIAGNOSTICO — formacion herbacea",
    82: "DIAGNOSTICO — herbazal inundable altoandino (desdobla la 11 de la C3)",
    92: "CONTEXTO — superficie rocosa (era la 29 en la C3)",
    52: "CONTEXTO — superficie salina costera (era la 32 en la C3)",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anio", type=int, default=2024,
                    help="ano de referencia (2024 = ultimo comun a C3 y C4)")
    args = ap.parse_args()

    acum = {}
    for city in TODAS:
        root = config.city_output_dir(city)
        lab = os.path.join(root, str(args.anio), f"mb_label_{args.anio}.tif")
        lst_fp = os.path.join(root, str(args.anio), f"LST_landsat_{args.anio}.tif")
        if not os.path.isfile(lab):
            print(f"  [{city}] sin mb_label {args.anio} -> omitido")
            continue
        with rasterio.open(lab) as d:
            a = d.read(1)
            px_ha = abs(d.transform.a * d.transform.e) / 1e4
        lst = None
        if os.path.isfile(lst_fp):
            with rasterio.open(lst_fp) as d:
                if (d.width, d.height) == (a.shape[1], a.shape[0]):
                    lst = d.read(1, masked=True)
        ref = None
        if lst is not None:
            m = (a == config.MB_FOREST_CLASS) & (~lst.mask)
            if m.sum() >= 200:
                ref = float(np.ma.median(lst[m]))

        for k in np.unique(a[a > 0]):
            k = int(k)
            n_px = int((a == k).sum())
            d_ = acum.setdefault(k, {"ciudades": 0, "ha": 0.0, "contrastes": []})
            d_["ciudades"] += 1
            d_["ha"] += n_px * px_ha
            if lst is not None and ref is not None:
                m = (a == k) & (~lst.mask)
                if m.sum() >= 200:
                    d_["contrastes"].append(float(np.ma.median(lst[m])) - ref)
        print(f"  [{city}] {len(np.unique(a[a > 0]))} clases")

    filas = []
    for k in sorted(acum):
        d_ = acum[k]
        c = d_["contrastes"]
        filas.append(dict(
            valor_raster=k,
            nombre=config.MB_NAMES.get(k, f"clase_{k}"),
            n_ciudades=d_["ciudades"],
            area_total_ha=round(d_["ha"], 1),
            contraste_vs_bosque_C=round(float(np.median(c)), 2) if c else None,
            n_ciudades_con_firma=len(c),
            uso_en_el_protocolo=USO.get(k, "no usada; presente en el AOI"),
        ))

    out = os.path.join(config.OUTPUT_DIR, "leyenda_mapbiomas_c4_uso.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)

    print(f"\n{'val':>4} {'nombre':38} {'ciud':>5} {'area ha':>11} {'dT vs bosque':>13}")
    for f in filas:
        dt = f["contraste_vs_bosque_C"]
        print(f"{f['valor_raster']:>4} {f['nombre'][:38]:38} {f['n_ciudades']:>5} "
              f"{f['area_total_ha']:>11,.0f} "
              f"{(f'{dt:+.2f}' if dt is not None else '   -  '):>13}")
    print(f"\n-> {out}  ({len(filas)} clases, ano {args.anio})")


if __name__ == "__main__":
    main()
