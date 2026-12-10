"""El bot del resumen: cada noche a las 22:00 (hora de Madrid) te manda tus cuentas en papel,
y si le escribes /resumen te lo manda en ese momento. Solo contesta a TU chat.

Uso:  python bot.py            -> se queda escuchando /resumen y manda el de las 22:00 solo (Ctrl+C para parar)
      python bot.py resumen    -> manda el resumen ahora y termina (para cron o el Programador de tareas)
      python bot.py nocturno   -> lo manda SOLO si en Madrid son las 22 y hoy no se ha mandado
                                  (para lanzarlo cada hora si tu ordenador no está en hora de Madrid)
"""
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

import cuentas

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
MI_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
HORA = int(os.getenv("HORA_RESUMEN", "22"))  # hora de Madrid
API = f"https://api.telegram.org/bot{TOKEN}/"
ULTIMO = CARPETA / "datos" / "ultimo_resumen.txt"  # qué día se mandó el último, para no repetir


def ahora():
    return datetime.now(cuentas.MADRID)


def manda(texto):
    r = requests.post(API + "sendMessage", data={"chat_id": MI_CHAT, "text": texto}, timeout=20)
    if not r.ok:
        sys.exit(f"Telegram dice que no ({r.status_code}): {r.text[:200]}. Revisa TELEGRAM_TOKEN y TELEGRAM_CHAT_ID.")


def toca_resumen():
    """¿Son las 22 (o más) en Madrid y hoy aún no se ha mandado?"""
    momento = ahora()
    hecho = ULTIMO.read_text(encoding="utf-8").strip() if ULTIMO.exists() else ""
    return momento.hour >= HORA and hecho != momento.date().isoformat()


def resumen_nocturno():
    manda(cuentas.resumen(ahora=ahora()))
    ULTIMO.parent.mkdir(exist_ok=True)
    ULTIMO.write_text(ahora().date().isoformat(), encoding="utf-8")
    print(f"{ahora():%d/%m %H:%M} Resumen de la noche enviado.")


def contesta(texto):
    orden = texto.strip().split()[0].split("@")[0].lower() if texto.strip() else ""
    if orden == "/resumen":
        return cuentas.resumen(ahora=ahora())
    return "Escríbeme /resumen y te mando tus cuentas en papel. Cada noche a las " \
           f"{HORA}:00 (hora de Madrid) te lo mando solo."


def escuchar():
    print(f"Bot en marcha. Resumen solo a las {HORA}:00 de Madrid; escríbele /resumen cuando quieras. Ctrl+C para parar.")
    offset = None
    while True:
        if toca_resumen():
            resumen_nocturno()
        try:
            res = requests.get(API + "getUpdates", params={"timeout": 25, "offset": offset}, timeout=40).json()
        except requests.RequestException:
            time.sleep(3)
            continue
        if not res.get("ok"):
            sys.exit(f"Telegram dice que no: {res.get('description')}. ¿Está bien TELEGRAM_TOKEN en el .env?")
        for u in res.get("result", []):
            offset = u["update_id"] + 1
            m = u.get("message") or {}
            chat = str(m.get("chat", {}).get("id", ""))
            if chat != MI_CHAT:  # solo te contesta a ti
                print(f"Mensaje de otro chat ({chat}) ignorado. Si eres tú, pon TELEGRAM_CHAT_ID={chat} en el .env")
                continue
            manda(contesta(m.get("text") or ""))


if __name__ == "__main__":
    if not TOKEN or TOKEN.startswith("TU_"):
        sys.exit("Falta TELEGRAM_TOKEN en el archivo .env (copia .env.ejemplo a .env y rellénalo).")
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden in ("resumen", "nocturno") and (not MI_CHAT or MI_CHAT.startswith("TU_")):
        sys.exit("Falta TELEGRAM_CHAT_ID en el .env. Arranca 'python bot.py', escríbele y te dirá cuál es.")
    if orden == "resumen":
        manda(cuentas.resumen(ahora=ahora()))
        print("Resumen enviado.")
    elif orden == "nocturno":
        if toca_resumen() and ahora().hour == HORA:
            resumen_nocturno()
        else:
            print(f"En Madrid son las {ahora():%H:%M}: no toca (o ya se mandó hoy).")
    else:
        try:
            escuchar()
        except KeyboardInterrupt:
            print("\nBot parado.")
