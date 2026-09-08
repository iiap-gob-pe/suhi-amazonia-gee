# -*- coding: utf-8 -*-
"""ATRIBUCION del calentamiento: ¿es clima global o es el uso del suelo? (§12.5).

§12.4 dejo una pregunta abierta: si TANTO el bosque de referencia COMO la
superficie impermeable se calientan en las 15 ciudades, ¿que los calienta? Este
script separa las dos explicaciones candidatas con los datos del propio proyecto.

LA PRUEBA. Si el calentamiento fuera solo forzamiento atmosferico de gran escala
-el aire se calienta y con el todas las superficies-, la LST del bosque deberia
subir aproximadamente al mismo ritmo que la temperatura del AIRE en el instante
del paso. Se dispone de esa temperatura: ERA5-Land a la hora exacta de cada escena
(§11.2), agregada por ano. El EXCESO

    exceso_bosque = tendencia(LST_bosque) - tendencia(T_aire)

es la parte del calentamiento superficial que el forzamiento atmosferico NO
explica. Un exceso proximo a cero apunta a causa climatica; un exceso grande y
positivo apunta a que la propia superficie ha cambiado -se seca, se fragmenta,
pierde evapotranspiracion-, que es exactamente el mecanismo no-GHG que la
literatura documenta para la Amazonia.

Y SI EL EXCESO ES LOCAL, ¿DE QUE DEPENDE? Se contrasta ENTRE ciudades: si el
exceso del bosque lo causa la transformacion del territorio, las ciudades que mas
deforestan deberian mostrar mas exceso. Igual para el termino urbano: si la
superficie impermeable se calienta MAS que el bosque, la diferencia deberia
seguir a la expansion de la superficie impermeable.

Ojo con la comparacion T_aire vs LST: no son la misma magnitud. El aire a 2 m y la
piel de la superficie estan acopladas pero la superficie responde con mucha mas
amplitud a cambios de humedad y evapotranspiracion. El exceso NO se interpreta
como error, sino como la senal de superficie que el aire no captura; y la T_aire
de ERA5 es un reanalisis de ~11 km que no ve la ciudad (§11.3).

Salidas:
  atribucion_calentamiento_multiciudad.csv   una fila por ciudad
  atribucion_calentamiento.json              correlaciones entre ciudades
  atribucion_calentamiento_FUENTES.json      con sello de procedencia
  <ciudad>/reporte_historico_*/fig_atribucion_calentamiento.png

Uso:
    python build_atribucion_calentamiento.py --todas
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
import sys
import time

import numpy as np
from scipy import stats

import config
from procedencia import sello
from run_todas_ciudades import TODAS

print = functools.partial(print, flush=True)


def _num(v):
    try:
        x = float(v)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def _sen(x, y):
    if len(x) < 8:
        return None, None
    p = [(y[j] - y[i]) / (x[j] - x[i])
         for i in range(len(x)) for j in range(i + 1, len(x)) if x[j] != x[i]]
    _t, pv = stats.kendalltau(x, y)
    return round(float(np.median(p)), 4), round(float(pv), 4)


def terminos(city, serie="mapbiomas"):
    fp = os.path.join(config.city_output_dir(city), "descomposicion_suhi.csv")
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("serie") != serie:
                continue
            u, b = _num(r.get("LST_impermeable_C")), _num(r.get("LST_bosque_C"))
            if u is None or b is None:
                continue
            out[int(r["anio"])] = (u, b)
    return out


def aire(city):
    """T del aire a 2 m en el instante del paso, mediana anual (ERA5-Land)."""
    fp = os.path.join(config.OUTPUT_DIR, "meteo_anual_multiciudad.csv")
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("ciudad") != city:
                continue
            v = _num(r.get("t2m_C"))
            if v is not None:
                out[int(r["anio"])] = v
    return out


def _de_csv(fp, city, campo, ultimo=True):
    """Valor de un campo para la ciudad (ultimo ano disponible, o el primero)."""
    if not os.path.isfile(fp):
        return None
    vals = []
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("ciudad") not in (None, city):
                continue
            v = _num(r.get(campo))
            if v is not None:
                vals.append((int(r["anio"]), v))
    if not vals:
        return None
    vals.sort()
    return vals[-1][1] if ultimo else vals[0][1]


def procesa(city):
    ter, air = terminos(city), aire(city)
    comunes = sorted(set(ter) & set(air))
    if len(comunes) < 8:
        print(f"  [{city}] menos de 8 años comunes con ERA5 -> omitido")
        return None
    x = np.array(comunes, dtype=float)
    v_urb = np.array([ter[y][0] for y in comunes])
    v_bos = np.array([ter[y][1] for y in comunes])
    v_air = np.array([air[y] for y in comunes])
    s_urb, p_urb = _sen(x, v_urb)
    s_bos, p_bos = _sen(x, v_bos)
    s_air, p_air = _sen(x, v_air)
    if None in (s_urb, s_bos, s_air):
        return None

    # El EXCESO como resta de dos pendientes no lleva contraste: no se puede
    # decir si difiere de cero. Se prueba sobre la SERIE DE DIFERENCIAS
    # (LST - T_aire) ano a ano, que es la misma cantidad y si es contrastable.
    s_ex_bos, p_ex_bos = _sen(x, v_bos - v_air)
    s_ex_urb, p_ex_urb = _sen(x, v_urb - v_air)

    root = config.city_output_dir(city)
    fila = {
        "ciudad": city, "n_anios": len(comunes),
        "periodo": f"{comunes[0]}-{comunes[-1]}",
        "tend_T_aire_C_ano": s_air, "p_T_aire": p_air,
        "tend_LST_bosque_C_ano": s_bos, "p_LST_bosque": p_bos,
        "tend_LST_impermeable_C_ano": s_urb, "p_LST_impermeable": p_urb,
        "exceso_bosque_C_ano": round(s_bos - s_air, 4),
        "exceso_impermeable_C_ano": round(s_urb - s_air, 4),
        # el mismo exceso, pero medido y CONTRASTADO sobre la serie de
        # diferencias; es este el que decide si hay senal o no la hay
        "exceso_bosque_dif_C_ano": s_ex_bos, "p_exceso_bosque": p_ex_bos,
        "exceso_impermeable_dif_C_ano": s_ex_urb, "p_exceso_impermeable": p_ex_urb,
        "tend_SUHI_C_ano": round(s_urb - s_bos, 4),
        # cuanto del calentamiento del bosque explica el aire
        "frac_bosque_explicada_por_aire": (round(s_air / s_bos, 3)
                                           if s_bos not in (0, None) else None),
        # transformacion del territorio, para el contraste entre ciudades
        "TDB_pct_anual": _de_csv(os.path.join(root, "indices_suhi.csv"), city,
                                 "TDB_pct_anual"),
        "TCS_pct_anual": _de_csv(os.path.join(root, "indices_suhi.csv"), city,
                                 "TCS_pct_anual"),
        "ISU_pct": _de_csv(os.path.join(root, "indices_suhi.csv"), city, "ISU_pct"),
        "RVC": _de_csv(os.path.join(root, "indices_suhi.csv"), city, "RVC"),
    }
    print(f"  [{city}] aire {s_air:+.4f} | bosque {s_bos:+.4f} "
          f"(exceso {s_ex_bos:+.4f} p={p_ex_bos}) | "
          f"impermeable {s_urb:+.4f} (exceso {s_ex_urb:+.4f} p={p_ex_urb})")
    return fila


def _corr(filas, a, b):
    pares = [(f[a], f[b]) for f in filas
             if f.get(a) is not None and f.get(b) is not None]
    if len(pares) < 6:
        return {"n": len(pares), "rho": None, "p": None}
    x = np.array([p[0] for p in pares], dtype=float)
    y = np.array([p[1] for p in pares], dtype=float)
    rho, p = stats.spearmanr(x, y)
    return {"n": len(pares), "rho": round(float(rho), 3), "p": round(float(p), 4)}


def figura(filas, destinos_por_ciudad):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    orden = sorted(filas, key=lambda f: -f["tend_LST_bosque_C_ano"])
    nombres = [f["ciudad"].replace("_", " ").title() for f in orden]
    aire_v = [f["tend_T_aire_C_ano"] for f in orden]
    bos = [f["tend_LST_bosque_C_ano"] for f in orden]
    urb = [f["tend_LST_impermeable_C_ano"] for f in orden]
    y = np.arange(len(orden))

    fig, ax = plt.subplots(figsize=(9.5, 6.2))
    ax.barh(y + 0.26, urb, height=0.25, color="#b3282d", label="LST impermeable")
    ax.barh(y, bos, height=0.25, color="#2e7d32", label="LST bosque de referencia")
    ax.barh(y - 0.26, aire_v, height=0.25, color="#4a76a8",
            label="T del aire a 2 m (ERA5, hora del paso)")
    ax.set_yticks(y); ax.set_yticklabels(nombres, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Tendencia (°C/año)")
    ax.set_title("¿Clima o superficie? Calentamiento del aire frente al de las\n"
                 "superficies, por ciudad", fontsize=11)
    ax.axvline(0, color="#666", lw=0.8)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.grid(True, axis="x", color="#e0e0e0", lw=0.7); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    for d in destinos_por_ciudad:
        os.makedirs(d, exist_ok=True)
        fig.savefig(os.path.join(d, "fig_atribucion_calentamiento.png"), dpi=110,
                    bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudades", nargs="+")
    ap.add_argument("--todas", action="store_true")
    args = ap.parse_args()
    ciudades = TODAS if args.todas else args.ciudades
    if not ciudades:
        raise SystemExit("indica --ciudades X Y o --todas")

    t0 = time.time()
    filas = [f for f in (procesa(c) for c in ciudades) if f]
    if not filas:
        raise SystemExit("sin resultados")

    dest = []
    for c in ciudades:
        r = config.city_output_dir(c)
        dest += [os.path.join(r, "reporte_historico_mapbiomas"),
                 os.path.join(r, "reporte_historico_dw")]
    figura(filas, dest)

    out = os.path.join(config.OUTPUT_DIR, "atribucion_calentamiento_multiciudad.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader(); w.writerows(filas)

    contrastes = {
        "exceso_bosque_vs_deforestacion": _corr(filas, "TDB_pct_anual",
                                                "exceso_bosque_C_ano"),
        "exceso_bosque_vs_superficie_impermeable": _corr(filas, "ISU_pct", "exceso_bosque_C_ano"),
        "tend_SUHI_vs_consumo_de_suelo": _corr(filas, "TCS_pct_anual",
                                               "tend_SUHI_C_ano"),
        "tend_SUHI_vs_superficie_impermeable": _corr(filas, "ISU_pct", "tend_SUHI_C_ano"),
        "tend_SUHI_vs_razon_verde_construido": _corr(filas, "RVC",
                                                     "tend_SUHI_C_ano"),
        "exceso_impermeable_vs_superficie_impermeable": _corr(filas, "ISU_pct",
                                               "exceso_impermeable_C_ano"),
        "aire_vs_bosque": _corr(filas, "tend_T_aire_C_ano",
                                "tend_LST_bosque_C_ano"),
    }
    a = np.array([f["tend_T_aire_C_ano"] for f in filas])
    b = np.array([f["tend_LST_bosque_C_ano"] for f in filas])
    u = np.array([f["tend_LST_impermeable_C_ano"] for f in filas])
    resumen = {
        "n_ciudades": len(filas),
        "tend_T_aire_mediana": round(float(np.median(a)), 4),
        "tend_LST_bosque_mediana": round(float(np.median(b)), 4),
        "tend_LST_impermeable_mediana": round(float(np.median(u)), 4),
        "exceso_bosque_mediano": round(float(np.median(b - a)), 4),
        "exceso_impermeable_mediano": round(float(np.median(u - a)), 4),
        "frac_bosque_explicada_por_aire_mediana": round(float(np.median(a / b)), 3),
        "ciudades_con_aire_calentandose": int((a > 0).sum()),
        "ciudades_con_exceso_bosque_positivo": int(((b - a) > 0).sum()),
    }
    doc = {"resumen": resumen, "contrastes_entre_ciudades": contrastes,
           "prueba": ("si el calentamiento fuera solo atmosferico, el exceso "
                      "(LST - T_aire) seria proximo a cero; si es de superficie, "
                      "el exceso es positivo y debe covariar con la "
                      "transformacion del territorio entre ciudades"),
           "advertencia": ("T_aire y LST no son la misma magnitud: la superficie "
                           "responde con mas amplitud a la humedad y la "
                           "evapotranspiracion. El exceso es senal de superficie, "
                           "no error. ERA5 (~11 km) no resuelve la ciudad."),
           "n_ciudades": len(filas)}
    doc.update(sello("build_atribucion_calentamiento.py", argv=sys.argv,
                     insumos=[os.path.join(config.OUTPUT_DIR,
                                           "meteo_anual_multiciudad.csv")]))
    for fn, d in (("atribucion_calentamiento.json", doc),
                  ("atribucion_calentamiento_FUENTES.json", doc)):
        with open(os.path.join(config.OUTPUT_DIR, fn), "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=2)

    print(f"\n=== RESUMEN ({len(filas)} ciudades) ===")
    for k, v in resumen.items():
        print(f"  {k:42} {v}")
    print("\n=== CONTRASTES ENTRE CIUDADES ===")
    for k, v in contrastes.items():
        print(f"  {k:38} rho={v['rho']} p={v['p']} n={v['n']}")
    print(f"\n-> {out}  ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
