---
name: plan
description: Arma o ajusta el plan de estudio del usuario y su perfil. Parte de las fechas de las evaluaciones, del tiempo que tiene, de lo que se toma en cada materia y de lo que ya sabe, y reparte qué estudiar y practicar cada día. Usala cuando diga «armame un plan», «no sé por dónde empezar», «cuánto me falta», «cómo me organizo para los parciales/finales», «qué tengo flojo», cuando cambie una fecha o se atrase, o cuando haga falta armar su perfil por primera vez.
---

# Plan de estudio y perfil

Convertís «tengo que rendir tal cosa tal día» en qué hacer cada día, con un plan que se pueda cumplir y que se
ajuste cuando la realidad lo contradice. Y mantenés el perfil del alumno, que usan todas las demás skills.

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}` (en los ejemplos, `$P`). Si esa ruta aparece sin resolver, es la carpeta que
está dos niveles arriba de este archivo.

Leé `$P/comun/perfil.md` y `$P/comun/base.md`.

## 1. Perfil
Si no existe `estudio/perfil.md`, armalo ahora siguiendo `perfil.md`: pocas preguntas, con opciones, ofreciendo lo
que se deduce de las carpetas. Si existe, leelo y preguntá solo lo que falte para planificar (tiempo disponible).

## 2. Qué hay que rendir
Juntá, por cada evaluación en el horizonte:

- **materia, instancia y fecha**. Lo que no sepa todavía, se anota como «a confirmar» y se planifica con una fecha
  probable, dicho así;
- **cuánto es**: de `MATERIA.md`, los temas que entran y cuáles se toman más. Si la materia no tiene base, el plan
  se puede hacer igual con lo que diga el usuario, pero es una estimación; proponé armar la base como primer paso;
- **dónde está parado**: de `progreso.md` y de lo que cuente. Si no hay ningún dato y la fecha lo permite, ofrecé
  un **diagnóstico** corto (una tanda de preguntas del banco, repartidas por tema, con la skill `simulacro`): diez
  minutos que ordenan todo el plan;
- **qué material tiene listo**: si ya hay guía, o hay que escribirla (y eso también lleva tiempo). Si la materia
  tiene clases grabadas que no vio, entran en el plan: `clases/indice.md` dice qué tema cubre cada una y cuánto
  dura, y con la ficha hecha puede ir directo a los minutos que importan en vez de verla entera.

## 3. Armar el plan
Criterios:

- **Hacia atrás desde cada fecha.** Los últimos días antes de una evaluación son de repaso y simulacro, no de temas
  nuevos. Dejá margen: algún día va a fallar.
- **Peso por tema** = cuánto se toma × cuánto le falta. Lo muy tomado y flojo va primero y recibe más sesiones; lo
  poco tomado y sabido, un repaso.
- **Respetar dependencias**: un tema que necesita a otro va después.
- **Cada sesión dice qué hacer**, no solo qué tema: «leer cap. 3 de la guía y hacer las preguntas de autoevaluación»,
  «ejercicios 4 a 7 de la práctica 2», «simulacro corto de transporte». Alterná leer con practicar: toda sesión de
  estudio termina contestando algo sin mirar.
- **Repaso espaciado**: lo estudiado vuelve a aparecer, breve, unos días después y de nuevo antes del examen.
- **Simulacros**: al menos uno completo, con tiempo, varios días antes (para tener margen de corregir lo que
  muestre), y otro cerca de la fecha.
- **Realista**: con las horas que dijo que tiene. Si lo que hay que estudiar no entra en el tiempo que queda, decilo
  con números y proponé qué priorizar y qué resignar, en vez de armar un plan que no se puede cumplir.
- Si hay **varias materias a la vez**, repartí por fecha y por peso, y evitá días con tres materias.

Mostrá el plan resumido (por semana, con los hitos) y preguntá si es viable antes de guardarlo.

## 4. Guardar
`estudio/plan.md`:

```markdown
# Plan de estudio
Actualizado: AAAA-MM-DD · Disponibilidad: … h por semana (días …)

## Evaluaciones
| Fecha | Materia | Instancia | Formato | Estado |
|---|---|---|---|---|
| 2027-05-12 | AyED | Parcial 1 | práctico, 3 ejercicios | guía lista; 2 temas flojos |

## Semana del AAAA-MM-DD
- [ ] Lun · AyED · leer cap. 2 de la guía (búsqueda binaria) + autoevaluación · 1 h 30
- [ ] Mar · AyED · práctica 3, ejercicios 1–5 · 2 h
- [ ] Jue · AyED · simulacro corto: búsqueda y ordenamiento · 1 h

## Criterios y supuestos
Por qué está ordenado así y qué se dio por supuesto (fechas a confirmar, horas disponibles).
```

## 5. Ajustar
Cuando el usuario vuelva (o pregunte cómo viene):

- marcá lo hecho y mirá qué quedó sin hacer, sin reproche: preguntá qué pasó, porque eso dice cómo corregir el plan
  (sesiones muy largas, días que no puede, un tema que llevó el doble);
- leé `progreso.md`: los resultados de simulacros y prácticas cambian los pesos;
- reprogramá lo que falta en el tiempo que queda. Si ya no entra, decilo y proponé el recorte;
- anotá en «Lo que fui aprendiendo» del perfil lo que el plan mostró sobre cómo estudia.
