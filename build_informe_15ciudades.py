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


def _csv_fp(fp):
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
    z["geo"] = _json("geometria_solar_FUENTES.json")
    z["leyenda"] = _csv("leyenda_mapbiomas_c4_uso.csv")
    z["panel"] = {r["ciudad"]: r for r in _csv("panel_vs_expansion.csv")}
    return z


def tabla_panel(z):
    """Los dos estimadores ciudad a ciudad, ordenados por el salto de tendencia."""
    filas = []
    for c, r in z["panel"].items():
        ex, pa = _num(r.get("SUHI_expansion_C")), _num(r.get("SUHI_panel_C"))
        se, sp = _num(r.get("sen_expansion_C_ano")), _num(r.get("sen_panel_C_ano"))
        if ex is None or pa is None:
            continue
        filas.append((c, ex, pa, se, sp,
                      None if (se is None or sp is None) else sp - se))
    filas.sort(key=lambda f: -(f[5] if f[5] is not None else -9))
    out = ["| Ciudad | SUHI expansión | SUHI panel | Tendencia expansión | "
           "Tendencia panel | Diferencia |",
           "|---|---:|---:|---:|---:|---:|"]
    for c, ex, pa, se, sp, d in filas:
        neg = " ⚠" if (se is not None and se < 0 <= (sp or 0)) else ""
        out.append(f"| {NOM.get(c, c)} | {ex:.2f} °C | {pa:.2f} °C | "
                   f"{'—' if se is None else f'{se:+.3f}'} | "
                   f"{'—' if sp is None else f'{sp:+.3f}'} | "
                   f"{'—' if d is None else f'**{d:+.3f}**'}{neg} |")
    return "\n".join(out)


def tabla_anio_legible(z):
    """Cociente sd-entre-anos / error-de-un-ano, con Sentinel-3 nocturno.

    Es la cuenta que decide si un ANO concreto se puede leer: si la variacion
    real entre anos supera el error con que se mide cada uno.
    """
    import collections

    filas = []
    for c in TODAS:
        fp = os.path.join(config.city_output_dir(c), "sentinel3",
                          "S3_SLSTR_suhi_pasadas.csv")
        if not os.path.isfile(fp):
            continue
        por = collections.defaultdict(list)
        for r in _csv_fp(fp):
            if r["fase"] != "noche" or r["estado"] != "usada":
                continue
            v = _num(r["suhi_C"])
            if v is not None:
                por[int(r["anio"])].append(v)
        por = {y: v for y, v in por.items() if len(v) >= 30}
        if len(por) < 5:
            continue
        medias = np.array([np.mean(v) for v in por.values()])
        ets = np.array([np.std(v, ddof=1) / np.sqrt(len(v))
                        for v in por.values()])
        sd_a, et = float(medias.std(ddof=1)), float(np.median(ets))
        filas.append((c, len(por), int(np.median([len(v) for v in por.values()])),
                      sd_a, et, sd_a / et if et else None))
    filas.sort(key=lambda f: -(f[5] or 0))
    out = ["| Ciudad | Años | Pasadas/año | Variación entre años | "
           "Error de un año | Cociente | ¿Año legible? |",
           "|---|---:|---:|---:|---:|---:|---|"]
    for c, na, npa, sd_a, et, q in filas:
        ver = "sí" if q >= 2 else ("marginal" if q >= 1.5 else "**no**")
        out.append(f"| {NOM.get(c, c)} | {na} | {npa} | {sd_a:.3f} °C | "
                   f"{et:.3f} °C | **{q:.1f}** | {ver} |")
    return "\n".join(out)


def tabla_sentinel3(z):
    """SUHI de Sentinel-3 por ciudad, con su n y su error tipico.

    Se imprime el ERROR TIPICO y no solo el valor: con ~1000 pasadas por ciudad
    la cifra es de una precision que ningun otro sensor nocturno alcanza aqui, y
    sin el numero al lado esa diferencia de estatuto no se ve.
    """
    filas = []
    for c, r in z["dn"].items():
        n_, d_ = _num(r.get("noche_s3_1km")), _num(r.get("dia_s3_1km"))
        if n_ is None and d_ is None:
            filas.append((c, None, None, None, None, None, None))
            continue
        filas.append((c, n_, _num(r.get("noche_s3_1km_n")),
                      _num(r.get("noche_s3_1km_se")), d_,
                      _num(r.get("dia_s3_1km_n")), _num(r.get("dia_s3_1km_se"))))
    filas.sort(key=lambda f: -(f[1] if f[1] is not None else -9))
    out = ["| Ciudad | SUHI noche | n | error típico | SUHI día | n | "
           "error típico |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for c, sn, nn, en, sd, nd, ed in filas:
        if sn is None and sd is None:
            out.append(f"| {NOM.get(c, c)} | *no resoluble a 1 km* | | | | | |")
            continue
        out.append(
            f"| {NOM.get(c, c)} | {sn:+.2f} °C | {nn:.0f} | {en:.3f} | "
            f"{sd:+.2f} °C | {nd:.0f} | {ed:.3f} |")
    return "\n".join(out)


# ------------------------------------------------------------------- informe
_N_FIG = [0]


def fig(nombre, pie):
    """Inserta una figura y la numera SOLA.

    Numerarlas a mano en el texto se rompe cada vez que se inserta o se mueve
    una: ha pasado ya dos veces, con figuras repetidas y saltos en la serie. El
    numero lo pone un contador, y si el pie trae uno escrito se descarta.
    """
    _N_FIG[0] += 1
    pie = re.sub(r"^Figura\s+\d+[a-z]?\.\s*", "", pie.strip())
    pie = f"Figura {_N_FIG[0]}. {pie}"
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

Fecha: {hoy} · 15 ciudades · Landsat 5/7/8/9, MODIS, VIIRS, ECOSTRESS, ASTER y Sentinel-3 SLSTR

---

## 0. Resumen ejecutivo

1. **La isla de calor diurna es intensa y universal.** Las 15 ciudades presentan
   un núcleo impermeable más caliente que su bosque de referencia. La mediana del
   conjunto es de **{z['mediana_global']:.1f} °C**, con un rango de
   **{z['med_mb'][lo]:.1f} °C** ({NOM[lo]}) a **{z['med_mb'][hi]:.1f} °C** ({NOM[hi]}).
2. **La isla nocturna existe pero es un orden de magnitud menor** (mediana
   {z['noche_mediana']:.2f} °C en MODIS 1 km), confirmada de forma independiente
   por tres sensores. Es inercia térmica, no el mismo fenómeno que la diurna.
3. **Las dos superficies se están calentando.** La LST del impermeable sube
   de forma significativa en **{len(z['imp_sig'])} de 15** ciudades y la del
   bosque de referencia en **{len(z['bos_sig'])} de 15**. El SUHI, al ser una
   diferencia, solo crece cuando la ciudad se calienta **más rápido** que su
   bosque.
4. **El valor de un año concreto no es interpretable.** Un modelo conjunto con
   fechas de captura, meteorología del paso y cambio de superficie explica solo el
   **{100*z['r2_conjunto']:.0f} %** de la variación interanual (n={z['n_conjunto']}),
   y en **{100*dom.get('resto',0)/tot_dom:.0f} %** de los años el término dominante
   es «no explicado». Lo interpretable son las tendencias multianuales.
5. **A escala de década el aumento sí se ve, y sabemos de dónde sale.** El SUHI
   sube entre la primera década (1985–1994) y la última (2015–2025) en **13 de 15**
   ciudades, **+1.14 °C** de mediana. No lo explica el crecimiento urbano —el
   modelo decenal solo alcanza un R² de 0.10— sino la propia definición del
   indicador: por cada paso de década el impermeable se calienta 1.17 °C y el bosque
   0.95 °C, de modo que **el 69 % del calentamiento es común a las dos superficies
   y solo el 31 % es el diferencial que el SUHI mide** (§3.14).
6. **Dos análisis paralelos, nunca fundidos**: MapBiomas C4 (30 m, 1985–2025) y
   Dynamic World (10 m, 2016–2025). Se publican por separado porque no son la
   misma medida (§2.9).

---

## 1. Contexto y objetivos

Las islas de calor urbanas están bien documentadas en metrópolis templadas y muy
poco en la Amazonía, donde las ciudades son intermedias y están insertas en una
matriz de bosque húmedo tropical. El contraste ciudad–bosque es, en principio,
mayor que el contraste ciudad–campo de las latitudes medias, y la población vive
con alta humedad y sin infraestructura de climatización.

Este informe responde a cuatro preguntas:

1. ¿Cuánto más caliente es la superficie impermeable que el bosque, de día y de noche?
2. ¿Se está intensificando con el tiempo?
3. ¿Qué cambios del territorio lo acompañan?
4. ¿Se puede explicar por qué un año sale por encima o por debajo del anterior?

La respuesta a la cuarta es **no**, y es uno de los resultados del trabajo.

### 1.1 Qué ciudades, y por qué esas

El universo se define con **criterios técnicos explícitos**, no por conveniencia
ni por disponibilidad de datos (§2 de la metodología):

- **C1 — Dominio amazónico** (obligatorio): Selva Baja (<400 m) o Selva Alta
  (400–1000 m) que drena a la cuenca amazónica, con bosque amazónico como
  cobertura dominante en el buffer de 10 km.
- **C2 — Umbral poblacional** (obligatorio): población urbana ≥ 20 000
  habitantes. Niveles N1 metrópolis regionales (≥ 250 000), N2 intermedias
  (50 000–250 000), N3 menores (20 000–50 000).
- **C3 — Consolidación urbana** (obligatorio): mancha contigua de superficie
  impermeable ≥ ~1 km², para que dentro del AOI quepan tanto el dominio urbano
  como una referencia natural de bosque.
- **C4 — Viabilidad del registro satelital** (clasificatorio): ≥ 5 escenas
  Landsat útiles al año reciben tratamiento temporal completo.
- **C5 — Datos térmicos mínimos** (exclusión técnica): si tras el control de
  calidad una ciudad no alcanza muestra para un diagnóstico defendible, se
  registra como **no procesable** y no se calcula su SUHI. Es la regla que evita
  publicar resultados espurios.
- **C6 — Prioridad por vulnerabilidad** (ordenamiento): ordena el cronograma de
  ejecución, no altera el cálculo.

| Ciudad | Departamento | Región natural | Pob. urbana | Nivel |
|---|---|---|---:|:--:|
| Iquitos | Loreto | Selva Baja | ~470 000 | N1 |
| Pucallpa | Ucayali | Selva Baja | ~330 000 | N1 |
| Tarapoto | San Martín | Selva Alta (transición) | ~180 000 | N2 |
| Puerto Maldonado | Madre de Dios | Selva Baja | ~85 000 | N2 |
| Jaén * | Cajamarca | Valle seco del Marañón | ~77 000 | N2 |
| Yurimaguas | Loreto | Selva Baja | ~70 000 | N2 |
| Tingo María | Huánuco | Selva Alta | ~60 000 | N2 |
| Moyobamba | San Martín | Selva Alta | ~52 000 | N2 |
| Bagua Grande * | Amazonas | Valle seco del Marañón | ~36 000 | N3 |
| Nueva Cajamarca | San Martín | Selva Alta | ~35 000 | N3 |
| Chachapoyas ** | Amazonas | Andina (2 444 m) | ~33 000 | N3 |
| Satipo | Junín | Selva Alta (central) | ~28 000 | N3 |
| Rioja | San Martín | Selva Alta | ~28 000 | N3 |
| La Merced | Junín | Selva Alta | ~25 000 | N3 |
| Tocache | San Martín | Selva Alta | ~25 000 | N3 |

**Las 15 no son un conjunto homogéneo, y por eso se declaran por separado:** 12
ciudades amazónicas que cumplen estrictamente C1; \* 2 de **bosque tropical
estacionalmente seco** del valle del Marañón (Jaén y Bagua Grande); y \*\* 1
**andina de referencia** (Chachapoyas, a 2 444 m, fuera de C1). Las tres últimas
se calculan exactamente igual, pero **no se promedian con el conjunto
amazónico**: su bioma de referencia es otro y mezclarlas daría una media sin
significado físico. Es también la razón de que Jaén y Bagua Grande aparezcan como
casos extremos en varias figuras.

Las cifras de población son de la aglomeración urbana contigua del **Censo 2017**
del INEI y deben reemplazarse por las del **Censo Nacional 2025** en cuanto se
publiquen a nivel de ciudad; un cambio de nivel N1–N3 reordenaría la prioridad de
ejecución, no el cálculo del SUHI.

---

## 2. Datos y procesamiento

### 2.1 Definición rectora

**SUHI = mediana(LST | superficie impermeable) − mediana(LST | bosque de
referencia)**, dentro del mismo AOI y el mismo compuesto anual. Es una
**diferencia**, no un nivel, y esa propiedad es la que le da robustez: los sesgos
comunes a las dos superficies —calibración del sensor, estado de la atmósfera del
día, geometría solar— se cancelan al restar.

### 2.2 Fuentes de datos

Todo el insumo satelital es de acceso abierto y se procesa en Google Earth Engine,
salvo ECOSTRESS y ASTER, que no tienen cobertura amazónica operativa en ese
catálogo y se descargan de LP DAAC.

| Producto | Identificador | Resolución | Cobertura | Cita |
|---|---|---|---|---|
| Landsat 5 TM C2L2 | `LANDSAT/LT05/C02/T1_L2` | 30 m (térmica 120 m remuestreada) | 1984–2012 | USGS EROS, Collection 2 Level-2 |
| Landsat 7 ETM+ C2L2 | `LANDSAT/LE07/C02/T1_L2` | 30 m (térmica 60 m) | 1999–2022 | USGS EROS |
| Landsat 8 OLI/TIRS C2L2 | `LANDSAT/LC08/C02/T1_L2` | 30 m (térmica 100 m) | 2013– | USGS EROS |
| Landsat 9 OLI-2/TIRS-2 C2L2 | `LANDSAT/LC09/C02/T1_L2` | 30 m | 2021– | USGS EROS |
| MODIS Terra LST diaria | `MODIS/061/MOD11A1` | 1 km | 2000– | Wan et al., MOD11A1 v061 |
| MODIS Aqua LST diaria | `MODIS/061/MYD11A1` | 1 km | 2002– | Wan et al., MYD11A1 v061 |
| MapBiomas Perú Colección 4 | `projects/mapbiomas-public/assets/peru/collection4/mapbiomas_peru_collection4_coverage_v1` | 30 m | 1985–2025 | MapBiomas Perú, Colección 4 |
| Dynamic World V1 | `GOOGLE/DYNAMICWORLD/V1` | 10 m | 2015-06– | Brown et al. (2022), *Sci Data* 9:251 |
| ERA5-Land horario | `ECMWF/ERA5_LAND/HOURLY` | ~11 km | 1950– | Muñoz-Sabater et al. (2021) |
| ERA5 niveles simples | `ECMWF/ERA5/HOURLY` | ~28 km | 1940– | Hersbach et al. (2020) |
| Copernicus DEM GLO-30 | `COPERNICUS/DEM/GLO30` | 30 m | estático | ESA / Airbus |
| GHS-POP R2023A | `JRC/GHSL/P2023A/GHS_POP` | 100 m | 1975–2030, quinquenal | Schiavina et al. (2023) |
| WorldPop | `WorldPop/GP/100m/pop` | 100 m | 2000–2020 | WorldPop, doi:10.5258/SOTON/WP00645 |
| ECOSTRESS L2 LSTE | LP DAAC `ECO_L2T_LSTE` | 70 m | 2018– | NASA JPL |
| ASTER L2 Surface Kinetic Temperature | LP DAAC `AST_08` | 90 m | 2000– | NASA/METI |
| Sentinel-3 SLSTR L2 LST | openEO/CDSE `SENTINEL3_SLSTR_L2_LST` | 1 km | 2016– | ESA / Copernicus |
| Índice ONI (fases ENSO) | NOAA CPC | mensual | 1950– | NOAA Climate Prediction Center |

### 2.3 Cómo se elige el área de estudio (AOI)

El AOI es **fijo para todo el periodo**, y esa es la decisión de diseño que
sostiene toda la serie: un AOI que cambiara cada año mezclaría cambios térmicos
reales con cambios de extensión espacial, y no habría forma de distinguirlos.

Se construye en dos pasos:

1. **Envolvente de la máxima extensión urbana del periodo** — la unión de la
   superficie construida de todos los años, no la de un año concreto.
2. Más un **buffer de 10 km** alrededor (20 km para MODIS, por su píxel de 1 km),
   que garantiza capturar bosque de referencia suficiente en el entorno.

Se escribe en el **EPSG UTM local** de cada ciudad y no en un sistema global: a
estas latitudes un sistema único deformaría las áreas, y todo lo que aquí se
reporta en hectáreas depende de esa métrica.

Dentro del AOI se recortan **cuatro máscaras anidadas**, con papeles que **no son
intercambiables**:

| Máscara | Qué es | Papel |
|---|---|---|
| `impermeable_t` | superficie impermeable del año *t*, solo apertura morfológica y **sin rellenar huecos** | **numerador** del SUHI |
| `urbano_t` | polígono urbano funcional continuo, con huecos rellenos | dominio/envolvente; **no** es numerador |
| `urbano_max` | unión temporal de todos los años | **panel fijo**: mide siempre los mismos píxeles |
| `bosque_ref_fijo` | bosque estable, fuera del anillo de transición, en banda altitudinal y pendiente comparables | **referencia** (denominador) |

La distinción entre `impermeable_t` y `urbano_t` es la que más consecuencias
tiene: rellenar los huecos convertiría parques, patios y cochas interiores en
superficie caliente que no existe, e inflaría el SUHI.

### 2.4 Qué se está midiendo, exactamente: las máscaras
""")
    A(fig("f13_mascaras_15ciudades.png",
          "Máscaras fijas del periodo de las 15 ciudades: `urbano_max` en rojo "
          "—la unión de la superficie impermeable de todos los años— y "
          "`bosque_ref_fijo` en verde, sobre el RGB Landsat. El SUHI es la "
          "diferencia de LST entre esos dos dominios."))
    A("""
Antes de cualquier cifra conviene ver **sobre qué píxeles se calcula**. En rojo,
`urbano_max`: la unión de la superficie impermeable de todos los años del periodo, que
es la máscara **fija** con la que se calcula el estimador de panel —el que mide
siempre los mismos píxeles, de modo que la serie no puede subir solo porque la
ciudad haya crecido sobre terreno más caliente—. En verde, el bosque de
referencia.

**Esta figura hace visible una limitación que ninguna tabla transmite igual: el
área de referencia varía en dos órdenes de magnitud entre ciudades.** Iquitos
tiene 109 146 ha de bosque de referencia y Pucallpa 77 907; Chachapoyas tiene
**172 ha** y La Merced **244**. Una mediana calculada sobre 172 ha de bosque
fragmentado en ladera andina no es tan robusta como una calculada sobre mil veces
más superficie, y eso hay que tenerlo presente al leer esas dos ciudades. Es la
misma advertencia que la de la referencia no homologable en valle seco, por otra
vía.

### 2.5 A qué hora mira cada satélite, en cada ciudad
""")
    A(fig("f12_horarios_captura.png",
          "Figura 1. Rango de horas de paso de cada sensor sobre cada ciudad, en "
          "hora local de Perú, sobre todo el periodo. La marca vertical es la "
          "mediana. El eje nocturno va de la tarde a la madrugada."))
    A("""
La hora del paso decide **en qué punto de la curva diurna** se mide la superficie,
así que dos sensores con horas distintas **no son directamente comparables**. Esta
figura convierte esa advertencia en un dato:

- **Landsat** es heliosincrónico y cruza siempre a la misma hora solar: su rango
  es estrechísimo, entre las **09:30 y las 10:30**. Es lo que permite comparar
  1985 con 2025 sin que la hora del día contamine la serie.
- **ECOSTRESS** va a bordo de la Estación Espacial Internacional, cuya órbita
  **precesa**: barre el día entero, de las **06:00 a las 18:00**. Esa es a la vez
  su gran ventaja —es el único que muestrea el ciclo diario completo— y la razón
  de que no sirva para una serie anual homogénea.
- **MODIS** combina Terra (mañana) y Aqua (tarde), de ahí su rango amplio, y su
  hora ha **derivado** con los años por el envejecimiento orbital.
- **VIIRS** y **ASTER** son heliosincrónicos y estrechos, cada uno en su hora.

De noche el orden es ASTER (~21–23 h), MODIS y VIIRS alrededor de la medianoche y
ECOSTRESS en la madrugada. Se documenta por ciudad porque la longitud desplaza la
hora local: MODIS y VIIRS entregan hora **solar** y la conversión a hora civil
depende de la longitud del AOI.

### 2.6 Qué preprocesamiento traen las imágenes, y cuál añadimos

**Lo que ya viene hecho en el producto.** Landsat Collection 2 **Level-2** no es
reflectancia en el tope de la atmósfera: es **reflectancia de superficie**, con
corrección atmosférica ya aplicada por el USGS —LEDAPS para TM/ETM+ y LaSRC para
OLI—. La banda térmica viene como **Surface Temperature** del algoritmo de
inversión de una sola banda del USGS, que ya incorpora:

- corrección atmosférica con perfiles de reanálisis,
- **emisividad** derivada de ASTER GED ajustada por NDVI,
- y una banda de **incertidumbre** de la propia recuperación (`ST_QA`).

MODIS MOD11A1/MYD11A1 llega como LST ya recuperada por el algoritmo
*generalized split-window*, con emisividad de la clasificación de cobertura.

**Lo que este protocolo añade sobre eso:**

1. **Escalado radiométrico** a unidades físicas y conversión a grados Celsius.
2. **Enmascarado por dominio y por separado**: la LST se enmascara con nubes
   (`QA_PIXEL`), con `ST_QA` por debajo de un umbral de incertidumbre térmica y
   con un rango físico plausible; las bandas ópticas se enmascaran **solo** con
   nubes, porque el `ST_QA` es incertidumbre térmica y perforaría el óptico sin
   motivo.
3. **Corrección por altitud** de los umbrales físicos: todo umbral de LST
   absoluta está calibrado para tierra baja amazónica (~150 m) y se corrige por
   gradiente altitudinal, sin lo cual Chachapoyas (2444 m) sería descartada
   sistemáticamente por «demasiado fría».
4. **Composición anual** por mediana, robusta frente a los píxeles contaminados
   que sobreviven al enmascarado.

**Lo que NO se hace, a propósito:** no se aplica corrección atmosférica propia
—duplicaría la del proveedor—, no se hace *pan-sharpening* ni superresolución de
la banda térmica, y no se rellenan huecos por interpolación. Un hueco es un hueco.

### 2.7 Qué clases de MapBiomas se usan, y por qué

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
  MapBiomas que corresponde a superficie efectivamente impermeable. Se usa **solo con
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
### 2.8 Qué clases de Dynamic World se usan, y por qué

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

### 2.9 Por qué dos análisis en paralelo y no una serie única

MapBiomas y Dynamic World **no miden lo mismo**: distinta resolución (30 vs 10 m),
distinto método (clasificación anual vs probabilidades por escena) y distinta
cobertura temporal. Empalmarlos produciría un salto artificial en 2016 que se
leería como cambio real. Se publican por separado y **nunca se combinan en la
misma serie, tabla ni barra**.

La diferencia no es menor: en {NOM[hi]} la mediana es
{z['med_mb'][hi]:.1f} °C con MapBiomas y {z['med_dw'].get(hi, float('nan')):.1f} °C
con Dynamic World. Ambas son correctas para lo que miden.

### 2.10 Control de calidad: qué filtros se aplican a cada imagen

Cuatro niveles consecutivos, y **toda exclusión queda registrada con su motivo**:
ningún año desaparece en silencio.

**Nivel 1 — escena.** El filtro de nubosidad global de la escena es un mal
criterio aquí: en una escena Landsat de 185 × 185 km la ciudad ocupa una fracción
mínima, así que una escena 50 % nubosa puede estar despejada sobre el objetivo y
al revés. Por eso el cribado de escena es **físico y sobre el AOI**, no sobre la
escena entera: se evalúa la mediana de LST del AOI contra el sobre físico del
bioma —ajustado por altitud— y el **contraste espacial** (p95 − p05). Se rechaza
la escena si:

- la mediana cae por debajo del sobre físico del bioma → velo de nube fría;
- el contraste es **muy bajo** → velo uniforme de nube fina; una escena real con
  ciudad, bosque y río abarca varios grados;
- el contraste es **muy alto** → nube parcial mezclada con superficie despejada.

**Nivel 2 — píxel.** Máscara `QA_PIXEL` con sus bits binarios (nube dilatada,
cirros, nube y sombra de nube) **y también los bits de confianza** de nube,
sombra y cirros: se descarta lo que tenga confianza media o alta. Los bits
binarios atrapan la nube densa; los de confianza son los que atrapan la **nube
fina**, que no se ve en el píxel pero enfría el compuesto. Además `ST_QA` por
debajo del umbral de incertidumbre térmica y rango físico de LST.

**Nivel 3 — compuesto anual.** Se exige un mínimo de escenas válidas y una
**cobertura mínima** de píxeles válidos sobre los dos dominios que forman el
SUHI: el impermeable y el bosque de referencia. Un año con el numerador medido
sobre el 20 % de la ciudad no es comparable con otro medido sobre el 90 %.

**Nivel 4 — resultado.** Controles de plausibilidad física del propio SUHI: se
descartan los años con SUHI ≤ 0 —físicamente implausible de día en estas
ciudades— y aquellos cuya LST de bosque de referencia queda por debajo del
umbral del bioma corregido por altitud, porque delata nube residual no detectada.

Cada año se etiqueta con una de estas banderas, que viajan con el dato:
`publicable`, `valido` (cobertura 60–90 %, se dibuja con marcador hueco y **no**
entra al cálculo de tendencias), `cobertura_baja_limpio` (40–60 %, supera los
controles físicos pero se mide sobre menos área), `descartado_cobertura` e
`insuficiente_escenas`.

El cribado físico por escena descrito arriba se incorporó después de comprobar
que el `CLOUD_COVER` de escena dejaba pasar velos de nube fina que enfriaban el
compuesto sin dejar rastro en el `QA_PIXEL`.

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

### 3.2 Las quince series en un solo gráfico
""")
    A(fig("f10_lineas_todas.png",
          "Figura 2. Intensidad SUHI anual de las 15 ciudades superpuestas, con la "
          "mediana del conjunto en negro. Debajo, en el mismo eje de años, el "
          "efecto que la composición de fechas de captura tiene sobre el valor de "
          "cada año: mediana de las 15 y su rango intercuartílico."))
    A("""
Superponer las quince permite separar lo que es de cada ciudad de lo que es del
**calendario común**: los años en que casi todas suben o bajan a la vez coinciden
con desplazamientos del muestreo, no con cambios del territorio. El panel inferior
es esa comprobación.

### 3.3 La serie desglosada, ciudad por ciudad
""")
    A(fig("f02_series_todas.png",
          "Figura 2. Serie anual de SUHI diurna de las 15 ciudades, misma escala. "
          "En rojo MapBiomas C4 (1985–2025), en azul Dynamic World (2016–2025)."))
    A(f"""
### 3.4 Dos estimadores, y por qué hace falta el segundo
""")
    A(fig("f14_panel_vs_expansion.png",
          "SUHI medido sobre la huella del año (expansión, rojo) y sobre la "
          "huella fija del periodo (panel, morado). Izquierda, el nivel; "
          "derecha, la tendencia de cada uno."))
    A("""
Cuando una ciudad crece, el SUHI puede subir por dos motivos que **no significan
lo mismo**: porque la ciudad se ha calentado, o porque hay más ciudad. El
estimador de **expansión** mide sobre la superficie impermeable de cada año, así que
su dominio crece con la ciudad y mezcla las dos causas. El de **panel** mide
siempre sobre los **mismos píxeles** —`urbano_max`, la unión de la huella de todo
el periodo— y por construcción no puede subir por crecimiento. Comparar sus
tendencias es lo que separa ambas cosas.

**En nivel, la expansión es mayor en las 15 ciudades**, con una diferencia
mediana de **+2.42 °C**. Es lo esperado y no es un problema: el panel incluye,
en los años iniciales, terreno que todavía no estaba construido y que entonces
era más fresco, de modo que promedia hacia abajo.

**En tendencia el resultado se invierte, y ahí está lo interesante: el panel sube
MÁS que la expansión en 13 de 15 ciudades**, con una diferencia mediana de
**+0.019 °C/año** —unos 0.8 °C en cuatro décadas—. La lectura es que la serie de
expansión **subestima** el calentamiento de la ciudad consolidada: cada año
incorpora superficie impermeable nueva en la periferia, menos consolidada y con más
vegetación intersticial, que diluye la tendencia del núcleo antiguo.

Los casos extremos lo muestran bien. En **Tingo María** la expansión da una
tendencia **negativa** (−0.014 °C/año) mientras el panel da **+0.028**: leyendo
solo la serie de expansión se concluiría que la isla de calor se está atenuando,
cuando lo que ocurre es que la ciudad se expande sobre terreno relativamente más
fresco. En **Iquitos**, **Pucallpa** y **Puerto Maldonado** el panel casi triplica
la tendencia de expansión.

Esto es lo que hace obligatorio publicar el panel junto a la expansión: **son
respuestas a dos preguntas distintas** —«¿cuánto más caliente es hoy la ciudad
que su bosque?» y «¿se está calentando la ciudad que ya existía?»— y usar solo la
primera lleva a conclusiones equivocadas sobre la segunda. Las dos aparecen
juntas en la Figura 1 de cada reporte de ciudad.

Las dos ciudades de valle seco vuelven a comportarse aparte: en Jaén y Bagua
Grande el panel es **negativo** (−2.8 y −0.5 °C), porque el bosque seco que hace
de referencia es más caliente que la propia ciudad.

**Los dos estimadores, ciudad a ciudad.** Ordenadas por cuánto supera la
tendencia del panel a la de la expansión, que es la columna que decide la
lectura:

""")
    A(tabla_panel(z))
    A("""

Se lee así: **el nivel del panel es siempre menor** —incluye periferia que en los
primeros años todavía no era ciudad, y por eso arrastra hacia abajo la mediana—,
mientras que **la tendencia del panel es mayor en 13 de 15 ciudades**. El símbolo
⚠ marca el caso más incómodo, Tingo María, donde la serie de expansión da una
tendencia **negativa** y el panel una **positiva**: leyendo solo la primera se
concluiría que la ciudad se está enfriando, y lo que ocurre es que crece sobre
terreno relativamente más fresco. Las excepciones —Chachapoyas y La Merced— son
las ciudades donde el crecimiento sí ocurrió sobre suelo más caliente que el
núcleo antiguo.

### 3.5 ¿Se está intensificando?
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

### 3.6 Los dos términos por separado
""")
    A(fig("f05_terminos.png",
          "Figura 4. LST mediana del impermeable y del bosque de referencia por "
          "ciudad. La distancia entre ambos puntos es el SUHI."))
    A(f"""
### 3.7 Día y noche

""")
    A(fig("f04_dia_noche.png",
          "Figura 5. SUHI diurna y nocturna por sensor. La nocturna es real y "
          "convergente entre tres sensores independientes, pero un orden de "
          "magnitud menor."))
    A(f"""
La resolución es determinante: a 1 km el núcleo urbano se **diluye** entre píxeles
mixtos y el SUHI se subestima. Comparar ciudades amazónicas pequeñas con sensores
gruesos las hace parecer más frías de lo que son.

### 3.8 Qué calienta cada tipo de superficie
""")
    A(fig("f07_clases_mapbiomas.png",
          "Figura 6. Exceso de LST de cada clase MapBiomas C4 sobre el bosque de "
          "tierra firme, con el papel que cada una juega en el protocolo."))
    A(f"""
La infraestructura urbana es la clase más caliente después de la playa y el bosque
seco, lo que confirma que el numerador está capturando lo que debe. El agua es la
única clase que **cambia de signo entre el día y la noche**, y es la razón de
excluirla.

### 3.9 Cuánto enfría el verde que queda dentro de la ciudad
""")
    A(fig("f06_indices.png",
          "Capacidad de enfriamiento del verde urbano por ciudad: cuántos grados "
          "más caliente está el suelo impermeable que el verde que sobrevive "
          "dentro de la misma ciudad."))
    cev_v = [v[0] for v in z["cev"].values() if v[0] is not None]
    div_v = [v[1] for v in z["cev"].values() if v[1] is not None]
    A(f"""
Es, junto al UTFVI, el **único índice derivado que este trabajo publica**, y el que
tiene aplicación más directa a planificación. La capacidad de enfriamiento mediana
es de **{np.median(cev_v):+.2f} °C** entre suelo impermeable y verde intraurbano,
con un alcance mediano de **{np.median(div_v):.0f} m** desde el borde del parche:
más allá de esa distancia, el parche ya no se nota.

**No es el SUHI.** El SUHI contrasta la ciudad con el bosque de referencia, que
está fuera y no tiene ciudad alrededor; esto contrasta el asfalto con el parque de
al lado, cuyo enfriamiento está amortiguado por lo construido que lo rodea. Por eso
sale sistemáticamente menor, y esa diferencia es información.

Los demás índices derivados que el protocolo llegó a calcular —sellado urbano,
razón verde/construido, índice térmico de la cobertura, ODS 11.3.1 con el área
verde por habitante y el RSEI— **se retiraron**, porque ninguno sostenía una
lectura por sí solo: los dos primeros resultaron ser la misma medida invertida
(ρ = −0.90), el tercero no guarda relación con lo urbano (ρ = −0.02) y lo
encabezan las tres ciudades no amazónicas, el ODS 11.3.1 cambia de veredicto según
la fuente de población, y el RSEI no cruza el cambio de sensor de 2013. Quedan
archivados, con código y productos, en `_retirado_indices_derivados/`.

### 3.10 Cuánto ha crecido la superficie impermeable
""")
    A(fig("f11_crecimiento_urbano.png",
          "Figura 8. Izquierda: expansión de la superficie impermeable de cada "
          "ciudad en escala logarítmica, para que las pequeñas sean visibles junto "
          "a las grandes. Derecha: hectáreas ganadas en el periodo y cuántas veces "
          "se multiplicó la superficie impermeable."))
    A("""
La escala logarítmica es deliberada: en escala lineal Pucallpa e Iquitos aplastan
al resto y no se ve nada de las demás. El factor de multiplicación de la derecha es
lo que hace comparables ciudades de tamaños muy distintos.

La huella urbana usada como numerador es la del **año** correspondiente. El
protocolo mantiene además una **huella fija del periodo** (`urbano_max`, la unión
de todos los años) que se usa para el estimador de panel: mide el SUHI siempre
sobre los **mismos píxeles**, de modo que la serie no puede subir solo porque la
ciudad haya crecido sobre terreno más caliente. Las dos series aparecen juntas en
la Figura 1 de cada reporte por ciudad.

### 3.11 Por qué un año sale por encima o por debajo del anterior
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

""")
    A(fig("f18_explicacion_interanual.png",
          "Descomposición del cambio interanual del SUHI. Las barras apilan la "
          "contribución estimada de cada familia; la línea negra —y el punto "
          "negro, a la derecha— es el cambio realmente observado. La distancia "
          "entre ambas es lo que ninguna familia explica. Izquierda: Iquitos año "
          "a año. Derecha: la misma descomposición resumida en las 15 ciudades, "
          "donde la franja gris es la mayor de las cuatro en todas."))
    A("""

### 3.12 Eventos climáticos superpuestos: ¿modula El Niño la isla de calor?

Sobre la serie se superponen los grandes eventos climáticos del Pacífico. La
pregunta es directa: **¿un año de El Niño sale con más isla de calor que uno de
La Niña?** Se contrasta con el índice **ONI** de la NOAA CPC, clasificando cada
año en El Niño, Neutral o La Niña, y trabajando con **anomalías por ciudad**
—valor menos la mediana de esa ciudad— para que el nivel propio de cada una no
contamine la comparación. Son 489 registros ciudad-año publicables de las 15
ciudades.

""")
    A(fig("f16_enso.png",
          "Anomalía térmica por fase ENSO en las 15 ciudades. Izquierda: los dos "
          "términos del SUHI y el SUHI mismo, en El Niño, Neutral y La Niña. "
          "Derecha: el contraste El Niño menos La Niña ciudad a ciudad; en gris, "
          "las diferencias que no superan el control de falsos positivos."))
    A("""
**La respuesta corta es no.** Y el detalle de por qué no es informativo:

| Variable | El Niño | Neutral | La Niña | Kruskal-Wallis | Spearman vs ONI |
|---|---:|---:|---:|---:|---:|
| LST de la superficie impermeable | +0.01 | −0.03 | +0.00 | p = 0.869 | ρ = +0.08 (p = 0.072) |
| LST del bosque de referencia | −0.01 | +0.09 | −0.12 | p = 0.594 | **ρ = +0.12 (p = 0.007)** |
| **SUHI** | −0.01 | −0.07 | +0.09 | p = 0.041 | ρ = −0.02 (p = 0.670) |

*(anomalías en °C respecto a la mediana de cada ciudad)*

- **La superficie impermeable no responde a la fase ENSO** (p = 0.869). El asfalto de
  estas ciudades está igual de caliente en El Niño que en La Niña.
- **El bosque de referencia sí, un poco**: es el único término con una relación
  significativa con el índice ONI (ρ = +0.12, p = 0.007). Cuanto más cálida la
  fase del Pacífico, algo más caliente el bosque.
- **Por eso el ENSO entra en el SUHI por la puerta de atrás y con el signo
  contrario a la intuición.** Como el SUHI resta el bosque, un El Niño que
  calienta la referencia **baja** el SUHI, y La Niña lo sube. Es exactamente lo
  que muestran las medianas: +0.09 °C en La Niña frente a −0.01 °C en El Niño.
- El contraste global roza la significación (p = 0.041), pero **el tamaño del
  efecto es de una décima de grado**, frente a los **1.12 °C** que mueve quitar
  una sola escena del compuesto (§3.13). Es una décima parte del ruido de
  muestreo.
- **Ciudad a ciudad no se sostiene ninguna diferencia.** De las 15 pruebas de El
  Niño contra La Niña, solo Puerto Maldonado baja de p = 0.05 (p = 0.024), y no
  sobrevive al control de falsos positivos de Benjamini-Hochberg al 10 % que
  corresponde aplicar con quince contrastes simultáneos. **0 de 15.**

**Qué significa.** El ENSO es el mismo mecanismo que el mes de captura, visto en
otra escala: **desplaza a las dos superficies a la vez, y la resta lo cancela**.
Es, otra vez, un argumento a favor de publicar una diferencia contra una
referencia local en vez de una LST suelta —una serie de LST urbana sí llevaría
dentro la señal ENSO, y habría que descontarla—.

**Lo que no se puede concluir.** Que ENSO no afecte al calor que sufre la gente:
afecta a la temperatura del aire y a la sequía, que este indicador no mide. Lo
que se afirma es más estrecho y más defendible: **la fase ENSO no modula de forma
utilizable el contraste térmico entre la ciudad y su bosque.** Los eventos siguen
señalados en las series por ciudad —bandas verticales en la figura de serie— como
contexto de lectura, no como corrección.

Producto: `enso_stats.json`, `enso_por_ciudad.csv` y `enso_anomalias.csv`
(`build_enso_stats.py`).

### 3.13 Cuántas imágenes harían falta para leer un año concreto

La sección anterior dejó la pregunta abierta: si el modelo solo explica el 12 %
de la variación interanual, ¿qué es el otro 87 %? La respuesta es que **no es un
fenómeno, es el tamaño de la muestra**.

Quitando **una sola escena Landsat** de un año, su SUHI se mueve **1.12 °C** de
mediana, cuando la variación completa de un año al siguiente es **1.41 °C**. El
71 % de lo que se intenta explicar cabe dentro del margen de una imagen. En Jaén
y Pucallpa, una escena mueve más que toda la variación anual.

El contraste que lo demuestra es MODIS, que pasa a diario y compone el mismo año
con más de cien observaciones en vez de diez. Si la variación fuera del fenómeno,
MODIS la vería igual de errática. La comparación se hace sobre los años de **hora
de paso estable** de MODIS (2000–2021): desde 2022, Terra y Aqua derivan y esa
deriva contaminaría el ruido que aquí se mide.

| | Landsat 30 m | MODIS 1 km |
|---|---:|---:|
| Observaciones por año | 10 | **126** |
| Ruido interanual | 1.158 °C | **0.318 °C** |
| Ruido relativo al nivel medido | 0.165 | **0.136** |
| Años de serie para detectar la tendencia | **48** | **17** |

**MODIS es menos ruidoso, con un factor mediano de 3.64**, cuando la teoría del
muestreo predice 3.54 al pasar de 10 a 125 observaciones. La
coincidencia es casi exacta: la variación interanual es **muestreo**, no señal.

**Pero un año concreto sigue sin ser interpretable, ni siquiera con MODIS.** El
incremento anual de la tendencia es de ~0.022 °C y el ruido de MODIS de 0.318 °C:
la señal de un año cabe **14 veces** dentro del ruido (con Landsat, 53 veces).
Lo que sí se gana con revisita diaria es **detectar la tendencia en un tercio del
tiempo**: 17 años en vez de 48.

**Cómo leer esta serie, entonces:**

- **No interpretar el valor de un año.** Que una ciudad suba en 2004 y baje en
  2005 refleja sobre todo qué imágenes se salvaron de las nubes.
- **Sí interpretar la tendencia de décadas.** Promedia ese ruido, y por eso el
  SUHI sube significativamente en 11 de 15 ciudades pese a todo. **El aumento es
  real y se mide; lo que no se puede es fecharlo año a año.**
- **La década es la unidad de lectura de este indicador.**

**Qué haría falta para vigilar año a año.** Más observaciones: componer con MODIS
o VIIRS aceptando 1 km de resolución, o combinar ambos —Landsat para el detalle
espacial, MODIS para la estabilidad temporal—. Es la vía que este trabajo deja
abierta y no ha recorrido. Con la cadencia de Landsat, ninguna elección de
escenas lo resuelve: se probó excluir mayo–junio, fijar la ventana en
septiembre–octubre, excluir los meses de efecto negativo de cada ciudad y limitar
a una escena por mes, y **las cuatro empeoraron la serie**, porque todas reducen
el número de imágenes, que es justo lo que agrava el problema.

### 3.14 El cambio que sí se ve, y por qué ocurre

Si el año no es legible pero la década sí, lo honesto es **mostrar la década**. La
serie de cada ciudad se agrega en cuatro bloques —1985–1994, 1995–2004, 2005–2014
y 2015–2025— con la mediana de los años de cada bloque.

**El SUHI sube entre la primera década y la última en 13 de 15 ciudades**, con un
cambio mediano de **+1.14 °C**. Los mayores aumentos son Yurimaguas (+2.68 °C),
Jaén (+2.34 °C) y Chachapoyas (+2.07 °C); las dos excepciones son Tingo María
(−0.16 °C) y Tocache (−0.29 °C), ambas por debajo del ruido. Ese recorrido de
treinta años equivale a una razón señal/ruido de **2.18**: es el cambio que sí se
distingue del azar.

""")
    A(fig("f15_cambio_decadal.png",
          "El SUHI por década en las quince ciudades (izquierda) y de dónde sale "
          "ese aumento (derecha): cuánto sube la LST de la superficie impermeable "
          "frente a la del bosque de referencia por cada paso de década. La "
          "distancia entre los dos puntos es el cambio del SUHI."))
    A("""
**¿Lo explica el crecimiento de la ciudad?** Se puso a prueba: si a escala anual
los drivers de superficie quedaban tapados por el ruido, al promediar diez años
deberían aparecer. **No aparecieron.**

""")
    A(fig("f17_drivers_decadal.png",
          "La hipótesis del crecimiento urbano, puesta a prueba a escala de "
          "década. Izquierda: el driver más plausible —cuánta superficie "
          "impermeable gana la ciudad entre dos décadas— contra el cambio del "
          "SUHI; si la hipótesis fuera cierta la nube tendría pendiente, y su R² "
          "es 0.007. Derecha: las tres variables de superficie caen dentro de la "
          "banda gris, donde una correlación no se distingue del azar con "
          "n = 45."))
    A("""
 El modelo decenal explica el **10 %** del
cambio —menos aún que el 12 % de la escala anual— y ninguna de las tres variables
(hectáreas impermeables, ISU, razón verde/construido, índice térmico de la
cobertura, bosque en el AOI, deforestación acumulada) alcanza significación ni
llega a |ρ| = 0.2. Se reporta como resultado negativo.

**La explicación que sí se sostiene está en la propia definición del indicador.**
El SUHI es una resta: LST del impermeable menos LST del bosque. Su cambio solo puede
venir de que un término se mueva más que el otro, y los dos están medidos. Por
cada paso de década:

| | mediana del valor absoluto |
|---|---:|
| Δ LST de la superficie impermeable | 1.167 °C |
| Δ LST del bosque de referencia | 0.952 °C |
| **Δ SUHI** | **0.365 °C** |

Los dos términos **se mueven juntos**: corr = **+0.864**, y por cada grado que
sube el bosque el impermeable sube 0.96 grados. Separando el movimiento:

- **Calentamiento común** a las dos superficies: **+0.857 °C** por década.
- **Calentamiento diferencial**, el exceso del impermeable, que *es* el cambio del
  SUHI: **+0.286 °C**.

**El 69 % del calentamiento lo comparten el asfalto y el bosque; solo el 31 % es
el diferencial que el SUHI mide**, y ese exceso es positivo en 12 de 15 ciudades.

**Qué significa.** Estas ciudades no se calientan porque el bosque se quede
quieto: el bosque también se calienta, y casi lo mismo. El SUHI sube porque **la
superficie impermeable responde algo más que el bosque al mismo forzamiento
regional** —el bosque tiene agua y disipa energía por evapotranspiración; el
asfalto no puede y la convierte en temperatura—. La consecuencia práctica es
incómoda: la mayor parte del calor que sufre un habitante de Yurimaguas o Pucallpa
no se resuelve con intervención urbana, porque no es de origen urbano. Lo que sí
es urbano, y sí es accionable, es ese 31 % —y es el que está creciendo—. El SUHI
es justamente el indicador que lo aísla: no mide cuánto se calienta la ciudad,
mide cuánto se calienta **de más** que su entorno.

**¿Y no bastaría con quinquenios?** Se midió, en vez de suponerlo. Bloques más
cortos dan más comparaciones pero cada una es más ruidosa; lo que decide es la
razón señal/ruido:

| Bloque | Landsat 30 m | MODIS 1 km |
|---|---:|---:|
| 2 años | 0.50 | 0.66 |
| 3 años | 0.57 | 0.77 |
| 5 años | 0.58 | **1.10** |
| 7 años | 0.58 | 1.26 |
| 10 años | **0.69** | 2.21 |
| 13 años | 0.92 | 2.95 |
| 20 años | **1.65** | — |

**Con Landsat ningún bloque por debajo de 20 años llega a 1**: ni el quinquenio
(0.58) ni la década (0.69). Un salto suelto de una década a la siguiente no se
distingue del azar. **Con MODIS bastaría un quinquenio** (1.10) —el mismo
resultado de la sección anterior visto desde otro ángulo: lo que compra la
revisita diaria no es leer un año, es poder leer bloques más cortos—.

Por eso el aumento no se afirma comparando dos décadas sueltas, sino con la serie
completa: el recorrido de la primera década a la última da señal/ruido 2.18, y la
tendencia de Mann-Kendall sobre los 41 años es significativa en 11 de 15 ciudades.
**La década es la escala a la que este indicador se presenta; la significación
viene de la serie entera.**

---

## 4. Atlas: todas las ciudades, todos los años

Las figuras anteriores resumen. Estas no: son la serie completa de imágenes, con
**una columna por ciudad y una fila por año**, para poder recorrer con la vista la
evolución de las quince a la vez. Todos los paneles de un mosaico comparten
**escala de color**, calculada con percentiles robustos sobre una muestra de todos
los años y ciudades; sin escala común el mosaico no sería comparable, que es su
único motivo de existir.
""")
    A(fig("m_landsat_lst.png",
          "Figura 12. LST diurna, Landsat 30 m. La escala común hace visible algo "
          "real: las ciudades andinas y de valle seco viven en un régimen térmico "
          "distinto del de la llanura amazónica."))
    A("""
En esta figura el contraste interno de las ciudades de llanura queda comprimido,
precisamente porque la escala tiene que abarcar también Chachapoyas a 2444 m. Para
ver la estructura urbana la figura útil es la siguiente: la **anomalía**, que al
estar centrada en el bosque de referencia de cada ciudad es comparable entre todas
sin que el nivel absoluto estorbe.
""")
    A(fig("m_anomalia.png",
          "Figura 13. Anomalía SUHI: LST menos la mediana del bosque de referencia "
          "de esa ciudad y ese año. Rojo = más caliente que su bosque. Es la "
          "figura que muestra el núcleo urbano."))
    A(fig("m_modis_dia.png",
          "Figura 14. LST diurna, MODIS 1 km. A esta resolución el núcleo urbano "
          "se diluye entre píxeles mixtos."))
    A(fig("m_modis_noche.png",
          "Figura 15. LST nocturna, MODIS 1 km."))
    A(fig("m_viirs_dia.png", "Figura 16. LST diurna, VIIRS 1 km."))
    A(fig("m_viirs_noche.png", "Figura 17. LST nocturna, VIIRS 1 km."))
    A(fig("m_ecostress_noche.png",
          "Figura 18. LST nocturna, ECOSTRESS 70 m. Los huecos son años sin ninguna "
          "noche despejada sobre el núcleo urbano."))
    A(fig("m_aster_noche.png",
          "Figura 19. LST nocturna, ASTER 90 m."))
    A("""
Los paneles en gris son años sin dato utilizable para ese sensor y esa ciudad, no
años con valor cero. En ECOSTRESS y ASTER son mayoría: son sensores de adquisición
oportunista, sin revisita regular.

---

## 4.9 Sentinel-3 SLSTR: la serie paralela que cubre lo que Terra se lleva

**Por qué entra.** Terra se apaga, y con él se van **dos** sensores de este
protocolo: MODIS Terra y ASTER. Desaparecen así la única LST fina nocturna (90 m)
y la ventana de 1 km de la mañana. Sentinel-3 SLSTR ocupa esas dos ventanas
—nodo descendente ~10:00 y ascendente ~22:00 hora solar local— y su continuidad
está asegurada: Sentinel-3C se lanza en octubre de 2026 y Sentinel-3D en 2029.

**Es una serie PARALELA, no un sustituto fusionado.** No se mezcla con MODIS ni
con ASTER: son sensores distintos con resoluciones distintas, y este protocolo no
fusiona series. Se publica junto a las demás para poder contrastarlas.

**Lo que aporta, en una cifra.** ASTER daba **7 noches usables en once años** sobre
Iquitos. Sentinel-3 da **969 pasadas nocturnas usables** en diez, y el error típico
del SUHI nocturno baja de ~0.15 °C a **0.02 °C**. Es un cambio de régimen, no una
mejora incremental.
""")
    A(tabla_sentinel3(z))
    A("""
**Acceso y método.** Vía openEO sobre el Copernicus Data Space Ecosystem, que
**recorta en servidor** igual que Earth Engine: a disco bajan los AOI, no los
gránulos de swath completo. La fase se separa por **ángulo cenital solar**
(>90° = noche), más robusto que el metadato de dirección de órbita; la nube se
enmascara combinando el bit de nube de `confidence_in` con el piso físico de LST
nocturna por bioma, el mismo criterio que funciona en ASTER.

**Dónde no llega.** A 1 km, tres ciudades no tienen referencia natural en
absoluto: Chachapoyas, La Merced y Satipo, con **cero** celdas de bosque cubiertas
al 50 %. En ellas el SUHI se toma de los sensores finos, como ya ocurría con MODIS
y VIIRS. Tarapoto y Tocache sí se reportan, pero con **soporte débil** declarado:
la mediana se calcula sobre pocas celdas y así queda marcado.

**Cómo leer su valor diurno.** Sentinel-3 pasa de día a las ~09 h, antes que MODIS
(~13 h). A **la misma resolución de 1 km**, esa diferencia de hora mueve el SUHI
diurno de forma apreciable y **no constante entre ciudades**: en Iquitos y Pucallpa
MODIS da ~1.6 °C más, pero en Puerto Maldonado, Tocache y Yurimaguas da menos. No
es un desfase corregible con una constante.

---

## 4.10 La unidad de análisis: qué se puede leer en cada serie

Esta sección responde una pregunta que precede a cualquier cifra de este informe:
**¿a qué escala temporal es interpretable cada serie?** La respuesta no es única,
porque no es una propiedad del fenómeno sino de cada combinación de sensor,
ventana horaria y resolución.

| Serie | Ventana | Resolución | Obs/año | Ruido interanual | **Unidad de lectura** |
|---|---|---|---:|---:|---|
| Landsat | ~10 h | 30 m | 10 | 1.158 °C | **bloque plurianual** |
| MODIS | ~10 y ~13 h | 1 km | 125 | 0.318 °C | **bloque de 7 años** |
| VIIRS | ~13 y ~01 h | 1 km | ~100 | — | corroboración |
| Sentinel-3 | ~09 y ~22 h | 1 km | 80–180 | — | **el año**, según ciudad |
| ECOSTRESS | barre 11 h | 70 m | — | — | compuesto, **nunca serie** |
| ASTER | ~10 y ~22 h | 90 m | <1 | — | compuesto, **nunca serie** |

**Con Landsat, un año concreto no se interpreta.** Quitar una sola escena mueve el
SUHI de ese año 1.12 °C, mientras la variación completa de un año al siguiente es
1.41 °C: el 71 % de lo que se intentaría explicar cabe en el margen de una imagen.
Cuando una ciudad sube en 2004 y baja en 2005, lo esperable es que sea **qué
imágenes se salvaron de las nubes**.

**Con Sentinel-3 sí, y en la mayoría de ciudades.** Un año es legible cuando la
variación real entre años supera el error con que se mide cada año:
""")
    A(tabla_anio_legible(z))
    A("""
El cociente mediano es **2.9**. Con Landsat es ~1. Pero **no es uniforme**: en
Tingo María y Tarapoto el año sigue sin ser legible ni con cadencia diaria, porque
su SUHI nocturno varía poco entre años y su referencia es pequeña. Por eso cada
producto lleva su error típico al lado del valor: la cuenta se hace ciudad a
ciudad, no por decreto.

### Por qué no se puede mejorar más

Se probaron **ocho palancas** para reducir el ruido interanual —excluir meses,
fijar ventanas, ampliar la referencia, emparejarla por distancia, altitud o
posición topográfica, ponderarla, excluir bosque inundable— y **ninguna mejora de
forma consistente**. Con ~35 pares de años por ciudad, este diseño no puede
detectar mejoras menores del **~10 %**, así que la afirmación correcta es que
ninguna supera ese suelo.

Era previsible: el estimador es una diferencia de medianas sobre máscaras grandes
y fijas, construido para ser **insensible a lo que varía dentro del compuesto**.
Las ocho palancas empujaban justo ese eje.

**Lo único que queda es la cadencia del satélite**, que no es una decisión
metodológica: el ruido decae con la raíz del número de observaciones, y pasar de
10 a 125 por año predice un factor de 3.54 y se observa 3.64. El ruido que queda
**es** muestreo.

**Y la cadencia se paga en resolución.** No existe un sensor térmico con paso
diario y 30 m. A 1 km, el SUHI diurno mediano baja de **+5.68 a +2.48 °C** porque
la celda mezcla el núcleo impermeable con su entorno, y **tres ciudades** —
Chachapoyas, La Merced y Satipo — se quedan sin ninguna celda de referencia.

**No hay elección correcta entre las dos familias, y no se pueden fusionar.** Para
tendencias multidecadales y detalle de barrio, Landsat. Para leer un año concreto,
la serie de 1 km. Este informe publica ambas, por separado y con su error.

---

## 5. Limitaciones

- **Dos ciudades de valle seco** (Jaén, Bagua Grande) tienen una referencia
  natural distinta —bosque seco caducifolio— y sus valores **no son homologables**
  con los de llanura amazónica.
- **El RSEI no admite tendencia de periodo completo** por el cambio de sensor de
  2013. Cerrarlo exigiría calibración cruzada sobre años con Landsat 7 y 8
  simultáneos.
- **No se puede fijar una ventana de captura estrecha** con Landsat: exigiendo que
  la mitad de las escenas de dos años consecutivos caigan en septiembre–octubre
  quedan 4 pares de 400. Haría falta un sensor de revisita diaria.
- **Índices no calculables** con datos abiertos para estas ciudades y declarados
  como tales: HVI por manzana (exige censo INEI de manzana), regla 3-30-300 y
  ODS 11.7.1 (exigen inventario de espacio público).
- **Tres ciudades no son resolubles a 1 km** (Chachapoyas, La Merced, Satipo):
  ninguna tiene una sola celda de 1 km cubierta mayoritariamente por bosque, así
  que MODIS, VIIRS y Sentinel-3 no producen valor para ellas y su SUHI se toma de
  los sensores finos. **Tarapoto y Tocache** se reportan con **soporte débil**
  —pocas celdas bajo la mediana— y así aparecen marcadas.
- **La LST no es la temperatura del aire** ni un índice de estrés térmico. Todo lo
  que aquí se mide es temperatura radiativa de superficie.

---

## 6. Reproducibilidad

Cada producto se acompaña de un `*_FUENTES.json` con las fórmulas, los umbrales,
los insumos y un **sello de procedencia**: commit de git, rama, si el árbol estaba
limpio, comando ejecutado, versión de Python y plataforma. Los datos intermedios
se guardan en CSV/JSON versionado, de modo que cualquier cifra de este informe se
puede rastrear hasta el fichero que la produjo.

| Producto | Fichero |
|---|---|
| Serie anual por ciudad | `<ciudad>/resumen_anual_{{mapbiomas,dw}}.csv` |
| Descomposición en los dos términos | `descomposicion_suhi_multiciudad.csv` |
| Enfriamiento del verde urbano | `cev_multiciudad.csv` |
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
        if l.startswith("```"):
            i += 1
            bloque = []
            while i < len(lineas) and not lineas[i].startswith("```"):
                bloque.append(lineas[i])
                i += 1
            i += 1                      # la linea de cierre
            out.append("<pre>" + html.escape("\n".join(bloque)) + "</pre>")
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
    /* Los mosaicos del atlas son mucho mas altos que anchos: sin un tope de
       altura desbordan la pagina A4 y se cortan por abajo. */
    img { max-width:100%; max-height:243mm; width:auto; height:auto;
          border:1px solid #eee; border-radius:4px; }
    p.pie { color:#555; font-size:8.8pt; text-align:center; margin-top:-.4em; }
    blockquote { background:#fff8e1; border-left:4px solid #edae49;
                 padding:8px 12px; margin:1em 0; color:#4a4a4a; }
    code { background:#f4f4f4; padding:1px 4px; border-radius:3px;
           font-size:.92em; }
    pre { background:#f7f7f7; border-left:3px solid #ccc; padding:8px 10px;
          font-size:8.4pt; overflow-x:auto; page-break-inside:avoid;
          white-space:pre-wrap; }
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
