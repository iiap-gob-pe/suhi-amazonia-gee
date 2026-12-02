# -*- coding: utf-8 -*-
"""Inventario unificado de escenas de TODOS los sensores, para las 15 ciudades.

Junta en un solo esquema los inventarios que cada sensor guarda por separado:

  Landsat    <ciudad>/inventario_escenas.csv                  (diurno, por escena)
  MODIS      <ciudad>/lst_fina/modis_scene_inventory.csv       (dia y noche, diario)
  VIIRS      <ciudad>/lst_fina/viirs_scene_inventory.csv       (dia y noche, diario)
  ASTER      <ciudad>/lst_fina/ASTER_{night,day}_inventory.csv      (por adquisicion)
  ECOSTRESS  <ciudad>/lst_fina/ECOSTRESS_{night,day}_inventory.csv  (por adquisicion)

Salida (datos guardados para replicar):
  inventario_multisensor_multiciudad.csv   una fila por observacion con dato
  inventario_multisensor_resumen.csv       ciudad x sensor x fase x anio
  inventario_multisensor_FUENTES.json      datasets, campos de origen y criterios
"""
from __future__ import annotations
import csv, json, os, datetime as dt

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
TZ = -5                                     # Peru = UTC-5

import config
# Universo del estudio leido de disco (config.ciudades_estudio): antes era una
# lista de 15 copiada a mano que incluia a Jaen, Bagua Grande y Chachapoyas, las
# tres NO amazonicas, que desde el 2026-11-30 quedan fuera de todo analisis.
CIUDADES = config.ciudades_estudio()

CAMPOS = ["ciudad", "sensor", "plataforma", "dataset", "fecha", "anio", "fase",
          "hora_local", "px_validos", "frac_aoi_valida", "nubosidad_pct",
          "estado", "id_escena"]

DATASET = {
    "Landsat": "LANDSAT/{L5:LT05,L7:LE07,L8:LC08,L9:LC09}/C02/T1_L2 (USGS)",
    "MODIS": "MODIS/061/MOD11A1 (Terra) y MYD11A1 (Aqua)",
    "VIIRS": "NASA/VIIRS/002/VNP21A1D (dia) y VNP21A1N (noche)",
    "ASTER": "AST_08 Surface Kinetic Temperature (LP DAAC)",
    "ECOSTRESS": "ECOv002_L2T_LSTE (LP DAAC)",
}


def num(x, ent=False):
    try:
        v = float(x)
        return int(v) if ent else v
    except (TypeError, ValueError):
        return None


def lee(fp):
    if not os.path.exists(fp):
        return []
    with open(fp, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def de_landsat(c):
    out = []
    for r in lee(os.path.join(ROOT, c, "inventario_escenas.csv")):
        hh = (r.get("time_utc") or "")[:2]
        hora = None
        if hh.isdigit():
            hora = (int(hh) + TZ) % 24
        out.append(dict(ciudad=c, sensor="Landsat", plataforma=r.get("sensor"),
                        dataset=DATASET["Landsat"], fecha=r.get("date"),
                        anio=num(r.get("anio"), True), fase="dia", hora_local=hora,
                        px_validos=None, frac_aoi_valida=None,
                        nubosidad_pct=num(r.get("cloud_cover")),
                        estado="", id_escena=r.get("scene_id")))
    return out


def de_diario(c, fichero, sensor, plataforma_col=None, plataforma=None):
    """MODIS y VIIRS comparten esquema: una fila por dia con columnas dia/noche."""
    out = []
    for r in lee(os.path.join(ROOT, c, "lst_fina", fichero)):
        for fase, cpx, cfr, chora in (("dia", "px_valid_dia", "frac_dia", "hora_dia"),
                                      ("noche", "px_valid_noche", "frac_noche", "hora_noche")):
            px = num(r.get(cpx), True)
            if not px:                       # sin observacion util: no entra
                continue
            out.append(dict(ciudad=c, sensor=sensor,
                            plataforma=(r.get(plataforma_col) if plataforma_col else plataforma),
                            dataset=DATASET[sensor], fecha=r.get("fecha"),
                            anio=int(str(r.get("fecha"))[:4]), fase=fase,
                            hora_local=num(r.get(chora)), px_validos=px,
                            frac_aoi_valida=num(r.get(cfr)), nubosidad_pct=None,
                            estado="", id_escena=""))
    return out


def de_lpdaac(c, fichero, sensor, plataforma, fase):
    """ASTER y ECOSTRESS (via LP DAAC): inventario por adquisicion, con estado.

    Dia y noche comparten esquema exacto -- los inventarios diurnos los genera
    build_inventario_diurno_lpdaac.py con las mismas columnas--, asi que la unica
    diferencia es el fichero de origen y la etiqueta de fase.
    """
    out = []
    for r in lee(os.path.join(ROOT, c, "lst_fina", fichero)):
        out.append(dict(ciudad=c, sensor=sensor, plataforma=plataforma,
                        dataset=DATASET[sensor], fecha=r.get("fecha"),
                        anio=int(str(r.get("fecha"))[:4]) if r.get("fecha") else None,
                        fase=fase, hora_local=num(r.get("hora_local")),
                        px_validos=num(r.get("px_claros"), True),
                        frac_aoi_valida=num(r.get("frac_clara_aoi")),
                        nubosidad_pct=None, estado=r.get("estado") or "",
                        id_escena=r.get("hora_utc") or ""))
    return out


def main():
    filas = []
    print(f"{'ciudad':18} {'Landsat':>8} {'MODIS':>8} {'VIIRS':>8} {'ASTER':>7} {'ECOSTR':>7}")
    for c in CIUDADES:
        l = de_landsat(c)
        m = de_diario(c, "modis_scene_inventory.csv", "MODIS", plataforma_col="satelite")
        v = de_diario(c, "viirs_scene_inventory.csv", "VIIRS", plataforma="Suomi-NPP")
        a = (de_lpdaac(c, "ASTER_night_inventory.csv", "ASTER", "Terra", "noche")
             + de_lpdaac(c, "ASTER_day_inventory.csv", "ASTER", "Terra", "dia"))
        e = (de_lpdaac(c, "ECOSTRESS_night_inventory.csv", "ECOSTRESS", "ISS", "noche")
             + de_lpdaac(c, "ECOSTRESS_day_inventory.csv", "ECOSTRESS", "ISS", "dia"))
        filas += l + m + v + a + e
        print(f"{c:18} {len(l):>8} {len(m):>8} {len(v):>8} {len(a):>7} {len(e):>7}")

    fp = os.path.join(ROOT, "inventario_multisensor_multiciudad.csv")
    with open(fp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(filas)
    print(f"\n-> {os.path.basename(fp)}  ({len(filas)} observaciones, "
          f"{os.path.getsize(fp)//1024//1024} MB)")

    # resumen ciudad x sensor x fase x anio
    agg = {}
    for r in filas:
        if r["anio"] is None:
            continue
        k = (r["ciudad"], r["sensor"], r["fase"], r["anio"])
        d = agg.setdefault(k, {"n": 0, "fr": [], "nub": []})
        d["n"] += 1
        if r["frac_aoi_valida"] is not None:
            d["fr"].append(r["frac_aoi_valida"])
        if r["nubosidad_pct"] is not None:
            d["nub"].append(r["nubosidad_pct"])
    res = []
    for (c, s, f_, y), d in sorted(agg.items()):
        res.append(dict(ciudad=c, sensor=s, fase=f_, anio=y, n_observaciones=d["n"],
                        frac_aoi_media=round(sum(d["fr"]) / len(d["fr"]), 3) if d["fr"] else None,
                        nubosidad_media_pct=round(sum(d["nub"]) / len(d["nub"]), 1) if d["nub"] else None))
    fr = os.path.join(ROOT, "inventario_multisensor_resumen.csv")
    with open(fr, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ciudad", "sensor", "fase", "anio",
                                          "n_observaciones", "frac_aoi_media",
                                          "nubosidad_media_pct"])
        w.writeheader()
        w.writerows(res)
    print(f"-> {os.path.basename(fr)}  ({len(res)} filas)")

    # cobertura temporal por sensor
    print(f"\n{'sensor':11} {'fases':14} {'periodo':14} {'observaciones':>14} {'ciudades':>9}")
    for s in ["Landsat", "MODIS", "VIIRS", "ASTER", "ECOSTRESS"]:
        sub = [r for r in filas if r["sensor"] == s and r["anio"]]
        if not sub:
            continue
        fases = sorted({r["fase"] for r in sub})
        print(f"{s:11} {'+'.join(fases):14} "
              f"{min(r['anio'] for r in sub)}-{max(r['anio'] for r in sub):<9} "
              f"{len(sub):>14} {len({r['ciudad'] for r in sub}):>9}")

    doc = {
        "generado": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "script": "build_inventario_multisensor.py",
        "n_observaciones": len(filas),
        "criterio": "solo entran observaciones con dato util: para MODIS y VIIRS, "
                    "px_validos > 0 tras el control de calidad; para ASTER y ECOSTRESS "
                    "entran todos los granulos inventariados, con su campo 'estado' "
                    "(incluidas las excluidas y su motivo); Landsat entra completo con "
                    "su nubosidad de metadato.",
        "esquema": {
            "fase": "dia / noche segun la hora de paso del sensor",
            "hora_local": "hora solar local (Peru UTC-5); MODIS y VIIRS la traen del "
                          "producto (Day/Night_view_time, View_Time)",
            "px_validos": "pixeles del AOI con LST valida tras el QC",
            "frac_aoi_valida": "px_validos / pixeles del AOI (proxy inverso de nubosidad)",
            "nubosidad_pct": "solo Landsat: CLOUD_COVER del metadato de la escena",
            "estado": "solo ASTER y ECOSTRESS: si el granulo entro al producto y por que no",
        },
        "fuentes_por_sensor": DATASET,
        "notas": [
            "ECOSTRESS y ASTER se descargan fuera de GEE (LP DAAC / earthaccess) y en "
            "carpetas separadas por fase: <ciudad>/ecostress y <ciudad>/aster para la "
            "noche (22h-04h local), <ciudad>/ecostress_dia y <ciudad>/aster_dia para el "
            "dia. El inventario nocturno lo produce el compuesto de noche "
            "(run_{ecostress,aster}_producto_noche.py) y el diurno "
            "build_inventario_diurno_lpdaac.py, con el mismo esquema; ver "
            "inventario_diurno_lpdaac_FUENTES.json.",
            "VIIRS VNP21A1 empieza el 2012-01-19; MODIS MOD11A1/MYD11A1 el 2000-02-24.",
            "La serie SUHI anual del reporte es exclusivamente Landsat; los demas "
            "sensores alimentan el producto dia/noche y la LST fina.",
        ],
    }
    fj = os.path.join(ROOT, "inventario_multisensor_FUENTES.json")
    with open(fj, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    print(f"-> {os.path.basename(fj)}")


if __name__ == "__main__":
    main()
