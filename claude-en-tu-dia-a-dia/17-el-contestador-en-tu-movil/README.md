# Claude en tu día a día 17: los mensajes del contestador en tu móvil al momento

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Si tu compañía de teléfono te manda cada mensaje del buzón de voz por correo, con el audio pegado, este programa vigila ese correo y te manda a tu bot de Telegram **quién llamó, cuándo y el audio como nota de voz** (de las que se escuchan con un toque). Sin **avisos dobles** (se salta el correo que solo avisa y no trae audio), sin lo **viejo del buzón** (la primera vez empieza desde ese momento) y sin repetir nada aunque se reinicie. Si el audio no se puede convertir, te lo manda **como archivo**: el aviso nunca se pierde.

El correo le avisa al instante cuando llega algo y, por si acaso, repasa cada cinco minutos; si pierde la conexión, lo reintenta al minuto. **Solo lee**: no marca nada como leído, ni borra, ni mueve correos.

## La frase para Claude

> Escríbeme un programa que vigile un correo y mande a mi bot de Telegram cada mensaje del buzón de voz: quién llamó, cuándo y el audio como nota de voz. Sin avisos dobles, sin lo viejo del buzón, y las claves en un archivo aparte.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Que tu compañía de teléfono te mande el buzón de voz por correo, con el audio.** Muchas lo ofrecen; cómo se activa depende de cada una (mira en su web o en su área de cliente «buzón de voz por correo electrónico»). Ponle **un correo solo para eso**: así el programa no ve nada más.
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather` en Telegram: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../../curso-de-claude/18-tu-primer-bot-de-telegram/), el vídeo **Curso de Claude 18.2: tu primer bot de Telegram** (paso a paso) y el short *Esa clave es la llave del bot*. También sale en el vídeo **Claude en tu día a día 17.2: el buzón de voz, en tu móvil** (paso a paso). Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial).
- **Tu número de chat de Telegram** (`TELEGRAM_CHAT_ID`), para que el bot te escriba solo a ti. Lo explica **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../../curso-de-claude/19-comandos-y-solo-a-ti/) y el short *Cada mensaje lleva quién lo manda*. Si no lo sabes, este programa te lo dice (paso 4 de *Cómo se usa*).
- **Una contraseña de aplicación de Google** (gratis), **no la de tu cuenta**, si el correo es de Gmail. Sale con capturas en el vídeo **Claude en tu día a día 17.2: el buzón de voz, en tu móvil** (paso a paso). En corto, según la [ayuda oficial de Google](https://support.google.com/accounts/answer/185833?hl=es) (consultada el 10 de noviembre de 2026):
  1. Tu cuenta de Google tiene que tener activada la **verificación en dos pasos**.
  2. Entra en [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords), ponle un nombre (por ejemplo, «buzón de voz») y pulsa *Crear*.
  3. Te da una contraseña de **16 letras**: cópiala en tu `.env` (`IMAP_CONTRASENA`). Solo se ve una vez; si la pierdes, creas otra. Si cambias la contraseña de tu cuenta, Google las borra y tendrás que crear una nueva.

  En cuentas del trabajo o de un centro educativo puede que no salga la opción. No hace falta activar nada más: desde 2025, el acceso IMAP de Gmail está siempre encendido ([ayuda oficial](https://support.google.com/mail/answer/7126229?hl=es)). Si tu correo no es de Gmail, busca en su ayuda el «servidor IMAP» y cómo se saca una contraseña para aplicaciones.
- **Dónde guardar las claves**: en el archivo `.env`, nunca en el código. Lo explica **Curso de Claude 35: qué es una API y cómo guardar sus claves sin que te las roben** → [`curso-de-claude/35-que-es-una-api-y-guardar-claves`](../../curso-de-claude/35-que-es-una-api-y-guardar-claves/).
- **Un ordenador siempre encendido** para que avise a cualquier hora (un servidor o un ordenador viejo): **Curso de Claude 14: qué es un servidor y por qué lo necesitas con Claude** → [`curso-de-claude/14-que-es-un-servidor`](../../curso-de-claude/14-que-es-un-servidor/). Y cómo dejarlo como servicio que se levanta solo, en Linux, Mac y Windows: **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`curso-de-claude/21-bot-24-horas`](../../curso-de-claude/21-bot-24-horas/).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `vigila.py` | El vigilante. Tres órdenes: sin nada, vigila; `ver`, te enseña los últimos correos y qué haría con cada uno; `prueba`, manda un mensaje de prueba a tu Telegram (o te dice tu número de chat). |
| `requirements.txt` | Lo que hay que instalar. Incluye `imageio-ffmpeg`, que trae su propio ffmpeg para convertir el audio en nota de voz: no tienes que instalar nada más. Si ya tienes ffmpeg en tu ordenador, usa el tuyo. |
| `.env.ejemplo` | La plantilla del archivo de claves. |
| `vigila-buzon.service` | La ficha para dejarlo como servicio en **Linux** (systemd): se levanta solo si se cae, al minuto. Para Mac y Windows, mira el Curso 21. |

Al usarlo aparece `tratados.json`: los correos que ya ha tratado. No lo borres (si lo borras, vuelve a empezar «desde ahora»).

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Copia `.env.ejemplo` a `.env`** y rellena tus datos: `TELEGRAM_TOKEN`, `IMAP_USUARIO` (el correo del buzón) y `IMAP_CONTRASENA` (la contraseña de aplicación). Si el correo no es de Gmail, cambia `IMAP_SERVIDOR`.

**3. Mira qué correos manda tu compañía:**

```
python vigila.py ver
```

No manda nada: te enseña los últimos diez correos, con su remitente, sus adjuntos y qué haría con cada uno. Así ves si tu compañía manda dos correos por mensaje (uno que solo avisa y otro con el audio). Por ejemplo (correos de ejemplo):

```
Fecha:   10/11/2026 09:42
De:      buzon-de-voz@compania.ejemplo
Quién:   Nuevo mensaje de voz de 6XX XXX 123 (ejemplo)
→ se salta: no trae audio

Fecha:   10/11/2026 09:42
De:      buzon-de-voz@compania.ejemplo
Quién:   Nuevo mensaje de voz de 6XX XXX 123 (ejemplo)
Adjunto: mensaje.wav (audio/wav, 46 KB)
→ se mandaría a Telegram
```

«Quién» sale del asunto del correo, que es donde casi todas las compañías ponen el número. Si la tuya lo pone en otro sitio, pásale a Claude uno de esos correos y pídele que cambie la función `quien_llamo` de `vigila.py`.

**4. Prueba el bot:**

```
python vigila.py prueba
```

Si aún no has puesto `TELEGRAM_CHAT_ID`, escríbele antes cualquier cosa a tu bot: el programa te dirá `Si eres tú, pon TELEGRAM_CHAT_ID=... en el .env`. Ponlo y repite: te llegará `✅ Prueba del vigilante del buzón de voz`.

**5. Arráncalo:**

```
python vigila.py
```

Si va bien verás:

```
2026-11-10 09:43:28  Conectado al correo. Vigilando el buzón...
2026-11-10 09:43:28  Primera vez: 3 correos viejos se dan por tratados. Empiezo desde ahora.
```

Y cuando llega un mensaje del contestador:

```
2026-11-10 09:43:28  SALTADO   aviso sin audio · Nuevo mensaje de voz de 6XX XXX 123 (ejemplo)
2026-11-10 09:43:28  ENVIADO   nota de voz · Nuevo mensaje de voz de 6XX XXX 123 (ejemplo) · 10/11/2026 09:42
```

Si el audio no se puede convertir, `ENVIADO   como archivo (no se pudo convertir)`. Si Telegram no contesta, ese correo **no se da por tratado** y se reintenta al minuto. Para pararlo, `Ctrl+C`.

**6. Déjalo como servicio** para que funcione siempre y se levante solo:
- **Linux**: crea el entorno en la carpeta (`python3 -m venv .venv` y `.venv/bin/pip install -r requirements.txt`), abre `vigila-buzon.service`, cambia `/ruta/a/tu/carpeta` (las dos veces) y `TU_USUARIO`, y sigue los pasos de la cabecera del archivo. Para ver si está vivo: `systemctl status vigila-buzon` y `journalctl -u vigila-buzon -n 30 --no-pager`.
- **Mac y Windows**: igual que el bot del **Curso de Claude 21** (launchd en Mac, Programador de tareas en Windows), cambiando `bot.py` por `vigila.py`.

Antes de arrancar el servicio, para el que tengas abierto a mano (`Ctrl+C`): dos vigilantes a la vez te mandarían cada aviso dos veces.

## Cómo lo compruebas

Llama a tu propio teléfono, **deja un mensaje en el contestador** y mira que te llega **una sola vez**, con su audio como nota de voz, quién llamó y cuándo. Luego reinicia el programa (o el servicio) y mira que **no te vuelve a llegar**.

## Los tres fallos

1. **Al arrancar, te manda todo el buzón antiguo de golpe.** Corrección: que empiece desde ahora y apunte lo que ya ha tratado (`tratados.json`).
2. **Cada llamada llega dos veces.** Corrección: mira qué correos manda tu compañía (`python vigila.py ver`) y que se salte el que no trae audio.
3. **Si el audio no se puede convertir, el aviso se pierde.** Corrección: que entonces lo mande como archivo, o un texto que diga que mires el correo.

---

Esto no es consejo financiero y aquí no se señala a nadie.
