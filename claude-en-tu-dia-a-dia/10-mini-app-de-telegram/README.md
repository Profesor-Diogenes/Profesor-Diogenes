# Claude en tu día a día 10: una mini app de Telegram en la que solo entra quien tú digas

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Una **mini app** es una página web que se abre dentro de Telegram, desde un botón del bot. Se ve como una aplicación más, pero por dentro es una web normal. Esta es **privada**, y tiene tres piezas:

- **La página** (`web/index.html`): lo que ve el usuario.
- **Un servidor pequeño** (`servidor.py`): le da los datos a la página, pero solo después de comprobar **en cada petición** la firma oficial de Telegram, que los datos no tengan más de siete días y que ese usuario esté en tu lista.
- **Un bot portero** (`portero.py`): al que le escribe no le enseña nada, solo un botón para mandar su número. Comprueba que el contacto sea **de quien lo manda**, lo compara con **tu lista de teléfonos** y, si está, le da el botón de la app.

Viene con una prueba (`probar.py`) que no necesita Telegram ni claves.

## La frase para Claude

> Escríbeme una mini app privada de Telegram, con un bot portero que pida el número con un botón y solo deje pasar a mi lista. El servidor comprueba en cada petición la firma oficial de Telegram. La clave, en un archivo aparte.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedírselo. Cómo se crea y qué plan te sirve: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../../curso-de-claude/01-que-es-claude/).
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather` en Telegram: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../../curso-de-claude/18-tu-primer-bot-de-telegram/), y el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial). Los botones del bot los explica **Curso de Claude 20: botones, fotos y archivos en tu bot de Telegram** → [`curso-de-claude/20-botones-fotos-y-archivos`](../../curso-de-claude/20-botones-fotos-y-archivos/).
- **Una dirección con candado (https) que llegue a tu ordenador.** Telegram no abre mini apps sin candado, así que `http://127.0.0.1` no vale. Cómo sacar tu web de casa por un túnel, sin abrir puertas en el router: **Claude en tu día a día 9: tu propia web desde tu casa sin abrir puertas a internet** → [`claude-en-tu-dia-a-dia/09-tu-web-desde-casa`](../09-tu-web-desde-casa/) (y el short *No abras puertas en el router*). El túnel tiene que apuntar al puerto del servidor (`PUERTO` del `.env`, 8000 si no lo cambias).
- **Los teléfonos de quien quieres que entre.** Solo eso: no hace falta saber su usuario de Telegram.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `portero.py` | El bot portero: botón de mandar el número, contacto propio, tu lista y el botón de la app. |
| `servidor.py` | El servidor: firma de Telegram en cada petición, siete días como mucho y tu lista. Sin página de rutas. |
| `web/index.html` | La página que se abre dentro de Telegram (un panel de ejemplo; aquí pones lo tuyo). |
| `comun.py` | Lo que comparten los dos: leer el `.env`, dejar los números igual y la receta de la firma. |
| `probar.py` | Prueba todo sin Telegram y con una clave inventada. |
| `.env.ejemplo` | Los datos que tienes que rellenar tú. |

Cuando alguien pasa el portero, su número de usuario de Telegram se apunta en `datos/autorizados.json` (se crea solo). Para echar a alguien, bórralo de ahí y quita su teléfono del `.env`.

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Pruébalo sin Telegram** (no necesita claves):

```
python probar.py
```

Si va bien, verás los tres formatos del mismo número quedar iguales (`34600000001`), a Ana `DENTRO`, a Ana con el contacto de Luis `RECHAZADO: el contacto no es suyo`, a Pepe `RECHAZADO: no está en la lista`, y en el servidor: firma buena `200`, nombre cambiado `401 firma mala`, firma con otra clave `401`, datos de hace 8 días `401 caducado`, Pepe `403 no autorizado`, navegador normal `401 sin datos de Telegram`, y `/docs`, `/redoc` y `/openapi.json` en `404`. Al final, `TODO BIEN`.

**3. Copia `.env.ejemplo` a `.env`** y rellena tus datos:
- `BOT_TOKEN`: la clave que te dio BotFather. **Va aquí y en ningún otro sitio**: ni en el código ni en un chat.
- `URL_APP`: la dirección con candado de tu túnel, por ejemplo `https://miapp.tudominio.com/`.
- `TELEFONOS_AUTORIZADOS`: los teléfonos que pueden entrar, separados por comas. Da igual cómo los escribas (`+34 600 000 001`, `600000001`, `0034-600-000-001`): se dejan todos igual antes de comparar.
- `PREFIJO`: el prefijo de país que se pone a los números que lleguen sin él (34 es España).

**4. Arranca el servidor** en una terminal:

```
python servidor.py
```

Saldrá `Servidor en http://127.0.0.1:8000`. Escucha solo dentro de tu ordenador: desde fuera se llega por el túnel.

**5. Arranca el portero** en otra terminal:

```
python portero.py
```

Saldrá `Portero en marcha. N teléfonos en la lista.` Escríbele `/start` a tu bot: te saldrá el botón **📱 Mandar mi número**. Púlsalo y, si tu número está en la lista, te dará el botón **Abrir la app**. Para pararlos, `Ctrl+C`.

Los dos tienen que quedar siempre encendidos. Cómo hacer que un programa funcione 24 horas y se levante solo: **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`curso-de-claude/21-bot-24-horas`](../../curso-de-claude/21-bot-24-horas/).

## Cómo lo compruebas

1. **Abre la dirección en un navegador normal**, fuera de Telegram: la página carga, pero dice `Sin acceso (401)`. No le llega ningún dato.
2. **Pide a alguien que no esté en la lista que escriba al bot**: no debe pasar del botón del número (`No tienes acceso.`).
3. **Entra tú**: tiene que abrir y saludarte por tu nombre.
4. **Mira que la página de rutas está apagada**: `https://tu-direccion/docs` tiene que dar `404`. No des pistas.

## Los tres fallos

1. **Claude se fía del usuario que dice la página**, sin comprobar la firma. Cualquiera podría poner un número ajeno y entrar. Corrección: la firma se comprueba en el servidor, en cada petición (es lo que hace `comprobar_firma` en `comun.py`, con la receta oficial de [core.telegram.org/bots/webapps](https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app)).
2. **Acepta cualquier contacto que llega por el botón.** Por un chat también se puede mandar el contacto de otra persona. Corrección: que el contacto sea de quien lo manda.
3. **Mete la clave del bot dentro del código.** Corrección: en un archivo aparte (`.env`), que nunca se comparte.

---

Esto no es consejo financiero y aquí no se señala a nadie.
