# Lector de grupos de Telegram con Telethon (Curso de Claude 27).
#
# - Entra con una cuenta APARTE (nunca tu número personal), con el api_id y api_hash del .env.
# - La primera vez Telegram te manda un código; luego queda una sesión guardada en un archivo
#   .session. Ese archivo es la llave de tu casa: no se enseña ni se sube a ningún sitio.
# - Lee SOLO los grupos de grupos.txt y guarda cada mensaje con su fecha en mensajes.db (SQLite).
# - NUNCA escribe en ningún grupo: en este programa no hay ninguna orden de enviar.
# - Si no estás dentro de algún grupo de la lista, se une sin prisas: como mucho uno por hora.
#
# Uso:  python lector.py        (para pararlo, Ctrl+C)

import asyncio
import os
import re
import sqlite3
import sys

from dotenv import load_dotenv
from telethon import TelegramClient, errors, events
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import ImportChatInviteRequest

ARCHIVO_GRUPOS = "grupos.txt"
BASE_DATOS = "mensajes.db"
ESPERA_ENTRE_UNIONES = 3600  # segundos: como mucho un grupo nuevo por hora


def salir(texto):
    print("ERROR:", texto)
    sys.exit(1)


def leer_config():
    if not os.path.exists(".env"):
        salir("no encuentro el archivo .env. Copia .env.ejemplo como .env y rellénalo.")
    load_dotenv()
    api_id = os.getenv("API_ID", "")
    api_hash = os.getenv("API_HASH", "")
    telefono = os.getenv("TELEFONO", "")
    if not api_id.isdigit():
        salir("API_ID tiene que ser el número que te dio my.telegram.org.")
    if not api_hash or "TU_" in api_hash:
        salir("falta API_HASH en el .env (lo sacas en my.telegram.org).")
    if not telefono or "TU_" in telefono:
        salir("falta TELEFONO en el .env: el de la cuenta APARTE, con prefijo (+34...).")
    return int(api_id), api_hash, telefono, os.getenv("SESION", "lectora")


def leer_grupos(ruta=ARCHIVO_GRUPOS):
    if not os.path.exists(ruta):
        salir(f"no encuentro {ruta}. Pon un grupo por línea (@nombre o enlace t.me).")
    grupos = []
    for linea in open(ruta, encoding="utf-8"):
        linea = linea.strip()
        if linea and not linea.startswith("#"):
            grupos.append(linea)
    if not grupos:
        salir(f"{ruta} está vacío. Pon un grupo por línea.")
    return grupos


def abrir_db(ruta=BASE_DATOS):
    db = sqlite3.connect(ruta)
    db.execute("""CREATE TABLE IF NOT EXISTS mensajes (
        cuenta TEXT, grupo TEXT, grupo_id INTEGER, mensaje_id INTEGER,
        fecha TEXT, texto TEXT, UNIQUE (grupo_id, mensaje_id))""")
    db.commit()
    return db


def guardar(db, cuenta, grupo, grupo_id, mensaje_id, fecha, texto):
    db.execute("INSERT OR IGNORE INTO mensajes VALUES (?,?,?,?,?,?)",
               (cuenta, grupo, grupo_id, mensaje_id, fecha, texto))
    db.commit()


def enlace_de_invitacion(grupo):
    """Si es un enlace privado (t.me/+xxxx o t.me/joinchat/xxxx), devuelve el código."""
    m = re.search(r"t\.me/(?:\+|joinchat/)([\w-]+)", grupo)
    return m.group(1) if m else None


def nombre_de(chat):
    return getattr(chat, "title", None) or getattr(chat, "username", None) or str(chat.id)


async def unirse_poco_a_poco(cliente, pendientes, ids):
    """Se une a los grupos pendientes, uno cada ESPERA_ENTRE_UNIONES segundos."""
    for i, grupo in enumerate(pendientes):
        if i > 0:
            print(f"Espero {ESPERA_ENTRE_UNIONES // 60} min antes de unirme al siguiente grupo...")
            await asyncio.sleep(ESPERA_ENTRE_UNIONES)
        try:
            codigo = enlace_de_invitacion(grupo)
            if codigo:
                r = await cliente(ImportChatInviteRequest(codigo))
                chat = r.chats[0]
            else:
                chat = await cliente.get_entity(grupo)
                await cliente(JoinChannelRequest(chat))
            ids.add(await cliente.get_peer_id(chat))
            print(f"Unida a {nombre_de(chat)}. A partir de ahora también lo leo.")
        except errors.FloodWaitError as e:
            print(f"Telegram pide esperar {e.seconds} s. No me uno a nada más hoy.")
            return
        except Exception as e:  # grupo que no existe, enlace caducado...
            print(f"No he podido unirme a {grupo}: {e}")


async def principal(cliente, grupos, db, cuenta, telefono):
    # La primera vez pide el código que te llega por Telegram (y tu contraseña si tienes
    # la verificación en dos pasos). Después usa el archivo .session y ya no lo pide.
    await cliente.start(phone=telefono)

    ids, pendientes = set(), []
    for grupo in grupos:
        try:
            chat = await cliente.get_entity(grupo)
        except Exception:
            chat = None
        if chat is None or getattr(chat, "left", False):
            pendientes.append(grupo)  # no estoy dentro todavía
        else:
            ids.add(await cliente.get_peer_id(chat))
            print(f"Leyendo: {nombre_de(chat)}")

    @cliente.on(events.NewMessage())
    async def apuntar(ev):
        if ev.chat_id not in ids:  # solo los grupos de tu lista
            return
        chat = await ev.get_chat()
        guardar(db, cuenta, nombre_de(chat), ev.chat_id, ev.id,
                ev.date.isoformat(), ev.raw_text or "")
        print(f"[{ev.date:%H:%M:%S}] {nombre_de(chat)}: {(ev.raw_text or '')[:60]}")
        # Aquí no se contesta nada: solo se lee y se apunta.

    if pendientes:
        print(f"No estoy dentro de {len(pendientes)} grupo(s): me uniré como mucho a uno por hora.")
        tarea_unirse = asyncio.ensure_future(unirse_poco_a_poco(cliente, pendientes, ids))
    print(f"En marcha: {len(ids)} grupo(s) leyéndose, guardando en {BASE_DATOS}. Ctrl+C para parar.")
    await cliente.run_until_disconnected()


def main():
    api_id, api_hash, telefono, sesion = leer_config()
    grupos = leer_grupos()
    db = abrir_db()

    async def arrancar():
        cliente = TelegramClient(sesion, api_id, api_hash)
        await principal(cliente, grupos, db, sesion, telefono)

    try:
        asyncio.run(arrancar())
    except KeyboardInterrupt:
        print("\nParado.")


if __name__ == "__main__":
    main()
