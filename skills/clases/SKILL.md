---
name: clases
description: Suma al contexto de una materia las clases grabadas de la cátedra, sean videos o audios de la carpeta, un enlace o una lista entera de YouTube u otro sitio. Transcribe lo que dice el docente con el minuto de cada frase, saca lo que se ve (diapositivas, pizarrón, gráficos, pantalla compartida) y deja una ficha por clase con lo que agrega a lo escrito, como qué dijo que se toma, en qué insistió, los ejemplos y ejercicios que resolvió, las correcciones al material y los avisos. Usala cuando el usuario pase videos, grabaciones o una playlist de la cursada, diga «analizá las clases», «sumá los videos», «qué dijo el profe sobre…», «en qué clase se vio…», o cuando otra skill del plugin necesite lo que se dijo en clase.
---

# Clases grabadas

Lo que el docente dice en clase no está en ningún PDF: qué considera importante, qué toma y qué no, cómo explica lo
difícil, qué errores ve todos los años, qué corrige de sus propias diapositivas. Convertís las grabaciones en
**contexto de la materia**: el texto de lo dicho, para buscar y citar por minuto; las imágenes de lo que se mostró;
y una ficha por clase con lo que esa clase agrega a lo escrito. Las demás skills trabajan sobre eso.

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}` (en los ejemplos, `$P`). Si esa ruta aparece sin resolver, es la carpeta que
está dos niveles arriba de este archivo.

Leé `$P/comun/base.md` (la forma de la base, en qué confiar y cómo se cita) y `$P/comun/frenos.md`. Las clases son
parte de la base de una materia: si la materia todavía no tiene base, lo mejor es armarla primero con la skill
`materia` (`$P/skills/materia/SKILL.md`). Si el usuario solo quiere las clases, alcanza con una **base mínima**: la
materia registrada en `estudio/materias.md`; `fuentes.tsv` con las clases y con el material escrito que esas clases
recorren (sus diapositivas, la práctica que resuelven), ya extraído con `extraer_texto.py`; y un `MATERIA.md` y un
`estado.md` cortos, que digan que la base es mínima y qué falta. Sin el material escrito no se puede saber qué
agrega la clase a lo que ya está.

## Qué queda en la base

```
<base>/fuentes.tsv            una fila por clase: id V05, tipo `clase`, y en `ruta` el archivo o el enlace
<base>/texto/V05.txt          lo que se dijo: un renglón cada 6 a 20 segundos, `[12:34] …`
<base>/clases/indice.md       todas las clases, qué se hizo con cada una y lo que la cátedra dijo de las evaluaciones
<base>/clases/V05.md          la ficha de la clase
<base>/clases/V05/            lo que se vio: cuadros (c-0h12m34.jpg), cuadros.tsv y mosaicos
```

Todo lo mecánico lo hace `$P/scripts/clases.py` (`--help` lista las opciones). El criterio lo ponés vos.

## 0. Entorno
`bash "$P/scripts/chequeo.sh"` dice qué hay. Hace falta `ffmpeg`; para enlaces, `yt-dlp` (el script lo ejecuta solo
con `uv` o `pipx`, sin instalarlo); y Whisper únicamente para las clases que no traen subtítulos (también se ejecuta
solo con `uv`). Si falta algo, freno F0: decilo antes de prometer nada y no instales sin preguntar.

## 1. Encontrar las clases
- **En la carpeta**: `explorar.py` las cuenta en la columna de grabaciones. Pueden ser videos o solo audio.
- **En línea**: preguntá si la cátedra sube las clases y pedí el enlace: de un video, o de la lista entera. También
  valen los enlaces que estén en archivos de la carpeta (un `.url`, un `.txt` con enlaces, el programa). Si no
  podés preguntar (el usuario pidió trabajar de corrido), seguí con lo que hay y dejá la pregunta en «Pendiente» de
  `estado.md`.
- Si son de **otra cursada** o de otro docente, anotalo: cambia cuánto valen (ver «Cuánto confiar»).

```bash
python3 "$P/scripts/clases.py" listar <enlace o carpeta> [...] --tsv <base>/clases/lista.tsv
```
No baja nada: muestra cada clase con su duración, su fecha y si tiene subtítulos (hechos a mano, automáticos o
ninguno), y al final con qué se transcribiría el resto y si hay que bajar un modelo. `lista.tsv` es de trabajo.

- **Subtítulos de un archivo de la carpeta** son un `.vtt` o `.srt` con el mismo nombre al lado de la grabación (lo
  dejan Zoom, Teams y otros grabadores). Si no hay, esa clase va con Whisper.
- **La fecha de la clase**: de un enlace, la de subida, que suele ser la del día o pocos días después. De un
  archivo, la que trae el nombre («(nombre)»). Si el nombre no trae fecha, el script muestra la última modificación
  del archivo («(modif.)»), que puede ser la de una copia o una descarga: no la uses como fecha de la clase sin otro
  dato (el cronograma, lo que se dice en la clase). Si no se sabe, `s/f`.

Si un enlace pide iniciar sesión, el script no entra. No uses las opciones de cookies del navegador salvo que el
usuario lo pida expresamente: usan su sesión. La alternativa simple es que baje los videos a la carpeta.

## 2. Freno: qué clases y hasta dónde
Es el freno **F2** de `frenos.md`, para las clases. Antes de procesar nada, mostrale al usuario cuántas clases son,
cuántas horas, cuántas tienen subtítulos, qué habría que bajar (el modelo de Whisper la primera vez; archivos que
están en la nube) y proponé el alcance. Hay tres niveles, y no todas las clases necesitan los tres:

| Nivel | Qué deja | Qué cuesta |
|---|---|---|
| **1 · Transcripción** | Todo lo dicho, para buscar y citar por minuto | Con subtítulos, segundos por clase. Sin subtítulos, Whisper en esta máquina: medí la primera y decí cuánto falta |
| **2 · Ficha** | Lo que la clase agrega a lo escrito, leído y ordenado | Leer la clase entera: es el trabajo grande, y es por clase |
| **3 · Cuadros** | Lo que se vio y no está en ningún PDF: pizarrón, gráficos, demostraciones | Baja el video a una carpeta temporal y hay que mirar imágenes |

Recomendación por defecto: **transcripción para todas** (deja toda la cursada buscable); **ficha** para las clases
de los temas de la próxima evaluación y para las de repaso o consulta, que son las que más hablan del examen;
**cuadros** solo donde lo que se ve no está ya en la base (clases de pizarrón, prácticas resueltas, demostraciones).
Una sola pregunta, con esa opción como recomendada. Lo que quede afuera se anota en `estado.md` y se puede hacer
después: nada se rehace. Si el usuario ya dijo qué quiere, o pidió trabajar de corrido, no preguntes: hacé lo que
pidió o lo recomendado, y anotá en `estado.md` qué decidiste sin consultar.

Sobre la transcripción, decile la diferencia: los **subtítulos automáticos** son inmediatos, pero vienen sin
puntuación y se equivocan en los términos técnicos; **Whisper** tarda (se mide) y sale mucho mejor. Para buscar
alcanzan los automáticos; para una clase que va a tener ficha, si salieron malos conviene rehacerla con
`--origen whisper --rehacer`.

## 3. Registrar y transcribir
Una fila por clase en `fuentes.tsv` (columnas en `base.md`): `id` con `V` y el número de la clase en el orden de la
cursada (`V05`; si teóricas y prácticas se numeran aparte, `VT05` y `VP03`), `ruta` con el enlace o la ruta del
archivo, `tipo` `clase`, `origen` y `nivel` según quién la da, `anio`, `instancia` si es un repaso para una
evaluación, y en `nota` el título, la fecha de la clase y el docente si se saben. `tam` y `mtime` van vacíos en un
enlace. Dos filas de ejemplo (las columnas van separadas por tabulaciones):

```
id   ruta                                      tipo   origen   nivel  anio  instancia  texto  desfase  tam       mtime       nota
V05  RyC/grabaciones/Clase 5 (2026-04-14).mp4  clase  catedra  1      2026             no              48291920  1798413190  Clase 5: Control de congestión · teórica · 2026-04-14
V06  https://youtu.be/XXXXXXXXXXX              clase  catedra  1      2026  parcial1   no                                    Clase 6: Repaso para el parcial 1 · subida el 2026-04-21
```

```bash
python3 "$P/scripts/clases.py" transcribir --lote <base> --raiz <raíz> --origen subs       # primero lo que es gratis
python3 "$P/scripts/clases.py" transcribir --lote <base> --raiz <raíz> --solo V05 \
        --vocabulario "términos, siglas y apellidos de la materia"                          # una con Whisper, para medir
python3 "$P/scripts/clases.py" transcribir --lote <base> --raiz <raíz>                      # el resto
```
Saltea las que ya tienen texto. Pasale en `--vocabulario` los términos propios de la materia (salen del programa y
de las teorías): ayuda a que los escriba bien, sobre todo al principio de cada clase. Después de la primera clase
con Whisper el script informa cuántos minutos lleva una hora de clase en esta máquina: con eso se le dice al usuario
cuánto falta, sin inventar cifras. Si son muchas horas, o una sola clase larga en una máquina lenta, lanzalo en
segundo plano. La primera vez tarda más: además del modelo, se bajan los paquetes de Whisper (varios cientos de MB,
quedan en la caché de `uv`). Si todas las clases son archivos sin subtítulos al lado, el primer comando no hace
nada: salteálo.

Anotá `si` en la columna `texto` y, en `nota`, de dónde salió la transcripción. Si el script avisa «muy poco texto»
o que los subtítulos están en otro idioma, mirá esa clase antes de darla por buena.

## 4. Pistas antes de leer
```bash
python3 "$P/scripts/clases.py" pistas <base> [--solo V05,V06] [--patron "expresión propia"]
```
Lista, de todas las transcripciones, los renglones donde se habla de la evaluación, de lo que se toma, de lo
importante, de errores del material y de avisos, cada uno con su clase y su minuto. Sirve para dos cosas: armar
rápido qué dijo la cátedra sobre las evaluaciones a lo largo de toda la cursada, y decidir qué clases merecen ficha.
Son pistas: confirmá cada una leyendo el tramo, y no supongas que una clase sin pistas no dijo nada importante.

## 5. Cuadros, cuando hacen falta
```bash
python3 "$P/scripts/clases.py" cuadros --lote <base> --raiz <raíz> --solo V05,V07
```
Deja un cuadro por cada cambio grande de lo que se ve, tomado justo antes del cambio, que es el **estado más
completo** de ese tramo (la diapositiva con todos sus puntos, el pizarrón con todo lo escrito), y mosaicos de doce
con el minuto sobre cada cuadro. Es una aproximación: una diapositiva que se arma de a poco puede dejar dos cuadros
(vale el último), y varios renglones seguidos de pizarrón pueden quedar en uno solo. No cuentes diapositivas por
la cantidad de cuadros.

- **Mirá primero los mosaicos**. Abrí en grande solo los cuadros que importan: el pizarrón de un ejercicio, un
  gráfico, una diapositiva que no está en ningún PDF.
- **Si son las diapositivas de un PDF que ya está en la base**, no las transcribas de nuevo: anotá en la ficha qué
  fuente y qué diapositivas recorre la clase. Para reconocerlas alcanza con comparar el título y el texto que se
  lee en el mosaico con `texto/<id>.txt` de esa fuente, que ya tiene una marca por página: no hace falta volver a
  abrir el PDF. Interesa lo que **no** está en el PDF: anotaciones a mano encima, pizarrón, gráficos dibujados en el
  momento, código o programas en vivo.
- `cuadros.tsv` dice desde y hasta qué minuto estuvo cada cuadro en pantalla: cruzalo con la transcripción para
  saber qué se dijo mientras se veía eso.
- Si la clase es una **filmación** (alguien frente a un pizarrón), el script no puede seguir cambios y saca un
  cuadro por minuto: sirve solo si el pizarrón se lee. `--alto 1080` baja más resolución; `--exacto` no pierde
  cambios rápidos (tarda más); `--max` limita la cantidad.

## 6. La ficha de cada clase
`clases/<id>.md`. Se escribe leyendo **la transcripción entera** (no solo las pistas) y los cuadros si los hay. La
regla central: **la ficha no resume la clase; registra lo que la clase agrega a lo escrito** y dónde está cada cosa.
Lo que ya dice la diapositiva se referencia, no se copia.

```markdown
# V05 · Clase 5: Control de congestión en TCP
- fuente: V05 · fecha de la clase: 2026-04-14 · docente: (si se sabe) · duración: 1:32:10
- tipo: teórica | práctica | consulta | repaso para el parcial 1
- transcripción: subtítulos automáticos, calidad regular (términos técnicos mal) · cuadros: 48 (12 abiertos en grande)
- recorre: T05 (diapositivas 1 a 34) · práctica 3 (ejercicios 2 y 4)

## Recorrido
| Minuto | Tema | En pantalla | Qué agrega a lo escrito |
|---|---|---|---|
| 0:00–8:30 | Repaso de control de flujo | T04 · 30–33 | Nada nuevo |
| 8:30–25:10 | Arranque lento | T05 · 3–9 | Ejemplo numérico que no está en la diapositiva [V05 · 14:20] |

## Lo que dijo sobre la evaluación
- [V05 · 41:05] «esta diferencia es pregunta fija de parcial»: control de flujo contra control de congestión.

## En qué insistió y qué errores marcó
## Ejemplos y ejercicios resueltos en clase
## Correcciones al material escrito
## Avisos de la cursada
## Preguntas de alumnos que aclaran algo
## Figuras que conviene reutilizar
## Dudas de transcripción
```

Cómo llenarla:

- **Cada dato con su minuto**, `[V05 · 12:34]`, el del renglón de la transcripción donde empieza.
- **Textual y entre comillas** lo que se dijo sobre la evaluación, cuando la transcripción es clara. Es lo que más
  pesa y lo que más conviene no parafrasear. Si la frase salió rara o ambigua, no la cites: contá lo que se
  entiende y mandala a «Dudas de transcripción».
- **Los ejemplos y los ejercicios resueltos, completos**: enunciado, desarrollo paso a paso (lo escrito en el
  pizarrón más lo dicho) y resultado. Si el ejercicio es de una práctica o de una evaluación de la base, decí cuál:
  es la resolución de la cátedra. Si no es de ninguna, queda en la ficha y se lo referencia desde su tema en
  `MATERIA.md`.
- **Correcciones al material**: cuando el docente dice que una diapositiva, un apunte o una guía está mal, anotá
  qué fuente y página, qué dice y qué corresponde.
- **Corregí en la ficha los términos mal transcriptos**, con el vocabulario del material escrito («modelo o sea» es
  «modelo OSI»). El archivo de la transcripción no se toca.
- **Verificar es comparar con algo escrito**: vos no escuchás el audio, leés lo que entendió un programa. Números,
  fechas, fórmulas y nombres se comparan con el cuadro de ese minuto o con el material. Lo que no tiene respaldo
  escrito va marcado «según la transcripción», y si importa (una fecha, qué entra) se lo decís al usuario para que
  lo escuche: con el minuto lo encuentra en segundos.
- **La transcripción no dice quién habla.** Una pregunta de un alumno no es la cátedra: se nota por el contexto. Si
  no queda claro quién lo dijo, no lo atribuyas al docente.
- **Los avisos tienen fecha de vencimiento**: fechas de parcial, entregas y cambios valen para esa cursada. Los que
  ya pasaron se anotan igual, marcados como vencidos: en `MATERIA.md` van como antecedente de cómo fue esa cursada
  (cuándo se tomó, hasta qué tema entró), no como agenda.
- Lo que no se entendió va a «Dudas de transcripción», con el minuto, para que el usuario lo escuche si importa.

## 7. Llevarlo a la base
Lo que queda solo en una ficha se usa poco. Al terminar las fichas de una tanda:

- **`clases/indice.md`**: una tabla con todas las clases (id, fecha, título, temas, qué fuente recorre, y qué tiene:
  transcripción, ficha, cuadros), y debajo, en orden de fecha, **lo que la cátedra dijo sobre las evaluaciones** y
  las **correcciones al material**, cada línea con su cita.
- **`MATERIA.md`**: en «Cómo se evalúa», lo dicho en clase es evidencia, con su fecha y su confianza; en «Temas»,
  sumá las clases a «dónde está» y marcá los temas en los que se insistió; en «Cómo corrige y qué pide esta
  cátedra», los errores que el docente dijo que descuenta; en «Huecos», las clases que faltan o no se pudieron
  transcribir.
- **Evaluaciones y prácticas**: si una clase resolvió una pregunta de una evaluación transcripta, agregá esa
  resolución a `evaluaciones/<examen>.md` con origen `catedra` y la cita al minuto, y actualizá `resuelto_por` en
  `banco.tsv`. Lo mismo con los ejercicios de práctica: anotalo en la `nota` de la fuente de esa práctica.
- **`estado.md`**: qué clases tienen cada nivel y cuáles quedaron pendientes.

## 8. Cerrar
Contale al usuario, corto: cuántas clases quedaron con transcripción, ficha y cuadros; **lo que la cátedra dijo
sobre las evaluaciones** (es lo primero que quiere saber); las correcciones al material; qué no se pudo procesar o
no se entendió; y qué queda pendiente. Si hay una guía hecha, decí qué habría que sumarle.

## Cuánto confiar en una clase
- **Lo que dice el docente de la cátedra es nivel 1**, igual que sus diapositivas, y para qué se toma y cómo se
  corrige es la mejor evidencia que hay. Pero llega por una **transcripción automática**: el contenido es de la
  cátedra, la letra no. Antes de citar textual, o de usar un número, una fecha o un término, se verifica.
- **Entre lo dicho y lo escrito**: si el docente corrige el material, vale la corrección. Si no la presenta como
  corrección y contradice a la diapositiva, es un conflicto entre fuentes: se muestran las dos y se recomienda.
- **Lo dicho sobre la evaluación vale para esa cursada.** Sobre qué entra, lo dicho este año pesa más que un parcial
  viejo; lo dicho en una grabación de otro año pesa menos que el programa de este. Siempre con la fecha.
- **Un ejercicio resuelto en clase es una resolución de la cátedra** (etiqueta `catedra`), con cita al minuto. Si
  del pizarrón no se pudo leer todo, se dice qué parte está reconstruida.
- **Clases de otra cátedra, de un canal cualquiera o de un compañero** no son la cátedra: `origen` `externo` o
  `companero`, y se usan como la bibliografía o los apuntes, nunca como «lo que se toma».

## Privacidad
Las grabaciones son de la cátedra y quedan en la máquina del usuario: no las subas ni las compartas. En una guía van
recortes de la diapositiva o del pizarrón, no caras ni nombres de docentes o de compañeros.

## Economía
- **Lo mecánico es barato; leer es lo caro.** Transcribir toda la cursada cuesta poco y deja todo buscable. Las
  fichas se hacen donde rinden.
- **Para contestar algo puntual no leas una clase entera**: `grep` en `texto/` y leé el tramo.
- **Las fichas se pueden repartir**: una clase por subagente, con este archivo y `base.md` como instructivo, cada
  uno dejando su ficha. Lo que devuelven se revisa: sobre todo las citas textuales y lo que dicen de la evaluación.
- **El video bajado se borra solo** al terminar; quedan los cuadros, que ocupan poco. Los modelos de Whisper quedan
  en la caché de Hugging Face (el script dice dónde) y se pueden borrar cuando no hagan falta.

No muevas ni renombres las grabaciones del usuario, ni hagas commit, salvo que lo pida.
