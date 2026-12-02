# -*- coding: utf-8 -*-
"""Descarga a la carpeta de datos todo documento que se cita en el proyecto.

La regla del proyecto es que nada se cita sin tenerlo bajado: si una norma o un
articulo sostiene un umbral, su PDF tiene que estar en `data/fuentes/` para que
cualquiera pueda comprobar la cita sin depender de que el portal siga en pie.

Este script es idempotente: lo que ya esta descargado y pesa lo esperado no se
vuelve a pedir. Escribe ademas un manifiesto con la URL, el tamano y el hash de
cada fichero, y con que umbral sostiene cada uno.

Uso:
  python baja_fuentes_citadas.py [--salida <dir>] [--forzar]
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys

import requests

# Un agente generico: identifica al cliente sin filtrar datos del usuario.
UA = "Mozilla/5.0 (compatible; research-data-client)"

DATA = os.environ.get(
    "SUHI_DATA_DIR",
    r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee\data")

# (subcarpeta, nombre, url, para_que)
DOCS = [
    ("normativa", "Ley_27795_demarcacion_territorial.pdf",
     "https://www.minam.gob.pe/wp-content/uploads/2017/04/Ley-N%C2%B0-27795.pdf",
     "Ley de Demarcacion y Organizacion Territorial; es la ley que el "
     "D.S. 019-2003-PCM reglamenta (categorias de centro poblado, C2)"),
    ("normativa", "DS_019-2003-PCM_reglamento_ley_27795.pdf",
     "https://faolex.fao.org/docs/pdf/per62152.pdf",
     "Art. 9: caserio 151-1000, pueblo 1001-2500, villa 2501-5000, ciudad "
     "5001-500000, metropoli >500001 (C2, §5.2)"),
    ("normativa", "DS_022-2016-VIVIENDA_RATDUS.pdf",
     "https://content.lpderecho.pe/wp-content/uploads/2022/11/"
     "DS-N%C2%BA-022-2016-VIVIENDA-RATDUS.pdf",
     "Art. 9 rangos del SINCEP; Art. 10 Cuadro 01 funcion de cada rango "
     "(centro dinamizador hasta el 7.o, secundario desde el 8.o); PDU desde "
     "5000 hab.; Art. 11.1 Iquitos y Pucallpa como Metropolis Regionales "
     "(C2, §5.4 y §5.5)"),
    ("minam", "Memoria_Mapa_Nacional_Ecosistemas_2019.pdf",
     "https://sinia.minam.gob.pe/sites/default/files/sinia/archivos/public/"
     "docs/memoria_mapa_ecosistemas.pdf",
     "Declara la base biogeografica de Brack (1976, 1986) del mapa oficial de "
     "ecosistemas; sostiene la eleccion de cartografia de C1"),
    # Open access en el editor. PMC devuelve 403 a un cliente automatico, asi
    # que se pide a nature.com, que es la version de registro.
    ("literatura", "Zhou_Rybski_Kropp_2017_city_size_SUHI.pdf",
     "https://www.nature.com/articles/s41598-017-04242-2.pdf",
     "Escalado del SUHI con el tamano de ciudad; apoyo conceptual de §5.3. "
     "Sci Rep 7:4791, doi 10.1038/s41598-017-04242-2"),
]

# Documentos que se citan y NO se pueden descargar, con el motivo. Se declaran
# para que la ausencia sea deliberada y no un olvido.
NO_DESCARGABLES = [
    {"cita": "Oke, T. R. (1973). City size and the urban heat island. "
             "Atmospheric Environment 7(8), 769-779.",
     "motivo": "de pago en el editor (Elsevier); no hay version abierta "
               "localizada. Se cita como apoyo conceptual en §5.3 y esta "
               "marcada 'por verificar'.",
     "doi": "10.1016/0004-6981(73)90140-6"},
    {"cita": "Brack Egg, A. (1986). Las ecorregiones del Peru.",
     "motivo": "publicacion impresa sin copia abierta localizada; su "
               "contenido llega al proyecto a traves de la memoria del Mapa "
               "Nacional de Ecosistemas del MINAM, que si esta descargada."},
]


def sha256(p, bloque=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for trozo in iter(lambda: f.read(bloque), b""):
            h.update(trozo)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=os.path.join(DATA, "fuentes"))
    ap.add_argument("--forzar", action="store_true")
    a = ap.parse_args()

    manifiesto = []
    for sub, nombre, url, para in DOCS:
        d = os.path.join(a.salida, sub)
        os.makedirs(d, exist_ok=True)
        fp = os.path.join(d, nombre)
        estado = "ya estaba"
        if a.forzar or not os.path.exists(fp) or os.path.getsize(fp) < 10000:
            try:
                r = requests.get(url, headers={"User-Agent": UA}, timeout=300)
                if r.status_code != 200 or len(r.content) < 10000:
                    estado = f"FALLO {r.status_code} ({len(r.content)} bytes)"
                    print(f"  {nombre:52} {estado}")
                    manifiesto.append({"archivo": os.path.join(sub, nombre),
                                       "url": url, "para_que": para,
                                       "estado": estado})
                    continue
                with open(fp, "wb") as f:
                    f.write(r.content)
                estado = "descargado"
            except Exception as e:                           # noqa: BLE001
                estado = f"ERROR {str(e)[:60]}"
                print(f"  {nombre:52} {estado}")
                manifiesto.append({"archivo": os.path.join(sub, nombre),
                                   "url": url, "para_que": para,
                                   "estado": estado})
                continue
        tam = os.path.getsize(fp)
        print(f"  {nombre:52} {estado:11} {tam / 1e6:6.2f} MB")
        manifiesto.append({
            "archivo": os.path.join(sub, nombre), "url": url,
            "para_que": para, "estado": estado, "bytes": tam,
            "sha256": sha256(fp)})

    # Lo que ya vive en la carpeta por otras vias, para que el manifiesto este
    # completo y no haya que recordarlo de memoria.
    for sub, nombre, origen, para in [
        ("", "geoperu_regiones_naturales.zip",
         "GEOPERU — Plataforma Nacional de Datos Georreferenciados (PCM/SGTD)",
         "capa peru_regiones_ (REG0305): el poligono que ejecuta C1"),
        ("", "ign_centros_poblados_CCPP_IGN100K.zip",
         "IGN via Plataforma Nacional de Datos Abiertos",
         "padron de 136 587 centros poblados: el universo que se filtra"),
        ("", "minam_ecorregiones_N53.zip", "Geoservidor MINAM",
         "ecorregiones de Brack: atributo descriptivo y particion Alta/Baja "
         "del mapa"),
        ("", "minam_dgot_limite_amazonico.zip", "Geoservidor MINAM — DGOT",
         "Propuesta Tecnica de Limites Amazonicos: comprobacion cruzada"),
        ("inei_directorio_ccpp_2017", "tomo1.pdf … tomo4.pdf",
         "INEI, Censos Nacionales 2017, Directorio Nacional de Centros "
         "Poblados, https://www.inei.gob.pe/media/MenuRecursivo/"
         "publicaciones_digitales/Est/Lib1541/",
         "poblacion censada por centro poblado: C2, y la region natural de "
         "Pulgar Vidal de cada uno"),
    ]:
        fp = os.path.join(a.salida, sub, nombre) if sub else \
            os.path.join(a.salida, nombre)
        hay = os.path.exists(fp) or (
            sub and os.path.isdir(os.path.join(a.salida, sub)))
        manifiesto.append({"archivo": os.path.join(sub, nombre),
                           "origen": origen, "para_que": para,
                           "estado": "presente" if hay else "FALTA"})
        if not hay:
            print(f"  FALTA: {nombre}")

    fp = os.path.join(a.salida, "FUENTES_CITADAS.json")
    with open(fp, "w", encoding="utf-8") as f:
        json.dump({"generado": dt.datetime.now().isoformat(timespec="seconds"),
                   "regla": "nada se cita en el proyecto sin tener aqui el "
                            "documento que lo sostiene",
                   "documentos": manifiesto,
                   "no_descargables": NO_DESCARGABLES}, f,
                  ensure_ascii=False, indent=2)
    print(f"\nmanifiesto -> {fp}")
    print(f"{len(manifiesto)} documentos · {len(NO_DESCARGABLES)} citados que "
          "no se pueden descargar (declarados en el manifiesto)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
