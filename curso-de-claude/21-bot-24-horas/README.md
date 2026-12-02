# Curso de Claude 21: que tu bot funcione 24 horas y se levante solo

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Si arrancas el bot a mano, vive mientras esa ventana esté abierta: la cierras, se reinicia el ordenador o pasa cualquier cosa, y se para sin que te enteres. Aquí lo conviertes en un **servicio**: una ficha pequeña que dice qué programa es, dónde está, que **se levante solo si se cae**, que **arranque al encender** y su **tope de memoria**. Viene la ficha para Linux (systemd, lo del vídeo) y cómo hacer lo mismo en Mac y en Windows. Y cómo saber si está vivo, y la trampa de **dos programas con el mismo bot**.

El bot que se usa es **el mismo del capítulo 19** (`bot.py`, copiado aquí para que esta carpeta funcione sola). Vale igual para cualquier otro bot tuyo.

## La frase para Claude

> Convierte el bot en un servicio que arranque solo, se levante si se cae y tenga su tope de memoria.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Un bot que ya funcione a mano.** El de **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/) (con capturas en **Curso de Claude 19.2: que tu bot te conteste solo a ti**, paso a paso). Para eso, la clave del bot: **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/) y el vídeo **Curso de Claude 18.2: tu primer bot de Telegram** (paso a paso).
- **Un ordenador que esté siempre encendido.** Un servidor en casa, uno alquilado o un ordenador viejo: **Curso de Claude 14: qué es un servidor y por qué lo necesitas con Claude** → [`curso-de-claude/14-que-es-un-servidor`](../14-que-es-un-servidor/) y **Curso de Claude 15: prepara tu servidor y entra seguro (red privada y cortafuegos)** → [`curso-de-claude/15-prepara-tu-servidor-y-entra-seguro`](../15-prepara-tu-servidor-y-entra-seguro/). Si el bot vive en tu portátil, solo funcionará mientras esté encendido.
- **(Recomendado) Claude conectado a tu servidor**, para que escriba e instale la ficha él: **Curso de Claude 16: conecta Claude a tu servidor para que trabaje él** → [`curso-de-claude/16-conecta-claude-a-tu-servidor`](../16-conecta-claude-a-tu-servidor/). Y las normas para que no lo rompa, incluido el tope de memoria de cada servicio: **Curso de Claude 17: las normas para que Claude no te reviente el servidor** → [`curso-de-claude/17-normas-para-no-reventar-el-servidor`](../17-normas-para-no-reventar-el-servidor/).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `bot.py` | El bot del capítulo 19. Apunta en su registro la hora de cada cosa y, si ve el error 409, explica qué pasa. |
| `mibot.service` | La ficha para **Linux** (systemd): se levanta si se cae, arranca al encender y tiene tope de memoria. |
| `com.ejemplo.mibot.plist` | La ficha para **Mac** (launchd). |
| `arrancar_windows.bat` | Para **Windows**: arranca el bot y, si se cae, lo vuelve a arrancar. Lo lanza el Programador de tareas. |
| `.env.ejemplo` | La plantilla del archivo de secretos. |

## Cómo se usa

**Antes de nada, pruébalo a mano** (como en el capítulo 19): copia `.env.ejemplo` a `.env`, rellénalo, y con el entorno del paso 1 de tu sistema arranca `python bot.py`. Cuando te conteste a `/start`, **páralo con `Ctrl+C`**: si lo dejas abierto y además arrancas el servicio, serán dos programas con el mismo bot (ver *El error 409*).

### Linux (systemd) — lo del vídeo

1. En la carpeta del bot, crea su entorno e instala lo necesario:
   ```
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
   (en Ubuntu, si falla, antes `sudo apt install python3-venv`).
2. Abre `mibot.service` y cambia `/ruta/a/tu/carpeta` (las tres veces) por la carpeta del bot (te la dice `pwd`), y `TU_USUARIO` por tu usuario (te lo dice `whoami`). Si quieres otro tope, cambia `MemoryMax=300M`: a este bot le sobra.
3. Instálala y enciéndela:
   ```
   sudo cp mibot.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now mibot
   ```
   `enable` es lo que hace que **arranque al encender**; `--now`, que arranque ya.
4. **¿Está vivo?**
   ```
   systemctl status mibot
   journalctl -u mibot -n 30 --no-pager
   ```
   Si va bien verás `active (running)`, desde cuándo, `Memory: ... (max: 300.0M)` y en el registro `Bot en marcha`. Si se cae, en esas líneas sale por qué.
5. **Pruébalo**: `sudo systemctl kill mibot` (lo tumba a propósito) y, a los 5 segundos, `systemctl status mibot` vuelve a decir `active (running)` con otro número de proceso (`Main PID`). Se ha levantado solo.

Para pararlo del todo: `sudo systemctl disable --now mibot`. Si cambias el `.env` o el programa: `sudo systemctl restart mibot`.

### Mac (launchd)

1. Pon la carpeta del bot **fuera** de Escritorio, Documentos y Descargas (por ejemplo, en una carpeta `bots` dentro de tu carpeta de usuario): macOS no deja a los servicios entrar en esas tres sin permiso especial.
2. En esa carpeta: `python3 -m venv .venv` y `.venv/bin/pip install -r requirements.txt`.
3. Abre `com.ejemplo.mibot.plist` y cambia `/ruta/a/tu/carpeta` (las cuatro veces) por la carpeta del bot (te la dice `pwd`).
4. Instálala y enciéndela:
   ```
   cp com.ejemplo.mibot.plist ~/Library/LaunchAgents/
   launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.ejemplo.mibot.plist
   ```
   `RunAtLoad` hace que arranque al iniciar sesión, y `KeepAlive`, que **se levante si se cae**.
5. **¿Está vivo?** `launchctl list | grep mibot` (el primer número es el proceso; si sale `-`, no está en marcha, y el segundo es cómo terminó la última vez) y `tail -n 30 bot.log`.

Para pararlo: `launchctl bootout gui/$(id -u)/com.ejemplo.mibot`.

### Windows (Programador de tareas)

1. En la carpeta del bot: `python -m venv .venv` y `.venv\Scripts\pip install -r requirements.txt`.
2. Abre el **Programador de tareas** (búscalo en el menú Inicio) → **Crear tarea básica**. Nombre: `Mi bot`. Desencadenador: **Al iniciar el equipo**. Acción: **Iniciar un programa** → Programa: el `arrancar_windows.bat` de la carpeta (botón *Examinar*); **Iniciar en**: la carpeta del bot. Marca *Abrir el diálogo Propiedades* y pulsa *Finalizar*.
3. En las propiedades:
   - *General*: **Ejecutar tanto si el usuario inició sesión como si no** (sin esto, al encender no arrancaría hasta que entres; además, así va sin ventana. Te pedirá tu contraseña de Windows).
   - *Configuración*: **quita** *Detener la tarea si se ejecuta durante más de 3 días* (viene puesto y te mataría el bot a los tres días).
4. Botón derecho en la tarea → **Ejecutar**. El `.bat` arranca el bot y, si se cae, **lo vuelve a arrancar** a los 10 segundos.
5. **¿Está vivo?** En el Programador, la tarea dice *En ejecución*. Y las últimas líneas del registro, en PowerShell dentro de la carpeta: `Get-Content bot.log -Tail 30`.

Para pararlo: botón derecho → *Finalizar*, y si el bot aún contesta, cierra `python` en el Administrador de tareas.

**El tope de memoria en Mac y Windows:** sus fichas no tienen uno sencillo y fiable como el `MemoryMax` de Linux. Si el bot va a vivir ahí, échale un ojo de vez en cuando en el Monitor de Actividad (Mac) o el Administrador de tareas (Windows). Para bots que funcionan todo el día, lo suyo es un servidor Linux.

### El error 409: un bot, un programa

Si **dos programas** leen el mismo bot a la vez (el servicio y una ventana que dejaste abierta, o el mismo bot en dos ordenadores), se pisan y Telegram da error. El bot lo detecta y lo escribe en su registro:

```
Error 409 Conflict: hay OTRO programa leyendo este mismo bot a la vez (otra ventana, otro ordenador o el servicio). Cada bot, un solo programa: para el otro.
```

Busca el otro y páralo: la ventana abierta (`Ctrl+C`), otro servicio con la misma clave o el bot en otro ordenador. Si el 409 habla de *webhook*, tu bot tiene puesta otra forma de recibir mensajes: el registro te dice cómo quitarla.

## Cómo lo compruebas

- **Se levanta solo**: tumba el bot (paso 5 de Linux, o cierra `python` en el Administrador de tareas / Monitor de Actividad) y a los pocos segundos vuelve a contestar a `/estado`, con la hora de arranque nueva.
- **Arranca al encender**: reinicia el ordenador, no toques nada, y escríbele `/estado`.
- **Está vivo**: el estado y las últimas líneas del registro. Pídeselo a Claude: «mira el estado del servicio del bot y las últimas líneas de su registro».

## Los tres fallos

1. **Bots arrancados a mano.** Viven mientras la ventana esté abierta. Como servicio, se levantan solos y arrancan al encender.
2. **Sin tope de memoria.** Si un bot se vuelve loco, sin tope se puede llevar por delante el ordenador entero. Con `MemoryMax`, cae él y systemd lo vuelve a levantar.
3. **Dos programas con la misma clave de bot.** Telegram da el error 409. Cada bot, un solo programa que lo escuche.

---

Esto no es consejo financiero y aquí no se señala a nadie.
