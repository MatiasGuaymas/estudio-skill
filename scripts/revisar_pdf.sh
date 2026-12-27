#!/usr/bin/env bash
# Renderiza un PDF y arma mosaicos de páginas (con el número de página en cada una) para revisarlas como imagen.
# Uso: revisar_pdf.sh <pdf> <dir-salida> [paginas-por-mosaico=9] [dpi=50] [primera] [ultima]
# Deja <dir-salida>/mosaico-1.png, mosaico-2.png, ... (3 columnas) y, antes, lista las páginas casi vacías
# (menos de 600 caracteres de texto): esas se detectan sin mirar imágenes.
# Requisitos: poppler y Pillow. Si Python no tiene Pillow, usa `uv` si está; si no, crea un entorno en la caché
# del usuario (una sola vez, no uno por carpeta de salida).
set -euo pipefail
[ $# -ge 2 ] || { echo "Uso: revisar_pdf.sh <pdf> <dir-salida> [por-mosaico] [dpi] [primera] [ultima]"; exit 2; }
PDF="$1"; D="$2"; K="${3:-9}"; DPI="${4:-50}"; A="${5:-1}"
Z="${6:-$(pdfinfo "$PDF" | awk '/^Pages/{print $2}')}"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$D"
for viejo in "$D"/pag-*.png "$D"/mosaico-*.png; do [ -f "$viejo" ] && rm -f "$viejo"; done
for p in $(seq "$A" "$Z"); do
  c=$(pdftotext -f "$p" -l "$p" "$PDF" - 2>/dev/null | tr -d "[:space:]" | wc -c | tr -d " ")
  if [ "$c" -lt 600 ]; then echo "casi vacía: pág. $p ($c caracteres)"; fi
done
pdftoppm -r "$DPI" -png -f "$A" -l "$Z" "$PDF" "$D/pag"
if python3 -c "import PIL" 2>/dev/null; then
  python3 "$HERE/mosaico.py" "$D" "$K"
elif command -v uv >/dev/null 2>&1; then
  uv run --quiet --no-project --with pillow python "$HERE/mosaico.py" "$D" "$K"
else
  V="${XDG_CACHE_HOME:-$HOME/.cache}/estudio-plugin/venv"
  [ -x "$V/bin/python" ] || { python3 -m venv "$V" && "$V/bin/pip" -q install pillow; }
  "$V/bin/python" "$HERE/mosaico.py" "$D" "$K"
fi
ls "$D"/mosaico-*.png
