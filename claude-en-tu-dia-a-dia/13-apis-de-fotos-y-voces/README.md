# Claude en tu día a día 13: las APIs de fotos y voces que usamos, y cómo pedírselas a Claude

▶️ Vídeo: (enlace en la descripción del canal)

## Qué aprendes

Para hacer fotos y voces desde un programa hace falta una **API**: la puerta que abre un servicio para que tu programa le pida cosas sin pasar por su web. Te das de alta, te da una **clave**, y con esa clave tu programa pide imágenes o voz. La clave va siempre en un archivo aparte, nunca dentro del código. **Cada servicio, su archivo.**

Las que usamos nosotros:

- **Google (Nano Banana), por lotes**, para casi todas las fotos: todas de golpe y **a mitad de precio**. Las fotos de referencia van dentro de la propia petición. Para nosotros es prácticamente el mejor modelo de imagen que hay. Más abajo, en **Para ahorrar**, el descuento exacto.
- **Leonardo, con fotos de referencia**, cuando un personaje tiene que salir igual en todas las escenas: el programa sube primero la foto de referencia y luego pide la imagen diciéndole que se ciña mucho a ella. Admite varias referencias a la vez, para juntar personajes en la misma escena. Si necesitas otro modelo distinto de Nano Banana, en Leonardo hay muchos.
- **ElevenLabs para la voz, por trozos**: si le mandas un texto largo de un tirón, la voz se acelera a cachos. Por eso se trocea el guion entre párrafos, nunca a media frase, y cada trozo se pide **encadenado** a los anteriores para que suene a la misma lectura.
- **Los ajustes de la voz, fijos**, en un solo archivo: la voz, el modelo, la estabilidad y una semilla. No se tocan de un vídeo a otro (con uno subido, la misma voz llegó a salir con dos timbres distintos).
- **Medir antes de dar por bueno**: al acabar se escucha (o se mide) cada trozo y el que se desvía se rehace. Y si un trozo ya está hecho y su texto no ha cambiado, **no se vuelve a pedir: no pagas dos veces**.
- **La gráfica de casa**: lo pesado que no hace falta pagar por pieza (transcribir el audio para saber en qué segundo se dice cada frase) puede ir en la tarjeta gráfica de un ordenador de casa. Una norma: nada de inteligencia artificial pesada en el procesador; si la gráfica está ocupada, se espera turno.

En esta carpeta va el programa de la voz, que es el que pide la frase del vídeo. El de las fotos con estilo fijo está en [Día a día 11](../11-estudio-de-fotos-mismo-estilo/) y el de las fotos por lotes de Google en [Día a día 12](../12-fotos-por-lotes/).

## La frase para Claude

> Escríbeme un programa que pida la voz a Eleven Labs por trozos, cortando entre párrafos y encadenando cada trozo con los anteriores. Los ajustes, en un archivo fijo. La clave, en otro aparte. Y si un trozo ya está hecho, no lo pidas otra vez.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedírselo. Cómo se crea y qué plan te sirve: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../../curso-de-claude/01-que-es-claude/).
- **Qué es una API y cómo guardar sus claves**: **Curso de Claude 35: qué es una API y cómo guardar sus claves sin que te las roben** → [`curso-de-claude/35-que-es-una-api-y-guardar-claves`](../../curso-de-claude/35-que-es-una-api-y-guardar-claves/) y el short *La clave que nunca debes enseñar*.

Las claves de los tres servicios: ningún vídeo del canal enseña todavía a darse de alta en ellos, así que aquí van los pasos de sus webs oficiales (consultados el 9 de noviembre de 2026; los botones pueden cambiar de nombre). **Las tres son de pago**: mira el gasto la primera semana.

### ElevenLabs (la voz) — lo que usa el programa de esta carpeta

1. **Cuenta**: en [elevenlabs.io](https://elevenlabs.io) → *Sign up*. Empiezas en el plan gratis (con créditos pequeños al mes; lo que hagas con él no se puede usar de forma comercial sin citarles).
2. **Clave**: en [elevenlabs.io/app/developers/api-keys](https://elevenlabs.io/app/developers/api-keys) (menú *Developers* → *API Keys*) → crea una clave nueva, ponle nombre y cópiala. Al crearla puedes ponerle **un tope de créditos**: hazlo. Guía oficial: [API Keys](https://elevenlabs.io/docs/overview/administration/workspaces/api-keys).
3. **El ID de tu voz** (va en `ajustes_voz.json`): en *My Voices*, en los tres puntos de la voz → *Copy voice ID* ([ayuda oficial](https://elevenlabs.io/docs/help-center/technical/how-do-i-find-the-voice-id-of-my-voices-via-the-website-and-api)).
4. **Pagar**: o te suscribes a un plan al mes (icono de tu perfil → *Subscription*, en [elevenlabs.io/app/subscription](https://elevenlabs.io/app/subscription)), o recargas saldo sin suscripción con **Top Up** en [*Developers*](https://elevenlabs.io/app/developers) (mínimo 5 $, y puedes activar la recarga automática). Primero se gastan los créditos del plan y luego el saldo. Planes y precios: [elevenlabs.io/pricing](https://elevenlabs.io/pricing). Guías oficiales: [Billing](https://elevenlabs.io/docs/overview/administration/billing) y [Pay As You Go](https://elevenlabs.io/docs/overview/administration/pay-as-you-go).
5. **Dónde ves el gasto**: *Developers* → *Analytics* → *Usage* ([elevenlabs.io/app/developers/analytics/usage](https://elevenlabs.io/app/developers/analytics/usage)), con el consumo de créditos por voz, producto o clave. Lo que te queda del mes, en *Subscription*.

### Google AI Studio (Nano Banana, las fotos por lotes) — lo usa el capítulo 12

1. **Cuenta**: entra en [aistudio.google.com](https://aistudio.google.com) con tu cuenta de Google.
2. **Clave**: en [aistudio.google.com/api-keys](https://aistudio.google.com/api-keys) → **Create API key**. Si eres nuevo, ya te ha creado un proyecto y una clave. Guía oficial: [Using Gemini API keys](https://aistudio.google.com/docs/api-key).
3. **Método de pago (obligatorio para imágenes)**: generar imágenes **no entra en el nivel gratis**. En la misma página de claves (o en [aistudio.google.com/projects](https://aistudio.google.com/projects)), en la columna *Billing Tier* de tu proyecto, pulsa **Set up billing**: eliges país, rellenas tus datos y la tarjeta, y haces una **recarga de prepago de 5 $ como mínimo**.
4. **Recargar**: en [aistudio.google.com/billing](https://aistudio.google.com/billing) → **Buy credits** (de 5 $ a 5.000 $), o activa la recarga automática con **Setup auto-reload**. Si el saldo llega a 0, **todas tus claves dejan de funcionar** (error 402) hasta que recargues. Lo que recargas **caduca a los 12 meses** y no se devuelve.
5. **Dónde ves el gasto**: el saldo, en [aistudio.google.com/billing](https://aistudio.google.com/billing); el consumo, en *Dashboard* → *Usage* ([aistudio.google.com/usage](https://aistudio.google.com/usage)). Puedes ponerte un **tope de gasto al mes por proyecto** en [aistudio.google.com/spend](https://aistudio.google.com/spend) → *Monthly spend cap*. Guía oficial: [Billing](https://aistudio.google.com/docs/billing).

### Leonardo (si necesitas otro modelo, o fotos de referencia subidas aparte)

1. **Cuenta**: en [app.leonardo.ai](https://app.leonardo.ai). **La API va aparte de los planes de la web**: pagar la web no te da API.
2. **Clave**: en el menú de la izquierda, **API Access** ([app.leonardo.ai/api-access](https://app.leonardo.ai/api-access)) → **Create New Key**, ponle un nombre y cópiala. Guía oficial: [Quick Start Guide](https://docs.leonardo.ai/docs/getting-started).
3. **Recargar créditos**: en esa misma página **API Access** → **Buy Credit** (recargas manuales en cantidades enteras), o activa la **recarga automática** con un umbral (por ejemplo, «cuando baje de X, recarga Y»). Es pago por uso, sin cuota al mes, y **el saldo no caduca**. Si llega a 0, la API se para hasta que recargues.
4. **Dónde ves el gasto**: el saldo y lo gastado, en **API Access**. Antes de lanzar nada, calcula lo que cuesta en su [calculadora de precios](https://app.leonardo.ai/api-access/pricing-calculator). Preguntas oficiales: [Pricing & Plans FAQs](https://docs.leonardo.ai/docs/pricing-and-plans-faq).

## Para ahorrar

- **Si usas Nano Banana, pide las imágenes POR LOTES.** La API de lotes de Google (*Batch API*) cobra **la mitad: un 50 % de descuento** sobre el precio normal. Lo dice la [guía oficial de lotes](https://aistudio.google.com/docs/batch-api) («at 50% of the standard cost») y la [página oficial de precios](https://aistudio.google.com/docs/pricing) («Batch API (50% cost reduction)»). A cambio, no es al momento: el plazo es de **hasta 24 horas**, aunque casi siempre tarda bastante menos. Precio por imagen consultado el 9 de noviembre de 2026, en dólares:

  | Modelo (nombre en la API) | Suelta | Por lotes |
  |---|---|---|
  | Nano Banana 2.1 (`gemini-nano-banana-2.1`), 1K | 0,0336 $ | **0,0168 $** |
  | Nano Banana 2.1, 2K | 0,0504 $ | **0,0252 $** |
  | Nano Banana 2.1, 4K | 0,113 $ | **0,0567 $** |
  | Nano Banana 2 Lite (`gemini-3.1-flash-lite-image`), 1K | 0,0336 $ | **0,0168 $** |
  | Nano Banana (`gemini-2.5-flash-image`; Google lo retira el 15 de marzo de 2027) | 0,039 $ | **0,0195 $** |

  Ojo: ese día **Nano Banana Pro y Nano Banana 2 no tenían precio por lotes** en la página. Si quieres lotes, elige un modelo que tenga la pestaña *Batch* en la [página de precios](https://aistudio.google.com/docs/pricing). El programa de lotes está en [Día a día 12](../12-fotos-por-lotes/).
- **Los lotes se pueden pasar un poco del saldo**: Google tarda unos 10 minutos en descontar, y un lote largo puede seguir gastando mientras. Ponte el tope de gasto al mes y recarga poco a poco (lo de Google caduca a los 12 meses).
- **No pagues dos veces la misma voz**: `voz.py` no vuelve a pedir un trozo ya hecho si su texto y sus ajustes no han cambiado. Y prueba siempre antes con `--prueba`, que no gasta nada.
- **Ponle tope a la clave** de ElevenLabs (tope de créditos al crearla) y mira el gasto la primera semana.
- **En Leonardo, calcula antes** con la calculadora, y si activas la recarga automática, que el umbral y la cantidad sean pequeños.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `voz.py` | Trocea el guion entre párrafos, pide cada trozo encadenado a los anteriores y no repite los ya hechos. |
| `ajustes_voz.json` | Los ajustes fijos de la voz: ID de la voz, modelo, estabilidad, parecido y semilla. No se tocan de un vídeo a otro. |
| `claves/elevenlabs.env.ejemplo` | La plantilla de la clave. Cada servicio, su archivo (si usas otros, `claves/google.env`, `claves/leonardo.env`). |
| `guion_ejemplo.txt` | Un guion inventado para probar (cómo regar un huerto). |

El audio sale en la carpeta `audio/`: un archivo por trozo y `completo.mp3` con todos juntos.

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Pruébalo sin gastar** (no llama a nadie, no necesita clave):

```
python voz.py guion_ejemplo.txt --prueba
```

Si va bien verás `trozo 1: se pediría (404 letras), encadenado a: nada`, `trozo 2: … encadenado a: trozo 1` y `trozo 3: … encadenado a: trozo 1, trozo 2`. Ejecútalo otra vez: los tres salen `ya hecho y sin cambios -> no se pide (0 créditos)`. Cambia una palabra del último párrafo y repite: solo se pediría ese trozo.

**3. Tu clave**: copia `claves/elevenlabs.env.ejemplo` a `claves/elevenlabs.env` y pon tu clave en `CLAVE_ELEVENLABS`.

**4. Tu voz**: en `ajustes_voz.json`, cambia `ID_DE_TU_VOZ` por el ID de tu voz. Los demás ajustes, déjalos como están (o cámbialos una vez y ya no los toques más).

**5. De verdad** (gasta créditos):

```
python voz.py tu_guion.txt
```

Separa los párrafos de tu guion con una línea en blanco. Al acabar sale `Listo: audio/completo.mp3 (N trozos).` y cuántas letras se han pedido esta vez.

**6. Si un trozo suena distinto**, rehaz solo ese (por ejemplo el 3): `python voz.py tu_guion.txt --rehacer 3`.

## Cómo lo compruebas

Escucha `audio/completo.mp3` entero de un tirón: no tiene que acelerarse ni cambiar de timbre entre trozos. Vuelve a ejecutar el programa sin cambiar nada: tiene que decir `Letras pedidas esta vez: 0`. Y en *Developers* → *Usage* de ElevenLabs, el gasto tiene que cuadrar con las letras que dijo el programa.

## Los tres fallos

1. **Claude pega la clave dentro del programa.** Corrección: un archivo aparte por servicio (`claves/elevenlabs.env`), que nunca se comparte.
2. **Manda el guion entero de una vez a la voz.** Corrección: por trozos, cortando entre párrafos, y encadenados.
3. **Cambia los ajustes de la voz para un vídeo concreto.** Corrección: un solo archivo de ajustes (`ajustes_voz.json`), que no se toca.

---

Esto no es consejo financiero y aquí no se señala a nadie.
