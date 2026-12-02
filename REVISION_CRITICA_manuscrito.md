# Revisión crítica del manuscrito (simulación de revisor RAET)

> **Nota de seguimiento (v2 del manuscrito):** ya se aplicaron M1–M4 y varios menores —métrica de
> recuperación unificada (E7 81 % / E4 73 % / MODIS 55 % vs Landsat-2020), Tablas S1–S2 integradas,
> noche matizada por n de noches, Jaén/Chachapoyas marcados, horas de paso, p-valor de r, sección de
> disponibilidad de datos/código y párrafo de gestión. Pendientes del autor: M5 (correr MODIS en las
> 15 ciudades o reencuadrar) y m1 (citas de AlphaEarth y MapBiomas Perú).

**Manuscrito:** *Islas de calor superficial urbana diurnas y nocturnas en 15 ciudades de la Amazonía
peruana: caracterización multi-sensor con Google Earth Engine.*
**Recomendación global:** *Aceptar con revisiones mayores.* El tema es original y relevante, los datos
son abundantes y el flujo metodológico es sólido y bien controlado. Sin embargo, hay **inconsistencias
en la definición de referencia del SUHI** y **generalizaciones desde un solo caso (Iquitos)** que deben
resolverse antes de publicar. Varias ya son subsanables con los datos existentes (ver Tablas S1–S2).

---

## Fortalezas

- Tema poco estudiado (SUHI de ciudades **intermedias amazónicas**), con enfoque **día Y noche**.
- **Multi-sensor con validación cruzada independiente** (MODIS/ECOSTRESS/ASTER) — evita la circularidad.
- **Control de calidad físico** explícito (umbral de bosque ajustado por altitud; piso nocturno) y
  **trazabilidad** de escenas: por encima del estándar habitual en la literatura SUHI.
- Hallazgo metodológico de interés general: el downscaling clásico **diluye** el núcleo; el fino lo recupera.
- Recomendación operativa práctica (E7 vs E4) respaldada por comparación cuantitativa.

---

## Problemas MAYORES (deben resolverse)

### M1. Inconsistencia en la referencia del SUHI a lo largo del artículo *(crítico)*
Los "% de recuperación" no usan la misma referencia:
- Tabla 2 (benchmark Iquitos): E7 = **101 %**, MODIS = **68 %**, respecto de Landsat **reducido a 100 m**
  (+6,94 °C) y de un compuesto MODIS específico (+4,68 °C).
- Pipeline / Tabla S1: el Landsat **nativo 30 m** de Iquitos-2020 es **+8,44 °C** y el MODIS del
  producto día/noche es +3,38 °C → la misma E7 "recupera" **80 %** y MODIS **40 %**.

Es decir, el número cambia radicalmente según la escala de referencia y el compuesto MODIS usado. Un
lector no puede saber cuál es "el" valor. **Acción exigida:** definir **una** métrica de SUHI (misma
máscara, mismo año, misma definición) y reportarla de forma consistente. Recomiendo: *SUHI método A
(mediana urbano − mediana bosque), año 2020, cada producto a su resolución nativa, referencia Landsat
30 m nativo.* Con esa definición (Tabla S1), la historia sigue en pie y es **más defendible**:
**E7 = 81 %, E4 = 73 %, MODIS 1 km = 55 %** en promedio de 15 ciudades. El "≈101 %" debe presentarse
solo como validación *a escala igualada de 100 m* (prueba de que el método no sesga), no como
recuperación general.

### M2. La validación de exactitud del fino estaba limitada a Iquitos *(subsanable — ya hecho)*
El texto generaliza "recupera 91–101 %" desde n=1. La comparación multi-ciudad (Fig 5) demostraba solo
**consistencia interna E4–E7**, no exactitud frente a Landsat por ciudad. **Acción:** incorporar la
**Tabla S1**, que compara E7/E4-2020 contra **Landsat-2020 de cada ciudad**: E7 recupera 68–98 %
(media 81 %), E4 55–88 % (media 73 %). Esto **generaliza** el hallazgo y debe sustituir la afirmación
basada en Iquitos en §3.2 y en el resumen.

### M3. Base temporal inconsistente (día multianual vs fino de 2020) *(subsanable)*
El SUHI diurno "titular" es Landsat **multianual**, pero el fino es **2020**. Comparar E7-2020 (+3,60 °C
en Yurimaguas) con el multianual (+7,07 °C) es engañoso: en Yurimaguas 2020 fue un año atípico
(Landsat-2020 = +4,13 °C; Tabla S1). **Acción:** comparar siempre fino vs Landsat **del mismo año**
(Tabla S1 ya lo hace) y aclarar en el texto que el fino es un *snapshot 2020*, no la climatología.

### M4. SUHI nocturna cerca del piso de ruido, sin incertidumbre ni significancia *(subsanable)*
Valores como −0,38 (Jaén), −0,10 (N. Cajamarca), +0,10 (Tingo María) se reportan sin n ni dispersión.
La **Tabla S2** muestra que los valores más problemáticos coinciden con **pocas noches** (Jaén ECO n=6,
Moyobamba n=3, Tingo n=3, N. Cajamarca n=2, Rioja n=4). **Acción:** (i) añadir n de noches por sensor
(hecho en S2); (ii) declarar que los casos con n<5 son indicativos; (iii) basar la afirmación de
"isla nocturna real" en la **convergencia multi-sensor** + el **% de noches positivas de ASTER**
(mediana 80 %), no en cada valor puntual. Evitar sobreinterpretar los negativos.

### M5. MODIS día/noche solo para ~6 ciudades *(subsanable)*
En la Tabla 1 la columna "SUHI noche MODIS" está vacía en 9/15 ciudades (solo se corrió 2020–2021 en
un subconjunto). Da impresión de datos faltantes. **Acción:** o bien correr el compuesto MODIS
día/noche 2000–2025 para las 15 ciudades (recomendado, es barato en GEE), o bien **retirar MODIS** de
la tabla de noche y declarar ECOSTRESS/ASTER como referencias nocturnas primarias, usando MODIS solo
como corroboración donde existe.

---

## Problemas MENORES

- **m1. Referencias incompletas.** Faltan las citas canónicas de **AlphaEarth/Satellite Embedding**
  (Google) y **MapBiomas Perú/RAISG**, ambas centrales para los métodos. Completar (marcado `[verificar]`).
- **m2. Productos 2020 con nube residual.** Jaén y **Chachapoyas** muestran E7-2020 con UTFVI de estrés
  inflado (>25 %) → sus valores finos (p.ej. Chachapoyas "recupera 98 %") son **espurios**. Marcar en
  tablas/figuras y excluir de los promedios de recuperación, o reportarlos aparte.
- **m3. "~30 % de subestimación".** Debe rederivarse con la métrica unificada: MODIS recupera ~55 %
  (Tabla S1) → subestima **~45 %**, no 30 %. Actualizar la cifra (y es un argumento más fuerte).
- **m4. UTFVI sensible al marco de referencia.** El UTFVI usa la LST media del AOI, que depende de la
  extensión del AOI y de la fracción de agua/bosque incluida. Declarar el dominio de cálculo y su
  sensibilidad; idealmente reportar también el % de estrés solo sobre la máscara urbana.
- **m5. Falta declaración de disponibilidad de datos y código** (exigida por buenas prácticas): indicar
  repositorio de scripts GEE y de los CSV/GeoTIFF, o disponibilidad bajo solicitud.
- **m6. r = 0,78 (Fig 4) sin significancia.** Añadir n y valor p (n=14; con r=0,78, p<0,01). Idem para
  la relación SUHI–elevación implícita.
- **m7. Horas de paso no explicitadas.** Mencionar Terra/Aqua (10:30/13:30 y 22:30/01:30), la órbita
  **precesante** de ECOSTRESS y el paso fijo ~22:30 de ASTER — relevante para interpretar la noche.
- **m8. Amplitud térmica solo con Pucallpa.** El dato "≈12 vs 8 °C" es de una ciudad; o generalizar con
  más ciudades o rotularlo como ejemplo.
- **m9. Selección de ciudades.** Justificar brevemente el criterio de selección de las 15 (tamaño,
  representatividad de subregiones) y por qué se excluye Chachapoyas del análisis principal.

---

## Sugerencias editoriales

- Añadir un párrafo de **implicaciones de gestión** (mitigación focalizada en el 2–3 % más caliente,
  infraestructura verde, preservación del anillo de bosque) — hoy está en el informe pero no en el paper.
- Mover Tablas S1–S2 a **material suplementario** y referenciarlas en §3.1–§3.3.
- Homogeneizar la notación decimal (coma) y las unidades.

---

## Veredicto de subsanabilidad

| # | Severidad | ¿Subsanable con datos actuales? |
|---|---|---|
| M1 reconciliar referencia | crítico | **Sí** (usar métrica unificada de Tabla S1) |
| M2 validación multi-ciudad | mayor | **Sí, ya hecho** (Tabla S1) |
| M3 base temporal | mayor | **Sí** (Tabla S1, mismo año) |
| M4 incertidumbre noche | mayor | **Sí** (Tabla S2 con n) |
| M5 MODIS 15 ciudades | mayor | Sí (correr GEE) o reencuadrar |
| m1 referencias | menor | Sí (completar 2 citas) |
| m2 nube 2020 | menor | Sí (marcar/excluir) |
| resto | menor | Sí |

**Conclusión:** ninguno de los problemas invalida los hallazgos; el estudio es publicable tras
**unificar la métrica de SUHI**, **incorporar las Tablas S1–S2**, **matizar la noche por n de noches**
y **completar referencias**. Con esos ajustes, el mensaje central —SUHI diurna intensa controlada por
el contraste con el bosque; nocturna débil pero real; la resolución fina recupera ~1,5× más contraste
que MODIS— queda bien sustentado y es una contribución valiosa.
