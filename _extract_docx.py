import sys, os, re, zipfile
from xml.etree import ElementTree as ET

src = r"X:\Islas_calor\Metodologia\Islas_calor\Metodologia_SUHI_Amazonia_v4_5.docx"
out = r"X:\Islas_calor\Codigo\Islas_calor_satelite_metd_2026_gee\_v45_texto.txt"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

with zipfile.ZipFile(src) as z:
    xml = z.read("word/document.xml")
root = ET.fromstring(xml)

lines = []
for p in root.iter(W + "p"):
    # estilo (encabezado?)
    style = ""
    ppr = p.find(W + "pPr")
    if ppr is not None:
        ps = ppr.find(W + "pStyle")
        if ps is not None:
            style = ps.get(W + "val", "")
    texts = [t.text for t in p.iter(W + "t") if t.text]
    txt = "".join(texts).strip()
    if not txt:
        continue
    if style.lower().startswith("heading") or re.match(r"heading\d", style.lower()):
        lines.append("\n" + "#" * 2 + " " + txt)
    else:
        lines.append(txt)

text = "\n".join(lines)
with open(out, "w", encoding="utf-8") as f:
    f.write(text)
print(f"Extraidos {len(text)} caracteres, {len(lines)} parrafos -> {out}")
# imprimir tabla de contenidos aproximada (primeras palabras de parrafos que parecen titulos)
print("\n=== POSIBLES SECCIONES (numeradas) ===")
for ln in lines:
    s = ln.strip("# ").strip()
    if re.match(r"^\d+(\.\d+)*[\.\)]?\s+\w", s) and len(s) < 90:
        print(" ", s[:85])
