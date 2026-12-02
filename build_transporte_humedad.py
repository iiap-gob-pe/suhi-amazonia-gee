# -*- coding: utf-8 -*-
"""El transporte de humedad del Atlantico a la cuenca: el flujo integrado, de verdad.

LA VARIABLE QUE SE QUERIA, Y DONDE ESTA
---------------------------------------
Lo que mueve agua del Atlantico a la Amazonia no es el viento ni la humedad por
separado, sino su producto integrado en toda la columna: el flujo vertical
integrado de vapor de agua (VIMF, vertically integrated moisture flux), en
kg m-1 s-1. Los alisios del este lo meten por la desembocadura del Amazonas, y
el "rio volador" lo lleva hasta los Andes.

PRIMERO SE COMPROBO SI ESTABA EN GEE. NO ESTA.
----------------------------------------------
Verificado contra el catalogo, no supuesto (2026-11-20):

  ECMWF/ERA5/MONTHLY            9 bandas, ninguna integrada en la vertical:
                                mean/min/max_2m_air_temperature,
                                dewpoint_2m_temperature, total_precipitation,
                                surface_pressure, mean_sea_level_pressure,
                                u_component_of_wind_10m, v_component_of_wind_10m.
                                Y ADEMAS acaba en 2020-06, asi que no cubre la
                                ventana del estudio ni para un sustituto.
  ECMWF/ERA5_LAND/MONTHLY_AGGR  150 bandas, ninguna integrada en la vertical; y
                                es un producto SOLO TERRESTRE, asi que no puede
                                ver el flujo sobre el Atlantico.
  ECMWF/ERA5/MONTHLY_AGGR       no existe en el catalogo.
  niveles de presion de ERA5    no estan en el catalogo de GEE, de modo que
                                tampoco se puede integrar la columna a mano.

Asi que el VIMF no se puede construir dentro de GEE. Habia tres salidas:
  (a) un sustituto de superficie, q(2 m) x viento(10 m), que da la DIRECCION
      pero no la magnitud de la columna;
  (b) declarar que no se puede y no dar la variable;
  (c) traerla de donde si esta: el Copernicus Climate Data Store, que publica
      `vertical_integral_of_eastward/northward_water_vapour_flux` en
      `reanalysis-era5-single-levels-monthly-means`.

Se eligio (c) y se verifico que funciona: con las credenciales de ~/.cdsapirc
la peticion de un ano sobre la caja amazonica tarda ~30 s y pesa 1,3 MB. Es una
SERIE TEMPORAL, no un reproceso de rasteres: la descarga completa de 42 anos
son ~60 MB y se cachea en disco LOCAL. La variante GEE del proyecto sigue
siendo GEE para todo lo demas; esta es la excepcion, y queda declarada aqui y
en el JSON de fuentes.

QUE SE MIDE: CAJAS Y CORTES
---------------------------
Dos tipos de medida, porque responden a preguntas distintas.

CAJAS (media del flujo sobre un area, en kg m-1 s-1):
  entrada_atlantica  10W..    la desembocadura del Amazonas y el Atlantico
                              frente a ella: 52W-46W, 3S-3N. Es donde el flujo
                              entra a la cuenca.
  corredor_este               56W-50W, 5S-2N. El primer tramo ya dentro.
  corredor_central            66W-60W, 6S-0. El rio volador a medio camino.
  entrada_peru                74W-70W, 8S-2S. Lo que de verdad llega a la
                              Amazonia peruana, donde estan las ciudades.

CORTES (flujo que CRUZA un meridiano, integrado en latitud, en kg s-1):
  corte_50W   suma de viwve x dy entre 5S y 5N sobre el meridiano 50W. Es la
              entrada neta a la cuenca por el este.
  corte_70W   lo mismo en 70W: la entrada a la Amazonia peruana.
  convergencia_50W_70W = corte_70W - corte_50W. Lo que la cuenca RETIENE entre
              los dos meridianos: positiva significa que entra mas por el este
              que lo que sale por el oeste, y la diferencia se queda (precipita,
              se almacena) en el tramo intermedio. Es un balance GRUESO -no
              cierra, porque falta el flujo meridional por los bordes norte y
              sur del corredor- y por eso se llama convergencia y no balance.

El corte es la variable fisicamente limpia (un flujo que atraviesa una
superficie); la caja es la comoda para correlacionar. Se dan las dos.

AGREGACION ANUAL
----------------
Igual que los indices oceanicos, para que todo sea comparable:
  *_mjja   media de marzo a agosto, la ventana que afecta a la estacion seca
           sobre la que se construye el compuesto anual de LST;
  *_anual  media de los doce meses.

Se guarda tambien `tcwv`, el agua precipitable de la columna (kg m-2), que es
el deposito, mientras que el VIMF es el caudal.

Salidas (en config.OUTPUT_DIR):
  transporte_humedad_mensual.csv   caja/corte x anio x mes
  transporte_humedad_anual.csv     caja/corte x anio x ventana
  transporte_humedad.json          tendencias, metadatos, la verificacion de GEE
  transporte_humedad_FUENTES.json  procedencia

Uso:
  python build_transporte_humedad.py [--anios 1985 2026] [--solo-cache]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

import config
from mann_kendall_modificado import mann_kendall_mod
from procedencia import sello

D = config.OUTPUT_DIR
CDS_DATASET = "reanalysis-era5-single-levels-monthly-means"
CDS_VARIABLES = ["vertical_integral_of_eastward_water_vapour_flux",
                 "vertical_integral_of_northward_water_vapour_flux",
                 "total_column_water_vapour"]
# Area de descarga [norte, oeste, sur, este]. Una sola caja que contiene todas
# las cajas y los dos cortes: se baja una vez y se recorta en memoria.
AREA = [10, -80, -20, -40]
CACHE = os.path.join(os.path.expanduser("~"), "suhi_oceanos_cache",
                     "era5_vimf")
LOG = os.path.join(os.path.expanduser("~"), "transporte_humedad.log")

# Cajas, en [oeste, sur, este, norte]
CAJAS = {
    "entrada_atlantica": ([-52.0, -3.0, -46.0, 3.0],
                          "desembocadura del Amazonas y Atlantico adyacente: "
                          "por donde el flujo entra a la cuenca"),
    "corredor_este": ([-56.0, -5.0, -50.0, 2.0],
                      "primer tramo del corredor ya dentro de la cuenca"),
    "corredor_central": ([-66.0, -6.0, -60.0, 0.0],
                         "el rio volador a medio camino"),
    "entrada_peru": ([-74.0, -8.0, -70.0, -2.0],
                     "lo que llega a la Amazonia peruana, donde estan las "
                     "ciudades del estudio"),
}
# Cortes meridionales: longitud y rango de latitud a integrar
CORTES = {"corte_50W": (-50.0, -5.0, 5.0),
          "corte_70W": (-70.0, -5.0, 5.0)}

MESES_MJJA = (3, 4, 5, 6, 7, 8)
R_TIERRA_M = 6_371_000.0
# Lo que se comprobo en GEE antes de salir de GEE. Se guarda en el JSON para
# que la decision quede auditada y no haya que repetir la comprobacion.
VERIFICACION_GEE = {
    "fecha": "2026-11-20",
    "ECMWF/ERA5/MONTHLY": {
        "bandas": 9, "tiene_integrados_verticales": False,
        "rango": "1979-01 a 2020-06",
        "nota": "9 bandas de superficie; no llega al fin de la ventana"},
    "ECMWF/ERA5_LAND/MONTHLY_AGGR": {
        "bandas": 150, "tiene_integrados_verticales": False,
        "rango": "1950-01 a 2026-10",
        "nota": "solo terrestre: no puede ver el flujo sobre el Atlantico"},
    "ECMWF/ERA5/MONTHLY_AGGR": {"existe": False},
    "niveles_de_presion_era5": {
        "en_catalogo_gee": False,
        "consecuencia": "no se puede integrar la columna a mano dentro de GEE"},
    "conclusion": "el VIMF no es construible en GEE; se trae del Copernicus "
                  "CDS, que es la fuente primaria de ERA5",
}


def log(msg, fp=LOG):
    print(msg, flush=True)
    try:
        with open(fp, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except OSError:
        pass


# ---------------------------------------------------------------------------
def baja_cds(anio, destino=CACHE, log=log):
    """Un ano de medias mensuales de VIMF y TCWV. Reanudable por ano.

    El fichero se cachea en disco LOCAL (~), no en el NAS: la descarga son 42
    peticiones a un servicio con cola y perderlas por una caida de X: seria
    tirar media hora cada vez.
    """
    os.makedirs(destino, exist_ok=True)
    fp = os.path.join(destino, f"era5_vimf_{anio}.nc")
    if os.path.isfile(fp) and os.path.getsize(fp) > 10000:
        return fp
    import cdsapi
    c = cdsapi.Client(quiet=True)
    tmp = fp + ".parcial"
    c.retrieve(CDS_DATASET, {
        "product_type": ["monthly_averaged_reanalysis"],
        "variable": CDS_VARIABLES,
        "year": [str(anio)],
        "month": [f"{m:02d}" for m in range(1, 13)],
        "time": ["00:00"],
        "area": AREA,
        "data_format": "netcdf",
        "download_format": "unarchived",
    }, tmp)
    os.replace(tmp, fp)
    return fp


def abre(fp):
    """Abre el netCDF y deja una sola realizacion por mes.

    ERA5 publica los meses mas recientes como ERA5T (`expver=5`) junto a los
    definitivos (`expver=1`). Si `expver` llega como DIMENSION hay dos valores
    por mes y uno de los dos es NaN; se combinan con `first` para quedarse con
    el que exista. Promediarlos sin mas daria NaN en los meses recientes.
    """
    import xarray as xr
    d = xr.open_dataset(fp)
    if "expver" in d.dims:
        d = d.ffill("expver").isel(expver=-1)
    for c in ("expver", "number"):
        if c in d.coords:
            d = d.drop_vars(c)
    return d


def medias(d, anio):
    """Un ano de netCDF -> filas (sitio, anio, mes, variables)."""
    lat = d.latitude.values
    lon = d.longitude.values
    filas = []
    for mes_i, t in enumerate(d.valid_time.values):
        mes = pd.Timestamp(t).month
        ve = d.viwve.isel(valid_time=mes_i).values      # kg m-1 s-1, al este
        vn = d.viwvn.isel(valid_time=mes_i).values      # kg m-1 s-1, al norte
        cw = d.tcwv.isel(valid_time=mes_i).values       # kg m-2

        for nom, (caja, _) in CAJAS.items():
            w, s, e, n = caja
            iy = (lat >= s) & (lat <= n)
            ix = (lon >= w) & (lon <= e)
            if not iy.any() or not ix.any():
                continue
            sub_e = ve[np.ix_(iy, ix)]
            sub_n = vn[np.ix_(iy, ix)]
            # Peso por cos(lat): sin el, las filas de latitud alta pesarian lo
            # mismo que las ecuatoriales aunque cubran menos area.
            pes = np.cos(np.deg2rad(lat[iy]))[:, None] * np.ones_like(sub_e)
            def pm(x):
                m = np.isfinite(x)
                return (float(np.sum(x[m] * pes[m]) / np.sum(pes[m]))
                        if m.any() else np.nan)
            qe, qn = pm(sub_e), pm(sub_n)
            filas.append({
                "sitio": nom, "tipo": "caja", "anio": anio, "mes": mes,
                "viwve_kg_m_s": qe, "viwvn_kg_m_s": qn,
                "vimf_mod_kg_m_s": float(np.hypot(qe, qn)),
                # Direccion meteorologica DE DONDE viene el flujo: 90 = del
                # este (alisios), 0 = del norte.
                "vimf_dir_grados": float((270.0 - np.degrees(
                    np.arctan2(qn, qe))) % 360.0),
                "tcwv_kg_m2": pm(cw[np.ix_(iy, ix)]),
                "flujo_corte_kg_s": np.nan})

        for nom, (lon0, s, n) in CORTES.items():
            j = int(np.argmin(np.abs(lon - lon0)))
            iy = (lat >= s) & (lat <= n)
            if not iy.any():
                continue
            col = ve[iy, j]
            # dy del paso de malla en metros; el paso en latitud es constante.
            paso = float(abs(np.diff(lat).mean()))
            dy = np.deg2rad(paso) * R_TIERRA_M
            m = np.isfinite(col)
            flujo = float(np.sum(col[m]) * dy) if m.any() else np.nan
            filas.append({
                "sitio": nom, "tipo": "corte", "anio": anio, "mes": mes,
                "viwve_kg_m_s": float(np.nanmean(col)) if m.any() else np.nan,
                "viwvn_kg_m_s": np.nan, "vimf_mod_kg_m_s": np.nan,
                "vimf_dir_grados": np.nan,
                "tcwv_kg_m2": float(np.nanmean(cw[iy, j])) if m.any() else np.nan,
                "flujo_corte_kg_s": flujo})
    return filas


def agrega(m):
    """Mensual -> anual, en las ventanas mjja y anual. Mes completo exigido."""
    cols = ["viwve_kg_m_s", "viwvn_kg_m_s", "vimf_mod_kg_m_s", "tcwv_kg_m2",
            "flujo_corte_kg_s"]
    filas = []
    for (sitio, y), q in m.groupby(["sitio", "anio"]):
        tipo = q.tipo.iloc[0]
        for vent, meses in (("anual", tuple(range(1, 13))),
                            ("mjja", MESES_MJJA)):
            w = q[q.mes.isin(meses)]
            f = {"sitio": sitio, "tipo": tipo, "anio": int(y),
                 "ventana": vent, "n_meses": int(len(w))}
            completo = len(w) == len(meses)
            for c in cols:
                f[c] = float(w[c].mean()) if completo else np.nan
            # La direccion se promedia como VECTOR: la media aritmetica de
            # angulos es un disparate cuando cruzan el 0/360.
            if completo and f["vimf_mod_kg_m_s"] == f["vimf_mod_kg_m_s"]:
                f["vimf_dir_grados"] = float(
                    (270.0 - np.degrees(np.arctan2(f["viwvn_kg_m_s"],
                                                   f["viwve_kg_m_s"]))) % 360)
            else:
                f["vimf_dir_grados"] = np.nan
            filas.append(f)
    a = pd.DataFrame(filas)
    # convergencia entre los dos cortes
    piv = a[a.tipo == "corte"].pivot_table(index=["anio", "ventana"],
                                           columns="sitio",
                                           values="flujo_corte_kg_s")
    if {"corte_50W", "corte_70W"}.issubset(piv.columns):
        # SIGNOS, que aqui son todo. El flujo del corte es positivo HACIA EL
        # ESTE, y los alisios lo hacen negativo. Para la caja comprendida entre
        # 70W y 50W, lo que entra por su cara este (50W) es -F50 y lo que sale
        # por su cara oeste (70W) es -F70, de modo que la convergencia -lo que
        # la caja retiene y acaba precipitando o almacenando- es
        #     (-F50) - (-F70) = F70 - F50
        # y sale POSITIVA cuando de verdad converge. Restar al reves, que es lo
        # natural de escribir, da el numero con el signo invertido y convierte
        # cada conclusion en la contraria.
        conv = (piv.corte_70W - piv.corte_50W).reset_index()
        conv.columns = ["anio", "ventana", "flujo_corte_kg_s"]
        conv["sitio"] = "convergencia_50W_70W"
        conv["tipo"] = "derivado"
        conv["n_meses"] = np.nan
        a = pd.concat([a, conv], ignore_index=True)
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=D)
    ap.add_argument("--anios", nargs=2, type=int, default=[1985, 2026])
    ap.add_argument("--solo-cache", action="store_true",
                    help="no pide nada al CDS: usa solo los anos ya bajados")
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    anios = list(range(a.anios[0], a.anios[1] + 1))

    log(f"Transporte de humedad — ERA5 VIMF del Copernicus CDS, "
        f"{anios[0]}-{anios[-1]}")
    log(f"  (el VIMF NO esta en GEE: ver VERIFICACION_GEE en la cabecera)")
    log(f"  cache local: {CACHE}")

    filas, usados, fallidos = [], [], []
    for y in anios:
        fp = os.path.join(CACHE, f"era5_vimf_{y}.nc")
        if not os.path.isfile(fp):
            if a.solo_cache:
                fallidos.append((y, "no esta en cache y --solo-cache"))
                continue
            try:
                fp = baja_cds(y)
            except Exception as e:                           # noqa: BLE001
                log(f"  {y}: CDS fallo ({str(e)[:100]})")
                fallidos.append((y, str(e)[:120]))
                continue
        try:
            with abre(fp) as d:
                f = medias(d, y)
        except Exception as e:                               # noqa: BLE001
            log(f"  {y}: netCDF ilegible ({str(e)[:90]})")
            fallidos.append((y, f"netcdf: {str(e)[:100]}"))
            continue
        filas.extend(f)
        usados.append(y)
        log(f"  {y}: {len({r['mes'] for r in f})} meses x "
            f"{len({r['sitio'] for r in f})} sitios")

    if not filas:
        log("ERROR: ningun ano disponible. Aborta.")
        return 2

    m = pd.DataFrame(filas).sort_values(["sitio", "anio", "mes"])
    fp_m = os.path.join(a.salida, "transporte_humedad_mensual.csv")
    m.round(4).to_csv(fp_m, index=False, encoding="utf-8")
    anual = agrega(m)
    fp_a = os.path.join(a.salida, "transporte_humedad_anual.csv")
    anual.round(4).to_csv(fp_a, index=False, encoding="utf-8")
    log(f"\nmensual: {len(m)} filas · {m.sitio.nunique()} sitios · "
        f"{min(usados)}-{max(usados)}")
    if fallidos:
        log(f"anos NO conseguidos: {[y for y, _ in fallidos]}")

    res = {"fuente": "Copernicus CDS, " + CDS_DATASET,
           "variables_cds": CDS_VARIABLES,
           "area_descarga_N_W_S_E": AREA,
           "verificacion_gee": VERIFICACION_GEE,
           "cajas": {k: {"oeste_sur_este_norte": v[0], "justificacion": v[1]}
                     for k, v in CAJAS.items()},
           "cortes": {k: {"longitud": v[0], "lat_sur": v[1], "lat_norte": v[2],
                          "unidad": "kg s-1, viwve integrado en latitud"}
                      for k, v in CORTES.items()},
           "ventanas": {"mjja": list(MESES_MJJA), "anual": list(range(1, 13))},
           "anios_conseguidos": usados,
           "anios_fallidos": [{"anio": y, "motivo": mo} for y, mo in fallidos]}

    # ------------------------------------------------ cuanto flujo, y de donde
    log(f"\nEL FLUJO MEDIO EN LA VENTANA MJJA ({min(usados)}-{max(usados)})")
    log(f"   {'sitio':24} {'viwve':>10} {'viwvn':>10} {'|VIMF|':>9} "
        f"{'dir':>6} {'tcwv':>7} {'corte kg/s':>13}")
    res["medias_mjja"] = {}
    for s in list(CAJAS) + list(CORTES) + ["convergencia_50W_70W"]:
        q = anual[(anual.sitio == s) & (anual.ventana == "mjja")]
        if q.empty:
            continue
        v = {c: (float(q[c].mean()) if q[c].notna().any() else None)
             for c in ("viwve_kg_m_s", "viwvn_kg_m_s", "vimf_mod_kg_m_s",
                       "vimf_dir_grados", "tcwv_kg_m2", "flujo_corte_kg_s")}
        res["medias_mjja"][s] = v
        g = lambda k: (float("nan") if v[k] is None else v[k])          # noqa: E731
        log(f"   {s:24} {g('viwve_kg_m_s'):+10.2f} {g('viwvn_kg_m_s'):+10.2f} "
            f"{g('vimf_mod_kg_m_s'):9.2f} {g('vimf_dir_grados'):6.0f} "
            f"{g('tcwv_kg_m2'):7.2f} {g('flujo_corte_kg_s'):13.3e}")
    log("   viwve negativo = flujo HACIA EL OESTE, que es lo que se espera de "
        "los alisios.\n   dir ~ 90 grados = el flujo VIENE del este. La "
        "magnitud del corte depende de la\n   banda de latitud elegida (aqui "
        "5S-5N), asi que solo su VARIACION interanual\n   es interpretable, no "
        "su valor absoluto frente a la literatura.")

    # ------------------------------------------------ tendencias
    log(f"\nTENDENCIAS {min(usados)}-{max(usados)} (Mann-Kendall modificado, "
        "Hamed-Rao), ventana MJJA")
    log(f"   {'sitio':24} {'variable':18} {'Sen/decada':>12} {'p_hr':>8} "
        f"{'n':>4}  veredicto")
    res["tendencias_mjja"] = {}
    for s in sorted(anual.sitio.unique()):
        q = anual[(anual.sitio == s) & (anual.ventana == "mjja")]
        for v in ("viwve_kg_m_s", "vimf_mod_kg_m_s", "tcwv_kg_m2",
                  "flujo_corte_kg_s"):
            w = q[["anio", v]].dropna()
            if len(w) < 10:
                continue
            mk = mann_kendall_mod(w.anio.to_numpy(float),
                                  w[v].to_numpy(float), min_n=10)
            if mk["sen_C_decada"] is None:
                continue
            res["tendencias_mjja"][f"{s}|{v}"] = mk
            sig = "significativa" if mk["p_hr"] < 0.05 else "no significativa"
            log(f"   {s:24} {v:18} {mk['sen_C_decada']:+12.4g} "
                f"{mk['p_hr']:8.4f} {mk['n']:4d}  {sig}")

    with open(os.path.join(a.salida, "transporte_humedad.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1,
                  default=lambda o: None if o is None else float(o))

    doc = {"producto": "transporte_humedad",
           "descripcion": "flujo vertical integrado de vapor de agua (VIMF) "
                          "sobre la entrada atlantica y el corredor amazonico",
           "fuentes": {"era5_cds": {
               "dataset": CDS_DATASET,
               "url": "https://cds.climate.copernicus.eu/",
               "variables": CDS_VARIABLES,
               "producto": "monthly_averaged_reanalysis, 00:00",
               "area_N_W_S_E": AREA,
               "resolucion_grados": 0.25,
               "unidades": {"viwve": "kg m-1 s-1 hacia el este",
                            "viwvn": "kg m-1 s-1 hacia el norte",
                            "tcwv": "kg m-2"},
               "licencia": "Copernicus / ECMWF, uso libre con atribucion",
               "credenciales": "~/.cdsapirc (no se incluye en el repositorio)"}},
           "por_que_no_gee": VERIFICACION_GEE,
           "cajas": res["cajas"], "cortes": res["cortes"],
           "salidas": ["transporte_humedad_mensual.csv",
                       "transporte_humedad_anual.csv",
                       "transporte_humedad.json"]}
    # Los netCDF cacheados SI son insumos: sin su hash, el producto no se
    # puede atar a los ficheros concretos que el CDS devolvio aquel dia.
    doc.update(sello("build_transporte_humedad.py", argv=sys.argv,
                     insumos=[os.path.join(CACHE, f"era5_vimf_{y}.nc")
                              for y in usados
                              if os.path.isfile(os.path.join(
                                  CACHE, f"era5_vimf_{y}.nc"))],
                     parametros={"anios": a.anios, "area": AREA,
                                 "meses_mjja": list(MESES_MJJA),
                                 "cortes": {k: list(v) for k, v
                                            in CORTES.items()}}))
    with open(os.path.join(a.salida, "transporte_humedad_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    log(f"\n-> {fp_m}\n-> {fp_a}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
