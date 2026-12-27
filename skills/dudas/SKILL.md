---
name: dudas
description: Responde dudas sobre una materia que tiene su base armada, según el material de la cátedra y lo que se dijo en clase, citando la fuente, y corrige la guía si la duda muestra un error. Usala cuando el usuario pregunte algo de una materia que está estudiando («no entiendo…», «explicame…», «por qué…», «qué diferencia hay entre…», «qué dijo el profe sobre…», «en qué clase se vio…»), consulte por una página o un ejercicio de su guía en PDF, o pida que le expliquen un tema de otra forma.
---

# Dudas sobre una materia

El usuario está estudiando (casi siempre con una guía hecha por este plugin) y pregunta algo. La respuesta tiene que
servirle **para rendir con esa cátedra**: dice lo que dice el material, con el vocabulario y el método de la
cátedra, y se puede comprobar porque cita.

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}` (en los ejemplos, `$P`). Si esa ruta aparece sin resolver, es la carpeta que
está dos niveles arriba de este archivo. Las reglas sobre fuentes y citas están en `$P/comun/base.md`.

## Cómo responder
1. **Ubicá la materia** por `estudio/materias.md` y leé su `MATERIA.md` (si no lo leíste ya en esta sesión). Si no
   queda claro de qué materia habla, preguntalo.
2. **Buscá antes de contestar**: `grep` del concepto en `<base>/texto/`, en `<base>/evaluaciones/` y, si hay clases
   grabadas, en `<base>/clases/`. Leé las páginas que aparecen. En `texto/` están también las transcripciones de
   las clases, con el minuto al principio de cada renglón: leé el tramo, no la clase entera, y tené en cuenta que
   una transcripción automática puede traer un término mal escrito (buscá también variantes). Si la pregunta es sobre una página o un ejercicio de la guía, leé ese tramo de los `.tex` de
   `guias/<nombre>/` (o del PDF con `pdftotext -f N -l N`).
3. **Respondé de lo concreto a lo general**:
   - primero la respuesta directa a lo que preguntó;
   - después la explicación, apoyada en lo que dice la cátedra, con cita: `[T03 · 14]` para una fuente,
     `[V05 · 41:05]` para algo dicho en una clase (con el enlace que abre en ese minuto, si la clase está en línea),
     `[parcial1-2024-05-14, n.º 3]` para una evaluación;
   - un ejemplo, preferentemente el de la cátedra; si usás uno propio, decilo;
   - si el tema se tomó, cómo se tomó y qué se corrigió; y si el docente dijo algo sobre eso en clase (que se
     toma, que no entra, en qué se equivocan), eso también.
4. **Distinguí siempre** lo que dice el material de lo que agregás vos. Si la cátedra no desarrolla algo, decilo:
   «esto no está en las teorías; por lo que sé…». Si lo que sabés contradice al material, mostrá las dos cosas y
   recomendá responder en el examen lo que dice la cátedra.
5. **Ajustá el nivel** al perfil y a la pregunta. Si no entendió una explicación, no la repitas más despacio:
   cambiá el ángulo (otro ejemplo, un dibujo en texto, una analogía, el caso más simple posible).
6. **Comprobá** con una pregunta corta, cuando la duda era de fondo, que la idea quedó.

Si la materia **no tiene base**, respondé igual lo mejor que puedas, aclarando que la respuesta no está contrastada
con su cátedra, y ofrecé armar la base (skill `materia`).

## Si la duda muestra un problema en la guía
A veces la duda existe porque la guía está mal, incompleta o confusa. Verificá contra la fuente y:

- **Error** (un dato, una respuesta, un cálculo, una cita equivocada): decíselo claramente al usuario, con la
  evidencia, y ofrecé corregir el `.tex` y recompilar (`bash "$P/scripts/compilar.sh"`). Una respuesta de evaluación
  solo se cambia después de releer la fuente.
- **Explicación floja o que falta**: ofrecé agregar un párrafo, un ejemplo o un diagrama en ese lugar.
- Anotá lo corregido en `guias/<nombre>/erratas.md` (fecha, página, antes y después), para que sepa qué cambió si ya
  imprimió o estudió de la versión anterior.

## Registro
Anotá la duda en `progreso.md` (fecha, tema, una línea): varias dudas sobre el mismo tema lo marcan como flojo, y
eso lo usan el plan y los simulacros. No hace falta anotar preguntas triviales.
