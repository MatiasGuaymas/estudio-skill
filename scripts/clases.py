#!/usr/bin/env python3
"""Clases grabadas (video o audio): las lista, las transcribe con el minuto de cada renglón y saca los cuadros donde
cambia lo que se ve (diapositivas, pizarrón, pantalla compartida). Sirve para archivos de la carpeta y para enlaces:
un video o una lista entera de YouTube, o de otro sitio que soporte yt-dlp. No usa modelo: deja todo listo para leer.

Uso:
  clases.py listar <enlace|carpeta|archivo> [...] [--tsv SALIDA.tsv] [--rapido]
  clases.py transcribir --lote <dir-estudio> [--raiz DIR] [--solo V01,V02] [--origen auto|subs|whisper] [--rehacer]
  clases.py transcribir <enlace|archivo> <salida.txt> [--origen ...]
  clases.py cuadros --lote <dir-estudio> [--raiz DIR] [--solo V01,V02] [--max 120] [--exacto] [--rehacer]
  clases.py cuadros <enlace|archivo> <dir-salida> [--max 120] [--exacto]
  clases.py pistas <dir-estudio> [--solo V01,V02] [--patron REGEX]
  clases.py cuadro <video|imagen|enlace> <salida.png> [--t 58:12] [--zona X0,Y0,X1,Y1] [--gris]

listar       No baja ni abre nada pesado. Por cada clase: duración, fecha (la de subida de un enlace; la del
             nombre de un archivo, si la trae) y si tiene subtítulos (hechos a mano, automáticos o ninguno). Al final dice con qué se transcribiría lo que no tiene subtítulos y si hay que
             bajar un modelo. Es lo que se le muestra al usuario antes de decidir. --rapido no consulta subtítulos.
transcribir  Deja <dir-estudio>/texto/<id>.txt: un encabezado (líneas con #) y un renglón cada 6 a 20 segundos,
             `[12:34] lo que se dijo`. Usa, en este orden: subtítulos hechos a mano, subtítulos automáticos, y si
             no hay, Whisper en esta máquina (--origen subs: solo subtítulos; --origen whisper: siempre Whisper, que
             puntúa y acierta más términos que los automáticos). De un archivo de la carpeta, los subtítulos son
             un .vtt o .srt con el mismo nombre al lado de la grabación. --lote toma las filas de fuentes.tsv de
             tipo `clase` que todavía no tienen texto. Opciones de Whisper: --modelo tiny|base|small|medium|turbo|large
             (por defecto turbo), --idioma es|en|...|auto, --vocabulario "términos de la materia, separados por
             comas" (ayuda a escribir bien los nombres propios), --motor auto|mlx|faster.
cuadros      Deja en <dir-estudio>/clases/<id>/ un .jpg por cada cambio grande de lo que se ve (cada uno con el
             estado más completo de su tramo: la diapositiva o el pizarrón justo antes del cambio), cuadros.tsv
             (desde y hasta qué minuto estuvo en pantalla) y mosaicos con el minuto sobre cada cuadro, para
             mirarlos de a doce. Es una aproximación: una diapositiva que se arma de a poco puede dejar dos
             cuadros, y varios renglones de pizarrón pueden quedar en uno solo (ver --sensibilidad y --exacto). De un enlace baja el video (sin
             audio, hasta --alto 720) a una carpeta temporal y lo borra al terminar.
pistas       Busca en las transcripciones los renglones donde se habla de la evaluación, de lo que se toma, de lo
             importante, de errores del material y de avisos. Son pistas para saber dónde mirar, no un resumen.
cuadro       Una imagen para poner en una guía: recorta un cuadro ya sacado, o saca el instante --t de un video
             (de un enlace baja solo esos segundos). --zona va en porcentajes desde arriba a la izquierda.

Para enlaces que piden iniciar sesión: --cookies ARCHIVO o --cookies-navegador NOMBRE (chrome, firefox, safari...).
Usan la sesión del navegador del usuario: solo si el usuario lo pide.

Requisitos: ffmpeg (cuadros, y audio para Whisper); para enlaces, yt-dlp (instalado, o al vuelo con uvx o pipx); para
transcribir sin subtítulos, mlx-whisper (Mac con Apple Silicon) o faster-whisper, instalados o al vuelo con uv.
"""
import argparse, csv, glob, html, importlib.util, json, os, platform, re, shutil, statistics, subprocess, sys
import tempfile, time, unicodedata

VIDEO = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".wmv", ".flv", ".mpg", ".mpeg", ".3gp", ".ogv"}
AUDIO = {".mp3", ".m4a", ".wav", ".ogg", ".opus", ".aac", ".flac", ".wma", ".aiff", ".amr"}
MODELOS = {     # nombre: (repositorio para mlx, repositorio para faster-whisper, nombre para faster-whisper, MB)
    "tiny": ("mlx-community/whisper-tiny", "Systran/faster-whisper-tiny", "tiny", 75),
    "base": ("mlx-community/whisper-base-mlx", "Systran/faster-whisper-base", "base", 145),
    "small": ("mlx-community/whisper-small-mlx", "Systran/faster-whisper-small", "small", 480),
    "medium": ("mlx-community/whisper-medium-mlx", "Systran/faster-whisper-medium", "medium", 1530),
    "turbo": ("mlx-community/whisper-large-v3-turbo", "mobiuslabsgmbh/faster-whisper-large-v3-turbo",
              "large-v3-turbo", 1610),
    "large": ("mlx-community/whisper-large-v3-mlx", "Systran/faster-whisper-large-v3", "large-v3", 3090),
}
ANCHO, ALTO = 96, 54            # tamaño al que se achica cada muestra para comparar
UMBRAL_PIXEL = 24               # diferencia de gris (0 a 255) para contar un píxel como cambiado
# Lo que Whisper suele inventar cuando hay silencio o música, y las marcas que no son habla.
INVENTOS = re.compile(r"amara\.org|subt[ií]tulos (realizados |creados |hechos )?por|suscr[ií]bete al canal", re.I)
RUIDO = re.compile(r"[\[(♪][^\])]*[\])♪]?|[♪\s]+")
PISTAS = [
    ("evaluación", r"parcial|examen|\bfinal(es)?\b|recuperatorio|coloquio|promocion|evaluacion|\brendir|\bnota\b|"
                   r"aprobar|desaprob"),
    ("se toma", r"\b(tomamos|tomo|toman|tomar|tomaron|tomaba)\b|\bentra\b|\bentran\b|va a entrar|pregunta (fija|tipica)|"
                r"pregunta de (parcial|final|examen)|lo preguntamos|suele(n)? (caer|aparecer|preguntarse)|"
                r"cae siempre|siempre cae"),
    ("énfasis", r"importante|importantisimo|fundamental|\bojo\b|cuidado|presten atencion|no se olviden|recuerden|"
                r"acuerdense|tengan en cuenta|error (comun|tipico|frecuente)|se confunde|no confund|sepan"),
    ("corrección del material", r"error en la|errata|esta mal en|hay un error|corrijan|corregir en"),
    ("avisos", r"\bentrega|se entrega|\bfecha|semana que viene|proxima clase|clase de consulta|inscripcion|"
               r"se posterga|se pasa (al|para)|feriado|no hay clase"),
]


def falla(msg):
    sys.exit("clases.py: " + msg)


def es_url(s):
    return bool(re.match(r"https?://", s.strip(), re.I))


def es_grabacion(ruta):
    return es_url(ruta) or os.path.splitext(ruta)[1].lower() in VIDEO | AUDIO


def hms(s):
    """Segundos -> 12:34 o 1:02:15, como lo muestra un reproductor."""
    s = int(s)
    h, r = divmod(s, 3600)
    return f"{h}:{r // 60:02d}:{r % 60:02d}" if h else f"{r // 60}:{r % 60:02d}"


def a_seg(t):
    """12:34, 1:02:15 o 754 -> segundos."""
    partes = [float(x) for x in t.strip().split(":")]
    if not 1 <= len(partes) <= 3:
        raise ValueError(t)
    s = 0.0
    for p in partes:
        s = s * 60 + p
    return s


def duracion_larga(s):
    h, m = int(s) // 3600, int(s) % 3600 // 60
    if not h and m < 10:
        return f"{m} min {int(s) % 60:02d} s"
    return f"{h} h {m:02d} min" if h else f"{m} min"


def fecha_del_nombre(nombre):
    """La fecha que trae el nombre de un archivo (2026-04-14, 14-04-2026, 20260414), como 2026-04-14, o ''."""
    for rx, orden in ((r"(?<!\d)(20\d\d)[-_.](\d{1,2})[-_.](\d{1,2})(?!\d)", (0, 1, 2)),
                      (r"(?<!\d)(\d{1,2})[-_.](\d{1,2})[-_.](20\d\d)(?!\d)", (2, 1, 0)),
                      (r"(?<!\d)(20\d\d)(\d\d)(\d\d)(?!\d)", (0, 1, 2))):
        for m in re.finditer(rx, nombre):
            anio, mes, dia = (int(m.group(i + 1)) for i in orden)
            if 1 <= mes <= 12 and 1 <= dia <= 31:
                return f"{anio}-{mes:02d}-{dia:02d}"
    return ""


def sin_acentos(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def ultimas(texto, n=4):
    lineas = [l for l in (texto or "").strip().splitlines() if l.strip()]
    return " | ".join(lineas[-n:]) or "sin mensaje"


def en_la_nube(st):
    """True si el archivo es un marcador sin contenido local (iCloud, OneDrive, Drive con archivos a pedido)."""
    if getattr(st, "st_flags", 0) & 0x40000000:
        return True
    return st.st_size > 4096 and getattr(st, "st_blocks", 1) == 0


# ---------- herramientas externas ----------

def ytdlp(a):
    """Comando base de yt-dlp: el instalado, o al vuelo con uvx o pipx (no instala nada permanente)."""
    if shutil.which("yt-dlp"):
        cmd = ["yt-dlp"]
    elif shutil.which("uvx"):
        cmd = ["uvx", "--quiet", "--from", "yt-dlp[default,curl-cffi]@latest", "yt-dlp"]
    elif shutil.which("pipx"):
        cmd = ["pipx", "run", "--spec", "yt-dlp[default]", "yt-dlp"]
    else:
        falla("para leer enlaces hace falta yt-dlp (o uv / pipx para ejecutarlo). Corré chequeo.sh.")
    if not shutil.which("deno"):                    # YouTube pide un motor de JavaScript; solo deno va por defecto
        for js in ("node", "bun"):
            if shutil.which(js):
                cmd += ["--js-runtimes", js]
                break
    cmd += ["--no-warnings", "--ignore-config", "--extractor-args", f"youtube:lang={idioma_base(a)}"]
    if getattr(a, "cookies", None):
        cmd += ["--cookies", a.cookies]
    if getattr(a, "cookies_navegador", None):
        cmd += ["--cookies-from-browser", a.cookies_navegador]
    return cmd


def idioma_base(a):
    i = getattr(a, "idioma", "es") or "es"
    return "es" if i == "auto" else i.split("-")[0]


def info_enlace(a, url, lista=False):
    """Metadatos de un enlace, sin bajar nada. lista=True: la lista entera, solo con título y duración."""
    cmd = ytdlp(a) + ["-J", "--skip-download"] + (["--flat-playlist"] if lista else ["--no-playlist"]) + [url]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(ultimas(r.stderr))
    return json.loads(r.stdout)


def necesita(*programas):
    for p in programas:
        if not shutil.which(p):
            falla(f"falta {p}. Corré chequeo.sh para ver cómo instalarlo.")


def sondear(archivo):
    """(duración en segundos, tiene video, tiene audio) de un archivo local."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,disposition",
                        "-of", "json", archivo], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        return 0.0, False, False
    tipos = [s.get("codec_type") for s in d.get("streams", [])
             if not (s.get("disposition") or {}).get("attached_pic")]         # la tapa de un mp3 no es video
    return float(d.get("format", {}).get("duration") or 0), "video" in tipos, "audio" in tipos


def cache_hf():
    return os.environ.get("HF_HUB_CACHE") or os.path.join(
        os.environ.get("HF_HOME") or os.path.join(os.path.expanduser("~"), ".cache", "huggingface"), "hub")


def motor_whisper(a):
    """(motor, paquete, módulo, cómo se ejecuta) o None si no hay con qué."""
    motor = getattr(a, "motor", "auto")
    if motor == "auto":
        apple = sys.platform == "darwin" and platform.machine() == "arm64"
        motor = "mlx" if apple and shutil.which("ffmpeg") else "faster"
    paquete, modulo = ("mlx-whisper", "mlx_whisper") if motor == "mlx" else ("faster-whisper", "faster_whisper")
    if importlib.util.find_spec(modulo):
        return motor, paquete, modulo, [sys.executable]
    if shutil.which("uv"):
        return motor, paquete, modulo, ["uv", "run", "--quiet", "--no-project", "--python", "3.12", "--with",
                                        paquete, "python"]
    return None


def modelo_en_cache(motor, modelo):
    repo = MODELOS[modelo][0 if motor == "mlx" else 1]
    carpeta = os.path.join(cache_hf(), "models--" + repo.replace("/", "--"), "snapshots", "*")
    return any(os.path.exists(f) for patron in ("weights.*", "model.bin") for f in glob.glob(os.path.join(carpeta, patron)))


# ---------- subtítulos ----------

def leer_subtitulos(archivo):
    """Lee un .vtt o .srt y devuelve [(inicio, fin, texto)]. Los automáticos de YouTube repiten cada línea en la
    entrada siguiente (el texto va subiendo): se queda con la primera aparición de cada una."""
    marca = re.compile(r"((?:\d+:)?\d\d:\d\d[.,]\d{1,3})\s+-->\s+((?:\d+:)?\d\d:\d\d[.,]\d{1,3})")
    bloques = re.split(r"\n\s*\n", open(archivo, encoding="utf-8", errors="replace").read().replace("\r", ""))
    segs, recientes = [], []
    for b in bloques:
        lineas = b.split("\n")
        k = next((i for i, l in enumerate(lineas) if marca.search(l)), None)
        if k is None:
            continue
        m = marca.search(lineas[k])
        ini, fin = (a_seg(x.replace(",", ".")) for x in (m[1], m[2]))
        nuevas = []
        for l in lineas[k + 1:]:
            l = " ".join(html.unescape(re.sub(r"<[^>]+>", "", l)).split())
            if l and l not in recientes and l not in nuevas:
                nuevas.append(l)
        if nuevas:
            segs.append((ini, fin, " ".join(nuevas)))
            recientes = (recientes + nuevas)[-4:]
    return segs


def elegir_subtitulos(info, idioma):
    """(clase, clave). clase: 'manual' (hechos a mano, en el idioma de la clase), 'auto' (reconocimiento automático
    sobre el idioma original, no los traducidos por máquina), 'otro' (automáticos, pero en un idioma que no es el
    de la clase: el sitio detectó mal el idioma y no sirven) o None."""
    lang = idioma if idioma != "auto" else (info.get("language") or "es")
    lang = lang.split("-")[0]
    manual = sorted((k for k in (info.get("subtitles") or {}) if k != "live_chat" and k.split("-")[0] == lang),
                    key=len)
    if manual:
        return "manual", manual[0]
    auto = info.get("automatic_captions") or {}
    original = [k for k in auto if k.endswith("-orig")]
    if original:
        coincide = idioma == "auto" or original[0].split("-")[0] == lang
        return ("auto" if coincide else "otro"), original[0]
    if lang in auto:
        return "auto", lang
    return None, None


def subtitulos_al_lado(archivo):
    """Un .vtt o .srt con el mismo nombre que la grabación (lo dejan Zoom, Teams y varios grabadores)."""
    base = os.path.splitext(archivo)[0]
    for cand in [base + e for e in (".vtt", ".srt")] + sorted(glob.glob(glob.escape(base) + ".*.vtt")) \
            + sorted(glob.glob(glob.escape(base) + ".*.srt")):
        if os.path.isfile(cand):
            return cand
    return None


# ---------- de segmentos a renglones ----------

def limpiar(segs):
    """Saca marcas que no son habla, frases que Whisper inventa en los silencios y repeticiones en bucle."""
    out, repetidas, descartes = [], 0, 0
    for ini, fin, txt in segs:
        t = " ".join(str(txt).split())
        if not t or RUIDO.fullmatch(t) or INVENTOS.search(t):
            descartes += bool(t)
            continue
        if out and sin_acentos(t) == sin_acentos(out[-1][2]):
            repetidas += 1
            if repetidas >= 2:
                descartes += 1
                continue
        else:
            repetidas = 0
        out.append((float(ini), float(fin), t))
    return out, descartes


def oraciones(palabras, tope=20.0):
    """De palabras con su tiempo a oraciones: se corta en cada punto, para que un renglón empiece con su oración."""
    segs, cur = [], None
    for ini, fin, w in palabras:
        if cur is None:
            cur = [ini, fin, w]
        else:
            cur[1], cur[2] = fin, cur[2] + w
        if w.rstrip()[-1:] in ".?!…" or cur[1] - cur[0] >= tope:
            segs.append(cur)
            cur = None
    return segs + ([cur] if cur else [])


def renglones(segs, largo=15.0, corte=6.0, silencio=2.5):
    """Junta los segmentos en renglones de 6 a 20 segundos: así una frase no queda partida y se la encuentra."""
    out, cur = [], None
    for ini, fin, t in segs:
        if cur and (ini - cur[1] > silencio or fin - cur[0] > largo + 5):
            out.append(cur)
            cur = None
        if cur is None:
            cur = [ini, fin, t]
        else:
            cur[1], cur[2] = fin, cur[2] + " " + t
        d = cur[1] - cur[0]
        if d >= largo or (d >= corte and cur[2][-1:] in ".?!…"):
            out.append(cur)
            cur = None
    if cur:
        out.append(cur)
    return out


def escribir_texto(salida, meta, lineas):
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    with open(salida, "w", encoding="utf-8") as f:
        for k in ("clase", "fuente", "duracion", "fecha", "transcripcion", "capitulos", "descripcion"):
            if meta.get(k):
                f.write(f"# {k}: {meta[k]}\n")
        for ini, _fin, t in lineas:
            f.write(f"[{hms(ini)}] {t}\n")


def leer_texto(archivo):
    """(encabezado como dict, [(segundos, texto)]) de un texto/<id>.txt de una clase."""
    meta, lineas = {}, []
    with open(archivo, encoding="utf-8", errors="replace") as f:
        for l in f:
            m = re.match(r"\[(\d+(?::\d\d){1,2})\]\s?(.*)", l)
            if m:
                lineas.append((a_seg(m[1]), m[2].rstrip()))
            elif l.startswith("# ") and ":" in l:
                k, v = l[2:].split(":", 1)
                meta[k.strip()] = v.strip()
    return meta, lineas


# ---------- listar ----------

def filas_de_carpeta(ruta, raiz):
    archivos = []
    if os.path.isfile(ruta):
        archivos = [ruta]
    else:
        for actual, dirs, nombres in os.walk(ruta):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "estudio")
            archivos += [os.path.join(actual, n) for n in sorted(nombres)
                         if os.path.splitext(n)[1].lower() in VIDEO | AUDIO]
    filas = []
    for f in archivos:
        st = os.stat(f)
        del_nombre = fecha_del_nombre(os.path.basename(f))
        fila = {"titulo": os.path.splitext(os.path.basename(f))[0], "ruta": os.path.relpath(f, raiz), "seg": 0,
                "fecha": del_nombre + " (nombre)" if del_nombre else
                time.strftime("%Y-%m-%d", time.localtime(st.st_mtime)) + " (modif.)", "capitulos": "",
                "tam": st.st_size}
        if en_la_nube(st):
            fila["subs"] = "en la nube, sin bajar"
        else:
            fila["seg"], video, audio = sondear(f)
            lado = subtitulos_al_lado(f)
            fila["subs"] = "archivo " + os.path.splitext(lado)[1] if lado else ("no" if audio else "sin audio")
            fila["tipo"] = "video" if video else "audio"
        filas.append(fila)
    return filas


def filas_de_enlace(a, url):
    d = info_enlace(a, url, lista=True)
    if d.get("_type") != "playlist":
        entradas, titulo = [d], None
    else:
        entradas = [e for e in d.get("entries") or [] if e]
        titulo = f"{d.get('title') or 'Lista'} · canal: {d.get('channel') or d.get('uploader') or '?'}"
    filas = []
    for n, e in enumerate(entradas, 1):
        enlace = e.get("webpage_url") or e.get("url") or url
        fila = {"titulo": e.get("title") or "?", "ruta": enlace, "seg": e.get("duration") or 0, "subs": "?",
                "fecha": "", "capitulos": ""}
        if not a.rapido:
            if sys.stderr.isatty():
                print(f"\r  consultando {n} de {len(entradas)}…", end="", file=sys.stderr, flush=True)
            try:
                i = e if "automatic_captions" in e or "subtitles" in e else info_enlace(a, enlace)
                clase, clave = elegir_subtitulos(i, a.idioma)
                fila["subs"] = {"manual": f"a mano ({clave})", "auto": f"automáticos ({clave})",
                                "otro": f"no (automáticos en otro idioma: {clave})"}.get(clase, "no")
                fila["seg"] = i.get("duration") or fila["seg"]
                f = i.get("upload_date") or ""
                fila["fecha"] = f"{f[:4]}-{f[4:6]}-{f[6:]}" if len(f) == 8 else ""
                fila["capitulos"] = str(len(i.get("chapters") or [])) if i.get("chapters") else ""
                fila["titulo"] = i.get("title") or fila["titulo"]
            except RuntimeError as err:
                fila["subs"] = "no se pudo consultar"
                fila["error"] = str(err)
        filas.append(fila)
    if not a.rapido and sys.stderr.isatty():
        print("\r" + " " * 40 + "\r", end="", file=sys.stderr)
    return titulo, filas


def cmd_listar(a):
    raiz = os.path.abspath(a.raiz)
    todas = []
    for origen in a.origenes:
        if es_url(origen):
            try:
                titulo, filas = filas_de_enlace(a, origen)
            except RuntimeError as err:
                falla(f"no se pudo leer {origen}: {err}\nSi pide iniciar sesión, mirá --cookies-navegador en la "
                      "ayuda, o pedile al usuario que baje los videos a la carpeta.")
        elif os.path.exists(origen):
            necesita("ffprobe")
            titulo, filas = f"Carpeta {os.path.relpath(origen, raiz)}", filas_de_carpeta(origen, raiz)
        else:
            falla(f"no existe ni es un enlace: {origen}")
        if titulo:
            print(titulo)
        print(f"{len(filas)} clase{'s' if len(filas) != 1 else ''} · "
              f"{duracion_larga(sum(f['seg'] for f in filas))} en total\n")
        print(f"{'n':>3}  {'duración':>8}  {'subtítulos':<22} {'fecha':<21} título")
        for n, f in enumerate(filas, len(todas) + 1):
            f["n"] = n
            print(f"{n:>3}  {hms(f['seg']) if f['seg'] else '?':>8}  {f['subs']:<22} {f['fecha']:<21} {f['titulo']}"
                  + (f"  [{f['capitulos']} capítulos]" if f["capitulos"] else ""))
            if f.get("error"):
                print(f"       no se pudo consultar: {f['error']}")
        print()
        todas += filas

    con = [f for f in todas if f["subs"].startswith("a mano")]
    lado = [f for f in todas if f["subs"].startswith("archivo")]
    auto = [f for f in todas if f["subs"].startswith("automáticos")]
    sin = [f for f in todas if f["subs"].startswith("no") or f["subs"] == "?"]
    nube = [f for f in todas if f["subs"].startswith("en la nube")]
    if any("(modif.)" in f["fecha"] for f in todas):
        print("Fecha «(modif.)»: es la última modificación del archivo, que puede no ser la de la clase. "
              "«(nombre)» sale del nombre del archivo.")
    if not a.rapido or not any(es_url(o) for o in a.origenes):
        partes = [f"{len(x)} {n}" for x, n in ((con, "hechos a mano"), (lado, "en un archivo al lado de la grabación"),
                                               (auto, "automáticos")) if x]
        partes.append(f"{len(sin)} sin subtítulos" + (f" ({duracion_larga(sum(f['seg'] for f in sin))})" if sin else ""))
        print("Subtítulos: " + ", ".join(partes) + ".")
    if nube:
        print(f"En la nube, sin bajar: {len(nube)} archivos, {sum(f['tam'] for f in nube) / 1e9:.1f} GB. "
              "Transcribirlos o sacarles cuadros los descarga.")
    if sin or a.rapido:
        m = motor_whisper(a)
        if m is None:
            print("Sin subtítulos no se puede transcribir todavía: falta uv, o instalar mlx-whisper / faster-whisper.")
        else:
            mb = MODELOS[a.modelo][3]
            bajar = "ya está descargado" if modelo_en_cache(m[0], a.modelo) else \
                f"hay que bajarlo la primera vez ({mb / 1000:.1f} GB, queda en {cache_hf()})"
            print(f"Lo que no tiene subtítulos se transcribe en esta máquina con Whisper ({m[1]}, modelo {a.modelo}: "
                  f"{bajar}). Cuánto tarda se sabe midiendo la primera clase.")
    if not shutil.which("ffmpeg"):
        print("Falta ffmpeg: no se pueden sacar cuadros ni transcribir con Whisper.")
    if a.tsv:
        os.makedirs(os.path.dirname(os.path.abspath(a.tsv)), exist_ok=True)
        with open(a.tsv, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, ["n", "titulo", "duracion", "seg", "subs", "fecha", "capitulos", "ruta"],
                               delimiter="\t", extrasaction="ignore")
            w.writeheader()
            for f in todas:
                w.writerow({**f, "duracion": hms(f["seg"]) if f["seg"] else "", "seg": int(f["seg"])})
        print(f"Lista completa: {a.tsv}")


# ---------- transcribir ----------

def con_whisper(a, audio):
    """Transcribe con Whisper en un proceso aparte (así el motor se puede ejecutar al vuelo con uv)."""
    m = motor_whisper(a)
    if m is None:
        raise RuntimeError("no hay con qué transcribir: instalá uv, o `python3 -m pip install mlx-whisper` "
                           "(Mac con Apple Silicon) o `faster-whisper`")
    motor, paquete, _modulo, lanzador = m
    if not modelo_en_cache(motor, a.modelo):
        print(f"  bajando el modelo {a.modelo} ({MODELOS[a.modelo][3] / 1000:.1f} GB, una sola vez) a {cache_hf()}…",
              flush=True)
    salida = tempfile.NamedTemporaryFile(suffix=".json", delete=False).name
    cmd = lanzador + [os.path.abspath(__file__), "_whisper", audio, salida, "--motor", motor, "--modelo", a.modelo,
                      "--idioma", a.idioma, "--vocabulario", a.vocabulario or ""]
    entorno = dict(os.environ, HF_HUB_DISABLE_PROGRESS_BARS="1", TQDM_DISABLE="1", PYTHONWARNINGS="ignore")
    r = subprocess.run(cmd, capture_output=True, text=True, env=entorno)
    try:
        if r.returncode != 0:
            raise RuntimeError(f"Whisper ({paquete}) falló: {ultimas(r.stderr)}")
        d = json.load(open(salida, encoding="utf-8"))
    finally:
        os.unlink(salida)
    return d["segmentos"], f"Whisper {a.modelo} ({paquete})", d["seg"]


def cmd__whisper(a):
    """Uso interno: corre dentro del entorno que tiene el motor."""
    t0 = time.time()
    idioma = None if a.idioma == "auto" else a.idioma.split("-")[0]
    if a.motor == "mlx":
        import mlx_whisper
        r = mlx_whisper.transcribe(a.audio, path_or_hf_repo=MODELOS[a.modelo][0], language=idioma, verbose=None,
                                   initial_prompt=a.vocabulario or None, condition_on_previous_text=False,
                                   word_timestamps=True, hallucination_silence_threshold=2.0)
        segs = [[s["start"], s["end"], s["text"]] for s in r["segments"]]
        palabras = [[w["start"], w["end"], w["word"]] for s in r["segments"] for w in s.get("words") or []]
    else:
        from faster_whisper import WhisperModel
        audio = a.audio
        if shutil.which("ffmpeg"):                     # se decodifica con ffmpeg: no depende de la versión de PyAV
            import numpy as np
            crudo = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", a.audio, "-f", "s16le", "-ac", "1",
                                    "-ar", "16000", "-"], capture_output=True, check=True).stdout
            audio = np.frombuffer(crudo, np.int16).astype(np.float32) / 32768.0
        modelo = WhisperModel(MODELOS[a.modelo][2], device="auto", compute_type="auto")
        it, _info = modelo.transcribe(audio, language=idioma, vad_filter=True, condition_on_previous_text=False,
                                      hotwords=a.vocabulario or None, word_timestamps=True)
        segs, palabras = [], []
        for s in it:
            segs.append([s.start, s.end, s.text])
            palabras += [[w.start, w.end, w.word] for w in s.words or []]
    if palabras:
        segs = oraciones(palabras)
    with open(a.salida, "w", encoding="utf-8") as f:
        json.dump({"segmentos": segs, "seg": time.time() - t0}, f, ensure_ascii=False)


def transcribir_una(a, ruta, salida, tmp, fuente=None):
    """Transcribe una clase. Devuelve (duración, lo que tardó Whisper, una línea de informe); lanza RuntimeError si
    no se pudo. `fuente` es lo que se anota en el encabezado (la ruta tal como figura en fuentes.tsv)."""
    meta, segs, etiqueta, tardo = {"fuente": fuente or ruta}, None, "", 0.0
    if es_url(ruta):
        i = info_enlace(a, ruta)
        if i.get("_type") == "playlist":
            raise RuntimeError("es una lista, no un video: poné una fila por video (clases.py listar --tsv)")
        dur = float(i.get("duration") or 0)
        f = i.get("upload_date") or ""
        meta.update(clase=i.get("title"), fecha=f"{f[:4]}-{f[4:6]}-{f[6:]} (subida)" if len(f) == 8 else "",
                    capitulos=" · ".join(f"{hms(c.get('start_time') or 0)} {c.get('title')}"
                                         for c in i.get("chapters") or []),
                    descripcion=" ".join((i.get("description") or "").split())[:600])
        clase, clave = (None, None) if a.origen == "whisper" else elegir_subtitulos(i, a.idioma)
        otro_idioma = clave if clase == "otro" else None
        if clase in ("manual", "auto"):
            for viejo in glob.glob(os.path.join(tmp, "s.*")):
                os.unlink(viejo)
            r = subprocess.run(ytdlp(a) + ["--no-playlist", "--skip-download",
                                           "--write-subs" if clase == "manual" else "--write-auto-subs",
                                           "--sub-langs", clave, "--sub-format", "vtt/srt/best",
                                           "-o", os.path.join(tmp, "s.%(ext)s"), ruta], capture_output=True, text=True)
            bajados = glob.glob(os.path.join(tmp, "s.*.vtt")) + glob.glob(os.path.join(tmp, "s.*.srt"))
            if bajados:
                segs = leer_subtitulos(bajados[0])
                etiqueta = ("subtítulos hechos a mano" if clase == "manual" else "subtítulos automáticos") + f" ({clave})"
            if not segs or (dur > 300 and len(segs) < 10):
                segs = None                               # subtítulos vacíos o de adorno: no sirven
        if segs is None:
            if a.origen == "subs":
                raise RuntimeError((f"los subtítulos automáticos están en otro idioma ({otro_idioma}): el sitio "
                                    "detectó mal el idioma, o la clase no es en el de --idioma" if otro_idioma
                                    else "no tiene subtítulos") + "; queda para Whisper (--origen auto)")
            necesita("ffmpeg")
            for viejo in glob.glob(os.path.join(tmp, "a.*")):
                os.unlink(viejo)
            r = subprocess.run(ytdlp(a) + ["--no-playlist", "-f", "ba[abr<=75]/ba/b", "-o",
                                           os.path.join(tmp, "a.%(ext)s"), ruta], capture_output=True, text=True)
            audios = glob.glob(os.path.join(tmp, "a.*"))
            if r.returncode != 0 or not audios:
                raise RuntimeError("no se pudo bajar el audio: " + ultimas(r.stderr))
            segs, etiqueta, tardo = con_whisper(a, audios[0])
    else:
        if not os.path.isfile(ruta):
            raise RuntimeError("no está el archivo")
        necesita("ffprobe")
        dur, _video, audio = sondear(ruta)
        meta["clase"] = os.path.splitext(os.path.basename(ruta))[0]
        del_nombre = fecha_del_nombre(os.path.basename(ruta))
        meta["fecha"] = del_nombre + " (del nombre del archivo)" if del_nombre else \
            time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(ruta))) + \
            " (última modificación del archivo; puede no ser la de la clase)"
        lado = None if a.origen == "whisper" else subtitulos_al_lado(ruta)
        if lado:
            segs, etiqueta = leer_subtitulos(lado), f"subtítulos del archivo {os.path.basename(lado)}"
        if not segs:
            if a.origen == "subs":
                raise RuntimeError("no tiene subtítulos al lado: queda para Whisper (--origen auto)")
            if not audio:
                raise RuntimeError("no tiene audio")
            necesita("ffmpeg")
            segs, etiqueta, tardo = con_whisper(a, os.path.abspath(ruta))
    segs, descartes = limpiar(segs)
    lineas = renglones(segs)
    if not dur and lineas:
        dur = lineas[-1][1]
    meta.update(duracion=hms(dur), transcripcion=etiqueta)
    escribir_texto(salida, meta, lineas)
    palabras = sum(len(l[2].split()) for l in lineas)
    extra = f"; tardó {duracion_larga(tardo) if tardo >= 60 else f'{tardo:.0f} s'}" \
            f" ({dur / tardo:.0f} veces más rápido que la clase)" if tardo else ""
    aviso = ""
    if dur > 300 and palabras < dur / 60 * 20:
        aviso = " · OJO: muy poco texto para su duración (¿sin voz, audio malo, otro idioma?)"
    if descartes:
        aviso += f" · {descartes} renglones descartados (música, repeticiones o frases inventadas en silencios)"
    return dur, tardo, f"{hms(dur)}, {etiqueta}, {len(lineas)} renglones{extra}{aviso}"


def filas_de_clases(base, solo):
    ftsv = os.path.join(base, "fuentes.tsv")
    if not os.path.exists(ftsv):
        falla(f"no existe {ftsv}")
    filas = []
    for r in csv.DictReader(open(ftsv, encoding="utf-8"), delimiter="\t"):
        fid, ruta = (r.get("id") or "").strip(), (r.get("ruta") or "").strip()
        if fid and ruta and ((r.get("tipo") or "").strip() == "clase" or es_grabacion(ruta)):
            if not solo or fid in solo:
                filas.append((fid, ruta))
    faltan = set(solo or []) - {f for f, _ in filas}
    if faltan:
        falla("no están en fuentes.tsv como clases: " + ", ".join(sorted(faltan)))
    return filas


def cmd_transcribir(a):
    tmp = tempfile.mkdtemp(prefix="estudio-clases-")
    try:
        if not a.lote:
            if len(a.args) != 2:
                falla("uso: clases.py transcribir <enlace|archivo> <salida.txt>   o   --lote <dir-estudio>")
            try:
                _d, _t, informe = transcribir_una(a, a.args[0], a.args[1], tmp)
            except RuntimeError as err:
                falla(f"{a.args[0]}: {err}")
            print(f"{a.args[1]}: {informe}")
            return
        base, raiz = a.lote, a.raiz
        filas = filas_de_clases(base, a.solo)
        hechas = salteadas = fallidas = 0
        dur_whisper = seg_whisper = 0.0
        for n, (fid, ruta) in enumerate(filas, 1):
            origen = ruta if es_url(ruta) else os.path.join(raiz, ruta)
            destino = os.path.join(base, "texto", fid + ".txt")
            al_dia = os.path.exists(destino) and (es_url(ruta) or not os.path.exists(origen)
                                                  or os.path.getmtime(destino) >= os.path.getmtime(origen))
            if al_dia and not a.rehacer:
                salteadas += 1
                continue
            try:
                dur, tardo, informe = transcribir_una(a, origen, destino, tmp, fuente=ruta)
                print(f"{fid}: {informe}", flush=True)
                hechas += 1
                if tardo:
                    dur_whisper, seg_whisper = dur_whisper + dur, seg_whisper + tardo
            except RuntimeError as err:
                print(f"{fid}: NO SE TRANSCRIBIÓ ({err})", flush=True)
                fallidas += 1
        print(f"== transcriptas: {hechas} · ya estaban: {salteadas} · sin transcribir: {fallidas}."
              + (" Anotá `si` en la columna `texto` de fuentes.tsv de las nuevas, y de dónde salió en `nota`."
                 if hechas else ""))
        if seg_whisper:
            print(f"== Whisper en esta máquina: {seg_whisper / (dur_whisper / 3600) / 60:.1f} minutos por hora de "
                  "clase. Usá esa cifra para decir cuánto falta.")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------- cuadros ----------

def muestras(video, paso, exacto):
    """Una muestra chica en gris cada `paso` segundos. Sin --exacto decodifica solo los cuadros clave (rápido)."""
    cmd = ["ffmpeg", "-v", "error", "-nostdin"] + ([] if exacto else ["-skip_frame", "nokey"]) + \
          ["-i", video, "-an", "-sn", "-vf", f"fps=1/{paso},scale={ANCHO}:{ALTO},format=gray", "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, capture_output=True)
    n = len(r.stdout) // (ANCHO * ALTO)
    if n == 0:
        raise RuntimeError("ffmpeg no pudo leer el video: " + ultimas(r.stderr.decode("utf-8", "replace")))
    return [r.stdout[i * ANCHO * ALTO:(i + 1) * ANCHO * ALTO] for i in range(n)]


def distancia_entre_claves(video):
    """Mediana de segundos entre cuadros clave (los únicos que se pueden leer sin decodificar todo)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "packet=pts_time,flags", "-of", "csv=p=0", video], capture_output=True, text=True)
    t = sorted(float(l.split(",")[0]) for l in r.stdout.splitlines()
               if "K" in l.split(",")[-1] and l.split(",")[0].replace(".", "").isdigit())
    return statistics.median(b - x for x, b in zip(t, t[1:])) if len(t) > 2 else 999.0


def segmentar(ms, paso, sens, min_seg, maximo, cada):
    """Parte la clase en tramos donde lo que se ve es lo mismo. Devuelve (modo, parte viva, [(ini, fin, cambio)]),
    con ini y fin como índices de muestra. De cada tramo interesa la última muestra: es el estado más completo
    (la diapositiva con todos sus puntos, el pizarrón con todo lo escrito)."""
    n, N = len(ms), ANCHO * ALTO
    # Píxeles vivos: cambian en más de uno de cada cuatro pares de muestras vecinas (la cámara del docente).
    pares = list(range(1, n, max(1, n // 600)))
    cuenta = [0] * N
    for i in pares:
        cuenta = [c + (abs(x - y) > UMBRAL_PIXEL) for c, x, y in zip(cuenta, ms[i - 1], ms[i])]
    quietos = [k for k in range(N) if cuenta[k] <= len(pares) / 4]
    viva = 1 - len(quietos) / N
    if viva > 0.5 or not pares:
        # Casi todo se mueve (alguien filmado frente a un pizarrón): no hay cambios netos, va un cuadro cada tanto.
        salto = max(1, round(max(cada, n * paso / maximo) / paso))
        return "cámara", viva, [(max(0, i - salto + 1), i, 0.0) for i in range(salto - 1, n, salto)] or [(0, n - 1, 0.0)]

    def dif(a, b):
        return sum(1 for k in quietos if abs(a[k] - b[k]) > UMBRAL_PIXEL) / len(quietos)

    while True:
        tramos, ini, ref, cambio = [], 0, ms[0], 1.0
        for i in range(1, n):
            d = dif(ref, ms[i])
            if d > sens:
                if (i - ini) * paso >= min_seg:
                    tramos.append((ini, i - 1, cambio))
                ini, ref, cambio = i, ms[i], d
        if (n - ini) * paso >= min_seg or not tramos:
            tramos.append((ini, n - 1, cambio))
        if len(tramos) <= maximo:
            return "pantalla", viva, tramos
        sens *= 1.5                                   # demasiados: solo los cambios más grandes


def sacar_cuadro(video, t, salida, exacto, ancho=1280, filtro=""):
    """Guarda el cuadro del instante t. Sin `exacto` toma el cuadro clave anterior (el mismo que se comparó)."""
    vf = f"scale='min({ancho},iw)':-2" + filtro
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y"] + ([] if exacto else ["-noaccurate_seek"]) + \
          ["-ss", f"{max(0, t):.2f}", "-i", video, "-frames:v", "1", "-vf", vf, "-q:v", "3", salida]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0 and os.path.isfile(salida)


def nombre_cuadro(t):
    t = int(t)
    return f"c-{t // 3600}h{t % 3600 // 60:02d}m{t % 60:02d}.jpg"


def con_pillow(args):
    """Ejecuta este mismo script con Pillow disponible: el Python actual, uv, o un entorno en la caché del usuario."""
    yo = [os.path.abspath(__file__)] + args
    if importlib.util.find_spec("PIL"):
        cmd = [sys.executable] + yo
    elif shutil.which("uv"):
        cmd = ["uv", "run", "--quiet", "--no-project", "--with", "pillow", "python"] + yo
    else:
        venv = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "estudio-plugin", "venv")
        py = os.path.join(venv, "bin", "python")
        if not os.path.exists(py):
            subprocess.run([sys.executable, "-m", "venv", venv], check=True)
            subprocess.run([py, "-m", "pip", "-q", "install", "pillow"], check=True)
        cmd = [py] + yo
    return subprocess.run(cmd, capture_output=True, text=True)


def cmd__mosaico(a):
    """Uso interno: mosaicos de 3 columnas con el minuto sobre cada cuadro."""
    from PIL import Image, ImageDraw, ImageFont
    filas = list(csv.DictReader(open(os.path.join(a.dir, "cuadros.tsv"), encoding="utf-8"), delimiter="\t"))
    try:
        letra = ImageFont.load_default(size=24)
    except TypeError:                                   # Pillow anterior a 10.1
        letra = ImageFont.load_default()
    w, h, cols = 640, 360, 3
    for n, ini in enumerate(range(0, len(filas), a.por_hoja), 1):
        grupo = filas[ini:ini + a.por_hoja]
        hoja = Image.new("RGB", (cols * w, -(-len(grupo) // cols) * h), "white")
        dib = ImageDraw.Draw(hoja)
        for j, f in enumerate(grupo):
            im = Image.open(os.path.join(a.dir, f["archivo"])).convert("RGB")
            im.thumbnail((w, h))
            x, y = (j % cols) * w, (j // cols) * h
            hoja.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))
            dib.rectangle([x, y, x + w - 1, y + h - 1], outline=(120, 120, 120))
            caja = dib.textbbox((x + 8, y + 5), f["minuto"], font=letra)
            dib.rectangle([caja[0] - 6, caja[1] - 4, caja[2] + 6, caja[3] + 4], fill=(0, 0, 0))
            dib.text((x + 8, y + 5), f["minuto"], fill=(255, 255, 255), font=letra)
        hoja.save(os.path.join(a.dir, f"mosaico-{n}.jpg"), quality=85)


def cuadros_de(a, ruta, destino, tmp):
    """Saca los cuadros de una clase a `destino`. Devuelve una línea de informe; lanza RuntimeError si no se pudo."""
    necesita("ffmpeg", "ffprobe")
    if es_url(ruta):
        for viejo in glob.glob(os.path.join(tmp, "v.*")):
            os.unlink(viejo)
        f = (f"bv*[height<={a.alto}][vcodec^=vp09]/bv*[height<={a.alto}][vcodec^=vp9]/"
             f"bv*[height<={a.alto}][vcodec^=avc1]/bv*[height<={a.alto}]/b[height<={a.alto}]/bv*/b")
        r = subprocess.run(ytdlp(a) + ["--no-playlist", "-f", f, "-o", os.path.join(tmp, "v.%(ext)s"), ruta],
                           capture_output=True, text=True)
        bajados = [x for x in glob.glob(os.path.join(tmp, "v.*")) if not x.endswith(".part")]
        if r.returncode != 0 or not bajados:
            raise RuntimeError("no se pudo bajar el video: " + ultimas(r.stderr))
        video = bajados[0]
    else:
        if not os.path.isfile(ruta):
            raise RuntimeError("no está el archivo")
        video = ruta
    dur, hay_video, _audio = sondear(video)
    if not hay_video:
        raise RuntimeError("no tiene video (es solo audio): no hay cuadros que sacar")
    exacto = a.exacto or distancia_entre_claves(video) > 4
    ms = muestras(video, a.paso, exacto)
    modo, viva, tramos = segmentar(ms, a.paso, a.sensibilidad, a.min_seg, a.max, a.cada)
    os.makedirs(destino, exist_ok=True)
    for viejo in glob.glob(os.path.join(destino, "c-*.jpg")) + glob.glob(os.path.join(destino, "mosaico-*.jpg")):
        os.unlink(viejo)
    filas = []
    for ini, fin, cambio in tramos:
        t = fin * a.paso
        archivo = nombre_cuadro(t)
        # La muestra `fin` refleja lo que había hasta medio paso después: se busca ahí el cuadro clave anterior.
        if sacar_cuadro(video, t if exacto else t + a.paso / 2 - 0.05, os.path.join(destino, archivo), exacto):
            filas.append({"archivo": archivo, "minuto": hms(t), "desde": hms(ini * a.paso),
                          "hasta": hms(min(dur or 1e9, (fin + 1) * a.paso)), "cambio": f"{cambio:.2f}"})
    with open(os.path.join(destino, "cuadros.tsv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, ["archivo", "minuto", "desde", "hasta", "cambio"], delimiter="\t")
        w.writeheader()
        w.writerows(filas)
    r = con_pillow(["_mosaico", destino, "--por-hoja", str(a.por_hoja)])
    mosaicos = len(glob.glob(os.path.join(destino, "mosaico-*.jpg")))
    detalle = "sigue los cambios de pantalla" if modo == "pantalla" else \
        "casi todo se mueve (filmación), va un cuadro cada tanto"
    if modo == "pantalla" and viva > 0.01:
        detalle += f"; ignora el {viva:.0%} de la imagen que se mueve siempre (cámara)"
    return (f"{len(filas)} cuadros en {hms(dur)} ({detalle}), {mosaicos} mosaicos -> {destino}"
            + ("" if r.returncode == 0 else f" · sin mosaicos: {ultimas(r.stderr, 2)}"))


def cmd_cuadros(a):
    tmp = tempfile.mkdtemp(prefix="estudio-clases-")
    try:
        if not a.lote:
            if len(a.args) != 2:
                falla("uso: clases.py cuadros <enlace|archivo> <dir-salida>   o   --lote <dir-estudio>")
            try:
                print(cuadros_de(a, a.args[0], a.args[1], tmp))
            except RuntimeError as err:
                falla(f"{a.args[0]}: {err}")
            return
        hechas = salteadas = fallidas = 0
        for fid, ruta in filas_de_clases(a.lote, a.solo):
            destino = os.path.join(a.lote, "clases", fid)
            if os.path.exists(os.path.join(destino, "cuadros.tsv")) and not a.rehacer:
                salteadas += 1
                continue
            try:
                print(f"{fid}: " + cuadros_de(a, ruta if es_url(ruta) else os.path.join(a.raiz, ruta), destino, tmp),
                      flush=True)
                hechas += 1
            except RuntimeError as err:
                print(f"{fid}: SIN CUADROS ({err})", flush=True)
                fallidas += 1
        print(f"== con cuadros nuevos: {hechas} · ya los tenían: {salteadas} · sin cuadros: {fallidas}.")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------- pistas ----------

def cmd_pistas(a):
    patrones = [("pedido", re.compile(sin_acentos(a.patron)))] if a.patron else \
        [(n, re.compile(rx)) for n, rx in PISTAS]
    total = 0
    for archivo in sorted(glob.glob(os.path.join(a.base, "texto", "*.txt"))):
        fid = os.path.splitext(os.path.basename(archivo))[0]
        if a.solo and fid not in a.solo:
            continue
        meta, lineas = leer_texto(archivo)
        if not lineas:
            continue                                   # no es una clase: no tiene renglones con minuto
        hallazgos = []
        for seg, texto in lineas:
            plano = sin_acentos(texto)
            marcas = [n for n, rx in patrones if rx.search(plano)]
            if marcas:
                hallazgos.append((seg, marcas, texto))
        print(f"\n## {fid} · {meta.get('clase', '')} · {meta.get('duracion', '')} · {len(hallazgos)} renglones")
        for seg, marcas, texto in hallazgos[:a.max]:
            print(f"[{fid} · {hms(seg)}] ({', '.join(marcas)}) {texto}")
        if len(hallazgos) > a.max:
            print(f"… y {len(hallazgos) - a.max} más (--max para verlos, o --patron para afinar)")
        total += len(hallazgos)
    print(f"\n== {total} renglones con pistas. Son para saber dónde mirar: leé el tramo de la transcripción antes de "
          "afirmar algo, y tené en cuenta que lo importante puede estar dicho sin ninguna de estas palabras.")


# ---------- cuadro ----------

def cmd_cuadro(a):
    necesita("ffmpeg")
    if not a.salida.lower().endswith(".png"):
        falla("la salida tiene que terminar en .png")
    filtro = ""
    if a.zona:
        try:
            x0, y0, x1, y1 = (float(v) for v in a.zona.split(","))
            assert 0 <= x0 < x1 <= 100 and 0 <= y0 < y1 <= 100
        except (ValueError, AssertionError):
            falla("--zona lleva cuatro porcentajes separados por comas: X0,Y0,X1,Y1 (de 0 a 100, X0 < X1, Y0 < Y1)")
        filtro += f",crop=iw*{(x1 - x0) / 100}:ih*{(y1 - y0) / 100}:iw*{x0 / 100}:ih*{y0 / 100}"
    if a.gris:
        filtro += ",format=gray"
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="estudio-clases-")
    try:
        entrada, t = a.entrada, None
        if a.t:
            try:
                t = a_seg(a.t)
            except ValueError:
                falla("--t es un minuto: 58:12 o 1:02:15")
        if es_url(entrada):
            if t is None:
                falla("de un enlace hay que indicar el instante: --t 58:12")
            f = "bv*[height<=1080][vcodec^=avc1]/bv*[height<=1080]/b[height<=1080]/bv*/b"
            ini = max(0, t - 3)
            r = subprocess.run(ytdlp(a) + ["--no-playlist", "-f", f, "--download-sections", f"*{ini}-{t + 2}",
                                           "-o", os.path.join(tmp, "t.%(ext)s"), entrada],
                               capture_output=True, text=True)
            bajados = [x for x in glob.glob(os.path.join(tmp, "t.*")) if not x.endswith(".part")]
            if r.returncode != 0 or not bajados:
                falla("no se pudo bajar ese tramo: " + ultimas(r.stderr))
            entrada, t = bajados[0], t - ini
        elif not os.path.isfile(entrada):
            falla(f"no existe {entrada}")
        es_imagen = os.path.splitext(entrada)[1].lower() in {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
        if not es_imagen and t is None:
            falla("de un video hay que indicar el instante: --t 58:12")
        cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y"] + ([] if es_imagen else ["-ss", f"{t:.2f}"]) + \
              ["-i", entrada, "-frames:v", "1", "-vf", f"scale='min({a.ancho},iw)':-2" + filtro, a.salida]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not os.path.isfile(a.salida):
            falla("ffmpeg no pudo sacar la imagen: " + ultimas(r.stderr))
        print(f"{a.salida}  ({os.path.getsize(a.salida) // 1024} KB"
              + (f", minuto {a.t}" if a.t else "") + (f", zona {a.zona}" if a.zona else "") + ")")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------- argumentos ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def comunes(p, whisper=False):
        p.add_argument("--idioma", default="es")
        p.add_argument("--cookies")
        p.add_argument("--cookies-navegador")
        if whisper:
            p.add_argument("--modelo", default="turbo", choices=sorted(MODELOS))
            p.add_argument("--motor", default="auto", choices=["auto", "mlx", "faster"])
            p.add_argument("--vocabulario", default="")

    def lista(v):
        return [x.strip() for x in v.split(",") if x.strip()]

    p = sub.add_parser("listar")
    p.add_argument("origenes", nargs="+")
    p.add_argument("--raiz", default=".")
    p.add_argument("--tsv")
    p.add_argument("--rapido", action="store_true")
    comunes(p, whisper=True)
    p.set_defaults(f=cmd_listar)

    p = sub.add_parser("transcribir")
    p.add_argument("args", nargs="*")
    p.add_argument("--lote")
    p.add_argument("--raiz", default=".")
    p.add_argument("--solo", type=lista)
    p.add_argument("--origen", default="auto", choices=["auto", "subs", "whisper"])
    p.add_argument("--rehacer", action="store_true")
    comunes(p, whisper=True)
    p.set_defaults(f=cmd_transcribir)

    p = sub.add_parser("cuadros")
    p.add_argument("args", nargs="*")
    p.add_argument("--lote")
    p.add_argument("--raiz", default=".")
    p.add_argument("--solo", type=lista)
    p.add_argument("--rehacer", action="store_true")
    p.add_argument("--exacto", action="store_true")
    p.add_argument("--max", type=int, default=120)
    p.add_argument("--alto", type=int, default=720)
    p.add_argument("--paso", type=float, default=2.0)
    p.add_argument("--sensibilidad", type=float, default=0.05)
    p.add_argument("--min-seg", type=float, default=6.0)
    p.add_argument("--cada", type=float, default=60.0)
    p.add_argument("--por-hoja", type=int, default=12)
    comunes(p)
    p.set_defaults(f=cmd_cuadros)

    p = sub.add_parser("pistas")
    p.add_argument("base")
    p.add_argument("--solo", type=lista)
    p.add_argument("--patron")
    p.add_argument("--max", type=int, default=60)
    p.set_defaults(f=cmd_pistas)

    p = sub.add_parser("cuadro")
    p.add_argument("entrada")
    p.add_argument("salida")
    p.add_argument("--t")
    p.add_argument("--zona")
    p.add_argument("--gris", action="store_true")
    p.add_argument("--ancho", type=int, default=1600)
    comunes(p)
    p.set_defaults(f=cmd_cuadro)

    p = sub.add_parser("_whisper")
    p.add_argument("audio")
    p.add_argument("salida")
    p.add_argument("--motor")
    p.add_argument("--modelo")
    p.add_argument("--idioma")
    p.add_argument("--vocabulario")
    p.set_defaults(f=cmd__whisper)

    p = sub.add_parser("_mosaico")
    p.add_argument("dir")
    p.add_argument("--por-hoja", type=int, default=12)
    p.set_defaults(f=cmd__mosaico)

    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
