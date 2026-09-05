# -*- coding: utf-8 -*-
"""¿Se puede pasar el pipeline de MapBiomas Colección 3 a Colección 4?

La C4 de Perú SÍ existe y llega a 2025, por dos vías (ambas verificadas):
  - asset GEE : projects/mapbiomas-public/assets/peru/collection4/
                mapbiomas_peru_collection4_coverage_v1   (41 bandas, 1985-2025)
  - COG en GCS: .../initiatives/peru/collection4/lulc/coverage/peru_coverage/
                peru_coverage-col4_<AÑO>.tif  (~90 MB/año, tiled, lectura por ventana)

Este script mide si C3 y C4 son intercambiables para el uso que les da el protocolo
(definir la máscara urbana), contrastándolas en el año solapado 2024 sobre la rejilla
local de cada ciudad, y caracteriza térmicamente las clases nuevas de C4.

Salidas (datos guardados para replicar):
  mapbiomas_c3_vs_c4_2024.csv          acuerdo, área urbana e IoU por ciudad
  mapbiomas_c4_firma_termica.csv       LST mediana por clase C4 y contraste con bosque
"""
from __future__ import annotations
import csv, os
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
C4_COG = ("/vsicurl/https://storage.googleapis.com/mapbiomas-public/initiatives/peru/"
          "collection4/lulc/coverage/peru_coverage/peru_coverage-col4_{anio}.tif")
C4_ASSET = ("projects/mapbiomas-public/assets/peru/collection4/"
            "mapbiomas_peru_collection4_coverage_v1")
ANIO = 2024
URB = 24
BOSQUE = 3

CIUDADES = ["iquitos", "pucallpa", "yurimaguas", "puerto_maldonado", "jaen",
            "bagua_grande", "la_merced", "rioja", "tarapoto", "moyobamba",
            "nueva_cajamarca", "satipo", "tocache", "tingo_maria", "chachapoyas"]

# Leyendas oficiales (PDF "Leyenda Corta EN/ES" de MapBiomas Peru, agosto 2026).
# OJO: 66 y 68 NO son clases nuevas de la C4, ya estaban en la leyenda de la C3;
# lo que cambia es que la C4 SI las asigna dentro de estos AOI y la C3 no.
LEYENDA_C4 = {
    1: "formacion boscosa", 3: "bosque", 4: "bosque seco", 5: "manglar",
    6: "bosque inundable", 10: "formacion natural no boscosa",
    11: "formacion herbacea inundable", 51: "herbazal inundable de tierras bajas",
    82: "herbazal inundable altoandino", 12: "formacion herbacea",
    13: "formaciones arbustivas y otras", 66: "matorral y otros arbustales",
    70: "loma costera (beta)", 14: "area agropecuaria", 21: "mosaico agropecuario",
    9: "plantacion forestal", 35: "palma aceitera", 40: "arroz (beta)",
    15: "pasto (beta)", 22: "area sin vegetacion", 24: "infraestructura urbana",
    30: "mineria", 23: "playa", 92: "superficie rocosa",
    52: "superficie salina costera", 61: "superficie de salar",
    68: "otra area natural sin vegetacion", 25: "otra area antropica sin vegetacion",
    26: "cuerpo de agua", 33: "rio, lago u oceano", 31: "acuicultura",
    34: "glaciar", 27: "no observado", 0: "sin dato",
}
LEYENDA_C3 = {**LEYENDA_C4,
              25: "otra area sin vegetacion", 66: "matorral",
              13: "otra formacion no boscosa", 18: "agricultura",
              11: "zona pantanosa o pastizal inundable", 12: "pastizal / herbazal",
              72: "otros cultivos", 29: "afloramiento rocoso", 32: "salina costera"}
# Renumeraciones C3 -> C4 que rompen cualquier codigo que fije IDs a mano:
RENUMERADAS = {29: 92, 32: 52}          # afloramiento rocoso, salina costera
# 11 (pastizal inundable) se divide en 51 (tierras bajas) y 82 (altoandino).
# 72 (otros cultivos) desaparece.  24 (infraestructura urbana) NO cambia.
NOMBRES = LEYENDA_C4


def carga(c, anio):
    """Devuelve C3 local, C4 remoto en la misma rejilla, LST y ha/pixel."""
    fp = os.path.join(ROOT, c, str(anio), f"mb_label_{anio}.tif")
    with rasterio.open(fp) as s:
        c3 = s.read(1)
        perfil = dict(height=s.height, width=s.width, transform=s.transform, crs=s.crs)
        px_ha = abs(s.transform.a * s.transform.e) / 10000.0
    c4 = np.zeros((perfil["height"], perfil["width"]), dtype=np.uint8)
    with rasterio.open(C4_COG.format(anio=anio)) as src:
        reproject(rasterio.band(src, 1), c4, src_transform=src.transform, src_crs=src.crs,
                  dst_transform=perfil["transform"], dst_crs=perfil["crs"],
                  resampling=Resampling.nearest)
    fl = os.path.join(ROOT, c, str(anio), f"LST_landsat_{anio}.tif")
    lst = None
    if os.path.exists(fl):
        with rasterio.open(fl) as s:
            lst = s.read(1, masked=True)
    return c3, c4, lst, px_ha


def main():
    comp, firma = [], []
    print(f"{'ciudad':17} {'acuerdo':>8} {'urbC3 ha':>9} {'urbC4 ha':>9} {'dif':>7} {'IoU':>6}")
    for c in CIUDADES:
        c3, c4, lst, px_ha = carga(c, ANIO)
        val = c3 > 0
        acuerdo = float((c3[val] == c4[val]).mean())
        u3, u4 = c3 == URB, c4 == URB
        ha3, ha4 = u3.sum() * px_ha, u4.sum() * px_ha
        union = np.logical_or(u3, u4).sum()
        iou = float(np.logical_and(u3, u4).sum() / union) if union else float("nan")
        dif = 100 * (ha4 - ha3) / ha3 if ha3 else None
        comp.append(dict(ciudad=c, anio=ANIO, acuerdo_global=round(acuerdo, 4),
                         urbano_c3_ha=round(ha3, 1), urbano_c4_ha=round(ha4, 1),
                         dif_urbano_pct=round(dif, 2) if dif is not None else None,
                         iou_urbano=round(iou, 4),
                         clases_solo_c4=";".join(map(str, sorted(
                             set(np.unique(c4[val]).tolist()) - set(np.unique(c3[val]).tolist()))))))
        print(f"{c:17} {acuerdo:7.1%} {ha3:9.0f} {ha4:9.0f} "
              f"{(f'{dif:+6.1f}%' if dif is not None else '   n/a'):>7} {iou:6.2f}")

        if lst is None:
            continue
        mb = (c4 == BOSQUE) & (~lst.mask)
        ref = float(np.ma.median(lst[mb])) if mb.sum() >= 200 else None
        for k in sorted(set(np.unique(c4[val]).tolist())):
            m = (c4 == k) & (~lst.mask)
            if m.sum() < 200:
                continue
            med = float(np.ma.median(lst[m]))
            firma.append(dict(ciudad=c, anio=ANIO, clase_c4=int(k),
                              nombre=NOMBRES.get(int(k), "?"), n_pixeles=int(m.sum()),
                              area_ha=round(m.sum() * px_ha, 1), lst_mediana_C=round(med, 2),
                              contraste_vs_bosque_C=round(med - ref, 2) if ref is not None else None))

    for nombre, filas in (("mapbiomas_c3_vs_c4_2024.csv", comp),
                          ("mapbiomas_c4_firma_termica.csv", firma)):
        p = os.path.join(ROOT, nombre)
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(filas[0]))
            w.writeheader()
            w.writerows(filas)
        print(f"-> {nombre} ({len(filas)} filas)")

    a = [r["acuerdo_global"] for r in comp]
    i = [r["iou_urbano"] for r in comp]
    d = [r["dif_urbano_pct"] for r in comp if r["dif_urbano_pct"] is not None]
    print(f"\nacuerdo global  : mediana {np.median(a):.1%} (min {min(a):.1%})")
    print(f"IoU urbano      : mediana {np.median(i):.2f}  (min {min(i):.2f})")
    print(f"dif area urbana : mediana {np.median(d):+.1f}% (min {min(d):+.1f}%, max {max(d):+.1f}%)")
    malas = [r["ciudad"] for r in comp if r["iou_urbano"] < 0.85]
    print(f"ciudades NO intercambiables (IoU < 0.85): {malas or 'ninguna'}")
    print(f"\nasset GEE con 2025: {C4_ASSET}")


if __name__ == "__main__":
    main()
