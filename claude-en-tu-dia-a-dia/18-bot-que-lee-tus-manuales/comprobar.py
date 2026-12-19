# Paso 7 del vídeo: cómo lo compruebas. Hazle preguntas de las que ya sabes la respuesta y la página.
# Si contesta bien pero cita OTRA página, está MAL. Y lo que no está en ningún manual: «no lo encuentro».
#
# Uso:  python comprobar.py            -> la búsqueda normal (gratis)
#       python comprobar.py --claude   -> las mismas preguntas, contestadas por Claude (gasta)

import sys
from pathlib import Path

from buscar import buscar, cita

CARPETA = Path(__file__).resolve().parent


def preguntas():
    for linea in (CARPETA / "preguntas_prueba.txt").read_text(encoding="utf-8").splitlines():
        if linea.strip() and not linea.startswith("#") and "|" in linea:
            q, bien = (x.strip() for x in linea.split("|", 1))
            yield q, None if bien == "NO_ESTA" else bien


def main():
    con_claude = "--claude" in sys.argv
    if con_claude:
        import claude_manuales
    bien_total = mal_total = 0
    for q, bien in preguntas():
        if con_claude:
            try:
                _, pagina = claude_manuales.preguntar(q)
            except claude_manuales.ErrorClaude as e:
                sys.exit(f"ERROR: {e}")
        else:
            res = buscar(q)
            pagina = res[0] if res else None
        sale = cita(pagina) if pagina else None
        ok = sale == bien
        bien_total += ok
        mal_total += not ok
        print(f"{'BIEN' if ok else 'MAL '}  «{q}»\n      -> {sale or 'no lo encuentro'}"
              + ("" if ok else f"   (tenía que ser: {bien or 'no lo encuentro'})"))
    print(f"\n{bien_total} bien, {mal_total} mal")
    sys.exit(1 if mal_total else 0)


if __name__ == "__main__":
    main()
