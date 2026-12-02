# -*- coding: utf-8 -*-
"""El Atlantico como variable CONTINUA, no como etiqueta de ano.

POR QUE HACE FALTA
------------------
`build_enso_atlantico.py` ya mete el Atlantico en el analisis, pero lo usa
para CLASIFICAR anos: TNA por encima del percentil 75 -> "ano de Atlantico
calido". Clasificar tira informacion: un ano con TNA en el percentil 74 y otro
en el 76 caen en grupos distintos aunque el oceano estuviera casi igual, y dos
anos del mismo grupo pueden diferir en 0.6 C de TNA. Para un modelo conjunto
hacen falta las series continuas.

Y hace falta mas que el TNA. El mecanismo que la literatura atribuye al
Atlantico sobre la sequia amazonica no es "el norte esta caliente" sino "el
norte esta caliente RESPECTO DEL SUR": es el GRADIENTE MERIDIONAL el que
desplaza la Zona de Convergencia Intertropical y le quita lluvia a la cuenca
(Marengo et al. 2008; Zeng et al. 2008; Marengo y Espinoza 2016). Un TNA alto
con un TSA igual de alto no mueve la ZCIT. Por eso aqui se construyen tres
variables atlanticas y no una:

  tna      Tropical Northern Atlantic. Lo que ya habia.
  tsa      Tropical Southern Atlantic. El otro lado del gradiente.
  grad_atl TNA - TSA. El gradiente meridional, que es el predictor fisico.
  amo      Atlantic Multidecadal Oscillation, como contexto de baja frecuencia.

DE DONDE SALE CADA SERIE (y con que caja y periodo)
---------------------------------------------------
Dos caminos independientes, a proposito, porque uno sirve de control del otro.

A) NOAA PSL Climate Indices, ficheros mensuales en texto plano
   (https://psl.noaa.gov/data/correlation/). Son los indices publicados, los
   que cita la literatura, y por tanto los que se usan como SERIE OFICIAL:
     oni.data      Oceanic Nino Index, region Nino 3.4 (5N-5S, 170W-120W),
                   base ERSST. 1950-presente.
     tna.data      SST media sobre 5.5N-23.5N, 57.5W-15W (la caja viene
                   declarada en el pie del propio fichero). Enfield et al.
                   1999, J. Geophys. Res. 104:7841. 1948-presente.
     tsa.data      SST media sobre 0-20S, 30W-10E. Enfield et al. 1999.
                   1948-presente.
     amon.us.data  AMO sin suavizar, Atlantico Norte 0-70N, Enfield et al.
                   2001. ATENCION: este fichero SE DETIENE en 2023, asi que no
                   cubre la ventana del estudio hasta 2025. Se declara el ano
                   final medido, no se extrapola.

B) NOAA OISST v2.1 en Google Earth Engine (NOAA/CDR/OISST/V2_1, diaria,
   1981-09 a hoy), promediada sobre LAS MISMAS CAJAS. Sirve para dos cosas:
     - control: si la serie de GEE y la de NOAA PSL no coinciden, una de las
       dos esta mal leida, y eso se puede ver en el r de Pearson que se
       imprime abajo;
     - para tener una AMO que si llegue a 2025, con la definicion de
       Trenberth y Shea (2006, Geophys. Res. Lett. 33:L12704): SST del
       Atlantico Norte (0-60N, 80W-0) MENOS la SST global (60S-60N). Restar lo
       global es lo que separa la variabilidad del Atlantico del calentamiento
       planetario, y no es un detalle: sin restarla, la "AMO" es sobre todo
       una tendencia y correlaciona con cualquier serie que tambien suba.

AGREGACION ANUAL
----------------
El SUHI de este estudio es un compuesto anual dominado por escenas de estacion
seca (jun-sep en la llanura, may-oct en el sur), asi que los indices se
agregan a la ventana que fisicamente puede afectar a esa estacion seca:

  oni_def   dic(y-1)-ene(y)-feb(y). El pico de El Nino PRECEDE a la estacion
            seca amazonica; es la convencion que ya usa el proyecto.
  *_mjja    marzo a agosto del ano y. Es cuando el Atlantico gobierna el
            comienzo de la estacion seca. Mismo criterio que
            build_enso_atlantico.py, para que las dos salidas sean comparables.
  amo_anual media de los doce meses: la AMO es de baja frecuencia y recortarla
            a seis meses no anade nada.

TENDENCIAS
----------
Con `mann_kendall_modificado.mann_kendall_mod`, no con el clasico: estas series
tienen autocorrelacion fuerte (la AMO por definicion) y el clasico declararia
tendencias de mas. La pendiente de Sen no cambia; cambian el p y el IC.

Salidas (en config.OUTPUT_DIR):
  indices_oceanicos.csv          una fila por ano, todas las variables
  indices_oceanicos_mensual.csv  la serie mensual de cada indice (trazabilidad)
  indices_oceanicos.json         tendencias, correlaciones PSL vs OISST, cajas
  indices_oceanicos_FUENTES.json procedencia

Uso:
  python build_indices_oceanicos.py [--sin-gee] [--refrescar] [--salida <dir>]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

import numpy as np
import pandas as pd
from scipy import stats

import config
from mann_kendall_modificado import mann_kendall_mod
from procedencia import sello

D = config.OUTPUT_DIR
CLIMA = os.path.join(D, "data", "fuentes", "clima")
BASE_PSL = "https://psl.noaa.gov/data/correlation/"

# Ventana del estudio. 2026 entra porque hay escenas, aunque el ano sea parcial;
# los analisis posteriores filtran por el flag de calidad, no por el ano.
ANIO_INI, ANIO_FIN = 1985, 2026

# Ficheros de NOAA PSL que se usan, y a que indice corresponden.
PSL = {"oni": "oni.data", "tna": "tna.data", "tsa": "tsa.data",
       "amo": "amon.us.data"}

# Cajas de las SST, en [oeste, sur, este, norte] (grados, lon negativa al W).
# Las tres primeras son las cajas publicadas de cada indice; hay que usar
# EXACTAMENTE esas para que la version de OISST sea comparable con la de PSL.
CAJAS = {
    "tna": ([-57.5, 5.5, -15.0, 23.5],
            "Tropical Northern Atlantic, Enfield et al. 1999; la caja viene "
            "declarada en el pie de tna.data"),
    "tsa": ([-30.0, -20.0, 10.0, 0.0],
            "Tropical Southern Atlantic, Enfield et al. 1999"),
    "nino34": ([-170.0, -5.0, -120.0, 5.0],
               "region Nino 3.4, la del ONI"),
    "atl_norte": ([-80.0, 0.0, 0.0, 60.0],
                  "Atlantico Norte para la AMO de Trenberth y Shea 2006"),
    "global": ([-180.0, -60.0, 180.0, 60.0],
               "franja global 60S-60N que se RESTA al Atlantico Norte para "
               "separar la AMO del calentamiento planetario"),
}

MESES_ATL = (3, 4, 5, 6, 7, 8)      # marzo-agosto: el Atlantico y la seca
OISST_ESCALA_M = 27830              # ~0.25 grados, la nativa de OISST
CACHE = os.path.join(os.path.expanduser("~"), "suhi_oceanos_cache")


# ---------------------------------------------------------------------------
# A) NOAA PSL
# ---------------------------------------------------------------------------
def baja_psl(nombre, destino, refrescar=False):
    """Descarga un fichero de indices de NOAA PSL si no esta ya en disco."""
    fp = os.path.join(destino, nombre)
    if os.path.isfile(fp) and not refrescar:
        return fp, "ya en disco"
    os.makedirs(destino, exist_ok=True)
    try:
        with urllib.request.urlopen(BASE_PSL + nombre, timeout=60) as r:
            txt = r.read().decode("utf-8", "ignore")
    except (urllib.error.URLError, OSError) as e:
        if os.path.isfile(fp):
            return fp, f"descarga fallida ({str(e)[:50]}), se usa la copia local"
        return None, f"descarga fallida y no hay copia local: {str(e)[:70]}"
    with open(fp, "w", encoding="utf-8") as f:
        f.write(txt)
    return fp, "descargado"


def lee_psl(fp):
    """Fichero mensual de NOAA PSL -> dict (anio, mes) -> valor.

    El formato es: dos numeros de cabecera con el rango de anos, luego una
    linea por ano con doce valores, y al final un pie con el valor de relleno y
    la descripcion de la caja. Se aceptan solo lineas de 13 campos cuyo primer
    campo sea un ano de cuatro digitos, que es lo que distingue los datos del
    pie sin tener que contar lineas.
    """
    serie, pie = {}, []
    with open(fp, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            p = ln.split()
            if len(p) == 13 and p[0].isdigit() and len(p[0]) == 4:
                y = int(p[0])
                for m in range(1, 13):
                    v = float(p[m])
                    # El relleno es -99.99 (o -99.9); cualquier cosa <= -99 lo es.
                    serie[(y, m)] = np.nan if v <= -99 else v
            elif ln.strip():
                pie.append(ln.strip())
    return serie, pie


def media_meses(serie, anio, meses):
    """Media de los meses dados del ano dado; NaN si falta alguno.

    Exigir TODOS los meses y no conformarse con los que haya evita que un ano
    con dos meses medidos entre en el mismo analisis que uno con seis, lo que
    meteria heterocedasticidad por la puerta de atras.
    """
    v = [serie.get((anio, m), np.nan) for m in meses]
    v = [x for x in v if np.isfinite(x)]
    return float(np.mean(v)) if len(v) == len(meses) else np.nan


def oni_def(serie, anio):
    """ONI de diciembre(y-1)-enero(y)-febrero(y)."""
    v = [serie.get((anio - 1, 12), np.nan), serie.get((anio, 1), np.nan),
         serie.get((anio, 2), np.nan)]
    v = [x for x in v if np.isfinite(x)]
    return float(np.mean(v)) if len(v) == 3 else np.nan


# ---------------------------------------------------------------------------
# B) OISST en GEE
# ---------------------------------------------------------------------------
def sst_oisst_mensual(anios, log=print):
    """SST media mensual de OISST sobre cada caja de CAJAS, via GEE.

    Un getInfo POR ANO, no por mes y caja. La version ingenua (12 meses x 5
    cajas x 42 anos = 2520 peticiones) tarda mas de media hora y en este
    entorno eso es tiempo suficiente para que se caiga el SMB de X:. Aqui los
    doce meses y las cinco cajas se resuelven en el servidor con `reduceRegions`
    sobre una FeatureCollection de cajas, y solo el resultado baja: 42
    peticiones.

    Reanudable: cachea por ANO en `CACHE`, que esta en el disco LOCAL (~) y no
    en el NAS, para que una caida de X: no se lleve el avance.
    """
    import ee
    ee.Initialize(project=config.GEE_PROJECT)
    os.makedirs(CACHE, exist_ok=True)
    col = ee.ImageCollection("NOAA/CDR/OISST/V2_1").select("sst")
    cajas_fc = ee.FeatureCollection([
        ee.Feature(ee.Geometry.Rectangle(v[0], proj="EPSG:4326",
                                         geodesic=False), {"caja": k})
        for k, v in CAJAS.items()])

    filas = []
    for y in anios:
        fcache = os.path.join(CACHE, f"oisst_{y}.json")
        if os.path.isfile(fcache):
            with open(fcache, encoding="utf-8") as f:
                filas.extend(json.load(f))
            continue

        # La funcion que se mapea en GEE tiene que aceptar UN solo argumento:
        # un parametro extra con valor por omision ya hace que GEE la rechace
        # ("a mapped algorithm must take one argument"), asi que el ano entra
        # por cierre lexico y no por la firma.
        anio_ = y

        def un_mes(m):
            m = ee.Number(m)
            ini = ee.Date.fromYMD(anio_, m, 1)
            sub = col.filterDate(ini, ini.advance(1, "month"))
            # OISST se guarda como entero escalado 0.01 C.
            med = sub.mean().multiply(0.01).rename("sst")
            return (med.reduceRegions(collection=cajas_fc,
                                      reducer=ee.Reducer.mean(),
                                      scale=OISST_ESCALA_M)
                    .map(lambda f: f.set("mes", m,
                                         "n_dias", sub.size())))

        # Los meses que aun no existen dan una coleccion vacia, y promediarla
        # produce una imagen SIN BANDAS que hace fallar el multiply del factor
        # de escala ("if one image has no bands, the other must also have
        # none"). Se averigua primero que meses hay y solo se mapean esos: en
        # el ano en curso eso es la diferencia entre bajar los meses que
        # existen y perder el ano entero.
        try:
            vivos = (ee.List.sequence(1, 12)
                     .map(lambda m: col.filterDate(
                         ee.Date.fromYMD(anio_, ee.Number(m), 1),
                         ee.Date.fromYMD(anio_, ee.Number(m), 1)
                         .advance(1, "month")).size()).getInfo())
            meses = [i + 1 for i, k in enumerate(vivos) if k]
            if not meses:
                continue
            fc = ee.FeatureCollection(
                ee.List(meses).map(un_mes)).flatten()
            got = fc.select(["caja", "mes", "n_dias", "mean"],
                            None, False).getInfo()
        except Exception as e:                               # noqa: BLE001
            log(f"    OISST {y}: GEE fallo ({str(e)[:90]})")
            continue

        porm = {}
        for ft in got["features"]:
            p = ft["properties"]
            if not p.get("n_dias"):
                continue
            d = porm.setdefault(int(p["mes"]),
                                {"anio": y, "mes": int(p["mes"]),
                                 "n_dias": int(p["n_dias"])})
            d["sst_" + p["caja"]] = p.get("mean")
        delano = [porm[m] for m in sorted(porm)]
        if not delano:
            continue
        # Solo se cachea el ano COMPLETO: un ano a medias en la cache seria
        # indistinguible de un ano que de verdad no tiene doce meses.
        if len(delano) == 12:
            with open(fcache, "w", encoding="utf-8") as f:
                json.dump(delano, f)
        filas.extend(delano)
        log(f"    OISST {y}: {len(delano)} meses")
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=D)
    ap.add_argument("--sin-gee", action="store_true",
                    help="no toca GEE: solo las series de NOAA PSL")
    ap.add_argument("--refrescar", action="store_true",
                    help="vuelve a bajar los ficheros de NOAA PSL")
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    anios = list(range(ANIO_INI, ANIO_FIN + 1))
    res = {"ventana": [ANIO_INI, ANIO_FIN], "cajas": {
        k: {"oeste_sur_este_norte": v[0], "justificacion": v[1]}
        for k, v in CAJAS.items()}}

    # ------------------------------------------------ 1. NOAA PSL
    print("1. Indices de NOAA PSL")
    series, pies, insumos = {}, {}, []
    for clave, nombre in PSL.items():
        fp, estado = baja_psl(nombre, CLIMA, a.refrescar)
        if fp is None:
            print(f"   {clave:5} {nombre:14} {estado}")
            continue
        s, pie = lee_psl(fp)
        series[clave] = s
        pies[clave] = pie[-6:] if pie else []   # el pie trae la caja y el climatologico
        insumos.append(fp)
        ys = sorted({y for (y, _), v in s.items() if np.isfinite(v)})
        print(f"   {clave:5} {nombre:14} {estado:12} {ys[0]}-{ys[-1]} "
              f"({len(ys)} anos)")
        res.setdefault("psl", {})[clave] = {
            "fichero": nombre, "url": BASE_PSL + nombre,
            "anio_ini_medido": int(ys[0]), "anio_fin_medido": int(ys[-1]),
            "pie_del_fichero": pies[clave]}

    if "tna" not in series or "oni" not in series:
        print("ERROR: sin ONI o sin TNA no hay analisis. Aborta.")
        return 2

    # ------------------------------------------------ 2. agregados anuales
    filas = []
    for y in anios:
        f = {"anio": y}
        f["oni_def"] = oni_def(series["oni"], y)
        f["oni_mjja"] = media_meses(series["oni"], y, MESES_ATL)
        for k in ("tna", "tsa"):
            if k in series:
                f[k + "_mjja"] = media_meses(series[k], y, MESES_ATL)
        if "tna" in series and "tsa" in series:
            f["grad_atl_mjja"] = f["tna_mjja"] - f["tsa_mjja"]
        if "amo" in series:
            f["amo_anual"] = media_meses(series["amo"], y, tuple(range(1, 13)))
        filas.append(f)
    anual = pd.DataFrame(filas)

    # ------------------------------------------------ 3. OISST (control + AMO)
    mensual_oisst = pd.DataFrame()
    if not a.sin_gee:
        print("\n2. OISST v2.1 en GEE sobre las mismas cajas "
              f"(cache local: {CACHE})")
        try:
            mensual_oisst = sst_oisst_mensual(anios, log=print)
        except Exception as e:                               # noqa: BLE001
            print(f"   GEE no disponible: {str(e)[:120]}")
    else:
        print("\n2. OISST: omitido (--sin-gee)")

    if not mensual_oisst.empty:
        o = mensual_oisst.copy()
        agg = []
        for y in anios:
            q = o[o.anio == y]
            f = {"anio": y}
            for k in ("tna", "tsa", "nino34"):
                col = "sst_" + k
                if col in q:
                    v = q[q.mes.isin(MESES_ATL)][col].astype(float)
                    f[k + "_oisst_mjja"] = (float(v.mean())
                                            if v.notna().sum() == len(MESES_ATL)
                                            else np.nan)
            if "tna_oisst_mjja" in f and "tsa_oisst_mjja" in f:
                f["grad_atl_oisst_mjja"] = (f["tna_oisst_mjja"]
                                            - f["tsa_oisst_mjja"])
            # AMO de Trenberth-Shea: Atlantico Norte menos la franja global.
            if {"sst_atl_norte", "sst_global"}.issubset(q.columns):
                dif = (q.sst_atl_norte.astype(float)
                       - q.sst_global.astype(float))
                f["amo_ts_anual"] = (float(dif.mean())
                                     if dif.notna().sum() >= 10 else np.nan)
            agg.append(f)
        anual = anual.merge(pd.DataFrame(agg), on="anio", how="left")
        # La AMO de Trenberth-Shea es una ANOMALIA por construccion: se le
        # resta su propia media en la ventana para que su cero sea el de la
        # ventana del estudio y no el de la climatologia de OISST.
        if "amo_ts_anual" in anual:
            anual["amo_ts_anual"] = (anual.amo_ts_anual
                                     - anual.amo_ts_anual.mean())
        mensual_oisst.to_csv(os.path.join(a.salida,
                                          "indices_oceanicos_oisst_mensual.csv"),
                             index=False, encoding="utf-8")

    # la serie mensual de PSL, para poder auditar el agregado anual
    mfil = []
    for k, s in series.items():
        for (y, m), v in s.items():
            if ANIO_INI - 1 <= y <= ANIO_FIN:
                mfil.append({"indice": k, "anio": y, "mes": m,
                             "valor": None if not np.isfinite(v) else v})
    pd.DataFrame(mfil).sort_values(["indice", "anio", "mes"]).to_csv(
        os.path.join(a.salida, "indices_oceanicos_mensual.csv"),
        index=False, encoding="utf-8")

    anual = anual.round(4)
    fp_anual = os.path.join(a.salida, "indices_oceanicos.csv")
    anual.to_csv(fp_anual, index=False, encoding="utf-8")

    # ------------------------------------------------ 4. control PSL vs OISST
    print("\n3. Control: la misma caja medida por NOAA PSL y por OISST")
    res["control_psl_vs_oisst"] = {}
    for a_, b_ in (("tna_mjja", "tna_oisst_mjja"),
                   ("tsa_mjja", "tsa_oisst_mjja"),
                   ("grad_atl_mjja", "grad_atl_oisst_mjja"),
                   ("oni_mjja", "nino34_oisst_mjja")):
        if a_ not in anual or b_ not in anual:
            continue
        q = anual[[a_, b_]].dropna()
        if len(q) < 10:
            continue
        r, p = stats.pearsonr(q[a_], q[b_])
        print(f"   {a_:18} vs {b_:22} r={r:+.3f} p={p:.2e} n={len(q)}")
        res["control_psl_vs_oisst"][f"{a_}|{b_}"] = {
            "r": round(float(r), 4), "p": float(p), "n": int(len(q))}
    print("   (r alto es lo esperado: son la MISMA caja con dos productos de "
          "SST.\n    Un r bajo indicaria un error de lectura, no un hallazgo)")

    # ------------------------------------------------ 5. tendencias
    print("\n4. Tendencias 1985-2026 (Mann-Kendall MODIFICADO, variante "
          "Hamed-Rao)")
    res["tendencias"] = {}
    cols = [c for c in anual.columns if c != "anio"]
    print(f"   {'variable':24} {'Sen/decada':>11} {'p_clas':>8} {'p_hr':>8} "
          f"{'n/n*':>6} {'n':>4}  veredicto")
    for c in cols:
        q = anual[["anio", c]].dropna()
        if len(q) < 10:
            continue
        mk = mann_kendall_mod(q.anio.to_numpy(float), q[c].to_numpy(float),
                              min_n=10)
        if mk["sen_C_decada"] is None:
            continue
        sig = "significativa" if mk["p_hr"] < 0.05 else "no significativa"
        print(f"   {c:24} {mk['sen_C_decada']:+11.4f} {mk['p_clasico']:8.4f} "
              f"{mk['p_hr']:8.4f} {mk['f_hr']:6.2f} {mk['n']:4d}  {sig}")
        res["tendencias"][c] = mk

    # ------------------------------------------------ 6. entre ellos
    print("\n5. Correlacion entre los indices (Spearman). El punto: cuanto se "
          "pisan")
    res["correlacion_entre_indices"] = {}
    princ = [c for c in ("oni_def", "tna_mjja", "tsa_mjja", "grad_atl_mjja",
                         "amo_anual", "amo_ts_anual") if c in anual]
    for i, x in enumerate(princ):
        for yv in princ[i + 1:]:
            q = anual[[x, yv]].dropna()
            if len(q) < 10:
                continue
            r, p = stats.spearmanr(q[x], q[yv])
            marca = "  <-- colineales" if abs(r) > 0.7 else ""
            print(f"   {x:16} {yv:16} rho={r:+.3f} p={p:.4f} n={len(q)}{marca}")
            res["correlacion_entre_indices"][f"{x}|{yv}"] = {
                "rho": round(float(r), 4), "p": round(float(p), 5),
                "n": int(len(q))}

    # ------------------------------------------------ 7. salidas
    res["cobertura_por_variable"] = {
        c: {"anio_ini": int(anual.loc[anual[c].notna(), "anio"].min()),
            "anio_fin": int(anual.loc[anual[c].notna(), "anio"].max()),
            "n_anios": int(anual[c].notna().sum())}
        for c in cols if anual[c].notna().any()}
    print("\n6. Cobertura real de cada variable (lo que de verdad hay):")
    for c, v in res["cobertura_por_variable"].items():
        falta = ("  <-- NO llega al fin de la ventana"
                 if v["anio_fin"] < ANIO_FIN - 1 else "")
        print(f"   {c:24} {v['anio_ini']}-{v['anio_fin']} "
              f"({v['n_anios']} anos){falta}")

    with open(os.path.join(a.salida, "indices_oceanicos.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1,
                  default=lambda o: None if o is None else float(o))

    doc = {"producto": "indices_oceanicos",
           "descripcion": "indices oceanicos anuales (Pacifico y Atlantico) "
                          "para el analisis conjunto del SUHI",
           "fuentes": {
               "noaa_psl": {"url": BASE_PSL, "ficheros": list(PSL.values()),
                            "licencia": "dominio publico (NOAA)"},
               "oisst": {"coleccion_gee": "NOAA/CDR/OISST/V2_1",
                         "escala_m": OISST_ESCALA_M,
                         "nota": "escalado entero 0.01 C; se multiplica por "
                                 "0.01 antes de promediar"}},
           "cajas": res["cajas"],
           "agregacion": {"oni": "dic(y-1)-ene(y)-feb(y)",
                          "atlantico": "marzo a agosto del ano y",
                          "amo": "media de los doce meses"},
           "salidas": ["indices_oceanicos.csv",
                       "indices_oceanicos_mensual.csv",
                       "indices_oceanicos_oisst_mensual.csv",
                       "indices_oceanicos.json"]}
    doc.update(sello("build_indices_oceanicos.py", argv=sys.argv,
                     insumos=insumos,
                     parametros={"anio_ini": ANIO_INI, "anio_fin": ANIO_FIN,
                                 "meses_atlantico": list(MESES_ATL),
                                 "sin_gee": bool(a.sin_gee)}))
    with open(os.path.join(a.salida, "indices_oceanicos_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(f"\n-> {fp_anual}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
