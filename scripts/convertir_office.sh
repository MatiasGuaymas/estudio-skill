#!/usr/bin/env bash
# Convierte presentaciones y documentos (pptx, ppt, docx, doc, odp, odt) a PDF con LibreOffice, sin tocar los originales.
# Uso: convertir_office.sh <archivo-o-carpeta> <dir-salida>
#   <dir-salida>/pdf       -> PDF convertidos (misma estructura de carpetas que el origen)
#   <dir-salida>/sinmedia  -> copias de trabajo sin audio ni video embebido
# Antes de convertir quita el audio y el video embebidos de una COPIA de cada pptx/docx: si no, cada PDF puede
# pesar cientos de MB. LibreOffice se usa en modo headless porque PowerPoint y Keynote se traban con diálogos.
set -euo pipefail
[ $# -eq 2 ] || { echo "Uso: convertir_office.sh <archivo-o-carpeta> <dir-salida>"; exit 2; }
ORIGEN="$1"; W="$2"
SOFFICE=""
if command -v soffice >/dev/null 2>&1; then SOFFICE="soffice"
elif [ -x "/Applications/LibreOffice.app/Contents/MacOS/soffice" ]; then SOFFICE="/Applications/LibreOffice.app/Contents/MacOS/soffice"
elif command -v libreoffice >/dev/null 2>&1; then SOFFICE="libreoffice"; fi
[ -n "$SOFFICE" ] || { echo "Falta LibreOffice. Corré chequeo.sh para ver cómo instalarlo."; exit 127; }
mkdir -p "$W/sinmedia" "$W/pdf"
if [ -d "$ORIGEN" ]; then base="$(cd "$ORIGEN" && pwd)"; else base="$(cd "$(dirname "$ORIGEN")" && pwd)"; ORIGEN="$base/$(basename "$ORIGEN")"; fi

find "$ORIGEN" -type f \( -iname '*.pptx' -o -iname '*.ppt' -o -iname '*.docx' -o -iname '*.doc' -o -iname '*.odp' -o -iname '*.odt' \) -print0 |
while IFS= read -r -d '' f; do
  rel="${f#"$base"/}"; dst="$W/sinmedia/$rel"; mkdir -p "$(dirname "$dst")"; cp "$f" "$dst"
  case "$dst" in
    *.pptx|*.PPTX|*.docx|*.DOCX)
      if command -v zip >/dev/null 2>&1; then
        zip -q -d "$dst" 'ppt/media/*.m4a' 'ppt/media/*.mp4' 'ppt/media/*.wav' 'ppt/media/*.mp3' \
            'ppt/media/*.mov' 'ppt/media/*.wmv' 'word/media/*.mp4' 'word/media/*.mov' >/dev/null 2>&1 || true
      fi ;;
  esac
  out="$W/pdf/$(dirname "$rel")"; mkdir -p "$out"
  "$SOFFICE" --headless --convert-to pdf --outdir "$out" "$dst" >/dev/null 2>&1 || echo "FALLÓ: $rel"
done
echo "== PDF convertidos =="
find "$W/pdf" -name '*.pdf' -exec ls -lh {} \; | awk '{print $5, $9}'
