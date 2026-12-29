# Frenos, estado y economía

Armar una base o una guía lleva mucho trabajo. Un freno es un punto donde parás, mostrás lo que vas a hacer y cuánto
es, y el usuario decide. Sirve para no gastar una hora en algo que no era lo que quería, y para que una sesión
interrumpida se pueda retomar sin rehacer nada.

## Los frenos

| | Cuándo | Qué mostrás | Qué decide el usuario |
|---|---|---|---|
| **F0 · Entorno** | Antes de prometer algo que necesita una herramienta que falta | Salida de `chequeo.sh`: qué falta y qué bloquea | Instalarla, seguir sin eso o cambiar el pedido. Nunca instales sin preguntar |
| **F1 · Inventario** | Después de explorar, antes de leer contenido | Qué encontraste por tipo y origen, qué no pudiste clasificar, qué falta, cuántas clases grabadas hay, y cuánto hay que descargar si está en la nube | Corregir la clasificación, sumar o sacar carpetas, pasar el enlace de las clases, autorizar la descarga |
| **F2 · Lectura** | Antes de extraer y transcribir | Tamaño: cuántas fuentes y páginas con texto, cuántas evaluaciones y cuántas son escaneos. Si hay clases grabadas: cuántas horas, cuántas tienen subtítulos y qué habría que bajar | Todo, un recorte (una instancia, los últimos años) o por etapas. Para las clases: el análisis completo de todas (transcripción, cuadros y ficha) o por etapas, y por cuáles empezar |
| **F3 · Plan del documento** | Antes de escribir una guía o una resolución | Si la guía va explicada o como resumen, temario en orden, partes, páginas estimadas por parte, qué evaluaciones entran, qué queda afuera y qué no se pudo verificar | Aprobar o ajustar el temario, la profundidad y el largo |
| **F4 · Muestra** | Con el primer capítulo compilado (la primera guía de una materia, o si cambió el estilo) | El PDF de ese capítulo | Si el nivel, el tono y el formato son los que quiere, antes de escribir el resto |
| **F5 · Revisión** | Después de la primera ronda de revisión | Qué se encontró y se corrigió, qué queda dudoso | Otra ronda, o entregar así |

Cómo frenar bien:

- **Una sola pregunta por freno**, con opciones concretas y una recomendada. Si el entorno tiene una herramienta de
  preguntas con opciones (en Claude Code, `AskUserQuestion`), usala; si no, opciones numeradas en el mensaje.
- **Decí el tamaño en unidades que se entienden**: páginas a leer, exámenes a transcribir, páginas a escribir; y si
  es un trabajo chico, mediano o grande. No inventes cifras de costo.
- **No preguntes lo que ya está respondido** en el mensaje del usuario, en `perfil.md` o en `MATERIA.md`.
- **Entre frenos, trabajá sin interrumpir.** Si aparece una duda puntual que no bloquea, anotala y seguí; juntalas
  para el próximo freno.
- **De corrido**: si el usuario pide que no pares («hacelo de una», «no me preguntes»), o `perfil.md` lo dice, hacé
  solo F0 y F1 y resolvé los demás con la opción recomendada, dejando anotado en `estado.md` qué decidiste.
- Si un freno ya se pasó en otra sesión (figura en `estado.md`), no lo repitas.

## `estado.md`: para poder retomar

Cada materia tiene `estudio/estado.md`. Actualizalo **al terminar cada etapa**, no al final: si la sesión se corta,
lo que no está anotado se pierde.

```markdown
# Estado · <materia>
## En curso
- Guía parcial 1 (guias/parcial1): temario aprobado el 2027-04-01; escritos cap01–cap04 de 9; falta desde cap05.
  Decisiones: versión para pantalla, soluciones al final, sin tope de páginas.
## Hecho
- 2027-03-28 · base: 31 fuentes clasificadas, 24 con texto extraído, 12 evaluaciones transcriptas (banco: 87 preguntas)
- 2027-03-28 · quedó sin transcribir: finales 2019–2021 (escaneos ilegibles)
## Pendiente
- Conseguir la resolución oficial del parcial 1 de 2026
```

Al empezar cualquier tarea sobre una materia, leé `estado.md`. Si hay algo en curso que coincide con el pedido,
ofrecé retomarlo desde donde quedó en lugar de empezar de nuevo.

## Economía

El objetivo es el mismo resultado con el menor trabajo posible. No depende de ningún entorno en particular:

- **Cada cosa se lee una vez.** Las fuentes se extraen a `texto/` y las evaluaciones se transcriben a
  `evaluaciones/`; después se trabaja sobre eso. Si una transcripción quedó bien, no se vuelve a abrir el original.
- **Primero lo mecánico, después el criterio.** Lo que se puede contar, buscar o comparar con un script
  (`explorar.py`, `cobertura.py`, `citas.py`, `desbordes.sh`, páginas casi vacías) no se hace leyendo.
- **Buscá antes de leer.** Para ubicar un tema en las fuentes, `grep` sobre `texto/`; leé solo las páginas que
  aparecen, no la fuente entera.
- **Solo lo que cambió.** En una segunda ronda (de revisión, de actualización de la base) se trabaja únicamente
  sobre lo nuevo o lo modificado.
- **Delegar, si se puede.** Si el entorno permite lanzar subagentes, repartí el trabajo independiente (transcribir
  exámenes, verificar capítulos) con un instructivo común en un archivo y pedidos cortos, cada uno sobre archivos
  distintos y dejando su resultado en un archivo. Si además permite elegir modelo, usá el más económico que alcance
  para lo mecánico (transcribir texto, buscar en las fuentes) y reservá el principal para lo que pide criterio
  (respuestas dudosas, conflictos entre fuentes, cambiar una respuesta). Lo que devuelve un subagente se verifica
  antes de darlo por bueno. Si el entorno no tiene subagentes, hacelo en serie: el resultado es el mismo.
- **Archivos en la nube.** Si `explorar.py` avisa que hay archivos sin descargar, leerlos los baja. Avisá el tamaño
  en F1 y leé solo lo que haga falta.
- **Clases grabadas.** Transcribir y sacar los cuadros es mecánico y barato: se hace con toda la cursada. Leer una
  clase entera y mirar sus cuadros para escribir la ficha es lo caro: se hacen todas, pero en orden (primero las de
  la próxima evaluación y las de repaso) y repartidas entre subagentes.
  Antes de leer, `clases.py pistas` dice dónde se habló del examen. Las horas de transcripción con Whisper se miden
  con la primera clase, no se estiman a ojo.
