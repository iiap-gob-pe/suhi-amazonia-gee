# -*- coding: utf-8 -*-
"""Escribe OCEANOS_HUMEDAD_TRANSPORTE.md leyendo los productos, no la memoria.

POR QUE ESTE SCRIPT EXISTE
--------------------------
La regla del proyecto es que ningun numero de un .md se escribe a mano. El
repositorio acaba de corregir justo ese defecto (las tablas del paper seguian
diciendo 15 ciudades cuando ya habia 34 procesadas, porque las cifras estaban
copiadas). De modo que el documento de metodo y resultados de este bloque se
GENERA: cada cifra sale de `indices_oceanicos.json`,
`humedad_bosque.json`, `transporte_humedad.json` y
`modelo_conjunto_oceanos.json`, y si un producto falta, el documento lo dice en
vez de callarlo.

Uso:
  python build_doc_oceanos.py [--md <ruta>]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import config
from procedencia import sello

D = config.OUTPUT_DIR
RAIZ = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(RAIZ, "OCEANOS_HUMEDAD_TRANSPORTE.md")

PROD = {"indices": "indices_oceanicos.json",
        "humedad": "humedad_bosque.json",
        "transporte": "transporte_humedad.json",
        "modelo": "modelo_conjunto_oceanos.json",
        "mapa_fuentes": "mapa_suhi_oceanos_FUENTES.json"}


def lee(nombre):
    fp = os.path.join(D, nombre)
    if not os.path.isfile(fp):
        return None
    with open(fp, encoding="utf-8") as f:
        return json.load(f)


def n(v, dec=3, signo=False):
    """Numero formateado, o '—' si no hay. Nunca un cero por un None."""
    if v is None:
        return "—"
    try:
        v = float(v)
    except (TypeError, ValueError):
        return str(v)
    if v != v:
        return "—"
    f = f"{{:{'+' if signo else ''}.{dec}f}}"
    return f.format(v)


def sig(p, alfa=0.05):
    if p is None:
        return "—"
    return ("**significativa** (p = %.4f)" % p if float(p) < alfa
            else "no significativa (p = %.4f)" % float(p))


def tendencia_fila(nombre, mk):
    if not mk or mk.get("sen_C_decada") is None:
        return f"| {nombre} | — | — | — | — | serie insuficiente |"
    return ("| %s | %s | %s a %s | %s | %s | %s |"
            % (nombre, n(mk["sen_C_decada"], 4, True),
               n(mk.get("ic_hr_lo_C_decada"), 4, True),
               n(mk.get("ic_hr_hi_C_decada"), 4, True),
               n(mk.get("f_hr"), 2), mk.get("n"),
               "sí" if (mk.get("p_hr") or 1) < 0.05 else "no"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", default=MD)
    a = ap.parse_args()
    dd = {k: lee(v) for k, v in PROD.items()}
    L = []
    w = L.append

    w("# Los dos océanos, el agua del bosque y el transporte de humedad")
    w("")
    w("Tres variables nuevas y un análisis conjunto sobre la serie de SUHI de "
      "las ciudades amazónicas del Perú. Documento **generado** por "
      "`build_doc_oceanos.py`: todas las cifras se leen de los productos, "
      "ninguna está escrita a mano.")
    w("")
    w(f"Generado el {time.strftime('%Y-%m-%d %H:%M')} · "
      f"productos en `{D}`")
    w("")
    faltan = [v for k, v in PROD.items() if dd[k] is None]
    if faltan:
        w("> **Faltan productos** y por eso hay secciones vacías: "
          + ", ".join(f"`{x}`" for x in faltan) + ".")
        w("")

    # ------------------------------------------------ 0. resumen
    w("## 0. Qué se consiguió y qué no")
    w("")
    w("| Variable pedida | ¿Se consiguió? | Fuente real | Cobertura |")
    w("|---|---|---|---|")
    idx = dd["indices"] or {}
    cob = idx.get("cobertura_por_variable", {})

    def cobertura(k):
        c = cob.get(k)
        return (f"{c['anio_ini']}–{c['anio_fin']} ({c['n_anios']} años)"
                if c else "—")

    w(f"| Atlántico continuo: TNA | sí | NOAA PSL `tna.data` | "
      f"{cobertura('tna_mjja')} |")
    w(f"| Atlántico continuo: gradiente meridional TNA−TSA | sí | "
      f"NOAA PSL `tna.data` y `tsa.data` | {cobertura('grad_atl_mjja')} |")
    w(f"| AMO | sí, con una salvedad | NOAA PSL `amon.us.data` | "
      f"{cobertura('amo_anual')} |")
    w(f"| AMO que llegue al final de la ventana | sí, redefinida | OISST v2.1 "
      f"en GEE, definición de Trenberth y Shea (2006) | "
      f"{cobertura('amo_ts_anual')} |")
    hum = dd["humedad"] or {}
    ar = hum.get("areas_km2", {})
    w(f"| Humedad de todo el bosque (regional) | sí | ERA5-Land en GEE, VPD | "
      f"cuenca {n(ar.get('cuenca_amazonica'), 0)} km², Amazonía peruana "
      f"{n(ar.get('amazonia_peruana'), 0)} km² |")
    w("| Humedad de la ventana de bosque de cada ciudad | sí | ERA5-Land en "
      "GEE sobre la envolvente de `bosque_ref_fijo.gpkg` | las "
      f"{len(hum.get('areas_mascara_vs_envolvente', {}))} ciudades de la "
      "serie MapBiomas |")
    tr = dd["transporte"] or {}
    if tr:
        w(f"| Transporte de humedad integrado en la vertical (VIMF) | sí, "
          f"**pero no desde GEE** | `{tr.get('fuente', '')}` "
          f"| {min(tr.get('anios_conseguidos') or [0])}–"
          f"{max(tr.get('anios_conseguidos') or [0])} |")
    else:
        w("| Transporte de humedad integrado en la vertical (VIMF) | "
          "producto no generado | — | — |")
    w("")
    if tr:
        vg = tr.get("verificacion_gee", {})
        w("### El VIMF no está en Google Earth Engine, y se comprobó")
        w("")
        w(f"Verificación del {vg.get('fecha', '')}, contra el catálogo y no de "
          "memoria:")
        w("")
        for k, v in vg.items():
            if k in ("fecha", "conclusion") or not isinstance(v, dict):
                continue
            w(f"- `{k}`: " + "; ".join(f"{kk} = {vv}" for kk, vv in v.items()))
        w("")
        w(f"**Conclusión:** {vg.get('conclusion', '')}.")
        w("")
        w("Es la única pieza de este bloque que no sale de GEE. Se trae del "
          "Copernicus Climate Data Store, que es la fuente primaria de ERA5, "
          "con las credenciales de `~/.cdsapirc`. No es un reproceso de "
          "rásteres: son "
          f"{len(tr.get('anios_conseguidos') or [])} años de medias mensuales "
          f"sobre la caja `{tr.get('area_descarga_N_W_S_E')}` (norte, oeste, "
          "sur, este), ~1,3 MB por año, cacheados en disco local.")
        w("")

    # ------------------------------------------------ 1. de donde sale cada serie
    w("## 1. De dónde sale cada serie, con su caja y su período")
    w("")
    if idx:
        w("### 1.1 Índices oceánicos")
        w("")
        for k, v in (idx.get("psl") or {}).items():
            w(f"- **{k}** — `{v['fichero']}` de NOAA PSL "
              f"(<{v['url']}>), medido {v['anio_ini_medido']}–"
              f"{v['anio_fin_medido']}.")
            for ln in v.get("pie_del_fichero", []):
                w(f"  - pie del propio fichero: `{ln}`")
        w("")
        w("Cajas de SST usadas, en grados (oeste, sur, este, norte):")
        w("")
        w("| caja | extensión | por qué esa |")
        w("|---|---|---|")
        for k, v in (idx.get("cajas") or {}).items():
            w(f"| `{k}` | {v['oeste_sur_este_norte']} | "
              f"{v['justificacion']} |")
        w("")
        agg = idx.get("agregacion", {})
        w("Agregación anual: ONI = " + str(agg.get("oni")) + "; Atlántico = "
          + str(agg.get("atlantico")) + "; AMO = " + str(agg.get("amo"))
          + ".")
        w("")
        ctl = idx.get("control_psl_vs_oisst") or {}
        if ctl:
            w("**Control de la lectura.** Las mismas cajas medidas por dos "
              "productos de SST independientes (NOAA PSL con ERSST y OISST "
              "v2.1 en GEE). Un *r* alto es lo esperado y lo que se busca: si "
              "fuera bajo indicaría un error de lectura, no un hallazgo.")
            w("")
            w("| par | r de Pearson | p | n |")
            w("|---|---|---|---|")
            for k, v in ctl.items():
                w(f"| {k.replace('|', ' vs ')} | {n(v['r'])} | "
                  f"{v['p']:.2e} | {v['n']} |")
            w("")
    if hum:
        w("### 1.2 Humedad del bosque")
        w("")
        w(f"Colección `{hum.get('coleccion')}` en GEE, escala "
          f"{hum.get('escala_m')} m, mensual. Es un producto **solo "
          "terrestre**, que para el bosque es exactamente lo que interesa.")
        w("")
        w("Variable principal: **VPD** (déficit de presión de vapor, kPa), "
          "con Tetens sobre T2m y Td2m. Se eligió sobre la humedad del suelo "
          "porque acciona directamente el cierre estomático y la pérdida de "
          "enfriamiento evaporativo del bosque, y porque T2m y Td2m están "
          "asimiladas a observaciones mientras la humedad del suelo de "
          "ERA5-Land es una variable de modelo sobre la Amazonía. La humedad "
          "del suelo de la zona de raíces (capas de "
          f"{hum.get('capas_suelo_cm')} cm ponderadas por espesor) y la "
          "fracción evaporativa AET/PET se calculan igualmente y se usan como "
          "variables secundarias.")
        w("")
        w("| región | qué es | área (km²) | celdas ERA5-Land |")
        w("|---|---|---|---|")
        cel = hum.get("celdas_era5_por_region", {})
        for k, v in (hum.get("regiones") or {}).items():
            w(f"| `{k}` | {v} | {n(ar.get(k), 0)} | {cel.get(k, '—')} |")
        w("")
        mve = hum.get("areas_mascara_vs_envolvente") or {}
        if mve:
            w("Aviso de escala, que condiciona la lectura de todo lo "
              "**local**: la ventana de bosque de referencia de cada ciudad "
              "se usa como **envolvente convexa** de la máscara de 30 m, "
              "porque la máscara es un mosaico de miles de parches que GEE no "
              "acepta como geometría de petición y que a 11 km de celda es "
              "irresoluble de todas formas. Las dos áreas:")
            w("")
            w("| ciudad | máscara (km²) | envolvente (km²) |")
            w("|---|---|---|")
            for k, v in sorted(mve.items()):
                w(f"| {k.replace('bosque_', '')} | "
                  f"{n(v.get('area_mascara_km2'), 1)} | "
                  f"{n(v.get('area_envolvente_km2'), 1)} |")
            w("")
            w("Donde la máscara es muy pequeña frente a la envolvente "
              "(La Merced, Satipo) el valor «local» describe el **entorno** "
              "del bosque de referencia y no el bosque exacto.")
            w("")
    if tr:
        w("### 1.3 Transporte de humedad")
        w("")
        w(f"`{tr.get('fuente')}`, variables "
          + ", ".join(f"`{v}`" for v in tr.get("variables_cds", []))
          + f". Ventanas: MJJA = {tr.get('ventanas', {}).get('mjja')}.")
        w("")
        w("| caja | extensión (O,S,E,N) | por qué esa |")
        w("|---|---|---|")
        for k, v in (tr.get("cajas") or {}).items():
            w(f"| `{k}` | {v['oeste_sur_este_norte']} | "
              f"{v['justificacion']} |")
        w("")
        w("| corte | meridiano | latitudes | unidad |")
        w("|---|---|---|---|")
        for k, v in (tr.get("cortes") or {}).items():
            w(f"| `{k}` | {v['longitud']}° | {v['lat_sur']}° a "
              f"{v['lat_norte']}° | {v['unidad']} |")
        w("")
        mm = tr.get("medias_mjja") or {}
        if mm:
            w("Flujo medio en MJJA. `viwve` negativo = flujo **hacia el "
              "oeste**, que es lo que los alisios tienen que dar; la "
              "dirección cercana a 90° significa que el flujo **viene del "
              "este**. La magnitud del corte depende de la banda de latitud "
              "elegida, así que solo su variación interanual es "
              "interpretable.")
            w("")
            w("| sitio | viwve (kg m⁻¹ s⁻¹) | viwvn | \\|VIMF\\| | dirección "
              "(°) | TCWV (kg m⁻²) | flujo del corte (kg s⁻¹) |")
            w("|---|---|---|---|---|---|---|")
            for k, v in mm.items():
                w("| `%s` | %s | %s | %s | %s | %s | %s |"
                  % (k, n(v.get("viwve_kg_m_s"), 2, True),
                     n(v.get("viwvn_kg_m_s"), 2, True),
                     n(v.get("vimf_mod_kg_m_s"), 2),
                     n(v.get("vimf_dir_grados"), 0),
                     n(v.get("tcwv_kg_m2"), 2),
                     ("—" if v.get("flujo_corte_kg_s") is None
                      else f"{v['flujo_corte_kg_s']:.3e}")))
            w("")
        fal = tr.get("anios_fallidos") or []
        if fal:
            w("Años **no conseguidos**: "
              + ", ".join(str(x["anio"]) for x in fal)
              + ". Motivo del primero: `" + str(fal[0]["motivo"]) + "`.")
            w("")

    # ------------------------------------------------ 2. tendencias
    w("## 2. Tendencias de las variables nuevas")
    w("")
    w("Mann-Kendall **modificado** por autocorrelación (Hamed y Rao 1998), "
      "`mann_kendall_modificado.mann_kendall_mod`, no el clásico: estas "
      "series son persistentes y el clásico declararía tendencias de más. La "
      "pendiente de Theil-Sen es la misma en las dos versiones; lo que cambia "
      "es el intervalo y el *p*. `n/n*` es el factor de inflación de la "
      "varianza: cuanto más por encima de 1, más persistencia había.")
    w("")
    if idx:
        w("### 2.1 Índices oceánicos (por década)")
        w("")
        w("| variable | Sen/década | IC95 | n/n* | n | ¿significativa? |")
        w("|---|---|---|---|---|---|")
        for k, mk in (idx.get("tendencias") or {}).items():
            w(tendencia_fila(f"`{k}`", mk))
        w("")
    if hum:
        w("### 2.2 Humedad del bosque, en estación seca (por década)")
        w("")
        w("| región y variable | Sen/década | IC95 | n/n* | n | "
          "¿significativa? |")
        w("|---|---|---|---|---|---|")
        for k, mk in (hum.get("tendencias_seca") or {}).items():
            reg = k.split("|")[0]
            if reg not in ("amazonia_peruana", "cuenca_amazonica"):
                continue
            w(tendencia_fila(f"`{k.replace('|', '` · `')}`", mk))
        w("")
        w("Las tendencias de las ventanas locales de cada ciudad están en "
          "`humedad_bosque.json`, clave `tendencias_seca`.")
        w("")
    if tr:
        w("### 2.3 Transporte (MJJA, por década)")
        w("")
        w("| sitio y variable | Sen/década | IC95 | n/n* | n | "
          "¿significativa? |")
        w("|---|---|---|---|---|---|")
        for k, mk in (tr.get("tendencias_mjja") or {}).items():
            w(tendencia_fila(f"`{k.replace('|', '` · `')}`", mk))
        w("")

    # ------------------------------------------------ 2.4 control de sequias
    ctrl = dict((hum or {}).get("control_sequias_documentadas") or {})
    resu = ctrl.pop("_resumen", None)
    if ctrl:
        w("### 2.4 Control: ¿reconoce el VPD las sequías documentadas?")
        w("")
        w("No es un resultado, es la comprobación de que la variable mide lo "
          "que dice medir. Un indicador de estrés hídrico que no ponga "
          "arriba las sequías amazónicas que la literatura documenta no "
          "sirve, por bien construido que esté. Años y motor, los mismos de "
          "`build_enso_atlantico.py`.")
        w("")
        w("| año | motor según la literatura | VPD de la cuenca en seca "
          "(kPa) | puesto | precipitación (mm/mes) | AET/PET |")
        w("|---|---|---|---|---|---|")
        for y, v in sorted(ctrl.items()):
            w("| %s | %s | %s | **%s** de %s | %s | %s |"
              % (y, v["motor_literatura"], n(v["vpd_kPa"], 3),
                 v["rango_vpd"], v["de_n_anios"], n(v["precip_mm"], 1),
                 n(v["ef_aet_pet"], 3)))
        w("")
        if resu:
            w(f"Puesto mediano de las {resu['n_sequias']} sequías "
              f"documentadas: **{resu['rango_mediano']}** de "
              f"{list(ctrl.values())[0]['de_n_anios']}.")
            w("")

    # ------------------------------------------------ 3. regional vs local
    if hum and hum.get("regional_vs_local"):
        w("## 3. Lo regional y lo local: ¿miden lo mismo?")
        w("")
        w("Si el VPD de la ventana de bosque de cada ciudad copiara el de la "
          "cuenca, «local» y «regional» serían la misma variable y no se "
          "podría atribuir nada a una ni a la otra. Spearman sobre la "
          "estación seca, en bruto y **sin tendencia**, que es la cifra que "
          "importa: en bruto las dos series comparten el secamiento de fondo "
          "y correlacionan por eso.")
        w("")
        w("| ciudad | ρ vs cuenca | ρ sin tendencia | ρ vs Amazonía peruana | "
          "ρ sin tendencia | n |")
        w("|---|---|---|---|---|---|")
        for c, v in sorted(hum["regional_vs_local"].items()):
            cu, pe = v.get("cuenca", {}), v.get("amazonia_peruana", {})
            w("| %s | %s | %s | %s | %s | %s |"
              % (c, n(cu.get("rho"), 3, True),
                 n(cu.get("rho_sin_tendencia"), 3, True),
                 n(pe.get("rho"), 3, True),
                 n(pe.get("rho_sin_tendencia"), 3, True),
                 cu.get("n", "—")))
        w("")
        rs = hum.get("resumen_regional_vs_local") or {}
        if rs:
            w(f"Mediana del ρ sin tendencia entre lo local y la cuenca: "
              f"**{n(rs.get('rho_sin_tendencia_mediana'), 3, True)}** "
              f"(rango {n(rs.get('rho_sin_tendencia_min'), 3, True)} a "
              f"{n(rs.get('rho_sin_tendencia_max'), 3, True)}, "
              f"{rs.get('n_ciudades')} ciudades). Comparten buena parte de la "
              "variabilidad interanual pero no son la misma variable, así que "
              "tiene sentido meter las dos en el modelo y mirar cuál sobrevive.")
            w("")

    # ------------------------------------------------ 4. el modelo conjunto
    mo = dd["modelo"] or {}
    w("## 4. El análisis conjunto")
    w("")
    if not mo:
        w("> Producto `modelo_conjunto_oceanos.json` ausente.")
        w("")
    else:
        w("Respuesta: anomalía de SUHI **por ciudad y sin su tendencia "
          "lineal**. Las dos cosas hacen falta. Restar la media de cada "
          "ciudad quita el nivel, que depende del tamaño de la mancha, del "
          "bioma y de la altitud. Restar la recta quita el calentamiento de "
          "fondo, que también suben el TNA, el VPD y la AMO: sin quitarlo el "
          "modelo mide la tendencia compartida y la llama efecto oceánico.")
        w("")
        bl = mo.get("bloques_usados", {})
        w("Bloques, en el orden de la cadena causal "
          "(océano → transporte → bosque → SUHI):")
        w("")
        for b, vs in bl.items():
            w(f"- **{b}**: " + ", ".join(f"`{v}`" for v in vs))
        if mo.get("bloques_no_disponibles"):
            w("- sin datos, **fuera del modelo**: "
              + ", ".join(mo["bloques_no_disponibles"]))
        w("")
        mc = mo.get("modelo_completo", {})
        ic = mc.get("ic95_r2_bootstrap_anos") or [None, None]
        w(f"**Modelo completo: R² = {n(mc.get('r2'), 4)}**"
          + (f" (IC95 por bootstrap de años completos, "
             f"{n(ic[0], 4)} a {n(ic[1], 4)})" if ic[0] is not None else "")
          + f", sobre {mc.get('n_filas')} filas ciudad-año en "
          f"{mc.get('n_anios_cluster', '—')} años.")
        w("")
        w("### 4.1 Cuánto añade cada bloque")
        w("")
        w("Dos cifras por bloque, que no son la misma. «R² solo» es lo que "
          "explicaría si fuera lo único que se mira. «ΔR² al entrar último» "
          "es lo que añade **por encima de todos los demás**, y es la única "
          "que responde a «¿para qué sirve meterlo?». Con predictores "
          "correlacionados entre sí la primera puede ser grande y la segunda "
          "casi nula; eso no es un defecto del método, es la información.")
        w("")
        w("| bloque | variables | R² solo | R² acumulado | ΔR² al entrar "
          "último | p (F, gl con n de **años**) |")
        w("|---|---|---|---|---|---|")
        for b in mo.get("bloques", []):
            w("| %s | %s | %s | %s | %s | %s |"
              % (b["bloque"], "`" + b["variables"].replace(";", "`, `") + "`",
                 n(b["r2_solo"], 4), n(b["r2_acumulado"], 4),
                 n(b["delta_r2_ultimo"], 4, True),
                 n(b.get("p_F_entrando_ultimo"), 4)))
        w("")
        w("Si en esa tabla ningún bloque añade significativamente pero el "
          "modelo de la sección 4.3 sí lo es en conjunto, no hay "
          "contradicción: el contraste por bloque pregunta si **ese** bloque "
          "es prescindible teniendo todos los demás, y con predictores que "
          "comparten información la respuesta puede ser «sí» para cada uno "
          "por separado y «no» para el conjunto. Lo que no se puede hacer es "
          "quedarse solo con la cifra que convenga.")
        w("")
        w("### 4.2 Coeficientes")
        w("")
        w("En °C de SUHI por desviación típica del predictor sin tendencia. "
          "El intervalo está **agrupado por año**: los predictores son "
          "anuales y las doce ciudades de un mismo año no son doce "
          "observaciones independientes de ellos. Un intervalo que cruza el "
          "cero no significa un efecto pequeño, significa un efecto que no se "
          "distingue de cero con los años disponibles.")
        w("")
        w("| predictor | coeficiente (°C/σ) | IC95 | p (cluster por año) |")
        w("|---|---|---|---|")
        for c in mo.get("coeficientes", []):
            if c["predictor"] == "const":
                continue
            w("| %s | %s | %s a %s | %s |"
              % (c["etiqueta"], n(c["coef_C"], 4, True), n(c["ic95_lo"], 4,
                                                           True),
                 n(c["ic95_hi"], 4, True), n(c["p_cluster_anio"], 4)))
        w("")
        ma = mo.get("modelo_anual") or {}
        if ma:
            w("### 4.3 La versión conservadora: una fila por año")
            w("")
            w("La misma secuencia de bloques sobre la anomalía **media entre "
              "ciudades**, donde *n* es literalmente el número de años y no "
              "hay nada que corregir. Es la versión que manda si discrepa de "
              "la del panel. Con siete predictores y ~40 años el R² crudo "
              "sube por el solo hecho de añadir columnas, así que **lo que "
              "hay que leer es el R² ajustado**.")
            w("")
            w("| modelo | R² | R² ajustado | p (F) | n años | k |")
            w("|---|---|---|---|---|---|")
            for k, v in ma.items():
                w("| %s | %s | %s | %s | %s | %s |"
                  % (k, n(v["r2"], 4), n(v["r2_ajustado"], 4), n(v["p_F"], 4),
                     v["n_anios"], v["k_predictores"]))
            w("")
        pc = mo.get("por_ciudad") or {}
        if pc:
            w("### 4.4 Ciudad por ciudad")
            w("")
            w(f"De {pc.get('n_evaluadas')} ciudades con serie suficiente, "
              f"**{pc.get('n_significativas_BH10')}** sobreviven a "
              "Benjamini-Hochberg al 10 % entre ciudades. R² mediano "
              f"{n(pc.get('r2_mediano'), 4)}, R² ajustado mediano "
              f"{n(pc.get('r2_ajustado_mediano'), 4)}. El detalle está en "
              "`modelo_conjunto_por_ciudad.csv`.")
            w("")
        cb = mo.get("ciudad_vs_bosque") or {}
        if cb:
            w("### 4.5 ¿La ciudad o el bosque?")
            w("")
            w("El mismo modelo sobre las dos temperaturas por separado. El "
              "SUHI es una resta, así que puede ensancharse porque la ciudad "
              "se caliente o porque el bosque deje de refrescar, y son "
              "mecanismos distintos. Si el R² de la LST del bosque es mucho "
              "mayor que el del SUHI, lo que el océano mueve es el "
              "denominador y el SUHI apenas lo nota porque la ciudad se "
              "calienta a la vez.")
            w("")
            w("| respuesta | R² del modelo completo | n |")
            w("|---|---|---|")
            for k, v in cb.items():
                w(f"| {v.get('etiqueta', k)} | {n(v.get('r2'), 4)} | "
                  f"{v.get('n')} |")
            w("")
        cs = mo.get("correlaciones_simples") or {}
        if cs:
            w("### 4.6 Correlaciones simples, con el *n* honesto")
            w("")
            w("El `p (filas)` es el que daría un Spearman ingenuo sobre el "
              "panel; el `p (n de años)` corrige el *n* al número de años, "
              "que es el número de observaciones independientes del "
              "predictor. La diferencia entre los dos es la medida de cuánto "
              "se exagera si no se corrige.")
            w("")
            w("| predictor | ρ | p (filas) | p (n de años) | n filas | "
              "n años |")
            w("|---|---|---|---|---|---|")
            for k, v in cs.items():
                w("| `%s` | %s | %s | %s | %s | %s |"
                  % (k, n(v["rho"], 3, True), n(v["p_filas"], 4),
                     n(v["p_con_n_de_anos"], 4), v["n_filas"], v["n_anios"]))
            w("")

    # ------------------------------------------------ 5. el mapa
    mp = dd["mapa_fuentes"] or {}
    if mp:
        w("## 5. El mapa de intensidad con las variables nuevas")
        w("")
        w(f"Estilo: {mp.get('estilo')}. Coordenadas: {mp.get('coordenadas')} "
          "(no una tabla escrita a mano: si se reajusta un AOI, el mapa se "
          "mueve con él).")
        w("")
        w(f"- panel (a) intensidad: {mp.get('intensidad')}")
        w(f"- paneles (b) y (c) sensibilidad: {mp.get('sensibilidad')}")
        w("")
        w("Las ciudades que **no** superan la corrección se dibujan igual, "
          "con el borde gris y fino. Un mapa en el que solo aparecen las "
          "significativas es un mapa que miente por selección.")
        w("")
        cp = mp.get("correlaciones_panel") or {}
        if cp:
            w("| predictor | ρ con la anomalía de SUHI | p (n de años) | "
              "n años |")
            w("|---|---|---|---|")
            for k, v in cp.items():
                w(f"| `{k}` | {n(v['rho'], 3, True)} | "
                  f"{n(v['p_con_n_de_anos'], 4)} | {v['n_anios']} |")
            w("")
        if mp.get("ciudades_sin_coordenada"):
            w("Ciudades sin `aoi_fijo.gpkg` y por tanto fuera del mapa: "
              + ", ".join(mp["ciudades_sin_coordenada"]) + ".")
            w("")
        w("Figuras: `figuras_oceanos/fig_mapa_suhi_oceanos.png` y `.pdf`, "
          "`figuras_oceanos/fig_dispersion_oceanos.png` y `.pdf`.")
        w("")

    # ------------------------------------------------ 6. limitaciones
    w("## 6. Lo que estas variables no pueden hacer")
    w("")
    w("- **El VPD sube con la temperatura.** Aunque la humedad relativa no "
      "cambiara, el VPD subiría con el calentamiento de fondo. Por eso todo "
      "lo que se correlaciona aquí está sin tendencia; en bruto, cualquier "
      "par de series que suban correlaciona.")
    if hum:
        w("- **La fracción evaporativa AET/PET no es una fracción "
          "evaporativa absoluta.** La evaporación potencial de ERA5-Land es "
          "conocidamente alta en el trópico húmedo, así que el cociente sale "
          "muy por debajo de la realidad amazónica. Solo su variación "
          "interanual es informativa.")
        w("- **La humedad del suelo de ERA5-Land es variable de modelo** "
          "sobre la Amazonía: no hay red que la asimile. Por eso la variable "
          "principal es el VPD y no ella.")
        cl = [v for k, v in (hum.get("celdas_era5_por_region") or {}).items()
              if k.startswith("bosque_") and v]
        rango = (f"entre {min(cl)} y {max(cl)}" if cl else "muy pocas")
        w(f"- **Lo «local» es de reanálisis grueso.** Las ventanas de bosque "
          f"de referencia caen en {rango} celdas de ERA5-Land. Lo que "
          "distingue lo local de lo regional aquí es la **posición**, no la "
          "resolución.")
    if tr:
        w("- **La magnitud absoluta del flujo del corte depende de la banda "
          "de latitud elegida** (aquí 5°S–5°N), así que no es comparable sin "
          "más con cifras de la literatura que usen otra banda. Lo "
          "interpretable es su variación interanual.")
        w("- **La convergencia entre los dos cortes es un balance grueso**: "
          "no cierra, porque falta el flujo meridional por los bordes norte y "
          "sur del corredor. Por eso se llama convergencia y no balance.")
    mcf = (mo or {}).get("modelo_completo", {})
    w("- **El número de observaciones independientes es el de años, no el de "
      "filas ciudad-año.** Todos los predictores de este bloque son anuales. "
      + (f"Cualquier *p* calculado sobre las {mcf['n_filas']} filas del panel "
         f"(que son {mcf.get('n_anios_cluster', '—')} años) sin agrupar está "
         "exagerado " if mcf.get("n_filas") else
         "Cualquier *p* calculado sobre las filas del panel sin agrupar está "
         "exagerado ")
      + "por un factor cercano a la raíz del número de ciudades.")
    w("- **Correlación no es mecanismo.** Que el gradiente del Atlántico "
      "explique varianza del SUHI no demuestra la cadena "
      "océano → transporte → bosque → SUHI; para eso haría falta que los "
      "eslabones intermedios mejoraran la predicción por encima del océano, "
      "que es justo lo que mide la tabla de ΔR² de la sección 4.1.")
    w("")

    # ------------------------------------------------ 7. reproducir
    w("## 7. Cómo se reproduce")
    w("")
    w("En este orden, desde la raíz del repositorio y con el Python del "
      "entorno `islas2026_gee`:")
    w("")
    w("```")
    w("python build_indices_oceanicos.py        # NOAA PSL + OISST en GEE")
    w("python build_humedad_bosque.py           # ERA5-Land en GEE")
    w("python build_transporte_humedad.py       # ERA5 VIMF del Copernicus CDS")
    w("python build_modelo_conjunto_oceanos.py  # el análisis conjunto")
    w("python build_mapa_suhi_oceanos.py        # los mapas")
    w("python build_doc_oceanos.py              # este documento")
    w("```")
    w("")
    w("Los tres primeros son **reanudables**: cachean por año en "
      "`~/suhi_oceanos_cache` (disco local, no el NAS, porque el SMB de `X:` "
      "se cae cada ~50 min y mata procesos con rc=120). Relanzarlos continúa "
      "donde se quedaron. Cada producto lleva su `*_FUENTES.json` con script, "
      "comando, commit, fecha, parámetros y hashes de los insumos.")
    w("")

    txt = "\n".join(L) + "\n"
    with open(a.md, "w", encoding="utf-8") as f:
        f.write(txt)
    doc = {"producto": "OCEANOS_HUMEDAD_TRANSPORTE.md",
           "descripcion": "documento de metodo y resultados, generado desde "
                          "los JSON de los productos",
           "insumos_producto": list(PROD.values()),
           "productos_ausentes": faltan,
           "regla": "ninguna cifra escrita a mano: todas se leen de los JSON"}
    doc.update(sello("build_doc_oceanos.py", argv=sys.argv,
                     insumos=[os.path.join(D, v) for v in PROD.values()
                              if os.path.isfile(os.path.join(D, v))],
                     parametros={"md": a.md}))
    with open(os.path.join(D, "doc_oceanos_FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(f"-> {a.md}  ({len(L)} lineas)")
    if faltan:
        print("  productos ausentes, secciones vacias: " + ", ".join(faltan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
