# Curso de Claude 35: qué es una API y cómo guardar sus claves sin que te las roben

▶️ Vídeo: (enlace en la descripción del canal)

## Qué aprendes

Empieza el tema de APIs y nodos. Qué es una API, por qué es mejor que leer la web, y **dónde se guarda su clave para que nadie te la robe**. Los demás capítulos de este repositorio que piden una clave enlazan aquí.

- **Qué es una API**: una ventanilla. Tu programa hace una pregunta con un formato fijo y la otra web contesta con datos ordenados, no con una página para personas. Pides el precio de algo y te devuelve el número.
- **Por qué no leer la web**: podrías leer la página como la ves tú (es lo de los capítulos 31 a 34), pero cambia el diseño y tu programa se rompe. La API está hecha para máquinas: su formato no cambia de un día para otro.
- **Las gratis y las de clave**: muchas APIs dan datos básicos sin pedirte nada. Otras te piden una **clave**: un código largo que dice quién eres. Con la clave te dejan hacer más preguntas, o ver cosas que no son públicas.
- **El límite**: todas tienen un tope de preguntas por minuto. Si te pasas, te contestan que esperes (muchas, con el código **429**) o te cortan un rato. Pregunta solo lo que necesites y **guarda la respuesta** para no repetir la misma pregunta.

## Cómo se guarda una clave (lo importante)

**1. Nunca dentro del programa.** La clave va en un archivo aparte que se llama **`.env`** (punto, e, ene, uve: empieza por un punto y no tiene nada más en el nombre). El programa la lee de ahí al arrancar. Así puedes enseñar o compartir el código sin enseñar la clave.

Un `.env` es un archivo de texto con una línea por clave, así:

```
TELEGRAM_TOKEN=aquí-va-tu-clave
TELEGRAM_CHAT_ID=aquí-tu-número
```

Sin comillas y sin espacios alrededor del `=`. En las carpetas de este repositorio que lo necesitan viene un **`.env.ejemplo`** con valores de mentira (`TU_TOKEN_AQUI`): lo **copias** con el nombre `.env` y pones **tus** claves en la copia. El `.env.ejemplo` se queda como está.

Dos trampas al crearlo: en **Windows**, si lo guardas desde el Bloc de notas, elige *Tipo: Todos los archivos*, o acabarás con un `.env.txt` que el programa no encuentra. En **Mac**, los archivos que empiezan por punto no se ven en el Finder: pulsa `Cmd + Mayúsculas + .` para verlos.

En Python, quien lee el `.env` es la librería gratuita **python-dotenv** ([pypi.org/project/python-dotenv](https://pypi.org/project/python-dotenv/)); los programas de este repositorio ya la traen en su `requirements.txt`. Un ejemplo para mirar: `aviso.py` del **Curso de Claude 18** → [`curso-de-claude/18-tu-primer-bot-de-telegram`](../18-tu-primer-bot-de-telegram/), que lee la clave del bot del `.env` y, si falta, te lo dice.

**2. Que no se suba a ningún sitio.** Si usas git o GitHub, el `.env` va en el archivo **`.gitignore`** (la lista de lo que git no sube nunca), con esta línea:

```
.env
```

Este repositorio ya lo tiene en su `.gitignore`. Cómo funciona, en la ayuda oficial de GitHub: [docs.github.com — Ignorar archivos](https://docs.github.com/es/get-started/git-basics/ignoring-files). Y tampoco lo mandes por correo, ni lo subas a una nube compartida, ni lo metas en un zip que le pasas a alguien.

**3. Que nadie la vea.** La clave no se copia en un chat (ni en el de Claude ni en el de nadie), no sale en una captura de pantalla y no se lee en voz alta en un vídeo. En nuestros vídeos, cuando aparece una clave, sale tapada (cómo taparla al hacer la captura: [Curso de Claude 33](../33-navegador-que-va-solo-playwright/)). **Quien tiene tu clave es tú para esa web**: puede gastar tu saldo, leer tus datos o mandar en tu bot.

**4. A Claude no se la pegues.** No hace falta: dile **en qué archivo está** y que la lea él, sin enseñártela. Para eso es la frase de abajo.

**5. Si se escapa, no se piensa:** se **borra en la web que te la dio** y se pide otra. Tarda un minuto. La vieja deja de valer y la nueva va a tu `.env`. Por ejemplo, la de un bot de Telegram: en `@BotFather`, `/revoke` (lo explica el [Curso de Claude 18](../18-tu-primer-bot-de-telegram/)). Si la subiste a internet por error, **borrar el archivo no basta** (puede quedar en el historial o en copias de otros): bórrala en la web que te la dio igualmente.

## La frase para Claude

> Guarda la clave en un archivo .env que no se suba a ningún sitio, haz que el programa la lea de ahí y nunca me la enseñes por pantalla.

## Lo que necesitas antes

- **Una cuenta de Claude** (vale la gratis). Cómo se crea y qué plan te sirve: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Nada más.** Este capítulo no lleva programa: es lo que hay que saber antes de usar cualquier clave. Lo de no enseñarla lo tienes también en el short *La clave que nunca debes enseñar*, y lo de la clave del bot en el short *Esa clave es la llave del bot*.

## Los tres errores

1. **Pegar la clave dentro del código** y luego compartirlo.
2. **Preguntar mil veces lo mismo** y que te corten.
3. **Pegarle la clave a Claude en el chat.** No hace falta: dile en qué archivo está y que la lea él.

---

Esto no es consejo financiero y aquí no se señala a nadie.
