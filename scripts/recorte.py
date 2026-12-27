#!/usr/bin/env python3
"""Saca una imagen de una página de un PDF (entera o una zona) para ponerla en una guía con \\figura.

Uso:
    recorte.py <archivo.pdf> <página> <salida.png> [--zona X0,Y0,X1,Y1] [--dpi 160] [--gris]

  <página>   número de página FÍSICA del PDF, empezando en 1 (la de las marcas `=== p N ===` de texto/).
  --zona     rectángulo a recortar, en porcentajes del ancho y del alto de la página, desde arriba a la izquierda.
             Ejemplo: --zona 0,20,100,75 deja la franja que va del 20 % al 75 % del alto, a todo el ancho.
             Sin --zona sale la página entera (lo normal para una diapositiva).
  --dpi      resolución. 160 alcanza para media página de ancho; subilo si la imagen va a ancho completo.
  --gris     la guarda en escala de grises (para ver cómo va a quedar impresa).

Sirve para lo que no conviene redibujar: un diagrama de la cátedra con mucho detalle, una figura de un enunciado,
una hoja corregida a mano. Para fotos (jpg, png) no hace falta: \\figura las toma directamente.
Necesita poppler (pdftoppm, pdfinfo).
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path


def tamano_pagina(pdf, pagina):
    """Ancho y alto de la página en puntos, ya girados si la página tiene rotación."""
    general = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True)
    if general.returncode != 0:
        sys.exit(f"No se pudo leer {pdf}: {general.stderr.strip() or 'pdfinfo falló'}")
    total = re.search(r"Pages:\s+(\d+)", general.stdout)
    if total and not 1 <= pagina <= int(total.group(1)):
        sys.exit(f"La página {pagina} no existe: {pdf.name} tiene {total.group(1)}")
    r = subprocess.run(["pdfinfo", "-f", str(pagina), "-l", str(pagina), str(pdf)], capture_output=True, text=True)
    m = re.search(r"Page\s+%d\s+size:\s+([\d.]+)\s+x\s+([\d.]+)\s+pts" % pagina, r.stdout)
    if not m:
        sys.exit(f"No se pudo leer el tamaño de la página {pagina} de {pdf}")
    ancho, alto = float(m.group(1)), float(m.group(2))
    rot = re.search(r"Page\s+%d\s+rot:\s+(\d+)" % pagina, r.stdout)
    if rot and int(rot.group(1)) in (90, 270):
        ancho, alto = alto, ancho
    return ancho, alto


def main():
    ap = argparse.ArgumentParser(description="Imagen de una página de un PDF, entera o recortada.")
    ap.add_argument("pdf")
    ap.add_argument("pagina", type=int)
    ap.add_argument("salida")
    ap.add_argument("--zona", help="X0,Y0,X1,Y1 en porcentajes (0 a 100)")
    ap.add_argument("--dpi", type=int, default=160)
    ap.add_argument("--gris", action="store_true")
    a = ap.parse_args()

    pdf, salida = Path(a.pdf), Path(a.salida)
    if not pdf.is_file():
        sys.exit(f"No existe {pdf}")
    if salida.suffix.lower() != ".png":
        sys.exit("La salida tiene que terminar en .png")
    ancho, alto = tamano_pagina(pdf, a.pagina)
    orden = ["pdftoppm", "-f", str(a.pagina), "-l", str(a.pagina), "-r", str(a.dpi), "-png", "-singlefile"]
    if a.gris:
        orden.append("-gray")
    if a.zona:
        try:
            x0, y0, x1, y1 = (float(v) for v in a.zona.split(","))
        except ValueError:
            sys.exit("--zona lleva cuatro números separados por comas: X0,Y0,X1,Y1")
        if not (0 <= x0 < x1 <= 100 and 0 <= y0 < y1 <= 100):
            sys.exit("--zona: cada valor va de 0 a 100, con X0 < X1 e Y0 < Y1")
        px = lambda puntos, pct: round(puntos / 72 * a.dpi * pct / 100)
        orden += ["-x", str(px(ancho, x0)), "-y", str(px(alto, y0)),
                  "-W", str(px(ancho, x1 - x0)), "-H", str(px(alto, y1 - y0))]
    salida.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(orden + [str(pdf), str(salida.with_suffix(""))], capture_output=True, text=True)
    if r.returncode != 0 or not salida.is_file():
        sys.exit(f"pdftoppm falló: {r.stderr.strip()}")
    print(f"{salida}  ({salida.stat().st_size // 1024} KB, página {a.pagina} de {pdf.name}"
          + (f", zona {a.zona}" if a.zona else "") + ")")


if __name__ == "__main__":
    main()
