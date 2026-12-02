# -*- coding: utf-8 -*-
"""Crea el aoi_fijo.gpkg de las ciudades nuevas, al estilo de las quince.

Los AOI existentes son cuadrados en EPSG:32718 centrados en la ciudad, con
lados escalonados segun su tamano: 26,6 km para las menores (La Merced,
Satipo, Tocache, Rioja, Nueva Cajamarca), 33,3 km para las intermedias y
40 km para Iquitos y Pucallpa. Las nuevas son todas pequenas, asi que les
toca el escalon de 26,6 km, el mismo que Tocache.

El centro sale de la coordenada del centro poblado del IGN que encabeza la
aglomeracion, la misma que ya uso la cascada de criterios.

Uso:
  python crea_aoi_ciudades_nuevas.py --ciudades requena atalaya juanjui
"""
import argparse
import os
import sys

import geopandas as gpd
import pandas as pd
from shapely.geometry import box

import config

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")

# nombre interno -> como aparece en el padron del IGN
#
# Dos casos no son traduccion directa: la cascada elige como cabecera de la
# aglomeracion el centro poblado de mancha mayor, y ahi sale un anexo en vez
# del nombre de la ciudad. Pichanaqui aparece como A.H. SANTA ROSA y Pangoa
# como SAN RAMON DE PANGOA. Se centra el AOI en el centro poblado que es
# capital de distrito, que es el nucleo real.
NOMBRE_IGN = {"requena": "REQUENA", "atalaya": "ATALAYA",
              "juanjui": "JUANJUI", "contamana": "CONTAMANA",
              "nauta": "NAUTA", "aguaytia": "AGUAYTÍA",
              "bellavista": "BELLAVISTA",
              "pichanaqui": "BAJO PICHANAQUI",
              "pangoa": "SAN MARTIN DE PANGOA",
              "san_ramon": "SAN RAMON", "mazamari": "MAZAMARI",
              "aucayacu": "AUCAYACU", "villa_rica": "VILLA RICA",
              "oxapampa": "OXAPAMPA", "quillabamba": "QUILLABAMBA",
              "pichari": "PICHARI", "lamas": "LAMAS", "soritor": "SORITOR",
              "segunda_jerusalen": "SEGUNDA JERUSALEN-AZUNGUILLO"}
LADOS_KM = [26.6, 33.3, 40.0]       # los tres escalones que ya usa el estudio


def lado_para(mancha_km2):
    """Mismo escalon que usan las quince, segun el tamano de la mancha."""
    if mancha_km2 >= 20:
        return LADOS_KM[2]
    if mancha_km2 >= 5:
        return LADOS_KM[1]
    return LADOS_KM[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+", required=True)
    ap.add_argument("--interim", default=config.INTERIM_DIR)
    a = ap.parse_args()

    c = pd.read_csv(os.path.join(DATA, "cascada", "cascada_criterios.csv"),
                    dtype={"codigo_ign": str})
    for ciudad in a.ciudades:
        nom = NOMBRE_IGN.get(ciudad, ciudad.upper())
        q = c[c.centro_poblado.astype(str).str.upper() == nom]
        if q.empty:
            print(f"  {ciudad}: no esta en la cascada, lo salto")
            continue
        r = q.sort_values("mancha_km2", ascending=False).iloc[0]
        lado = lado_para(float(r["mancha_km2"]))
        p = gpd.GeoSeries(gpd.points_from_xy([r["lon"]], [r["lat"]]),
                          crs=4326).to_crs(config.CRS_OUT).iloc[0]
        h = lado * 1000 / 2.0
        # Se redondea a la malla de 30 m para que encaje con Landsat.
        x0 = round((p.x - h) / 30) * 30
        y0 = round((p.y - h) / 30) * 30
        g = box(x0, y0, x0 + round(lado * 1000 / 30) * 30,
                y0 + round(lado * 1000 / 30) * 30)
        gdf = gpd.GeoDataFrame({"ciudad": [ciudad],
                                "area_ha": [round(g.area / 1e4, 1)]},
                               geometry=[g], crs=config.CRS_OUT)
        d = os.path.join(a.interim, ciudad)
        os.makedirs(d, exist_ok=True)
        fp = os.path.join(d, "aoi_fijo.gpkg")
        gdf.to_file(fp, layer="aoi_fijo", driver="GPKG")
        print(f"  {ciudad:12} lado {lado:4.1f} km · {gdf.area_ha[0]:>9,.0f} ha"
              f" · centro ({r['lon']:.4f}, {r['lat']:.4f}) -> {fp}"
              .replace(",", " "))
    return 0


if __name__ == "__main__":
    sys.exit(main())
