# Instancias y formatos de evaluación

Una materia no tiene «el examen»: tiene varias instancias, cada una con su formato, y la preparación cambia con cada
una. Antes de preparar cualquier cosa hay que saber **para qué instancia** es y **cómo se toma**.

## Instancias

| Instancia | Qué es | Qué suele necesitar el alumno |
|---|---|---|
| **Práctica** | Trabajos prácticos o guías de ejercicios de la cursada | Entender y resolver; a veces entregarla |
| **Parcial** (1, 2…) y **recuperatorio** | Evaluación de una parte de la materia | Dominar un recorte de temas, con el formato de ese parcial |
| **Promoción** / coloquio de promoción | Evaluación extra para no rendir final | Suele ser teórica y sobre toda la materia |
| **Final** (regular o libre) | Evaluación de toda la materia | Todo el temario; el libre suele sumar una parte práctica |
| **Oral / coloquio** | Examen hablado, con repreguntas | Explicar en voz alta, relacionar temas, sostener repreguntas |
| **Entrega / proyecto** | Trabajo integrador, a veces con defensa | Justificar decisiones, conocer el trabajo propio a fondo |

Usá los nombres que usa la cátedra (si dice «integrador» o «global», se llama así en la ficha).

## Cómo averiguar el formato de una instancia

No lo supongas ni copies el de otra materia. En este orden:

1. **Evaluaciones anteriores de esa instancia**: son la mejor evidencia. Mirá cuántas consignas tiene, de qué tipo,
   cuánto vale cada una, si resta, cuánto dura, si pide justificar, si deja usar material.
2. **Documentos de la cátedra**: programa, régimen de cursada, condiciones de aprobación, cronograma, avisos.
3. **Clases grabadas**, si están transcriptas: lo que el docente dijo sobre la evaluación, con su fecha
   (`clases.py pistas`). Vale para la cursada en que lo dijo; contra una evaluación anterior que muestre otra cosa,
   lo dicho este año gana sobre qué entra, y la evaluación sigue mostrando cómo se pregunta.
4. **Página o aula virtual de la cátedra**, si el usuario pasa el enlace y hay herramientas web.
5. **El usuario**: lo que dijo el docente en clase, lo que le contaron quienes ya rindieron.

Anotá en `MATERIA.md` cada dato con su evidencia y su confianza. Si la evidencia es de varios años, preferí la más
reciente y avisá si el formato cambió. Si no hay evidencia, preguntale al usuario con las opciones de abajo; si
tampoco sabe, prepará el formato más probable para ese tipo de materia, decilo claramente y dejalo en «Huecos».

Dos instancias de la misma materia pueden tomarse de formas opuestas (parcial práctico, final teórico oral). Y una
misma instancia puede ser mixta: describila por partes («parte A: 10 de opción múltiple; parte B: 2 ejercicios»).

## Formatos

Para cada uno: cómo reconocerlo, qué tiene que tener la guía, cómo se escribe una solución modelo y cómo se practica.

### Opción múltiple y verdadero/falso
- **Se reconoce por**: opciones marcadas, grillas de respuestas, cuestionarios del aula virtual con «la respuesta
  correcta es…».
- **Averiguá**: si las incorrectas restan, si hay «todas / ninguna de las anteriores», si es «marcá todas las que
  correspondan», si el V/F se justifica.
- **La guía necesita**: definiciones precisas y distinciones finas (pares de conceptos que se confunden, casos
  límite, excepciones). Cómo lee la cátedra las palabras que cambian la respuesta («puede», «siempre», «debe»,
  «solo»): verificalo con pares de preguntas corregidas, no lo supongas, porque dos cátedras pueden leerlas distinto.
  Preguntas que se repiten casi iguales. Si resta: tabla de cuándo conviene arriesgar según cuántas opciones quedan.
- **Solución modelo**: la opción correcta y, sobre todo, **por qué falla cada una de las otras**, con cita.
- **Práctica**: de a una pregunta, sin mostrar la respuesta; al final, puntaje calculado con las reglas reales.

### Desarrollo (preguntas abiertas)
- **Se reconoce por**: «explique», «compare», «defina y ejemplifique», «justifique».
- **Averiguá**: cuánto se espera que escriba, si se pide ejemplo, qué descontó el docente en exámenes corregidos.
- **La guía necesita**: la teoría explicada de verdad (no solo listada), relaciones entre temas, ejemplos de la
  cátedra, y para cada pregunta frecuente una respuesta modelo.
- **Solución modelo**: la respuesta como se escribiría en el examen (definición, desarrollo, ejemplo corto) más una
  lista de **qué no puede faltar** para tener el puntaje completo, sacada de las correcciones cuando las hay.
- **Práctica**: el alumno escribe su respuesta; se corrige contra la lista de «qué no puede faltar», marcando qué
  está, qué falta y qué está mal, y se estima el puntaje.

### Práctico (ejercicios)
Incluye cálculo y procedimientos, código, diseño o modelado y demostraciones.
- **Se reconoce por**: enunciados con datos, «calcule», «implemente», «modele», «demuestre», hojas con desarrollo.
- **Averiguá**: tipos de ejercicio que se repiten, si se puede usar apuntes o calculadora, si se evalúa el
  procedimiento o solo el resultado, qué formalidad exige (notación, justificación de cada paso).
- **La guía necesita**: por cada tipo de ejercicio, el **método paso a paso** y la teoría mínima que lo sostiene;
  un ejemplo resuelto de la cátedra; variantes y trampas del enunciado; errores típicos vistos en correcciones.
- **Solución modelo**: desarrollo completo, paso por paso, con el porqué de cada paso y el resultado destacado. En
  código: la solución y una traza o caso de prueba. En demostraciones: cada paso con su justificación. En diseño: el
  diagrama y las decisiones. Si la cátedra publicó su resolución, va esa.
- **Práctica**: el alumno resuelve por su cuenta (en papel, con foto, o escribiendo) y después se compara paso a
  paso; se marca **el primer paso donde se desvió**, no solo el resultado. También ejercicios nuevos del mismo tipo
  con otros datos, avisando que son nuevos.

### Oral y coloquio
- **Se reconoce por**: no hay enunciados escritos; hay listas de «preguntas que tomaron», relatos de quienes
  rindieron, temarios «para el oral».
- **Averiguá**: si se elige tema para empezar, si hay bolillero, si se usa pizarrón, cuánto dura, quién toma y qué
  le importa.
- **La guía necesita**: cada tema preparado para **decirlo**: un guion de 2 a 4 minutos (de qué se trata, las ideas
  en orden, un ejemplo, cómo se conecta con otros temas), las repreguntas probables con su respuesta, y un tema de
  apertura bien armado si se puede elegir.
- **Solución modelo**: el guion hablado, no un texto para leer; después, las repreguntas.
- **Práctica**: simulación de mesa. Una pregunta por vez, el alumno responde (escribiendo o dictando), vienen
  repreguntas como las haría un docente, y no se da la respuesta hasta el final. La devolución dice qué estuvo
  bien, qué faltó, qué estuvo mal y cómo decirlo mejor.

### Entrega, proyecto y defensa
- **La guía necesita**: qué se evalúa (consigna, rúbrica si existe), una lista de control de la entrega y las
  preguntas de defensa probables sobre las decisiones tomadas.
- **Práctica**: preguntas de defensa sobre el trabajo real del alumno.

## Tácticas que solo valen para algunos formatos

No las pongas en una guía si el formato no las justifica.

- **Puntaje negativo** (opción múltiple): calculá el valor esperado de arriesgar según cuántas opciones quedan y
  decí cuándo conviene dejar en blanco.
- **«Seleccioná todas»**: si hay una corrección con puntaje por opción, compará cuánto costó omitir una correcta y
  cuánto marcar una falsa. Si es una sola muestra, decilo.
- **Preguntas que se repiten casi idénticas**: tabla «si preguntan… / respondé…» para los temas que el alumno
  decidió no estudiar a fondo.
- **Errores plantados** (cuando se pide evaluar un diseño o un código ajeno): lista de los errores que aparecieron.
- **Elementos por nivel** (materias con modelos, capas o niveles): una matriz «qué existe en cada uno», porque
  muchas preguntas preguntan por algo en el nivel donde ya no existe.
- **Tiempo** (prácticos largos): cuánto tiempo por ejercicio y en qué orden conviene hacerlos.
