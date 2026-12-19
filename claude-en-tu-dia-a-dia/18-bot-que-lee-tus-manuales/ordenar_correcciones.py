# Paso 6 del vídeo: las correcciones del equipo (lo que se apunta al pulsar «No es»)
# se guardan aparte, en correcciones.jsonl. Dos veces al día, Claude las ordena
# en correcciones_ordenadas.md: juntas por marca y modelo, sin repetidas.
# Ni el bot ni Claude miran un manual sin leer antes esas correcciones.
#
# Uso:  python ordenar_correcciones.py     (prográmalo dos veces al día; ver README)

import sys
from pathlib import Path

import claude_manuales
from buscar import CORRECCIONES

CARPETA = Path(__file__).resolve().parent
SALIDA = CARPETA / "correcciones_ordenadas.md"

PETICION = """Abajo van las correcciones que ha apuntado el equipo, una por línea (JSON):
la pregunta que hicieron, lo que de verdad buscaban y cuándo.
Ordénalas en Markdown: un apartado por marca y modelo, una línea por corrección
(«pregunta» -> lo que buscaban). Junta las repetidas. Si dos se contradicen, deja las dos y márcalo.
No añadas nada que no esté en las correcciones. Solo el Markdown, sin explicaciones.

CORRECCIONES:
"""


def main():
    if not CORRECCIONES.exists() or not CORRECCIONES.read_text(encoding="utf-8").strip():
        print("Todavía no hay correcciones: nada que ordenar.")
        return
    lineas = CORRECCIONES.read_text(encoding="utf-8").strip()
    try:
        texto = claude_manuales.texto_simple(PETICION + lineas)
    except claude_manuales.ErrorClaude as e:
        sys.exit(f"ERROR: {e}  (no toco correcciones_ordenadas.md)")
    if not texto:
        sys.exit("ERROR: Claude no ha devuelto nada (no toco correcciones_ordenadas.md)")
    SALIDA.write_text(texto + "\n", encoding="utf-8")
    print(f"Ordenadas {len(lineas.splitlines())} correcciones en {SALIDA.name}")


if __name__ == "__main__":
    main()
