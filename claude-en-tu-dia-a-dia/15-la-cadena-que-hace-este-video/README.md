# Claude en tu día a día 15: la cadena de programas que hace este vídeo de punta a punta

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Cómo se monta, con Claude, una cadena de programas que hace un vídeo de punta a punta: **guion → voz por trozos → transcripción en la gráfica → anclas sin números → fotos por lote aprobadas desde el móvil → montaje una sola vez y comprobado → publicar y guardar**. Una persona solo revisa dos cosas: las fotos y el vídeo final. **Nada se publica sin que lo vea.**

Aquí tienes la cadena explicada y los dos programas que la vigilan: uno que **revisa el guion** antes de pasarlo a la voz, y otro que **comprueba las anclas antes de montar y el vídeo después**. Cada eslabón grande (voces, transcripción, fotos, publicar, guardar) tiene su propio capítulo, enlazado abajo.

## La frase para Claude

> Ayúdame a montar una cadena para hacer vídeos: guion, voz por trozos, transcripción en la gráfica, anclas sin números, fotos por lote que apruebo desde Telegram y montaje una sola vez, comprobado. Nada se publica sin que yo lo vea.

## La cadena, eslabón a eslabón

1. **El guion.** Escrito con Claude y con la fuente entera delante (el método del [capítulo 14](../14-resumenes-de-libros-sin-inventar/)). Dos piezas: un **gancho** corto, de treinta segundos como mucho, y el **cuerpo**. Las cifras, en letra, y las siglas, como suenan, porque lo va a leer una voz. → `revisa_guion.py`
2. **La voz, por trozos.** El guion pasa a la voz por trozos encadenados. Se mide el tono de cada trozo, y el que se desvía se rehace solo. Si la velocidad cambia de un trozo a otro, primero se iguala en tu ordenador, sin volver a pagar la voz. Las voces y sus claves: **Claude en tu día a día 13** (abajo).
3. **La transcripción, en la gráfica.** El audio se transcribe con [Whisper](https://github.com/openai/whisper) en la tarjeta gráfica de casa, nunca en el procesador. Así sabes en qué segundo se dice cada palabra.
4. **Las anclas, sin números.** Cada imagen entra en una frase concreta del guion: su **ancla**, de cinco palabras o más. **Nunca con números**: la transcripción escribe las cifras con números y el guion las tiene en letra, y no casan. Cada ancla tiene que salir **una sola vez**. La primera imagen va en el segundo cero, y nunca pasan más de unos cuarenta segundos sin cambiar. → `comprueba_montaje.py`
5. **Las fotos, por lote y aprobadas.** Se piden por lote y llegan al móvil por un bot de Telegram, capítulo a capítulo. Las juzga una persona, no un programa. Las malas se repiten en el siguiente lote hasta que estén todas bien. Solo entonces se monta. Es lo de **Claude en tu día a día 12** (abajo).
6. **Montar una vez, y comprobarlo.** El vídeo se monta entero una sola vez. Luego otro programa lo comprueba: que no haya huecos, que las viñetas no se pisen, que dure lo mismo que el audio y que todo esté dicho de tú. → `comprueba_montaje.py --video` y `revisa_guion.py`. Y el vídeo va al móvil, donde **lo miras entero**.
7. **Publicar y guardar.** Con tu visto bueno, se programa la publicación con su título, descripción, etiquetas y miniatura. Una vez subido, todo el material se comprime y va a un disco de casa, y **solo después de comprobar la copia** se borra del ordenador.

## Lo que necesitas antes

- **Una cuenta de Claude** (vale la gratis), para que te ayude a montar cada eslabón con la frase. Cómo se crea y qué plan te sirve: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../../curso-de-claude/01-que-es-claude/). Para que Claude trabaje directamente en el ordenador donde vive la cadena: **Curso de Claude 16: conecta Claude a tu servidor para que trabaje él** → [`curso-de-claude/16-conecta-claude-a-tu-servidor`](../../curso-de-claude/16-conecta-claude-a-tu-servidor/), con sus normas en **Curso de Claude 17: las normas para que Claude no te reviente el servidor** → [`curso-de-claude/17-normas-para-no-reventar-el-servidor`](../../curso-de-claude/17-normas-para-no-reventar-el-servidor/).
- **Python 3.10 o más nuevo** (gratis), para los dos programas de esta carpeta. Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **ffmpeg** (gratis), para medir el vídeo y el audio (y lo necesita Whisper). Web oficial: [ffmpeg.org/download.html](https://ffmpeg.org/download.html). Como lo dice el README oficial de Whisper: en Ubuntu, `sudo apt update && sudo apt install ffmpeg`; en Mac, con [Homebrew](https://brew.sh/), `brew install ffmpeg`; en Windows, con [Chocolatey](https://chocolatey.org/) `choco install ffmpeg` o con [Scoop](https://scoop.sh/) `scoop install ffmpeg`. Para comprobarlo: `ffprobe -version`.
- **La voz** (de pago): un servicio de voces con su clave y sus créditos. Cuáles hay y cómo se sacan sus claves: **Claude en tu día a día 13: las APIs de fotos y voces que usamos, y cómo pedírselas a Claude** → [`claude-en-tu-dia-a-dia/13-apis-de-fotos-y-voces`](../13-apis-de-fotos-y-voces/). El alta, la clave y los créditos salen con capturas en el vídeo **Claude en tu día a día 15.2: tu cadena de vídeos** (paso a paso).
- **Whisper** (gratis, sin alta ni clave): se instala con `pip install -U openai-whisper` (más ffmpeg). Cada modelo pide una memoria de gráfica distinta (tabla *Available models and languages* en su [README oficial](https://github.com/openai/whisper)). Cómo transcribir en tu ordenador sin ahogarlo, esperando turno si la gráfica está ocupada: **Claude en tu día a día 28: tus audios pasados a texto en tu ordenador sin subirlos a nada** → [`claude-en-tu-dia-a-dia/28-audios-a-texto-en-tu-ordenador`](../28-audios-a-texto-en-tu-ordenador/).
- **Las fotos por lote, aprobadas desde Telegram**: **Claude en tu día a día 12: fotos por lotes a mitad de precio y aprobadas desde el móvil** → [`claude-en-tu-dia-a-dia/12-fotos-por-lotes`](../12-fotos-por-lotes/). El bot y su clave: **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../../curso-de-claude/18-tu-primer-bot-de-telegram/) y el vídeo **Curso de Claude 18.2: tu primer bot de Telegram** (paso a paso).
- **Publicar y guardar**: la miniatura, **Claude en tu día a día 29: miniaturas automáticas que nunca tapan la cara** → [`claude-en-tu-dia-a-dia/29-miniaturas-automaticas`](../29-miniaturas-automaticas/); la publicación programada en YouTube, **Claude en tu día a día 30: tus vídeos programados solos, también los ocultos** → [`claude-en-tu-dia-a-dia/30-videos-programados-y-ocultos`](../30-videos-programados-y-ocultos/); y la copia al disco de casa antes de borrar, **Claude en tu día a día 22: pasar lo viejo de tu servidor al disco de casa sin perder nada** → [`claude-en-tu-dia-a-dia/22-del-servidor-al-disco-de-casa`](../22-del-servidor-al-disco-de-casa/).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `revisa_guion.py` | Antes de la voz: gancho de 30 s como mucho, cifras en letra, siglas como suenan y nada de «usted». |
| `comprueba_montaje.py` | Antes de montar: cada ancla, de 5 palabras o más, sin números y una sola vez en la transcripción; primera imagen en el segundo 0; nunca más de 40 s sin cambiar; imágenes que no se pisan. Deja `tiempos.json` con el segundo de cada imagen. Después de montar (`--video`): que el vídeo dure lo que el audio. |
| `ejemplo/borrador/` | Un guion de **ejemplo** inventado (un huerto en el balcón) con cifras en número, para ver cómo salta `revisa_guion.py`. |
| `ejemplo/guion/` | El mismo guion, corregido. |
| `ejemplo/transcripcion.json` | Una transcripción de **ejemplo** con el mismo formato que deja Whisper (fíjate: escribe «4 horas» y «2 dedos» con números aunque el guion los tenga en letra). |
| `ejemplo/plan_mal.json` | Un plan de imágenes con anclas con números y una demasiado corta. |
| `ejemplo/plan_bien.json` | El plan corregido. |

## Cómo se usa

No hace falta instalar nada con `pip`: los dos programas usan solo Python. Abre una terminal en esta carpeta.

**1. Revisa el guion** (una carpeta con `gancho.txt` y `cuerpo.txt`):

```
python revisa_guion.py ejemplo/borrador
```

Sale:

```
gancho: 19 palabras ≈ 8 s  OK
cuerpo, línea 1: cifra en número «4» → escríbela en letra
cuerpo, línea 3: cifra en número «2» → escríbela en letra
2 cosas que arreglar
```

Con el corregido, `python revisa_guion.py ejemplo/guion`, sale `guion listo para la voz`. Hasta que no salga eso, no se paga la voz.

**2. Transcribe la voz con Whisper**, en la gráfica y con el segundo de cada palabra:

```
whisper voz.mp3 --model turbo --language es --word_timestamps True --output_format json --device cuda
```

Te deja `voz.json`. Si tu gráfica tiene poca memoria, usa un modelo más pequeño (`--model small`). Si no tienes gráfica, quita `--device cuda`: irá en el procesador, mucho más lento, y no lances nada más pesado a la vez (lo explica el capítulo 28).

**3. Escribe el plan de imágenes**: cada foto con su ancla, una frase de **tu guion** de cinco palabras o más, **sin números**. Mira `ejemplo/plan_bien.json`.

**4. Comprueba las anclas antes de montar:**

```
python comprueba_montaje.py ejemplo/transcripcion.json ejemplo/plan_mal.json
```

Sale:

```
FALLO foto1.png: ancla con número «tres macetas un balcón pequeño» → busca otra frase sin cifras
FALLO foto2.png: ancla con número «elige un sitio con cuatro horas» → busca otra frase sin cifras
FALLO foto3.png: ancla corta («tierra suelta»), mínimo 5 palabras
NO se monta
```

Con el plan bueno, `python comprueba_montaje.py ejemplo/transcripcion.json ejemplo/plan_bien.json`:

```
   0.00 s  foto1.png
  15.20 s  foto2.png
  18.60 s  foto3.png
  27.90 s  foto4.png
TODO OK: se puede montar (tiempos en tiempos.json)
```

Con tu transcripción, cambia `ejemplo/transcripcion.json` por tu `voz.json`.

**5. Monta una sola vez** con esos tiempos (pídeselo a Claude con la frase; el montaje depende del programa de vídeo que uses) y **comprueba el resultado**:

```
python comprueba_montaje.py voz.json plan.json --video montaje.mp4 --audio voz.mp3
```

Si el vídeo dura lo que el audio (medio segundo arriba o abajo), sale `TODO OK: el montaje dura lo que el audio`. Si no, por ejemplo: `FALLO el vídeo no dura lo que el audio (30.00 s frente a 36.55 s)` y `NO se monta`.

**6. Al móvil y míralo entero.** Solo con tu visto bueno se programa la publicación.

## Cómo lo compruebas

- Mete a propósito una cifra en número en el guion: `revisa_guion.py` tiene que saltar.
- Pon una ancla con un número, o una que salga dos veces: `comprueba_montaje.py` tiene que decir `NO se monta`.
- Mira el vídeo final en el móvil, entero: cada imagen tiene que entrar justo cuando se dice su frase.

## Los tres fallos

1. **Claude pone anclas con números, y la imagen no entra donde toca.** Corrección: anclas sin cifras (`comprueba_montaje.py` las rechaza).
2. **Lanza lo pesado en el procesador para ir avanzando, y ahoga el ordenador entero.** Corrección: solo en la gráfica, y si está ocupada, se espera turno (capítulo 28).
3. **Copia el programa de montaje de otro vídeo, se deja una línea sin cambiar y machaca el montaje anterior.** Corrección: revisar cada línea que cambia antes de lanzarlo. Pídele a Claude que te enseñe las diferencias con el del vídeo anterior (`diff` en Mac y Linux, `fc` en Windows) y que cada vídeo escriba en su propia carpeta.

---

Esto no es consejo financiero y aquí no se señala a nadie.
