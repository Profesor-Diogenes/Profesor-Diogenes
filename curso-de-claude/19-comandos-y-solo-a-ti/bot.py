"""Bot de Telegram con comandos que SOLO te contesta a ti.

Comandos: /start  /ayuda  /hora  /estado
- Pregunta a Telegram cada poco si hay mensajes nuevos (getUpdates) y los contesta.
- Solo hace caso a TU chat (TELEGRAM_CHAT_ID) y a los de PERMITIDOS del .env. A los demás, ni caso.
- Si no entiende algo, te lo dice (no es un bot mudo).
- Al arrancar apunta el menú de comandos, que solo ven los chats permitidos.

Uso:  python bot.py      (Ctrl+C para pararlo)
"""
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
MI_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
PERMITIDOS = {c.strip() for c in [MI_CHAT] + os.getenv("PERMITIDOS", "").split(",") if c.strip().lstrip("-").isdigit()}
API = f"https://api.telegram.org/bot{TOKEN}/"
ESPERA_409 = 30  # segundos de espera si otro programa está leyendo este mismo bot

COMANDOS = {
    "start": "Saludo y para qué sirvo",
    "ayuda": "La lista de comandos",
    "hora": "La hora de este ordenador",
    "estado": "Desde cuándo estoy en marcha y cuántos mensajes llevo",
}
ARRANQUE = datetime.now()
atendidos = 0


def log(texto):
    """Escribe en pantalla (o en el registro del servicio) con la hora delante."""
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {texto}", flush=True)


def manda(chat, texto):
    requests.post(API + "sendMessage", data={"chat_id": chat, "text": texto}, timeout=20)


def poner_menu():
    """El menú que sale al escribir «/». Solo para los chats permitidos: al resto ni le aparece."""
    lista = [{"command": c, "description": d} for c, d in COMANDOS.items()]
    for chat in PERMITIDOS:
        r = requests.post(API + "setMyCommands", json={"commands": lista, "scope": {"type": "chat", "chat_id": chat}},
                          timeout=20).json()
        if not r.get("ok"):
            log(f"No he podido poner el menú en el chat {chat}: {r.get('description')}. "
                "Escríbele /start al bot y vuelve a arrancarlo (o ponlo a mano en @BotFather con /setcommands).")


def contesta(texto):
    cmd = texto.strip().split(" ")[0].split("@")[0].lower()
    ayuda = "\n".join(f"/{c} – {d}" for c, d in COMANDOS.items())
    if cmd == "/start":
        return "👋 Hola. Soy tu bot y solo te contesto a ti.\n\n" + ayuda
    if cmd == "/ayuda":
        return "Esto es lo que sé hacer:\n" + ayuda
    if cmd == "/hora":
        return f"🕒 Aquí son las {datetime.now():%H:%M:%S} del {datetime.now():%d/%m/%Y}."
    if cmd == "/estado":
        return f"✅ En marcha desde el {ARRANQUE:%d/%m/%Y a las %H:%M}. Mensajes atendidos: {atendidos}."
    # No es un bot mudo: si no lo entiende, lo dice.
    return f"No te entiendo («{texto[:40]}»). Escribe /ayuda para ver lo que sé hacer."


def escuchar():
    global atendidos
    poner_menu()
    log("Bot en marcha. Escríbele /start en Telegram. Ctrl+C para parar.")
    offset = None
    while True:
        try:
            r = requests.get(API + "getUpdates", params={"timeout": 25, "offset": offset}, timeout=40).json()
        except (requests.RequestException, ValueError):
            time.sleep(3)  # sin internet un momento: lo vuelve a intentar
            continue
        if r.get("error_code") == 409:
            if "webhook" in r.get("description", "").lower():
                log("Error 409: este bot tiene puesto un webhook, y así no se puede preguntar con getUpdates. "
                    f"Quítalo abriendo en el navegador https://api.telegram.org/bot<TU_CLAVE>/deleteWebhook")
            else:
                log("Error 409 Conflict: hay OTRO programa leyendo este mismo bot a la vez (otra ventana, "
                    "otro ordenador o el servicio). Cada bot, un solo programa: para el otro. "
                    f"Lo vuelvo a intentar en {ESPERA_409} s.")
            time.sleep(ESPERA_409)
            continue
        if not r.get("ok"):
            sys.exit(f"Telegram dice que no: {r.get('description')}. ¿Está bien TELEGRAM_TOKEN en el .env?")
        for u in r.get("result", []):
            offset = u["update_id"] + 1
            m = u.get("message")
            if not m:
                continue
            chat = str(m["chat"]["id"])  # cada mensaje lleva quién lo manda
            if chat not in PERMITIDOS:
                log(f"Mensaje de un chat no permitido ({chat}): ignorado. "
                    f"Si eres tú, pon TELEGRAM_CHAT_ID={chat} en el .env")
                continue
            atendidos += 1
            manda(chat, contesta(m.get("text") or "(sin texto)"))


if __name__ == "__main__":
    if not TOKEN or TOKEN == "TU_TOKEN_AQUI":
        sys.exit("Falta TELEGRAM_TOKEN en el archivo .env (copia .env.ejemplo a .env y rellénalo).")
    if not MI_CHAT.lstrip("-").isdigit():
        log("Aún no has puesto TELEGRAM_CHAT_ID en el .env: escríbele al bot y mira aquí cuál es tu número.")
    try:
        escuchar()
    except KeyboardInterrupt:
        log("Bot parado.")
