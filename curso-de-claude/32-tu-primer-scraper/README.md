# Curso de Claude 32: tu primer scraper (en una web de prácticas)

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Un programa corto que abre la web de prácticas [quotes.toscrape.com](https://quotes.toscrape.com/) (está hecha para aprender: nadie se molesta), busca cada frase célebre con su autor, pasa de una página a otra **esperando tres segundos** entre cada una y lo guarda en un archivo que abres con **Excel**. Antes de nada mira el `robots.txt` de la web y, al leer la primera página, te enseña **las cinco primeras filas** para que las compruebes a mano.

## La frase para Claude

> Hazme un programa que lea esta web, saque de cada elemento el título y el precio, espere tres segundos entre páginas y me lo guarde en un archivo que pueda abrir con Excel. Antes, enséñame las cinco primeras filas para comprobarlo.

Cambia «el título y el precio» por lo que tenga tu web. En la de prácticas, cada elemento es **una frase y su autor**, y eso es lo que saca este programa.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Una cuenta de Claude** (vale la gratis), para pedirle el programa con la frase. Cómo se crea: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Saber qué se puede leer y qué no** (normas, `robots.txt`, no machacar): **Curso de Claude 31: qué es un scraper y qué se puede leer de una web** → [`curso-de-claude/31-que-es-un-scraper`](../31-que-es-un-scraper/), y el short *No machaques las webs con tu programa*.
- **Excel, LibreOffice o Google Sheets** para abrir el resultado (cualquiera vale).
- **Ninguna clave ni cuenta**: la web de prácticas es pública.

Lo tienes con capturas reales en el vídeo **Curso de Claude 32.2: tu primer scraper** (paso a paso).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `scraper.py` | El scraper: mira el `robots.txt`, pide cada página, busca las frases, espera entre páginas y guarda `frases.csv`. |
| `requirements.txt` | Las dos librerías que hacen falta: `requests` (pide la página) y `beautifulsoup4` (busca las etiquetas). |

El archivo `frases.csv` se crea solo al ejecutarlo.

## Cómo se usa

**1. Instala lo necesario** (una vez), abriendo una terminal en esta carpeta:

```
pip install -r requirements.txt
```

**2. Lee la primera página** (en Mac y Linux, `python3` en vez de `python`):

```
python scraper.py
```

Si va bien, sale esto:

```
robots.txt: no tiene (404). No pone límites a los programas.
Pido https://quotes.toscrape.com/ -> código 200 (todo correcto)
  Página 1: 10 frases

Las cinco primeras filas (compruébalas a mano en la web):
  1. Albert Einstein: “The world as we have created it is a process of our thinkin
  2. J.K. Rowling: “It is our choices, Harry, that show what we truly are, far
  ...
Total: 10 frases guardadas en frases.csv (ábrelo con Excel).
```

El **código 200** quiere decir que la web contestó bien. Las frases están en inglés porque la web es así.

**3. Varias páginas.** Pon cuántas quieres leer:

```
python scraper.py 4
```

Pasa solo de la página 1 a la 4, con tres segundos de espera entre cada una (tarda unos 12 segundos), y al final: `Total: 40 frases guardadas en frases.csv`. Si pides más páginas de las que hay, se para en la última.

**4. Ábrelo con Excel.** Doble clic en `frases.csv`: dos columnas, `frase` y `autor`, con las tildes y comillas bien. Ya puedes ordenarlo, filtrarlo o mandarlo.

**Para otra web**: pásale a Claude este programa y la frase del vídeo con la dirección de tu web. Lo que cambia es la dirección (`WEB`) y las cuatro líneas de *DÓNDE BUSCA*. Empieza siempre por el capítulo 31: API oficial, normas y `robots.txt`.

## Cómo lo compruebas

Abre [quotes.toscrape.com](https://quotes.toscrape.com/) en tu navegador y mira que las cinco filas que te enseña el programa son las mismas, en el mismo orden y con el mismo autor. Luego abre `frases.csv` y cuenta: diez por página.

## Cuando la web cambia

Un día la web cambia su diseño y el programa deja de encontrar las cosas. No se ha roto nada tuyo. El programa no se queda callado, te lo dice:

```
No encuentro ninguna frase. Si la página carga bien en tu navegador, la web ha cambiado su diseño: pídele a Claude que la mire otra vez y ajuste dónde busca (DÓNDE BUSCA, al principio de scraper.py).
```

Lo que hay que ajustar son las cuatro líneas de *DÓNDE BUSCA* (por ejemplo, si `div.quote` pasa a llamarse `div.cita`). Si la página sale vacía también en el programa pero no en tu navegador, es de las que se rellenan después: eso es el capítulo 33.

## Los tres fallos

1. **Empezar por una web difícil.** Primero una de prácticas como esta; luego la tuya.
2. **No comprobar a mano** que lo que saca es lo que de verdad pone la web. Para eso te enseña las cinco primeras filas.
3. **Dar por hecho que funcionará siempre.** Las webs cambian: cuando salgan 0 frases, a Claude a que ajuste dónde busca.

---

Esto no es consejo financiero y aquí no se señala a nadie.
