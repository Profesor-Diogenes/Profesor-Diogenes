# Curso de Claude 22: lee precios del mercado gratis (Bitcoin, Nasdaq y oro)

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un vigía que **solo lee** precios, gratis y sin claves: Bitcoin y Solana de la dirección pública de velas de Binance, y el Nasdaq y el oro de Yahoo Finanzas con la librería gratuita `yfinance`. Cada 5 minutos baja las últimas **velas** (abre, máximo, mínimo y cierre) y las **guarda** en una base de datos de tu carpeta, para que luego puedas mirar atrás. No opera, no compra, no vende: no tiene ni cómo.

Los mercados que salen son los del vídeo, como ejemplo. Los cambias en `mercados.txt`.

## La frase para Claude

> Monta en mi servidor un programa que lea el precio de Bitcoin cada cinco minutos y lo guarde. Solo leer, sin operar.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedirle el programa con la frase. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Ninguna clave.** Para **leer** precios no hace falta cuenta en Binance ni en Yahoo, ni claves de exchange. Este programa no las pide y no las necesita: si algún día un programa de "solo leer" te pide claves de un exchange, desconfía.
- **Un sitio donde dejarlo encendido** (opcional). Para probarlo, tu ordenador vale. Para que mire día y noche, un servidor: **Curso de Claude 14: qué es un servidor y por qué lo necesitas con Claude** → [`curso-de-claude/14-que-es-un-servidor`](../14-que-es-un-servidor/), y para que siga vivo cuando cierras la terminal, **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`curso-de-claude/21-bot-24-horas`](../21-bot-24-horas/).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `vigia_precios.py` | El vigía: lee las velas, las guarda y te enseña lo guardado. |
| `mercados.txt` | Qué mercados lee y de qué fuente. Son ejemplos: pon los tuyos. |
| `requirements.txt` | Las dos librerías que hacen falta (`requests` y `yfinance`). |

La base de datos se crea sola en `datos/precios.db` la primera vez.

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Haz una lectura** (en Mac y Linux, `python3` en vez de `python`):

```
python vigia_precios.py una
```

Si va bien, sale una línea por mercado, más o menos así (los números serán los del momento):

```
Bitcoin  último    74,928.00  vela de las 16:40 UTC (en curso)  abre 74,914.01 · máx 74,968.01 · mín 74,846.00
Oro      último     4,126.40  vela de las 16:30 UTC (terminó hace 9 min: dato con retraso)  ...
Guardado. Llevas 1289 velas en datos/precios.db
```

Fíjate en el oro: **el dato gratis llega con retraso**, y el programa te lo dice. El Nasdaq solo se mueve cuando la bolsa está abierta; fuera de horario verás la última vela del día.

**3. Déjalo vigilando:**

```
python vigia_precios.py
```

Lee cada 5 minutos, día y noche, hasta que pulses `Ctrl+C`. Si quieres otro ritmo, cambia `MINUTOS = 5` al principio de `vigia_precios.py` (nunca menos de 1).

**4. Mira lo guardado:**

```
python vigia_precios.py ver
```

Te enseña cuántas velas llevas de cada mercado, desde cuándo, y las cinco últimas.

**5. Cambia los mercados** en `mercados.txt` (una línea por mercado: `nombre ; fuente ; símbolo`). Fuentes: `binance` para criptomonedas (símbolos como `BTCUSDT`) y `yahoo` para lo demás (símbolos como los de su web: `^IXIC`, `GC=F`...). Si usas otra fuente de datos, que Claude lo adapte.

### Si Binance no responde desde tu país

En algunos países la dirección normal (`api.binance.com`) contesta con un error **451** o **403**. Binance tiene otra dirección oficial que **solo da datos públicos de mercado**, `data-api.binance.vision` (está en su documentación: [developers.binance.com](https://developers.binance.com/docs/binance-spot-api-docs/rest-api/general-api-information), apartado *"For APIs that only send public market data"*). El programa la prueba solo si la primera falla. Si tampoco va, en tu país no se puede: usa otra fuente y pídele a Claude que lo adapte.

## Cómo lo compruebas

Abre la web o la aplicación de bolsa que uses y compara el último precio con el que sale en la terminal: tiene que estar muy cerca (en lo de Yahoo, con unos minutos de retraso). Deja el vigía una hora y haz `python vigia_precios.py ver`: tienen que salir velas nuevas cada 5 minutos, sin huecos.

## Los tres fallos

1. **Pedir datos cada segundo** y que te bloqueen. Si pides sin parar, te cortan el grifo (Binance contesta 429 y, si sigues, te bloquea un rato). Cada pocos minutos sobra.
2. **Fiarte del dato gratis para operar con dinero real.** Lo gratis puede llegar con retraso o fallar de vez en cuando. Para vigilar y aprender, sobra; para operar al segundo con dinero, no es lo mismo.
3. **No guardar nada** y no poder comprobar luego si tus ideas habrían funcionado. Por eso cada lectura va a `datos/precios.db`.

---

Esto no es consejo financiero y aquí no se señala a nadie. Todo en papel, sin dinero real.
