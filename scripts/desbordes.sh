#!/usr/bin/env bash
# Compila cada capítulo por separado y lista errores y desbordes (Overfull) con su archivo y sus líneas.
# El log de la compilación completa no dice de qué archivo viene cada desborde; esto sí.
# Uso (desde cualquier lado): desbordes.sh <principal.tex> cap01-*.tex cap02-*.tex ...
# Toma del archivo principal todo lo que está antes de \begin{document} (definiciones, preámbulo, registro de
# exámenes), así cada capítulo se compila con las mismas macros que la guía entera.
set -uo pipefail
[ $# -ge 2 ] || { echo "Uso: desbordes.sh <principal.tex> <capitulo.tex>..."; exit 2; }
aqui="$(cd "$(dirname "$0")" && pwd)"
principal="$1"; shift
dir="$(cd "$(dirname "$principal")" && pwd)"
cabecera="$(sed '/\\begin{document}/,$d' "$principal")"
for f in "$@"; do
  b="$(basename "${f%.tex}")"; t="zz-prueba-$b"
  { printf '%s\n' "$cabecera"; printf '\\begin{document}\n\\input{%s}\n\\end{document}\n' "$b"; } > "$dir/$t.tex"
  ESTUDIO_UNA_PASADA=1 bash "$aqui/compilar.sh" "$dir/$t.tex" >/dev/null 2>&1
  log="$dir/$t.log"
  if [ -f "$log" ]; then
    e=$(grep -c '^!' "$log"); e=${e:-0}
    o=$(grep 'Overfull \\hbox' "$log" | awk '{gsub(/[()pt]/,"",$3); if ($3+0 > 3) print}')
    v=$(grep -c 'Overfull \\vbox' "$log"); v=${v:-0}
    if [ "$e" != 0 ] || [ -n "$o" ] || [ "$v" != 0 ]; then
      echo "== $f: errores=$e"; grep -A2 '^!' "$log" | head -6
      [ -n "$o" ] && echo "$o" | sed 's/.*(\(.*\) too wide).*lines \(.*\)/   \1 de más en líneas \2/'
      [ "$v" != 0 ] && echo "   $v pieza(s) más alta(s) que la página: un recuadro, una tabla o una figura que no entra entera"
    fi
  else
    echo "== $f: no se pudo compilar (¿falta el motor de LaTeX?)"
  fi
  for ext in tex log aux pdf out toc salida xdv; do [ -f "$dir/$t.$ext" ] && rm -f "$dir/$t.$ext"; done
done
echo "(se ignoran desbordes de 3 pt o menos: no se ven)"
