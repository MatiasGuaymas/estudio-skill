---
name: clases
description: Suma al contexto de una materia las clases grabadas de la cátedra, sean videos o audios de la carpeta, un enlace o una lista entera de YouTube u otro sitio. Analiza cada clase completa: transcribe lo que dice el docente con el minuto de cada frase, saca lo que se ve (diapositivas, pizarrón, gráficos, pantalla compartida) y deja una ficha por clase que cruza, tramo por tramo, lo que se dijo con lo que se veía en ese momento, y marca lo que agrega a lo escrito, como qué dijo que se toma, en qué insistió, los ejemplos y ejercicios que resolvió, las correcciones al material y los avisos. Usala cuando el usuario pase videos, grabaciones o una playlist de la cursada, diga «analizá las clases», «sumá los videos», «qué dijo el profe sobre…», «en qué clase se vio…», o cuando otra skill del plugin necesite lo que se dijo en clase.
---

# Clases grabadas

Lo que el docente dice en clase no está en ningún PDF: qué considera importante, qué toma y qué no, cómo explica lo
difícil, qué errores ve todos los años, qué corrige de sus propias diapositivas. Convertís las grabaciones en
**contexto de la materia**: el texto de lo dicho, para buscar y citar por minuto; las imágenes de lo que se mostró;
y una ficha por clase que junta las dos cosas. Las demás skills trabajan sobre eso.

**La intención es analizar la clase completa**: lo que se dijo y lo que se veía mientras se decía. Una explicación
se entiende a medias sin la diapositiva, el pizarrón, la consola o el gráfico que el docente tenía adelante; y un
cuadro suelto no dice qué se explicó sobre él. Por eso el análisis de una clase tiene tres pasos que van juntos
(transcribir, sacar los cuadros, escribir la ficha cruzando los dos) y no se da por analizada hasta tener la ficha.

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}` (en los ejemplos, `$P`). Si esa ruta aparece sin resolver, es la carpeta que
está dos niveles arriba de este archivo. La referencia propia de esta skill está en
`${CLAUDE_SKILL_DIR}/references/ficha.md`.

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
<base>/clases/V05/            lo que se vio: cuadros (c-0h12m34.jpg), cuadros.tsv y mosaicos
<base>/clases/V05.md          la ficha de la clase: lo dicho cruzado con lo visto, tramo por tramo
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

## 2. Freno: qué clases y en qué orden
Es el freno **F2** de `frenos.md`, para las clases. Antes de procesar nada, mostrale al usuario cuántas clases son,
cuántas horas, cuántas tienen subtítulos, qué habría que bajar (el modelo de Whisper la primera vez; archivos que
están en la nube) y proponé el alcance. El análisis de una clase son tres pasos:

| Paso | Qué deja | Qué cuesta |
|---|---|---|
| **1 · Transcripción** | Todo lo dicho, para buscar y citar por minuto | Con subtítulos, segundos por clase. Sin subtítulos, Whisper en esta máquina: medí la primera y decí cuánto falta |
| **2 · Cuadros** | Lo que se vio en cada tramo: diapositivas, pizarrón, consola, gráficos, demostraciones | Baja el video a una carpeta temporal, lo recorre y lo borra: medí el primero |
| **3 · Ficha** | Lo dicho cruzado con lo visto, tramo por tramo, y lo que la clase agrega a lo escrito | Leer la clase entera y mirar sus cuadros: es el trabajo grande, y es por clase |

Recomendación por defecto: **el análisis completo de todas las clases**. Lo que se elige no es si una clase lleva
ficha, sino **el orden**: los pasos 1 y 2 son mecánicos y se hacen de entrada para todas; las fichas, si son muchas
horas, van por etapas, empezando por los temas de la próxima evaluación y por las clases de repaso o consulta, que
son las que más hablan del examen. Los recortes son para cuando el usuario los pide o el tamaño lo obliga:

- **Solo transcripción** deja la cursada buscable, pero no cuenta como analizada: en `clases/indice.md` y en
  `estado.md` esas clases figuran como pendientes.
- **Una clase que es solo audio** no tiene cuadros: su ficha se escribe igual, y dice que no hay imagen.
- **Si los cuadros de una clase no se pudieron sacar** (el enlace falla, pide sesión), la ficha se escribe con la
  transcripción y lo dice arriba: lo que se nombra y no se ve queda marcado «según la transcripción».

Una sola pregunta, con el análisis completo como opción recomendada y el costo medido o estimado de cada paso. Lo
que quede afuera se anota en `estado.md` y se puede hacer después: nada se rehace. Si el usuario ya dijo qué quiere,
o pidió trabajar de corrido, no preguntes: hacé lo que pidió o lo recomendado, y anotá en `estado.md` qué decidiste
sin consultar.

Sobre la transcripción, decile la diferencia: los **subtítulos automáticos** son inmediatos, pero pueden venir sin
puntuación y con los términos técnicos mal; **Whisper** tarda (se mide) y sale mucho mejor. La ficha se escribe
desde la transcripción, así que su calidad importa: antes de seguir, abrí dos o tres transcripciones hechas con
subtítulos automáticos. Si no tienen puntos ni comas, o los términos de la materia salen irreconocibles, rehacelas
con `--origen whisper --rehacer` antes de escribir fichas.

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
rápido qué dijo la cátedra sobre las evaluaciones a lo largo de toda la cursada, y decidir por qué clases empezar
las fichas.
Son pistas: confirmá cada una leyendo el tramo, y no supongas que una clase sin pistas no dijo nada importante.

## 5. Cuadros: lo que se vio
```bash
python3 "$P/scripts/clases.py" cuadros --lote <base> --raiz <raíz> [--solo V05,V07]
```
Se sacan de **todas las clases que tienen video**, no solo de las de pizarrón: aunque la clase recorra un PDF que
ya está en la base, los cuadros dicen qué diapositiva estaba en pantalla en cada minuto, y eso es lo que permite
cruzar lo dicho con lo visto. Saltea las que ya los tienen. Si son muchas, lanzalo en segundo plano; si algún
enlace falla, volvé a correrlo: retoma las que faltan.

Deja un cuadro por cada cambio grande de lo que se ve, tomado justo antes del cambio, que es el **estado más
completo** de ese tramo (la diapositiva con todos sus puntos, el pizarrón con todo lo escrito), y mosaicos de doce
con el minuto sobre cada cuadro. Es una aproximación: una diapositiva que se arma de a poco puede dejar dos cuadros
(vale el último), y varios renglones seguidos de pizarrón pueden quedar en uno solo. No cuentes diapositivas por
la cantidad de cuadros.

- **Mirá todos los mosaicos de la clase**. Abrí en grande los cuadros donde haya que leer algo: el pizarrón de un
  ejercicio, un comando y su salida, una captura, un gráfico, una tabla, una diapositiva que no está en ningún PDF.
- **Si son las diapositivas de un PDF que ya está en la base**, no las transcribas de nuevo: anotá en la ficha qué
  fuente y qué diapositivas recorre la clase. Para reconocerlas alcanza con comparar el título y el texto que se
  lee en el mosaico con `texto/<id>.txt` de esa fuente, que ya tiene una marca por página: no hace falta volver a
  abrir el PDF. Interesa lo que **no** está en el PDF: anotaciones a mano encima, pizarrón, gráficos dibujados en el
  momento, código o programas en vivo.
- `cuadros.tsv` dice desde y hasta qué minuto estuvo cada cuadro en pantalla: cruzalo con la transcripción para
  saber qué se dijo mientras se veía eso. Ese cruce es el esqueleto de la ficha.
- Si la clase es una **filmación** (alguien frente a un pizarrón), el script no puede seguir cambios y saca un
  cuadro por minuto: sirve solo si el pizarrón se lee. `--alto 1080` baja más resolución; `--exacto` no pierde
  cambios rápidos (tarda más); `--max` limita la cantidad.

## 6. La ficha de cada clase
`clases/<id>.md`. Se escribe leyendo **la transcripción entera** (no solo las pistas) y mirando **los cuadros**. La
regla central: **la ficha registra, tramo por tramo, lo que se dijo junto con lo que se veía en ese momento, y marca
lo que la clase agrega a lo escrito.** Tiene que poder estudiarse desde ahí sin volver a ver el video, y cada dato
tiene que poder encontrarse en el video por su minuto. El texto de una diapositiva que ya está en la base no se
copia: se dice qué fuente y qué página es; lo que se cuenta es la explicación.

```markdown
# V05 · Clase 5: Control de congestión en TCP
- fuente: V05 · fecha de la clase: 2026-04-14 · docente: (si se sabe) · duración: 1:32:10
- tipo: teórica | práctica | consulta | repaso para el parcial 1
- transcripción: Whisper, calidad buena | subtítulos automáticos, regular (qué falla) · cuadros: 48 (12 abiertos en grande)
- recorre: T05 (diapositivas 1 a 34) · práctica 3 (ejercicios 2 y 4)

## Recorrido
| Minuto | Tema | En pantalla | Qué se dijo |
|---|---|---|---|
| 0:00–8:30 | Repaso de control de flujo | T04 · p. 30–33 (`c-0h08m28.jpg`) | El receptor avisa cuánto lugar le queda en el buffer y el emisor no manda más que eso. Lo distingue de congestión: acá el que se protege es el receptor, no la red |
| 8:30–25:10 | Arranque lento | T05 · p. 3–9 (`c-0h14m18.jpg`, `c-0h25m06.jpg`) | La ventana de congestión arranca en un segmento y se duplica en cada ronda hasta llegar al umbral. Hace la cuenta con umbral 8: 1, 2, 4, 8 y de ahí de a uno |

## Qué agrega a lo escrito
- [V05 · 14:20] Ejemplo numérico que no está en la diapositiva: con umbral 8, las rondas 1, 2, 4, 8, 9, 10.

## Ejemplos y ejercicios resueltos en clase
### Evolución de la ventana con una pérdida [V05 · 31:10–44:50]
(enunciado, desarrollo paso a paso con lo escrito en pantalla más lo dicho, y resultado)

## Lo que dijo sobre la evaluación
- [V05 · 41:05] «esta diferencia es pregunta fija de parcial»: control de flujo contra control de congestión.

## En qué insistió y qué errores marcó
## Correcciones al material escrito
## Avisos de la cursada
## Preguntas de alumnos que aclaran algo
## Figuras que conviene reutilizar
## Dudas de transcripción
```

Cómo llenarla (el detalle, y el instructivo para repartirlas, en `references/ficha.md`):

- **«Recorrido» es el centro.** Una fila cada vez que cambia lo que se ve o el tema. «En pantalla» dice qué se
  veía (la página de la fuente si es una diapositiva de la base, o qué es: pizarrón, consola, captura, gráfico) y
  con qué archivo de cuadro. «Qué se dijo» cuenta la explicación con su contenido: definiciones, razones, valores,
  pasos, comparaciones. No alcanza con nombrar el tema.
- **«Qué agrega a lo escrito»** junta lo que no está en el material o lo precisa: ejemplos, analogías,
  aclaraciones, casos límite, criterios prácticos, advertencias.
- **«Lo que dijo sobre la evaluación» va siempre**; si no dijo nada, «Nada». Las demás secciones se omiten si
  quedan vacías.
- **Cada dato con su minuto**, `[V05 · 12:34]`, el del renglón de la transcripción donde empieza.
- **Textual y entre comillas** lo que se dijo sobre la evaluación, cuando la transcripción es clara. Es lo que más
  pesa y lo que más conviene no parafrasear. Si la frase salió rara o ambigua, no la cites: contá lo que se
  entiende y mandala a «Dudas de transcripción».
- **Los ejemplos y los ejercicios resueltos, completos**: enunciado, desarrollo paso a paso (lo escrito en el
  pizarrón o en la pantalla más lo dicho) y resultado. Los comandos y sus salidas, tal como se leen en el cuadro.
  Si el ejercicio es de una práctica o de una evaluación de la base, decí cuál: es la resolución de la cátedra. Si
  no es de ninguna, queda en la ficha y se lo referencia desde su tema en `MATERIA.md`.
- **Correcciones al material**: cuando el docente dice que una diapositiva, un apunte o una guía está mal, anotá
  qué fuente y página, qué dice y qué corresponde.
- **Corregí en la ficha los términos mal transcriptos**, con el vocabulario del material escrito («modelo o sea» es
  «modelo OSI»). El archivo de la transcripción no se toca.
- **Verificar es comparar con algo escrito**: vos no escuchás el audio, leés lo que entendió un programa. Números,
  fechas, fórmulas, comandos y nombres se comparan con el cuadro de ese minuto o con el material; **si el cuadro y
  la transcripción no coinciden, vale el cuadro**. Lo que no tiene respaldo escrito va marcado «según la
  transcripción», y si importa (una fecha, qué entra) se lo decís al usuario para que lo escuche: con el minuto lo
  encuentra en segundos.
- **No completes con lo que sabés del tema.** La ficha registra lo que dijo y mostró la cátedra. Si algo que se
  dijo parece un error, no lo corrijas en silencio: va a «Dudas de transcripción» con lo que dice el material.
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
- **`estado.md`**: qué clases quedaron analizadas (transcripción, cuadros y ficha) y a cuáles les falta qué.

## 8. Cerrar
Contale al usuario, corto: cuántas clases quedaron analizadas y a cuántas les falta algún paso; **lo que la cátedra dijo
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
- **Lo mecánico es barato; leer es lo caro.** Transcribir y sacar cuadros de toda la cursada cuesta poco. La ficha
  es la parte cara, y es la que convierte la grabación en contexto: no se saltea, se ordena. Primero las clases de
  la próxima evaluación y las de repaso.
- **Para contestar algo puntual no leas una clase entera**: si tiene ficha, la ficha; si no, `grep` en `texto/` y
  leé el tramo.
- **Las fichas se reparten**: una clase larga por subagente, o una serie de videos cortos del mismo tema, con
  `references/ficha.md` como instructivo y cada uno dejando sus fichas. Hacé primero **una de prueba**, revisala
  contra la transcripción y los cuadros, corregí el instructivo si hace falta y recién ahí largá el resto. Para
  este trabajo alcanza un modelo intermedio; reservá el principal para revisar.
- **Lo que devuelven se revisa**: que cada cita tenga un renglón de la transcripción en ese minuto, que los
  cuadros nombrados existan, que lo que está entre comillas esté tal cual en la transcripción, y sobre todo lo que
  dicen de la evaluación, que se lee siempre en el tramo original antes de llevarlo a `MATERIA.md`.
- **El video bajado se borra solo** al terminar; quedan los cuadros, que ocupan poco. Los modelos de Whisper quedan
  en la caché de Hugging Face (el script dice dónde) y se pueden borrar cuando no hagan falta.

No muevas ni renombres las grabaciones del usuario, ni hagas commit, salvo que lo pida.
