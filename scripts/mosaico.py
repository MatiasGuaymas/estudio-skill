"""Agrupa las imágenes pag-*.png de un directorio en mosaicos de 3 columnas, con el número de página sobre cada una.
Uso: python mosaico.py <dir> <paginas_por_mosaico>"""
import glob, os, re, sys
from PIL import Image, ImageDraw

d, k = sys.argv[1], int(sys.argv[2])


def numero(f):
    m = re.search(r"pag-0*(\d+)\.png$", f)
    return int(m[1]) if m else 0


files = sorted(glob.glob(os.path.join(d, "pag-*.png")), key=numero)
cols = 3
for n, start in enumerate(range(0, len(files), k), 1):
    grupo = files[start:start + k]
    ims = [Image.open(f).convert("RGB") for f in grupo]
    w = max(i.width for i in ims)
    h = max(i.height for i in ims)
    rows = (len(ims) + cols - 1) // cols
    m = Image.new("RGB", (cols * w, rows * h), "white")
    dib = ImageDraw.Draw(m)
    for j, (im, f) in enumerate(zip(ims, grupo)):
        x, y = (j % cols) * w, (j // cols) * h
        m.paste(im, (x, y))
        dib.rectangle([x, y, x + w - 1, y + h - 1], outline=(150, 150, 150))
        etiqueta = f"p. {numero(f)}"
        dib.rectangle([x + 2, y + 2, x + 10 + 7 * len(etiqueta), y + 16], fill=(0, 0, 0))
        dib.text((x + 6, y + 3), etiqueta, fill=(255, 255, 255))
    m.save(os.path.join(d, f"mosaico-{n}.png"))
