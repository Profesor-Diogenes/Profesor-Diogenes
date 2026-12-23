# Claude en tu día a día 19: guardias, vacaciones y recordatorios del equipo que llegan solos

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Tres programas para un equipo pequeño:

- **El secretario** (`secretario.py`), un bot de Telegram: alguien del equipo escribe «me cojo del 7 al 11 de diciembre»; la **IA de casa** (un modelo en tu ordenador, con Ollama) **solo entiende** el mensaje; **las reglas las aplica el código**, siempre igual: choques con su grupo, máximo de gente fuera, días que le quedan, **laborables sin festivos**. Antes de apuntar pregunta: *¿Son definitivas? [Sí] [No]*. Si cambia la **rueda de guardias**, avisa a los jefes y **solo a los afectados**.
- **El calendario** (`calendario.py`): lo pasa todo a un **calendario compartido de Google**, cada 5 minutos, **tocando solo sus citas**. Con **modo en seco**: dice lo que haría sin tocar nada.
- **El recordatorio** (`aviso_banco.py`): cada mañana mira cuánto le queda al permiso del banco (el de [Día a día 2](../02-banco-en-solo-lectura/)) y, si quedan 20 días o menos, te avisa por Telegram con lo que tienes que pedirle a Claude. Con **modo de prueba**.

Viene con un **equipo de ejemplo inventado** (`normas.json`) para probar las reglas sin Telegram, sin Google y sin IA. Lo tienes también en corto y en vertical: el vídeo **Claude en tu día a día 19.2: vacaciones y guardias del equipo** (paso a paso).

## La frase para Claude

> Escríbeme un programa para las vacaciones y las guardias del equipo con estas normas. La inteligencia artificial solo entiende el mensaje; las reglas, en el código. Cuenta laborables sin festivos, pide confirmación, y pásalo a un calendario compartido tocando solo tus citas.

«Estas normas» son las tuyas, por escrito (paso 1 del vídeo): pégale tu `normas.json` o escríbelas en la misma conversación. Sin eso, Claude se las inventa.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather` en Telegram: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../../curso-de-claude/18-tu-primer-bot-de-telegram/), el short *Esa clave es la llave del bot* y el vídeo 19.2. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial). Los botones Sí/No los explica **Curso de Claude 20: botones, fotos y archivos en tu bot de Telegram** → [`curso-de-claude/20-botones-fotos-y-archivos`](../../curso-de-claude/20-botones-fotos-y-archivos/).
- **El número de chat de cada persona del equipo** (van en `normas.json`, `chat_telegram`): así el secretario sabe quién escribe sin preguntárselo a la IA. Cómo se ve tu número: **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../../curso-de-claude/19-comandos-y-solo-a-ti/) y el short *Cada mensaje lleva quién lo manda*. Si alguien no lo sabe, que le escriba al bot: en la terminal saldrá `Mensaje de un chat que no está en normas.json: ...`.
- **La IA de casa: Ollama y un modelo** (gratis, en tu ordenador; va mucho mejor con tarjeta gráfica). Ningún vídeo nuestro enseña todavía a instalarlo (sale en el 20.2); en corto: bájalo de [ollama.com/download](https://ollama.com/download), instálalo y en una terminal escribe `ollama pull qwen3:8b` (o el modelo que prefieras; pon su nombre en `OLLAMA_MODELO`). Solo tiene que entender frases cortas: no hace falta uno grande. Guía oficial de lo que usa el programa: [docs.ollama.com/api/generate](https://docs.ollama.com/api/generate). Sin Ollama el secretario también funciona con órdenes: `/vacaciones 2026-12-07 2026-12-11`, `/dias`, `/guardias`.
- **Una cuenta de Google y un calendario compartido** (gratis). Crea un calendario nuevo solo para esto ([cómo crear un calendario](https://support.google.com/calendar/answer/37095?hl=es)) y compártelo con tu equipo ([cómo compartirlo](https://support.google.com/calendar/answer/37082?hl=es)). Su ID está en Google Calendar → los tres puntos del calendario → **Configuración y uso compartido** → **Integrar el calendario** → **ID de calendario**: va en el `.env` como `CALENDARIO_ID`. Mejor un calendario aparte que el tuyo de siempre.
- **El permiso del programa para escribir en ese calendario: un ID de cliente de Google Cloud** (gratis). El vídeo 19.2 enseña la página oficial donde se crea; ningún vídeo nuestro lo hace todavía entero. Pasos (guía oficial: [developers.google.com/workspace/calendar/api/quickstart/python](https://developers.google.com/workspace/calendar/api/quickstart/python?hl=es)):
  1. Entra en [console.cloud.google.com](https://console.cloud.google.com) con tu cuenta de Google, crea un proyecto (arriba, selector de proyectos → **Proyecto nuevo**) y activa la **API de Google Calendar**: [console.cloud.google.com/apis/library/calendar-json.googleapis.com](https://console.cloud.google.com/apis/library/calendar-json.googleapis.com) → **Habilitar**.
  2. Menú → **Plataforma de autenticación de Google** → **Información de la marca** → **Comenzar**: nombre de la app (el que quieras), tu correo, y en **Público** elige **Externo** (con una cuenta normal de Gmail no sale *Interno*). Acepta y **Crear**.
  3. En **Público** → **Usuarios de prueba**, añade **tu propio correo**.
  4. Menú → **Plataforma de autenticación de Google** → **Clientes** ([console.cloud.google.com/auth/clients](https://console.cloud.google.com/auth/clients)) → **Crear cliente** → tipo **Aplicación de escritorio** → **Crear**. Descarga el JSON y guárdalo como **`datos/credenciales_google.json`** (crea la carpeta `datos` si no está). No se comparte ni se sube a ningún sitio.
  5. La primera vez que arranques `calendario.py` se abre el navegador: entra con tu cuenta, verás un aviso de *«Google no ha verificado esta aplicación»* (es la tuya: **Continuar**) y acepta. Se guarda un permiso en `datos/token_google.json`.

  Ojo: mientras la app esté en modo **Prueba**, Google hace caducar ese permiso **a los 7 días** ([lo dice aquí](https://developers.google.com/identity/protocols/oauth2?hl=es)). Cuando pase, borra `datos/token_google.json` y vuelve a arrancar para aceptarlo otra vez; o, en **Público**, pulsa **Publicar app** (sigue siendo solo tuya mientras nadie más tenga el ID de cliente).

  **¿Se paga?** Hoy no: Google dice que todo uso normal de la API de Calendar es **sin costo adicional**, con un límite de 600 peticiones por minuto y usuario; también avisa de que más adelante en 2026 pasarse de los límites podría cobrarse ([cuotas y precios](https://developers.google.com/workspace/calendar/api/guides/quota?hl=es)). Este programa hace unas pocas peticiones cada 5 minutos. Lo que gastas se ve en la consola de Google Cloud → **APIs y servicios** → **API de Google Calendar** → **Métricas** y **Cuotas**.
- **Para el aviso del banco: el permiso del banco del [Día a día 2](../02-banco-en-solo-lectura/)**, **Claude en tu día a día 2: conectar Claude a tu banco en solo lectura** (el programa lee la fecha de su sesión). Si no lo tienes montado, pon la fecha de caducidad a mano en el `.env` (`PERMISO_CADUCA`).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `normas.json` | Paso 1: **tus** normas por escrito (grupos, rueda de guardias, máximo fuera, días por persona, festivos de todos y de cada sitio, jefes y chats). Ahora tiene un equipo **inventado**. |
| `reglas.py` | Las reglas, en el código: laborables sin festivos, choques, máximo fuera, días que quedan, rueda de guardias y a quién avisar. |
| `ia_casa.py` | La IA de casa (Ollama): **solo** convierte el mensaje en una orden, y el programa comprueba que la orden tenga sentido. |
| `secretario.py` | El bot de Telegram del equipo: entiende, comprueba, pide confirmación, apunta y avisa. |
| `calendario.py` | Pasa guardias y vacaciones al calendario compartido, solo sus citas, con `--seco`, `--bucle` y `--ejemplo`. |
| `aviso_banco.py` | El recordatorio del permiso del banco, con `--prueba`. |
| `probar.py` | Prueba las reglas con el equipo de ejemplo, sin nada más. |
| `vacaciones_ejemplo.json`, `calendario_ejemplo.json` | Datos inventados para `probar.py` y `calendario.py --ejemplo`. |
| `.env.ejemplo` | Los datos que tienes que rellenar tú. |

Lo que se crea solo: `datos/vacaciones.json` (las vacaciones confirmadas) y `datos/token_google.json` (el permiso de Google). En `datos/` pones tú `credenciales_google.json`.

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Prueba las reglas con el equipo de ejemplo** (sin claves):

```
python probar.py
```

(En Mac y Linux, `python3`.) Si va bien verás:

```
== Vacaciones (ya apuntadas: Luis y Sara, del 21 al 24/12)
Ana pide del 2026-12-21 al 2026-12-23
  NO: choca con otro de su grupo (Luis); se pasa del máximo de gente fuera (2) el 21/12
Pablo pide del 2026-12-22 al 2026-12-23
  NO: se pasa del máximo de gente fuera (2) el 22/12
Jorge pide del 2026-01-12 al 2026-02-13
  NO: pide 25 días y le quedan 22
Marta pide del 2026-12-07 al 2026-12-11
  4 días laborables (sin festivos). ¿Son definitivas? [Sí] [No]
Jorge pide del 2026-12-07 al 2026-12-11
  3 días laborables (sin festivos). ¿Son definitivas? [Sí] [No]

== Guardias: Marta se va del 21 al 27/12
  semana 14/12: Ana    -> Ana
  semana 21/12: Marta  -> Pablo
  semana 28/12: Pablo  -> Sara
  semana 04/01: Sara   -> Jorge
```

Fíjate en Marta y Jorge: la misma semana, 4 días para una y 3 para el otro, porque el 8 es festivo para todos y el 9 solo para el almacén.

Y el calendario en seco con datos de ejemplo: `python calendario.py --ejemplo`. Tiene que salir `NO TOCO   Cena de Navidad (no es mía)` y lo que crearía, cambiaría y quitaría.

**3. Escribe tus normas** en `normas.json`: tus grupos, la rueda, `guardias_desde` (el lunes en que empieza la rueda), el máximo fuera, los días por persona, los festivos (`todos` y, si un grupo está en otro sitio, los suyos con el nombre del grupo), los jefes y el chat de cada uno.

**4. Copia `.env.ejemplo` a `.env`** y rellena `TELEGRAM_TOKEN`, `TELEGRAM_CHAT_ID` (el tuyo, para el aviso del banco), `OLLAMA_MODELO`, `CALENDARIO_ID` y `SESION_BANCO` o `PERMISO_CADUCA`.

**5. Arranca el secretario:**

```
python secretario.py
```

Sale `Secretario en marcha: 6 personas con chat.` En nuestra prueba (con un Telegram y una IA de prueba) pasó esto:

```
--> Marta [Sí][No]: Marta, del 28/12/2026 al 31/12/2026: 4 días laborables (sin festivos). ¿Son definitivas?
    (Marta pulsa Sí)
--> Marta: Apuntado: 4 días. Te quedan 18 este año.
--> Marta: Las vacaciones de Marta cambian las guardias:
           semana 28/12: ahora Pablo (antes Marta)
           semana 04/01: ahora Sara (antes Pablo)
--> Pablo: Pablo: la semana del 28/12 ahora te toca la guardia a ti.
--> Sara: Sara: la semana del 04/01 ahora te toca la guardia a ti.
--> Pablo: Pablo: la semana del 04/01 ya no te toca la guardia.
```

A Ana, Luis y Jorge no les llegó nada: no les cambiaba. Si la IA de casa está apagada contesta `Ahora no te entiendo: la IA de casa no responde`, y si se inventa una orden que no existe, `No te he entendido`: nunca apunta nada por su cuenta.

**6. El calendario. Primero en seco**, siempre:

```
python calendario.py --seco
```

La primera vez se abre el navegador para dar el permiso (paso 5 de *Lo que necesitas antes*). Mira la lista: `NO TOCO` para lo que puso otra persona, y `CREARÍA`, `CAMBIARÍA`, `QUITARÍA` para lo suyo. Si te cuadra, `python calendario.py` lo hace de verdad (`CREO`, `CAMBIO`, `QUITO`, y `Hecho: N cambios.`). Una segunda pasada tiene que decir `Nada que cambiar.` Para que lo repita cada 5 minutos: `python calendario.py --bucle`.

**7. El aviso del banco.** Primero en modo de prueba, que lo manda aunque falten meses:

```
python aviso_banco.py --prueba
```

Te tiene que llegar `🟠 Al permiso del banco le quedan 111 días (caduca el 01/03/2027). Pídele a Claude: «Renueva el permiso del banco del capítulo 2 antes de que caduque» (modo prueba)`. Sin `--prueba`, con margen de sobra, solo dice `Quedan más de 20 días: nada que avisar.` Si ya ha caducado, el aviso es `🔴 CADUCADO hace N días`. Prográmalo cada mañana:
- **Windows**: Programador de tareas → Crear tarea básica → Diariamente a las 8:00 → programa `python`, argumentos `aviso_banco.py`, "Iniciar en": esta carpeta.
- **Mac / Linux**: `crontab -e` y añade `0 8 * * * cd /ruta/a/esta/carpeta && python3 aviso_banco.py` (cambia la ruta por la tuya).

Para que el secretario y el calendario sigan funcionando con el ordenador desatendido y se levanten solos, mira **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`curso-de-claude/21-bot-24-horas`](../../curso-de-claude/21-bot-24-horas/).

## Cómo lo compruebas

- `python probar.py` con tus normas y casos que conozcas: unas vacaciones que chocan, otras que se pasan de días, una semana con festivo. Cuenta tú los laborables con un calendario en la mano.
- El calendario, **siempre en seco antes**. Pon a mano una cita tuya en el calendario compartido y mira que sale `NO TOCO` y que sigue ahí después de la pasada real.
- El aviso del banco, con `--prueba`: que te llegue de verdad al móvil.

## Los tres fallos

1. **Claude deja que la IA decida** (si se pueden coger los días, quién lo pide). Corrección: la IA solo entiende (`ia_casa.py`); quién escribe lo dice su chat, y las reglas, en el código (`reglas.py`), siempre igual.
2. **El calendario borra o cambia cosas que puso otra persona.** Corrección: cada cita suya lleva una señal propia (`creado_por: equipo-bot`, guardada dentro de la cita) y solo toca esas. Y antes, modo en seco.
3. **Cuenta días naturales y se olvida de los festivos.** Corrección: laborables, quitando sábados, domingos y los festivos de cada sitio (`festivos` en `normas.json`).

---

Esto no es consejo financiero y aquí no se señala a nadie.
