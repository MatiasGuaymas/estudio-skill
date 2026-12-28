# La base de estudio: dónde vive cada cosa y en qué confiar

Todas las skills del plugin trabajan sobre la misma base de archivos. Se arma una vez por materia y se reutiliza
siempre: para escribir guías, resolver prácticas, tomar simulacros y responder dudas. Esta página define su forma.
`$P` es la raíz del plugin (su ruta está al principio de cada `SKILL.md`).

## Raíz y materias

- **Raíz**: la carpeta donde el usuario abrió la sesión. Puede tener muchas materias adentro o ser una sola.
- **No supongas ninguna organización.** Cada persona ordena distinto. El material de una materia puede estar
  repartido en varias carpetas, mezclado con el de otras materias, con material de compañeros, con código, capturas o
  archivos que no sirven para estudiar. Lo que vale no es el nombre de una carpeta sino el inventario clasificado
  (`fuentes.tsv`), que apunta a los archivos donde estén.
- **La base no mueve, renombra ni borra el material del usuario.** Solo agrega su propia carpeta `estudio/`.
  Reordenar carpetas se hace únicamente si el usuario lo pide.

```
<raíz>/estudio/                   lo que es del alumno, no de una materia
├── perfil.md                     quién es, cómo estudia, cómo quiere las cosas        (ver perfil.md)
├── materias.md                   índice de materias
└── plan.md                       calendario de evaluaciones y plan de estudio          (skill plan)

<carpeta de la materia>/estudio/  la base de esa materia
├── MATERIA.md                    ficha: cómo evalúa la cátedra, temas, convenciones, huecos
├── fuentes.tsv                   inventario clasificado de todo el material
├── texto/<id>.txt                texto de cada fuente, con una marca por página (en una clase, el minuto de cada renglón)
├── evaluaciones/<examen>.md      transcripción de cada evaluación anterior
├── evaluaciones/banco.tsv        una fila por pregunta de todas las evaluaciones
├── clases/indice.md              clases grabadas: cuáles hay y lo que la cátedra dijo de las evaluaciones  (skill clases)
├── clases/<id>.md                ficha de una clase: lo dicho cruzado con lo visto, tramo por tramo, con el minuto
├── clases/<id>/                  lo que se vio en esa clase: cuadros y mosaicos
├── progreso.md                   dudas, errores y resultados de práctica del alumno
├── estado.md                     qué se hizo, qué quedó a medias, qué sigue           (ver frenos.md)
└── guias/<nombre>/               fuentes .tex, auditoría y PDF de cada guía o resolución
```

Si la raíz es la carpeta de una sola materia, las dos carpetas `estudio/` son la misma. Si el usuario prefiere otro
lugar u otro nombre para la base, usá el que elija y anotalo en `materias.md`: **todas las skills llegan a la base por
ese índice, nunca por una ruta fija.**

`materias.md` es una tabla, con rutas relativas a la raíz:

```markdown
| Materia | Sigla | Base | Material en | Estado |
|---|---|---|---|---|
| Algoritmos y Estructuras de Datos | AyED | `2do/AyED/estudio` | `2do/AyED`, `apuntes-ajenos/AyED` | base completa (2027-03-10) |
```

**Para ubicar una materia**: buscala en `materias.md` (por nombre o sigla, sin distinguir mayúsculas ni acentos). Si
no está o no hay índice, la base todavía no existe: se arma con la skill `materia`.

## `fuentes.tsv`: el inventario

Una fila por archivo que sirve para estudiar, y una por cada clase grabada, esté en la carpeta o en línea. Separado
por tabulaciones, con encabezado.

| Columna | Contenido |
|---|---|
| `id` | Clave corta, estable, sin espacios ni guiones bajos, que se usa para citar: `T03`, `L1`, `P02`, `E2024a`, `V05` |
| `ruta` | Relativa a la raíz. Si la fuente está en línea (una clase en video), el enlace |
| `tipo` | `teoria` · `practica` · `practica-res` · `eval` · `eval-res` · `clase` · `biblio` · `apunte` · `admin` · `otro` |
| `origen` | `catedra` · `docente` · `propio` · `companero` · `externo` · `desconocido` |
| `nivel` | 1 a 4, según la tabla de abajo |
| `anio` | Año o cursada del material, si se sabe |
| `instancia` | A qué evaluación corresponde (`parcial1`, `final`…), si aplica |
| `texto` | `si` · `parcial` · `no` (escaneo o fotos: se lee como imagen). Lo informa `extraer_texto.py`. En una clase, `si` cuando está transcripta (`clases.py`) |
| `desfase` | Página del PDF menos página impresa (libros con prólogo). Vacío o 0 si coinciden |
| `tam`, `mtime` | Tamaño y fecha, copiados de `explorar.py`: sirven para detectar cambios |
| `nota` | Lo que haga falta: «faltan las páginas 3–4», «la corrección es de otro alumno» |

Tipos: `teoria` son diapositivas y apuntes de clase de la cátedra; `practica` es un enunciado de trabajo práctico o
guía de ejercicios y `practica-res` su resolución; `eval` es el enunciado de una evaluación y `eval-res` una evaluación
resuelta o corregida; `clase` es la grabación de una clase, en video o en audio (teórica, práctica, de consulta o
de repaso: se aclara en `nota`); `biblio` es un libro o artículo; `apunte` es un resumen hecho por alumnos; `admin`
es el programa, el régimen de cursada o el cronograma.

Un mismo archivo puede valer por dos cosas (un parcial escaneado con la corrección encima es enunciado y corrección):
poné el tipo más rico y aclaralo en `nota`.

## En qué confiar

Lo que resolvió o corrigió la cátedra manda: es lo que cuenta en el examen. Todo lo demás se usa, pero se verifica.

| Nivel | Qué es | Cómo se usa |
|---|---|---|
| **1 · Cátedra** | Teorías, apuntes y enunciados oficiales; resoluciones y respuestas publicadas por la cátedra; criterios de corrección; programa; lo que dice y resuelve el docente en una clase grabada | Fuente de verdad. Una resolución de la cátedra se muestra tal cual, completa y con su fecha |
| **2 · Corrección docente** | Marcas, puntaje y comentarios de un docente sobre un examen | Fuente de verdad cuando la corrección es clara. Además muestra qué se exige y cuánto se descuenta |
| **3 · Bibliografía** | Libros y artículos que indica la cátedra | Fuente de verdad para lo que la cátedra no desarrolla |
| **4 · Alumnos** | Resoluciones, resúmenes y repositorios propios o de compañeros | Pista: sirve para saber qué se tomó y cómo lo encaró alguien. Nunca se pasa como respuesta sin verificarla contra 1–3 |
| **5 · Conocimiento general** | Lo que sabe el modelo | Para explicar desde cero y completar huecos. Si sostiene una respuesta, se avisa que no sale del material |

Reglas:

- **Marcas del alumno sin corregir** (tildes, resaltador, respuestas a lápiz) son nivel 4 aunque estén sobre un examen
  oficial. Distinguí de quién es cada marca: tinta de otro color, puntajes («−0,5», «9/10»), tildes o cruces del
  corrector y notas al margen suelen ser del docente. Si no se distingue, anotala como dudosa y no la cuentes como
  fuente de verdad hasta resolverlo (mirándola en grande o preguntándole al usuario).
- **Si dos fuentes de verdad chocan** (la corrección dice X y la teoría o el libro dicen Y): mostrá las dos con su
  cita, marcá la respuesta como discutible y recomendá qué contestar. Por defecto, lo que corrige la cátedra.
- **Una resolución de nivel 4 que contradice a 1–3 no es un conflicto**: se responde según 1–3 y se aclara.
- **Material de otro año**: la cátedra puede haber cambiado temas, docentes o formato. Preferí lo más reciente y
  anotá en `MATERIA.md` lo que cambió. Lo viejo sigue sirviendo para practicar.
- **Clases grabadas**: lo que dice el docente es de la cátedra, pero llega por una transcripción automática, que se
  equivoca en términos, números y nombres y no distingue quién habla. El contenido vale como nivel 1; la letra se
  verifica contra lo que se ve en pantalla o contra el material escrito antes de citarla textual. Lo que el docente
  dice sobre la evaluación («esto se toma», «esto no entra») es la mejor evidencia de qué se toma, para esa cursada
  y con su fecha. Si corrige el material escrito, vale la corrección. Detalle en la skill `clases`.
- **Toda resolución dice de dónde sale.** Etiquetas (las mismas en la base, en los PDF y al corregir):

| Etiqueta | Cuándo |
|---|---|
| `catedra` | La resolución la publicó o la dio la cátedra |
| `docente` | Sale de un examen corregido por un docente (su corrección confirma o corrige la respuesta) |
| `propia` | La resolviste vos (el modelo) o el alumno, y está verificada contra fuentes 1–3, que se citan |
| `companero` | La resolvió un compañero y la verificaste contra fuentes 1–3, que se citan |
| `sinverificar` | No se pudo verificar: se dice por qué. Evitala; si queda, va a la lista de dudosas |

## Evaluaciones anteriores

Son lo más valioso para estudiar: dicen qué se toma, cómo y con qué criterio se corrige. Cada una se transcribe **una
sola vez**, completa y textual, a `evaluaciones/<examen>.md`, y de ahí salen las guías, los simulacros y las
verificaciones. Si quedó bien transcripta, no hace falta volver a abrir el original.

`<examen>` es un identificador con la forma `<instancia>-<fecha>[-<variante>]`: `parcial1-2024-05-14`,
`recu1-2024-06-04`, `final-2023-06`, `final-sf-a` (sin fecha conocida), `parcial2-2025-10-20-tema2`. Solo letras
minúsculas, números y guiones.

Formato de cada transcripción:

```markdown
# Parcial 1 · 14/05/2024
- examen: parcial1-2024-05-14
- instancia: parcial1 · fecha: 2024-05-14 · variante: tema 1
- fuente: E2024a (páginas 1–3) · resolución: docente (tinta roja, con puntaje)
- formato: 4 ejercicios prácticos · duración: 2 h · puntaje: 10, se aprueba con 4

## 1 · tipo: ejercicio · tema: subnetting · puntaje: 3
**Enunciado** (textual, con todos sus incisos, datos, código, tablas y figuras descriptas)
…
**Resolución** · origen: docente
…
**Corrección observada**: descontó 0,5 por no justificar la máscara.
**Dudas de transcripción**: el inciso c está cortado en el escaneo.
```

`banco.tsv` tiene una fila por pregunta, con encabezado:

| Columna | Contenido |
|---|---|
| `examen`, `n` | Identificador de la evaluación y número de pregunta (`3`, `2b`) |
| `fecha` | `AAAA-MM-DD`, `AAAA-MM`, `AAAA` o `s/f` |
| `instancia` | `practica`, `parcial1`, `recu1`, `promocion`, `final`, `coloquio`… |
| `tipo` | `om` (opción múltiple) · `vf` · `desarrollo` · `ejercicio` · `codigo` · `demostracion` · `diseno` · `oral` |
| `tema` | Tema de la materia, con los nombres de `MATERIA.md` |
| `frase` | 4 a 10 palabras textuales y distintivas del enunciado, sin fórmulas ni código (la usa `cobertura.py`) |
| `resuelto_por` | `catedra` · `docente` · `propio` · `companero` · `nadie` |
| `puntaje` | Si se sabe |

## Citas

Todo dato que venga del material lleva su fuente: `ID` de `fuentes.tsv` más la página o diapositiva **tal como la ve
quien abre la fuente** (en un libro, la página impresa; en diapositivas, el número de diapositiva, que es la página del
PDF). En LaTeX es `\fte{T03}{14}`; en una respuesta de chat, `[T03 · 14]`. Las evaluaciones se citan con su
identificador y número de pregunta: `\ev{parcial1-2024-05-14}{3}`.

Una **clase grabada** se cita por el minuto en que se dice, como lo muestra el reproductor: `\fte{V05}{41:05}`, un
tramo `\fte{V05}{52:10–1:04:30}`, y en el chat `[V05 · 41:05]`. En `texto/V05.txt` cada renglón empieza con su minuto
(`[41:05] …`), así que un `grep` devuelve la cita lista. Si la clase está en YouTube, en el chat conviene dar además
el enlace que abre en ese momento (`https://youtu.be/<id>?t=2465`, en segundos).

La diferencia entre página impresa y página del PDF vive en un solo lugar: la columna `desfase` de `fuentes.tsv`. En
`texto/<id>.txt` las marcas son siempre la página física del PDF (`=== p 14 ===`). Si el desfase de un libro no es
constante (ebooks reformateados), dejá `desfase` vacío, citá la página del PDF y aclaralo en `nota`.

## `MATERIA.md`: la ficha

Es lo primero que lee cualquier skill, así que tiene que ser corta y cierta. Cada afirmación dice de dónde sale.

```markdown
# <Materia> (<sigla>)
Cátedra, carrera, año de cursada del alumno. Base actualizada: AAAA-MM-DD.

## Cómo se evalúa
Una sección por instancia (prácticas, parcial 1, recuperatorios, promoción, final…): formato, duración, puntaje y
cómo se aprueba, qué entra, material permitido, modalidad. Con la evidencia y la confianza (alta / media / baja) de
cada dato, incluido lo que el docente dijo en clase, con su cita. Ver formatos.md.

## Temas
Tabla: tema · dónde está (IDs de fuentes) · cuántas veces apareció en cada instancia · dificultad observada.

## Cómo corrige y qué pide esta cátedra
Convenciones, notación, vocabulario propio, qué descuenta, errores que se repiten en los exámenes corregidos y los
que el docente marca en clase.

## Fuentes
Resumen del inventario por tipo y nivel; qué bibliografía usa la cátedra. Si hay clases grabadas: cuántas, de qué
cursada, y cuáles tienen ficha (el detalle está en `clases/indice.md`).

## Huecos
Qué falta conseguir (resoluciones oficiales, parciales recientes, programa) y qué no se pudo leer.
```

## `progreso.md`

Registro breve, con fecha, de lo que le pasa al alumno con la materia: dudas que consultó, errores en simulacros y
prácticas, temas que domina y temas flojos. Lo escriben `simulacro`, `practica` y `dudas`; lo leen `plan` y `guia`
para decidir a qué darle más lugar.

```markdown
## Temas
| Tema | Estado | Última vez | Evidencia |
|---|---|---|---|
| Subnetting | flojo | 2027-04-02 | 2 de 5 en simulacro; confunde máscara con wildcard |

## Registro
- 2027-04-02 · simulacro parcial1 · 6/10 · errores: subnetting (n.º 2, 3), fragmentación (n.º 5)
- 2027-04-03 · duda · por qué TCP necesita tres mensajes para abrir la conexión [T03 · 21]
```
