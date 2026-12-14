# -*- coding: utf-8 -*-
"""Auditoria de PERSISTENCIA del bosque de referencia.

El supuesto declarado en suhi_gee/mapbiomas.py -"el bosque de referencia estable
2016-2025 fue bosque tambien en 1985-2015 (la deforestacion amazonica es
esencialmente unidireccional)"- nunca se habia medido. Este script lo mide
contra la unica serie larga independiente que hay en disco: la clasificacion
anual completa de MapBiomas Peru C4 (mb_label_<ano>.tif, 30 m, 1985-2025).

Tres pasos, todos LOCALES (ningun acceso a Earth Engine):

  1. PERSISTENCIA. Para cada ciudad y cada ano, la fraccion de los pixeles de
     MASCARA_PARTIDA (el dominio geometrico) que MapBiomas clasifica como
     bosque admisible.
     Se reportan DOS definiciones de admisible, porque cual cuenta es una de
     las decisiones en discusion:
        estricta  = clase 3 (bosque de tierra firme), la que fija MB_FOREST_CLASS
        amplia    = clases 3 y 6 (incluye bosque inundable)
     Las clases 4 (bosque seco) y 9 (plantacion forestal) se CONTABILIZAN APARTE
     y NO cuentan como bosque admisible en ninguna de las dos: una plantacion no
     es bosque persistente en el sentido que el estudio necesita, y el bosque
     seco pertenece a los valles secos, que son justamente las ciudades de
     contraste. Su peso se publica para que la decision sea auditable.
     Se registra tambien, para los pixeles que FALLAN, que clase tenian: un
     mosaico agropecuario es cambio real de cobertura, un rio o una clase
     espuria de un solo ano es error del producto.

  2. REFERENCIA PERSISTENTE. Mascara nueva con los pixeles de la referencia
     original que son bosque admisible en TODOS los anos (estricto) y, como
     alternativa, en al menos el 95 % de ellos. La seleccion usa UNICAMENTE
     cobertura: en ningun paso entra la temperatura (eso reintroduciria la
     seleccion por la variable respuesta que el proyecto esta corrigiendo).

  3. EFECTO SOBRE EL RESULTADO. Se recalcula la mediana de LST de la referencia
     y la SUHI ano a ano con las mismas escenas, los mismos anos y las mismas
     reglas que la serie homogenea MapBiomas (numerador mask_impermeable_mb,
     flag con report.quality_flag y umbral de anomalia relativa de
     config.ref_lst_min_relativo). La comparacion de nivel y tendencia la hace
     el paso de agregacion (--agregar).

Salidas (sufijos propios; no se sobrescribe ningun producto canonico):
  <ciudad>/persistencia_referencia.csv        fraccion por ano y clase
  <ciudad>/persistencia_referencia.json       resumen + composicion de fallos
  <ciudad>/mask_bosque_ref_persistente.tif    bosque admisible en TODOS los anos
  <ciudad>/mask_bosque_ref_persistente_p95.tif  ... en >= 95 % de los anos
  <ciudad>/suhi_persistente.csv               SUHI ano a ano, 4 referencias
  persistencia_referencia_multiciudad.csv     resumen por ciudad
  persistencia_efecto_suhi.csv                nivel/tendencia original vs persistente


ENMIENDA del 2026-12-10: la mascara de PARTIDA era `mask_bosque_ref_fijo.tif`,
la congelada de Dynamic World. Pasa a ser `mask_bosque_ref_dominio.tif`, el
dominio geometrico de la referencia anual -banda altitudinal, pendiente y anillo
de exclusion, sin ningun test de bosque-, por dos razones. La primera es que
ningun dato del estudio puede depender de DW. La segunda es que la fija
MapBiomas no sirve de partida aqui: se define como bosque en todos los anos de
2000-2025, asi que medir dentro de ella la fraccion que es bosque todos los anos
daria el 100 % por construccion. El dominio geometrico no prejuzga la cobertura
y es la referencia correcta para preguntar cuanta de ella es bosque persistente.

Uso:
    python analiza_persistencia_ref_bosque.py --todas
    python analiza_persistencia_ref_bosque.py --ciudad iquitos --force
    python analiza_persistencia_ref_bosque.py --agregar
Reanudable: cada ciudad escribe sus productos al terminar y se omite si ya
estan (salvo --force). El log va a disco LOCAL, no a X:.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time

import numpy as np
import rasterio

import config
from suhi_gee import report as R

# Mascara de partida de la auditoria: el dominio geometrico de la referencia
# anual, sin ningun test de bosque (ver ENMIENDA del 2026-12-10, arriba).
MASCARA_PARTIDA = "mask_bosque_ref_dominio.tif"
ADMISIBLE = {"estricta": (3,), "amplia": (3, 6)}
CLASES_APARTE = (4, 9)          # bosque seco y plantacion: se reportan, no cuentan
ANIOS = list(range(config.MAPBIOMAS_YEAR_START, config.MAPBIOMAS_YEAR_END + 1))
# Soporte minimo para estimar una mediana zonal sobre la referencia a 30 m.
# 1000 px = 90 ha. No hay umbral previo en el proyecto para 30 m (MIN_PX_1KM=5
# es para la rejilla de 1 km); se declara aqui y se publica el conteo exacto de
# cada ciudad para que el lector juzgue.
MIN_PX_REF = 1000
LOG_DIR = os.path.join(os.environ.get("TEMP", "."), "persistencia_ref_log")
FLAGS_UTILES = config.FLAGS_UTILES


def log(msg, fh=None):
    print(msg, flush=True)
    if fh is not None:
        fh.write(msg + "\n")
        fh.flush()


def con_reintento(fn, intentos=6, espera=1.5):
    """Llama a `fn` reintentando: el montaje SMB de X: se cae cada ~50 min."""
    last = None
    for i in range(intentos):
        try:
            return fn()
        except (OSError, rasterio.errors.RasterioIOError) as e:
            last = e
            time.sleep(espera * (i + 1))
    raise last


def _leer(fp, dtype=None):
    def _f():
        with rasterio.open(fp) as ds:
            a = ds.read(1)
            return (a.astype(dtype) if dtype else a), ds.profile, ds.nodata
    return con_reintento(_f)


def anios_disponibles(cdir):
    out = []
    for y in ANIOS:
        if os.path.isfile(os.path.join(cdir, str(y), f"mb_label_{y}.tif")):
            out.append(y)
    return out


# --------------------------------------------------------------------------
# Paso 1: persistencia
# --------------------------------------------------------------------------
def persistencia(ciudad, cdir, fh):
    ref, prof_ref, _ = _leer(os.path.join(cdir, MASCARA_PARTIDA))
    refm = (ref == 1)
    n_ref = int(refm.sum())
    if n_ref == 0:
        log(f"[{ciudad}] referencia vacia -> omitida", fh)
        return None

    ys = anios_disponibles(cdir)
    cnt = {k: np.zeros(refm.shape, dtype="uint8") for k in ADMISIBLE}
    filas, clases_fallo = [], {}
    for y in ys:
        lab, _, _ = _leer(os.path.join(cdir, str(y), f"mb_label_{y}.tif"))
        if lab.shape != refm.shape:
            raise RuntimeError(f"{ciudad} {y}: mb_label {lab.shape} != ref {refm.shape}")
        v = lab[refm]
        bc = np.bincount(v, minlength=256)
        fila = {"anio": y, "n_px_ref": n_ref}
        for k, cls in ADMISIBLE.items():
            ok = np.isin(lab, cls) & refm
            cnt[k][ok] += 1
            fila[f"frac_bosque_{k}"] = round(float(ok.sum()) / n_ref, 5)
        for c in CLASES_APARTE:
            fila[f"frac_clase_{c}"] = round(float(bc[c]) / n_ref, 5)
        # composicion completa del ano (solo clases presentes)
        comp = {int(c): int(bc[c]) for c in np.nonzero(bc)[0]}
        fila["composicion"] = comp
        filas.append(fila)
        # clases de los pixeles que FALLAN la definicion amplia este ano
        falla = refm & ~np.isin(lab, ADMISIBLE["amplia"])
        bf = np.bincount(lab[falla], minlength=256)
        for c in np.nonzero(bf)[0]:
            clases_fallo[int(c)] = clases_fallo.get(int(c), 0) + int(bf[c])
        del lab

    ny = len(ys)
    res = {"ciudad": ciudad, "es_amazonica": config.es_amazonica(ciudad),
           "n_px_ref": n_ref, "n_anios": ny,
           "anio_ini": ys[0], "anio_fin": ys[-1],
           "anios_faltantes": [y for y in ANIOS if y not in ys],
           "clases_admisibles": {k: list(v) for k, v in ADMISIBLE.items()},
           "clases_reportadas_aparte": list(CLASES_APARTE),
           "clases_de_los_pixeles_que_fallan": {
               config.MB_NAMES.get(c, f"clase_{c}"): v
               for c, v in sorted(clases_fallo.items(), key=lambda x: -x[1])},
           "px_ano_fallidos_total": int(sum(clases_fallo.values())),
           "px_ano_total": n_ref * ny}
    for k in ADMISIBLE:
        fr = [f[f"frac_bosque_{k}"] for f in filas]
        imin = int(np.argmin(fr))
        n_tot = int((cnt[k] == ny).sum())
        n_95 = int((cnt[k] >= int(np.ceil(0.95 * ny))).sum())
        res[k] = {
            "frac_min": fr[imin], "anio_min": ys[imin],
            "frac_media": round(float(np.mean(fr)), 5),
            "frac_1985": fr[0], "frac_2025": fr[-1],
            "frac_persistente_todos": round(n_tot / n_ref, 5),
            "frac_persistente_p95": round(n_95 / n_ref, 5),
            "n_px_persistente_todos": n_tot, "n_px_persistente_p95": n_95,
        }

    # ---- mascaras persistentes (definicion AMPLIA: 3 y 6) ------------------
    # Se escribe tambien la estricta para trazabilidad del efecto de la clase 6.
    prof = dict(prof_ref)
    prof.update(dtype="uint8", nodata=255, count=1, compress="deflate")
    mascaras = {}
    for k in ADMISIBLE:
        suf = "" if k == "amplia" else "_c3"
        for etq, m in (("", cnt[k] == ny),
                       ("_p95", cnt[k] >= int(np.ceil(0.95 * ny)))):
            fp = os.path.join(cdir, f"mask_bosque_ref_persistente{suf}{etq}.tif")
            def _w(fp=fp, m=m):
                with rasterio.open(fp, "w", **prof) as d:
                    d.write(np.where(m, 1, 0).astype("uint8"), 1)
                    d.set_band_description(1, "bosque_ref_persistente")
            con_reintento(_w)
            mascaras[f"{k}{etq}"] = fp
    res["mascaras"] = {k: os.path.basename(v) for k, v in mascaras.items()}
    res["MIN_PX_REF"] = MIN_PX_REF
    res["soporte_suficiente_estricto"] = bool(
        res["amplia"]["n_px_persistente_todos"] >= MIN_PX_REF)
    res["soporte_suficiente_p95"] = bool(
        res["amplia"]["n_px_persistente_p95"] >= MIN_PX_REF)

    # ---- CSV por ano -------------------------------------------------------
    cols = (["anio", "n_px_ref"] + [f"frac_bosque_{k}" for k in ADMISIBLE]
            + [f"frac_clase_{c}" for c in CLASES_APARTE] + ["composicion"])
    def _wc():
        with open(os.path.join(cdir, "persistencia_referencia.csv"), "w",
                  newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for fila in filas:
                fila = dict(fila)
                fila["composicion"] = ";".join(
                    f"{config.MB_NAMES.get(c, c)}:{n}"
                    for c, n in sorted(fila["composicion"].items(),
                                       key=lambda x: -x[1]))
                w.writerow(fila)
    con_reintento(_wc)
    log("[%s] ref %d px, %d anos | AMPLIA min %.3f en %d, todos %.3f (%d px), "
        "p95 %.3f (%d px) | ESTRICTA todos %.3f"
        % (ciudad, n_ref, ny, res["amplia"]["frac_min"], res["amplia"]["anio_min"],
           res["amplia"]["frac_persistente_todos"],
           res["amplia"]["n_px_persistente_todos"],
           res["amplia"]["frac_persistente_p95"],
           res["amplia"]["n_px_persistente_p95"],
           res["estricta"]["frac_persistente_todos"]), fh)
    return res, mascaras, ys


# --------------------------------------------------------------------------
# Paso 3: SUHI con la referencia persistente
# --------------------------------------------------------------------------
def _med(lst, m):
    v = lst[m & np.isfinite(lst)]
    return float(np.median(v)) if v.size else None


def suhi_persistente(ciudad, cdir, mascaras, ys, fh):
    """SUHI ano a ano con 5 referencias, mismas escenas y mismo numerador.

    `anual` es la referencia VIGENTE desde el 2026-12-01 (MapBiomas del propio
    ano, build_bosque_ref_anual.py) y por tanto la linea base de la comparacion;
    `dominio` es el dominio geometrico entero, sin test de bosque, que sirve
    de cota superior; las tres `pers` son las variantes persistentes, que se
    midieron pero no se adoptaron. Las cinco comparten numerador y escenas, de modo que
    la unica cosa que varia entre columnas es el denominador.
    """
    refs = {"dominio": os.path.join(cdir, MASCARA_PARTIDA),
            "pers": mascaras["amplia"], "pers_p95": mascaras["amplia_p95"],
            "pers_c3": mascaras["estricta"]}
    # La anual no es una mascara fija: se carga dentro del bucle de anos.
    CLAVES = ["anual"] + list(refs)
    M = {}
    for k, fp in refs.items():
        a, _, _ = _leer(fp)
        M[k] = (a == 1)
    n_esc = {}
    jp = os.path.join(cdir, "reporte_calidad.json")
    if os.path.isfile(jp):
        try:
            with open(jp, encoding="utf-8") as f:
                for a in json.load(f).get("anios", []):
                    if a.get("anio") is not None:
                        n_esc[int(a["anio"])] = int(a.get("n_escenas_landsat") or 0)
        except (ValueError, KeyError, TypeError):
            pass

    filas = []
    for y in ys:
        ydir = os.path.join(cdir, str(y))
        flst = os.path.join(ydir, f"LST_landsat_{y}.tif")
        fimp = os.path.join(ydir, f"mask_impermeable_mb_{y}.tif")
        if not (os.path.isfile(flst) and os.path.isfile(fimp)):
            continue
        lst, _, nod = _leer(flst, dtype="float64")
        lst[lst == nod] = np.nan
        lst[~np.isfinite(lst)] = np.nan
        imp, _, _ = _leer(fimp)
        impm = (imp == 1)
        valid = np.isfinite(lst)
        mu = _med(lst, impm)
        # La cobertura urbana del flag se mide, como en build_mapbiomas_series.py,
        # sobre urbano_t (el poligono funcional relleno), NO sobre impermeable_t,
        # que es el numerador de la SUHI. Son dos mascaras distintas y usar la
        # segunda movia la cobertura ~0.02 y hacia saltar el umbral de 0.60 en
        # los anos justos (caso Nauta 1985, 1991 y 2014).
        furb = os.path.join(ydir, f"mask_urbano_t_mb_{y}.tif")
        if os.path.isfile(furb):
            urbt, _, _ = _leer(furb)
            cu_m = (urbt == 1)
        else:
            cu_m = impm
        fila = {"anio": y, "n_escenas_landsat": n_esc.get(y, 0),
                "LST_impermeable_C": mu,
                "cobertura_urbano": (float((valid & cu_m).sum()) / cu_m.sum()
                                     if cu_m.sum() else 0.0)}
        pares = [(k, M[k]) for k in refs]
        fa = os.path.join(cdir, f"mask_bosque_ref_anual_{y}.tif")
        if os.path.isfile(fa):
            aa, _, _ = _leer(fa)
            if aa.shape == lst.shape:
                pares.insert(0, ("anual", aa == 1))
        for k, m in pares:
            r = _med(lst, m)
            fila[f"ref_{k}_C"] = r
            fila[f"SUHI_{k}_C"] = (mu - r) if (mu is not None and r is not None) else None
            fila[f"cob_{k}"] = (float((valid & m).sum()) / m.sum() if m.sum() else 0.0)
            fila[f"npx_{k}"] = int(m.sum())
        filas.append(fila)
        del lst, imp

    # flags con las MISMAS reglas: umbral de anomalia relativa por serie propia
    smin = config.suhi_min_plausible(ciudad)
    for k in CLAVES:
        rr = [f.get(f"ref_{k}_C") for f in filas]
        rmin = config.ref_lst_min_relativo(rr)
        for f in filas:
            if f.get(f"ref_{k}_C") is None and f"cob_{k}" not in f:
                continue          # ano sin esa referencia (p. ej. anual > 2025)
            s = {"A_expansion": f.get(f"SUHI_{k}_C"),
                 "ref_forest_median_C": f.get(f"ref_{k}_C")}
            f[f"flag_{k}"] = R.quality_flag(
                f["cobertura_urbano"], f.get(f"cob_{k}", 0.0),
                f["n_escenas_landsat"], s, ref_min_c=rmin, suhi_min_c=smin)
        if rmin is not None:
            log(f"    umbral relativo {k}: ref >= {rmin:.2f} C", fh)

    cols = (["anio", "n_escenas_landsat", "cobertura_urbano", "LST_impermeable_C"]
            + [c for k in CLAVES for c in (f"ref_{k}_C", f"SUHI_{k}_C",
                                           f"cob_{k}", f"npx_{k}", f"flag_{k}")])
    def _wc():
        with open(os.path.join(cdir, "suhi_persistente.csv"), "w", newline="",
                  encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for fila in filas:
                w.writerow({c: (round(v, 4) if isinstance(v, float) else v)
                            for c, v in fila.items() if c in cols})
    con_reintento(_wc)
    return filas


# --------------------------------------------------------------------------
# Paso 1bis: DIRECCION del fallo, y variante que admite bosque seco
# --------------------------------------------------------------------------
# La objecion del revisor tiene un signo concreto: que los pixeles de la
# referencia fueran pasto o mosaico en los OCHENTA y bosque despues. Medir solo
# la fraccion por ano no distingue eso de lo contrario (bosque al principio,
# deforestado al final), y las dos cosas tienen lecturas opuestas. Se clasifica
# cada pixel de la referencia comparando dos ventanas de 5 anos, la primera y la
# ultima disponibles, con mayoria simple (>= 3 de 5):
#   estable       bosque en ambas ventanas
#   ganancia      NO bosque al inicio y SI al final  <- el caso que se teme
#   perdida       bosque al inicio y NO al final
#   nunca         no bosque en ninguna de las dos
# Se anade ademas la variante "seca" (clases 3, 6 y 4): en los controles de valle
# seco la referencia de Dynamic World es bosque SECO, que MapBiomas rotula 4, y
# excluirla hace desaparecer la referencia por definicion, no por deforestacion.
def direccion(ciudad, cdir, fh):
    ref, _, _ = _leer(os.path.join(cdir, MASCARA_PARTIDA))
    refm = (ref == 1)
    n_ref = int(refm.sum())
    if n_ref == 0:
        return None
    ys = anios_disponibles(cdir)
    ini, fin = ys[:5], ys[-5:]
    c_ini = np.zeros(refm.shape, "uint8")
    c_fin = np.zeros(refm.shape, "uint8")
    c_seca = np.zeros(refm.shape, "uint8")
    adm, seca = ADMISIBLE["amplia"], ADMISIBLE["amplia"] + (4,)
    fr_seca = []
    for y in ys:
        lab, _, _ = _leer(os.path.join(cdir, str(y), f"mb_label_{y}.tif"))
        ok = np.isin(lab, adm) & refm
        if y in ini:
            c_ini[ok] += 1
        if y in fin:
            c_fin[ok] += 1
        oks = np.isin(lab, seca) & refm
        c_seca[oks] += 1
        fr_seca.append(float(oks.sum()) / n_ref)
        del lab
    bi, bf = c_ini >= 3, c_fin >= 3
    cat = {"estable": int((bi & bf & refm).sum()),
           "ganancia": int((~bi & bf & refm).sum()),
           "perdida": int((bi & ~bf & refm).sum()),
           "nunca": int((~bi & ~bf & refm).sum())}
    ny = len(ys)
    res = {"ciudad": ciudad, "es_amazonica": config.es_amazonica(ciudad),
           "n_px_ref": n_ref, "n_anios": ny,
           "ventana_ini": ini, "ventana_fin": fin,
           "cat_px": cat,
           "cat_frac": {k: round(v / n_ref, 5) for k, v in cat.items()},
           "seca_frac_min": round(min(fr_seca), 5),
           "seca_frac_persistente_todos": round(float((c_seca == ny).sum()) / n_ref, 5),
           "seca_n_px_persistente_todos": int((c_seca == ny).sum())}
    def _wj():
        with open(os.path.join(cdir, "persistencia_direccion.json"), "w",
                  encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
    con_reintento(_wj)
    log("[%s] estable %.3f ganancia %.3f perdida %.3f nunca %.3f | seca todos %.3f"
        % (ciudad, res["cat_frac"]["estable"], res["cat_frac"]["ganancia"],
           res["cat_frac"]["perdida"], res["cat_frac"]["nunca"],
           res["seca_frac_persistente_todos"]), fh)
    return res


def procesa_direccion(ciudad, force, fh):
    cdir = config.city_output_dir(ciudad)
    if os.path.isfile(os.path.join(cdir, "persistencia_direccion.json")) and not force:
        log(f"[{ciudad}] direccion ya calculada -> se omite", fh)
        return
    direccion(ciudad, cdir, fh)


def procesa(ciudad, force, fh, solo_suhi=False):
    cdir = config.city_output_dir(ciudad)
    hechos = all(os.path.isfile(os.path.join(cdir, f)) for f in
                 ("persistencia_referencia.csv", "persistencia_referencia.json",
                  "suhi_persistente.csv"))
    if solo_suhi:
        # Recomputa solo el paso 3 reutilizando las mascaras ya escritas.
        ys = anios_disponibles(cdir)
        suf = {"amplia": "", "amplia_p95": "_p95", "estricta": "_c3",
               "estricta_p95": "_c3_p95"}
        mascaras = {k: os.path.join(cdir, f"mask_bosque_ref_persistente{v}.tif")
                    for k, v in suf.items()}
        if not all(os.path.isfile(v) for v in mascaras.values()):
            log(f"[{ciudad}] faltan mascaras persistentes -> se omite", fh)
            return
        suhi_persistente(ciudad, cdir, mascaras, ys, fh)
        log(f"[{ciudad}] suhi_persistente.csv reescrito", fh)
        return
    if hechos and not force:
        log(f"[{ciudad}] ya procesada -> se omite", fh)
        return
    out = persistencia(ciudad, cdir, fh)
    if out is None:
        return
    res, mascaras, ys = out
    suhi_persistente(ciudad, cdir, mascaras, ys, fh)
    def _wj():
        with open(os.path.join(cdir, "persistencia_referencia.json"), "w",
                  encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
    con_reintento(_wj)


# --------------------------------------------------------------------------
# Agregacion multiciudad
# --------------------------------------------------------------------------
def agregar():
    import pandas as pd
    from mann_kendall_modificado import mann_kendall_mod
    D = config.OUTPUT_DIR
    # Solo el universo del estudio. Las carpetas por ciudad de Jaen, Bagua
    # Grande y Chachapoyas se conservan -se procesaron- pero no entran en
    # ningun agregado ni informe: no son amazonicas (config, 2026-11-30), y
    # mezclar su bosque seco o su bosque de altura con el humedo amazonico
    # haria que la fraccion persistente no midiera lo mismo en cada fila.
    # Las DOS exclusiones del estudio: no amazonicas y sin soporte en la
    # referencia (Quillabamba, 2026-12-02). Filtrar solo por `es_amazonica`
    # metia aqui una ciudad que ningun otro agregado cuenta.
    # Y la TERCERA, desde el 2026-12-13: las que no conservan ningun ano util.
    # Filtrar solo por soporte dejaba aqui a Nauta, cuyos nueve anos cayeron al
    # subir COVERAGE_MIN a 0,80 y que ya no aparece en ningun otro agregado.
    medidas = set(config.ciudades_analizadas())
    cs = [c for c in sorted(os.listdir(D))
          if os.path.isfile(os.path.join(D, c, "persistencia_referencia.json"))
          and config.es_amazonica(c) and config.tiene_soporte(c)
          and c in medidas]
    fp_res, fp_ef = [], []
    for c in cs:
        with open(os.path.join(D, c, "persistencia_referencia.json"),
                  encoding="utf-8") as f:
            j = json.load(f)
        fila = {"ciudad": c, "es_amazonica": j["es_amazonica"],
                "n_px_ref": j["n_px_ref"], "n_anios": j["n_anios"]}
        for k in ("amplia", "estricta"):
            for campo in ("frac_min", "anio_min", "frac_media",
                          "frac_persistente_todos", "frac_persistente_p95",
                          "n_px_persistente_todos", "n_px_persistente_p95"):
                fila[f"{k}_{campo}"] = j[k][campo]
        tot = max(1, j["px_ano_total"])
        fila["frac_px_ano_fallidos"] = round(j["px_ano_fallidos_total"] / tot, 5)
        cf = j["clases_de_los_pixeles_que_fallan"]
        s = sum(cf.values()) or 1
        for nm, v in list(cf.items())[:4]:
            pass
        fila["fallo_top"] = ";".join(f"{nm}:{v/s:.3f}" for nm, v in
                                     list(cf.items())[:5])
        for nm in ("mosaico_agropecuario", "pasto", "rio_lago",
                   "infraestructura_urbana", "formacion_herbacea",
                   "herbazal_inundable_tierras_bajas", "bosque_seco",
                   "plantacion_forestal", "matorral_y_otros_arbustales"):
            fila[f"fallo_{nm}"] = round(cf.get(nm, 0) / s, 5)
        fila["soporte_suficiente_estricto"] = j["soporte_suficiente_estricto"]
        fila["soporte_suficiente_p95"] = j["soporte_suficiente_p95"]
        fp_res.append(fila)

        # ---- efecto sobre la SUHI -----------------------------------------
        d = pd.read_csv(os.path.join(D, c, "suhi_persistente.csv"))
        ef = {"ciudad": c, "es_amazonica": j["es_amazonica"]}
        # `anual` es la referencia vigente y por tanto la LINEA BASE: las
        # diferencias se miden contra ella, no contra la congelada.
        BASE = "anual"
        VARIANTES = ("dominio", "pers", "pers_p95", "pers_c3")
        for k in (BASE,) + VARIANTES:
            if f"SUHI_{k}_C" not in d.columns:
                continue
            dd = d[d[f"flag_{k}"].isin(FLAGS_UTILES) & d[f"SUHI_{k}_C"].notna()]
            ef[f"n_{k}"] = len(dd)
            ef[f"nivel_{k}"] = (round(float(dd[f"SUHI_{k}_C"].median()), 4)
                                if len(dd) else None)
            ef[f"ref_{k}"] = (round(float(dd[f"ref_{k}_C"].median()), 4)
                              if len(dd) else None)
            mk = mann_kendall_mod(dd.anio.to_numpy(float),
                                  dd[f"SUHI_{k}_C"].to_numpy(float), min_n=10)
            ef[f"sen_{k}"] = mk["sen_C_decada"]
            ef[f"p_{k}"] = mk["p_hr"]
            # la anual cambia de tamano cada ano: su npx representativo es la
            # mediana, no el primer valor de la serie
            ef[f"npx_{k}"] = (int(d[f"npx_{k}"].median()) if len(d)
                              and f"npx_{k}" in d.columns else 0)
        for k in VARIANTES:
            for campo in ("nivel", "ref", "sen"):
                a_, b_ = ef.get(f"{campo}_{k}"), ef.get(f"{campo}_{BASE}")
                ef[f"d_{campo}_{k}"] = (round(a_ - b_, 4)
                                        if None not in (a_, b_) else None)
        fp_ef.append(ef)

    pd.DataFrame(fp_res).to_csv(
        os.path.join(D, "persistencia_referencia_multiciudad.csv"),
        index=False, encoding="utf-8")

    # direccion del fallo (paso 1bis), si ya se corrio
    fp_dir = []
    for c in cs:
        fj = os.path.join(D, c, "persistencia_direccion.json")
        if not os.path.isfile(fj):
            continue
        with open(fj, encoding="utf-8") as f:
            j = json.load(f)
        fila = {"ciudad": c, "es_amazonica": j["es_amazonica"],
                "n_px_ref": j["n_px_ref"], "n_anios": j["n_anios"],
                "anio_ventana_ini": j["ventana_ini"][0],
                "anio_ventana_fin": j["ventana_fin"][-1],
                "seca_frac_persistente_todos": j["seca_frac_persistente_todos"],
                "seca_n_px_persistente_todos": j["seca_n_px_persistente_todos"]}
        fila.update({k: v for k, v in j["cat_frac"].items()})
        fila.update({f"px_{k}": v for k, v in j["cat_px"].items()})
        fp_dir.append(fila)
    if fp_dir:
        pd.DataFrame(fp_dir).to_csv(
            os.path.join(D, "persistencia_direccion_multiciudad.csv"),
            index=False, encoding="utf-8")
    pd.DataFrame(fp_ef).to_csv(os.path.join(D, "persistencia_efecto_suhi.csv"),
                               index=False, encoding="utf-8")
    print(f"{len(cs)} ciudades agregadas")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", nargs="+")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--agregar", action="store_true")
    ap.add_argument("--direccion", action="store_true",
                    help="solo el paso 1bis (direccion del fallo + variante seca)")
    ap.add_argument("--solo-suhi", action="store_true", dest="solo_suhi",
                    help="recomputa solo el paso 3 con las mascaras ya escritas")
    ap.add_argument("--force", action="store_true")
    o = ap.parse_args()
    if o.agregar:
        agregar()
        return
    D = config.OUTPUT_DIR
    cs = o.ciudad or []
    if o.todas:
        cs = config.ciudades_analizadas("resumen_anual_mapbiomas.csv")
    if not cs:
        ap.error("hace falta --ciudad, --todas o --agregar")
    os.makedirs(LOG_DIR, exist_ok=True)
    fh = open(os.path.join(LOG_DIR, "persistencia.log"), "a", encoding="utf-8")
    log(f"=== {time.strftime('%Y-%m-%d %H:%M:%S')} :: {len(cs)} ciudades", fh)
    for c in cs:
        try:
            if o.direccion:
                procesa_direccion(c, o.force, fh)
            else:
                procesa(c, o.force, fh, solo_suhi=o.solo_suhi)
        except Exception as e:                      # noqa: BLE001
            log(f"[{c}] ERROR {type(e).__name__}: {e}", fh)
    fh.close()


if __name__ == "__main__":
    main()
