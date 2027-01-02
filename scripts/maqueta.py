#!/usr/bin/env python3
"""Mide la maqueta de un PDF página por página: cuántas insignias y barras negras tiene y hasta dónde se llena.

Uso: maqueta.py <pdf> [--max N] [--hueco F] [--tsv salida.tsv]

Una «insignia» es un rótulo lleno en negro (Definición, Respuesta, el origen de una solución); una «barra», el
título de un recuadro de cuidado, que ocupa el ancho del texto. No cuenta la sigla del encabezado ni el folio.
Lista las páginas con más de N piezas (por defecto 4) y las que terminan antes de la fracción F del alto (por
defecto 0.60), última incluida: así aparecen las páginas recargadas y las medio vacías sin mirar todo el
documento. Con --tsv guarda la cuenta de cada página, para comparar antes y después de un cambio.
También cuenta como pieza una forma negra del mismo tamaño dentro de una figura: lo que lista se mira antes de tocar.
Requisitos: poppler y Pillow (si falta Pillow y hay `uv`, se usa solo).
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

try:
    from PIL import Image, ImageFilter
except ImportError:
    if shutil.which('uv') and not os.environ.get('ESTUDIO_MAQUETA_UV'):
        os.environ['ESTUDIO_MAQUETA_UV'] = '1'
        os.execvp('uv', ['uv', 'run', '--quiet', '--no-project', '--with', 'pillow', 'python',
                         os.path.abspath(__file__)] + sys.argv[1:])
    sys.exit('Hace falta Pillow (pip install pillow) o tener uv instalado.')

DPI = 100
MM = DPI / 25.4
TRAMO = re.compile(b'\xff+')


def componentes(mascara):
    """Cajas (x0, y0, x1, y1) de las manchas de una máscara en modo L (255 = mancha)."""
    ancho, alto = mascara.size
    datos = mascara.tobytes()
    padre, caja, previos = [], [], []

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i

    for y in range(alto):
        fila = datos[y * ancho:(y + 1) * ancho]
        actuales = []
        if b'\xff' in fila:
            for m in TRAMO.finditer(fila):
                a, b = m.start(), m.end()
                i = len(padre)
                padre.append(i)
                caja.append([a, y, b, y + 1])
                for pa, pb, pi in previos:
                    if pa < b and a < pb:
                        r1, r2 = raiz(i), raiz(pi)
                        if r1 != r2:
                            padre[r1] = r2
                            c1, c2 = caja[r1], caja[r2]
                            c2[0], c2[1] = min(c1[0], c2[0]), min(c1[1], c2[1])
                            c2[2], c2[3] = max(c1[2], c2[2]), max(c1[3], c2[3])
                actuales.append((a, b, i))
        previos = actuales
    return [tuple(caja[i]) for i in range(len(padre)) if padre[i] == i]


def pagina(ruta):
    im = Image.open(ruta).convert('L')
    w, h = im.size
    # El alto útil va del 7,5 % al 92,5 % de la hoja. El recorte empieza un poco antes (pero debajo del
    # encabezado) para no cortar por la mitad una barra que esté pegada al borde de arriba.
    arriba, abajo, corte = int(h * 0.075), int(h * 0.925), int(h * 0.058)
    cuerpo = im.crop((int(w * 0.06), corte, int(w * 0.94), abajo))
    tinta = cuerpo.point(lambda v: 255 if v < 160 else 0).getbbox()
    lleno = round(max(0, tinta[3] - (arriba - corte)) / (abajo - arriba), 2) if tinta else 0.0
    negro = cuerpo.point(lambda v: 255 if v < 90 else 0)
    # Cerrar (tapa las letras blancas del rótulo) y abrir (borra texto y líneas): quedan los bloques llenos.
    masa = negro.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    masa = masa.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    insignias = barras = 0
    for x0, y0, x1, y1 in componentes(masa):
        alto_mm, ancho_mm = (y1 - y0) / MM, (x1 - x0) / MM
        if not 2.2 <= alto_mm <= 7.5 or ancho_mm < 5:
            continue
        area = (x1 - x0) * (y1 - y0)
        # Un rótulo es un rectángulo lleno; una letra grande o un dibujo, no.
        if masa.crop((x0, y0, x1, y1)).histogram()[255] / area < 0.85:
            continue
        if negro.crop((x0, y0, x1, y1)).histogram()[255] / area < 0.55:
            continue
        if ancho_mm > 100:
            barras += 1
        elif ancho_mm <= 60:
            insignias += 1
    return insignias, barras, lleno


def analizar(pdf):
    d = tempfile.mkdtemp(prefix='maqueta-')
    try:
        subprocess.run(['pdftoppm', '-r', str(DPI), '-gray', '-png', pdf, os.path.join(d, 'p')], check=True)
        numero = lambda f: int(f.rsplit('-', 1)[1][:-4])
        return [(numero(f),) + pagina(f) for f in sorted(glob.glob(os.path.join(d, 'p-*.png')), key=numero)]
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main():
    args, mx, hueco, tsv = sys.argv[1:], 4, 0.60, None
    for op in ('--max', '--hueco', '--tsv'):
        if op in args:
            i = args.index(op)
            valor = args[i + 1]
            del args[i:i + 2]
            if op == '--max':
                mx = int(valor)
            elif op == '--hueco':
                hueco = float(valor)
            else:
                tsv = valor
    if len(args) != 1:
        sys.exit(__doc__)
    filas = analizar(args[0])
    ti, tb = sum(f[1] for f in filas), sum(f[2] for f in filas)
    print(f'{len(filas)} páginas · {ti} insignias y {tb} barras · {(ti + tb) / len(filas):.2f} piezas por página')
    rec = [f for f in filas if f[1] + f[2] > mx]
    print(f'páginas con más de {mx} piezas: ' + (' '.join(f'{n}({i}+{b})' for n, i, b, _ in rec) or 'ninguna'))
    hue = [f for f in filas if f[3] < hueco]
    print(f'páginas que terminan antes del {hueco:.2f}: ' + (' '.join(f'{n}({l})' for n, _, _, l in hue) or 'ninguna'))
    if tsv:
        with open(tsv, 'w', encoding='utf-8') as o:
            o.write('pagina\tinsignias\tbarras\tlleno\n')
            for f in filas:
                o.write('\t'.join(map(str, f)) + '\n')


if __name__ == '__main__':
    main()
