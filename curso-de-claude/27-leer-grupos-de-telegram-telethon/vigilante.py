# Vigilante del lector (Curso de Claude 27).
#
# Cada 5 minutos mira en mensajes.db cuándo apuntó cada cuenta lectora su último mensaje.
# Si una lleva más de CALLADA_MINUTOS sin apuntar nada, te avisa por Telegram con un BOT
# (nunca con la cuenta que lee). Avisa una vez; si vuelve a apuntar, te lo dice también.
#
# Uso:  python vigilante.py            (se queda vigilando; Ctrl+C para parar)
#       python vigilante.py --una-vez  (mira una vez y termina)

import os
import sqlite3
import sys
import time
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

BASE_DATOS = "mensajes.db"
CADA_SEGUNDOS = 300  # cada cinco minutos
API = "https://api.telegram.org/bot{token}/"


def salir(texto):
    print("ERROR:", texto)
    sys.exit(1)


def avisar(token, chat_id, texto):
    try:
        r = requests.post(API.format(token=token) + "sendMessage",
                          data={"chat_id": chat_id, "text": texto}, timeout=15)
        if not r.ok:
            print("No he podido avisar por Telegram:", r.text[:200])
    except requests.RequestException as e:
        print("No he podido avisar por Telegram:", e)


def ultimos(ruta=BASE_DATOS):
    """{cuenta: fecha del último mensaje apuntado}"""
    db = sqlite3.connect(ruta)
    try:
        filas = db.execute("SELECT cuenta, MAX(fecha) FROM mensajes GROUP BY cuenta").fetchall()
    except sqlite3.OperationalError:
        filas = []
    db.close()
    return {c: datetime.fromisoformat(f) for c, f in filas}


def revisar(token, chat_id, callada_min, avisadas, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    for cuenta, fecha in sorted(ultimos().items()):
        minutos = int((ahora - fecha).total_seconds() // 60)
        print(f"{ahora:%H:%M} {cuenta}: último mensaje hace {minutos} min")
        if minutos > callada_min and cuenta not in avisadas:
            avisar(token, chat_id, f"⚠️ La lectora {cuenta} lleva {minutos} min sin apuntar nada. Mira si sigue en marcha.")
            avisadas.add(cuenta)
        elif minutos <= callada_min and cuenta in avisadas:
            avisar(token, chat_id, f"✅ La lectora {cuenta} vuelve a apuntar mensajes.")
            avisadas.discard(cuenta)


def main():
    if not os.path.exists(".env"):
        salir("no encuentro el archivo .env. Copia .env.ejemplo como .env y rellénalo.")
    load_dotenv()
    token = os.getenv("TELEGRAM_TOKEN", "")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
    if not token or "TU_" in token:
        salir("falta TELEGRAM_TOKEN en el .env (la clave de tu bot, de @BotFather).")
    if not chat_id or "TU_" in chat_id:
        salir("falta TELEGRAM_CHAT_ID en el .env (tu número de chat).")
    if not os.path.exists(BASE_DATOS):
        salir(f"no encuentro {BASE_DATOS}. Arranca antes el lector (python lector.py).")
    callada_min = int(os.getenv("CALLADA_MINUTOS", "30"))

    avisadas = set()
    while True:
        revisar(token, chat_id, callada_min, avisadas)
        if "--una-vez" in sys.argv:
            break
        time.sleep(CADA_SEGUNDOS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nParado.")
