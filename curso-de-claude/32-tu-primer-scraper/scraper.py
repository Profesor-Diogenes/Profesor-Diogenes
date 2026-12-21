"""Tu primer scraper: copia las frases célebres (y su autor) de la web de prácticas
quotes.toscrape.com y las guarda en un archivo que abres con Excel.

Uso:
  python scraper.py        -> lee solo la primera página (10 frases)
  python scraper.py 4      -> lee las páginas 1 a 4, esperando 3 segundos entre una y otra

Antes de empezar mira el robots.txt de la web y, si no le deja, no lee nada.
"""
import csv
import sys
import time
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

WEB = "https://quotes.toscrape.com/"
ESPERA = 3                      # segundos entre página y página: no machacar la web
ARCHIVO = "frases.csv"
CABECERAS = {"User-Agent": "mi-primer-scraper (practicas del curso)"}

# DÓNDE BUSCA. Si un día la web cambia su diseño y salen 0 frases, lo que hay que
# ajustar son estas cuatro líneas (pídeselo a Claude: que mire la página otra vez).
CADA_ELEMENTO = "div.quote"     # cada frase con sus cosas
TEXTO = "span.text"             # la frase
AUTOR = "small.author"          # el autor
SIGUIENTE = "li.next a"         # el botón de "Next" para pasar de página


def se_puede_leer(url):
    """Lee el robots.txt de la web. Si no tiene (error 404), se puede leer."""
    robots = urljoin(url, "/robots.txt")
    try:
        r = requests.get(robots, headers=CABECERAS, timeout=15)
    except requests.RequestException as e:
        sys.exit(f"No puedo conectar con {robots}: {e}")
    if r.status_code >= 400:
        print(f"robots.txt: no tiene ({r.status_code}). No pone límites a los programas.")
        return True
    reglas = RobotFileParser()
    reglas.parse(r.text.splitlines())
    permitido = reglas.can_fetch(CABECERAS["User-Agent"], url)
    print("robots.txt: se puede leer." if permitido else "robots.txt: esta web NO quiere programas aquí.")
    return permitido


def pedir(url):
    try:
        r = requests.get(url, headers=CABECERAS, timeout=15)
    except requests.RequestException as e:
        sys.exit(f"No puedo conectar con {url}: {e}")
    print(f"Pido {url} -> código {r.status_code}" + (" (todo correcto)" if r.status_code == 200 else ""))
    return r


def sacar(html):
    """Busca cada frase en la página. Devuelve las filas y la dirección de la página siguiente."""
    sopa = BeautifulSoup(html, "html.parser")
    filas = []
    for elemento in sopa.select(CADA_ELEMENTO):
        texto = elemento.select_one(TEXTO)
        autor = elemento.select_one(AUTOR)
        if texto and autor:
            filas.append({"frase": texto.get_text(strip=True), "autor": autor.get_text(strip=True)})
    siguiente = sopa.select_one(SIGUIENTE)
    return filas, (siguiente.get("href") if siguiente else None)


def guardar(filas):
    # Separador ";" y codificación utf-8-sig: así Excel en español lo abre bien, con tildes.
    with open(ARCHIVO, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["frase", "autor"], delimiter=";")
        w.writeheader()
        w.writerows(filas)


def main(paginas):
    if not se_puede_leer(WEB):
        sys.exit("Paro aquí: la web no lo permite.")
    todas, url = [], WEB
    for n in range(1, paginas + 1):
        r = pedir(url)
        if r.status_code != 200:
            print(f"La página {n} no ha contestado bien ({r.status_code}). Me quedo con lo que llevo.")
            break
        filas, siguiente = sacar(r.text)
        print(f"  Página {n}: {len(filas)} frases")
        if not filas:
            sys.exit("No encuentro ninguna frase. Si la página carga bien en tu navegador, la web ha cambiado "
                     "su diseño: pídele a Claude que la mire otra vez y ajuste dónde busca (DÓNDE BUSCA, "
                     "al principio de scraper.py).")
        todas += filas
        if n == 1:
            print("\nLas cinco primeras filas (compruébalas a mano en la web):")
            for i, x in enumerate(todas[:5], 1):
                print(f"  {i}. {x['autor']}: {x['frase'][:60]}")
            print()
        if not siguiente or n == paginas:
            break
        url = urljoin(url, siguiente)
        time.sleep(ESPERA)          # espera entre páginas, como haría una persona
    guardar(todas)
    print(f"Total: {len(todas)} frases guardadas en {ARCHIVO} (ábrelo con Excel).")


if __name__ == "__main__":
    try:
        paginas = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    except ValueError:
        sys.exit("Pon el número de páginas, por ejemplo: python scraper.py 4")
    main(max(1, paginas))
