---
name: materia
description: Arma o actualiza el contexto de una materia para estudiarla. Explora las carpetas tengan el orden que tengan, clasifica el material por tipo y por cuánto se puede confiar en él, extrae el texto, transcribe las evaluaciones anteriores, suma las clases grabadas si las hay y deja una ficha con cómo evalúa la cátedra. Usala cuando el usuario empiece o retome una materia, diga «prepará», «cargá», «analizá» o «actualizá» una materia, agregue material nuevo, pregunte qué material tiene o cómo se evalúa, o cuando otra skill del plugin necesite una base que todavía no existe.
---

# Contexto de una materia

Dejás lista la **base** de una materia: un inventario de todo su material, el texto listo para buscar y citar, las
evaluaciones anteriores transcriptas, lo que se dijo en las clases grabadas y una ficha de cómo se evalúa. Todo lo demás (guías, prácticas, simulacros,
dudas) se apoya en esto, así que tiene que ser fiel al material y decir con claridad qué no se sabe.

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}` (en los ejemplos, `$P`). Si esa ruta aparece sin resolver, es la carpeta que
está dos niveles arriba de este archivo.

Antes de empezar leé `$P/comun/base.md` (la forma de la base y en qué confiar) y `$P/comun/frenos.md` (cuándo parar
a consultar y cómo retomar). `$P/comun/formatos.md` lo leés al llegar al paso 6.

## 0. Entorno y punto de partida
```bash
bash "$P/scripts/chequeo.sh"
```
Si falta algo que este trabajo necesita, decilo ahora (freno F0). Para armar la base alcanza con Python y poppler; el
motor de LaTeX solo hace falta para compilar PDF, pero avisá si falta, porque el usuario va a querer una guía después.
Lo de clases grabadas (ffmpeg, yt-dlp, Whisper) solo importa si hay videos o audios de clases.

Leé, si existen, `estudio/perfil.md`, `estudio/materias.md` y el `estado.md` de la materia. Si la materia ya tiene
base, esto es una **actualización**: saltá al final de esta página. Si no hay perfil, armalo con
`$P/comun/perfil.md` (breve) antes de seguir, o seguí con supuestos si el usuario quiere arrancar.

## 1. Explorar sin abrir nada
El usuario puede decir solo el nombre de la materia. Encontrá dónde está su material, que puede ser más de una
carpeta (la suya, una con material de otros años, una de compañeros):

```bash
python3 "$P/scripts/explorar.py" <carpeta> [<carpeta> ...] --tsv <base>/exploracion.tsv
```
El script no abre ningún archivo: resume por carpeta, separa el ruido (compilados, control de versiones), avisa qué
está en la nube sin descargar y deja la lista completa en el `.tsv` para que la filtres. Si no sabés qué carpetas
pasarle, corrélo primero sobre la raíz con `--prof 2` y buscá las que nombran la materia.

No abras archivos todavía: si están en la nube, abrirlos los descarga.

**Clases grabadas.** El script cuenta los videos y audios que haya en las carpetas. Muchas cátedras además suben
las clases a YouTube o al aula virtual: preguntá si es el caso y pedí el enlace (de un video o de la lista entera).
Con eso, `python3 "$P/scripts/clases.py" listar <enlace o carpeta>` dice cuántas son, cuánto duran y si tienen
subtítulos, sin bajar nada.

## 2. Clasificar
Con la lista, armá `fuentes.tsv` (columnas y valores en `base.md`). Clasificá por nombre, carpeta y pistas del
script; cuando el nombre no alcance, mirá **solo la primera página** del archivo. Asigná a cada fuente un `id` corto
y estable. Cada clase grabada es una fila de tipo `clase` (`V05`), con el archivo o el enlace en `ruta`. Dejá afuera lo que no sirve para estudiar (código suelto, capturas, binarios), pero si una carpeta entera
es el trabajo de un compañero con resoluciones o resúmenes, entra como nivel 4.

Lo que más importa acertar es el **origen**: qué es de la cátedra, qué tiene corrección docente y qué hicieron
alumnos. Si no se puede saber, poné `desconocido` y llevalo al freno.

## 3. Freno F1: mostrar el inventario
Mostrale al usuario, en una tabla corta: cuánto hay de cada tipo y nivel, de qué años, qué no pudiste clasificar,
qué parece faltar (por ejemplo, no hay evaluaciones del último año, o no hay ninguna resolución de la cátedra), si
hay clases grabadas, cuántas son y cuántas horas, y, si hay archivos en la nube, cuánto habría que descargar. Preguntá lo que no pudiste decidir y proponé dónde va la base
(por defecto `<carpeta de la materia>/estudio/`). Registrá la materia en `estudio/materias.md`.

## 4. Freno F2 y extracción
Decí cuánto hay para leer y transcribir y dejá elegir el alcance (todo, una instancia, los últimos años). Después:

```bash
python3 "$P/scripts/extraer_texto.py" --lote <base> --raiz <raíz>
```
Extrae cada fuente a `texto/<id>.txt` con una marca por página y dice cuáles no tienen texto. Anotá ese resultado en
la columna `texto`. Si hay presentaciones o documentos de oficina, convertilos antes con
`bash "$P/scripts/convertir_office.sh" <origen> <base>/convertidos` y registrá el PDF resultante como la fuente. Si el
material está en una carpeta compartida de Drive, `bash "$P/scripts/descargar_drive.sh" <url> <destino>`, y antes de
dejar los archivos en la carpeta del usuario preguntá dónde los quiere.

Para los libros, calculá el `desfase` (página del PDF menos página impresa) mirando dos o tres páginas, y anotalo.

**Si hay clases grabadas**, seguí la skill `clases` (`$P/skills/clases/SKILL.md`) para esa parte: tiene su propio
freno (qué clases y en qué orden: por defecto se analizan todas completas, con transcripción, cuadros y ficha).
Conviene transcribirlas y sacarles los cuadros acá, junto con el resto, y dejar las fichas para después de
transcribir las evaluaciones: sabiendo qué se toma se lee cada clase
buscando lo que importa.

## 5. Transcribir las evaluaciones
Es la parte más valiosa y la más cara: se hace una sola vez y bien. Por cada evaluación del alcance, un archivo
`evaluaciones/<examen>.md` con el formato de `base.md`:

- **Textual y completo**: cada consigna con todos sus incisos, opciones, datos, código, tablas y figuras (descriptas
  o reproducidas). Un enunciado resumido no sirve para practicar.
- **La fecha y la instancia** de cada una. Si no figura, deducila de la carpeta o del nombre y marcala como
  estimada; si no hay forma, `s/f`.
- **Las resoluciones, con su origen**: copiá completa la de la cátedra si existe; registrá qué marcó y cuánto
  descontó el docente en las corregidas; anotá las de alumnos como tales. No resuelvas vos acá lo que nadie
  resolvió: eso se hace al escribir una guía o al practicar, verificando contra las fuentes.
- **Lo que no se lee, se dice**: escaneos cortados, tintas que no se distinguen, páginas que faltan.

Los PDF con texto se transcriben desde `texto/`; los escaneos y las fotos, mirándolos como imagen, de a pocas
páginas. Para letra chica o para distinguir tintas, recortá en alta resolución con
`pdftoppm -r 250 -f N -l N -x X -y Y -W W -H H -png entrada.pdf recorte` y mirá el recorte.

Después armá `evaluaciones/banco.tsv` con una fila por pregunta. Si hay muchas evaluaciones, es trabajo para repartir
(ver «Economía» en `frenos.md`): cada evaluación es independiente de las otras.

## 6. La ficha
Leé `$P/comun/formatos.md` y escribí `MATERIA.md` (plantilla en `base.md`). Lo central:

- **Cómo se evalúa cada instancia**, con evidencia y confianza. Investigalo en el orden que indica `formatos.md`;
  lo que no tenga evidencia, preguntalo. Si hay clases transcriptas, `clases.py pistas <base>` muestra dónde habló
  el docente de las evaluaciones: lo que dijo va acá, con su cita y su fecha.
- **Temas**: la lista real de la materia (del programa o de las teorías), dónde está cada uno y cuántas veces
  apareció en cada instancia, contando sobre `banco.tsv`.
- **Cómo corrige y qué pide la cátedra**: lo que muestran los exámenes corregidos y las resoluciones oficiales.
- **Huecos**: qué falta conseguir. Decilo sin vueltas: una base sin resoluciones de la cátedra o sin evaluaciones
  recientes es menos confiable, y el usuario puede conseguirlas.

## 7. Cerrar
Actualizá `estado.md` y `materias.md`. Contale al usuario, en pocas líneas: qué quedó en la base, cómo se evalúa
cada instancia según lo encontrado, los tres o cuatro temas más tomados, lo que el docente dijo en clase sobre las
evaluaciones (si hay clases), qué falta y qué no se pudo leer. Proponé el
paso siguiente según lo que venga (una guía para la próxima evaluación, un plan, empezar una práctica). Si el
entorno carga un archivo de instrucciones del proyecto, ofrecé el bloque de `perfil.md` («Contexto que se carga
solo»).

No muevas ni renombres material del usuario, ni hagas commit, salvo que lo pida.

## Actualizar una base que ya existe
```bash
python3 "$P/scripts/explorar.py" <carpetas de materias.md> --base <base> --tsv <base>/exploracion.tsv
```
Lista lo nuevo, lo que cambió y lo que ya no está. Clasificá solo lo nuevo, extraé (el modo `--lote` saltea lo que
está al día), transcribí las evaluaciones nuevas, sumalas al banco y revisá si cambia algo de la ficha (un formato
más reciente, un tema que empezó a tomarse). Las clases en línea no aparecen en esa lista: si la cátedra subió
clases nuevas, volvé a correr `clases.py listar` sobre el enlace y sumá las que falten. Si hay guías hechas, decí cuáles quedaron desactualizadas y por qué.
