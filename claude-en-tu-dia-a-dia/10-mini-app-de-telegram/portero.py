"""El bot portero: pide el número con un botón y solo deja pasar a tu lista."""
import json
import time

import requests

from comun import apuntar, dato, decide, leer_autorizados, telefonos_autorizados

TOKEN = dato("BOT_TOKEN")
URL_APP = dato("URL_APP")
PREFIJO = dato("PREFIJO", "34")
PERMITIDOS = telefonos_autorizados()
API = f"https://api.telegram.org/bot{TOKEN}/"


def llamar(metodo, **datos):
    for k, v in datos.items():
        if isinstance(v, (dict, list)):
            datos[k] = json.dumps(v)
    r = requests.post(API + metodo, data=datos, timeout=40).json()
    if not r.get("ok"):
        raise SystemExit(f"Telegram dice que no: {r.get('description')}. ¿Está bien BOT_TOKEN en el .env?")
    return r["result"]


def boton_app(chat_id):
    llamar("sendMessage", chat_id=chat_id, text="Bienvenido. Toca el botón para abrir la app.",
           reply_markup={"inline_keyboard": [[{"text": "Abrir la app", "web_app": {"url": URL_APP}}]]})


def atender(mensaje):
    chat = mensaje["chat"]["id"]
    yo = mensaje.get("from", {}).get("id")
    if mensaje["chat"].get("type") != "private":
        return                                            # solo en privado
    if yo in leer_autorizados():
        return boton_app(chat)                            # ya pasó antes
    contacto = mensaje.get("contact")
    if not contacto:
        # El portero no enseña nada: solo el botón de mandar el número.
        return llamar("sendMessage", chat_id=chat, text="Para entrar, comparte tu número.",
                      reply_markup={"keyboard": [[{"text": "📱 Mandar mi número", "request_contact": True}]],
                                    "resize_keyboard": True, "one_time_keyboard": True})
    r = decide(yo, contacto.get("user_id"), contacto.get("phone_number"), PERMITIDOS, PREFIJO)
    print(f"Usuario {yo}: {r}")
    if r != "DENTRO":
        return llamar("sendMessage", chat_id=chat, text="No tienes acceso.",
                      reply_markup={"remove_keyboard": True})
    apuntar(yo)
    llamar("sendMessage", chat_id=chat, text="Número comprobado.", reply_markup={"remove_keyboard": True})
    boton_app(chat)


def escuchar():
    siguiente = 0
    while True:
        try:
            for u in llamar("getUpdates", offset=siguiente, timeout=30):
                siguiente = u["update_id"] + 1
                if "message" in u:
                    atender(u["message"])
        except requests.RequestException as e:
            print("Sin conexión con Telegram, reintento en 5 s:", e)
            time.sleep(5)


if __name__ == "__main__":
    print(f"Portero en marcha. {len(PERMITIDOS)} teléfonos en la lista. Ctrl+C para pararlo.")
    escuchar()
