#!/usr/bin/env python3
"""Arma el paquete de verificación de citas: cada página citada en la guía, con su texto y las líneas de la guía
que la citan. Así quien verifica compara afirmación contra fuente sin buscar nada. No usa modelo.

Uso: citas.py <dir-estudio> <dir-salida> cap*.tex [--max N]

Convención única (la misma en toda la base, no hay reglas que escribir a mano):
  \\fte{ID}{lugar}     ID = columna `id` de <dir-estudio>/fuentes.tsv. El texto está en <dir-estudio>/texto/ID.txt,
                       con marcas `=== p N ===` (N = página física del PDF; las escribe extraer_texto.py).
                       `lugar` = página o diapositiva TAL COMO LA VE QUIEN LEE la fuente (la impresa, en un libro).
                       Puede ser una, un rango o una lista: 14 · 28–32 · 14, 16. Se revisan hasta 3 páginas.
  desfase              columna de fuentes.tsv: página del PDF menos página impresa. Es el único lugar donde vive.
                       La marca que se busca es `=== p (lugar + desfase) ===`.
  \\fte{V03}{12:34}    si la fuente es una clase grabada (su texto tiene renglones `[12:34] ...`, los escribe
                       clases.py), `lugar` es el minuto: uno, un tramo o una lista: 12:34 · 12:34–15:10 · 1:02:15.
                       Se muestra lo que se dijo desde un poco antes hasta un minuto después.
  \\ev{examen}{n}       referencia a una pregunta de una evaluación: se comprueba que exista en
                       <dir-estudio>/evaluaciones/banco.tsv (columnas `examen` y `n`).

Deja <dir-salida>/<capitulo>.md (uno por .tex con citas) y <dir-salida>/RESUMEN.md con:
  - errores seguros: ID que no está en fuentes.tsv, página o minuto que no existe, evaluación o pregunta que no
    existe;
  - citas no verificables por script: fuentes sin texto (escaneos, clases sin transcribir) o citas sin número de
    página o sin minuto;
  - cuántas veces se cita cada fuente (sirve para armar la leyenda de fuentes de la guía).
"""
import csv, os, re, sys
from collections import Counter, defaultdict


def leer_args(s, i):
    """Lee {..}{..} desde s[i]; devuelve (lista de argumentos, posición final)."""
    args = []
    while i < len(s) and s[i] == "{":
        nivel, j = 0, i
        while j < len(s):
            if s[j] == "{" and s[j - 1] != "\\":
                nivel += 1
            elif s[j] == "}" and s[j - 1] != "\\":
                nivel -= 1
                if nivel == 0:
                    break
            j += 1
        args.append(s[i + 1:j])
        i = j + 1
    return args, i


def limpiar(a):
    a = a.replace("\\_", "_").replace("\\#", "#").replace("~", " ").replace("--", "–")
    return re.sub(r"\\[a-zA-Z]+\s*", "", a).strip()


def paginas(p):
    p = p.strip()
    m = re.fullmatch(r"\D*(\d+)\s*[–-]\s*(\d+)\D*", p)
    if m:
        a, b = int(m[1]), int(m[2])
        if b < a:
            b = int(str(a)[:-len(m[2])] + m[2])           # "247-9" -> 249
        return list(range(a, min(b, a + 2) + 1))
    return [int(x) for x in re.findall(r"\d+", p)][:3]


RX_MINUTO = r"\d+(?::\d\d){1,2}"


def a_seg(t):
    s = 0
    for parte in t.split(":"):
        s = s * 60 + int(parte)
    return s


def hms(s):
    h, r = divmod(int(s), 3600)
    return f"{h}:{r // 60:02d}:{r % 60:02d}" if h else f"{r // 60}:{r % 60:02d}"


def tiempos(lugar):
    """Minutos de una cita a una clase: «12:34», «12:34–15:10», «5:10, 1:02:15» -> [(inicio, fin)] en segundos."""
    return [(a_seg(a), a_seg(b) if b else a_seg(a))
            for a, b in re.findall(rf"({RX_MINUTO})(?:\s*[–-]\s*({RX_MINUTO}))?", lugar)]


_clases = {}


def renglones_clase(archivo):
    """([(segundos, texto)], duración) si el texto es de una clase grabada (renglones `[12:34] ...`); si no, None."""
    if archivo not in _clases:
        lineas, dur = [], 0
        with open(archivo, encoding="utf-8", errors="replace") as f:
            for linea in f:
                m = re.match(rf"\[({RX_MINUTO})\]\s?(.*)", linea)
                if m:
                    lineas.append((a_seg(m[1]), m[2].rstrip()))
                elif linea.startswith("# duracion:") and re.search(RX_MINUTO, linea):
                    dur = a_seg(re.search(RX_MINUTO, linea)[0])
        _clases[archivo] = (lineas, dur or lineas[-1][0] + 30) if lineas else None
    return _clases[archivo]


_cache = {}


def bloques(archivo):
    if archivo not in _cache:
        b, actual = {}, None
        with open(archivo, encoding="utf-8", errors="replace") as f:
            for linea in f:
                m = re.fullmatch(r"=== p (\d+) ===\s*", linea)
                if m:
                    actual = int(m[1])
                    b[actual] = []
                elif actual is not None:
                    b[actual].append(linea.rstrip())
        _cache[archivo] = b
    return _cache[archivo]


def main():
    argv = sys.argv[1:]
    maxc = 1500                                           # texto por página: alcanza para verificar
    if "--max" in argv:
        i = argv.index("--max")
        maxc = int(argv[i + 1])
        del argv[i:i + 2]
    if len(argv) < 3:
        sys.exit(__doc__)
    base, out, tex = argv[0], argv[1], argv[2:]
    ftsv = os.path.join(base, "fuentes.tsv")
    if not os.path.exists(ftsv):
        sys.exit(f"No existe {ftsv}")
    fuentes = {(r.get("id") or "").strip(): r for r in csv.DictReader(open(ftsv, encoding="utf-8"), delimiter="\t")}
    banco = set()
    btsv = os.path.join(base, "evaluaciones", "banco.tsv")
    if os.path.exists(btsv):
        for r in csv.DictReader(open(btsv, encoding="utf-8"), delimiter="\t"):
            banco.add(((r.get("examen") or "").strip(), (r.get("n") or "").strip()))
    examenes = {e for e, _ in banco}
    rx = re.compile(r"\\(fte|ev)(?![a-zA-Z])\s*")
    os.makedirs(out, exist_ok=True)
    errores, no_verif, usos_fuente, total = [], [], Counter(), 0

    for t in tex:
        lineas = open(t, encoding="utf-8").read().split("\n")
        por_pagina = defaultdict(list)       # (id, "p", página física, ·) o (id, "t", desde, hasta) -> [(línea, contexto, lugar)]
        for n, linea in enumerate(lineas, 1):
            if linea.lstrip().startswith("%"):
                continue
            for m in rx.finditer(linea):
                args, _ = leer_args(linea, m.end())
                if not args:
                    continue
                total += 1
                donde = f"{os.path.basename(t)}:{n}"
                ctx = linea.strip()[:400]
                a = [limpiar(x) for x in args] + [""]
                if m[1] == "ev":
                    if banco and (a[0] not in examenes or (a[1] and (a[0], a[1]) not in banco)):
                        errores.append(f"{donde} \\ev{{{a[0]}}}{{{a[1]}}}: no está en banco.tsv")
                    continue
                fid, lugar = a[0], a[1]
                usos_fuente[fid] += 1
                f = fuentes.get(fid)
                if f is None:
                    errores.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: «{fid}» no está en fuentes.tsv")
                    continue
                archivo = os.path.join(base, "texto", fid + ".txt")
                if not os.path.exists(archivo):
                    if (f.get("tipo") or "").strip() == "clase" or tiempos(lugar):
                        no_verif.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: la clase no está transcripta "
                                        "(clases.py transcribir); no se puede comprobar qué se dijo")
                    else:
                        no_verif.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: la fuente no tiene texto extraído "
                                        f"(texto={f.get('texto', '?')}); mirá la página como imagen")
                    continue
                clase, minutos = renglones_clase(archivo), tiempos(lugar)
                if clase is not None:                     # clase grabada: se cita por minuto
                    if not minutos:
                        no_verif.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: la cita a una clase no dice el minuto")
                    for ini, fin in minutos[:3]:
                        if max(ini, fin) > clase[1] + 5:
                            errores.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: no existe el minuto {hms(max(ini, fin))}; "
                                           f"{fid} dura {hms(clase[1])}")
                        else:
                            por_pagina[(fid, "t", ini, fin)].append((n, ctx, lugar))
                    continue
                if minutos:
                    errores.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: «{lugar}» es un minuto, pero {fid} no es una "
                                   "clase grabada")
                    continue
                if re.match(r"(ej|ejercicio|preg|pregunta|n)\b", lugar.strip(), re.I):
                    # «ej. 7» de un examen corregido es un ejercicio, no la página 7
                    no_verif.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: es un ejercicio, no una página; cotejalo con la "
                                    f"transcripción (evaluaciones/corregidos/{fid}.md) o con el escaneo")
                    continue
                pags = paginas(lugar)
                if not pags:
                    no_verif.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: sin número de página")
                    continue
                try:
                    desfase = int((f.get("desfase") or "0").strip() or 0)
                except ValueError:
                    desfase = 0
                b = bloques(archivo)
                for p in pags:
                    fisica = p + desfase
                    if fisica not in b:
                        ultima = max(b) if b else 0
                        errores.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: no existe la p. {p}"
                                       + (f" (física {fisica}, desfase {desfase})" if desfase else "")
                                       + f"; {fid} tiene {ultima} páginas")
                    else:
                        por_pagina[(fid, "p", fisica, fisica)].append((n, ctx, lugar))
                        if not "".join(b[fisica]).strip():
                            no_verif.append(f"{donde} \\fte{{{fid}}}{{{lugar}}}: la p. {p} no tiene texto "
                                            "(escaneo o figura); mirala como imagen")
        if not por_pagina:
            continue
        nombre = os.path.splitext(os.path.basename(t))[0]
        with open(os.path.join(out, nombre + ".md"), "w", encoding="utf-8") as fh:
            fh.write(f"# Citas de {os.path.basename(t)}\n\nPor cada página citada: su texto y las líneas que la citan.\n")
            for (fid, clase, desde, hasta), usos in sorted(por_pagina.items(), key=lambda kv: kv[1][0][0]):
                archivo = os.path.join(base, "texto", fid + ".txt")
                if clase == "t":                          # lo dicho desde un poco antes hasta un minuto después
                    texto = "\n".join(f"[{hms(seg)}] {t}" for seg, t in renglones_clase(archivo)[0]
                                      if desde - 25 <= seg <= hasta + 60)[:maxc]
                    tramo = hms(desde) + (f"–{hms(hasta)}" if hasta != desde else "")
                    fh.write(f"\n## {fid} · minuto {tramo}\n```\n{texto}\n```\n")
                else:
                    texto = "\n".join(bloques(archivo)[desde])[:maxc]
                    vacia = "" if texto.strip() else "  (página sin texto: es una imagen, mirala con Read)"
                    fh.write(f"\n## {fid} · p. física {desde}{vacia}\n```\n{texto}\n```\n")
                for n, ctx, lugar in usos:
                    fh.write(f"- L{n} [{fid} · {lugar}]: {ctx}\n")
    with open(os.path.join(out, "RESUMEN.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# Resumen\n\n{total} citas revisadas.\n\n## Errores seguros ({len(errores)})\n")
        fh.writelines(f"- {e}\n" for e in errores)
        fh.write(f"\n## No verificables por script ({len(no_verif)})\n")
        fh.writelines(f"- {e}\n" for e in no_verif)
        fh.write("\n## Fuentes citadas\n")
        for fid, c in usos_fuente.most_common():
            f = fuentes.get(fid, {})
            fh.write(f"- {fid} ×{c}: {f.get('ruta', '¿?')}\n")
    print(f"{total} citas; {len(errores)} errores seguros; {len(no_verif)} no verificables -> {out}/RESUMEN.md")


if __name__ == "__main__":
    main()
