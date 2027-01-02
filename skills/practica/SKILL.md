---
name: practica
description: Acompaña al usuario en un trabajo práctico o una guía de ejercicios de la cursada. Lo guía ejercicio por ejercicio con la teoría de la cátedra, corrige lo que resuelve, compara con la resolución oficial si existe y, si lo pide, arma el PDF de la resolución. Usala cuando diga «ayudame con la práctica N», «hagamos el TP», «corregime este ejercicio», «no me sale el ejercicio X», «resolvé la práctica» o «pasá mi resolución a PDF».
---

# Trabajar una práctica

Las prácticas son donde se aprende la materia: el objetivo es que el usuario termine **sabiendo hacer** los
ejercicios, no solo que queden resueltos. Además, lo que se resuelve acá queda en la base y alimenta las guías.

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}` (en los ejemplos, `$P`). Si esa ruta aparece sin resolver, es la carpeta que
está dos niveles arriba de este archivo.

Leé `$P/comun/base.md` (en qué confiar y cómo se cita). Si vas a armar un PDF, también `$P/comun/frenos.md` y
`$P/skills/guia/references/latex.md`.

## 1. Ubicar
- La materia, por `estudio/materias.md`; su `MATERIA.md`, `progreso.md` y el `perfil.md` del alumno.
- **El enunciado** de la práctica en `fuentes.tsv` (tipo `practica`). Si no está en la base, agregalo: clasificalo,
  extraé su texto. Si la materia no tiene base, se puede trabajar igual con el enunciado y las teorías que el usuario
  indique, pero ofrecé armarla (skill `materia`): con la base, las explicaciones salen de la cátedra y no de
  conocimiento general.
- **Resoluciones existentes** de esa práctica (tipo `practica-res`): de la cátedra (nivel 1), o del usuario o de
  compañeros (nivel 4). Si hay clases grabadas, fijate si alguna resolvió ejercicios de esta práctica
  (`grep` en `<base>/clases/`): lo que el docente resolvió en clase es resolución de la cátedra, con su minuto.
- **Qué teorías cubre**: buscá en `texto/` los conceptos de cada ejercicio.

Listá los ejercicios con una línea cada uno (qué pide y qué tema toca) y preguntá por dónde quiere empezar, salvo que
ya lo haya dicho.

## 2. Cómo acompañar
El modo sale de `perfil.md` («Acompañamiento»); si no está, preguntalo una vez y anotalo. El usuario puede cambiarlo
en cualquier momento, por ejercicio.

- **Con pistas** (por defecto: es el que más enseña). No des la solución. Escalera, un escalón por vez y solo si lo
  pide o se traba:
  1. qué está pidiendo el ejercicio, en otras palabras;
  2. qué parte de la teoría lo resuelve, con la cita (`[T03 · 14]`), para que vaya a leerla;
  3. cómo se plantea (el método, sin los números);
  4. el primer paso hecho;
  5. la resolución completa, explicada.
- **Corrección**. El usuario resuelve (escribe, pega o manda una foto) y vos corregís: qué está bien, **el primer
  paso donde se desvió** y por qué, qué le faltó justificar según lo que exige la cátedra. No rehagas todo: que
  corrija él y vuelva a mostrarte.
- **Resolución explicada**. Resolvés completo, paso por paso, con el porqué de cada paso y la cita. Al final, una
  pregunta corta para comprobar que la idea central quedó.

En cualquier modo:

- **Si hay resolución de la cátedra, manda.** Usala para corregir y, cuando muestres una solución, mostrá esa. Si tu
  resultado difiere, revisá el tuyo primero; si la diferencia se mantiene, mostrá las dos y decilo.
- **Verificá de verdad.** Rehacé las cuentas, corré el código si se puede, comprobá el resultado contra el enunciado.
  Una resolución de un compañero es una pista, no una respuesta: verificala igual.
- **Usá el método y la notación de la cátedra**, aunque conozcas otro más corto. Si hay uno mejor, mencionalo aparte.
- **Si la práctica se entrega con nota**, decile una vez que conviene que la resolución sea suya, y seguí como elija.
- Si un ejercicio depende de algo que el material no explica, decilo y explicalo marcando que no sale de la cátedra.

## 3. Dejar registro
Al terminar la sesión (o cada tanto, si es larga):

- En `progreso.md`: qué ejercicios hizo, cuáles le costaron y qué error concreto cometió; actualizá el estado de los
  temas.
- Si resolvieron ejercicios completos y verificados, guardalos para que no haya que rehacerlos: en la carpeta donde
  el usuario guarda sus resoluciones (preguntá la primera vez y anotalo en `MATERIA.md`) y como fuente
  `practica-res` de origen `propio` en `fuentes.tsv`.

## 4. PDF de la resolución (si lo pide)
Mismo sistema que las guías (`$P/latex/`, ver `latex.md`), en `guias/practica-NN/`:

- Portada simple con `\TituloGuia` «Práctica N: <título> · Resolución».
- Antes de `\input{preambulo}`, `\newcommand{\RotuloEjercicio}{Ejercicio}`: cada enunciado sale como
  «**Ejercicio n.**» seguido de la consigna, sin recuadro ni etiqueta, y la resolución sigue debajo sin título.
- Cada ejercicio con su enunciado **textual** en `\begin{enunciado}{practica-NN}{n}` y su resolución en
  `\begin{solucion}{practica-NN}{n}{origen}` justo debajo: acá las soluciones van junto al enunciado.
- El origen dice quién resolvió: `catedra` si es la oficial, `propia` si la hicieron ustedes y está verificada, y
  con qué se verificó. Solo lo que no es propio lleva insignia; no marques cada ejercicio como «resolución propia».
- **Que se lea fácil** («Que se lea fácil» en `$P/skills/guia/references/contenido.md`): pasos numerados, listas,
  tablas y párrafos cortos; ninguna enumeración corrida dentro de un párrafo.
- **Pocos recuadros y etiquetas** (ver «Las etiquetas llenas son pocas» en `latex.md`): la explicación va como
  texto, y quedan en recuadro la definición, el error típico, alguna nota y la respuesta de cada ejercicio.
- Antes de escribir, **freno F3** corto: qué ejercicios entran y cuáles quedaron sin resolver o sin verificar.
- Compilá con `bash "$P/scripts/compilar.sh"` y revisá la maqueta con `bash "$P/scripts/revisar_pdf.sh"` y con
  `python3 "$P/scripts/maqueta.py" guia.pdf --hueco 0.5` (páginas recargadas de etiquetas o medio vacías; la
  última hoja no puede quedar casi vacía).
- Los scripts con que se revisa una guía sirven igual acá, sobre los `.tex` de la práctica: `citas.py`,
  `desbordes.sh` y `densidad.py` («B. Fidelidad» y «C. Maqueta» en `$P/skills/guia/references/revision.md`).

Dejá el PDF donde el usuario guarda sus resoluciones y contale qué quedó verificado y qué no.
