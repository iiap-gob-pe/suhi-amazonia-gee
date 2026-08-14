"""Post-procesamiento local de los productos descargados de GEE.

GEE realiza todo el computo pesado (composicion LST multiescena, Dynamic World,
indices, MODIS). Aqui se hacen dos operaciones ligeras y deterministas sobre los
GeoTIFF ya descargados, que GEE no resuelve bien en exportacion:

  1. Limpieza morfologica REAL de la mascara urbana (apertura + relleno de huecos
     interiores + descarte de componentes pequenos) con scipy.ndimage. El relleno
     de huecos (binary_fill_holes) rellena SOLO los huecos encerrados, sin dilatar
     el borde exterior -> poligonos binarios y sin huecos (lo que connectedComponents
     no permite exportar en GEE, secc. 1.4.4 Paso 3-4).
  2. Estadistica zonal de SUHI (Producto 6, metodos A/C/D) sobre la MISMA mascara
     limpia, para que el numero reportado y el poligono entregado sean coherentes.

Ninguna operacion es IA: son morfologia matematica y medianas/percentiles.
"""

from __future__ import annotations

from typing import Dict, Optional

import numpy as np
import rasterio
from rasterio.enums import Resampling
from scipy import ndimage

import config

DW_NAMES = {0: "water", 1: "trees", 2: "grass", 3: "flooded_vegetation",
            4: "crops", 5: "shrub_and_scrub", 6: "built", 7: "bare",
            8: "snow_and_ice"}


def clean_urban_file(path: str, open_iter: int = 1, close_iter: int = 2,
                     min_object_ha: float = 0.5, fill_holes: bool = True,
                     scale_m: float = config.SCALE_DW) -> Dict:
    """Limpia in situ una mascara urbana binaria (1=urbano) escrita como uint8.

    Devuelve conteos antes/despues para el reporte.
    """
    with rasterio.open(path) as ds:
        a = ds.read(1)
        prof = ds.profile
    m0 = (a == 1)
    px0 = int(m0.sum())
    holes0 = int((ndimage.binary_fill_holes(m0) & ~m0).sum()) if px0 else 0

    m = ndimage.binary_opening(m0, iterations=open_iter)   # quita speckle aislado
    if close_iter > 0:      # OJO: iterations=0 en scipy = iterar hasta converger
        m = ndimage.binary_closing(m, iterations=close_iter)   # suaviza borde/gaps
    if fill_holes:
        m = ndimage.binary_fill_holes(m)                   # rellena huecos interiores

    # descartar componentes menores al area minima
    min_px = int(min_object_ha * 1e4 / (scale_m ** 2))
    lbl, n = ndimage.label(m)
    if n > 0 and min_px > 1:
        sizes = ndimage.sum(np.ones_like(lbl, dtype=np.int64), lbl,
                            index=np.arange(1, n + 1))
        keep = np.where(sizes >= min_px)[0] + 1
        m = np.isin(lbl, keep)

    out = np.where(m, 1, 0).astype("uint8")
    prof.update(dtype="uint8", nodata=255, compress="deflate")
    with rasterio.open(path, "w", **prof) as dst:
        dst.write(out, 1)
        dst.set_band_description(1, "urbano")

    lbl2, n2 = ndimage.label(m)
    return {
        "px_antes": px0, "px_despues": int(m.sum()),
        "componentes_antes": int(ndimage.label(m0)[1]),
        "componentes_despues": int(n2),
        "huecos_px_antes": holes0,
        "huecos_px_despues": int((ndimage.binary_fill_holes(m) & ~m).sum()),
        "area_ha": round(float(m.sum()) * (scale_m ** 2) / 1e4, 1),
    }


def apply_edge_exclusion(forest_path: str, urbanmax_path: str,
                         buffer_m: float = config.URBAN_EDGE_BUFFER_M,
                         scale_m: float = config.SCALE_DW) -> Dict:
    """Excluye de bosque_ref el anillo de transicion de `buffer_m` alrededor de
    urbano_max (1.4.4 Paso 6 / 9.6), dilatando la mascara urbana localmente.

    Reemplaza a fastDistanceTransform (operacion global no exportable en GEE).
    Sobrescribe forest_path in situ.
    """
    with rasterio.open(forest_path) as ds:
        forest = ds.read(1)
        prof = ds.profile
        fshape = ds.shape
    urb = _read_aligned(urbanmax_path, fshape, None) == 1
    rad = int(round(buffer_m / scale_m))
    struct = ndimage.generate_binary_structure(2, 1)
    urb_buf = ndimage.binary_dilation(urb, structure=struct, iterations=rad)
    fmask = (forest == 1) & (~urb_buf)
    out = np.where(fmask, 1, 0).astype("uint8")
    prof.update(dtype="uint8", nodata=255, compress="deflate")
    with rasterio.open(forest_path, "w", **prof) as dst:
        dst.write(out, 1)
        dst.set_band_description(1, "bosque_ref")
    return {"px_bosque_ref": int(fmask.sum()),
            "area_ha": round(float(fmask.sum()) * (scale_m ** 2) / 1e4, 1)}


def _read_aligned(path: str, ref_shape, ref) -> np.ndarray:
    """Lee un raster remuestreado a la grilla de referencia (nearest)."""
    with rasterio.open(path) as ds:
        return ds.read(1, out_shape=ref_shape, resampling=Resampling.nearest)


def zonal_suhi(lst_path: str, urban_path: str, urbanmax_path: str,
               forest_path: str, dwlabel_path: str,
               label_names: Optional[Dict[int, str]] = None) -> Dict:
    """SUHI local (metodos A, C, D) desde los productos descargados.

    Todo contra bosque_ref_fijo. Devuelve valores cliente (float/None) y la
    mediana de LST de la referencia de bosque.

    label_names: leyenda {codigo: nombre} del raster de clases para el metodo D.
    Por defecto la de Dynamic World; para los anos historicos se pasa
    config.MB_NAMES (label MapBiomas).
    """
    if label_names is None:
        label_names = DW_NAMES
    with rasterio.open(lst_path) as ls:
        lst = ls.read(1).astype("float64")
        nod = ls.nodata
        shape = ls.shape
    lst[lst == nod] = np.nan
    lst[~np.isfinite(lst)] = np.nan

    urban = _read_aligned(urban_path, shape, lst) == 1
    urbanmax = _read_aligned(urbanmax_path, shape, lst) == 1
    forest = _read_aligned(forest_path, shape, lst) == 1
    dwlab = _read_aligned(dwlabel_path, shape, lst)

    def med(mask):
        v = lst[mask & np.isfinite(lst)]
        return float(np.median(v)) if v.size else None

    def p95(mask):
        v = lst[mask & np.isfinite(lst)]
        return float(np.percentile(v, 95)) if v.size else None

    ref = med(forest)

    def sub(x):
        return (x - ref) if (x is not None and ref is not None) else None

    d_by_class = {}
    for code, name in label_names.items():
        d_by_class[name] = sub(med(dwlab == code))

    return {
        "ref_forest_median_C": ref,
        "A_expansion": sub(med(urban)),
        "A_panel": sub(med(urbanmax)),
        "C_expansion": sub(p95(urban)),
        "C_panel": sub(p95(urbanmax)),
        "D_by_class": d_by_class,
        "B_gaussian": "no_implementado_variante_gee",
        "n_px_urbano": int(urban.sum()),
        "n_px_bosque": int(forest.sum()),
    }


def coverage_local(lst_path: str, mask_path: str) -> float:
    """Fraccion de pixeles con LST finita dentro de la mascara (criterio C5)."""
    with rasterio.open(lst_path) as ls:
        lst = ls.read(1).astype("float64")
        nod = ls.nodata
        shape = ls.shape
    valid = np.isfinite(lst) & (lst != nod)
    m = _read_aligned(mask_path, shape, None) == 1
    tot = int(m.sum())
    return float((valid & m).sum()) / tot if tot else 0.0


def write_anomaly(lst_path: str, ref_median_c: float, out_path: str) -> None:
    """Mapa de anomalia SUHI = LST - mediana(LST|bosque_ref) (11.2), local."""
    with rasterio.open(lst_path) as ls:
        lst = ls.read(1).astype("float32")
        prof = ls.profile
        nod = ls.nodata
    valid = np.isfinite(lst) & (lst != nod)
    anom = np.full(lst.shape, config.NODATA, dtype="float32")
    anom[valid] = lst[valid] - ref_median_c
    prof.update(dtype="float32", nodata=config.NODATA, compress="deflate", count=1)
    with rasterio.open(out_path, "w", **prof) as dst:
        dst.write(anom, 1)
        dst.set_band_description(1, "SUHI_anom")
