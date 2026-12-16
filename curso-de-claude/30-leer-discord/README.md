# Curso de Claude 30: leer Discord (y el aviso sobre sus normas)

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un **bot oficial de Discord** (el que se crea en el portal de desarrolladores y el dueño del servidor invita) que lee **solo los canales que tú eliges**. Guarda cada mensaje **en cuanto llega**, con sus fotos y archivos; apunta las ediciones (con el texto de antes) y los borrados (sin perder lo guardado). Y cada noche te manda por Telegram un resumen de lo nuevo, canal por canal.

Viene con una prueba (`probar.py`) que no necesita Discord ni Telegram.

## La frase para Claude

> Monta un bot de Discord que lea solo los canales que yo elija de mi servidor, guarde cada mensaje al momento y me mande cada noche por Telegram un resumen de lo nuevo.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather` en Telegram: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), y el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial). Escríbele algo a tu bot una vez: un bot de Telegram no puede escribirte si tú no le has hablado antes.
- **Tu número de chat de Telegram** (`TELEGRAM_CHAT_ID`), para que el resumen te llegue solo a ti. Lo explica **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/), y el short *Cada mensaje lleva quién lo manda*.
- **Una cuenta de Discord** (gratis) y **un servidor donde mandes tú**: el tuyo, o uno cuyo dueño (o alguien con el permiso *Gestionar servidor*) acepte invitar a tu bot. Un bot no entra en un servidor con un enlace de invitación normal: lo tiene que añadir alguien con ese permiso.
- **Un bot de Discord y su clave** (gratis). Ningún vídeo nuestro enseña todavía el portal de desarrolladores, así que aquí van los pasos (guía oficial: [docs.discord.com/developers/quick-start/getting-started](https://docs.discord.com/developers/quick-start/getting-started)). El portal está en inglés:
  1. Entra en [discord.com/developers/applications](https://discord.com/developers/applications) con tu cuenta de Discord y pulsa **New Application**. Ponle un nombre, acepta las condiciones y pulsa **Create**.
  2. En el menú de la izquierda, entra en **Bot**. En **Token**, pulsa **Reset Token** y copia la clave que sale: es tu `DISCORD_TOKEN`. **Solo se ve una vez** (si la pierdes, vuelves a pulsar *Reset Token* y la antigua deja de valer). Esa clave es la llave del bot: no la pegues en ningún chat ni la subas a ningún sitio.
  3. En esa misma página **Bot**, baja a **Privileged Gateway Intents** y activa **Message Content Intent**. Pulsa **Save Changes**. Sin esto, el bot ve que hay mensajes pero **le llegan vacíos**. (Para un bot en menos de 100 servidores basta con activarlo; por encima, Discord pide verificar el bot.)
  4. El enlace para invitarlo: en el menú de la izquierda, **Installation**. En **Installation Contexts** deja marcado **Guild Install**. En **Install Link** elige **Discord Provided Link**. En **Default Install Settings**, dentro de *Guild Install*, añade el permiso de alcance (*scope*) **bot** y, en **Permissions**, marca **View Channels** (ver canales) y **Read Message History** (leer el historial de mensajes). Nada más: ni *Administrator* ni permisos de escribir. Guarda y copia el **Install Link**.
     (Otra forma que también vale: **OAuth2 → URL Generator**, marcar **bot** y esos dos permisos, y copiar la dirección que sale abajo.)
  5. **El dueño del servidor** abre ese enlace en el navegador, elige el servidor y pulsa **Autorizar**. Si el dueño no eres tú, en la página **Bot** tiene que estar activado **Public Bot** para que otra persona pueda añadirlo.
  6. Si algún canal es privado, el dueño tiene que dar acceso al bot (o a su rol) en los permisos de ese canal.
- **Los IDs de los canales que quieres leer.** Cada canal tiene un número largo. Para verlo, activa el **Modo desarrollador**: en Discord de escritorio, rueda dentada de abajo a la izquierda (**Ajustes de usuario**) → **Avanzado** → **Modo desarrollador**. En el móvil: tu avatar abajo a la derecha → rueda dentada → **Avanzado** → **Modo desarrollador**. Luego, **clic derecho sobre el canal → Copiar ID del canal** (en el móvil, mantén pulsado el canal). Guía oficial: [support.discord.com/hc/es/articles/206346498](https://support.discord.com/hc/es/articles/206346498). Truco: cuando arranques `lector.py`, te enseña todos los canales que ve el bot con su ID, y marca con ✔ los que ya tienes elegidos.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `lector.py` | El bot: queda conectado, guarda al momento lo nuevo, lo editado y lo borrado de tus canales, y manda el resumen cada noche. |
| `barrida.py` | (Opcional) Una pasada despacio por tus canales para bajar lo que se escribió con el bot apagado. |
| `comun.py` | Lo que comparten los dos: leer el `.env` y `canales.txt`, la base de datos y el resumen por Telegram. |
| `canales.txt` | **Tu** lista de canales: un ID por línea. Lo que no esté aquí, ni se mira. |
| `probar.py` | Prueba todo con mensajes de ejemplo, sin Discord ni Telegram. |
| `.env.ejemplo` | Los datos que tienes que rellenar tú. |

Lo que guarda va a la carpeta `datos/` (se crea sola): `datos/discord.db` (los mensajes, las ediciones y los borrados; se abre con cualquier visor de SQLite, por ejemplo [DB Browser for SQLite](https://sqlitebrowser.org/)) y `datos/adjuntos/` (las fotos y archivos, una carpeta por canal).

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Pruébalo sin Discord** (no necesita claves):

```
python probar.py
```

Si va bien verás `nuevo #anuncios ana: Reunión el jueves a las 19:00`, el archivo `resumen.pdf` guardado, la edición de las 19:00 a las 20:00, el borrado de `#avisos` con su texto todavía guardado, que lo de `#juegos` no se guarda (no está elegido), el resumen que te llegaría por Telegram y, al final, `TODO BIEN`.

**3. Copia `.env.ejemplo` a `.env`** y rellena tus datos:
- `DISCORD_TOKEN`: la clave del bot de Discord (paso 2 de *Lo que necesitas antes*).
- `TELEGRAM_TOKEN` y `TELEGRAM_CHAT_ID`: los de tu bot de Telegram.
- `HORA_RESUMEN`: a qué hora te llega el resumen (por defecto `22:00`, hora de `ZONA_HORARIA`, que es `Europe/Madrid`; en Canarias, `Atlantic/Canary`).
- El resto puedes dejarlo como está.

**4. Elige tus canales**: abre `canales.txt` y pon un ID de canal por línea. Solo los que te interesan: los de juegos o de charla, fuera.

**5. Arranca el bot:**

```
python lector.py
```

Saldrá `Conectado como …`, la lista de servidores y canales que ve el bot (con ✔ los elegidos) y `Escuchando N canales. Resumen por Telegram cada día a las 22:00.` Desde ese momento, cada mensaje nuevo sale en la terminal (`nuevo #canal autor: texto`) y queda guardado; también `editado` y `borrado`. Para pararlo, `Ctrl+C`.

El bot tiene que quedar **siempre encendido**: lo que se escribe y se borra mientras está apagado, no lo ve. Cómo hacer que un programa funcione 24 horas y se levante solo: **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`curso-de-claude/21-bot-24-horas`](../21-bot-24-horas/) (y el short *Por qué tu bot se muere al cerrar*).

**6. Otras órdenes:**
- `python lector.py ver`: enseña en pantalla el resumen que saldría ahora, sin mandar nada.
- `python lector.py resumen`: manda ya el resumen por Telegram, sin esperar a la noche.

**7. (Opcional) La barrida al día.** `python barrida.py` recorre tus canales y baja lo que falte (lo escrito con el bot apagado), **despacio**: espera `ESPERA_SEGUNDOS` (5) entre petición y petición, y la primera vez baja como mucho `MAX_BARRIDA` (300) mensajes por canal. Lo que ya tienes no se repite. Termina sola. Para que salga sola una vez al día:
- **Windows**: Programador de tareas → Crear tarea básica → Diariamente a las 7:00 → programa `python`, argumentos `barrida.py`, "Iniciar en": esta carpeta.
- **Mac / Linux**: `crontab -e` y añade `0 7 * * * cd /ruta/a/esta/carpeta && python3 barrida.py` (cambia la ruta por la tuya).

Lo borrado **antes** de que lo vea el bot o la barrida ya no se puede recuperar. Por eso lo importante es el bot encendido; la barrida solo tapa huecos.

## Cómo lo compruebas

Escribe un mensaje de prueba en uno de tus canales elegidos y mira que sale en la terminal al momento. Edítalo y bórralo: tienen que salir `editado` y `borrado`. Escribe otro en un canal **no** elegido: no tiene que salir nada. Luego `python lector.py resumen` y mira que te llega a Telegram, con el borrado marcado con ✗.

Si los mensajes salen **vacíos**, te falta activar *Message Content Intent* (paso 3). Si al arrancar sale `OJO: el canal … no lo veo`, el ID está mal o el bot no tiene permiso para ver ese canal.

Los mensajes son de otras personas: guárdalos para ti, úsalo en servidores cuyo dueño lo sabe y respeta las [normas de Discord para desarrolladores](https://support-dev.discord.com/hc/es/articles/8563934450327).

## El otro camino: con una cuenta aparte (lo que hicimos nosotros)

> [!CAUTION]
> **Esta NO es la manera correcta.** Automatizar una cuenta de usuario de Discord (lo que se llama un *self-bot*) **va contra las normas de Discord y te pueden cerrar la cuenta**. Lo dice Discord en su artículo oficial [Cuentas de usuario automatizadas (Self-Bots)](https://support.discord.com/hc/es/articles/115002192352): *«Está prohibido automatizar cuentas de usuario normales (generalmente llamadas "self-bots") fuera de la API de OAuth2/BOT y puede resultar en la cancelación de la cuenta si se encuentra.»*
>
> Si aun así lo haces, que sea **con una cuenta aparte que no te importe perder. Nunca con la tuya**, y que esa cuenta **no comparta teléfono ni correo con la tuya**. Aquí no hay programa para este camino.

El bot oficial solo entra donde el dueño del servidor lo invita. En los servidores que no son tuyos, eso no pasa. Nosotros, para leer servidores ajenos, usamos **una cuenta de Discord aparte**, creada para esto y dada por perdida desde el primer día, que hace una pasada al día, **despacio**, por los canales elegidos, guarda cada mensaje en cuanto llega y nos manda el resumen por Telegram. Es la idea de **Curso de Claude 27: leer grupos de Telegram con tu propia cuenta (Telethon)** → [`curso-de-claude/27-leer-grupos-de-telegram-telethon`](../27-leer-grupos-de-telegram-telethon/) (y su short *Nunca uses tu número personal*), con una diferencia muy grande: **Telegram sí lo permite con sus claves oficiales; Discord no.**

Lo enseña el vídeo **Curso de Claude 30.2: lee Discord** (paso a paso), y el short *No automatices tu cuenta de Discord*. La frase para pedírselo a Claude, adaptada a este camino:

> Con mi cuenta aparte de Discord, la que no me importa perder, baja una vez al día y despacio los mensajes nuevos solo de los canales que yo elija, guarda cada mensaje en cuanto llegue y mándame cada noche por Telegram un resumen de lo nuevo.

## Los tres fallos

1. **Automatizar tu cuenta personal.** Va contra las normas de Discord y te la pueden cerrar, con todos tus servidores y amigos dentro. Corrección: el bot oficial de esta carpeta. Y si vas por el otro camino, una cuenta aparte que no te importe perder.
2. **Bajarlo todo sin elegir.** Hay servidores que no te interesan y salas que son juegos o charla. Corrección: `canales.txt`, solo los canales que te sirven, desde el principio.
3. **Guardar tarde y perder lo que se borra.** Lo borrado ya no se puede recuperar después. Corrección: guardar cada mensaje en cuanto llega, con sus fotos y archivos (es lo que hace `lector.py`: primero el texto, al momento, y luego los archivos).

---

Esto no es consejo financiero y aquí no se señala a nadie.
