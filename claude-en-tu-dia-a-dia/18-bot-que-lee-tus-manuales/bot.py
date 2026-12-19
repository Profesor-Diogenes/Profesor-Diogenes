# Paso 3 del vídeo: el bot de Telegram que contesta buscando en tus manuales.
#
# - Le escribes la pregunta. Si lleva un código (E05), lo busca tal cual; si no, por palabras.
# - Te manda la PÁGINA ENTERA en imagen, con el manual y la página, y tres botones:
#   ✅ Es esto · ❌ No es · 🔁 Otra
# - Si pulsas «No es», te pregunta qué buscabas y lo apunta en correcciones.jsonl.
#   La próxima vez, antes de abrir ningún manual, mira primero esas correcciones.
# - Para las difíciles: /claude tu pregunta  -> Claude busca en la carpeta, contesta solo con lo
#   que pone, cita manual y página, y el bot te manda esa página. Esto gasta (ver README).
# - Solo contesta a los chats de TELEGRAM_CHATS (tú y tu equipo).
#
# Uso:  python bot.py      (para pararlo, Ctrl+C)

import json
import os
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

import buscar

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
API = os.getenv("TELEGRAM_API", "https://api.telegram.org").rstrip("/") + "/bot{}/"
NO_ESTA = "Esto no lo encuentro en los manuales que tengo."
estado = {}   # por chat: la pregunta, las páginas encontradas, cuál va, y si espera una corrección


def leer_config():
    if not (CARPETA / ".env").exists():
        sys.exit("ERROR: no encuentro el archivo .env. Copia .env.ejemplo como .env y rellénalo.")
    token = os.getenv("TELEGRAM_TOKEN", "")
    if not token or "TU_" in token:
        sys.exit("ERROR: falta TELEGRAM_TOKEN en el .env (te la da @BotFather).")
    chats = {c.strip() for c in os.getenv("TELEGRAM_CHATS", "").split(",") if c.strip().lstrip("-").isdigit()}
    if not any(buscar.MANUALES.glob("*/*/*/p*.txt")):
        sys.exit("ERROR: manuales/ está vacía. Primero: python pasar_a_texto.py")
    return API.format(token), chats


def llamar(url, metodo, **datos):
    try:
        r = requests.post(url + metodo, timeout=60, **datos)
        if not r.ok:
            print(f"Telegram ha contestado {r.status_code} a {metodo}: {r.text[:200]}")
        return r
    except requests.RequestException as e:
        print(f"No he podido hablar con Telegram ({type(e).__name__}).")


def texto(url, chat, t):
    llamar(url, "sendMessage", data={"chat_id": chat, "text": t})


def botones():
    return json.dumps({"inline_keyboard": [[
        {"text": "✅ Es esto", "callback_data": "si"},
        {"text": "❌ No es", "callback_data": "no"},
        {"text": "🔁 Otra", "callback_data": "otra"}]]})


def mandar_pagina(url, chat, pagina, pie, con_botones=True):
    datos = {"chat_id": chat, "caption": pie[:1000]}
    if con_botones:
        datos["reply_markup"] = botones()
    png = pagina.with_suffix(".png")
    if not png.exists():
        return texto(url, chat, pie + "\n\n(no tengo la imagen de esta página)")
    with open(png, "rb") as f:
        llamar(url, "sendPhoto", data=datos, files={"photo": f})


def primera_linea_util(pagina):
    for linea in pagina.read_text(encoding="utf-8").splitlines()[1:]:
        if linea.strip() and "EJEMPLO" not in linea and "·" not in linea:
            return linea.strip()
    return ""


def pagina_actual(url, chat):
    e = estado[chat]
    p = e["res"][e["i"]]
    mandar_pagina(url, chat, p, f"{primera_linea_util(p)}\n\n📖 {buscar.cita(p)}")


def apuntar(chat, buscaba):
    e = estado.get(chat, {})
    fila = {"pregunta": e.get("q", ""), "buscaba": buscaba,
            "le_salio": buscar.cita(e["res"][e["i"]]) if e.get("res") else None,
            "cuando": time.strftime("%Y-%m-%d %H:%M")}
    with open(buscar.CORRECCIONES, "a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")


def preguntar_a_claude(url, chat, pregunta):
    import claude_manuales
    texto(url, chat, "Se lo paso a Claude. Puede tardar un poco…")
    try:
        respuesta, pagina = claude_manuales.preguntar(pregunta)
    except claude_manuales.ErrorClaude as e:
        return texto(url, chat, f"No he podido preguntarle a Claude: {e}")
    texto(url, chat, respuesta)
    if pagina:
        mandar_pagina(url, chat, pagina, f"📖 {buscar.cita(pagina)}", con_botones=False)


def mensaje(url, chat, t):
    e = estado.get(chat, {})
    if e.get("espera"):                                   # contesta a «¿Qué buscabas?»
        apuntar(chat, t)
        e["espera"] = False
        return texto(url, chat, "Apuntado. Lo miraré antes de buscar la próxima vez.")
    if t.startswith("/start"):
        return texto(url, chat, "Escríbeme tu pregunta con la marca y el modelo (por ejemplo: caldera C200 E05). "
                                "Para que lo busque Claude a fondo: /claude y tu pregunta.")
    if t.startswith("/claude"):
        pregunta = t[len("/claude"):].strip()
        if not pregunta:
            return texto(url, chat, "Escribe la pregunta detrás: /claude la caldera C200 pierde presión")
        return preguntar_a_claude(url, chat, pregunta)
    corregida = buscar.correccion(t)                      # antes de nada, las correcciones del equipo
    if corregida:
        texto(url, chat, f"El equipo ya corrigió esta pregunta. Busco: «{corregida}»")
    res = buscar.buscar(corregida or t)
    if not res:
        return texto(url, chat, NO_ESTA + "\nSi crees que sí está, prueba: /claude " + t)
    estado[chat] = {"q": t, "res": res, "i": 0}
    pagina_actual(url, chat)


def boton(url, chat, que):
    e = estado.get(chat)
    if not e:
        return texto(url, chat, "Hazme primero una pregunta.")
    if que == "si":
        texto(url, chat, "Perfecto.")
    elif que == "no":
        e["espera"] = True
        texto(url, chat, "¿Qué buscabas? Escríbemelo y lo apunto.")
    elif e["i"] + 1 < len(e["res"]):
        e["i"] += 1
        pagina_actual(url, chat)
    else:
        texto(url, chat, "No hay más páginas con eso.")


def escuchar():
    url, chats = leer_config()
    print(f"Bot en marcha. Manuales: {len(buscar.modelos())} modelos. Ctrl+C para parar.")
    if not chats:
        print("Ojo: TELEGRAM_CHATS está vacío. Escríbele al bot y te diré tu número de chat.")
    siguiente = None
    while True:
        try:
            r = requests.get(url + "getUpdates", params={"timeout": 25, "offset": siguiente}, timeout=40)
            novedades = r.json().get("result", [])
        except (requests.RequestException, ValueError) as e:
            print(f"Sin conexión con Telegram ({type(e).__name__}). Reintento en 10 s.")
            time.sleep(10)
            continue
        for u in novedades:
            siguiente = u["update_id"] + 1
            if "callback_query" in u:
                q = u["callback_query"]
                llamar(url, "answerCallbackQuery", data={"callback_query_id": q["id"]})
                chat, que, txt = str(q["message"]["chat"]["id"]), q["data"], None
            elif "message" in u and "text" in u["message"]:
                chat, que, txt = str(u["message"]["chat"]["id"]), None, u["message"]["text"]
            else:
                continue
            if chat not in chats:                          # solo tú y tu equipo
                print(f"Mensaje de un chat que no está en TELEGRAM_CHATS: {chat}. "
                      f"Si es tuyo o de tu equipo, añádelo en el .env y vuelve a arrancar.")
                continue
            try:
                boton(url, chat, que) if que else mensaje(url, chat, txt)
            except Exception as e:                        # un fallo en una pregunta no tumba el bot
                print(f"Fallo con el mensaje de {chat}: {e}")
                texto(url, chat, "Algo ha fallado con esa pregunta. Prueba otra vez.")


if __name__ == "__main__":
    try:
        escuchar()
    except KeyboardInterrupt:
        print("\nParado.")
