#!/usr/bin/env python3
"""Explora carpetas de estudio SIN abrir el contenido de ningún archivo (solo nombres, tamaños y fechas).

Sirve para entender una carpeta que puede estar ordenada de cualquier manera: muestra un resumen acotado por
carpeta, separa el ruido (carpetas de compilación, binarios, control de versiones), cuenta las grabaciones de clases
(video o audio), avisa qué archivos están en la nube sin descargar y, si ya hay una base, qué cambió desde la última
vez.

Uso:
  explorar.py <carpeta> [<carpeta> ...] [--raiz DIR] [--prof N] [--tsv SALIDA.tsv] [--base DIR_ESTUDIO]

  --raiz   carpeta respecto de la cual se escriben las rutas (por defecto, el directorio actual)
  --prof   profundidad del resumen por carpeta (por defecto 3); lo que está más abajo se suma a su ancestro
  --tsv    escribe la lista completa de archivos candidatos (ruta, tam, mtime, nube, pista_tipo, pista_anio).
           No se imprime en pantalla: leé o filtrá ese archivo después, para no llenar el contexto.
  --base   carpeta `estudio/` de una materia: compara contra su fuentes.tsv y lista nuevos, cambiados y faltantes

Las "pistas" salen solo del nombre y la ruta: son una ayuda para clasificar, no una clasificación.
"""
import argparse, csv, os, re, sys, time, unicodedata
from collections import Counter, defaultdict

RUIDO_DIRS = {".git", ".svn", ".hg", "node_modules", "__pycache__", "venv", ".venv", "env", "target", "build",
              "dist", ".idea", ".vscode", ".settings", ".gradle", ".mvn", ".next", ".cache", ".pytest_cache",
              ".ipynb_checkpoints", ".Trash", ".trash"}
RUIDO_EXT = {".class", ".o", ".obj", ".pyc", ".pyo", ".jar", ".war", ".dll", ".so", ".dylib", ".exe", ".lock",
             ".aux", ".log", ".toc", ".out", ".synctex.gz", ".fls", ".fdb_latexmk", ".tmp", ".bak", ".swp"}
RUIDO_NOMBRES = {".DS_Store", "Thumbs.db", "desktop.ini", ".gitignore", ".gitattributes", ".classpath", ".project"}
CATEGORIAS = {
    "pdf": {".pdf"},
    "office": {".ppt", ".pptx", ".pps", ".ppsx", ".doc", ".docx", ".odt", ".odp", ".ods", ".xls", ".xlsx", ".key",
               ".pages", ".numbers", ".rtf"},
    "imagen": {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tif", ".tiff", ".gif", ".bmp"},
    "texto": {".md", ".txt", ".tex", ".org", ".html", ".htm", ".ipynb", ".url", ".webloc"},
    "grabacion": {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".wmv", ".flv", ".mpg", ".mpeg", ".3gp", ".ogv",
                  ".mp3", ".m4a", ".wav", ".ogg", ".opus", ".aac", ".flac", ".wma", ".aiff", ".amr"},
    "codigo": {".py", ".java", ".c", ".h", ".cpp", ".hpp", ".cs", ".js", ".ts", ".jsx", ".tsx", ".go", ".rs", ".rb",
               ".php", ".sql", ".sh", ".pas", ".hs", ".pl", ".m", ".r", ".kt", ".swift", ".scala", ".asm", ".s",
               ".xml", ".json", ".yml", ".yaml", ".toml", ".properties", ".css"},
}
CANDIDATAS = ("pdf", "office", "imagen", "texto", "grabacion")      # lo que puede ser material de estudio
PISTAS = [
    ("eval", r"parcial|final(es)?\b|examen|recuperatorio|\brecu\b|promocion|coloquio|evaluacion|cuestionario|quiz|"
             r"\btest\b|\bexam|midterm"),
    ("practica", r"practic[ao]|\btp ?\d*\b|trabajos? practicos?|ejercici|guia de (ejercicios|trabajos)|"
                 r"\blab(oratorio)?\b|problemas|homework|exercise"),
    ("resuelto", r"resuel|solucion|resolucion|correg|respuestas?|\bclave\b|solved|solution|answer"),
    ("teoria", r"teori[ac]|\bclases?\b|slides?|diapositiva|unidad|\bcap(itulo)? ?\d+|lecture|\btema ?\d+"),
    ("biblio", r"\blibros?\b|\bbooks?\b|bibliograf|edition|edicion"),
    ("admin", r"programa|regimen|cronograma|reglamento|calendario|syllabus|condiciones de (cursada|aprobacion)"),
    ("apunte", r"resumen|apuntes?|\bnotas\b|machete|cheat ?sheet|summary"),
]
PISTAS = [(n, re.compile(rx)) for n, rx in PISTAS]


def sin_acentos(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[_\-.]+", " ", s)


def categoria(nombre):
    ext = os.path.splitext(nombre)[1].lower()
    if nombre in RUIDO_NOMBRES or ext in RUIDO_EXT:
        return "ruido"
    for cat, exts in CATEGORIAS.items():
        if ext in exts:
            return cat
    return "otros"


def en_la_nube(st):
    """True si el archivo es un marcador sin contenido local (iCloud, OneDrive, Drive con archivos a pedido)."""
    if getattr(st, "st_flags", 0) & 0x40000000:           # macOS: SF_DATALESS
        return True
    return st.st_size > 4096 and getattr(st, "st_blocks", 1) == 0   # heurística para otros sistemas


def es_base_del_plugin(ruta):
    return os.path.basename(ruta) == "estudio" and any(
        os.path.exists(os.path.join(ruta, m)) for m in ("MATERIA.md", "fuentes.tsv", "perfil.md", "materias.md"))


def tam(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.0f} {u}" if u in ("B", "KB") else f"{n:.1f} {u}"
        n /= 1024


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("carpetas", nargs="+")
    ap.add_argument("--raiz", default=".")
    ap.add_argument("--prof", type=int, default=3)
    ap.add_argument("--tsv")
    ap.add_argument("--base")
    a = ap.parse_args()
    raiz = os.path.abspath(a.raiz)

    por_carpeta = defaultdict(Counter)      # carpeta resumida -> contadores
    ruido = Counter()
    filas = []                              # candidatos
    for carpeta in a.carpetas:
        inicio = os.path.abspath(carpeta)
        if not os.path.isdir(inicio):
            sys.exit(f"No es una carpeta: {carpeta}")
        for actual, dirs, archivos in os.walk(inicio):
            quedan = []
            for d in sorted(dirs):
                p = os.path.join(actual, d)
                if d in RUIDO_DIRS or es_base_del_plugin(p):
                    ruido[d + "/"] += 1
                else:
                    quedan.append(d)
            dirs[:] = quedan
            rel = os.path.relpath(actual, raiz)
            partes = [] if rel == "." else rel.split(os.sep)
            base_ini = os.path.relpath(inicio, raiz)
            n_ini = 0 if base_ini == "." else len(base_ini.split(os.sep))
            clave = os.sep.join(partes[: n_ini + a.prof]) or "."
            for nombre in archivos:
                ruta = os.path.join(actual, nombre)
                marcador_icloud = nombre.startswith(".") and nombre.endswith(".icloud")
                real = nombre[1:-7] if marcador_icloud else nombre
                cat = categoria(real)
                if cat == "ruido":
                    ruido[os.path.splitext(real)[1].lower() or real] += 1
                    continue
                try:
                    st = os.lstat(ruta)
                except OSError:
                    continue
                nube = marcador_icloud or en_la_nube(st)
                c = por_carpeta[clave]
                c[cat] += 1
                c["bytes"] += st.st_size
                if nube:
                    c["nube"] += 1
                    c["nube_bytes"] += st.st_size
                if cat in CANDIDATAS:
                    relf = os.path.join(rel, real) if rel != "." else real
                    texto = sin_acentos(relf)
                    pistas = "+".join(n for n, rx in PISTAS if rx.search(texto))
                    if cat == "grabacion":              # una grabación es una clase, se llame como se llame
                        pistas = "+".join(["clase"] + [n for n in pistas.split("+") if n and n != "teoria"])
                    anios = sorted(set(re.findall(r"(?<!\d)((?:19|20)\d{2})(?!\d)", relf)))
                    filas.append({"ruta": relf, "tam": st.st_size, "mtime": int(st.st_mtime),
                                  "nube": "si" if nube else "", "pista_tipo": pistas,
                                  "pista_anio": anios[-1] if anios else "", "cat": cat})

    # ---- resumen por carpeta ----
    cols = ["pdf", "office", "imagen", "texto", "grabacion", "codigo", "otros"]
    print(f"Raíz: {raiz}\n")
    print(f"{'carpeta':<58} " + " ".join(f"{c[:6]:>6}" for c in cols) + f" {'tamaño':>9} {'en nube':>8}")
    tot = Counter()
    for clave in sorted(por_carpeta):
        c = por_carpeta[clave]
        tot.update(c)
        nombre = clave if len(clave) <= 58 else "…" + clave[-57:]
        print(f"{nombre:<58} " + " ".join(f"{c[k] or '·':>6}" for k in cols)
              + f" {tam(c['bytes']):>9} {c['nube'] or '·':>8}")
    print(f"{'TOTAL':<58} " + " ".join(f"{tot[k] or '·':>6}" for k in cols)
          + f" {tam(tot['bytes']):>9} {tot['nube'] or '·':>8}")
    if ruido:
        print("\nRuido omitido (no es material de estudio): "
              + ", ".join(f"{k} ×{v}" for k, v in ruido.most_common(12)))
    if tot["nube"]:
        print(f"\nEn la nube, sin descargar: {tot['nube']} archivos, {tam(tot['nube_bytes'])}. Leerlos los descarga: "
              "avisale al usuario el tamaño antes de leer en cantidad.")
    if tot["grabacion"]:
        print(f"\nGrabaciones (video o audio): {tot['grabacion']}. Cuánto duran y si traen subtítulos lo dice "
              "`clases.py listar <carpeta>`, sin abrirlas.")
    cand = Counter(f["cat"] for f in filas)
    print(f"\nCandidatos a material de estudio: {len(filas)} "
          f"({', '.join(f'{v} {k}' for k, v in cand.most_common())})")
    p = Counter()
    for f in filas:
        for x in (f["pista_tipo"].split("+") if f["pista_tipo"] else ["sin pista"]):
            p[x] += 1
    print("Pistas por nombre: " + ", ".join(f"{k} {v}" for k, v in p.most_common()))
    anios = Counter(f["pista_anio"] for f in filas if f["pista_anio"])
    if anios:
        print("Años en los nombres: " + ", ".join(f"{k} ({v})" for k, v in sorted(anios.items())))

    if a.tsv:
        os.makedirs(os.path.dirname(os.path.abspath(a.tsv)), exist_ok=True)
        with open(a.tsv, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, ["ruta", "tam", "mtime", "nube", "pista_tipo", "pista_anio"], delimiter="\t",
                               extrasaction="ignore")
            w.writeheader()
            w.writerows(sorted(filas, key=lambda f: f["ruta"]))
        print(f"\nLista completa de candidatos: {a.tsv}")

    # ---- comparación con una base existente ----
    if a.base:
        ftsv = os.path.join(a.base, "fuentes.tsv")
        if not os.path.exists(ftsv):
            print(f"\nNo hay {ftsv}: todavía no existe la base, todo es nuevo.")
            return
        conocidas = {r["ruta"]: r for r in csv.DictReader(open(ftsv, encoding="utf-8"), delimiter="\t")
                     if not re.match(r"https?://", r["ruta"] or "", re.I)}       # los enlaces no están en la carpeta
        actuales = {f["ruta"]: f for f in filas}
        nuevos = sorted(set(actuales) - set(conocidas))
        faltan = sorted(set(conocidas) - set(actuales))
        cambiados = sorted(r for r in set(actuales) & set(conocidas)
                           if str(actuales[r]["tam"]) != str(conocidas[r].get("tam", "")).strip())
        print(f"\nContra {ftsv}: {len(nuevos)} nuevos, {len(cambiados)} cambiados, {len(faltan)} que ya no están.")
        for titulo, lista in (("Nuevos", nuevos), ("Cambiados", cambiados), ("Ya no están", faltan)):
            for r in lista[:40]:
                print(f"  {titulo}: {r}")
            if len(lista) > 40:
                print(f"  … y {len(lista) - 40} más")


if __name__ == "__main__":
    main()
