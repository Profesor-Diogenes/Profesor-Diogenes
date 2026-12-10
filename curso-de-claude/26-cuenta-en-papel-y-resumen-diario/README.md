# Curso de Claude 26: la cuenta en papel y el resumen diario por Telegram

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Lleva **una cuenta ficticia por mercado**, con 25.000 $ de salida cada una, a partir del cuaderno donde se apunta cada operación en papel (cuándo entró, a qué precio, por qué salió, lo que ganó o perdió y **lo que pagó de comisiones**). Calcula el **saldo después de comisiones**, las ganadas, las perdidas y el **% de acierto, con el aviso de que engaña**. Cada noche a las **22:00, hora de Madrid**, un bot de Telegram te manda el resumen, y si le escribes **`/resumen`** te lo manda en ese momento. Solo te contesta a ti.

Viene con un **cuaderno de ejemplo inventado** para probarlo sin nada más. Con el [capítulo 24](../24-tus-condiciones-en-papel/) funcionando, lee el cuaderno de verdad.

## La frase para Claude

> Cada noche a las diez mándame por Telegram el resumen de mis cuentas en papel: saldo después de comisiones, ganadas y perdidas.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather` en Telegram: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), y el short *Esa clave es la llave del bot*. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial).
- **Tu número de chat de Telegram** (`TELEGRAM_CHAT_ID`), para que el bot conteste solo a ti. Lo explica **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/) y el short *Cada mensaje lleva quién lo manda*. Si no lo sabes, este bot te lo dice (paso 3 de *Cómo se usa*).
- **Tu cuaderno de operaciones en papel** (opcional para probar). Lo escribe **Curso de Claude 24: tus condiciones: que avise o que entre en papel** → [`curso-de-claude/24-tus-condiciones-en-papel`](../24-tus-condiciones-en-papel/). Para probar no hace falta: viene `cuaderno_ejemplo.csv`, inventado.
- **Que se lance solo** a las 22:00: con el bot encendido basta. Para que siga vivo con la terminal cerrada, **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`curso-de-claude/21-bot-24-horas`](../21-bot-24-horas/).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `cuentas.py` | Lee el cuaderno y hace las cuentas por mercado: saldo después de comisiones, ganadas, perdidas, % de acierto. Trae también `apuntar()` y `resultado()` por si tu programa apunta las operaciones. |
| `bot.py` | El bot: `/resumen` cuando quieras y el resumen solo a las 22:00 de Madrid. Solo te contesta a ti. |
| `cuaderno_ejemplo.csv` | 13 operaciones **inventadas** en dos mercados, para probar. |
| `.env.ejemplo` | Las claves del bot, qué cuaderno leer, la cuenta de salida y la hora del resumen. |
| `requirements.txt` | Lo que hace falta instalar (incluye `tzdata`, para que la hora de Madrid funcione también en Windows). |

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Mira las cuentas sin bot** (no necesita claves; en Mac y Linux, `python3`):

```
python cuentas.py
```

Con el cuaderno de ejemplo tiene que salir exactamente esto (salvo la fecha):

```
Bitcoin: 24.450,16 $ (-549,84 $ desde 25.000,00 $)
   8 operaciones: 6 ganadas, 2 perdidas (75 % de acierto)
   comisiones pagadas 399,84 $ · sin ellas sería -150,00 $
Oro: 25.125,38 $ (+125,38 $ desde 25.000,00 $)
   5 operaciones: 2 ganadas, 3 perdidas (40 % de acierto)
   comisiones pagadas 249,63 $ · sin ellas sería +375,01 $
```

Fíjate: **75 % de acierto y pierde dinero; 40 % de acierto y gana.** Por eso el porcentaje engaña.

**3. Copia `.env.ejemplo` a `.env`** y rellena:
- `TELEGRAM_TOKEN`: la clave que te dio BotFather.
- `TELEGRAM_CHAT_ID`: tu número de chat. Si no lo sabes, déjalo como está, arranca el bot (paso 4), escríbele cualquier cosa y en la terminal saldrá `Si eres tú, pon TELEGRAM_CHAT_ID=... en el .env`. Ponlo y vuelve a arrancarlo.
- `CUADERNO`: deja `cuaderno_ejemplo.csv` para probar. Con el capítulo 24 funcionando, pon `../24-tus-condiciones-en-papel/datos/cuaderno.csv`.
- `CUENTA_USD` (25.000 de salida) y `HORA_RESUMEN` (22, hora de Madrid) si los quieres cambiar.

**4. Arranca el bot:**

```
python bot.py
```

Sale `Bot en marcha`. Escríbele `/resumen` en Telegram y te contesta con el resumen. A las 22:00 de Madrid te lo manda solo, una vez al día (en la terminal sale `Resumen de la noche enviado`). La hora es siempre la de Madrid, aunque tu ordenador o tu servidor estén en otra. `Ctrl+C` para pararlo.

**5. Si prefieres una tarea programada** en vez de dejar el bot encendido (entonces `/resumen` solo contesta mientras el bot está arrancado):
- **Mac / Linux** (`crontab -e`): si tu ordenador está en hora de Madrid, `0 22 * * * cd /ruta/a/esta/carpeta && python3 bot.py resumen`. Si está en otra hora (muchos servidores van en UTC), lánzalo cada hora y que decida él: `0 * * * * cd /ruta/a/esta/carpeta && python3 bot.py nocturno` (solo lo manda si en Madrid son las 22). Cambia la ruta por la tuya.
- **Windows**: Programador de tareas → Crear tarea básica → Diariamente a las 22:00 → programa `python`, argumentos `bot.py resumen`, "Iniciar en": esta carpeta. Si tu Windows no está en hora de Madrid, ponla cada hora con `bot.py nocturno`.
- En un servidor Linux también vale un temporizador de systemd ([documentación oficial](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)); pídeselo a Claude.

## Cómo lo compruebas

Haz **una cuenta a mano** con la primera línea del cuaderno de ejemplo: Bitcoin, compra de 25.000 $ a 80.000 y venta a 80.320.
- unidades: 25.000 / 80.000 = 0,3125
- bruto: 0,3125 × (80.320 − 80.000) = **100,00 $**
- comisiones (0,1 % al entrar y al salir): 25,00 + 0,3125 × 80.320 × 0,001 = 25,00 + 25,10 = **50,10 $**
- neto: 100,00 − 50,10 = **49,90 $**

Tiene que coincidir con la línea del CSV. Luego suma la columna `neto_usd` de un mercado (en una hoja de cálculo) y súmale 25.000: tiene que dar el saldo del resumen.

## Los tres fallos

1. **Mirar el saldo sin comisiones.** El que importa es el de después de comisiones: el único que te dice si la idea sirve. El resumen te enseña los dos para que veas la diferencia.
2. **Fijarte solo en el porcentaje de acierto.** Puedes ganar muchas pequeñas y perder pocas grandes, y acabar en negativo (mira el Bitcoin del ejemplo).
3. **Sacar conclusiones con tres días de datos.** Un día bueno o malo no dice nada. Las cuentas en papel se miran con semanas: lo que cuenta es la tendencia.

---

Esto no es consejo financiero y aquí no se señala a nadie. Todo en papel, sin dinero real.
