# Revisión de una guía: cobertura, fidelidad y maqueta

El usuario va a estudiar de esta guía y a confiar en lo que dice. La revisión responde tres preguntas:

- **A. Cobertura**: ¿puede practicar todo lo que se tomó, solo con la guía?
- **B. Fidelidad**: ¿hay algo que contradiga a la cátedra o que no esté respaldado por lo que cita?
- **C. Maqueta**: ¿se lee bien?

Primero lo mecánico (scripts), después la lectura, y la lectura solo sobre lo que el script marcó o no puede
decidir. Las reglas sobre qué es fuente de verdad están en `comun/base.md` («En qué confiar»). `$P` es la raíz del
plugin, `<base>` la carpeta `estudio/` de la materia y `<guia>` la carpeta de la guía.

Antes de la primera ronda, copiá los `.tex` a `<guia>/auditoria/antes/`: sirve para ver qué cambió y para limitar
las rondas siguientes a eso.

## A. Cobertura
```bash
python3 "$P/scripts/cobertura.py" <guia>/alcance.tsv <guia>/cap*.tex
```
Por cada pregunta del alcance dice si tiene enunciado, si tiene solución (y con qué origen) y si la frase textual
del banco aparece. También lista ids que están en la guía y no en el alcance (casi siempre, mal escritos), orígenes
inválidos y cada `\dudosa`.

1. **Sin enunciado o sin solución**: se agregan desde la transcripción, en el lugar que les toca por tema.
2. **Frase PARCIAL**: mirá el enunciado; suele estar resumido o con otra redacción. Tiene que quedar textual.
3. **Bien puestas** (esto se lee, capítulo por capítulo, contra las transcripciones y no contra los originales):
   - el enunciado está completo: incisos, opciones, datos, código, figuras;
   - el encabezado muestra la fecha y la instancia correctas (`\defexamen`);
   - el enunciado **no delata** la respuesta;
   - el origen de cada solución es el verdadero: lo etiquetado `catedra` es de verdad la resolución de la cátedra y
     está completa; lo `docente` refleja la corrección; lo `propia` cita con qué se verificó;
   - si la consigna pedía un diagrama, un código o un desarrollo, la solución lo tiene;
   - las preguntas idénticas están una vez con todas sus fechas, y las variantes, juntas.
4. **Discutibles**: cada `\dudosa` y cada `sinverificar` tiene su fila en la tabla de respuestas discutibles, y al
   revés.

Solo si a una transcripción le falta un dato se vuelve a abrir el original, y nada más que esa página.

## B. Fidelidad
```bash
python3 "$P/scripts/citas.py" <base> <guia>/auditoria/citas <guia>/cap*.tex
```
Deja un archivo por capítulo con el texto de cada página citada y las líneas de la guía que la citan, y un
`RESUMEN.md` con los errores seguros (fuente que no existe, página que no existe, evaluación que no existe) y las
citas que el script no puede verificar (páginas escaneadas). De una clase grabada muestra lo que se dijo alrededor
del minuto citado.

1. **Errores seguros**: se corrigen sin más.
2. **Lectura**, capítulo por capítulo, con el paquete de citas al lado:
   - ¿la página citada respalda lo que se afirma? (dato, definición, ejemplo, resultado);
   - afirmaciones centrales **sin cita** (cajas `defi`, `clave`, `trampa`, métodos, tablas de decisión): buscalas en
     `<base>/texto/` con `grep` y agregá la cita, o marcá que ninguna fuente las respalda;
   - **está al nivel que se pidió**. Guía explicada: leé cada tema como alguien que no lo vio; un término sin
     explicar, un paso salteado, una regla sin su porqué o una fórmula antes de un caso concreto se completan.
     Resumen: que no falte nada de lo que se toma (cada pregunta del banco se contesta con lo que quedó), que
     ninguna definición haya perdido una condición al acortarla y que no queden párrafos de desarrollo de más;
   - cada solución contra las fuentes: si coincide con la resolución de la cátedra o con la corrección docente
     cuando existen; si la teoría la respalda; si la misma pregunta tiene respuestas distintas en dos lugares; si
     la justificación de verdad justifica; si los cálculos dan (rehacelos);
   - ejemplos de la teoría solo mencionados y no reproducidos;
   - diferencias entre fuentes que la guía no muestra;
   - citas a clases: que lo que la guía pone entre comillas esté dicho así, que quien lo dice sea el docente y no
     un alumno, y que los términos, números y fechas tomados de la transcripción coincidan con el material escrito
     o con el cuadro de ese minuto.
3. **Páginas no verificables por script**: mirá la página como imagen.
4. **Corregir**. Cada problema se anota con: archivo y línea, fragmento exacto, reemplazo, evidencia (fuente,
   página, cita breve) y confianza. Los de confianza alta se aplican con ediciones chicas y puntuales, nunca
   reescribiendo el archivo entero. **Cambiar una respuesta** de una evaluación, o cualquier problema de confianza
   media, se decide releyendo la página de la fuente: un verificador puede equivocarse, y una respuesta mal
   «corregida» es peor que una duda marcada.
5. Volvé a correr `cobertura.py` y `citas.py`: no tiene que aparecer nada nuevo.

Si repartís la lectura entre subagentes: uno por grupo de capítulos, cada uno sobre archivos distintos, con el
instructivo común en un archivo (`<guia>/auditoria/instrucciones.md`: fuentes de verdad, convención de citas, reglas
de edición, formato del reporte) y dejando un reporte corto con **solo problemas**. Los verificadores no cambian
respuestas: proponen.

## C. Maqueta
1. `bash "$P/scripts/compilar.sh" <guia>/guia.tex`: sin errores, sin referencias sin resolver, sin caracteres
   faltantes.
2. `bash "$P/scripts/desbordes.sh" <guia>/guia.tex <guia>/cap*.tex`: corregí los desbordes que lista.
3. `bash "$P/scripts/revisar_pdf.sh" <guia>/guia.pdf <guia>/auditoria/paginas`: primero las páginas casi vacías;
   después mirá los mosaicos. No entregues con diagramas superpuestos o fuera del margen (en papel, de cualquiera
   de los dos lados), recuadros o tablas partidos entre dos páginas, piezas más altas que la página, títulos solos
   al pie de una página ni páginas casi vacías o con un hueco grande al pie.
4. Los diagramas de los temas difíciles, en grande.
5. En la versión de pantalla, probá que los enlaces enunciado ↔ solución lleven a la página correcta.
6. **Que se lea fácil**: `python3 "$P/scripts/densidad.py" --det 20 <guia>/cap*.tex` lista los párrafos largos y
   las enumeraciones corridas (no mira los enunciados, que son textuales, y cuenta cada inciso de una respuesta por
   separado). Releé cada uno con «Que se lea fácil» de `contenido.md` al lado: lo que tiene forma de lista, de
   pasos o de tabla se arma así; lo que son dos ideas se separa. No cambia el contenido ni las citas textuales,
   solo la forma. En los mosaicos, una página de texto liso es un aviso de lo mismo.
7. **Que no esté llena de etiquetas ni tenga hojas medio vacías**: `python3 "$P/scripts/maqueta.py"
   <guia>/guia.pdf` lista las páginas con más de cuatro insignias o barras negras y las que terminan antes del
   60 % del alto. Mirá cada una antes de tocar (una forma negra dentro de una figura también cuenta):
   - **recargada**: casi siempre es la misma etiqueta repetida. Un examen resuelto entero por la cátedra lleva la
     insignia una vez (`\origencomun`); una etiqueta que repite el título se saca («Las etiquetas llenas son
     pocas» en `latex.md`). Una página de soluciones cortas con una «Respuesta» por ejercicio está bien así;
   - **medio vacía** y no es fin de capítulo: reordená o ajustá el texto de alrededor («Cortes de página»).

   Después de cualquier cambio de forma (punto 6 incluido), volvé a correrlo con `--tsv` y compará con el de antes:
   la cantidad de páginas y el llenado no tienen que empeorar.
8. **Texto que habla de la guía**: buscá en los `.tex` y sacá lo que encuentres.
   ```bash
   grep -nEi 'en est[ae] (capítulo|sección|parte|guía|muestra)|est[ae] (capítulo|sección|parte) |a continuación|veremos|como (se )?vi(o|mos)|resolvé primero|cada (enunciado|solución) dice|son textuales|no hay resolución de la cátedra' <guia>/cap*.tex
   ```
   La lista no es completa: al leer, cualquier oración que describa el documento en vez de enseñar el tema se va.

## Rondas y cuándo parar
- **Primera ronda**: completa, sobre toda la guía.
- **Freno F5** después de la primera: contale al usuario qué se encontró y decidan si hace falta otra.
- **Siguientes**: solo sobre los capítulos que cambiaron (`diff -rq <guia>/auditoria/antes <guia>`), y mosaicos solo
  de sus páginas.
- **Se termina** cuando `cobertura.py` no lista faltantes, `citas.py` no lista errores seguros y una ronda de
  lectura no encuentra problemas de confianza alta.

## Reporte
Qué se revisó y qué no (por ejemplo, una fuente sin texto que no se pudo verificar), preguntas agregadas, respuestas
cambiadas (antes, después y la cita), conflictos entre fuentes y qué se recomendó, citas corregidas, y cuántas
soluciones hay de cada origen.
