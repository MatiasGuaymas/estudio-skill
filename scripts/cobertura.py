#!/usr/bin/env python3
"""Verifica que cada pregunta del alcance de una guía tenga su enunciado y su solución, sin gastar modelo.

Uso: cobertura.py <alcance.tsv> cap*.tex [-v]

alcance.tsv: las filas de evaluaciones/banco.tsv que esta guía tiene que cubrir (separado por tabulaciones, con
encabezado). Usa las columnas `examen`, `n` y, si está, `frase` (4 a 10 palabras textuales y distintivas del
enunciado, que se transcriban igual en LaTeX: evitá fórmulas y código). Las demás columnas se ignoran.

Qué controla por pregunta:
  enunciado   existe \\begin{enunciado}{examen}{n}
  solución    existe \\begin{solucion}{examen}{n}{origen}; el origen tiene que ser uno de los conocidos
  frase       la frase textual aparece en la guía: OK, PARCIAL (>= 75 % de las palabras cerca) o FALTA.
              PARCIAL suele ser un enunciado resumido o con otra redacción: hay que mirarlo.
Además lista los enunciados y soluciones que no están en el alcance (ids mal escritos o preguntas de más) y cada
\\dudosa con su línea, para cotejar con la tabla de respuestas dudosas.
"""
import csv, re, sys, unicodedata

ORIGENES = {"catedra", "docente", "propia", "companero", "sinverificar"}


def normalizar(s):
    s = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", s)        # comandos LaTeX (deja los argumentos)
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def main():
    verboso = "-v" in sys.argv
    args = [a for a in sys.argv[1:] if a != "-v"]
    if len(args) < 2:
        sys.exit(__doc__)
    inv, tex = args[0], args[1:]
    texto, mapa, dudosas = [], [], []
    enunciados, soluciones, sin_origen = {}, {}, []
    rx_env = re.compile(r"\\begin\{(enunciado|solucion)\}\{([^}]*)\}\{([^}]*)\}(?:\{([^}]*)\})?")
    pos = 0
    for t in tex:
        for n, linea in enumerate(open(t, encoding="utf-8"), 1):
            if linea.lstrip().startswith("%"):
                continue
            if "\\dudosa" in linea:
                dudosas.append(f"{t}:{n}: {linea.strip()[:120]}")
            for m in rx_env.finditer(linea):
                clave = (m[2].strip(), m[3].strip())
                if m[1] == "enunciado":
                    enunciados.setdefault(clave, f"{t}:{n}")
                else:
                    soluciones.setdefault(clave, (f"{t}:{n}", (m[4] or "").strip()))
                    if (m[4] or "").strip() not in ORIGENES:
                        sin_origen.append(f"{t}:{n}: origen «{m[4] or ''}» (válidos: {', '.join(sorted(ORIGENES))})")
            s = normalizar(linea) + " "
            texto.append(s)
            mapa.append((pos, t, n))
            pos += len(s)
    guia = "".join(texto)

    def ubicar(i):
        lo, hi = 0, len(mapa) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if mapa[mid][0] <= i:
                lo = mid
            else:
                hi = mid - 1
        return f"{mapa[lo][1]}:{mapa[lo][2]}"

    def buscar_frase(frase):
        frase = normalizar(frase)
        if not frase:
            return "-", ""
        i = guia.find(frase)
        if i >= 0:
            return "OK", ubicar(i)
        palabras = [w for w in frase.split() if len(w) > 2] or frase.split()
        mejor, donde = 0, ""
        ancla = max(palabras, key=len)                    # la palabra más larga ancla la búsqueda
        for m in re.finditer(r"\b" + re.escape(ancla) + r"\b", guia):
            ventana = guia[max(0, m.start() - 250): m.start() + 250]
            k = sum(1 for w in palabras if re.search(r"\b" + re.escape(w) + r"\b", ventana))
            if k > mejor:
                mejor, donde = k, ubicar(m.start())
        return ("PARCIAL", donde) if mejor >= 0.75 * len(palabras) else ("FALTA", "")

    filas = list(csv.DictReader(open(inv, encoding="utf-8"), delimiter="\t"))
    cuenta = {"completas": 0, "sin enunciado": 0, "sin solución": 0, "frase PARCIAL": 0, "frase FALTA": 0}
    origenes = {}
    alcance = set()
    for f in filas:
        clave = ((f.get("examen") or "").strip(), (f.get("n") or "").strip())
        if not clave[0]:
            continue
        alcance.add(clave)
        enu, sol = enunciados.get(clave), soluciones.get(clave)
        estado_frase, donde = buscar_frase(f.get("frase") or "")
        problemas = []
        if not enu:
            problemas.append("sin enunciado"); cuenta["sin enunciado"] += 1
        if not sol:
            problemas.append("sin solución"); cuenta["sin solución"] += 1
        else:
            origenes[sol[1]] = origenes.get(sol[1], 0) + 1
        if estado_frase in ("PARCIAL", "FALTA"):
            problemas.append(f"frase {estado_frase}"); cuenta[f"frase {estado_frase}"] += 1
        if not problemas:
            cuenta["completas"] += 1
        if problemas or verboso:
            print("\t".join([", ".join(problemas) or "OK", clave[0], clave[1], enu or donde or "",
                             (f.get("frase") or "")]))
    print(f"\n== {len(alcance)} preguntas en el alcance: " + ", ".join(f"{v} {k}" for k, v in cuenta.items()))
    if origenes:
        print("== Soluciones por origen: " + ", ".join(f"{k or '(vacío)'} {v}" for k, v in sorted(origenes.items())))
    de_mas = sorted((set(enunciados) | set(soluciones)) - alcance)
    if de_mas:
        print(f"== {len(de_mas)} en la guía que no están en el alcance (¿id mal escrito?):")
        for e, n in de_mas[:30]:
            print(f"  {e} n.º {n}  {enunciados.get((e, n)) or soluciones[(e, n)][0]}")
    if sin_origen:
        print(f"== {len(sin_origen)} soluciones con origen inválido:")
        for s in sin_origen:
            print("  " + s)
    print(f"== {len(dudosas)} \\dudosa (cotejá con la tabla de respuestas dudosas):")
    for d in dudosas:
        print("  " + d)


if __name__ == "__main__":
    main()
