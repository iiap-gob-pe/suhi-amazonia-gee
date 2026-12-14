# Tablas suplementarias — análisis de SUHI en quince ciudades amazónicas

Las tablas conservan las cifras del paquete inicial y se etiquetan S1–S6. La S7 recalcula las pruebas de tendencia sobre `descomposicion_suhi_multiciudad.csv`, serie MapBiomas.

**Tabla S1.** Unidad de análisis por sensor: ventana horaria, resolución, cadencia
efectiva y tramo mínimo legible. El tramo mínimo se obtiene de la ecuación (2) y se
contrasta con un barrido empírico de tamaños de bloque; se reporta el mayor de los
dos.

| Sensor | Ventana | Resolución | Cadencia efectiva | σ (°C) | Tramo mínimo |
|---|---|---:|---|---:|---:|
| Landsat 5/7/8/9 | V2 (~10:00–10:30) | 30 m | 7–10 años útiles/década | 1,158 | 20 años |
| ASTER | V3 (~21:17–22:38) | 90 m | pocas noches/década; cierra en 2021 | — | climatología |
| ECOSTRESS | V3–V4 (variable) | 70 m | 2–22 noches/ciudad | — | climatología |
| MODIS Terra/Aqua | V2 y V4 | 1 km | diaria (hasta 2021 estable) | 0,318 | 7 años |
| VIIRS | V2 y V4 | 1 km | diaria | — | 7 años |
| Sentinel-3 SLSTR | V1 (~09 h) y V3 (~21–22 h) | 1 km | diaria (510–1 625 pasadas útiles) | — | quinquenio |

**Tabla S2.** Reglas de comparación entre series. La comparación es directa solo si
coinciden los tres ejes de la unidad de análisis.

| Situación | ¿Comparable? | Qué hacer |
|---|---|---|
| Misma ventana, misma clase de resolución | Sí, directamente | se corroboran entre sí; la coincidencia entre sensores independientes es un hallazgo |
| Misma ventana, distinta resolución | No en nivel | declarar ambas por separado; el valor grueso no corrobora el fino (+5,68 a 30 m frente a +2,48 a 1 km) |
| Distinta ventana, misma resolución | Solo con desfase declarado | medir el desfase, no suponerlo: entre V1 y V2 va de +1,6 °C a −0,9 °C según la ciudad |
| Distinta ventana y distinta resolución | No | no se comparan |
| V3 frente a V4 | Sí (excepción medida) | los cuatro sensores nocturnos coinciden dentro de 0,15 °C |

**Tabla S3.** Hipótesis de cobertura contrastadas frente a la tendencia de la SUHI
entre ciudades. La variable dependiente es la pendiente de Sen de la SUHI sobre la
serie completa, que puede cruzar el escalón de 2013 por ser una diferencia (3.5).
Los predictores se calculan entre el primer y el último año disponibles de cada
ciudad. R² de la regresión simple sobre las quince ciudades; el modelo conjunto de
área impermeable y temperatura del bosque sobre las 121 observaciones ciudad-año
alcanza R² = 0,191, con coeficientes estandarizados de 0,161 y 0,366.

| Hipótesis contrastada | R² | n |
|---|---:|---:|
| Crecimiento del área impermeable (factor último año / 1985) | **0,115** | 15 |
| Cambio decenal del área impermeable | 0,000 | 15 |
| Cambio decenal del área de bosque | 0,027 | 15 |
| Deforestación acumulada | 0,027 | 15 |

**Tabla S4.** Los tres artefactos: regla declarada, lo que ejecutaba el código y efecto
medido tras la corrección.

| Artefacto | Regla declarada | Lo que hacía el código | Efecto medido |
|---|---|---|---|
| Escalón instrumental 2013 | — (no declarada) | ajuste único sobre 1985–2025 | +1,02 °C en el nivel del bosque; +0,02 °C en la SUHI |
| Deriva orbital de Terra | excluir años derivados en MODIS | no implementada; ASTER no contemplado | 36 % de las noches ASTER procedía de años derivados; paso de 22:38 a 21:17 |
| Agregación a 1 km | fracción de área ≥ 50 % | presencia de un píxel | Bagua Grande: 522 celdas de bosque frente a 56; SUHI MODIS de 3,16 a 2,48 °C |
| **Conjunto (ii) + (iii)** | — | — | ruido observado 3,64 frente a 3,54 de muestreo puro (+2,8 %) |

**Tabla S5.** Serie paralela de Sentinel-3 SLSTR (1 km, 2016–2025): celdas de 1 km por
dominio, pasadas usables, SUHI y error típico por fase. Las tres ciudades sin celdas
forestales de 1 km no son resolubles a esta resolución.

| Ciudad | Celdas urb. / bosque | V1 (día) n | V1 SUHI ± SE (°C) | V3 (noche) n | V3 SUHI ± SE (°C) |
|---|---:|---:|---:|---:|---:|
| Pucallpa | 104 / 833 | 997 | +4,12 ± 0,05 | 1 625 | +0,72 ± 0,02 |
| Yurimaguas | 13 / 761 | 753 | +3,89 ± 0,06 | 1 308 | +0,69 ± 0,02 |
| Puerto Maldonado | 33 / 815 | 959 | +3,26 ± 0,05 | 1 607 | +0,40 ± 0,02 |
| Tarapoto | 51 / 6 | 510 | +3,19 ± 0,07 | 903 | +0,25 ± 0,03 |
| Moyobamba | 28 / 78 | 939 | +3,11 ± 0,05 | 1 322 | +0,56 ± 0,03 |
| Nueva Cajamarca | 23 / 58 | 827 | +2,83 ± 0,05 | 1 192 | −0,27 ± 0,04 |
| Rioja | 28 / 68 | 928 | +2,81 ± 0,04 | 1 314 | +0,13 ± 0,03 |
| Iquitos | 75 / 1 187 | 646 | +2,78 ± 0,05 | 969 | +0,20 ± 0,02 |
| Tocache | 10 / 126 | 852 | +2,44 ± 0,04 | 1 319 | +0,29 ± 0,03 |
| Tingo María | 13 / 18 | 752 | +1,77 ± 0,04 | 1 049 | −0,06 ± 0,05 |
| Bagua Grande | 18 / 51 | 817 | +0,82 ± 0,06 | 915 | −0,23 ± 0,03 |
| Jaén | 25 / 33 | 742 | +0,50 ± 0,05 | 738 | −0,11 ± 0,04 |
| Chachapoyas | 11 / 0 | — | no resoluble | — | no resoluble |
| La Merced | 11 / 0 | — | no resoluble | — | no resoluble |
| Satipo | 18 / 0 | — | no resoluble | — | no resoluble |

**Tabla S6.** Contraste entre fases y clases de resolución. Los valores de día y de
1 km son medianas sobre el subconjunto de ciudades y años comunes a las dos series,
de modo que la comparación 30 m frente a 1 km es pareada.

| | Día | Noche |
|---|---:|---:|
| SUHI a 30–90 m | **+5,68 °C** | +0,2 a +0,6 °C |
| SUHI a 1 km | +2,48 °C | +0,3 a +0,4 °C |
| Concordancia entre sensores | baja (depende de la escala) | **±0,15 °C entre 4 sensores** |

**Tabla S7.** Tendencia monotónica de SUHI anual MapBiomas: tau de Kendall, valor *p* bilateral y valor *q* ajustado por Benjamini–Hochberg para las quince ciudades.

| Ciudad | Años | Tau de Kendall | p | q |
|---|---:|---:|---:|---:|
| Bagua Grande | 24 | 0.094 | 0.53921 | 0.57772 |
| Chachapoyas | 22 | 0.541 | 0.00026 | 0.00104 |
| Iquitos | 29 | 0.256 | 0.05276 | 0.06088 |
| Jaen | 28 | 0.513 | 0.00007 | 0.00052 |
| La Merced | 41 | 0.359 | 0.00096 | 0.00288 |
| Moyobamba | 28 | 0.418 | 0.00149 | 0.00374 |
| Nueva Cajamarca | 28 | 0.333 | 0.01255 | 0.01883 |
| Pucallpa | 36 | 0.302 | 0.00965 | 0.01609 |
| Puerto Maldonado | 40 | 0.331 | 0.00265 | 0.00567 |
| Rioja | 27 | 0.280 | 0.04101 | 0.05126 |
| Satipo | 38 | 0.329 | 0.00368 | 0.00691 |
| Tarapoto | 37 | 0.417 | 0.00028 | 0.00104 |
| Tingo Maria | 39 | -0.236 | 0.03424 | 0.04669 |
| Tocache | 38 | 0.057 | 0.61502 | 0.61502 |
| Yurimaguas | 34 | 0.533 | 0.00001 | 0.00014 |
