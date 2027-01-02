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
├── img/              imágenes del material que se muestran en la guía (ver «Imágenes del material»)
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
\portada
\indice                                           % página 2: el índice en un recuadro; el primer capítulo sigue debajo
\input{cap01-examen}
...
\end{document}
```
Todo lo que está antes de `\begin{document}` lo reutiliza `desbordes.sh` para compilar capítulos sueltos: dejá ahí
las definiciones y nada de contenido.

## Salida: papel o pantalla
- **Papel** (por defecto): doble faz, margen ancho del lado del anillado. La portada queda en la página 1
  (derecha) y el índice en su dorso; va sin el bloque negro, para no gastar tóner. El margen ancho **cambia de lado
  en cada página** (a la izquierda en las impares, a la derecha en las pares), así que nada puede salirse del bloque
  de texto hacia ninguno de los dos lados: una tabla o un diagrama que invade un margen queda, en una de cada dos
  hojas, metido en el anillado. Los gráficos van centrados en el bloque y la compilación tiene que terminar sin
  desbordes.
- **Pantalla** (`\SalidaPantalla`): una cara, márgenes parejos, portada con el bloque lleno. Las referencias
  cruzadas (enunciado ↔ solución, índice) son enlaces.
- `\Acento` (opcional, solo pantalla): un color en hexadecimal para las piezas llenas (etiquetas, celda del número de capítulo, portada). Sin
  esto todo es negro y grises, que es lo normal.

**El diseño no depende del color.** Cada pieza se reconoce por el marco, el relleno y el peso de la letra, así que
impresa en blanco y negro se lee igual. Los diagramas también se diseñan en grises. Lo único que puede traer color
son las imágenes del material.

**Las etiquetas llenas son pocas, para que se noten.** Si cada cosa lleva una, la página se llena de insignias y
ninguna destaca. El preámbulo ya lo resuelve así:

- **Con etiqueta negra**: la definición, la idea clave, la respuesta (`\resp`), las preguntas de repaso y la barra
  de `trampa`.
- **Con marco y el título en negrita, sin etiqueta**: `nota` y `ejemplo`. El título va seguido del texto, en el
  mismo renglón.
- **Sin marco ni etiqueta**: el enunciado. Lleva su rótulo en negrita (la evaluación con su fecha y el número, o
  «Ejercicio n.» en una práctica) y tampoco se parte entre páginas.
- **El origen de una resolución** lleva insignia solo cuando hay que distinguirlo: `catedra`, `docente` y
  `sinverificar`. `propia` y `companero` se dicen en texto.
- **«Respuesta» va una vez por ejercicio.** El primer `\resp` de un ejercicio, de una solución o de un `ejemplo`
  lleva la etiqueta; los que siguen (uno por inciso, cada uno debajo de su explicación) salen con el mismo recuadro
  en negrita y sin etiqueta. Lo hace el preámbulo: la etiqueta vuelve después de cada título, enunciado, solución o
  `ejemplo`.
- **Un examen que la cátedra resolvió entero lleva la insignia una vez**, bajo su título, y no en cada pregunta:

  ```latex
  \section{Parcial 1 · 14/05/2024}\label{sol:parcial1-2024-05-14}
  \noindent\origen{catedra}\enspace Los seis ejercicios \fte{E24R}{1--8}.\par\origencomun{catedra}
  ```
  Desde ahí, cada `solucion` con ese origen lo dice en texto chico, sin insignia. Se apaga solo en el `\section`
  siguiente; si los exámenes van en otro nivel, apagalo a mano con `\origencomun{}`. Sirve igual para `docente`.

No agregues etiquetas, insignias ni recuadros nuevos para marcar cada cosa, ni repitas en una insignia un dato que
ya está en el título o en el encabezado. Lo que no es especial se dice con texto en negrita. Como referencia, una
página de teoría con más de cuatro etiquetas negras ya se ve recargada; en una de soluciones cortas, lo esperable
es una «Respuesta» por ejercicio y nada más. `maqueta.py` lista las páginas que se pasan («Compilar»).

## Cortes de página
**Nada se parte entre dos páginas.** Un recuadro, un bloque de código, una tabla o una figura con su pie que no
entra en lo que queda de la página pasa **entero** a la siguiente; el preámbulo ya lo hace solo. Lo que te toca a
vos es que cada pieza pueda cumplirlo:

- **Recuadros cortos**: un tercio de página como mucho, media si no hay otra. Nunca más de una página: no tiene a
  dónde ir y `compilar.sh` lo marca como «pieza más alta que la página».
- **Un ejemplo resuelto largo no va entero adentro de un recuadro.** En la caja `ejemplo` queda el enunciado con
  sus datos (y su figura, si es chica); el desarrollo sigue debajo como texto corriente, en pasos numerados, y el
  resultado se cierra con `\resp`. Así el texto se reparte entre las páginas sin dejar un recuadro abierto.
- **Tablas**: una tabla que entra en una página no se parte. Solo una que de verdad no entra en una página va con
  `longtable` y encabezado repetido; antes de eso, probá dividirla en dos tablas por un criterio natural.
- **Código**: un listado de más de media página se divide en dos bloques `codigo`, por donde tenga sentido.
- **Listas cortas** (hasta cinco renglones): si una queda cortada, envolvela junto con la oración que la presenta en
  `\begin{samepage} … \end{samepage}`. Las largas sí pueden seguir en la otra página, entre un punto y el siguiente.
- **Figura y pie**, **título y primer párrafo**, **encabezado de una solución y su primer renglón**: van juntos.
- Si mover una pieza deja media página en blanco, reordená el texto de alrededor (subí un párrafo que venía
  después, achicá la pieza) antes que partirla.

Tipografía: IBM Plex Sans para el texto y IBM Plex Mono para el código y las etiquetas. En las fórmulas, las letras
y los números salen de la misma tipografía del texto y los símbolos son los de siempre (`amsmath`, `amssymb`).

## Compilar
```bash
bash "$P/scripts/compilar.sh" guias/<nombre>/guia.tex
```
Usa el motor que haya (XeLaTeX, Tectonic o LuaLaTeX), repite las pasadas que hagan falta para el índice y las
referencias, y resume: errores, referencias sin resolver, caracteres que la tipografía no tiene, desbordes, piezas
más altas que la página y páginas.
Con Tectonic la primera compilación tarda varios minutos porque descarga los paquetes; las siguientes, segundos.

Para saber de qué capítulo viene cada desborde:
```bash
bash "$P/scripts/desbordes.sh" guias/<nombre>/guia.tex guias/<nombre>/cap*.tex
```

Para encontrar las páginas recargadas de etiquetas y las que quedaron medio vacías, sin mirar todo el PDF:
```bash
python3 "$P/scripts/maqueta.py" guias/<nombre>/guia.pdf [--max 4] [--hueco 0.60] [--tsv antes.tsv]
```
Con `--tsv` guarda la cuenta de cada página: después de un cambio de forma (partir una respuesta en renglones, armar
una lista), compará con la anterior. Un par de renglones de más pueden correr todo y dejar una hoja final casi vacía.

## Macros del preámbulo
| Para | Macro |
|---|---|
| Citar una fuente | `\fte{T03}{14}` (ID de `fuentes.tsv`, página como la ve el lector) |
| Registrar una evaluación | `\defexamen{parcial1-2024-05-14}{Parcial 1 · 14/05/2024}` (antes de `\begin{document}`) |
| Citar una pregunta de evaluación | `\ev{parcial1-2024-05-14}{3}`; toda la evaluación: `\ev{parcial1-2024-05-14}{}` |
| Enunciado de una evaluación | `\begin{enunciado}{examen}{n}[tema] … \end{enunciado}`: sin marco; arriba, en negrita, la evaluación y el número, después el tema y la página de la solución |
| Solución | `\begin{solucion}{examen}{n}{origen} … \end{solucion}` con origen `catedra`, `docente`, `propia`, `companero` o `sinverificar`: el título en negrita y el origen al lado (insignia solo para `catedra`, `docente` y `sinverificar`) |
| Enunciado que ocupa más de media página (muchos incisos, una figura grande) | `\begin{enunciadolargo}{examen}{n}[tema] … \end{enunciadolargo}`: se ve igual, pero puede seguir en la página siguiente. Solo para esos casos: si salta entero deja media página en blanco |
| Práctica resuelta, con cada resolución debajo de su enunciado | `\newcommand{\RotuloEjercicio}{Ejercicio}` antes de `\input{preambulo}`: el enunciado sale como «**Ejercicio n.**» seguido de la consigna en cursiva, y la resolución sigue debajo sin título (con la insignia de origen solo si es `catedra`, `docente` o `sinverificar`) |
| Resultado o respuesta destacada (ocupa su propio renglón) | `\resp{…}`; si no entra en un renglón, sale sola en un recuadro que corta renglón. La etiqueta «Respuesta» sale solo en la primera de cada ejercicio. Si viene justo después de una tabla o una lista, `\juntoresp` antes de ese `\end{center}` o `\end{itemize}` las deja en la misma página |
| Respuesta con varios incisos: **un renglón por inciso**, nunca corridos en un párrafo | `\resp{\ri a) … \ri b) … \ri c) …}`: cada `\ri` empieza renglón, con sangría colgante, y la respuesta sale siempre en el recuadro. Sin punto al final de cada inciso. Una frase antes del primer `\ri` queda como primer renglón; un inciso con subincisos va como `\ri d.i) … \ri d.ii) …`. Una enumeración dentro de un mismo inciso (una secuencia de mensajes «1. … 2. …») sigue en su renglón |
| Bloque de código o texto literal | `\begin{codigo} … \end{codigo}` (funciona dentro de cajas, enunciados y soluciones) |
| Demostración | `\begin{proof} … \end{proof}` |
| Respuesta discutible | `\dudosa` |
| Origen común a todas las soluciones de un examen (la insignia va una vez, bajo el título) | `\origen{catedra}` bajo el título y `\origencomun{catedra}` después; `\origencomun{}` lo apaga |
| Cajas | `defi` (definición), `clave` (idea clave), `trampa` (error típico), `ejemplo`, `nota`, `autoeval` (preguntas de repaso); el argumento opcional es el rótulo: `\begin{trampa}[Error típico en los parciales]`. En `defi` es el término definido: `\begin{defi}[Búsqueda binaria]`. En `nota` y `ejemplo` el rótulo va en negrita y el texto sigue en el mismo renglón: escribilo sin punto final (el preámbulo lo pone si no termina en un signo) |
| Imagen del material | `\figura[ancho]{img/archivo.png}{pie con su \fte}` (marco, pie numerado «FIG. n») |
| Pie numerado para un `tikzpicture` | `\piefig{qué mirar}` debajo del dibujo, dentro del `center` |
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
tlmgr init-usertree; tlmgr --usermode install tcolorbox titlesec enumitem multirow tex-gyre plex mathastext
```
Comprobá con `kpsewhich tcolorbox.sty` y `kpsewhich IBMPlexSans-Regular.otf`. Si IBM Plex no está, el preámbulo
compila igual con TeX Gyre Heros y Cursor: cambia la letra, no el diseño. Avisale al usuario.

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
| `Overfull \vbox`, o «pieza más alta que la página» en `compilar.sh` | un recuadro, una tabla o una figura no entra en una página | recuadro: dejar adentro solo el enunciado y sacar el desarrollo como texto; tabla: dividirla en dos, o `longtable` con `\endhead` si no hay otra; figura: achicarla |
| media página en blanco antes de un recuadro | el recuadro no entraba y pasó entero a la página siguiente | acortarlo, o subir antes un párrafo que venía después |
| texto de un párrafo nuevo queda centrado | se escribió antes de `\end{center}` | cerrar `center` después de la figura |
| `>{\raggedright}p{..}` rompe `\\` | última columna con `\raggedright` | agregar `\arraybackslash` |
| `I do not know the key '/tcb/…'` | al definir una caja nueva, título con comas pasado como `title=#1` | `title={#1}`; y si un título lleva `]`, entre llaves: `\begin{defi}[{f[i]}]` |
| un ítem de `\foreach` se parte mal | una `/` dentro de una etiqueta (`{a/b/5}`) | envolver la etiqueta en llaves o evitar la `/` |
| `Not allowed in LR mode` | nodo TikZ con `\\` sin `align=` | agregar `align=center` (o `left`) |
| figura deformada después de «mover» coordenadas | se desplazaron con buscar y reemplazar también los `++(dx,dy)` relativos | reescribir el bloque a mano |
| aparece el identificador crudo (`parcial1-2024-05-14`) en vez de la fecha | falta su `\defexamen` | agregarlo antes de `\begin{document}` |
| no aparece «solución en p. …» | falta una pasada, o el `examen`/`n` no coincide entre enunciado y solución | recompilar; comparar con `cobertura.py` |
| letras o símbolos en blanco en el PDF | la tipografía no tiene ese carácter (`compilar.sh` los lista) | escribirlo en modo matemático (`$\rightarrow$`, `$\checkmark$`), no pegado como carácter Unicode |
| versalitas (`\textsc`) que salen como texto común | IBM Plex no tiene versalitas | usar `\MakeUppercase` o negrita |
| código con `_`, `#`, `%`, `&` o `{` que da error | caracteres especiales fuera de un entorno literal | en línea, `\texttt{}` con escapes (`\_`); en bloque, `\begin{codigo}…\end{codigo}` (no dentro del argumento de una macro como `\encaja{}` o `\resp{}`) |

## Imágenes del material
Para lo que no conviene redibujar (un diagrama de la cátedra con mucho detalle, la figura de un enunciado, una hoja
corregida a mano), sacá la imagen de la fuente y mostrala con `\figura`:
```bash
python3 "$P/scripts/recorte.py" "<fuente.pdf>" 13 guias/<nombre>/img/t04-p13.png            # la página entera
python3 "$P/scripts/recorte.py" "<fuente.pdf>" 13 guias/<nombre>/img/t04-p13-arbol.png --zona 10,25,90,80
```
La página es la **física** del PDF (la de las marcas `=== p N ===`). `--zona` va en porcentajes desde arriba a la
izquierda: mirá la página con Read, estimá el rectángulo y revisá el recorte antes de usarlo. Las fotos (`.jpg`,
`.png`) se copian a `img/` tal cual; las `.heic` se convierten antes (en macOS, `sips -s format png`).
```latex
\figura[0.6\linewidth]{img/t04-p13-arbol.png}{Árbol de la búsqueda, tal como está en la teoría \fte{T04}{13}}
```
De una **clase grabada**, la imagen sale de los cuadros que ya están en `<base>/clases/<id>/`, o del instante
exacto si hace falta otro:
```bash
python3 "$P/scripts/clases.py" cuadro <base>/clases/V05/c-0h58m12.jpg guias/<nombre>/img/v05-pizarron.png --zona 5,10,80,95
python3 "$P/scripts/clases.py" cuadro "<video o enlace>" guias/<nombre>/img/v05-grafico.png --t 41:05
```
```latex
\figura[0.7\linewidth]{img/v05-pizarron.png}{El ejercicio resuelto en clase \fte{V05}{52:10–58:12}}
```
Recortá para que quede solo la diapositiva o el pizarrón: ni la cámara del docente ni la lista de participantes.

Dos imágenes lado a lado: cada una en un `minipage` con `\figura[\linewidth]{…}{…}`. Revisá que se lea impresa en
gris (`--gris` te muestra cómo queda): si la imagen distingue cosas solo por color, aclaralo en el pie.

## Diagramas TikZ: cómo evitar superposiciones
- Medí antes de ubicar: el ancho útil es de unos 17,5 cm. En filas de cajas, separación mayor o igual al ancho de la caja.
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
superpuestos o fuera del margen (de los dos lados: en papel el margen ancho alterna), recuadros o tablas partidos
entre dos páginas, títulos solos al pie de una página, páginas casi vacías o con un hueco grande al pie. Los
diagramas de los temas difíciles, además, en grande: `pdftoppm -r 120 -f N -l N -png guia.pdf pagina`.
