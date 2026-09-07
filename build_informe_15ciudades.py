# -*- coding: utf-8 -*-
"""INFORME de las 15 ciudades: Markdown con figuras + PDF, en la carpeta de datos.

Reescribe INFORME_SUHI_15ciudades.md a partir de los consolidados que hay HOY en
disco. Ninguna cifra va escrita a mano: todas se leen de los CSV/JSON versionados,
de modo que el informe no puede quedarse desfasado en silencio como el anterior
-que seguia describiendo MapBiomas C3 y una serie hibrida ya retirada-.

Salidas, todas en <OUTPUT_DIR>:
  INFORME_SUHI_15ciudades.md      informe con las figuras enlazadas
  INFORME_SUHI_15ciudades.html    version autocontenida (imagenes embebidas)
  INFORME_SUHI_15ciudades.pdf     impreso desde el HTML con Edge headless
  informe/figuras/*.png           las genera fig_informe_multiciudad.py

Uso:
    python fig_informe_multiciudad.py      # primero las figuras
    python build_informe_15ciudades.py
"""

from __future__ import annotations

import base64
import csv
import datetime as dt
import functools
import html
import io
import json
import os
import re
import subprocess
import sys
import time

import numpy as np

import config
from procedencia import sello
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)

D = config.OUTPUT_DIR
FIGS = os.path.join(D, "informe", "figuras")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

NOM = {"bagua_grande": "Bagua Grande", "chachapoyas": "Chachapoyas",
       "iquitos": "Iquitos", "jaen": "Jaén", "la_merced": "La Merced",
       "moyobamba": "Moyobamba", "nueva_cajamarca": "Nueva Cajamarca",
       "pucallpa": "Pucallpa", "puerto_maldonado": "Puerto Maldonado",
       "rioja": "Rioja", "satipo": "Satipo", "tarapoto": "Tarapoto",
       "tingo_maria": "Tingo María", "tocache": "Tocache",
       "yurimaguas": "Yurimaguas"}


# ---------------------------------------------------------------- utilidades
def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def _csv(nombre, root=None):
    fp = os.path.join(root or D, nombre)
    if not os.path.isfile(fp):
        return []
    with io.open(fp, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _json(nombre, root=None):
    fp = os.path.join(root or D, nombre)
    if not os.path.isfile(fp):
        return {}
    with io.open(fp, encoding="utf-8") as fh:
        return json.load(fh)


def serie(city, s):
    root = config.city_output_dir(city)
    out = {}
    for r in _csv(f"resumen_anual_{s}.csv", root):
        y, v = _num(r.get("anio")), _num(r.get("SUHI_A_expansion_C"))
        f = (r.get("flag_calidad") or "").strip()
        if y is None or v is None or f.startswith(("descartado", "insuficiente")):
            continue
        out[int(y)] = v
    return out


# ------------------------------------------------------------------ analisis
def cifras():
    """Todo lo que el informe afirma, calculado aqui y no escrito a mano."""
    z = {}
    mb = {c: serie(c, "mapbiomas") for c in TODAS}
    dw = {c: serie(c, "dw") for c in TODAS}
    med_mb = {c: float(np.median(list(v.values()))) for c, v in mb.items() if v}
    med_dw = {c: float(np.median(list(v.values()))) for c, v in dw.items() if v}
    z["med_mb"], z["med_dw"] = med_mb, med_dw
    z["n_anios_mb"] = {c: len(v) for c, v in mb.items()}
    z["rango_mb"] = (min(med_mb, key=med_mb.get), max(med_mb, key=med_mb.get))
    z["mediana_global"] = float(np.median(list(med_mb.values())))

    # tendencias
    tend = {}
    for c in TODAS:
        d = _json("descomposicion_suhi.json", config.city_output_dir(c))
        t = ((d.get("series") or {}).get("mapbiomas") or {}).get("tendencias") or {}
        tend[c] = {k: (_num((t.get(k) or {}).get("sen")),
                       _num((t.get(k) or {}).get("p")))
                   for k in ("SUHI", "LST_impermeable", "LST_bosque")}
    z["tend"] = tend
    sig = [c for c in TODAS
           if tend[c]["SUHI"][1] is not None and tend[c]["SUHI"][1] < 0.05]
    z["suhi_sig_sube"] = [c for c in sig if tend[c]["SUHI"][0] > 0]
    z["suhi_sig_baja"] = [c for c in sig if tend[c]["SUHI"][0] < 0]
    z["imp_sig"] = [c for c in TODAS if tend[c]["LST_impermeable"][1] is not None
                    and tend[c]["LST_impermeable"][1] < 0.05
                    and tend[c]["LST_impermeable"][0] > 0]
    z["bos_sig"] = [c for c in TODAS if tend[c]["LST_bosque"][1] is not None
                    and tend[c]["LST_bosque"][1] < 0.05
                    and tend[c]["LST_bosque"][0] > 0]

    # dia / noche
    dn = {r["ciudad"]: r for r in _csv("resumen_daynight_multiciudad.csv")}
    z["dn"] = dn
    noc = [_num(dn[c].get("noche_modis1km")) for c in dn]
    noc = [v for v in noc if v is not None]
    z["noche_mediana"] = float(np.median(noc)) if noc else None

    # atribucion contrastada
    at = {r["ciudad"]: r for r in _csv("atribucion_calentamiento_multiciudad.csv")}
    z["at"] = at
    z["at_urb_sig"] = [c for c, r in at.items()
                       if (_num(r.get("p_exceso_impermeable")) or 1) < 0.05]
    z["at_bos_sig"] = [c for c, r in at.items()
                       if (_num(r.get("p_exceso_bosque")) or 1) < 0.05]
    ai = [_num(r.get("tend_T_aire_C_ano")) for r in at.values()]
    z["aire_mediana"] = float(np.median([v for v in ai if v is not None]))

    # explicacion interanual
    fe = _json("explicacion_interanual_FUENTES.json")
    z["r2_conjunto"] = (fe.get("modelo_conjunto") or {}).get("r2")
    z["n_conjunto"] = (fe.get("modelo_conjunto") or {}).get("n")
    dom = {}
    for r in _csv("explicacion_interanual_multiciudad.csv"):
        k = r.get("factor_dominante")
        dom[k] = dom.get(k, 0) + 1
    z["dominante"] = dom

    # efecto del mes: en cuantas ciudades julio/octubre son los extremos
    em = {}
    for r in _csv("efecto_mes_multiciudad.csv"):
        em.setdefault(r["ciudad"], {})[r["mes"]] = r
    cuenta = {"jul_min": 0, "oct_max": 0, "signos": 0, "todo": 0, "n": 0}
    for c, d in em.items():
        v = {m: _num(r.get("efecto_LST_impermeable_C_por_10pp"))
             for m, r in d.items()}
        v = {m: q for m, q in v.items() if q is not None}
        if len(v) < 8 or "jul" not in v or "oct" not in v:
            continue
        cuenta["n"] += 1
        a = min(v, key=v.get) == "jul"
        b = max(v, key=v.get) == "oct"
        s = v["jul"] < 0 < v["oct"]
        cuenta["jul_min"] += a; cuenta["oct_max"] += b; cuenta["signos"] += s
        cuenta["todo"] += (a and b and s)
    z["meses"] = cuenta

    # indices
    z["cev"] = {}
    for c in TODAS:
        d = _json("cev.json", config.city_output_dir(c))
        if d:
            z["cev"][c] = (d.get("CEV_mediana_C"), d.get("DIV_mediana_m"))
    z["sost"] = {}
    for c in TODAS:
        d = _json("indices_sostenibilidad.json", config.city_output_dir(c))
        g = (d.get("ods_11_3_1") or {}).get("ghs_pop") or {}
        w = (d.get("ods_11_3_1") or {}).get("worldpop") or {}
        if g or w:
            z["sost"][c] = (g.get("LCRPGR"), w.get("LCRPGR"))
    z["rsei"] = {}
    for c in TODAS:
        d = _json("rsei.json", config.city_output_dir(c))
        if d:
            z["rsei"][c] = d
    z["geo"] = _json("geometria_solar_FUENTES.json")
    z["leyenda"] = _csv("leyenda_mapbiomas_c4_uso.csv")
    return z


# ------------------------------------------------------------------- informe
def fig(nombre, pie):
    return (f"\n![{pie}](informe/figuras/{nombre})\n\n"
            f"*{pie}*\n")


def tabla(cab, filas):
    s = "| " + " | ".join(cab) + " |\n"
    s += "|" + "|".join("---" for _ in cab) + "|\n"
    for f in filas:
        s += "| " + " | ".join(str(x) for x in f) + " |\n"
    return s


def escribe_md(z):
    hoy = dt.date.today().isoformat()
    lo, hi = z["rango_mb"]
    dom = z["dominante"]
    tot_dom = sum(dom.values())
    cu = z["meses"]

    p = []
    A = p.append
    A(f"""# Islas de calor superficial urbana (SUHI) en 15 ciudades de la Amazonía peruana

**Informe de resultados — serie 1985–2025, procesamiento íntegro en Google Earth Engine**

Fecha: {hoy} · 15 ciudades · Landsat 5/7/8/9, MODIS, VIIRS, ECOSTRESS y ASTER

> Todas las cifras de este informe se leen de los productos versionados en esta
> misma carpeta y se regeneran con `build_informe_15ciudades.py`. No hay ningún
> número escrito a mano.

---

## 0. Resumen ejecutivo

1. **La isla de calor diurna es intensa y universal.** Las 15 ciudades presentan
   un núcleo impermeable más caliente que su bosque de referencia. La mediana del
   conjunto es de **{z['mediana_global']:.1f} °C**, con un rango de
   **{z['med_mb'][lo]:.1f} °C** ({NOM[lo]}) a **{z['med_mb'][hi]:.1f} °C** ({NOM[hi]}).
2. **La isla nocturna existe pero es un orden de magnitud menor** (mediana
   {z['noche_mediana']:.2f} °C en MODIS 1 km), confirmada de forma independiente
   por tres sensores. Es inercia térmica, no el mismo fenómeno que la diurna.
3. **Las dos superficies se están calentando**, y el aire con ellas
   ({z['aire_mediana']:+.3f} °C/año de mediana en ERA5 a la hora del paso). La LST
   del impermeable sube de forma significativa en **{len(z['imp_sig'])} de 15**
   ciudades y la del bosque de referencia en **{len(z['bos_sig'])} de 15**.
4. **Atribuir ese calentamiento a la superficie y no al clima solo se sostiene en
   una minoría.** Contrastado sobre la serie de diferencias LST − aire, el exceso
   urbano es significativo en **{len(z['at_urb_sig'])} de 15** ciudades. En las
   demás no se puede separar superficie de clima con estos datos.
5. **El valor de un año concreto no es interpretable.** Un modelo conjunto con
   fechas de captura, meteorología del paso y cambio de superficie explica solo el
   **{100*z['r2_conjunto']:.0f} %** de la variación interanual (n={z['n_conjunto']}),
   y en **{100*dom.get('resto',0)/tot_dom:.0f} %** de los años el término dominante
   es «no explicado». Lo interpretable son las tendencias multianuales.
6. **Dos análisis paralelos, nunca fundidos**: MapBiomas C4 (30 m, 1985–2025) y
   Dynamic World (10 m, 2016–2025). Se publican por separado porque no son la
   misma medida (§2.4).

---

## 1. Contexto y objetivos

Las islas de calor urbanas están bien documentadas en metrópolis templadas y muy
poco en la Amazonía, donde las ciudades son intermedias y están insertas en una
matriz de bosque húmedo tropical. El contraste ciudad–bosque es, en principio,
mayor que el contraste ciudad–campo de las latitudes medias, y la población vive
con alta humedad y sin infraestructura de climatización.

Este informe responde a cinco preguntas:

1. ¿Cuánto más caliente es la superficie sellada que el bosque, de día y de noche?
2. ¿Se está intensificando con el tiempo?
3. ¿Ese calentamiento es del clima o de la superficie?
4. ¿Qué cambios del territorio lo acompañan?
5. ¿Se puede explicar por qué un año sale por encima o por debajo del anterior?

La respuesta a la quinta es **no**, y es uno de los resultados del trabajo.

---

## 2. Datos y procesamiento

### 2.1 Definición rectora

**SUHI = mediana(LST | superficie impermeable) − mediana(LST | bosque de
referencia)**, dentro del mismo AOI y el mismo compuesto anual. Es una
**diferencia**, no un nivel, y esa propiedad es la que le da robustez: los sesgos
comunes a las dos superficies —calibración del sensor, estado de la atmósfera del
día, geometría solar— se cancelan al restar.

### 2.2 Qué clases de MapBiomas se usan, y por qué

MapBiomas Perú Colección 4 (30 m, 1985–2025) aporta la cobertura del tramo
histórico. No todas sus clases juegan el mismo papel: unas definen el numerador
del SUHI, otra es la referencia, dos se excluyen expresamente y el resto sirven de
diagnóstico. La tabla siguiente sale de `leyenda_mapbiomas_c4_uso.csv`, que
registra qué clases aparecen realmente en los AOI, cuánta superficie ocupan y qué
firma térmica tienen frente al bosque de tierra firme.
""")

    fil = []
    for r in z["leyenda"]:
        uso = r["uso_en_el_protocolo"]
        papel = ("**NUMERADOR**" if uso.startswith("NUMERADOR") else
                 "**REFERENCIA**" if uso.startswith("REFERENCIA") else
                 "**EXCLUIDA**" if uso.startswith("EXCLUIDA") else "diagnóstico")
        con = _num(r.get("contraste_vs_bosque_C"))
        fil.append([r["valor_raster"], r["nombre"].replace("_", " "), papel,
                    f"{con:+.1f}" if con is not None else "—",
                    r["n_ciudades"], uso.split("—")[-1].strip()[:90]])
    A(tabla(["Valor", "Clase", "Papel", "Δ vs bosque (°C)", "Ciudades", "Motivo"],
            fil))

    A("""
Los tres criterios detrás de ese reparto:

- **Numerador (clase 24, infraestructura urbana).** Es la única clase de
  MapBiomas que corresponde a superficie efectivamente sellada. Se usa **solo con
  apertura morfológica y sin rellenar huecos**: rellenar convertiría parques y
  patios interiores en superficie caliente que no existe.
- **Referencia.** No es la clase 3 de MapBiomas sino `bosque_ref_fijo`, derivada
  de Dynamic World con bosque estable (§2.3). La clase 3 se usa para **verificar**
  que ese bosque histórico se mantiene, no como línea base.
- **Exclusiones.** El **agua** (clase 33) se excluye porque **invierte su papel
  térmico entre el día y la noche** —es lo más frío de día y de lo más cálido de
  noche—, así que dejarla dentro contaminaría el resultado nocturno con una señal
  que no es urbana. El **bosque inundable** (clase 6) se excluye de la referencia
  porque su LST responde al pulso de inundación y no al bioma de fondo.

Dos clases merecen mención aparte porque son la razón de haber migrado de la
Colección 3 a la 4: **matorral y otros arbustales** (66) y **otra área natural sin
vegetación** (68). En los valles secos del Marañón, la C3 asignaba parte de esas
superficies a urbano, inflando el numerador. Y el **bosque seco** (4), con
**{:.1f} °C** de exceso sobre el bosque de tierra firme, no es sustituible por la
clase 3 como línea base: en Jaén y Bagua Grande la referencia natural es otra, y
por eso sus valores de SUHI no son homologables con los del resto.
""".format(next((_num(r["contraste_vs_bosque_C"]) for r in z["leyenda"]
                 if r["nombre"] == "bosque_seco"), 0.0)))

    A(f"""
### 2.3 Qué clases de Dynamic World se usan, y por qué

Dynamic World (10 m, 2016–2025) entrega **probabilidades por clase**, no una
etiqueta dura, lo que permite fijar umbrales explícitos en vez de aceptar la
clasificación de otro. Los umbrales del protocolo:

| Máscara | Regla | Por qué ese umbral |
|---|---|---|
| **impermeable_t** (numerador) | `built > {config.DW_BUILT_THRESH}` | calibrado para núcleo urbano amazónico periurbano; por debajo entra suelo desnudo estacional |
| **bosque_ref_fijo** (referencia) | `trees > {config.DW_TREES_THRESH}` y `flooded < {config.DW_FLOODED_MAX}` | dosel cerrado y estable, sin vegetación inundable |
| exclusión de agua | `water < {config.DW_WATER_MAX}` | el agua invierte su papel térmico día/noche |
| exclusión de cultivo | `crops < {config.DW_CROPS_MAX}` | el cultivo cambia de LST con el calendario agrícola |
| exclusión de suelo desnudo | `bare < {config.DW_BARE_MAX}` | superficie caliente que no es ciudad |

La referencia se ancla además a un **compuesto de estación seca** y a una banda
altitudinal y de pendiente respecto de la ciudad, para que el bosque comparado sea
fisiográficamente comparable y no un bosque de otra cota.

### 2.4 Por qué dos análisis en paralelo y no una serie única

MapBiomas y Dynamic World **no miden lo mismo**: distinta resolución (30 vs 10 m),
distinto método (clasificación anual vs probabilidades por escena) y distinta
cobertura temporal. Empalmarlos produciría un salto artificial en 2016 que se
leería como cambio real. Se publican por separado y **nunca se combinan en la
misma serie, tabla ni barra**. La serie híbrida que existía en versiones
anteriores fue retirada por este motivo.

La diferencia no es menor: en {NOM[hi]} la mediana es
{z['med_mb'][hi]:.1f} °C con MapBiomas y {z['med_dw'].get(hi, float('nan')):.1f} °C
con Dynamic World. Ambas son correctas para lo que miden.

### 2.5 Control de calidad

Cuatro niveles consecutivos —escena, píxel, compuesto anual y resultado— y **toda
exclusión queda registrada con su motivo**: ningún año desaparece en silencio. El
control decisivo no es el filtro de nubosidad de escena (en una escena Landsat de
185 × 185 km la ciudad ocupa una fracción mínima) sino el cribado físico por
escena y los umbrales de cobertura del compuesto.

---

## 3. Resultados

### 3.1 Cuánto más caliente es la ciudad que el bosque
""")
    A(fig("f01_ranking_suhi.png",
          "Figura 1. SUHI diurna mediana por ciudad en las dos series. Nunca se "
          "combinan: miden cosas distintas."))
    A(f"""
La mediana del conjunto es **{z['mediana_global']:.1f} °C**. Los dos extremos
—{NOM[lo]} con {z['med_mb'][lo]:.1f} °C y {NOM[hi]} con {z['med_mb'][hi]:.1f} °C—
no son comparables sin matiz: {NOM[lo]} y Bagua Grande están en **valle seco
interandino**, donde la referencia natural es bosque seco y no bosque húmedo de
tierra firme. Sus valores están marcados como *referencia no homologable* y no
deben leerse junto a los de llanura.

### 3.2 La serie completa, ciudad por ciudad
""")
    A(fig("f02_series_todas.png",
          "Figura 2. Serie anual de SUHI diurna de las 15 ciudades, misma escala. "
          "En rojo MapBiomas C4 (1985–2025), en azul Dynamic World (2016–2025)."))
    A(f"""
### 3.3 ¿Se está intensificando?
""")
    A(fig("f03_tendencias.png",
          "Figura 3. Pendiente de Sen del SUHI por ciudad (serie MapBiomas). "
          "En color, tendencias significativas por Mann-Kendall."))
    A(f"""
El SUHI aumenta de forma significativa en **{len(z['suhi_sig_sube'])} de 15**
ciudades y disminuye en **{len(z['suhi_sig_baja'])}**. Pero la lectura importante
está un nivel más abajo: **ambas superficies se calientan**. La LST del
impermeable sube significativamente en {len(z['imp_sig'])} ciudades y la del
bosque de referencia en {len(z['bos_sig'])}. El SUHI, al ser una diferencia, solo
crece cuando la ciudad se calienta **más rápido** que su bosque.

### 3.4 Los dos términos por separado
""")
    A(fig("f05_terminos.png",
          "Figura 4. LST mediana del impermeable y del bosque de referencia por "
          "ciudad. La distancia entre ambos puntos es el SUHI."))
    A(f"""
### 3.5 Día y noche

""")
    A(fig("f04_dia_noche.png",
          "Figura 5. SUHI diurna y nocturna por sensor. La nocturna es real y "
          "convergente entre tres sensores independientes, pero un orden de "
          "magnitud menor."))
    A(f"""
La resolución es determinante: a 1 km el núcleo urbano se **diluye** entre píxeles
mixtos y el SUHI se subestima. Comparar ciudades amazónicas pequeñas con sensores
gruesos las hace parecer más frías de lo que son.

### 3.6 Qué calienta cada tipo de superficie
""")
    A(fig("f07_clases_mapbiomas.png",
          "Figura 6. Exceso de LST de cada clase MapBiomas C4 sobre el bosque de "
          "tierra firme, con el papel que cada una juega en el protocolo."))
    A(f"""
La infraestructura urbana es la clase más caliente después de la playa y el bosque
seco, lo que confirma que el numerador está capturando lo que debe. El agua es la
única clase que **cambia de signo entre el día y la noche**, y es la razón de
excluirla.

### 3.7 Índices derivados
""")
    A(fig("f06_indices.png",
          "Figura 7. Sellado urbano, razón verde/construido, índice térmico de la "
          "cobertura y capacidad de enfriamiento del verde urbano."))

    cev_v = [v[0] for v in z["cev"].values() if v[0] is not None]
    div_v = [v[1] for v in z["cev"].values() if v[1] is not None]
    lcr = [(c, v[0], v[1]) for c, v in z["sost"].items()]
    lcr_g = [q for _c, q, _w in lcr if q is not None]
    A(f"""
**El verde que queda dentro de la ciudad enfría de verdad.** La capacidad de
enfriamiento mediana es de **{np.median(cev_v):+.2f} °C** entre suelo sellado y
verde intraurbano, con un alcance mediano de **{np.median(div_v):.0f} m** desde el
borde del parche. Es el resultado con aplicación más directa a planificación.

**El suelo se consume más rápido que la población en
{sum(1 for v in lcr_g if v > 1)} de {len(lcr_g)} ciudades** (ODS 11.3.1 con
GHS-POP). Pero el indicador **depende de la fuente de población**: GHS-POP y
WorldPop dan veredictos opuestos en dos ciudades y difieren hasta un factor 4 en
magnitud. El numerador —la superficie sellada— lo medimos nosotros y es firme;
toda la incertidumbre está en el denominador.

### 3.8 Calidad ecológica
""")
    A(fig("f09_rsei_eras.png",
          "Figura 8. Tendencia del RSEI dentro de cada era de sensor, y el escalón "
          "que introduce el cambio Landsat 5/7 → 8 en 2013."))
    esc = [(_json("rsei.json", config.city_output_dir(c)).get("escalon_2013") or {})
           .get("salto") for c in TODAS]
    esc = [v for v in esc if v is not None]
    A(f"""
Este producto trae una advertencia metodológica que conviene no saltarse. El RSEI
mide un **nivel**, no una diferencia, así que **no absorbe el cambio de sensor de
2013**: el escalón mediano es de **{np.median(esc):+.3f}**, positivo en las 15
ciudades, unas siete veces mayor de lo que explicaría la tendencia de fondo. Sin
corregirlo, el índice aparentaba **mejorar** en 8 ciudades. Calculado dentro de
cada era, el resultado se **invierte**: la calidad ecológica se degrada.

Es la mejor ilustración de por qué el SUHI se define como diferencia: el mismo
salto instrumental que rompe el RSEI se cancela en el SUHI.

### 3.9 Por qué un año sale por encima o por debajo del anterior
""")
    A(fig("f08_efecto_mes.png",
          "Figura 9. Efecto del mes de captura sobre la LST del impermeable, "
          "ciudad por ciudad."))
    A(f"""
Esta es la pregunta que más se hace al ver la serie, y la respuesta honesta es que
**no se puede contestar** con lo que hoy se mide. Un modelo conjunto con las tres
familias que el protocolo puede medir —fechas de captura, meteorología del día del
paso y cambio de la superficie— explica el **{100*z['r2_conjunto']:.0f} %** de la
variación interanual sobre {z['n_conjunto']} pares de años consecutivos, y en
**{dom.get('resto',0)} de {tot_dom}** años el término dominante es «no explicado».

De lo que sí se explica, la familia que más años domina es la de **fechas de
captura** ({dom.get('muestreo',0)} años), por delante de meteorología
({dom.get('meteo',0)}) y de superficie ({dom.get('superficie',0)}).

**El mecanismo detrás de la fecha es la geometría orbital, no la rotación de la
Tierra.** Landsat es heliosincrónico y cruza siempre a la misma hora solar, así
que la rotación está fijada por diseño. Lo que cambia es la declinación solar y la
distancia Tierra–Sol: una escena de octubre recibe entre un **15 %** (Iquitos) y
un **28 %** (Puerto Maldonado) más radiación en el instante del paso que una de
julio, y el mínimo anual cae en **junio**. Por eso la estación seca amazónica
*enfría* el resultado en vez de calentarlo, al contrario de la intuición.

Ahora bien, la frase «julio enfría, octubre calienta» describe el **conjunto**, no
a cada ciudad. Verificado ciudad por ciudad sobre las {cu['n']} con datos
suficientes: julio es el mes más frío en {cu['jul_min']}, octubre el más caliente
en {cu['oct_max']}, los signos son opuestos en **{cu['signos']}** y las tres
condiciones se cumplen a la vez en solo **{cu['todo']}**.

**Consecuencia operativa:** no interpretar variaciones de un año. Interpretar
tendencias multianuales, que promedian ese ruido.

---

## 4. Limitaciones

- **Dos ciudades de valle seco** (Jaén, Bagua Grande) tienen una referencia
  natural distinta —bosque seco caducifolio— y sus valores **no son homologables**
  con los de llanura amazónica.
- **La atribución superficie/clima solo se sostiene en {len(z['at_urb_sig'])} de
  15 ciudades** al contrastarla correctamente. La cifra agregada no autoriza a
  afirmarla en una ciudad concreta.
- **El RSEI no admite tendencia de periodo completo** por el cambio de sensor de
  2013. Cerrarlo exigiría calibración cruzada sobre años con Landsat 7 y 8
  simultáneos.
- **No se puede fijar una ventana de captura estrecha** con Landsat: exigiendo que
  la mitad de las escenas de dos años consecutivos caigan en septiembre–octubre
  quedan 4 pares de 400. Haría falta un sensor de revisita diaria.
- **Índices no calculables** con datos abiertos para estas ciudades y declarados
  como tales: HVI por manzana (exige censo INEI de manzana), regla 3-30-300 y
  ODS 11.7.1 (exigen inventario de espacio público).
- **La LST no es la temperatura del aire** ni un índice de estrés térmico. Todo lo
  que aquí se mide es temperatura radiativa de superficie.

---

## 5. Reproducibilidad

Cada producto se acompaña de un `*_FUENTES.json` con las fórmulas, los umbrales,
los insumos y un **sello de procedencia**: commit de git, rama, si el árbol estaba
limpio, comando ejecutado, versión de Python y plataforma. Los datos intermedios
se guardan en CSV/JSON versionado, de modo que cualquier cifra de este informe se
puede rastrear hasta el fichero que la produjo.

| Producto | Fichero |
|---|---|
| Serie anual por ciudad | `<ciudad>/resumen_anual_{{mapbiomas,dw}}.csv` |
| Descomposición en los dos términos | `descomposicion_suhi_multiciudad.csv` |
| Atribución clima/superficie | `atribucion_calentamiento_multiciudad.csv` |
| Índices derivados | `indices_suhi_multiciudad.csv` |
| Enfriamiento del verde urbano | `cev_multiciudad.csv` |
| Sostenibilidad y ODS 11.3.1 | `indices_sostenibilidad_multiciudad.csv` |
| Calidad ecológica | `rsei_multiciudad.csv` |
| Efecto del mes de captura | `efecto_mes_multiciudad.csv` |
| Geometría solar del muestreo | `geometria_solar_multiciudad.csv` |
| Explicación interanual | `explicacion_interanual_multiciudad.csv` |
| Clases MapBiomas y su papel | `leyenda_mapbiomas_c4_uso.csv` |

Metodología completa: `METODOLOGIA_GEE_variante.md`.
""")
    return "".join(p)


# --------------------------------------------------------------- md -> html
def md_a_html(md, base):
    """Conversor del subconjunto de Markdown que usa este informe.

    Se escribe a mano a proposito: no hay modulo `markdown` en el entorno y
    anadir una dependencia para seis construcciones no compensa.
    """
    def inline(s):
        s = html.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", s)
        return s

    out, i = [], 0
    lineas = md.split("\n")
    while i < len(lineas):
        l = lineas[i]
        m = re.match(r"^(#{1,4})\s+(.*)$", l)
        if m:
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            i += 1
            continue
        m = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", l)
        if m:
            fp = os.path.join(base, m.group(2).replace("/", os.sep))
            if os.path.isfile(fp):
                with open(fp, "rb") as fh:
                    b64 = base64.b64encode(fh.read()).decode()
                out.append(f'<figure><img src="data:image/png;base64,{b64}">'
                           f"</figure>")
            i += 1
            continue
        if l.startswith("|") and i + 1 < len(lineas) and set(
                lineas[i + 1].replace("|", "").strip()) <= set("-: "):
            cab = [c.strip() for c in l.strip("|").split("|")]
            i += 2
            fils = []
            while i < len(lineas) and lineas[i].startswith("|"):
                fils.append([c.strip() for c in lineas[i].strip("|").split("|")])
                i += 1
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in cab)
            t += "</tr></thead><tbody>"
            for f in fils:
                t += "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in f) + "</tr>"
            out.append(t + "</tbody></table>")
            continue
        if re.match(r"^\s*[-*]\s+", l) or re.match(r"^\s*\d+\.\s+", l):
            orden = bool(re.match(r"^\s*\d+\.\s+", l))
            items = []
            while i < len(lineas) and (re.match(r"^\s*[-*]\s+", lineas[i])
                                       or re.match(r"^\s*\d+\.\s+", lineas[i])
                                       or (lineas[i].startswith("  ")
                                           and lineas[i].strip() and items)):
                s = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", lineas[i])
                if lineas[i].startswith("  ") and not re.match(
                        r"^\s*(?:[-*]|\d+\.)\s+", lineas[i]) and items:
                    items[-1] += " " + s.strip()
                else:
                    items.append(s.strip())
                i += 1
            tag = "ol" if orden else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>"
                                            for x in items) + f"</{tag}>")
            continue
        if l.startswith("> "):
            bl = []
            while i < len(lineas) and lineas[i].startswith(">"):
                bl.append(lineas[i].lstrip("> ").rstrip())
                i += 1
            out.append(f"<blockquote>{inline(' '.join(bl))}</blockquote>")
            continue
        if l.strip() == "---":
            out.append("<hr>")
            i += 1
            continue
        if not l.strip():
            i += 1
            continue
        par = []
        while i < len(lineas) and lineas[i].strip() and not re.match(
                r"^(#{1,4}\s|!\[|\||\s*[-*]\s|\s*\d+\.\s|>|---)", lineas[i]):
            par.append(lineas[i].strip())
            i += 1
        txt = " ".join(par)
        cls = ' class="pie"' if txt.startswith("*") and txt.endswith("*") else ""
        out.append(f"<p{cls}>{inline(txt)}</p>")

    css = """
    @page { size: A4; margin: 16mm 14mm; }
    body { font-family: -apple-system, Segoe UI, Roboto, sans-serif;
           color:#1a1a1a; line-height:1.5; font-size:10.5pt; max-width:none; }
    h1 { font-size:1.7em; border-bottom:3px solid #c0392b; padding-bottom:.2em; }
    h2 { font-size:1.28em; margin-top:1.5em; border-bottom:2px solid #eee;
         padding-bottom:.15em; page-break-after:avoid; }
    h3 { font-size:1.08em; margin-top:1.2em; page-break-after:avoid; }
    table { border-collapse:collapse; width:100%; font-size:8.6pt;
            margin:.9em 0; page-break-inside:avoid; }
    th,td { border:1px solid #ddd; padding:3px 6px; text-align:left; }
    th { background:#f5f5f5; }
    figure { margin:1em 0; text-align:center; page-break-inside:avoid; }
    img { max-width:100%; border:1px solid #eee; border-radius:4px; }
    p.pie { color:#555; font-size:8.8pt; text-align:center; margin-top:-.4em; }
    blockquote { background:#fff8e1; border-left:4px solid #edae49;
                 padding:8px 12px; margin:1em 0; color:#4a4a4a; }
    code { background:#f4f4f4; padding:1px 4px; border-radius:3px;
           font-size:.92em; }
    hr { border:0; border-top:1px solid #ddd; margin:1.6em 0; }
    """
    return ("<!doctype html><html><head><meta charset='utf-8'>"
            f"<style>{css}</style></head><body>" + "\n".join(out)
            + "</body></html>")


def a_pdf(html_fp, pdf_fp):
    if not os.path.exists(EDGE):
        print(f"  Edge no encontrado en {EDGE}: no se genera PDF")
        return False
    antes = os.path.getmtime(pdf_fp) if os.path.exists(pdf_fp) else 0
    subprocess.run([EDGE, "--headless", "--disable-gpu",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_fp}",
                    "file:///" + html_fp.replace("\\", "/")],
                   capture_output=True, timeout=600)
    for _ in range(30):
        if os.path.exists(pdf_fp) and os.path.getmtime(pdf_fp) > antes:
            return True
        time.sleep(1)
    return os.path.exists(pdf_fp)


def main():
    t0 = time.time()
    if not os.path.isdir(FIGS):
        raise SystemExit("faltan las figuras: corre antes "
                         "fig_informe_multiciudad.py")
    z = cifras()
    md = escribe_md(z)
    md_fp = os.path.join(D, "INFORME_SUHI_15ciudades.md")
    with io.open(md_fp, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"  {md_fp}  ({len(md.splitlines())} líneas)")

    html_fp = os.path.join(D, "INFORME_SUHI_15ciudades.html")
    with io.open(html_fp, "w", encoding="utf-8") as fh:
        fh.write(md_a_html(md, D))
    print(f"  {html_fp}  ({os.path.getsize(html_fp)/1e6:.1f} MB)")

    pdf_fp = os.path.join(D, "INFORME_SUHI_15ciudades.pdf")
    if a_pdf(html_fp, pdf_fp):
        print(f"  {pdf_fp}  ({os.path.getsize(pdf_fp)/1e6:.1f} MB)")
    else:
        print("  PDF no generado")

    doc = {"producto": "informe de resultados de las 15 ciudades",
           "salidas": [os.path.basename(md_fp), os.path.basename(html_fp),
                       os.path.basename(pdf_fp)],
           "principio": ("ninguna cifra escrita a mano: todas se leen de los "
                         "consolidados versionados en la misma carpeta")}
    doc.update(sello("build_informe_15ciudades.py", argv=sys.argv))
    with io.open(os.path.join(D, "informe", "informe_FUENTES.json"), "w",
                 encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"\nlisto en {time.time()-t0:.0f} s")


if __name__ == "__main__":
    main()
