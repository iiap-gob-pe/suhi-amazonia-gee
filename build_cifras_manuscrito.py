# -*- coding: utf-8 -*-
"""Las cifras del manuscrito, recalculadas desde los productos y no tecleadas.

Por que existe
--------------
El manuscrito del 17 de noviembre llevaba a mano las cifras de la tendencia por
era instrumental, del acoplamiento y del escalon de 2013. El 20 de noviembre se
corrigio el escalon de sensor del bosque de referencia y los productos se
regeneraron: la LST del impermeable en la era L5/L7 paso de +1.36 a +0.70
C/decada y la del bosque de +0.84 a +0.58. Una cifra tecleada no se enteró.

Este script deja el manuscrito atado a los productos: emite
`cifras_manuscrito.json` con todo lo que el texto afirma numericamente, y un
volcado legible para pegar en las tablas. Si un producto cambia, se vuelve a
correr y la discrepancia aparece sola.

Universo
--------
El universo lo fija `config.ciudades_estudio()` leyendo de disco que ciudades
tienen la serie HOMOGENEA de MapBiomas (1985-2025, sin salto de mascara).
Chachapoyas, Bagua Grande y Jaen NO son amazonicas por la definicion adoptada
(region natural Selva + categoria IGN) y desde el 2026-11-30 quedan fuera de
TODO: ni agregados, ni tablas, ni fila de contraste de nivel.

Uso
---
    python.exe build_cifras_manuscrito.py
    python.exe build_cifras_manuscrito.py --json  # solo el volcado JSON
"""
import argparse
import csv
import itertools
import json
import os
import sys

import numpy as np
from math import comb

import config
from mann_kendall_modificado import mann_kendall_mod

SERIE = "resumen_anual_mapbiomas.csv"
# Eras instrumentales del registro Landsat. El corte es el primer ano de L8.
ERAS = (("L5/L7", 1985, 2012), ("L8/L9", 2013, 2025))
# Ventanas simetricas de 8 anos a cada lado del corte, para medir el escalon.
ESCALON = ((2005, 2012), (2013, 2020))
UTFVI_DEGRADADAS = (4, 5, 6)


# --------------------------------------------------------------------------
# lectura

def _num(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if np.isfinite(x) else None


def serie_ciudad(ciudad):
    """Anios utiles de la serie homogenea, con el SUHI mediano y el p95."""
    fp = os.path.join(config.OUTPUT_DIR, ciudad, SERIE)
    if not os.path.exists(fp):
        return []
    out = []
    with open(fp, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("flag_calidad") not in config.FLAGS_UTILES:
                continue
            out.append({
                "anio": int(r["anio"]),
                "suhi": _num(r.get("SUHI_A_expansion_C")),
                "extremo": _num(r.get("SUHI_C_expansion_C")),
                "ref": _num(r.get("ref_bosque_LST_C")),
                "n_escenas": _num(r.get("n_escenas_landsat")),
                "cov_urb": _num(r.get("cobertura_urbano")),
                "cov_bos": _num(r.get("cobertura_bosque")),
            })
    return [x for x in out if x["suhi"] is not None]


def descomposicion_ciudad(ciudad):
    """Los dos terminos del indicador, ano por ano, en la serie homogenea."""
    fp = os.path.join(config.OUTPUT_DIR, ciudad, "descomposicion_suhi.csv")
    if not os.path.exists(fp):
        return []
    out = []
    with open(fp, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("serie") != "mapbiomas":
                continue
            out.append({"anio": int(r["anio"]),
                        "imp": _num(r.get("LST_impermeable_C")),
                        "bos": _num(r.get("LST_bosque_C")),
                        "suhi": _num(r.get("SUHI_C"))})
    return [x for x in out if x["imp"] is not None and x["bos"] is not None]


def categoria():
    fp = os.path.join(config.OUTPUT_DIR, "categoria_islas.csv")
    if not os.path.exists(fp):
        return {}
    with open(fp, newline="", encoding="utf-8") as fh:
        return {r["ciudad"]: r for r in csv.DictReader(fh)}


# --------------------------------------------------------------------------
# estadistica

def sen_decada(pares):
    """Pendiente de Sen en C/decada. None si no hay 8 anios, que es el minimo
    con el que el modulo de Mann-Kendall acepta estimar."""
    p = [(a, v) for a, v in pares if v is not None]
    if len(p) < 8:
        return None
    s = [(b[1] - a[1]) / (b[0] - a[0])
         for a, b in itertools.combinations(sorted(p), 2) if b[0] != a[0]]
    return float(np.median(s)) * 10.0 if s else None


def med(v):
    v = [x for x in v if x is not None and np.isfinite(x)]
    return float(np.median(v)) if v else None


def pearson(x, y):
    p = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if len(p) < 4:
        return None
    return float(np.corrcoef([a for a, _ in p], [b for _, b in p])[0, 1])


def spearman(x, y):
    """Rho de rangos: las fracciones UTFVI son ordinales por definicion."""
    p = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if len(p) < 4:
        return None
    def _r(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0] * len(v)
        for k, i in enumerate(o):
            r[i] = k
        return r
    ra, rb = _r([a for a, _ in p]), _r([b for _, b in p])
    m = len(p)
    dd = sum((ra[i] - rb[i]) ** 2 for i in range(m))
    return 1.0 - 6.0 * dd / (m * (m * m - 1))


# --------------------------------------------------------------------------
# bloques del manuscrito

def nivel(ciudades, cat):
    """Tabla 3: nivel multianual, exposicion al extremo y tendencia por ciudad."""
    filas = []
    for c in ciudades:
        s = serie_ciudad(c)
        if not s:
            continue
        aa = [x["anio"] for x in s]
        mk = mann_kendall_mod(aa, [x["suhi"] for x in s])
        suhi, ext = med([x["suhi"] for x in s]), med([x["extremo"] for x in s])
        # La brecha entre el percentil 95 y la mediana se agrega como mediana de
        # las DIFERENCIAS ANUALES EMPAREJADAS, no como diferencia de las dos
        # medianas multianuales: la mediana de diferencias no es la diferencia de
        # medianas, y aqui ademas ambos terminos son excesos sobre la misma
        # referencia, de modo que la resta anual la cancela y la resta de
        # medianas no. Corregido el 2026-12-01 tras la revision externa; la
        # version anterior daba 4,13 C de mediana entre ciudades y esta da 4,11,
        # con cambios de hasta 0,33 C por ciudad.
        pares = [x["extremo"] - x["suhi"] for x in s
                 if x["extremo"] is not None and x["suhi"] is not None]
        filas.append({
            "ciudad": c,
            "subregion": config.CITY_SUBREGION.get(c, config.DEFAULT_SUBREGION),
            "n_anios": len(s), "anio_ini": min(aa), "anio_fin": max(aa),
            "suhi_med_C": suhi,
            "extremo_p95_med_C": ext,
            "brecha_C": med(pares),
            "ref_bosque_C": med([x["ref"] for x in s]),
            "sen_C_decada": (mk or {}).get("sen_C_decada"),
            "p_hr": (mk or {}).get("p_hr"),
            "clase_intensidad": (cat.get(c) or {}).get("clase_intensidad_etq"),
            "utfvi_sin_degradar": _sin_degradar(c, aa),
        })
    filas.sort(key=lambda r: -(r["suhi_med_C"] or -99))
    return filas


_UTFVI_ANUAL = None


def _utfvi_anual():
    """Fraccion CONJUNTA anual en clases UTFVI 1-3, por ciudad y ano.

    Hasta el 2026-12-01 esta fraccion se obtenia sumando `utfvi_imp_c1`, `c2` y
    `c3` de `categoria_islas.csv`, que son medianas temporales POR CLASE. La suma
    de medianas no es la mediana de la suma: cada clase alcanza su mediana en
    anos distintos, de modo que la suma podia incluso pasar de uno. Se calcula
    ahora la fraccion conjunta de cada ano desde `categoria_islas_utfvi.csv` -las
    seis clases son exhaustivas y comparten el denominador `px_imp`- y solo
    despues se toma la mediana entre anos. Lo advirtio la revision externa del
    2026-12-01.
    """
    global _UTFVI_ANUAL
    if _UTFVI_ANUAL is not None:
        return _UTFVI_ANUAL
    _UTFVI_ANUAL = {}
    fp = os.path.join(config.OUTPUT_DIR, "categoria_islas_utfvi.csv")
    if not os.path.exists(fp):
        return _UTFVI_ANUAL
    with open(fp, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            v = [_num(r.get("imp_c%d" % i)) for i in (1, 2, 3)]
            if any(x is None for x in v) or not _num(r.get("px_imp")):
                continue
            _UTFVI_ANUAL.setdefault(r["ciudad"], {})[int(r["anio"])] = sum(v)
    return _UTFVI_ANUAL


def _sin_degradar(ciudad, anios):
    """Mediana entre anos de la fraccion conjunta en clases UTFVI 1-3."""
    por_anio = _utfvi_anual().get(ciudad) or {}
    v = [por_anio[a] for a in anios if a in por_anio]
    return med(v) if v else None


def utfvi_variantes(ciudades, filas):
    """3.6: las dos referencias posibles del UTFVI, medidas sobre los mismos pixeles.

    La del AOI es la de Zhang et al. (2006), que es lo que hay en los rasteres
    publicados. La urbana restringe la media al dominio impermeable, siguiendo a
    Sakretz et al. (2026) y a Sobrino e Irakulis (2020), que la adoptan
    justamente para que el entorno rural no empuje toda la mancha a las clases
    desfavorables. Las produce `build_utfvi_urbano.py`.

    `coincide_raster` es el control de que el camino local reproduce el producto
    de GEE; si deja de salir ~1 nada de este bloque es creible.
    """
    fp = os.path.join(config.OUTPUT_DIR, "utfvi_urbano_multiciudad.csv")
    if not os.path.exists(fp):
        return None
    est = set(ciudades)
    por, ctrl = {}, []
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["ciudad"] not in est:
                continue
            if r.get("coincide_raster"):
                ctrl.append(float(r["coincide_raster"]))
            fila = {}
            for pre in ("aoi", "urb"):
                v = [_num(r.get("%s_c%d" % (pre, c))) for c in (1, 2, 3)]
                fila[pre] = 100.0 * sum(v) if None not in v else None
            por.setdefault(r["ciudad"], []).append(fila)
    if not por:
        return None

    cs = sorted(por)
    aoi = [med([f["aoi"] for f in por[c]]) for c in cs]
    urb = [med([f["urb"] for f in por[c]]) for c in cs]
    brecha = {f["ciudad"]: f.get("brecha_C") for f in filas}
    suhi = {f["ciudad"]: f.get("suhi_med_C") for f in filas}
    bre = [brecha.get(c) for c in cs]
    niv = [suhi.get(c) for c in cs]

    def resumen(v):
        w = [x for x in v if x is not None]
        return {"mediana_pct": med(w), "min_pct": min(w), "max_pct": max(w),
                "desv_pct": float(np.std(w)), "n_bajo_10pct": sum(1 for x in w if x < 10)}

    return {
        "n_ciudades": len(cs), "ciudades": cs,
        "control_raster": {"n": len(ctrl), "min": min(ctrl) if ctrl else None,
                           "mediana": med(ctrl)},
        "ref_aoi": resumen(aoi),
        "ref_urbana": resumen(urb),
        "rho_entre_variantes": spearman(aoi, urb),
        "rho_aoi_brecha": spearman(aoi, bre),
        "rho_urbana_brecha": spearman(urb, bre),
        # Cada variante reexpresa una cantidad que ya se reporta en grados: la
        # del AOI sigue al NIVEL de la SUHI y la urbana a la AMPLITUD interna.
        "rho_aoi_suhi": spearman(aoi, niv),
        "rho_urbana_suhi": spearman(urb, niv),
    }


def por_era(ciudades):
    """Tabla 6: descomposicion de la tendencia por era instrumental."""
    out = {}
    for etq, a0, a1 in ERAS:
        por = {}
        for c in ciudades:
            d = [x for x in descomposicion_ciudad(c) if a0 <= x["anio"] <= a1]
            if not d:
                continue
            por[c] = {
                "imp": sen_decada([(x["anio"], x["imp"]) for x in d]),
                "bos": sen_decada([(x["anio"], x["bos"]) for x in d]),
                "suhi": sen_decada([(x["anio"], x["suhi"]) for x in d]),
                "n": len(d),
            }
        v = [x for x in por.values()
             if all(x[k] is not None for k in ("imp", "bos", "suhi"))]
        imp, bos = med([x["imp"] for x in v]), med([x["bos"] for x in v])
        out[etq] = {
            "periodo": [a0, a1], "n_ciudades": len(v),
            "LST_impermeable": imp, "LST_bosque": bos,
            "SUHI": med([x["suhi"] for x in v]),
            # El cociente de las medianas; NO es la amplificacion.
            "bosque_sobre_impermeable": (bos / imp) if (imp and abs(imp) > 1e-6) else None,
            # La amplificacion es la mediana de los cocientes por ciudad.
            "amplificacion": med([x["imp"] / x["bos"] for x in v
                                  if x["bos"] and abs(x["bos"]) > 1e-6]),
            # El acoplamiento es ENTRE ciudades, de sus dos pendientes.
            "acoplamiento_r": pearson([x["imp"] for x in v], [x["bos"] for x in v]),
            "suhi_al_alza": sum(1 for x in v if x["suhi"] > 0),
            "por_ciudad": por,
        }
    return out


def escalon(ciudades):
    """El artefacto (i): un cambio de nivel que la diferencia cancela."""
    (a0, a1), (b0, b1) = ESCALON
    d = {"ventanas": [[a0, a1], [b0, b1]]}
    for k in ("imp", "bos", "suhi"):
        antes, despues = [], []
        for c in ciudades:
            f = descomposicion_ciudad(c)
            x = med([r[k] for r in f if a0 <= r["anio"] <= a1])
            y = med([r[k] for r in f if b0 <= r["anio"] <= b1])
            if x is not None and y is not None:
                antes.append(x)
                despues.append(y)
        d[k] = {"antes": med(antes), "despues": med(despues), "n": len(antes),
                "salto_C": (med(despues) - med(antes))
                if (antes and despues) else None}
    return d


def escalon_regresion(ciudades, corte=2013):
    """El escalon separado de la tendencia, que es lo que la diferencia de dos
    ventanas no sabe hacer.

    Comparar 2005-2012 con 2013-2020 mide el salto MAS ocho anios de tendencia
    real, y las dos cosas quedan sumadas. Un modelo

        LST = a + b*(anio - corte) + c*1{anio >= corte}

    las separa: `b` es la tendencia y `c` el cambio de nivel en el corte. Se
    ajusta ciudad por ciudad y se reporta la mediana de los `c`, porque el
    salto instrumental es comun a todas y su mediana es el estimador robusto.
    """
    out = {"corte": corte, "modelo": "LST = a + b*(anio-corte) + c*1{anio>=corte}"}
    for k, etq in (("imp", "LST_impermeable"), ("bos", "LST_bosque"),
                   ("suhi", "SUHI")):
        saltos, pend = [], []
        for c in ciudades:
            f = [r for r in descomposicion_ciudad(c) if r[k] is not None]
            aa = np.array([r["anio"] for r in f], float)
            yy = np.array([r[k] for r in f], float)
            # Hacen falta anios a los dos lados del corte, y margen sobre los
            # tres parametros del modelo.
            if (aa < corte).sum() < 5 or (aa >= corte).sum() < 5:
                continue
            X = np.column_stack([np.ones_like(aa), aa - corte,
                                 (aa >= corte).astype(float)])
            try:
                beta, *_ = np.linalg.lstsq(X, yy, rcond=None)
            except np.linalg.LinAlgError:
                continue
            pend.append(float(beta[1]) * 10.0)
            saltos.append(float(beta[2]))
        out[etq] = {"salto_C": med(saltos), "tendencia_C_decada": med(pend),
                    "n_ciudades": len(saltos)}
    return out


def _p_signos(neg, n):
    """Prueba de signos bilateral exacta. Un salto INSTRUMENTAL tiene que ser
    comun a todas las ciudades, asi que la coincidencia de signo entre ellas es
    el contraste con potencia; el error tipico ciudad a ciudad no la tiene,
    porque el ruido interanual (sigma ~ 1.2 C) se come un salto de 0.4 C."""
    k = min(neg, n - neg)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2.0 ** n)


def escalon_placebo(ciudades, cortes=range(2000, 2021), hipotesis=2013):
    """El contraste que decide si el salto es DEL ano hipotetizado.

    Ajustar el salto en 2013 y encontrarlo no prueba nada por si solo: hay que
    comprobar que no sale igual poniendo el corte en cualquier otro ano. Los
    demas anios son los PLACEBOS. El ano hipotetizado esta preespecificado por
    la transicion Landsat 7 -> 8, de modo que su p no necesita correccion por
    multiplicidad; los placebos si, y se declaran como exploratorios.
    """
    out = {"hipotesis": hipotesis,
           "nota": ("el ano de hipotesis esta preespecificado (transicion "
                    "Landsat 7 -> 8); los demas cortes son placebos y "
                    "cualquier hallazgo en ellos es exploratorio, con 21 "
                    "contrastes"),
           "series": {}}
    for k, etq in (("imp", "LST_impermeable"), ("bos", "LST_bosque"),
                   ("suhi", "SUHI")):
        dat = {}
        for c in ciudades:
            f = [r for r in descomposicion_ciudad(c) if r[k] is not None]
            dat[c] = (np.array([r["anio"] for r in f], float),
                      np.array([r[k] for r in f], float))
        perfil = []
        for corte in cortes:
            sal = []
            for aa, yy in dat.values():
                if (aa < corte).sum() < 5 or (aa >= corte).sum() < 5:
                    continue
                X = np.column_stack([np.ones_like(aa), aa - corte,
                                     (aa >= corte).astype(float)])
                try:
                    b, *_ = np.linalg.lstsq(X, yy, rcond=None)
                except np.linalg.LinAlgError:
                    continue
                sal.append(float(b[2]))
            if len(sal) < 10:
                continue
            neg = sum(1 for x in sal if x < 0)
            perfil.append({"corte": int(corte), "salto_mediano_C": med(sal),
                           "n": len(sal), "negativos": neg,
                           "p_signos": _p_signos(neg, len(sal))})
        sig = [p for p in perfil if p["p_signos"] < 0.05]
        out["series"][etq] = {
            "perfil": perfil,
            "en_hipotesis": next((p for p in perfil
                                  if p["corte"] == hipotesis), None),
            "cortes_con_signo_consistente": [p["corte"] for p in sig],
        }
    return out


def area_ciudad(ciudad):
    """Areas de cobertura en hectareas, por anio. Fuente distinta del resumen
    anual: `drivers_cobertura.csv`, generado aparte."""
    fp = os.path.join(config.OUTPUT_DIR, ciudad, "drivers_cobertura.csv")
    if not os.path.exists(fp):
        return {}
    out = {}
    with open(fp, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out[int(r["anio"])] = {k: _num(r.get(k)) for k in
                                   ("impermeable_ha", "bosque_ha",
                                    "deforestacion_acum_ha", "aoi_ha")}
    return out


def cobertura(ciudades):
    """Las hipotesis de cobertura, contrastadas contra la tendencia del SUHI.

    La variable dependiente es la pendiente de Sen del SUHI sobre la serie
    completa, una por ciudad, y los predictores se calculan entre el primer y
    el ultimo anio utiles de cada una. Con n = 12 ciudades, un R2 de regresion
    simple tiene un intervalo muy ancho: se reporta junto al n y no se
    interpreta como cuantificacion del efecto.
    """
    datos = {}
    for c in ciudades:
        s = serie_ciudad(c)
        # OJO: `cobertura_urbano` del resumen anual es la COBERTURA del
        # compuesto (fraccion de la mascara con dato valido), no el area. El
        # area esta en drivers_cobertura.csv, en hectareas.
        ar = area_ciudad(c)
        u = [(a_, v["impermeable_ha"]) for a_, v in sorted(ar.items())
             if v.get("impermeable_ha") is not None]
        b = [(a_, v["bosque_ha"]) for a_, v in sorted(ar.items())
             if v.get("bosque_ha") is not None]
        if len(s) < 8 or len(u) < 8:
            continue
        aa = [x["anio"] for x in s]
        mk = mann_kendall_mod(aa, [x["suhi"] for x in s])
        u.sort(); b.sort()
        datos[c] = {
            "sen_suhi": (mk or {}).get("sen_C_decada"),
            # factor de crecimiento del area impermeable, ultimo / primero
            "factor_urb": (u[-1][1] / u[0][1]) if u[0][1] else None,
            # cambio por decada de cada cobertura, en puntos de fraccion
            "sen_urb": sen_decada(u),
            "sen_bos": sen_decada(b),
            "perdida_bosque_ha": (b[0][1] - b[-1][1]) if b else None,
        "impermeable_ha_ini": u[0][1], "impermeable_ha_fin": u[-1][1],
        }
    def r2(key):
        p = [(d[key], d["sen_suhi"]) for d in datos.values()
             if d.get(key) is not None and d.get("sen_suhi") is not None]
        if len(p) < 5:
            return None
        x = np.array([a for a, _ in p]); y = np.array([b for _, b in p])
        r = np.corrcoef(x, y)[0, 1]
        return {"R2": float(r ** 2), "r": float(r), "n": len(p)}
    muestra = os.path.join(config.OUTPUT_DIR, (ciudades or ["pucallpa"])[0],
                           "drivers_cobertura.csv")
    sello = (__import__("datetime").datetime.fromtimestamp(
        os.path.getmtime(muestra)).strftime("%Y-%m-%d")
        if os.path.exists(muestra) else None)
    fac = [d["factor_urb"] for d in datos.values() if d["factor_urb"]]
    return {
        "n_ciudades": len(datos),
        "fuente": "drivers_cobertura.csv",
        "fuente_fecha": sello,
        # Regenerada el 2026-11-27 para las 31 ciudades bajo MapBiomas C4, la
        # misma coleccion que la serie de LST. Antes de esa fecha la cobertura
        # era C3 y la LST C4, y los R2 de abajo mezclaban dos colecciones.
        "coleccion": "mapbiomas_c4",
        "factor_urb_min": min(fac) if fac else None,
        "factor_urb_max": max(fac) if fac else None,
        "factor_urb_mediano": med(fac),
        "hipotesis": {
            "crecimiento_area_impermeable": r2("factor_urb"),
            "cambio_decenal_area_impermeable": r2("sen_urb"),
            "cambio_decenal_area_bosque": r2("sen_bos"),
            "perdida_acumulada_de_bosque": r2("perdida_bosque_ha"),
        },
        "por_ciudad": datos,
    }


def bloque_minimo(tau_C_anio):
    """Longitud minima de bloque detectable, ecuacion (2) del manuscrito.

    Un bloque de B anios tiene error tipico sigma/raiz(B) y la diferencia entre
    dos bloques consecutivos sigma*raiz(2/B). Exigiendo que esa diferencia
    iguale la senal acumulada tau*B sale B = (sigma*raiz(2)/|tau|)^(2/3). El
    sigma se mide, no se supone: sale del ruido interanual de cada serie.
    """
    fp = os.path.join(config.OUTPUT_DIR, "ruido_landsat_modis.csv")
    if not os.path.exists(fp) or not tau_C_anio:
        return None
    sig = {"landsat": [], "modis": []}
    with open(fp, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            for k in sig:
                v = _num(r.get("%s_ruido_C" % k))
                if v is not None:
                    sig[k].append(v)
    out = {"tau_C_anio": tau_C_anio,
           "formula": "B = (sigma*sqrt(2)/|tau|)^(2/3)"}
    for k, v in sig.items():
        sm = med(v)
        if sm is None:
            continue
        out[k] = {"sigma_C": sm, "n_ciudades": len(v),
                  "B_anios": float((sm * 2 ** 0.5 / abs(tau_C_anio)) ** (2.0 / 3.0))}
    return out


def exposicion(filas):
    """Lo que el nivel mediano esconde: la cola caliente del propio tejido."""
    am = list(filas)
    br = [f["brecha_C"] for f in am if f["brecha_C"] is not None]
    peor = max(am, key=lambda f: f["extremo_p95_med_C"] or -99) if am else None
    sd = [(f["ciudad"], f["utfvi_sin_degradar"]) for f in am
          if f["utfvi_sin_degradar"] is not None]
    return {
        "brecha_mediana_C": med(br),
        "brecha_min_C": min(br) if br else None,
        "brecha_max_C": max(br) if br else None,
        "extremo_max": {"ciudad": peor["ciudad"],
                        "extremo_C": peor["extremo_p95_med_C"],
                        "mediana_C": peor["suhi_med_C"]} if peor else None,
        "sin_degradar_min": min(sd, key=lambda t: t[1]) if sd else None,
        "sin_degradar_max": max(sd, key=lambda t: t[1]) if sd else None,
        "n_sin_degradar_bajo_10pct": sum(1 for _, v in sd if v < 0.10),
    }


def tendencia_global(filas):
    am = list(filas)
    sig = [f for f in am if f["p_hr"] is not None and f["p_hr"] < 0.05]
    return {
        "n_ciudades": len(am),
        "sen_mediana_C_decada": med([f["sen_C_decada"] for f in am]),
        "al_alza": sum(1 for f in am
                       if f["sen_C_decada"] is not None and f["sen_C_decada"] > 0),
        "significativas_hr": len(sig),
        "ciudades_significativas": [f["ciudad"] for f in sig],
        "nota": ("Mann-Kendall modificado por autocorrelacion (Hamed y Rao, 1998), "
                 "variante hr_rango sobre la serie compactada."),
    }


# --------------------------------------------------------------------------
# pisos altitudinales (seccion 3.10)

PISO_COTA_M = 400.0   # piso de la Selva Alta (Rupa Rupa) en Pulgar Vidal (1941)


def _daynight():
    """Lee `resumen_daynight_multiciudad.csv`: elevacion, 1 km y noche por ciudad.

    Es el unico producto que reune la elevacion mediana del AOI con el soporte
    de 1 km y el nivel nocturno, asi que la seccion de pisos lo toma de ahi en
    vez de releer treinta reportes de calidad.
    """
    fp = os.path.join(config.OUTPUT_DIR, "resumen_daynight_multiciudad.csv")
    d = {}
    if not os.path.isfile(fp):
        return d
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d[(r.get("ciudad") or "").strip()] = r
    return d


def _mannwhitney(a, b):
    """U de Mann-Whitney bilateral. None si scipy no esta o falta muestra.

    scipy se importa aqui y no arriba porque el resto del script no lo necesita
    y el entorno de GEE no siempre lo trae.
    """
    a = [x for x in a if x is not None and np.isfinite(x)]
    b = [x for x in b if x is not None and np.isfinite(x)]
    if len(a) < 3 or len(b) < 3:
        return None
    try:
        from scipy.stats import mannwhitneyu
    except Exception:
        return None
    u, p = mannwhitneyu(a, b, alternative="two-sided")
    return {"U": float(u), "p": float(p), "n_a": len(a), "n_b": len(b)}


def pisos_altitudinales(filas):
    """Seccion 3.10: Selva Baja frente a Selva Alta, con la cota de 400 m.

    El corte NO es un cuantil de la muestra sino la cota con la que Pulgar Vidal
    (1941) separa Omagua (Selva Baja, hasta ~400 m) de Rupa Rupa (Selva Alta,
    400-1000 m). Sobre estas ciudades cae en un hueco vacio del histograma de
    elevaciones, de modo que ninguna ciudad queda a un lado por decimas.

    Se compara lo que la seccion afirma: el nivel de la SUHI, la temperatura del
    bosque de referencia, la brecha al extremo, la tendencia y el soporte de
    observacion (longitud de serie, celdas de 1 km y nivel nocturno). El
    contraste entre grupos es una U de Mann-Whitney bilateral, que no supone
    normalidad ni igualdad de varianzas y aguanta n = 11.
    """
    dn = _daynight()
    g = {"selva_baja": [], "selva_alta": [], "sin_elevacion": []}
    for f0 in filas:
        r = dn.get(f0["ciudad"]) or {}
        e = _num(r.get("elev_m"))
        f = dict(f0)
        f["elev_m"] = e
        f["dia_modis1km_C"] = _num(r.get("dia_modis1km"))
        f["noche_eco_C"] = _num(r.get("noche_ecostress70m"))
        f["px1km_urb"] = _num(r.get("px1km_urb"))
        f["px1km_bos"] = _num(r.get("px1km_bos"))
        if e is None:
            g["sin_elevacion"].append(f)
        elif e < PISO_COTA_M:
            g["selva_baja"].append(f)
        else:
            g["selva_alta"].append(f)

    def resumen(fs):
        if not fs:
            return None
        sen = [x["sen_C_decada"] for x in fs if x["sen_C_decada"] is not None]
        # El producto de 1 km necesita LAS DOS caras: celdas urbanas y
        # celdas de bosque de referencia. Hasta el 2026-12-10 esto contaba
        # solo las urbanas, y con la referencia MapBiomas estricta el cuello
        # de botella es el bosque, no el tejido.
        px = [min(x["px1km_urb"], x["px1km_bos"]) for x in fs
              if x["px1km_urb"] is not None and x["px1km_bos"] is not None]
        return {
            "n_ciudades": len(fs),
            "ciudades": [x["ciudad"] for x in fs],
            "elev_mediana_m": med([x["elev_m"] for x in fs]),
            "elev_min_m": min(x["elev_m"] for x in fs),
            "elev_max_m": max(x["elev_m"] for x in fs),
            "suhi_mediana_C": med([x["suhi_med_C"] for x in fs]),
            "suhi_min_C": min(x["suhi_med_C"] for x in fs),
            "suhi_max_C": max(x["suhi_med_C"] for x in fs),
            "ref_bosque_mediana_C": med([x["ref_bosque_C"] for x in fs]),
            "brecha_mediana_C": med([x["brecha_C"] for x in fs]),
            "extremo_p95_mediano_C": med([x["extremo_p95_med_C"] for x in fs]),
            "sen_mediana_C_decada": med(sen),
            "al_alza": sum(1 for v in sen if v > 0),
            "con_sen": len(sen),
            "significativas_hr": sum(1 for x in fs if x["p_hr"] is not None
                                     and x["p_hr"] < 0.05),
            "n_anios_mediana": med([x["n_anios"] for x in fs]),
            "n_anios_min": min(x["n_anios"] for x in fs),
            "dia_modis1km_mediana_C": med([x["dia_modis1km_C"] for x in fs]),
            "noche_eco_mediana_C": med([x["noche_eco_C"] for x in fs]),
            "con_1km": sum(1 for v in px if v >= config.MIN_PX_1KM),
            "con_px1km": len(px),
        }

    baja, alta = g["selva_baja"], g["selva_alta"]
    ev = sorted(x["elev_m"] for x in baja + alta)
    hueco = None
    if baja and alta:
        lo = max(x["elev_m"] for x in baja)
        hi = min(x["elev_m"] for x in alta)
        hueco = {"ultima_baja_m": lo, "primera_alta_m": hi,
                 "amplitud_m": hi - lo,
                 "ciudad_ultima_baja": max(baja, key=lambda x: x["elev_m"])["ciudad"],
                 "ciudad_primera_alta": min(alta, key=lambda x: x["elev_m"])["ciudad"]}
    return {
        "cota_m": PISO_COTA_M,
        "criterio": ("piso de la Selva Alta (Rupa Rupa) en Pulgar Vidal (1941), "
                     "aplicado a la elevacion mediana del AOI; no es un cuantil "
                     "de la muestra"),
        "elevaciones_ordenadas_m": ev,
        "hueco_en_la_cota": hueco,
        "sobre_1000_m": sorted(
            [(x["ciudad"], x["elev_m"]) for x in alta if x["elev_m"] > 1000.0],
            key=lambda t: -t[1]),
        "selva_baja": resumen(baja),
        "selva_alta": resumen(alta),
        "sin_elevacion": [x["ciudad"] for x in g["sin_elevacion"]],
        "contraste": {
            "suhi": _mannwhitney([x["suhi_med_C"] for x in baja],
                                 [x["suhi_med_C"] for x in alta]),
            "ref_bosque": _mannwhitney([x["ref_bosque_C"] for x in baja],
                                       [x["ref_bosque_C"] for x in alta]),
            "brecha": _mannwhitney([x["brecha_C"] for x in baja],
                                   [x["brecha_C"] for x in alta]),
            "sen": _mannwhitney([x["sen_C_decada"] for x in baja],
                                [x["sen_C_decada"] for x in alta]),
            "n_anios": _mannwhitney([x["n_anios"] for x in baja],
                                    [x["n_anios"] for x in alta]),
            "noche_eco": _mannwhitney([x["noche_eco_C"] for x in baja],
                                      [x["noche_eco_C"] for x in alta]),
            "nota": ("U de Mann-Whitney bilateral; None donde no hay tres "
                     "valores por grupo o scipy no esta disponible"),
        },
    }


# --------------------------------------------------------------------------

def volcado(d):
    L = []
    w = L.append
    w("CIFRAS DEL MANUSCRITO  (serie homogenea MapBiomas, %s)" % SERIE)
    w("universo: %d ciudades amazonicas (las no amazonicas quedan fuera)"
      % d["universo"]["n_amazonicas"])
    w("")
    w("--- Tabla 3: nivel, exposicion y tendencia por ciudad")
    w("%-18s %-20s %4s %7s %8s %7s %9s %8s %8s"
      % ("ciudad", "subregion", "n", "SUHI", "p95", "brecha", "sen/dec", "p_HR", "sinDeg"))
    for f in d["nivel"]:
        # OJO: un producto AUSENTE no es un cero. `utfvi_sin_degradar` solo
        # existe donde se corrio build_categoria_islas.py, y escribir 0.0 %
        # ahi equivale a declarar saturacion total del UTFVI donde no hay
        # medida. Se imprime "s/d" y las cifras agregadas ya lo excluyen.
        sd = f["utfvi_sin_degradar"]
        sd_txt = "%7.1f%%" % (100 * sd) if sd is not None else "    s/d"
        w("%-18s %-20s %4d %7.2f %8.2f %7.2f %+9.3f %8.4f %s%s"
          % (f["ciudad"], f["subregion"], f["n_anios"], f["suhi_med_C"] or 0,
             f["extremo_p95_med_C"] or 0, f["brecha_C"] or 0,
             f["sen_C_decada"] or 0, f["p_hr"] if f["p_hr"] is not None else 9,
             sd_txt, ""))
    g = d["tendencia"]
    w("")
    w("--- Tendencia sobre la serie completa (%d ciudades amazonicas)" % g["n_ciudades"])
    w("    mediana %+.3f C/decada | al alza %d/%d | significativas (MK mod.) %d/%d"
      % (g["sen_mediana_C_decada"], g["al_alza"], g["n_ciudades"],
         g["significativas_hr"], g["n_ciudades"]))
    w("    significativas: %s" % ", ".join(g["ciudades_significativas"]))
    w("")
    w("--- Tabla 6: descomposicion por era instrumental")
    for etq, e in d["eras"].items():
        w("  %s (%d-%d, n=%d ciudades)" % (etq, e["periodo"][0], e["periodo"][1],
                                           e["n_ciudades"]))
        w("     LST impermeable %+.2f | LST bosque %+.2f | SUHI %+.2f C/decada"
          % (e["LST_impermeable"], e["LST_bosque"], e["SUHI"]))
        w("     bosque/impermeable %.0f %% | amplificacion %.2f | acoplamiento r=%.3f"
          " | al alza %d/%d"
          % (100 * e["bosque_sobre_impermeable"], e["amplificacion"],
             e["acoplamiento_r"], e["suhi_al_alza"], e["n_ciudades"]))
    es = d["escalon"]
    w("")
    w("--- Escalon de 2013 (%s frente a %s)"
      % tuple("%d-%d" % tuple(v) for v in es["ventanas"]))
    for k, etq in (("imp", "LST impermeable"), ("bos", "LST bosque"), ("suhi", "SUHI")):
        w("     %-16s %+.2f C  (%.2f -> %.2f, n=%d)"
          % (etq, es[k]["salto_C"], es[k]["antes"], es[k]["despues"], es[k]["n"]))
    er = d["escalon_regresion"]
    w("")
    w("--- Escalon separado de la tendencia (%s)" % er["modelo"])
    for k, etq in (("LST_impermeable", "LST impermeable"),
                   ("LST_bosque", "LST bosque"), ("SUHI", "SUHI")):
        w("     %-16s salto %+.2f C | tendencia %+.2f C/decada (n=%d)"
          % (etq, er[k]["salto_C"], er[k]["tendencia_C_decada"], er[k]["n_ciudades"]))
    pl = d["escalon_placebo"]
    w("")
    w("--- Prueba placebo del ano del salto (signo comun entre ciudades)")
    for etq, v in pl["series"].items():
        h = v["en_hipotesis"]
        w("     %-16s en %d: %+.2f C, %d/%d negativos, p=%.4f%s"
          % (etq, pl["hipotesis"], h["salto_mediano_C"], h["negativos"], h["n"],
             h["p_signos"], "  <== consistente" if h["p_signos"] < 0.05 else ""))
        w("     %-16s cortes con signo consistente: %s"
          % ("", ", ".join(str(c) for c in v["cortes_con_signo_consistente"]) or "ninguno"))
    co = d["cobertura"]
    w("")
    w("--- Hipotesis de cobertura (n = %d ciudades); area impermeable x%.1f a x%.1f"
      % (co["n_ciudades"], co["factor_urb_min"], co["factor_urb_max"]))
    for k, v in co["hipotesis"].items():
        if v:
            w("     %-34s R2 = %.3f (r = %+.3f, n = %d)" % (k, v["R2"], v["r"], v["n"]))
    bm = d.get("bloque_minimo") or {}
    if bm:
        w("")
        w("--- Longitud minima de bloque (%s), con tau = %+.4f C/anio"
          % (bm["formula"], bm["tau_C_anio"]))
        for k in ("landsat", "modis"):
            if k in bm:
                w("     %-10s sigma = %.3f C (n=%d) -> B = %.1f anios"
                  % (k, bm[k]["sigma_C"], bm[k]["n_ciudades"], bm[k]["B_anios"]))
    pa = d.get("pisos_altitudinales") or {}
    if pa.get("selva_baja") and pa.get("selva_alta"):
        w("")
        w("--- Pisos altitudinales: Selva Baja frente a Selva Alta (cota %d m)"
          % pa["cota_m"])
        h = pa["hueco_en_la_cota"]
        if h:
            w("     el corte cae en un hueco de %d m: %s %d m frente a %s %d m"
              % (h["amplitud_m"], h["ciudad_ultima_baja"], h["ultima_baja_m"],
                 h["ciudad_primera_alta"], h["primera_alta_m"]))
        for k, etq in (("selva_baja", "Selva Baja"), ("selva_alta", "Selva Alta")):
            v = pa[k]
            w("  %s (n = %d, %d a %d m)"
              % (etq, v["n_ciudades"], v["elev_min_m"], v["elev_max_m"]))
            w("     SUHI %.2f C (%.2f a %.2f) | bosque %.2f C | brecha %.2f C"
              % (v["suhi_mediana_C"], v["suhi_min_C"], v["suhi_max_C"],
                 v["ref_bosque_mediana_C"], v["brecha_mediana_C"]))
            w("     sen %+.3f C/decada | al alza %d/%d | significativas %d"
              % (v["sen_mediana_C_decada"], v["al_alza"], v["con_sen"],
                 v["significativas_hr"]))
            w("     soporte: serie %d anios (minimo %d) | %d/%d resuelven 1 km"
              % (v["n_anios_mediana"], v["n_anios_min"], v["con_1km"],
                 v["con_px1km"]))
            w("     1 km diurno %s | noche ECOSTRESS %s"
              % ("%+.2f C" % v["dia_modis1km_mediana_C"]
                 if v["dia_modis1km_mediana_C"] is not None else "s/d",
                 "%+.2f C" % v["noche_eco_mediana_C"]
                 if v["noche_eco_mediana_C"] is not None else "s/d"))
        w("     contraste (U de Mann-Whitney bilateral):")
        for k in ("suhi", "ref_bosque", "brecha", "sen", "n_anios", "noche_eco"):
            u = pa["contraste"].get(k)
            w("       %-12s %s" % (k, "U = %.1f, p = %.4f" % (u["U"], u["p"])
                                   if u else "s/d"))
        if pa["sobre_1000_m"]:
            w("     por encima de los 1 000 m (fuera del techo de Rupa Rupa): %s"
              % ", ".join("%s %d" % (c, e) for c, e in pa["sobre_1000_m"]))
    x = d["exposicion"]
    w("")
    w("--- Exposicion al extremo (lo que el nivel mediano esconde)")
    w("     brecha p95 - mediana: %.2f C mediana (%.2f a %.2f)"
      % (x["brecha_mediana_C"], x["brecha_min_C"], x["brecha_max_C"]))
    w("     maximo: %s, p95 %.2f C sobre el bosque frente a %.2f de mediana"
      % (x["extremo_max"]["ciudad"], x["extremo_max"]["extremo_C"],
         x["extremo_max"]["mediana_C"]))
    w("     tejido sin degradar (UTFVI 1-3): de %.1f %% (%s) a %.1f %% (%s);"
      " por debajo del 10 %% en %d ciudades"
      % (100 * x["sin_degradar_min"][1], x["sin_degradar_min"][0],
         100 * x["sin_degradar_max"][1], x["sin_degradar_max"][0],
         x["n_sin_degradar_bajo_10pct"]))
    return "\n".join(L)


def focos_persistentes(analizadas):
    """Seccion 3.11 y Tabla 9: persistencia de los focos intraurbanos.

    Lee el agregado de build_focos_persistentes.py. Exige las ciudades del
    universo medido, ni una mas ni una menos: un agregado viejo falla aqui y no
    en el texto.
    """
    fp = os.path.join(config.OUTPUT_DIR, "focos_persistentes_multiciudad.csv")
    with open(fp, newline="", encoding="utf-8") as fh:
        fs = [r for r in csv.DictReader(fh) if r["estado"] == "ok"]
    if sorted(r["ciudad"] for r in fs) != list(analizadas):
        raise ValueError("focos_persistentes_multiciudad.csv no cubre el "
                         "universo medido: rehacer build_focos_persistentes.py")
    out = {"n_ciudades": len(fs), "metricas": {}}
    for k in fs[0]:
        v = [(_num(r[k]), r["ciudad"]) for r in fs]
        if k in ("ciudad", "estado") or any(x is None for x, _ in v):
            continue
        out["metricas"][k] = {
            "mediana": float(np.median([x for x, _ in v])),
            "min": min(v)[0], "ciudad_min": min(v)[1],
            "max": max(v)[0], "ciudad_max": max(v)[1]}
    out["n_deriva_positiva"] = sum(float(r["deriva_cero_C"]) > 0 for r in fs)

    def rangos(k):
        x = np.array([float(r[k]) for r in fs])
        return np.array([(x < a).sum() + ((x == a).sum() + 1) / 2 for a in x])
    base = rangos("frac_foco_persistente")
    # Definiciones vecinas (un paso en umbral o en frecuencia) y la mas lejana.
    out["spearman_con_definicion"] = {
        k: float(np.corrcoef(base, rangos(k))[0, 1])
        for k in fs[0] if k.startswith("foco_u")}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true",
                    help="escribe el JSON y no imprime el volcado")
    a = ap.parse_args()

    # Universo unico: solo amazonicas. Las tres de referencia no amazonica ya
    # no se incluyen ni como fila de contraste (ver config, decision 2026-11-30).
    amazonicas = sorted(config.ciudades_estudio(SERIE))
    filas = nivel(amazonicas, categoria())

    # DOS universos, y no son el mismo. `amazonicas` es el DESCUBIERTO: las
    # ciudades que tienen la serie en disco. `analizadas` es el MEDIDO: las que
    # conservan algun ano util tras el control de calidad. La diferencia es
    # Nauta desde el 2026-12-13, cuyos 9 anos cayeron al subir COVERAGE_MIN a
    # 0.80. Pasar el universo descubierto a los bloques de resultados dejaba la
    # exclusion a merced de que cada bloque filtrara por su cuenta: `nivel`,
    # `tendencia`, `cobertura` y `pisos` lo hacen, `utfvi_variantes` no filtraba
    # en absoluto y `eras` dependia de que el producto en disco estuviera al
    # dia. Derivando el conjunto de las propias filas, la filtracion deja de
    # ser posible.
    analizadas = sorted(f["ciudad"] for f in filas)

    d = {
        "producto": "cifras_manuscrito",
        "serie": SERIE,
        "universo": {
            "n_amazonicas": len(amazonicas), "amazonicas": amazonicas,
            "n_analizadas": len(analizadas), "analizadas": analizadas,
            "excluidas_sin_anios_utiles": sorted(
                set(amazonicas) - set(analizadas)),
            "n_controles": 0, "controles": [],
            "criterio": ("ciudades amazonicas segun la definicion adoptada "
                         "(region natural Selva + categoria IGN); las no "
                         "amazonicas quedan fuera de todo analisis e informe"),
            "flags_utiles": list(config.FLAGS_UTILES),
        },
        "nivel": filas,
        "tendencia": tendencia_global(filas),
        # Los agregados de tendencia son SOLO sobre las amazonicas: los
        # controles no tienen referencia homologable y no entran en ninguna
        # mediana de pendiente.
        "eras": por_era(analizadas),
        "escalon": escalon(analizadas),
        "escalon_regresion": escalon_regresion(analizadas),
        "escalon_placebo": escalon_placebo(analizadas),
        "cobertura": cobertura(analizadas),
        "utfvi_variantes": utfvi_variantes(analizadas, filas),
        "pisos_altitudinales": pisos_altitudinales(filas),
        "bloque_minimo": None,  # se rellena abajo: necesita tau medido
        "exposicion": exposicion(filas),
        "focos_persistentes": focos_persistentes(analizadas),
    }

    d["bloque_minimo"] = bloque_minimo(
        (d["tendencia"]["sen_mediana_C_decada"] or 0) / 10.0)

    fp = os.path.join(config.OUTPUT_DIR, "cifras_manuscrito.json")
    with open(fp, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    txt = volcado(d)
    fpt = os.path.join(config.OUTPUT_DIR, "cifras_manuscrito.txt")
    with open(fpt, "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    if not a.json:
        print(txt)
    print("\n  %s\n  %s" % (fp, fpt))
    return 0


if __name__ == "__main__":
    sys.exit(main())
