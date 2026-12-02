# -*- coding: utf-8 -*-
"""Recalcula la mancha urbana contigua con Sentinel-2 (Dynamic World), a 20 m.

POR QUE SE REHACE
-----------------
La primera pasada delimito la mancha con **GHS-BUILT-S a 100 m**, que sirve
para cribar 471 candidatos pero es grueso para medir: a esa resolucion un
borde urbano se redondea en saltos de 1 ha, las manchas pequenas se inflan o
se parten, y ademas la capa es de 2020 y no se actualiza.

Esta pasada la rehace con **Dynamic World**, que deriva de Sentinel-2 a 10 m y
es la misma fuente con la que el protocolo construye sus mascaras urbanas. El
umbral es el del propio proyecto, `DW_BUILT_THRESH = 0.3`, calibrado para
periurbano amazonico (§9.3 de la metodologia): asi la mancha que decide C2 y la
mascara con la que luego se calcula el SUHI hablan el mismo idioma.

Se trabaja a **20 m** y no a 10: el umbral de C2 es 1 km², que a 20 m son 2 500
pixeles: de sobra para medirlo, y permite una ventana de 50 km de lado sin
descargar 16 megapixeles por ciudad.

QUE CAMBIA RESPECTO DE GHSL
---------------------------
Lo escribe el propio script al final: por cada ciudad, mancha GHSL contra
mancha DW, y cuantas cambian de veredicto en C2. Esa comparacion es un
resultado, no un descarte: dice cuanto depende el universo de la capa elegida.

Uso:
  python build_manchas_sentinel.py [--anios 2022 2025] [--min-ghsl 0.3]
"""
import argparse
import datetime as dt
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
from shapely.geometry import mapping
from shapely.ops import unary_union
from shapely.geometry import shape

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")

DW_BUILT_THRESH = 0.3        # el mismo de config.py (§9.3)
PIX_M = 20                   # malla de trabajo por defecto
MAX_PX = 3000                # Earth Engine corta la descarga en ~50 MB
RADIO_KM = [12, 25, 40]      # ventanas sucesivas si la mancha toca el borde


def malla(radio_km):
    """Tamano de pixel que mantiene la ventana por debajo del tope de GEE.

    A 20 m una ventana de 40 km son 4000x4000 pixeles en float32 = 64 MB, por
    encima del limite. El pixel se agranda solo lo justo, y como el umbral de
    C2 es 1 km2 (2 500 pixeles a 20 m, 1 100 a 30 m) la medida no sufre.
    """
    n = int(2 * radio_km * 1000 / PIX_M)
    if n <= MAX_PX:
        return PIX_M, n
    pix = int(np.ceil(2 * radio_km * 1000 / MAX_PX / 10.0) * 10)
    return pix, int(2 * radio_km * 1000 / pix)
TOL_GRADOS = 0.00015         # ~17 m, para suavizar el dentado al vectorizar


def ee_init():
    import ee
    ee.Initialize(project=os.environ.get("GEE_PROJECT",
                                         "islas-de-calor-484915"))
    return ee


def baja_dw(ee, lon, lat, radio_km, a1, a2):
    """Probabilidad 'built' mediana de Dynamic World, en una ventana."""
    # Se trabaja en una proyeccion metrica local (UTM de la zona del punto)
    # para que el pixel sea cuadrado en metros y el area no dependa de la
    # latitud, al reves que en la malla en grados de la pasada anterior.
    zona = int((lon + 180) // 6) + 1
    epsg = f"EPSG:{32700 + zona if lat < 0 else 32600 + zona}"
    pt = ee.Geometry.Point([lon, lat])
    dw = (ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
          .filterBounds(pt).filterDate(f"{a1}-01-01", f"{a2 + 1}-01-01")
          .select("built").median())
    centro = ee.Feature(pt).geometry().transform(epsg, 1).coordinates()
    cx, cy = centro.getInfo()
    pix, n = malla(radio_km)
    url = dw.getDownloadURL({
        "crs": epsg,
        "crs_transform": [pix, 0, cx - radio_km * 1000,
                          0, -pix, cy + radio_km * 1000],
        "dimensions": [n, n], "format": "GEO_TIFF"})
    for i in range(5):
        r = requests.get(url, timeout=300)
        if r.status_code == 200:
            break
        time.sleep(4 * (i + 1))
    else:
        raise RuntimeError(f"descarga fallida ({r.status_code})")
    with rasterio.MemoryFile(r.content) as mf, mf.open() as ds:
        return ds.read(1).astype("float32"), ds.transform, epsg, pix


def mancha(arr, tr, pix=PIX_M):
    """Componente conexa de 'built' que contiene al centro de la ventana."""
    binario = np.isfinite(arr) & (arr >= DW_BUILT_THRESH)
    if not binario.any():
        return None, 0.0, False
    etiq, _ = ndimage.label(binario, structure=np.ones((3, 3), int))
    fil = etiq.shape[0] // 2
    col = etiq.shape[1] // 2
    lab = etiq[fil, col]
    if lab == 0:
        d, idx = ndimage.distance_transform_edt(etiq == 0, return_indices=True)
        if d[fil, col] * pix > 1000:       # el punto del IGN cae a >1 km
            return None, 0.0, False
        lab = etiq[idx[0][fil, col], idx[1][fil, col]]
        if lab == 0:
            return None, 0.0, False
    m = etiq == lab
    km2 = float(m.sum()) * (pix ** 2) / 1e6
    borde = bool(m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any())
    return m, km2, borde


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anios", nargs=2, type=int, default=[2022, 2025],
                    help="ventana de anios de Dynamic World (mediana)")
    ap.add_argument("--min-ghsl", type=float, default=0.3,
                    help="solo se recalculan los candidatos cuya mancha GHSL "
                         "llega a este tamano; por debajo no hay duda")
    ap.add_argument("--salida", default=os.path.join(DATA, "cascada"))
    a = ap.parse_args()
    a1, a2 = a.anios

    c = pd.read_csv(os.path.join(a.salida, "cascada_criterios.csv"),
                    dtype={"codigo_ign": str})
    q = c[c["mancha_km2"] >= a.min_ghsl].copy()
    print(f"{len(q)} candidatos con mancha GHSL >= {a.min_ghsl} km2 "
          f"(de {len(c)})")
    print(f"Dynamic World {a1}-{a2}, built >= {DW_BUILT_THRESH}, "
          f"malla {PIX_M} m\n")

    pob = pd.read_csv(os.path.join(DATA, "universo_selva",
                                   "padron_ign_coordenadas.csv"),
                      dtype={"codigo_ign": str})
    cen = pd.read_csv(os.path.join(DATA, "censo2017",
                                   "censo2017_centros_poblados.csv"),
                      dtype={"codigo_ign": str})
    pob = pob.merge(cen[["codigo_ign", "pob_total"]], on="codigo_ign",
                    how="inner")

    prog_fp = os.path.join(os.environ.get("TEMP", "."), "manchas_dw.json")
    hecho = json.load(open(prog_fp, encoding="utf-8")) \
        if os.path.exists(prog_fp) else {}
    if hecho:
        print(f"reanudando: {len(hecho)} ya calculadas\n")

    ee = ee_init()
    import pyproj
    feats = []
    for n, (_, r) in enumerate(q.iterrows(), 1):
        k = str(r["codigo_ign"])
        if k in hecho:
            continue
        lon, lat = float(r["lon"]), float(r["lat"])
        res = {"centro_poblado": r["centro_poblado"], "km2": 0.0,
               "truncada": False, "pob": 0, "codigos": []}
        try:
            for radio in RADIO_KM:
                arr, tr, epsg, pix = baja_dw(ee, lon, lat, radio, a1, a2)
                m, km2, borde = mancha(arr, tr, pix)
                if m is None:
                    break
                if not borde or radio == RADIO_KM[-1]:
                    # Centros poblados dentro de la mancha, en la misma
                    # proyeccion metrica.
                    cerca = pob[(pob.lon.between(lon - .6, lon + .6))
                                & (pob.lat.between(lat - .6, lat + .6))].copy()
                    tf = pyproj.Transformer.from_crs("EPSG:4326", epsg,
                                                     always_xy=True)
                    xs, ys = tf.transform(cerca.lon.values, cerca.lat.values)
                    cc = ((xs - tr.c) / tr.a).astype(int)
                    ff = ((ys - tr.f) / tr.e).astype(int)
                    ok = ((ff >= 0) & (ff < m.shape[0])
                          & (cc >= 0) & (cc < m.shape[1]))
                    dentro = np.zeros(len(cerca), bool)
                    dentro[ok] = m[ff[ok], cc[ok]]
                    geos = [shape(g) for g, v in rasterio.features.shapes(
                        m.astype(np.uint8), mask=m, transform=tr) if v == 1]
                    g = unary_union(geos) if geos else None
                    res = {"centro_poblado": r["centro_poblado"],
                           "km2": round(km2, 3), "truncada": bool(borde),
                           "radio_km": radio, "epsg": epsg,
                           "codigos": cerca.loc[dentro, "codigo_ign"].tolist(),
                           "pob": int(cerca.loc[dentro, "pob_total"].sum())}
                    if g is not None:
                        import pyproj as _p
                        from shapely.ops import transform as _tr
                        aw = _p.Transformer.from_crs(epsg, "EPSG:4326",
                                                     always_xy=True).transform
                        feats.append({
                            "type": "Feature",
                            "properties": {"codigo_ign": k,
                                           "centro_poblado": r["centro_poblado"],
                                           "mancha_ha": round(km2 * 100, 1),
                                           "mancha_km2": round(km2, 2),
                                           "fuente": "Dynamic World"},
                            "geometry": mapping(
                                _tr(aw, g).simplify(
                                    TOL_GRADOS, preserve_topology=True))})
                    break
        except Exception as e:                               # noqa: BLE001
            res["error"] = str(e)[:140]
        hecho[k] = res
        if n % 5 == 0 or n == len(q):
            json.dump(hecho, open(prog_fp, "w", encoding="utf-8"))
        print(f"  {n:3}/{len(q)} {str(r['centro_poblado'])[:22]:22} "
              f"GHSL {r['mancha_km2']:7.2f} -> DW {res['km2']:7.2f} km2"
              + ("  TRUNCADA" if res.get("truncada") else "")
              + ("  ERROR " + res.get("error", "")[:40] if "error" in res
                 else ""))
    json.dump(hecho, open(prog_fp, "w", encoding="utf-8"))

    # ------------------------------------------------------------ salidas
    filas = [{"codigo_ign": k, "centro_poblado": v["centro_poblado"],
              "mancha_dw_km2": v["km2"], "mancha_dw_truncada":
              v.get("truncada", False),
              "aglomeracion_pob_dw": v["pob"],
              "aglomeracion_ccpp_dw": len(v.get("codigos", [])),
              "codigos_dw": ",".join(sorted(v.get("codigos", [])))}
             for k, v in hecho.items()]
    d = pd.DataFrame(filas)
    fp = os.path.join(a.salida, "manchas_dynamicworld.csv")
    d.to_csv(fp, index=False, encoding="utf-8")
    print(f"\n{len(d)} manchas -> {fp}")

    gj = {"type": "FeatureCollection", "features": feats}
    if feats:
        fo = os.path.join(a.salida, "manchas_dynamicworld.geojson")
        json.dump(gj, open(fo, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"{len(feats)} poligonos -> {fo} "
              f"({os.path.getsize(fo) / 1e6:.2f} MB)")

    # ------------------------------------------------- comparacion con GHSL
    cmp = c.merge(d[["codigo_ign", "mancha_dw_km2"]], on="codigo_ign",
                  how="inner")
    cmp = cmp[cmp.mancha_dw_km2 > 0]
    razon = (cmp.mancha_dw_km2 / cmp.mancha_km2).replace([np.inf], np.nan)
    print("\nDynamic World frente a GHSL (razon DW/GHSL):")
    print(f"  mediana {razon.median():.2f} · p10 {razon.quantile(.1):.2f} · "
          f"p90 {razon.quantile(.9):.2f} · n {len(cmp)}")
    sube = int(((cmp.mancha_km2 < 1.0) & (cmp.mancha_dw_km2 >= 1.0)).sum())
    baja = int(((cmp.mancha_km2 >= 1.0) & (cmp.mancha_dw_km2 < 1.0)).sum())
    print(f"  cambian de veredicto en C2 (umbral 1 km2): "
          f"{sube} entran, {baja} salen")
    with open(os.path.join(a.salida, "manchas_dw_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump({"generado": dt.datetime.now().isoformat(timespec="seconds"),
                   "fuente": "GOOGLE/DYNAMICWORLD/V1 (Sentinel-2, 10 m), "
                             f"mediana {a1}-{a2}, banda 'built'",
                   "umbral_built": DW_BUILT_THRESH,
                   "umbral_origen": "config.py DW_BUILT_THRESH, calibrado "
                                    "para periurbano amazonico (§9.3)",
                   "malla_m": PIX_M, "n": len(d),
                   "razon_dw_ghsl": {"mediana": round(float(razon.median()), 3),
                                     "p10": round(float(razon.quantile(.1)), 3),
                                     "p90": round(float(razon.quantile(.9)), 3)},
                   "cambian_veredicto_C2": {"entran": sube, "salen": baja}},
                  f, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
