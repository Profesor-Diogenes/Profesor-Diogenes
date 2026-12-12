"""Corta un libro en partes para que Claude lo lea entero, de principio a fin.

- Nunca parte un capítulo por la mitad (si encuentra capítulos).
- Cada línea lleva delante su número de línea en el libro: así Claude puede
  apuntar la posición exacta de cada idea y de cada ejemplo.
- Si el libro viene de Project Gutenberg, deja fuera la licencia del principio y del final.

Uso:
    python trocear.py libro.txt
    python trocear.py libro.txt --palabras 20000      (partes más pequeñas)
    python trocear.py libro.txt --patron "^LIBRO "     (si tus capítulos se llaman de otra forma)
"""
import argparse
import re
import sys
from pathlib import Path

PATRON_CAPITULO = r"^\s*(cap[ií]tulo|chapter)\b"


def leer(ruta):
    try:
        return Path(ruta).read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        sys.exit(f"No encuentro el libro: {ruta}")
    except UnicodeDecodeError:
        sys.exit("El libro no está en UTF-8. En Project Gutenberg baja el formato «Plain Text UTF-8».")


def limites_del_texto(lineas):
    """Devuelve (primera, última) línea útil (índices desde 0), sin la licencia de Gutenberg."""
    ini, fin = 0, len(lineas)
    for i, l in enumerate(lineas):
        if l.startswith("*** START OF"):
            ini = i + 1
        elif l.startswith("*** END OF"):
            fin = i
            break
    return ini, fin


def bloques(lineas, ini, fin, patron):
    """Trozos que no se pueden partir: capítulos si los hay; si no, párrafos."""
    caps = [i for i in range(ini, fin) if re.match(patron, lineas[i], re.I)]
    if caps:
        cortes = caps
        if caps[0] > ini:  # lo que va antes del primer capítulo (prólogo, dedicatoria...)
            cortes = [ini] + caps
    else:
        cortes = [ini] + [i + 1 for i in range(ini, fin - 1)
                          if not lineas[i].strip() and lineas[i + 1].strip()]
    cortes = sorted(set(cortes))
    return [(a, b) for a, b in zip(cortes, cortes[1:] + [fin])], bool(caps)


def main():
    p = argparse.ArgumentParser(description="Corta un libro en partes numeradas por línea.")
    p.add_argument("libro", help="el libro entero, en texto (.txt, UTF-8)")
    p.add_argument("--palabras", type=int, default=30000, help="tamaño aproximado de cada parte (30000)")
    p.add_argument("--patron", default=PATRON_CAPITULO, help="cómo empieza la línea de cada capítulo")
    p.add_argument("--carpeta", default="partes", help="dónde dejar las partes (partes)")
    a = p.parse_args()

    lineas = leer(a.libro)
    ini, fin = limites_del_texto(lineas)
    trozos, hay_capitulos = bloques(lineas, ini, fin, a.patron)
    if not hay_capitulos:
        print("No he encontrado capítulos: corto por párrafos.")

    # Junta bloques hasta llegar al tamaño de parte
    partes, actual, palabras = [], [], 0
    for a_, b_ in trozos:
        n = sum(len(lineas[i].split()) for i in range(a_, b_))
        if actual and palabras + n > a.palabras:
            partes.append(actual)
            actual, palabras = [], 0
        actual.append((a_, b_))
        palabras += n
    if actual:
        partes.append(actual)

    carpeta = Path(a.carpeta)
    carpeta.mkdir(exist_ok=True)
    for viejo in carpeta.glob("parte_*.txt"):
        viejo.unlink()
    total = 0
    for n, parte in enumerate(partes, 1):
        desde, hasta = parte[0][0], parte[-1][1]
        cuerpo = [f"{i + 1}| {lineas[i]}" for i in range(desde, hasta)]
        cabecera = (f"### {Path(a.libro).name} · parte {n} de {len(partes)} · "
                    f"líneas {desde + 1}-{hasta} (cada línea empieza por su número en el libro)")
        (carpeta / f"parte_{n}.txt").write_text(cabecera + "\n" + "\n".join(cuerpo) + "\n", encoding="utf-8")
        pal = sum(len(lineas[i].split()) for i in range(desde, hasta))
        total += pal
        print(f"parte_{n}.txt  líneas {desde + 1:>6}-{hasta:<6} {pal:>7} palabras")
    print(f"{len(partes)} partes, {total} palabras en total, en la carpeta «{carpeta}».")


if __name__ == "__main__":
    main()
