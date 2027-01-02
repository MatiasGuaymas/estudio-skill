# Cómo escribir el contenido de una guía

La guía tiene dos trabajos que no se reemplazan entre sí: **enseñar** (lectura para entender, o para repasar) y
**entrenar** (práctica con lo que esa cátedra tomó). Las dos cosas salen del mismo material.

**Explicada o resumen: se define antes de escribir** (paso 2 de la skill) y vale para toda la teoría, salvo los
temas que el usuario pida distinto.

- **Explicada**, para quien arranca de cero: no vio el tema, no tiene al docente al lado y va a aprender de lo que
  diga la página. Cada idea se construye: para qué existe, cómo funciona y por qué, un caso concreto seguido paso
  por paso, y recién entonces la definición formal y el método. Ante la duda entre explicar de más o de menos,
  explicá de más.
- **Resumen**, para quien ya estudió y quiere repasar: va lo que hay que saber y se saca el camino para llegar.
  Ante la duda entre dejar o sacar una explicación, sacala; lo que no se saca nunca es algo que se toma.

El error es el mismo en las dos direcciones: darle a uno lo que necesita el otro. Frases sueltas, definiciones
encadenadas y «se aplica la fórmula» no le enseñan nada a quien arranca de cero; veinte páginas de desarrollo le
hacen perder el tiempo a quien ya sabe. Qué cambia en cada parte: «Explicada o resumen», en la sección 4.

**Directo al contenido.** La guía no habla de sí misma: nada de párrafos que cuentan qué trae una sección, cómo
usarla, cómo está hecha o qué viene después («en este capítulo veremos…», «resolvé primero y mirá la solución
después», «los enunciados son textuales», «cada solución dice quién la resolvió», «como se vio antes»). El título,
el rótulo del recuadro y el origen de cada solución ya lo dicen. Después de un título viene el contenido: la parte de
evaluaciones empieza con el primer examen, la de soluciones con la primera solución.

## 1. Antes de escribir: mirar las evaluaciones
Las evaluaciones anteriores deciden cuánto lugar lleva cada tema y cómo se explica. Trabajá sobre `banco.tsv` y las
transcripciones de `evaluaciones/`, no sobre los originales.

- **Frecuencia por tema en esta instancia**: cuántas veces se tomó cada uno. Es la base del reparto de páginas.
- **Cómo se pregunta cada tema**: qué tipo de consigna (definir, comparar, calcular, programar, demostrar), con qué
  variantes, y qué se repite casi igual.
- **Qué se corrige**: de las evaluaciones corregidas, qué se descontó y por qué. Es la mejor pista de lo que la
  cátedra exige, y va a la guía («en el parcial de mayo de 2024 se descontó por no justificar»).
- **Qué se dijo en clase**, si hay clases grabadas: `clases/indice.md` junta lo que el docente dijo sobre las
  evaluaciones y las correcciones al material; las fichas de los temas de esta guía dicen en qué insistió y qué
  ejemplos y ejercicios resolvió.
- **Temas flojos del alumno**, si `progreso.md` tiene algo.

Si un tema entra en el temario pero nunca se tomó, se explica igual, más breve, y se dice que no hay antecedentes.

## 2. Repartir el lugar
No hay un largo fijo. Proponé un reparto en el freno F3 con este criterio y dejá que el usuario lo ajuste:

- Más páginas a lo que **más se toma** y a lo que **más cuesta** (conceptos abstractos, mecanismos con varios pasos,
  pares que se confunden, lo que el alumno tiene flojo).
- En una guía explicada, la teoría va completa y con todos los pasos: si el usuario parte de cero, recortar
  explicación no ahorra nada. El largo sale de lo que hace falta para que se entienda, no de un tope.
- En un resumen, el largo de cada tema sale de cuánto se toma: de una a tres páginas los que se toman siempre, unas
  líneas los que nunca se tomaron. No se saca ningún tema del temario.
- Si hay tope de páginas y no entra todo: primero se compacta el formato (tablas, dos columnas, letra más chica en
  enunciados), después se abrevian los temas menos tomados, y **nunca** se sacan evaluaciones resueltas, ejemplos de
  la cátedra ni diagramas de los temas difíciles. Si ni así entra, decilo y que el usuario elija.

## 3. Primera parte: el examen
Corta y concreta, con evidencia:

- Formato, duración, puntaje y cómo se aprueba, qué entra, qué material se puede usar. Cada dato con su fuente
  (`\ev{…}{}` o `\fte{…}{…}`) y, si la confianza es baja, dicho así.
- **Lo que dijo el docente sobre esta evaluación**, textual cuando la transcripción es clara, con la clase, la
  fecha y el minuto (`\fte{V05}{41:05}`). Si es de otra cursada, dicho así.
- Qué temas pesan más (una tabla o un gráfico de barras en grises con las apariciones).
- Cómo encararlo **según el formato** (ver `formatos.md`): tiempo por ejercicio en un práctico, qué no puede faltar
  en un desarrollo, cuándo arriesgar si resta, cómo abrir un oral. Solo las tácticas que el formato justifica.

## 4. Teoría, tema por tema
Orden: el de la materia cuando un tema necesita al anterior; si no, del más tomado al menos tomado. Cada tema, en
una guía explicada (en un resumen quedan los mismos elementos, achicados como dice «Explicada o resumen»):

1. **Para qué existe**: qué problema resuelve, en dos o tres oraciones, antes de cualquier definición. Si usa algo de
   otra materia o de un tema anterior, recordalo en una línea. El título nombra el tema («Qué problema resuelve
   DNS»), sin rótulos sobre el nivel de la guía como «De cero: …».
2. **Definiciones** en caja `defi`, casi textuales de la fuente principal de la cátedra, con cita. El vocabulario y
   la notación son los de la cátedra, aunque el libro use otros.
3. **Explicación**: cómo funciona, por qué, cómo se relaciona con lo demás. Prosa clara, no listas de frases
   sueltas. Ver «Explicar de verdad», abajo.
4. **Ejemplos de la cátedra, textuales** (ver abajo), y un ejemplo propio si ayuda, marcado como propio en el
   rótulo («Ejemplo propio»), sin una frase que lo explique.
5. **Método paso a paso** cuando el tema se toma como ejercicio: los pasos numerados, cada uno con su porqué, y un
   ejercicio resuelto de punta a punta, sin saltear cuentas.
6. **Diagramas** (ver abajo).
7. **Caja `trampa`** con los errores típicos y las confusiones, citando la evaluación donde aparecieron o la clase
   donde el docente los marcó.
8. **Cómo se toma**: una línea con las preguntas del banco sobre el tema (`\ev{…}{…}`), para ir a practicarlas.
9. **Caja `autoeval`**: tres a cinco preguntas para contestar sin mirar. Las respuestas van al final de la guía.

Si dos fuentes de verdad no coinciden, caja `nota` «Diferencia entre fuentes»: qué dice cada una, con cita, y qué
conviene responder.

### Explicada o resumen
| Parte | Explicada | Resumen |
|---|---|---|
| Arranque de cada tema | Qué problema resuelve, antes de cualquier definición | La definición, directo |
| Definiciones | Caja `defi`, casi textual y citada | Igual |
| Explicación | Prosa, con los porqués y todos los pasos | Lo justo para unir las definiciones: una o dos oraciones, una tabla |
| Ejemplos de la cátedra | Todos, enteros | El que se toma o el que mejor muestra el tema, entero; los demás no van |
| Método | Pasos numerados con su porqué y un ejercicio resuelto de punta a punta | Pasos numerados y un ejercicio tipo resuelto, compacto, con sus cuentas |
| Diagramas | Donde el tema cuesta, a veces dos | El que resume el tema |
| `trampa`, cómo se toma, `autoeval` | Sí | Sí: es lo que más rinde al repasar |
| Evaluaciones anteriores | Todas, con solución | Todas, con solución |
| Soluciones | Paso a paso, con el porqué de cada decisión | Los pasos y las cuentas; el porqué, donde está la trampa |

Lo demás vale igual para las dos: lo de la cátedra manda, nada sin fuente, el vocabulario de la cátedra, directo al
contenido y las reglas de maqueta. Un tema flojo en `progreso.md`, o que el usuario pida, va explicado aunque el
resto sea resumen.

### Explicar de verdad
Vale para una guía explicada. Probá cada explicación contra un lector que nunca vio el tema:

- **Antes del cómo, el para qué**: qué problema había y qué pasaría sin esto. Una comparación con algo conocido
  ayuda a entrar; después se la deja y se usan los términos de la cátedra.
- **De a una idea por vez**, en el orden en que se necesitan. Cada término nuevo se explica la primera vez que
  aparece; nada se da por sabido porque «es de otra materia» sin recordarlo en una línea.
- **Un caso concreto antes de la regla general**: con números, nombres y un dibujo. Primero se ve funcionar; la
  fórmula o la definición llega después y ya se entiende de dónde sale.
- **Los porqués, escritos**: por qué se resta 2, por qué se empieza por la red más grande, por qué ese campo y no
  otro. Un paso sin porqué se memoriza y se olvida.
- **Ningún salto**: en un desarrollo van todas las cuentas intermedias. «Se obtiene» sin mostrar cómo es un salto.
- **La duda que va a aparecer**, contestada ahí: «¿y si…?», «¿por qué no…?». Las de los alumnos en las clases
  grabadas son la mejor lista.
- **Después de explicar, comprobar**: un ejemplo más, distinto, o una pregunta corta, antes de pasar a lo siguiente.

No se alarga con relleno: no repitas lo mismo con otras palabras ni agregues introducciones. Se alarga con pasos,
casos y porqués.

### Resumir de verdad
Vale para un resumen, que no es la versión explicada hecha con menos ganas. Probalo contra alguien que ya estudió y
abre la guía la semana del examen:

- **Entra todo lo que se toma**: se saca desarrollo, no contenido. Si una pregunta del banco no se puede contestar
  con lo que quedó, falta algo.
- **Preciso**: las definiciones y las condiciones, con las palabras de la cátedra y completas. Una definición que
  perdió una condición al acortarla no es un resumen, es un error.
- **Formas que se leen rápido**: tablas de comparación, pasos numerados, un diagrama por tema, listas cortas. Prosa,
  solo la que hace falta para unir.
- **Cada método, con sus cuentas**: el ejercicio tipo resuelto una vez, compacto y sin saltear cuentas. Quien repasa
  necesita volver a ver el procedimiento, no que se lo justifiquen de nuevo.
- **Primero lo que se olvida y lo que se confunde**: fórmulas, valores, excepciones, pares parecidos, y lo que los
  correctores descontaron.
- **Sin telegrama**: oraciones completas y términos escritos enteros. Un resumen que hay que descifrar no ahorra
  tiempo.

### Lo que se dijo en clase
Si el tema tiene clases con ficha, la guía lleva lo que la clase agrega a lo escrito, en el lugar que le toca y con
su minuto (`\fte{V05}{14:20}`):

- **En qué insistió el docente** y qué dijo que se toma: en la explicación y en «Cómo se toma», textual cuando se
  puede («el docente lo marcó como pregunta fija de parcial»).
- **Los ejemplos y los ejercicios que resolvió en clase**, completos, igual que los de las diapositivas: son
  ejemplos de la cátedra.
- **Las correcciones al material**: si el docente dijo que una diapositiva está mal, la guía lleva lo corregido y
  una caja `nota` que lo avisa, con las dos citas.
- **Las explicaciones que funcionan**: la analogía o el orden con que lo explicó el docente suele ser mejor punto
  de partida que el de un libro.

Lo que sale de una transcripción automática se verifica antes de escribirlo (términos, números, fechas). No llenes
la guía de «el profesor dijo»: se usa donde suma algo que el material escrito no tiene.

### Que se lea fácil: la forma sigue al contenido
Un tema difícil no tiene por qué ser difícil de leer. Vale para la guía explicada, para el resumen y para las
resoluciones. Antes de escribir un párrafo, mirá qué forma tiene lo que vas a decir:

| Lo que hay que decir | Cómo va |
|---|---|
| Tres o más cosas del mismo tipo (partes, casos, condiciones, características, opciones, motivos) | Lista con viñetas: cada ítem arranca con el término en negrita y sigue con una oración completa |
| Algo que pasa en orden (un procedimiento, un intercambio, lo que hace un equipo) | Pasos numerados, uno por acción |
| Dos o más cosas comparadas por lo mismo | Tabla, con una fila por criterio |
| Varias respuestas a «¿qué pasa si…?» | Lista de casos, con la condición en negrita |
| Un asunto nuevo dentro de un apartado | Párrafo con título corrido en negrita («Qué es.», «Por qué hace falta.») |
| Un razonamiento que encadena porqués | Prosa, en párrafos cortos |

- **Párrafos cortos**: una idea por párrafo y cinco renglones como mucho. Uno más largo casi siempre esconde una
  lista, unos pasos o dos ideas: se separa.
- **Ninguna enumeración corrida**: «primero…, después…, por último…», o tres cosas separadas por punto y coma
  dentro de un párrafo, son una lista sin armar.
- **Ninguna página de texto liso**: si pasan tres párrafos seguidos sin una lista, una tabla, una figura, un
  recuadro o un título corrido, alguno de ellos tiene otra forma.
- **Sin pasarse**: una lista de un solo ítem, viñetas de tres palabras o un razonamiento picado en fragmentos se
  leen peor que el párrafo. Los ítems son oraciones completas, la lista tiene hasta dos niveles y la oración que la
  presenta termina en dos puntos. Las listas van apretadas, como las deja la plantilla: la guía sigue siendo densa.
- **Las citas textuales no se tocan**: lo que va entre comillas no se parte en viñetas ni se reordena. Va entero,
  y la lista viene después, con palabras propias y su cita.

`python3 "$P/scripts/densidad.py" --det 20 <guia>/cap*.tex` lista, con su línea, los párrafos largos y las
enumeraciones corridas: sirve para saber qué releer, no para cambiar todo lo que marca.

### Negrita: que se vea dónde está lo importante
Quien repasa lee primero lo que está en negrita. En cada párrafo marcá **lo que hay que llevarse**: el término que
se define, la condición que no puede faltar, el resultado, la palabra que cambia la respuesta. Una o dos marcas por
párrafo, de pocas palabras: si todo está en negrita, nada lo está. No uses cursiva ni subrayado para destacar.

### Tablas
La fila de encabezado va en negrita. **Cada celda empieza con mayúscula**, también las del encabezado y las de una
sola palabra («Cátedra», no «cátedra»). Si una celda arrancaría con una variable o un identificador en minúscula,
reescribila para que empiece con una palabra («La anuncia el receptor (rwnd)», no «rwnd: la anuncia el receptor»).
Los números, los símbolos y el código literal quedan como son.

### Cajas: cada una para lo suyo
El recuadro le dice al lector qué clase de cosa está leyendo, así que no se usan de adorno ni se anidan.
`defi` para definiciones, `clave` para la idea que resume un tema (una por tema, a lo sumo dos), `trampa` para
errores y confusiones, `ejemplo` para ejemplos, `nota` para diferencias entre fuentes y erratas, y `autoeval` para
las preguntas del final. La explicación corriente va fuera de las cajas.

**Cortas**: un recuadro no se parte entre páginas (si no entra, pasa entero a la siguiente), así que ocupa un tercio
de página como mucho. De un ejemplo resuelto largo, en la caja va el enunciado con sus datos y el desarrollo sigue
debajo como texto, en pasos («Cortes de página» en `latex.md`).

### Ejemplos de la teoría: textuales, nunca solo citados
El usuario estudia con la guía: no va a abrir la diapositiva para ver «el ejemplo de la teoría». Cada vez que la
guía use o mencione un ejemplo de la cátedra o del libro, va **entero**: el enunciado, los datos, el código o el
desarrollo completo, el resultado y el diagrama si lo tiene. Para que no ocupe de más: letra chica, dos columnas,
diagramas ajustados con `\encaja`. Si la teoría usa un ejemplo para un concepto que se toma, va aunque no lo hayas
mencionado. Antes de compilar buscá en tus `.tex` «ver», «como en la teoría», «ejemplo de la clase»: lo que quedó
solo citado hay que traerlo.

### Diagramas y gráficos
Un buen diagrama se entiende de un vistazo y se recuerda mejor que un párrafo. Poné más donde el tema cuesta, no
parejo: cada concepto difícil merece al menos uno propio, y a veces dos (la estructura y el mecanismo).

| Qué hay que entender | Diagrama |
|---|---|
| Estructura (qué partes hay y cómo se relacionan) | Cajas y líneas con todos los participantes y sus nombres |
| Mecanismo o flujo (quién hace qué, en qué orden) | Flechas numeradas o secuencia, con un verbo sobre cada flecha |
| Algo que cambia en el tiempo | Línea de tiempo, estados y transiciones, o el mismo dibujo en varios pasos |
| Dos conceptos que se confunden | Los dos dibujados igual, lado a lado, más una tabla de diferencias |
| Antes y después de una transformación | «Antes», flecha con el nombre de la transformación, «después» |
| Un procedimiento de cálculo | La tabla o la traza paso por paso, con lo que cambia resaltado |
| Jerarquías, capas, niveles | Bloques apilados o anidados, con qué vive en cada uno |
| Datos sobre las evaluaciones | Barras horizontales |

- Una idea por diagrama. Si necesita una leyenda larga, partilo.
- Tiene que entenderse impreso en blanco y negro aunque la versión sea de pantalla: diferenciá con forma, trazo y
  relleno gris, no con color.
- Texto legible (nada más chico que `\scriptsize`) y etiquetas cortas.
- Debajo, una línea que diga **qué mirar** y la cita de la fuente del diagrama.
- Entra entero en el ancho del texto, centrado: en papel el margen ancho alterna de lado y lo que se sale queda en
  el anillado.
- Con los nombres y los ejemplos de la cátedra, no con ejemplos genéricos inventados.
- Si una consigna de examen pide un diagrama, la solución lo dibuja.

### Imágenes del material
Además de los diagramas propios, la guía puede mostrar **el material tal cual**: el recorte de una diapositiva, la
figura de un libro, la foto de un pizarrón o de una hoja corregida. Usalas cuando redibujar perdería algo:

- un diagrama de la cátedra con mucho detalle, o que el docente espera ver reproducido igual;
- la figura de la que depende un enunciado (el circuito, el grafo, la captura), siempre junto al enunciado;
- una corrección a mano que muestra qué se descontó;
- un cuadro de una clase grabada: el pizarrón con un ejercicio resuelto, un gráfico que el docente dibujó.

Si el dibujo es simple, redibujalo: se lee mejor y se imprime mejor. Cada imagen lleva su pie con la cita
(`\fte`) y una línea de qué mirar. Cómo se sacan y se insertan: «Imágenes del material» en `latex.md`.

## 5. Evaluaciones anteriores y soluciones
**Todas las preguntas del alcance, no una selección.** Esta parte tiene que reemplazar a la carpeta de exámenes.

### Enunciados
- Uno por pregunta, con `\begin{enunciado}{examen}{n}[tema]`: el rótulo, en negrita y sin recuadro, muestra la
  evaluación con su **fecha**, el número y el tema. Las evaluaciones se registran una vez con `\defexamen` (ver `latex.md`).
- **Textual y completo**: todos los incisos, opciones, datos, código, tablas y figuras. Si la transcripción tiene
  una duda de lectura, se nota en el enunciado.
- Preguntas idénticas en varias fechas: una sola vez, nombrando todas las fechas. Variantes de una misma pregunta:
  juntas, porque suele cambiar una palabra y cambia la respuesta.
- **Orden**: por tema si el usuario estudia por temas (lo habitual); por examen completo si quiere usarlos como
  simulacros. Preguntalo en F3 si no está claro. Con cualquiera de los dos, que se pueda ubicar por el otro (un
  índice de evaluaciones por fecha, o el tema en cada encabezado).
- **Sin presentación**: debajo del título va directamente la primera evaluación. Lo que la hoja trae antes de las
  consignas (indicaciones generales, el dibujo que comparten varios ejercicios) sí va, porque es parte del examen.

### Soluciones
Con `\begin{solucion}{examen}{n}{origen}`. El origen es obligatorio y dice quién resolvió (etiquetas en `base.md`):

- **`catedra`**: la resolución oficial, completa y fiel. Podés agregar después una explicación tuya para quien no
  la entiende, separada de la oficial. Si la resolvió el docente en una clase grabada, también es
  `catedra`: va con la cita al minuto, y si alguna parte del pizarrón no se pudo leer, se dice cuál.
- **`docente`**: lo que muestra el examen corregido: la respuesta que se dio por buena y **qué se corrigió** (qué
  descontó, qué faltó). Si la respuesta del alumno estaba mal, la solución correcta se arma con las fuentes y se
  dice que la corrección marca el error.
- **`propia`**: no hay resolución de la cátedra. La resolvés vos, verificando contra fuentes de nivel 1 a 3, que se
  citan. Si ayudó la resolución de un compañero, decilo (`companero`) y verificala igual. El origen ya dice que es
  propia: no hace falta una frase que avise que la cátedra no la resolvió.
- **`sinverificar`**: solo si de verdad no hay con qué verificar; explicá por qué. Va a la lista de discutibles.

Las soluciones también enseñan: quien se equivocó tiene que poder ver **dónde** y **por qué**, no solo el
resultado. En un resumen el desarrollo es más compacto, pero nunca queda en el resultado solo. Cómo se escribe cada una depende del tipo de pregunta (`formatos.md`): en un ejercicio, el desarrollo paso a
paso, con las cuentas y el porqué de cada decisión, y el resultado con `\resp` (si la consigna tiene incisos, un renglón por inciso, con `\ri`); en un desarrollo, la respuesta como se escribiría más «qué no puede faltar»; en
opción múltiple, la correcta y por qué falla cada una de las otras; en una demostración, cada paso justificado; en
un oral, el guion y las repreguntas.

Cuando una respuesta depende de una interpretación, o dos fuentes chocan, marcala `\dudosa`, explicá las lecturas y
recomendá qué contestar.

### Dónde van las soluciones
Por defecto en una parte aparte («Soluciones»), en el mismo orden que los enunciados: el encabezado del enunciado
indica solo en qué página está su solución, y al revés (lo arma el preámbulo; no se explica con un párrafo). Así se puede resolver sin ver la respuesta. Si el usuario prefiere leer de
corrido, cada solución va justo debajo de su enunciado. Los ejemplos resueltos dentro de la teoría son otra cosa:
están para leer y van siempre con su resolución al lado.

### Práctica extra
Si el banco es chico para un tema importante, agregá ejercicios **nuevos** del mismo tipo, con otros datos,
claramente marcados como nuevos (no son de la cátedra) y con solución `propia`. Nunca los mezcles con los reales
sin avisar.

## 6. Cierre
- **Respuestas de las cajas `autoeval`**, por tema.
- **Repaso final**: una o dos páginas, una línea por concepto o por método, para la víspera.
- **Respuestas discutibles**: tabla «dónde · cuál es el problema · qué conviene responder» con todo lo marcado
  `\dudosa` o `sinverificar`. Es lo primero que el usuario tiene que mirar.
- **Leyenda de fuentes**: qué es cada `ID` citado (título, año, tipo), y qué material faltó. De cada clase grabada,
  el título, la fecha y el enlace si está en línea, para poder ir a escuchar el minuto citado.

## 7. Citas
Todo dato del material lleva su fuente: `\fte{ID}{página}` para teorías, libros y apuntes de la cátedra;
`\fte{ID}{minuto}` para una clase grabada; `\ev{examen}{n}` para evaluaciones. La página es la que ve quien abre la fuente (ver «Citas» en `base.md`). Buscá
en `texto/` antes de afirmar: no completes con conocimiento general sin decirlo.
