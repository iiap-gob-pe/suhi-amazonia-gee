# -*- coding: utf-8 -*-
"""Excel con los centros poblados amazonicos, para pedir la encuesta 2025 a INEI.

Lo que INEI necesita para cruzar no son nombres —hay decenas de homonimos— sino
el CODIGO de 10 digitos: ubigeo (6) + centro poblado (4). Todas las hojas lo
llevan como primera columna y en TEXTO, no como numero: Excel se come el cero
inicial de los ubigeos de Amazonas (01...) y Ancash (02...) si lo trata como
numero, y un codigo de 9 digitos no cruza con nada.

Van las dos definiciones de Amazonia, porque no coinciden y la eleccion cambia
a quien se pide:

  - La de INEI: region natural de Pulgar Vidal del propio Directorio Nacional
    de Centros Poblados 2017 (Omagua = Selva Baja, Rupa Rupa = Selva Alta).
    Es la que INEI reconoce como suya.
  - La de GEOPERU: el punto cae dentro del poligono de la region natural Selva.
    Es la que usa el estudio, porque es un poligono y es reproducible.

Uso:  python build_solicitud_inei.py
"""
import json
import os

import pandas as pd

D = r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data"
SALIDA = os.path.join(D, "solicitud_inei", "CCPP_amazonicos_solicitud_INEI_2025.xlsx")
PV_SELVA = {"Omagua": "Selva Baja", "Rupa Rupa": "Selva Alta"}


def texto(s):
    """Codigos como texto, con los ceros a la izquierda intactos."""
    return s.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(10)


def main():
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)

    cen = pd.read_csv(os.path.join(D, "censo2017", "censo2017_centros_poblados.csv"),
                      dtype={"codigo_ign": str, "ubigeo": str, "cod_ccpp": str})
    uni = pd.read_csv(os.path.join(D, "universo_selva",
                                   "universo_selva_ciudades_pueblos.csv"),
                      dtype={"codigo_ign": str})
    cen["codigo_ccpp_10"] = texto(cen.codigo_ign)
    uni["codigo_ccpp_10"] = texto(uni.codigo_ign)

    # --- 1. Amazonia segun INEI (region natural del propio directorio) ---
    ama = cen[cen.region_natural_pv.isin(PV_SELVA)].copy()
    ama["subregion_selva"] = ama.region_natural_pv.map(PV_SELVA)
    cols_ama = ["codigo_ccpp_10", "ubigeo", "cod_ccpp", "centro_poblado",
                "departamento", "provincia", "distrito", "region_natural_pv",
                "subregion_selva", "altitud_m", "pob_total", "pob_hombres",
                "pob_mujeres", "viv_total", "viv_ocupadas"]
    hoja_ama = ama[cols_ama].sort_values(["departamento", "provincia",
                                          "distrito", "centro_poblado"])

    # --- 2. Distritos amazonicos: la unidad por la que INEI muestrea ---
    dis = (ama.groupby(["ubigeo", "departamento", "provincia", "distrito"])
           .agg(ccpp_amazonicos=("codigo_ccpp_10", "size"),
                pob_amazonica_2017=("pob_total", "sum"),
                selva_baja=("subregion_selva", lambda s: (s == "Selva Baja").sum()),
                selva_alta=("subregion_selva", lambda s: (s == "Selva Alta").sum()))
           .reset_index().sort_values(["departamento", "provincia", "distrito"]))
    # Cuantos CCPP tiene el distrito en TOTAL, para ver si es amazonico entero
    tot = cen.groupby("ubigeo").size().rename("ccpp_total_distrito")
    dis = dis.merge(tot, on="ubigeo", how="left")
    dis["pct_ccpp_amazonicos"] = (100 * dis.ccpp_amazonicos
                                  / dis.ccpp_total_distrito).round(1)

    # --- 3. Universo del estudio: ciudades/villas/pueblos en poligono Selva ---
    cols_uni = ["codigo_ccpp_10", "centro_poblado", "categoria_ign",
                "departamento", "provincia", "distrito", "subregion",
                "pob_censo_2017", "aglomeracion_pob_2017", "mancha_km2",
                "sincep_pob_2025", "sincep_jerarquia", "sincep_rango",
                "estado_seleccion", "lon", "lat"]
    cols_uni = [c for c in cols_uni if c in uni.columns]
    hoja_uni = uni[cols_uni].sort_values("centro_poblado")

    # --- 4. Las ciudades que el estudio procesa ---
    sel = uni[uni.ciudad_estudio.notna()].copy() if "ciudad_estudio" in uni else uni.iloc[:0]
    hoja_sel = sel[[c for c in cols_uni + ["ciudad_estudio"]
                    if c in sel.columns]].sort_values("centro_poblado")

    # --- 5. Resumen por departamento ---
    res = (ama.groupby("departamento")
           .agg(ccpp=("codigo_ccpp_10", "size"),
                poblacion_2017=("pob_total", "sum"),
                selva_baja=("subregion_selva", lambda s: (s == "Selva Baja").sum()),
                selva_alta=("subregion_selva", lambda s: (s == "Selva Alta").sum()))
           .reset_index().sort_values("poblacion_2017", ascending=False))

    leeme = pd.DataFrame({
        "campo": [
            "Para que es este fichero",
            "Como cruzar con los registros de INEI",
            "Hoja 'CCPP_Amazonia_INEI'",
            "Hoja 'Distritos_amazonicos'",
            "Hoja 'Universo_estudio'",
            "Hoja 'Ciudades_procesadas'",
            "Hoja 'Resumen_departamento'",
            "Definicion de Amazonia - INEI",
            "Definicion de Amazonia - GEOPERU",
            "Por que no coinciden",
            "Advertencia sobre los codigos",
            "Advertencia sobre el ano",
            "Fuente del censo",
            "Fuente del poligono",
        ],
        "detalle": [
            "Solicitar a INEI los datos de la encuesta 2025 para los centros "
            "poblados amazonicos del estudio de islas de calor urbanas.",
            "Por 'codigo_ccpp_10' = ubigeo (6 digitos) + codigo de centro "
            "poblado (4 digitos). Para encuestas muestreadas por conglomerado, "
            "usar 'ubigeo' de la hoja de distritos.",
            f"{len(hoja_ama)} centros poblados que INEI clasifica en region "
            "natural Omagua o Rupa Rupa, con poblacion y vivienda del Censo 2017.",
            f"{len(dis)} distritos que contienen al menos un centro poblado "
            "amazonico. Es la unidad por la que INEI suele muestrear.",
            f"{len(hoja_uni)} ciudades, villas y pueblos (categoria IGN) dentro "
            "del poligono de region natural Selva: el universo del estudio.",
            f"{len(hoja_sel)} ciudades con serie termica procesada 1985-2026.",
            "Totales por departamento, para dimensionar la solicitud.",
            "Region natural de Pulgar Vidal del Directorio Nacional de Centros "
            "Poblados 2017: Omagua = Selva Baja, Rupa Rupa = Selva Alta. "
            "Asignada por INEI centro poblado a centro poblado.",
            "El punto del centro poblado cae dentro del poligono de la region "
            "natural Selva (GEOPERU, REG0305, campo REG_DESC). Es la que usa el "
            "estudio, por ser un poligono y reproducible.",
            "Son criterios distintos: uno es una etiqueta por centro poblado y "
            "el otro una pertenencia geometrica. Para PEDIRLE datos a INEI "
            "conviene la suya; para el analisis espacial, el poligono.",
            "Los codigos van en TEXTO. Si Excel los convierte a numero se pierde "
            "el cero inicial (Amazonas 01, Ancash 02) y dejan de cruzar.",
            "La poblacion es del Censo 2017, el ultimo censo. No es poblacion "
            "2025: la columna 'sincep_pob_2025' del universo es una ESTIMACION "
            "del Sistema Nacional de Centros Poblados, no un dato censal.",
            "INEI, Directorio Nacional de Centros Poblados, Censos Nacionales "
            "2017. Extraidos de los 4 volumenes en PDF: 94 920 de 94 922 "
            "centros poblados, 0 codigos duplicados, desviacion de poblacion "
            "frente al total distrital 0,0008 %.",
            "GEOPERU / MINAM, regiones naturales del Peru (REG0305).",
        ]})

    with pd.ExcelWriter(SALIDA, engine="openpyxl") as w:
        leeme.to_excel(w, sheet_name="LEEME", index=False)
        hoja_ama.to_excel(w, sheet_name="CCPP_Amazonia_INEI", index=False)
        dis.to_excel(w, sheet_name="Distritos_amazonicos", index=False)
        hoja_uni.to_excel(w, sheet_name="Universo_estudio", index=False)
        hoja_sel.to_excel(w, sheet_name="Ciudades_procesadas", index=False)
        res.to_excel(w, sheet_name="Resumen_departamento", index=False)
        for nom, anchos in (("LEEME", [34, 95]),):
            hoja = w.sheets[nom]
            for i, a in enumerate(anchos):
                hoja.column_dimensions[chr(65 + i)].width = a
        for nom in ("CCPP_Amazonia_INEI", "Distritos_amazonicos",
                    "Universo_estudio", "Ciudades_procesadas"):
            hoja = w.sheets[nom]
            hoja.freeze_panes = "A2"
            hoja.column_dimensions["A"].width = 15
            hoja.column_dimensions["D"].width = 28

    print(f"{SALIDA}\n")
    print(f"  CCPP amazonicos (criterio INEI) : {len(hoja_ama):6}")
    print(f"  distritos implicados            : {len(dis):6}")
    print(f"  universo del estudio            : {len(hoja_uni):6}")
    print(f"  ciudades procesadas             : {len(hoja_sel):6}")
    print(f"  poblacion amazonica 2017        : {hoja_ama.pob_total.sum():,}"
          .replace(",", " "))
    print("\n  por departamento:")
    for _, r in res.iterrows():
        print(f"    {r.departamento:16} {r.ccpp:6} CCPP · "
              f"{r.poblacion_2017:9,} hab".replace(",", " "))

    with open(os.path.join(os.path.dirname(SALIDA), "FUENTES.json"), "w",
              encoding="utf-8") as f:
        json.dump({
            "salida": os.path.basename(SALIDA),
            "censo": "INEI, Directorio Nacional de Centros Poblados 2017",
            "poligono": "GEOPERU/MINAM regiones naturales REG0305",
            "definicion_inei": "region_natural_pv in (Omagua, Rupa Rupa)",
            "definicion_geoperu": "punto dentro del poligono REG_DESC='Selva'",
            "ccpp_amazonicos": int(len(hoja_ama)),
            "distritos": int(len(dis)),
            "poblacion_2017": int(hoja_ama.pob_total.sum()),
        }, f, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
