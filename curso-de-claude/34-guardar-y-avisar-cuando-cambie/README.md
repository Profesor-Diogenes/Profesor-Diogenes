# Curso de Claude 34: guardar lo que sacas de una web y que te avise cuando cambie

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un scraper que solo mira una vez no sirve de mucho. Este **vigilante** lee la web, **guarda cada pasada con su fecha y hora** (sin machacar la de ayer), **compara** con la anterior y te manda a tu bot de Telegram **solo lo nuevo**: una fila que no estaba o un precio que ha bajado, con el enlace para verlo. Con **tus condiciones** (solo por debajo de tal precio, solo si sale una palabra). Y si un día **no puede leer la web**, no se calla: te manda un aviso distinto, para que no creas que no hay novedades.

De ejemplo lee la web de prácticas [books.toscrape.com](https://books.toscrape.com/) (libros con título y precio, hecha para aprender).

## La frase para Claude

> Haz que este programa lea la web una vez al día, guarde cada pasada con su fecha, compare con la anterior y me avise por Telegram solo de lo nuevo. Si un día no puede leerla, que me lo diga también.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedirle el programa con la frase. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Un scraper que ya lea tu web**: **Curso de Claude 32: tu primer scraper (en una web de prácticas)** → [`curso-de-claude/32-tu-primer-scraper`](../32-tu-primer-scraper/) (y si tu web se rellena después de cargar, **Curso de Claude 33: un navegador que va solo para las webs que se rellenan (Playwright)** → [`curso-de-claude/33-navegador-que-va-solo-playwright`](../33-navegador-que-va-solo-playwright/)). Antes de vigilar una web, mira qué permite: **Curso de Claude 31: qué es un scraper y qué se puede leer de una web** → [`curso-de-claude/31-que-es-un-scraper`](../31-que-es-un-scraper/).
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather`: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), con capturas en el vídeo **Curso de Claude 18.2: tu primer bot de Telegram** (paso a paso) y el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial).
- **Tu número de chat** (`TELEGRAM_CHAT_ID`), para que el aviso te llegue a ti. Lo saca `python aviso.py chat_id` del capítulo 18, y lo explica **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/) y el short *Cada mensaje lleva quién lo manda*.
- **Que siga solo** (opcional): un ordenador que esté encendido y el vigilante como servicio: **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`curso-de-claude/21-bot-24-horas`](../21-bot-24-horas/).
- **Dónde guardar la clave sin que te la roben** (el `.env`): **Curso de Claude 35: qué es una API y cómo guardar sus claves sin que te las roben** → [`curso-de-claude/35-que-es-una-api-y-guardar-claves`](../35-que-es-una-api-y-guardar-claves/).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `vigilante.py` | Lee la web, guarda la pasada, compara con la anterior y te avisa de lo nuevo (o de que no ha podido leer). Arriba del todo: la web, cuántas páginas, **tus condiciones** y dónde busca. |
| `.env.ejemplo` | La plantilla del archivo de secretos: la clave del bot y tu número de chat. |
| `requirements.txt` | Las librerías que hacen falta. |

Las pasadas se guardan solas en `datos/pasadas/`, una por archivo, con la fecha y la hora en el nombre (`2026-11-10_080000.csv`). Se abren con Excel.

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Copia `.env.ejemplo` a `.env`** y pon la clave de tu bot (`TELEGRAM_TOKEN`) y tu número de chat (`TELEGRAM_CHAT_ID`).

**3. La primera pasada** (en Mac y Linux, `python3` en vez de `python`):

```
python vigilante.py
```

Si va bien:

```
[2026-11-10 08:00] Leyendo https://books.toscrape.com/ (2 páginas)...
[2026-11-10 08:00] Guardada la pasada: 40 elementos en datos/pasadas/2026-11-10_080005.csv
[2026-11-10 08:00] Primera pasada: no hay con qué comparar todavía.
```

y te llega al móvil `✅ Vigilante en marcha. Primera pasada guardada: 40 elementos...`. Así sabes que el aviso funciona.

**4. Las siguientes pasadas.** Vuelve a lanzarlo: si nada ha cambiado, sale `Sin novedades que cumplan tus condiciones. No te molesto.` y no te llega nada. Si hay algo nuevo, te llega así:

```
Novedades en https://books.toscrape.com/:

🆕 A Light in the Attic — 51.77
https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html

⬇️ Soumission: de 99.99 a 50.10
https://books.toscrape.com/catalogue/soumission_998/index.html
```

`python vigilante.py ver` te dice cuántas pasadas llevas guardadas y cuántos elementos tiene cada una.

**5. Tus condiciones** (que no te avise de tonterías). Al principio de `vigilante.py`:
- `PRECIO_MAX = 20.0` → solo te avisa de lo que cueste menos de 20.
- `PALABRAS = ["history"]` → solo si el título lleva alguna de esas palabras.

Déjalos en `None` y `[]` para que te avise de todo lo nuevo.

**6. Para tu web.** La web de ejemplo casi no cambia: es de prácticas. Para la tuya, pásale a Claude este programa y la frase del vídeo: cambiará `WEB` y las líneas de *DÓNDE BUSCA*. Antes, mira sus normas y su `robots.txt` (capítulo 31).

**7. Que lo lance solo una vez al día.** No hace falta mirar cada minuto: para casi todo, una vez al día va de sobra y la web ni se entera. Dos maneras:
- **Que lo lance tu sistema a una hora** (el programa hace una pasada y termina):
  - **Windows**: Programador de tareas → Crear tarea básica → Diariamente a las 8:00 → programa `python`, argumentos `vigilante.py`, "Iniciar en": esta carpeta.
  - **Mac / Linux**: `crontab -e` y añade `0 8 * * * cd /ruta/a/esta/carpeta && python3 vigilante.py` (cambia la ruta por la tuya).
- **Como un servicio que arranca solo y se levanta si se cae**, igual que el bot del capítulo 21: el programa se queda encendido y hace una pasada cada día a la hora que digas.
  ```
  python vigilante.py siempre 08:00
  ```
  Usa las fichas del [capítulo 21](../21-bot-24-horas/) cambiando `bot.py` por `vigilante.py siempre 08:00`. Si una pasada revienta por algo raro, te avisa y lo vuelve a intentar al día siguiente.

## Cómo lo compruebas

- **Que avisa de lo nuevo**: tras dos pasadas, abre el último archivo de `datos/pasadas/` con el Bloc de notas (en Mac, TextEdit), **borra dos filas** y guárdalo. Lanza `python vigilante.py`: te tienen que llegar esas dos como `🆕`. Cambia un precio a 99.99 en el último archivo, lanza otra vez, y te llega `⬇️ ... de 99.99 a ...`.
- **Que no falla en silencio**: cambia `WEB` por una dirección que no exista (por ejemplo `https://books.toscrape.com/no-existe/`) y lánzalo. Te tiene que llegar `⚠️ Hoy NO he podido leer ...: la página 1 contesta con el código 404. No es que no haya novedades: hay que revisarlo.` Ese día **no se guarda** una pasada vacía, así que mañana compara con la última buena. Vuelve a poner la dirección buena.
- Si el que falla es Telegram (clave mal puesta, chat equivocado), lo dice bien alto en la terminal: `❌ Telegram no acepta el aviso: ...` y el programa termina con error, para que lo veas en el registro del servicio.

## Los tres fallos

1. **Guardar solo lo último y no poder comparar.** Cada pasada va a su propio archivo con la fecha: la de ayer no se machaca.
2. **Avisar de todo.** A la semana dejas de mirarlo. Solo lo nuevo, y con tus condiciones (`PRECIO_MAX`, `PALABRAS`).
3. **Que el programa falle en silencio.** Si no puede leer la web, te manda `⚠️ Hoy NO he podido leer`. Si no hay aviso, es que no hay novedades; no que se haya roto.

---

Esto no es consejo financiero y aquí no se señala a nadie.
