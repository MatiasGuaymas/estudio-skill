#!/usr/bin/env python3
"""Extrae el texto de una fuente (PDF o texto plano) a un .txt con una marca por página, para citar y verificar.

Uso:
  extraer_texto.py <fuente> <salida.txt> [--layout]
  extraer_texto.py --lote <dir-estudio> [--raiz DIR] [--layout]

Marca de página: una línea `=== p N ===`, donde N es SIEMPRE la página física del PDF (la que muestra el visor),
contando desde 1. Acá no se aplica ningún desfase: si la página impresa de un libro no coincide con la del PDF, la
diferencia se anota una sola vez, en la columna `desfase` de fuentes.tsv, y la usa citas.py. Tener el desfase en un
solo lugar evita que se aplique dos veces (o ninguna) y se termine verificando contra la página equivocada.

--lote recorre <dir-estudio>/fuentes.tsv y extrae cada fila que todavía no tiene <dir-estudio>/texto/<id>.txt o cuyo
archivo cambió después. Las rutas de fuentes.tsv son relativas a --raiz (por defecto, el directorio actual).

Las clases grabadas (tipo `clase`, o una ruta que es un enlace, un video o un audio) no se extraen acá: se
transcriben con clases.py.

Al final informa qué páginas quedaron sin texto: son escaneos o fotos y hay que leerlas como imagen.
--layout conserva la disposición en columnas (útil para tablas; peor para prosa).
Requisito para PDF: poppler (pdftotext).
"""
import csv, os, re, shutil, subprocess, sys

MIN_CARACTERES = 20          # menos que esto en una página = sin texto (escaneo, foto, solo una figura)
TEXTO_PLANO = {".txt", ".md", ".tex", ".org", ".html", ".htm", ".csv", ".tsv"}
GRABACIONES = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".wmv", ".flv", ".mpg", ".mpeg", ".3gp", ".ogv",
               ".mp3", ".m4a", ".wav", ".ogg", ".opus", ".aac", ".flac", ".wma", ".aiff", ".amr"}


def es_clase(fila):
    ruta = (fila.get("ruta") or "").strip()
    return ((fila.get("tipo") or "").strip() == "clase" or re.match(r"https?://", ruta, re.I) is not None
            or os.path.splitext(ruta)[1].lower() in GRABACIONES)


def paginas_de(fuente, layout):
    ext = os.path.splitext(fuente)[1].lower()
    if ext in TEXTO_PLANO:
        return [open(fuente, encoding="utf-8", errors="replace").read()]
    if ext != ".pdf":
        raise ValueError(f"formato no soportado ({ext}): convertilo a PDF primero (convertir_office.sh)")
    if not shutil.which("pdftotext"):
        raise RuntimeError("falta pdftotext (poppler). Corré chequeo.sh para ver cómo instalarlo.")
    cmd = ["pdftotext", "-enc", "UTF-8"] + (["-layout"] if layout else []) + [fuente, "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "replace").strip() or "pdftotext falló")
    partes = r.stdout.decode("utf-8", "replace").split("\f")
    return partes[:-1] if len(partes) > 1 else partes       # pdftotext cierra cada página con un salto de página


def rangos(nums):
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else f"{nums[i]}–{nums[j]}")
        i = j + 1
    return ", ".join(out)


def extraer(fuente, salida, layout=False):
    """Devuelve (páginas, lista de páginas sin texto)."""
    pags = paginas_de(fuente, layout)
    vacias = []
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    with open(salida, "w", encoding="utf-8") as f:
        for n, texto in enumerate(pags, 1):
            lineas = [l.rstrip() for l in texto.splitlines() if l.strip()]
            if sum(len(l.replace(" ", "")) for l in lineas) < MIN_CARACTERES:
                vacias.append(n)
            f.write(f"=== p {n} ===\n")
            f.write("\n".join(lineas) + ("\n" if lineas else ""))
    return len(pags), vacias


def informe(nombre, n, vacias):
    estado = "si" if not vacias else ("no" if len(vacias) == n else "parcial")
    extra = f"; sin texto: p. {rangos(vacias)}" if vacias and estado == "parcial" else ""
    print(f"{nombre}: {n} páginas, texto={estado}{extra}")
    return estado


def main():
    args = [x for x in sys.argv[1:] if x != "--layout"]
    layout = "--layout" in sys.argv
    if len(args) >= 2 and args[0] == "--lote":
        base = args[1]
        raiz = args[args.index("--raiz") + 1] if "--raiz" in args else "."
        ftsv = os.path.join(base, "fuentes.tsv")
        filas = list(csv.DictReader(open(ftsv, encoding="utf-8"), delimiter="\t"))
        hechos = salteados = clases = 0
        for r in filas:
            fid, ruta = (r.get("id") or "").strip(), (r.get("ruta") or "").strip()
            if not fid or not ruta:
                continue
            if es_clase(r):
                clases += 1
                continue
            origen, destino = os.path.join(raiz, ruta), os.path.join(base, "texto", fid + ".txt")
            if not os.path.exists(origen):
                print(f"{fid}: NO ESTÁ {ruta}")
                continue
            if os.path.exists(destino) and os.path.getmtime(destino) >= os.path.getmtime(origen):
                salteados += 1
                continue
            try:
                n, vacias = extraer(origen, destino, layout)
                informe(fid, n, vacias)
                hechos += 1
            except (ValueError, RuntimeError) as e:
                print(f"{fid}: NO SE EXTRAJO ({e})")
        print(f"== {hechos} extraídas, {salteados} ya estaban al día. "
              "Anotá en la columna `texto` de fuentes.tsv el valor informado (si / parcial / no).")
        if clases:
            print(f"== {clases} clases grabadas sin tocar: se transcriben con `clases.py transcribir --lote`.")
        return
    if len(args) != 2:
        sys.exit(__doc__)
    try:
        n, vacias = extraer(args[0], args[1], layout)
    except (ValueError, RuntimeError) as e:
        sys.exit(f"{args[0]}: {e}")
    informe(args[1], n, vacias)


if __name__ == "__main__":
    main()
