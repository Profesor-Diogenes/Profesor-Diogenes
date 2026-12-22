"""Captura en tamaño de móvil, TAPANDO lo privado con un rectángulo negro
en el mismo momento de hacer la foto (nunca después).

Uso:
  python foto.py                      -> foto de la web de prácticas
  python foto.py ejemplo_privado.html -> foto de la página de ejemplo con una clave FALSA, tapada
  python foto.py https://otra.web     -> foto de otra dirección

Lo que se tapa son los elementos de la lista TAPAR. Pon ahí lo que en tu página sea privado.
"""
import sys
from pathlib import Path

from playwright.sync_api import Error as ErrorPlaywright
from playwright.sync_api import sync_playwright

DESTINO = sys.argv[1] if len(sys.argv) > 1 else "https://quotes.toscrape.com/js/"
FOTO = "captura.png"
MOVIL = {"width": 390, "height": 844}   # tamaño de la pantalla de un teléfono

# LO QUE SE TAPA: cualquier cosa privada (claves, nombres, números de cuenta...).
TAPAR = ["#clave", ".privado"]

if Path(DESTINO).exists():                       # un archivo de tu ordenador
    DESTINO = Path(DESTINO).resolve().as_uri()

try:
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        try:
            pagina = navegador.new_page(viewport=MOVIL, device_scale_factor=2)
            pagina.goto(DESTINO, timeout=20000)
            pagina.wait_for_load_state("networkidle")
            tapados = sum(pagina.locator(s).count() for s in TAPAR)
            pagina.screenshot(path=FOTO, mask=[pagina.locator(s) for s in TAPAR], mask_color="#000000")
        finally:
            navegador.close()
except ErrorPlaywright as e:
    if "Executable doesn't exist" in str(e):
        sys.exit("Falta el navegador de Playwright. Ejecuta una vez:  playwright install chromium")
    sys.exit(f"No he podido hacer la foto: {str(e).splitlines()[0]}")

print(f"Foto guardada en {FOTO} ({MOVIL['width']}x{MOVIL['height']}, tamaño de móvil). "
      f"Elementos tapados: {tapados}.")
print("Ábrela y compruébalo con tus ojos antes de enseñarla a nadie.")
