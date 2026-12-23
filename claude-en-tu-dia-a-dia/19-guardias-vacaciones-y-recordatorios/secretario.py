# El secretario: un bot de Telegram que recibe los mensajes del equipo (pasos 2, 3 y 4 del vídeo).
#
# - Quién escribe lo dice su número de chat (normas.json -> chat_telegram), no la IA.
# - La IA de casa solo convierte el mensaje en una orden (ia_casa.py).
# - Las reglas las aplica reglas.py: choques, máximo fuera, días que quedan, laborables sin festivos.
# - Antes de apuntar, pregunta: ¿son definitivas? [Sí] [No]
# - Si unas vacaciones cambian el cuadrante de guardias, avisa a los jefes y SOLO a los afectados.
# - Sin IA también vale: /dias  /guardias  /vacaciones AAAA-MM-DD AAAA-MM-DD
#
# Uso:  python secretario.py      (para pararlo, Ctrl+C)

import json
import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import requests
from dotenv import load_dotenv

import ia_casa
import reglas

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
DATOS = CARPETA / "datos"
VACACIONES = DATOS / "vacaciones.json"
SEMANAS = 12                       # cuántas semanas de cuadrante se miran hacia delante
API = os.getenv("TELEGRAM_API", "https://api.telegram.org").rstrip("/") + "/bot{}/"
pendientes = {}                    # por chat: la petición que espera el Sí o el No


def leer_vacaciones():
    if not VACACIONES.exists():
        return []
    return json.loads(VACACIONES.read_text(encoding="utf-8"))


def guardar_vacaciones(lista):
    DATOS.mkdir(exist_ok=True)
    tmp = VACACIONES.with_suffix(".tmp")
    tmp.write_text(json.dumps(lista, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(VACACIONES)        # de golpe: nunca queda un archivo a medias


def enviar(url, chat, texto, botones=None):
    datos = {"chat_id": chat, "text": texto}
    if botones:
        datos["reply_markup"] = json.dumps({"inline_keyboard": [botones]})
    try:
        requests.post(url + "sendMessage", data=datos, timeout=30)
    except requests.RequestException as e:
        print(f"No he podido mandar a {chat}: {type(e).__name__}")


def cuadrante(n, vacaciones):
    return reglas.guardias(n, vacaciones, date.today() + timedelta(weeks=SEMANAS))


def texto_guardias(n, vacaciones):
    hoy = reglas.lunes_de(date.today())
    filas = [f"semana {s:%d/%m}: {p or 'NADIE (avisa a un jefe)'}" for s, p in cuadrante(n, vacaciones).items() if s >= hoy]
    return "Guardias:\n" + "\n".join(filas[:8]) if filas else "Las guardias empiezan más adelante (guardias_desde en normas.json)."


def pedir(url, n, chat, quien, desde, hasta):
    orden = {"quien": quien, "desde": desde, "hasta": hasta}
    dias, fallos = reglas.comprobar(n, orden, leer_vacaciones())
    if fallos:
        return enviar(url, chat, f"NO se puede, {quien}: " + "; ".join(fallos) + ".")
    pendientes[chat] = orden
    enviar(url, chat, f"{quien}, del {reglas.dia(desde):%d/%m/%Y} al {reglas.dia(hasta):%d/%m/%Y}: "
                      f"{dias} días laborables (sin festivos). ¿Son definitivas?",
           [{"text": "Sí", "callback_data": "si"}, {"text": "No", "callback_data": "no"}])


def confirmar(url, n, chat, quien):
    orden = pendientes.pop(chat, None)
    if not orden:
        return enviar(url, chat, "No tengo nada pendiente de confirmar.")
    apuntadas = leer_vacaciones()
    dias, fallos = reglas.comprobar(n, orden, apuntadas)       # otra vez: puede haber cambiado algo
    if fallos:
        return enviar(url, chat, "Mientras tanto ha cambiado algo y ya NO se puede: " + "; ".join(fallos) + ".")
    antes = cuadrante(n, apuntadas)
    apuntadas.append({"quien": orden["quien"], "desde": orden["desde"], "hasta": orden["hasta"]})
    guardar_vacaciones(apuntadas)
    despues = cuadrante(n, apuntadas)
    enviar(url, chat, f"Apuntado: {dias} días. Te quedan {reglas.quedan(n, quien, apuntadas, reglas.dia(orden['desde']).year)} "
                      f"este año.")
    cambios = reglas.avisos(antes, despues)
    if not cambios:
        return
    chats = n.get("chat_telegram", {})
    resumen = "\n".join(f"semana {s:%d/%m}: ahora {entra or 'NADIE'} (antes {sale})" for s, entra, sale in cambios)
    for jefe in n.get("jefes", []):                              # los jefes, todo
        if chats.get(jefe):
            enviar(url, chats[jefe], f"Las vacaciones de {quien} cambian las guardias:\n{resumen}")
    for s, entra, sale in cambios:                               # y solo los afectados
        if entra and chats.get(entra) and entra not in n.get("jefes", []):
            enviar(url, chats[entra], f"{entra}: la semana del {s:%d/%m} ahora te toca la guardia a ti.")
        if sale and chats.get(sale) and sale not in n.get("jefes", []):
            enviar(url, chats[sale], f"{sale}: la semana del {s:%d/%m} ya no te toca la guardia.")


def mensaje(url, n, chat, quien, texto):
    partes = texto.split()
    if texto.startswith("/start"):
        return enviar(url, chat, f"Hola, {quien}. Escríbeme por ejemplo «me cojo del 7 al 11 de diciembre», "
                                 "o usa /dias, /guardias o /vacaciones 2026-12-07 2026-12-11.")
    if texto.startswith("/dias"):
        return enviar(url, chat, f"{quien}, te quedan {reglas.quedan(n, quien, leer_vacaciones(), date.today().year)} días este año.")
    if texto.startswith("/guardias"):
        return enviar(url, chat, texto_guardias(n, leer_vacaciones()))
    if texto.startswith("/vacaciones"):
        try:
            return pedir(url, n, chat, quien, reglas.dia(partes[1]).isoformat(), reglas.dia(partes[2]).isoformat())
        except (IndexError, ValueError):
            return enviar(url, chat, "Así: /vacaciones 2026-12-07 2026-12-11")
    try:
        orden = ia_casa.entender(texto)
    except ia_casa.IANoResponde as e:
        return enviar(url, chat, f"Ahora no te entiendo: {e}. Prueba luego, o usa /vacaciones, /dias o /guardias.")
    if not orden or orden["accion"] == "nada":
        return enviar(url, chat, "No te he entendido. Prueba: «me cojo del 7 al 11 de diciembre», o /vacaciones 2026-12-07 2026-12-11.")
    if orden["accion"] == "ver_dias":
        return mensaje(url, n, chat, quien, "/dias")
    if orden["accion"] == "ver_guardias":
        return mensaje(url, n, chat, quien, "/guardias")
    pedir(url, n, chat, quien, orden["desde"], orden["hasta"])


def escuchar():
    if not (CARPETA / ".env").exists():
        sys.exit("ERROR: no encuentro el archivo .env. Copia .env.ejemplo como .env y rellénalo.")
    token = os.getenv("TELEGRAM_TOKEN", "")
    if not token or "TU_" in token:
        sys.exit("ERROR: falta TELEGRAM_TOKEN en el .env (te la da @BotFather).")
    n = reglas.leer_normas()
    url = API.format(token)
    quien_es = {str(c): p for p, c in n.get("chat_telegram", {}).items() if c}
    print(f"Secretario en marcha: {len(quien_es)} personas con chat. Ctrl+C para parar.")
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
                requests.post(url + "answerCallbackQuery", data={"callback_query_id": q["id"]}, timeout=30)
                chat, boton, texto = str(q["message"]["chat"]["id"]), q["data"], None
            elif "message" in u and "text" in u["message"]:
                chat, boton, texto = str(u["message"]["chat"]["id"]), None, u["message"]["text"]
            else:
                continue
            quien = quien_es.get(chat)
            if not quien:
                print(f"Mensaje de un chat que no está en normas.json: {chat}. Si es de tu equipo, ponlo en chat_telegram.")
                continue
            try:
                if boton == "si":
                    confirmar(url, n, chat, quien)
                elif boton == "no":
                    pendientes.pop(chat, None)
                    enviar(url, chat, "Vale, no apunto nada.")
                else:
                    mensaje(url, n, chat, quien, texto)
            except Exception as e:                      # un mensaje raro no tumba el secretario
                print(f"Fallo con el mensaje de {quien}: {e}")
                enviar(url, chat, "Algo ha fallado. Prueba otra vez.")


if __name__ == "__main__":
    try:
        escuchar()
    except KeyboardInterrupt:
        print("\nParado.")
