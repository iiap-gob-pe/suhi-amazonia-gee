# suhi_gee — Islas de calor urbanas superficiales sobre Google Earth Engine

Motor de procesamiento en **Google Earth Engine** para cuantificar la **isla de calor
urbana superficial (SUHI)** y el **estrés térmico (UTFVI)**, de **día y de noche**, en
ciudades amazónicas.

Aplicado a **15 ciudades del Perú · 15 295 km² · 41 años (1985–2025) · 7 sensores
térmicos**.

## Qué contiene este repositorio

Solo la parte que **se ejecuta en Earth Engine**: el cálculo de las islas de calor
server-side y la descarga de los productos resultantes. El post-proceso que corre en la
máquina local sobre los rásters ya descargados (limpieza morfológica de máscaras,
estadística zonal local, orquestadores por ciudad, generación de figuras y reportes) vive
fuera de este repositorio.

**Principio de diseño:** Earth Engine actúa como motor de cómputo, no como catálogo de
descarga. El filtrado de escenas, el enmascarado por calidad, el escalado radiométrico, la
composición temporal y el cálculo de los índices térmicos ocurren en la nube, y solo se
descargan los productos ya recortados al área de interés. Eso evita almacenar terabytes de
escenas crudas — una escena Landsat cubre 185×180 km y el área urbana ocupa una fracción
mínima.

## Módulos

**Fuentes satelitales (todas server-side):**

| Módulo | Contenido |
|---|---|
| `landsat.py` | Landsat 5/7/8/9 C2 L2: máscara QA_PIXEL parametrizada por sensor, filtro ST_QA, compuesto anual (mediana + p90 + count), inventario de escenas |
| `modis.py` | MOD/MYD11A1 día y noche: QC por fase (relajado de noche), escalado 0,02 K, compuesto anual y amplitud térmica |
| `viirs.py` | VNP21A1D/N día y noche, sensor independiente para corroborar MODIS |
| `sentinel.py` | Sentinel-2 SR: QA60 + SCL + s2cloudless, índices espectrales |
| `dynamicworld.py` | compuesto anual de las 9 probabilidades, máscaras urbana e impermeable, y referencia natural con exclusiones topográficas y de cobertura |
| `mapbiomas.py` | MapBiomas Perú C3 para el tramo histórico (1985–2015) |

**Cálculo y control de calidad:**

| Módulo | Contenido |
|---|---|
| `suhi.py` | métodos SUHI (A expansión y panel, C cuantiles, D por clase de cobertura) y UTFVI clasificado en 6 categorías |
| `report.py` | cobertura válida sobre las máscaras (server-side) y banderas de calidad por año |
| `lst_fina.py`, `downscale.py` | LST fina (≤100 m) y downscaling evaluado, ambos server-side |

**Descarga:**

| Módulo | Contenido |
|---|---|
| `gee_common.py` | inicialización de EE, carga del AOI y **descarga teselada con mosaicado local**, sin pasar por Google Drive |

## Definición del SUHI

```
SUHI_expansion = mediana(LST | impermeable_t) − mediana(LST | bosque_ref_fijo)
```

El numerador es la **superficie impermeable** del año (con apertura morfológica, sin
rellenar huecos), **no** el polígono urbano relleno: usar el polígono relleno subestima el
contraste 0,9–1,5 °C al incorporar píxeles interiores de vegetación y agua. La referencia
es bosque estable, con exclusión de agua, cultivo, minería, anillo de transición de 500 m,
banda altitudinal (±150 m selva baja / ±300 m selva alta) y pendiente < 15°.

## Sensores integrados

| Fase | Sensor | Resolución | Periodo |
|---|---|---|---|
| Día | Landsat 5/7/8/9 C2 L2 | 30 m | 1985– |
| Día y noche | MODIS Terra/Aqua | 1 km | 2000– |
| Día y noche | VIIRS | 1 km | 2012– |

Cobertura del suelo: Dynamic World (10 m, 2016–) y MapBiomas Perú C3 (30 m, 1985–2024).
La fase nocturna fina (ECOSTRESS 70 m, ASTER 90 m) se obtiene por LP DAAC y se procesa
localmente, fuera de este repositorio.

## Uso

Python 3.11+. Dependencias en `requirements.txt`.

```bash
export GEE_PROJECT=<tu-proyecto-de-earth-engine>
export SUHI_INTERIM_DIR=<ruta a los AOI: <ciudad>/aoi_fijo.gpkg>
export SUHI_OUTPUT_DIR=<ruta de salida de los productos>
```

```python
import config
from suhi_gee import gee_common as G, landsat as L, dynamicworld as DW, suhi as SUHI

G.init_ee()
aoi = G.load_aoi("iquitos")

# compuesto anual de LST, server-side (mediana + p90 + count)
comp = L.annual_composite(L.collection(aoi, 2020, ["L8", "L9"]), aoi)

# máscaras fijas del periodo: panel urbano y referencia natural
urbano_max, bosque_ref = DW.build_fixed_masks(aoi, 2016, 2025, [6, 7, 8, 9],
                                              city="iquitos")
urbano_t = DW.urbano_t_mask(aoi, 2020)

# SUHI por los métodos A, C y D (devuelve valores cliente)
res = SUHI.suhi_methods(comp, urbano_t, urbano_max, bosque_ref,
                        DW.dw_composite(aoi, 2020).select("label_median"), aoi)
print(res["A_expansion"], res["ref_forest_median_C"])

# mapa continuo de anomalía y UTFVI, descargados recortados al AOI
anomalia = SUHI.suhi_anomaly_map(comp, res["ref_forest_median_C"])
G.download_image(anomalia, aoi, config.SCALE_LANDSAT, "SUHI_anomalia_2020.tif")
G.download_image(SUHI.utfvi(comp, aoi), aoi, config.SCALE_LANDSAT, "UTFVI_2020.tif")
```

Ninguna credencial está versionada; las de LP DAAC se leen de `~/.netrc` o de
`EARTHDATA_USERNAME` / `EARTHDATA_PASSWORD`.

## Optimizaciones de escalabilidad

El código está escrito contra los límites reales de la plataforma:

- **Enmascarado antes de reducir** y `tileScale` alto, para sortear
  `User memory limit exceeded` en los cálculos a 10 m.
- **Evaluación serializada con reintento exponencial** frente a
  `Too many concurrent aggregations` (429), en lugar de paralelizar y fallar.
- **Teselado automático y mosaicado local** en `gee_common.download_image`, porque
  `getDownloadURL` no admite extensiones grandes; evita Google Drive y su cuota de 15 GB.
- **Máscaras fijas del periodo calculadas una sola vez** y reutilizadas en los 41 años,
  en lugar de recalcularlas por año.
- **Referencia de bosque a 30 m** en vez de 10 m: compuesto multianual ~9× más ligero,
  sin efecto sobre el estadístico zonal.
- **Compuestos anuales** en lugar de diarios, dos órdenes de magnitud menos
  observaciones que reducir.
- **Chequeo previo de soporte** de las máscaras en la grilla del sensor antes de iterar
  décadas de años, para no gastar cómputo en ciudades que el sensor no resuelve.

## Licencia

Pendiente de definir por la institución responsable.
