"""EXPOSICION TERMICA DE SUPERFICIE + poblacion expuesta (metodologia 6.3).

Solo datos satelitales de SUPERFICIE: ninguna variable de aire. El indice de
calor y el WBGT exigen temperatura y humedad del aire y quedan fuera de alcance.

TODO CON MAPBIOMAS (2026-12-21). Hasta esta fecha las mascaras de ciudad y de
bosque salian de Dynamic World, cuando la serie principal ya era MapBiomas en
numerador y denominador. Ahora son las MISMAS que usa el resto del estudio, y se
leen de disco:
  A) a 1 km, rejilla.mascaras_1km: panel impermeable y bosque fijos MapBiomas,
     por fraccion de area >= 0,50 y con el minimo de MIN_PX_1KM celdas. Es la
     regla de la serie MODIS, asi que una ciudad que MODIS no resuelve alli
     tampoco se reporta aqui: queda vacia, con sus celdas contadas.
  B) a 30 m, mask_impermeable_mb_<ano> y mask_bosque_ref_anual_<ano>, con el
     LST_landsat_<ano> ya publicado. La anomalia es la de la serie principal.
Los productos anteriores se conservan al lado con el sufijo `.dw`.

A) EXPOSICION DE SUPERFICIE (MOD11A1 + MYD11A1 diario, 1 km, dia y noche)
   lst_dia_media / lst_noche_media, dias_lst_ge35, dias_lst_ge40,
   noches_lst_ge24 y frac_* = excedidos / observaciones validas. Se compara la
   FRACCION: el conteo depende de cuantos dias hubo cielo despejado.

B) POBLACION EXPUESTA (GHS-POP 100 m, WorldPop 3", GPW v4.11 30")
   Cada fuente se lee en su REJILLA NATIVA. Son conteos por celda: sumarlos a
   otra escala no conserva la poblacion, y la version anterior sumaba WorldPop
   (celda de 92,8 m) a 100 m. Las mascaras de 30 m se agregan a esa rejilla por
   fraccion de area. La anomalia ponderada y el % en estres se calculan sobre la
   poblacion de celdas CON LST valida, que se declara en pct_pob_con_lst.

Uso:
    python run_exposicion_calor.py --todas
    python run_exposicion_calor.py --ciudades iquitos lamas --force
"""
from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import shutil
import time
from concurrent.futures import ThreadPoolExecutor

import ee
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.transform import Affine
from rasterio.warp import (Resampling, reproject, transform_bounds,
                           transform_geom)

import config
from suhi_gee import gee_common as G
from suhi_gee import modis as M
from suhi_gee import rejilla as RJ

print = functools.partial(print, flush=True)

UMBRAL_LST_DIA = (35.0, 40.0)   # C, superficie diurna
UMBRAL_LST_NOCHE = 24.0         # C, superficie nocturna
MASCARAS = "mapbiomas_c4"
BANDAS = ["lst_dia_media", "lst_noche_media", "n_obs_dia", "n_obs_noche",
          "dias_lst_ge35", "dias_lst_ge40", "noches_lst_ge24"]
PAD = 50                        # px de 30 m; mas que una celda de GPW


def reintenta(fn, n=5):
    """La red y el recurso SMB se caen: reintentar antes de dar por perdido."""
    for i in range(n):
        try:
            return fn()
        except Exception:
            if i == n - 1:
                raise
            time.sleep(3 * 2 ** i)


def pixeles(img, tr, w, h, crs):
    """{banda: matriz} de la imagen EXACTAMENTE en la rejilla pedida."""
    rej = {"dimensions": {"width": w, "height": h},
           "affineTransform": {"scaleX": tr.a, "shearX": 0, "translateX": tr.c,
                               "shearY": 0, "scaleY": tr.e, "translateY": tr.f}}
    rej["crsWkt" if len(crs) > 30 else "crsCode"] = crs
    a = reintenta(lambda: ee.data.computePixels({
        "expression": img.unmask(config.NODATA).toFloat(),
        "fileFormat": "NUMPY_NDARRAY", "grid": rej}))
    out = {}
    for b in a.dtype.names:
        v = a[b].astype("float64")
        v[v == config.NODATA] = np.nan
        out[b] = v
    return out


# --- A) superficie, MODIS diario -------------------------------------------
def _imagen_modis(region, year):
    ini = ee.Date.fromYMD(year, 1, 1)

    def fase(banda, qc):
        cols = [ee.ImageCollection(c).filterBounds(region)
                .filterDate(ini, ini.advance(1, "year"))
                .map(lambda im: M._scale_phase(im, banda, qc, "v"))
                for c in (config.COL_MOD11, config.COL_MYD11)]
        return cols[0].merge(cols[1])

    d = fase("LST_Day_1km", "QC_Day")
    n = fase("LST_Night_1km", "QC_Night")

    def sobre(col, u):
        return col.map(lambda i: i.gte(u)).sum()

    return ee.Image.cat([
        d.mean(), n.mean(), d.count(), n.count(),
        sobre(d, UMBRAL_LST_DIA[0]), sobre(d, UMBRAL_LST_DIA[1]),
        sobre(n, UMBRAL_LST_NOCHE)]).rename(BANDAS)


def _media(a, m):
    v = a[m & np.isfinite(a)]
    return float(v.mean()) if v.size >= config.MIN_PX_1KM else None


def exposicion_superficie(region, year, rej, um, bm):
    tr, crs, w, h = rej
    px = pixeles(_imagen_modis(region, year), tr, w, h, crs)
    fila = {"year": year, "n_celdas_impermeable": int(um.sum()),
            "n_celdas_bosque_ref": int(bm.sum()), "mascaras": MASCARAS}
    for etq, m in (("impermeable", um), ("bosque_ref", bm)):
        st = {b: _media(px[b], m) for b in BANDAS}
        for b in BANDAS:
            fila[f"{etq}_{b}"] = None if st[b] is None else round(st[b], 2)
        for b, n, nom in (("dias_lst_ge35", "n_obs_dia", "frac_dia_ge35"),
                          ("dias_lst_ge40", "n_obs_dia", "frac_dia_ge40"),
                          ("noches_lst_ge24", "n_obs_noche", "frac_noche_ge24")):
            fila[f"{etq}_{nom}"] = (round(st[b] / st[n], 3)
                                    if st[b] is not None and st[n] else None)
    for b in ("lst_dia_media", "lst_noche_media"):
        u, r = fila[f"impermeable_{b}"], fila[f"bosque_ref_{b}"]
        fila[f"exceso_{b}"] = (round(u - r, 2)
                               if u is not None and r is not None else None)
    return fila


# --- B) poblacion ------------------------------------------------------------
def _pop(fuente, year):
    """(imagen con proyeccion nativa, epoca). Sin mosaic(), que la pierde."""
    if fuente == "ghs_pop":
        y = min(range(1975, 2031, 5), key=lambda e: abs(e - year))
        c = ee.ImageCollection("JRC/GHSL/P2023A/GHS_POP")
        banda = "population_count"
    elif fuente == "worldpop":
        y = min(max(year, 2000), 2020)
        c = (ee.ImageCollection("WorldPop/GP/100m/pop")
             .filter(ee.Filter.eq("country", "PER")))
        banda = "population"
    else:
        y = min((2000, 2005, 2010, 2015, 2020), key=lambda e: abs(e - year))
        c = ee.ImageCollection("CIESIN/GPWv411/GPW_Population_Count")
        banda = "population_count"
    c = c.filterDate(f"{y}-01-01", f"{y + 1}-01-01")
    return ee.Image(c.first()).select(banda).rename("pob"), y


def _lee(fp):
    with rasterio.open(fp) as d:
        a = d.read(1).astype("float64")
        if d.nodata is not None:
            a[a == d.nodata] = np.nan
        return a, d.transform, d.crs


def poblacion_expuesta(city, year, flag):
    cdir = config.city_output_dir(city)
    ydir = os.path.join(cdir, str(year))
    lst, tr, crs = reintenta(lambda: _lee(
        os.path.join(ydir, f"LST_landsat_{year}.tif")))
    imp = reintenta(lambda: _lee(
        os.path.join(ydir, f"mask_impermeable_mb_{year}.tif")))[0] == 1
    bos = reintenta(lambda: _lee(
        os.path.join(cdir, f"mask_bosque_ref_anual_{year}.tif")))[0] == 1
    if not (lst.shape == imp.shape == bos.shape):
        raise ValueError("LST y mascaras con distinta malla")
    val = np.isfinite(lst)
    ref = float(np.median(lst[bos & val]))
    anom = lst - ref
    k = lst + 273.15
    media_k = float(np.nanmean(k))
    estres = val & ((k - media_k) / media_k >= 0.010)     # clases 4 a 6

    rings = G.gpkg_polygons_wgs84(
        os.path.join(config.INTERIM_DIR, city, "aoi_fijo.gpkg"), "aoi_fijo")
    geoms = [transform_geom("EPSG:4326", crs, {
        "type": "Polygon", "coordinates": [r]}) for r in rings]
    aoi = rasterize(geoms, out_shape=lst.shape, transform=tr) == 1

    # Relleno de ceros alrededor: sin el, una celda de poblacion que asoma del
    # AOI contaria como si estuviera entera dentro.
    trp = tr * Affine.translation(-PAD, -PAD)

    def pad(a):
        return np.pad(np.where(a, 1.0, 0.0) if a.dtype == bool
                      else np.where(val, a, 0.0), PAD).astype("float32")

    alto, ancho = lst.shape
    caja = (tr.c, tr.f + tr.e * alto, tr.c + tr.a * ancho, tr.f)
    filas = []
    for fuente in ("ghs_pop", "worldpop", "gpw"):
        img, epoca = _pop(fuente, year)
        pr = reintenta(lambda: img.projection().getInfo())
        crs_p = pr.get("crs") or pr["wkt"]
        sx, _, x0, _, sy, y0 = pr["transform"]
        b = transform_bounds(crs, crs_p, *caja, densify_pts=21)
        c0, c1 = np.floor((b[0] - x0) / sx) - 1, np.ceil((b[2] - x0) / sx) + 1
        f0, f1 = np.floor((b[3] - y0) / sy) - 1, np.ceil((b[1] - y0) / sy) + 1
        trd = Affine(sx, 0, x0 + c0 * sx, 0, sy, y0 + f0 * sy)
        w, h = int(c1 - c0), int(f1 - f0)
        pob = np.nan_to_num(pixeles(img, trd, w, h, crs_p)["pob"])

        def frac(a):
            out = np.zeros((h, w), "float32")
            reproject(pad(a), out, src_transform=trp, src_crs=crs,
                      dst_transform=trd, dst_crs=crs_p,
                      resampling=Resampling.average)
            return out.astype("float64")

        f_aoi, f_val = frac(aoi), frac(val & aoi)
        f_imp = frac(imp & aoi)
        con = f_val > 0
        den = np.where(con, f_val, 1.0)
        a_cel = np.where(con, frac(np.where(aoi, anom, 0.0)) / den, 0.0)
        e_cel = np.where(con, frac(estres & aoi) / den, 0.0)
        p_aoi, p_imp = pob * f_aoi, pob * f_imp
        pt, pi = p_aoi.sum(), p_imp.sum()
        pv, piv = p_aoi[con].sum(), p_imp[con].sum()
        pg, pe = (p_imp * a_cel).sum(), (p_aoi * e_cel).sum()
        filas.append({
            "year": year, "fuente_poblacion": fuente, "epoca_poblacion": epoca,
            "pob_total_aoi": round(pt), "pob_impermeable": round(pi),
            "pct_pob_impermeable": round(100 * pi / pt, 1) if pt else None,
            "pob_estres_utfvi_4a6": round(pe),
            "pct_pob_estres": round(100 * pe / pv, 1) if pv else None,
            "persona_grados_C": round(pg),
            "anomalia_media_pond_C": round(pg / piv, 2) if piv else None,
            "ref_bosque_LST_C": round(ref, 2),
            "pct_pob_con_lst": round(100 * pv / pt, 1) if pt else None,
            "flag_calidad": flag, "mascaras": MASCARAS})
    return filas


# --- por ciudad --------------------------------------------------------------
def _flags(cdir):
    with open(os.path.join(cdir, config.SERIE_PRINCIPAL), encoding="utf-8") as fh:
        return {int(r["anio"]): r["flag_calidad"] for r in csv.DictReader(fh)}


def _escribe_csv(fp, filas):
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)


def una_ciudad(city, a):
    cdir = config.city_output_dir(city)
    out = os.path.join(cdir, "exposicion")
    fj = os.path.join(out, "exposicion_calor.json")
    if os.path.isfile(fj):
        with open(fj, encoding="utf-8") as fh:
            es_mb = json.load(fh).get("mascaras") == MASCARAS
        if es_mb and not a.force:
            print(f"[{city}] ya calculada con MapBiomas -> se omite")
            return
        if not es_mb:      # historico Dynamic World: se guarda una sola vez
            for f in os.listdir(out):
                fp = os.path.join(out, f)
                if f.endswith((".csv", ".json")) and not os.path.exists(fp + ".dw"):
                    shutil.copy2(fp, fp + ".dw")
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    region = G.load_aoi(city).buffer(config.MODIS_BUFFER_M)
    probe = os.path.join(cdir, "modis_1km", "annual_2020.tif")
    if not os.path.isfile(probe):
        os.makedirs(os.path.dirname(probe), exist_ok=True)
        G.download_image(M.annual_daynight(G.load_aoi(city), 2020)
                         .select(["LST_day", "LST_night", "count_day"]),
                         region, config.SCALE_MODIS, probe)
    tr, crs, w, h = RJ.grid_de_raster(probe)
    um, bm, nu, nb = RJ.mascaras_1km(cdir, tr, crs, w, h)
    rej = (tr, crs.to_string(), w, h)
    flags = _flags(cdir)
    with ThreadPoolExecutor(a.hilos) as ex:
        fs = [ex.submit(exposicion_superficie, region, y, rej, um, bm)
              for y in range(a.y0, a.y1 + 1)]
        fp = [ex.submit(poblacion_expuesta, city, y, flags.get(y, "sin_dato"))
              for y in a.pop_years]
        sup = [f.result() for f in fs]
        pob = [r for f in fp for r in f.result()]
    # Solo se escribe con la ciudad COMPLETA: un fallo no deja medio producto.
    _escribe_csv(os.path.join(out, "exposicion_superficie_modis.csv"), sup)
    _escribe_csv(os.path.join(out, "poblacion_expuesta.csv"), pob)
    estado = ("ok" if min(nu, nb) >= config.MIN_PX_1KM
              else "no_resoluble_1km")
    with open(fj, "w", encoding="utf-8") as fh:
        json.dump({"ciudad": city, "mascaras": MASCARAS, "estado_1km": estado,
                   "n_celdas_1km": {"impermeable": nu, "bosque_ref": nb},
                   "umbrales_C": {"lst_dia": UMBRAL_LST_DIA,
                                  "lst_noche": UMBRAL_LST_NOCHE},
                   "exposicion_superficie": sup, "poblacion_expuesta": pob},
                  fh, indent=2, ensure_ascii=False)
    g = [r for r in pob if r["fuente_poblacion"] == "ghs_pop"][-1]
    print(f"[{city}] 1 km: urb={nu} bos={nb} {estado} | exceso dia "
          f"{sup[-2]['year']}={sup[-2]['exceso_lst_dia_media']} | GHS "
          f"{g['year']}: {g['pob_total_aoi']} hab, {g['pct_pob_impermeable']}% "
          f"imp, anom {g['anomalia_media_pond_C']} C, lst {g['pct_pob_con_lst']}% "
          f"[{g['flag_calidad']}] | {time.time() - t0:.0f} s")


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--ciudades", nargs="+")
    g.add_argument("--todas", action="store_true")
    ap.add_argument("--y0", type=int, default=2000)
    ap.add_argument("--y1", type=int, default=2025)
    ap.add_argument("--pop-years", nargs="+", type=int, default=[2020, 2024])
    ap.add_argument("--hilos", type=int, default=8)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    G.init_ee()
    mal = []
    for c in (config.ciudades_analizadas() if a.todas else a.ciudades):
        try:
            una_ciudad(c, a)
        except Exception as e:
            print(f"[{c}] FALLO {type(e).__name__}: {str(e)[:200]}")
            mal.append(c)
    print("terminado" + (f"; fallaron: {', '.join(mal)}" if mal else " sin fallos"))
    raise SystemExit(1 if mal else 0)


if __name__ == "__main__":
    main()