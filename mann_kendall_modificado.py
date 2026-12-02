# -*- coding: utf-8 -*-
"""Mann-Kendall MODIFICADO por autocorrelacion, para series con huecos.

Por que hace falta
------------------
El Mann-Kendall clasico supone observaciones INDEPENDIENTES: su varianza es
`Var0(S) = n(n-1)(2n+5)/18`, una formula que solo depende de n. Si los anos
estan correlacionados -y en estas series lo estan: r1 = +0.162 medido sobre los
residuos de Theil-Sen- esa varianza esta SUBESTIMADA, el estadistico z sale
demasiado grande y el contraste declara significativas tendencias que no lo
son. Es el error clasico de "n efectivo": con persistencia, 30 anos no aportan
30 datos independientes.

Correccion de Hamed y Rao (1998, J. Hydrol. 204:182-196), que es la que usa la
literatura de tendencias de LST por satelite (p. ej. el producto de tendencias
del Tibet, Scientific Data 6:43, 2019):

    Var*(S) = Var0(S) * n/n*

    n/n* = 1 + 2/(n(n-1)(n-2)) * SUM_l (n-l)(n-l-1)(n-l-2) * rho_l

donde `rho_l` es la autocorrelacion de los RANGOS de la serie sin tendencia, y
solo se suman los retardos cuyo `rho_l` es significativo al 5 %. El factor
n/n* > 1 cuando hay persistencia positiva: infla la varianza y sube el p.

El problema propio de este estudio: los HUECOS
----------------------------------------------
La formula de arriba esta derivada para una serie COMPLETA y equiespaciada.
Aqui las series van de 17 a 42 anos validos sobre una ventana de 42: hay huecos,
y un hueco rompe el supuesto de espaciado uniforme. Hay dos maneras honestas de
proceder y NO dan lo mismo, asi que el modulo calcula las dos:

  * `hr_rango`  : Hamed-Rao sobre la serie COMPACTADA, tomando como retardo la
                  POSICION en la lista de anos validos. Es literalmente lo que
                  hace cualquier implementacion estandar (pyMannKendall) si se
                  le pasa la serie sin los huecos. Comparable con la
                  literatura, pero trata un salto de tres anos como si fuera de
                  uno.
  * `ar1_cal`   : inflacion de varianza a partir de r1 medido SOLO entre anos
                  de calendario genuinamente consecutivos, que es la unica
                  autocorrelacion que los huecos permiten estimar sin suponer
                  nada. Usa el factor de persistencia f = (1+r1)/(1-r1) de la
                  teoria de n efectivo, el mismo que sostiene los umbrales de
                  anos de la seccion 7.10 de la metodologia.

Ninguna de las dos es "la correcta": `hr_rango` sigue el metodo publicado y
`ar1_cal` respeta el calendario. Se reportan ambas y se declara cual se usa.

La pendiente es siempre la de Theil-Sen (mediana de pendientes por pares), que
no cambia con la correccion: lo que cambia es su INTERVALO DE CONFIANZA y el p
del contraste, porque ambos se derivan de Var(S).
"""
from __future__ import annotations

from typing import Dict, Sequence

import numpy as np
from scipy import stats

Z95 = 1.959963984540054


# --------------------------------------------------------------------------
# piezas basicas
# --------------------------------------------------------------------------
def _S_y_var0(v: np.ndarray) -> tuple:
    """Estadistico S de Mann-Kendall y su varianza bajo independencia.

    La varianza lleva la correccion por EMPATES: sin ella, una serie con
    valores repetidos sale con varianza inflada y el contraste pierde potencia
    sin motivo.
    """
    n = len(v)
    s = 0
    for i in range(n - 1):
        s += int(np.sum(np.sign(v[i + 1:] - v[i])))
    var0 = n * (n - 1) * (2 * n + 5) / 18.0
    _, cuentas = np.unique(v, return_counts=True)
    empates = cuentas[cuentas > 1]
    for t in empates:
        var0 -= t * (t - 1) * (2 * t + 5) / 18.0
    return float(s), float(var0)


def _z_y_p(s: float, var: float) -> tuple:
    """z con correccion de continuidad y p bilateral."""
    if var <= 0:
        return float("nan"), float("nan")
    if s == 0:
        return 0.0, 1.0
    z = (s - np.sign(s)) / np.sqrt(var)
    return float(z), float(2.0 * stats.norm.sf(abs(z)))


def sen(anios: np.ndarray, v: np.ndarray) -> float:
    """Pendiente de Theil-Sen por ano (mediana de las pendientes por pares).

    Se calcula sobre el ANO DE CALENDARIO, no sobre la posicion: con huecos,
    usar la posicion deformaria el eje del tiempo y sesgaria la pendiente.
    """
    p = []
    n = len(v)
    for i in range(n - 1):
        dt = anios[i + 1:] - anios[i]
        ok = dt != 0
        p.extend(((v[i + 1:] - v[i])[ok] / dt[ok]).tolist())
    return float(np.median(p)) if p else float("nan")


def _ic_sen(anios: np.ndarray, v: np.ndarray, var: float,
            alfa: float = 0.05) -> tuple:
    """Intervalo de confianza de la pendiente de Sen, con la varianza DADA.

    Es aqui donde entra la correccion: el IC se ensancha con Var*(S) sin que la
    pendiente puntual se mueva.
    """
    p = []
    n = len(v)
    for i in range(n - 1):
        dt = anios[i + 1:] - anios[i]
        ok = dt != 0
        p.extend(((v[i + 1:] - v[i])[ok] / dt[ok]).tolist())
    p = np.sort(np.asarray(p, float))
    m = len(p)
    if m < 2 or not np.isfinite(var) or var <= 0:
        return float("nan"), float("nan")
    c = stats.norm.ppf(1 - alfa / 2.0) * np.sqrt(var)
    lo = int(np.floor((m - c) / 2.0))
    hi = int(np.ceil((m + c) / 2.0)) - 1
    lo = min(max(lo, 0), m - 1)
    hi = min(max(hi, 0), m - 1)
    return float(p[lo]), float(p[hi])


# --------------------------------------------------------------------------
# las dos autocorrelaciones
# --------------------------------------------------------------------------
def _acf_rangos(v: np.ndarray, max_lag: int = None) -> np.ndarray:
    """ACF de los rangos, por posicion. `v` DEBE venir ya sin tendencia.

    Quitar la tendencia antes de medir persistencia es obligatorio porque si no
    se confunden las dos cosas: una serie con tendencia monotona tiene
    autocorrelacion alta por la tendencia misma, y corregir por ella equivale a
    descontar del contraste justo lo que el contraste busca. Quien quita la
    tendencia es `_factor_hamed_rao`, que es el unico que llama aqui; esta
    funcion no lo hace, para no estimar dos veces la misma pendiente.

    BUG CORREGIDO el 2026-11-30 (hallado en la verificacion externa de Codex):
    este docstring afirmaba que la serie entraba sin tendencia, pero el cuerpo
    hacia `rankdata(v)` sobre los valores CRUDOS, y `_factor_hamed_rao` le
    pasaba `v` tal cual. El modulo era ademas incoherente consigo mismo, porque
    `_r1_calendario` si quitaba la tendencia. El efecto iba siempre en el
    sentido conservador -la tendencia inflaba la autocorrelacion, el factor
    n/n* y por tanto el p-, de modo que ninguna tendencia declarada
    significativa era espuria por esta causa; lo que habia era tendencias
    reales enterradas. Sobre las 31 series homogeneas, el recuento nominal con
    p < 0,05 pasa de 15 a 18.
    """
    n = len(v)
    max_lag = (n - 3) if max_lag is None else max_lag
    r = stats.rankdata(v)
    r = r - r.mean()
    den = float(np.sum(r * r))
    out = np.zeros(max(max_lag, 0) + 1)
    out[0] = 1.0
    for l in range(1, max(max_lag, 0) + 1):
        out[l] = float(np.sum(r[:-l] * r[l:])) / den if den > 0 else 0.0
    return out


def _r1_calendario(anios: np.ndarray, v: np.ndarray) -> tuple:
    """r1 medido SOLO entre anos de calendario consecutivos.

    Devuelve (r1, n_pares). Si la serie no tiene al menos 5 pares consecutivos
    se devuelve r1 = 0: estimar persistencia con cuatro pares es inventarla.
    """
    pend = sen(anios, v)
    res = v - pend * (anios - anios[0])
    res = res - res.mean()
    pares = [(res[i], res[i + 1]) for i in range(len(anios) - 1)
             if anios[i + 1] - anios[i] == 1]
    if len(pares) < 5:
        return 0.0, len(pares)
    a = np.array([p[0] for p in pares])
    b = np.array([p[1] for p in pares])
    den = float(np.sqrt(np.sum(a * a) * np.sum(b * b)))
    return (float(np.sum(a * b) / den) if den > 0 else 0.0), len(pares)


def _factor_hamed_rao(anios: np.ndarray, v: np.ndarray) -> tuple:
    """Factor n/n* de Hamed-Rao con los retardos SIGNIFICATIVOS al 5 %.

    El cribado de significancia es el del propio articulo (limites de
    Anderson): sumar todos los retardos mete ruido de estimacion -los retardos
    altos se estiman con muy pocos pares- y el factor se vuelve inestable.
    """
    n = len(v)
    if n < 6:
        return 1.0, 0
    # La tendencia se quita con la misma pendiente de Sen que usa el resto del
    # modulo, y sobre anos de CALENDARIO, no sobre la posicion en el vector:
    # con huecos las dos cosas no coinciden.
    pend = sen(anios, v)
    acf = _acf_rangos(v - pend * (anios - anios[0]))
    acum, usados = 0.0, 0
    for l in range(1, len(acf)):
        m = n - l
        if m < 3:
            break
        lo = (-1.0 - Z95 * np.sqrt(m - 1)) / m
        hi = (-1.0 + Z95 * np.sqrt(m - 1)) / m
        if acf[l] <= hi and acf[l] >= lo:
            continue                       # no significativo: no se suma
        acum += (n - l) * (n - l - 1) * (n - l - 2) * acf[l]
        usados += 1
    f = 1.0 + 2.0 * acum / (n * (n - 1.0) * (n - 2.0))
    # Un factor < 1 significa persistencia NEGATIVA neta, que haria el
    # contraste mas permisivo que el clasico. No se aprovecha: la correccion
    # esta para protegerse de declarar tendencias de mas, no de menos.
    return float(max(f, 1.0)), usados


# --------------------------------------------------------------------------
# API
# --------------------------------------------------------------------------
def mann_kendall_mod(anios: Sequence, valores: Sequence,
                     min_n: int = 8) -> Dict:
    """Mann-Kendall clasico y las dos variantes modificadas, en un dict.

    `anios` son anos de CALENDARIO (pueden tener huecos) y `valores` la serie.
    Los no finitos se descartan. Con menos de `min_n` anos validos no se
    devuelve contraste: con series muy cortas el p del Mann-Kendall no es
    interpretable y es peor darlo que no darlo.
    """
    a = np.asarray(anios, dtype=float)
    v = np.asarray(valores, dtype=float)
    m = np.isfinite(a) & np.isfinite(v)
    a, v = a[m], v[m]
    o = np.argsort(a)
    a, v = a[o], v[o]
    n = len(v)
    base = {"n": int(n), "anio_ini": None, "anio_fin": None,
            "tau": None, "sen_C_anio": None, "sen_C_decada": None,
            "S": None, "var0": None,
            "p_clasico": None, "z_clasico": None,
            "f_hr": None, "lags_hr": None, "p_hr": None, "z_hr": None,
            "ic_hr_lo_C_decada": None, "ic_hr_hi_C_decada": None,
            "r1_calendario": None, "pares_consecutivos": None,
            "f_ar1": None, "p_ar1": None, "z_ar1": None,
            "ic_ar1_lo_C_decada": None, "ic_ar1_hi_C_decada": None,
            "nota": "serie insuficiente (n < %d)" % min_n}
    if n < min_n:
        return base

    s, var0 = _S_y_var0(v)
    tau = stats.kendalltau(a, v).statistic
    pend = sen(a, v)

    z0, p0 = _z_y_p(s, var0)
    f_hr, lags = _factor_hamed_rao(a, v)
    z_hr, p_hr = _z_y_p(s, var0 * f_hr)
    r1, pares = _r1_calendario(a, v)
    # f = (1+r1)/(1-r1) es el factor de n efectivo; se trunca en 1 por la
    # misma razon que el de Hamed-Rao.
    f_ar1 = max((1.0 + r1) / (1.0 - r1), 1.0) if r1 < 1 else 1.0
    z_a1, p_a1 = _z_y_p(s, var0 * f_ar1)

    ic_hr = _ic_sen(a, v, var0 * f_hr)
    ic_a1 = _ic_sen(a, v, var0 * f_ar1)

    base.update({
        "anio_ini": int(a[0]), "anio_fin": int(a[-1]),
        "tau": float(tau), "sen_C_anio": pend, "sen_C_decada": pend * 10.0,
        "S": s, "var0": var0,
        "p_clasico": p0, "z_clasico": z0,
        "f_hr": f_hr, "lags_hr": int(lags), "p_hr": p_hr, "z_hr": z_hr,
        "ic_hr_lo_C_decada": ic_hr[0] * 10.0, "ic_hr_hi_C_decada": ic_hr[1] * 10.0,
        "r1_calendario": r1, "pares_consecutivos": int(pares),
        "f_ar1": f_ar1, "p_ar1": p_a1, "z_ar1": z_a1,
        "ic_ar1_lo_C_decada": ic_a1[0] * 10.0,
        "ic_ar1_hi_C_decada": ic_a1[1] * 10.0,
        "nota": "",
    })
    return base


def etiqueta(mk: Dict, variante: str = "hr", unidad: str = "°C/decada") -> str:
    """Frase lista para informe, con la variante declarada explicitamente."""
    if mk.get("sen_C_decada") is None:
        return mk.get("nota") or "serie insuficiente"
    p = mk["p_hr"] if variante == "hr" else mk["p_ar1"]
    f = mk["f_hr"] if variante == "hr" else mk["f_ar1"]
    lo = mk["ic_hr_lo_C_decada"] if variante == "hr" else mk["ic_ar1_lo_C_decada"]
    hi = mk["ic_hr_hi_C_decada"] if variante == "hr" else mk["ic_ar1_hi_C_decada"]
    sig = "significativa" if p < 0.05 else "no significativa"
    return ("%+.3f %s (Sen; IC95 %+.3f a %+.3f), tau=%+.2f, "
            "Mann-Kendall modificado (%s, n/n*=%.2f) p=%.4f -> %s"
            % (mk["sen_C_decada"], unidad, lo, hi, mk["tau"],
               variante, f, p, sig))


if __name__ == "__main__":
    # Comprobacion del modulo contra casos cuyo resultado se conoce de antemano.
    rng = np.random.default_rng(7)
    a = np.arange(1985, 2027)

    ruido = rng.normal(0, 0.86, len(a))
    m = mann_kendall_mod(a, ruido)
    print("ruido blanco      p_clas=%.3f p_hr=%.3f f_hr=%.2f r1=%+.3f"
          % (m["p_clasico"], m["p_hr"], m["f_hr"], m["r1_calendario"]))

    ar = np.zeros(len(a))
    for i in range(1, len(a)):
        ar[i] = 0.6 * ar[i - 1] + rng.normal(0, 0.86)
    m = mann_kendall_mod(a, ar)
    print("AR(1) r=0.6 sin tendencia  p_clas=%.3f p_hr=%.3f f_hr=%.2f r1=%+.3f"
          % (m["p_clasico"], m["p_hr"], m["f_hr"], m["r1_calendario"]))
    print("  (el clasico puede declarar tendencia donde no hay; el modificado"
          " debe subir el p)")

    ten = 0.03 * (a - 1985) + rng.normal(0, 0.86, len(a))
    m = mann_kendall_mod(a, ten)
    print("tendencia real +0.30 C/dec  sen=%+.3f p_clas=%.4f p_hr=%.4f"
          % (m["sen_C_decada"], m["p_clasico"], m["p_hr"]))

    hueco = np.array([y for y in a if y % 3 != 0])
    m = mann_kendall_mod(hueco, 0.03 * (hueco - 1985)
                         + rng.normal(0, 0.86, len(hueco)))
    print("con huecos (n=%d)  sen=%+.3f p_hr=%.4f pares consecutivos=%d"
          % (m["n"], m["sen_C_decada"], m["p_hr"], m["pares_consecutivos"]))
