# Curso de Claude 25: pregúntale a Claude qué ha hecho Bitcoin en la última hora

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un programa coge de Binance la última hora de Bitcoin (60 velas de un minuto: apertura, máximo, mínimo, cierre y volumen, gratis y sin clave) y se la pasa a Claude para que te la cuente en seis líneas, en castellano y **sin consejos de compra o venta**. Al final te dice lo que ha costado: los trozos de texto de entrada y de salida.

Puedes hablar con Claude de dos maneras: con una **clave de API** (pagas por uso) o con **tu plan mensual** Pro/Max (gasta de los límites del plan, no saldo).

Lo tienes también en corto y en vertical: el vídeo **Curso de Claude 25.2: la última hora de Bitcoin** (paso a paso).

## La frase para Claude

> Coge de Binance la última hora de Bitcoin en velas de un minuto y cuéntame en seis líneas cómo ha ido. Sin consejos de compra o venta.

Y la pregunta que lleva el programa dentro (la del vídeo, paso cuatro):

> cuéntame en seis líneas cómo ha ido la última hora, precio de inicio y final, máximo y mínimo, si hubo algún movimiento brusco y cómo va el volumen. Y sin consejos de compra o venta.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Los precios de Binance**: no hace falta cuenta ni clave, es su dirección pública de datos. Qué es eso de leer precios gratis lo cuenta **Curso de Claude 22: lee precios del mercado gratis (Bitcoin, Nasdaq y oro)** → [`curso-de-claude/22-precios-del-mercado-gratis`](../22-precios-del-mercado-gratis/), y el short *Precios del mercado sin pagar un euro*. Documentación oficial: [developers.binance.com](https://developers.binance.com/docs/binance-spot-api-docs/rest-api/market-data-endpoints).
- **Una forma de hablar con Claude.** Elige **una** de estas dos (la A o la B). Qué plan te sirve lo explica **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).

### Opción A: clave de API de la Consola de Claude (pagas por uso)

Es lo que usa el SDK oficial `anthropic`. Se paga aparte del plan de claude.ai, por lo que gastes, con saldo que cargas antes (consultado el 9 de noviembre de 2026; los botones pueden cambiar de nombre):

1. **Cuenta**: entra en [platform.claude.com](https://platform.claude.com/) y regístrate (o entra con la que tengas).
2. **Saldo**: en **Settings → Billing** ([platform.claude.com/settings/billing](https://platform.claude.com/settings/billing)) pulsa **Buy credits**, pon la cantidad y confirma. Sin saldo, la API no contesta. Puedes activar la recarga automática con **Set up auto-reload** (cuando el saldo baje de X, recarga hasta Y). El saldo comprado **caduca al año** y no se devuelve. Ayuda oficial: [cómo pagar el uso de la API](https://support.claude.com/en/articles/8977456).
3. **Clave**: en [platform.claude.com/settings/keys](https://platform.claude.com/settings/keys) crea una clave nueva y cópiala. Va en el `.env` como `ANTHROPIC_API_KEY`. No se la enseñes a nadie: con ella gastan tu saldo.
4. **Dónde ves el gasto**: el saldo, en *Billing*; el consumo, en [platform.claude.com/usage](https://platform.claude.com/usage), y lo gastado en dinero, en [platform.claude.com/cost](https://platform.claude.com/cost). Precios por modelo: [platform.claude.com/docs/en/about-claude/pricing](https://platform.claude.com/docs/en/about-claude/pricing).
5. En el `.env`: `MODO=api`.

### Opción B: tu plan mensual Pro o Max (sin saldo aparte)

Si ya pagas Claude Pro o Max, tu programa puede usar el plan a través de **Claude Code** (el programa `claude`), en vez de una clave de API. Gasta de **los límites de tu plan**, no saldo: si llegas al límite, espera a que se renueve, como en la web.

1. **Instala Claude Code** (guía oficial: [code.claude.com/docs/en/setup](https://code.claude.com/docs/en/setup)):
   - Mac, Linux o WSL: `curl -fsSL https://claude.ai/install.sh | bash`
   - Windows (PowerShell): `irm https://claude.ai/install.ps1 | iex`

   Abre una terminal nueva y escribe `claude --version`: tiene que salir un número.
2. **Saca tu token del plan**: escribe `claude setup-token`. Se abre el navegador, aceptas con tu cuenta de Claude y en la terminal sale un token (vale un año; no se guarda solo, cópialo). Necesita plan Pro, Max, Ultra, Team o Enterprise. Guía oficial: [Generate a long-lived token](https://code.claude.com/docs/en/authentication#generate-a-long-lived-token).
3. **Guárdalo en el `.env`** como `CLAUDE_CODE_OAUTH_TOKEN` y pon `MODO=plan`. Ese token es como tu contraseña de Claude: no se comparte.
4. El programa llama a `claude -p` (Claude Code sin ventana) con `--output-format json`, que trae lo que ha gastado. Si en tu ordenador tienes puesta una `ANTHROPIC_API_KEY`, Claude Code la usaría antes que tu plan; por eso el programa la quita al llamarlo.

Que `claude -p` gasta de los límites del plan lo dice la ayuda oficial: [Use the Claude Agent SDK with your Claude plan](https://support.claude.com/en/articles/15036540). Ojo: desde el 7 de octubre de 2026, los planes **Max, Ultra y Team** (no Pro) traen además **créditos de API al mes** si enlazas una organización de la Consola desde *Settings → Billing* de claude.ai; esos créditos se gastan con una **clave de API** de esa organización (opción A), no con el token del plan, y no se acumulan de un mes a otro. Detalle oficial: [Monthly API credits for Max, Ultra and Team plans](https://support.claude.com/en/articles/17154008).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `hora_btc.py` | Baja las 60 velas, se las pasa a Claude y te dice la respuesta y lo que ha costado. |
| `.env.ejemplo` | Plantilla del `.env`: modo (api o plan), modelo y tu clave o tu token. |
| `requirements.txt` | Lo que hay que instalar. |

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Copia `.env.ejemplo` a `.env`** y rellénalo:
- `MODO`: `api` (opción A) o `plan` (opción B).
- `MODELO`: deja `claude-opus-5-5` o pon otro de la [lista oficial](https://platform.claude.com/docs/en/about-claude/models/overview). Mejor un modelo bueno que el pequeño: leer sesenta filas de números es justo lo que mejor hace un modelo listo. En el vídeo usamos un Sonnet.
- `ANTHROPIC_API_KEY` (opción A) o `CLAUDE_CODE_OAUTH_TOKEN` (opción B).

**3. Arráncalo:**

```
python hora_btc.py
```

(En Mac y Linux, `python3 hora_btc.py`.) Si va bien verás:

```
60 velas de 1 minuto de BTCUSDT (hora UTC, apertura, máx, mín, cierre, volumen)
  ...
Preguntando a Claude (claude-opus-5-5, modo api)...

--- Claude ---
(seis líneas: inicio y final, máximo y mínimo, si hubo un tirón brusco y el volumen)

--- Lo que ha costado ---
Trozos de entrada: ...   Trozos de salida: ...
```

En el vídeo fueron unos dos mil trozos de entrada y mil seiscientos de salida. Con `MODO=plan` salen más de entrada, porque Claude Code añade sus propias instrucciones; y el coste que enseña es lo que **equivaldría** en API: no te lo cobran, sale de tu plan.

**Si Binance no contesta desde tu país** (error 451), pon en el `.env` `BINANCE_URL=https://data-api.binance.vision`, que es su dirección oficial de solo datos públicos.

**Llevarlo al bot**: el siguiente paso es meterlo como comando en tu bot de Telegram (escribes `/hora` y te llega el resumen). Cómo se hacen los comandos lo enseña **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../19-comandos-y-solo-a-ti/).

## Cómo lo compruebas

Abre el gráfico de Bitcoin a un minuto en cualquier web de gráficos y mira la última hora: el precio de inicio, el de final, el máximo y el mínimo que te da Claude tienen que cuadrar con las velas (las horas que salen son UTC: en España, suma una hora en invierno y dos en verano). Si te dice un número que no está en los datos, desconfía.

## Los tres fallos

1. **Pedirle que te diga si compras o vendes.** No es para eso: te cuenta lo que ha pasado, nada más. Por eso la pregunta lleva "sin consejos de compra o venta".
2. **Usar un modelo pequeño para leer muchos números.** Se le escapan cosas. Para esto, un modelo bueno.
3. **Pedirlo cada minuto sin necesidad.** Una pregunta cuesta poco; mil al día, no. Y en el plan te come los límites.

---

Esto no es consejo financiero y aquí no se señala a nadie.
Todo en papel, sin dinero real.
