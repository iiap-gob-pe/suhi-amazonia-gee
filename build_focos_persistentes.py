# -*- coding: utf-8 -*-
"""FOCOS DE CALOR PERSISTENTES dentro de cada ciudad, 2013-2025.

El mapa de exceso intraurbano de un ano suelto cambia mucho de un ano al
siguiente: descansa en pocas escenas despejadas y sus cortes son fijos, de modo
que un pixel cruza de clase con unas decimas. Ademas su cero, la mediana del
impermeable DE ESE ANO, baja cuando la ciudad incorpora borde mas fresco, y el
centro parece calentarse sin haberlo hecho. Aqui se mide que parte del patron
se repite.

Definiciones (todas en constantes, abajo):
  nucleo    pixeles impermeables de MapBiomas en TODOS los anos utiles del
            periodo. Suelo fijo: el crecimiento urbano no mueve el cero.
  exceso    LST del pixel en el ano t menos la mediana de la LST del nucleo en t.
  frecuencia  porcentaje de anos con LST valida en que exceso >= UMBRAL_C.
  foco persistente  pixel del nucleo con frecuencia >= FREC_MIN.

Periodo 2013-2025: la era L8/L9 del articulo. No se cruza 2013 para no mezclar
instrumentos, y se para en 2025 porque ahi termina MapBiomas C4. Anos utiles:
config.FLAGS_UTILES de la serie MapBiomas, la misma regla que la serie principal.

La frecuencia esperada por azar se calcula manteniendo cada ano su propia
fraccion de nucleo sobre el umbral y suponiendo que la posicion se sortea de
nuevo cada ano (Poisson-binomial), sobre los anos validos de CADA pixel, que es
la regla de la frecuencia observada (frac_foco_azar; frac_foco_azar_completo es
la version anterior, con los N anos de la ciudad para todos). Es una referencia
descriptiva, no una prueba:
los pixeles vecinos no son independientes (la banda termica tiene 100 m).

Salidas:
  <ciudad>/focos_persistentes.tif   banda 1 frecuencia (%), banda 2 nucleo
  <ciudad>/focos_persistentes.json  resumen y procedencia
  focos_persistentes_multiciudad.csv   una fila por ciudad

Uso:  python build_focos_persistentes.py [--ciudades a b ...]
"""
import argparse
import csv
import io
import json
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import rasterio

import config

Y0, Y1 = 2013, 2025
UMBRAL_C = 2.0        # corte de clase ya usado en el visor
FREC_MIN = 0.75       # tres de cada cuatro anos
MIN_ANIOS = 8         # el minimo operativo de tendencias del articulo
FRAC_VALIDA = 0.75    # anos con LST valida que se exigen a cada pixel
SENS_UMBRAL = (1.5, 2.0, 3.0)
SENS_FREC = (0.60, 0.75, 0.90)


def lee(path):
    with rasterio.open(path) as ds:
        a = ds.read(1).astype("float32")
        if ds.nodata is not None:
            a[np.isclose(a, ds.nodata)] = np.nan
        return a, ds.profile


def anios_utiles(ciudad):
    fp = os.path.join(config.OUTPUT_DIR, ciudad, "resumen_anual_mapbiomas.csv")
    with io.open(fp, encoding="utf-8-sig") as fh:
        return sorted(int(r["anio"]) for r in csv.DictReader(fh)
                      if (r.get("flag_calidad") or "").strip()
                      in config.FLAGS_UTILES and Y0 <= int(r["anio"]) <= Y1)


def cola_azar(p, k):
    """P(al menos k exitos) con probabilidades anuales p (Poisson-binomial)."""
    d = np.array([1.0])
    for x in p:
        d = np.convolve(d, [1 - x, x])
    return float(d[k:].sum())


def azar_por_patron(v, p, f):
    """Fraccion esperada por azar con la MISMA regla que la observada.

    La observada exige ceil(f * m(x)) exitos sobre los m(x) anos validos de
    cada pixel, no sobre los N de la ciudad. Aqui cada pixel recibe la cola
    Poisson-binomial de SUS anos validos, con la p(t) de esos anos, y se
    promedia. Los pixeles se agrupan por patron de validez (a lo sumo 2^13).
    """
    codigo = (v.astype(np.int64) << np.arange(v.shape[0])[:, None]).sum(0)
    pats, n = np.unique(codigo, return_counts=True)
    tot = 0.0
    for c, w in zip(pats, n):
        t = [i for i in range(v.shape[0]) if (c >> i) & 1]
        if t:
            tot += w * cola_azar(p[t], int(np.ceil(f * len(t) - 1e-9)))
    return float(tot / n.sum())


def procesa(ciudad):
    base = os.path.join(config.OUTPUT_DIR, ciudad)
    anios = anios_utiles(ciudad)
    if len(anios) < MIN_ANIOS:
        return {"ciudad": ciudad, "n_anios": len(anios),
                "estado": "anos utiles insuficientes"}

    def carga(y):
        d = os.path.join(base, str(y))
        lst, prof = lee(os.path.join(d, "LST_landsat_%d.tif" % y))
        imp, pi = lee(os.path.join(d, "mask_impermeable_mb_%d.tif" % y))
        if lst.shape != imp.shape or prof["transform"] != pi["transform"]:
            raise ValueError("%s %d: rejillas distintas" % (ciudad, y))
        obs, _ = lee(os.path.join(d, "LST_count_%d.tif" % y))
        return lst, imp == 1, obs, prof

    with ThreadPoolExecutor(4) as ex:
        partes = list(ex.map(carga, anios))
    prof = partes[0][3]
    for y, p in zip(anios, partes):        # misma rejilla en TODOS los anos
        if (p[3]["crs"] != prof["crs"] or p[3]["transform"] != prof["transform"]
                or p[0].shape != partes[0][0].shape
                or p[2].shape != p[0].shape):
            raise ValueError("%s %d: rejilla distinta a la de %d"
                             % (ciudad, y, anios[0]))
    L = np.stack([p[0] for p in partes])
    I = np.stack([p[1] for p in partes])
    nval = np.isfinite(L).sum(0)
    suficiente = nval >= np.ceil(FRAC_VALIDA * len(anios))
    nucleo = I.all(0) & suficiente
    n_nuc = int(nucleo.sum())
    if n_nuc < 100:
        return {"ciudad": ciudad, "n_anios": len(anios), "n_nucleo": n_nuc,
                "estado": "nucleo insuficiente"}

    med_nuc = np.array([np.nanmedian(x[nucleo]) for x in L])
    med_imp = np.array([np.nanmedian(x[i]) for x, i in zip(L, I)])
    E = L - med_nuc[:, None, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        frec = np.where(suficiente, (E >= UMBRAL_C).sum(0) / nval, np.nan)

    e = E[:, nucleo]                       # anos x pixeles del nucleo
    v = np.isfinite(e)
    nv = v.sum(0)

    def persistentes(u, f):
        with np.errstate(invalid="ignore"):
            return float((((e >= u).sum(0) / nv) >= f - 1e-9).mean())

    p_anual = np.array([(x[k] >= UMBRAL_C).mean() for x, k in zip(e, v)])
    cor = []
    for i in range(len(anios)):
        for j in range(i + 1, len(anios)):
            k = v[i] & v[j]
            if k.sum() >= 100:
                cor.append(np.corrcoef(e[i, k], e[j, k])[0, 1])
    # Transiciones: solo entre anos de calendario consecutivos.
    dif, de2, sigue2, de4, sigue4, baja4 = [], 0, 0, 0, 0, 0
    for i in range(len(anios) - 1):
        if anios[i + 1] - anios[i] != 1:
            continue
        k = v[i] & v[i + 1]
        a, b = e[i, k], e[i + 1, k]
        dif.append(np.abs(b - a))
        de2 += int((a >= 2).sum())
        sigue2 += int(((a >= 2) & (b >= 2)).sum())
        de4 += int((a >= 4).sum())
        sigue4 += int(((a >= 4) & (b >= 4)).sum())
        baja4 += int(((a >= 4) & (b < 2)).sum())
    dif = np.concatenate(dif) if dif else np.array([np.nan])
    deriva = med_nuc - med_imp

    r = {"ciudad": ciudad, "estado": "ok", "n_anios": len(anios),
         "anio_ini": anios[0], "anio_fin": anios[-1],
         "n_nucleo": n_nuc, "nucleo_km2": n_nuc * 0.0009,
         "n_imp_ini": int(I[0].sum()), "n_imp_fin": int(I[-1].sum()),
         "obs_px_med": float(np.nanmedian([np.nanmedian(p[2][nucleo])
                                           for p in partes])),
         "frac_anual_sobre2_med": float(np.median(p_anual)),
         "frac_foco_persistente": persistentes(UMBRAL_C, FREC_MIN),
         "frac_foco_azar": azar_por_patron(v, p_anual, FREC_MIN),
         "frac_foco_azar_completo": cola_azar(
             p_anual, int(np.ceil(FREC_MIN * len(anios) - 1e-9))),
         "frac_alguna_vez": float(((e >= UMBRAL_C).sum(0) > 0).mean()),
         "r_entre_anios_med": float(np.median(cor)),
         "r_entre_anios_min": float(np.min(cor)),
         "cambio_abs_consec_med_C": float(np.median(dif)),
         "cambio_abs_consec_p90_C": float(np.percentile(dif, 90)),
         "n_transiciones_4C": de4,
         "sigue_sobre2": sigue2 / de2 if de2 else np.nan,
         "sigue_sobre4": sigue4 / de4 if de4 else np.nan,
         "cae_bajo2_desde4": baja4 / de4 if de4 else np.nan,
         "nucleo_menos_anual_ini_C": float(deriva[0]),
         "nucleo_menos_anual_fin_C": float(deriva[-1]),
         "deriva_cero_C": float(deriva[-1] - deriva[0]),
         "mediana_nucleo_cambio_C": float(med_nuc[-1] - med_nuc[0]),
         "mediana_anual_cambio_C": float(med_imp[-1] - med_imp[0])}
    for u in SENS_UMBRAL:
        for f in SENS_FREC:
            r["foco_u%s_f%d" % (("%.1f" % u).replace(".", "p"),
                                round(100 * f))] = persistentes(u, f)

    prof = dict(driver="GTiff", dtype="float32", count=2, nodata=-9999.0,
                height=L.shape[1], width=L.shape[2], crs=prof["crs"],
                transform=prof["transform"], compress="deflate")
    with rasterio.open(os.path.join(base, "focos_persistentes.tif"), "w",
                       **prof) as ds:
        ds.write(np.where(np.isfinite(frec), 100 * frec, -9999.0)
                 .astype("float32"), 1)
        ds.write(nucleo.astype("float32"), 2)
        ds.set_band_description(1, "frecuencia_pct_exceso_ge_2C")
        ds.set_band_description(2, "nucleo_impermeable_comun")
    with io.open(os.path.join(base, "focos_persistentes.json"), "w",
                 encoding="utf8") as fh:
        json.dump({"producto": "focos_persistentes", "anios": anios,
                   "umbral_C": UMBRAL_C, "frecuencia_min": FREC_MIN,
                   "flags_utiles": list(config.FLAGS_UTILES),
                   "mascara": "mask_impermeable_mb (MapBiomas Peru C4)",
                   "mediana_nucleo_C": [round(float(x), 3) for x in med_nuc],
                   "resumen": r}, fh, ensure_ascii=False, indent=1)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ciudades", nargs="*")
    a = ap.parse_args()
    cs = a.ciudades or sorted(config.ciudades_analizadas())
    with ThreadPoolExecutor(3) as ex:
        filas = list(ex.map(procesa, cs))
    for r in filas:
        print("%-18s %-28s n=%2d nucleo=%6s foco=%s azar=%s r=%s" % (
            r["ciudad"], r["estado"], r["n_anios"], r.get("n_nucleo"),
            *("%.3f" % r[k] if k in r else "-" for k in
              ("frac_foco_persistente", "frac_foco_azar",
               "r_entre_anios_med"))))
    if a.ciudades:
        return                             # el agregado exige el universo entero
    campos = list(max(filas, key=len))
    fp = os.path.join(config.OUTPUT_DIR, "focos_persistentes_multiciudad.csv")
    with io.open(fp, "w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, campos)
        w.writeheader()
        for r in filas:
            w.writerow({k: ("%.4f" % x if isinstance(x, float) else x)
                        for k, x in r.items()})
    ok = [r for r in filas if r["estado"] == "ok"]
    print("\n%d ciudades" % len(ok))
    for k in campos:
        x = [r[k] for r in ok if isinstance(r.get(k), (int, float))]
        if x:
            print("%-26s med %8.3f  min %8.3f  max %8.3f" % (
                k, np.nanmedian(x), np.nanmin(x), np.nanmax(x)))
    print("->", fp)


if __name__ == "__main__":
    main()
