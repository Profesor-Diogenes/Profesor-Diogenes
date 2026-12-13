"""Revisa el guion antes de pasarlo a la voz.

- El gancho, de treinta segundos como mucho (a unas 2,5 palabras por segundo).
- Las cifras, en letra: la voz las lee mal y la transcripción las escribe distinto.
- Las siglas, como suenan.
- Todo de tú: si aparece «usted», avisa.

Uso:
    python revisa_guion.py carpeta_del_guion      (dentro: gancho.txt y cuerpo.txt)
"""
import re
import sys
from pathlib import Path

PALABRAS_POR_SEGUNDO = 2.5
MAX_GANCHO = 30  # segundos


def main():
    if len(sys.argv) != 2:
        sys.exit("Uso: python revisa_guion.py carpeta_del_guion")
    carpeta = Path(sys.argv[1])
    textos = {}
    for nombre in ("gancho", "cuerpo"):
        ruta = carpeta / f"{nombre}.txt"
        if not ruta.exists():
            sys.exit(f"Falta {ruta}: el guion va en dos piezas, gancho.txt y cuerpo.txt")
        textos[nombre] = ruta.read_text(encoding="utf-8")

    fallos = 0
    n = len(textos["gancho"].split())
    seg = n / PALABRAS_POR_SEGUNDO
    if seg <= MAX_GANCHO:
        print(f"gancho: {n} palabras ≈ {seg:.0f} s  OK")
    else:
        print(f"gancho: {n} palabras ≈ {seg:.0f} s  DEMASIADO LARGO (máximo {MAX_GANCHO} s)")
        fallos += 1

    for nombre, texto in textos.items():
        for i, linea in enumerate(texto.splitlines(), 1):
            for c in re.findall(r"\d+(?:[.,]\d+)*", linea):
                print(f"{nombre}, línea {i}: cifra en número «{c}» → escríbela en letra")
                fallos += 1
            for s in re.findall(r"\b[A-ZÁÉÍÓÚÑ]{2,}\b", linea):
                print(f"{nombre}, línea {i}: sigla «{s}» → escríbela como suena")
                fallos += 1
            if re.search(r"\busted(es)?\b", linea, re.I):
                print(f"{nombre}, línea {i}: hay «usted» → todo va de tú")
                fallos += 1

    print("guion listo para la voz" if not fallos else f"{fallos} cosas que arreglar")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
