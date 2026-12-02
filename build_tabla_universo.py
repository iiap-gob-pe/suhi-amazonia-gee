# -*- coding: utf-8 -*-
"""La tabla viva del universo procesable, dentro de la metodologia.

Sustituye a las tablas escritas a mano. Lista **las 31 aglomeraciones (39
centros poblados) que pasan C1-C4** y se regenera cuando cambia algo, de modo
que C5 y C6 se mantienen al dia solos:

  C5  se lee del estado real de los productos: una ciudad "cumple" cuando su
      serie SUHI existe y alcanza el minimo de anos; "en proceso" cuando tiene
      AOI pero aun no serie; "pendiente" cuando ni eso.
  C6  es la prioridad de ejecucion, calculada con pesos declarados, y solo
      tiene sentido sobre lo que todavia no se ha procesado.

El bloque se inserta en METODOLOGIA_GEE_variante.md entre las marcas
<!-- TABLA_UNIVERSO_INICIO --> y <!-- TABLA_UNIVERSO_FIN -->, asi que basta
volver a correr este script para actualizar el documento.

C6, LA PRIORIDAD, Y POR QUE NO ES "LA MAS GRANDE"
-------------------------------------------------
El protocolo define C6 como ordenamiento por vulnerabilidad. Aqui se concreta
con cuatro terminos medibles, declarados y con peso explicito:

  0.35  registro en 1985-1994, la decada floja (solo Landsat 5) y la que
        contiene El Nino del 87 y el del 91-92. Sin ella no hay cuarenta anos.
  0.25  serie completa: anos con >= 5 escenas sobre los 41.
  0.20  tamano de la aglomeracion (log de la poblacion censada de 2017).
  0.20  independencia espacial: distancia a la ciudad ya procesada mas
        cercana. El estudio ya tiene cuatro ciudades en el Mayo-Huallaga y
        anadir vecinas no aporta grados de libertad.

Y un multiplicador de diseno: **x1.5 si la ciudad es de Selva Baja**, porque
es ahi donde existe el contraste ENSO del SUHI (-0.361 C frente a +0.037 C en
Selva Alta, Mann-Whitney p = 0.016) y donde el diseno esta corto de casos.

Uso:
  python build_tabla_universo.py [--escribir]
"""
import argparse
import datetime as dt
import io
import os
import sys

import numpy as np
import pandas as pd

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")
PRODUCTOS = os.path.dirname(DATA.rstrip("\\/"))
INTERIM = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026\data\interim"
DOC = (r"X:\Islas_calor\Codigo\Islas_calor_satelite_metd_2026_gee"
       r"\METODOLOGIA_GEE_variante.md")
MARCA_INI = "<!-- TABLA_UNIVERSO_INICIO -->"
MARCA_FIN = "<!-- TABLA_UNIVERSO_FIN -->"

UMBRAL_C5_ANIOS = 10
DECADA1 = (1985, 1994)


def slug(nombre):
    import unicodedata
    s = unicodedata.normalize("NFKD", str(nombre)).lower()
    s = "".join(c for c in s if not unicodedata.combining(c))
    return "_".join(s.split())


def estado_c5(nombre_slug, suhi):
    """Estado real de C5 leido de los productos, no declarado a mano."""
    fila = suhi[suhi.ciudad == nombre_slug]
    if not fila.empty and float(fila.iloc[0].get("n_MB", 0)) >= UMBRAL_C5_ANIOS:
        return "cumple", int(fila.iloc[0]["n_MB"])
    if os.path.exists(os.path.join(INTERIM, nombre_slug, "aoi_fijo.gpkg")):
        return "en proceso", 0
    return "pendiente", 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--escribir", action="store_true",
                    help="inserta la tabla en la metodologia")
    a = ap.parse_args()

    c = pd.read_csv(os.path.join(DATA, "cascada", "cascada_criterios.csv"),
                    dtype={"codigo_ign": str})
    u = pd.read_csv(os.path.join(DATA, "universo_selva",
                                 "universo_selva_candidatos.csv"),
                    dtype={"codigo_ign": str})
    cen = pd.read_csv(os.path.join(DATA, "censo2017",
                                   "censo2017_centros_poblados.csv"),
                      dtype={"codigo_ign": str})
    suhi = pd.read_csv(os.path.join(PRODUCTOS,
                                    "resumen_SUHI_multiciudad_v2.csv"))
    sc = u.set_index("codigo_ign")[["sincep_jerarquia", "sincep_rango"]]
    c = c.merge(cen[["codigo_ign", "altitud_m"]], on="codigo_ign", how="left")

    ok = c[c["escalon"] == "pasa C1-C4"].copy()
    print(f"{len(ok)} centros poblados pasan C1-C4")

    # Elevacion mediana del AOI de las ciudades ya procesadas.
    import json
    elev_aoi = {}
    for d in os.listdir(PRODUCTOS):
        f = os.path.join(PRODUCTOS, d, "reporte_calidad.json")
        if not os.path.exists(f):
            continue
        try:
            with open(f, encoding="utf-8") as fh:
                j0 = json.load(fh)
            v = j0.get("elevacion_aoi_mediana_m") if isinstance(j0, dict) \
                else None
            if v is None and isinstance(j0, dict):
                for k0 in j0:
                    if (isinstance(j0[k0], dict)
                            and "elevacion_aoi_mediana_m" in j0[k0]):
                        v = j0[k0]["elevacion_aoi_mediana_m"]
                        break
            if v is not None:
                elev_aoi[d] = float(v)
        except Exception:                                    # noqa: BLE001
            pass
    print(f"   elevacion de AOI leida en {len(elev_aoi)} ciudades")

    # Registro Landsat por decada, si ya se calculo en la priorizacion.
    fp = os.path.join(DATA, "priorizacion", "priorizacion_ciudades_nuevas.csv")
    pri = pd.read_csv(fp) if os.path.exists(fp) else pd.DataFrame()

    filas = []
    for ag, s in ok.groupby("aglomeracion_id"):
        s = s.sort_values("mancha_km2", ascending=False)
        cab = s.iloc[0]
        nombres = [str(x).title() for x in s.centro_poblado]
        estudio = sorted(x for x in s.ciudad_estudio.dropna().unique()
                         if str(x) != "nan")
        # El nombre interno con el que el pipeline guarda sus productos
        sl = slug(estudio[0]) if estudio else slug(cab.centro_poblado)
        if sl == "tocache_nuevo":
            sl = "tocache"
        c5, n_anios = estado_c5(sl, suhi)
        j = sc.loc[cab.codigo_ign] if cab.codigo_ign in sc.index else None
        # La cota manda, pero cual: en las ya procesadas, la MEDIANA DEL AOI,
        # que es la que usa el estudio; en las demas no existe, asi que se usa
        # la altitud censal del centro poblado cabecera. Sin esto Pucallpa
        # salia Selva Alta (su cabecera es San Pablo de Tushmo) y Tarapoto
        # Selva Baja (su centro poblado esta a 342 m y su AOI a 516 m).
        alt = elev_aoi.get(sl, cab.get("altitud_m"))
        filas.append({
            "aglomeracion": " + ".join(nombres),
            "slug": sl,
            "departamento": str(cab.departamento).title(),
            "pob_2017": int(cab.aglomeracion_pob_2017),
            "ccpp": int(cab.aglomeracion_ccpp),
            "mancha_ha": round(cab.mancha_km2 * 100),
            "altitud_m": alt,
            "subregion": ("Selva Baja" if pd.notna(alt) and alt < 400
                          else "Selva Alta"),
            "escenas_ano": int(cab.c4_mediana_escenas),
            "pct_anios_c4": round(float(cab.c4_pct_anios)),
            "jerarquia": (j["sincep_jerarquia"] if j is not None
                          and pd.notna(j["sincep_jerarquia"]) else "—"),
            "rango": (j["sincep_rango"] if j is not None
                      and pd.notna(j["sincep_rango"]) else "—"),
            "c5": c5, "anios_suhi": n_anios,
            "en_estudio": bool(estudio),
            "lon": cab.lon, "lat": cab.lat})
    t = pd.DataFrame(filas)

    # ----------------------------------------------------- C6, la prioridad
    ya = t[t.c5 == "cumple"][["lon", "lat"]].to_numpy()
    def dist_min(r):
        if len(ya) == 0:
            return 0.0
        d = np.hypot((ya[:, 0] - r.lon) * 111.32 * np.cos(np.radians(r.lat)),
                     (ya[:, 1] - r.lat) * 110.57)
        return float(d.min())
    t["km_a_procesada"] = t.apply(dist_min, axis=1)
    if not pri.empty:
        m = pri.set_index("ciudad")["1985s"].to_dict()
        t["decada1"] = [m.get(x.split(" + ")[0], np.nan)
                        for x in t.aglomeracion]
    else:
        t["decada1"] = np.nan
    # Para las que no tienen el dato por decada, se usa el % de anos de C4.
    t["decada1"] = t["decada1"].fillna(t["pct_anios_c4"] / 10.0)

    def n01(s):
        s = pd.to_numeric(s, errors="coerce")
        return (s - s.min()) / max(s.max() - s.min(), 1e-9)

    t["c6_bruto"] = (0.35 * n01(t.decada1) + 0.25 * n01(t.pct_anios_c4)
                     + 0.20 * n01(np.log10(t.pob_2017))
                     + 0.20 * n01(t.km_a_procesada))
    t["c6"] = t.c6_bruto * np.where(t.subregion == "Selva Baja", 1.5, 1.0)
    t.loc[t.c5 == "cumple", "c6"] = np.nan        # ya procesada: sin prioridad
    t["c6_orden"] = t.c6.rank(ascending=False, method="min")

    t = t.sort_values(["c5", "pob_2017"],
                      key=lambda s: s.map({"cumple": 0, "en proceso": 1,
                                           "pendiente": 2}) if s.name == "c5"
                      else -s)
    print(t.c5.value_counts().to_string())

    # ----------------------------------------------------- tabla markdown
    L = [MARCA_INI,
         f"<!-- generado por build_tabla_universo.py el "
         f"{dt.date.today().isoformat()} — no editar a mano -->", "",
         "| # | Aglomeración | Depto. | Pob. 2017 | Mancha | Subregión | "
         "Esc./año | Rango SINCEP | C1 | C2 | C3 | C4 | **C5** | **C6** |",
         "|--:|---|---|---:|---:|---|---:|---|:--:|:--:|:--:|:--:|:--:|--:|"]
    ICO = {"cumple": "✓", "en proceso": "⏳", "pendiente": "·"}
    for i, (_, r) in enumerate(t.iterrows(), 1):
        c6 = "—" if pd.isna(r.c6) else f"{int(r.c6_orden)}.ª"
        neg = "**" if r.subregion == "Selva Baja" else ""
        L.append(
            f"| {i} | {'**' if r.c5 != 'cumple' else ''}{r.aglomeracion}"
            f"{'**' if r.c5 != 'cumple' else ''} | {r.departamento} | "
            + f"{r.pob_2017:,} | {r.mancha_ha:,} ha | ".replace(",", " ")
            + f"{neg}{r.subregion}{neg} | "
            f"{r.escenas_ano} | {r.rango} | ✓ | ✓ | ✓ | ✓ | "
            f"{ICO[r.c5]} {r.c5}"
            + (f" ({r.anios_suhi} años)" if r.c5 == "cumple" else "")
            + f" | {c6} |")
    L += ["", f"**{int((t.c5 == 'cumple').sum())} procesadas · "
              f"{int((t.c5 == 'en proceso').sum())} en proceso · "
              f"{int((t.c5 == 'pendiente').sum())} pendientes** de "
              f"{len(t)} aglomeraciones ({len(ok)} centros poblados) que "
              "cumplen C1–C4.", "",
          "C5 se lee del estado real de los productos. C6 es la prioridad de "
          "ejecución sobre lo que falta, con los pesos declarados en "
          "`build_tabla_universo.py`: registro en 1985–1994 (0,35), serie "
          "completa (0,25), tamaño (0,20) e independencia espacial (0,20), "
          "multiplicado por 1,5 en **Selva Baja**, que es donde existe el "
          "contraste ENSO del SUHI y donde el diseño está corto de casos.",
          MARCA_FIN]
    bloque = "\n".join(L)
    fp = os.path.join(DATA, "universo_procesable.csv")
    t.drop(columns=["c6_bruto"]).to_csv(fp, index=False, encoding="utf-8")
    print(f"\n-> {fp}")

    if a.escribir:
        doc = io.open(DOC, encoding="utf-8").read()
        if MARCA_INI in doc and MARCA_FIN in doc:
            i = doc.index(MARCA_INI)
            j = doc.index(MARCA_FIN) + len(MARCA_FIN)
            doc = doc[:i] + bloque + doc[j:]
            io.open(DOC, "w", encoding="utf-8").write(doc)
            print(f"-> tabla insertada en {os.path.basename(DOC)}")
        else:
            print("AVISO: no encuentro las marcas en la metodologia. "
                  "Pega esto donde corresponda:\n")
            print(bloque)
    else:
        print("\n" + bloque)
    return 0


if __name__ == "__main__":
    sys.exit(main())
