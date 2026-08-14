# SUHI Amazonía — Islas de calor urbanas superficiales en ciudades amazónicas del Perú

Cadena de procesamiento sobre **Google Earth Engine** para cuantificar la **isla de calor
urbana superficial (SUHI)** y el **estrés térmico (UTFVI)**, de **día y de noche**, en las
ciudades amazónicas peruanas.

**Alcance:** 15 ciudades · 15 295 km² · 41 años (1985–2025) · ~1,5 millones de habitantes ·
7 sensores térmicos.

> Este repositorio contiene **solo el código y la metodología**. Los productos ráster y
> las series se generan localmente (ver *Configuración*).

## Principio de diseño

Earth Engine actúa como **motor de cómputo**, no como catálogo de descarga: la cadena
científica completa —filtrado de escenas, enmascarado por calidad, escalado radiométrico,
composición temporal, cálculo de SUHI y UTFVI— se ejecuta server-side y solo se descargan
los productos ya recortados al área de interés. Eso evita almacenar terabytes de escenas
crudas (una escena Landsat cubre 185×180 km; el área urbana ocupa una fracción mínima).

## Sensores integrados

| Fase | Sensor | Resolución | Periodo |
|---|---|---|---|
| Día | Landsat 5/7/8/9 C2 L2 | 30 m | 1985– |
| Día y noche | MODIS Terra/Aqua (MOD/MYD11A1) | 1 km | 2000– |
| Día y noche | VIIRS (VNP21A1D/N) | 1 km | 2012– |
| Noche | ECOSTRESS (L2T_LSTE, vía LP DAAC) | 70 m | 2018– |
| Noche | ASTER (AST_08, vía LP DAAC) | 90 m | 2000– |

Cobertura del suelo: **Dynamic World** (10 m, 2016–) y **MapBiomas Perú C3** (30 m,
1985–2024) para el tramo histórico.

## Definición del SUHI

`SUHI_expansion = mediana(LST | impermeable_t) − mediana(LST | bosque_ref_fijo)`

El numerador es la **superficie impermeable** del año (sin rellenar huecos), no el
polígono urbano relleno: usar el polígono relleno subestima el contraste ~0,9–1,5 °C. La
referencia es bosque amazónico estable, con exclusiones de agua, cultivo, minería, anillo
de transición, banda altitudinal y pendiente. Detalle completo en
[`METODOLOGIA_GEE_variante.md`](METODOLOGIA_GEE_variante.md).

## Configuración

Requiere Python 3.11+, `earthengine-api`, `rasterio`, `numpy`, `scipy`, `matplotlib`.

```bash
export GEE_PROJECT=<tu-proyecto-de-earth-engine>
export SUHI_INTERIM_DIR=<ruta a los AOI: <ciudad>/aoi_fijo.gpkg>
export SUHI_OUTPUT_DIR=<ruta de salida de los productos>
# Solo para los productos nocturnos finos (LP DAAC):
export EARTHDATA_USERNAME=<usuario>   # o usar ~/.netrc
export EARTHDATA_PASSWORD=<clave>
```

Ninguna credencial está versionada en este repositorio.

## Uso

```bash
# Fase 1 — LST base, máscaras, SUHI y UTFVI por ciudad
python run_pilot_iquitos.py --ciudad iquitos
python run_todas_ciudades.py                      # las 15 ciudades

# Series día/noche multisensor (MODIS, VIIRS, inventario de trazabilidad)
python run_todas_ciudades_daynight.py

# Productos nocturnos finos (descarga LP DAAC + compuesto robusto)
python run_ecostress_lpdaac.py --city iquitos
python run_ecostress_producto_noche.py --city iquitos
python run_aster_producto_noche.py --city iquitos

# Series históricas separadas y reportes
python build_mapbiomas_series.py --ciudad iquitos     # 1985–2024
python rebuild_dw_series_local.py --ciudad iquitos    # 2016–2025
python rebuild_hibrido_local.py --todas
python run_series_reportes.py

# Síntesis multi-ciudad
python build_resumen_daynight_multiciudad.py
```

## Optimizaciones de escalabilidad

El código está escrito contra los límites reales de la plataforma:

- Enmascarado **antes** de reducir y `tileScale` alto, para sortear
  `User memory limit exceeded` en los cálculos a 10 m.
- Evaluación **serializada con reintento exponencial** frente a
  `Too many concurrent aggregations` (429).
- **Teselado automático y mosaicado local** con `rasterio` en las descargas grandes,
  evitando Google Drive y su cuota.
- Máscaras fijas del periodo **calculadas una sola vez** y reutilizadas en los 41 años.
- Referencia de bosque a 30 m en vez de 10 m (~9× más ligera, sin efecto en el
  estadístico zonal).
- **Chequeo previo de soporte** en la grilla del sensor antes de iterar décadas de años.
- **Recomputación local** de las series desde los rásters ya descargados, sin volver a la
  nube.
- Orquestadores **reanudables e idempotentes**.

## Documentación

- [`METODOLOGIA_GEE_variante.md`](METODOLOGIA_GEE_variante.md) — metodología completa
  (fuentes, máscaras, control de calidad, análisis día/noche, referencias).
- [`METODOLOGIA_LST_FINA_multiestrategia.md`](METODOLOGIA_LST_FINA_multiestrategia.md) —
  subproyecto de LST fina (≤100 m) día/noche y su benchmark.
- [`ANALISIS_LST_FINA_bitacora.md`](ANALISIS_LST_FINA_bitacora.md) — bitácora de análisis
  y hallazgos.

## Licencia

Pendiente de definir por la institución responsable.
