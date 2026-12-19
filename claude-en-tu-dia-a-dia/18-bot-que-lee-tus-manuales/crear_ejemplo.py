# Crea tres manuales de EJEMPLO, inventados, como PDF "escaneado":
# cada página es una foto, sin texto dentro (como los que salen de un escáner).
# Así puedes probar todo sin tener todavía tus manuales.
#
# Uso:  python crear_ejemplo.py      -> deja los PDF en la carpeta pdf/

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CARPETA = Path(__file__).resolve().parent
SALIDA = CARPETA / "pdf"

# (archivo, cabecera, páginas). Marcas y modelos INVENTADOS.
# Ojo: la C200 y la C2000 se llaman parecido y su E05 NO significa lo mismo (es el fallo 3).
MANUALES = [
    ("caldera_C200_averias.pdf", "MARCA EJEMPLO A · Caldera C200 · Guía de averías", [
        ["1. Antes de empezar", "Corte la corriente antes de abrir la tapa.", "Use solo piezas originales."],
        ["2. Pantalla y botones", "La pantalla muestra la temperatura del agua.", "El botón R sirve para rearmar la caldera."],
        ["3. Códigos de error", "E05: falta de presión en el circuito.", "Llene hasta 1,5 bar y pulse R durante 5 segundos.",
         "E09: la llama no se enciende. Revise la llave del gas."],
        ["4. Mantenimiento", "Revise la presión una vez al mes.", "Limpie el filtro de entrada cada año."],
    ]),
    ("caldera_C2000_averias.pdf", "MARCA EJEMPLO A · Caldera C2000 · Guía de averías", [
        ["1. Códigos de error", "E05: sonda de temperatura desconectada.", "Revise el cable de la sonda STA.",
         "E12: bomba bloqueada. Llame al servicio técnico."],
        ["2. Mantenimiento", "Purgue los radiadores al empezar el invierno.", "Revise la presión cada dos meses."],
    ]),
    ("lavadora_L7_manual.pdf", "MARCA EJEMPLO B · Lavadora L7 · Manual de uso", [
        ["1. Instalación", "Nivele la lavadora con las cuatro patas.", "Quite los tornillos de transporte."],
        ["2. Programas", "Algodón, sintético, rápido y lana.", "El programa rápido dura 30 minutos."],
        ["3. Códigos de error", "E05: el agua no entra. Abra el grifo.", "E21: el agua no sale. Limpie el filtro de la bomba."],
    ]),
]


def letra(tamano, negrita=False):
    """Una letra que exista en Windows, Mac y Linux; si no, la de Pillow."""
    nombres = (["arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"] if negrita
               else ["arial.ttf", "Arial.ttf", "DejaVuSans.ttf"])
    for n in nombres:
        try:
            return ImageFont.truetype(n, tamano)
        except OSError:
            pass
    return ImageFont.load_default(size=tamano)


def pagina(cabecera, lineas, numero):
    im = Image.new("RGB", (1240, 1754), (250, 248, 242))  # A4 a 150 ppp
    d = ImageDraw.Draw(im)
    d.text((80, 70), "EJEMPLO (manual inventado)", font=letra(34), fill=(180, 40, 40))
    d.text((80, 130), cabecera, font=letra(34, True), fill=(30, 30, 30))
    d.line((80, 190, 1160, 190), fill=(30, 30, 30), width=3)
    d.text((80, 260), lineas[0], font=letra(46, True), fill=(20, 20, 20))
    for i, linea in enumerate(lineas[1:]):
        d.text((80, 370 + i * 80), linea, font=letra(34), fill=(20, 20, 20))
    d.text((560, 1630), f"Página {numero}", font=letra(34), fill=(60, 60, 60))
    return im


def main():
    SALIDA.mkdir(exist_ok=True)
    for archivo, cabecera, paginas in MANUALES:
        fotos = [pagina(cabecera, lineas, n) for n, lineas in enumerate(paginas, 1)]
        fotos[0].save(SALIDA / archivo, save_all=True, append_images=fotos[1:], resolution=150)
        print(f"pdf/{archivo}: {len(fotos)} páginas (solo imagen, como un escaneado)")


if __name__ == "__main__":
    main()
