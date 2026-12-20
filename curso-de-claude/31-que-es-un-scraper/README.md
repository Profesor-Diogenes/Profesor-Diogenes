# Curso de Claude 31: qué es un scraper y qué se puede leer de una web

▶️ Vídeo: (enlace en la descripción del canal)

## Qué aprendes

Empieza el tema de sacar datos de webs. Qué es un scraper, cuándo tiene sentido y, sobre todo, lo que se puede y lo que no se puede leer.

- **Qué es**: un programa que abre una página web como harías tú y, en vez de mirarla, copia lo que te interesa (un precio, un titular, una lista). Lo hace solo, cuando tú digas.
- **Cómo es una web por dentro**: un texto con etiquetas. El título va en una, cada precio en otra, cada fila de una tabla en otra. El scraper busca esas etiquetas y saca lo que hay dentro.
- **Las dos clases de webs**: las que te mandan el texto ya hecho (con una petición sencilla tienes todo, se ve en el [Curso de Claude 32](../32-tu-primer-scraper/)) y las que te mandan una página vacía y la rellenan después en tu navegador (necesitan un navegador de verdad, se ve en el [Curso de Claude 33](../33-navegador-que-va-solo-playwright/)).
- **Antes de nada, mira si hay una puerta oficial**: muchas webs ofrecen una API, una entrada pensada para programas. Si existe, es mejor que el scraper: más limpia y más estable. Lo explica el [Curso de Claude 35](../35-que-es-una-api-y-guardar-claves/).
- **Las normas de cada web**: sus condiciones de uso y, en muchas, un archivo `robots.txt` (está en la dirección de la web + `/robots.txt`) que dice qué partes no quieren que lean los programas. Se leen antes de empezar y se respetan. Guía oficial de Google sobre qué es y cómo se lee: [developers.google.com — robots.txt](https://developers.google.com/search/docs/crawling-indexing/robots/intro?hl=es).
- **No machacar**: un programa puede pedir cien páginas en un segundo. No lo hagas. Deja unos segundos entre petición y petición, como haría una persona. Si no, le cargas la web al dueño y te bloquean, con razón.
- **Lo que no se toca**: nada que esté detrás de un usuario y una contraseña que no sean tuyos. Nada de datos personales de otra gente. Y si una web pone una prueba para saber si eres humano, es que no quiere programas: ahí se para.

## La frase para Claude

> Antes de hacer nada, mira si esta web tiene una API oficial y qué dicen sus normas y su robots.txt. Dime si se puede leer y cómo, sin hacer más de una petición cada pocos segundos.

Pónsela con la dirección de la web que quieres leer. Si Claude te dice que hay API, ve por ahí; si te dice que las normas no lo permiten, no se hace.

## Lo que necesitas antes

- **Una cuenta de Claude** (vale la gratis). Cómo se crea y qué plan te sirve: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../01-que-es-claude/).
- **Nada más.** Este capítulo no lleva programa: es lo que hay que saber antes de hacer el primero. El primero, con su código, está en **Curso de Claude 32: tu primer scraper (en una web de prácticas)** → [`curso-de-claude/32-tu-primer-scraper`](../32-tu-primer-scraper/).

Lo de no machacar las webs lo tienes también en el short *No machaques las webs con tu programa*.

## Los tres errores

1. **Hacer un scraper cuando la web ya tenía una API.**
2. **No leer las normas de la web** (sus condiciones de uso y su `robots.txt`).
3. **Pedir demasiado rápido** y que te bloqueen.

---

Esto no es consejo financiero y aquí no se señala a nadie.
