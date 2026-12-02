# -*- coding: utf-8 -*-
"""De donde sale cada umbral de los criterios C2, C3, C4 y C5.

El protocolo decia "criterios tecnicos explicitos, no discrecionales", pero
los valores (20 000 hab., ~1 km2, 5 escenas/ano) venian sin derivacion: eran
convenciones heredadas. Este script los deriva de cantidades medidas sobre los
propios datos del proyecto, para poder defender cada numero o cambiarlo.

QUE MIDE CADA BLOQUE
--------------------
C3  Cuantos pixeles impermeables hacen falta para que la MEDIANA de la LST
    urbana sea estable. No basta contar pixeles: la LST esta fuertemente
    autocorrelacionada en el espacio, asi que el tamano efectivo de muestra es
    mucho menor que el numero de pixeles. Se estima el alcance de
    decorrelacion con un semivariograma empirico, se convierte a numero
    efectivo de observaciones independientes y se despeja el area minima para
    que el error estandar de la mediana baje de una tolerancia.

C4  Cuanto sesga el SUHI anual tener pocas escenas en el ano. El proyecto ya
    calculo, para cada ciudad y ano, el sesgo de muestreo estacional
    (`sesgo_muestreo_multiciudad.csv`): cuanto se desvia el SUHI del ano por
    el reparto de las escenas entre meses. Cruzandolo con el numero de escenas
    de ese ano sale la curva sesgo-vs-n, y de ahi el n a partir del cual el
    sesgo cae por debajo de la tolerancia.

C5  Cuantos anos hacen falta para que una tendencia sea detectable. Sale de
    `ruido_landsat_modis.csv`, que ya trae el ruido interanual y los anos
    necesarios para detectar la pendiente de cada ciudad.

C2  Que poblacion hace falta para que haya SUHI que medir. Se ajusta el SUHI
    observado de las ciudades procesadas contra la poblacion censada de su
    aglomeracion y se busca el tamano al que la senal deja de distinguirse del
    ruido interanual de la propia serie.

LA TOLERANCIA, QUE ES LA UNICA ELECCION QUE QUEDA
-------------------------------------------------
Todo lo anterior necesita un listón. Se usa uno solo, declarado y medido: el
**ruido interanual del SUHI** de la propia serie Landsat, que es el error con
el que ya convivimos. Pedir a un criterio de seleccion que garantice un error
menor que ese ruido seria pedirle mas precision de la que el dato tiene.

Uso:
  python analisis_umbrales_criterios.py [--salida <dir>] [--anio 2020]
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")
PRODUCTOS = os.path.dirname(DATA.rstrip("\\/"))

import config
# Universo del estudio leido de disco: las tres no amazonicas (Jaen, Bagua
# Grande, Chachapoyas) quedan fuera de todo analisis desde el 2026-11-30.
CIUDADES = config.ciudades_estudio()


# --------------------------------------------------------------------- C3
def semivariograma(lst, mask, paso_px, n_lags=18, n_pares=60000, rng=None):
    """Semivariograma empirico de la LST dentro de la mascara.

    Devuelve (distancias_m, gamma). Se muestrean pares al azar en vez de
    recorrer toda la matriz: con decenas de miles de pares el variograma ya es
    estable y el coste no depende del tamano de la ciudad.
    """
    rng = rng or np.random.default_rng(42)
    fil, col = np.nonzero(mask)
    if len(fil) < 500:
        return None, None
    i = rng.integers(0, len(fil), n_pares)
    j = rng.integers(0, len(fil), n_pares)
    d = np.hypot(fil[i] - fil[j], col[i] - col[j]) * paso_px
    dv = (lst[fil[i], col[i]] - lst[fil[j], col[j]]) ** 2
    ok = np.isfinite(dv) & (d > 0)
    d, dv = d[ok], dv[ok]
    bordes = np.linspace(0, np.percentile(d, 60), n_lags + 1)
    idx = np.digitize(d, bordes) - 1
    xs, ys = [], []
    for k in range(n_lags):
        s = idx == k
        if s.sum() < 50:
            continue
        xs.append(float(d[s].mean()))
        ys.append(float(dv[s].mean() / 2.0))
    return np.array(xs), np.array(ys)


def alcance(xs, ys):
    """Alcance practico: distancia a la que gamma llega al 95 % de la meseta."""
    if xs is None or len(xs) < 5:
        return None
    meseta = float(np.median(ys[-max(3, len(ys) // 4):]))
    obj = 0.95 * meseta
    for x, y in zip(xs, ys):
        if y >= obj:
            return float(x)
    return float(xs[-1])


def lee_ciudad(ciudad, anio):
    """LST Landsat y mascara impermeable de una ciudad, en la misma malla."""
    base = os.path.join(PRODUCTOS, ciudad, str(anio))
    f_lst = os.path.join(base, f"LST_landsat_{anio}.tif")
    f_msk = os.path.join(base, f"mask_impermeable_{anio}.tif")
    if not (os.path.exists(f_lst) and os.path.exists(f_msk)):
        return None, None, None
    with rasterio.open(f_lst) as d:
        lst = d.read(1).astype("float32")
        lst[lst <= -9000] = np.nan
        perfil, res = d.profile, d.res[0]
        alto, ancho = d.height, d.width
    with rasterio.open(f_msk) as d:
        # La mascara va a 10 m y la LST a 30 m: se remuestrea la mascara a la
        # malla de la LST por vecino mas proximo (es categorica).
        m = d.read(1, out_shape=(alto, ancho),
                   resampling=Resampling.nearest).astype("float32")
    mask = (m == 1) & np.isfinite(lst)
    return lst, mask, res


def quita_tendencia(lst, mask):
    """Resta una superficie cuadratica ajustada a la LST de la mancha.

    Sin esto el variograma mide el gradiente termico de la ciudad entera
    (alcances de 6-11 km, que son el tamano de la propia ciudad) en vez de la
    textura local, y el area minima sale mayor que la ciudad. Lo que importa
    para la precision de la MEDIANA es la variabilidad local.
    """
    fil, col = np.nonzero(mask)
    z = lst[fil, col]
    x = (col - col.mean()) / max(col.std(), 1)
    y = (fil - fil.mean()) / max(fil.std(), 1)
    A = np.column_stack([np.ones_like(x), x, y, x * y, x ** 2, y ** 2])
    coef, *_ = np.linalg.lstsq(A, z, rcond=None)
    res = lst.copy()
    res[:] = np.nan
    res[fil, col] = z - A @ coef
    return res


def minimos_por_pixel_puro(res_m):
    """Area minima para que una mancha tenga interior, no solo borde.

    Una mancha cuadrada de lado L pixeles pierde el anillo exterior por mezcla
    espectral; quedan (L-2)^2 pixeles puros. Pedir que al menos la mitad del
    area sea pura exige L >= 7 ((5/7)^2 = 51 %). Es el argumento que de verdad
    gobierna C3, y depende solo de la resolucion del sensor termico.
    """
    L = 7
    return (L * res_m) ** 2 / 1e6


def bloque_c3(anio, tol_C):
    print("\n=== C3 — cuanta mancha hace falta para una mediana estable")
    print(f"    tolerancia: error estandar de la mediana urbana <= {tol_C} C")
    out = []
    for c in CIUDADES:
        lst, mask, res = lee_ciudad(c, anio)
        if lst is None or mask.sum() < 500:
            print(f"    {c:18} sin datos de {anio}")
            continue
        v = lst[mask]
        sd = float(np.nanstd(v))
        det = quita_tendencia(lst, mask)
        sd_loc = float(np.nanstd(det[mask]))
        xs, ys = semivariograma(det, mask, res)
        alc = alcance(xs, ys)
        if alc is None:
            continue
        sd = sd_loc            # lo que importa para la mediana es lo local
        # Area de una "observacion independiente": un circulo de radio igual a
        # la mitad del alcance. Es la convencion habitual al pasar de alcance a
        # tamano efectivo de muestra.
        area_ind = np.pi * (alc / 2.0) ** 2
        # EE de la mediana ~ 1.2533 * sd / sqrt(n_efectivo)
        n_nec = (1.2533 * sd / tol_C) ** 2
        area_min = n_nec * area_ind / 1e6          # km2
        out.append({"ciudad": c, "n_px": int(mask.sum()),
                    "area_mancha_km2": round(mask.sum() * res * res / 1e6, 2),
                    "sd_lst_urbana_C": round(float(np.nanstd(v)), 2),
                    "sd_local_sin_tendencia_C": round(sd, 2),
                    "alcance_m": round(alc),
                    "area_independiente_ha": round(area_ind / 1e4, 1),
                    "n_independientes_necesarias": round(n_nec, 1),
                    "area_minima_km2": round(area_min, 2)})
        print(f"    {c:18} sd local {sd:5.2f} C · alcance {alc:5.0f} m · "
              f"area minima {area_min:6.2f} km2  (mancha real "
              f"{mask.sum() * res * res / 1e6:7.2f} km2)")
    if out:
        am = sorted(r["area_minima_km2"] for r in out)
        p90 = am[int(.9 * (len(am) - 1))]
        print(f"    -> por precision de la mediana: mediana "
              f"{am[len(am) // 2]:.2f} km2, p90 {p90:.2f} km2")
    print("    -> por pixeles puros (lado >= 7 pixeles, >= 51 % de interior):")
    for nombre, res_m in (("Landsat termico nativo", 100),
                          ("Landsat remuestreado", 30),
                          ("MODIS / VIIRS", 1000)):
        print(f"       {nombre:24} {minimos_por_pixel_puro(res_m):8.2f} km2")
    return out


# --------------------------------------------------------------------- C4
def bloque_c4(tol_C):
    print("\n=== C4 — cuantas escenas al ano para que el sesgo estacional baje")
    s = pd.read_csv(os.path.join(PRODUCTOS, "sesgo_muestreo_multiciudad.csv"))
    inv = pd.read_csv(os.path.join(PRODUCTOS,
                                   "inventario_multisensor_multiciudad.csv"))
    n = (inv[inv.sensor.astype(str).eq("Landsat")]
         .groupby(["ciudad", "anio"]).size().rename("n_escenas").reset_index())
    d = s.merge(n, on=["ciudad", "anio"], how="inner")
    d["abs_sesgo"] = d["sesgo_SUHI_C"].abs()
    print(f"    {len(d)} pares ciudad-ano con sesgo y numero de escenas")
    tabla = []
    for lo, hi in [(1, 2), (3, 4), (5, 6), (7, 9), (10, 14), (15, 24),
                   (25, 999)]:
        q = d[(d.n_escenas >= lo) & (d.n_escenas <= hi)]
        if len(q) < 5:
            continue
        tabla.append({"escenas": f"{lo}-{hi}" if hi < 999 else f"{lo}+",
                      "n_casos": int(len(q)),
                      "sesgo_medio_C": round(float(q.abs_sesgo.mean()), 3),
                      "sesgo_p90_C": round(float(q.abs_sesgo.quantile(.9)), 3),
                      "sesgo_max_C": round(float(q.abs_sesgo.max()), 3)})
    for r in tabla:
        print(f"    {r['escenas']:>6} escenas  n={r['n_casos']:4}  "
              f"|sesgo| medio {r['sesgo_medio_C']:5.3f} C  "
              f"p90 {r['sesgo_p90_C']:5.3f} C")
    # Umbral: el menor n a partir del cual el p90 del sesgo baja de la
    # tolerancia y se queda abajo.
    por_n = (d.groupby("n_escenas")["abs_sesgo"]
             .agg(["count", "mean", lambda x: x.quantile(.9)]))
    por_n.columns = ["n", "media", "p90"]
    por_n = por_n[por_n["n"] >= 5]
    umbral = None
    for k in sorted(por_n.index):
        resto = por_n.loc[k:]
        if (resto["p90"] <= tol_C).all():
            umbral = int(k)
            break
    print(f"    -> primer n cuyo p90 de sesgo se queda bajo {tol_C} C: "
          f"{umbral}")
    return {"tabla": tabla, "umbral_derivado": umbral,
            "tolerancia_C": tol_C, "pares": int(len(d))}


# --------------------------------------------------------------------- C5
def bloque_c5():
    print("\n=== C5 — cuantos anos para que una tendencia sea detectable")
    f = os.path.join(PRODUCTOS, "ruido_landsat_modis.csv")
    r = pd.read_csv(f)
    col = "landsat_anios_para_detectar"
    v = pd.to_numeric(r[col], errors="coerce").dropna()
    out = {"ciudades_con_cifra": int(len(v))}
    if len(v):
        out.update({"mediana_anios": float(v.median()),
                    "p75_anios": float(v.quantile(.75)),
                    "max_anios": float(v.max())})
        print(f"    anos necesarios para detectar la tendencia: mediana "
              f"{v.median():.0f}, p75 {v.quantile(.75):.0f}, max {v.max():.0f}")
    else:
        print("    la columna viene vacia en el csv; C5 se deja declarado")
    ruido = pd.to_numeric(r.get("landsat_nivel_C"), errors="coerce").dropna()
    if len(ruido):
        out["nivel_landsat_C_mediana"] = float(ruido.median())
    return out


# --------------------------------------------------------------------- C2
def bloque_c2():
    print("\n=== C2 — a partir de que tamano hay SUHI que medir")
    su = pd.read_csv(os.path.join(PRODUCTOS,
                                  "resumen_SUHI_multiciudad_v2.csv"))
    casc = pd.read_csv(os.path.join(DATA, "cascada", "cascada_criterios.csv"))
    casc = casc[casc.ciudad_estudio.notna()]
    mapa = {r["ciudad_estudio"]: r for _, r in casc.iterrows()}
    slug = {"Iquitos": "iquitos", "Pucallpa": "pucallpa",
            "Yurimaguas": "yurimaguas", "Puerto Maldonado": "puerto_maldonado",
            "Tarapoto": "tarapoto", "Moyobamba": "moyobamba",
            "Tingo Maria": "tingo_maria", "Nueva Cajamarca": "nueva_cajamarca",
            "La Merced": "la_merced", "Satipo": "satipo", "Rioja": "rioja",
            "Tocache": "tocache"}
    filas = []
    for ciudad, s in slug.items():
        if ciudad not in mapa:
            continue
        q = su[su.ciudad == s]
        if q.empty:
            continue
        filas.append({"ciudad": ciudad,
                      "pob": float(mapa[ciudad]["aglomeracion_pob_2017"]),
                      "suhi": float(q.iloc[0]["SUHI_dia_MapBiomas_1985_2025_C"]),
                      "mancha_km2": float(mapa[ciudad]["mancha_km2"])})
    d = pd.DataFrame(filas)
    if len(d) < 5:
        print("    muy pocas ciudades con SUHI y poblacion")
        return {}
    x = np.log10(d.pob.to_numpy())
    y = d.suhi.to_numpy()
    b, a = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1])
    print(d.sort_values("pob", ascending=False).to_string(index=False))
    print(f"    SUHI = {a:.2f} + {b:.2f} * log10(poblacion)   r = {r:.3f} "
          f"(n = {len(d)})")
    xm = np.log10(d.mancha_km2.to_numpy())
    bm, am = np.polyfit(xm, y, 1)
    rm = float(np.corrcoef(xm, y)[0, 1])
    print(f"    SUHI = {am:.2f} + {bm:.2f} * log10(mancha km2)  r = {rm:.3f}")
    return {"n": int(len(d)), "pendiente_por_decada_poblacion_C": round(b, 3),
            "ordenada": round(a, 3), "r_poblacion": round(r, 3),
            "pendiente_por_decada_mancha_C": round(bm, 3),
            "r_mancha": round(rm, 3),
            "datos": d.to_dict("records")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anio", type=int, default=2020)
    ap.add_argument("--salida", default=os.path.join(DATA, "umbrales"))
    ap.add_argument("--tolerancia", type=float, default=None,
                    help="tolerancia en C; por defecto, el ruido interanual "
                         "mediano del SUHI Landsat medido en el proyecto")
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)

    # La tolerancia sale del ruido interanual ya medido, no se elige a dedo.
    tol = a.tolerancia
    if tol is None:
        r = pd.read_csv(os.path.join(PRODUCTOS, "ruido_landsat_modis.csv"))
        v = pd.to_numeric(r.get("landsat_ruido_C"), errors="coerce").dropna()
        tol = float(round(v.median(), 2)) if len(v) else 0.5
        if not len(v):
            print("aviso: 'landsat_ruido_C' viene vacia; se usa 0.5 C y hay "
                  "que justificarlo aparte")
    print(f"TOLERANCIA USADA: {tol} C")

    res = {"anio_c3": a.anio, "tolerancia_C": tol,
           "C3": bloque_c3(a.anio, tol), "C4": bloque_c4(tol),
           "C5": bloque_c5(), "C2": bloque_c2()}
    fp = os.path.join(a.salida, "umbrales_derivados.json")
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    if res["C3"]:
        pd.DataFrame(res["C3"]).to_csv(
            os.path.join(a.salida, "umbral_c3_por_ciudad.csv"), index=False,
            encoding="utf-8")
    print(f"\n-> {fp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
