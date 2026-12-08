# Curso de Claude 23: que tu bot te mande el gráfico con tus líneas

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Dibuja **sin pantalla** el gráfico de la última hora: velas verdes si sube y rojas si baja, una media de las últimas 20 velas, **la zona que vigilas** pintada en color (un *hueco* que ha dejado el precio: verde si es a favor de subir, rojo si es de bajar) y, como ejemplo en papel, las líneas de entrada, de recoger beneficio y de cortar pérdida. Te lo manda por Telegram como **foto con un texto corto**, y **solo cuando pasa algo**: si no hay un hueco nuevo, no manda nada.

Los precios salen gratis y sin clave de la dirección pública de velas de Binance (como en el [capítulo 22](../22-precios-del-mercado-gratis/)). No opera: las líneas son un ejemplo dibujado.

## La frase para Claude

> Cuando pase algo, mándame por Telegram el gráfico de la última hora con mis líneas pintadas y un texto corto de lo que ha visto.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Saber de dónde salen los precios** (gratis, sin clave): **Curso de Claude 22: lee precios del mercado gratis (Bitcoin, Nasdaq y oro)** → [`curso-de-claude/22-precios-del-mercado-gratis`](../22-precios-del-mercado-gratis/) y su short *Precios del mercado sin pagar un euro*. Para leer precios **no hace falta ninguna clave de exchange**.
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather` en Telegram: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), y el short *Esa clave es la llave del bot*. Mandar fotos por el bot: **Curso de Claude 20: botones, fotos y archivos en tu bot de Telegram** → [`curso-de-claude/20-botones-fotos-y-archivos`](../20-botones-fotos-y-archivos/). Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial).
- **Tu número de chat de Telegram** (`TELEGRAM_CHAT_ID`), para que el bot te escriba solo a ti. Lo explica **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/) y el short *Cada mensaje lleva quién lo manda*.
- **Paso a paso en vertical**: el vídeo **Curso de Claude 23.2: tu gráfico al móvil** (paso a paso).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `grafico.py` | Baja las velas de la última hora, busca el hueco y dibuja el gráfico en una imagen (con la librería gratuita `mplfinance`). |
| `vigia_grafico.py` | Mira cada 5 minutos y, solo si hay un hueco nuevo, te manda la foto con el texto. |
| `.env.ejemplo` | Las claves del bot y tus números (qué mercado, tamaño mínimo del hueco, líneas de salida). |
| `requirements.txt` | Las librerías que hacen falta. |

Al usarlo se crean `grafico.png` (el último gráfico) y `ultimo_aviso.txt` (el último hueco avisado, para no repetirlo).

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Pruébalo sin Telegram** (no necesita claves; en Mac y Linux, `python3`):

```
python vigia_grafico.py prueba
```

Si va bien, sale `Gráfico guardado en grafico.png` y el texto que te mandaría, algo así (los números serán los del momento):

```
👀 Visto: hueco a favor de bajar (74,930.01 – 74,978.00 $) a las 16:40 UTC
Precio ahora: 74,934.01 $
Hecho: entrada EN PAPEL de ejemplo en 74,930.01 $ · beneficio 74,480.43 $ · corte 75,154.80 $
```

Abre `grafico.png`: velas, la media en azul, la zona en color y las tres líneas discontinuas, con una leyenda debajo. Si en la última hora no hay hueco, sale `Ningún hueco a la vista` y el gráfico sin zona.

**3. Copia `.env.ejemplo` a `.env`** y rellena `TELEGRAM_TOKEN` (la clave de BotFather) y `TELEGRAM_CHAT_ID` (tu número de chat). Si quieres, cambia `SIMBOLO` (un símbolo de Binance), `HUECO_MINIMO_PCT` (huecos más pequeños no cuentan) y las líneas de ejemplo `BENEFICIO_PCT` y `CORTE_PCT`.

**4. Una vuelta de verdad:**

```
python vigia_grafico.py una
```

Si hay un hueco nuevo, te llega la foto al móvil y en la terminal sale `Aviso enviado al móvil`. Si lo lanzas otra vez enseguida, sale `Nada nuevo: no mando nada.` Eso es lo que tiene que pasar.

**5. Déjalo vigilando:**

```
python vigia_grafico.py
```

Mira cada 5 minutos y solo te escribe cuando aparece un hueco nuevo. `Ctrl+C` para pararlo. Para que siga vivo con la terminal cerrada: **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`../21-bot-24-horas/`](../21-bot-24-horas/).

Si Binance no responde desde tu país (error 451 o 403), el programa prueba solo la dirección oficial de **solo datos de mercado**, `data-api.binance.vision` (lo explica el [capítulo 22](../22-precios-del-mercado-gratis/)). Si usas otra fuente, que Claude lo adapte.

## Cómo lo compruebas

Abre el mismo mercado en la aplicación de bolsa que uses, con velas de 1 minuto, y compara: las velas tienen que ser las mismas y el hueco tiene que estar donde lo pinta. Luego mira cuántos avisos te llegan en un día: si son muchísimos, sube `HUECO_MINIMO_PCT`.

## Los tres fallos

1. **Mandar solo números**, que no se entienden de un vistazo. Por eso va la foto con el texto debajo: qué ha visto, a qué precio y qué ha hecho.
2. **Gráficos con tantas líneas que no se ve nada.** Aquí hay velas, una media, una zona y, si hay operación, sus tres líneas. Ni una más.
3. **Mandarlos sin parar.** Solo cuando pasa algo (un hueco nuevo). Si no, acabarías silenciándolo.

---

Esto no es consejo financiero y aquí no se señala a nadie. Todo en papel, sin dinero real.
