# Curso de Claude 29: filtrar y reenviar a Telegram solo lo que te interesa

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

De cientos de contratos guardados, a tu móvil solo tienen que llegar unos pocos: los que cumplen **tus** condiciones. Este programa coge los contratos que guarda el [capítulo 28](../28-sacar-contratos-y-enlaces/) y te manda por Telegram, **con un bot** (nunca con la cuenta que lee los grupos), solo los que pasan el filtro de `condiciones.json`: tamaño mínimo y máximo, dinero que hay detrás y en cuántos grupos ha salido. Cada aviso lleva sus datos y **un enlace para mirarlo**, no se repite nunca y queda apuntado con su hora en `avisados.csv`.

Las condiciones van **en un archivo aparte** que se vuelve a leer en cada repaso: cambias un número y el siguiente repaso ya lo usa, sin reiniciar. Viene con **datos de ejemplo inventados** para probarlo sin internet. Paso a paso en vertical: el vídeo **Curso de Claude 29.2: filtra y reenvía tus avisos** (paso a paso).

## La frase para Claude

> Con los contratos que guarda mi lector, mándame por Telegram solo los que cumplan las condiciones de este archivo, sin repetir, cada uno con un enlace para mirarlo.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather`: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), y el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial). **Un bot, no la cuenta lectora**: leer y publicar, separados.
- **Adónde van los avisos** (`TELEGRAM_CHAT_ID`): tu privado o un grupo tuyo donde esté el bot. Cómo sacar tu número de chat: **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/), y el short *Cada mensaje lleva quién lo manda*.
- **Los contratos** (para usarlo de verdad): los guarda **Curso de Claude 28: sacar contratos y enlaces de los mensajes de Telegram** → [`curso-de-claude/28-sacar-contratos-y-enlaces`](../28-sacar-contratos-y-enlaces/), con los mensajes del lector de **Curso de Claude 27** → [`curso-de-claude/27-leer-grupos-de-telegram-telethon`](../27-leer-grupos-de-telegram-telethon/). Para probar no hace falta: `crear_ejemplo.py` te inventa 240.
- **Una fuente de datos para el tamaño y el dinero detrás** (solo para usarlo de verdad). Va en **una sola función**, `datos_de()` de `reenviador.py`, para que la cambies por la que tú quieras. Trae dos:
  - `FUENTE=ejemplo`: datos inventados, sin internet. Es lo que viene puesto.
  - `FUENTE=dexscreener`: si usas DexScreener, su API pública es gratis y sin clave (como mucho 300 consultas por minuto para esta consulta, según su [documentación oficial](https://docs.dexscreener.com/api/reference)). Ahí "tamaño" es su capitalización y "dinero detrás", la liquidez en dólares de sus pares. No es una recomendación: cualquier web de datos vale si cambias esa función.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `reenviador.py` | Lee los contratos, relee `condiciones.json` en cada repaso, filtra, manda los que pasan por tu bot y apunta cada aviso en `avisados.csv`. |
| `condiciones.json` | **Tus** condiciones: `tamano_min`, `tamano_max`, `dinero_detras_min` (en dólares) y `grupos_min`. |
| `crear_ejemplo.py` | Crea `contratos_ejemplo.db` (240 contratos inventados, `EJ-001`...) y `datos_ejemplo.json` (su tamaño y su dinero detrás, inventados). |
| `.env.ejemplo` | Plantilla del `.env`: tu bot, adónde avisa, de dónde lee y qué fuente de datos usa. |
| `requirements.txt` | Lo que hay que instalar. |

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Crea los datos de ejemplo:**

```
python crear_ejemplo.py
```

(En Mac y Linux, `python3`.)

**3. Copia `.env.ejemplo` a `.env`** y pon tu `TELEGRAM_TOKEN` y tu `TELEGRAM_CHAT_ID`. Deja `CONTRATOS_DB=contratos_ejemplo.db` y `FUENTE=ejemplo` para probar.

**4. Haz un repaso:**

```
python reenviador.py --una-vez
```

Si va bien verás:

```
[10:00:00] Condiciones: {'tamano_min': 50000, 'tamano_max': 2000000, 'dinero_detras_min': 40000, 'grupos_min': 4}
  Enviado: EJ-101 (Moneda ejemplo 101)
  ...
  Leídos: 240 · ya avisados: 0 · nuevos que pasan el filtro: 4 · enviados ahora: 4
```

y en Telegram te llegan 4 avisos como este:

```
🔔 Moneda ejemplo 101 (EJEMPLO)
Tamaño: 120.000 $
Dinero detrás: 90.000 $
Grupos donde ha salido: 5
Primera vez: Grupo Faro (ejemplo), 2026-11-03 09:41
Míralo: https://example.com/token/EJ-101
```

Vuelve a lanzarlo: ahora sale `ya avisado, lo salto` y no te llega nada repetido.

**5. Déjalo repasando solo:** `python reenviador.py` repasa cada `REPASO_MINUTOS` (10 por defecto). Con él en marcha, abre `condiciones.json`, cambia `dinero_detras_min` de `40000` a `20000` y guarda: en el siguiente repaso te llegan 3 avisos nuevos, sin reiniciar nada. Para pararlo, `Ctrl+C`.

**6. Con tus contratos de verdad:** en el `.env`, `CONTRATOS_DB=../28-sacar-contratos-y-enlaces/contratos.db` y una `FUENTE` real (o la tuya en `datos_de()`). El enlace de cada aviso lo pone esa función.

## Cómo lo compruebas

Abre `avisados.csv` (con cualquier hoja de cálculo): una fila por aviso, con la hora, el nombre, el tamaño, el dinero detrás y los grupos de ese momento. Ningún contrato puede salir dos veces. A las semanas, mira qué pasó con lo que te avisó y ajusta `condiciones.json` con datos, no a ojo.

## Los tres fallos

1. **Reenviarlo todo.** A los dos días silencias el bot y no lo vuelves a mirar. Un aviso solo vale si llega poco y llega bien.
2. **Meter las condiciones dentro del programa.** Van en `condiciones.json`: cambias un número y listo, sin tocar código ni reiniciar.
3. **Reenviar con la cuenta que lee los grupos.** Lo manda siempre un bot. Leer y publicar, separados.

---

Esto no es consejo financiero y aquí no se señala a nadie. Aquí no se recomienda ninguna moneda: los avisos solo te dicen qué cumple tus condiciones.
Todo en papel, sin dinero real.
