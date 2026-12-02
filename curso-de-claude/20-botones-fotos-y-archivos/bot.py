"""Bot de Telegram con botones, fotos, álbumes y archivos. Solo te contesta a ti.

Comandos:
  /botones  -> un mensaje con botones debajo; al pulsar, CAMBIA ese mensaje (no llena el chat)
  /grafico  -> te dibuja un gráfico y te lo manda como foto
  /album    -> varias fotos en un álbum (hasta 10 juntas), cada una con su texto
  /archivo  -> te manda un archivo (comprueba antes que no pase de 50 MB)
  Y al revés: mándale una foto o un archivo y lo guarda en la carpeta «recibidos».

Uso:  python bot.py      (Ctrl+C para pararlo)
"""
import io
import json
import os
import random
import sys
import time
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFont

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
MI_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
API = f"https://api.telegram.org/bot{TOKEN}/"
ARCHIVOS = f"https://api.telegram.org/file/bot{TOKEN}/"  # de aquí se bajan los archivos que tú le mandas
RECIBIDOS = CARPETA / "recibidos"
MAX_ENVIAR = 50 * 1024 * 1024  # un bot manda archivos de hasta 50 MB
MAX_RECIBIR = 20 * 1024 * 1024  # y se baja los que tú le mandas hasta 20 MB
AYUDA = "Comandos: /botones /grafico /album /archivo\nO mándame una foto o un archivo y lo guardo."


def llama(metodo, datos=None, archivos=None):
    r = requests.post(API + metodo, data=datos, files=archivos, timeout=120).json()
    if not r.get("ok"):
        print(f"Telegram no ha aceptado {metodo}: {r.get('description')}")
    return r


def manda(chat, texto, botones=None):
    datos = {"chat_id": chat, "text": texto}
    if botones:
        datos["reply_markup"] = json.dumps({"inline_keyboard": botones})
    return llama("sendMessage", datos)


# ---------- Botones ----------
BOTONES = [
    [{"text": "✅ Sí", "callback_data": "si"}, {"text": "❌ No", "callback_data": "no"}],
    [{"text": "ℹ️ Más información", "callback_data": "info"}],
    [{"text": "🌐 Abrir una web", "url": "https://core.telegram.org/bots"}],  # este no avisa al bot: abre la web
]


def pulsado(q):
    """Al pulsar, el bot recibe qué botón fue, responde y EDITA el mismo mensaje."""
    llama("answerCallbackQuery", {"callback_query_id": q["id"]})  # quita el relojito del botón
    m = q["message"]
    if q["data"] == "info":
        texto, botones = "ℹ️ Los botones cambian este mismo mensaje en vez de mandar otro. ¿Seguimos?", BOTONES
    else:
        texto, botones = ("✅ Has dicho que sí." if q["data"] == "si" else "❌ Has dicho que no."), None
    datos = {"chat_id": m["chat"]["id"], "message_id": m["message_id"], "text": texto}
    if botones:
        datos["reply_markup"] = json.dumps({"inline_keyboard": botones})
    llama("editMessageText", datos)


# ---------- Fotos y gráficos (dibujados aquí mismo con Pillow, nada personal) ----------
def letra(tam):
    # La letra que trae Pillow no tiene tildes: en las fotos, mejor textos sin acentos
    try:
        return ImageFont.load_default(size=tam)
    except TypeError:  # Pillow antiguo
        return ImageFont.load_default()


def a_png(img):
    b = io.BytesIO()
    img.save(b, "PNG")
    return b.getvalue()


def grafico():
    """Un gráfico de líneas con datos inventados y una línea horizontal (tu «línea»)."""
    random.seed(7)
    valores = [100]
    for _ in range(29):
        valores.append(valores[-1] + random.uniform(-4, 4.5))
    w, h, m = 900, 500, 60
    img = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(img)
    lo, hi = min(valores) - 5, max(valores) + 5
    y = lambda v: h - m - (v - lo) / (hi - lo) * (h - 2 * m)
    x = lambda i: m + i * (w - 2 * m) / (len(valores) - 1)
    d.line([(m, h - m), (w - m, h - m)], fill="gray")
    linea = round((min(valores) + max(valores)) / 2)  # en tu caso, la línea que tú decidas
    for xx in range(m, w - m, 20):
        d.line([(xx, y(linea)), (xx + 10, y(linea))], fill="red", width=2)
    d.text((w - m - 120, y(linea) - 30), f"objetivo: {linea}", fill="red", font=letra(20))
    d.line([(x(i), y(v)) for i, v in enumerate(valores)], fill="royalblue", width=4)
    d.text((m, 15), "Ejemplo: un mes de datos inventados", fill="black", font=letra(26))
    return a_png(img)


def foto_ejemplo(n, total, color):
    img = Image.new("RGB", (800, 600), color)
    d = ImageDraw.Draw(img)
    d.text((400, 300), f"Foto {n} de {total}", fill="white", font=letra(70), anchor="mm")
    return a_png(img)


def manda_foto(chat, png, texto):
    if len(png) > 10 * 1024 * 1024:
        return manda(chat, "⚠️ Esa foto pasa de 10 MB: mándala como archivo (/archivo).")
    return llama("sendPhoto", {"chat_id": chat, "caption": texto}, {"photo": ("grafico.png", png, "image/png")})


def manda_album(chat, fotos):
    """fotos = [(png, texto), ...]. Telegram junta hasta 10 por álbum: si hay más, hace varios."""
    for i in range(0, len(fotos), 10):
        grupo = fotos[i:i + 10]
        if len(grupo) == 1:  # un álbum necesita 2 fotos como mínimo
            manda_foto(chat, *grupo[0])
            continue
        media, archivos = [], {}
        for j, (png, texto) in enumerate(grupo):
            media.append({"type": "photo", "media": f"attach://foto{j}", "caption": texto})
            archivos[f"foto{j}"] = (f"foto{j}.png", png, "image/png")
        llama("sendMediaGroup", {"chat_id": chat, "media": json.dumps(media)}, archivos)


def album_ejemplo(chat):
    colores = ["steelblue", "seagreen", "darkorange", "slateblue"]
    textos = ["El salón, de día", "El salón, de noche", "La cocina", "La terraza"]
    manda_album(chat, [(foto_ejemplo(i + 1, 4, c), f"{i + 1}. {t}") for i, (c, t) in enumerate(zip(colores, textos))])


# ---------- Archivos ----------
def manda_archivo(chat, ruta):
    ruta = Path(ruta)
    tam = ruta.stat().st_size
    if tam > MAX_ENVIAR:
        return manda(chat, f"⚠️ {ruta.name} pesa {tam / 1024 / 1024:.0f} MB y un bot solo manda hasta 50 MB. "
                           "Pásalo por otro camino (tu red privada, una carpeta compartida...).")
    with open(ruta, "rb") as f:
        return llama("sendDocument", {"chat_id": chat, "caption": ruta.name}, {"document": (ruta.name, f)})


def guarda_recibido(chat, m):
    """Lo que tú le mandas (foto o archivo) se guarda en la carpeta «recibidos»."""
    if m.get("photo"):
        f = m["photo"][-1]  # Telegram manda la foto en varios tamaños: el último es el más grande
        nombre = f"foto_{datetime.now():%Y%m%d_%H%M%S}.jpg"
    else:
        f = m["document"]
        nombre = Path(f.get("file_name") or "archivo").name
    if f.get("file_size", 0) > MAX_RECIBIR:
        return manda(chat, "⚠️ Ese archivo pasa de 20 MB y un bot no se lo puede bajar. Pásamelo por otro camino.")
    ruta_tg = llama("getFile", {"file_id": f["file_id"]}).get("result", {}).get("file_path")
    if not ruta_tg:
        return manda(chat, "No he podido bajar ese archivo. Prueba otra vez.")
    datos = requests.get(ARCHIVOS + ruta_tg, timeout=120).content
    RECIBIDOS.mkdir(exist_ok=True)
    destino = RECIBIDOS / nombre
    destino.write_bytes(datos)
    manda(chat, f"📥 Guardado en recibidos/{destino.name} ({len(datos) / 1024:.0f} KB).")


# ---------- Escuchar ----------
def atiende(m):
    chat = m["chat"]["id"]
    if m.get("photo") or m.get("document"):
        return guarda_recibido(chat, m)
    cmd = (m.get("text") or "").strip().split(" ")[0].split("@")[0].lower()
    if cmd == "/botones":
        return manda(chat, "¿Te gusta este bot?", BOTONES)
    if cmd == "/grafico":
        return manda_foto(chat, grafico(), "📈 Tu gráfico con tu línea (datos inventados)")
    if cmd == "/album":
        return album_ejemplo(chat)
    if cmd == "/archivo":
        return manda_archivo(chat, CARPETA / "informe_ejemplo.csv")
    if cmd in ("/start", "/ayuda"):
        return manda(chat, "👋 " + AYUDA)
    return manda(chat, "No te entiendo. " + AYUDA)  # nada de bot mudo


def escuchar():
    print("Bot en marcha. Escríbele /botones en Telegram. Ctrl+C para parar.")
    offset = None
    while True:
        try:
            r = requests.get(API + "getUpdates", params={"timeout": 25, "offset": offset}, timeout=40).json()
        except (requests.RequestException, ValueError):
            time.sleep(3)
            continue
        if not r.get("ok"):
            sys.exit(f"Telegram dice que no: {r.get('description')}. ¿Está bien TELEGRAM_TOKEN en el .env?")
        for u in r.get("result", []):
            offset = u["update_id"] + 1
            m = u.get("message") or (u.get("callback_query") or {}).get("message") or {}
            chat = str(m.get("chat", {}).get("id", ""))
            if chat != MI_CHAT:  # solo a ti
                print(f"Mensaje de otro chat ({chat}) ignorado. Si eres tú, pon TELEGRAM_CHAT_ID={chat} en el .env")
                continue
            if "callback_query" in u:
                pulsado(u["callback_query"])
            else:
                atiende(m)


if __name__ == "__main__":
    if not TOKEN or TOKEN == "TU_TOKEN_AQUI":
        sys.exit("Falta TELEGRAM_TOKEN en el archivo .env (copia .env.ejemplo a .env y rellénalo).")
    try:
        escuchar()
    except KeyboardInterrupt:
        print("\nBot parado.")
