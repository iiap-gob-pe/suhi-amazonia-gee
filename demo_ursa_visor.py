# -*- coding: utf-8 -*-
"""VISOR navegable de las categorias de isla de calor: URSA frente al nuestro.

Acompana a `demo_ursa_mapbiomas.py`, que mide los niveles por ciudad. Aqui se
exportan los mapas POR PIXEL de las siete categorias de URSA, con los tres
brazos del demo, y se arma un visor HTML con Leaflet para navegarlos y
compararlos sobre la misma ciudad.

Las siete categorias son las de `ursa/heat_islands.py`:

    1 muy frio   < -2,5 sigma          5 ligeramente calido
    2 frio                             6 caliente
    3 ligeramente frio                 7 muy caliente  >= +2,5 sigma
    4 templado   [-0,5, +0,5) sigma

con los cortes en +-0,5 / 1,5 / 2,5 sigma sobre el campo de SUHI, donde sigma es
la desviacion tipica de la LST en todo el bbox -no de la SUHI- y la media de
referencia es 0 porque la SUHI ya es una anomalia. sigma NO depende del brazo
(los tres comparten la imagen de LST), asi que entre brazos solo se desplaza el
campo: el mismo pixel cambia de clase segun donde se ponga la referencia. Eso es
precisamente lo que el visor deja ver.

Capas por ciudad:
    cat_A   URSA literal (WorldCover v200, clase 50; referencia mixta a 500 m)
    cat_B   geometria de URSA leyendo MapBiomas C4 del ano
    cat_C   nuestra definicion (impermeable_t frente a bosque 3/6 en banda
            altitudinal, mediana)
    dom_*   los dominios de cada brazo: urbano y referencia, para ver DONDE
            mide cada metodo
    lst     la LST absoluta, como control

Uso:
    python demo_ursa_visor.py --ciudades pucallpa tarapoto
    python demo_ursa_visor.py --ciudades pucallpa --anio 2022 --escala 30

Salida: <OUTPUT_DIR>/demo_ursa/visor/index.html y los PNG que lee.
"""

from __future__ import annotations

import argparse
import functools
import json
import os

import ee
import numpy as np
import rasterio

import config
import demo_ursa_mapbiomas as D
from suhi_gee import gee_common as G

print = functools.partial(print, flush=True)

CRS_VISOR = "EPSG:3857"   # Leaflet dibuja ImageOverlay en Web Mercator

# Paleta de las 7 categorias (frio -> calido), RGB.
PALETA = [
    (49, 54, 149),    # 1 muy frio
    (69, 117, 180),   # 2 frio
    (171, 217, 233),  # 3 ligeramente frio
    (255, 255, 191),  # 4 templado
    (253, 174, 97),   # 5 ligeramente calido
    (215, 48, 39),    # 6 caliente
    (120, 15, 15),    # 7 muy caliente
]
NOMBRES = ["muy frio", "frio", "ligeramente frio", "templado",
           "ligeramente calido", "caliente", "muy caliente"]
# Dominios: 1 = urbano, 2 = referencia.
PALETA_DOM = {1: (0, 0, 0), 2: (0, 160, 60)}


def categorias(suhi: ee.Image, sigma: ee.Number) -> ee.Image:
    """Las 7 clases de URSA sobre el campo de SUHI (`get_cat_suhi`)."""
    s = ee.Image.constant(sigma)
    cortes = [s.multiply(-2.5), s.multiply(-1.5), s.multiply(-0.5),
              s.multiply(0.5), s.multiply(1.5), s.multiply(2.5)]
    cat = ee.Image(1)
    for i, c in enumerate(cortes):
        cat = cat.where(suhi.gte(c), i + 2)
    return cat.updateMask(suhi.mask()).rename("cat").toByte()


def campo_suhi(lst: ee.Image, m: dict, region: ee.Geometry,
               estimador: str) -> tuple:
    """SUHI por pixel y el nivel de referencia que la define."""
    red = ee.Reducer.mean() if estimador == "media" else ee.Reducer.median()
    ref = ee.Number(lst.updateMask(m["rural"]).reduceRegion(
        red, region, config.SCALE_LANDSAT, maxPixels=D.MAX_PIXELS,
        bestEffort=True, tileScale=16).values().get(0))
    return lst.subtract(ref).rename("suhi"), ref


def dominios(m: dict) -> ee.Image:
    """1 = urbano, 2 = referencia; el resto sin dato."""
    d = ee.Image(0)
    d = d.where(m["rural"].unmask(0), 2)
    d = d.where(m["urbano"].unmask(0), 1)
    return d.selfMask().rename("dom").toByte()


def _png(tif: str, png: str, paleta, lut: bool = True) -> None:
    """GeoTIFF de clases -> PNG RGBA con transparencia en el nodata."""
    from PIL import Image
    with rasterio.open(tif) as d:
        a = d.read(1)
        nd = d.nodata
    h, w = a.shape
    out = np.zeros((h, w, 4), dtype=np.uint8)
    if lut:
        for i, rgb in enumerate(paleta, start=1):
            sel = a == i
            out[sel, 0], out[sel, 1], out[sel, 2] = rgb
            out[sel, 3] = 255
    else:
        for v, rgb in paleta.items():
            sel = a == v
            out[sel, 0], out[sel, 1], out[sel, 2] = rgb
            out[sel, 3] = 255
    if nd is not None:
        out[a == nd, 3] = 0
    Image.fromarray(out, "RGBA").save(png, optimize=True)


def _png_continuo(tif: str, png: str, lo: float, hi: float) -> None:
    """GeoTIFF continuo -> PNG RGBA con rampa magma entre lo y hi."""
    from matplotlib import cm
    from PIL import Image
    with rasterio.open(tif) as d:
        a = d.read(1).astype("float32")
        nd = d.nodata
    val = np.clip((a - lo) / max(hi - lo, 1e-6), 0, 1)
    rgba = (cm.magma(val) * 255).astype(np.uint8)
    if nd is not None:
        rgba[np.isclose(a, nd), 3] = 0
    rgba[~np.isfinite(a), 3] = 0
    Image.fromarray(rgba, "RGBA").save(png, optimize=True)


def rgb_compuesto(bbox: ee.Geometry, y0: int, y1: int,
                  meses: tuple = None) -> ee.Image:
    """Color verdadero de la MISMA ventana en que se compuso la LST.

    Landsat 8 y 9, bandas SR_B4/B3/B2, mediana, con la misma mascara de nubes.
    La reflectancia se estira de 0 a 0,30, que es el rango util sobre selva.
    """
    def _col(cid):
        c = (ee.ImageCollection(cid)
             .filterDate("%d-01-01" % y0, "%d-12-31" % y1)
             .filterBounds(bbox).map(D._fmask)
             .select(["SR_B4", "SR_B3", "SR_B2"], ["r", "g", "b"]))
        if meses:
            c = c.filter(ee.Filter.calendarRange(meses[0], meses[1], "month"))
        return c

    col = _col(config.COL_L8).merge(_col(config.COL_L9))
    sr = col.median().multiply(0.0000275).add(-0.2)
    return (sr.unitScale(0.0, 0.30).clamp(0, 1).multiply(255)
            .toByte().rename(["r", "g", "b"]))


def _png_rgb(tif: str, png: str) -> None:
    """GeoTIFF de 3 bandas uint8 -> PNG RGBA."""
    from PIL import Image
    with rasterio.open(tif) as d:
        a = d.read([1, 2, 3])
        nd = d.nodata
    a = np.transpose(a, (1, 2, 0))
    out = np.dstack([a, np.full(a.shape[:2], 255, dtype=np.uint8)])
    if nd is not None:
        out[np.all(a == nd, axis=2), 3] = 0
    Image.fromarray(out, "RGBA").save(png, optimize=True)


def _bounds_wgs84(tif: str) -> list:
    """Esquinas del raster en lat/lon, como las pide Leaflet."""
    from rasterio.warp import transform_bounds
    with rasterio.open(tif) as d:
        w, s, e, n = transform_bounds(d.crs, "EPSG:4326", *d.bounds,
                                      densify_pts=21)
    return [[s, w], [n, e]]


def corre_ciudad(ciudad: str, anio: int, escala: float, vdir: str,
                 ciudad_viva: bool = False) -> dict:
    aoi = G.load_aoi(ciudad)
    bbox = aoi.bounds()

    if ciudad_viva:
        # La ventana del informe de Jaen: agosto a octubre, 2020-2025.
        lst, n_esc = D.lst_ciudad_viva(bbox)
        vent_txt = "agosto-octubre de 2020 a 2025, L7/L8/L9, mediana"
        vent = (2020, 2025, (8, 10))
    else:
        lst, n_esc = D.lst_ursa(bbox, anio)
        vent_txt = "ano natural %d, solo Landsat 8, media" % anio
        vent = (anio, anio, None)

    tot = D.stats(lst, lst.mask(), bbox)
    sigma = float(tot["lst_stdDev"])

    brazos = [
        ("A", "URSA literal (WorldCover v200)", D.mascaras_worldcover(bbox),
         "media"),
        ("B", "geometria URSA sobre MapBiomas C4",
         D.mascaras_mapbiomas_geom_ursa(bbox, anio), "media"),
        # Paso intermedio: la banda altitudinal SIN exigir bosque. Deja ver que
        # dentro de la franja de la cota urbana lo que hay es cultivo, no dosel.
        ("B2", "URSA + banda altitudinal, sin exigir bosque",
         dict(D.escalera(aoi, anio))["B2_mas_banda_altitudinal"], "media"),
        ("C", "nuestra definicion (bosque 3/6 en banda)",
         D.mascaras_nuestras(aoi, anio), "mediana"),
    ]
    if ciudad_viva:
        brazos.insert(0, ("CV", "Ciudad Viva (DW acumulado, URSA adaptado)",
                          D.mascaras_ciudad_viva(bbox), "media"))

    meta = {"ciudad": ciudad, "anio": anio, "sigma_lst_C": sigma,
            "n_escenas_lc08": int(n_esc.getInfo()), "capas": [],
            "ventana": vent_txt,
            "cortes_C": [round(sigma * k, 2)
                         for k in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5)]}

    tdir = os.path.join(vdir, "_tif")
    for clave, etiq, m, est in brazos:
        suhi, ref = campo_suhi(lst, m, bbox, est)
        refv = float(ref.getInfo())
        cat = categorias(suhi, sigma)

        t = os.path.join(tdir, "%s_cat_%s.tif" % (ciudad, clave))
        G.download_image(cat, bbox, escala, t, crs=CRS_VISOR, as_byte=True)
        p = "%s_cat_%s.png" % (ciudad, clave)
        _png(t, os.path.join(vdir, p), PALETA)

        td = os.path.join(tdir, "%s_dom_%s.tif" % (ciudad, clave))
        G.download_image(dominios(m), bbox, escala, td, crs=CRS_VISOR,
                         as_byte=True)
        pd_ = "%s_dom_%s.png" % (ciudad, clave)
        _png(td, os.path.join(vdir, pd_), PALETA_DOM, lut=False)

        meta["capas"].append({
            "brazo": clave, "etiqueta": etiq, "estimador": est,
            "ref_C": round(refv, 2), "cat_png": p, "dom_png": pd_,
            "bounds": _bounds_wgs84(t)})
        print("   %s  referencia %6.2f C  ->  %s" % (clave, refv, p))

    tl = os.path.join(tdir, "%s_lst.tif" % ciudad)
    G.download_image(lst, bbox, escala, tl, crs=CRS_VISOR)
    lo = float(tot["lst_mean"]) - 3 * sigma
    hi = float(tot["lst_mean"]) + 3 * sigma
    _png_continuo(tl, os.path.join(vdir, "%s_lst.png" % ciudad), lo, hi)
    meta["lst"] = {"png": "%s_lst.png" % ciudad, "lo_C": round(lo, 2),
                   "hi_C": round(hi, 2), "bounds": _bounds_wgs84(tl)}

    # Color verdadero de la MISMA ventana, para ver sobre que superficie se
    # calculo cada clase y no solo el resultado.
    tr = os.path.join(tdir, "%s_rgb.tif" % ciudad)
    G.download_image(rgb_compuesto(bbox, vent[0], vent[1], vent[2]),
                     bbox, escala, tr, crs=CRS_VISOR, as_byte=True)
    _png_rgb(tr, os.path.join(vdir, "%s_rgb.png" % ciudad))
    meta["rgb"] = {"png": "%s_rgb.png" % ciudad, "bounds": _bounds_wgs84(tr),
                   "texto": vent_txt}

    meta["centro"] = [(meta["capas"][0]["bounds"][0][0]
                       + meta["capas"][0]["bounds"][1][0]) / 2,
                      (meta["capas"][0]["bounds"][0][1]
                       + meta["capas"][0]["bounds"][1][1]) / 2]
    return meta


HTML = u"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Islas de calor: URSA frente a la referencia forestal</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
 html,body{margin:0;height:100%;font:14px/1.45 system-ui,sans-serif;color:#1a1a1a}
 #app{display:flex;height:100%}
 #panel{width:330px;flex:0 0 330px;overflow:auto;padding:16px 18px;
        border-right:1px solid #d8d8d8;background:#fafafa}
 #mapa{flex:1}
 h1{font-size:17px;margin:0 0 4px}
 h2{font-size:13px;text-transform:uppercase;letter-spacing:.04em;
    color:#666;margin:18px 0 6px;font-weight:600}
 p{margin:6px 0;color:#333}
 label{display:block;margin:3px 0;cursor:pointer}
 .leyenda i{display:inline-block;width:16px;height:12px;margin-right:7px;
            vertical-align:-1px;border:1px solid rgba(0,0,0,.25)}
 .num{font-variant-numeric:tabular-nums}
 .nota{font-size:12px;color:#555}
 select,input[type=range]{width:100%}
 table{border-collapse:collapse;font-size:12.5px;width:100%}
 td,th{padding:2px 5px;text-align:right;border-bottom:1px solid #e6e6e6}
 th:first-child,td:first-child{text-align:left}
</style></head><body>
<div id="app"><div id="panel">
<h1>Islas de calor por categoria</h1>
<p class="nota">Las siete clases de URSA sobre el mismo LST (Landsat 8, media
del ano, banda ST_B10). Entre brazos solo cambia DONDE se pone la referencia,
asi que el mismo pixel cambia de clase. Sigma es la desviacion tipica de la LST
del encuadre y no depende del brazo.</p>

<h2>Ciudad</h2>
<select id="ciudad"></select>

<h2>Metodo</h2>
<div id="brazos"></div>

<h2>Dominios</h2>
<label><input type="checkbox" id="dom"> mostrar urbano y referencia</label>
<p class="nota"><span style="display:inline-block;width:14px;height:10px;
background:#000"></span> urbano &nbsp;
<span style="display:inline-block;width:14px;height:10px;
background:#00a03c"></span> referencia del metodo</p>

<h2>Control</h2>
<label><input type="checkbox" id="rgb"> color verdadero de la ventana, debajo</label>
<label><input type="checkbox" id="lst"> LST absoluta en vez de categorias</label>
<label>opacidad <input type="range" id="op" min="0" max="100" value="80"></label>
<p class="nota" id="ventana"></p>

<h2>Leyenda</h2>
<div class="leyenda" id="leyenda"></div>

<h2>Referencia por metodo</h2>
<table id="tabla"></table>
<p class="nota" id="pie"></p>
</div><div id="mapa"></div></div>
<script>
const DATOS = __DATOS__;
const PALETA = __PALETA__;
const NOMBRES = __NOMBRES__;

// Mapa base: NO se usa tile.openstreetmap.org, cuya politica de uso rechaza
// las peticiones desde file:// y devuelve 403 ("Access blocked").
const mapa = L.map('mapa');
const BASES = {
  "satelite (Esri)": L.tileLayer(
    'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    {maxZoom:19, attribution:'Esri, Maxar, Earthstar Geographics'}),
  "callejero claro (Carto)": L.tileLayer(
    'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',
    {maxZoom:19, subdomains:'abcd',
     attribution:'&copy; OpenStreetMap, &copy; CARTO'}),
  "relieve (Esri)": L.tileLayer(
    'https://server.arcgisonline.com/ArcGIS/rest/services/World_Shaded_Relief/MapServer/tile/{z}/{y}/{x}',
    {maxZoom:13, attribution:'Esri'}),
  "sin fondo": L.tileLayer('')
};
BASES["satelite (Esri)"].addTo(mapa);
L.control.layers(BASES, null, {collapsed:false}).addTo(mapa);

let capa = null, capaDom = null, capaRgb = null, actual = null, brazo = 'A';

function pinta(){
  const c = DATOS[document.getElementById('ciudad').value];
  actual = c;
  if (capa){ mapa.removeLayer(capa); capa = null; }
  if (capaDom){ mapa.removeLayer(capaDom); capaDom = null; }
  if (capaRgb){ mapa.removeLayer(capaRgb); capaRgb = null; }
  if (c.rgb && document.getElementById('rgb').checked){
    capaRgb = L.imageOverlay(c.rgb.png, c.rgb.bounds, {opacity:1}).addTo(mapa);
  }
  document.getElementById('ventana').textContent =
    'Ventana compuesta: ' + (c.ventana || '');
  const usaLst = document.getElementById('lst').checked;
  const op = document.getElementById('op').value / 100;
  const b = c.capas.find(x => x.brazo === brazo) || c.capas[0];
  const src = usaLst ? c.lst : b;
  const png = usaLst ? c.lst.png : b.cat_png;
  capa = L.imageOverlay(png, src.bounds, {opacity:op}).addTo(mapa);
  if (document.getElementById('dom').checked){
    capaDom = L.imageOverlay(b.dom_png, b.bounds, {opacity:0.95}).addTo(mapa);
  }
  leyenda(c, usaLst);
  tabla(c);
}

function leyenda(c, usaLst){
  const el = document.getElementById('leyenda');
  if (usaLst){
    el.innerHTML = '<p class="num">LST de ' + c.lst.lo_C + ' a ' + c.lst.hi_C
      + ' &deg;C, rampa magma (oscuro = frio).</p>';
    return;
  }
  const k = c.cortes_C;
  const rotulos = ['&lt; ' + k[0], k[0] + ' a ' + k[1], k[1] + ' a ' + k[2],
                   k[2] + ' a ' + k[3], k[3] + ' a ' + k[4],
                   k[4] + ' a ' + k[5], '&ge; ' + k[5]];
  el.innerHTML = PALETA.map((rgb,i) =>
    '<div><i style="background:rgb(' + rgb.join(',') + ')"></i>' + NOMBRES[i]
    + ' <span class="num nota">' + rotulos[i] + ' &deg;C</span></div>').join('')
    + '<p class="nota num">sigma = ' + c.sigma_lst_C.toFixed(2)
    + ' &deg;C, de ' + c.n_escenas_lc08 + ' escenas de ' + c.anio + '.</p>';
}

function tabla(c){
  const t = document.getElementById('tabla');
  t.innerHTML = '<tr><th>metodo</th><th>referencia</th><th>estimador</th></tr>'
    + c.capas.map(x => '<tr><td>' + x.brazo + '</td><td class="num">'
      + x.ref_C.toFixed(2) + ' &deg;C</td><td>' + x.estimador
      + '</td></tr>').join('');
  const a = c.capas.find(x=>x.brazo==='A').ref_C;
  const cc = c.capas.find(x=>x.brazo==='C').ref_C;
  document.getElementById('pie').innerHTML = 'Entre el primer metodo y el '
    + 'nuestro la referencia se desplaza ' + (cc-a).toFixed(2) + ' &deg;C, y '
    + 'con ella todo el campo: es el mismo mapa movido de sitio.';
}

const sel = document.getElementById('ciudad');
Object.keys(DATOS).forEach(k => {
  const o = document.createElement('option');
  o.value = k; o.textContent = k.replace(/_/g,' ');
  sel.appendChild(o);
});
const cont = document.getElementById('brazos');
function brazosDe(c){
  // Cada ciudad puede tener brazos distintos: Jaen anade el de Ciudad Viva.
  if (!c.capas.some(x => x.brazo === brazo)) brazo = c.capas[0].brazo;
  cont.innerHTML = c.capas.map(x =>
    '<label><input type="radio" name="brazo" value="' + x.brazo + '"'
    + (x.brazo === brazo ? ' checked' : '') + '> ' + x.brazo + '. '
    + x.etiqueta + '</label>').join('');
}
cont.addEventListener('change', e => { brazo = e.target.value; pinta(); });
sel.addEventListener('change', () => {
  brazosDe(DATOS[sel.value]);
  pinta();
  mapa.fitBounds(actual.capas[0].bounds);
});
['dom','lst','rgb'].forEach(id =>
  document.getElementById(id).addEventListener('change', pinta));
brazosDe(DATOS[sel.value]);
document.getElementById('op').addEventListener('input', () => {
  if (capa) capa.setOpacity(document.getElementById('op').value / 100);
});

pinta();
mapa.fitBounds(actual.capas[0].bounds);
</script></body></html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ciudades", nargs="+", default=[])
    ap.add_argument("--anio", type=int, default=D.URSA_ANIO)
    ap.add_argument("--escala", type=float, default=config.SCALE_LANDSAT)
    ap.add_argument("--ciudad-viva", nargs="+", default=[],
                    help="ciudades donde ademas se replica el metodo del "
                         "informe de Jaen (Ciudad Viva): L7/L8/L9 ago-oct "
                         "2020-2025 por mediana y Dynamic World acumulado")
    ap.add_argument("--solo-html", action="store_true",
                    help="rehace index.html desde visor.json, sin descargar "
                         "nada de GEE ni volver a pintar los PNG")
    a = ap.parse_args()

    vdir = os.path.join(config.OUTPUT_DIR, "demo_ursa", "visor")
    os.makedirs(vdir, exist_ok=True)

    if a.solo_html:
        with open(os.path.join(vdir, "visor.json"), encoding="utf8") as fh:
            datos = json.load(fh)
        print("rehaciendo el HTML con %s" % ", ".join(datos))
    else:
        if not a.ciudades:
            ap.error("indica --ciudades <...> o usa --solo-html")
        G.init_ee()
        datos = {}
        previo = os.path.join(vdir, "visor.json")
        if os.path.exists(previo):
            # Conserva las ciudades ya calculadas, para poder anadir una sola
            # sin repetir quince minutos de descarga.
            with open(previo, encoding="utf8") as fh:
                datos = json.load(fh)
        for c in a.ciudades:
            cv = c in a.ciudad_viva
            print("== %s (%d)%s" % (c, a.anio, "  [+ Ciudad Viva]" if cv else ""))
            datos[c] = corre_ciudad(c, a.anio, a.escala, vdir, ciudad_viva=cv)

    html = (HTML.replace("__DATOS__", json.dumps(datos, ensure_ascii=False))
            .replace("__PALETA__", json.dumps([list(p) for p in PALETA]))
            .replace("__NOMBRES__", json.dumps(NOMBRES, ensure_ascii=False)))
    fh_path = os.path.join(vdir, "index.html")
    with open(fh_path, "w", encoding="utf8") as fh:
        fh.write(html)
    with open(os.path.join(vdir, "visor.json"), "w", encoding="utf8") as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=2)
    print("\nvisor: %s" % fh_path)


if __name__ == "__main__":
    main()
