---
name: guia
description: Escribe una guía de estudio en PDF para una evaluación concreta de una materia (un parcial, un recuperatorio, un final, un oral) o para un tema. Explica la teoría desde cero, o la resume para repasar si el usuario ya estudió, según el material de la cátedra; incluye los ejemplos y las evaluaciones anteriores resueltas, con fecha y con quién resolvió cada una (priorizando lo que resolvió la cátedra), y una parte para practicar. Usala cuando pidan un resumen, apunte, guía, machete o «PDF para estudiar», «preparame el parcial/final de X», resolver parciales o finales anteriores, o revisar, corregir, ampliar o actualizar una guía ya hecha.
---

# Guía de estudio en PDF

Escribís el documento del que el usuario va a estudiar para una evaluación concreta. Hay dos maneras de escribirlo,
según de dónde parta: **explicada**, para quien arranca de cero (cada tema se construye paso a paso), o **resumen**,
para quien ya estudió y quiere repasar (lo que hay que saber, sin el desarrollo). En las dos van los ejemplos de la
cátedra y después lo entrena con lo que esa cátedra tomó antes, resuelto y con el criterio con que se corrigió. Todo
citado, para que pueda confiar y volver a la fuente.

Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}` (en los ejemplos, `$P`). Si esa ruta aparece sin resolver, es la carpeta que
está dos niveles arriba de este archivo. Las referencias propias de esta skill están en `${CLAUDE_SKILL_DIR}/references/`.

Leé primero `$P/comun/base.md`, `$P/comun/frenos.md` y `$P/comun/formatos.md`. Después, recién al llegar a cada
paso: `references/contenido.md` antes de escribir, `references/latex.md` antes del primer `.tex` y
`references/revision.md` antes de revisar.

**Si solo piden revisar o corregir una guía que ya existe**, leé su carpeta y `estado.md` y andá al paso 5.

## 1. Ubicar la materia y la base
Buscá la materia en `estudio/materias.md` y leé su `MATERIA.md`, `estado.md` y `progreso.md`, y `estudio/perfil.md`.

- **Si no hay base**, o no cubre lo que hace falta (no están transcriptas las evaluaciones de esta instancia), armala
  o completala siguiendo la skill `materia` (`$P/skills/materia/SKILL.md`). La guía se escribe desde la base.
- **Si hay clases grabadas** (`clases/indice.md`), fijate cuáles tocan los temas de esta guía y si tienen ficha. Las
  que no la tienen se pueden analizar antes de escribir (skill `clases`): decilo en el freno F3, con cuántas son.
- **Si hay una guía en curso** para lo mismo en `estado.md`, ofrecé retomarla.
- Corré `bash "$P/scripts/chequeo.sh"`. Si no hay motor de LaTeX, decilo ya (freno F0): se puede escribir todo y
  compilar cuando esté instalado, pero el usuario tiene que saberlo antes.

## 2. Definir qué guía es
Necesitás saber, y preguntás solo lo que no esté en el pedido, en el perfil o en la ficha:

- **Para qué instancia** (parcial 1, recuperatorio, final, oral…) y **cuándo es**. De la instancia sale el formato
  (`MATERIA.md` y `formatos.md`); si la ficha no lo tiene con confianza, averigualo o confirmalo ahora.
- **Qué entra**: los temas de esa instancia. Si es un parcial, hasta dónde llega.
- **De dónde parte el alumno** en esta materia, porque de ahí sale **qué clase de guía es**:
  - **explicada**, si arranca de cero o fue a clase pero todavía no estudió: cada tema se construye paso a paso;
  - **resumen**, si ya estudió y necesita repasar: definiciones, métodos y un ejemplo por tema, sin el desarrollo.

  Sale del pedido («arranco de cero», «explicame todo» / «ya la estudié», «para repasar», «un machete») o del
  perfil. La palabra «resumen» sola no alcanza: mucha gente llama así a cualquier apunte. Si no queda claro,
  preguntalo, porque es lo que más cambia el documento. Se puede mezclar: un resumen con los temas flojos de
  `progreso.md` explicados. Qué cambia en cada una: «Explicada o resumen» en `references/contenido.md`.
- **Salida**: pantalla o papel, largo, soluciones al final o debajo de cada enunciado (del perfil).

Con eso definí el **alcance**: copiá a `guias/<nombre>/alcance.tsv` las filas de `evaluaciones/banco.tsv` que esta
guía tiene que cubrir. Por defecto, todas las preguntas de esa instancia (y sus recuperatorios) más las de otras
instancias que caen en los mismos temas: una pregunta de final sobre un tema del primer parcial es práctica del
primer parcial. `<nombre>` es corto y dice para qué es: `parcial1`, `final-2027-07`.

## 3. Freno F3: el plan del documento
Antes de escribir, mostrá:

- si va **explicada o como resumen**, y qué temas van distinto del resto;
- el **temario en orden**, con cuántas veces se tomó cada tema en esta instancia y cuánto lugar le vas a dar;
- las **partes** (ver abajo) y las páginas estimadas de cada una;
- qué **clases grabadas** se van a usar, y cuáles tocan estos temas pero todavía no tienen ficha;
- cuántas **evaluaciones y preguntas** entran, de qué años, y cuántas tienen resolución de la cátedra, corrección
  docente o ninguna;
- lo que **no se puede hacer bien** con el material que hay (temas sin teoría, evaluaciones ilegibles) y qué habría
  que conseguir.

El usuario aprueba o ajusta. Anotá las decisiones en `estado.md`.

Partes de una guía completa (sacá o achicá según el pedido y el formato):

1. **El examen**: qué se toma y cómo (formato, puntaje, duración, qué entra), con la evidencia, incluido lo que el
   docente dijo en clase; qué temas pesan más; cómo conviene encararlo según el formato.
2. **Teoría, tema por tema**: explicada desde cero o resumida, definiciones citadas, ejemplos de la cátedra textuales (los
   escritos y los que se dieron en clase), diagramas propios e imágenes del material, errores típicos, en qué
   insistió el docente, cómo se toma ese tema, y preguntas para probarse al final de cada uno.
3. **Evaluaciones anteriores**: los enunciados completos, con fecha e instancia, agrupados por tema o por examen.
4. **Soluciones**: cada una con quién la resolvió, el desarrollo y la cita. Por defecto en una parte separada, para
   resolver primero y corregirse después; debajo de cada enunciado si el usuario lo prefiere así.
5. **Repaso final**: una o dos páginas con lo imprescindible, y la lista de respuestas discutibles.

## 4. Escribir
Seguí `references/contenido.md` y `references/latex.md`. Las fuentes `.tex` van en `guias/<nombre>/`, un archivo por
capítulo.

**Freno F4**: si es la primera guía de esta materia, escribí y compilá primero **un capítulo de teoría completo**
(el del tema más tomado) y mostráselo al usuario antes de seguir: es más barato corregir el nivel y el estilo ahora
que en cuarenta páginas. Lo que diga va a `perfil.md`.

Después escribí el resto. Actualizá `estado.md` al terminar cada capítulo.

Reglas que no se negocian, porque el usuario va a estudiar de esto:

- **Lo de la cátedra manda.** Si la cátedra resolvió o corrigió algo, va eso, completo, con su fecha y su etiqueta.
  Un ejercicio resuelto por el docente en una clase grabada también es de la cátedra. Tu resolución solo aparece
  donde no hay una de la cátedra, verificada contra las fuentes y dicho así.
- **Nada sin fuente.** Lo que sale del material se cita. Lo que agregás para explicar y no está en el material se
  nota («la cátedra no lo desarrolla»).
- **Ejemplos y enunciados textuales**, no «ver la diapositiva 14»: el usuario estudia con la guía, no con la carpeta.
- **Al nivel que se pidió.** Explicada: cada tema se construye paso a paso para alguien que no lo vio, con sus
  porqués. Resumen: va todo lo que se toma y se saca el desarrollo. Ni un resumen apurado para quien arranca de
  cero, ni páginas de explicación para quien pidió repasar.
- **Directo al contenido**: la guía no se describe a sí misma ni explica cómo usarla; después del título va el tema.
- **Nada partido entre páginas**: un recuadro, una tabla o una figura que no entra pasa entero a la página siguiente.
- **Cada evaluación con su fecha e instancia**, y cada solución con quién la resolvió.
- En el idioma y el registro del usuario, con el vocabulario de la cátedra.

## 5. Revisar
Seguí `references/revision.md`: cobertura (cada pregunta del alcance tiene enunciado y solución con origen),
fidelidad (cada cita respalda lo que dice; ninguna respuesta contradice a la cátedra) y maqueta (se lee bien).
Primero los scripts, después la lectura.

```bash
bash "$P/scripts/compilar.sh" <guia>/guia.tex
python3 "$P/scripts/cobertura.py" <guia>/alcance.tsv <guia>/cap*.tex
python3 "$P/scripts/citas.py" <base> <guia>/auditoria/citas <guia>/cap*.tex
bash "$P/scripts/revisar_pdf.sh" <guia>/guia.pdf <guia>/auditoria/paginas
python3 "$P/scripts/maqueta.py" <guia>/guia.pdf
```
Después de la primera ronda, **freno F5**: contá qué se encontró y qué quedó dudoso, y que el usuario decida si
hace falta otra.

## 6. Entregar
Dejá el PDF con un nombre legible (`<Materia> - <título de la guía>.pdf`) en `guias/<nombre>/` y, si el perfil dice
dónde quiere las copias, ahí también. Contale al usuario:

- la ruta del PDF y cuántas páginas tiene;
- qué cubre, y cuántas preguntas resueltas hay por origen (cátedra, docente, propias);
- qué respuestas quedaron discutibles y qué no se pudo leer o verificar;
- qué material convendría conseguir para mejorarla.

Recordale que puede preguntar cualquier duda sobre la guía en la misma carpeta (skill `dudas`) y practicar con
`simulacro`. Actualizá `estado.md`. No hagas commit salvo que lo pida.

## Varias guías en un solo anillado
Para imprimir varias guías juntas, con cada portada del lado derecho y los márgenes del lado correcto:

```bash
python3 "$P/scripts/unir_anillado.py" "Guías.pdf" --blanca <pdf con una página en blanco> \
   --portada guia-a.pdf:1 --cuerpo guia-a.pdf --saltear 1 \
   --portada guia-b.pdf:1 --cuerpo guia-b.pdf --saltear 1
```
Solo tiene sentido en la versión para papel. El script avisa en qué páginas insertó blancas.
