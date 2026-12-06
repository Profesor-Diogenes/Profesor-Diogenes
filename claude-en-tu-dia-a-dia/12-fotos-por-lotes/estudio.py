"""El estudio de imágenes: la PUERTA ÚNICA para todas tus fotos.

Tú escribes solo lo que pasa en la escena. El estudio añade siempre lo mismo:
el estilo de dibujo, la luz, el formato, la descripción y la foto de cada
personaje que salga, y las normas. Si falta una norma, se añade AQUÍ y les
llega a todas tus fotos a la vez. Nada de copiar este archivo para cada cosa.

Uso:
  python estudio.py --prueba "Lola riega las tomateras."   -> enseña lo que se mandaría (gratis)
  python estudio.py "Lola riega las tomateras." fotos/huerta.png
  python estudio.py --manos "Lola saluda." fotos/saludo.png -> repite una foto con una mano de más
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from PIL import Image, ImageChops

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")

# ── Lo que pone el estudio solo (vive SOLO aquí) ────────────────────────────
# Las descripciones van en inglés: los generadores las entienden mejor.
ESTILO = "Hand-drawn comic illustration, warm ink lines, soft flat colours."
LUZ = "Warm afternoon light, gentle shadows."
FORMATO = "Horizontal 16:9 image, the drawing fills the whole picture edge to edge."
NORMAS = (
    "No text, no letters, no numbers, no signs, no logos, no watermarks anywhere. "
    "No frames, no borders, no white margins. "
    "Phones, tablets and computers are always seen from behind, screen facing away from the viewer."
)
MANOS = "Every person has exactly two hands and two arms."
PROPORCION = "16:9"

# ── Cada personaje: su foto de referencia y su descripción fija ─────────────
# Cuando la escena nombra al personaje, el estudio añade las dos cosas solo.
PERSONAJES = {
    "Lola": (
        "personajes/lola.png",
        "Lola: a woman in her sixties, short grey hair, round glasses, green apron over a yellow jumper.",
    ),
}

# ── Palabras que hacen que un detalle de fondo se coma la escena ────────────
GRANDES = ["giant", "huge", "enormous", "very visible", "big", "large", "close-up"]

MODELO = os.getenv("MODELO_IMAGEN", "gemini-nano-banana-2.1").strip()


def descripcion(escena, repetir_manos=False):
    """Devuelve (texto completo, lista de fotos de referencia)."""
    partes = [escena.strip(), ESTILO, LUZ, FORMATO]
    refs = []
    for nombre, (foto, texto) in PERSONAJES.items():
        if nombre.lower() in escena.lower():
            partes.append(texto)
            refs.append(foto)
    partes.append(NORMAS)
    if repetir_manos:  # solo para la foto que se repite, no para todas
        partes.append(MANOS)
    return "\n".join(partes), refs


def revisar(escena):
    """Avisos si un detalle está escrito 'en grande'. Lista vacía = bien."""
    texto = f" {escena.lower()} "
    return [
        f"detalle demasiado grande: '{g}' -> escríbelo pequeño, a tamaño real, al fondo"
        for g in GRANDES
        if f" {g} " in texto or f" {g}," in texto or f" {g}." in texto
    ]


def contenido(escena, repetir_manos=False):
    """Lo que se manda a Google: el texto y, detrás, las fotos de referencia."""
    from google.genai import types

    texto, refs = descripcion(escena, repetir_manos)
    partes = [types.Part.from_text(text=texto)]
    for r in refs:
        ruta = CARPETA / r
        if not ruta.exists():
            sys.exit(f"Falta la foto de referencia {r}. Ponla en su sitio o quita al personaje de PERSONAJES.")
        tipo = "image/png" if ruta.suffix.lower() == ".png" else "image/jpeg"
        partes.append(types.Part.from_bytes(data=ruta.read_bytes(), mime_type=tipo))
    return partes


def configuracion():
    from google.genai import types

    return types.GenerateContentConfig(
        response_modalities=["IMAGE"],
        image_config=types.ImageConfig(aspect_ratio=PROPORCION),
    )


def cliente():
    from google import genai

    clave = os.getenv("GEMINI_API_KEY", "").strip()
    if not clave or clave == "TU_CLAVE_AQUI":
        sys.exit("Falta GEMINI_API_KEY en el .env (copia .env.ejemplo a .env y pon tu clave de Google AI Studio).")
    return genai.Client(api_key=clave)


def explicar_error(e):
    """Mensaje claro cuando Google dice que no."""
    codigo = getattr(e, "code", "?")
    texto = f"Google dice que no ({codigo}): {getattr(e, 'message', e)}"
    if codigo == 402:
        texto += "\nTe has quedado sin saldo: recarga en https://aistudio.google.com/billing (Buy credits)."
    elif codigo in (400, 401, 403):
        texto += "\n¿Está bien GEMINI_API_KEY en el .env? ¿Tiene ese proyecto la facturación puesta? (generar imágenes no entra en el nivel gratis)"
    elif codigo == 404:
        texto += "\n¿Existe ese MODELO_IMAGEN? Mira los nombres en https://aistudio.google.com/docs/pricing"
    elif codigo == 429:
        texto += "\nDemasiadas peticiones o has llegado a tu límite: espera un rato."
    sys.exit(texto)


def quitar_bandas(ruta, tolerancia=12):
    """Recorta las bandas lisas (blancas o negras) que se cuelen en los bordes."""
    im = Image.open(ruta).convert("RGB")
    fondo = Image.new("RGB", im.size, im.getpixel((0, 0)))
    dif = ImageChops.difference(im, fondo).convert("L").point(lambda v: 255 if v > tolerancia else 0)
    caja = dif.getbbox()
    antes = im.size
    if caja and caja != (0, 0) + im.size:
        im.crop(caja).save(ruta)
    return antes, Image.open(ruta).size


def guardar_imagen(respuesta, salida):
    """Saca la imagen de la respuesta de Google y la guarda. False si no venía imagen."""
    for cand in respuesta.candidates or []:
        for parte in (cand.content.parts if cand.content else None) or []:
            if parte.inline_data and parte.inline_data.data:
                Path(salida).parent.mkdir(parents=True, exist_ok=True)
                Path(salida).write_bytes(parte.inline_data.data)
                return True
    return False


def generar(escena, salida, repetir_manos=False):
    avisos = revisar(escena)
    if avisos:
        for a in avisos:
            print("AVISO", a)
        sys.exit("No mando nada: corrige la escena y vuelve a probar.")
    google = cliente()  # guárdalo en una variable: si no, se cierra antes de usarlo
    respuesta = google.models.generate_content(
        model=MODELO, contents=contenido(escena, repetir_manos), config=configuracion()
    )
    if not guardar_imagen(respuesta, salida):
        sys.exit("El generador no ha devuelto imagen. No se ha guardado nada.")
    antes, despues = quitar_bandas(salida)
    nota = "" if antes == despues else f" (bandas quitadas: {antes[0]}x{antes[1]} -> {despues[0]}x{despues[1]})"
    print(f"Guardada {salida}{nota}. Mírala tú antes de usarla.")


if __name__ == "__main__":
    args = sys.argv[1:]
    prueba = "--prueba" in args
    manos = "--manos" in args
    args = [a for a in args if a not in ("--prueba", "--manos")]
    if not args:
        sys.exit(__doc__)
    escena = args[0]
    if prueba:
        texto, refs = descripcion(escena, manos)
        print("== LO QUE MANDARÍA EL ESTUDIO (no se ha mandado nada) ==")
        print(texto)
        print("fotos de referencia:", refs or "ninguna")
        for a in revisar(escena):
            print("AVISO", a)
    else:
        if len(args) < 2:
            sys.exit("Falta dónde guardar la foto, por ejemplo: fotos/escena_01.png")
        from google.genai import errors

        try:
            generar(escena, args[1], manos)
        except errors.APIError as e:
            explicar_error(e)
