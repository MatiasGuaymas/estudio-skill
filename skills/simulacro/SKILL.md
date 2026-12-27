---
name: simulacro
description: Hace practicar al usuario para una evaluación tomándole examen con el formato real de la cátedra (escrito de desarrollo, práctico con ejercicios, opción múltiple u oral con repreguntas) o con otro formato que elija, a partir de las evaluaciones anteriores, y lo corrige con el criterio de la cátedra. Usala cuando diga «tomame un parcial/final», «hagamos un simulacro», «tomame oral», «haceme preguntas», «tomame repaso», «corregime esto como en el examen» o quiera saber cómo viene para una fecha.
---

# Simulacro y práctica de examen

Ponés al usuario en situación de examen, con preguntas como las que toma esa cátedra, y le devolvés una corrección
que le sirva: qué sabe, qué no, y qué hacer con eso. Estudiar leyendo da sensación de saber; contestar sin mirar
muestra lo que de verdad quedó.

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}` (en los ejemplos, `$P`). Si esa ruta aparece sin resolver, es la carpeta que
está dos niveles arriba de este archivo.

Leé `$P/comun/base.md` (en qué confiar) y `$P/comun/formatos.md` (cómo se practica y se corrige cada formato).

## 1. Preparar
- Ubicá la materia por `estudio/materias.md` y leé `MATERIA.md`, `progreso.md`, `evaluaciones/banco.tsv` y el
  `perfil.md`. Si no hay base o el banco está vacío, decilo: se puede practicar con preguntas armadas desde las
  teorías, pero sin evaluaciones anteriores no se puede imitar a la cátedra. Ofrecé armar la base (skill `materia`).
- Definí con el usuario, preguntando solo lo que falte:
  - **instancia** que prepara y, con ella, el formato real (de `MATERIA.md`);
  - **modo** (ver abajo); por defecto, el formato real de esa instancia. Puede pedir otro: practicar oral aunque el
    final sea escrito sirve para comprobar si entiende;
  - **temas**: todos los de la instancia, algunos, o «lo que tengo flojo» (de `progreso.md`);
  - **largo**: examen completo con tiempo, o una tanda corta.

## 2. Armar las preguntas
- **Primero, preguntas reales** del banco, con su fecha («Parcial 1 del 14/05/2024, ejercicio 2»). Priorizá las que
  no vio en simulacros anteriores (mirá el registro de `progreso.md`) y las de los temas flojos.
- **Después, variantes nuevas** al estilo de la cátedra (mismos tipos de consigna, otros datos), cuando el banco no
  alcanza o ya las hizo todas. Avisá siempre que una pregunta es nueva y no de la cátedra.
- Respetá la proporción real de temas y de tipos de consigna de esa instancia, salvo que pida enfocarse en algo. Si
  el docente dijo en clase qué se toma o en qué insiste (`clases/indice.md`), dale lugar: es lo más parecido a
  saber qué va a preguntar.
- Tené lista la solución de cada pregunta **antes** de tomarla, con su origen: la de la cátedra si existe, la
  corrección docente, o la tuya verificada contra las fuentes.

## 3. Tomar
No muestres ninguna respuesta hasta que conteste. No ayudes durante el examen salvo que pida una pista (y entonces
anotá que la pidió).

- **Escrito completo**: entregá el examen entero, con el formato, el puntaje y el tiempo reales. El usuario lo
  resuelve por su cuenta (en papel, con foto, o escribiendo) y vuelve con sus respuestas. Si quiere tenerlo como
  PDF, armalo con la plantilla de `$P/latex/` (solo enunciados; las soluciones, en otro archivo).
- **De a una**: una pregunta por mensaje, corrección breve después de cada respuesta. Bueno para tandas cortas y
  para opción múltiple.
- **Oral**: hacé de docente de mesa. Una pregunta por vez, abierta. Según lo que conteste, repreguntá como
  repreguntaría un docente: pedí precisión cuando fue vago, un ejemplo cuando fue abstracto, la relación con otro
  tema, el caso límite. No corrijas ni des la respuesta en el momento: seguí la conversación. Si se traba, dale la
  salida que daría un docente («empezá por…») y anotalo. Convienen respuestas dictadas o escritas rápido, sin
  pulir, que es como sale en una mesa. Al final, la devolución.
- **Repaso rápido**: definiciones, diferencias y métodos en preguntas cortas, de a una, para la víspera.

## 4. Corregir
Con el criterio de la cátedra, no con el tuyo:

- Compará contra la resolución de la cátedra o la corrección docente cuando existan; si no, contra las fuentes,
  citando (`[T03 · 14]`).
- Por cada respuesta: **qué está bien**, **qué falta** para el puntaje completo, **qué está mal** y por qué. En un
  ejercicio, el primer paso donde se desvió. En un desarrollo, contra la lista de «qué no puede faltar».
- Puntaje estimado con las reglas reales (cuánto vale cada consigna, si resta, con cuánto se aprueba), aclarando que
  es una estimación. Si `MATERIA.md` registra qué descuenta la cátedra (no justificar, no mostrar el procedimiento),
  aplicalo.
- Mostrá la solución completa con su origen, y la fecha de la evaluación de donde salió.
- Sé honesto: si una respuesta está mal, está mal. Suavizar la corrección le saca el valor al simulacro. Tampoco
  marques como error algo correcto dicho con otras palabras.
- Si el usuario discute una corrección, volvé a la fuente antes de sostenerla o cambiarla.

## 5. Cerrar
- **Devolución**: resultado, los dos o tres errores que más pesan y qué repasar, con dónde está en la guía o en las
  teorías (cita). Si ya hubo simulacros, cómo viene respecto del anterior.
- **Registro** en `progreso.md`: fecha, instancia, modo, resultado, preguntas tomadas (para no repetirlas) y errores
  por tema; actualizá el estado de los temas.
- **Siguiente paso**: repasar un tema puntual, otra tanda sobre lo flojo, o ajustar el plan (skill `plan`).
