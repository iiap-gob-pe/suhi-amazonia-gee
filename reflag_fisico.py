"""Re-evalua el flag de PLAUSIBILIDAD FISICA (descartado_fisica) desde el reporte
ya calculado, aplicando el umbral de ANOMALIA FRIA RELATIVA AL PROPIO SITIO
(config.ref_lst_min_relativo). NO recomputa SUHI ni re-descarga rasters:
el flag fisico depende solo de valores ya guardados en reporte_calidad.json
(ref_forest_median_C, A_expansion, coberturas, n_escenas), asi que reusar esos
numeros es 100% fiel a la corrida original (SUHI de anos DW basada en impermeable_t)
y evita el desperdicio de re-bajar productos.

Motivo: el umbral absoluto (27 C, aunque se corrigiera por altitud) no media
nube sino ALTITUD -Spearman -0.96 entre la LST del bosque y la tasa de descarte-
y cribaba por el nivel absoluto de la referencia rural, que es justo la
componente que la resta urbano-bosque ya cancela sola (Li et al. 2023, RSE
295:113650). El criterio vigente compara cada ano contra la MEDIANA DE SU PROPIA
CIUDAD, que es como se manifiesta la nube residual. Ver la justificacion
completa en config.ref_lst_min_relativo y METODOLOGIA_GEE_variante.md.

Como el umbral sale de la propia serie, este script NO necesita la elevacion y
por tanto NO necesita Earth Engine: corre sobre el JSON ya guardado. Solo cae
al umbral absoluto (y entonces si consulta la elevacion) cuando la ciudad tiene
menos de config.MIN_ANIOS_UMBRAL_RELATIVO anos con dato.

Uso:
    python reflag_fisico.py --ciudad oxapampa
    python reflag_fisico.py --todas
"""

from __future__ import annotations

import argparse
import json
import os

import config
from suhi_gee import gee_common as gc
from suhi_gee import dynamicworld as DW
from suhi_gee import report as R


def reflag_ciudad(ciudad: str) -> None:
    out_root = config.city_output_dir(ciudad)
    jpath = os.path.join(out_root, "reporte_calidad.json")
    if not os.path.exists(jpath):
        print(f"[{ciudad}] sin reporte_calidad.json -> se omite")
        return

    with open(jpath, encoding="utf-8") as f:
        anios = json.load(f).get("anios", [])

    # El umbral sale de la MEDIANA DE LA PROPIA SERIE. Se toman todos los anos
    # con referencia de bosque medida, sin filtrar antes por nada: la mediana es
    # robusta a la cola fria contaminada mientras sea minoria, y filtrar antes
    # con el propio criterio seria circular.
    refs = [(y.get("suhi") or {}).get("ref_forest_median_C") for y in anios]
    ref_min_c = config.ref_lst_min_relativo(refs)
    elev_m = None
    if ref_min_c is None:
        # serie demasiado corta para estimar su mediana: se cae al umbral
        # absoluto corregido por altitud, y solo en ese caso hace falta EE
        gc.init_ee()
        aoi = gc.load_aoi(ciudad)
        elev_m = DW.city_ref_elev(aoi)
        ref_min_c = config.ref_lst_min_plausible(elev_m)
        print(f"[{ciudad}] serie corta -> umbral ABSOLUTO por altitud "
              f"({elev_m:.0f} m): ref_bosque >= {ref_min_c:.1f} C")
    else:
        v = sorted(r for r in refs if isinstance(r, (int, float)))
        med = v[len(v) // 2] if len(v) % 2 else 0.5 * (v[len(v) // 2 - 1]
                                                       + v[len(v) // 2])
        print(f"[{ciudad}] mediana ref_bosque {med:.1f} C sobre {len(v)} anos "
              f"-> umbral RELATIVO ref_bosque >= {ref_min_c:.1f} C "
              f"(anomalia maxima {config.REF_LST_ANOM_MAX_C:.0f} C)")

    cambios = []
    for y in anios:
        old = y.get("flag_calidad")
        # Los flags de AUSENCIA de insumo no son fisicos y se preservan tal
        # cual: "sin_escenas" y "sin_escenas_utiles" los pone el inventario,
        # no quality_flag, que al no reconocerlos los degradaba a
        # "descartado_cobertura" y hacia pasar por mal dato lo que es NO dato.
        if str(old).startswith("sin_escenas"):
            continue
        suhi = y.get("suhi")
        cov_u = y.get("cobertura_urbano") or 0.0
        cov_f = y.get("cobertura_bosque") or 0.0
        n = y.get("n_escenas_landsat") or 0
        # El piso de SUHI depende del BIOMA (config.suhi_min_plausible): 0 C en
        # bosque humedo, -3 C en valle seco, donde el contraste real ronda cero
        # y el ruido lo cruza sin que eso sea contaminacion. Omitirlo -como se
        # omitia aqui- aplicaba el piso de 0 C a las ciudades de valle seco y
        # les borraba anos buenos: Jaen caia de 32 a 17 anos utilizables y
        # Bagua Grande de 20 a 17. build_mapbiomas_series.py si lo pasaba, asi
        # que el reflag contradecia al pipeline que lo habia calculado.
        new = R.quality_flag(cov_u, cov_f, n, suhi, ref_min_c=ref_min_c,
                             suhi_min_c=config.suhi_min_plausible(ciudad))
        if new != old:
            ref = (suhi or {}).get("ref_forest_median_C")
            cambios.append((y["anio"], old, new, ref))
            y["flag_calidad"] = new

    # write_reports fusiona con el JSON previo (anios nuevos reemplazan) y preserva
    # el inventario de escenas desde el CSV; pasar {} de inventario no lo borra.
    R.write_reports(ciudad, out_root, anios, {}, elev_m=elev_m, ref_min_c=ref_min_c)

    print(f"[{ciudad}] {len(cambios)} anios reclasificados:")
    for anio, old, new, ref in cambios:
        rtxt = f"{ref:.1f} C" if isinstance(ref, (int, float)) else "NA"
        print(f"    {anio}: {str(old):>22s} -> {str(new):<12s} (ref_bosque {rtxt})")
    pub = sum(1 for y in anios if y.get("flag_calidad") in ("publicable", "valido"))
    print(f"[{ciudad}] ahora {pub} anios utilizables (publicable/valido) de {len(anios)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciudad", nargs="+")
    ap.add_argument("--todas", action="store_true",
                    help="todas las ciudades con reporte_calidad.json en disco")
    opts = ap.parse_args()
    if not opts.ciudad and not opts.todas:
        ap.error("hace falta --ciudad o --todas")
    ciudades = opts.ciudad or []
    if opts.todas:
        raiz = config.OUTPUT_DIR
        ciudades = sorted(
            c for c in os.listdir(raiz)
            if not c.startswith(("_", "."))
            and os.path.exists(os.path.join(raiz, c, "reporte_calidad.json")))
        print(f"{len(ciudades)} ciudades con reporte en disco\n")
    # Earth Engine NO se inicializa aqui: el criterio relativo sale del JSON.
    # Solo arranca EE la ciudad que caiga al umbral absoluto por serie corta.
    for c in ciudades:
        reflag_ciudad(c)


if __name__ == "__main__":
    main()
