# LaTeX para las guías: estructura, macros y problemas conocidos

`$P` es la raíz del plugin. La plantilla está en `$P/latex/`: `preambulo.tex`, un ejemplo completo que compila
(`guia-ejemplo.tex` + `cap-ejemplo.tex`) y paquetes de área en `areas/`. Mirá el ejemplo antes de escribir: muestra
cada macro en uso.

## Estructura de la carpeta de una guía
```
guias/<nombre>/
├── guia.tex          principal: datos de la guía, \input{preambulo}, registro de evaluaciones, \input de capítulos
├── preambulo.tex     copia de $P/latex/preambulo.tex (copiala; no la edites salvo necesidad)
├── materia.tex       macros y estilos propios de esta materia, si hacen falta
├── capNN-<tema>.tex  un archivo por capítulo
├── alcance.tsv       las preguntas del banco que esta guía cubre
└── auditoria/        salidas de la revisión
```

`guia.tex` típico:
```latex
\newcommand{\MateriaCorta}{AyED}
\newcommand{\MateriaLarga}{Algoritmos y Estructuras de Datos}
\newcommand{\TituloGuia}{Guía para el primer parcial}
\newcommand{\FechaExamen}{12 de mayo de 2027}     % opcional
\newcommand{\SalidaPantalla}{}                    % solo para la versión de pantalla
\input{preambulo}
\input{materia}                                   % si existe
\defexamen{parcial1-2025-05-12}{Parcial 1 · 12/05/2025}   % una línea por evaluación del alcance
\begin{document}
\frontmatter
\portada
\renewcommand{\contentsname}{Contenido}
\begingroup\footnotesize\setcounter{tocdepth}{1}\setlength{\columnsep}{7mm}
\begin{multicols}{2}\tableofcontents\end{multicols}\endgroup
\cleardoublepage
\mainmatter
\input{cap01-examen}
...
\end{document}
```
Todo lo que está antes de `\begin{document}` lo reutiliza `desbordes.sh` para compilar capítulos sueltos: dejá ahí
las definiciones y nada de contenido.

## Salida: papel o pantalla
- **Papel** (por defecto): blanco y negro, doble faz, margen ancho del lado del anillado. La portada queda en la
  página 1 (derecha) y el índice en su dorso.
- **Pantalla** (`\SalidaPantalla`): una cara, márgenes parejos, enlaces y títulos con color de acento. Las
  referencias cruzadas (enunciado ↔ solución, índice) son enlaces.
- `\FuentesTeX`: no usa las tipografías del sistema, sino las TeX Gyre que trae cualquier instalación. Usalo si el
  PDF se va a compilar en otra máquina o si `compilar.sh` avisa que faltan caracteres.

Los diagramas se diseñan en grises en los dos casos, así la versión de pantalla también se puede imprimir.

## Compilar
```bash
bash "$P/scripts/compilar.sh" guias/<nombre>/guia.tex
```
Usa el motor que haya (XeLaTeX, Tectonic o LuaLaTeX), repite las pasadas que hagan falta para el índice y las
referencias, y resume: errores, referencias sin resolver, caracteres que la tipografía no tiene, desbordes y páginas.
Con Tectonic la primera compilación tarda varios minutos porque descarga los paquetes; las siguientes, segundos.

Para saber de qué capítulo viene cada desborde:
```bash
bash "$P/scripts/desbordes.sh" guias/<nombre>/guia.tex guias/<nombre>/cap*.tex
```

## Macros del preámbulo
| Para | Macro |
|---|---|
| Citar una fuente | `\fte{T03}{14}` (ID de `fuentes.tsv`, página como la ve el lector) |
| Registrar una evaluación | `\defexamen{parcial1-2024-05-14}{Parcial 1 · 14/05/2024}` (antes de `\begin{document}`) |
| Citar una pregunta de evaluación | `\ev{parcial1-2024-05-14}{3}`; toda la evaluación: `\ev{parcial1-2024-05-14}{}` |
| Enunciado de una evaluación | `\begin{enunciado}{examen}{n}[tema] … \end{enunciado}` |
| Solución | `\begin{solucion}{examen}{n}{origen} … \end{solucion}` con origen `catedra`, `docente`, `propia`, `companero` o `sinverificar` |
| Resultado o respuesta destacada | `\resp{…}` |
| Bloque de código o texto literal | `\begin{codigo} … \end{codigo}` (funciona dentro de cajas, enunciados y soluciones) |
| Demostración | `\begin{proof} … \end{proof}` |
| Respuesta discutible | `\dudosa` |
| Cajas | `defi` (definición), `clave` (idea clave), `trampa` (error típico), `ejemplo`, `nota`, `autoeval` (preguntas para probarse); todas aceptan título opcional: `\begin{trampa}[Error típico en los parciales]` |
| Achicar algo solo si no entra | `\encaja{…}` |
| Estilos TikZ generales | `caja`, `cajag`, `flecha`, `lbl`; grises `g05`…`g80`; color `acento` |

`examen` y `n` en `enunciado` y `solucion` tienen que ser **exactamente** los de `alcance.tsv`: con eso
`cobertura.py` comprueba que no falte ninguno, y el preámbulo arma solo las referencias «solución en p. …».

Macros de un área (bases de datos, redes, autómatas, UML, circuitos, matemática): si la materia las necesita,
escribilas en `materia.tex`. `$P/latex/areas/bd.tex` es un ejemplo (entidad-relación y álgebra relacional) que se
puede copiar. No las metas en `preambulo.tex`.

## Paquetes que pueden faltar
Con Tectonic no falta nada: los descarga solo. Con una instalación mínima de TeX Live, instalá en el árbol de
usuario (no pide permisos de administrador):
```bash
tlmgr init-usertree; tlmgr --usermode install tcolorbox titlesec enumitem multirow tex-gyre
```
Comprobá con `kpsewhich tcolorbox.sty`.

## Problemas que aparecieron y su solución
| Síntoma | Causa | Solución |
|---|---|---|
| `No shape named 'h-1' is known` | nombre de nodo TikZ con decimales (`h\x` con `\x=-1.6`) | usar `[count=\i]` en el `\foreach` y nombrar con `\i` |
| `Illegal parameter number` | `\newcommand` con `#1` dentro del argumento de `\encaja{}` | definir la macro **antes**, fuera de `\encaja` |
| `\sffamily invalid in math mode` | una cita `\fte{}` dentro de `\[ … \]` | envolver en `\text{\fte{…}{…}}` |
| `Display math should end with $$` | `\no` (que usa `$…$`) dentro de una fórmula | usar `\times` / `\checkmark` directamente |
| línea de `\texttt` que se sale del margen | el código no se corta | partir en dos `\texttt{}` con `\\`, o bloque aparte |
| fórmula larga que se sale | `$…$` en el texto | pasarla a `\[ … \]` |
| `longtable` mal partida | `longtable` dentro de `center` | sacar el `center`; usar `{\small … }` |
| tabla de dos páginas desbordada (`Overfull \vbox`) | `tabularx` no se parte | `longtable` con `\endhead` |
| texto de un párrafo nuevo queda centrado | se escribió antes de `\end{center}` | cerrar `center` después de la figura |
| `>{\raggedright}p{..}` rompe `\\` | última columna con `\raggedright` | agregar `\arraybackslash` |
| `I do not know the key '/tcb/…'` | al definir una caja nueva, título con comas pasado como `title=#1` | `title={#1}`; y si un título lleva `]`, entre llaves: `\begin{defi}[{f[i]}]` |
| un ítem de `\foreach` se parte mal | una `/` dentro de una etiqueta (`{a/b/5}`) | envolver la etiqueta en llaves o evitar la `/` |
| `Not allowed in LR mode` | nodo TikZ con `\\` sin `align=` | agregar `align=center` (o `left`) |
| figura deformada después de «mover» coordenadas | se desplazaron con buscar y reemplazar también los `++(dx,dy)` relativos | reescribir el bloque a mano |
| aparece el identificador crudo (`parcial1-2024-05-14`) en vez de la fecha | falta su `\defexamen` | agregarlo antes de `\begin{document}` |
| no aparece «solución en p. …» | falta una pasada, o el `examen`/`n` no coincide entre enunciado y solución | recompilar; comparar con `cobertura.py` |
| letras o símbolos en blanco en el PDF | la tipografía no tiene ese carácter (`compilar.sh` los lista) | escribirlo en modo matemático o definir `\FuentesTeX` |
| código con `_`, `#`, `%`, `&` o `{` que da error | caracteres especiales fuera de un entorno literal | en línea, `\texttt{}` con escapes (`\_`); en bloque, `\begin{codigo}…\end{codigo}` (no dentro del argumento de una macro como `\encaja{}` o `\resp{}`) |

## Diagramas TikZ: cómo evitar superposiciones
- Medí antes de ubicar: el ancho útil es de unos 17 cm. En filas de cajas, separación mayor o igual al ancho de la caja.
- Etiquetas de nodos vecinos: no las pongas todas a la misma altura si los nodos están pegados; alterná arriba y
  abajo o acortalas.
- Etiquetas largas: nodos con `text width` y `align=left`, o debajo en vez de al costado.
- Árboles con hojas de nombre largo: menos hojas y `font=\scriptsize`.
- Texto al lado de un dibujo: con `text width` fijo y empezando después del dibujo.
- Niveles anidados: rectángulos con la etiqueta arriba a la izquierda (las elipses anidadas se ven mal).
- Si algo apenas no entra: `\encaja{\begin{tikzpicture}…\end{tikzpicture}}`.

## Revisión visual
```bash
bash "$P/scripts/revisar_pdf.sh" guia.pdf auditoria/paginas 9 50
```
Lista las páginas casi vacías y arma mosaicos con el número de cada página. Miralos como imagen. Buscá: diagramas
superpuestos o fuera del margen, títulos solos al pie de una página, páginas casi vacías, tablas cortadas. Los
diagramas de los temas difíciles, además, en grande: `pdftoppm -r 120 -f N -l N -png guia.pdf pagina`.
