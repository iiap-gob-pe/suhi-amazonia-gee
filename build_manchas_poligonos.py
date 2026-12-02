# -*- coding: utf-8 -*-
"""Vectoriza la mancha urbana contigua de cada candidato, para el mapa.

`build_cascada_criterios.py` calcula la mancha para medir C2 (poblacion de la
aglomeracion) y C3 (superficie), pero solo guarda las cifras. Este script
rehace la misma mancha y la guarda como poligono, para poder dibujarla en el
mapa y leer su superficie en hectareas junto a cada punto.

Se separa del otro script a proposito: la cascada es la que decide, y esto es
cartografia derivada. Si cambia el umbral de GHSL hay que correr los dos.

Entrada:  cascada/cascada_criterios.csv  (y el progreso de aquella corrida)
Salida:   cascada/manchas_urbanas.geojson   un poligono por aglomeracion, con
                                            superficie en ha y poblacion
          cascada/manchas_urbanas.csv       la tabla equivalente

Uso:
  python build_manchas_poligonos.py [--limite N]
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import rasterio
import rasterio.features
import requests
from scipy import ndimage
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")
GHSL_UMBRAL_M2 = 1500
PIX_DEG = 1.0 / 1200.0
TOL_GRADOS = 0.0003          # ~33 m: suaviza el dentado del pixel sin mover
                             # el borde mas que el propio tamano de celda


def ee_init():
    import ee
    ee.Initialize(project=os.environ.get("GEE_PROJECT",
                                         "islas-de-calor-484915"))
    return ee


def baja_ventana(lon, lat, radio_km):
    import ee
    d = radio_km / 111.32
    n = int(2 * d / PIX_DEG)
    img = ee.Image("JRC/GHSL/P2023A/GHS_BUILT_S/2020").select("built_surface")
    url = img.getDownloadURL({"crs": "EPSG:4326",
                              "crs_transform": [PIX_DEG, 0, lon - d,
                                                0, -PIX_DEG, lat + d],
                              "dimensions": [n, n], "format": "GEO_TIFF"})
    for i in range(5):
        r = requests.get(url, timeout=180)
        if r.status_code == 200:
            break
        time.sleep(3 * (i + 1))
    else:
        raise RuntimeError(f"descarga fallida ({r.status_code})")
    with rasterio.MemoryFile(r.content) as mf, mf.open() as ds:
        return ds.read(1), ds.transform


def poligono(arr, tr, lon, lat):
    """(poligono shapely, ha) de la mancha que contiene al punto."""
    binario = arr >= GHSL_UMBRAL_M2
    etiq, _ = ndimage.label(binario, structure=np.ones((3, 3), int))
    col = min(max(int((lon - tr.c) / tr.a), 0), etiq.shape[1] - 1)
    fil = min(max(int((lat - tr.f) / tr.e), 0), etiq.shape[0] - 1)
    lab = etiq[fil, col]
    if lab == 0:
        d, idx = ndimage.distance_transform_edt(etiq == 0, return_indices=True)
        if d[fil, col] * PIX_DEG * 111320 > 1000:
            return None, 0.0
        lab = etiq[idx[0][fil, col], idx[1][fil, col]]
        if lab == 0:
            return None, 0.0
    m = (etiq == lab).astype(np.uint8)
    filas = np.arange(m.shape[0])
    lats = tr.f + (filas + 0.5) * tr.e
    a_fila = (PIX_DEG * 111320.0) ** 2 * np.cos(np.radians(lats)) / 1e4  # ha
    ha = float((m.sum(axis=1) * a_fila).sum())
    geos = [shape(g) for g, v in
            rasterio.features.shapes(m, mask=m.astype(bool), transform=tr)
            if v == 1]
    if not geos:
        return None, 0.0
    g = unary_union(geos).simplify(TOL_GRADOS, preserve_topology=True)
    return g, ha


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cascada", default=os.path.join(DATA, "cascada"))
    ap.add_argument("--limite", type=int, default=0)
    a = ap.parse_args()

    fp = os.path.join(a.cascada, "cascada_criterios.csv")
    c = pd.read_csv(fp, dtype={"codigo_ign": str})
    c = c[c["mancha_km2"] > 0].copy()
    # Una mancha por aglomeracion: si varios candidatos comparten la misma, se
    # vectoriza una sola vez y se nombra con el mayor de ellos.
    c = c.sort_values("aglomeracion_pob_2017", ascending=False)
    c = c.drop_duplicates("aglomeracion_id") if "aglomeracion_id" in c \
        else c
    if a.limite:
        c = c.head(a.limite)
    print(f"{len(c)} manchas que vectorizar")

    prog = os.path.join(os.environ.get("TEMP", "."),
                        "cascada_progreso.json")
    radios = {}
    if os.path.exists(prog):
        radios = {k: v.get("radio_km", 15)
                  for k, v in json.load(open(prog, encoding="utf-8")).items()}

    ee_init()
    feats, filas = [], []
    for n, (_, r) in enumerate(c.iterrows(), 1):
        k = str(r["codigo_ign"])
        try:
            arr, tr = baja_ventana(float(r["lon"]), float(r["lat"]),
                                   radios.get(k, 15))
            g, ha = poligono(arr, tr, float(r["lon"]), float(r["lat"]))
        except Exception as e:                               # noqa: BLE001
            print(f"   {r['centro_poblado']}: error {str(e)[:70]}")
            continue
        if g is None:
            continue
        props = {"codigo_ign": k, "centro_poblado": r["centro_poblado"],
                 "departamento": r["departamento"],
                 "mancha_ha": round(ha, 1),
                 "mancha_km2": round(ha / 100.0, 2),
                 "aglomeracion_pob_2017": int(r["aglomeracion_pob_2017"]),
                 "aglomeracion_ccpp": int(r["aglomeracion_ccpp"]),
                 "escalon": r.get("escalon", "")}
        feats.append({"type": "Feature", "properties": props,
                      "geometry": mapping(g)})
        filas.append(props)
        if n % 25 == 0 or n == len(c):
            print(f"   {n:4}/{len(c)}  {r['centro_poblado'][:24]:24} "
                  f"{ha:9.1f} ha")

    gj = {"type": "FeatureCollection", "features": feats}
    fo = os.path.join(a.cascada, "manchas_urbanas.geojson")
    with open(fo, "w", encoding="utf-8") as f:
        json.dump(gj, f, ensure_ascii=False)
    pd.DataFrame(filas).sort_values("mancha_ha", ascending=False).to_csv(
        os.path.join(a.cascada, "manchas_urbanas.csv"), index=False,
        encoding="utf-8")
    print(f"\n{len(feats)} poligonos -> {fo} "
          f"({os.path.getsize(fo) / 1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
