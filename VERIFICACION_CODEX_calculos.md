# Verificacion externa de los calculos y del procesamiento

*Revision de Codex (gpt-6.1-sol, esfuerzo alto) del 30 de noviembre de 2026,
sobre copia local de los 152 ficheros de codigo, los 102 productos de la raiz,
la serie anual de cada ciudad y el texto extraido de los 70 PDF del corpus.
Peticion en `PETICION3` (scratchpad de la sesion). Se entrega sin editar: lo
que de aqui se ha verificado contra los archivos se anota en el propio
repositorio a medida que se corrige.*

**Verificado y corregido ya:** el error de Hamed-Rao del punto 1.2.
`_acf_rangos` declaraba quitar la tendencia y no la quitaba; corregido el
2026-11-30 en `mann_kendall_modificado.py`, las significativas pasan de 15 a 18
de 31 y el factor n/n* queda en 1 en 29 ciudades.

---

**La aritmética central es reproducible, pero el manuscrito todavía no describe de forma fiel todos sus cálculos ni su procesamiento.** Encontré un error efectivo en Mann–Kendall, agregaciones que cambian el significado de los resultados y productos secundarios que pertenecen a muestras, filtros o versiones anteriores.

La categorización debe recuperarse, aunque su justificación necesita corregirse: hay evidencia directa de que la referencia cambia la posición de una ciudad en una escala, pero no de que cualquier escala publicada reúna necesariamente a las 31 ciudades.

No modifiqué archivos ni escribí el artículo.

**1. Verificación de cálculos y procesamiento**

Trabajé directamente con los CSV locales y ejecuté el auditor en modo de lectura. Para los recálculos utilicé los años `publicable` y `valido`, salvo cuando comprobé expresamente el comportamiento de otro filtro.

**Qué se reproduce**

La serie homogénea contiene 1 016 observaciones ciudad-año utilizables: 905 `publicable` y 111 `valido`. Las ciudades tienen entre 9 y 41 años útiles. La descomposición multiciudad conserva exactamente esos mismos años para su serie `mapbiomas`.

| Resultado | Recálculo desde los productos | Dictamen |
|---|---:|---|
| SUHI multianual mínima y máxima | Lamas: 3,2535 °C; Pucallpa: 8,362 °C | Coincide con 3,25–8,36 |
| Mediana de pendientes de la serie completa | 0,3182386 °C/década | Coincide con 0,32 |
| Pendientes positivas, serie completa | 27/31 | Correcto |
| SUHI por era | 0,517738 y 0,650000 °C/década | Coincide con 0,52 y 0,65 |
| Ciudades y pendientes positivas por era | 30 y 31 ciudades; 25 y 28 positivas | Correcto |
| LST urbana por era | 0,606670 y 1,067778 °C/década | Coincide con 0,61 y 1,07 |
| LST forestal por era | 0,351223 y 0,316250 °C/década | Coincide con 0,35 y 0,32 |
| Correlación entre pendientes urbana y forestal | 0,883053 y 0,877995 | Correcta |
| Mediana de cocientes urbano/bosque | 1,647345 y 1,489327 | Aritméticamente correcta |
| Crecimiento del área cartografiada | 1,498509–9,613636 veces | Coincide con 1,5–9,6 |
| R² crecimiento–pendiente de SUHI | 0,000660721 | Coincide con 0,001 redondeado |
| Salto ajustado de SUHI en 2013 | −0,295654 °C; 23/30 negativos | Correcto para ese modelo |
| Prueba binomial bilateral de esos signos | 0,005222879 | Coincide con 0,005 |

Estos resultados reproducen los estimadores ejecutados. Su interpretación requiere las correcciones siguientes.

**1.1. El auditor pasa, pero no verifica lo que su descripción promete**

Ejecuté:

`python -B codigo/audita_manuscrito.py docs/MANUSCRITO_RAET_v5_universo31.md datos/cifras_manuscrito.json`

Devuelve **`FALLOS (0)`**.

Sin embargo:

- No regenera el JSON desde los productos.
- Comprueba que determinadas cifras aparezcan en algún lugar del texto; no que estén asociadas a la variable, muestra, unidad o frase correspondientes.
- Para el salto de SUHI busca su valor absoluto: no protege el signo.
- No contrasta celda por celda las tablas.
- No cubre el panel, buena parte de la sección 3.8, los productos de persistencia ni numerosos resultados de MODIS.
- No detecta que un número sea reproducible pero corresponda a otro estadístico.

Por eso sobreviven afirmaciones contradictorias: diez frente a dieciocho ciudades para MODIS, doce frente a treinta y una para el panel y cifras antiguas del contraste entre sensores.

**Cambio necesario:** convertirlo en una comparación de afirmaciones identificadas —variable, muestra, periodo, unidad, signo y formato— y comprobar también la correspondencia entre productos y JSON. El resultado actual significa «no faltan los literales buscados», no «el manuscrito está verificado».

**1.2. Mann–Kendall: falta quitar la tendencia antes de calcular Hamed–Rao**

Es el error de implementación más importante.

El módulo explica que usa autocorrelaciones de los rangos de la serie **sin tendencia**. Pero `mann_kendall_mod()` llama:

`_factor_hamed_rao(v)`

con los valores originales. `_acf_rangos()` los convierte directamente en rangos: tampoco elimina la tendencia.

Recalculé manteniendo las demás decisiones del módulo y sustituyendo únicamente esa entrada por los residuos de Sen sobre años de calendario:

\[
v_t-\widehat{\beta}_{Sen}(t-t_0).
\]

| Ciudad | p Hamed–Rao ejecutado | p después de quitar la tendencia |
|---|---:|---:|
| Iquitos | 0,15873 | 0,04698 |
| Nueva Cajamarca | 0,08095 | 0,02695 |
| Quillabamba | 0,09586 | 0,00278 |
| Yurimaguas | 0,01322 | 0,00000101 |

Sobre las mismas 31 series, el recuento nominal con `p < 0,05` pasa de **15 a 18**. Las pendientes no cambian.

En Iquitos, por ejemplo, el factor de inflación pasa de 1,98666 a 1. El intervalo calculado por el módulo pasa aproximadamente de **[−0,111; 0,725]** a **[0,005; 0,558] °C/década**.

**Qué cambiar:** corregir la entrada de Hamed–Rao y regenerar todos los valores p e intervalos dependientes: manuscrito, categorización, persistencia y tablas. Los 18 casos son el resultado de esta comprobación puntual, no el recuento definitivo del artículo: todavía deben fijarse la admisión temporal y el tratamiento de comparaciones múltiples.

Hay otras tres inconsistencias:

- El `r₁ = 0,162` del manuscrito no se reproduce como mediana de la autocorrelación de calendario sobre las 31 series homogéneas actuales: obtengo **0,0470** con la función del proyecto. Falta identificar la muestra de la cifra antigua.
- El generador canónico admite ocho años; `build_tendencias_mk.py` exige diez y registra además tres años por década. Por eso Nauta recibe pendiente y p en el manuscrito, mientras el informe de persistencia la declara insuficiente con nueve años.
- `tendencias_mk_modificado.csv` procede de `resumen_anual.csv` y contiene años hasta **2026**. No es una comprobación independiente de la serie homogénea 1985–2025.

También comprobé los intervalos bajo independencia contra `scipy.stats.theilslopes`: la pendiente coincide, pero la selección de posiciones extremas difiere en algunos casos. En San Ramón, el módulo devuelve [0,09200; 0,63167], frente a [0,09182; 0,63333]. Es una diferencia menor de discretización, que conviene armonizar al corregir el módulo.

**1.3. La resta de temperaturas es exacta; la resta de pendientes de Sen no lo es**

`build_descomposicion_suhi.py` declara:

`sen(SUHI) = sen(LST_urb) - sen(LST_bos)`

Esa identidad es falsa. Sen toma una mediana de pendientes por pares, y la mediana no es una operación lineal.

Los propios resultados lo muestran:

- Primera era: 0,60667 − 0,35122 = **0,25545**, mientras la pendiente mediana de SUHI es **0,51774 °C/década**.
- Segunda era: 1,06778 − 0,31625 = **0,75153**, frente a **0,65000**.

Aquí intervienen dos operaciones no lineales: Sen dentro de cada ciudad y la mediana entre ciudades. La discrepancia existe también dentro de ciudades individuales.

**Qué cambiar:** conservar las tres pendientes estimadas por separado y retirar la identidad, los porcentajes de «aporte» construidos con ella y el pie de figura que presenta la separación entre pendientes como pendiente de SUHI. Una descomposición lineal de coeficientes exigiría el mismo modelo lineal, observaciones y ponderaciones para los tres términos.

**1.4. El reparto 69 % común–31 % diferencial no es una atribución válida**

Localicé su cálculo en `build_cambio_decadal.py`. El producto disponible corresponde a **12 ciudades y 36 pares de bloques**, no a las 31.

Reproduje:

- Componente denominada común: **0,86175 °C**.
- Diferencial calculado como mediana de `ΔU − ΔB`: **0,27450 °C**.
- Fracción diferencial: **0,312086**.
- Cambio mediano de SUHI guardado en los mismos pares: **0,36850 °C**.

La discrepancia entre los dos diferenciales procede de restar medianas de bloque calculadas separadamente. En un par, la diferencia entre `ΔU − ΔB` y `ΔSUHI` alcanza **1,0255 °C**.

Además, el término común usa el mínimo de los valores absolutos con el signo urbano. Hay **cinco pares con movimientos de signo contrario**, a los que esa fórmula también asigna un componente común. No representa necesariamente calentamiento compartido.

**Qué cambiar:** retirar el 69/31 del argumento. Una transformación descriptiva coherente podría definir, año a año, \(C=(U+B)/2\) y \(D=U-B\); seguiría sin atribuir \(C\) a un forzamiento regional. El artículo puede sostenerse mostrando los dos niveles y su contraste.

**1.5. Los cocientes de amplificación están bien calculados y mal interpretados**

La distinción del manuscrito entre cociente de medianas y mediana de cocientes es correcta. Reproduje ambos.

El problema es físico e inferencial:

- La pendiente forestal es no positiva en **8/30** ciudades en la primera era y **10/31** en la segunda.
- Los cocientes van aproximadamente de **−1,16 a 6,20** y de **−6,41 a 105,11**.
- En San Ramón, durante la segunda era, el denominador forestal es apenas **0,0075 °C/década**: el cociente ronda 105.

Un cociente entre dos enfriamientos tampoco representa amplificación de calentamiento. El filtro `abs(pendiente_bosque) > 1e-6` evita una división numérica por cero, pero no un denominador estadísticamente indistinguible de cero.

**Qué cambiar:** retirar «amplificación de un forzamiento compartido» y «rasgo estable del régimen». Como máximo, guardar los cocientes descriptivos en suplemento. No hace falta este resultado para el artículo propuesto.

**1.6. El panel usa Dynamic World y no permite comparar dos causas independientes**

`build_drivers.py` utiliza:

- SUHI y referencia de `resumen_anual_dw.csv`, **2016–2025**.
- Área de `mask_impermeable_<año>.tif`, correspondiente al numerador DW moderno.
- Variables centradas por ciudad y posteriormente estandarizadas en el conjunto.
- Regresión por mínimos cuadrados, sin efectos de año ni estimación de errores dependientes.

La descomposición multiciudad contiene exactamente **278 filas DW de 31 ciudades**. Con ellas reproduje la correlación entre anomalías de SUHI y referencia forestal: **ρ = 0,285952**, p nominal = **1,24777·10⁻⁶**.

No pude reconstruir los coeficientes de área ni el R²: falta en esta copia la tabla de las áreas DW efectivamente introducidas, y los rásteres no están disponibles. El área MapBiomas del CSV de coberturas no sustituye ese insumo.

El cociente 0,264/0,105 = **2,51** es correcto; no cuantifica importancia causal. La temperatura forestal forma parte de la propia respuesta \(SUHI=U-B\). Las correlaciones impresas como «parciales» son correlaciones simples de las anomalías.

**Qué cambiar:** declarar fuente DW, ecuación, estandarización y dependencia. Propongo retirar el panel del cuerpo principal. Su verificación completa requeriría exportar las 278 filas con las áreas realmente usadas.

**1.7. El contraste de crecimiento reproduce el R², pero mezcla periodos**

Recalculé los cuatro R² de la Tabla 7 desde `drivers_cobertura_multiciudad.csv`; coinciden con el JSON.

Sin embargo, el código toma el primer y último año **disponibles de cobertura**, aunque su comentario diga «útiles». En quince ciudades el inicio no coincide con el primer año térmico útil.

El caso más claro es Nauta:

- Crecimiento de cobertura desde **1985**.
- Pendiente térmica estimada únicamente con nueve años útiles desde **2016**.

La etiqueta «último año / 1985» tampoco vale para todas las ciudades: algunas coberturas empiezan después.

Los comentarios llaman a ciertas pendientes «puntos de fracción», pero las calculan con hectáreas: su unidad es **ha/década**. La pérdida acumulada es una diferencia neta de superficie forestal, no la suma de todas las pérdidas.

**Qué cambiar:** repetir la asociación sobre periodos compatibles y respuestas que traten la transición instrumental. Mientras tanto, R² = 0,00066 describe ese ajuste; no refuta en general una influencia urbana. El intervalo de Fisher para r, suponiendo ciudades independientes, es aproximadamente **[−0,377; 0,332]**.

**1.8. La ecuación de bloque está bien despejada, pero recibe otra σ**

La ecuación

\[
B=(\sigma\sqrt 2/|\tau|)^{2/3}
\]

es algebraicamente correcta bajo los supuestos descritos.

El código estima como «ruido anual» **sd de las diferencias entre años consecutivos**. Bajo independencia:

\[
sd(Y_t-Y_{t-1})=\sqrt2\,\sigma_Y.
\]

Después introduce esa cantidad como si fuera \(\sigma_Y\) y vuelve a multiplicar por \(\sqrt2\). Se duplica ese factor.

Con los insumos actuales, los **13,304 y 5,888 años** se reproducen. Dividir previamente sd(Δ) por \(\sqrt2\) daría aproximadamente **10,56 y 4,67 años**, pero **no los propongo como valores corregidos definitivos**: hay autocorrelación, bloques incompletos y agregación mediante medianas, cuyo error no es en general σ/√B.

Además:

- El barrido usa medianas y magnitudes absolutas de cambios observados, que incluyen variabilidad y ruido; no es una validación independiente de detectabilidad.
- `barrido_bloques.csv` y `cambio_decadal.json` pertenecen al análisis antiguo de doce ciudades.
- El producto guardado identifica **20 años para Landsat y 5 para MODIS**, no 20 y 7.
- Su umbral señal/ruido ≥1 no equivale a una prueba con significación y potencia prefijadas.

**Qué cambiar:** retirar del artículo la longitud mínima como resultado cerrado. Las décadas pueden emplearse para visualizar, con cobertura declarada; la inferencia debe descansar en el análisis temporal corregido.

**1.9. El filtro obligatorio todavía se incumple en el análisis de ruido**

`build_cifras_manuscrito.py`, la descomposición y el lector Landsat de `analisis_diurno_nocturno.py` admiten correctamente `FLAGS_UTILES`.

Pero `build_ruido_landsat_modis.py` excluye banderas por prefijo y **admite `cobertura_baja_limpio`**.

No es marginal: el producto de ruido presenta para Nauta **20 años comunes, 2000–2021**. La serie formal tiene en ese intervalo solo **cinco años útiles**; los otros quince son diagnósticos. Localicé otros seis años diagnósticos potencialmente admitidos en las ciudades del producto pareado.

`analisis_historico.load_series()` presenta el mismo problema de exclusión por lista, aunque algunas funciones posteriores vuelven a filtrar.

También persisten cifras antiguas:

| Magnitud de las 18 ciudades del producto actual | Valor |
|---|---:|
| Observaciones Landsat, mediana | 10,5 |
| Observaciones MODIS, mediana | 130,0 |
| Nivel Landsat, mediana | 5,4875 °C |
| Nivel MODIS, mediana | 2,2825 °C |
| Ruido Landsat | 1,092 °C |
| Ruido MODIS | 0,3215 °C |

Por tanto, las cifras **110,2 observaciones**, **4,83 frente a 2,67 °C** y cociente observado **3,66** no describen este producto.

Con sus valores actuales, el cociente de ruidos es **3,397** y la predicción basada en conteos, **3,519**. La desviación es −3,47 %, no +13 %. Tampoco esos conteos representan observaciones independientes equivalentes: uno procede del inventario de escenas y el otro de un promedio espacial de conteos MODIS.

**Qué cambiar:** aplicar el filtro único y regenerar el contraste. Las cifras actuales no deben trasladarse a la nueva estructura.

**1.10. P95: se publicó una diferencia de medianas como mediana de amplitudes**

El generador calcula:

\[
\operatorname{mediana}(C_t)-\operatorname{mediana}(A_t).
\]

El texto lo presenta como la amplitud anual típica:

\[
\operatorname{mediana}(C_t-A_t).
\]

Como la referencia se cancela dentro de cada año, la segunda expresión caracteriza directamente \(P95_{urb,t}-P50_{urb,t}\).

| Magnitud | Publicada | Mediana de la diferencia anual |
|---|---:|---:|
| Mediana entre ciudades | 4,052 °C | **4,1065 °C** |
| Iquitos | 9,4455 °C | **9,536 °C** |
| Nauta | 8,895 °C | **8,602 °C** |

**Qué cambiar:** utilizar diferencias anuales pareadas y después agregarlas. Mantener el resultado como cola cálida espacial del compuesto anual, sin interpretación de exposición humana. Tampoco es el P95 temporal de escenas: este se calcula espacialmente sobre la **mediana temporal anual**.

**1.11. UTFVI: las fracciones publicadas no forman una distribución**

`build_categoria_islas.py` calcula la mediana temporal de cada clase por separado. `build_cifras_manuscrito.py` suma después las medianas de las clases 1–3.

Eso no equivale a calcular anualmente la fracción conjunta 1–3 y tomar su mediana.

Comprobaciones:

- Las seis fracciones medianas suman entre **0,92447 y 1,00312** según la ciudad.
- La fracción conjunta anual 1–3 queda por debajo del 10 % en **14 ciudades**, no quince.
- En Rioja pasa del **36,32 % publicado al 38,63 %**.
- La clase dominante es la 6 en **24 ciudades** y la 4 en **siete**: no todas comparten la peor clase.

El código ya calcula correctamente una mediana de la fracción conjunta 4–6 en otro campo. Puede obtenerse su complemento para 1–3 si se conserva exactamente la misma muestra anual.

Hay además una precaución bibliográfica: el código emplea Kelvin y la media del AOI. `guha2018_lst_ndvi_ndbi_utfvi` expresa su fórmula con temperaturas Celsius. Un cociente de temperaturas no es invariante a ese cambio de origen. No deben trasladarse resultados o umbrales entre convenciones sin comprobarlos.

La referencia incompleta «Zhang, Balzter, Liu y Chen, 2006» del manuscrito tampoco queda respaldada: la referencia 28 de `liu_zhang2011_landsat_aster_hong_kong` remite a **Zhang, Y., sobre recuperación de LST de CBERS-02**. Falta verificar el original.

**Qué cambiar:** corregir la agregación, identificar fórmula y fuente exactas y retirar las etiquetas ecológicas como conclusiones medidas.

**1.12. La sección de referencia mezcla productos y contiene recuentos incorrectos**

Al excluir estrictamente las tres localidades ajenas al universo, obtengo:

| Resultado de los productos existentes | Manuscrito | Recálculo filtrado |
|---|---:|---:|
| Pendiente del estrato forestal | 0,77 °C/década; 32 ciudades | **0,7295; 30 ciudades** |
| Diferencia de pendientes mosaico–bosque | 0,13; 23/27 positivas | **0,126; 22/26** |
| Diferencia térmica inundable–tierra firme | 0,00; 14 ciudades | **0,00; 15 ciudades** |

El mosaico mantiene una diferencia mediana de **0,96 °C en 29 ciudades**.

No encontré en `codigo/` el generador de esos dos productos por estratos. Sus conteos de años alcanzan varias décadas: no corresponden íntegramente al periodo 2016–2025 que anuncia la sección. No puedo verificar su filtro ni su inferencia sin esa procedencia.

Además, multiplicar fracciones de clases por diferencias de sus medianas no permite calcular el desplazamiento de la **mediana** de una mezcla. El supuesto sesgo de +0,3–0,4 °C necesita recalcular la referencia, no aproximarla así.

La comprobación de persistencia sí aporta ese recálculo:

- Mediana de cambio de nivel del producto agregado: **+0,5324 °C**.
- Mediana de cambio de Sen: **+0,00225 °C/década**, con muestras propias.
- Sobre años útiles comunes, mediana entre ciudades de las diferencias anuales de SUHI: **+0,5639 °C**.
- Sobre esos años comunes, diferencia de medianas: **+0,5264 °C**.

Son estimandos distintos. El informe no debe intercambiarlos.

Tampoco se reproduce «positivo en todas las ciudades en la comparación pareada»: **Nauta da −0,012 °C** con la mediana de diferencias anuales. Por tanto, «cota inferior» no es una propiedad matemática garantizada para cada ciudad.

La comprobación histórica pendiente en mi propuesta anterior **ya está hecha**. Su límite real es otro: diecisiete localidades tienen años cartográficos ausentes y Quillabamba conserva **250 píxeles**, por debajo del umbral declarado de 1 000. Persistencia significa persistencia en los años disponibles, no necesariamente en los 41.

La reproducción de la variante original coincide en banderas, pero no es literalmente exacta en todos los valores: encontré diferencias superiores al redondeo de 0,001 °C en cuatro ciudades, con máximo de **0,0596 °C en Yurimaguas**. Sin rásteres no puedo resolver su origen.

**Qué cambiar:** sustituir la sección 3.8 por la sensibilidad basada en las series de persistencia, corregir sus agregaciones y volver a calcular su incertidumbre tras reparar Mann–Kendall.

**1.13. Correspondencia entre texto y cadena ejecutada**

| Elemento | Qué ejecuta el código | Corrección necesaria |
|---|---|---|
| Recuperación Landsat | Escala `ST_B6` o `ST_B10` de Collection 2 Level 2: `DN·0,00341802 + 149 − 273,15` | No describirla como ejecución del algoritmo de Ermida |
| Explicación de 2013 | Utiliza una banda térmica por familia | Retirar el mecanismo basado en dos bandas TIRS |
| Resolución Landsat | Rejilla de 30 m; soporte térmico original distinto entre sensores | Diferenciar rejilla y resolución térmica |
| Numerador homogéneo | Clase 24 anual con apertura morfológica | Describir una máscara de infraestructura urbana; no impermeabilidad fraccional medida |
| Numerador del panel paralelo | `mask_urbano_max`, envolvente fija | No llamarlo el mismo dominio impermeable anual mantenido fijo |
| Referencia original | Probabilidades DW multianuales de estación seca, restricciones topográficas y exclusión de borde | Una probabilidad multianual alta no demuestra persistencia año por año |
| Cobertura urbana para QC MapBiomas | Se mide sobre `urbano_t`, mientras SUHI usa `impermeable_mb` | Recalcular cobertura sobre el numerador efectivo o explicar y medir la discrepancia |
| Composición Landsat | Mediana temporal por píxel del año calendario, seguida de estadísticos espaciales | No presentarla como mediana de SUHI por escena |
| Composición MODIS | Media temporal conjunta de Terra y Aqua | No asignarle una sola ventana horaria ni llamarla mediana temporal |
| QC MODIS | Bits 0–1 ≤1 y bits 6–7 ≤1 | La nota de `report.py` que dice bits 0–1 =0 está desactualizada |
| Agregación MODIS | Panel impermeable fijo y bosque al 50 %; mínimo efectivo de cinco valores finitos por dominio | No describirla como el dominio urbano anual de Landsat |
| Soporte débil | El productor marca debilidad, pero `rejilla.suhi_local()` devuelve ausencia por debajo de cinco | Resolver la contradicción «se publica marcado» frente a supresión efectiva |

El control anual `quality_flag()` actúa en este orden: mínimo de escenas; descarte térmico; cobertura ≥0,90 o ≥0,60; nivel diagnóstico ≥0,40; descarte restante. Reproduje **todas las banderas** de los CSV homogéneos con el umbral relativo vigente.

Ese umbral es `max(12 °C, mediana local de referencia − 3 °C)`. La descripción del manuscrito como umbral forestal ajustado por altitud corresponde a una etapa anterior. El cribado **por escena** sí conserva un umbral altitudinal y un contraste P95–P05 de 4–20 °C cuando hay suficiente cobertura.

Entre los 73 descartes anuales físicos, 72 presentan referencia fría respecto al umbral local y uno SUHI no positiva. El filtro SUHI≤0 selecciona por la respuesta: debe justificarse y mostrarse su sensibilidad, aunque su incidencia actual sea pequeña.

Hay otros límites de trazabilidad:

- `n_escenas_landsat` procede del inventario **anterior** al cribado físico; el conteo posterior se guarda aparte. El mínimo anual no garantiza tres escenas aceptadas.
- Las fechas y fracciones estacionales derivadas del inventario tampoco identifican necesariamente las escenas que compusieron el año.
- Tras cuatro fallos de evaluación, el cribado devuelve la colección sin cribar. Sin registros no puedo saber dónde ocurrió.
- `ST_QA_STRICT_K = 3` está declarado, pero no encontré su aplicación; la cadena térmica usa 5 K.
- La vía local y la vía GEE de agregación gruesa no emplean necesariamente la misma rejilla. Su equivalencia numérica no está demostrada.
- `fraccion_mascara()` convierte todo valor `>0` en pertenencia, incluido un posible nodata 255. Es un defecto potencial verificable en el código; sin rásteres no puedo cuantificar su efecto.

**1.14. El ajuste de 2013 se reproduce; su atribución instrumental sigue pendiente**

Reproduje los coeficientes y las pruebas de signos de la Tabla 5. Eso verifica el ajuste, no su origen.

Una tendencia exactamente lineal, incluida como término del propio modelo, no genera por sí misma un salto: el coeficiente del indicador de corte sería cero sin ruido. Un perfil amplio puede recoger curvatura, cambios de pendiente, episodios compartidos o composición del muestreo. Su anchura no identifica una causa de forma exclusiva.

Las ciudades tampoco son réplicas instrumentales independientes: comparten condiciones climáticas y, en algunos casos, escenas.

La comparación de ventanas usa diferencias de medianas regionales. Si primero calculo el cambio de ventana de cada ciudad y después su mediana, obtengo para SUHI **+0,037 °C**, frente a **−0,040 °C** con el orden ejecutado. Es una decisión legítima de agregación, pero debe declararse.

**Qué cambiar:** escribir «cambio de nivel coincidente con la transición» y conservar la separación por eras como precaución. La atribución exige adquisiciones solapadas o intercalibración que esta copia no permite realizar. También debe corregirse «2013, 2014 y 2016, tres años contiguos».

Quedan sin verificar desde sus insumos primarios: las ocho intervenciones sobre compuestos, la comparación anterior/después de agregación por presencia, las áreas DW del panel y los resultados anuales originales de MODIS. Hay resúmenes y código, pero faltan los rásteres o las series de entrada correspondientes.

**2. Literatura nueva y corrección de mis conclusiones anteriores**

Las claves siguientes corresponden a los nombres de fichero, sin prefijo temático ni extensión.

**Qué confirma Stewart y qué debo retirar**

Retiro mi afirmación de que Stewart seguía inaccesible. También retiro que su lectura pendiente deba bloquear ahora la introducción.

`stewart2011_critica_metodologia_uhi` examina 190 estudios mediante nueve criterios. Confirma la necesidad de definiciones operativas, metadatos, representatividad, observaciones comparables y control de factores meteorológicos y superficiales.

Pero su universo es **UHI de dosel, nocturna y medida desde tierra**; excluye explícitamente los estudios de teledetección, superficiales y diurnos. Sus resultados no constituyen una auditoría directa de la SUHI satelital.

Por tanto:

- **Se confirma** mi exigencia de describir exactamente dominios, horarios, productos y controles.
- **Se matiza** el uso de Stewart como fundamento directo del diseño: sus principios son pertinentes, sus porcentajes de deficiencia no se trasladan a este campo.
- **Debe retirarse** cualquier lectura según la cual prescribe bosque intacto como referencia universal o demuestra que la referencia domina sobre el crecimiento urbano.
- **Se mantiene** que medir contra bosque es una elección explícita del estudio, defendible por su pregunta regional.

`stewart2014_evaluacion_esquema_lcz` refuerza la utilidad de describir estructura, cobertura y humedad. Tampoco obliga a incorporar una clasificación LCZ que este trabajo no ha medido.

**Referencia y escala: el posicionamiento que ahora puede sostenerse**

| Literatura disponible | Consecuencia para este artículo |
|---|---|
| `voogt_oke2003_thermal_rs`, `weng2009_tir_urban_climate` | La temperatura superficial depende de geometría, escala y superficie observada; una correlación entre sensores no demuestra intercambiabilidad |
| `imhoff2010_uhi_across_biomes` | El contexto ecológico cambia la magnitud; documenta aproximadamente 8 °C estivales diurnos en ciudades de biomas forestales templados |
| `peng2012_suhi_419_ciudades` | Día y noche tienen controles diferentes; sus medias urbano–suburbanas no son equivalentes a medianas contra bosque persistente |
| `yao2018_influencia_datos_metodo_suhii` | Referencia, elevación, agua y plataforma alteran nivel y tendencia; apoya controles específicos, no una corrección universal |
| `clinton_gong2013_modis_suhi_sinks` | El signo expresa un contraste con el entorno; las islas frías no son por definición errores |
| `manoli2019_magnitud_uhi_clima_poblacion`, `zhao2014_local_background_climate` | Evapotranspiración y eficiencia convectiva dependen del clima; no justifican atribuir toda diferencia a evaporación |
| `silverio2015_amazonia_forzamiento_superficie` | Las transiciones forestales amazónicas modifican el balance energético; ofrece contexto físico, no atribución de las tendencias de estas ciudades |
| `lefevre2025_uhi_tropicos_revision` | Confirma la concentración de investigación en grandes metrópolis y la menor representación de ciudades tropicales pequeñas y medianas |

Debo retirar «magnitudes sin equivalente templado»: Imhoff ofrece un contraejemplo. También «bosque húmedo intacto, línea base más fría posible»: ni la integridad está medida por esa clasificación ni se ha demostrado un mínimo térmico universal.

La lectura de `carrillo2021_deforestacion_suhi_ciudad_tropical` exige otra corrección. El trabajo estudia Mérida y relaciona deforestación con cambios de LST y distribución de SUHI; no debe citarse como experimento que aísla el sesgo de un anillo de referencia mientras mantiene constante la ciudad. La clave conserva 2021, pero la edición del artículo indica **2022**, con publicación electrónica en 2021.

**Comparaciones de magnitud legítimas**

| Antecedente | Comparación admisible |
|---|---|
| `angeles2019_suhi_iquitos` | Antecedente local imprescindible: máximos mensuales de 1,51 °C diurnos y 0,80 nocturnos, MODIS a 0,05° y referencia IGBP; no dividirlos por los niveles multianuales actuales para afirmar amplificación |
| `flores2016_suhi_tropical_modis` | Su contraste P95 urbano–mediana rural respalda conservar el estimador de cola cálida; resolución, referencia y estadístico impiden equipararlo a la SUHI central |
| `2024_uhi_ciudad_amazonia_oriental_isprs` | Belém: +1,5 °C de LST media entre dos escenas; no equivale a una tendencia de SUHI ni a una pendiente estimada con una serie anual |
| `carrillo2021_deforestacion_suhi_ciudad_tropical` | Los 2,36–3,94 °C posteriores a deforestación son cambios asociados a conversión del suelo; no son medianas urbanas multianuales comparables |
| `scott2018_uhi_menor_bajo_calor` | Apoya conceptualmente que el contraste puede reducirse mientras aumenta la temperatura; sus estaciones de aire no sirven para calibrar magnitudes de SUHI |

El hueco defendible es **una caracterización conjunta de ciudades amazónicas peruanas de distintos tamaños, con una definición urbana anual explícita, seguimiento de ambos términos térmicos y sensibilidad medida a la persistencia de la referencia**. El corpus respalda su pertinencia; no basta para proclamar que es la primera serie mundial de esta clase.

Liu et al. (2023) sigue pendiente. Falta contrastar sus siete referencias, periodos, tratamiento del cambio urbano, incertidumbre y resultados sobre tendencias. Hasta leerlo, no afirmaría superioridad respecto de sus alternativas ni le atribuiría recomendaciones detalladas.

Finalmente, el inventario bibliográfico necesita depuración. Encontré tres claves cuyo contenido corresponde a otros trabajos:

- `chakraborty2020_base_datos_suhi_eeuu`: artículo de Kolarik y colaboradores sobre vegetación de sabana mediante UAS.
- `agam2007_tsharp_sharpening_termico`: Wardlow y colaboradores sobre clasificación de cultivos con MODIS.
- `zhan2013_desagregacion_lst_revision`: Pflugmacher y colaboradores sobre biomasa, perturbación y recuperación forestal.

No deben citarse bajo los autores sugeridos por sus nombres de fichero. `BIBLIOGRAFIA.md` también conserva un inventario anterior.

**3. Decisión sobre la categorización**

**La incorporaría**, dentro del resultado sobre magnitud y sensibilidad a la referencia, sin sección autónoma de severidad. Mi propuesta anterior la omitió y debe corregirse.

Conviene distinguir las tres preguntas del encabezado del script, corrigiendo sus interpretaciones:

1. **Intensidad central:** mediana urbana menos mediana forestal.
2. **Cola cálida:** P95 urbano menos la misma referencia.
3. **Posición respecto a la media del AOI:** distribución UTFVI, dependiente de esa media y de la convención de cálculo.

La segunda no mide exposición personal y la tercera no acredita degradación ecológica.

**La saturación de escalas necesita una afirmación específica**

Con la referencia original, el argumento «las 31 están por encima de 4 °C» es falso: **30 superan 4 °C y Lamas tiene 3,25**.

Sí existe una escala concreta en la literatura disponible que cierra por encima de 3 °C: la aplicada en Mérida por `carrillo2021_deforestacion_suhi_ciudad_tropical`. Al aplicar sus cortes numéricos, las 31 medianas originales quedan en el intervalo superior. Debe explicarse que el estadístico, referencia y agregación del antecedente difieren: es una prueba de capacidad discriminante de esos cortes, no una clasificación validada.

Con la referencia persistente, las estimaciones disponibles van de **4,3059 a 8,5630 °C** y las 31 superan 4 °C, incluyendo el caso de soporte insuficiente de Quillabamba, que debe marcarse.

El ejemplo decisivo es **Lamas: 3,25 → 4,31 °C**. Una modificación de la referencia desplaza la misma ciudad a través del corte de 4 °C. Eso demuestra sensibilidad de la categoría a la referencia. No demuestra que el bosque sea la superficie más fría posible ni que ninguna escala imaginable pueda discriminar.

**Forma de incorporación**

- Presentar los valores continuos como resultado principal.
- Añadir una comparación breve con cortes publicados cuya variable y unidades estén verificadas.
- Mostrar cambios de intervalo entre referencias manteniendo los mismos cortes.
- Situar esta lectura en Resultados, junto a la sensibilidad de referencia, y discutir después su comparabilidad.

Los cuartiles calculados por el script son correctos: **4,916; 5,397; 6,2725 °C**, con grupos de **8, 7, 8 y 8 ciudades**. No son intervalos de severidad ni de confianza. Cambiaría «moderada», «alta», «muy alta» y «extrema» por **Q1–Q4 del contraste observado**.

No mantendría esos cuartiles como un resultado principal adicional: sirven para ordenar una figura o una tabla. Deben recalcularse sobre una ventana comparable y una referencia final; los cortes actuales mezclan historiales de duración muy distinta.

**Qué recuperaría de los índices descartados**

- **P95 y P95−mediana:** sí, con agregación anual pareada y descripción térmica.
- **UTFVI:** un diagnóstico suplementario corregido sobre concentración de clases y dependencia del AOI. Una frase en discusión puede explicar su escasa discriminación; no recuperaría su mapa como figura principal.
- **Contrastes por cobertura, método D:** útiles como diagnóstico de referencia si se recupera su procedencia.
- **RSEI, CEV y clasificaciones sanitarias:** siguen fuera. Su condición de índices derivados no era por sí misma una razón suficiente para descartarlos; la razón pertinente es su distancia respecto a la pregunta y la ausencia de validación necesaria.

**4. Propuesta mejorada**

Título:

**«Isla de calor superficial urbana diurna frente al bosque en 31 ciudades amazónicas peruanas»**

La introducción debe construir esta secuencia:

1. **Hace falta medir el contraste térmico superficial en estas ciudades.** La evidencia tropical está distribuida de forma desigual y las ciudades pequeñas y medianas reciben menos atención; apoyo en `lefevre2025_uhi_tropicos_revision`.
2. **Hay antecedentes regionales, pero responden a preguntas y escalas distintas.** Iquitos, Belém y las ciudades brasileñas de Flores permiten definir qué se conoce sin presentar la Amazonía como un espacio sin investigación.
3. **Medir frente al bosque tiene sentido regional y requiere explicitar qué bosque.** Apoyo en `imhoff2010_uhi_across_biomes`, `manoli2019_magnitud_uhi_clima_poblacion` y `silverio2015_amazonia_forzamiento_superficie`; definición operativa y comparabilidad apoyadas en Stewart, Martín-Vide y Yao.
4. **Falta una descripción conjunta de magnitud, variación temporal y términos del contraste para estas 31 ciudades.** El estudio llena ese hueco y cuantifica cuánto cambia la lectura al restringir la referencia a cobertura persistente.
5. **Objetivo:** caracterizar SUHI diurna y distribución térmica urbana con Landsat; seguir ciudad y bosque por separado; evaluar sensibilidad de referencia y realizar un contraste delimitado con MODIS.

El crecimiento urbano sería contexto o análisis secundario. ENSO y Atlántico no organizarían la introducción ni serían condiciones para publicar este artículo.

| Apartado | Qué afirma y con qué evidencia |
|---|---|
| **1. Introducción** | Justifica medir SUHI en las ciudades amazónicas peruanas mediante la desigual cobertura de investigación y los antecedentes regionales disponibles |
| **2.1. Área y universo** | Define las 31 ciudades y sus subregiones mediante los criterios geográficos y poblacionales adoptados |
| **2.2. Datos y procesamiento térmico** | Describe exactamente Collection 2 Level 2, QA, cribado, composición anual y soportes térmicos mediante el código verificado |
| **2.3. Dominios urbanos y forestales** | Diferencia infraestructura urbana anual, panel fijo y referencia persistente mediante máscaras, restricciones y conteos de soporte |
| **2.4. Indicadores, categorías y calidad** | Define SUHI central, cola cálida, diferencias pareadas y cortes de clasificación, con admisión explícita de años y soporte |
| **2.5. Análisis temporal y sensibilidad** | Estima pendientes e incertidumbre corregidas por era y compara referencias sobre años comunes |
| **2.6. Contraste MODIS** | Delimita productos, mezcla horaria, dominios fijos y ciudades resolubles para comparar estimaciones a rejilla kilométrica |
| **3.1. Magnitud y distribución térmica** | Describe niveles y cola cálida por ciudad sobre una ventana reciente común, con años efectivos y soporte |
| **3.2. Sensibilidad a la referencia y categorización** | Cuantifica desplazamientos continuos y entre intervalos publicados usando las variantes original y persistente |
| **3.3. Evolución de SUHI y de sus términos** | Presenta las tres pendientes por separado y por era, con incertidumbre y sin atribución porcentual |
| **3.4. Contraste con MODIS** | Describe diferencias pareadas entre productos y cierra con un resultado nocturno breve y heterogéneo |
| **4.1. Comparación regional** | Sitúa las magnitudes frente a antecedentes con sus diferencias de estadístico, referencia, hora y periodo |
| **4.2. Interpretación de referencia y categorías** | Explica por qué cambiar la referencia altera niveles y categorías, sin convertirlas en severidad |
| **4.3. Limitaciones** | Delimita cielo claro, muestreo desigual, incertidumbre cartográfica, transición instrumental y soporte |
| **5. Conclusiones** | Recoge únicamente magnitudes, cambios y sensibilidades respaldados por los productos finales |

Para cumplir la definición acordada de bosque estable, propongo que la **referencia persistente fija sea la principal**, con la original como sensibilidad. No se seleccionaría por temperatura. Quillabamba permanece en el universo, pero su estimación debe señalarse como de soporte insuficiente; no recibiría una categoría firme ni entraría silenciosamente en inferencias que exijan el mínimo de soporte.

La ventana reciente **2013–2025** permite mantener las 31 ciudades dentro de una misma era, con los años efectivos de cada una declarados. La elección y sus requisitos deben fijarse antes de recalcular niveles y cuartiles.

**Figuras y tablas**

Mantendría cuatro figuras y dos tablas principales:

| Material | Decisión |
|---|---|
| **Figura 1. Localización y soporte** | Crear: 31 ciudades, subregiones, disponibilidad temporal y subconjunto MODIS |
| **Figura 2. Magnitud y sensibilidad** | Reconstruir la antigua 6: SUHI central y cola cálida; cambio entre referencias y cortes publicados verificados, sin UTFVI |
| **Figura 3. Evolución térmica** | Conservar la función de la antigua 2 y rehacerla con los tres estimadores separados, eras e intervalos |
| **Figura 4. Landsat–MODIS** | Crear tras corregir filtros; diferencias entre productos, soporte y breve panel nocturno |
| **Tabla 1. Datos y decisiones** | Reducir la antigua tabla de sensores a Landsat y MODIS, con producto, soporte, composición, máscaras y QC |
| **Tabla 2. Síntesis temporal** | Reconstruir la antigua 6: pendientes de los tres términos, intervalos y tamaños muestrales; sin amplificación |

Destino del material restante:

- **Figura 1 antigua:** retirar el esquema de seis sensores.
- **Figura 3 antigua:** diagnóstico suplementario del cambio de nivel, sin atribución instrumental cerrada.
- **Figura 4 y Tabla 7 antiguas:** retirar del cuerpo; suplemento opcional después de repetir el crecimiento sobre periodos compatibles.
- **Figura 5, Tablas 4 y 8:** retirar el patrón multisensor.
- **Figura 7:** sustituir por persistencia y efecto efectivo sobre SUHI.
- **Tabla 3:** reconstruir como tabla suplementaria completa, incorporando años efectivos, soporte, resultados continuos y categorías descriptivas.
- **Tabla 2 antigua y Tabla 5:** trasladar solo su contenido metodológico o diagnóstico pertinente al suplemento.
- **UTFVI:** una tabla suplementaria corregida; sin mapa principal.

Sin la agregación controlada de las mismas observaciones Landsat no llamaría a la Figura 4 «efecto de resolución». Puede publicarse como contraste entre productos, explicitando los factores que cambian simultáneamente.

**Orden de ejecución y condiciones de escritura**

| Orden | Trabajo | Qué queda bloqueado hasta cerrarlo |
|---|---|---|
| **1** | Corregir Hamed–Rao, armonizar intervalos y fijar admisión temporal | Recuentos de significación e incertidumbre |
| **2** | Aplicar `FLAGS_UTILES` a todos los consumidores y separar productos homogéneos de híbridos o hasta 2026 | Comparaciones de ruido y cualquier síntesis reutilizada |
| **3** | Verificar conteos posteriores al cribado y cobertura sobre el numerador efectivo | Afirmaciones de mínimo de escenas y calidad espacial |
| **4** | Consolidar la referencia persistente, sus años disponibles y el tratamiento de soporte insuficiente | Magnitudes principales y clasificación definitiva |
| **5** | Recalcular niveles recientes, P95−mediana y cambios pareados entre referencias | Resultado de distribución térmica y categorías |
| **6** | Regenerar tendencias por era y sensibilidad de referencia | Resultado temporal y conclusiones sobre robustez |
| **7** | Reconstruir MODIS con filtros y muestras documentados | Contraste diurno y frase nocturna |
| **8** | Cerrar figuras, tablas, procedencia y auditor de afirmaciones | Resumen, discusión cuantitativa y conclusiones |
| **9** | Escribir el artículo | Solo con los resultados anteriores cerrados |

No se necesitan para este artículo el panel explicativo, los porcentajes común–diferencial, los cocientes de amplificación ni la longitud mínima de bloque. Tampoco necesitan sostenerlo la atribución del cambio de 2013, la exposición humana o la atribución oceánica.

Liu sigue pendiente para cerrar la comparación bibliográfica específica. Su ausencia no impide corregir los cálculos ni preparar esta estructura; sí impide presentar como novedoso, en términos generales, que la elección de referencia modifica la SUHI.
