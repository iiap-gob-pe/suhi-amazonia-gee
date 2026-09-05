"""Benchmark de METODOS de downscaling de LST para el SUHI (dia y noche).

Compara cuanto SUHI urbano-bosque recupera cada metodo frente a la referencia
Landsat 30 m (dia). Metodos:

  - MODIS 1 km NATIVO           (linea base gruesa, sin downscaling)
  - E3  downscaling ML clasico  (suhi_gee/downscale.py: GradientTreeBoost sobre
                                 NDVI/NDBI/NDWI/BSI/Albedo/DEM -> 100 m)
  - E4  AlphaEarth -> LST       (suhi_gee/lst_fina.py: 64 embeddings -> 10 m)

Para cada metodo se calcula SUHI = mediana(LST|urbano_max) - mediana(LST|bosque_ref)
a la resolucion nativa del metodo, y se compara con el SUHI de Landsat (dia) y de
MODIS (noche, unica referencia gruesa nocturna). Salida: tabla CSV + consola.

Uso:
    python run_benchmark_metodos.py --city iquitos --year 2020
"""

from __future__ import annotations

import argparse
import csv
import functools
import os

import ee

import config
from suhi_gee import gee_common as G
from suhi_gee import dynamicworld as DW
from suhi_gee import modis as M
from suhi_gee import downscale as DS
from suhi_gee import lst_fina as E4

print = functools.partial(print, flush=True)


def _suhi(img, band, urbano_max, bosque_ref, aoi, scale):
    return E4.suhi_from_lst(img.select(band), urbano_max, bosque_ref,
                            aoi, scale).getInfo()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--year", type=int, default=2020)
    args = ap.parse_args()

    G.init_ee()
    aoi = G.load_aoi(args.city)
    dry = config.DRY_SEASON_MONTHS[config.CITY_SUBREGION.get(args.city,
                                                             config.DEFAULT_SUBREGION)]
    print(f"[{args.city} {args.year}] mascaras urbano/bosque...")
    urbano_max, bosque_ref = DW.build_fixed_masks(aoi, config.YEAR_START,
                                                  config.YEAR_END, dry)

    rows = []

    def add(metodo, fase, scale_m, suhi):
        rows.append({"metodo": metodo, "fase": fase, "scale_m": scale_m,
                     "urbano": suhi["urbano"], "bosque": suhi["bosque"],
                     "suhi": suhi["suhi"]})
        print(f"  {metodo:22s} {fase:5s} @{scale_m:>4}m  "
              f"urbano={suhi['urbano']:.2f} bosque={suhi['bosque']:.2f} "
              f"SUHI={suhi['suhi']:.2f}")

    # ---- Referencia y linea base gruesa: MODIS 1 km nativo dia/noche ----
    print("[MODIS 1 km nativo]")
    md = M.annual_daynight(aoi, args.year)
    add("MODIS_1km", "dia", config.SCALE_MODIS,
        _suhi(md, "LST_day", urbano_max, bosque_ref, aoi, config.SCALE_MODIS))
    suhi_modis_night = _suhi(md, "LST_night", urbano_max, bosque_ref, aoi,
                             config.SCALE_MODIS)
    add("MODIS_1km", "noche", config.SCALE_MODIS, suhi_modis_night)

    # ---- E3: downscaling ML clasico (100 m) dia/noche ----
    print("[E3 downscaling ML clasico -> 100 m]")
    try:
        ds = DS.downscale_daynight(aoi, args.year, scale_fine=100)
        add("E3_downscale_ML", "dia", 100,
            _suhi(ds, "LST_day_ds", urbano_max, bosque_ref, aoi, 100))
        add("E3_downscale_ML", "noche", 100,
            _suhi(ds, "LST_night_ds", urbano_max, bosque_ref, aoi, 100))
    except Exception as e:
        print(f"  E3 fallo: {e}")

    # ---- Referencia diurna fina: Landsat 30 m ----
    print("[Landsat 30 m (referencia dia)]")
    from suhi_gee import landsat as L
    comp = L.annual_composite(L.collection(aoi, args.year, E4._sensors(args.year)), aoi)
    add("Landsat_30m_REF", "dia", config.SCALE_LANDSAT,
        _suhi(comp, "LST_C", urbano_max, bosque_ref, aoi, config.SCALE_LANDSAT))

    # ---- E4: AlphaEarth -> LST (10 m) dia/noche ----
    print("[E4 AlphaEarth -> LST 10 m]")
    # SUHI de los metodos finos a 100 m (escala comun, comparacion justa; la mediana
    # urbano/bosque es estable a 100 m y evita "Computation timed out" a 10 m).
    rd = E4.e4_day(aoi, args.year)
    add("E4_alphaearth", "dia", 100,
        E4.suhi_from_lst(rd["lst10"], urbano_max, bosque_ref,
                         aoi, 100).getInfo())
    rn = E4.e4_night(aoi, args.year)
    add("E4_alphaearth", "noche", 100,
        E4.suhi_from_lst(rn["lst10"], urbano_max, bosque_ref, aoi, 100).getInfo())

    # ---- E7: Sentinel-2 + covariables ambientales (10 m) dia ----
    print("[E7 Sentinel-2 + ambientales -> LST 10 m]")
    try:
        r7 = E4.e7_s2_env(aoi, args.year)
        m7 = r7["metrics"].getInfo()
        print(f"  E7 hold-out: RMSE={m7['rmse']:.2f} R2={m7['r2']:.2f} "
              f"MBE={m7['mbe']:.2f} n={int(m7['n_test'])}")
        add("E7_s2_ambiental", "dia", 100,
            E4.suhi_from_lst(r7["lst10"], urbano_max, bosque_ref,
                             aoi, 100).getInfo())
        imp = ee.Dictionary(r7["importance"]).getInfo()
        top = sorted(imp.items(), key=lambda kv: kv[1], reverse=True)[:8]
        tot = sum(imp.values()) or 1.0
        print("  E7 importancia (top-8): " +
              ", ".join(f"{k}={100*v/tot:.0f}%" for k, v in top))
    except Exception as e:
        print(f"  E7 fallo: {e}")

    # ---- Resumen: fraccion del SUHI de referencia recuperada ----
    ref_day = next((r["suhi"] for r in rows if r["metodo"] == "Landsat_30m_REF"), None)
    ref_night = suhi_modis_night["suhi"]
    print("\n=== Recuperacion del SUHI de referencia ===")
    print(f"  referencia DIA  (Landsat 30 m): {ref_day:.2f} C")
    print(f"  referencia NOCHE (MODIS 1 km) : {ref_night:.2f} C")
    for r in rows:
        ref = ref_day if r["fase"] == "dia" else ref_night
        if ref:
            r["recup_pct"] = 100 * r["suhi"] / ref
            print(f"  {r['metodo']:22s} {r['fase']:5s}: {r['recup_pct']:.0f}%")

    outdir = os.path.join(config.city_output_dir(args.city), "lst_fina")
    os.makedirs(outdir, exist_ok=True)
    fp = os.path.join(outdir, f"benchmark_metodos_{args.year}.csv")
    cols = ["metodo", "fase", "scale_m", "urbano", "bosque", "suhi", "recup_pct"]
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"\nTabla guardada en {fp}")


if __name__ == "__main__":
    main()
