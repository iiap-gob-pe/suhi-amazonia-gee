"""PRODUCTO NOCTURNO FINO HISTÓRICO desde ASTER AST_08 (90 m).

Compone las noches ASTER en una LST nocturna fina climatológica y mide el SUHI
nocturno histórico. Mismo esquema robusto que el producto ECOSTRESS (anomalía por
escena + cobertura urbana completa + filtro de mediana), adaptado al formato SKT
(DN×0.1 K). Es el único registro térmico fino nocturno anterior a 2018 (ECOSTRESS
solo 2018+).

VENTANA DE COMPOSICIÓN: solo los años de HORA DE PASO ESTABLE
(`config.TERRA_ANIOS_HORA_ESTABLE`, 2000–2021). Terra agotó su combustible y su
hora de paso deriva desde 2022: la noche ASTER pasa de las 22:38 a las 21:17 en
2025. Componer esos años junto a los anteriores mezcla dos fases distintas del
enfriamiento nocturno, que es lo que prohíbe la primera regla de §10.5. Las
adquisiciones derivadas SÍ se inventarían, con `motivo = deriva_horaria_terra`,
para que la exclusión sea auditable; con `--years` se abre la ventana a mano.

Genera en <ciudad>/lst_fina/:
  ASTER_night_product_90m.tif, ASTER_night_coverage.tif, ASTER_night_product.json

Uso:
    python run_aster_producto_noche.py --city iquitos
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

import config
from run_ecostress_validar import _target_grid
from run_ecostress_producto_noche import _mask_to_grid

UTC_OFFSET = -5


def _acq(fname):
    """(datetime_str, hora_local) del nombre AST_08_004MMDDYYYYHHMMSS_..._SKT.tif."""
    m = re.search(r"AST_08_\d{3}(\d{2})(\d{2})(\d{4})(\d{2})(\d{2})(\d{2})_", fname)
    mm, dd, yyyy, HH, MM, SS = m.groups()
    return f"{yyyy}{mm}{dd}T{HH}{MM}{SS}", (int(HH) + UTC_OFFSET) % 24


def _to_celsius(raw, nod, lo=5.0):
    """SKT DN×0.1 -> Kelvin -> Celsius. Filtro fisico AGRESIVO (lo..50 C): en la
    Amazonia nocturna la mayoria del pixel es NUBE (topes frios ~-40..-56 C que la
    escala 0.1 confirma); solo la tierra despejada cae en ~15-28 C de noche.

    `lo` se ABRE en ciudades de altura (ver main): con el piso fijo de 5 C se
    recortaria dato nocturno genuinamente frio de la sierra, que no es nube.
    """
    valid = np.isfinite(raw)
    if nod is not None:
        valid &= (raw != nod)
    med = np.nanmedian(raw[valid]) if valid.any() else 0
    k = raw * 0.1 if med > 1000 else raw          # SKT DN×0.1 K, o ya Kelvin
    c = k - 273.15
    return np.where(np.isfinite(c) & (c > lo) & (c < 50), c, np.nan)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="iquitos")
    ap.add_argument("--hour-window", type=int, nargs=2, default=[20, 4],
                    help="ventana hora local noche (ASTER pasa ~22:30)")
    ap.add_argument("--scene-med-range", type=float, nargs=2, default=None,
                    help="rango de mediana de escena (C). Por defecto se ajusta por "
                         "la altitud de la ciudad (tierra baja: 18-28)")
    ap.add_argument("--min-scenes", type=int, default=2)
    ap.add_argument("--min-noches", type=int, default=None,
                    help="noches usables minimas para publicar el compuesto "
                         "(defecto: config.MIN_NOCHES_CLIMATOLOGIA)")
    ap.add_argument("--min-urban-cov", type=float, default=0.60)
    ap.add_argument("--years", type=int, nargs=2, default=None,
                    help="ventana de años a componer (defecto: los de hora de "
                         "paso estable de Terra, config.TERRA_ANIOS_HORA_ESTABLE)")
    ap.add_argument("--year", type=int, default=None,
                    help="restringe a un año (p.ej. 2020) para comparar con los demás productos")
    ap.add_argument("--cloud-mode", choices=["fisico", "qa0"], default="fisico",
                    help="fisico=piso nocturno + descarte QA malo (publicable, ~53%% cobertura); "
                         "qa0=solo QA=0 (estricto, ~40%%)")
    ap.add_argument("--night-floor", type=float, default=None,
                    help="piso LST nocturno (C): bosque amazonico despejado >=~18C en "
                         "TIERRA BAJA; <piso=nube. Por defecto se ajusta por altitud")
    ap.add_argument("--drop-qa", type=int, nargs="+", default=[48, 192],
                    help="valores de QA a descartar (nube/mala calidad)")
    args = ap.parse_args()
    sfx = f"_{args.year}" if args.year else ""

    # Umbrales nocturnos AJUSTADOS POR ALTITUD. Un piso fijo de 18 C (calibrado en
    # tierra baja) enmascara como nube TODA la escena en ciudades de altura, donde
    # la LST nocturna es genuinamente mas fria por el gradiente ambiental.
    elev_m = config.elev_for_night_thresholds(args.city)
    if args.night_floor is None:
        args.night_floor = config.night_lst_floor(elev_m)
    if args.scene_med_range is None:
        args.scene_med_range = list(config.night_scene_med_range(elev_m))
    # el filtro fisico de lectura solo debe matar topes de nube (~-40 C), asi que se
    # abre 10 C por debajo del piso de nube efectivo (en tierra baja queda en 5 C).
    lo_fisico = min(5.0, args.night_floor - 10.0)
    print(f"[{args.city}] elevacion AOI ~{elev_m if elev_m is None else round(elev_m)} m "
          f"-> piso nocturno {args.night_floor:.1f} C, mediana escena "
          f"{args.scene_med_range[0]:.1f}-{args.scene_med_range[1]:.1f} C, "
          f"filtro lectura >{lo_fisico:.1f} C", flush=True)

    y0, y1 = args.years or config.TERRA_ANIOS_HORA_ESTABLE
    if args.year:      # un año concreto, pedido a proposito: manda el usuario
        y0 = y1 = args.year
    derivada = (y1 > config.TERRA_ANIOS_HORA_ESTABLE[1])
    print(f"[{args.city}] años compuestos {y0}-{y1}"
          + ("  OJO: incluye años de hora derivada de Terra" if derivada else
             "  (hora de paso estable; la deriva de Terra 2022+ queda fuera)"))

    cdir = config.city_output_dir(args.city)
    outdir = os.path.join(cdir, "lst_fina")
    asterdir = os.path.join(cdir, "aster")
    os.makedirs(outdir, exist_ok=True)   # la noche puede correr antes que el dia (E7)
    # grilla 90 m: solo bounds+CRS del AOI. Si no existe el producto fino E7-noche
    # (corrida dia-solo), usar mask_urbano_max (10 m, AOI completo, FASE 1).
    ref = os.path.join(outdir, "LST_night_10m_2020.tif")
    if not os.path.exists(ref):
        ref = os.path.join(cdir, config.MASK_URBANO_MAX)
    crs, tr, w, h = _target_grid(ref, 90.0)
    # Mascaras fijas MapBiomas (config, 2026-12-09), no las de Dynamic World.
    um = _mask_to_grid(os.path.join(cdir, config.MASK_URBANO_MAX), crs, tr, w, h)
    br = _mask_to_grid(os.path.join(cdir, config.MASK_BOSQUE_REF_FIJO),
                       crs, tr, w, h)

    def in_win(hh):
        a, b = args.hour_window
        return (hh >= a or hh < b) if a > b else (a <= hh < b)

    # agrupar por adquisicion, mosaicar tiles de esa noche
    by = {}
    fuera = {}      # adquisiciones descartadas por la deriva horaria de Terra
    for lf in glob.glob(os.path.join(asterdir, "*_SKT.tif")):
        acq, lh = _acq(os.path.basename(lf))
        if not in_win(lh):
            continue
        if not (y0 <= int(acq[:4]) <= y1):
            # se registra sin abrir el raster: la exclusion es por metadato
            fuera[acq] = {"fecha": f"{acq[0:4]}-{acq[4:6]}-{acq[6:8]}",
                          "hora_utc": f"{acq[9:11]}:{acq[11:13]}:{acq[13:15]}",
                          "hora_local": lh, "px_claros": 0, "frac_clara_aoi": 0.0,
                          "estado": "excluida", "motivo": "deriva_horaria_terra"}
            continue
        with rasterio.open(lf) as d:
            raw = d.read(1).astype("float64"); nod = d.nodata; sc, st = d.crs, d.transform
        c = _to_celsius(raw, nod, lo=lo_fisico).astype("float32")
        # ENMASCARADO DE NUBES. Sin esto, nubes finas frias (~11 C sobre bosque)
        # contaminan la referencia e INFLAN el SUHI (verificado: SUHI 1.79->~0.5).
        #  - 'qa0'   : solo QA==0 (mejor calidad; estricto, ~40% cobertura).
        #  - 'fisico': piso LST nocturno (bosque amazonico despejado >=~18 C por
        #              inercia termica del dosel + humedad; <18 C = nube) + descarte
        #              de QA claramente malo. Publicable, ~53% cobertura.
        qf = lf.replace("_SKT.tif", "_SKT_QA_DataPlane.tif")
        qa = None
        if os.path.exists(qf):
            with rasterio.open(qf) as d:
                qa = d.read(1)
        if args.cloud_mode == "qa0":
            if qa is not None:
                c = np.where(qa == 0, c, np.nan).astype("float32")
        else:  # fisico
            keep = np.isfinite(c) & (c > args.night_floor) & (c < 45)
            if qa is not None:
                keep &= ~np.isin(qa, args.drop_qa)
            c = np.where(keep, c, np.nan).astype("float32")
        dst = np.full((h, w), np.nan, "float32")
        reproject(c, dst, src_transform=st, src_crs=sc, dst_transform=tr, dst_crs=crs,
                  resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
        by.setdefault(acq, []).append(dst)

    # compuesto por ANOMALIA con cobertura urbana completa + filtro de mediana.
    # Se registra CADA escena (usada o excluida) en un inventario para trazabilidad.
    anoms, levels, inv = [], [], []
    npix_aoi = w * h
    for acq, gs in sorted(by.items()):
        g = np.nanmean(np.stack(gs), axis=0)
        clear = int(np.isfinite(g).sum())
        lh = (int(acq[9:11]) + UTC_OFFSET) % 24
        utc = f"{acq[9:11]}:{acq[11:13]}:{acq[13:15]}"
        rec = {"fecha": f"{acq[0:4]}-{acq[4:6]}-{acq[6:8]}", "hora_utc": utc,
               "hora_local": lh, "n_tiles": len(gs), "px_claros": clear,
               "frac_clara_aoi": round(clear / npix_aoi, 3)}
        if clear < 3000:
            rec.update(estado="excluida", motivo="cobertura_clara_baja")
            inv.append(rec); continue
        smed = float(np.nanmedian(g))
        rec["mediana_C"] = round(smed, 2)
        if not (args.scene_med_range[0] <= smed <= args.scene_med_range[1]):
            rec.update(estado="excluida", motivo="mediana_anomala_nube/haze")
            inv.append(rec); continue
        ucov = (um & np.isfinite(g)).sum() / max(um.sum(), 1)
        u = g[um & np.isfinite(g)]; b = g[br & np.isfinite(g)]
        suhi = float(np.median(u) - np.median(b)) if (u.size > 30 and b.size > 100) else None
        rec.update(cob_urbana=round(ucov, 2), urb_px=int(u.size), bos_px=int(b.size),
                   suhi_C=round(suhi, 2) if suhi is not None else None)
        if ucov >= args.min_urban_cov:
            rec.update(estado="usada", motivo="cobertura_urbana_completa")
            anoms.append(g - smed); levels.append(smed)
        else:
            rec.update(estado="parcial", motivo="cobertura_urbana_insuficiente")
        inv.append(rec)

    inv.extend(fuera.values())
    inv.sort(key=lambda r: r["fecha"])
    if fuera:
        print(f"fuera de la ventana de hora estable ({y1 + 1}+): "
              f"{len(fuera)} adquisiciones descartadas por deriva de Terra")

    per_scene = [(r["fecha"], r["hora_local"], r.get("mediana_C"), r.get("suhi_C"),
                  r.get("cob_urbana", 0), r.get("urb_px", 0)) for r in inv
                 if r["estado"] in ("usada", "parcial")]
    print(f"noches ASTER en ventana: {len(by)}  con SUHI calculable: {len(per_scene)}  "
          f"cobertura completa (usadas): {len(anoms)}")
    print("inventario por noche (usada* / parcial / excluida):")
    suhis_full = []
    for r in inv:
        star = {"usada": "*", "parcial": "~", "excluida": "x"}[r["estado"]]
        if r["estado"] == "usada" and r.get("suhi_C") is not None:
            suhis_full.append(r["suhi_C"])
        print(f" {star} {r['fecha']} {r['hora_local']:02d}h(UTC {r['hora_utc']}) "
              f"med={r.get('mediana_C','-')} SUHI={r.get('suhi_C','-')} "
              f"cob_urb={r.get('cob_urbana','-')} clara={r['frac_clara_aoi']} "
              f"[{r['estado']}:{r['motivo']}]")

    # inventario CSV (trazabilidad: de que dia/hora/calidad viene cada dato)
    import csv as _csv
    inv_fp = os.path.join(outdir, f"ASTER_night_inventory{sfx}.csv")
    cols = ["fecha", "hora_utc", "hora_local", "n_tiles", "px_claros", "frac_clara_aoi",
            "mediana_C", "cob_urbana", "urb_px", "bos_px", "suhi_C", "estado", "motivo"]
    with open(inv_fp, "w", newline="", encoding="utf-8") as fh:
        wr = _csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        wr.writeheader(); wr.writerows(inv)
    print(f"inventario -> {inv_fp}")

    min_noches = (args.min_noches if args.min_noches is not None
                  else config.MIN_NOCHES_CLIMATOLOGIA)
    if 0 < len(anoms) < min_noches:
        # una o dos noches no son una climatologia: 10.10 regla 2. Se declara
        # ausente con motivo, en vez de publicar una mediana que ningun raster
        # sostiene (el compuesto exige --min-scenes noches por pixel).
        print(f"solo {len(anoms)} noche(s) usable(s) < minimo {min_noches} "
              f"-> no se publica compuesto climatologico")
        anoms, suhis_full = [], []

    horas_usadas = [r["hora_local"] for r in inv if r["estado"] == "usada"]
    report = {"city": args.city, "n_scenes_window": len(by),
              "n_full_coverage": len(anoms),
              "anios_compuestos": [y0, y1],
              "hora_estable_terra": list(config.TERRA_ANIOS_HORA_ESTABLE),
              "n_excluidas_deriva_terra": len(fuera),
              "hora_local_mediana_usadas": (
                  float(np.median(horas_usadas)) if horas_usadas else None),
              "hora_derivada": bool(derivada)}
    if suhis_full:
        report["suhi_night_C"] = round(float(np.mean(suhis_full)), 2)
        report["suhi_night_median_C"] = round(float(np.median(suhis_full)), 2)
        report["suhi_night_pos_pct"] = round(100 * np.mean(np.array(suhis_full) > 0), 0)
        print(f"\n>>> SUHI NOCTURNO ASTER (cobertura completa, {len(suhis_full)} noches): "
              f"media {np.mean(suhis_full):+.2f} C  mediana {np.median(suhis_full):+.2f} C "
              f"({report['suhi_night_pos_pct']:.0f}% positivas)")
    report["min_noches"] = min_noches
    if not anoms:   # ciudad hipernubosa (p.ej. chachapoyas): 0 noches de cobertura completa
        n_us = len([r for r in inv if r["estado"] == "usada"])
        report["suhi_night_C"] = None
        report["motivo"] = (
            f"noches usables ({n_us}) por debajo del minimo ({min_noches})"
            if n_us else "sin noches de cobertura completa (nubosidad)")
        print(f"no hay producto ASTER publicable: {report['motivo']}")

    min_sc = 1 if args.year else args.min_scenes   # 1 solo año -> pocas noches
    if anoms:
        stack = np.stack(anoms)
        cnt = np.isfinite(stack).sum(axis=0)
        comp = np.where(cnt >= min_sc, np.nanmedian(stack, 0), np.nan) + np.median(levels)
        cov = np.isfinite(comp)
        prof = dict(driver="GTiff", height=h, width=w, count=1, crs=crs, transform=tr,
                    compress="deflate")

        def _wr(name, arr, dt, nd, desc):
            fp = os.path.join(outdir, name)
            try:
                with rasterio.open(fp, "w", dtype=dt, nodata=nd, **prof) as d:
                    d.write(arr.astype(dt), 1); d.set_band_description(1, desc)
            except Exception:  # bloqueado (QGIS) -> nombre alterno
                fp = fp.replace(".tif", "_v2.tif")
                with rasterio.open(fp, "w", dtype=dt, nodata=nd, **prof) as d:
                    d.write(arr.astype(dt), 1); d.set_band_description(1, desc)
                print(f"  (OJO destino bloqueado -> {os.path.basename(fp)})")

        _wr(f"ASTER_night_product_90m{sfx}.tif", np.where(cov, comp, -9999),
            "float32", -9999, "LST_night_C")
        _wr(f"ASTER_night_coverage{sfx}.tif", cnt, "int16", 0, "n_scenes")
        report["coverage_pct"] = round(100 * float(cov.mean()), 1)
        report["lst_median_C"] = round(float(np.median(comp[cov])), 2)
        print(f"producto: cobertura {report['coverage_pct']}%  LST med {report['lst_median_C']} C")

    with open(os.path.join(outdir, f"ASTER_night_product{sfx}.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
    print(f"reporte -> {os.path.join(outdir, f'ASTER_night_product{sfx}.json')}")


if __name__ == "__main__":
    main()
