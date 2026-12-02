# -*- coding: utf-8 -*-
"""Universo de ciudades y pueblos amazonicos del Peru.

DEFINICION (fijada 2026-11-17, sustituye al criterio C1 en prosa)
----------------------------------------------------------------
Es ciudad o pueblo amazonico, para este estudio, el centro poblado cuyo punto
cae dentro de una de estas dos ecorregiones del mapa oficial del MINAM:

  - "Bosque Tropical Amazonico"  -> Selva Baja
  - "Selva Alta (Yungas)"        -> Selva Alta

Las dos pertenecen al Dominio Amazonico en esa misma fuente.

Es un criterio de POLIGONO, no de altitud, y eso resuelve a proposito la
ambiguedad del C1 anterior, que fijaba bandas de 400 y 1000 m sin decir sobre
que superficie se median (casco urbano, mediana del AOI o bosque de
referencia): medida sobre el AOI, La Merced daba 1464 m y quedaba fuera de su
propio criterio mientras se contaba dentro de las doce. Un poligono no tiene
esa ambiguedad.

La condicion de "ciudad o pueblo" NO la pone un umbral de poblacion inventado
aqui, sino la categoria que el propio IGN asigna a cada centro poblado
(CAT_POBLAD): CIUDAD, VILLA o PUEBLO. El umbral poblacional C2 del protocolo se
sigue reportando aparte cuando la capa trae poblacion.

FUENTES OFICIALES
-----------------
1. Ecorregiones (sobre la que se hace el filtro):
   MINAM, "Ecorregiones del Peru", capa TEM_BIOLO_ECORREGIONES_FINAL, 11
   ecorregiones continentales y marinas, EPSG:32718. Base biogeografica de
   Brack (1976, 1986), la misma que el MINAM declara en la memoria descriptiva
   del Mapa Nacional de Ecosistemas del Peru (2019).
   Geoservidor MINAM, N53_ECORREGIONES.zip
   https://geoservidor.minam.gob.pe/recursos/intercambio-de-datos/
2. Centros poblados (el universo que se filtra):
   IGN, "Centros Poblados" a escala 1:100 000, capa CCPP_IGN100K, 136 587
   puntos, EPSG:4326, campos NOM_POBLAD, CAT_POBLAD, CATEGORIA, DEP/PROV/DIST.
   Plataforma Nacional de Datos Abiertos, CCPP_0.zip
   https://www.datosabiertos.gob.pe/dataset/dataset-centros-poblados
3. Limite amazonico (comprobacion cruzada, NO filtro):
   MINAM, Direccion General de Ordenamiento Territorial, "Propuesta Tecnica de
   Limites Amazonicos", LIMITE-AMAZONICO.zip del mismo geoservidor.

FUENTE DESCARTADA, y por que
----------------------------
La capa geonode:centro_poblado de sdmr.inei.gob.pe trae POBCENSADA, que seria
ideal, pero solo cubre 5964 puntos de cinco departamentos andinos (Apurimac,
Ayacucho, Cusco, Huancavelica y Junin): es un subconjunto, no el padron
nacional, y con ella el universo saldria truncado. El control esta en
comprueba_cobertura_nacional() y aborta la ejecucion si se intenta.

SALIDAS
-------
  universo_ciudades_ecorregion.csv   todo centro poblado de las dos
                                     ecorregiones, con su categoria oficial
  universo_ciudades_y_pueblos.csv    solo CIUDAD / VILLA / PUEBLO
  universo_ciudades_resumen.csv      recuento por ecorregion y categoria
  universo_ciudades_las15.csv        en que ecorregion cae cada una de las 15
  fig_universo_ciudades.{png,tif}    mapa

Uso:
  python build_universo_ciudades.py --ecorregiones <zip|shp>
                                    --centros <zip|shp>
                                    [--limite-amazonico <zip|shp>]
                                    [--salida <dir>]
"""
import argparse
import os
import sys
import unicodedata
import zipfile

import geopandas as gpd
import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt                              # noqa: E402
from matplotlib.lines import Line2D                          # noqa: E402

# --------------------------------------------------------------- definicion
ECO_OBJETIVO = {"Bosque Tropical Amazonico": "Selva Baja",
                "Selva Alta (Yungas)": "Selva Alta"}

# Categorias del IGN que son ciudad o pueblo propiamente dicho. El resto de
# valores de CAT_POBLAD son unidades menores (caserio, anexo, comunidad,
# cooperativa, unidad agropecuaria...) o etiquetas intraurbanas (urbanizacion,
# pueblo joven, AA.HH., conjunto habitacional) que no son asentamientos
# independientes y que duplicarian ciudades ya contadas.
CAT_CIUDAD_PUEBLO = ["CIUDAD", "VILLA", "PUEBLO"]

# Las 15 del estudio, para localizarlas dentro del universo. Coordenadas
# aproximadas del casco urbano, solo para este emparejamiento espacial.
LAS_15 = {
    "Iquitos": (-73.2538, -3.7491), "Pucallpa": (-74.5539, -8.3791),
    "Yurimaguas": (-76.0870, -5.9000), "Puerto Maldonado": (-69.1891, -12.5933),
    "Jaen": (-78.8083, -5.7083), "Bagua Grande": (-78.4417, -5.7556),
    "La Merced": (-75.3389, -11.0583), "Rioja": (-77.1639, -6.0583),
    "Tarapoto": (-76.3719, -6.4869), "Moyobamba": (-76.9722, -6.0342),
    "Nueva Cajamarca": (-77.3083, -5.9417), "Satipo": (-74.6389, -11.2528),
    "Tocache": (-76.5139, -8.1844), "Tingo Maria": (-75.9958, -9.2944),
    "Chachapoyas": (-77.8694, -6.2319),
}

# Desplazamiento de la etiqueta de cada una de las 15, en puntos. El noroeste
# amontona siete ciudades en dos grados de latitud y sin esto se solapan.
DESPLAZA = {
    "Jaen": (-30, 17), "Bagua Grande": (-26, -3),
    "Chachapoyas": (-30, -20), "Rioja": (27, 17),
    "Nueva Cajamarca": (9, 32), "Moyobamba": (36, 2),
    "Yurimaguas": (34, 13), "Tarapoto": (16, -11),
    "Tocache": (-13, 0), "Tingo Maria": (14, -4),
    "La Merced": (-14, 5), "Satipo": (14, -5),
    "Pucallpa": (12, 4), "Iquitos": (12, 4),
    "Puerto Maldonado": (11, -7),
}

DEP_AMAZONICOS = {"loreto", "ucayali", "san martin", "amazonas",
                  "madre de dios", "huanuco", "junin", "pasco", "cusco",
                  "puno", "ayacucho", "cajamarca"}


def normaliza(s):
    """Minusculas sin acentos, para comparar nombres con holgura."""
    s = unicodedata.normalize("NFKD", str(s))
    return "".join(c for c in s if not unicodedata.combining(c)).strip().lower()


def abre_vector(ruta, pista=None):
    """Lee un .shp, o el .shp que haya dentro de un .zip."""
    if ruta.lower().endswith(".zip"):
        with zipfile.ZipFile(ruta) as z:
            shps = [n for n in z.namelist() if n.lower().endswith(".shp")]
        if not shps:
            raise SystemExit(f"{ruta}: el zip no contiene ningun .shp")
        if pista:
            shps.sort(key=lambda n: pista.lower() not in n.lower())
        return gpd.read_file(f"zip://{ruta}!{shps[0]}", engine="pyogrio")
    return gpd.read_file(ruta, engine="pyogrio")


def busca_campo(gdf, candidatos):
    cols = {normaliza(c): c for c in gdf.columns}
    for c in candidatos:
        if normaliza(c) in cols:
            return cols[normaliza(c)]
    return None


def exige_campo(gdf, candidatos, que):
    c = busca_campo(gdf, candidatos)
    if c is None:
        raise SystemExit(f"No encuentro el campo de {que}. Probe {candidatos}. "
                         f"La capa trae: {list(gdf.columns)}")
    return c


def comprueba_cobertura_nacional(pts, campo_dep):
    """Rechaza una capa de centros poblados que sea un subconjunto regional."""
    deps = {normaliza(d) for d in pts[campo_dep].dropna().unique()}
    faltan = sorted(DEP_AMAZONICOS - deps)
    print(f"  departamentos en la capa: {len(deps)}")
    if len(deps) < 20 or faltan:
        raise SystemExit(
            "\nLa capa de centros poblados NO es nacional y el universo "
            f"saldria incompleto.\n  departamentos presentes: {len(deps)}\n"
            f"  faltan departamentos amazonicos: {faltan}\n"
            "  Ver la cabecera del script, FUENTE DESCARTADA.")
    print("  cobertura nacional: OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ecorregiones", required=True)
    ap.add_argument("--centros", required=True)
    ap.add_argument("--limite-amazonico", default=None)
    ap.add_argument("--salida", default=".")
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)

    # -------------------------------------------------- 1. ecorregiones MINAM
    print("1. Ecorregiones (MINAM) — la capa sobre la que se hace el filtro")
    eco = abre_vector(a.ecorregiones, "ECORREGIONES")
    campo_eco = exige_campo(eco, ["ecorregion", "ECORREGIO", "DENOMINA"],
                            "ecorregion")
    print(f"   {len(eco)} rasgos · CRS {eco.crs} · campo '{campo_eco}'")

    objetivo = {normaliza(k): v for k, v in ECO_OBJETIVO.items()}
    eco["_norm"] = eco[campo_eco].map(normaliza)
    sel = eco[eco["_norm"].isin(objetivo)].copy()
    if sel.empty:
        raise SystemExit(f"Ninguna ecorregion coincide con {list(ECO_OBJETIVO)}."
                         f" Disponibles: {sorted(eco[campo_eco].unique())}")
    sel["region_natural"] = sel["_norm"].map(objetivo)
    for r, g in sel.groupby("region_natural"):
        km2 = g.to_crs(32718).area.sum() / 1e6
        print(f"   {r:11} {len(g):2} poligono(s) · {km2:11,.0f} km2")

    # ------------------------------------------------- 2. centros poblados
    print("\n2. Centros poblados (IGN) — el universo que se filtra")
    pts = abre_vector(a.centros, "CCPP")
    campo_nom = exige_campo(pts, ["NOM_POBLAD", "NOMCCPP", "NOMBRE"], "nombre")
    campo_dep = exige_campo(pts, ["DEP", "NOMDEP", "DEPARTAMENTO"],
                            "departamento")
    campo_cat = busca_campo(pts, ["CAT_POBLAD", "CATEGORIA_POBLADO"])
    campo_cat2 = busca_campo(pts, ["CATEGORIA"])
    campo_pob = busca_campo(pts, ["POBCENSADA", "POBLACION", "POB_TOTAL"])
    print(f"   {len(pts)} puntos · CRS {pts.crs}")
    print(f"   nombre='{campo_nom}' dep='{campo_dep}' cat='{campo_cat}' "
          f"cat2='{campo_cat2}' pob='{campo_pob}'")
    comprueba_cobertura_nacional(pts, campo_dep)
    if campo_cat is None:
        raise SystemExit("La capa no trae categoria de centro poblado "
                         "(CAT_POBLAD): no puedo distinguir ciudad de caserio.")
    if campo_pob is None:
        print("   aviso: la capa no trae poblacion; el universo se define por "
              "la categoria oficial del IGN y el umbral C2 se reporta aparte.")

    # ------------------------------------------------- 3. interseccion
    print("\n3. Interseccion espacial")
    crs = sel.crs
    pts_p = pts.to_crs(crs)
    j = gpd.sjoin(pts_p, sel[["region_natural", "geometry"]],
                  how="inner", predicate="within")
    print(f"   {len(j)} centros poblados dentro de Selva Alta o Selva Baja "
          f"({100 * len(j) / len(pts):.1f} % del padron nacional)")
    for r, g in j.groupby("region_natural"):
        print(f"   {r:11} {len(g):6}")

    if a.limite_amazonico:
        lim = abre_vector(a.limite_amazonico, "Limite").to_crs(crs)
        jl = gpd.sjoin(pts_p, lim[["geometry"]], how="inner",
                       predicate="within")
        ambos = len(set(j.index) & set(jl.index))
        print(f"\n   Comprobacion cruzada — limite amazonico de la DGOT-MINAM:")
        print(f"   {len(jl)} puntos dentro del limite · {ambos} tambien en las "
              f"dos ecorregiones ({100 * ambos / max(1, len(j)):.1f} % de las "
              f"ecorregiones, {100 * ambos / max(1, len(jl)):.1f} % del limite)")

    # ------------------------------------------------- 4. tablas
    out = j.copy()
    ren = {campo_nom: "centro_poblado", campo_dep: "departamento",
           campo_cat: "categoria_ign"}
    if campo_cat2:
        ren[campo_cat2] = "jerarquia_ign"
    if campo_pob:
        ren[campo_pob] = "poblacion"
    out = out.rename(columns=ren)
    g4326 = out.to_crs(4326)
    out["lon"], out["lat"] = g4326.geometry.x, g4326.geometry.y

    llevar = ["centro_poblado", "departamento", "region_natural",
              "categoria_ign"]
    for c in ("jerarquia_ign", "poblacion"):
        if c in out.columns:
            llevar.append(c)
    for c in ("PROV", "DIST", "UBIGEO", "NOMPROV", "NOMDIST"):
        if c in out.columns:
            llevar.append(c)
    llevar += ["lon", "lat"]

    tabla = out[llevar].copy()
    tabla["_cat"] = tabla["categoria_ign"].map(normaliza)
    objetivo_cat = [normaliza(c) for c in CAT_CIUDAD_PUEBLO]
    tabla["es_ciudad_o_pueblo"] = tabla["_cat"].isin(objetivo_cat)

    orden_cat = {normaliza(c): i for i, c in enumerate(CAT_CIUDAD_PUEBLO)}
    tabla = tabla.sort_values(
        ["es_ciudad_o_pueblo", "_cat", "centro_poblado"],
        ascending=[False, True, True],
        key=lambda s: s.map(orden_cat) if s.name == "_cat" else s)
    tabla = tabla.drop(columns="_cat").reset_index(drop=True)

    fp = os.path.join(a.salida, "universo_ciudades_ecorregion.csv")
    tabla.to_csv(fp, index=False, encoding="utf-8")
    print(f"\n4. {fp}  ({len(tabla)} filas)")

    cp = tabla[tabla["es_ciudad_o_pueblo"]].drop(
        columns="es_ciudad_o_pueblo").reset_index(drop=True)
    fp = os.path.join(a.salida, "universo_ciudades_y_pueblos.csv")
    cp.to_csv(fp, index=False, encoding="utf-8")
    print(f"   {fp}  ({len(cp)} ciudades, villas y pueblos)")

    res = (tabla.assign(n=1).groupby(["region_natural", "categoria_ign"])
           .agg(centros=("n", "sum")).reset_index()
           .sort_values(["region_natural", "centros"], ascending=[True, False]))
    fp = os.path.join(a.salida, "universo_ciudades_resumen.csv")
    res.to_csv(fp, index=False, encoding="utf-8")
    print(f"   {fp}\n")
    print("   Ciudades, villas y pueblos por ecorregion:")
    piv = (cp.assign(n=1).pivot_table(index="categoria_ign",
                                      columns="region_natural", values="n",
                                      aggfunc="sum", fill_value=0))
    print(piv.to_string())
    print("\n   Por departamento:")
    pd2 = (cp.assign(n=1).pivot_table(index="departamento",
                                      columns="region_natural", values="n",
                                      aggfunc="sum", fill_value=0)
           .sort_values(list(piv.columns), ascending=False))
    print(pd2.to_string())

    # ------------------------------------------------- 5. donde caen las 15
    g15 = gpd.GeoDataFrame(
        {"ciudad": list(LAS_15)},
        geometry=gpd.points_from_xy([v[0] for v in LAS_15.values()],
                                    [v[1] for v in LAS_15.values()]),
        crs=4326).to_crs(crs)
    todas = gpd.sjoin(g15, eco[[campo_eco, "geometry"]], how="left",
                      predicate="within")
    todas = todas.rename(columns={campo_eco: "ecorregion_oficial"})
    todas["veredicto"] = todas["ecorregion_oficial"].map(
        lambda v: ECO_OBJETIVO.get(str(v), "FUERA de Selva Alta/Baja"))
    fp = os.path.join(a.salida, "universo_ciudades_las15.csv")
    cols15 = ["ciudad", "ecorregion_oficial", "veredicto"]
    todas[cols15].to_csv(fp, index=False, encoding="utf-8")
    print(f"\n5. Las 15 del estudio -> {fp}")
    print(todas[cols15].to_string(index=False))

    # ------------------------------------------------- 6. mapa
    print("\n6. Mapa")
    figura(sel, tabla, todas, eco, campo_eco, a.salida)
    return 0


def figura(sel, tabla, j15, eco, campo_eco, salida):
    sel4 = sel.to_crs(4326)
    eco4 = eco.to_crs(4326)
    cont = eco4[~eco4[campo_eco].map(normaliza).str.startswith("mar ")]

    fig, ax = plt.subplots(figsize=(8.2, 9.8))
    cont.plot(ax=ax, color="#f4f4f4", edgecolor="#dddddd", linewidth=0.3,
              zorder=0)

    COL = {"Selva Baja": "#1b7837", "Selva Alta": "#9ed16b"}
    for r in ("Selva Baja", "Selva Alta"):
        g = sel4[sel4["region_natural"] == r]
        if not g.empty:
            g.plot(ax=ax, color=COL[r], alpha=0.60, edgecolor="#4d4d4d",
                   linewidth=0.3, zorder=2)

    menores = tabla[~tabla["es_ciudad_o_pueblo"]]
    ax.scatter(menores["lon"], menores["lat"], s=0.45, c="#5a5a5a",
               linewidths=0, alpha=0.30, zorder=3)

    cp = tabla[tabla["es_ciudad_o_pueblo"]]
    estilo = {"CIUDAD": (30, "#08306b", 1.0), "VILLA": (12, "#2171b5", .95),
              "PUEBLO": (5.0, "#6baed6", .9)}
    for cat, (ms, cl, al) in estilo.items():
        q = cp[cp["categoria_ign"].map(normaliza) == normaliza(cat)]
        if not q.empty:
            ax.scatter(q["lon"], q["lat"], s=ms, c=cl, linewidths=0.15,
                       edgecolors="white", alpha=al, zorder=4)

    j15 = j15.to_crs(4326)
    ax.scatter(j15.geometry.x, j15.geometry.y, s=66, facecolors="none",
               edgecolors="#d73027", linewidths=1.6, zorder=6)
    for _, r in j15.iterrows():
        dx, dy = DESPLAZA.get(r["ciudad"], (7, 4))
        largo = (dx ** 2 + dy ** 2) ** 0.5 > 26
        ax.annotate(
            r["ciudad"], (r.geometry.x, r.geometry.y),
            xytext=(dx, dy), textcoords="offset points", fontsize=6.9,
            color="#a50f15", zorder=7,
            ha="right" if dx < 0 else "left",
            va="center",
            arrowprops=dict(arrowstyle="-", color="#d73027", lw=0.5,
                            shrinkA=0, shrinkB=5.5, alpha=.8)
            if largo else None)

    ax.set_xlabel("longitud (°)", fontsize=8)
    ax.set_ylabel("latitud (°)", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.set_title("Universo de ciudades y pueblos amazónicos del Perú\n"
                 "centros poblados dentro de Selva Baja y Selva Alta",
                 fontsize=11, pad=10)

    leyenda = [
        plt.Rectangle((0, 0), 1, 1, fc=COL["Selva Baja"], alpha=.60,
                      label="Selva Baja — Bosque Tropical Amazónico"),
        plt.Rectangle((0, 0), 1, 1, fc=COL["Selva Alta"], alpha=.60,
                      label="Selva Alta — Yungas"),
        Line2D([], [], marker="o", ls="", mfc="#08306b", mec="white", mew=.4,
               ms=5.6, label="ciudad (categoría IGN)"),
        Line2D([], [], marker="o", ls="", mfc="#2171b5", mec="white", mew=.4,
               ms=3.6, label="villa"),
        Line2D([], [], marker="o", ls="", mfc="#6baed6", mec="white", mew=.3,
               ms=2.4, label="pueblo"),
        Line2D([], [], marker="o", ls="", mfc="#5a5a5a", mec="none", ms=1.1,
               label="otros centros poblados"),
        Line2D([], [], marker="o", ls="", mfc="none", mec="#d73027", mew=1.6,
               ms=7.6, label="las 15 del estudio"),
    ]
    ax.legend(handles=leyenda, loc="lower left", fontsize=7, frameon=True,
              framealpha=.95, edgecolor="#cccccc")
    ax.set_aspect("equal")

    fuente = ("Filtro: MINAM, Ecorregiones del Perú (base biogeográfica de "
              "Brack 1976, 1986), capa TEM_BIOLO_ECORREGIONES_FINAL.\n"
              "Centros poblados y su categoría: IGN, CCPP_IGN100K (1:100 000), "
              "Plataforma Nacional de Datos Abiertos.")
    fig.text(0.015, 0.012, fuente, fontsize=6.1, color="#555555", va="bottom")
    fig.tight_layout(rect=(0, 0.04, 1, 1))

    png = os.path.join(salida, "fig_universo_ciudades.png")
    tif = os.path.join(salida, "fig_universo_ciudades.tif")
    fig.savefig(png, dpi=200, facecolor="white", bbox_inches="tight")
    fig.savefig(tif, dpi=300, facecolor="white", bbox_inches="tight",
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
    for f in (png, tif):
        print(f"   {f}  ({os.path.getsize(f) / 1e6:.2f} MB)")


if __name__ == "__main__":
    sys.exit(main())
