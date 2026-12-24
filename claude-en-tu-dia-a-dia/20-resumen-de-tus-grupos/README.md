# Claude en tu día a día 20: el resumen de tus grupos que llega solo y no se inventa nada

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un programa que, dos veces al día, **lee tus grupos de Telegram en solo lectura** (y, si quieres, los canales de Discord que guarda el bot oficial del [Curso 30](../../curso-de-claude/30-leer-discord/)), baja **solo lo nuevo** desde la última vez, **tira la paja y los repetidos**, y pasa lo demás **en lotes de 25** a un **modelo que corre en tu ordenador** (Ollama), junto con **tu tema**: qué es oro para ti y qué no. Por cada cosa buena, una línea: el dato, el enlace y de dónde sale. **Si no hay nada, dice nada.** Y cada línea se comprueba contra el mensaje del que dice salir: lo inventado se tira.

Todo se apunta en `resumen.md`, una sección por pasada. Viene con **mensajes de ejemplo inventados** para probarlo sin Telegram. Lo tienes también en corto y en vertical: el vídeo **Claude en tu día a día 20.2: el resumen de tus grupos** (paso a paso).

## La frase para Claude

> Escríbeme un programa que lea mis grupos solo en lectura, baje lo nuevo desde la última vez, quite repetidos y pase lo demás, en lotes, a un modelo local con mi tema. Ni una línea inventada: si no hay nada, que diga nada.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Tu api_id y tu api_hash de Telegram** (gratis), las claves oficiales para leer con un programa. Se sacan en [my.telegram.org](https://my.telegram.org) → *Development Tools*. Paso a paso: **Curso de Claude 27: leer grupos de Telegram con tu propia cuenta (Telethon)** → [`curso-de-claude/27-leer-grupos-de-telegram-telethon`](../../curso-de-claude/27-leer-grupos-de-telegram-telethon/), el vídeo **Curso de Claude 27.2: saca tu api_id y tu api_hash** (paso a paso) y el 20.2 de este capítulo. Guía oficial: [core.telegram.org/api/obtaining_api_id](https://core.telegram.org/api/obtaining_api_id). Lo mejor es la **cuenta aparte** que explica el Curso 27 (con su propio número, nunca tu número personal), metida en los grupos que quieras resumir. Si ya tienes su sesión (`lectora.session`), este programa la usa: no hace falta entrar otra vez.
- **La IA de casa: Ollama y un modelo** (gratis, en tu ordenador; va mucho mejor con tarjeta gráfica). Ningún capítulo nuestro lo enseña entero todavía; sale en el vídeo 20.2. En corto: bájalo de [ollama.com/download](https://ollama.com/download), instálalo y en una terminal escribe `ollama pull qwen3:8b` (u otro; pon su nombre en `OLLAMA_MODELO`). Lo que usa el programa: [docs.ollama.com/api/generate](https://docs.ollama.com/api/generate). En tu ordenador no se paga nada por mensaje.
- **Discord (opcional)**: solo donde el servidor te lo permita y con sus normas, con el **bot oficial** que invita el dueño del servidor: **Curso de Claude 30: leer Discord (y el aviso sobre sus normas)** → [`curso-de-claude/30-leer-discord`](../../curso-de-claude/30-leer-discord/). Ese bot guarda los mensajes en su base de datos y este programa solo la lee.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `resumen.py` | Todo: baja lo nuevo (solo lee), quita paja y repetidos, lotes de 25 al modelo local, comprueba cada línea y lo apunta. |
| `grupos.txt` | **Tus** grupos, uno por línea. Lo que no esté aquí, ni se mira. |
| `tema.txt` | **Tu** tema: qué es oro y qué es paja. Ahora tiene uno de ejemplo. |
| `ejemplo/` | Mensajes **inventados** de tres grupos de ejemplo (y cuatro más que «llegan» después). |
| `.env.ejemplo` | Los datos que tienes que rellenar tú. |

Lo que se crea solo: `resumen.md` (el archivo del resumen), `datos/estado.json` (hasta dónde ha leído en cada grupo) y `datos/resumen.session` (tu sesión, si la creas aquí). La sesión es la llave de tu cuenta: no se comparte ni se sube a ningún sitio.

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Pruébalo con los mensajes de ejemplo** (sin Telegram; con Ollama encendido y tu modelo bajado):

```
python resumen.py --ejemplo
```

(En Mac y Linux, `python3`.) Si va bien verás:

```
nuevos desde la última vez: 20
tras quitar paja y repetidos: 8
  lote 1: 8 mensajes -> 5 líneas hasta ahora
apuntado en resumen_ejemplo.md: 5 líneas
```

De 20 mensajes se quedan 8: fuera los saludos, los «jajaja» y el curso que estaba pegado en dos grupos. En `resumen_ejemplo.md` tiene que haber una línea por cosa buena (el editor nuevo, el curso, la subida de precio, la guía y la beca), cada una con su enlace y su grupo, y **ninguna** de las opiniones sin dato. Cuántas líneas salen depende de tu modelo; lo que no puede salir nunca es un enlace que no estaba en los mensajes.

Luego simula que llegan mensajes nuevos: `python resumen.py --ejemplo 2`. Tiene que mirar **solo los 4 nuevos** y apuntar `nada interesante` (son paja). Otra vez lo mismo: `0` nuevos.

Y prueba la caída: apaga Ollama y repite. Tiene que salir `la IA de casa no responde (ConnectionError): NO avanzo, se reintenta en la próxima pasada`, y `datos/estado_ejemplo.json` no cambia.

**3. Copia `.env.ejemplo` a `.env`** y rellena `API_ID`, `API_HASH` y `OLLAMA_MODELO`. En `SESION_TELEGRAM`, la ruta a tu sesión del Curso 27 si la tienes; si no, déjalo como está y crea la sesión una vez:

```
python resumen.py --entrar
```

Te pide el teléfono de la cuenta y el código que te llega a la app de Telegram (y la contraseña, si tiene la verificación en dos pasos).

**4. Escribe tus grupos en `grupos.txt`** (uno por línea, `@nombre` o enlace `https://t.me/...`; tienes que estar dentro) **y tu tema en `tema.txt`**.

**5. Una pasada de verdad:**

```
python resumen.py
```

La primera vez mira los últimos 200 mensajes de cada grupo; desde entonces, solo lo nuevo. Antes de leer copia tu sesión (y borra la copia al acabar), así no pisa la que ya estás usando en otro programa. Si no estás dentro de algún grupo, lo dice y se lo salta.

**6. Dos veces al día, solo:**
- **Windows**: Programador de tareas → Crear tarea básica → Diariamente a las 8:30 → programa `python`, argumentos `resumen.py`, "Iniciar en": esta carpeta. Otra igual a las 20:30.
- **Mac / Linux**: `crontab -e` y añade `30 8,20 * * * cd /ruta/a/esta/carpeta && python3 resumen.py` (cambia la ruta por la tuya).

**7. Pregúntale a Claude.** Cuando quieras saber si hay algo nuevo, ábrelo con Claude (por ejemplo, con Claude Code en esta carpeta, o súbele el archivo) y dile: «Lee resumen.md y dime qué hay nuevo desde ayer». Él lee el archivo; no tus grupos.

## Cómo lo compruebas

- Abre `resumen.md` y, de un par de líneas, busca el mensaje original en el grupo: el dato y el enlace tienen que estar ahí, tal cual.
- Un día flojo tiene que poner `nada interesante`. Eso también es información.
- Que la cuenta **no ha escrito nada** en ningún grupo: en el programa no hay ninguna orden de enviar.

## Los tres fallos

1. **Rellena el resumen con paja** para que parezca que hay algo. Corrección: si no hay nada, `NADA` (y en el archivo, `nada interesante`), y cada línea tiene que llevar el número del mensaje del que sale; si su enlace no está en ese mensaje, se tira.
2. **Si la IA de casa no responde, se salta esos mensajes y los da por leídos.** Corrección: que no avance (`datos/estado.json` solo se toca cuando todos los lotes han ido bien) y lo reintente en la siguiente pasada.
3. **El mismo anuncio, pegado en cinco grupos, te sale cinco veces.** Corrección: quitar los repetidos antes de resumir (y, de paso, ahorras trabajo al modelo).

---

Esto no es consejo financiero y aquí no se señala a nadie.
