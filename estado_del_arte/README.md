# Estado del arte — Isla de calor urbana superficial (SUHI) en la Amazonía peruana

Corpus bibliográfico de respaldo del protocolo SUHI (variante GEE). Reúne (a) toda la
bibliografía citada en `METODOLOGIA_GEE_variante.md` y `historico_manuscritos/MANUSCRITO_RAET_SUHI.md`, y
(b) referencias adicionales buscadas específicamente para dos puntos que el manuscrito
tiene que defender ante revisores: **qué es exactamente la SUHI** y **por qué la línea
base es superficie natural (bosque estable) y no "lo rural"**.

## Organización

| Carpeta | Contenido |
|---|---|
| `01_conceptos_uhi_suhi/` | Definiciones canónicas: UHI de dosel, de capa límite y superficial; base energética |
| `02_referencia_rural_vs_natural/` | **Núcleo del argumento**: cómo se define la referencia no urbana y cuánto cambia la SUHI según esa elección |
| `03_lst_sensores_algoritmos/` | Recuperación de LST (Landsat, MODIS, ECOSTRESS, ASTER), emisividad, GEE |
| `04_tropico_amazonia_ciudades/` | UHI en el trópico húmedo, Amazonía brasileña y peruana, Iquitos |
| `05_revisiones_globales/` | Revisiones recientes e índices derivados (UTFVI) |
| `06_coberturas_datasets/` | Dynamic World, GHSL, GAIA, AlphaEarth, capas de impermeabilidad |
| `99_no_descargables/` | Reservado para copias obtenidas por vía institucional |

Archivos de control:

- `_descargar_articulos.py` — descarga automática. Resuelve cada entrada en **OpenAlex**
  (por DOI o por título), toma la mejor localización *open access*, y si no la hay
  reintenta con **Semantic Scholar** (copias verde-OA y arXiv). Vuelve a correrlo cuando
  agregues entradas al `CORPUS`: salta lo ya descargado.
  ```
  C:\ProgramData\Anaconda3\python.exe _descargar_articulos.py all
  C:\ProgramData\Anaconda3\python.exe _descargar_articulos.py 02_referencia_rural_vs_natural
  ```
- `_reporte_descarga.json` / `.csv` — estado por referencia (descargado / sin PDF abierto),
  con la URL exacta de la que salió cada PDF.
- `_generar_bibliografia.py` → `BIBLIOGRAFIA.md` — tabla por tema con DOI y ruta local.

Lo que queda tras muro de pago se lista con su DOI: son artículos de Wiley/Elsevier/IEEE
sin versión abierta; se obtienen por acceso institucional, no por otras vías.

---

## Síntesis: qué dice la literatura y qué usa este protocolo

### 1. Tres islas de calor distintas, no una

Oke separó desde los años 70 la isla de calor **de dosel urbano** (aire, ~nivel de
techos), la **de capa límite** (aire, por encima) y la **superficial** (temperatura de
las superficies), con magnitudes, ciclos diarios y controles físicos diferentes
(Oke 1976; Oke 1982; Voogt & Oke 2003; Oke et al. 2017). La SUHI es la que mide un
sensor térmico satelital y **no es intercambiable** con la UHI de aire: suele ser mayor
de día, tiene máximo diurno (la UHI de aire, nocturno) y depende del ángulo de visión y
de la geometría urbana (Voogt & Oke 2003; Venter et al. 2021 la contrastan contra
temperatura de aire colaborativa). Toda afirmación del manuscrito debe decir *SUHI*,
no "isla de calor" a secas.

### 2. Definición operativa de SUHI

SUHI = LST(urbano) − LST(referencia no urbana), para un mismo sensor, misma ventana
temporal y misma hora de paso. Los grados de libertad que cambian el número son cuatro
(Schwarz et al. 2011; Yao et al. 2018; Zhou et al. 2019):

1. **qué es "urbano"** (píxel impermeable, extensión construida, límite administrativo);
2. **qué es la referencia** (ver §3, el más influyente);
3. **estadístico** (media, mediana, percentiles, ajuste gaussiano tipo Streutker 2003);
4. **muestreo temporal** (día/noche, estación, nubosidad, número de escenas).

Schwarz et al. (2011) mostraron que distintos indicadores sobre los *mismos* datos MODIS
apenas correlacionan entre sí; Yao et al. (2018) cuantificaron el mismo problema para
datos y métodos combinados. Consecuencia práctica: **la SUHI no es comparable entre
estudios que no declaran estas cuatro decisiones**, y el protocolo las fija de forma
explícita.

### 3. El problema de la referencia: "rural" no es una categoría biofísica

Este es el punto que sostiene la sección §4.4 de la metodología.

- **Crítica metodológica de base.** Stewart (2011), revisando ~190 estudios de UHI,
  documenta que "rural" se usa sin definición física reproducible y que buena parte de
  la literatura no permite reproducir la magnitud reportada. Martín-Vide, Sarricolea &
  Moreno-García (2015) lo plantean directamente como *el* problema de definición: la
  intensidad UHI depende de qué se llame "rural", y ese término mezcla uso del suelo,
  administración y cobertura.
- **La respuesta de la comunidad ha sido reemplazar "rural" por criterios de cobertura.**
  Stewart & Oke (2012) proponen las *Local Climate Zones* precisamente para sustituir la
  dicotomía urbano/rural por clases de estructura y cobertura descritas con metadatos.
  Chakraborty & Lee (2019) automatizan la referencia como el anillo no urbano derivado de
  la propia extensión construida (algoritmo SUE, sobre GEE) para 9500+ aglomeraciones.
  Imhoff et al. (2010) y Peng et al. (2012) reportan la SUHI **estratificada por bioma**,
  porque la magnitud depende del contraste de vegetación entre ciudad y fondo.
- **Cuánto importa la elección.** Liu & He (2023, *RSE*) comparan siete formas de
  delinear la referencia no urbana en 281 ciudades chinas: la elección altera **la
  magnitud y hasta el signo de la tendencia** de SUHII; con la referencia "suburbio"
  aparecen tendencias decrecientes espurias. Zhou et al. (2014) muestran que la huella
  térmica urbana se extiende más allá de los anillos usuales, contaminando la referencia.
  Clinton & Gong (2013) documentan además "sumideros" (SUHI negativa) allí donde el
  entorno es más caliente que la ciudad — típico de fondos áridos o agrícolas secos.
- **El fondo controla el resultado.** Zhao et al. (2014, *Nature*) atribuyen las
  diferencias de UHI entre ciudades al clima de fondo vía eficiencia convectiva; Manoli
  et al. (2019) lo explican con clima y población; Naserikia et al. (2022) muestran que el
  clima de fondo modula el efecto térmico de cada cobertura. Es decir: **la referencia no
  es un detalle de implementación, es parte de la definición del indicador**.

### 4. Por qué superficie natural (bosque estable) y no "rural" en Amazonía

El argumento del protocolo (§4.4) se apoya en lo anterior y en la física del bioma:

1. **Lo "rural" amazónico es antrópico y térmicamente inestable.** Pastos, cultivos,
   suelos desnudos y áreas quemadas tienen ET reducida y albedo/ inercia variables; su LST
   cambia con el ciclo de cultivo, la quema y la humedad, y **puede superar la de la
   ciudad**. Usarlos como línea base produce SUHI que sube o baja según la estación y
   puede volverse negativa por deforestación del entorno, no por enfriamiento urbano.
2. **La deforestación del entorno contamina la serie temporal.** Carrillo-Niquete et al. (2021)
   muestran en una ciudad tropical que la deforestación progresiva del anillo no urbano
   modifica la SUHI medida aunque la ciudad no cambie: si la referencia se calienta, la
   SUHI aparente disminuye. En Amazonía, donde el entorno se transforma más rápido que el
   núcleo urbano, esto es un sesgo de primer orden en cualquier serie 1985–2024.
3. **El bosque maduro es la línea base biofísica regional.** Alta evapotranspiración,
   rugosidad, almacenamiento de humedad y dosel continuo lo hacen la superficie de
   referencia estable del balance energético de la región (base física en Oke 1982;
   evidencia del forzamiento no-GEI del reemplazo de bosque en Silvério et al. 2015).
   Medir contra bosque estable responde a la pregunta con sentido para planificación:
   *cuánto se calentó la superficie al reemplazar bosque por ciudad*.
4. **Lo que se gana y lo que se paga.** La SUHI contra bosque es reproducible y comparable
   entre ciudades, pero mide el contraste contra el bosque **circundante actual**, no
   contra la vegetación potencial del sitio, y tiende al extremo alto del rango plausible.
   El protocolo lo asume explícitamente y reporta las coberturas antrópicas por separado
   (Método D) como diagnóstico, no como línea base.
5. **La referencia debe homologarse al bioma, no copiarse.** El caso Jaén / Bagua Grande
   (bosque estacionalmente seco del Marañón) muestra el fallo: un umbral calibrado para
   dosel húmedo cerrado deja una referencia mínima de remanentes ribereños ~5 °C más
   fríos que la vegetación leñosa del valle, inflando la SUHI de +0.6 °C a +5.9 °C. La
   solución adoptada — vegetación leñosa nativa con las mismas exclusiones, más análisis
   de sensibilidad al umbral — es exactamente lo que Stewart (2011) y Martín-Vide et al.
   (2015) exigen: definir la referencia por criterios físicos declarados y mostrar la
   sensibilidad del resultado a esa definición.

### 5. Qué método usó cada antecedente

Ningún par de estudios define la SUHI igual. Esta tabla resume el numerador, la
referencia y el estadístico de los antecedentes que cita la metodología, y es la
base de la §5.3 de `METODOLOGIA_GEE_variante.md`.

| Estudio | Sensor / resolución | Numerador urbano | Referencia | Estadístico |
|---|---|---|---|---|
| Streutker (2003) — Houston | AVHRR ~1 km | campo continuo de LST | fondo rural ajustado como plano | ajuste gaussiano 2D |
| Imhoff et al. (2010) — EE. UU. | MODIS 1 km | área impermeable ISA (NLCD) | entorno no urbano de área equivalente, **por bioma** | medias por clase |
| Schwarz et al. (2011) — 263 ciudades europeas | MODIS 1 km | límite administrativo | varias (buffers, entorno) | **11 indicadores**, poco correlacionados |
| Peng et al. (2012) — 419 ciudades | MODIS 1 km | extensión urbana global | anillo rural de área igual | media |
| Clinton y Gong (2013) — global | MODIS 1 km | *urban clusters* | anillo rural filtrado | media; detecta islas frías |
| Flores R. et al. (2016) — trópico | MODIS 5 km | área urbana IGBP | área rural IGBP | **P0.95 urbano − mediana rural** |
| Yao et al. (2018) | MODIS | varias | varias | comparación datos × métodos |
| Chakraborty y Lee (2019) — >9500 clusters | MODIS en GEE | cluster urbano (SUE) | anillo no urbano del propio cluster | media |
| **Ángeles Suazo et al. (2019) — Iquitos** | MODIS 0.05° (≈5.6 km), 2001–2016 | clase urbana MCD12C1 (IGBP) | resto de clases IGBP | Streutker gaussiano y Flores (cuantiles) |
| Liu y He (2023) — 281 ciudades chinas | MODIS | fijo | **siete delineaciones** distintas | magnitud y tendencia comparadas |
| Stewart y Oke (2012) | marco conceptual | LCZ construidas | LCZ de cobertura natural | ΔT entre LCZ con metadatos |
| Zhang et al. (2006); Liu y Zhang (2011) | CBERS; Landsat + ASTER | — | media regional de la escena | UTFVI |

Detalle verificado del antecedente peruano (leído del PDF en
`04_tropico_amazonia_ciudades/angeles2019_suhi_iquitos.pdf`): LST mensual MODIS
derivada de MOD11C1/MOD11C3 a 0.05°, separación urbano/rural con MCD12C1 (17
clases IGBP), y dos estimadores —Streutker gaussiano y el cuantil de Flores—.
Reporta SUHI diurna máxima de 1.51 °C (setiembre) y nocturna de 0.80 °C (marzo)
para el Área Metropolitana de Iquitos. Este protocolo obtiene ~6.7 °C diurnos
para la misma ciudad: la diferencia es de definición (píxel de 5.6 km vs 10–30 m;
"rural" IGBP mezclado vs bosque estable), no de resultado.

### 6. Vacío que este trabajo llena

Las revisiones del trópico (Lefevre et al. 2025) y las síntesis globales (Zhou et al.
2019; Zhao et al. 2025) coinciden en que las ciudades tropicales —y en particular las
amazónicas de tamaño medio— están subrepresentadas: el grueso de la evidencia viene de
zonas templadas y de megaciudades. En Perú, los antecedentes son puntuales (Ángeles Suazo
et al. 2019 para Iquitos, y trabajos análogos en Huancayo/Arequipa). No hay una serie
multidécada, multiciudad y con referencia natural homologada por bioma para la Amazonía
peruana, que es lo que produce este protocolo.

---

## Correspondencia metodología → referencias

| Sección de `METODOLOGIA_GEE_variante.md` | Referencias de respaldo |
|---|---|
| Definición de SUHI y de UTFVI | Voogt & Oke 2003; Schwarz et al. 2011; Zhou et al. 2019; Zhang et al. 2006; Liu & Zhang 2011 |
| §4.3 máscaras urbano/impermeable | Brown et al. 2022 (Dynamic World); Gong et al. 2020 (GAIA); Pesaresi et al. 2024 (GHSL) |
| §4.4 justificación de la referencia de bosque estable | Stewart 2011; Martín-Vide et al. 2015; Stewart & Oke 2012; Chakraborty & Lee 2019; Imhoff et al. 2010; Liu & He 2023; Carrillo-Niquete et al. 2021 |
| §4.5 referencia en valle seco (Jaén, Bagua Grande) | Imhoff et al. 2010 (biomas); Clinton & Gong 2013 (sumideros); Peng et al. 2012 |
| LST Landsat / MODIS / ECOSTRESS | Malakar et al. 2018; Cook et al. 2014; Wan 2014; Ermida et al. 2020; Fisher et al. 2020; Sekertekin & Bonafoni 2020 |
| Día vs noche | Voogt & Oke 2003; Zhou et al. 2019; Venter et al. 2021 |
| Contexto climático y ENSO | Marengo et al. 2011; Zhao et al. 2014; Manoli et al. 2019 |
| Ciudades amazónicas / trópico | Lefevre et al. 2025; Flores et al. 2016; Ángeles Suazo et al. 2019 |

Ver `BIBLIOGRAFIA.md` para la lista completa con DOI y ruta del PDF local.
