# Curso de Claude 33: un navegador que va solo para las webs que se rellenan (Playwright)

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Hay webs que te mandan una página vacía y la rellenan después, en tu navegador. Pedidas de la forma sencilla (como en el capítulo 32), el scraper no encuentra **nada**. Aquí usas **Playwright**, que maneja un navegador Chromium de verdad pero **sin ventana**: abre la página, espera a que se rellene y entonces lee. Con la versión que se rellena de la web de prácticas: **0 frases sin navegador, 10 con navegador**. Y además saca fotos en tamaño de móvil **tapando lo privado** en el momento de hacerlas.

## La frase para Claude

> Esta web rellena los datos después de cargar. Hazme un programa con Playwright que abra la página sin ventana, espere a que salgan los datos y me los guarde. Si en pantalla aparece algo privado, tápalo antes de cualquier captura.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedirle el programa con la frase. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Haber hecho el scraper sencillo**: **Curso de Claude 32: tu primer scraper (en una web de prácticas)** → [`curso-de-claude/32-tu-primer-scraper`](../32-tu-primer-scraper/). Y lo que se puede leer y lo que no: **Curso de Claude 31: qué es un scraper y qué se puede leer de una web** → [`curso-de-claude/31-que-es-un-scraper`](../31-que-es-un-scraper/).
- **Playwright y su navegador** (gratis). Se instalan en el paso 1 de *Cómo se usa*: la librería con `pip` y el navegador con `playwright install chromium` (baja más de 100 MB, una sola vez). Documentación oficial: [playwright.dev/python/docs/intro](https://playwright.dev/python/docs/intro). En Linux, si al arrancar se queja de que faltan bibliotecas del sistema, `playwright install --with-deps chromium` (pide la contraseña de administrador).
- **Ninguna clave ni cuenta**: la web de prácticas es pública.

Lo tienes con capturas reales en el vídeo **Curso de Claude 33.2: un navegador que va solo** (paso a paso).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `sin_navegador.py` | El problema: pide la página de la forma sencilla y encuentra 0 frases. |
| `navegador.py` | La solución: navegador sin ventana, espera a que salgan las frases y las guarda en `frases_js.csv`. Con `--perfil`, guarda el perfil para no empezar de cero. |
| `foto.py` | Foto en tamaño de móvil (390×844) **tapando con un rectángulo negro** lo de la lista `TAPAR`. |
| `ejemplo_privado.html` | Una página de ejemplo con una clave **falsa**, para ver cómo se tapa. |
| `.gitignore` | Para que la carpeta del perfil y las capturas no se suban nunca a ningún sitio. |

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
playwright install chromium
```

Si `playwright` no se encuentra como orden, usa `python -m playwright install chromium`.

**2. El problema** (en Mac y Linux, `python3` en vez de `python`):

```
python sin_navegador.py
```

Sale `Sin navegador -> código 200, frases encontradas: 0`. La web contesta bien (200), pero la página llega vacía.

**3. La solución:**

```
python navegador.py
```

Si va bien:

```
Con navegador -> frases encontradas: 10
  1. Albert Einstein: “The world as we have created it is a process of our thinkin
  2. J.K. Rowling: “It is our choices, Harry, that show what we truly are, far
  ...
Guardadas en frases_js.csv (ábrelo con Excel).
```

No verás ninguna ventana: el navegador va solo y se cierra al acabar.

**4. No empezar de cero cada vez** (para webs donde entras con **tu** usuario):

```
python navegador.py --perfil
```

El navegador guarda su perfil (sesiones, cookies) en la carpeta `perfil_navegador/`, como el tuyo guarda las tuyas. Así no hay que volver a entrar cada vez. **Esa carpeta es como una llave**: quien la tenga, entra como tú. No se comparte, no se manda por chat y no se sube a ningún sitio (el `.gitignore` de esta carpeta ya la deja fuera de git).

**5. Fotos en tamaño de móvil, tapando lo privado:**

```
python foto.py ejemplo_privado.html
```

Sale `Foto guardada en captura.png (390x844, tamaño de móvil). Elementos tapados: 1.` Ábrela: la clave de ejemplo sale **tapada con un rectángulo negro**. Se tapa **al hacer la foto**, no después: la clave nunca llega a estar en ninguna imagen. Para tu página, pon en la lista `TAPAR` de `foto.py` dónde está lo privado (pídeselo a Claude). Sin nada detrás (`python foto.py`) hace la foto de la web de prácticas.

## Cómo lo compruebas

- `sin_navegador.py` da **0** y `navegador.py` da **10**, y las cinco primeras filas son las mismas que ves en [quotes.toscrape.com/js](https://quotes.toscrape.com/js/) con tu navegador.
- Abre `captura.png` y **mira tú** que lo privado está tapado antes de enseñarla a nadie. Si el número de *Elementos tapados* es 0 y en tu página había algo privado, la lista `TAPAR` no apunta bien.
- El precio de usar navegador, medido en nuestra prueba: sin navegador, 0,6 s y unos 34 MB de memoria; con navegador, 1,4 s y unos 600 MB. Por eso solo se usa cuando hace falta.

## Los tres fallos

1. **Usar navegador para todo.** Gasta mucha más memoria y es más lento. Primero prueba la forma sencilla (capítulo 32); si sale 0 y en tu navegador sí se ve, entonces Playwright.
2. **Dejar la carpeta del perfil a la vista.** Es una llave: ni se comparte ni se sube.
3. **Hacer capturas sin tapar lo privado.** Se tapa al sacar la foto (`TAPAR`), y se mira antes de enseñarla.

---

Esto no es consejo financiero y aquí no se señala a nadie.
