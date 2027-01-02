#!/usr/bin/env python3
"""Lista lo que cuesta leer en los .tex de una guía: párrafos de prosa largos y enumeraciones corridas.

Uso: densidad.py [--umbral N] [--det N] capitulo.tex ...

Un párrafo es «largo» si su texto visible (sin macros ni citas) pasa de N caracteres (por defecto 560, unos cinco
renglones con la maqueta del plugin). Una «enumeración corrida» es un párrafo que guarda una lista sin armar: tres
o más «;», tres o más marcas de orden (primero, después, por último…) o incisos «a) … b) … c) …» seguidos.
No mira tablas, figuras, bloques de código ni enunciados (son textuales: no se tocan). En una respuesta, cada
inciso separado con \\ri cuenta aparte. Con --det N muestra hasta N casos por archivo, con su línea.
Es una ayuda para decidir qué releer: lo que lista no siempre se cambia («Que se lea fácil» en contenido.md).
"""
import re
import sys

UMBRAL = 560
SALTEAR = ('tabular', 'tabularx', 'tikzpicture', 'codigo', 'center', 'figure', 'longtable', 'verbatim', 'array',
           'enunciado', 'enunciadolargo')
LISTAS = ('itemize', 'enumerate', 'description')
CORTE = re.compile(r'\\(section|subsection|subsubsection|paragraph|begin|end|item|medskip|smallskip|bigskip|'
                   r'par\b|resp\b|reservar|piefig|noindent\s*$)')
SIN_TEXTO = ('\\begin', '\\end', '\\section', '\\subsection', '\\subsubsection', '\\medskip', '\\smallskip',
             '\\bigskip', '\\reservar', '\\piefig')


def visible(s):
    s = re.sub(r'\\(fte|ev)\{[^}]*\}\{[^}]*\}', '[c]', s)
    s = re.sub(r'\\[a-zA-Z]+\*?(\[[^\]]*\])?', '', s)
    s = re.sub(r'[{}$~]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def parrafos(ruta):
    salida, buf, inicio, salto = [], [], 0, 0

    def cerrar():
        nonlocal buf
        if buf and not buf[0].startswith(('\\tikzset', '\\newcommand', '\\renewcommand', '\\def', '\\pgfkeys')):
            salida.append((inicio, ' '.join(buf)))
        buf = []

    for n, linea in enumerate(open(ruta, encoding='utf-8'), 1):
        t = linea.strip()
        if t.startswith('%'):
            continue
        m = re.match(r'(?:\\reservar\{[^}]*\})?\s*\\begin\{(\w+)\*?\}', t)
        if m and m.group(1) in SALTEAR:
            salto += 1
        if salto:
            if re.search(r'\\end\{(%s)\*?\}' % '|'.join(SALTEAR), t):
                salto -= 1
            cerrar()
            continue
        if re.match(r'\\(begin|end)\{(%s)\}' % '|'.join(LISTAS), t):
            cerrar()
            continue
        if t == '' or CORTE.match(t):
            cerrar()
            if t.startswith('\\item'):
                inicio, buf = n, [t[5:]]
            elif t and not t.startswith(SIN_TEXTO):
                inicio, buf = n, [t]
            continue
        if not buf:
            inicio = n
        buf.append(t)
    cerrar()
    return salida


def corrida(t):
    return len(t) > 250 and (
        t.count('; ') >= 3
        or len(re.findall(r'\b(primero|segundo|tercero|después|luego|por último)\b', t, re.I)) >= 3
        or len(re.findall(r'(?:^|\s)\(?[a-d1-4i]{1,3}\)\s', t)) >= 3)


def main():
    global UMBRAL
    args, det = sys.argv[1:], 0
    while args and args[0].startswith('--'):
        if args[0] == '--det':
            det = int(args[1])
        elif args[0] == '--umbral':
            UMBRAL = int(args[1])
        else:
            sys.exit(__doc__)
        args = args[2:]
    if not args:
        sys.exit(__doc__)
    tp = tl = tc = 0
    for ruta in args:
        ps = [(n, visible(parte)) for n, t in parrafos(ruta) for parte in re.split(r'\\ri\b', t)]
        ps = [(n, t) for n, t in ps if len(t) > 40]
        largos = [(n, t) for n, t in ps if len(t) > UMBRAL]
        corridas = [(n, t) for n, t in ps if corrida(t)]
        tp, tl, tc = tp + len(ps), tl + len(largos), tc + len(corridas)
        nombre = ruta.split('/')[-1]
        print(f'{nombre:44s} párrafos {len(ps):4d} · largos {len(largos):3d} · enumeraciones corridas {len(corridas):3d}')
        if det:
            for n, t in sorted(largos, key=lambda x: -len(x[1]))[:det]:
                print(f'   línea {n} · largo ({len(t)}): {t[:110]}…')
            for n, t in corridas[:det]:
                print(f'   línea {n} · enumeración: {t[:110]}…')
    print(f'TOTAL párrafos {tp} · largos {tl} · enumeraciones corridas {tc}')


if __name__ == '__main__':
    main()
