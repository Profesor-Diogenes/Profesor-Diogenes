"""Bot OFICIAL de Discord que lee solo los canales que tú eliges.

- Queda conectado y recibe al momento cada mensaje nuevo, cada edición y cada borrado.
- Guarda cada mensaje EN CUANTO LLEGA (SQLite), con sus fotos y archivos.
- Si un mensaje se edita, apunta el texto de antes y el nuevo. Si se borra, lo marca, pero no lo quita.
- Cada noche, a la HORA_RESUMEN del .env, te manda por Telegram un resumen de lo nuevo, canal por canal.
- Los canales que no están en canales.txt, ni los mira.

Uso:  python lector.py           -> arranca el bot (Ctrl+C para pararlo)
      python lector.py ver       -> enseña en pantalla el resumen que saldría ahora (no manda nada)
      python lector.py resumen   -> manda ya el resumen por Telegram (sin esperar a la noche)
"""
import asyncio
import sys
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import discord

import comun
from comun import log


def zona_y_hora():
    try:
        zona = ZoneInfo(comun.ZONA_HORARIA)
    except (ZoneInfoNotFoundError, ValueError):
        sys.exit(f"No conozco la zona horaria «{comun.ZONA_HORARIA}». Pon por ejemplo Europe/Madrid "
                 "(en Windows, instala antes: pip install tzdata).")
    try:
        h, m = (int(x) for x in comun.HORA_RESUMEN.split(":"))
        assert 0 <= h < 24 and 0 <= m < 60
    except (ValueError, AssertionError):
        sys.exit(f"HORA_RESUMEN=«{comun.HORA_RESUMEN}» no vale. Ponla así: 22:00")
    return zona, h, m


def crear_bot(elegidos, db):
    intents = discord.Intents.default()  # servidores y mensajes
    intents.message_content = True       # el texto de los mensajes (hay que activarlo también en el portal)
    bot = discord.Client(intents=intents)

    @bot.event
    async def setup_hook():
        bot.loop.create_task(cada_noche())

    @bot.event
    async def on_ready():
        log(f"Conectado como {bot.user}. Canales que veo (✔ = elegido en canales.txt):")
        vistos = set()
        for g in bot.guilds:
            log(f"  Servidor «{g.name}»")
            for c in g.text_channels:
                vistos.add(c.id)
                log(f"    {'✔' if c.id in elegidos else ' '} {c.id}  #{c.name}")
        for cid in sorted(elegidos - vistos):
            log(f"  OJO: el canal {cid} de canales.txt no lo veo. ¿Está bien el ID? ¿Tiene el bot permiso para verlo?")
        log(f"Escuchando {len(elegidos & vistos)} canales. Resumen por Telegram cada día a las {comun.HORA_RESUMEN}.")

    @bot.event
    async def on_message(m):
        if not comun.es_elegido(m.channel, elegidos):
            return  # canal no elegido: ni se guarda
        if comun.guardar_mensaje(db, m):  # primero el texto, al momento
            log(f"nuevo     #{m.channel} {m.author.display_name}: {comun.corto(m.content, 60)}")
            bajados = await comun.bajar_adjuntos(db, m)  # luego las fotos y archivos
            for f in bajados:
                log(f"  adjunto guardado: {f}")

    @bot.event
    async def on_raw_message_edit(p):
        # "raw" = llega aunque el mensaje sea de antes de arrancar el bot
        m = p.message
        if not comun.es_elegido(m.channel, elegidos):
            return
        if comun.guardar_mensaje(db, m):  # no lo teníamos: se guarda ya, tal como está ahora
            log(f"guardado (llegó editado) #{m.channel}: {comun.corto(m.content, 60)}")
            await comun.bajar_adjuntos(db, m)
        elif comun.apuntar_edicion(db, m.id, m.content):
            log(f"editado   #{m.channel} {m.author.display_name}: {comun.corto(m.content, 60)}")

    @bot.event
    async def on_raw_message_delete(p):
        # Solo cambia algo si el mensaje está en nuestra base (es decir, si es de un canal elegido)
        if comun.apuntar_borrado(db, p.message_id):
            log(f"borrado   mensaje {p.message_id} (lo guardado se queda)")

    @bot.event
    async def on_raw_bulk_message_delete(p):
        for mid in p.message_ids:
            if comun.apuntar_borrado(db, mid):
                log(f"borrado   mensaje {mid} (borrado en bloque; lo guardado se queda)")

    async def cada_noche():
        zona, h, mi = zona_y_hora()
        while True:
            ya = datetime.now(zona)
            toca = ya.replace(hour=h, minute=mi, second=0, microsecond=0)
            if toca <= ya:
                toca += timedelta(days=1)
            await asyncio.sleep(max(1, toca.timestamp() - time.time()))
            try:
                texto = await asyncio.to_thread(enviar_resumen)
                log(f"Resumen mandado por Telegram ({len(texto)} letras).")
            except Exception as e:  # noqa: BLE001 — si falla hoy, mañana va todo junto
                log(f"No pude mandar el resumen: {e}")

    return bot


def enviar_resumen():
    db = comun.abrir_base()  # conexión propia: este trabajo va en otro hilo
    try:
        return comun.resumen_y_enviar(db)
    finally:
        db.close()


def main():
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden == "ver":
        db = comun.abrir_base()
        fila = db.execute("SELECT valor FROM estado WHERE clave='ultimo_resumen'").fetchone()
        print(comun.montar_resumen(db, fila[0] if fila else ""))
        return
    if orden == "resumen":
        print(enviar_resumen())
        print("\nMandado por Telegram.")
        return
    if orden:
        sys.exit(__doc__)

    if not comun.DISCORD_TOKEN or "AQUI" in comun.DISCORD_TOKEN:
        comun.falta("DISCORD_TOKEN", "la clave del bot que sale en el portal de desarrolladores de Discord")
    if not comun.TELEGRAM_TOKEN or "AQUI" in comun.TELEGRAM_TOKEN:
        comun.falta("TELEGRAM_TOKEN", "la clave que te da @BotFather")
    if not comun.TELEGRAM_CHAT_ID.lstrip("-").isdigit():
        comun.falta("TELEGRAM_CHAT_ID", "tu número de chat de Telegram")
    elegidos = comun.leer_canales()
    if not elegidos:
        sys.exit("canales.txt está vacío. Pon al menos un ID de canal (y arranca otra vez).")
    zona_y_hora()  # para avisar ya si la hora o la zona están mal
    bot = crear_bot(elegidos, comun.abrir_base())
    try:
        bot.run(comun.DISCORD_TOKEN)
    except discord.PrivilegedIntentsRequired:
        sys.exit("Discord no deja leer el texto de los mensajes. En el portal de desarrolladores, en la "
                 "página Bot, activa «Message Content Intent» y guarda.")
    except discord.LoginFailure:
        sys.exit("Discord no acepta la clave. Revisa DISCORD_TOKEN en el .env (si dudas, pulsa Reset Token "
                 "en la página Bot del portal y pega la nueva).")


if __name__ == "__main__":
    main()
