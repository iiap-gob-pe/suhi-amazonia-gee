# suhi_gee — Islas de calor urbanas superficiales en la Amazonía, sobre Google Earth Engine

Módulo de procesamiento para cuantificar la **isla de calor urbana superficial (SUHI)** y
el **estrés térmico (UTFVI)**, de **día y de noche**, en ciudades amazónicas.

Aplicado a **15 ciudades del Perú · 15 295 km² · 41 años (1985–2025) · 7 sensores
térmicos**.

## Principio de diseño

Earth Engine actúa como **motor de cómputo**, no como catálogo de descarga: el filtrado de
escenas, el enmascarado por calidad, el escalado radiométrico, la composición temporal y
el cálculo de los índices térmicos se ejecutan server-side, y solo se descargan los
productos ya recortados al área de interés. Eso evita almacenar terabytes de escenas
crudas — una escena Landsat cubre 185×180 km y el área urbana ocupa una fracción mínima.

## Módulos

| Módulo | Contenido |
|---|---|
| `gee_common.py` | inicialización de EE, carga de AOI, descarga teselada con mosaicado local |
| `landsat.py` | Landsat 5/7/8/9 C2 L2: máscara QA_PIXEL por sensor, filtro ST_QA, compuesto anual, inventario de escenas |
| `modis.py` | MOD/MYD11A1 día y noche: QC por fase, escalado, compuesto anual y amplitud térmica |
| `viirs.py` | VNP21A1D/N día y noche, como sensor independiente de corroboración |
| `sentinel.py` | Sentinel-2 SR: QA60 + SCL + s2cloudless, índices |
| `dynamicworld.py` | compuesto anual de probabilidades, máscaras urbana/impermeable y referencia natural con exclusiones topográficas |
| `mapbiomas.py` | MapBiomas Perú C3 para el tramo histórico (1985–2015) |
| `suhi.py` | métodos SUHI (A expansión y panel, C cuantiles, D por clase) y UTFVI clasificado |
| `postproc.py` | limpieza morfológica de máscaras, exclusión del anillo de transición, estadística zonal local |
| `report.py` | banderas de calidad y reportes de trazabilidad |
| `lst_fina.py`, `downscale.py` | LST fina (≤100 m) y downscaling evaluado |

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
| Noche | ECOSTRESS (LP DAAC) | 70 m | 2018– |
| Noche | ASTER (LP DAAC) | 90 m | 2000– |

Cobertura del suelo: Dynamic World (10 m, 2016–) y MapBiomas Perú C3 (30 m, 1985–2024).

## Configuración

Python 3.11+. Dependencias en `requirements.txt`.

```bash
export GEE_PROJECT=<tu-proyecto-de-earth-engine>
export SUHI_INTERIM_DIR=<ruta a los AOI: <ciudad>/aoi_fijo.gpkg>
export SUHI_OUTPUT_DIR=<ruta de salida de los productos>
```

Ninguna credencial está versionada en este repositorio; las de LP DAAC se leen de
`~/.netrc` o de `EARTHDATA_USERNAME` / `EARTHDATA_PASSWORD`.

```python
from suhi_gee import gee_common as G, landsat as L, dynamicworld as DW, suhi as SUHI

G.init_ee()
aoi = G.load_aoi("iquitos")
comp = L.annual_composite(L.collection(aoi, 2020, ["L8", "L9"]), aoi)
urbano_max, bosque_ref = DW.build_fixed_masks(aoi, 2016, 2025, [6, 7, 8, 9], city="iquitos")
```

## Optimizaciones de escalabilidad

El código está escrito contra los límites reales de la plataforma:

- **Enmascarado antes de reducir** y `tileScale` alto, para sortear
  `User memory limit exceeded` en los cálculos a 10 m.
- **Evaluación serializada con reintento exponencial** frente a
  `Too many concurrent aggregations` (429).
- **Teselado automático y mosaicado local** con `rasterio` en las descargas grandes
  (`gee_common.download_image`), evitando Google Drive y su cuota de 15 GB.
- **Máscaras fijas del periodo calculadas una sola vez** y reutilizadas en los 41 años.
- **Referencia de bosque a 30 m** en vez de 10 m: ~9× más ligera, sin efecto sobre el
  estadístico zonal.
- **Compuestos anuales** en lugar de diarios.
- **Chequeo previo de soporte** en la grilla del sensor antes de iterar décadas de años.
- **Recomputación local** de las series desde los rásters ya descargados, sin volver a la
  nube.

## Licencia

Pendiente de definir por la institución responsable.
