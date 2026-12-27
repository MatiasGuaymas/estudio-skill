#!/usr/bin/env bash
# Dice qué herramientas hay en esta máquina y qué se puede hacer con ellas. No instala nada.
# Uso: chequeo.sh
# Corré esto antes de prometer un PDF: sin motor de LaTeX se puede leer y armar la base, pero no compilar.
tiene() { command -v "$1" >/dev/null 2>&1; }
so="$(uname -s 2>/dev/null || echo desconocido)"
case "$so" in
  Darwin) inst_poppler="brew install poppler"; inst_tex="brew install tectonic   (liviano)  o  brew install --cask mactex-no-gui   (completo, varios GB)"
          inst_office="brew install --cask libreoffice"; inst_uv="brew install uv"; inst_ffmpeg="brew install ffmpeg" ;;
  Linux)  inst_poppler="sudo apt install poppler-utils   (o el gestor de tu distribución)"; inst_tex="sudo apt install texlive-xetex texlive-latex-extra texlive-fonts-recommended   o instalar tectonic"
          inst_office="sudo apt install libreoffice"; inst_uv="curl -LsSf https://astral.sh/uv/install.sh | sh"; inst_ffmpeg="sudo apt install ffmpeg" ;;
  *)      inst_poppler="instalar poppler"; inst_tex="instalar TeX Live (xelatex) o tectonic"; inst_office="instalar LibreOffice"; inst_uv="instalar uv o pipx"; inst_ffmpeg="instalar ffmpeg" ;;
esac
ok=0; falta=0
linea() { # estado, nombre, para qué, cómo instalar
  if [ "$1" = si ]; then printf '  [ok]    %-22s %s\n' "$2" "$3"; ok=$((ok+1))
  else printf '  [falta] %-22s %s\n          instalar: %s\n' "$2" "$3" "$4"; falta=$((falta+1)); fi
}
echo "Sistema: $so"
tiene python3 && py=si || py=no
linea $py "python3" "scripts de exploración, extracción y verificación" "https://www.python.org/downloads/"

if tiene pdftotext && tiene pdftoppm && tiene pdfinfo; then pop=si; else pop=no; fi
linea $pop "poppler" "leer PDF, extraer texto, revisar páginas, unir PDF" "$inst_poppler"

motor=""
for m in xelatex tectonic lualatex; do tiene "$m" && { motor="$m"; break; }; done
[ -n "$motor" ] && tex=si || tex=no
linea $tex "LaTeX (${motor:-ninguno})" "compilar las guías a PDF" "$inst_tex"

# Tipografía y fórmulas: Tectonic las baja solo; con TeX Live hay que tenerlas instaladas.
if [ $tex = si ] && [ "$motor" != tectonic ] && tiene kpsewhich; then
  if [ -n "$(kpsewhich IBMPlexSans-Regular.otf 2>/dev/null)" ] && [ -n "$(kpsewhich mathastext.sty 2>/dev/null)" ]; then tip=si; else tip=no; fi
  linea $tip "IBM Plex + mathastext" "tipografía de las guías (sin esto compila igual, con otra letra)" "tlmgr install plex mathastext"
fi

soffice=""
if tiene soffice; then soffice=soffice
elif [ -x "/Applications/LibreOffice.app/Contents/MacOS/soffice" ]; then soffice="/Applications/LibreOffice.app/Contents/MacOS/soffice"; fi
[ -n "$soffice" ] && lo=si || lo=no
linea $lo "LibreOffice" "convertir pptx/docx a PDF (solo si hay material en esos formatos)" "$inst_office"

if tiene uvx || tiene pipx || tiene gdown; then gd=si; else gd=no; fi
linea $gd "uv / pipx / gdown" "bajar carpetas de Google Drive (solo si el material está en Drive)" "$inst_uv"

if [ $py = si ] && python3 -c "import PIL" 2>/dev/null; then pil=si
elif tiene uv; then pil=si
else pil=no; fi
linea $pil "Pillow (o uv)" "mosaicos de páginas para revisar la maqueta" "$inst_uv   (o: python3 -m pip install pillow)"

# Clases grabadas (solo hacen falta si hay videos o audios de clases).
if tiene ffmpeg && tiene ffprobe; then ff=si; else ff=no; fi
linea $ff "ffmpeg" "clases grabadas: sacar los cuadros y el audio (solo si hay videos de clases)" "$inst_ffmpeg"

if tiene yt-dlp || tiene uvx || tiene pipx; then yt=si; else yt=no; fi
linea $yt "yt-dlp (o uv / pipx)" "clases en YouTube u otro sitio: listas, subtítulos y descarga" "$inst_uv"
if [ $yt = si ] && ! tiene deno && ! tiene node && ! tiene bun; then
  printf '          aviso: YouTube pide además un motor de JavaScript (deno o node); sin eso pueden faltar formatos\n'
fi

if [ $py = si ] && python3 -c "import mlx_whisper" 2>/dev/null; then wh=si
elif [ $py = si ] && python3 -c "import faster_whisper" 2>/dev/null; then wh=si
elif tiene uv; then wh=si
else wh=no; fi
linea $wh "Whisper (o uv)" "transcribir en esta máquina las clases que no tienen subtítulos" "$inst_uv   (o: python3 -m pip install faster-whisper)"

echo
[ $py = si ] && [ $pop = si ] && echo "Se puede: explorar, armar la base, practicar y responder dudas." \
  || echo "NO se puede armar la base todavía: faltan python3 o poppler."
[ $tex = si ] && echo "Se puede: compilar guías a PDF con $motor." \
  || echo "NO se puede compilar PDF todavía: falta un motor de LaTeX. Decíselo al usuario antes de empezar una guía."
if [ $py = si ] && [ $ff = si ] && [ $yt = si ] && [ $wh = si ]; then echo "Se puede: procesar clases grabadas, de la carpeta o de un enlace."
else echo "Clases grabadas: falta algo de lo de arriba. Solo importa si hay videos o audios de clases; decíselo al usuario antes de prometerlo."; fi
exit 0
