# Usar los datos del proyecto desde otra máquina

`X:` no es un disco local. Es un recurso de red:

```
X:  ->  \\NAS-LAB-IA\proyectos      (NAS-LAB-IA = 172.16.2.208)
```

Todo lo que produce el proyecto —productos por ciudad, `data\`, el repositorio
mismo— vive ahí. Otra máquina de la red del laboratorio no necesita copia
alguna: necesita **ver el recurso con la misma letra**.

## La forma corta, y la recomendada

En la otra máquina, una sola orden:

```
net use X: \\NAS-LAB-IA\proyectos /persistent:yes
```

Si el nombre no resuelve por DNS, por IP:

```
net use X: \\172.16.2.208\proyectos /persistent:yes
```

Y ya está: las rutas quedan idénticas en las dos máquinas y el código corre
sin tocar una línea.

### Por qué esta y no refactorizar las rutas

`config.py` está bien hecho: lee `INTERIM_DIR` y `OUTPUT_DIR` del entorno y
solo usa `X:\...` como valor por omisión. Pero **31 scripts del repositorio
llevan la ruta `X:` escrita a mano** (`build_cascada_criterios.py`,
`build_censo2017_ccpp.py`, `build_enso_atlantico.py`, los análisis de la PPT…).
Montar la unidad con la misma letra arregla los 31 de golpe. Cambiarlos uno a
uno es trabajo real a cambio de nada, mientras las dos máquinas estén en la
misma red.

Montar el recurso con **otra letra** (`Z:`, por ejemplo) no sirve: esos 31
scripts seguirían buscando en `X:`.

## Si la otra máquina sí usa otra letra

Entonces hay que pasar por el entorno, y solo funcionará con los scripts que
respetan `config.py`:

```powershell
$env:INTERIM_DIR = "\\NAS-LAB-IA\proyectos\Islas_calor\Data\Data_islas_calor_metdologia_2026\data\interim"
$env:OUTPUT_DIR  = "\\NAS-LAB-IA\proyectos\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee"
```

Las rutas UNC valen tal cual, sin letra de unidad. Los otros 31 scripts
fallarán; hay que corregirlos a mano cuando toque.

## Si la otra máquina no está en la red del laboratorio

Entonces no hay recurso que montar y hace falta copiar. En ese caso conviene
copiar **solo `data\` y los `resumen_anual.csv`**, no los GeoTIFF: los
productos por ciudad son cientos de ficheros por año y ocupan lo que ocupan,
mientras que los CSV y los GeoPackage son lo que de verdad consume el
análisis.

No subas estos datos a un servicio externo sin decidirlo a conciencia: son
datos de investigación sin publicar.

## Lo que no se puede hacer desde aquí

Una sesión de Claude en esta máquina **no puede hablar con una sesión de otra
máquina**. Las sesiones que se ven desde aquí son todas locales. Las
instrucciones de arriba hay que dárselas tú a la otra sesión.

## Advertencia sobre dos máquinas a la vez

El pipeline por ciudad es reanudable: mira qué años encuentra hechos y
continúa. Eso lo hace cómodo, pero también significa que **dos máquinas
procesando la misma ciudad se pisan los productos**. Si vais a trabajar en
paralelo, repartid las ciudades explícitamente.

Y recuerda que `X:` se desmonta cada ~50 min y mata los procesos con `rc=120`:
en la otra máquina usa también un lanzador reanudable
(`run_ciudad_reanudable.py`) y deja los logs en disco local.
