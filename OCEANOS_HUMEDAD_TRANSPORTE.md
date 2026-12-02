# Los dos océanos, el agua del bosque y el transporte de humedad

Tres variables nuevas y un análisis conjunto sobre la serie de SUHI de las ciudades amazónicas del Perú. Documento **generado** por `build_doc_oceanos.py`: todas las cifras se leen de los productos, ninguna está escrita a mano.

Generado el 2026-11-20 12:43 · productos en `X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee`

## 0. Qué se consiguió y qué no

| Variable pedida | ¿Se consiguió? | Fuente real | Cobertura |
|---|---|---|---|
| Atlántico continuo: TNA | sí | NOAA PSL `tna.data` | 1985–2026 (42 años) |
| Atlántico continuo: gradiente meridional TNA−TSA | sí | NOAA PSL `tna.data` y `tsa.data` | 1985–2026 (42 años) |
| AMO | sí, con una salvedad | NOAA PSL `amon.us.data` | 1985–2022 (38 años) |
| AMO que llegue al final de la ventana | sí, redefinida | OISST v2.1 en GEE, definición de Trenberth y Shea (2006) | 1985–2026 (42 años) |
| Humedad de todo el bosque (regional) | sí | ERA5-Land en GEE, VPD | cuenca 5912942 km², Amazonía peruana 782216 km² |
| Humedad de la ventana de bosque de cada ciudad | sí | ERA5-Land en GEE sobre la envolvente de `bosque_ref_fijo.gpkg` | las 12 ciudades de la serie MapBiomas |
| Transporte de humedad integrado en la vertical (VIMF) | sí, **pero no desde GEE** | `Copernicus CDS, reanalysis-era5-single-levels-monthly-means` | 1985–2026 |

### El VIMF no está en Google Earth Engine, y se comprobó

Verificación del 2026-11-20, contra el catálogo y no de memoria:

- `ECMWF/ERA5/MONTHLY`: bandas = 9; tiene_integrados_verticales = False; rango = 1979-01 a 2020-06; nota = 9 bandas de superficie; no llega al fin de la ventana
- `ECMWF/ERA5_LAND/MONTHLY_AGGR`: bandas = 150; tiene_integrados_verticales = False; rango = 1950-01 a 2026-10; nota = solo terrestre: no puede ver el flujo sobre el Atlantico
- `ECMWF/ERA5/MONTHLY_AGGR`: existe = False
- `niveles_de_presion_era5`: en_catalogo_gee = False; consecuencia = no se puede integrar la columna a mano dentro de GEE

**Conclusión:** el VIMF no es construible en GEE; se trae del Copernicus CDS, que es la fuente primaria de ERA5.

Es la única pieza de este bloque que no sale de GEE. Se trae del Copernicus Climate Data Store, que es la fuente primaria de ERA5, con las credenciales de `~/.cdsapirc`. No es un reproceso de rásteres: son 42 años de medias mensuales sobre la caja `[10, -80, -20, -40]` (norte, oeste, sur, este), ~1,3 MB por año, cacheados en disco local.

## 1. De dónde sale cada serie, con su caja y su período

### 1.1 Índices oceánicos

- **oni** — `oni.data` de NOAA PSL (<https://psl.noaa.gov/data/correlation/oni.data>), medido 1950–2026.
  - pie del propio fichero: `Provided by NOAA/PSL`
  - pie del propio fichero: `From https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt`
  - pie del propio fichero: `As of 09/7/2026, uses NOAA ERSST V6`
  - pie del propio fichero: `represents 3 month running mean of ERSST.v6 SST`
  - pie del propio fichero: `anomalies in the Niño 3.4 region`
  - pie del propio fichero: `(5N-5oS, 120o-170oW)]`
- **tna** — `tna.data` de NOAA PSL (<https://psl.noaa.gov/data/correlation/tna.data>), medido 1948–2026.
  - pie del propio fichero: `TNAa`
  - pie del propio fichero: `Tropical Northern Atlantic Index`
  - pie del propio fichero: `SST Anom 5.5N-23.5N; 15W-57.5W`
  - pie del propio fichero: `Using HadISST1.1: Climo 1991-2020`
  - pie del propio fichero: `NOAA/PSL`
  - pie del propio fichero: `https://psl.noaa.gov/data/timeseries/month/`
- **tsa** — `tsa.data` de NOAA PSL (<https://psl.noaa.gov/data/correlation/tsa.data>), medido 1948–2026.
  - pie del propio fichero: `1948         2026`
  - pie del propio fichero: `-99.99`
  - pie del propio fichero: `TSAa`
  - pie del propio fichero: `NOAA/PSL`
  - pie del propio fichero: `https://psl.noaa.gov/data/timeseries/month/`
- **amo** — `amon.us.data` de NOAA PSL (<https://psl.noaa.gov/data/correlation/amon.us.data>), medido 1948–2023.
  - pie del propio fichero: `1948         2023`
  - pie del propio fichero: `-99.99`
  - pie del propio fichero: `AMO unsmoothed, detrended from the Kaplan SST V2`
  - pie del propio fichero: `Calculated at NOAA PSL1`
  - pie del propio fichero: `http://www.psl.noaa.gov/data/timeseries/AMO/`

Cajas de SST usadas, en grados (oeste, sur, este, norte):

| caja | extensión | por qué esa |
|---|---|---|
| `tna` | [-57.5, 5.5, -15.0, 23.5] | Tropical Northern Atlantic, Enfield et al. 1999; la caja viene declarada en el pie de tna.data |
| `tsa` | [-30.0, -20.0, 10.0, 0.0] | Tropical Southern Atlantic, Enfield et al. 1999 |
| `nino34` | [-170.0, -5.0, -120.0, 5.0] | region Nino 3.4, la del ONI |
| `atl_norte` | [-80.0, 0.0, 0.0, 60.0] | Atlantico Norte para la AMO de Trenberth y Shea 2006 |
| `global` | [-180.0, -60.0, 180.0, 60.0] | franja global 60S-60N que se RESTA al Atlantico Norte para separar la AMO del calentamiento planetario |

Agregación anual: ONI = None; Atlántico = None; AMO = None.

**Control de la lectura.** Las mismas cajas medidas por dos productos de SST independientes (NOAA PSL con ERSST y OISST v2.1 en GEE). Un *r* alto es lo esperado y lo que se busca: si fuera bajo indicaría un error de lectura, no un hallazgo.

| par | r de Pearson | p | n |
|---|---|---|---|
| tna_mjja vs tna_oisst_mjja | 0.985 | 6.19e-32 | 42 |
| tsa_mjja vs tsa_oisst_mjja | 0.946 | 3.79e-21 | 42 |
| grad_atl_mjja vs grad_atl_oisst_mjja | 0.978 | 5.04e-29 | 42 |
| oni_mjja vs nino34_oisst_mjja | 0.959 | 1.63e-23 | 42 |

### 1.2 Humedad del bosque

Colección `ECMWF/ERA5_LAND/MONTHLY_AGGR` en GEE, escala 11132 m, mensual. Es un producto **solo terrestre**, que para el bosque es exactamente lo que interesa.

Variable principal: **VPD** (déficit de presión de vapor, kPa), con Tetens sobre T2m y Td2m. Se eligió sobre la humedad del suelo porque acciona directamente el cierre estomático y la pérdida de enfriamiento evaporativo del bosque, y porque T2m y Td2m están asimiladas a observaciones mientras la humedad del suelo de ERA5-Land es una variable de modelo sobre la Amazonía. La humedad del suelo de la zona de raíces (capas de [7.0, 21.0, 72.0, 189.0] cm ponderadas por espesor) y la fracción evaporativa AET/PET se calculan igualmente y se usan como variables secundarias.

| región | qué es | área (km²) | celdas ERA5-Land |
|---|---|---|---|
| `amazonia_peruana` | region natural Selva, GEOPERU peru_regiones_.shp (la misma capa del criterio C1 del estudio), simplificada a 0.02 grados | 782216 | 6370 |
| `cuenca_amazonica` | HydroSHEDS v1 hybas_4, MAIN_BAS=6040007000 | 5912942 | 48393 |
| `bosque_iquitos` | envolvente convexa de bosque_ref_fijo.gpkg de iquitos | 1602 | 16 |
| `bosque_la_merced` | envolvente convexa de bosque_ref_fijo.gpkg de la_merced | 423 | 3 |
| `bosque_moyobamba` | envolvente convexa de bosque_ref_fijo.gpkg de moyobamba | 1024 | 9 |
| `bosque_nueva_cajamarca` | envolvente convexa de bosque_ref_fijo.gpkg de nueva_cajamarca | 559 | 5 |
| `bosque_pucallpa` | envolvente convexa de bosque_ref_fijo.gpkg de pucallpa | 1588 | 16 |
| `bosque_puerto_maldonado` | envolvente convexa de bosque_ref_fijo.gpkg de puerto_maldonado | 1085 | 9 |
| `bosque_rioja` | envolvente convexa de bosque_ref_fijo.gpkg de rioja | 660 | 4 |
| `bosque_satipo` | envolvente convexa de bosque_ref_fijo.gpkg de satipo | 620 | 4 |
| `bosque_tarapoto` | envolvente convexa de bosque_ref_fijo.gpkg de tarapoto | 987 | 7 |
| `bosque_tingo_maria` | envolvente convexa de bosque_ref_fijo.gpkg de tingo_maria | 873 | 7 |
| `bosque_tocache` | envolvente convexa de bosque_ref_fijo.gpkg de tocache | 623 | 6 |
| `bosque_yurimaguas` | envolvente convexa de bosque_ref_fijo.gpkg de yurimaguas | 1098 | 9 |

Aviso de escala, que condiciona la lectura de todo lo **local**: la ventana de bosque de referencia de cada ciudad se usa como **envolvente convexa** de la máscara de 30 m, porque la máscara es un mosaico de miles de parches que GEE no acepta como geometría de petición y que a 11 km de celda es irresoluble de todas formas. Las dos áreas:

| ciudad | máscara (km²) | envolvente (km²) |
|---|---|---|
| iquitos | 529.3 | 1595.1 |
| la_merced | 8.2 | 420.7 |
| moyobamba | 70.1 | 1020.4 |
| nueva_cajamarca | 36.0 | 557.4 |
| pucallpa | 514.1 | 1579.8 |
| puerto_maldonado | 541.3 | 1090.8 |
| rioja | 63.4 | 657.1 |
| satipo | 7.7 | 616.7 |
| tarapoto | 26.3 | 982.2 |
| tingo_maria | 37.5 | 869.1 |
| tocache | 73.2 | 620.0 |
| yurimaguas | 429.3 | 1093.0 |

Donde la máscara es muy pequeña frente a la envolvente (La Merced, Satipo) el valor «local» describe el **entorno** del bosque de referencia y no el bosque exacto.

### 1.3 Transporte de humedad

`Copernicus CDS, reanalysis-era5-single-levels-monthly-means`, variables `vertical_integral_of_eastward_water_vapour_flux`, `vertical_integral_of_northward_water_vapour_flux`, `total_column_water_vapour`. Ventanas: MJJA = [3, 4, 5, 6, 7, 8].

| caja | extensión (O,S,E,N) | por qué esa |
|---|---|---|
| `entrada_atlantica` | [-52.0, -3.0, -46.0, 3.0] | desembocadura del Amazonas y Atlantico adyacente: por donde el flujo entra a la cuenca |
| `corredor_este` | [-56.0, -5.0, -50.0, 2.0] | primer tramo del corredor ya dentro de la cuenca |
| `corredor_central` | [-66.0, -6.0, -60.0, 0.0] | el rio volador a medio camino |
| `entrada_peru` | [-74.0, -8.0, -70.0, -2.0] | lo que llega a la Amazonia peruana, donde estan las ciudades del estudio |

| corte | meridiano | latitudes | unidad |
|---|---|---|---|
| `corte_50W` | -50.0° | -5.0° a 5.0° | kg s-1, viwve integrado en latitud |
| `corte_70W` | -70.0° | -5.0° a 5.0° | kg s-1, viwve integrado en latitud |

Flujo medio en MJJA. `viwve` negativo = flujo **hacia el oeste**, que es lo que los alisios tienen que dar; la dirección cercana a 90° significa que el flujo **viene del este**. La magnitud del corte depende de la banda de latitud elegida, así que solo su variación interanual es interpretable.

| sitio | viwve (kg m⁻¹ s⁻¹) | viwvn | \|VIMF\| | dirección (°) | TCWV (kg m⁻²) | flujo del corte (kg s⁻¹) |
|---|---|---|---|---|---|---|
| `entrada_atlantica` | -339.17 | -15.26 | 344.20 | 87 | 50.21 | — |
| `corredor_este` | -307.85 | -26.17 | 312.85 | 85 | 48.87 | — |
| `corredor_central` | -263.80 | -31.05 | 268.92 | 83 | 52.51 | — |
| `entrada_peru` | -148.36 | -29.31 | 159.42 | 79 | 50.74 | — |
| `corte_50W` | -322.09 | — | — | — | 49.95 | -3.671e+08 |
| `corte_70W` | -183.70 | — | — | — | 52.51 | -2.094e+08 |
| `convergencia_50W_70W` | — | — | — | — | — | 1.577e+08 |

## 2. Tendencias de las variables nuevas

Mann-Kendall **modificado** por autocorrelación (Hamed y Rao 1998), `mann_kendall_modificado.mann_kendall_mod`, no el clásico: estas series son persistentes y el clásico declararía tendencias de más. La pendiente de Theil-Sen es la misma en las dos versiones; lo que cambia es el intervalo y el *p*. `n/n*` es el factor de inflación de la varianza: cuanto más por encima de 1, más persistencia había.

### 2.1 Índices oceánicos (por década)

| variable | Sen/década | IC95 | n/n* | n | ¿significativa? |
|---|---|---|---|---|---|
| `oni_def` | +0.0026 | -0.2756 a +0.2724 | 1.00 | 42 | no |
| `oni_mjja` | +0.0333 | -0.1224 a +0.1833 | 1.00 | 42 | no |
| `tna_mjja` | +0.1722 | +0.0591 a +0.2967 | 1.52 | 42 | sí |
| `tsa_mjja` | +0.0944 | +0.0184 a +0.1861 | 1.63 | 42 | sí |
| `grad_atl_mjja` | +0.0815 | -0.0187 a +0.1696 | 1.00 | 42 | no |
| `amo_anual` | +0.1125 | +0.0213 a +0.1991 | 3.99 | 38 | sí |
| `tna_oisst_mjja` | +0.2253 | +0.0794 a +0.3809 | 2.27 | 42 | sí |
| `tsa_oisst_mjja` | +0.1597 | +0.0321 a +0.3168 | 3.61 | 42 | sí |
| `nino34_oisst_mjja` | +0.1264 | -0.0225 a +0.2915 | 1.00 | 42 | no |
| `grad_atl_oisst_mjja` | +0.0634 | -0.0390 a +0.1585 | 1.00 | 42 | no |
| `amo_ts_anual` | +0.0677 | -0.0058 a +0.1376 | 2.50 | 42 | no |

### 2.2 Humedad del bosque, en estación seca (por década)

| región y variable | Sen/década | IC95 | n/n* | n | ¿significativa? |
|---|---|---|---|---|---|
| `amazonia_peruana` · `vpd_kPa` | +0.0479 | +0.0135 a +0.0943 | 6.28 | 42 | sí |
| `amazonia_peruana` · `swvl_raiz_m3m3` | -0.0035 | -0.0070 a -0.0006 | 3.64 | 42 | sí |
| `amazonia_peruana` · `ef_aet_pet` | -0.0204 | -0.0404 a -0.0033 | 5.82 | 42 | sí |
| `amazonia_peruana` · `precip_mm` | -8.7852 | -19.2236 a -0.2470 | 4.27 | 42 | sí |
| `amazonia_peruana` · `t2m_C` | +0.3627 | +0.1092 a +0.6056 | 5.19 | 42 | sí |
| `cuenca_amazonica` · `vpd_kPa` | +0.0932 | +0.0380 a +0.1663 | 6.72 | 42 | sí |
| `cuenca_amazonica` · `swvl_raiz_m3m3` | -0.0049 | -0.0083 a -0.0017 | 4.77 | 42 | sí |
| `cuenca_amazonica` · `ef_aet_pet` | -0.0233 | -0.0391 a -0.0087 | 5.28 | 42 | sí |
| `cuenca_amazonica` · `precip_mm` | -10.5154 | -18.5795 a -3.5492 | 4.63 | 42 | sí |
| `cuenca_amazonica` · `t2m_C` | +0.4332 | +0.1322 a +0.7418 | 5.82 | 42 | sí |

Las tendencias de las ventanas locales de cada ciudad están en `humedad_bosque.json`, clave `tendencias_seca`.

### 2.3 Transporte (MJJA, por década)

| sitio y variable | Sen/década | IC95 | n/n* | n | ¿significativa? |
|---|---|---|---|---|---|
| `convergencia_50W_70W` · `flujo_corte_kg_s` | -774361.2801 | -4288412.8448 a +2543398.4411 | 1.00 | 42 | no |
| `corredor_central` · `viwve_kg_m_s` | -2.5060 | -8.1649 a +3.9018 | 1.00 | 42 | no |
| `corredor_central` · `vimf_mod_kg_m_s` | +2.0855 | -4.1044 a +7.4385 | 1.00 | 42 | no |
| `corredor_central` · `tcwv_kg_m2` | -0.0057 | -0.2233 a +0.1734 | 1.00 | 42 | no |
| `corredor_este` · `viwve_kg_m_s` | -4.0306 | -11.5468 a +1.8665 | 1.28 | 42 | no |
| `corredor_este` · `vimf_mod_kg_m_s` | +3.6087 | -1.8564 a +10.3275 | 1.26 | 42 | no |
| `corredor_este` · `tcwv_kg_m2` | +0.2559 | +0.0487 a +0.4400 | 1.00 | 42 | sí |
| `corte_50W` · `viwve_kg_m_s` | -4.8345 | -11.7847 a +1.9517 | 1.25 | 42 | no |
| `corte_50W` · `tcwv_kg_m2` | +0.4030 | +0.2532 a +0.5957 | 1.00 | 42 | sí |
| `corte_50W` · `flujo_corte_kg_s` | -5510138.0581 | -13431625.2494 a +2224397.4884 | 1.25 | 42 | no |
| `corte_70W` · `viwve_kg_m_s` | -5.5424 | -9.3224 a -1.3658 | 1.00 | 42 | sí |
| `corte_70W` · `tcwv_kg_m2` | +0.3398 | +0.1236 a +0.5487 | 1.00 | 42 | sí |
| `corte_70W` · `flujo_corte_kg_s` | -6316954.1017 | -10625181.0837 a -1556688.2522 | 1.00 | 42 | sí |
| `entrada_atlantica` · `viwve_kg_m_s` | -5.2296 | -12.5175 a +1.4822 | 1.00 | 42 | no |
| `entrada_atlantica` · `vimf_mod_kg_m_s` | +5.0980 | -1.1232 a +11.5544 | 1.00 | 42 | no |
| `entrada_atlantica` · `tcwv_kg_m2` | +0.4579 | +0.2567 a +0.6901 | 1.00 | 42 | sí |
| `entrada_peru` · `viwve_kg_m_s` | -2.8670 | -7.9081 a +1.9199 | 1.55 | 42 | no |
| `entrada_peru` · `vimf_mod_kg_m_s` | +1.6029 | -2.4774 a +5.6099 | 1.83 | 42 | no |
| `entrada_peru` · `tcwv_kg_m2` | +0.1502 | -0.0378 a +0.3394 | 1.00 | 42 | no |

### 2.4 Control: ¿reconoce el VPD las sequías documentadas?

No es un resultado, es la comprobación de que la variable mide lo que dice medir. Un indicador de estrés hídrico que no ponga arriba las sequías amazónicas que la literatura documenta no sirve, por bien construido que esté. Años y motor, los mismos de `build_enso_atlantico.py`.

| año | motor según la literatura | VPD de la cuenca en seca (kPa) | puesto | precipitación (mm/mes) | AET/PET |
|---|---|---|---|---|---|
| 1998 | Pacífico | 0.655 | **25** de 42 | 117.1 | 0.227 |
| 2005 | Atlántico | 0.799 | **13** de 42 | 92.8 | 0.188 |
| 2010 | ambos | 0.872 | **6** de 42 | 91.0 | 0.172 |
| 2016 | Pacífico | 0.750 | **18** de 42 | 115.2 | 0.206 |
| 2023 | ambos | 0.987 | **2** de 42 | 69.8 | 0.159 |
| 2024 | Atlántico | 1.172 | **1** de 42 | 60.4 | 0.124 |

Puesto mediano de las 6 sequías documentadas: **9** de 42.

## 3. Lo regional y lo local: ¿miden lo mismo?

Si el VPD de la ventana de bosque de cada ciudad copiara el de la cuenca, «local» y «regional» serían la misma variable y no se podría atribuir nada a una ni a la otra. Spearman sobre la estación seca, en bruto y **sin tendencia**, que es la cifra que importa: en bruto las dos series comparten el secamiento de fondo y correlacionan por eso.

| ciudad | ρ vs cuenca | ρ sin tendencia | ρ vs Amazonía peruana | ρ sin tendencia | n |
|---|---|---|---|---|---|
| iquitos | +0.935 | +0.766 | +0.930 | +0.806 | 42 |
| la_merced | +0.647 | +0.150 | +0.641 | +0.266 | 42 |
| moyobamba | +0.698 | +0.548 | +0.751 | +0.670 | 42 |
| nueva_cajamarca | +0.336 | +0.361 | +0.405 | +0.458 | 42 |
| pucallpa | +0.889 | +0.701 | +0.972 | +0.957 | 42 |
| puerto_maldonado | +0.870 | +0.675 | +0.921 | +0.819 | 42 |
| rioja | +0.535 | +0.449 | +0.592 | +0.569 | 42 |
| satipo | +0.490 | +0.286 | +0.507 | +0.307 | 42 |
| tarapoto | +0.924 | +0.724 | +0.955 | +0.893 | 42 |
| tingo_maria | +0.665 | +0.275 | +0.660 | +0.357 | 42 |
| tocache | +0.746 | +0.388 | +0.790 | +0.507 | 42 |
| yurimaguas | +0.910 | +0.734 | +0.967 | +0.940 | 42 |

Mediana del ρ sin tendencia entre lo local y la cuenca: **+0.499** (rango +0.150 a +0.766, 12 ciudades). Comparten buena parte de la variabilidad interanual pero no son la misma variable, así que tiene sentido meter las dos en el modelo y mirar cuál sobrevive.

## 4. El análisis conjunto

Respuesta: anomalía de SUHI **por ciudad y sin su tendencia lineal**. Las dos cosas hacen falta. Restar la media de cada ciudad quita el nivel, que depende del tamaño de la mancha, del bioma y de la altitud. Restar la recta quita el calentamiento de fondo, que también suben el TNA, el VPD y la AMO: sin quitarlo el modelo mide la tendencia compartida y la llama efecto oceánico.

Bloques, en el orden de la cadena causal (océano → transporte → bosque → SUHI):

- **B1_Pacifico**: `oni_def`
- **B2_Atlantico**: `grad_atl_mjja`, `tna_mjja`
- **B3_bosque**: `vpd_cuenca`, `vpd_local`
- **B4_transporte**: `flujo_50W`, `viwve_peru`

**Modelo completo: R² = 0.0517** (IC95 por bootstrap de años completos, 0.0320 a 0.1073), sobre 421 filas ciudad-año en 41 años.

### 4.1 Cuánto añade cada bloque

Dos cifras por bloque, que no son la misma. «R² solo» es lo que explicaría si fuera lo único que se mira. «ΔR² al entrar último» es lo que añade **por encima de todos los demás**, y es la única que responde a «¿para qué sirve meterlo?». Con predictores correlacionados entre sí la primera puede ser grande y la segunda casi nula; eso no es un defecto del método, es la información.

| bloque | variables | R² solo | R² acumulado | ΔR² al entrar último | p (F, gl con n de **años**) |
|---|---|---|---|---|---|
| B1_Pacifico | `oni_def` | 0.0001 | 0.0001 | +0.0104 | 0.5522 |
| B2_Atlantico | `grad_atl_mjja`, `tna_mjja` | 0.0248 | 0.0269 | +0.0113 | 0.8230 |
| B3_bosque | `vpd_cuenca`, `vpd_local` | 0.0154 | 0.0327 | +0.0132 | 0.7960 |
| B4_transporte | `flujo_50W`, `viwve_peru` | 0.0055 | 0.0517 | +0.0190 | 0.7213 |

Si en esa tabla ningún bloque añade significativamente pero el modelo de la sección 4.3 sí lo es en conjunto, no hay contradicción: el contraste por bloque pregunta si **ese** bloque es prescindible teniendo todos los demás, y con predictores que comparten información la respuesta puede ser «sí» para cada uno por separado y «no» para el conjunto. Lo que no se puede hacer es quedarse solo con la cifra que convenga.

### 4.2 Coeficientes

En °C de SUHI por desviación típica del predictor sin tendencia. El intervalo está **agrupado por año**: los predictores son anuales y las doce ciudades de un mismo año no son doce observaciones independientes de ellos. Un intervalo que cruza el cero no significa un efecto pequeño, significa un efecto que no se distingue de cero con los años disponibles.

| predictor | coeficiente (°C/σ) | IC95 | p (cluster por año) |
|---|---|---|---|
| ONI (DEF) | -0.1300 | -0.2325 a -0.0275 | 0.0129 |
| gradiente Atl. (TNA-TSA) | +0.1027 | +0.0026 a +0.2029 | 0.0444 |
| TNA (MJJA) | +0.0019 | -0.1304 a +0.1342 | 0.9776 |
| VPD cuenca (seca) | +0.0969 | -0.0052 a +0.1990 | 0.0628 |
| VPD bosque local (seca) | +0.0475 | -0.0403 a +0.1353 | 0.2893 |
| flujo VIMF corte 50W (MJJA) | +0.0219 | -0.1099 a +0.1537 | 0.7443 |
| VIMF entrada Perú (MJJA) | -0.1636 | -0.2703 a -0.0570 | 0.0026 |

### 4.3 La versión conservadora: una fila por año

La misma secuencia de bloques sobre la anomalía **media entre ciudades**, donde *n* es literalmente el número de años y no hay nada que corregir. Es la versión que manda si discrepa de la del panel. Con siete predictores y ~40 años el R² crudo sube por el solo hecho de añadir columnas, así que **lo que hay que leer es el R² ajustado**.

| modelo | R² | R² ajustado | p (F) | n años | k |
|---|---|---|---|---|---|
| hasta B1_Pacifico | 0.0000 | -0.0256 | 0.9838 | 41 | 1 |
| hasta B2_Atlantico | 0.1779 | 0.1113 | 0.0617 | 41 | 3 |
| hasta B3_bosque | 0.2013 | 0.0872 | 0.1459 | 41 | 5 |
| hasta B4_transporte | 0.3554 | 0.2187 | 0.0298 | 41 | 7 |
| completo (B1+B2+B3+B4) | 0.3554 | 0.2187 | 0.0298 | 41 | 7 |

### 4.4 Ciudad por ciudad

De 12 ciudades con serie suficiente, **0** sobreviven a Benjamini-Hochberg al 10 % entre ciudades. R² mediano 0.2765, R² ajustado mediano 0.0479. El detalle está en `modelo_conjunto_por_ciudad.csv`.

### 4.5 ¿La ciudad o el bosque?

El mismo modelo sobre las dos temperaturas por separado. El SUHI es una resta, así que puede ensancharse porque la ciudad se caliente o porque el bosque deje de refrescar, y son mecanismos distintos. Si el R² de la LST del bosque es mucho mayor que el del SUHI, lo que el océano mueve es el denominador y el SUHI apenas lo nota porque la ciudad se calienta a la vez.

| respuesta | R² del modelo completo | n |
|---|---|---|
| LST impermeable | 0.0770 | 421 |
| LST del bosque | 0.0730 | 421 |
| SUHI (su diferencia) | 0.0517 | 421 |

### 4.6 Correlaciones simples, con el *n* honesto

El `p (filas)` es el que daría un Spearman ingenuo sobre el panel; el `p (n de años)` corrige el *n* al número de años, que es el número de observaciones independientes del predictor. La diferencia entre los dos es la medida de cuánto se exagera si no se corrige.

| predictor | ρ | p (filas) | p (n de años) | n filas | n años |
|---|---|---|---|---|---|
| `oni_def` | -0.009 | 0.8477 | 0.9536 | 421 | 41 |
| `grad_atl_mjja` | +0.201 | 0.0000 | 0.2082 | 421 | 41 |
| `tna_mjja` | +0.149 | 0.0021 | 0.3513 | 421 | 41 |
| `vpd_cuenca` | +0.127 | 0.0090 | 0.4280 | 421 | 41 |
| `vpd_local` | +0.150 | 0.0020 | 0.3491 | 421 | 41 |
| `flujo_50W` | -0.007 | 0.8777 | 0.9628 | 421 | 41 |
| `viwve_peru` | -0.055 | 0.2564 | 0.7306 | 421 | 41 |

## 5. El mapa de intensidad con las variables nuevas

Estilo: el de fig_paper_suhi.py:fig_mapa (puntos por ciudad, Okabe-Ito por subregion, secuencial para magnitud y divergente para polaridad, 300 dpi + PDF). Coordenadas: centroide de INTERIM_DIR/<ciudad>/aoi_fijo.gpkg (no una tabla escrita a mano: si se reajusta un AOI, el mapa se mueve con él).

- panel (a) intensidad: mediana de SUHI_A_expansion_C en resumen_anual_mapbiomas.csv sobre los anos con flag ('publicable', 'valido')
- paneles (b) y (c) sensibilidad: pendiente OLS bivariada de la anomalia de SUHI sin tendencia frente al predictor estandarizado, con Benjamini-Hochberg al 10 % entre ciudades

Las ciudades que **no** superan la corrección se dibujan igual, con el borde gris y fino. Un mapa en el que solo aparecen las significativas es un mapa que miente por selección.

| predictor | ρ con la anomalía de SUHI | p (n de años) | n años |
|---|---|---|---|
| `grad_atl_mjja_z` | +0.201 | 0.2082 | 41 |
| `vpd_cuenca_z` | +0.127 | 0.4280 | 41 |

Figuras: `figuras_oceanos/fig_mapa_suhi_oceanos.png` y `.pdf`, `figuras_oceanos/fig_dispersion_oceanos.png` y `.pdf`.

## 6. Lo que estas variables no pueden hacer

- **El VPD sube con la temperatura.** Aunque la humedad relativa no cambiara, el VPD subiría con el calentamiento de fondo. Por eso todo lo que se correlaciona aquí está sin tendencia; en bruto, cualquier par de series que suban correlaciona.
- **La fracción evaporativa AET/PET no es una fracción evaporativa absoluta.** La evaporación potencial de ERA5-Land es conocidamente alta en el trópico húmedo, así que el cociente sale muy por debajo de la realidad amazónica. Solo su variación interanual es informativa.
- **La humedad del suelo de ERA5-Land es variable de modelo** sobre la Amazonía: no hay red que la asimile. Por eso la variable principal es el VPD y no ella.
- **Lo «local» es de reanálisis grueso.** Las ventanas de bosque de referencia caen en entre 3 y 16 celdas de ERA5-Land. Lo que distingue lo local de lo regional aquí es la **posición**, no la resolución.
- **La magnitud absoluta del flujo del corte depende de la banda de latitud elegida** (aquí 5°S–5°N), así que no es comparable sin más con cifras de la literatura que usen otra banda. Lo interpretable es su variación interanual.
- **La convergencia entre los dos cortes es un balance grueso**: no cierra, porque falta el flujo meridional por los bordes norte y sur del corredor. Por eso se llama convergencia y no balance.
- **El número de observaciones independientes es el de años, no el de filas ciudad-año.** Todos los predictores de este bloque son anuales. Cualquier *p* calculado sobre las 421 filas del panel (que son 41 años) sin agrupar está exagerado por un factor cercano a la raíz del número de ciudades.
- **Correlación no es mecanismo.** Que el gradiente del Atlántico explique varianza del SUHI no demuestra la cadena océano → transporte → bosque → SUHI; para eso haría falta que los eslabones intermedios mejoraran la predicción por encima del océano, que es justo lo que mide la tabla de ΔR² de la sección 4.1.

## 7. Cómo se reproduce

En este orden, desde la raíz del repositorio y con el Python del entorno `islas2026_gee`:

```
python build_indices_oceanicos.py        # NOAA PSL + OISST en GEE
python build_humedad_bosque.py           # ERA5-Land en GEE
python build_transporte_humedad.py       # ERA5 VIMF del Copernicus CDS
python build_modelo_conjunto_oceanos.py  # el análisis conjunto
python build_mapa_suhi_oceanos.py        # los mapas
python build_doc_oceanos.py              # este documento
```

Los tres primeros son **reanudables**: cachean por año en `~/suhi_oceanos_cache` (disco local, no el NAS, porque el SMB de `X:` se cae cada ~50 min y mata procesos con rc=120). Relanzarlos continúa donde se quedaron. Cada producto lleva su `*_FUENTES.json` con script, comando, commit, fecha, parámetros y hashes de los insumos.

