# De los océanos a la gente: el argumento, y qué lo sostiene

**Fecha:** 2026-11-18 · Bibliografía descargada en
`<data>/fuentes/literatura/`, con su manifiesto y hashes en
`MARCO_CONCEPTUAL_fuentes.json`.

Este documento encadena cinco afirmaciones. De cada una se dice **qué la
sostiene** y **con qué fuerza**, separando lo que mide este proyecto, lo que
dice la literatura y lo que todavía es hipótesis. La cadena es honesta solo si
cada eslabón se presenta con su propio nivel de evidencia: mezclarlos es lo
que convierte un argumento sólido en una exageración.

---

## 1. El Niño no explica, por sí solo, las sequías amazónicas

**Lo que dice la literatura.** Las sequías amazónicas extremas tienen **dos
motores oceánicos distintos**, con mecanismos físicos diferentes:

- El **Pacífico ecuatorial** (El Niño) actúa por la circulación de Walker,
  este-oeste, y seca sobre todo el **noreste** amazónico.
- El **Atlántico tropical norte** actúa desplazando hacia el norte la zona de
  convergencia intertropical, y seca el **sur** de la cuenca.

El reparto de los eventos documentados:

| Evento | Motor |
|---|---|
| 1997-98, 2015-16 | El Niño |
| **2005** | **Atlántico Norte cálido, sin El Niño** |
| 2010 | El Niño, agravado por un Atlántico aún más cálido que el de 2005 |
| 2023-24 | Los dos, con la segunda fase de 2024 por Atlántico |

Marengo et al. (2008, 2011) y Zeng et al. (2008) son las referencias clásicas
de 2005 y 2010; Yoon & Zeng (2010) describen los dos mecanismos. Para 2023-24
hay además trabajos que añaden el **Dipolo del Océano Índico** como tercer
factor.

**Lo que mide este proyecto.** Clasificar los años solo por el ONI mete 2005 y
la segunda fase de 2024 en el grupo «neutro», que es justo donde no deben
estar. Con las series sin tendencia y las doce ciudades amazónicas:

| Selva Baja, ventana fijada de antemano | ρ | p |
|---|---:|---:|
| ONI (dic-feb) | −0,157 | 0,065 |
| TNA (mar-ago) | +0,179 | 0,036 |

**Los dos océanos actúan en direcciones opuestas sobre la isla de calor**, lo
que explica que un análisis que no los separa no encuentre nada. Son efectos
**modestos**: ρ ≈ 0,18 es alrededor del 3 % de la varianza.

---

## 2. Lo que se mueve es la ciudad, no el bosque

**Lo que mide este proyecto.** Separando las dos superficies que componen el
SUHI, en Selva Baja:

| Superficie | ρ con ONI | ρ con TNA |
|---|---:|---:|
| Ciudad (impermeable) | −0,196 | +0,208 |
| Bosque de referencia | −0,073 | +0,098 |

**La ciudad responde dos o tres veces más que el bosque a los dos océanos.**
El bosque amortigua; la superficie impermeable no. Esa asimetría es la que
abre y cierra la diferencia entre ambos.

Y el efecto es **contemporáneo**, con el pico en el retardo 0 y −1 mes
respecto de agosto: ocurre durante la propia estación seca y **no sirve como
alerta temprana**.

**Hipótesis, no resultado.** El SUHI diurno no es calor sino **exceso de
superficie sobre el aire**, generado por la carga radiativa sobre suelo seco
e impermeable. Lo que modula ese exceso es la carga radiativa y la humedad
atmosférica en el momento del paso del satélite, no la temperatura media. El
bosque, acoplado al aire por evapotranspiración, ya está cerca de la
temperatura del aire y cambia poco. **Pendiente de contrastar** con
`rad_solar_hora_MJm2` de `meteo_anual_multiciudad.csv`.

---

## 3. Perder bosque amplifica el calentamiento, y no solo donde se pierde

**Lo que dice la literatura**, con cifras:

- La pérdida de bosque tropical calienta **0,01–0,07 °C por punto porcentual
  de bosque perdido** (síntesis satelital citada en Liu et al. 2025).
- En el sur amazónico, la pérdida reciente ya supone **+0,12 °C de
  calentamiento de estación seca**, equivalente a **0,04 °C por punto
  porcentual**, sobre todo por **caída de la evapotranspiración**.
- El efecto **no es solo local**: la deforestación calienta hasta **100 km**
  más allá del lugar talado, y ese componente no local **multiplica por
  cuatro** el calentamiento atribuible (PNAS, 2023).
- El mecanismo es el mismo que mide este proyecto: menos evapotranspiración,
  menos calor latente, más calor sensible.

**Por qué importa aquí.** El bosque de referencia de este estudio es el
termómetro contra el que se mide la ciudad. Si el bosque del entorno se
degrada, **la referencia se calienta y el SUHI medido baja aunque la ciudad no
mejore**. Un SUHI que cae puede significar una ciudad más fresca o un bosque
más caliente, y son cosas opuestas. Por eso este protocolo usa un **bosque de
referencia fijo** y reporta por separado la LST de cada superficie.

**Y lo que efectivamente ocurre en nuestras doce ciudades:** entre la primera
y la última década, la LST del bosque sube **+1,04 °C** de media y la de la
ciudad **+1,36 °C**. Es decir, **el 76 % del calentamiento urbano es
compartido con el bosque** y solo el 24 % es diferencial. *La ciudad no se
está calentando sola: se está calentando el territorio, y la ciudad un poco
más.*

---

## 4. La resiliencia del bosque ya está cayendo

- Tres cuartas partes de la selva **pierden resiliencia desde los años 2000**,
  sobre todo en las zonas más secas y cercanas a actividad humana (Boulton,
  Lenton & Boers, *Nature Climate Change*, 2022).
- El umbral de pérdida acumulada de bosque que se maneja como crítico está en
  torno al **20-25 %**, combinado con 2–2,5 °C de calentamiento global.
- 2023 y 2024 han sido los años **más cercanos a ese umbral** registrados.

Esto convierte el punto 3 en un bucle: menos bosque, estación seca más dura;
estación seca más dura, menos bosque.

---

## 5. Y la factura la paga la gente de las ciudades

- En ciudades amazónicas de Brasil se han medido islas de calor de **hasta
  10 °C** respecto del bosque próximo. Belém y Manaos están **entre las diez
  capitales menos arboladas** de Brasil.
- El arbolado está **mal repartido**: los barrios periféricos tienen menos
  árboles y sufren más la isla de calor. El riesgo no es solo climático, es
  desigual.
- En Perú, la mortalidad atribuible al calor en mayores de 65 años **creció un
  152 %** entre 2000-2004 y 2017-2021.
- El Lancet Countdown Perú recomienda explícitamente **aumentar el área verde
  urbana** como medida de salud.
- Los sistemas de salud regionales de Loreto y Junín tienen estrategias
  climáticas, pero **actúan sobre todo después del desastre**; falta sistema
  de alerta temprana por calor extremo.

**El argumento completo, en una frase:** los dos océanos modulan el clima de
la Amazonía y seguirán produciendo extremos; el bosque es lo que amortigua
esos extremos y está perdiendo capacidad de hacerlo; las ciudades amazónicas
concentran población sobre superficie impermeable sin arbolado y sin planes
que regulen el clima urbano; y la suma de las tres cosas —extremos que no se
pueden evitar, amortiguador que se debilita, exposición que crece— es lo que
convierte un fenómeno climático en un problema de salud pública.

---

## 6. Lo que NO se puede afirmar

- **No** que El Niño cause las islas de calor. El efecto medido aquí es
  pequeño (ρ ≈ 0,16–0,18 con ventana fija) y de signo negativo en la llanura.
- **No** que el Atlántico cause un aumento grande del SUHI. También es pequeño
  y, sin control de tendencia, desaparece.
- **No** cifras de mortalidad por calor para Iquitos o Pucallpa: no existen
  estudios específicos. Lo que hay es nacional o modelado.
- **No** el 10 °C como valor amazónico general: es una medición puntual en
  Belém y Manaos, no una media regional.
- **No** atribuir la tendencia del SUHI a la deforestación sin medirlo: aquí
  se mide que el 76 % del calentamiento es común a ciudad y bosque, lo que
  apunta a un forzamiento regional, pero **no se ha hecho la atribución**.
- La cadena causal de §5 es un **argumento de política**, construido sobre
  piezas de evidencia independientes. No es un resultado de este estudio.

---

## 7. Referencias

### Descargadas (en `<data>/fuentes/literatura/`)

- **Nature Communications (2025).** *How climate change and deforestation
  interact in the transformation of the Amazon rainforest.*
  `NatComms_2025_clima_y_deforestacion_interaccion.pdf`
- **Science Panel for the Amazon (2024).** *Droughts in the Amazon* — policy
  brief. `SPA_2024_sequias_policy_brief.pdf`
- **Science Panel for the Amazon (2024).** *Health in the Amazon:
  Environmental, Social and Economic Challenges.*
  `SPA_2024_salud_policy_brief.pdf`
- **Lancet Countdown (2022).** *Policy brief for Peru.*
  `LancetCountdown_2022_Peru_policy_brief.pdf`
- **UN SDSN (2023).** *Nine ways to avoid the Amazon tipping point.*
  `UNSDSN_2023_nueve_formas_evitar_punto_no_retorno.pdf`

### Citadas y no descargables (editor bloquea al cliente automático)

Hay que conseguirlas por la biblioteca antes de citarlas en el manuscrito:

- **PNAS (2023).** *Amazon deforestation causes strong regional warming.*
  doi 10.1073/pnas.2309123120 — el dato del efecto no local a 100 km y el
  factor 4.
- **Liu et al. (2025).** *Recent forest loss in the Brazilian Amazon causes
  substantial reductions in dry season precipitation.* AGU Advances,
  doi 10.1029/2025AV001670 — los 0,04 °C por punto porcentual.
- **Boulton, Lenton & Boers (2022).** *Pronounced loss of Amazon rainforest
  resilience since the early 2000s.* Nature Climate Change.
- **Marengo et al. (2008, 2011)**, **Zeng et al. (2008)**, **Yoon & Zeng
  (2010)** — los dos motores oceánicos y las sequías de 2005 y 2010.
- **Flores et al. (2024).** Nature — umbral de 2050.
- Preprint de medRxiv sobre desigualdades en mortalidad por calor en Perú
  2022-2024 — **sin revisión por pares**, usar con cautela.

### Cifras marcadas para verificar antes de usarlas

- El **152 %** de aumento de mortalidad por calor en mayores de 65 años
  (2000-04 vs 2017-21) aparece en una revisión; conviene confirmarlo contra el
  Lancet Countdown Perú descargado.
- Los resultados por departamento (Loreto, Ucayali) aparecieron
  **contradictorios** entre fuentes en la búsqueda: una los sitúa entre los
  más afectados y otra entre los menos. **No usar hasta resolverlo.**
- El rango **0,01–0,07 °C por punto porcentual** procede de una cita de
  segunda mano a Alkama & Cescatti (2016); verificar en el original.
