"""Cuándo avisar: dos ejemplos que avisan POCO (solo cuando hay que moverse).

  python cuando.py trabajo python trabajo_ejemplo.py
      Ejecuta ese trabajo y, cuando termina, te avisa: si fue bien o falló y cuánto tardó.

  python cuando.py linea numero.txt 100 [segundos]
      Mira cada X segundos (60 si no dices nada) el número que hay en numero.txt
      y te avisa SOLO cuando cruza la línea (100), no cada vez que lo mira.
      Ctrl+C para pararlo.
"""
import subprocess
import sys
import time
from pathlib import Path

from aviso import avisar


def cuando_acabe(orden):
    inicio = time.time()
    print("Ejecutando:", " ".join(orden), flush=True)
    fin = subprocess.run(orden)
    minutos = (time.time() - inicio) / 60
    estado = "✅ Ha terminado bien" if fin.returncode == 0 else f"❌ Ha fallado (código {fin.returncode})"
    avisar(f"{estado}: {' '.join(orden)}\nTardó {minutos:.1f} min.")
    print("Avisado.")


def leer_numero(archivo):
    try:
        return float(Path(archivo).read_text(encoding="utf-8").strip().replace(",", "."))
    except (OSError, ValueError):
        return None  # si no se puede leer, no avisa: lo intenta en la siguiente vuelta


def cuando_cruce(archivo, linea, cada=60):
    print(f"Vigilando {archivo}: aviso cuando cruce {linea}. Ctrl+C para parar.")
    lado = None  # "arriba" o "abajo"
    while True:
        n = leer_numero(archivo)
        if n is not None:
            ahora = "arriba" if n >= linea else "abajo"
            if lado is not None and ahora != lado:
                flecha = "⬆️ ha subido por encima de" if ahora == "arriba" else "⬇️ ha bajado por debajo de"
                avisar(f"{flecha} {linea:g}: ahora vale {n:g} ({archivo})")
                print("Avisado:", n)
            lado = ahora
        time.sleep(cada)


if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if len(a) >= 2 and a[0] == "trabajo":
            cuando_acabe(a[1:])
        elif len(a) in (3, 4) and a[0] == "linea":
            cuando_cruce(a[1], float(a[2]), float(a[3]) if len(a) == 4 else 60)
        else:
            print(__doc__)
    except KeyboardInterrupt:
        print("\nParado.")
