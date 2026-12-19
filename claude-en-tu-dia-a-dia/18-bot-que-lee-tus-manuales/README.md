# Claude en tu día a día 18: un bot que lee tus manuales y te cita la página

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Pasa tus manuales en PDF a texto, **una página por archivo**, ordenados por marca, modelo y manual. Un bot de Telegram busca en ellos lo que le preguntas (un código como `E05` tal cual; si no, por palabras) y te manda **la página entera en imagen**, con el manual y la página, y tres botones: **✅ Es esto · ❌ No es · 🔁 Otra**. Si pulsas «No es», te pregunta qué buscabas y lo apunta para la próxima.

Para las preguntas difíciles, `/claude tu pregunta`: Claude busca en la carpeta como lo haría una persona, contesta **solo con lo que pone en los manuales** (si no está, lo dice) y acaba con manual y página.

Viene con **tres manuales inventados** de cosas de casa (dos calderas que se llaman parecido y una lavadora) para probarlo todo sin tener aún los tuyos. Lo tienes también en corto y en vertical: el vídeo **Claude en tu día a día 18.2: un bot para tus manuales** (paso a paso).

## La frase para Claude

> Escríbeme un bot de Telegram que conteste buscando en mis manuales, pasados a texto, una página por archivo. Solo con lo que pone en ellos: si no lo encuentra, que lo diga. Al final, manual y página, y que me mande esa página en imagen.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Tesseract con el español** (gratis), el programa que lee las páginas escaneadas (OCR). Solo hace falta si tus PDF son escaneados (fotos); si el PDF ya trae texto dentro, no se usa. Ningún vídeo nuestro lo enseña todavía; guía oficial: [tesseract-ocr.github.io/tessdoc/Installation.html](https://tesseract-ocr.github.io/tessdoc/Installation.html).
  - **Windows**: el instalador de [github.com/UB-Mannheim/tesseract/wiki](https://github.com/UB-Mannheim/tesseract/wiki) (el de 64 bits). Durante la instalación, en *Additional language data*, marca **Spanish**. Déjalo en la carpeta que propone (`C:\Program Files\Tesseract-OCR`): el programa lo busca ahí.
  - **Mac**: con [Homebrew](https://brew.sh), `brew install tesseract tesseract-lang`.
  - **Linux** (Ubuntu/Debian): `sudo apt install tesseract-ocr tesseract-ocr-spa`.

  Para comprobarlo: `tesseract --list-langs` tiene que sacar `spa` (en Windows, si no encuentra la orden, `"C:\Program Files\Tesseract-OCR\tesseract.exe" --list-langs`).
- **Un bot de Telegram y su clave** (gratis). Se crea hablando con `@BotFather` en Telegram: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../../curso-de-claude/18-tu-primer-bot-de-telegram/), el short *Esa clave es la llave del bot* y el vídeo 18.2 de este capítulo. Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial). Los botones del bot los explica **Curso de Claude 20: botones, fotos y archivos en tu bot de Telegram** → [`curso-de-claude/20-botones-fotos-y-archivos`](../../curso-de-claude/20-botones-fotos-y-archivos/).
- **Tu número de chat de Telegram** (y el de cada persona de tu equipo que vaya a usarlo), para que el bot conteste solo a vosotros. Lo explica **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../../curso-de-claude/19-comandos-y-solo-a-ti/) y el short *Cada mensaje lleva quién lo manda*. Si no lo sabes, este bot te lo dice (paso 5 de *Cómo se usa*).
- **Tus manuales en PDF** (opcional para probar: vienen tres de ejemplo).
- **Solo para `/claude` y para ordenar las correcciones: una forma de hablar con Claude.** La búsqueda normal del bot **no usa Claude y no gasta nada**. Si quieres la de Claude, elige **una** de estas dos (la A o la B). Qué plan te sirve lo explica **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../../curso-de-claude/01-que-es-claude/). El alta en la Consola y el tope de gasto salen también en el vídeo 18.2.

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
4. El programa llama a `claude -p` (Claude Code sin ventana) dentro de `manuales/` y solo con las herramientas de leer y buscar (`--tools Read,Grep,Glob`). Si en tu ordenador tienes puesta una `ANTHROPIC_API_KEY`, Claude Code la usaría antes que tu plan; por eso el programa la quita al llamarlo.

Que `claude -p` gasta de los límites del plan lo dice la ayuda oficial: [Use the Claude Agent SDK with your Claude plan](https://support.claude.com/en/articles/15036540). Ojo: desde el 7 de octubre de 2026, los planes **Max, Ultra y Team** (no Pro) traen además **créditos de API al mes** si enlazas una organización de la Consola desde *Settings → Billing* de claude.ai; esos créditos se gastan con una **clave de API** de esa organización (opción A), no con el token del plan, y no se acumulan de un mes a otro. Detalle oficial: [Monthly API credits for Max, Ultra and Team plans](https://support.claude.com/en/articles/17154008).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `crear_ejemplo.py` | Crea tres manuales **inventados** en `pdf/`, como escaneados (cada página es una foto). |
| `pdfs.txt` | **Tu** lista: qué es cada PDF (archivo, marca, modelo y manual). |
| `pasar_a_texto.py` | Pasos 1 y 2: cada página a texto y a imagen, en `manuales/marca/modelo/manual/p001.txt` y `p001.png`. Si una página sale ilegible, la repasa a más resolución. |
| `buscar.py` | La búsqueda sin IA: primero marca y modelo, luego el código tal cual o las palabras. |
| `bot.py` | El bot de Telegram: la página en imagen, los tres botones y las correcciones. |
| `claude_manuales.py` | Paso 4: Claude busca en la carpeta con las reglas (opción A o B). |
| `reglas_claude.txt` | Paso 5: las reglas del que contesta. Cámbialas si quieres, pero no quites la 1, la 2 ni la 8. |
| `ordenar_correcciones.py` | Paso 6: Claude ordena las correcciones del equipo (dos veces al día). |
| `preguntas_prueba.txt` y `comprobar.py` | Paso 7: preguntas de las que ya sabes la página, y la prueba. |
| `.env.ejemplo` | Los datos que tienes que rellenar tú. |

Lo que se crea solo al usarlo: `pdf/`, `manuales/`, `correcciones.jsonl` (lo que apunta el equipo al pulsar «No es») y `correcciones_ordenadas.md`.

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Crea los manuales de ejemplo y pásalos a texto** (gratis, sin claves):

```
python crear_ejemplo.py
python pasar_a_texto.py
```

(En Mac y Linux, `python3`.) Si va bien verás una línea por página y al final `Hecho: 9 páginas pasadas a texto en manuales/`:

```
  marca_ejemplo_A/caldera_C200/guia_averias/p003.txt    251 letras  (OCR 150 ppp)
  ...
  marca_ejemplo_B/lavadora_L7/manual_uso/p003.txt    196 letras  (OCR 150 ppp)
Hecho: 9 páginas pasadas a texto en manuales/
```

Abre alguna página (`manuales/marca_ejemplo_A/caldera_C200/guia_averias/p003.txt`) y mira que el texto se lee. El OCR a veces lee `EO05` donde pone `E05`: la búsqueda ya lo tiene en cuenta.

**3. Compruébalo antes de montar el bot** (paso 7 del vídeo):

```
python comprobar.py
```

Tiene que salir `6 bien, 0 mal`: el `E05` de la C200 en su página 3, el de la C2000 (que significa otra cosa) en la suya, el de la lavadora en la suya, y `cómo cambio la correa del coche` → `no lo encuentro`. También puedes buscar a mano: `python buscar.py "caldera C200 E05"`.

**4. Tus manuales.** Pon tus PDF en la carpeta `pdf/`, escribe en `pdfs.txt` una línea por manual (archivo ; marca ; modelo ; manual), quita las tres de ejemplo y repite `python pasar_a_texto.py`. Lo que ya está pasado no lo repite (para repetirlo, `--otra-vez`). Cambia también `preguntas_prueba.txt` por preguntas tuyas.

**5. Copia `.env.ejemplo` a `.env`** y rellena:
- `TELEGRAM_TOKEN`: la clave que te dio BotFather.
- `TELEGRAM_CHATS`: tu número de chat y los de tu equipo, separados por comas. Si no los sabes, déjalo vacío, arranca el bot (paso 6) y escríbele: en la terminal saldrá `Mensaje de un chat que no está en TELEGRAM_CHATS: ...`. Ponlo y vuelve a arrancarlo.
- Solo si vas a usar `/claude`: `MODO`, `MODELO` y tu `ANTHROPIC_API_KEY` (opción A) o tu `CLAUDE_CODE_OAUTH_TOKEN` (opción B).

**6. Arranca el bot:**

```
python bot.py
```

Saldrá `Bot en marcha. Manuales: 3 modelos. Ctrl+C para parar.` En Telegram, escríbele `E05`. En nuestra prueba pasó esto:

```
--> [foto de la página, 3 botones]  3. Códigos de error · 📖 marca_ejemplo_A/caldera_C200/guia_averias · página 3
    (pulsas 🔁 Otra)
--> [foto, 3 botones]  1. Códigos de error · 📖 marca_ejemplo_A/caldera_C2000/guia_averias · página 1
    (pulsas ❌ No es)
--> ¿Qué buscabas? Escríbemelo y lo apunto.
    (escribes: el E05 de la lavadora L7)
--> Apuntado. Lo miraré antes de buscar la próxima vez.
    (vuelves a escribir: E05)
--> El equipo ya corrigió esta pregunta. Busco: «el E05 de la lavadora L7»
--> [foto, 3 botones]  3. Códigos de error · 📖 marca_ejemplo_B/lavadora_L7/manual_uso · página 3
    (escribes: cómo cambio la correa del coche)
--> Esto no lo encuentro en los manuales que tengo.
```

Para que siga funcionando con el ordenador desatendido y se levante solo, mira **Curso de Claude 21: que tu bot funcione 24 horas y se levante solo** → [`curso-de-claude/21-bot-24-horas`](../../curso-de-claude/21-bot-24-horas/).

**7. Las difíciles, con Claude** (gasta saldo o plan). En Telegram: `/claude la caldera C200 pierde presión, qué hago`. Claude busca, abre páginas, contesta corto y acaba en una línea con `📖 marca/modelo/manual · página N`; el bot te manda esa página en imagen. Si Claude cita una página que **no existe**, el bot lo dice: `⚠️ No ha citado una página que exista. No te fíes de esta respuesta.` También lo puedes probar sin bot: `python claude_manuales.py "la caldera C200 pierde presión"`.

Antes de buscar, Claude recibe las correcciones del equipo. En la opción A solo puede usar dos herramientas nuestras (buscar y leer una página); en la B, Claude Code arranca **dentro de `manuales/`** y solo con permiso de leer y buscar (no ve tu `.env` ni puede escribir nada).

**8. Ordenar las correcciones dos veces al día** (opcional, gasta un poco): `python ordenar_correcciones.py` deja `correcciones_ordenadas.md`, que es lo que Claude lee primero. Para que se haga solo:
- **Windows**: Programador de tareas → Crear tarea básica → Diariamente → programa `python`, argumentos `ordenar_correcciones.py`, "Iniciar en": esta carpeta. Repite la tarea para la segunda hora.
- **Mac / Linux**: `crontab -e` y añade `0 8,20 * * * cd /ruta/a/esta/carpeta && python3 ordenar_correcciones.py` (cambia la ruta por la tuya).

## Cómo lo compruebas

- `python comprobar.py`: preguntas de las que ya sabes la respuesta **y la página**. Si contesta bien pero cita otra página, está **mal**. Y una que no está en ningún manual tiene que decir que no lo encuentra.
- `python comprobar.py --claude`: las mismas, contestadas por Claude (gasta). Apunta las que salgan mal y míralas con calma.
- Ojo con las **siglas**: pregúntale qué significa una sigla que el manual no explica (en el de ejemplo, `STA`). Tiene que contestar con lo que pone, sin inventarse qué significa.

## Los tres fallos

1. **Si no encuentra la respuesta, se la inventa** con toda la seguridad del mundo. Corrección: la regla de decir «Esto no lo encuentro en los manuales que tengo» (`reglas_claude.txt`), y la búsqueda normal, que sin páginas no contesta.
2. **Contesta sin citar la página**, y no puedes comprobar nada. Corrección: manual y página al final, siempre, y el programa comprueba que esa página existe y te la manda en imagen.
3. **Confunde un modelo con otro que se llama parecido** (la C200 con la C2000). Corrección: que primero saque la marca y el modelo, y busque solo en esa carpeta, comparando el modelo entero (`buscar.py`).

---

Esto no es consejo financiero y aquí no se señala a nadie.
