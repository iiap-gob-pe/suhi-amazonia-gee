# -*- coding: utf-8 -*-
"""Relaciona el contexto meteorologico de las escenas con la SUHI anual.

Pregunta: cuando la SUHI de un anio baja, ¿se explica por las condiciones en que
se tomaron las escenas de ese anio (lluvia previa, suelo humedo, poca radiacion,
mas nubosidad) o no?

Entrada:  <ciudad>/meteo_escenas.csv  (build_meteo_escenas.py)
          <ciudad>/resumen_anual.csv
Salida (datos guardados para replicar):
          meteo_anual_multiciudad.csv     agregado ciudad-anio + SUHI
          meteo_suhi_correlaciones.csv    correlaciones por variable
          meteo_suhi_diagnostico.csv      anios marcados y su causa probable
"""
from __future__ import annotations
import csv, os, json
import numpy as np
from scipy import stats

ROOT = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
import config
# Universo del estudio leido de disco (config.ciudades_estudio): antes era una
# lista de 15 copiada a mano que incluia a Jaen, Bagua Grande y Chachapoyas, las
# tres NO amazonicas, que desde el 2026-11-30 quedan fuera de todo analisis.
CIUDADES = config.ciudades_estudio()

# variable -> (etiqueta, signo esperado sobre la SUHI)
VARS = {
    "pp_24h_mm":          ("Lluvia en las 24 h previas al paso (mm)", -1),
    "chirps_7d_mm":       ("Lluvia acumulada 7 días antes (mm)", -1),
    "chirps_30d_mm":      ("Lluvia acumulada 30 días antes (mm)", -1),
    "swvl1_m3m3":         ("Humedad del suelo 0–7 cm (m³/m³)", -1),
    "cloud_cover":        ("Nubosidad de la escena (%)", -1),
    "rad_solar_hora_MJm2": ("Radiación solar en la hora del paso (MJ/m²)", +1),
    "vpd_kPa":            ("Déficit de presión de vapor (kPa)", +1),
    "t2m_C":              ("Temperatura del aire a 2 m (°C)", +1),
    # --- ERA5 single levels (§11.2): columna atmosferica ---
    # La nubosidad de ERA5 es INDEPENDIENTE de la escena, al contrario que
    # cloud_cover del metadato Landsat, que es circular (la nube decide que
    # pixeles sobreviven al enmascarado).
    "nub_era5_pct":       ("Nubosidad ERA5 sobre el AOI (%)", -1),
    "nub_baja_era5_pct":  ("Nubosidad baja ERA5 (%)", -1),
    "cmf":                ("Factor de modificación por nube (ssrd/ssrdc)", +1),
    "blh_m":              ("Altura de la capa límite (m)", +1),
    # El agua precipitable no lleva signo fisico esperado: sube la LST real
    # (aire humedo y calido) pero a la vez es el principal termino de error de la
    # correccion atmosferica del termico, que sesga la LST a la BAJA. Los dos
    # efectos tiran en sentidos opuestos y por eso se reporta sin expectativa
    # direccional, como variable de CONTROL DE MEDIDA (§12.4).
    "tcwv_kgm2":          ("Agua precipitable en columna (kg/m²)", 0),
    "cape_Jkg":           ("CAPE (J/kg)", 0),
    "racha_viento_ms":    ("Racha de viento a 10 m (m/s)", -1),
}


def num(x):
    try:
        v = float(x)
        return v if np.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def cargar():
    """Agrega las escenas a ciudad-anio y une con la SUHI publicable."""
    filas = []
    for c in CIUDADES:
        fm = os.path.join(ROOT, c, "meteo_escenas.csv")
        fs = os.path.join(ROOT, c, "resumen_anual_mapbiomas.csv")
        if not (os.path.exists(fm) and os.path.exists(fs)):
            continue
        suhi = {}
        for r in csv.DictReader(open(fs, encoding="utf-8")):
            if r.get("flag_calidad") == "publicable":
                s, ref = num(r["SUHI_A_expansion_C"]), num(r["ref_bosque_LST_C"])
                if s is not None:
                    suhi[int(r["anio"])] = (s, ref)
        por_anio = {}
        for r in csv.DictReader(open(fm, encoding="utf-8")):
            por_anio.setdefault(int(r["anio"]), []).append(r)
        for anio, esc in sorted(por_anio.items()):
            if anio not in suhi:
                continue
            fila = dict(ciudad=c, anio=anio, n_escenas=len(esc),
                        suhi=suhi[anio][0], ref_bosque=suhi[anio][1])
            for v in VARS:
                vals = [num(e[v]) for e in esc]
                vals = [x for x in vals if x is not None]
                fila[v] = round(float(np.median(vals)), 4) if vals else None
            # fraccion de escenas tomadas con el suelo mojado
            pp = [num(e["pp_24h_mm"]) for e in esc]
            pp = [x for x in pp if x is not None]
            fila["frac_escenas_lluvia24h"] = round(sum(1 for x in pp if x >= 1.0) / len(pp), 3) if pp else None
            filas.append(fila)
    return filas


def anomalias(filas):
    """Anomalia por ciudad (resta la mediana de la ciudad) para poder agrupar."""
    for c in CIUDADES:
        sub = [f for f in filas if f["ciudad"] == c]
        if len(sub) < 5:
            continue
        for k in ["suhi", "ref_bosque"] + list(VARS) + ["frac_escenas_lluvia24h"]:
            vals = [f[k] for f in sub if f.get(k) is not None]
            if len(vals) < 5:
                continue
            med = float(np.median(vals))
            for f in sub:
                f[k + "_an"] = None if f.get(k) is None else round(f[k] - med, 4)
    return filas


def correlaciones(filas):
    out = []
    for v, (etiqueta, signo) in list(VARS.items()) + [
            ("frac_escenas_lluvia24h", ("Fracción de escenas con lluvia en 24 h previas", -1))]:
        x = np.array([f[v + "_an"] for f in filas if f.get(v + "_an") is not None
                      and f.get("suhi_an") is not None], dtype=float)
        y = np.array([f["suhi_an"] for f in filas if f.get(v + "_an") is not None
                      and f.get("suhi_an") is not None], dtype=float)
        if x.size < 30:
            continue
        rho, p = stats.spearmanr(x, y)
        out.append(dict(variable=v, etiqueta=etiqueta, signo_esperado=signo,
                        n=int(x.size), spearman_rho=round(float(rho), 3),
                        p_valor=float(f"{p:.3g}"),
                        # signo 0 = variable de CONTROL DE MEDIDA, sin expectativa
                        # direccional (§12.4): se reporta pero nunca entra al
                        # diagnostico, y decir "no coincide" seria enganoso porque
                        # no habia nada con lo que coincidir.
                        coincide_con_lo_esperado=(
                            "sin_expectativa" if signo == 0
                            else ("si" if np.sign(rho) == signo else "no")),
                        significativa="si" if p < 0.05 else "no"))
    return sorted(out, key=lambda d: -abs(d["spearman_rho"]))


def signo(k):
    if k == "frac_escenas_lluvia24h":
        return -1
    return VARS[k][1]


def indicadores(filas, corrs):
    """Cuenta, para CADA ciudad-anio, cuantos indicadores utilizables estan en su
    extremo 'de enfriamiento'. Se calcula en todos los anios (no solo los frios)
    porque es lo que se lleva al grafico como posible causa del valor."""
    claves = [c["variable"] for c in corrs
              if c["significativa"] == "si" and c["coincide_con_lo_esperado"] == "si"]
    for c in CIUDADES:
        sub = [f for f in filas if f["ciudad"] == c and f.get("suhi_an") is not None]
        if len(sub) < 8:
            for f in sub:
                f["n_indic_frios"], f["indic_frios"] = None, ""
            continue
        lim = {}
        for k in claves:
            vals = [g[k + "_an"] for g in sub if g.get(k + "_an") is not None]
            if len(vals) >= 8:
                lim[k] = float(np.percentile(vals, 80 if signo(k) == -1 else 20))
        for f in sub:
            m = []
            for k, umbral in lim.items():
                a = f.get(k + "_an")
                if a is None:
                    continue
                if (signo(k) == -1 and a >= umbral) or (signo(k) == +1 and a <= umbral):
                    m.append(k)
            f["indic_frios"] = ";".join(m)
            f["n_indic_frios"] = len(m)
    return claves


def diagnostico(filas):
    """Se queda con el 20 % de anios mas frios de cada ciudad y su causa probable."""
    out = []
    for c in CIUDADES:
        sub = [f for f in filas if f["ciudad"] == c and f.get("suhi_an") is not None]
        if len(sub) < 8:
            continue
        umbral = float(np.percentile([f["suhi_an"] for f in sub], 20))
        for f in sub:
            if f["suhi_an"] > umbral:
                continue
            out.append(dict(ciudad=c, anio=f["anio"], suhi=f["suhi"],
                            suhi_anomalia=f["suhi_an"], n_escenas=f["n_escenas"],
                            causa_probable=f.get("indic_frios") or "sin_explicacion_meteo",
                            n_motivos=f.get("n_indic_frios") or 0))
    return sorted(out, key=lambda d: (d["ciudad"], d["anio"]))


def guardar(nombre, filas, campos=None):
    p = os.path.join(ROOT, nombre)
    campos = campos or list(filas[0])
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)
    print(f"  -> {nombre}  ({len(filas)} filas)")


def main():
    filas = anomalias(cargar())
    print(f"ciudad-anio con SUHI publicable y meteo: {len(filas)}")

    corrs = correlaciones(filas)
    guardar("meteo_suhi_correlaciones.csv", corrs)
    claves = indicadores(filas, corrs)
    print(f"indicadores utilizables (significativos y con el signo esperado): {claves}")

    campos = (["ciudad", "anio", "n_escenas", "suhi", "ref_bosque", "frac_escenas_lluvia24h"]
              + list(VARS) + ["n_indic_frios", "indic_frios"]
              + [k + "_an" for k in ["suhi", "ref_bosque", "frac_escenas_lluvia24h"] + list(VARS)])
    guardar("meteo_anual_multiciudad.csv", filas, campos)
    print("\nCorrelacion de Spearman (anomalia SUHI vs anomalia de la variable):")
    print(f"  {'variable':24} {'rho':>7} {'p':>10} {'n':>5}  esperado  coincide  signif.")
    for c in corrs:
        print(f"  {c['variable']:24} {c['spearman_rho']:+7.3f} {c['p_valor']:>10} {c['n']:>5}"
              f"   {c['signo_esperado']:+d}       {c['coincide_con_lo_esperado']:>3}      {c['significativa']}")

    diag = diagnostico(filas)
    if diag:
        guardar("meteo_suhi_diagnostico.csv", diag)
        con = sum(1 for d in diag if d["causa_probable"] != "sin_explicacion_meteo")
        print(f"\nAnios frios (percentil 20 por ciudad): {len(diag)} | con causa meteo identificada: {con}")
        print("\n  Ciudades del reporte:")
        for d in diag:
            if d["ciudad"] in ("pucallpa", "tarapoto", "iquitos"):
                print(f"    {d['ciudad']:9} {d['anio']}  SUHI {d['suhi']:5.2f} "
                      f"(anom {d['suhi_anomalia']:+5.2f})  ->  {d['causa_probable']}")
    else:
        print("\nsin anios marcados")


if __name__ == "__main__":
    main()
