"""Une portadas y guías en un PDF para anillar en doble faz, con TODAS las portadas
del lado derecho (página impar) y cada guía con la paridad con la que fue compilada.

Uso:
  python unir_anillado.py salida.pdf \
      --portada guia1.pdf:1 --cuerpo guia1.pdf --saltear 1 \
      --portada guia2.pdf:1 --cuerpo guia2.pdf --saltear 1

  --portada X      PDF de una página (o X.pdf:N para tomar la página N de un PDF de varias)
  --dorso-blanco   pone una página en blanco detrás de la última portada
  --cuerpo Y       guía compilada en doble faz; con --saltear K se omiten sus primeras K
                   páginas (p. ej. su portada original o una página i en blanco)
  --blanca B       PDF de una página en blanco para rellenar (opcional: si falta, se genera una A4)

Reglas que aplica:
  * Cada portada debe caer en página impar: si no, inserta una blanca antes.
  * La página k de un cuerpo debe caer en una posición con la misma paridad que k
    (para que el margen interno quede del lado del anillado). Si al saltear K páginas
    la paridad no coincide, inserta una blanca.
Requisito: poppler (pdfseparate, pdfunite, pdfinfo).
"""
import subprocess, sys, tempfile, os, argparse

def paginas(pdf):
    out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    return int([l for l in out.splitlines() if l.startswith("Pages:")][0].split()[1])

def correr(cmd):
    """Ejecuta una herramienta de poppler sin llenar la salida de avisos; si falla, muestra el error."""
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"{cmd[0]} falló: {r.stderr.strip()[-600:]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("salida"); ap.add_argument("--blanca")
    args, resto = ap.parse_known_args()
    tmp = tempfile.mkdtemp()
    secuencia = []          # lista de rutas de PDFs de una página

    def separar(pdf):
        d = tempfile.mkdtemp(dir=tmp)
        correr(["pdfseparate", pdf, os.path.join(d, "p-%04d.pdf")])
        return [os.path.join(d, f) for f in sorted(os.listdir(d))]

    def una_pagina(spec):
        pdf, _, n = spec.partition(":")
        return separar(pdf)[int(n) - 1 if n else 0]

    if args.blanca:
        args.blanca = una_pagina(args.blanca)    # admite "archivo.pdf:N"
    else:                                        # sin --blanca: genera una página A4 en blanco
        args.blanca = os.path.join(tmp, "blanca.pdf")
        cuerpo = (b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
                  b"2 0 obj\n<< /Type /Pages /Count 1 /Kids [3 0 R] >>\nendobj\n"
                  b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] >>\nendobj\n")
        o1, o2, o3 = cuerpo.index(b"1 0 obj"), cuerpo.index(b"2 0 obj"), cuerpo.index(b"3 0 obj")
        xref = len(cuerpo)
        cuerpo += (b"xref\n0 4\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % o for o in (o1, o2, o3))
                   + b"trailer\n<< /Size 4 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % xref)
        open(args.blanca, "wb").write(cuerpo)
    i = 0
    while i < len(resto):
        tok = resto[i]
        if tok == "--portada":
            pag = una_pagina(resto[i + 1]); i += 2
            if len(secuencia) % 2 == 1:          # la próxima posición es par: rellenar
                secuencia.append(args.blanca)
            secuencia.append(pag)
        elif tok == "--dorso-blanco":
            secuencia.append(args.blanca); i += 1
        elif tok == "--cuerpo":
            pdf = resto[i + 1]; i += 2
            k = 0
            if i < len(resto) and resto[i] == "--saltear":
                k = int(resto[i + 1]); i += 2
            pags = separar(pdf)[k:]
            primera = k + 1                       # número de página dentro de la guía
            pos = len(secuencia) + 1              # posición que ocuparía en el anillado
            if (primera % 2) != (pos % 2):
                secuencia.append(args.blanca)
            secuencia.extend(pags)
        else:
            sys.exit(f"argumento desconocido: {tok}")
    correr(["pdfunite", *secuencia, args.salida])
    print(f"{args.salida}: {paginas(args.salida)} páginas")
    for n, p in enumerate(secuencia, 1):
        if p == args.blanca:
            print(f"  pág. {n}: en blanco")

if __name__ == "__main__":
    main()
