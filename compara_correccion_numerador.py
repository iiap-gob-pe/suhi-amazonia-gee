"""Efecto de corregir el numerador del SUHI (urbano_t relleno -> impermeable_t) y,
en las ciudades de valle seco, la referencia natural (§4.5).

Compara `resumen_anual_dw.csv.bak` (serie previa) con la recomputada, sobre los
mismos años publicables, y reporta el desplazamiento medio por ciudad. Sirve de
registro auditable del cambio: sin él, la serie nueva no es distinguible de la
vieja en el archivo.

Salida: <OUTPUT>/efecto_correccion_numerador.csv (+ tabla en consola)

Uso:
    python compara_correccion_numerador.py
"""

from __future__ import annotations

import csv
import os

import config
from run_todas_ciudades import TODAS

ROOT = config.OUTPUT_DIR


def _serie(fp):
    """{anio: (SUHI_A, flag)} de un resumen anual."""
    out = {}
    if not os.path.isfile(fp):
        return out
    with open(fp, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                out[int(r["anio"])] = (float(r["SUHI_A_expansion_C"]),
                                       (r.get("flag_calidad") or "").strip())
            except (TypeError, ValueError):
                pass
    return out


def main():
    filas = []
    print(f"{'ciudad':18s} {'n':>3s} {'SUHI antes':>11s} {'SUHI ahora':>11s} "
          f"{'delta':>7s}  motivo")
    for c in TODAS:
        fp = os.path.join(ROOT, c, "resumen_anual_dw.csv")
        ant, act = _serie(fp + ".bak"), _serie(fp)
        # solo años publicables en AMBAS series (comparacion pareada)
        comunes = [y for y in set(ant) & set(act)
                   if ant[y][1] == "publicable" and act[y][1] == "publicable"]
        if not comunes:
            print(f"{c:18s} sin años publicables comparables")
            continue
        a = sum(ant[y][0] for y in comunes) / len(comunes)
        b = sum(act[y][0] for y in comunes) / len(comunes)
        motivo = ("numerador + referencia leñosa (§4.5)"
                  if c in config.DRY_VALLEY_CITIES else "numerador impermeable_t (§4.2)")
        filas.append({"ciudad": c, "n_anios": len(comunes),
                      "suhi_antes_C": round(a, 2), "suhi_ahora_C": round(b, 2),
                      "delta_C": round(b - a, 2), "motivo": motivo})
        print(f"{c:18s} {len(comunes):3d} {a:11.2f} {b:11.2f} {b - a:+7.2f}  {motivo}")

    normales = [f for f in filas if f["ciudad"] not in config.DRY_VALLEY_CITIES]
    if normales:
        d = sorted(f["delta_C"] for f in normales)
        n = len(d)
        med = d[n // 2] if n % 2 else (d[n // 2 - 1] + d[n // 2]) / 2
        print(f"\nDesplazamiento por el numerador (excluye valle seco): "
              f"mediana {med:+.2f} C, rango {min(d):+.2f} a {max(d):+.2f} C, n={n}")

    fp = os.path.join(ROOT, "efecto_correccion_numerador.csv")
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["ciudad", "n_anios", "suhi_antes_C",
                                           "suhi_ahora_C", "delta_C", "motivo"])
        w.writeheader(); w.writerows(filas)
    print(f"-> {fp}")


if __name__ == "__main__":
    main()
