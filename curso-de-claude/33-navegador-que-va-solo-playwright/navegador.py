"""Un navegador que va solo: abre la página sin ventana, espera a que se rellene,
lee las frases y las guarda en un archivo que abres con Excel.

Uso:
  python navegador.py            -> navegador nuevo y limpio cada vez
  python navegador.py --perfil   -> guarda el perfil (sesiones, cookies) en la carpeta
                                    perfil_navegador/ para no empezar de cero cada vez.
                                    ESA CARPETA ES UNA LLAVE: no se comparte ni se sube.
"""
import csv
import sys

from playwright.sync_api import Error as ErrorPlaywright
from playwright.sync_api import sync_playwright

WEB = "https://quotes.toscrape.com/js/"
ARCHIVO = "frases_js.csv"
PERFIL = "perfil_navegador"
ESPERA_MAX = 20                 # segundos como mucho esperando a que salgan los datos

# DÓNDE BUSCA (si la web cambia su diseño, es lo que hay que ajustar)
CADA_ELEMENTO = "div.quote"
TEXTO = "span.text"
AUTOR = "small.author"


def leer(pagina):
    pagina.goto(WEB, timeout=ESPERA_MAX * 1000)
    # Espera a que la página se rellene: hasta que aparece la primera frase.
    pagina.wait_for_selector(CADA_ELEMENTO, timeout=ESPERA_MAX * 1000)
    filas = []
    for elemento in pagina.locator(CADA_ELEMENTO).all():
        filas.append({"frase": elemento.locator(TEXTO).inner_text().strip(),
                      "autor": elemento.locator(AUTOR).inner_text().strip()})
    return filas


def main(con_perfil):
    try:
        with sync_playwright() as p:
            if con_perfil:
                navegador = p.chromium.launch_persistent_context(PERFIL, headless=True)
                print(f"Usando el perfil guardado en {PERFIL}/ (no lo compartas ni lo subas).")
            else:
                navegador = p.chromium.launch(headless=True)     # headless = sin ventana
            try:
                filas = leer(navegador.new_page())
            finally:
                navegador.close()
    except ErrorPlaywright as e:
        if "Executable doesn't exist" in str(e):
            sys.exit("Falta el navegador de Playwright. Ejecuta una vez:  playwright install chromium")
        sys.exit(f"No he podido leer la página ({e.__class__.__name__}). ¿Hay internet? ¿Ha cambiado la web? "
                 f"Detalle: {str(e).splitlines()[0]}")

    print(f"Con navegador -> frases encontradas: {len(filas)}")
    for i, x in enumerate(filas[:5], 1):
        print(f"  {i}. {x['autor']}: {x['frase'][:60]}")
    with open(ARCHIVO, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["frase", "autor"], delimiter=";")
        w.writeheader()
        w.writerows(filas)
    print(f"Guardadas en {ARCHIVO} (ábrelo con Excel).")


if __name__ == "__main__":
    main("--perfil" in sys.argv[1:])
