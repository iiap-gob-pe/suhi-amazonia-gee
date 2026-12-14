"""CUADRO MULTISENSOR DÍA/NOCHE del universo de estudio (metodología §10.6).

Consolida, por ciudad, el SUHI de TODOS los sensores térmicos disponibles en sus
dos fases, con las banderas de soporte que impiden confundir un valor robusto con
uno apoyado en pocas celdas:

  DÍA    Landsat 30 m (serie MapBiomas 1985-2025, nivel mediano)  <- el fino, la referencia
         MODIS 1 km (media de la serie 2000-2025)
         VIIRS 1 km (media de la serie 2012-2025)
  NOCHE  MODIS 1 km / VIIRS 1 km (medias de serie)
         ECOSTRESS 70 m (producto climatológico, anomalía + cobertura urbana completa)
         ASTER 90 m (producto climatológico, mediana por noche)

Banderas: `no_resoluble_1km` (la máscara no existe en la grilla de 1 km),
`soporte_debil_1km` (<10 celdas), `ref_debil` (referencia de bosque escasa).

Salida: <OUTPUT>/resumen_daynight_multiciudad.csv (+ .md legible)

Uso:
    python build_resumen_daynight_multiciudad.py
"""

from __future__ import annotations

import csv
import json
import os

import config
# Universo canonico desde disco (config.ciudades_estudio), que ya excluye a
# Jaen, Bagua Grande y Chachapoyas por incumplir C1 (region natural Selva):
# desde el 2026-11-30 no aparecen en ningun analisis ni informe final, asi que
# aqui no hay nada que marcar ni excluir despues.
# Universo MEDIDO (config.ciudades_analizadas): este producto se cita
# como resultado, de modo que no puede incluir una ciudad sin ningun
# ano util. Ver la nota de ciudades_analizadas en config.py.
TODAS = config.ciudades_analizadas("resumen_anual_mapbiomas.csv")

ROOT = config.OUTPUT_DIR


def _read_json(fp):
    try:
        with open(fp, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return None


def _serie_mean(fp, col):
    """Media de una columna numérica de un CSV de serie (ignora vacíos)."""
    if not os.path.isfile(fp):
        return None, 0
    vals = []
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            v = (r.get(col) or "").strip()
            if v:
                try:
                    vals.append(float(v))
                except ValueError:
                    pass
    return (round(sum(vals) / len(vals), 2), len(vals)) if vals else (None, 0)


def _landsat_day(city):
    """Nivel diurno fino: el MISMO que la Tabla 3 del articulo.

    Mediana entre anios de `SUHI_A_expansion_C` sobre los anios cuyo
    `flag_calidad` esta en `config.FLAGS_UTILES`, leida de la serie MapBiomas.
    Es la cantidad que `build_cifras_manuscrito.py` publica como nivel por
    ciudad, de manera que el contraste entre fases y entre rejillas compara lo
    mismo que la tabla principal.

    Antes tomaba la MEDIA de los anios publicables de `resumen_anual_dw.csv`, la
    serie Dynamic World de 2016-2025. Eso daba entre cinco y diez anios por
    ciudad frente a los 29 a 41 de la serie principal, de modo que el cociente
    noche/dia y la correlacion entre fases cruzaban dos soportes distintos; lo
    senialo la revision v6. Dynamic World sale del articulo por decision del
    autor el 2026-12-08: aqui ya no se lee esa serie, ni como respaldo.
    """
    fp = os.path.join(ROOT, city, "resumen_anual_mapbiomas.csv")
    if not os.path.isfile(fp):
        return None, 0, ""
    vals = []
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if (r.get("flag_calidad") or "").strip() not in config.FLAGS_UTILES:
                continue
            v = (r.get("SUHI_A_expansion_C") or "").strip()
            if not v:
                continue
            try:
                vals.append(float(v))
            except ValueError:
                pass
    if not vals:
        return None, 0, ""
    vals.sort()
    n = len(vals)
    med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2.0
    return round(med, 2), n, "mapbiomas_flags_utiles"


def _expfija(city, tags_prefijo=None, tag=None):
    """SUHI con el numerador FIJO `impermeable_max` desde suhi_utfvi_fino.json.

    Es la unica metrica comparable entre fases: el dia usa impermeable_t del ano
    y la noche es climatologica, asi que sin numerador comun parte de la
    diferencia dia/noche seria de mascara y no fisica (metodologia §5.2).
    Con `tags_prefijo` devuelve la mediana de los anos; con `tag`, ese producto.
    """
    recs = _read_json(os.path.join(ROOT, city, "lst_fina", "suhi_utfvi_fino.json"))
    if not isinstance(recs, list):
        return None
    vals = []
    for r in recs:
        if not isinstance(r, dict) or r.get("SUHI_expfija_C") is None:
            continue
        t = r.get("tag", "")
        if (tag and t == tag) or (tags_prefijo and t.startswith(tags_prefijo)):
            vals.append(float(r["SUHI_expfija_C"]))
    if not vals:
        return None
    v = sorted(vals); n = len(v)
    return round(v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2, 2)


def main():
    filas = []
    for city in TODAS:
        d = os.path.join(ROOT, city, "lst_fina")
        row = {"ciudad": city}
        row["elev_m"] = round(config.city_elev_m(city) or 0)

        # --- DÍA -----------------------------------------------------------
        (row["dia_landsat30m"], row["n_landsat"],
         row["calidad_dia"]) = _landsat_day(city)
        # Cada serie de 1 km solo se lee si SU PROPIO JSON no la declara no
        # resoluble. Sin esta comprobacion se publicaban valores de un CSV de una
        # corrida anterior -con la referencia de Dynamic World- para ciudades cuya
        # referencia a 1 km hoy esta vacia: La Merced y Satipo aparecian con
        # -1,79 y -2,62 C de SUHI nocturna de VIIRS, que eran los dos extremos del
        # rango reportado. Detectado el 2026-12-02.
        def _mean_si_resoluble(base, campo):
            fj = os.path.join(d, base + ".json")
            j = _read_json(fj) or {}
            if j.get("estado") == "no_resoluble_1km":
                return None
            return _serie_mean(os.path.join(d, base + ".csv"), campo)[0]

        row["dia_modis1km"] = _mean_si_resoluble(
            "modis_suhi_utfvi_series", "suhi_day")
        row["dia_viirs1km"] = _mean_si_resoluble(
            "viirs_suhi_series", "suhi_day")

        # --- NOCHE ---------------------------------------------------------
        row["noche_modis1km"] = _mean_si_resoluble(
            "modis_suhi_utfvi_series", "suhi_night")
        row["noche_viirs1km"] = _mean_si_resoluble(
            "viirs_suhi_series", "suhi_night")
        eco = _read_json(os.path.join(d, "ECOSTRESS_night_product.json")) or {}
        ast = _read_json(os.path.join(d, "ASTER_night_product.json")) or {}
        row["noche_ecostress70m"] = eco.get("suhi_night_C")
        row["n_noches_eco"] = eco.get("scenes_used")
        row["noche_aster90m"] = ast.get("suhi_night_median_C")
        row["n_noches_aster"] = ast.get("n_full_coverage")

        # --- SENTINEL-3 SLSTR (serie PARALELA, 1 km, V1 ~09-10 h / V3 ~21-22 h)
        # No se fusiona con ninguna otra: sensor distinto, resolucion distinta
        # (8.2 regla 4). Se reporta junto a las demas para poder contrastarlas.
        s3 = _read_json(os.path.join(config.city_output_dir(city), "sentinel3",
                                     "S3_SLSTR_product.json")) or {}
        for fase, pref in (("noche", "noche_s3_1km"), ("dia", "dia_s3_1km")):
            b = s3.get(fase) or {}
            row[pref] = b.get("suhi_C")
            row[f"{pref}_n"] = b.get("n_usables")
            row[f"{pref}_se"] = b.get("error_tipico_C")
            row[f"{pref}_hora"] = b.get("hora_local_mediana")

        # --- PAR HOMOGÉNEO día/noche (mismo numerador `impermeable_max`) -----
        row["dia_fino_expfija"] = _expfija(city, tags_prefijo="dia_E7_")
        row["noche_eco_expfija"] = _expfija(city, tag="noche_ECOSTRESS")
        row["noche_aster_expfija"] = _expfija(city, tag="noche_ASTER_climat")
        _dn = [v for v in (row["noche_eco_expfija"], row["noche_aster_expfija"])
               if v is not None]
        # El cociente solo tiene sentido con señal diurna clara (>0.5 °C) y sensores
        # nocturnos que coincidan en signo; si no, dividir amplifica ruido y produce
        # cifras absurdas (p. ej. -48 al dividir entre un denominador ~0).
        _dia = row["dia_fino_expfija"]
        _coherente = bool(_dn) and (all(v > 0 for v in _dn) or all(v < 0 for v in _dn))
        row["noche_expfija_mediana"] = (
            round(sorted(_dn)[len(_dn) // 2] if len(_dn) % 2
                  else sum(sorted(_dn)) / 2, 2) if _dn else None)
        row["ratio_noche_dia_expfija"] = (
            round(row["noche_expfija_mediana"] / _dia, 2)
            if (_coherente and _dia is not None and _dia > 0.5) else None)

        # --- BANDERAS ------------------------------------------------------
        banderas = []
        mj = _read_json(os.path.join(d, "modis_suhi_utfvi_series.json")) or {}
        if mj.get("estado") == "no_resoluble_1km":
            banderas.append("no_resoluble_1km")
        for k in mj.get("soporte_debil_1km") or []:
            banderas.append(f"soporte_debil_1km:{k}")
        npx = mj.get("n_px_1km") or {}
        row["px1km_urb"] = npx.get("urbano")
        row["px1km_bos"] = npx.get("bosque_ref")
        if eco.get("forest_px") is not None and eco["forest_px"] < 500:
            banderas.append("ref_bosque_debil_eco")

        # --- COHERENCIA FISICA ENTRE SENSORES (§10.6) ----------------------
        # (a) De dia, el sensor de 1 km DEBE dar menos que el de 30 m: el pixel
        #     grueso promedia el nucleo urbano con la vegetacion vecina. Si da MAS,
        #     la referencia de 1 km es sospechosa (terreno no comparable), no un
        #     hallazgo.
        #     SOLO se compara MODIS Terra (~10:30), que comparte hora de paso con
        #     Landsat. VIIRS (~13:30) observa cerca del pico termico y puede superar
        #     legitimamente a Landsat pese a ser mas grueso: ahi el efecto de HORA
        #     compite con el de resolucion y la comparacion no diagnostica nada.
        fino = row["dia_landsat30m"]
        if fino is not None and row["dia_modis1km"] is not None:
            if row["dia_modis1km"] > fino + 0.5:
                banderas.append("incoherente:dia_modis1km>landsat30m")
        # (b) De noche, los sensores deben coincidir al menos en SIGNO. Si unos dan
        #     isla y otros isla fria (con magnitud no trivial), no se reporta como
        #     resultado: se marca para revision de la referencia.
        noches = [row[k] for k in ("noche_modis1km", "noche_viirs1km",
                                   "noche_ecostress70m", "noche_aster90m")
                  if row[k] is not None and abs(row[k]) > 0.2]
        if noches and not (all(v > 0 for v in noches) or all(v < 0 for v in noches)):
            banderas.append("noche:signo_discrepante")
        row["banderas"] = ";".join(banderas)
        filas.append(row)

    cols = ["ciudad", "elev_m",
            "dia_landsat30m", "n_landsat", "calidad_dia", "dia_modis1km", "dia_viirs1km",
            "noche_modis1km", "noche_viirs1km", "noche_ecostress70m", "noche_aster90m",
            "dia_fino_expfija", "noche_eco_expfija", "noche_aster_expfija",
            "noche_expfija_mediana", "ratio_noche_dia_expfija",
            "n_noches_eco", "n_noches_aster", "px1km_urb", "px1km_bos",
            "dia_s3_1km", "dia_s3_1km_n", "dia_s3_1km_se", "dia_s3_1km_hora",
            "noche_s3_1km", "noche_s3_1km_n", "noche_s3_1km_se",
            "noche_s3_1km_hora", "banderas"]
    fp = os.path.join(ROOT, "resumen_daynight_multiciudad.csv")
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(filas)

    # versión legible
    def f(v):
        return "  -  " if v is None else f"{v:+5.2f}"

    lines = [f"# SUHI día y noche, todos los sensores ({len(filas)} ciudades)", "",
             "| Ciudad | elev (m) | DÍA L30m | DÍA MODIS | DÍA VIIRS | NOCHE MODIS | "
             "NOCHE VIIRS | NOCHE ECO 70m | NOCHE ASTER 90m | banderas |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in filas:
        lines.append(
            f"| {r['ciudad']} | {r['elev_m']} | {f(r['dia_landsat30m'])} | "
            f"{f(r['dia_modis1km'])} | {f(r['dia_viirs1km'])} | {f(r['noche_modis1km'])} | "
            f"{f(r['noche_viirs1km'])} | {f(r['noche_ecostress70m'])} | "
            f"{f(r['noche_aster90m'])} | {r['banderas'] or '-'} |")
    # --- AGREGADO AMAZONICO -------------------------------------------------
    # Se calcula SOLO sobre las ciudades homologables: excluir las de bosque seco
    # (§4.5) y la andina (§2) no es un descarte de datos, es la condicion para que
    # el promedio signifique algo — cada una mide el contraste frente a otro bioma.
    # Todas las filas pertenecen ya al universo amazonico (ver TODAS), de modo
    # que el agregado se calcula sobre el conjunto completo.
    homolog = list(filas)
    excl = []

    def _med(rs, k):
        v = sorted(r[k] for r in rs if r[k] is not None)
        if not v:
            return None
        n = len(v)
        return round((v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2), 2)

    lines += ["", f"## Agregado amazónico ({len(homolog)} ciudades homologables)", "",
              f"Excluidas por referencia no homologable: {', '.join(excl) or chr(45)}.", "",
              "| Fase | Sensor | Mediana |", "|---|---|---|"]
    for etq, k in [("Día", "dia_landsat30m"), ("Día", "dia_modis1km"),
                   ("Día", "dia_viirs1km"), ("Noche", "noche_modis1km"),
                   ("Noche", "noche_viirs1km"), ("Noche", "noche_ecostress70m"),
                   ("Noche", "noche_aster90m")]:
        v = _med(homolog, k)
        lines.append(f"| {etq} | {k.split('_', 1)[1]} | "
                     f"{'-' if v is None else f'{v:+.2f} °C'} |")

    # --- COMPARACIÓN DÍA/NOCHE CON NUMERADOR HOMOGÉNEO ----------------------
    # Las columnas de arriba mezclan numeradores (día fino sobre impermeable_t;
    # MODIS/VIIRS sobre urbano_max) y por eso NO sirven para cuantificar la
    # relación día/noche. Esta tabla usa `impermeable_max` en las tres columnas.
    lines += ["", "## Día vs noche con el MISMO numerador (`impermeable_max`, §5.2)", "",
              "Única comparación entre fases metodológicamente válida: el resto de "
              "columnas usan numeradores distintos.", "",
              "El numerador fijo incluye píxeles que aún no eran impermeables en el "
              "año de la imagen, así que de día da valores **sistemáticamente menores** "
              "que `SUHI_expansion`; ese es el precio de la comparabilidad y por eso "
              "las series y tendencias siguen usando `SUHI_expansion`. El cociente "
              "noche/día se deja vacío si la señal diurna es <0.5 °C o si los sensores "
              "nocturnos discrepan en signo.", "",
              "| Ciudad | DÍA fino 10 m | NOCHE ECO 70 m | NOCHE ASTER 90 m | noche/día |",
              "|---|---|---|---|---|"]
    for r in filas:
        rt = r.get("ratio_noche_dia_expfija")
        lines.append(
            f"| {r['ciudad']} | {f(r.get('dia_fino_expfija'))} | "
            f"{f(r.get('noche_eco_expfija'))} | {f(r.get('noche_aster_expfija'))} | "
            f"{'  -  ' if rt is None else f'{rt:.2f}'} |")

    md = os.path.join(ROOT, "resumen_daynight_multiciudad.md")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print("\n".join(lines))
    print(f"\n-> {fp}\n-> {md}")


if __name__ == "__main__":
    main()
