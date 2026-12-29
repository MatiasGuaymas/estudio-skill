# El perfil del alumno

`<raíz>/estudio/perfil.md` guarda lo que hace falta saber de la persona para no preguntárselo cada vez y para que lo
que se arma le sirva a ella. Lo lee cualquier skill antes de preguntar o de decidir un formato.

## Cuándo se arma y cómo se mantiene

- **Si no existe**, armalo antes de la primera tarea grande (una base, una guía, un plan). Son pocas preguntas: no
  lo conviertas en un formulario. Si el usuario quiere arrancar ya, usá los valores recomendados, anotá que son
  supuestos y seguí.
- **Se completa solo**: cada vez que el usuario corrige algo o muestra una preferencia («más ejemplos», «esto es
  mucho texto», «no me expliques lo básico»), anotalo en «Lo que fui aprendiendo» con la fecha. Eso vale más que
  cualquier cuestionario.
- **No guardes lo que no hace falta**: nada de datos personales que no cambien cómo se lo ayuda.
- Si una preferencia del perfil choca con lo que el usuario pide en el momento, vale lo que pide ahora.

## Qué preguntar la primera vez

Preguntá solo lo que no se pueda deducir de la carpeta o de lo que ya dijo. Opciones concretas, una recomendada.

1. **Qué estudia y dónde**: carrera, institución, en qué año o cuatrimestre está, qué materias cursa o prepara ahora.
   (Muchas veces sale de los nombres de las carpetas: ofrecé lo que deducís para que lo confirme.)
2. **De dónde parte normalmente**: «desde cero, necesito que me expliquen todo» · «fui a clase, necesito ordenar y
   practicar» · «ya estudié, necesito repasar y practicar». Puede cambiar por materia: esto es el valor por defecto.
   De acá sale cómo se escriben las guías: **explicadas** paso a paso en los dos primeros casos, como **resumen**
   en el tercero.
3. **Cómo quiere los PDF**: para leer en pantalla (una cara, enlaces, color en los títulos) o para imprimir (blanco
   y negro, doble faz, anillado). Y qué largo prefiere: completo sin tope, o compacto.
4. **Cómo quiere practicar**: soluciones al final para resolver primero y corregirse después (recomendado), o cada
   solución debajo de su enunciado para leer de corrido.
5. **Cómo quiere que se lo acompañe en una práctica o al corregirlo**: con pistas, para llegar por su cuenta;
   corrigiendo lo que resuelve; o con la resolución completa explicada.
6. **Tiempo**: cuántas horas por semana tiene más o menos para estudiar y en qué días. (Solo hace falta para armar
   un plan; si no va a pedir un plan todavía, no lo preguntes.)
7. **Frenos**: si quiere que se le consulte en cada etapa grande (recomendado) o que se trabaje de corrido.

## Forma del archivo

```markdown
# Perfil
Actualizado: AAAA-MM-DD

## Quién
Carrera, institución, año. Materias en curso (el detalle está en materias.md).

## Cómo estudia
Punto de partida habitual, tiempo disponible, qué le cuesta, qué le funciona.

## Cómo quiere las cosas
- PDF: pantalla | papel · largo: completo | compacto
- Guías: explicadas | resumen (por defecto; puede cambiar por materia)
- Soluciones: al final | debajo de cada enunciado
- Acompañamiento: pistas | corrección | resolución explicada
- Frenos: en cada etapa | de corrido
- Tono y nivel de las explicaciones: …
- Dónde quiere una copia de los PDF terminados: …

## Lo que fui aprendiendo
- AAAA-MM-DD · prefiere un ejemplo antes de la definición formal
- AAAA-MM-DD · las tablas largas le resultan pesadas: partirlas

## Supuestos sin confirmar
Lo que se tomó por defecto porque no se preguntó.
```

## Contexto que se carga solo

Si el entorno lee un archivo de instrucciones del proyecto al empezar cada sesión (en Claude Code, `CLAUDE.md` en la
raíz), ofrecele al usuario agregar ahí tres líneas que apunten a la base, para que cualquier conversación en esa
carpeta arranque sabiendo dónde está todo:

```markdown
## Estudio
- Perfil del alumno: `estudio/perfil.md`. Materias y dónde está la base de cada una: `estudio/materias.md`.
- Ante cualquier consulta sobre una materia, leé primero su `MATERIA.md` y respondé según el material de la cátedra,
  citando la fuente.
```

No lo escribas sin que el usuario lo apruebe: es un archivo suyo.
