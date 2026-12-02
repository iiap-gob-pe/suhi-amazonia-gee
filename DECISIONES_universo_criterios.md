# Registro de decisiones: universo de ciudades y criterios de selección

**Sesión del 2026-11-17 y 2026-11-18.** Una línea por decisión, con quién la
sostiene y dónde está implementada. Sirve para no volver a discutir lo ya
discutido y para que un revisor siga el rastro.

Documentos relacionados: [`JUSTIFICACION_CRITERIOS.md`](JUSTIFICACION_CRITERIOS.md)
(derivación de cada umbral), [`METODOLOGIA_GEE_variante.md`](METODOLOGIA_GEE_variante.md)
§2 (la versión normativa), `<data>/LEEME.md` (las fuentes y las salidas).

---

## 1. Qué es una «ciudad amazónica» — C1

| | |
|---|---|
| **Decisión** | Es ciudad o pueblo amazónico el centro poblado cuyo punto cae dentro del polígono de la **región natural Selva**, y cuya categoría oficial del IGN es CIUDAD, VILLA o PUEBLO. |
| **Sustituye a** | Bandas de altitud (<400 m Selva Baja, 400–1 000 m Selva Alta). |
| **Por qué** | Las bandas no declaraban **sobre qué superficie** se medía la cota. Medida sobre el AOI, La Merced daba 1 464 m: incumplía su propio criterio mientras se contaba entre las doce. Un polígono oficial no tiene esa ambigüedad y lo reproduce un tercero con una intersección espacial. |
| **Fuente** | GEOPERÚ (PCM–SGTD, IDE PERÚ), capa `peru_regiones_` (REG0305). Selva = 779 514 km². |
| **Implementado en** | `build_universo_selva.py` |
| **Resultado** | De 136 587 centros poblados, 2 886 son ciudad/villa/pueblo y **471 cumplen C1**. |

**Decisión asociada — qué cartografía.** Las dos cartografías oficiales no
coinciden en el piedemonte: 821 candidatos caen en ecorregión amazónica del
MINAM y 471 en la región natural Selva, con 456 en común; la diferencia son
353 puntos que el MINAM llama *Selva Alta (Yungas)* y las regiones naturales
llaman Sierra. **Se usa la región natural y se declara.**

**Decisión asociada — la subregión Alta/Baja.** Va por la **cota de 400 m de
Pulgar Vidal sobre la elevación mediana del AOI**, no por la ecorregión del
MINAM, porque esa cartografía mapea como Bosque Tropical Amazónico los fondos
de valle del Alto Mayo y del Huallaga (500–950 m) y pondría a Moyobamba, Rioja,
Nueva Cajamarca, Satipo y Tocache en Selva Baja. El Censo 2017 lo confirma por
otra vía: les asigna **Rupa Rupa**. *Las etiquetas del manuscrito eran
correctas.*

---

## 2. El orden de los criterios: C2 y C3 intercambiados

| | |
|---|---|
| **Decisión** | **C2 = consolidación urbana**, **C3 = umbral poblacional** (antes al revés). |
| **Por qué** | La mancha urbana contigua **define** la aglomeración, y la aglomeración es el recinto sobre el que se suma la población. Evaluar el umbral poblacional antes obligaría a contar población sin tener todavía el recinto. |
| **Implementado en** | `build_cascada_criterios.py`, `build_universo_selva.py`, §2 de la metodología |

---

## 3. C2 — Consolidación urbana: ≥ 1 km² (sin cambio de valor, ahora derivado)

| | |
|---|---|
| **Decisión** | Se mantiene ≥ 1 km², ahora **derivado**. |
| **Derivación** | Una mancha de lado *L* píxeles conserva (L−2)² píxeles interiores sin mezcla espectral; exigir ≥51 % de interior obliga a L ≥ 7. A los **100 m** nativos del térmico Landsat eso son **0,49 km²**: el umbral de 1 km² lleva factor 2 de margen. |
| **Consecuencia no prevista** | A **1 km** (MODIS/VIIRS) el mismo cálculo da **49 km²**, y **cero de las 161 aglomeraciones amazónicas peruanas los alcanzan** (la mayor, Pucallpa, 44,5 km²). El SUHI MODIS de estas ciudades **está diluido por píxeles mixtos por construcción**: Iquitos da 3,38 °C en MODIS y 8,31 °C en Landsat, y no son dos medidas discrepantes de lo mismo. **Hay que declararlo donde se presente cualquier cifra de 1 km.** |
| **Fuente de la mancha** | JRC GHSL **GHS-BUILT-S R2023A 2020**, 100 m, umbral 1 500 m²/ha (15 % de suelo construido). Se usa GHSL y no la máscara propia porque la máscara propia solo existe donde ya se procesó el AOI. |
| **Nota técnica** | La componente conexa se calcula **en local** con scipy: `connectedComponents` de GEE tiene un tope de ~1 024 píxeles (10 km² a 100 m) que Iquitos y Pucallpa desbordan. |

---

## 4. C3 — Umbral poblacional: de 20 000 a **10 001** habitantes

| | |
|---|---|
| **Decisión** | **≥ 10 001 habitantes**, medidos **sobre la aglomeración contigua** que delimita C2. |
| **Antes** | ≥ 20 000, sin fundamento declarado. |
| **Por qué no 20 000** | Es el límite del rango 6.º del SINCEP: una fila de tabla, no un argumento. |
| **Por qué 10 001 — razón funcional** | Es el límite inferior del **rango 7.º «Ciudad Menor Principal»**, y el **más bajo al que el RATDUS sigue asignando la función de *centro dinamizador*** (D.S. 022-2016-VIVIENDA art. 10, cuadro 01). Del 8.º hacia abajo son «centro secundario… funciones complementarias a los centros poblados del distrito»: dejan de ser nodos urbanos autónomos. |
| **Por qué 10 001 — razón física** | Alometría medida sobre 161 aglomeraciones: log₁₀(mancha km²) = −3,682 + 0,935·log₁₀(pob), r = 0,939. A 10 000 hab. el 90 % de las ciudades supera 0,64 km², por encima del mínimo Landsat de 0,49. A 5 000 hab. ese percentil cae a 0,33 km² y **no** lo alcanza. |
| **Por qué no bajar a 5 001** | Falla por las dos vías a la vez, aunque sea el umbral legal de «ciudad» (D.S. 019-2003-PCM art. 9) y el del Plan de Desarrollo Urbano. |
| **Efecto** | Añade 14 aglomeraciones, **entre ellas Tocache** (15 752 hab.), que con 20 000 quedaba fuera de su propio protocolo. |

**Afirmaciones retiradas por no tener fuente:**

- «20 000 es el umbral de relevancia para la política urbana **y de salud**» —
  no se ha encontrado **ninguna** fuente peruana, de la OMS ni de la OPS que
  fije un umbral poblacional de relevancia sanitaria frente al calor.
- «El PDU se activa en 20 000 habitantes» — **falso**: el texto oficial del
  RATDUS lo asigna desde **5 000**. Varias fuentes web dicen 20 001–500 000 y
  se equivocan.

**Decisión asociada — la población se mide sobre la aglomeración.** Iquitos
como centro poblado son 144 463 hab., pero la ciudad incluye Punchana (69 401)
y San Juan de Miraflores (99 151), que el censo lista aparte. Pucallpa va con
Puerto Callao (93 248). **Fuente:** INEI, Directorio Nacional de Centros
Poblados 2017, extraído de los 4 tomos PDF por `build_censo2017_ccpp.py`
(94 920 de los 94 922 oficiales, 0 códigos duplicados, desvío de población del
0,0008 %). El cruce con el IGN es **exacto por el código de 10 dígitos**.

**Decisión asociada — la jerarquía de tamaños.** Se usan los **rangos del
SINCEP** en vez de los niveles N1–N3 inventados, porque N2 (50 000–250 000)
juntaba dos rangos oficiales sin motivo.

---

## 5. C4 — Viabilidad del registro satelital: ≥ 5 para entrar, ≥ 10 para serie completa

| | |
|---|---|
| **Decisión** | Se mantiene ≥ 5 escenas Landsat útiles/año para incluir; **se añade ≥ 10 para «tratamiento temporal completo»**. |
| **Derivación** | Sesgo de muestreo estacional ya medido en el proyecto, cruzado con el número de escenas (488 pares ciudad-año): p90 del \|sesgo\| = 0,752 °C con 3–4 escenas, **0,584 con 5–6** (medio σ_interanual), 0,463 con 7–9, **0,387 con 10–14 y ya no mejora** hasta las 25. |
| **Por qué medio σ y no σ** | El sesgo de muestreo es un error **sistemático** y no debe consumir el presupuesto de error completo del ruido aleatorio. Con el listón en σ bastarían 3 escenas, que es laxo. |

---

## 6. C5 — Datos térmicos: ≥ 10 años, y las tendencias no son detectables

| | |
|---|---|
| **Decisión** | **≥ 10 años con SUHI calculado** (error estándar del nivel ≤ 1,16/√10 ≈ 0,37 °C). |
| **Antes** | «muestra suficiente para un diagnóstico defendible», sin número. |
| **Hallazgo incómodo** | `ruido_landsat_modis.csv` dice que detectar la tendencia de **una** ciudad exige una **mediana de 48 años** (p75 54) y la serie tiene **41**. **Las tendencias por ciudad no son detectables**, y ningún criterio de selección lo arregla. |
| **Consecuencia** | El protocolo declara **nivel multianual y cambio por bloques de décadas**, no tendencias anuales por ciudad, y reporta la potencia estadística. |

---

## 7. La tolerancia, que es la única elección libre

**σ_interanual = 1,16 °C**, el ruido interanual del SUHI Landsat ya medido en
el proyecto (mediana de las 15 ciudades). Se usa como listón de C2, C4 y C5
para no trasladar la arbitrariedad un escalón más abajo. Exigir a un criterio
de selección más precisión que el ruido con el que ya convivimos sería pedirle
al dato lo que no tiene.

---

## 8. Regla de procedencia

**Nada se cita sin tenerlo descargado en `<data>/fuentes/`.** El manifiesto
`FUENTES_CITADAS.json` lleva de cada documento la URL, el tamaño, el hash
SHA-256 y qué umbral sostiene; `baja_fuentes_citadas.py` los repone y es
idempotente. Dos citas **no son descargables** y están declaradas como tales:
**Oke (1973)**, de pago en Elsevier —sigue marcada «por verificar» y no debe
entrar en el manuscrito hasta leerla—, y **Brack Egg (1986)**, impresa.

---

## 9. El resultado de todo esto

| Escalón | Criterio | Entran | Pasan |
|---|---|---:|---:|
| C1 | región natural Selva | 2 886 | **471** |
| C2 | mancha contigua ≥ 1 km² | 471 | **46** |
| C3 | aglomeración ≥ 10 001 hab. | 46 | **39** |
| C4 | ≥ 5 escenas Landsat/año | 39 | **39** |

Los 39 centros poblados son **31 aglomeraciones**. **Las 12 ciudades
amazónicas del estudio están entre ellas**, y las tres de referencia (Jaén,
Bagua Grande, Chachapoyas) quedan fuera por C1, con Bagua Grande y Chachapoyas
incumpliendo además C4.

**Faltan 19 ciudades que cumplen C1–C4 y no se han procesado:** Pichanaqui
(41 743), Juanjuí (28 453), Quillabamba (23 985), Requena (22 875), Pangoa
(21 551), San Ramón (20 033), Nauta (19 561), Contamana (17 429), Aucayacu
(16 929), Aguaytía (15 587), Mazamari (15 454), Segunda Jerusalén-Azunguillo
(14 884), Soritor (14 310), Atalaya (12 946), Bellavista (12 117), Pichari
(12 050), Lamas (11 165), Villa Rica (11 036) y Oxapampa (10 887).

**Pichanaqui es más grande que Tingo María** y que ocho de las doce del
estudio. No hay criterio técnico que las excluya: **faltan**, y el manuscrito
debe decirlo así.

---

## 9 bis. Una exclusión posterior, por soporte y no por criterio

Decidido el 2 de diciembre de 2026, tras procesar las diecinueve que faltaban.
**Quillabamba sale del universo**, de modo que el estudio analiza treinta
ciudades. No incumple C1–C4: cumple los cuatro criterios de selección y entró en
el procesamiento. Lo que no tiene es soporte para el denominador del indicador.

Su dominio forestal de referencia va de 661 a 1248 píxeles de 30 m, y en 30 de
sus 37 años útiles queda por debajo del piso de 1000 píxeles —90 hectáreas— con
que `MIN_PX_REF` acota la estimación de una mediana zonal. Es la única del
universo que lo incumple en algún año: la siguiente más pequeña, San Ramón,
tiene entre 1858 y 2771. Restringirla a sus siete años admisibles la dejaría por
debajo del mínimo de ocho años con que se estiman las tendencias, y mantenerla
suponía publicar en la misma tabla una mediana calculada sobre menos de un
kilómetro cuadrado junto a ciudades con cientos de miles de píxeles.

La exclusión se implementa en `config.CIUDADES_SOPORTE_INSUFICIENTE` y la aplica
`config.ciudades_estudio()` junto a la de las no amazónicas, con el mismo
estatuto: fuera de todo análisis, tabla, figura e informe. Sus productos por
ciudad siguen en disco —se procesaron— y su informe también, pero ningún
consumidor del estudio los lee. El conteo que motiva la decisión se publica en
2.1 del manuscrito, que es donde el lector puede juzgarla.

Conviene distinguirla de la restricción a 1 km, que es otra cosa: Quillabamba
era además una de las ocho ciudades sin ninguna celda forestal de 1 km, pero esa
geometría no habría bastado para excluirla del estudio, porque siete ciudades
más están en el mismo caso y siguen dentro con su serie de 30 m.

---

## 10. Lo que queda abierto

- **Procesar o no las 19.** Es la decisión de alcance que sigue.
- **Verificar Oke (1973)** antes de citarla.
- **Cobertura del cruce censo-IGN:** 51 968 de los 94 920 centros poblados del
  censo cruzan con un punto del IGN. En los cascos urbanos la cobertura es
  buena, pero la suma por aglomeración puede quedarse corta — Iquitos sale con
  313 073 hab. y falta al menos Belén.
- **Alinear los niveles N1–N3** restantes del protocolo a los rangos del
  SINCEP en el resto del manuscrito.
