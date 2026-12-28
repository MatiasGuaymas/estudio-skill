# La ficha de una clase: cómo se escribe y cómo se reparte

Este archivo es el instructivo de quien escribe fichas: vos, o un subagente al que le pasás este archivo junto con
los datos de la materia (más abajo, «Para repartirlas»). La ficha es contexto de estudio: guarda, ordenado y
corregido, **lo que se dijo en la clase junto con lo que se veía en pantalla en ese momento**, y marca qué agrega al
material escrito. Las otras skills la leen para explicar temas, armar guías y responder dudas, así que tiene que
ser fiel y verificable.

## Con qué se trabaja

| Qué | Dónde |
|---|---|
| Lo que se dijo: un renglón cada 6 a 20 segundos, `[12:34] texto` | `<base>/texto/<id>.txt` |
| Lo que se vio: un cuadro por cada cambio de pantalla | `<base>/clases/<id>/c-*.jpg` |
| Desde y hasta qué minuto estuvo cada cuadro en pantalla | `<base>/clases/<id>/cuadros.tsv` |
| Los cuadros de a doce, con el minuto sobre cada uno | `<base>/clases/<id>/mosaico-N.jpg` |
| El material escrito que la clase recorre, con una marca por página | `<base>/texto/<id de la fuente>.txt` |
| Título, fecha, docente y serie de cada clase (columna `nota`) | `<base>/fuentes.tsv` |

## Cómo trabajar cada clase

1. Leé la **transcripción entera**.
2. Mirá **todos los mosaicos**. Abrí en grande los cuadros donde haya que leer algo que importa: un pizarrón, un
   comando y su salida, una captura, un diagrama, una tabla, una cuenta.
3. Cruzá `cuadros.tsv` con la transcripción: qué se decía mientras se veía cada cosa. Ese cruce da las filas del
   «Recorrido».
4. Ubicá qué material recorre: buscá con `grep` en los textos de la base el título o una frase de la diapositiva
   que se ve, y anotá fuente y páginas (`T05 · p. 12–15`). Si las diapositivas del video son otra versión de las de
   la base y el contenido coincide, citá la página de la base y aclaralo. Si no están en ninguna fuente, decilo.
5. Escribí `<base>/clases/<id>.md`.

## Formato

```markdown
# V16 · DNS 1: nombres, jerarquía y zonas
- fuente: V16 · «título original» · fecha de la clase o de subida · docente: (si se sabe) · duración: 11:07
- tipo: teórica | práctica | consulta | repaso para el parcial 1 | ejemplo en consola | demostración
- transcripción: Whisper, calidad buena | regular (qué falla) · cuadros: 14 (5 abiertos en grande)
- recorre: T05 · p. 3–9 | no usa material de la base

## Recorrido
| Minuto | Tema | En pantalla | Qué se dijo |
|---|---|---|---|
| 0:00–1:40 | Para qué existe el DNS | T05 · p. 3 (`c-0h01m38.jpg`) | Los nombres son para las personas y las direcciones para las máquinas; el DNS es la base distribuida que traduce unos en otras |

## Qué agrega a lo escrito
- [V16 · 3:20] …

## Ejemplos y ejercicios resueltos en clase
### Consulta iterativa paso a paso [V16 · 5:10–8:40]
(enunciado, desarrollo con lo que se ve en pantalla más lo dicho, y resultado)

## Lo que dijo sobre la evaluación
## En qué insistió y qué errores marcó
## Correcciones al material escrito
## Avisos de la cursada
## Preguntas de alumnos que aclaran algo
## Figuras que conviene reutilizar
## Dudas de transcripción
```

- **El título** lleva el id y un nombre que diga de qué trata la clase, no solo el nombre del archivo o del video.
- **«Recorrido» es el centro de la ficha.** Una fila cada vez que cambia lo que se ve o el tema: en un video corto,
  más o menos una por minuto o por diapositiva; en una clase larga, una por diapositiva o por bloque. «En pantalla»
  dice qué se veía y con qué archivo de cuadro. «Qué se dijo» cuenta la explicación con su contenido (definiciones,
  razones, valores, pasos, comparaciones): tiene que poder estudiarse desde ahí. Dos a cinco oraciones por fila.
- **«Qué agrega a lo escrito»**: lo que no está en el material o lo precisa. Ejemplos, analogías, aclaraciones,
  casos límite, criterios prácticos, advertencias. Cada punto con su minuto.
- **«Ejemplos y ejercicios resueltos»**: completos. Lo escrito en el pizarrón, los comandos y las salidas van tal
  como se leen en el cuadro, en bloque de código, con lo que el docente explicó de cada parte. Si es un ejercicio
  de una práctica o de una evaluación de la base, decí cuál.
- **«Lo que dijo sobre la evaluación» va siempre.** Si no dijo nada, «Nada». Si dijo algo, textual y entre comillas
  con su minuto, solo si la transcripción es clara; si no, contá lo que se entiende y mandalo a «Dudas de
  transcripción». Las demás secciones se omiten si quedan vacías.
- **Cada dato con su minuto**: `[V16 · 12:34]`, el del renglón de la transcripción donde empieza.
- **Comillas angulares («…») solo para lo literal**: palabras tal como están en la transcripción, o un rótulo que se
  lee en pantalla. Lo que contás con tus palabras va sin comillas.
- **«Figuras que conviene reutilizar»**: los cuadros que valdría la pena poner en una guía, con el archivo y qué
  muestran.
- **Si una clase repite a otra** (la misma grabación, entera o en parte), no dupliques: remití a la otra ficha para
  ese tramo y registrá solo las diferencias.

## Verificar

- No se escucha el audio: se lee lo que entendió un programa. **Números, fechas, direcciones, nombres de comandos,
  siglas y fórmulas se comparan con el cuadro de ese minuto o con el material.** Si el cuadro y la transcripción no
  coinciden, vale el cuadro. Lo que no tiene respaldo escrito va marcado «según la transcripción».
- **Los términos mal transcriptos se corrigen en la ficha** con el vocabulario del material. El archivo de la
  transcripción no se toca. Los que se repiten se listan en «Dudas de transcripción» («X» es «Y»), para que quien
  busque en la transcripción sepa cómo quedó escrito.
- **No se completa con lo que uno sabe del tema.** La ficha registra lo que dijo y mostró la cátedra. Si algo que se
  dijo parece un error, no se corrige en silencio: va a «Dudas de transcripción» con lo que dice el material.
- **La transcripción no dice quién habla.** Una pregunta de un alumno no es la cátedra. Si no queda claro quién lo
  dijo, no se le atribuye al docente. Sin nombres de alumnos («un alumno pregunta…»).
- Si un docente corrige una diapositiva, un apunte o un enunciado, va a «Correcciones al material escrito» con la
  fuente y la página.

## Para repartirlas

Una clase larga por subagente, o una serie de videos cortos del mismo tema (hasta una hora de grabación en total
es una buena medida). Al subagente se le pasa la ruta de este archivo y, en el pedido:

- la ruta de la base y **qué clases le tocan**, con la serie y la fuente escrita que recorren;
- cómo son esas clases (grabación de pantalla o filmación, un docente o varios, de qué cursada, si preguntan
  alumnos) y qué valen sus avisos (de este año o de otro);
- una **ficha ya revisada** como modelo, cuando exista;
- los límites: escribe solo las fichas que le tocan, lee solo dentro de la base, no baja nada, no usa git, y si
  amplía un cuadro para leerlo guarda la copia fuera de la base;
- qué devolver: un informe corto con las fichas escritas, **todo lo que se dijo sobre evaluaciones** (cita y
  minuto), las correcciones al material, las dudas que conviene que una persona escuche y los problemas (cuadros
  que faltan, algo ilegible, una transcripción mala).

Hacé primero una tanda de prueba y revisala antes de largar el resto.

## Revisar lo que vuelve

Antes de dar una ficha por buena:

- cada cita `[id · minuto]` tiene un renglón de la transcripción en ese minuto, y ninguna pasa la duración;
- el «Recorrido» cubre la clase de punta a punta, sin huecos largos;
- los cuadros nombrados existen, y las páginas citadas existen en esa fuente;
- lo que está entre comillas está tal cual en la transcripción (o es un rótulo de la pantalla);
- abrí dos o tres cuadros y comparalos con lo que la ficha dice que muestran;
- **lo que dice sobre la evaluación se lee siempre en el tramo original** antes de llevarlo a `clases/indice.md` y
  a `MATERIA.md`.
