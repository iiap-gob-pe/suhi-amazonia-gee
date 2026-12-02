# -*- coding: utf-8 -*-
"""Los dos oceanos, el agua del bosque y el transporte, TODO en el mismo modelo.

POR QUE CONJUNTO Y NO POR SEPARADO
----------------------------------
`build_enso_stats.py` probo el Pacifico solo: 0 de 12 ciudades con contraste
solido tras Benjamini-Hochberg, y R2 = 0.127 para el SUHI interanual global.
`build_enso_atlantico.py` mostro POR QUE: clasificar por un solo oceano mete
2005 y 2024 -dos sequias severas de motor atlantico- en el grupo de control.
Pero la correccion de ese error no es cambiar de oceano, es meterlos a los dos
a la vez, y ademas las variables que estan EN MEDIO de la cadena causal:

  oceano  ->  transporte de humedad  ->  estado hidrico del bosque  ->  SUHI

Un modelo con los cuatro eslabones permite preguntar algo que ninguno de los
analisis anteriores podia: una vez que se sabe como esta el bosque, ¿anade algo
saber como esta el oceano? Si la respuesta es no, el oceano actua POR el
bosque, y es el bosque la variable util. Si el oceano anade por encima del
bosque, hay otra via.

LA RESPUESTA
------------
Anomalia de SUHI por ciudad, SIN SU TENDENCIA. Las dos cosas son necesarias:
  - restar la media de cada ciudad, porque el nivel del SUHI difiere entre
    ciudades por razones que no tienen nada que ver con el oceano (tamano de la
    mancha, bioma, altitud);
  - restar la RECTA de cada ciudad, porque el SUHI sube desde 1985 y el TNA, el
    VPD y la AMO tambien. Sin quitar la tendencia, el modelo mide el
    calentamiento de fondo compartido y lo llama "efecto oceanico". Es el mismo
    cuidado que ya toma build_enso_atlantico.py y que, al tomarlo, hizo
    desaparecer la mitad de la senal.
Los anos son los del flag oficial `config.FLAGS_UTILES`, y la serie es
`resumen_anual_mapbiomas.csv`, la homogenea 1985-2025. Dynamic World no entra.

LOS BLOQUES, Y EN QUE ORDEN
---------------------------
  B1 Pacifico     oni_def
  B2 Atlantico    grad_atl_mjja (el gradiente meridional) y tna_mjja
  B3 bosque       VPD de la cuenca y VPD de la ventana local, en estacion seca
  B4 transporte   flujo del corte 50W y viwve de la entrada peruana, MJJA
Se ajustan anidados (B1, B1+B2, B1+B2+B3, B1+..+B4) y tambien cada bloque solo.
Se reportan dos cifras por bloque, que NO son la misma:
  R2 del bloque solo      lo que explicaria si fuera lo unico que se mira;
  Delta R2 al entrar ultimo  lo que anade por encima de todos los demas, que
                          es lo UNICO que responde a "¿para que sirve meterlo?".
Con predictores correlacionados entre si -y lo estan: rho(TNA, gradiente) =
+0.72- la primera cifra puede ser grande y la segunda casi nula. Eso no es un
defecto del metodo, es la informacion.

EL ERROR ESTANDAR, QUE ES DONDE SE MIENTE
-----------------------------------------
El panel tiene ~12 ciudades x ~33 anos = ~400 filas, pero TODOS los predictores
son ANUALES: valen lo mismo para las doce ciudades de un ano. El numero de
observaciones independientes para esos predictores es el numero de ANOS (~41),
no el de filas. Un OLS corriente sobre 400 filas dividiria el error estandar
por raiz de 400 en vez de por raiz de 41 y declararia significativo casi todo.
Aqui se hace de dos maneras y se exige que coincidan:
  (a) OLS sobre el panel con errores estandar AGRUPADOS POR ANO (cluster), que
      es la correccion estandar para este diseno;
  (b) OLS sobre la serie ANUAL de la anomalia media entre ciudades, donde n es
      literalmente el numero de anos y no hay nada que corregir.
Si (a) y (b) no dicen lo mismo, manda (b), que es la mas conservadora.
Los intervalos del R2 salen de un bootstrap de ANOS COMPLETOS (se remuestrean
anos, no filas: remuestrear filas volveria a fingir independencia).

Salidas (en config.OUTPUT_DIR):
  modelo_conjunto_panel.csv      el panel ciudad-ano con todas las variables
  modelo_conjunto_bloques.csv    R2 y Delta R2 de cada bloque y modelo
  modelo_conjunto_coeficientes.csv coeficientes con IC agrupado por ano
  modelo_conjunto_por_ciudad.csv  el modelo completo ciudad por ciudad, con BH
  modelo_conjunto_oceanos.json   todo lo anterior mas los metadatos
  modelo_conjunto_oceanos_FUENTES.json
  figuras_oceanos/fig_modelo_*.png

Uso:
  python build_modelo_conjunto_oceanos.py [--salida <dir>]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt                              # noqa: E402

import config                                                # noqa: E402
from procedencia import sello                                # noqa: E402

D = config.OUTPUT_DIR
SERIE_REF = "resumen_anual_mapbiomas.csv"
SUHI_COL = "SUHI_A_expansion_C"       # la columna oficial del proyecto
FIGS = os.path.join(D, "figuras_oceanos")
N_BOOT = 2000
SEMILLA = 20261120

# Los bloques. El orden es el de la cadena causal, de lo mas remoto a lo mas
# proximo al SUHI.
BLOQUES = {
    "B1_Pacifico": ["oni_def"],
    "B2_Atlantico": ["grad_atl_mjja", "tna_mjja"],
    "B3_bosque": ["vpd_cuenca", "vpd_local"],
    "B4_transporte": ["flujo_50W", "viwve_peru"],
}
ETIQ = {"oni_def": "ONI (DEF)", "grad_atl_mjja": "gradiente Atl. (TNA-TSA)",
        "tna_mjja": "TNA (MJJA)", "vpd_cuenca": "VPD cuenca (seca)",
        "vpd_local": "VPD bosque local (seca)",
        "flujo_50W": "flujo VIMF corte 50W (MJJA)",
        "viwve_peru": "VIMF entrada Perú (MJJA)"}
COL_BLOQUE = {"B1_Pacifico": "#d73027", "B2_Atlantico": "#4575b4",
              "B3_bosque": "#1b7837", "B4_transporte": "#7b3294"}


# ---------------------------------------------------------------------------
# datos
# ---------------------------------------------------------------------------
def serie_suhi(ciudades):
    """SUHI, LST del bosque y LST impermeable por ciudad-ano, anos validos.

    Se lee de `resumen_anual_mapbiomas.csv` de cada ciudad y se filtra con
    `config.FLAGS_UTILES`, que es la definicion unica de ano utilizable del
    proyecto. La LST de la superficie impermeable no esta como columna: es
    `ref_bosque_LST_C + SUHI_A_expansion_C` por la propia definicion del SUHI,
    y se verifico contra descomposicion_suhi_multiciudad.csv.
    """
    filas = []
    for c in ciudades:
        fp = os.path.join(D, c, SERIE_REF)
        if not os.path.isfile(fp):
            continue
        d = pd.read_csv(fp)
        if "flag_calidad" not in d.columns or SUHI_COL not in d.columns:
            continue
        d = d[d.flag_calidad.isin(config.FLAGS_UTILES)].copy()
        d["suhi"] = pd.to_numeric(d[SUHI_COL], errors="coerce")
        d["lst_bosque"] = pd.to_numeric(d.ref_bosque_LST_C, errors="coerce")
        d["lst_imperm"] = d.lst_bosque + d.suhi
        d = d.dropna(subset=["suhi"])
        d["ciudad"] = c
        d["subregion"] = config.CITY_SUBREGION.get(c, config.DEFAULT_SUBREGION)
        filas.append(d[["ciudad", "subregion", "anio", "suhi", "lst_bosque",
                        "lst_imperm", "flag_calidad"]])
    return pd.concat(filas, ignore_index=True) if filas else pd.DataFrame()


def predictores(ciudades, faltan):
    """Las variables anuales de los tres productos nuevos, en una tabla.

    `faltan` recoge lo que no se encontro, para que la salida diga que bloques
    de verdad entraron y no finja los que no.
    """
    out = None

    fp = os.path.join(D, "indices_oceanicos.csv")
    if os.path.isfile(fp):
        o = pd.read_csv(fp)
        cols = ["anio"] + [c for c in ("oni_def", "tna_mjja", "tsa_mjja",
                                       "grad_atl_mjja", "amo_ts_anual")
                           if c in o.columns]
        out = o[cols].copy()
    else:
        faltan.append("indices_oceanicos.csv (corre build_indices_oceanicos.py)")

    fp = os.path.join(D, "humedad_bosque_anual.csv")
    if os.path.isfile(fp):
        h = pd.read_csv(fp)
        h = h[h.ventana == "seca"]
        cu = (h[h.region == "cuenca_amazonica"]
              [["anio", "vpd_kPa", "swvl_raiz_m3m3", "ef_aet_pet",
                "precip_mm"]]
              .rename(columns={"vpd_kPa": "vpd_cuenca",
                               "swvl_raiz_m3m3": "swvl_cuenca",
                               "ef_aet_pet": "ef_cuenca",
                               "precip_mm": "precip_cuenca"}))
        out = cu if out is None else out.merge(cu, on="anio", how="outer")
        loc = (h[h.region.isin([f"bosque_{c}" for c in ciudades])]
               [["ciudad", "anio", "vpd_kPa", "swvl_raiz_m3m3"]]
               .rename(columns={"vpd_kPa": "vpd_local",
                                "swvl_raiz_m3m3": "swvl_local"}))
    else:
        faltan.append("humedad_bosque_anual.csv (corre build_humedad_bosque.py)")
        loc = pd.DataFrame(columns=["ciudad", "anio", "vpd_local",
                                    "swvl_local"])

    fp = os.path.join(D, "transporte_humedad_anual.csv")
    if os.path.isfile(fp):
        t = pd.read_csv(fp)
        t = t[t.ventana == "mjja"]
        piezas = []
        q = t[t.sitio == "corte_50W"][["anio", "flujo_corte_kg_s"]]
        if not q.empty:
            piezas.append(q.rename(columns={"flujo_corte_kg_s": "flujo_50W"}))
        q = t[t.sitio == "convergencia_50W_70W"][["anio", "flujo_corte_kg_s"]]
        if not q.empty:
            piezas.append(q.rename(columns={"flujo_corte_kg_s":
                                            "convergencia"}))
        q = t[t.sitio == "entrada_peru"][["anio", "viwve_kg_m_s",
                                          "tcwv_kg_m2"]]
        if not q.empty:
            piezas.append(q.rename(columns={"viwve_kg_m_s": "viwve_peru",
                                            "tcwv_kg_m2": "tcwv_peru"}))
        for p in piezas:
            out = p if out is None else out.merge(p, on="anio", how="outer")
    else:
        faltan.append("transporte_humedad_anual.csv (corre "
                      "build_transporte_humedad.py)")
    return out, loc


def anomalia_sin_tendencia(g, col):
    """Residuo de la recta en el tiempo: anomalia Y sin tendencia, de una vez."""
    y = g.anio.to_numpy(float)
    v = g[col].to_numpy(float)
    m = np.isfinite(v)
    if m.sum() < 10:
        return pd.Series(v - np.nanmean(v), index=g.index)
    b, a0 = np.polyfit(y[m], v[m], 1)
    return pd.Series(v - (a0 + b * y), index=g.index)


def quita_tendencia(y, v):
    """Lo mismo para una serie suelta (los predictores anuales)."""
    m = np.isfinite(v)
    if m.sum() < 10:
        return v - np.nanmean(v[m]) if m.any() else v
    b, a0 = np.polyfit(y[m], v[m], 1)
    return v - (a0 + b * y)


# ---------------------------------------------------------------------------
# modelos
# ---------------------------------------------------------------------------
def ols_cluster(dat, xs, y="suhi_an", grupo="anio"):
    """OLS con errores estandar agrupados por `grupo` (por omision, el ano).

    Agrupar por ano es lo que corrige el problema de fondo: los predictores son
    anuales y las doce ciudades de un mismo ano NO son doce observaciones
    independientes de ellos.
    """
    q = dat[[y, grupo] + xs].dropna()
    if len(q) < 20 or q[grupo].nunique() < 10:
        return None, q
    X = sm.add_constant(q[xs].to_numpy(float))
    mod = sm.OLS(q[y].to_numpy(float), X)
    r = mod.fit(cov_type="cluster",
                cov_kwds={"groups": q[grupo].to_numpy()})
    return r, q


def r2_de(dat, xs, y="suhi_an"):
    """R2 del modelo con esos predictores sobre las filas con todos presentes."""
    q = dat[[y] + xs].dropna()
    if len(q) < 20:
        return np.nan, 0
    X = sm.add_constant(q[xs].to_numpy(float))
    r = sm.OLS(q[y].to_numpy(float), X).fit()
    return float(r.rsquared), int(len(q))


def boot_r2(dat, xs, n=N_BOOT, semilla=SEMILLA, col_y="suhi_an"):
    """IC del R2 remuestreando ANOS COMPLETOS, no filas.

    Remuestrear filas supondria que las filas son independientes, que es
    justamente lo que no son: las doce ciudades de un ano comparten predictor.
    El bootstrap por bloques de ano respeta esa estructura.
    """
    rng = np.random.default_rng(semilla)
    q = dat[[col_y, "anio"] + xs].dropna()
    if len(q) < 20:
        return (np.nan, np.nan)
    anios = q.anio.unique()
    vals = []
    for _ in range(n):
        sel = rng.choice(anios, size=len(anios), replace=True)
        w = pd.concat([q[q.anio == a_] for a_ in sel], ignore_index=True)
        try:
            X = sm.add_constant(w[xs].to_numpy(float))
            vals.append(sm.OLS(w[col_y].to_numpy(float), X).fit().rsquared)
        except Exception:                                    # noqa: BLE001
            continue
    if len(vals) < n // 4:
        return (np.nan, np.nan)
    return (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=D)
    ap.add_argument("--boot", type=int, default=N_BOOT)
    ap.add_argument("--bloques", nargs="+", default=list(BLOQUES),
                    choices=list(BLOQUES),
                    help="bloques a incluir; util para ver el modelo sin uno "
                         "de ellos o mientras un producto esta incompleto")
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    os.makedirs(FIGS, exist_ok=True)
    res = {}

    ciudades = config.ciudades_estudio(SERIE_REF)
    s = serie_suhi(ciudades)
    if s.empty:
        print("ERROR: sin serie de SUHI. Aborta.")
        return 2
    print(f"SUHI: {len(s)} filas ciudad-año · {s.ciudad.nunique()} ciudades · "
          f"{s.anio.min()}-{s.anio.max()} · flags {config.FLAGS_UTILES}")

    faltan = []
    pred, loc = predictores(ciudades, faltan)
    if pred is None:
        print("ERROR: no hay ningun predictor. " + "; ".join(faltan))
        return 2
    for f in faltan:
        print(f"  AVISO: falta {f}")

    dat = s.merge(pred, on="anio", how="left")
    if not loc.empty:
        dat = dat.merge(loc, on=["ciudad", "anio"], how="left")

    # ---- respuesta: anomalia por ciudad y sin su tendencia
    for c in ("suhi", "lst_bosque", "lst_imperm"):
        dat[c + "_an"] = pd.concat(
            [anomalia_sin_tendencia(g, c) for _, g in dat.groupby("ciudad")]
        ).sort_index()

    # ---- predictores: sin tendencia (en la serie anual) y estandarizados
    usadas = sorted({v for vs in BLOQUES.values() for v in vs}
                    | {"tsa_mjja", "amo_ts_anual", "swvl_cuenca", "ef_cuenca",
                       "precip_cuenca", "convergencia", "swvl_local",
                       "tcwv_peru"})
    usadas = [v for v in usadas if v in dat.columns]
    anual_pred = (dat[["anio"] + usadas].drop_duplicates("anio")
                  .sort_values("anio").reset_index(drop=True))
    ys = anual_pred.anio.to_numpy(float)
    escala = {}
    for v in usadas:
        if v in ("vpd_local", "swvl_local"):
            continue                 # es por ciudad: se trata abajo
        d0 = quita_tendencia(ys, anual_pred[v].to_numpy(float))
        sd = np.nanstd(d0)
        escala[v] = float(sd)
        anual_pred[v + "_z"] = d0 / sd if sd > 0 else np.nan
    dat = dat.merge(anual_pred[["anio"] + [v + "_z" for v in escala]],
                    on="anio", how="left")
    # las locales, por ciudad
    for v in ("vpd_local", "swvl_local"):
        if v not in dat.columns:
            continue
        partes = []
        for c, g in dat.groupby("ciudad"):
            d0 = quita_tendencia(g.anio.to_numpy(float),
                                 g[v].to_numpy(float))
            sd = np.nanstd(d0)
            partes.append(pd.Series(d0 / sd if sd > 0 else np.nan,
                                    index=g.index))
        dat[v + "_z"] = pd.concat(partes).sort_index()
        escala[v] = "por ciudad"

    bloques = {b: [v + "_z" for v in vs if v + "_z" in dat.columns]
               for b, vs in BLOQUES.items() if b in a.bloques}
    # Un bloque entra solo si sus variables tienen AL MENOS 10 anos con dato:
    # una columna casi vacia no "resta un poco de potencia", vacia el panel
    # entero, porque el modelo se ajusta sobre las filas con TODO presente.
    for b, vs in list(bloques.items()):
        vivos = [v for v in vs
                 if dat[["anio", v]].dropna().anio.nunique() >= 10]
        bloques[b] = vivos
    bloques = {b: vs for b, vs in bloques.items() if vs}
    res["bloques_usados"] = {b: [v[:-2] for v in vs]
                             for b, vs in bloques.items()}
    res["bloques_no_disponibles"] = [b for b in BLOQUES if b not in bloques]
    res["faltan_insumos"] = faltan
    res["escala_estandarizacion"] = escala
    print("\nBloques que entran: " + ", ".join(bloques))
    if res["bloques_no_disponibles"]:
        print("Bloques SIN datos: "
              + ", ".join(res["bloques_no_disponibles"]))

    cols_g = ["ciudad", "subregion", "anio", "flag_calidad", "suhi",
              "lst_bosque", "lst_imperm", "suhi_an", "lst_bosque_an",
              "lst_imperm_an"] + [c for c in dat.columns if c.endswith("_z")]
    dat[cols_g].round(5).to_csv(
        os.path.join(a.salida, "modelo_conjunto_panel.csv"), index=False,
        encoding="utf-8")

    # ------------------------------------------------ 1. bloques
    print("\n" + "=" * 78)
    print("CUANTO ANADE CADA BLOQUE (respuesta: anomalia de SUHI sin "
          "tendencia)")
    print("=" * 78)
    todos = [v for vs in bloques.values() for v in vs]
    r2_full, n_full = r2_de(dat, todos)
    ic_full = boot_r2(dat, todos, n=a.boot)
    print(f"Modelo COMPLETO: R2 = {r2_full:.4f} "
          f"(IC95 bootstrap por anos {ic_full[0]:.4f} a {ic_full[1]:.4f}), "
          f"n = {n_full} filas")
    res["modelo_completo"] = {
        "r2": round(float(r2_full), 4), "n_filas": n_full,
        "ic95_r2_bootstrap_anos": [None if np.isnan(x) else round(x, 4)
                                   for x in ic_full],
        "predictores": [v[:-2] for v in todos]}

    filas = []
    print(f"\n{'bloque':16} {'R2 solo':>9} {'R2 acum.':>9} {'dR2 acum.':>10} "
          f"{'dR2 ultimo':>11} {'p (F)':>9}")
    acum, r2_prev = [], 0.0
    for b, vs in bloques.items():
        r2_solo, _ = r2_de(dat, vs)
        acum = acum + vs
        r2_ac, n_ac = r2_de(dat, acum)
        # Delta R2 al entrar ULTIMO: el modelo completo menos el completo sin
        # este bloque. Es la contribucion unica, la que no comparte con nadie.
        resto = [v for v in todos if v not in vs]
        r2_sin, _ = r2_de(dat, resto) if resto else (0.0, 0)
        d_ult = r2_full - r2_sin
        # contraste F del bloque entrando ultimo, con n = NUMERO DE ANOS para
        # los grados de libertad del denominador: es el n honesto (ver cabecera)
        q = dat[["suhi_an"] + todos].dropna()
        n_anios = dat.loc[q.index, "anio"].nunique()
        k, p_blo = len(vs), np.nan
        if resto and r2_full < 1 and n_anios - len(todos) - 1 > 0:
            f_est = ((d_ult / k)
                     / ((1 - r2_full) / (n_anios - len(todos) - 1)))
            p_blo = float(stats.f.sf(f_est, k, n_anios - len(todos) - 1))
        print(f"{b:16} {r2_solo:9.4f} {r2_ac:9.4f} {r2_ac - r2_prev:10.4f} "
              f"{d_ult:11.4f} {p_blo:9.4f}")
        filas.append({"bloque": b, "variables": ";".join(v[:-2] for v in vs),
                      "r2_solo": round(float(r2_solo), 4),
                      "r2_acumulado": round(float(r2_ac), 4),
                      "delta_r2_acumulado": round(float(r2_ac - r2_prev), 4),
                      "delta_r2_ultimo": round(float(d_ult), 4),
                      "p_F_entrando_ultimo": (None if np.isnan(p_blo)
                                              else round(p_blo, 5)),
                      "n_filas": n_ac, "n_anios_para_gl": int(n_anios)})
        r2_prev = r2_ac
    blo = pd.DataFrame(filas)
    blo.to_csv(os.path.join(a.salida, "modelo_conjunto_bloques.csv"),
               index=False, encoding="utf-8")
    res["bloques"] = json.loads(blo.to_json(orient="records"))
    print("\nLectura: 'R2 solo' es lo que explicaria el bloque si fuera lo "
          "unico que\nse mira; 'dR2 ultimo' es lo que anade por encima de "
          "todos los demas. Los\ngrados de libertad del contraste usan el "
          "numero de ANOS, no de filas.")

    # ------------------------------------------------ 2. coeficientes
    print("\n" + "=" * 78)
    print("COEFICIENTES del modelo completo (unidades: °C de SUHI por "
          "desviacion\ntipica del predictor sin tendencia). IC agrupado por "
          "ANO.")
    print("=" * 78)
    r, q = ols_cluster(dat, todos)
    res["coeficientes"] = []
    cf = []
    if r is not None:
        ic = r.conf_int()
        print(f"{'predictor':30} {'coef':>8} {'IC95':>19} {'p':>8}")
        for i, v in enumerate(["const"] + todos):
            nom = "intercepto" if v == "const" else ETIQ.get(v[:-2], v[:-2])
            print(f"{nom:30} {r.params[i]:+8.4f} "
                  f"[{ic[i][0]:+8.4f},{ic[i][1]:+8.4f}] {r.pvalues[i]:8.4f}")
            cf.append({"predictor": v if v == "const" else v[:-2],
                       "etiqueta": nom, "coef_C": round(float(r.params[i]), 5),
                       "ic95_lo": round(float(ic[i][0]), 5),
                       "ic95_hi": round(float(ic[i][1]), 5),
                       "p_cluster_anio": round(float(r.pvalues[i]), 5)})
        res["coeficientes"] = cf
        res["modelo_completo"]["n_anios_cluster"] = int(q.anio.nunique())
        print(f"\nn = {len(q)} filas en {q.anio.nunique()} anos. El p usa el "
              "numero de anos, no de filas.")
    pd.DataFrame(cf).to_csv(
        os.path.join(a.salida, "modelo_conjunto_coeficientes.csv"),
        index=False, encoding="utf-8")

    # ------------------------------------------------ 3. version anual honesta
    print("\n" + "=" * 78)
    print("LA VERSION CONSERVADORA: una fila por ANO (anomalia media entre "
          "ciudades)")
    print("=" * 78)
    an = (dat.groupby("anio")
          .agg(suhi_an=("suhi_an", "mean"), n_ciudades=("ciudad", "nunique"))
          .reset_index())
    an = an.merge(dat[["anio"] + todos].drop_duplicates("anio"), on="anio",
                  how="left")
    # las locales no tienen sentido en el agregado anual: se promedian
    for v in ("vpd_local_z", "swvl_local_z"):
        if v in dat.columns:
            an = an.drop(columns=[v], errors="ignore").merge(
                dat.groupby("anio")[v].mean().rename(v).reset_index(),
                on="anio", how="left")
    res["modelo_anual"] = {}
    print(f"{'modelo':34} {'R2':>7} {'R2 aj.':>8} {'p (F)':>9} {'n':>4}")
    acum = []
    for b, vs in list(bloques.items()) + [("TODOS", todos)]:
        acum = (todos if b == "TODOS" else acum + vs)
        w = an[["suhi_an"] + acum].dropna()
        if len(w) < len(acum) + 4:
            continue
        rr = sm.OLS(w.suhi_an.to_numpy(float),
                    sm.add_constant(w[acum].to_numpy(float))).fit()
        nombre = ("completo (" + "+".join(x.split("_")[0]
                                          for x in bloques) + ")"
                  if b == "TODOS" else "hasta " + b)
        print(f"{nombre:34} {rr.rsquared:7.4f} {rr.rsquared_adj:8.4f} "
              f"{rr.f_pvalue:9.4f} {len(w):4d}")
        res["modelo_anual"][nombre] = {
            "r2": round(float(rr.rsquared), 4),
            "r2_ajustado": round(float(rr.rsquared_adj), 4),
            "p_F": round(float(rr.f_pvalue), 5), "n_anios": int(len(w)),
            "k_predictores": len(acum)}
    print("\nEl R2 AJUSTADO es el que hay que leer aqui: con 7 predictores y "
          "~40 anos,\nel R2 crudo sube por el simple hecho de anadir columnas.")

    # ------------------------------------------------ 4. ciudad por ciudad
    print("\n" + "=" * 78)
    print("CIUDAD POR CIUDAD, con Benjamini-Hochberg al 10 % entre ciudades")
    print("=" * 78)
    filas = []
    for c, g in dat.groupby("ciudad"):
        w = g[["suhi_an"] + todos].dropna()
        if len(w) < len(todos) + 6:
            filas.append({"ciudad": c, "n": len(w), "r2": None, "p_F": None,
                          "nota": "serie insuficiente para el modelo completo"})
            continue
        rr = sm.OLS(w.suhi_an.to_numpy(float),
                    sm.add_constant(w[todos].to_numpy(float))).fit()
        f = {"ciudad": c, "subregion": g.subregion.iloc[0], "n": int(len(w)),
             "r2": round(float(rr.rsquared), 4),
             "r2_ajustado": round(float(rr.rsquared_adj), 4),
             "p_F": round(float(rr.f_pvalue), 5), "nota": ""}
        for i, v in enumerate(todos, start=1):
            f["coef_" + v[:-2]] = round(float(rr.params[i]), 4)
        filas.append(f)
    pc = pd.DataFrame(filas)
    ok = pc[pc.p_F.notna()].copy()
    if len(ok):
        o = ok.sort_values("p_F").reset_index(drop=True)
        m = len(o)
        o["bh_umbral"] = (o.index + 1) / m * 0.10
        o["significativa_BH10"] = o.p_F <= o.bh_umbral
        # BH es un procedimiento por pasos: una vez que falla un rango, todos
        # los peores fallan tambien, aunque alguno cruce su umbral por azar.
        if o.significativa_BH10.any():
            corte = o.index[o.significativa_BH10].max()
            o.loc[o.index > corte, "significativa_BH10"] = False
        pc = pc.drop(columns=["bh_umbral", "significativa_BH10"],
                     errors="ignore").merge(
            o[["ciudad", "bh_umbral", "significativa_BH10"]], on="ciudad",
            how="left")
        print(f"{'ciudad':18} {'n':>3} {'R2':>7} {'R2 aj.':>8} {'p(F)':>8} "
              f"{'BH 10%':>7}")
        for _, x in pc.sort_values("p_F").iterrows():
            if pd.isna(x.p_F):
                print(f"{x.ciudad:18} {x.n:3d}   {x.nota}")
                continue
            print(f"{x.ciudad:18} {x.n:3d} {x.r2:7.4f} {x.r2_ajustado:8.4f} "
                  f"{x.p_F:8.4f} {'si' if x.significativa_BH10 else 'no':>7}")
        n_sig = int(pc.significativa_BH10.fillna(False).sum())
        print(f"\n{n_sig} de {len(ok)} ciudades sobreviven a "
              "Benjamini-Hochberg al 10 %.")
        res["por_ciudad"] = {"n_evaluadas": int(len(ok)),
                             "n_significativas_BH10": n_sig,
                             "r2_mediano": round(float(ok.r2.median()), 4),
                             "r2_ajustado_mediano":
                                 round(float(ok.r2_ajustado.median()), 4)}
    pc.to_csv(os.path.join(a.salida, "modelo_conjunto_por_ciudad.csv"),
              index=False, encoding="utf-8")

    # ------------------------------------------------ 5. donde se mueve
    print("\n" + "=" * 78)
    print("¿LA CIUDAD O EL BOSQUE? El mismo modelo sobre las dos LST por "
          "separado")
    print("=" * 78)
    res["ciudad_vs_bosque"] = {}
    print(f"{'respuesta':26} {'R2':>7} {'n':>5}  interpretacion")
    for y, et, inter in (
            ("lst_imperm_an", "LST impermeable", "se calienta la ciudad"),
            ("lst_bosque_an", "LST del bosque", "el bosque deja de refrescar"),
            ("suhi_an", "SUHI (su diferencia)", "se ensancha la brecha")):
        r2, n = r2_de(dat, todos, y=y)
        res["ciudad_vs_bosque"][y] = {"r2": (None if np.isnan(r2)
                                             else round(float(r2), 4)),
                                      "n": n, "etiqueta": et}
        print(f"{et:26} {r2:7.4f} {n:5d}  {inter}")
    print("\nSi el R2 de la LST del bosque es mucho mayor que el del SUHI, lo "
          "que el\noceano mueve es el DENOMINADOR, y el SUHI apenas lo nota "
          "porque la ciudad\nse calienta a la vez.")

    # ------------------------------------------------ 6. correlaciones simples
    res["correlaciones_simples"] = {}
    print("\nCorrelaciones simples con la anomalia de SUHI (Spearman, panel):")
    for v in todos:
        w = dat[["suhi_an", v]].dropna()
        if len(w) < 30:
            continue
        rho, p = stats.spearmanr(w[v], w.suhi_an)
        # p corregido por el n honesto: el de ANOS, no el de filas
        na = dat.loc[w.index, "anio"].nunique()
        t = rho * np.sqrt(max(na - 2, 1) / max(1 - rho ** 2, 1e-9))
        p_an = float(2 * stats.t.sf(abs(t), max(na - 2, 1)))
        print(f"   {ETIQ.get(v[:-2], v[:-2]):30} rho={rho:+.3f} "
              f"p(filas)={p:.4f} p(anos={na})={p_an:.4f}")
        res["correlaciones_simples"][v[:-2]] = {
            "rho": round(float(rho), 4), "p_filas": round(float(p), 5),
            "p_con_n_de_anos": round(p_an, 5), "n_filas": int(len(w)),
            "n_anios": int(na)}

    # ------------------------------------------------ figuras y salidas
    figuras(dat, blo, cf, res, todos)
    with open(os.path.join(a.salida, "modelo_conjunto_oceanos.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1,
                  default=lambda o: None if o is None else float(o))

    doc = {"producto": "modelo_conjunto_oceanos",
           "descripcion": "modelo conjunto del SUHI interanual con Pacifico, "
                          "Atlantico, humedad del bosque y transporte de "
                          "humedad",
           "insumos_producto": ["indices_oceanicos.csv",
                                "humedad_bosque_anual.csv",
                                "transporte_humedad_anual.csv",
                                f"<ciudad>/{SERIE_REF}"],
           "respuesta": f"{SUHI_COL} en anomalia por ciudad y sin tendencia "
                        "lineal",
           "anios_validos": f"flag {config.FLAGS_UTILES}",
           "inferencia": {
               "panel": "OLS con errores estandar agrupados por ANO",
               "anual": "OLS sobre la anomalia media entre ciudades, n = anos",
               "ic_r2": f"bootstrap de {a.boot} remuestreos de ANOS COMPLETOS",
               "por_ciudad": "Benjamini-Hochberg al 10 % entre ciudades"},
           "bloques": res["bloques_usados"],
           "salidas": ["modelo_conjunto_panel.csv",
                       "modelo_conjunto_bloques.csv",
                       "modelo_conjunto_coeficientes.csv",
                       "modelo_conjunto_por_ciudad.csv",
                       "modelo_conjunto_oceanos.json",
                       "figuras_oceanos/"]}
    doc.update(sello("build_modelo_conjunto_oceanos.py", argv=sys.argv,
                     insumos=[os.path.join(D, "indices_oceanicos.csv"),
                              os.path.join(D, "humedad_bosque_anual.csv"),
                              os.path.join(D, "transporte_humedad_anual.csv")],
                     parametros={"serie": SERIE_REF, "suhi_col": SUHI_COL,
                                 "bloques": BLOQUES, "n_boot": a.boot,
                                 "semilla": SEMILLA,
                                 "flags": list(config.FLAGS_UTILES)}))
    with open(os.path.join(a.salida,
                           "modelo_conjunto_oceanos_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(f"\n-> {a.salida}\\modelo_conjunto_*.csv\n-> {FIGS}")
    return 0


# ---------------------------------------------------------------------------
def figuras(dat, blo, cf, res, todos):
    """Las tres figuras del modelo, con el estilo de figuras_paper."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#444444", "axes.linewidth": 0.8,
        "axes.titlesize": 10, "axes.titleweight": "bold",
        "xtick.color": "#444444", "ytick.color": "#444444",
        "text.color": "#222222", "axes.labelcolor": "#222222",
        "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight"})

    # --- F1: lo que anade cada bloque
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    x = np.arange(len(blo))
    ax.bar(x - 0.2, blo.r2_solo, 0.4, label="R² del bloque solo",
           color=[COL_BLOQUE.get(b, "#888") for b in blo.bloque], alpha=.45,
           edgecolor="#333", linewidth=.6)
    ax.bar(x + 0.2, blo.delta_r2_ultimo, 0.4, label="ΔR² al entrar último",
           color=[COL_BLOQUE.get(b, "#888") for b in blo.bloque],
           edgecolor="#333", linewidth=.6)
    for i, v in enumerate(blo.delta_r2_ultimo):
        ax.text(i + 0.2, v + 0.002, f"{v:.3f}", ha="center", fontsize=6.5)
    ax.set_xticks(x)
    ax.set_xticklabels([b.split("_", 1)[1] for b in blo.bloque], fontsize=8)
    ax.axhline(0, color="k", lw=.7)
    ax.set_ylabel("R² sobre la anomalía de SUHI")
    r2f = res["modelo_completo"]["r2"]
    ic = res["modelo_completo"]["ic95_r2_bootstrap_anos"]
    ax.set_title(f"Lo que añade cada bloque — modelo completo R² = {r2f:.3f}"
                 + (f" (IC95 {ic[0]:.3f}–{ic[1]:.3f})"
                    if ic[0] is not None else ""))
    ax.legend(frameon=False, fontsize=8)
    fig.text(.01, -.02, "La barra clara es lo que explicaría el bloque por sí "
             "solo; la oscura, lo que añade sobre todos los demás. La "
             "diferencia es información compartida.", fontsize=6,
             color="#888888")
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIGS, f"fig_modelo_bloques.{ext}"))
    plt.close(fig)

    # --- F2: coeficientes con su IC
    if cf:
        c2 = [x for x in cf if x["predictor"] != "const"][::-1]
        fig, ax = plt.subplots(figsize=(6.4, 0.45 * len(c2) + 1.6))
        y = np.arange(len(c2))
        col = []
        for x_ in c2:
            b = next((b for b, vs in BLOQUES.items()
                      if x_["predictor"] in vs), None)
            col.append(COL_BLOQUE.get(b, "#888888"))
        # Una llamada por punto: `ecolor` acepta UN color, no una lista, y
        # pasarle una lista falla al dibujar y no al construir (el error sale
        # en savefig, lejos de aqui, que es lo que lo hace molesto de depurar).
        for i, x_ in enumerate(c2):
            ax.errorbar(x_["coef_C"], y[i],
                        xerr=[[x_["coef_C"] - x_["ic95_lo"]],
                              [x_["ic95_hi"] - x_["coef_C"]]],
                        fmt="none", ecolor=col[i], elinewidth=1.6, capsize=3)
        ax.scatter([x_["coef_C"] for x_ in c2], y, c=col, s=42,
                   edgecolor="#333", linewidth=.6, zorder=3)
        ax.axvline(0, color="#444", lw=.9, ls="--")
        ax.set_yticks(y)
        ax.set_yticklabels([x_["etiqueta"] for x_ in c2], fontsize=8)
        ax.set_xlabel("°C de SUHI por desviación típica del predictor")
        ax.set_title("Coeficientes del modelo conjunto (IC95 agrupado por año)")
        fig.text(.01, -.03, "Un intervalo que cruza el cero no es un efecto "
                 "pequeño: es un efecto que no se distingue de cero con los "
                 "años disponibles.", fontsize=6, color="#888888")
        for ext in ("png", "pdf"):
            fig.savefig(os.path.join(FIGS, f"fig_modelo_coeficientes.{ext}"))
        plt.close(fig)

    # --- F3: observado contra predicho, a escala anual
    an = dat.groupby("anio").suhi_an.mean().reset_index()
    an = an.merge(dat[["anio"] + todos].drop_duplicates("anio"), on="anio",
                  how="left").dropna()
    if len(an) > len(todos) + 4:
        rr = sm.OLS(an.suhi_an.to_numpy(float),
                    sm.add_constant(an[todos].to_numpy(float))).fit()
        fig, ax = plt.subplots(2, 1, figsize=(8.4, 5.4),
                               height_ratios=[2, 1], sharex=True)
        ax[0].plot(an.anio, an.suhi_an, "-o", ms=4, color="#222222",
                   label="observado")
        ax[0].plot(an.anio, rr.fittedvalues, "-s", ms=3.4, color="#0072B2",
                   label="modelo conjunto")
        ax[0].axhline(0, color="k", lw=.7)
        ax[0].set_ylabel("anomalía media de SUHI (°C)")
        ax[0].legend(frameon=False, fontsize=8)
        ax[0].set_title("El modelo conjunto frente a lo observado, año a año "
                        f"(R² aj. = {rr.rsquared_adj:.3f}, n = {len(an)})")
        ax[1].bar(an.anio, an.suhi_an - rr.fittedvalues, color="#999999")
        ax[1].axhline(0, color="k", lw=.7)
        ax[1].set_ylabel("residuo (°C)")
        ax[1].set_xlabel("año")
        fig.tight_layout()
        for ext in ("png", "pdf"):
            fig.savefig(os.path.join(FIGS, f"fig_modelo_anual.{ext}"))
        plt.close(fig)
    print(f"  figuras -> {FIGS}")


if __name__ == "__main__":
    sys.exit(main())
