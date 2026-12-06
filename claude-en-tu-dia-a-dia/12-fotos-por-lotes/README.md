# Claude en tu día a día 12: fotos por lotes a mitad de precio y aprobadas desde el móvil

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

En vez de pedir las fotos de una en una, las junta todas en **un lote** y se lo manda a Google de una vez, con su modo por lotes, **a mitad de precio**. Tres órdenes:

- `preparar`: lee las escenas que esperan en la cola y arma el lote. **No gasta nada.**
- `enviar`: lo sube y saca esas escenas de la cola, para no pedirlas dos veces.
- `recoger`: pregunta si el lote ha terminado y, si ha terminado, deja cada foto en la carpeta de su capítulo.

Las descripciones salen de la misma puerta única del [capítulo 11](../11-estudio-de-fotos-mismo-estilo/) (mismo estilo, mismas normas, mismas fotos de referencia, que viajan dentro del propio lote). Y un avisador te manda las fotos a Telegram **en álbumes numerados de diez**: contestas «vale», o el número de la mala y qué cambiar. Las malas van a una carpeta de repetir y **el siguiente lote lleva solo esas**; la foto vieja se guarda aparte y queda apuntado el cambio.

Viene con escenas de ejemplo inventadas en `cola/`. Preparar es gratis; enviar es de pago.

## La frase para Claude

> Escríbeme un programa de fotos por lotes con tres órdenes: preparar, enviar y recoger. Que deje cada foto en la carpeta de su capítulo y me las mande a Telegram en álbumes numerados. Las malas, a una carpeta de repetir: solo esas.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedirle el programa con la frase. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../../curso-de-claude/01-que-es-claude/).
- **El estudio del capítulo anterior** (ya viene copiado aquí, `estudio.py`, igual que el del 11: si ya tienes el tuyo con tu estilo y tus personajes, usa el tuyo): **Claude en tu día a día 11: un estudio de fotos que dibuja siempre con el mismo estilo** → [`claude-en-tu-dia-a-dia/11-estudio-de-fotos-mismo-estilo`](../11-estudio-de-fotos-mismo-estilo/).
- **Una clave de API de Google AI Studio, con método de pago (de pago).** Los lotes son de Google, así que aquí hace falta Google. Las claves de imagen y voz que usamos, y cómo se las pides a Claude, las explica **Claude en tu día a día 13: las APIs de fotos y voces que usamos, y cómo pedírselas a Claude** → [`claude-en-tu-dia-a-dia/13-apis-de-fotos-y-voces`](../13-apis-de-fotos-y-voces/). En corto:
  - **Lo que usamos nosotros: Nano Banana, el modelo de imagen de Google** (para nosotros, prácticamente el mejor que hay):
    1. Entra en [aistudio.google.com](https://aistudio.google.com) con tu cuenta de Google y acepta las condiciones.
    2. Ve a [aistudio.google.com/api-keys](https://aistudio.google.com/api-keys). A las cuentas nuevas Google les crea solo un proyecto y una clave; si no la ves, pulsa **Create API key**. Cópiala y pégala en tu `.env` (`GEMINI_API_KEY=`). No la pegues en ningún chat.
    3. **Pon el método de pago**: generar imágenes **no entra en el nivel gratis**, y los lotes tampoco. En esa misma página (o en [aistudio.google.com/projects](https://aistudio.google.com/projects)), en la columna *Billing Tier* de tu proyecto, pulsa **Set up billing**, elige país, rellena tus datos y la tarjeta.
    4. **Recarga saldo**: Google funciona con prepago. La primera recarga es de 5 $ como mínimo; las siguientes, en [aistudio.google.com/billing](https://aistudio.google.com/billing) → **Buy credits**. Ahí mismo puedes activar la recarga automática (*Setup auto-reload*), aunque para empezar es más seguro recargar a mano. Si el saldo llega a 0, la clave deja de funcionar (error 402) hasta que recargues. El saldo caduca a los 12 meses. **Ojo con los lotes**: Google tarda unos 10 minutos en descontar, y un lote grande se puede pasar un poco de tu saldo antes de que lo pare.
    5. **Dónde ves lo que gastas**: el saldo, en [aistudio.google.com/billing](https://aistudio.google.com/billing); el uso, en [aistudio.google.com/usage](https://aistudio.google.com/usage) (*Dashboard* → *Usage*).

    Guías oficiales: [la clave](https://aistudio.google.com/docs/api-key), [la facturación](https://aistudio.google.com/docs/billing) y [el modo por lotes](https://aistudio.google.com/docs/batch-api).
  - **Si necesitas otro modelo: Leonardo.** Su API va aparte de los planes de la web: crea tu cuenta en [app.leonardo.ai](https://app.leonardo.ai); en el menú de la izquierda, **API Access** ([app.leonardo.ai/api-access](https://app.leonardo.ai/api-access)) → **Buy Credit** para cargar saldo y **Create New Key** (ponle un nombre) para la clave. Se recarga a mano en *API Access* (cantidades enteras) o con recarga automática al bajar de la cantidad que digas; el saldo no caduca, y lo que gastas y lo que te queda se ve en *API Access* (y antes, con su [calculadora de precios](https://app.leonardo.ai/api-access/pricing-calculator)). Guías oficiales: [primeros pasos](https://docs.leonardo.ai/docs/getting-started) y [precios y recargas](https://docs.leonardo.ai/docs/pricing-and-plans-faq). Ojo: **este programa usa el modo por lotes de Google**; con Leonardo no hay ese descuento y habría que pedírselo a Claude de otra manera.
- **Un bot de Telegram y su clave** (gratis), para recibir los álbumes. Se crea hablando con `@BotFather` en Telegram: lo enseña **Curso de Claude 18: tu primer bot de Telegram que te avisa** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../../curso-de-claude/18-tu-primer-bot-de-telegram/), y el short *Esa clave es la llave del bot*. Mandar fotos por el bot lo enseña **Curso de Claude 20: botones, fotos y archivos en tu bot de Telegram** → [`curso-de-claude/20-botones-fotos-y-archivos`](../../curso-de-claude/20-botones-fotos-y-archivos/). Guía oficial: [core.telegram.org/bots/tutorial](https://core.telegram.org/bots/tutorial).
- **Tu número de chat de Telegram** (`TELEGRAM_CHAT_ID`), para que el bot te escriba solo a ti. Lo explica **Curso de Claude 19: comandos y que tu bot te conteste solo a ti** → [`curso-de-claude/19-comandos-y-solo-a-ti`](../../curso-de-claude/19-comandos-y-solo-a-ti/) y el short *Cada mensaje lleva quién lo manda*. Si no lo sabes, el avisador te lo dice (paso 6 de *Cómo se usa*).

## Para ahorrar

- **Esto es el ahorro: pedir por lotes cuesta la mitad.** La página oficial de precios de Google dice *«Batch API (50% cost reduction)»* y la guía de lotes, *«at 50% of the standard cost»*. Precios por imagen de 1K consultados el 9 de noviembre de 2026 en [aistudio.google.com/docs/pricing](https://aistudio.google.com/docs/pricing):

  | Modelo | Suelta | Por lotes |
  |---|---|---|
  | Nano Banana 2.1 (`gemini-nano-banana-2.1`, el de este código) | 0,0336 $ | **0,0168 $** |
  | Nano Banana 2 Lite (`gemini-3.1-flash-lite-image`) | 0,0336 $ | **0,0168 $** |
  | Nano Banana (`gemini-2.5-flash-image`, Google lo retira el 15-3-2027) | 0,039 $ | **0,0195 $** |

  A 2K, Nano Banana 2.1 pasa de 0,0504 $ a 0,0252 $, y a 4K, de 0,113 $ a 0,0567 $. En el vídeo, medido en casa, sale a **céntimo y medio por foto**. Ojo: hoy **Nano Banana Pro y Nano Banana 2 no tienen precio por lotes** en esa página; si pones uno de esos en `MODELO_IMAGEN`, mira antes que Google los admita por lotes. Los precios cambian: míralos tú antes de pedir.
- **No es al instante**: Google da hasta 24 horas, aunque casi siempre tarda mucho menos (a nosotros, tres o cuatro minutos). Si lo necesitas ya, pide esa foto suelta con el capítulo 11.
- **`preparar` es gratis**: mira bien la lista antes de `enviar`.
- **Repite solo las malas**, nunca el lote entero. Y las que fallan no se repiten solas: decides tú.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `lotes.py` | Las tres órdenes: `preparar`, `enviar` y `recoger`. |
| `avisador.py` | Te manda los álbumes a Telegram y lee lo que contestas. Solo hace caso a tu chat. |
| `estudio.py` | La puerta única del capítulo 11 (estilo, normas, personajes). Igual que allí. |
| `personajes/lola.png` | La foto de referencia del personaje de ejemplo. |
| `cola/` | Escenas de ejemplo que esperan, una por archivo: `capitulo`, `tarea` y `texto` (lo que pasa). |

Al usarlo aparecen: `enviadas/` (escenas ya pedidas), `lotes/`, `capitulos/<capítulo>/` (las fotos), `repetir/`, `antiguas/` (fotos viejas), `fallos.txt` y `cambios.txt`.

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Copia `.env.ejemplo` a `.env`** y rellena `GEMINI_API_KEY`, `TELEGRAM_TOKEN` y `TELEGRAM_CHAT_ID` (si no sabes tu chat, déjalo como está por ahora).

**3. Prepara el lote** (gratis):

```
python lotes.py preparar
```

Saldrá `Lote preparado (fotos): 6 escenas. Coste 0: no se ha enviado nada.` y la lista. La escena de `portadas` no entra: es de **otra tarea** (`python lotes.py preparar --tarea portadas`). Cada tarea pide solo lo suyo.

**4. Envíalo** (de pago):

```
python lotes.py enviar
```

Saldrá `Enviado batches/…: 6 escenas movidas de cola/ a enviadas/.`

**5. Recógelo.** Si aún no ha terminado, te lo dice y no toca nada (`JOB_STATE_RUNNING. Aún no ha terminado`). Vuelve a probar en unos minutos:

```
python lotes.py recoger
```

Cuando termine verás `ok capitulos/huerta/huerta_01.png`… y, si alguna volvió sin imagen, `FALLO … -> apuntada en fallos.txt`. Si a la vez está recogiendo otra tarea, sale `Candado puesto` y no hace nada.

**6. Arranca el avisador:**

```
python avisador.py
```

Pregunta cada minuto. Cuando un capítulo tiene todas sus fotos, te llega el álbum, cada foto con su número y lo que tenía que salir, y un mensaje: `huerta: 4 fotos. Contesta «vale» o el número de la mala y qué cambiar.` Si aún no pusiste tu chat, escríbele cualquier cosa al bot y en la terminal saldrá `Si eres tú, pon TELEGRAM_CHAT_ID=... en el .env`. Para pararlo, `Ctrl+C`.

**7. Contesta desde el móvil:**
- `vale` → capítulo aprobado.
- `3 que los tomates estén más rojos` → la foto 3 va a `repetir/` con esa corrección. Si hablas de manos o brazos, el estudio añade además «exactamente dos manos y dos brazos».
- Con varios capítulos a la vez, di cuál: `cocina 2 más luz`. Sin nombre, va al último que te mandó.

**8. Repite solo las malas:** vuelve a `preparar`, `enviar` y `recoger`. Esta vez el lote lleva **solo** las de `repetir/`. Al recogerlas verás `CAMBIADA capitulos/huerta/huerta_03.png (la vieja, en antiguas/)`, queda apuntado en `cambios.txt` y el avisador te vuelve a mandar ese capítulo.

**Tus escenas**: copia uno de los archivos de `cola/` y cambia `capitulo`, `tarea` y `texto`. El nombre del archivo es el de la foto (`huerta_01.json` → `huerta_01.png`), así que que no se repita.

## Cómo lo compruebas

Después de recoger, cuenta: las fotos de `capitulos/` más las de `fallos.txt` tienen que sumar las escenas que enviaste. Mira en `cambios.txt` qué fotos se han cambiado, para no montar con la vieja. Y el gasto, en [aistudio.google.com/usage](https://aistudio.google.com/usage): tiene que salir más o menos la mitad que pidiéndolas sueltas.

## Los tres fallos

1. **Claude intenta recoger antes de que el lote acabe y da las fotos por perdidas.** Corrección: preguntar el estado y esperar a que diga terminado (es lo que hace `recoger`).
2. **Al repetir una foto, machaca la vieja.** Corrección: guardar la vieja en `antiguas/` y apuntar el cambio en `cambios.txt`.
3. **Vuelve a pedir el lote entero por una foto mala.** Corrección: solo las marcadas, las de `repetir/`.

Y las que vuelven sin imagen **no se repiten solas**: van a `fallos.txt` y eres tú quien decide si se vuelven a pedir (copias su archivo de `enviadas/` a `cola/`).

---

Esto no es consejo financiero y aquí no se señala a nadie.
