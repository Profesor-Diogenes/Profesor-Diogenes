# Curso de Claude 24: tus condiciones: que avise o que entre en papel

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Convierte **una regla clara**, escrita en castellano en `regla.txt` (la del vídeo: *el precio deja un hueco y vuelve a él*), en un vigía con **dos niveles**: `avisar` (te manda el gráfico y decides tú) o `papel` (entra solo en un cuaderno ficticio, con su salida de beneficio y su corte de pérdida). Cada operación **descuenta comisiones reales** (las pones tú) y, en silencio, apunta qué habría pasado con **otras salidas** sin operarlas («en sombra»). Una cuenta ficticia de **25.000 $ por mercado**. Te avisa por Telegram con el gráfico **cada vez que entra o sale**.

Trae además un **repaso**: pasa tu regla por los últimos 30 días de velas reales (gratis) y te dice qué habría pasado **con y sin comisiones**. Nada de esto toca dinero ni claves de exchange.

## La frase para Claude

> Esta es mi regla. Pruébala en papel, descontando comisiones reales, y avísame por Telegram con el gráfico cada vez que entre o salga.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para explicarle tu regla y que la convierta en código. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Los precios, gratis y sin clave**: **Curso de Claude 22: lee precios del mercado gratis (Bitcoin, Nasdaq y oro)** → [`curso-de-claude/22-precios-del-mercado-gratis`](../22-precios-del-mercado-gratis/). Para leer precios **no hace falta ninguna clave de exchange**, y este programa no la pide.
- **El gráfico con tus líneas**: **Curso de Claude 23: que tu bot te mande el gráfico con tus líneas** → [`curso-de-claude/23-grafico-con-tus-lineas`](../23-grafico-con-tus-lineas/) (el dibujo viene copiado aquí, en `grafico.py`).
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather` en Telegram: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), y el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial).
- **Tu número de chat de Telegram** (`TELEGRAM_CHAT_ID`), para que el bot te escriba solo a ti. Lo explica **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/) y el short *Cada mensaje lleva quién lo manda*.
- **La comisión de verdad** de la plataforma que usarías. Viene puesta un 0,1 % al entrar y otro 0,1 % al salir, como ejemplo; búscala en la página de comisiones de tu plataforma y ponla en `condiciones.json`. Es la trampa del short *La trampa que casi todos olvidan*.
- **Paso a paso en vertical**: el vídeo **Curso de Claude 24.2: tus condiciones en papel** (paso a paso).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `regla.txt` | **Tu regla en castellano**, con todo el detalle. Es lo que le das a Claude. |
| `condiciones.json` | Los números de la regla: mercados, nivel (`avisar` o `papel`), tamaño del hueco, salida, corte, horas máximas, **comisión**, cuenta ficticia y salidas en sombra. |
| `papel.py` | La regla convertida en código y el cuaderno con comisiones. |
| `vigia_papel.py` | El vigía: `repaso`, `una`, sin nada (cada 5 minutos) y `cuaderno`. |
| `mercado.py` | Lee las velas de 5 minutos gratis (Binance y Yahoo Finanzas), como el capítulo 22. |
| `grafico.py` | Dibuja el gráfico sin pantalla, como el capítulo 23. |
| `.env.ejemplo` | Las claves del bot de Telegram. |

Al usarlo se crea `datos/`: `cuaderno.csv` (cada operación en papel), `sombra.csv` (las otras salidas, en silencio) y `estado.json` (la operación abierta y por dónde va).

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Repasa tu regla hacia atrás** (no necesita claves ni manda nada; en Mac y Linux, `python3`):

```
python vigia_papel.py repaso
```

Baja 30 días de velas de 5 minutos de cada mercado de `condiciones.json` y te dice qué habría pasado. Te saldrá algo así (con los números de ese momento; esto es un ejemplo, no una recomendación):

```
Bitcoin: 202 operaciones en papel, 70 ganadas
   sin comisiones +694.15 $ · comisiones -10,098.03 $ · CON comisiones -9,403.88 $
   cuenta ficticia: 25,000 $ -> 15,596.12 $
   salida +0.6 % (la que opera): neto -9,403.88 $
   salida +0.4 % (en sombra): 202 ops · neto -9,797.23 $
   salida +1.0 % (en sombra): 201 ops · neto -7,648.33 $
```

Mira la segunda línea: **una idea que gana en el gráfico puede perder cuando pagas comisiones.** Para eso está.

**3. Copia `.env.ejemplo` a `.env`** y rellena `TELEGRAM_TOKEN` (la clave de BotFather) y `TELEGRAM_CHAT_ID` (tu número de chat).

**4. Elige el nivel** en `condiciones.json`: `"nivel": "avisar"` (solo te manda el gráfico cuando se cumple la regla) o `"nivel": "papel"` (entra en el cuaderno solo). Viene en `papel`.

**5. Déjalo vigilando:**

```
python vigia_papel.py
```

La primera vez dice `Primera vez: empiezo a vigilar desde ahora`. Cada 5 minutos mira las velas nuevas y escribe `Bitcoin: 1 velas nuevas miradas`. Cuando se cumple la regla te llega el gráfico con la zona y las líneas, y un texto como:

```
📝 Bitcoin: ENTRA EN PAPEL (compra)
Hueco a favor de subir (100.50 – 100.90) y el precio ha vuelto a él.
Entrada 100.90 · beneficio 101.51 · corte 100.60
```

y al salir:

```
✅ Bitcoin: SALE EN PAPEL por beneficio
Bruto +150.00 $ · comisiones -50.15 $ · NETO +99.85 $
Cuenta ficticia de Bitcoin: 25,099.85 $
```

`Ctrl+C` para pararlo; al volver a arrancarlo sigue donde lo dejó. Para que siga vivo con la terminal cerrada: **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`../21-bot-24-horas/`](../21-bot-24-horas/). `python vigia_papel.py una` hace una sola vuelta (para cron o el Programador de tareas).

**6. Mira cómo va:** `python vigia_papel.py cuaderno` (las últimas operaciones, el saldo con comisiones y las salidas en sombra). El resumen de cada noche por Telegram es el **Curso de Claude 26** → [`../26-cuenta-en-papel-y-resumen-diario/`](../26-cuenta-en-papel-y-resumen-diario/), que lee este mismo `cuaderno.csv`.

**Cambiar la regla:** cambia `regla.txt` (en castellano) y pásaselo a Claude: *«Esta es mi regla. Pruébala en papel, descontando comisiones reales…»*. Si algo no está claro, que te pregunte. Si usas otra fuente de datos, que Claude lo adapte.

## Cómo lo compruebas

Haz la cuenta de una operación **a mano**. Con 25.000 $ entrando a 100,90 y saliendo a 101,5054 (+0,6 %):
- unidades: 25.000 / 100,90 = 247,77
- bruto: 247,77 × (101,5054 − 100,90) = **150,00 $**
- comisión: 0,1 % de 25.000 al entrar (25,00 $) + 0,1 % de lo que vale al salir, 247,77 × 101,5054 = 25.150 $ (25,15 $) = **50,15 $**
- neto: 150,00 − 50,15 = **99,85 $**

Tiene que salir lo mismo que en `datos/cuaderno.csv`. Luego abre una operación del cuaderno en la aplicación de bolsa que uses, a esa hora, y mira que el hueco y la vuelta están donde dice.

## Los tres fallos

1. **Condiciones vagas**, que ni tú sabrías aplicar. «Cuando se vea fuerte» no es una regla; «hueco de al menos un 0,1 % y vuelve en la hora siguiente» sí. Escríbela en `regla.txt` con todo el detalle.
2. **Olvidar las comisiones.** El repaso te enseña el resultado sin y con ellas: muchas veces cambia el signo.
3. **Cambiar la regla cada vez que pierde una operación.** Una condición no se juzga en un día: déjala correr semanas y mira el resultado entero, no la última operación. Las salidas en sombra te dirán, con datos, si otra salida va mejor.

---

Esto no es consejo financiero y aquí no se señala a nadie. Todo en papel, sin dinero real.
