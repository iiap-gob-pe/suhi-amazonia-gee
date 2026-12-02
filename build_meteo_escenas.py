# -*- coding: utf-8 -*-
"""Contexto meteorologico de cada escena Landsat usada en la serie SUHI.

Para cada escena de <ciudad>/inventario_escenas.csv extrae, en el instante del paso
del satelite y en las horas/dias previos, las variables que pueden explicar por que
la temperatura superficial (y por tanto la SUHI) baja en determinados anios:

  - estado instantaneo en la hora del paso (ERA5-Land horario)
  - lluvia en las 3 / 6 / 24 h previas (ERA5-Land horario)
  - lluvia del dia y acumulada 3 / 7 / 30 dias antes (CHIRPS diario)
  - nubosidad de la propia escena (metadato Landsat, ya en el inventario)

Salida (datos guardados para replicar):
  <ciudad>/meteo_escenas.csv                     una fila por escena
  meteo_escenas_multiciudad.csv                  las 15 ciudades juntas
  meteo_escenas_FUENTES.json                     datasets, bandas, version y fecha

Es REANUDABLE: si el CSV de la ciudad ya existe, solo pide las escenas que faltan.
Uso:  python build_meteo_escenas.py [--ciudad pucallpa] [--chunk 40]
Requiere el entorno del proyecto (earthengine-api + rasterio): .conda/envs/islas2026_gee
"""
from __future__ import annotations
import argparse, csv, json, os, sys, time, datetime as dt

import ee
import rasterio
from rasterio.warp import transform as warp_transform

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
TZ_PERU_H = -5                      # Peru = UTC-5 todo el ano (sin horario de verano)

import config
# Universo del estudio leido de disco (config.ciudades_estudio): antes era una
# lista de 15 copiada a mano que incluia a Jaen, Bagua Grande y Chachapoyas, las
# tres NO amazonicas, que desde el 2026-11-30 quedan fuera de todo analisis.
CIUDADES = config.ciudades_estudio()

ERA5H_ID = "ECMWF/ERA5_LAND/HOURLY"
ERA5SL_ID = "ECMWF/ERA5/HOURLY"      # ERA5 single levels (reanalisis atmosferico)
CHIRPS_ID = "UCSB-CHG/CHIRPS/DAILY"

# bandas instantaneas en la hora del paso
INST = ["temperature_2m", "dewpoint_temperature_2m", "skin_temperature",
        "volumetric_soil_water_layer_1", "volumetric_soil_water_layer_2",
        "u_component_of_wind_10m", "v_component_of_wind_10m",
        "surface_solar_radiation_downwards_hourly", "total_precipitation_hourly"]

# ERA5 single levels aporta lo que ERA5-Land NO tiene: la columna atmosferica.
# Es mas grueso (~28 km vs ~11 km) y por eso NO sustituye a ERA5-Land en las
# variables de superficie y suelo; se usa solo para lo que la otra no ofrece.
#   - nubosidad INDEPENDIENTE de la escena: la del metadato Landsat es circular,
#     porque la propia nube decide que pixeles sobreviven al enmascarado (§11.4).
#   - radiacion de cielo despejado: permite el factor de modificacion por nube
#     CMF = ssrd/ssrdc, que quita la geometria solar (estacion, hora, latitud)
#     y aisla la atenuacion por nube, comparable entre ciudades y meses.
#   - altura de capa limite: una capa somera concentra el calentamiento
#     superficial; una profunda lo diluye. Mecanismo ausente hasta ahora.
#   - agua precipitable: ademas de driver, gobierna el error de la correccion
#     atmosferica de la LST Landsat (variable de control de calidad, no solo
#     explicativa).
INST_SL = ["total_cloud_cover", "low_cloud_cover",
           "surface_solar_radiation_downwards",
           "surface_solar_radiation_downward_clear_sky",
           "boundary_layer_height", "total_column_water_vapour",
           "convective_available_potential_energy",
           "instantaneous_10m_wind_gust"]

CAMPOS = ["ciudad", "anio", "scene_id", "sensor", "date", "time_utc", "hora_local",
          "cloud_cover", "cloud_cover_land",
          "t2m_C", "d2m_C", "skin_C", "hr_pct", "vpd_kPa",
          "swvl1_m3m3", "swvl2_m3m3", "viento_ms",
          "rad_solar_hora_MJm2", "pp_hora_mm",
          "pp_3h_mm", "pp_6h_mm", "pp_24h_mm",
          "chirps_dia_mm", "chirps_3d_mm", "chirps_7d_mm", "chirps_30d_mm",
          # --- ERA5 single levels (columna atmosferica) ---
          "nub_era5_pct", "nub_baja_era5_pct", "cmf",
          "blh_m", "tcwv_kgm2", "cape_Jkg", "racha_viento_ms"]


def centroide(ciudad):
    """Centro del AOI en lon/lat, tomado de los limites del raster LST mas reciente."""
    for anio in range(2025, 1984, -1):
        p = os.path.join(ROOT, ciudad, str(anio), f"LST_landsat_{anio}.tif")
        if os.path.exists(p):
            with rasterio.open(p) as s:
                x = (s.bounds.left + s.bounds.right) / 2
                y = (s.bounds.bottom + s.bounds.top) / 2
                lon, lat = warp_transform(s.crs, "EPSG:4326", [x], [y])
            return float(lon[0]), float(lat[0])
    raise FileNotFoundError(f"sin raster LST para {ciudad}")


def escenas(ciudad):
    fp = os.path.join(ROOT, ciudad, "inventario_escenas.csv")
    out = []
    for r in csv.DictReader(open(fp, encoding="utf-8")):
        hhmmss = (r["time_utc"] or "")[:8]
        if not r.get("date") or len(hhmmss) < 8:
            continue
        out.append(dict(anio=int(r["anio"]), scene_id=r["scene_id"], sensor=r["sensor"],
                        date=r["date"], time_utc=r["time_utc"],
                        iso=f'{r["date"]}T{hhmmss}',
                        cloud_cover=r.get("cloud_cover", ""),
                        cloud_cover_land=r.get("cloud_cover_land", "")))
    return out


def construir_fc(lote, pt):
    """Un Feature por escena con todas las variables resueltas server-side."""
    era = ee.ImageCollection(ERA5H_ID)
    era_sl = ee.ImageCollection(ERA5SL_ID)
    chirps = ee.ImageCollection(CHIRPS_ID)

    def una(d):
        t = ee.Date(d["iso"])
        th = ee.Date.fromYMD(t.get("year"), t.get("month"), t.get("day")).advance(t.get("hour"), "hour")
        inst = era.filterDate(th, th.advance(1, "hour")).select(INST).mean()
        inst_sl = era_sl.filterDate(th, th.advance(1, "hour")).select(INST_SL).mean()

        def pp(horas):
            return (era.filterDate(t.advance(-horas, "hour"), t)
                    .select("total_precipitation_hourly").sum()
                    .rename(f"pp_{horas}h"))

        def ch(dias, hasta_incl=True):
            fin = t.advance(1, "day") if hasta_incl else t
            return (chirps.filterDate(fin.advance(-dias, "day"), fin)
                    .sum().rename(f"chirps_{dias}d"))

        img = ee.Image.cat([inst, inst_sl, pp(3), pp(6), pp(24),
                            ch(1), ch(3), ch(7), ch(30)])
        v = img.reduceRegion(ee.Reducer.first(), pt, 1000, bestEffort=True)
        return ee.Feature(None, v).set("scene_id", d["scene_id"])

    return ee.FeatureCollection([una(d) for d in lote])


def convertir(d, v):
    """Pasa de unidades ERA5/CHIRPS a unidades fisicas legibles."""
    g = lambda k: v.get(k)
    K = lambda k: None if g(k) is None else round(g(k) - 273.15, 2)
    mm = lambda k: None if g(k) is None else round(g(k) * 1000.0, 2)   # m -> mm
    t2m, d2m = K("temperature_2m"), K("dewpoint_temperature_2m")

    hr = vpd = None
    if t2m is not None and d2m is not None:
        es = 0.6108 * pow(2.71828182846, 17.27 * t2m / (t2m + 237.3))    # kPa
        ea = 0.6108 * pow(2.71828182846, 17.27 * d2m / (d2m + 237.3))
        hr = round(100.0 * ea / es, 1)
        vpd = round(es - ea, 3)

    u, w = g("u_component_of_wind_10m"), g("v_component_of_wind_10m")
    viento = None if u is None or w is None else round((u * u + w * w) ** 0.5, 2)
    rad = g("surface_solar_radiation_downwards_hourly")

    # --- ERA5 single levels ---
    pct = lambda k: None if g(k) is None else round(100.0 * g(k), 1)
    r1 = lambda k, nd=1: None if g(k) is None else round(g(k), nd)
    # CMF = radiacion recibida / radiacion de cielo despejado. Adimensional y
    # robusto al convenio de acumulacion, porque numerador y denominador lo
    # comparten; 1 = despejado, valores bajos = nube atenuando.
    ssrd, ssrdc = g("surface_solar_radiation_downwards"), \
        g("surface_solar_radiation_downward_clear_sky")
    cmf = round(ssrd / ssrdc, 3) if (ssrd is not None and ssrdc) else None

    hora_local = ""
    try:
        h = dt.datetime.strptime(d["iso"], "%Y-%m-%dT%H:%M:%S") + dt.timedelta(hours=TZ_PERU_H)
        hora_local = h.strftime("%H:%M")
    except ValueError:
        pass

    return dict(ciudad=d["ciudad"], anio=d["anio"], scene_id=d["scene_id"], sensor=d["sensor"],
                date=d["date"], time_utc=d["time_utc"], hora_local=hora_local,
                cloud_cover=d["cloud_cover"], cloud_cover_land=d["cloud_cover_land"],
                t2m_C=t2m, d2m_C=d2m, skin_C=K("skin_temperature"), hr_pct=hr, vpd_kPa=vpd,
                swvl1_m3m3=None if g("volumetric_soil_water_layer_1") is None else round(g("volumetric_soil_water_layer_1"), 4),
                swvl2_m3m3=None if g("volumetric_soil_water_layer_2") is None else round(g("volumetric_soil_water_layer_2"), 4),
                viento_ms=viento,
                rad_solar_hora_MJm2=None if rad is None else round(rad / 1e6, 3),
                pp_hora_mm=mm("total_precipitation_hourly"),
                pp_3h_mm=mm("pp_3h"), pp_6h_mm=mm("pp_6h"), pp_24h_mm=mm("pp_24h"),
                chirps_dia_mm=None if g("chirps_1d") is None else round(g("chirps_1d"), 2),
                chirps_3d_mm=None if g("chirps_3d") is None else round(g("chirps_3d"), 2),
                chirps_7d_mm=None if g("chirps_7d") is None else round(g("chirps_7d"), 2),
                chirps_30d_mm=None if g("chirps_30d") is None else round(g("chirps_30d"), 2),
                nub_era5_pct=pct("total_cloud_cover"),
                nub_baja_era5_pct=pct("low_cloud_cover"),
                cmf=cmf,
                blh_m=r1("boundary_layer_height", 0),
                tcwv_kgm2=r1("total_column_water_vapour", 2),
                cape_Jkg=r1("convective_available_potential_energy", 1),
                racha_viento_ms=r1("instantaneous_10m_wind_gust", 2))


def procesar_ciudad(ciudad, chunk):
    salida = os.path.join(ROOT, ciudad, "meteo_escenas.csv")
    hechas = set()
    if os.path.exists(salida):
        with open(salida, encoding="utf-8") as f:
            r = csv.DictReader(f)
            cabecera = r.fieldnames or []
            hechas = {x["scene_id"] for x in r}
        # Si el esquema cambio (p.ej. al anadir las variables de ERA5 single
        # levels), reanudar por scene_id mezclaria filas viejas sin las columnas
        # nuevas con filas nuevas que si las traen, y el CSV combinado quedaria
        # medio vacio sin avisar. En ese caso se rehace la ciudad entera.
        if cabecera != CAMPOS:
            faltantes = [c for c in CAMPOS if c not in cabecera]
            print(f"{ciudad}: esquema distinto (faltan {faltantes[:4]}"
                  f"{'...' if len(faltantes) > 4 else ''}) -> se recalcula entero",
                  flush=True)
            os.replace(salida, salida + ".esquema_anterior")
            hechas = set()
    todas = escenas(ciudad)
    faltan = [d for d in todas if d["scene_id"] not in hechas]
    print(f"{ciudad}: {len(todas)} escenas, {len(hechas)} ya hechas, faltan {len(faltan)}", flush=True)
    if not faltan:
        return 0

    lon, lat = centroide(ciudad)
    pt = ee.Geometry.Point([lon, lat])
    for d in faltan:
        d["ciudad"] = ciudad

    nuevo = not os.path.exists(salida)
    f = open(salida, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(f, fieldnames=CAMPOS)
    if nuevo:
        w.writeheader()

    n = 0
    for i in range(0, len(faltan), chunk):
        lote = faltan[i:i + chunk]
        for intento in range(4):
            try:
                fc = construir_fc(lote, pt).getInfo()
                break
            except Exception as e:
                if intento == 3:
                    print(f"  !! lote {i}-{i+len(lote)} fallo: {str(e)[:160]}", flush=True)
                    fc = None
                    break
                time.sleep(4 * (intento + 1))
        if fc is None:
            continue
        por_id = {ft["properties"].get("scene_id"): ft["properties"] for ft in fc["features"]}
        for d in lote:
            w.writerow(convertir(d, por_id.get(d["scene_id"], {})))
            n += 1
        f.flush()
        print(f"  {ciudad}: {n}/{len(faltan)}", flush=True)
    f.close()
    return n


def combinar():
    filas = []
    for c in CIUDADES:
        p = os.path.join(ROOT, c, "meteo_escenas.csv")
        if os.path.exists(p):
            filas += list(csv.DictReader(open(p, encoding="utf-8")))
    out = os.path.join(ROOT, "meteo_escenas_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(filas)
    print(f"\ncombinado: {out}  ({len(filas)} escenas)")
    return len(filas)


def escribir_fuentes(n):
    doc = {
        "generado": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "script": "build_meteo_escenas.py",
        "n_escenas": n,
        "punto_de_muestreo": "centroide del AOI de cada ciudad (limites del raster LST anual)",
        "zona_horaria": "Peru = UTC-5 (sin horario de verano); hora_local = time_utc - 5 h",
        "fuentes": [
            {"variable": "estado atmosferico y del suelo en la hora del paso; lluvia 3/6/24 h previas",
             "dataset": ERA5H_ID,
             "nombre": "ERA5-Land Hourly, ECMWF / Copernicus Climate Change Service (C3S)",
             "resolucion": "~11 km (0.1 grados), horaria", "cobertura": "1950-01-01 en adelante",
             "bandas": INST + ["total_precipitation_hourly (sumada en ventanas previas)"],
             "cita": "Munoz-Sabater, J. et al. (2021). ERA5-Land: a state-of-the-art global reanalysis "
                     "dataset for land applications. Earth System Science Data, 13, 4349-4383."},
            {"variable": "columna atmosferica en la hora del paso: nubosidad "
                         "independiente de la escena, radiacion de cielo despejado "
                         "(factor CMF), altura de capa limite, agua precipitable, "
                         "CAPE y racha de viento",
             "dataset": ERA5SL_ID,
             "nombre": "ERA5 hourly on single levels, ECMWF / Copernicus C3S",
             "resolucion": "~28 km (0.25 grados), horaria",
             "cobertura": "1940 en adelante (en GEE, desde 1943-03)",
             "bandas": INST_SL,
             "por_que_ademas_de_era5_land": (
                 "ERA5-Land es mas fino (~11 km) y solo tierra, pero no incluye "
                 "variables de columna atmosferica: nubosidad, radiacion de cielo "
                 "despejado, capa limite ni agua precipitable. No sustituye a "
                 "ERA5-Land en superficie y suelo; la complementa."),
             "cita": "Hersbach, H. et al. (2020). The ERA5 global reanalysis. "
                     "Quarterly Journal of the Royal Meteorological Society, 146, "
                     "1999-2049. doi:10.1002/qj.3803"},
            {"variable": "lluvia del dia y acumulada 3 / 7 / 30 dias antes",
             "dataset": CHIRPS_ID,
             "nombre": "CHIRPS Daily v2.0, Climate Hazards Center, UC Santa Barbara",
             "resolucion": "~5.5 km (0.05 grados), diaria", "cobertura": "1981-01-01 en adelante",
             "bandas": ["precipitation"],
             "cita": "Funk, C. et al. (2015). The climate hazards infrared precipitation with stations. "
                     "Scientific Data, 2, 150066."},
            {"variable": "nubosidad de la escena y hora exacta del paso",
             "dataset": "LANDSAT/LT05|LE07|LC08|LC09 /C02/T1_L2 (metadatos)",
             "nombre": "Landsat Collection 2 Nivel 2, USGS",
             "campos": ["CLOUD_COVER", "CLOUD_COVER_LAND", "system:time_start"],
             "nota": "ya recogidos en <ciudad>/inventario_escenas.csv"},
        ],
        "derivadas": {
            "hr_pct": "humedad relativa a partir de T2m y Td con la formula de Tetens",
            "vpd_kPa": "deficit de presion de vapor = es(T2m) - es(Td), Tetens",
            "viento_ms": "modulo del viento a 10 m = sqrt(u^2 + v^2)",
            "rad_solar_hora_MJm2": "surface_solar_radiation_downwards_hourly / 1e6",
            "cmf": ("factor de modificacion por nube = surface_solar_radiation_"
                    "downwards / surface_solar_radiation_downward_clear_sky "
                    "(ERA5 single levels). Adimensional: 1 = cielo despejado, "
                    "valores bajos = nube atenuando. Al ser un cociente entre dos "
                    "bandas con el mismo convenio de acumulacion, no depende de "
                    "ese convenio, y al normalizar por el cielo despejado quita la "
                    "geometria solar (estacion, hora y latitud)."),
            "nub_era5_pct": "total_cloud_cover x 100 (fraccion 0-1 -> %)",
            "nub_baja_era5_pct": ("low_cloud_cover x 100; la nube baja es la que "
                                  "realmente bloquea al Landsat"),
        },
        "conversiones": {"temperaturas": "K -> C (restando 273.15)",
                         "precipitacion ERA5": "m -> mm (x1000)",
                         "CHIRPS": "ya viene en mm"},
    }
    p = os.path.join(ROOT, "meteo_escenas_FUENTES.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    print("fuentes:", p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", default=None)
    ap.add_argument("--chunk", type=int, default=40)
    o = ap.parse_args()
    ee.Initialize(project=os.environ.get("GEE_PROJECT", "islas-de-calor-484915"))
    objetivo = [o.ciudad] if o.ciudad else CIUDADES
    t0 = time.time()
    for c in objetivo:
        procesar_ciudad(c, o.chunk)
    n = combinar()
    escribir_fuentes(n)
    print(f"tiempo total: {(time.time()-t0)/60:.1f} min")


if __name__ == "__main__":
    main()
