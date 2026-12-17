# Claude en tu día a día 16: tu correo resumido cada mañana y sin repetir lo de ayer

▶️ Vídeo: (enlace en la descripción del canal)

## Qué hace

Cada mañana, Claude lee en tu Gmail **solo los boletines de un tema** (aquí, inteligencia artificial), te da un **informe corto** con lo nuevo, **busca la fuente primaria** de cada noticia y te dice si es verdad y si te sirve. Y **no te repite lo de ayer**: lleva un **registro** con el último correo que leyó, los correos ya resumidos y las noticias ya contadas.

No hay programa que instalar: se hace en la aplicación de Claude con el conector oficial de Gmail. En esta carpeta tienes las instrucciones para el proyecto y cómo es el registro.

## La frase para Claude

> Lee en mi Gmail solo los boletines sobre inteligencia artificial que han llegado desde la fecha de mi registro. No repitas noticias ya apuntadas. Busca la fuente primaria de cada una y dime si es verdad. Luego actualiza el registro.

## Lo que necesitas antes

- **Una cuenta de Claude** (vale la gratis; según la [ayuda oficial](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors), consultada el 10 de noviembre de 2026, los conectores de Google están para todos los usuarios). Cómo se crea y qué plan te sirve: **Curso de Claude 1: qué es Claude y cuál te sirve (desde cero)** → [`curso-de-claude/01-que-es-claude`](../../curso-de-claude/01-que-es-claude/).
- **Una cuenta de Google** con Gmail, y **el conector oficial de Gmail encendido** (das permiso con tu cuenta de Google). Lo enseña **Curso de Claude 6: conecta tu Gmail para que te resuma y te escriba los correos** → [`curso-de-claude/06-conecta-tu-gmail`](../../curso-de-claude/06-conecta-tu-gmail/), y cómo se enciende un conector, **Curso de Claude 5: qué son los conectores y cómo usarlos sin meter la pata** → [`curso-de-claude/05-que-son-los-conectores`](../../curso-de-claude/05-que-son-los-conectores/). El alta, el permiso y los límites salen con capturas en el vídeo **Claude en tu día a día 16.2: tus boletines sin repetir** (paso a paso). Si es una cuenta del trabajo (planes Team o Enterprise), el administrador tiene que activar el conector antes.
- **Un proyecto de Claude**, para dejar las instrucciones y el registro y no repetírselo cada día: **Curso de Claude 2: proyectos, manuales y memoria para que no se olvide de nada** → [`curso-de-claude/02-proyectos-manuales-y-memoria`](../../curso-de-claude/02-proyectos-manuales-y-memoria/).
- **Saber qué gasta tu plan**: leer muchos correos y buscar fuentes en internet gasta. Lo explica **Curso de Claude 10: por qué se te acaba el plan y dónde ver lo que gastas** → [`curso-de-claude/10-por-que-se-acaba-el-plan`](../../curso-de-claude/10-por-que-se-acaba-el-plan/).

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `instrucciones_proyecto.md` | Las normas para pegar en las instrucciones del proyecto: leer y no mandar, un solo tema, el registro, la misma noticia en varios boletines, la fuente primaria y el informe corto. |
| `registro_ejemplo.md` | Cómo es el registro: remitentes del tema, último correo leído (fecha y hora), correos ya resumidos y noticias ya contadas. **Inventado**, como ejemplo. |
| `informe_ejemplo.md` | Cómo es el informe que te entrega: la noticia, de dónde sale, si es verdad y si te sirve. **Inventado**, como ejemplo. |

## Cómo se usa

**1. Conecta el correo.** En la aplicación de Claude, en un chat: botón del más → *Conectores* → enciende **Gmail** y da permiso con tu cuenta de Google (Curso de Claude 6). Google te dirá que la aplicación puede enviar correos: según la ayuda oficial, Claude te pide permiso antes de enviar, responder o reenviar. Aun así, **díselo desde la primera frase: leer, no mandar** (ya va en las instrucciones).

**2. Crea un proyecto** (por ejemplo, «Boletines de IA») y pega en sus instrucciones el texto de `instrucciones_proyecto.md`. Cámbialo a tu tema si no es inteligencia artificial.

**3. La primera vez**, abre un chat dentro del proyecto **sin registro** y escribe la frase. Como no hay registro, mira solo los **últimos diez días**. Antes del informe te escribe el registro entero (como `registro_ejemplo.md`). En la lista de remitentes, apunta tú los de tus boletines.

**4. Guarda el registro.** Copia el registro que te ha escrito en un archivo `registro.md` y súbelo a los archivos del proyecto. Si ya había uno, **bórralo y sube el nuevo**: en el proyecto solo tiene que haber un registro, el de hoy.

**5. Las siguientes mañanas**, chat nuevo en el proyecto y la misma frase. Ahora busca desde la fecha del registro, descarta lo de antes de esa hora exacta y los correos ya apuntados, y no cuenta las noticias que ya están en la lista aunque lleguen con otro titular. Te da el registro nuevo y luego el informe (como `informe_ejemplo.md`). Vuelve al paso 4.

**6. Lo que salga del informe, después.** Si de una noticia sale un vídeo o una publicación, eso viene cuando tú digas que sí, en otro chat.

## Cómo lo compruebas

- **Que no repite**: pásale la frase dos veces seguidas el mismo día (con el registro nuevo). La segunda vez tiene que decirte que no hay nada nuevo.
- **La misma noticia en tres boletines**: busca una novedad gorda que te haya llegado en varios correos. En el informe tiene que salir **una vez**, y en el registro, los varios correos.
- **La fuente primaria**: abre el enlace de dos noticias del informe. Tiene que ser el anuncio oficial o el artículo original, no otro boletín.
- **Solo el tema**: ninguna factura ni oferta en el informe.

## Los tres fallos

1. **Claude te cuenta otra vez una noticia que ya te contó, porque llegó en otro correo.** Corrección: registro de **noticias**, no solo de correos.
2. **Se fía del boletín y repite un titular inflado.** Corrección: la fuente primaria siempre, y que te diga si no la encuentra.
3. **Se olvida de actualizar el registro, y mañana te lo vuelve a contar todo.** Corrección: que lo actualice **antes** de darte el informe (y tú, guárdalo en el proyecto).

---

Esto no es consejo financiero y aquí no se señala a nadie.
