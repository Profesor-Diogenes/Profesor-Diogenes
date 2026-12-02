"""Tu primer bot de Telegram: te manda un aviso al móvil.

Uso:
  python aviso.py chat_id        -> escríbele algo a tu bot y te dice tu número de chat
  python aviso.py "Ya está"      -> te manda ese aviso

La clave del bot va en el archivo .env, nunca dentro del programa ni en un chat.
"""
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
MI_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
API = f"https://api.telegram.org/bot{TOKEN}/"


def comprobar_clave():
    if not TOKEN or TOKEN == "TU_TOKEN_AQUI":
        sys.exit("Falta TELEGRAM_TOKEN en el archivo .env (copia .env.ejemplo a .env y pon la clave de @BotFather).")


def avisar(texto):
    """Manda un aviso a tu chat. Son estas pocas líneas: dirección + clave + tu chat + el texto."""
    comprobar_clave()
    if not MI_CHAT or not MI_CHAT.lstrip("-").isdigit():
        sys.exit("Falta TELEGRAM_CHAT_ID en el .env. Escríbele a tu bot y ejecuta: python aviso.py chat_id")
    r = requests.post(API + "sendMessage", data={"chat_id": MI_CHAT, "text": texto}, timeout=20).json()
    if r.get("ok"):
        return
    error = r.get("description", "")
    if r.get("error_code") == 401:
        sys.exit("Telegram no reconoce la clave (401). Revisa TELEGRAM_TOKEN en el .env.")
    if "chat not found" in error or r.get("error_code") == 403:
        sys.exit("Telegram no deja escribirte. ¿Le has escrito tú primero al bot (pulsa Iniciar)? ¿Está bien TELEGRAM_CHAT_ID?")
    sys.exit(f"Telegram dice que no: {error}")


def sacar_chat_id():
    """Espera a que le escribas al bot y te dice tu número de chat."""
    comprobar_clave()
    print("Abre tu bot en Telegram y escríbele cualquier cosa (o pulsa Iniciar). Esperando...")
    while True:
        r = requests.get(API + "getUpdates", params={"timeout": 25}, timeout=40).json()
        if not r.get("ok"):
            sys.exit(f"Telegram dice que no: {r.get('description')}. ¿Está bien TELEGRAM_TOKEN en el .env?")
        for u in r["result"]:
            chat = (u.get("message") or {}).get("chat")
            if chat:
                quien = chat.get("first_name") or chat.get("title") or ""
                print(f"Mensaje recibido de {quien}. Pon esto en tu .env:\nTELEGRAM_CHAT_ID={chat['id']}")
                return chat["id"]


if __name__ == "__main__":
    if sys.argv[1:] == ["chat_id"]:
        sacar_chat_id()
    elif sys.argv[1:]:
        avisar(" ".join(sys.argv[1:]))
        print("Aviso enviado. Mira el móvil.")
    else:
        print(__doc__)
