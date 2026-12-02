# -*- coding: utf-8 -*-
"""Que tres ciudades anadir a las doce ya procesadas, y por que.

EL CRITERIO NO ES "LAS MAS GRANDES"
-----------------------------------
El trabajo que viene se titula "Islas de calor urbanas y El Nino en la
Amazonia peruana: cuarenta anos de evidencia satelital en quince ciudades", y
eso impone dos requisitos que el tamano de la ciudad no garantiza.

1. CUARENTA ANOS DE VERDAD. No basta la mediana de escenas al ano: hace falta
   registro en la decada 1985-1994, que es la floja (solo Landsat 5) y la que
   contiene El Nino de 1987 y el de 1991-92. Una ciudad con 40 escenas al ano
   desde 2000 no sirve para un titulo que dice cuarenta anos.

2. POTENCIA PARA EL CONTRASTE QUE SI EXISTE. El analisis por ciudad no
   encuentra modulacion ENSO en ninguna de las quince (0 de 15 solidas). Pero
   agrupando por subregion aparece:

       Selva Baja  n=4   contraste SUHI El Nino - La Nina  -0.361 C
       Selva Alta  n=8   contraste                         +0.037 C
       Mann-Whitney p = 0.016 · t de Welch p = 0.047 · Cohen d = -1.93

   El Nino **baja** el SUHI en la llanura y no lo mueve en el piedemonte. El
   brazo debil del diseno es la llanura, con solo cuatro ciudades. Pasar de 4
   a 7 sube la potencia de 0.78 a 0.95 con el tamano de efecto medido.

   Por eso las tres nuevas deben ser **Selva Baja**, no las mas pobladas.

3. INDEPENDENCIA ESPACIAL. El proyecto ya sabe que sus ciudades se amontonan
   en cuencas compartidas (cuatro en el Mayo-Huallaga), lo que infla los
   grados de libertad. Se penaliza elegir una ciudad pegada a otra ya
   procesada.

LA SUBREGION SE TOMA DE LA COTA CENSAL
--------------------------------------
Omagua / Rupa Rupa del Directorio de Centros Poblados 2017, y la cota de 400 m
sobre la altitud que el propio censo da a cada centro poblado. No de la
ecorregion del MINAM, por lo ya sabido del Alto Mayo.

Uso:
  python prioriza_ciudades_nuevas.py [--n 3]
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")
PRODUCTOS = os.path.dirname(DATA.rstrip("\\/"))

YA = {"Iquitos", "Pucallpa", "Yurimaguas", "Puerto Maldonado", "Tarapoto",
      "Moyobamba", "Tingo Maria", "Nueva Cajamarca", "La Merced", "Satipo",
      "Rioja", "Tocache"}
DECADAS = [(1985, 1994), (1995, 2004), (2005, 2014), (2015, 2025)]
MIN_ESCENAS = 5


def ee_init():
    import ee
    ee.Initialize(project=os.environ.get("GEE_PROJECT",
                                         "islas-de-calor-484915"))
    return ee


def landsat_por_anio(ee, lon, lat):
    pt = ee.Geometry.Point([lon, lat])
    ic = None
    for c in ("LANDSAT/LT05/C02/T1_L2", "LANDSAT/LE07/C02/T1_L2",
              "LANDSAT/LC08/C02/T1_L2", "LANDSAT/LC09/C02/T1_L2"):
        x = (ee.ImageCollection(c).filterBounds(pt)
             .filterDate("1985-01-01", "2026-01-01")
             .filter(ee.Filter.lt("CLOUD_COVER", 70)))
        ic = x if ic is None else ic.merge(x)
    ms = ic.aggregate_array("system:time_start").getInfo()
    por = {}
    for t in ms:
        y = dt.datetime.utcfromtimestamp(t / 1000).year
        por[y] = por.get(y, 0) + 1
    return por


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--salida", default=os.path.join(DATA, "priorizacion"))
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)

    c = pd.read_csv(os.path.join(DATA, "cascada", "cascada_criterios.csv"),
                    dtype={"codigo_ign": str})
    cen = pd.read_csv(os.path.join(DATA, "censo2017",
                                   "censo2017_centros_poblados.csv"),
                      dtype={"codigo_ign": str})
    c = c.merge(cen[["codigo_ign", "altitud_m", "region_natural_pv"]],
                on="codigo_ign", how="left")

    ok = c[c["escalon"] == "pasa C1-C4"].copy()
    # Una fila por aglomeracion: la de mancha mayor manda.
    ok = (ok.sort_values("mancha_km2", ascending=False)
          .drop_duplicates("aglomeracion_id"))
    ok["ya_procesada"] = ok["ciudad_estudio"].isin(YA)
    # Subregion por la cota censal, igual que las quince.
    ok["subregion_cota"] = np.where(ok["altitud_m"] < 400, "Selva Baja",
                                    "Selva Alta")
    print(f"{len(ok)} aglomeraciones pasan C1-C4 · "
          f"{int(ok.ya_procesada.sum())} ya procesadas\n")
    print("Reparto por subregion (cota censal de 400 m):")
    print(pd.crosstab(ok["subregion_cota"], ok["ya_procesada"]).to_string())

    nuevas = ok[~ok["ya_procesada"]].copy()
    baja = nuevas[nuevas["subregion_cota"] == "Selva Baja"].copy()
    print(f"\n{len(baja)} candidatas de Selva Baja sin procesar\n")

    # -------------------------------------------------- registro por decadas
    ee = ee_init()
    filas = []
    ya_xy = ok[ok.ya_procesada][["lon", "lat"]].to_numpy()
    for n, (_, r) in enumerate(baja.iterrows(), 1):
        try:
            por = landsat_por_anio(ee, float(r["lon"]), float(r["lat"]))
        except Exception as e:                               # noqa: BLE001
            print(f"  {r['centro_poblado']}: error {str(e)[:60]}")
            continue
        d = {}
        for a1, a2 in DECADAS:
            anios = range(a1, a2 + 1)
            d[f"{a1}s"] = sum(1 for y in anios
                              if por.get(y, 0) >= MIN_ESCENAS)
        total_ok = sum(d.values())
        # Distancia a la ciudad procesada mas proxima, en km aproximados
        dd = np.hypot((ya_xy[:, 0] - r["lon"]) * 111.32 * np.cos(
            np.radians(r["lat"])), (ya_xy[:, 1] - r["lat"]) * 110.57)
        filas.append({
            "ciudad": str(r["centro_poblado"]).title(),
            "departamento": str(r["departamento"]).title(),
            "pob_2017": int(r["aglomeracion_pob_2017"]),
            "mancha_ha": round(r["mancha_km2"] * 100),
            "altitud_censo_m": r["altitud_m"],
            "region_pv": r["region_natural_pv"],
            **d, "anios_con_5": total_ok,
            "km_a_la_mas_cercana": round(float(dd.min()), 1),
            "lon": r["lon"], "lat": r["lat"]})
        print(f"  {n:2}/{len(baja)} {str(r['centro_poblado'])[:22]:22} "
              f"{d['1985s']:2}/10 {d['1995s']:2}/10 {d['2005s']:2}/10 "
              f"{d['2015s']:2}/11  total {total_ok:2}/41  "
              f"a {dd.min():5.0f} km")
    t = pd.DataFrame(filas)
    if t.empty:
        raise SystemExit("sin candidatas")

    # -------------------------------------------------- puntuacion
    def n01(s, inv=False):
        v = (s - s.min()) / max(s.max() - s.min(), 1e-9)
        return 1 - v if inv else v

    # Requisito duro del titulo: registro en la primera decada.
    t["apta_40_anios"] = t["1985s"] >= 4
    t["s_serie"] = n01(t["anios_con_5"])
    t["s_primera_decada"] = n01(t["1985s"])
    t["s_tamano"] = n01(np.log10(t["pob_2017"]))
    t["s_independencia"] = n01(t["km_a_la_mas_cercana"])
    t["puntuacion"] = (0.35 * t["s_primera_decada"] + 0.25 * t["s_serie"]
                       + 0.20 * t["s_tamano"] + 0.20 * t["s_independencia"])
    t = t.sort_values(["apta_40_anios", "puntuacion"],
                      ascending=[False, False]).reset_index(drop=True)

    cols = ["ciudad", "departamento", "pob_2017", "mancha_ha",
            "altitud_censo_m", "1985s", "1995s", "2005s", "2015s",
            "anios_con_5", "km_a_la_mas_cercana", "apta_40_anios",
            "puntuacion"]
    print("\n" + "=" * 78)
    print("CANDIDATAS DE SELVA BAJA, ORDENADAS")
    print("=" * 78)
    print(t[cols].to_string(index=False, float_format=lambda v: f"{v:.3f}"))

    elegidas = t[t.apta_40_anios].head(a.n)
    print(f"\nLAS {a.n} PROPUESTAS: "
          + ", ".join(elegidas.ciudad.tolist()))

    fp = os.path.join(a.salida, "priorizacion_ciudades_nuevas.csv")
    t.to_csv(fp, index=False, encoding="utf-8")
    with open(os.path.join(a.salida, "priorizacion_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump({
            "generado": dt.datetime.now().isoformat(timespec="seconds"),
            "objetivo": "completar 15 ciudades amazonicas procesadas",
            "criterio_rector": "reforzar el brazo de Selva Baja, que es donde "
                               "el contraste ENSO del SUHI existe y donde el "
                               "diseno tiene solo 4 ciudades",
            "evidencia": {"contraste_selva_baja_C": -0.361,
                          "contraste_selva_alta_C": 0.037,
                          "mannwhitney_p": 0.0162, "welch_p": 0.0469,
                          "cohen_d": -1.93,
                          "potencia_n4": 0.78, "potencia_n7": 0.95},
            "pesos": {"primera_decada_1985_1994": 0.35, "serie_completa": 0.25,
                      "tamano_poblacional": 0.20,
                      "independencia_espacial": 0.20},
            "requisito_duro": "al menos 4 anos con >=5 escenas Landsat en "
                              "1985-1994, sin lo cual el titulo de cuarenta "
                              "anos no se sostiene",
            "elegidas": elegidas.ciudad.tolist()}, f,
            ensure_ascii=False, indent=2)
    print(f"\n-> {fp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
