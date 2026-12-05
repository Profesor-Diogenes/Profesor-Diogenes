"""Ejemplo de un "vídeo" con tres fotos. Aquí SOLO se escribe lo que pasa en cada escena:
el estilo, la luz, el personaje y las normas los pone el estudio.

  python ejemplo.py           -> enseña lo que se mandaría, sin gastar nada
  python ejemplo.py --pintar  -> pide las tres fotos de verdad (de pago) y las deja en fotos/
"""
import sys

import estudio

ESCENAS = [
    "Lola opens the greenhouse door in the morning.",
    "Lola waters the tomato plants; a small watering can, real size, on a shelf at the back next to some flower pots.",
    "Lola sits on a bench and looks at her phone.",
]

if __name__ == "__main__":
    pintar = "--pintar" in sys.argv
    for i, escena in enumerate(ESCENAS, 1):
        salida = f"fotos/ejemplo_{i:02d}.png"
        print(f"\n### Escena {i}: {escena}")
        if pintar:
            from google.genai import errors

            try:
                estudio.generar(escena, salida)
            except errors.APIError as e:
                estudio.explicar_error(e)
        else:
            texto, refs = estudio.descripcion(escena)
            print(texto)
            print("fotos de referencia:", refs or "ninguna")
            for a in estudio.revisar(escena):
                print("AVISO", a)
