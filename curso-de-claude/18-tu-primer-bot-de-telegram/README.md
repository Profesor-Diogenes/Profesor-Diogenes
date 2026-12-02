# Curso de Claude 18: tu primer bot de Telegram que te avisa

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un bot de Telegram es una cuenta que no maneja una persona, sino un programa. Aquí creas el tuyo con `@BotFather`, guardas su clave en un archivo de secretos (`.env`), el programa te dice cuál es tu número de chat y te manda **avisos al móvil**. Y dos ejemplos de **cuándo** avisar: cuando termina un trabajo, o cuando un número cruza una línea (solo al cruzarla, no cada vez que lo mira).

## La frase para Claude

> Hazme un bot de Telegram que me avise cuando pase esto. La clave guárdala en un archivo de secretos y no me la enseñes nunca.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedirle el bot con la frase. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Telegram en el móvil** (gratis), con tu cuenta de siempre.
- **Un bot de Telegram y su clave** (gratis). Se crea en este mismo capítulo (paso 1 de *Cómo se usa*). Lo tienes con capturas reales en el vídeo **Curso de Claude 18.2: tu primer bot de Telegram** (paso a paso), y lo de la clave en el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial).
- **Tu número de chat** (`TELEGRAM_CHAT_ID`): te lo dice este programa (paso 4 de *Cómo se usa*). Más sobre esto en **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/) y el short *Cada mensaje lleva quién lo manda*.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `aviso.py` | Te dice tu número de chat y te manda un aviso. El corazón son cuatro líneas: dirección de Telegram + clave + tu chat + el texto. |
| `cuando.py` | Dos ejemplos de **cuándo** avisar: al terminar un trabajo, y cuando un número cruza una línea. |
| `trabajo_ejemplo.py` | Un trabajo de mentira que tarda cinco segundos, para probar. |
| `numero.txt` | Un número de ejemplo para probar la línea. |
| `.env.ejemplo` | La plantilla del archivo de secretos. |

## Cómo se usa

**1. Crea tu bot** (un minuto, gratis). En Telegram, abre `@BotFather` (el oficial, con la marca azul) y escribe `/newbot`. Ponle un nombre, y luego un usuario que **acabe en «bot»** (por ejemplo `mi_avisador_bot`). Te dará una clave larga: esa es **la llave del bot**. Quien la tenga, manda en tu bot. No la pegues en ningún chat, tampoco en el de Claude.

**2. Abre tu bot y pulsa *Iniciar*** (`/start`). Si no le escribes tú primero, el bot no sabe a quién mandar y Telegram no le deja escribirte.

**3. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**4. Copia `.env.ejemplo` a `.env`** y pon la clave en `TELEGRAM_TOKEN=`. Luego saca tu número de chat:

```
python aviso.py chat_id
```

Escríbele cualquier cosa al bot y en la terminal saldrá `TELEGRAM_CHAT_ID=...` con tu número. Cópialo al `.env`.

**5. Tu primer aviso:**

```
python aviso.py "Hola, soy tu bot. Ya funciono"
```

Saldrá `Aviso enviado. Mira el móvil.` y te llega el mensaje.

**6. Cuándo avisar.** Dos ejemplos para copiar:

- **Cuando termine un trabajo** (montar un vídeo, una copia, un informe…): pon delante `python cuando.py trabajo` y luego la orden de siempre.
  ```
  python cuando.py trabajo python trabajo_ejemplo.py
  ```
  Al acabar te llega `✅ Ha terminado bien: ... Tardó 0.1 min.` (o `❌ Ha fallado` si sale mal).
- **Cuando un número cruce una línea**: lo mira cada minuto y avisa **solo al cruzarla**, hacia arriba o hacia abajo.
  ```
  python cuando.py linea numero.txt 100
  ```
  Cambia el número de `numero.txt` a `120` y al minuto te llega `⬆️ ha subido por encima de 100`. Si sigue en 130, 150…, no te molesta más. Ctrl+C para pararlo. En tu caso, ese archivo lo escribe otro programa tuyo (un contador, una temperatura, lo que sea).

Para que algo así funcione solo las 24 horas, mira el capítulo 21.

## Cómo lo compruebas

- El aviso del paso 5 te llega al móvil, y la clave **no aparece** en ningún sitio más que en tu `.env`.
- Con la línea: cambia el número varias veces al mismo lado y mira que **no** te llegan avisos repetidos; solo cuando cruza.

## Los tres fallos

1. **Pegar la clave del bot en el chat** (de Claude o de quien sea). Va al `.env` y Claude la usa sin enseñarla. Si se te escapa, en `@BotFather` → `/revoke` te da una nueva y la vieja deja de valer.
2. **Un bot que avisa de todo**, y acabas silenciándolo sin mirarlo. Avisa solo de lo que te hace moverte, y lo demás, junto en un resumen.
3. **No haberle escrito tú primero.** Sin tu `/start`, el bot no sabe a quién mandar. El programa te lo dice: `¿Le has escrito tú primero al bot?`

---

Esto no es consejo financiero y aquí no se señala a nadie.
