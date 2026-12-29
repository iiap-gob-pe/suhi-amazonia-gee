# -*- coding: utf-8 -*-
"""Construye la revisión RAET y conserva todas las tablas del envío anterior."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pandas as pd
from PIL import Image
from docx import Document
from docx.oxml.ns import qn
from scipy.stats import kendalltau
from statsmodels.stats.multitest import multipletests

BASE = Path(r"X:\Islas_calor\Codigo\Islas_calor_satelite_metd_2026_gee")
OLD = BASE / "envio_RAET" / "MANUSCRITO_RAET_completo.md"
NEW = BASE / "historico_manuscritos" / "MANUSCRITO_RAET_revisado.md"
OUT = BASE / "envio_RAET" / "revision_2026-11-17"
DATA = Path(r"X:\Islas_calor\Data\Data_islas_calor_metdologia_2026_gee")
TEMPLATE = Path(r"C:\Users\Coordinacion_HPC\AppData\Local\Temp\raet_plantilla_dl\raet_plantilla.docx")
PANDOC = Path(r"C:\ProgramData\Anaconda3\Scripts\pandoc.exe")

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "figuras").mkdir(exist_ok=True)
old = OLD.read_text(encoding="utf-8")
new = NEW.read_text(encoding="utf-8")

def table(number, label):
    section = old.split("## Tablas", 1)[1]
    pattern = rf"\*\*Tabla {number}\.\*\*.*?(?=\n\*\*Tabla \d+\.\*\*|\Z)"
    match = re.search(pattern, section, re.S)
    if not match:
        raise ValueError(f"Falta tabla {number}")
    result = match.group().strip()
    return result.replace(f"**Tabla {number}.**", f"**Tabla {label}.**", 1)

references = old.split("## Referencias", 1)[1].split("## Pies de figura", 1)[0]
blocks = [b.strip() for b in re.split(r"\n\s*\n", references) if b.strip()]
skip = {"Liu", "Marengo"}
selected = []
for block in blocks:
    key = block.split(",", 1)[0].split(".", 1)[0]
    if key in skip:
        continue
    if key == "ESA":
        block = ("ESA. s. f. Sentinel-3 SLSTR Level-2 Land Surface Temperature. "
                 "*Copernicus Data Space Ecosystem*. Consultado el 17 de noviembre de 2026. "
                 "https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/S3SLSTRL2.html")
    elif key == "MapBiomas":
        block = ("MapBiomas Amazonía. s. f. Colección 4: mapas de cobertura y uso de la tierra. "
                 "*MapBiomas Amazonía*. Consultado el 17 de noviembre de 2026. "
                 "https://amazonia.mapbiomas.org/descargas/mapas-de-cobertura-y-uso/")
    elif key == "NASA":
        block = ("NASA. s. f. Terra's new orbit. *Terra: The EOS Flagship*. "
                 "Consultado el 17 de noviembre de 2026. "
                 "https://terra.nasa.gov/about/terras-orbit-changes")
    elif key == "Fisher":
        block = ("Fisher, J. B., Lee, B., Purdy, A. J., Halverson, G. H., Dohlen, M. B., "
                 "Cawse-Nicholson, K., Wang, A., Anderson, R. G., Aragon, B., Arain, M. A., "
                 "Baldocchi, D. D., Baker, J. M., Barral, H., Bernacchi, C. J., Bernhofer, C., "
                 "Biraud, S. C., Bohrer, G., Brunsell, N., Cappelaere, B., ... Hook, S. 2020. "
                 "ECOSTRESS: NASA's next generation mission to measure evapotranspiration "
                 "from the International Space Station. *Water Resources Research*, 56, "
                 "e2019WR026058. https://doi.org/10.1029/2019WR026058")
    selected.append(block)
new = new.replace("{{REFERENCIAS}}", "\n\n".join(selected))

# Reetiquetado: dos tablas principales; seis tablas originales en el suplemento.
main_tables = [table(3, "1"), table(6, "2")]
new = new.replace("{{TABLAS_PRINCIPALES}}", "\n\n".join(main_tables))

figure_captions = [
    "Figura 1. Ventana horaria, resolución espacial y cadencia de los seis sensores térmicos utilizados. El tamaño del símbolo representa la frecuencia de observación.",
    "Figura 2. Pendientes de Sen de la LST sobre superficie impermeable y referencia natural por ciudad y era Landsat. La correlación entre pendientes se calculó entre ciudades, no entre observaciones temporales.",
    "Figura 3. Series de LST de la referencia y SUHI en las doce ciudades con referencia forestal homologable. El cambio de nivel observado alrededor de 2013 coincide con el cambio de sensor; la figura no atribuye causalmente su origen.",
    "Figura 4. Pendiente de SUHI y factor de crecimiento del área impermeable por ciudad (n = 15). La asociación lineal simple tuvo R² = 0,115.",
    "Figura 5. SUHI por ciudad, sensor, ventana horaria y clase de resolución. La cobertura temporal y las diferencias de escala se indican para evitar interpretar valores de sensores distintos como mediciones idénticas.",
]
figs = []
src_figs = OUT / "figuras"
for i, caption in enumerate(figure_captions, 1):
    tif = next(src_figs.glob(f"fig{i}_*.tif"))
    png = OUT / "figuras" / f"fig{i}.png"
    with Image.open(tif) as img:
        img.save(png, dpi=(300, 300))
    # El TIFF ya está en la carpeta de figuras de esta revisión.
    figs.append(f"\\newpage\n\n**{caption}**\n\n![](figuras/fig{i}.png){{width=14cm}}")
new = new.replace("{{FIGURAS}}", "\n\n".join(figs))

supp = "# Tablas suplementarias — análisis de SUHI en quince ciudades amazónicas\n\n"
supp += "Las tablas conservan las cifras del paquete inicial y se etiquetan S1–S6. La S7 recalcula las pruebas de tendencia sobre `descomposicion_suhi_multiciudad.csv`, serie MapBiomas.\n\n"
for number, label in [(1, "S1"), (2, "S2"), (7, "S3"), (5, "S4"), (4, "S5"), (8, "S6")]:
    supp += table(number, label) + "\n\n"
d = pd.read_csv(DATA / "descomposicion_suhi_multiciudad.csv")
d = d[d.serie == "mapbiomas"]
rows = []
for city, group in d.groupby("ciudad"):
    tau, p = kendalltau(group.anio, group.SUHI_C)
    rows.append((city, len(group), tau, p))
q = multipletests([r[3] for r in rows], method="fdr_bh")[1]
supp += "**Tabla S7.** Tendencia monotónica de SUHI anual MapBiomas: tau de Kendall, valor *p* bilateral y valor *q* ajustado por Benjamini–Hochberg para las quince ciudades.\n\n"
supp += "| Ciudad | Años | Tau de Kendall | p | q |\n|---|---:|---:|---:|---:|\n"
for (city, n, tau, p), qq in zip(rows, q):
    supp += f"| {city.replace('_',' ').title()} | {n} | {tau:.3f} | {p:.5f} | {qq:.5f} |\n"
pd.DataFrame([dict(ciudad=c,n_anios=n,tau=t,p=p,q=qq) for (c,n,t,p),qq in zip(rows,q)]).to_csv(OUT / "tabla_S7_kendall_BH.csv", index=False)

(OUT / "MANUSCRITO_RAET_revisado.md").write_text(new, encoding="utf-8")
(OUT / "TABLAS_SUPLEMENTARIAS_RAET.md").write_text(supp, encoding="utf-8")

anon = new.replace("**Autoría y afiliaciones:** [Completar en el archivo de portada separado; retirar de la versión anónima].\n\n", "")
for section in ("Agradecimientos", "Financiación", "Contribuciones de los autores"):
    anon = re.sub(rf"## {section}\n\n.*?(?=\n## )", "", anon, flags=re.S)
anon = anon.replace("[Declarar conflictos o indicar que no existen, previa confirmación de todos los autores.]", "[Declaración pendiente de confirmación por los autores.]")
anon = anon.replace("[Los autores deben describir y aprobar el uso real de herramientas de IA en la redacción o edición.]", "[Declaración pendiente de confirmación por los autores.]")
(OUT / "MANUSCRITO_RAET_anonimizado.md").write_text(anon, encoding="utf-8")

def convert(md, docx):
    cmd = [str(PANDOC), str(md), "-f", "markdown", "-o", str(docx), "--reference-doc", str(TEMPLATE), "--resource-path", str(OUT)]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=OUT)
    if result.returncode:
        raise RuntimeError(result.stderr)
    doc = Document(docx)
    mapping = {"Title": "PaperTitle", "Heading 1": "Heading", "Heading 2": "Subheading", "Heading 3": "Subheading", "Normal": "Bodytext", "Body Text": "Bodytext", "Compact": "Bodytext"}
    available = {s.name for s in doc.styles}
    for para in doc.paragraphs:
        destination = mapping.get(para.style.name)
        if destination in available:
            para.style = doc.styles[destination]
        if para.text.startswith("Figura ") or para.text.startswith("Tabla "):
            para.paragraph_format.keep_with_next = True
        if any(run._element.xpath(".//w:drawing") for run in para.runs):
            para.paragraph_format.keep_together = True
    for sec in doc.sections:
        sect = sec._sectPr
        for oldnode in sect.findall(qn("w:lnNumType")):
            sect.remove(oldnode)
        ln = sect.makeelement(qn("w:lnNumType"), {})
        ln.set(qn("w:countBy"), "1")
        ln.set(qn("w:restart"), "continuous")
        sect.append(ln)
    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.save(docx)
    return len(doc.paragraphs), len(doc.tables), len(doc.inline_shapes)

for basename in ("MANUSCRITO_RAET_revisado", "MANUSCRITO_RAET_anonimizado", "TABLAS_SUPLEMENTARIAS_RAET"):
    md = OUT / f"{basename}.md"
    docx = OUT / f"{basename}.docx"
    print(basename, convert(md, docx))

cover = Document()
cover.add_heading("Portada de autoría — RAET", 0)
cover.add_paragraph("Islas de calor superficial en quince ciudades amazónicas: tendencias y sensibilidad metodológica")
for heading in ("Autores y ORCID", "Filiaciones y correos institucionales", "Autor de correspondencia", "Financiación y código de proyecto", "Contribuciones CRediT", "Conflictos de interés", "Declaración de uso de IA", "DOI de datos y código"):
    cover.add_heading(heading, 1)
    cover.add_paragraph("[Completar y aprobar por los autores]")
cover.save(OUT / "PORTADA_AUTORIA_pendiente.docx")

print("Salida:", OUT)
