# Curso de Claude 19: comandos y que tu bot te conteste solo a ti

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un bot que **escucha y contesta**: le escribes `/start`, `/ayuda`, `/hora` o `/estado` y responde. El programa le pregunta a Telegram cada poco si hay mensajes nuevos. Cada mensaje lleva quién lo manda, así que **solo contesta a tu cuenta** (y, si quieres, a una lista de permitidos); a cualquier otro lo ignora. Si no entiende algo, te lo dice. Y al arrancar pone el **menú de comandos**, que solo ven los chats permitidos.

## La frase para Claude

> Que el bot solo conteste a mi cuenta de Telegram. A cualquier otro, que lo ignore.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedirle el bot con la frase. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather`: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), con capturas en el vídeo **Curso de Claude 18.2: tu primer bot de Telegram** (paso a paso) y el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial).
- **Tu número de chat** (`TELEGRAM_CHAT_ID`): este mismo bot te lo dice (paso 3 de *Cómo se usa*). Lo explica el short *Cada mensaje lleva quién lo manda*, y lo tienes con capturas en **Curso de Claude 19.2: que tu bot te conteste solo a ti** (paso a paso).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `bot.py` | El bot: escucha, contesta a los comandos, ignora a quien no está permitido y pone el menú. |
| `.env.ejemplo` | La plantilla del archivo de secretos: clave, tu chat y la lista de permitidos. |

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Copia `.env.ejemplo` a `.env`** y pon la clave de tu bot en `TELEGRAM_TOKEN=`.

**3. Arranca el bot:**

```
python bot.py
```

Saldrá `Bot en marcha`. Si aún no has puesto tu número de chat, escríbele al bot y en la terminal verás `Mensaje de un chat no permitido (...): ignorado. Si eres tú, pon TELEGRAM_CHAT_ID=... en el .env`. Ponlo, para el bot con `Ctrl+C` y vuelve a arrancarlo.

**4. Pruébalo.** En Telegram, escribe `/start`: te saluda y te da la lista. Escribe `/` y te sale **el menú** con los cuatro comandos (si no sale a la primera, cierra y abre el chat). Escribe cualquier frase y te contesta `No te entiendo... Escribe /ayuda`.

**5. (Opcional) Más personas.** En `PERMITIDOS=` pon sus números de chat separados por comas (`PERMITIDOS=111111,222222`). Para saber el suyo, que le escriban al bot: sale en tu terminal, como el tuyo en el paso 3. Vuelve a arrancar el bot.

**El menú a mano, si lo prefieres:** en `@BotFather`, `/setcommands`, eliges tu bot y le pegas la lista, una por línea:

```
start - Saludo y para qué sirvo
ayuda - La lista de comandos
hora - La hora de este ordenador
estado - Desde cuándo estoy en marcha
```

Ojo: el de BotFather lo ve todo el mundo; el que pone `bot.py` solo lo ven los chats permitidos.

**Tus propios comandos:** en `bot.py`, añade una línea en `COMANDOS` y su respuesta en `contesta()`. O pídeselo a Claude: «añade el comando /tal que haga esto». Si quieres que entienda **frases normales** y no solo comandos, hay que ponerle inteligencia artificial detrás. Un ejemplo de programa que le pregunta a Claude (y que luego se mete como comando en el bot): **Curso de Claude 25: pregúntale a Claude qué ha hecho Bitcoin en la última hora** → [`curso-de-claude/25-la-ultima-hora-de-bitcoin`](../25-la-ultima-hora-de-bitcoin/).

## Cómo lo compruebas

Pídele a otra persona (o a tu segunda cuenta) que le escriba `/start` a tu bot: **no recibe nada**, y en tu terminal sale `Mensaje de un chat no permitido (...): ignorado`. Tú sí recibes respuesta. Y `/estado` te dice desde cuándo está en marcha y cuántos mensajes ha atendido.

## Los tres fallos

1. **Dejar el bot abierto a cualquiera que lo encuentre.** Los bots se pueden buscar en Telegram. Por eso el bot mira quién manda cada mensaje y solo contesta a tu chat y a los de `PERMITIDOS`.
2. **Un bot mudo**, que cuando no entiende algo no contesta nada y no sabes si está vivo. Este siempre responde: `No te entiendo... Escribe /ayuda`.
3. **Comandos que solo recuerdas tú, sin menú.** Con el menú, al escribir `/` Telegram te los enseña con su frase.

---

Esto no es consejo financiero y aquí no se señala a nadie.
