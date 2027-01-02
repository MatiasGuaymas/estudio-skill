# Estudio

Plugin de [Claude Code](https://claude.com/claude-code) para estudiar materias universitarias: prácticas, parciales,
finales y orales, de cualquier materia y con cualquier forma de evaluación.

La idea es una sola: **estudiar con lo que tu cátedra enseña y con lo que tu cátedra toma**. El plugin arma una vez
el contexto de cada materia a partir de tu material (teorías, prácticas, bibliografía, parciales y finales
anteriores, y las clases grabadas) y sobre eso hace todo lo demás.

## Cómo se ve una guía

<p>
  <img src="docs/muestra-portada.png" width="32%" alt="Portada de la guía">
  <img src="docs/muestra-indice-y-examen.png" width="32%" alt="Índice, ficha del examen y qué temas pesan más">
  <img src="docs/muestra-teoria.png" width="32%" alt="Teoría: definiciones, idea clave, un diagrama y un error típico">
</p>
<p>
  <img src="docs/muestra-imagenes-y-recuadros.png" width="32%" alt="Una diapositiva de la cátedra, un ejemplo textual y los errores que más descuentan">
  <img src="docs/muestra-formulas-y-graficos.png" width="32%" alt="Una captura, fórmulas, una tabla y un gráfico">
  <img src="docs/muestra-examenes-y-soluciones.png" width="32%" alt="Enunciados de exámenes anteriores y soluciones con quién las resolvió">
</p>

Son páginas de la [guía de muestra](docs/muestra.pdf) (PDF, 11 páginas). En la muestra la teoría es real, pero las
fuentes citadas, las fechas y los enunciados de examen son inventados. El diseño no usa color: cada pieza se
reconoce por el marco y el peso de la letra, y la etiqueta negra queda para lo que hay que encontrar rápido (la
definición, la respuesta, el error típico), así que impresa en blanco y negro se lee igual.

## Qué hace

| Skill | Para qué | Pedidos típicos |
|---|---|---|
| `materia` | Arma el contexto de una materia: inventario del material, texto para buscar y citar, evaluaciones anteriores transcriptas y una ficha de cómo se evalúa | «prepará Redes», «agregué material nuevo» |
| `clases` | Analiza las clases grabadas completas: transcribe lo que dice el docente con el minuto de cada frase, saca lo que se ve (diapositivas, pizarrón, gráficos) y deja una ficha por clase que cruza lo dicho con lo visto | «analizá esta playlist», «qué dijo el profe sobre el parcial» |
| `guia` | Escribe la guía de estudio en PDF para una evaluación concreta | «haceme la guía para el primer parcial» |
| `practica` | Te acompaña en un trabajo práctico: pistas, corrección o resolución explicada | «ayudame con la práctica 3» |
| `simulacro` | Te toma examen con el formato real (escrito, práctico, opción múltiple u oral) y te corrige | «tomame un parcial», «tomame oral» |
| `dudas` | Responde dudas según el material de tu cátedra, citando dónde está | «no entiendo por qué…» |
| `plan` | Arma el plan de estudio desde las fechas y lo que te falta | «armame un plan para los finales» |

### La guía en PDF

- **Explicada o resumen, según de dónde partís.** Si arrancás de cero, explica tema por tema y paso a paso, con los
  porqués. Si ya estudiaste, arma un resumen para repasar: definiciones, métodos y un ejemplo por tema, sin el
  desarrollo. Se puede mezclar: resumen de todo y explicado lo que tenés flojo.
- Con las **definiciones y los ejemplos de la cátedra** reproducidos enteros, diagramas propios e imágenes recortadas
  del material (una diapositiva, un pizarrón, una captura).
- **Todas las evaluaciones anteriores resueltas**, cada una con su fecha y con **quién la resolvió**: la cátedra, la
  corrección de un docente, o una resolución propia verificada contra las fuentes. Lo que resolvió la cátedra manda.
- **Para practicar**: los enunciados van primero y las soluciones aparte, con la página de cada una. Y preguntas
  de repaso al final de cada tema.
- **Todo citado** a la diapositiva, la página del libro o el examen de donde sale.
- Se adapta al **formato de la evaluación**: no es lo mismo preparar un práctico de ejercicios que un oral.
- Para leer en **pantalla** o para **imprimir** (blanco y negro, doble faz, anillado). Ningún recuadro, tabla ni
  figura queda partido entre dos páginas.
- **Va directo al contenido**: debajo de cada título está el tema o el examen, sin párrafos que expliquen el
  documento.
- Se **revisa sola** antes de entregarse: que no falte ninguna pregunta y que cada cita respalde lo que dice.

### Las clases grabadas

Lo que el docente dice en clase no está en ningún PDF: qué toma, en qué insiste, qué corrige de sus propias
diapositivas. Le pasás los videos o audios de tu carpeta, o el enlace de un video o de **la lista entera** de
YouTube, y:

- **Transcribe cada clase** con el minuto de cada frase. Usa los subtítulos si los tiene; si no, transcribe en tu
  máquina con Whisper (nada se sube a ningún lado).
- **Saca lo que se ve**: un cuadro por cada cambio de diapositiva, de pizarrón o de pantalla, con su último
  estado y el minuto en que estuvo, para saber qué había adelante mientras se explicaba cada cosa y leer lo que no
  está en ningún PDF (un ejercicio resuelto a mano, un gráfico, una demostración).
- **Busca dónde se habló del examen**: «esto se toma», «esto no entra», «ojo con este error», fechas y avisos.
- **Deja una ficha por clase** que cruza, tramo por tramo, lo que se dijo con lo que se veía en ese momento, y
  marca lo que agrega a lo escrito: qué dijo de la evaluación, los ejemplos y ejercicios que resolvió, las
  correcciones al material. Un ejercicio que resolvió el docente cuenta como resolución de la cátedra.
- Todo queda **citado por minuto** (`[V05 · 41:05]`), y las guías, las dudas y los simulacros lo usan.

Por defecto analiza todas las clases completas. Antes de procesar te muestra cuántas clases y cuántas horas son, y
si son muchas te propone el orden: primero las de la próxima evaluación y las de repaso, después el resto.

### Cómo trabaja

- **No le importa cómo tengas ordenadas las carpetas.** Explora, clasifica y te pregunta lo que no pueda deducir. No
  mueve ni renombra nada tuyo: solo agrega una carpeta `estudio/` con su trabajo.
- **Distingue en qué confiar**: material de la cátedra, correcciones docentes, bibliografía y resoluciones de
  alumnos no valen lo mismo, y siempre te dice de dónde sale cada cosa.
- **Frena antes de lo caro.** Te muestra qué encontró y qué va a hacer antes de leer cientos de páginas o de
  escribir una guía entera, y te deja ajustar. Si se corta una sesión, retoma donde quedó.
- **Te conoce**: guarda cómo estudiás y cómo querés las cosas, para no preguntártelo cada vez.

## Instalación

En Claude Code:

```
/plugin marketplace add MatiasGuaymas/estudio-skill
/plugin install estudio@estudio-skill
```

Para usarlo desde una copia local (por ejemplo, para modificarlo), el origen es la carpeta:

```
/plugin marketplace add /ruta/a/estudio-skill
/plugin install estudio@estudio-skill
```

Al instalar podés elegir el alcance: para todo tu usuario, o solo para un proyecto (la carpeta donde estudiás). Desde
la terminal, estando en esa carpeta: `claude plugin install estudio@estudio-skill --scope project`.

Si lo modificás, `/reload-plugins` toma los cambios.

## Uso

Abrí Claude Code en la carpeta donde tenés tus materias y pedí lo que necesitás con tus palabras. Un recorrido típico:

1. «Prepará Redes» → explora tus carpetas, te muestra qué encontró y arma la base de la materia.
2. «Sumá las clases de esta lista: <enlace>» → te muestra cuántas son y cuánto duran, y las transcribe y analiza.
3. «Haceme la guía para el primer parcial» → te propone el temario, lo ajustás y escribe el PDF.
4. Estudiás con el PDF y preguntás tus dudas en la misma carpeta.
5. «Tomame un simulacro» → te toma examen y te dice qué reforzar.

También podés invocar cada skill por su nombre: `/estudio:materia`, `/estudio:clases`, `/estudio:guia`,
`/estudio:practica`, `/estudio:simulacro`, `/estudio:dudas`, `/estudio:plan`.

## Requisitos

| Para | Necesitás |
|---|---|
| Armar la base, practicar, responder dudas | Python 3 y poppler |
| Compilar las guías a PDF | Un motor de LaTeX: Tectonic (liviano), o XeLaTeX de TeX Live / MacTeX |
| Convertir pptx o docx a PDF (solo si tenés material así) | LibreOffice |
| Bajar carpetas de Google Drive (opcional) | `uv` o `pipx` |
| Clases grabadas (solo si tenés videos o audios de clases) | `ffmpeg`, y `uv` (o `pipx`) |

`scripts/chequeo.sh` te dice qué tenés, qué falta y cómo instalarlo en tu sistema.

Para las clases grabadas no hay que instalar nada más: con `uv`, el plugin ejecuta al vuelo `yt-dlp` (para leer
enlaces y bajar subtítulos) y Whisper (para transcribir lo que no tiene subtítulos: `mlx-whisper` en Mac con Apple
Silicon, `faster-whisper` en el resto). La primera transcripción con Whisper baja el modelo (1,6 GB el que usa por
defecto) a la caché de Hugging Face. Para YouTube conviene tener además `deno` o `node`. Los videos que piden
iniciar sesión no se leen desde el enlace: bajalos a la carpeta.

Probado en macOS (Apple Silicon) con Tectonic. Los scripts son Bash y Python, así que deberían andar igual en
Linux y en Windows con WSL. Las guías usan IBM Plex Sans e IBM Plex Mono: Tectonic las baja solo y TeX Live las trae en el paquete
`plex`. Si no están, se compila igual con TeX Gyre, que viene con cualquier instalación de TeX.

## Qué hay adentro

```
skills/         una carpeta por skill (materia, clases, guia, practica, simulacro, dudas, plan)
comun/          lo que comparten todas: forma de la base, en qué confiar, formatos de evaluación, frenos, perfil
scripts/        exploración, extracción de texto, clases grabadas (listar, transcribir, cuadros), recortes de
                imágenes, verificación de citas y de cobertura, compilación, revisión, anillado
latex/          plantilla de las guías, con un ejemplo corto que compila y una muestra larga (latex/muestra/)
                para ver el estilo completo
docs/           la muestra compilada y las imágenes de este README
```

## Cómo contribuir

- Darle estrella (Star) al repositorio.
- Seguirme en GitHub.
- Si encontrás un error o se te ocurre una mejora, abrir un [issue](https://github.com/MatiasGuaymas/estudio-skill/issues).
- Si el plugin te fue útil, podés invitarme un **[Cafecito](https://cafecito.app/matiasguaymas)**.

## Autor

[Matías Guaymas](https://www.linkedin.com/in/matiasguaymas/)

## Licencia

[MIT](LICENSE): podés usarlo, modificarlo y compartirlo, manteniendo el aviso de copyright.

## Créditos

Basado en [final-boss-skill](https://github.com/fededobal/final-boss-skill) de fededobal, que hacía guías para
finales. De ahí vienen la idea de estudiar según cómo pregunta la cátedra, la regla de fuentes de verdad, la
verificación con scripts antes que con el modelo y el punto de partida de la plantilla LaTeX y de los scripts.
