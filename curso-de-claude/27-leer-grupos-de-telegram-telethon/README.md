# Curso de Claude 27: leer grupos de Telegram con tu propia cuenta (Telethon)

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un bot solo ve los grupos donde alguien lo mete. Para leer los grupos en los que ya estás, hay que entrar como usuario, y eso se hace con **Telethon**, una librería gratuita. Este lector entra con una **cuenta aparte** (nunca tu número personal), lee **solo** los grupos de tu lista y guarda cada mensaje con su fecha en una base de datos. **Nunca escribe en ningún grupo**: en el código no hay ninguna orden de enviar.

Se une a los grupos sin prisas (como mucho uno por hora) y trae un **vigilante** que te avisa por Telegram, con un bot, si el lector se queda callado.

## La frase para Claude

> Monta un lector de Telegram con Telethon, con una cuenta aparte, que lea solo los grupos que yo te diga y guarde cada mensaje con su fecha, sin escribir nunca en ningún grupo.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Telegram APARTE**, con su propio número (otra tarjeta SIM), dada de alta en la app oficial de Telegram. **Nunca tu número personal**: si Telegram bloquea la lectora, tu cuenta de siempre no se toca. Lo cuenta el short *Nunca uses tu número personal*.
- **El api_id y el api_hash de esa cuenta** (gratis). Se sacan en la web oficial de Telegram para programadores. Paso a paso, con la página de verdad, en el vídeo **Curso de Claude 27.2: saca tu api_id y tu api_hash** (paso a paso):
  1. Entra en [my.telegram.org](https://my.telegram.org) y escribe el número de la cuenta aparte, con prefijo (+34...). Pulsa *Next*.
  2. Te llega un código **al chat oficial de Telegram** (no por SMS), en la app de esa cuenta. Escríbelo en la web.
  3. Ya dentro, pulsa **«Development Tools»** (antes se llamaba «API development tools»).
  4. Si todavía no tienes una aplicación, rellena **App title** y **Short name** (lo que quieras, por ejemplo «lector») y pulsa **«Create application»**. Solo se puede tener una por número.
  5. Ahí salen tu **api_id** (un número) y tu **api_hash** (una ristra de letras y números).
  6. Cópialos en tu `.env` (`API_ID` y `API_HASH`). **No se comparten**: con ellos y la sesión se abre tu cuenta.
  7. Al acabar, pulsa **«Log out»** en my.telegram.org.

  Guía oficial: [core.telegram.org/api/obtaining_api_id](https://core.telegram.org/api/obtaining_api_id). Ojo, lo dice ahí: usar la API para mandar spam o inflar seguidores acaba en bloqueo para siempre.
- **Para el vigilante (opcional): un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather`: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), y el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial). El aviso lo manda **el bot**, nunca la cuenta que lee.
- **Tu número de chat** (`TELEGRAM_CHAT_ID`), para que el bot te escriba a ti: **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/), y el short *Cada mensaje lleva quién lo manda*.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `lector.py` | El lector: entra con la cuenta aparte, lee solo tus grupos y guarda cada mensaje en `mensajes.db`. No escribe nunca. Si no estás en un grupo de la lista, se une, como mucho a uno por hora. |
| `vigilante.py` | Cada cinco minutos mira cuándo apuntó el lector su último mensaje. Si lleva callado más de lo que digas, te avisa con tu bot. |
| `grupos.txt` | **Tu** lista de grupos, uno por línea. |
| `.env.ejemplo` | Plantilla del `.env`: api_id, api_hash, el número aparte y, para el vigilante, el bot. |
| `requirements.txt` | Lo que hay que instalar. |

Lo que se crea al usarlo (y **no** se sube a ningún sitio): `lectora.session` (la sesión) y `mensajes.db` (los mensajes).

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Copia `.env.ejemplo` a `.env`** y rellena `API_ID`, `API_HASH` y `TELEFONO` (el de la cuenta aparte, con prefijo).

**3. Escribe tus grupos en `grupos.txt`**, uno por línea, quitando la almohadilla: `@nombre`, `https://t.me/nombre` o un enlace de invitación `https://t.me/+xxxx`. Empieza con pocos.

**4. Arranca el lector:**

```
python lector.py
```

(En Mac y Linux, `python3 lector.py`.) **La primera vez** te pide el código que Telegram manda a la app de la cuenta aparte (y la contraseña, si tiene la verificación en dos pasos). Después se crea `lectora.session` y ya no lo vuelve a pedir. Si va bien verás:

```
Leyendo: (nombre de tu grupo)
En marcha: 1 grupo(s) leyéndose, guardando en mensajes.db. Ctrl+C para parar.
[10:02:31] (nombre de tu grupo): (el mensaje)
```

Si no estás dentro de algún grupo, verás `me uniré como mucho a uno por hora`, y luego `Unida a ...` cada hora.

**5. El vigilante (opcional)**, en otra terminal: rellena `TELEGRAM_TOKEN` y `TELEGRAM_CHAT_ID` en el `.env` y arranca:

```
python vigilante.py
```

Cada cinco minutos escribe cuánto hace del último mensaje. Si pasa de `CALLADA_MINUTOS` (30 por defecto), te llega `⚠️ La lectora ... lleva ... min sin apuntar nada`. Ojo: de noche, un grupo tranquilo también se calla; ajusta el número a tus grupos. Para mirarlo una sola vez: `python vigilante.py --una-vez`.

Para que el lector siga funcionando con el ordenador desatendido y se levante solo, mira **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`curso-de-claude/21-bot-24-horas`](../21-bot-24-horas/).

## Cómo lo compruebas

Escribe tú algo en uno de tus grupos desde tu cuenta normal y mira que en la terminal del lector sale al momento. Luego abre `mensajes.db` (por ejemplo con [DB Browser for SQLite](https://sqlitebrowser.org/), gratis) y mira la tabla `mensajes`: cada mensaje con su grupo, su fecha y su texto. Y que la cuenta lectora **no ha escrito nada** en ningún grupo.

## Los tres fallos

1. **Dejar el archivo de la sesión a la vista o pasárselo a alguien.** `lectora.session` es como la llave de tu casa: quien lo tenga entra en esa cuenta sin código. No lo subas a ningún sitio (en este repositorio ya está en `.gitignore`). Si se te escapa, cierra esa sesión desde la app de Telegram de la cuenta aparte: *Ajustes → Dispositivos*.
2. **Usar tu número personal.** Cuenta aparte, siempre.
3. **Meterte en cien grupos el primer día.** Es la forma más rápida de que te bloqueen. El lector se une a uno por hora como mucho.

Y una más que nos pasó a nosotros: **leer y publicar, separados**. Una lectora se nos escapó una vez y se puso a publicar en un grupo nuestro. Por eso este lector no tiene ninguna orden de enviar, y los avisos van por un bot.

Lo siguiente: sacar de esos mensajes los contratos y los enlaces, en **Curso de Claude 28: sacar contratos y enlaces de los mensajes de Telegram** → [`curso-de-claude/28-sacar-contratos-y-enlaces`](../28-sacar-contratos-y-enlaces/).

---

Esto no es consejo financiero y aquí no se señala a nadie.
