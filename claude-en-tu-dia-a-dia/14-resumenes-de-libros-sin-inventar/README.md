# Claude en tu día a día 14: resúmenes de libros con Claude sin que se invente nada

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Pedirle a Claude el resumen de un libro es rápido; el problema es cuánto se inventa. Aquí tienes el método para que no lo haga: **sin el libro entero, no hay resumen**; Claude lo lee **por partes** y apunta **la posición de cada idea**; escribe con **una plantilla fija**; y **cada cifra y cada cita se buscan en el texto**. Lo mismo vale para un plan de estudio.

Vienen dos ayudantes pequeños (no hace falta instalar nada más que Python): uno que **corta el libro en partes** con el número de línea delante, y otro que **busca en el libro cada cifra y cada cita del resumen** y te dice cuáles no están.

## La frase para Claude

> Te paso el libro entero. Léelo por partes y toma notas con la posición de cada idea. Escribe el resumen con mi plantilla: cada idea con un ejemplo real del libro y cada cifra comprobada en el texto. Si algo no está, no lo pongas.

## Lo que necesitas antes

- **Una cuenta de Claude** (vale la gratis). Cómo se crea y qué plan te sirve: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../../curso-de-claude/01-que-es-claude/). El alta y los límites del plan gratis salen con capturas en el vídeo **Claude en tu día a día 14.2: resúmenes sin inventar** (paso a paso).
- **Saber pasarle archivos a Claude**: **Curso de Claude 4: archivos, fotos y capturas (y que no se invente nada)** → [`curso-de-claude/04-archivos-fotos-y-capturas`](../../curso-de-claude/04-archivos-fotos-y-capturas/). Según la [ayuda oficial](https://support.claude.com/es/articles/8241126-cargar-archivos-en-claude) (consultada el 10 de noviembre de 2026): hasta 20 archivos por chat y, para documentos grandes, dividirlos en secciones más pequeñas. Eso es lo que hace `trocear.py`.
- **Saber por qué se acaba el plan**: un libro entero gasta mucho. El plan gratis va por horas: si se corta, sigue con la parte siguiente cuando se renueve. Lo explica **Curso de Claude 10: por qué se te acaba el plan y dónde ver lo que gastas** → [`curso-de-claude/10-por-que-se-acaba-el-plan`](../../curso-de-claude/10-por-que-se-acaba-el-plan/).
- **El libro entero, en texto.** Para practicar, un clásico de **dominio público** de [Project Gutenberg](https://www.gutenberg.org) (gratis y legal). Por ejemplo, el Quijote: entra en [gutenberg.org/ebooks/2000](https://www.gutenberg.org/ebooks/2000), pulsa **Plain Text UTF-8** y guarda la página como `libro.txt` en esta carpeta (en el navegador: botón derecho → *Guardar como*). **Bájalo a mano**: Project Gutenberg prohíbe bajar libros con programas automáticos y bloquea a quien lo hace ([sus normas](https://www.gutenberg.org/policy/robot_access.html)). Si es un libro tuyo, en PDF o en texto, también vale: pásale el archivo entero a Claude.
- **Python 3.10 o más nuevo** (gratis), solo para los dos ayudantes. Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `plantilla.md` | La plantilla fija del resumen, con sus normas. Se la pasas a Claude con el libro. |
| `trocear.py` | Corta el libro en partes de unas 30.000 palabras sin partir ningún capítulo. Cada línea lleva delante su número en el libro, para que Claude apunte la posición de cada idea. |
| `comprobar.py` | Busca en el libro cada cifra y cada cita del resumen. Te dice en qué línea está o que **no está**. |
| `ejemplo/fragmento_quijote.txt` | Dos trozos cortos del Quijote (dominio público), para probar sin bajar nada. |
| `ejemplo/notas_ejemplo.txt` | Cómo tienen que ser las notas: idea o ejemplo + su línea. |
| `ejemplo/resumen_ejemplo.txt` | Un resumen **inventado a propósito**, con una cifra y una cita falsas, para ver cómo las caza `comprobar.py`. |

## Cómo se usa

**1. Pruébalo con el ejemplo** (no necesita nada más que Python). Abre una terminal en esta carpeta:

```
python comprobar.py ejemplo/fragmento_quijote.txt ejemplo/resumen_ejemplo.txt
```

Si va bien verás esto (la cifra y la cita inventadas salen como `NO ESTÁ`):

```
OK        cifra «cincuenta años»  → línea 17
OK        cifra «treinta o cuarenta molinos»  → línea 26
NO ESTÁ   cifra «ochenta molinos»  → fuera del resumen (o búscala tú a mano)
OK        cita «no son gigantes, sino molinos de viento»  → línea 41
NO ESTÁ   cita «los gigantes nunca mienten»  → fuera del resumen (o búscala tú a mano)

5 comprobadas, 2 no están en el libro.
```

**2. Baja el libro entero** (a mano, ver *Lo que necesitas antes*) y guárdalo como `libro.txt`.

**3. Córtalo en partes:**

```
python trocear.py libro.txt
```

Con el Quijote de Project Gutenberg salen 14 partes:

```
parte_1.txt  líneas     28-3238     29052 palabras
parte_2.txt  líneas   3239-5860     26511 palabras
...
parte_14.txt  líneas  35655-37706    20119 palabras
14 partes, 386614 palabras en total, en la carpeta «partes».
```

Deja fuera la licencia de Project Gutenberg del principio y del final. Si quieres partes más pequeñas (por ejemplo, con el plan gratis), `python trocear.py libro.txt --palabras 15000`. Si tus capítulos no empiezan por «Capítulo» o «Chapter», dile cómo empiezan: `--patron "^LIBRO "`.

**4. Pídeselo a Claude.** Abre un chat nuevo (o mejor, un proyecto, ver *El plan de estudio*), pásale `plantilla.md` y escribe la frase. Luego pásale las partes **en orden**, una a una, pidiéndole que lea cada parte entera y te devuelva **solo las notas** de esa parte, con su línea (como `ejemplo/notas_ejemplo.txt`). Cuando tenga las notas de todas, que escriba el resumen con la plantilla.

**5. Comprueba el resumen.** Guarda lo que te ha escrito como `resumen.txt` y:

```
python comprobar.py libro.txt resumen.txt
```

Usa siempre el `libro.txt` original, no las partes. Todo lo que salga como `NO ESTÁ`, se lo dices a Claude: o te enseña dónde está en el libro, o fuera del resumen.

## Cómo lo compruebas

- **Cifras y citas**: `comprobar.py` te da la línea de cada una; abre el libro por esa línea y mira que dice lo que el resumen dice que dice.
- **Nombres**: búscalos tú en el libro (`Ctrl+F`). Si no están, no van.
- **Ejemplos**: coge dos ideas al azar del resumen y ve a la línea que apuntó Claude. Tiene que estar el ejemplo, no algo parecido.
- **Relleno**: si dos ideas dicen lo mismo con otras palabras, pídele otro ejemplo del libro en vez de esa.

## El plan de estudio

El mismo método vale para aprender un tema. Pídele a Claude un plan **por pasos, de lo básico a lo difícil**, y que en cada paso te diga **cuál es la fuente de verdad**: qué libro, qué capítulo o qué documentación oficial. Que al final de cada paso te ponga **unas preguntas**, para saber si lo has entendido antes de seguir. Y **si no sabe la fuente de algo, que lo diga**.

Si lo vas a usar a menudo, deja la plantilla y estas normas en un proyecto de Claude, para no repetírselas cada vez: **Curso de Claude 2: proyectos, manuales y memoria para que no se olvide de nada** → [`curso-de-claude/02-proyectos-manuales-y-memoria`](../../curso-de-claude/02-proyectos-manuales-y-memoria/).

## Los tres fallos

1. **Claude escribe el resumen de memoria, sin tener el libro.** Corrección: sin el texto completo, no se escribe. Nada de resúmenes de internet ni de fichas.
2. **Pone una cifra que no está en el libro.** Corrección: cada cifra, buscada en el texto (`comprobar.py`). Lo mismo con los nombres y las citas.
3. **Estira el resumen repitiendo ideas.** Corrección: más ejemplos reales del libro, nunca relleno.

---

Esto no es consejo financiero y aquí no se señala a nadie.
