# Curso de Claude 28: sacar contratos y enlaces de los mensajes de Telegram

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Lee los mensajes que guarda el lector del [capítulo 27](../27-leer-grupos-de-telegram-telethon/) y saca los **contratos de Solana** (la dirección de una moneda: entre 32 y 44 letras y números, sin cero, ni o mayúscula, ni i mayúscula, ni ele minúscula), también los que vienen **dentro de enlaces** a webs de gráficos. Quita los falsos, guarda **una fila por contrato** con el grupo, la hora exacta y el mensaje de la **primera vez**, y cuenta **en cuántos grupos** ha salido.

Viene con un generador de **mensajes de ejemplo inventados** para probarlo sin Telegram y sin internet. Paso a paso en vertical: el vídeo **Curso de Claude 28.2: saca los contratos de los mensajes** (paso a paso).

## La frase para Claude

> Lee los mensajes que guarda mi lector y saca los contratos de Solana, también los que vienen dentro de enlaces; quita los repetidos y apunta el grupo y la hora de la primera vez.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Los mensajes** (opcional para probar): los guarda el lector de **Curso de Claude 27: leer grupos de Telegram con tu propia cuenta (Telethon)** → [`curso-de-claude/27-leer-grupos-de-telegram-telethon`](../27-leer-grupos-de-telegram-telethon/). Para eso hace falta el api_id y el api_hash: el vídeo **Curso de Claude 27.2: saca tu api_id y tu api_hash** (paso a paso). Para probar no hace falta: `crear_ejemplo.py` te inventa 300 mensajes.
- **Nada de claves.** Para saber si un contrato es de verdad una moneda, el programa pregunta a la dirección pública oficial de Solana (`https://api.mainnet-beta.solana.com`), que es gratis y sin cuenta, con la consulta `getAccountInfo` ([documentación oficial](https://solana.com/docs/rpc/http/getaccountinfo)). Tiene límites de uso: si le preguntas mucho seguido te pide que esperes, y el programa espera. Si tienes tu propia dirección RPC, ponla con `--rpc`.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `sacar_contratos.py` | Saca los contratos (también de dentro de enlaces), quita los falsos y los repetidos y lo guarda en `contratos.db`. |
| `crear_ejemplo.py` | Crea `mensajes_ejemplo.json` (300 mensajes inventados de 4 grupos inventados) y `respuestas_ejemplo.json` (lo que contestaría Solana, de ejemplo). Las direcciones son al azar: tienen la forma de un contrato pero **no son ninguna moneda**. |
| `probar.py` | Prueba el patrón con casos de ejemplo: contrato suelto, dentro de un enlace, firma de 88, dirección 0x... |
| `requirements.txt` | Lo que hay que instalar. |

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Crea los mensajes de ejemplo:**

```
python crear_ejemplo.py
```

(En Mac y Linux, `python3`.) Sale `Creados 300 mensajes de ejemplo...`.

**3. Sácale los contratos, sin internet** (usa las respuestas de ejemplo):

```
python sacar_contratos.py --sin-internet
```

Si va bien verás cada contrato como `NUEVO` la primera vez y `repetido` las siguientes, los descartados, y al final:

```
300 mensajes leídos -> 3 contratos guardados, 3 descartados. Todo en contratos.db

CONTRATO     PRIMER GRUPO               PRIMERA HORA         GRUPOS
xxxxxx…xxxx  Grupo Luna (ejemplo)       2026-11-03T10:02:36     3
xxxxxx…xxxx  Grupo Cohete (ejemplo)     2026-11-03T10:17:12     2
xxxxxx…xxxx  Grupo Luna (ejemplo)       2026-11-03T10:38:48     1
```

Los tres descartados son una cartera, la cuenta de un par de una web de gráficos (en algunos enlaces va el par y no la moneda) y una dirección que no existe. La firma de 88 caracteres y la dirección 0x de otra cadena ni siquiera llegan a contar como candidatos.

**4. Con tus mensajes de verdad**, los del lector del capítulo 27, y preguntando a Solana:

```
python sacar_contratos.py --entrada ../27-leer-grupos-de-telegram-telethon/mensajes.db
```

Puedes repetirlo cuando quieras: lo que ya está guardado no se duplica, y lo que ya se le preguntó a Solana no se vuelve a preguntar.

## Cómo lo compruebas

`python probar.py` tiene que acabar en `TODO BIEN`. Luego abre `contratos.db` (por ejemplo con [DB Browser for SQLite](https://sqlitebrowser.org/), gratis): en la tabla `contratos` hay **una fila por contrato**, con `primer_grupo`, `primera_hora`, `primer_mensaje`, `origen` (texto o enlace) y `grupos` (en cuántos grupos ha salido). Busca uno en tus mensajes y mira que la hora es la del primer mensaje en que salió.

## Los tres fallos

1. **Fiarte de todo lo que tiene forma de contrato.** También hay carteras, movimientos y pares. Por eso se pregunta a Solana si de verdad es una moneda, y lo que no, se descarta.
2. **Guardar cada repetido como si fuera nuevo.** El mismo contrato llega por diez grupos: se guarda una vez y se cuenta en cuántos grupos ha salido. Contar eso fue de lo más útil que medimos.
3. **No apuntar la hora exacta.** Sin la hora de la primera vez, luego no puedes medir nada.

Lo siguiente: mandarte por Telegram solo los que cumplan tus condiciones, en **Curso de Claude 29: filtrar y reenviar a Telegram solo lo que te interesa** → [`curso-de-claude/29-filtrar-y-reenviar`](../29-filtrar-y-reenviar/).

---

Esto no es consejo financiero y aquí no se señala a nadie.
Todo en papel, sin dinero real.
