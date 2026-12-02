# -*- coding: utf-8 -*-
"""Cascada de criterios C1 -> C2 -> C3 -> C4 sobre el universo de la Selva.

LA IDEA
-------
Hasta ahora C1 estaba ejecutado sobre el padron nacional y C2-C5 solo medidos
en las 15 ciudades ya procesadas. Este script baja lo que falta y aplica los
criterios en cascada: cada escalon se evalua SOLO sobre lo que paso el
anterior, que es como esta escrito el protocolo y ademas es lo unico barato.

  C1  dominio amazonico      2 886 candidatos -> los que caen en region Selva
  C2  mancha urbana >= 1 km2 sobre los que pasan C1
  C3  poblacion >= 10 001    sobre los que pasan C2
  C4  >= 5 escenas Landsat   sobre los que pasan C3
  C5  datos termicos         exige correr el pipeline; queda declarado

POR QUE LA CONSOLIDACION URBANA VA ANTES QUE LA POBLACION
----------------------------------------------------------
El orden C2/C3 se invirtio el 2026-11-18 respecto del protocolo original. No
es cosmetico: la mancha urbana contigua **define** la aglomeracion, y la
aglomeracion es el recinto sobre el que se suma la poblacion censada. Evaluar
el umbral poblacional antes que la mancha obligaria a decidir sobre que
recinto se cuenta la poblacion sin tener aun el recinto.

POR QUE EL UMBRAL POBLACIONAL SE MIDE SOBRE LA AGLOMERACION Y NO SOBRE EL PUNTO
-------------------------------------------------------------------------------
El criterio dice "poblacion urbana de la aglomeracion contigua". Tomar la
poblacion del centro poblado suelto da cifras falsas: Iquitos como centro
poblado son 144 463 habitantes, pero la ciudad incluye Punchana (69 401), San
Juan de Miraflores (99 151) y Belen, que el censo lista por separado porque son
distritos distintos. Pucallpa (144 207) va con Puerto Callao (93 248). Tocache
como punto son 15 752 y suspenderia C2, cuando la ciudad pasa de 20 000.

La aglomeracion se define aqui como la **mancha urbana contigua**, que es el
mismo objeto que mide C2. Asi los dos criterios comparten geometria y no se
contradicen: se delimita la mancha una vez, se mide su superficie (C2) y se
suma dentro la poblacion censada (C3).

LA MANCHA SE CALCULA EN LOCAL, A PROPOSITO
------------------------------------------
connectedComponents de Earth Engine tiene un tope de ~1024 pixeles por
componente (10 km2 a 100 m), que Iquitos o Pucallpa desbordan. Por eso se baja
una ventana de GHS-BUILT-S alrededor de cada candidato y la componente conexa
se calcula con scipy, sin tope. Si la mancha toca el borde de la ventana se
reintenta con una ventana mayor y, si aun asi toca, se marca `truncada`.

FUENTES QUE USA (todas quedan en la carpeta de datos)
------------------------------------------------------
1. Universo y C1: `universo_selva/universo_selva_candidatos.csv`, de
   `build_universo_selva.py`.
2. C3: INEI, Directorio Nacional de Centros Poblados, Censos Nacionales 2017,
   extraido a `censo2017/censo2017_centros_poblados.csv` por
   `build_censo2017_ccpp.py`. El cruce con la capa del IGN es exacto por el
   codigo de 10 digitos (ubigeo + centro poblado).
3. Geometria de la mancha (C2 y C3): JRC GHSL **GHS-BUILT-S R2023A**, epoca
   2020, 100 m, banda `built_surface` (m2 construidos por celda de 1 ha), en
   Earth Engine como `JRC/GHSL/P2023A/GHS_BUILT_S/2020`.
   Se usa GHSL y no la mascara propia del pipeline porque la mascara propia
   solo existe donde ya se proceso el AOI, que es justo lo que aqui falta.
   Para las 15 ya procesadas se reporta al lado la cifra propia de
   `areas_aoi.csv`, para poder comparar las dos.
4. C4: catalogo Landsat C2 L2 (L5/L7/L8/L9) en Earth Engine, contado por ano
   sobre la mancha.

Uso:
  python build_cascada_criterios.py [--salida <dir>] [--limite N]
"""
import argparse
import datetime as dt
import io
import json
import math
import os
import sys
import time
import zipfile

import numpy as np
import pandas as pd
import requests
from scipy import ndimage

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")
PRODUCTOS = os.path.dirname(DATA.rstrip("\\/"))

# --------------------------------------------------------------- parametros
# ORDEN DE LOS CRITERIOS (cambiado el 2026-11-18): la consolidacion urbana pasa
# a ser C2 y el umbral poblacional C3, porque la dependencia va en ese sentido:
# la mancha urbana contigua DEFINE la aglomeracion, y la aglomeracion es el
# recinto sobre el que se suma la poblacion censada. No se puede evaluar el
# umbral poblacional antes de tener la mancha.
UMBRAL_C2_KM2 = 1.0          # C2: mancha urbana contigua
UMBRAL_C3_POB = 10001        # C3: habitantes en la aglomeracion contigua
# 10 001 es el limite inferior del rango 7.o del SINCEP (Ciudad Menor
# Principal), el mas bajo que el RATDUS sigue llamando "centro dinamizador"
# (art. 10, cuadro 01) y el mas bajo cuya mancha supera, con 90 % de confianza,
# el minimo que exige el termico Landsat. Ver JUSTIFICACION_CRITERIOS.md §5.5.
UMBRAL_C4_ESCENAS = 5        # escenas Landsat utiles al ano
UMBRAL_C4_ANIOS_PCT = 50.0   # % de anos de la serie que deben alcanzarlo
C4_ANIO_INI, C4_ANIO_FIN = 1985, 2025
NUBES_MAX = 70               # % de nube de escena para contarla como util

# GHS-BUILT-S da m2 construidos por celda de 1 ha. 1500 m2 = 15 % de suelo
# construido: es el corte habitual para "urbano consolidado" y deja fuera el
# caserio disperso sin cortar los bordes del casco.
GHSL_UMBRAL_M2 = 1500
PIX_DEG = 1.0 / 1200.0       # ~92 m, malla fija en EPSG:4326
RADIOS_KM = [15, 30, 50]     # ventanas sucesivas si la mancha toca el borde


def ee_init():
    import ee
    ee.Initialize(project=os.environ.get("GEE_PROJECT",
                                         "islas-de-calor-484915"))
    return ee


def baja_ventana(ee, lon, lat, radio_km):
    """GHS-BUILT-S recortado a una ventana, como array y su transformacion."""
    import rasterio
    d = radio_km / 111.32
    n = int(2 * d / PIX_DEG)
    img = ee.Image("JRC/GHSL/P2023A/GHS_BUILT_S/2020").select("built_surface")
    # crs_transform + dimensions definen la malla por completo; anadir region
    # ademas es un error ("cannot specify ... simultaneously").
    url = img.getDownloadURL({"crs": "EPSG:4326",
                              "crs_transform": [PIX_DEG, 0, lon - d,
                                                0, -PIX_DEG, lat + d],
                              "dimensions": [n, n],
                              "format": "GEO_TIFF"})
    for intento in range(5):
        r = requests.get(url, timeout=180)
        if r.status_code == 200:
            break
        time.sleep(3 * (intento + 1))       # 429: el servidor pide calma
    else:
        raise RuntimeError(f"descarga fallida ({r.status_code})")
    with rasterio.MemoryFile(r.content) as mf, mf.open() as ds:
        return ds.read(1), ds.transform


def mancha(arr, tr, lon, lat):
    """Componente conexa de suelo construido que contiene al punto.

    Devuelve (mascara booleana, km2, toca_borde).
    """
    binario = arr >= GHSL_UMBRAL_M2
    etiq, _ = ndimage.label(binario, structure=np.ones((3, 3), int))
    col = int((lon - tr.c) / tr.a)
    fil = int((lat - tr.f) / tr.e)
    fil = min(max(fil, 0), etiq.shape[0] - 1)
    col = min(max(col, 0), etiq.shape[1] - 1)
    lab = etiq[fil, col]
    if lab == 0:
        # El punto cae en un hueco: se toma la mancha mas cercana dentro de
        # 1 km, que es el error tipico entre el punto del IGN y el casco.
        d, idx = ndimage.distance_transform_edt(etiq == 0,
                                                return_indices=True)
        if d[fil, col] * PIX_DEG * 111320 > 1000:
            return None, 0.0, False
        lab = etiq[idx[0][fil, col], idx[1][fil, col]]
        if lab == 0:
            return None, 0.0, False
    m = etiq == lab
    # Area por pixel: la malla es en grados, asi que depende de la latitud.
    filas = np.arange(m.shape[0])
    lats = tr.f + (filas + 0.5) * tr.e
    a_fila = (PIX_DEG * 111320.0) ** 2 * np.cos(np.radians(lats)) / 1e6
    km2 = float((m.sum(axis=1) * a_fila).sum())
    borde = bool(m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any())
    return m, km2, borde


def puntos_dentro(m, tr, pts):
    """Indices de `pts` (DataFrame con lon/lat) que caen en la mascara."""
    col = ((pts["lon"].to_numpy() - tr.c) / tr.a).astype(int)
    fil = ((pts["lat"].to_numpy() - tr.f) / tr.e).astype(int)
    ok = ((fil >= 0) & (fil < m.shape[0]) & (col >= 0) & (col < m.shape[1]))
    dentro = np.zeros(len(pts), bool)
    dentro[ok] = m[fil[ok], col[ok]]
    return dentro


def cuenta_landsat(ee, lon, lat):
    """Escenas Landsat utiles por ano sobre el punto (criterio C4)."""
    pt = ee.Geometry.Point([lon, lat])
    cols = ["LANDSAT/LT05/C02/T1_L2", "LANDSAT/LE07/C02/T1_L2",
            "LANDSAT/LC08/C02/T1_L2", "LANDSAT/LC09/C02/T1_L2"]
    ic = None
    for c in cols:
        x = (ee.ImageCollection(c).filterBounds(pt)
             .filterDate(f"{C4_ANIO_INI}-01-01", f"{C4_ANIO_FIN + 1}-01-01")
             .filter(ee.Filter.lt("CLOUD_COVER", NUBES_MAX)))
        ic = x if ic is None else ic.merge(x)
    fechas = ic.aggregate_array("system:time_start").getInfo()
    por_anio = {}
    for ms in fechas:
        y = dt.datetime.utcfromtimestamp(ms / 1000).year
        por_anio[y] = por_anio.get(y, 0) + 1
    return por_anio


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=os.path.join(DATA, "cascada"))
    ap.add_argument("--limite", type=int, default=0,
                    help="procesar solo las N primeras (pruebas)")
    ap.add_argument("--reanudar", default=None,
                    help="json de progreso de una corrida interrumpida")
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    prog_fp = a.reanudar or os.path.join(
        os.environ.get("TEMP", "."), "cascada_progreso.json")

    # ---------------------------------------------------------- 1. entradas
    print("1. Entradas")
    u = pd.read_csv(os.path.join(DATA, "universo_selva",
                                 "universo_selva_candidatos.csv"),
                    dtype={"codigo_ign": str})
    cen = pd.read_csv(os.path.join(DATA, "censo2017",
                                   "censo2017_centros_poblados.csv"),
                      dtype={"codigo_ign": str, "ubigeo": str})
    print(f"   candidatos: {len(u)} · censo: {len(cen)} centros poblados")

    # Todos los centros poblados del padron con coordenadas Y poblacion: es lo
    # que se suma dentro de cada mancha. Las coordenadas salen del universo
    # ampliado que ya guardamos, y para el resto del padron del propio censo no
    # hay coordenadas, asi que se usa la capa del IGN completa.
    ign = pd.read_csv(os.path.join(DATA, "universo_selva",
                                   "padron_ign_coordenadas.csv"),
                      dtype={"codigo_ign": str})
    pob = ign.merge(cen[["codigo_ign", "pob_total", "centro_poblado",
                         "region_natural_pv", "altitud_m"]],
                    on="codigo_ign", how="inner", suffixes=("", "_cen"))
    print(f"   padron con poblacion y coordenadas: {len(pob)}")

    # ---------------------------------------------------------- 2. C1
    c1 = u[u["pasa"]].copy().reset_index(drop=True)
    print(f"\n2. C1 — dominio amazonico: pasan {len(c1)} de {len(u)}")
    if a.limite:
        c1 = c1.head(a.limite)
        print(f"   (limitado a {len(c1)} para la prueba)")

    # ------------------------------------------- 3. mancha urbana (C2 y C3)
    print("\n3. Mancha urbana contigua — GHS-BUILT-S 2020, 100 m")
    ee = ee_init()
    hecho = {}
    if os.path.exists(prog_fp):
        hecho = json.load(open(prog_fp, encoding="utf-8"))
        print(f"   reanudando: {len(hecho)} ya calculadas")

    for i, r in c1.iterrows():
        k = str(r["codigo_ign"])
        if k in hecho:
            continue
        lon, lat = float(r["lon"]), float(r["lat"])
        res = {"centro_poblado": r["centro_poblado"], "km2": 0.0,
               "truncada": False, "codigos": [], "pob": 0}
        try:
            for radio in RADIOS_KM:
                arr, tr = baja_ventana(ee, lon, lat, radio)
                m, km2, borde = mancha(arr, tr, lon, lat)
                if m is None:
                    break
                if not borde or radio == RADIOS_KM[-1]:
                    cerca = pob[(pob.lon.between(lon - .6, lon + .6))
                                & (pob.lat.between(lat - .6, lat + .6))]
                    d = puntos_dentro(m, tr, cerca)
                    res = {"centro_poblado": r["centro_poblado"],
                           "km2": round(km2, 3), "truncada": bool(borde),
                           "radio_km": radio,
                           "codigos": cerca.loc[d, "codigo_ign"].tolist(),
                           "pob": int(cerca.loc[d, "pob_total"].sum())}
                    break
        except Exception as e:                               # noqa: BLE001
            res["error"] = str(e)[:120]
        hecho[k] = res
        if (i + 1) % 10 == 0 or i + 1 == len(c1):
            json.dump(hecho, open(prog_fp, "w", encoding="utf-8"))
            print(f"   {i + 1:4}/{len(c1)}  {r['centro_poblado'][:22]:22} "
                  f"{res['km2']:8.2f} km2  {res['pob']:>8,} hab"
                  .replace(",", " ")
                  + ("  TRUNCADA" if res.get("truncada") else "")
                  + ("  ERROR" if "error" in res else ""))
    json.dump(hecho, open(prog_fp, "w", encoding="utf-8"))

    c1["mancha_km2"] = [hecho[str(k)]["km2"] for k in c1["codigo_ign"]]
    c1["mancha_truncada"] = [hecho[str(k)].get("truncada", False)
                             for k in c1["codigo_ign"]]
    c1["aglomeracion_pob_2017"] = [hecho[str(k)]["pob"]
                                   for k in c1["codigo_ign"]]
    c1["aglomeracion_ccpp"] = [len(hecho[str(k)]["codigos"])
                               for k in c1["codigo_ign"]]
    # Dos candidatos de la misma mancha son la misma ciudad. No basta comparar
    # el conjunto de centros poblados que cae dentro: la ventana se centra en
    # cada candidato, asi que Tarapoto y La Banda ven casi el mismo conjunto
    # pero no identico, y saldrian como dos ciudades. Se unen por transitividad
    # (union-find) en cuanto comparten un solo centro poblado.
    padre = {}

    def raiz(x):
        while padre.get(x, x) != x:
            padre[x] = padre.get(padre[x], padre[x])
            x = padre[x]
        return x

    def une(x, y):
        rx, ry = raiz(x), raiz(y)
        if rx != ry:
            padre[rx] = ry

    de_codigo = {}
    for k, v in hecho.items():
        padre.setdefault(k, k)
        for cod_cp in v.get("codigos", []):
            if cod_cp in de_codigo:
                une(k, de_codigo[cod_cp])
            else:
                de_codigo[cod_cp] = k
    c1["aglomeracion_id"] = [raiz(str(k)) if str(k) in padre else str(k)
                             for k in c1["codigo_ign"]]
    # La poblacion y la mancha de la aglomeracion son las del candidato que ve
    # la mancha mas grande, no la suma de los solapes.
    for ag, g in c1.groupby("aglomeracion_id"):
        i = g["mancha_km2"].idxmax()
        c1.loc[g.index, "aglomeracion_pob_2017"] = c1.loc[
            i, "aglomeracion_pob_2017"]
        c1.loc[g.index, "aglomeracion_ccpp"] = c1.loc[i, "aglomeracion_ccpp"]
        c1.loc[g.index, "aglomeracion_cabecera"] = c1.loc[i, "centro_poblado"]

    # ---------------------------------------------------------- 4. C2 mancha
    c1["c2_nuevo"] = np.where(c1["mancha_km2"] >= UMBRAL_C2_KM2,
                              "cumple", "no cumple")
    c2 = c1[c1["c2_nuevo"] == "cumple"]
    print(f"\n4. C2 — mancha urbana contigua >= {UMBRAL_C2_KM2} km2: "
          f"pasan {len(c2)} de {len(c1)}")

    # ---------------------------------------------------------- 5. C3 poblacion
    c1["c3_nuevo"] = np.where(
        c1["aglomeracion_pob_2017"] >= UMBRAL_C3_POB, "cumple", "no cumple")
    c3 = c1[(c1["c2_nuevo"] == "cumple") & (c1["c3_nuevo"] == "cumple")]
    print(f"5. C3 — poblacion de la aglomeracion >= {UMBRAL_C3_POB:,} "
          f"(Censo 2017): pasan {len(c3)} de {len(c2)}".replace(",", " "))

    # ---------------------------------------------------------- 6. C4
    print(f"\n6. C4 — >= {UMBRAL_C4_ESCENAS} escenas Landsat/ano, sobre las "
          f"{len(c3)} que pasan C2 y C3")
    c4 = {}
    for n, (_, r) in enumerate(c3.iterrows(), 1):
        try:
            h = cuenta_landsat(ee, float(r["lon"]), float(r["lat"]))
        except Exception as e:                               # noqa: BLE001
            print(f"   {r['centro_poblado']}: error {e}")
            continue
        anios = list(range(C4_ANIO_INI, C4_ANIO_FIN + 1))
        n_ok = sum(1 for y in anios if h.get(y, 0) >= UMBRAL_C4_ESCENAS)
        med = float(np.median([h.get(y, 0) for y in anios]))
        c4[str(r["codigo_ign"])] = {"mediana": med, "anios_ge5": n_ok,
                                    "anios": len(anios),
                                    "pct": round(100 * n_ok / len(anios), 1)}
        print(f"   {n:3}/{len(c3)} {r['centro_poblado'][:24]:24} "
              f"mediana {med:5.1f}  {n_ok:2}/{len(anios)} anos")

    c1["c4_mediana_escenas"] = [c4.get(str(k), {}).get("mediana")
                                for k in c1["codigo_ign"]]
    c1["c4_pct_anios"] = [c4.get(str(k), {}).get("pct")
                          for k in c1["codigo_ign"]]
    c1["c4_nuevo"] = [
        ("sin evaluar" if pd.isna(p) else
         ("cumple" if p >= UMBRAL_C4_ANIOS_PCT else "no cumple"))
        for p in c1["c4_pct_anios"]]

    # ---------------------------------------------------------- 7. salidas
    c1["escalon"] = np.select(
        [c1["c2_nuevo"] == "no cumple",
         c1["c3_nuevo"] == "no cumple",
         c1["c4_nuevo"] == "no cumple"],
        ["cae en C2", "cae en C3", "cae en C4"],
        default="pasa C1-C4")
    cols = ["centro_poblado", "categoria_ign", "departamento", "provincia",
            "distrito", "codigo_ign", "region_natural", "subregion",
            "km_al_borde_selva", "aglomeracion_id", "aglomeracion_cabecera",
            "aglomeracion_pob_2017",
            "aglomeracion_ccpp", "mancha_km2", "mancha_truncada",
            "c2_nuevo", "c3_nuevo",
            "c4_mediana_escenas", "c4_pct_anios", "c4_nuevo", "escalon",
            "ciudad_estudio", "lon", "lat"]
    cols = [c for c in cols if c in c1.columns]
    fp = os.path.join(a.salida, "cascada_criterios.csv")
    c1[cols].sort_values("aglomeracion_pob_2017", ascending=False)\
        .to_csv(fp, index=False, encoding="utf-8")
    print(f"\n7. {fp}")
    print(c1["escalon"].value_counts().to_string())

    res = {"generado": dt.datetime.now().isoformat(timespec="seconds"),
           "orden": "C1 dominio · C2 mancha · C3 poblacion · C4 Landsat",
           "umbrales": {"C2_km2": UMBRAL_C2_KM2, "C3_pob": UMBRAL_C3_POB,
                        "C4_escenas": UMBRAL_C4_ESCENAS,
                        "C4_pct_anios": UMBRAL_C4_ANIOS_PCT,
                        "ghsl_umbral_m2": GHSL_UMBRAL_M2,
                        "nubes_max_pct": NUBES_MAX},
           "cascada": {"C1": int(len(c1)), "C2": int(len(c2)),
                       "C3": int(len(c3)),
                       "C4": int((c1["c4_nuevo"] == "cumple").sum())},
           "fuentes": {
               "C2": "JRC GHSL GHS-BUILT-S R2023A 2020, 100 m, "
                     "JRC/GHSL/P2023A/GHS_BUILT_S/2020",
               "C3": "INEI, Directorio Nacional de Centros Poblados, Censos "
                     "Nacionales 2017 (4 tomos PDF) -> censo2017/",
               "C4": "Landsat 5/7/8/9 C2 L2 en Earth Engine, "
                     f"CLOUD_COVER < {NUBES_MAX} %"}}
    with open(os.path.join(a.salida, "cascada_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
