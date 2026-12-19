# Pasos 1 y 2 del vídeo: cada página del PDF a texto, UN archivo por página,
# ordenado en carpetas: manuales/<marca>/<modelo>/<manual>/p001.txt (+ p001.png, la página en imagen).
#
# - Si el PDF ya trae texto dentro, lo usa tal cual.
# - Si es un escaneado (una foto), lo lee con Tesseract (OCR).
# - Si una página sale casi vacía (ilegible), la repasa a más resolución.
#
# Uso:  python pasar_a_texto.py           -> pasa todos los PDF de pdfs.txt
#       python pasar_a_texto.py --otra-vez -> los vuelve a pasar aunque ya estén

import sys
from pathlib import Path

import pymupdf  # PyMuPDF

CARPETA = Path(__file__).resolve().parent
PDFS = CARPETA / "pdf"
MANUALES = CARPETA / "manuales"
LISTA = CARPETA / "pdfs.txt"
MINIMO = 80          # menos letras que esto = página ilegible
PPP_NORMAL, PPP_ALTA = 150, 400


def salir(texto):
    print("ERROR:", texto)
    sys.exit(1)


def leer_lista():
    if not LISTA.exists():
        salir("no encuentro pdfs.txt (una línea por manual: archivo ; marca ; modelo ; manual).")
    filas = []
    for n, linea in enumerate(LISTA.read_text(encoding="utf-8").splitlines(), 1):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        partes = [p.strip() for p in linea.split(";")]
        if len(partes) != 4 or not all(partes) or any(" " in p for p in partes[1:]):
            salir(f"pdfs.txt, línea {n}: tiene que ser «archivo ; marca ; modelo ; manual», sin espacios en los tres últimos.")
        filas.append(partes)
    return filas


def ocr(pagina, ppp):
    """Saca la página en imagen y se la pasa a Tesseract en español."""
    import io
    import shutil

    import pytesseract
    from PIL import Image
    windows = Path("C:/Program Files/Tesseract-OCR/tesseract.exe")   # donde lo deja el instalador de Windows
    if not shutil.which("tesseract") and windows.exists():
        pytesseract.pytesseract.tesseract_cmd = str(windows)
    foto = Image.open(io.BytesIO(pagina.get_pixmap(dpi=ppp).tobytes("png")))
    try:
        return pytesseract.image_to_string(foto, lang="spa").strip()
    except pytesseract.TesseractNotFoundError:
        salir("este PDF es un escaneado y hace falta Tesseract (el programa de OCR). "
              "Mira «Lo que necesitas antes» en el README.")
    except pytesseract.TesseractError as e:
        if "spa" in str(e):
            salir("Tesseract no tiene el idioma español (spa). Mira «Lo que necesitas antes» en el README.")
        raise


def pasar(archivo, marca, modelo, manual, otra_vez):
    pdf = PDFS / archivo
    if not pdf.exists():
        print(f"  FALTA pdf/{archivo} (¿lo has puesto en la carpeta pdf/?)")
        return 0
    destino = MANUALES / marca / modelo / manual
    if destino.exists() and any(destino.glob("p*.txt")) and not otra_vez:
        print(f"  ya está: {marca}/{modelo}/{manual} (usa --otra-vez para repetirlo)")
        return 0
    destino.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(pdf)
    for i, pagina in enumerate(doc, 1):
        texto, como = pagina.get_text().strip(), "texto del PDF"
        if len(texto) < MINIMO:                      # escaneado: OCR
            texto, como = ocr(pagina, PPP_NORMAL), f"OCR {PPP_NORMAL} ppp"
        if len(texto) < MINIMO:                      # ilegible: otra vez, a más resolución
            texto, como = ocr(pagina, PPP_ALTA), f"OCR {PPP_ALTA} ppp (repaso)"
        pagina.get_pixmap(dpi=PPP_NORMAL).save(destino / f"p{i:03d}.png")
        (destino / f"p{i:03d}.txt").write_text(f"[{manual} · página {i}]\n{texto}\n", encoding="utf-8")
        aviso = "   <- REVÍSALA: casi no tiene texto" if len(texto) < MINIMO else ""
        print(f"  {marca}/{modelo}/{manual}/p{i:03d}.txt  {len(texto):5d} letras  ({como}){aviso}")
    return len(doc)


def main():
    otra_vez = "--otra-vez" in sys.argv
    total = 0
    for archivo, marca, modelo, manual in leer_lista():
        total += pasar(archivo, marca, modelo, manual, otra_vez)
    print(f"Hecho: {total} páginas pasadas a texto en manuales/")


if __name__ == "__main__":
    main()
