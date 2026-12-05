# Claude en tu día a día 11: un estudio de fotos que dibuja siempre con el mismo estilo

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Claude no pinta: escribe la descripción de cada escena (en inglés) y la manda por API a un generador de imágenes. Aquí tienes **el estudio**: una puerta única para todas tus fotos. Tú escribes solo lo que pasa en la escena y el estudio añade siempre lo mismo: el estilo de dibujo, la luz, el formato, la descripción y la foto de referencia del personaje, y las normas (nada escrito dentro, sin marcos, pantallas de espaldas). Además recorta solo las bandas que se cuelen en los bordes y te avisa si escribes un detalle «en grande».

Viene con un personaje de ejemplo inventado (Lola, con su dibujo de referencia) para que lo pruebes. Ver lo que se mandaría es **gratis**; pedir la foto de verdad es de pago.

## La frase para Claude

> Escríbeme un estudio de imágenes único: yo pongo lo que pasa en cada escena y tú añades siempre el mismo estilo, la referencia del personaje y las normas. Nada escrito dentro, sin marcos y pantallas de espaldas.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedirle el estudio con la frase. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../../curso-de-claude/01-que-es-claude/).
- **Una clave de API de un generador de imágenes (de pago).** Las claves de imagen y voz que usamos, y cómo se las pides a Claude, las explica **Claude en tu día a día 13: las APIs de fotos y voces que usamos, y cómo pedírselas a Claude** → [`claude-en-tu-dia-a-dia/13-apis-de-fotos-y-voces`](../13-apis-de-fotos-y-voces/). En corto:
  - **Lo que usamos nosotros: Nano Banana, el modelo de imagen de Google** (para nosotros, prácticamente el mejor que hay). Este código viene preparado para él. Necesitas una cuenta de **Google AI Studio** y su clave:
    1. Entra en [aistudio.google.com](https://aistudio.google.com) con tu cuenta de Google y acepta las condiciones.
    2. Ve a [aistudio.google.com/api-keys](https://aistudio.google.com/api-keys). A las cuentas nuevas Google les crea solo un proyecto y una clave; si no la ves, pulsa **Create API key**. Cópiala y pégala en tu `.env` (`GEMINI_API_KEY=`). No la pegues en ningún chat.
    3. **Pon el método de pago**: generar imágenes **no entra en el nivel gratis**. En esa misma página (o en [aistudio.google.com/projects](https://aistudio.google.com/projects)), en la columna *Billing Tier* de tu proyecto, pulsa **Set up billing**, elige país, rellena tus datos y la tarjeta.
    4. **Recarga saldo**: Google funciona con prepago. La primera recarga es de 5 $ como mínimo; las siguientes, en [aistudio.google.com/billing](https://aistudio.google.com/billing) → **Buy credits**. Ahí mismo puedes activar la recarga automática (*Setup auto-reload*), aunque para empezar es más seguro recargar a mano. Si el saldo llega a 0, la clave deja de funcionar (error 402) hasta que recargues. El saldo caduca a los 12 meses.
    5. **Dónde ves lo que gastas**: el saldo, en [aistudio.google.com/billing](https://aistudio.google.com/billing); el uso, en [aistudio.google.com/usage](https://aistudio.google.com/usage) (*Dashboard* → *Usage*).

    Guías oficiales: [la clave](https://aistudio.google.com/docs/api-key) y [la facturación](https://aistudio.google.com/docs/billing).
  - **Si necesitas otro modelo: Leonardo.** Su API va aparte de los planes de la web:
    1. Crea tu cuenta en [app.leonardo.ai](https://app.leonardo.ai).
    2. En el menú de la izquierda, **API Access** ([app.leonardo.ai/api-access](https://app.leonardo.ai/api-access)) → **Buy Credit** para cargar saldo.
    3. En esa misma página, **Create New Key**, ponle un nombre y cópiala a tu `.env`.
    4. **Recargar**: a mano en *API Access* (cantidades enteras) o con recarga automática al bajar de la cantidad que digas. El saldo no caduca. **Lo que gastas y lo que te queda** se ve en *API Access*, y antes de pedir nada puedes calcularlo con su [calculadora de precios](https://app.leonardo.ai/api-access/pricing-calculator).

    Guías oficiales: [primeros pasos](https://docs.leonardo.ai/docs/getting-started) y [precios y recargas](https://docs.leonardo.ai/docs/pricing-and-plans-faq). Este código está hecho para Google: si usas Leonardo, pídele a Claude que cambie solo la función `generar` de `estudio.py` siguiendo esa documentación (para eso es la puerta única: se cambia en un sitio).

## Para ahorrar

- **Si pides muchas fotos, pídelas por lotes.** El modo por lotes de Google (Batch API) cobra **la mitad**: la página oficial de precios dice *«Batch API (50% cost reduction)»* y la guía de lotes, *«at 50% of the standard cost»*. Precios por imagen de 1K consultados el 9 de noviembre de 2026 en [aistudio.google.com/docs/pricing](https://aistudio.google.com/docs/pricing):

  | Modelo | Suelta | Por lotes |
  |---|---|---|
  | Nano Banana 2.1 (`gemini-nano-banana-2.1`, el de este código) | 0,0336 $ | **0,0168 $** |
  | Nano Banana 2 Lite (`gemini-3.1-flash-lite-image`) | 0,0336 $ | **0,0168 $** |
  | Nano Banana (`gemini-2.5-flash-image`, Google lo retira el 15-3-2027) | 0,039 $ | **0,0195 $** |

  A 2K, Nano Banana 2.1 pasa de 0,0504 $ a 0,0252 $, y a 4K, de 0,113 $ a 0,0567 $. Ojo: hoy **Nano Banana Pro y Nano Banana 2 no tienen precio por lotes** en esa página. Los lotes no son al instante (Google da hasta 24 horas, aunque casi siempre tarda mucho menos). Cómo se montan, en el capítulo siguiente: **Claude en tu día a día 12: fotos por lotes a mitad de precio y aprobadas desde el móvil** → [`claude-en-tu-dia-a-dia/12-fotos-por-lotes`](../12-fotos-por-lotes/). Los precios cambian: míralos tú antes de pedir.
- **Prueba gratis antes de pagar**: `--prueba` te enseña lo que se mandaría sin gastar nada.
- **Repite solo la foto mala**, nunca todas.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `estudio.py` | La puerta única: estilo, luz, formato, personajes y normas viven **solo aquí**. También recorta bandas y avisa de detalles grandes. |
| `ejemplo.py` | Un «vídeo» de ejemplo con tres escenas: solo escribe lo que pasa en cada una. |
| `personajes/lola.png` | La foto de referencia del personaje de ejemplo (un dibujo sencillo). Pon aquí las de los tuyos. |
| `.env.ejemplo` | Los nombres de tus claves, sin claves. |

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Mira lo que mandaría el estudio** (gratis, no necesita clave):

```
python estudio.py --prueba "Lola waters the tomato plants."
```

Si va bien verás tu escena y, debajo, lo que pone el estudio solo: el estilo, la luz, el formato, la descripción de Lola, las normas y `fotos de referencia: ['personajes/lola.png']`. Prueba también `python ejemplo.py`: tres escenas, todas con el mismo estilo.

**3. Copia `.env.ejemplo` a `.env`** y pon tu `GEMINI_API_KEY` (ver *Lo que necesitas antes*). El `MODELO_IMAGEN` déjalo como está si no sabes cuál poner.

**4. Pide una foto de verdad** (de pago, una sola foto):

```
python estudio.py "Lola waters the tomato plants." fotos/escena_01.png
```

Saldrá `Guardada fotos/escena_01.png. Mírala tú antes de usarla.` (y, si se coló una banda, cuánto ha recortado). `python ejemplo.py --pintar` pide las tres del ejemplo.

**5. Tus personajes y tu estilo**: cambia las líneas de arriba de `estudio.py` (`ESTILO`, `LUZ`, `FORMATO`, `NORMAS` y `PERSONAJES`, con su foto en `personajes/`). Solo ahí. O pídeselo a Claude con la frase del vídeo.

**6. Si sale alguien con una mano de más**, no retoques la foto: repite **solo esa** con `--manos`, que añade «exactly two hands and two arms»:

```
python estudio.py --manos "Lola waves from the window." fotos/escena_03.png
```

## Cómo lo compruebas

Pide dos escenas distintas con el mismo personaje y ponlas una al lado de la otra: el dibujo, la luz y la persona tienen que parecer del mismo sitio. Y antes de usar ninguna foto, **mírala tú, una por una**: letras colgadas, marcos, pantallas de frente, manos de más.

## Los tres fallos

1. **Claude escribe el estilo dentro de cada escena**, y cada vez un poco distinto. Corrección: el estilo vive solo en la puerta única (`estudio.py`).
2. **Pide un cartel con letras o una pantalla de frente.** Corrección: nada escrito y pantallas de espaldas (está en `NORMAS`, y lo que se cuele de bandas lo quita el recorte).
3. **Para un vídeo nuevo, copia el programa del anterior y lo cambia.** Corrección: nada de copias; si falta algo, se mejora el estudio y les llega a todas las fotos a la vez.

Y dos trucos más: un detalle escondido al fondo se escribe **pequeño, a tamaño real**, al lado de cosas normales (si escribes *giant* o *very visible*, el estudio te avisa y no manda nada); y cada personaje que salga en varias escenas, **con su foto de referencia**, o cada escena sacará a uno distinto.

---

Esto no es consejo financiero y aquí no se señala a nadie.
