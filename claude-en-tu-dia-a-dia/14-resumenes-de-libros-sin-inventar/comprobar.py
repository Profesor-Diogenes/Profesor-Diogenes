"""Busca en el libro cada cifra y cada cita del resumen. Si no aparece, fuera.

- Cifras: cada número (en cifra o en letra) con la palabra que lo sigue,
  por ejemplo «cincuenta años» o «treinta o cuarenta molinos».
- Citas: todo lo que el resumen pone entre comillas («...», “...” o "...").

Da igual que en el libro haya un salto de línea, una coma o una mayúscula de por medio.

Uso:
    python comprobar.py libro.txt resumen.txt
"""
import bisect
import re
import sys
from pathlib import Path

NUMEROS = (r"\d+(?:[.,]\d+)*|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|"
           r"catorce|quince|dieci\w+|veinte|veinti\w+|treinta|cuarenta|cincuenta|sesenta|setenta|"
           r"ochenta|noventa|cien|ciento|\w+cientos|\w+cientas|mil|millón|millones")
CIFRA = re.compile(rf"\b(?:{NUMEROS})\b(?:\s+(?:o|y)\s+(?:{NUMEROS})\b)?(?:\s+(?:de\s+)?[^\W\d_]+)?", re.I)
CITA = re.compile(r"«([^»]+)»|“([^”]+)”|\"([^\"]+)\"")


def palabras(texto):
    """Pasa el texto a una lista de palabras en minúscula, sin signos."""
    return re.findall(r"[^\W_]+", texto.lower())


def leer(ruta):
    try:
        return Path(ruta).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        sys.exit(f"No encuentro el archivo: {ruta}")


def main():
    if len(sys.argv) != 3:
        sys.exit("Uso: python comprobar.py libro.txt resumen.txt")
    libro = leer(sys.argv[1]).splitlines()
    resumen = leer(sys.argv[2])

    # El libro en una sola tira de palabras, sabiendo en qué línea empieza cada una
    tira, inicio, numero_linea = "", [], []
    for n, linea in enumerate(libro, 1):
        for p in palabras(linea):
            inicio.append(len(tira))
            numero_linea.append(n)
            tira += p + " "

    def buscar(frase):
        objetivo = " ".join(palabras(frase))
        if not objetivo:
            return None
        pos = (" " + tira).find(" " + objetivo + " ")
        return None if pos < 0 else numero_linea[bisect.bisect_right(inicio, pos) - 1]

    a_comprobar = [("cifra", m.group().strip()) for m in CIFRA.finditer(resumen)]
    a_comprobar += [("cita", next(g for g in m.groups() if g)) for m in CITA.finditer(resumen)]
    if not a_comprobar:
        print("El resumen no tiene cifras ni citas entre comillas que comprobar.")
        return

    fuera = 0
    for tipo, frase in a_comprobar:
        linea = buscar(frase)
        if linea:
            print(f"OK        {tipo} «{frase}»  → línea {linea}")
        else:
            fuera += 1
            print(f"NO ESTÁ   {tipo} «{frase}»  → fuera del resumen (o búscala tú a mano)")
    print(f"\n{len(a_comprobar)} comprobadas, {fuera} no están en el libro.")
    sys.exit(1 if fuera else 0)


if __name__ == "__main__":
    main()
