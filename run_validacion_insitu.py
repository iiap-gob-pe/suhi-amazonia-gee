"""VIA 3 — Validacion IN-SITU (estaciones de T aire) del producto LST fino.

Referencia independiente adicional: sensores ambientales locales (IIAP / prueba
SENAMHI-CIRNA) en `Data_sensores_ambientales`. CSV diarios con columnas
Fecha,Hora,CO2,Temp (C),Humedad,Presion,PM2.5,PM10,Ruido,Viento,Direccion.

CAVEATS (documentar en el reporte):
  - Es T_AIRE, no LST. LST != T_aire; DE NOCHE el acoplamiento es MEJOR que de dia
    (capa limite estable), por eso se usa para la referencia NOCTURNA con cautela
    (se reporta correlacion/sesgo, no como verdad-terreno exacta).
  - Los CSV disponibles son de AGO-SEP 2025 -> requiere productos LST del ANO 2025
    (E4/E7) para cotejar; los de 2020 no son contemporaneos.
  - El CSV NO trae coordenadas: hay que aportar lon/lat de la estacion (--lon --lat).

Uso:
    python run_validacion_insitu.py --lon -73.25 --lat -3.75 \
        --lst_tif <ruta E7_LST_night_10m_2025.tif> --night-hours 20 5
"""

from __future__ import annotations

import argparse
import csv
import glob
import os

import numpy as np
import rasterio
from rasterio.warp import transform as rio_transform

SENSOR_DIR = (r"X:\Islas_calor\Data\Data_sensores_ambientales"
              r"\Prueba_sensor_7_variables_datos_sensor_clima")


def _read_sensor_nights(sensor_dir: str, h0: int, h1: int):
    """Media de T aire por noche (hora local en [h0,h1) cruzando medianoche)."""
    per_night = {}
    for fp in sorted(glob.glob(os.path.join(sensor_dir, "*.csv"))):
        with open(fp, encoding="utf-8", errors="ignore") as fh:
            for row in csv.DictReader(fh):
                try:
                    hh = int(row["Hora"].split(":")[0])
                    t = float(row["Temp (°C)"])
                except (ValueError, KeyError):
                    continue
                if t <= 0:      # 0.0 = lectura invalida del sensor
                    continue
                night = (hh >= h0) or (hh < h1) if h0 > h1 else (h0 <= hh < h1)
                if not night:
                    continue
                per_night.setdefault(row["Fecha"], []).append(t)
    return {d: float(np.mean(v)) for d, v in per_night.items() if v}


def _lst_at(lst_tif: str, lon: float, lat: float) -> float:
    with rasterio.open(lst_tif) as ds:
        xs, ys = rio_transform("EPSG:4326", ds.crs, [lon], [lat])
        val = list(ds.sample([(xs[0], ys[0])]))[0][0]
        if ds.nodata is not None and val == ds.nodata:
            return float("nan")
        return float(val)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sensor-dir", default=SENSOR_DIR)
    ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--lat", type=float, required=True)
    ap.add_argument("--lst_tif", required=True, help="GeoTIFF LST fino del ANO del sensor")
    ap.add_argument("--night-hours", type=int, nargs=2, default=[20, 5],
                    help="rango horario nocturno [inicio, fin) local")
    args = ap.parse_args()

    nights = _read_sensor_nights(args.sensor_dir, *args.night_hours)
    if not nights:
        raise SystemExit("no se leyeron noches del sensor (revisar carpeta/horas)")
    temps = np.array(list(nights.values()))
    print(f"noches con dato: {len(nights)}  "
          f"T_aire nocturna media={temps.mean():.2f} C  "
          f"[{temps.min():.1f}, {temps.max():.1f}]")

    lst = _lst_at(args.lst_tif, args.lon, args.lat)
    print(f"LST fina en la estacion ({args.lon},{args.lat}): {lst:.2f} C")
    print(f"sesgo LST - T_aire_nocturna = {lst - temps.mean():.2f} C")
    print("NOTA: LST != T_aire; interpretar como consistencia (mismo orden, "
          "sesgo esperable), no como error absoluto. Con serie de fechas del "
          "producto se puede correlacionar dia a dia.")


if __name__ == "__main__":
    main()
