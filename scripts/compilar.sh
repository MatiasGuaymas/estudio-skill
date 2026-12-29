#!/usr/bin/env bash
# Compila un .tex con el motor que haya (xelatex, tectonic o lualatex) y resume lo que importa:
# errores, referencias sin resolver, caracteres que la tipografía no tiene, desbordes, piezas más altas que la
# página y cantidad de páginas.
# Uso: compilar.sh <archivo.tex>
# Variables opcionales:
#   ESTUDIO_TEX=xelatex|tectonic|lualatex   fuerza el motor
#   ESTUDIO_UNA_PASADA=1                    una sola pasada (para medir desbordes de un capítulo suelto)
# Sale con 0 si se generó el PDF sin errores de LaTeX, 1 si hubo errores, 127 si no hay motor.
set -uo pipefail
[ $# -ge 1 ] || { echo "Uso: compilar.sh <archivo.tex>"; exit 2; }
f="$1"; d="$(cd "$(dirname "$f")" && pwd)"; b="$(basename "${f%.tex}")"
motor="${ESTUDIO_TEX:-}"
if [ -z "$motor" ]; then
  for m in xelatex tectonic lualatex; do command -v "$m" >/dev/null 2>&1 && { motor="$m"; break; }; done
fi
[ -n "$motor" ] || { echo "No hay motor de LaTeX (xelatex, tectonic o lualatex). Corré chequeo.sh para ver cómo instalarlo."; exit 127; }
cd "$d" || exit 1

if [ "$motor" = tectonic ]; then
  # tectonic repite las pasadas solo; --keep-logs deja el .log para poder leer los desbordes
  tectonic --keep-logs --keep-intermediates "$b.tex" >"$b.salida" 2>&1
else
  pasadas=4; [ "${ESTUDIO_UNA_PASADA:-}" = 1 ] && pasadas=1
  for i in $(seq 1 "$pasadas"); do
    "$motor" -interaction=nonstopmode "$b.tex" >"$b.salida" 2>&1
    grep -qE 'Rerun to get|Label\(s\) may have changed|rerunfilecheck Warning' "$b.log" 2>/dev/null || break
  done
fi

log="$b.log"; [ -f "$log" ] || log="$b.salida"
errores=$(grep -c '^!' "$log" 2>/dev/null); errores=${errores:-0}
echo "== $b.tex con $motor =="
if [ "$errores" != 0 ]; then
  echo "ERRORES ($errores):"; grep -n -A3 '^!' "$log" | head -40
fi
if [ "$motor" = tectonic ] && [ ! -f "$b.pdf" ]; then echo "Salida de tectonic:"; grep -iE '^error|^caused by' "$b.salida" | head -10; fi
refs=$(grep -cE 'LaTeX Warning: (Reference|Citation) .* undefined' "$log" 2>/dev/null); refs=${refs:-0}
[ "$refs" != 0 ] && { echo "Referencias sin resolver ($refs):"; grep -E 'LaTeX Warning: (Reference|Citation) .* undefined' "$log" | sort -u | head -10; }
falt=$(grep -c 'Missing character' "$log" 2>/dev/null); falt=${falt:-0}
[ "$falt" != 0 ] && { echo "Caracteres que la tipografía no tiene ($falt): salen en blanco en el PDF"; grep 'Missing character' "$log" | sort | uniq -c | sort -rn | head -8; }
desb=$(grep 'Overfull \\hbox' "$log" 2>/dev/null | awk '{gsub(/[()pt]/,"",$3); if ($3+0 > 3) n++} END{print n+0}')
[ "$desb" != 0 ] && echo "Desbordes de más de 3 pt: $desb (ubicalos con desbordes.sh)"
altos=$(grep -c 'Overfull \\vbox' "$log" 2>/dev/null); altos=${altos:-0}
[ "$altos" != 0 ] && echo "Piezas más altas que la página: $altos (un recuadro, una tabla o una figura que no entra entera: achicala o dividila)"
if [ -f "$b.pdf" ]; then
  if command -v pdfinfo >/dev/null 2>&1; then echo "PDF: $d/$b.pdf, $(pdfinfo "$b.pdf" 2>/dev/null | awk '/^Pages/{print $2}') páginas"
  else echo "PDF: $d/$b.pdf"; fi
else
  echo "No se generó el PDF."; exit 1
fi
[ "$errores" = 0 ] || exit 1
