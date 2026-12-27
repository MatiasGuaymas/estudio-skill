#!/usr/bin/env bash
# Descarga un archivo o una carpeta compartida de Google Drive con gdown.
# Uso: descargar_drive.sh <url> <dir-destino>
# Usa el gdown que haya: instalado, o ejecutado al vuelo con `uvx` o con `pipx run` (no instala nada permanente).
# gdown falla a veces con archivos grandes o por cuota: se reintenta una vez continuando lo que quedó a medias.
# Si la carpeta es privada y sigue fallando, pedile al usuario que la descargue a mano o usá un conector de Drive.
set -euo pipefail
[ $# -eq 2 ] || { echo "Uso: descargar_drive.sh <url> <dir-destino>"; exit 2; }
URL="$1"; D="$2"
if command -v gdown >/dev/null 2>&1; then GDOWN=(gdown)
elif command -v uvx >/dev/null 2>&1; then GDOWN=(uvx gdown)
elif command -v pipx >/dev/null 2>&1; then GDOWN=(pipx run gdown)
else echo "Falta gdown (o uv / pipx para ejecutarlo). Corré chequeo.sh para ver cómo instalarlo."; exit 127; fi
mkdir -p "$D"; cd "$D"
case "$URL" in */folders/*) MODO=(--folder) ;; *) MODO=(--fuzzy) ;; esac
"${GDOWN[@]}" "${MODO[@]}" "$URL" -O . 2>&1 | grep -v '%|' | tail -5 || true
"${GDOWN[@]}" "${MODO[@]}" -c "$URL" -O . 2>&1 | grep -v '%|' | tail -5 || true
echo "== Descargado en $D =="
find . -type f | head -100
