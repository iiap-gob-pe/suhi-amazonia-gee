# Changelog — corrección de la máscara del SUHI fino (urbano_max → impermeable_t)

Fecha: 2026-07-19. Motivo: el SUHI **fino** (E7/E4/ECOSTRESS/ASTER) se calculaba sobre
`mask_urbano_max` (envolvente urbana **rellena**, +37 % más grande) en vez de `impermeable_t`
(superficie impermeable estricta), contradiciendo la metodología v4.5 §11.1 (SUHI principal =
mediana(LST|impermeable_t) − mediana(LST|bosque_ref)). La Fase-1 (Landsat) ya usaba impermeable
correctamente; el error era solo del pipeline fino.

## Qué cambió en el código

- `run_suhi_utfvi_fino.py` **reescrito**: SUHI_**expansion** (impermeable_t del año, PRINCIPAL) +
  SUHI_**panel** (urbano_max, diagnóstico) + C(P95) + UTFVI de estrés dentro de impermeable;
  procesa **todos los años** con producto (no solo 2020); la noche usa el **panel impermeable**.
- `run_impermeable_export.py` **nuevo**: genera `mask_impermeable_<año>` (built>0.3, apertura, sin
  rellenar) para ciudades sin ella. Se completaron pucallpa, yurimaguas, puerto_maldonado, rioja,
  tarapoto (2016–2025) → **15/15 ciudades con máscara impermeable**.
- `build_tabla_maestra_paper.py`, `build_tabla_suplementaria.py`, `fig_paper_suhi.py`:
  actualizados al nuevo formato; nueva **fig8** (validación E7-impermeable vs Landsat).
- `build_enso_stats.py` **nuevo**: análisis estadístico ENSO (fig7).

## Impacto numérico — SUHI diurna fina (E7 10 m, °C)

| Ciudad | ANTES (urbano_max, 2020) | AHORA (impermeable, mediana multi-año) | Landsat multianual |
|---|---:|---:|---:|
| iquitos | 6.77 | **6.81** | 6.73 |
| pucallpa | 6.61 | **7.74** | 7.75 |
| yurimaguas | 3.60 | **6.69** | 7.07 |
| puerto_maldonado | 6.53 | **7.18** | 6.92 |
| jaen | 5.09 | **7.67** | 6.70 |
| bagua_grande | 4.48 | **7.17** | 6.23 |
| tarapoto | 3.34 | **4.42** | 4.76 |
| moyobamba | 3.52 | **4.90** | 4.64 |
| rioja | 3.88 | **5.06** | 4.84 |
| nueva_cajamarca | 3.95 | **4.59** | 4.43 |
| satipo | 3.51 | **5.76** | 4.43 |
| tocache | 3.16 | **4.63** | 4.35 |
| la_merced | 3.88 | **5.99** | 4.95 |
| tingo_maria | 2.60 | **4.38** | 3.59 |
| chachapoyas | 5.45 | **6.89** | (0 pub.) |

El SUHI fino sobre urbano_max subestimaba **1,5–3 °C**. Con impermeable, el fino **concuerda con
Landsat multianual** (fig8: **r = 0,92**, puntos sobre la 1:1).

## Impacto en las conclusiones (recuperación vs Landsat, resolución nativa)

| Método | ANTES (bug) | AHORA (impermeable) |
|---|---:|---:|
| MODIS 1 km | 55 % | **55 %** (sin cambio; subestima ~45 %) |
| E4 10 m | 73 % | **94 %** |
| E7 10 m | 81 % | **103 %** |

El mensaje se **refuerza**: el térmico fino recupera prácticamente todo el contraste (E7 ~103 %,
E4 ~94 %) que MODIS 1 km diluye (~55 %). El aparente "80 %" previo era el artefacto de la máscara.

## Noche

Casi sin cambio (a 70/90 m impermeable ≈ urbano_max): SUHI nocturna ~+0,3 a +0,6 °C, convergente
multi-sensor (sin novedad respecto de la versión previa).

## Nuevo: análisis ENSO (fig7, `enso_stats.json`)

- **LST del bosque**: ρ=+0,12 vs ONI, **p=0,009** (El Niño calienta el bosque, significativo).
- **SUHI**: sin efecto ENSO significativo (ρ=+0,04, p=0,34) → el contraste es **robusto** a la
  variabilidad climática interanual.

## Pendiente

- Series históricas separadas **MapBiomas (1985–2024) vs DW (2016–2025)** para las 4 ciudades sin
  ellas (yurimaguas, puerto_maldonado, rioja, tarapoto) — requiere reprocesar Fase-1 histórica.
