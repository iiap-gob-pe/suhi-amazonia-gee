"""Mascaras anuales del periodo HISTORICO (1985-2015) desde MapBiomas Peru C4.

Dynamic World solo existe desde 2015-06-27, asi que para el historico L5/L7 la
mascara urbana anual (urbano_t) y el label de cobertura se derivan de MapBiomas
Peru Coleccion 4 (asset unico con una banda classification_<ano> por ano,
1985-2025, 30 m). La clase 24 es infraestructura urbana; la 3, bosque de tierra
firme. La 24 NO se renumero entre la C3 y la C4 (ver config.MB_NAMES).

Decisiones metodologicas (coherentes con v4.6):
  - urbano_t historico = clase 24 del ano t. La limpieza morfologica se hace
    LOCAL (postproc.clean_urban_file), igual que con DW.
  - Las mascaras FIJAS del periodo (urbano_max panel y bosque_ref_fijo) siguen
    siendo las derivadas de DW 2016-2025: el panel es por definicion un conjunto
    fijo de pixeles para toda la serie, y el bosque de referencia estable
    2016-2025 fue bosque tambien en 1985-2015 (la deforestacion amazonica es
    esencialmente unidireccional). Asi los metodos A/C "panel" y la referencia
    son comparables a lo largo de TODA la serie 1985-2025.
  - El salto de fuente de mascara (MapBiomas -> DW) en 2016 afecta solo a los
    metodos "expansion"; para cuantificar el offset se descarga tambien el label
    MapBiomas de los anos modernos (<= 2025).
"""

from __future__ import annotations

import ee

import config


def mb_image() -> ee.Image:
    return ee.Image(config.COL_MAPBIOMAS)


def available(year: int) -> bool:
    return config.MAPBIOMAS_YEAR_START <= year <= config.MAPBIOMAS_YEAR_END


def mb_label(aoi: ee.Geometry, year: int) -> ee.Image:
    """Label de cobertura MapBiomas del ano (byte), recortado al AOI."""
    if not available(year):
        raise ValueError(f"MapBiomas Peru C4 no cubre el ano {year} "
                         f"({config.MAPBIOMAS_YEAR_START}-{config.MAPBIOMAS_YEAR_END})")
    return (mb_image().select(f"classification_{year}")
            .rename("mb_label").toByte().clip(aoi))


def urbano_t_mask(aoi: ee.Geometry, year: int) -> ee.Image:
    """Mascara urbana CRUDA del ano t: clase 24 (infraestructura urbana).

    Como con DW, aqui se entrega la binaria base; la limpieza morfologica
    (apertura, relleno de huecos, descarte de motas) es local con scipy.
    """
    return (mb_label(aoi, year).eq(config.MB_URBAN_CLASS)
            .rename("urbano").selfMask())


def forest_mask(aoi: ee.Geometry, year: int) -> ee.Image:
    """Bosque de tierra firme del ano t (clase 3; excluye bosque inundable 6).

    No se usa como referencia SUHI (esa es bosque_ref_fijo de DW), pero se
    expone para verificaciones de estabilidad del bosque historico.
    """
    return (mb_label(aoi, year).eq(config.MB_FOREST_CLASS)
            .rename("bosque").selfMask())
