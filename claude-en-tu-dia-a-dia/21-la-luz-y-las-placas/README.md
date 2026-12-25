# Claude en tu día a día 21: lo que te cuesta la luz y si las placas te pagan lo que toca

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Si ya bajas tus movimientos del banco (los de [Día a día 2](../02-banco-en-solo-lectura/) y [3](../03-movimientos-cada-manana/)), los recibos de la luz ya están ahí. `luz.py` lee **primero tu archivo de energía** (placas, compañías y reglas), busca los recibos de **todas** las compañías que has tenido, **tapa los números de cuenta**, **suma por meses** con **pagos y cobros aparte**, **avisa de los meses que faltan** antes de sacar medias, compara antes y después de las placas, y te dice **qué datos de las placas te faltan**. Si con placas la factura apenas baja, te avisa: ¿te están aplicando los excedentes?

Sin claves, sin internet y sin Claude: tus movimientos no salen de tu ordenador. Lo que te enseña es lo que luego le das a Claude para que opine con datos. Viene con **movimientos inventados** de dos compañías inventadas. Lo tienes también en corto y en vertical: el vídeo **Claude en tu día a día 21.2: tu luz y tus placas, al céntimo** (paso a paso).

## La frase para Claude

> Busca en mis movimientos del banco los recibos de la luz de todas mis compañías. Suma por meses, separa pagos y cobros, y avísame de los meses que faltan. Lee antes mi archivo de energía y dime qué datos de las placas te faltan.

## Lo que necesitas antes

- **Python 3.10 o más nuevo** (gratis). Entra en [python.org/downloads](https://www.python.org/downloads/), baja la última versión e instálala. En Windows, **marca la casilla *Add python.exe to PATH*** antes de pulsar *Install*. Para comprobarlo, abre una terminal y escribe `python --version` (en Mac y Linux, `python3 --version`): tiene que salir 3.10 o un número mayor.
- **Tus movimientos del banco en CSV**: los baja **Claude en tu día a día 2: conectar Claude a tu banco en solo lectura** → [`claude-en-tu-dia-a-dia/02-banco-en-solo-lectura`](../02-banco-en-solo-lectura/) (y los ordena **Claude en tu día a día 3: que Claude te lea los movimientos del banco cada mañana** → [`claude-en-tu-dia-a-dia/03-movimientos-cada-manana`](../03-movimientos-cada-manana/)). Vale también el archivo que te deja descargar la web de tu banco, si tiene columnas `fecha`, `concepto` e `importe`. Para probar no hace falta: viene uno inventado.
- **Una cuenta de Claude** (vale la gratis), para la frase, el archivo de energía y las ofertas: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../../curso-de-claude/01-que-es-claude/). El alta y los límites del plan gratis salen en el vídeo 21.2.
- **Un sitio donde Claude lea siempre tu archivo de energía**: un proyecto con sus instrucciones, como explica **Curso de Claude 2: proyectos, manuales y memoria para que no se olvide de nada** → [`curso-de-claude/02-proyectos-manuales-y-memoria`](../../curso-de-claude/02-proyectos-manuales-y-memoria/) (y [Día a día 26](../26-proyectos-y-memoria/)).
- **Los datos de tus placas** (los que el banco no sabe): la potencia, lo que producen en un año, el precio al que te compensan los excedentes y una factura limpia con ellos aplicados. Salen de la app o el contrato de la instalación y de tus facturas. El programa te dice cuáles te faltan.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `luz.py` | Lee el archivo de energía y los movimientos, y te da los recibos por mes, los huecos, las medias y lo que falta. |
| `energia_ejemplo.md` | Un archivo de energía de **ejemplo**: cópialo como `energia.md` y pon lo tuyo. Es el mismo que le das a Claude. |
| `movimientos_ejemplo.csv` | Movimientos **inventados**: dos compañías (cambio en septiembre de 2025), un mes con dos recibos, un mes que falta, dos cobros y movimientos que no son de la luz. |

## Cómo se usa

**1. No hace falta instalar nada**: solo Python.

**2. Pruébalo con los datos de ejemplo**, abriendo una terminal en esta carpeta:

```
python luz.py --ejemplo
```

(En Mac y Linux, `python3`.) Si va bien verás (recortado):

```
Leído antes: energia_ejemplo.md
  placas desde: 2025-10 · compañías: ELECTRICA EJEMPLO SA, ENERGIA DEMO SL
  regla: No se contratan servicios solo para conseguir un descuento.

== Recibos encontrados: 26 (de movimientos_ejemplo.csv)
  ELECTRICA EJEMPLO SA      11 movimientos
  ENERGIA DEMO SL           15 movimientos
  cuenta: ES00 **** **** 5566

== Por mes        pagos    cobros
  2025-09     75.53     18.40
  ...
  2026-01     78.23      0.00   <- 2 recibos
  2026-02      FALTA             <- hueco, fuera de las medias
  2026-03     59.12      9.75

OJO: faltan 1 mes(es): 2026-02. Las medias de abajo NO los cuentan. Busca ese recibo en la web de tu compañía.

== Media antes de placas:   71.15 €/mes (11 meses)
== Media con placas:        63.36 €/mes (12 meses)  -11 %

AVISO: con placas apenas baja. ¿Te aplican los excedentes? Míralo en cada factura: tiene que salir una línea de compensación de excedentes.
== Verano (jul-ago): 92.88 €/mes; el resto del año, 61.65 €/mes

Datos de las placas que te faltan (no salen del banco):
  - lo que producen en un año (kWh)
  - el precio al que te compensan los excedentes (€/kWh)
  - un recibo limpio, con los excedentes ya aplicados
```

Fíjate: la *TIENDA ELECTRICA DEL BARRIO* no sale (busca el nombre entero de la compañía), y si buscaras solo la compañía de ahora perderías 11 meses.

**3. Tu archivo de energía.** Copia `energia_ejemplo.md` como `energia.md` y pon lo tuyo: desde cuándo tienes placas, **todas** las compañías que has tenido escritas **como salen en tu banco**, lo pendiente y tus reglas. Lo que no sepas, con `?`.

**4. Con tus movimientos:**

```
python luz.py
```

Por defecto lee el archivo del capítulo 2 (`../02-banco-en-solo-lectura/datos/movimientos.csv`). Si lo tienes en otro sitio: `python luz.py ruta/a/tus_movimientos.csv`. Si alguna compañía sale con `0 movimientos   <- ¡ninguno!`, mira cómo la escribe tu banco y cópiala igual.

**5. Pásaselo a Claude.** Ponle el archivo de energía en las instrucciones del proyecto (o súbeselo) y dile la frase de arriba con la salida del programa o el CSV. Antes de opinar tiene que haber leído el archivo de energía: que te lo diga.

**6. Las ofertas, con lupa.** Cuando te llegue una oferta con descuentos, pásasela a Claude junto con tus consumos reales (la salida de `luz.py`) y pídele que busque la letra pequeña: topes, permanencias, si el descuento es dinero o saldo para gastar después, y si te obliga a cambiar el contrato de las placas. Y que mire tus reglas del archivo de energía. Las reglas del autoconsumo en España están en el Real Decreto 244/2019 ([boe.es](https://www.boe.es/buscar/act.php?id=BOE-A-2019-5089)).

## Cómo lo compruebas

- Coge dos o tres meses al azar y compáralos con las facturas de tu compañía: el importe del mes tiene que cuadrar al céntimo (si un mes tiene dos recibos, la suma de los dos).
- Los meses con `FALTA`: búscalos en la web de la compañía antes de fiarte de ninguna media.
- Con placas y excedentes: abre una factura y busca la línea del descuento por compensación. Si no aparece nunca, algo falla: reclama a tu compañía.

## Los tres fallos

1. **Claude te contesta como si no tuvieras placas**, aunque se lo dijiste otro día. Corrección: el archivo de energía (`energia.md`), y que lo lea primero (el programa empieza por ahí y te lo dice: `Leído antes`).
2. **Saca la media con meses que faltan**, y el número sale mal. Corrección: que avise de los huecos antes de sacar medias, y que no los cuente.
3. **Da la factura por buena.** Corrección: que busque los excedentes en cada recibo, y que avise si no aparecen (el `AVISO` cuando con placas apenas baja).

---

Esto no es consejo financiero y aquí no se señala a nadie.
