# Curso de Claude 20: botones, fotos y archivos en tu bot de Telegram

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un bot que pone **botones** debajo de sus mensajes (al pulsar, **cambia ese mismo mensaje** en vez de llenar el chat), te dibuja un **gráfico** y te lo manda como foto, te manda varias fotos en un **álbum, cada una con su texto**, te manda **archivos** comprobando antes que no pasen del tope, y **guarda** en una carpeta las fotos y archivos que tú le mandas. Las fotos de ejemplo las dibuja el propio programa: nada personal.

## La frase para Claude

> Cuando me mandes varias fotos, mándamelas en un álbum, cada una con su propio texto.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedirle el bot con la frase. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather`: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), con capturas en el vídeo **Curso de Claude 18.2: tu primer bot de Telegram** (paso a paso) y el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial).
- **Tu número de chat** (`TELEGRAM_CHAT_ID`), para que el bot te escriba solo a ti. Lo explica **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/), el vídeo **Curso de Claude 19.2: que tu bot te conteste solo a ti** (paso a paso) y el short *Cada mensaje lleva quién lo manda*. Si no lo sabes, este bot te lo dice (paso 3 de *Cómo se usa*).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `bot.py` | El bot: botones, gráfico, álbum, archivos y lo que tú le mandas. Solo te contesta a ti. |
| `informe_ejemplo.csv` | Un archivo pequeño de ejemplo para `/archivo`. |
| `.env.ejemplo` | La plantilla del archivo de secretos. |
| `recibidos/` | Aquí se guarda lo que le mandas al bot (se crea sola la primera vez). |

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Copia `.env.ejemplo` a `.env`** y pon la clave de tu bot y tu número de chat.

**3. Arranca el bot:**

```
python bot.py
```

Saldrá `Bot en marcha`. Si no pusiste tu número de chat, escríbele al bot y en la terminal verás `Si eres tú, pon TELEGRAM_CHAT_ID=... en el .env`. Ponlo y vuelve a arrancarlo.

**4. Pruébalo en Telegram:**

- `/botones` → un mensaje con **Sí**, **No**, **Más información** y **Abrir una web**. Pulsa *Más información*: el mensaje **cambia**, no llega otro. Pulsa *Sí*: el mensaje pasa a `✅ Has dicho que sí.` y los botones desaparecen. *Abrir una web* abre una página (si quieres que se abra **dentro** de Telegram una web tuya, eso es una mini app: **Claude en tu día a día 10: una mini app de Telegram en la que solo entra quien tú digas** → [`claude-en-tu-dia-a-dia/10-mini-app-de-telegram`](../../claude-en-tu-dia-a-dia/10-mini-app-de-telegram/)).
- `/grafico` → te llega una foto con una línea de datos inventados y una raya roja (tu «línea»). Así se manda cualquier gráfico que dibuje tu ordenador.
- `/album` → cuatro fotos juntas en **un álbum**, y cada una con su texto (`1. El salón, de día`, `2. El salón, de noche`...). Si le pasas más de diez, el programa hace varios álbumes de diez.
- `/archivo` → te manda `informe_ejemplo.csv`. Antes mira cuánto pesa: si pasa de 50 MB, en vez de intentarlo te avisa.
- **Mándale tú una foto o un archivo**: contesta `📥 Guardado en recibidos/...` y lo tienes en la carpeta `recibidos`. Es una forma cómoda de pasarle cosas a Claude desde el móvil.

**Los topes de Telegram** (documentación oficial de la [Bot API](https://core.telegram.org/bots/api), noviembre de 2026):

| Qué | Tope |
|---|---|
| Fotos que manda el bot | 10 MB cada una |
| Archivos, audios y vídeos que manda el bot | 50 MB |
| Fotos en un álbum | de 2 a 10 |
| Archivos que **tú** le mandas y el bot se baja | 20 MB |

Lo más grande (vídeos, copias) no va por el bot: pásalo por tu red privada, la de **Curso de Claude 15: prepara tu servidor y entra seguro (red privada y cortafuegos)** → [`curso-de-claude/15-prepara-tu-servidor-y-entra-seguro`](../15-prepara-tu-servidor-y-entra-seguro/), o por una carpeta compartida.

## Cómo lo compruebas

- Pulsa varios botones seguidos y mira que en el chat **sigue habiendo un solo mensaje**.
- En el álbum, cada foto lleva **su** texto debajo, no uno para todas.
- Mándale una foto desde el móvil y ábrela en la carpeta `recibidos` del ordenador.

## Los tres fallos

1. **Llenar el chat de mensajes** en vez de editar el que ya hay. Con botones, al pulsar se cambia el mismo mensaje (`editMessageText`).
2. **Mandar diez fotos sueltas sin decir qué es cada una.** En un álbum y cada una con su texto: es la frase de hoy.
3. **Intentar mandar por el bot archivos enormes.** Pasado el tope, Telegram los rechaza. El programa lo mira antes y te avisa.

---

Esto no es consejo financiero y aquí no se señala a nadie.
