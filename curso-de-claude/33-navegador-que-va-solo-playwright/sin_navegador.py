"""El problema: esta web rellena las frases DESPUÉS de cargar, con un programa dentro
de la página. Pedida de la forma sencilla (sin navegador), llega vacía.

Uso:  python sin_navegador.py
"""
import sys

import requests
from bs4 import BeautifulSoup

WEB = "https://quotes.toscrape.com/js/"

try:
    r = requests.get(WEB, timeout=20)
except requests.RequestException as e:
    sys.exit(f"No puedo conectar con {WEB}: {e}")
frases = BeautifulSoup(r.text, "html.parser").select("div.quote")
print(f"Sin navegador -> código {r.status_code}, frases encontradas: {len(frases)}")
if r.status_code == 200 and not frases:
    print("La página ha llegado vacía: la rellena el navegador después. Prueba con: python navegador.py")
