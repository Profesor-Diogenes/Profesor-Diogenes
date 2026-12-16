"""(Opcional) Una pasada por los canales elegidos para bajar lo que se escribió mientras
el bot estaba apagado. Usa el MISMO bot oficial, y va despacio: ESPERA_SEGUNDOS entre
petición y petición (cada petición trae hasta 100 mensajes).

- Si de un canal ya tienes mensajes guardados, baja solo los posteriores al último.
- Si no tienes ninguno, baja los MAX_BARRIDA más recientes (300 si no lo cambias).
- Lo que ya estaba guardado no se repite.

Uso:  python barrida.py      (termina sola al acabar)
Puedes ponerla una vez al día, igual que el resumen (ver README).
"""
import asyncio
import sys

import discord

import comun
from comun import log


async def pedir(canal, **kw):
    return [m async for m in canal.history(limit=100, **kw)]  # una petición a Discord


async def guardar_lote(db, mensajes):
    nuevos = 0
    for m in mensajes:
        if comun.guardar_mensaje(db, m):
            nuevos += 1
            await comun.bajar_adjuntos(db, m)
    return nuevos


async def barrer(bot, elegidos, db, espera=None, maximo=None):
    espera = comun.ESPERA_SEGUNDOS if espera is None else espera
    maximo = comun.MAX_BARRIDA if maximo is None else maximo
    total = 0
    for i, cid in enumerate(sorted(elegidos)):
        if i:
            await asyncio.sleep(espera)
        try:
            canal = bot.get_channel(cid) or await bot.fetch_channel(cid)
        except (discord.NotFound, discord.Forbidden):
            log(f"Canal {cid}: no lo encuentro o el bot no tiene permiso. Lo salto.")
            continue
        ultimo = db.execute("SELECT MAX(id) FROM mensajes WHERE canal_id=?", (cid,)).fetchone()[0]
        nuevos = vistos = peticiones = 0
        try:
            if ultimo:  # ya tenemos algo: solo lo posterior, del más viejo al más nuevo
                while vistos < maximo:
                    if peticiones:
                        await asyncio.sleep(espera)
                    lote = await pedir(canal, after=discord.Object(id=ultimo), oldest_first=True)
                    peticiones += 1
                    vistos += len(lote)
                    nuevos += await guardar_lote(db, lote)
                    if len(lote) < 100:
                        break
                    ultimo = lote[-1].id
            else:  # primera vez: los más recientes, hacia atrás
                antes = None
                while vistos < maximo:
                    if peticiones:
                        await asyncio.sleep(espera)
                    lote = await pedir(canal, before=antes) if antes else await pedir(canal)
                    peticiones += 1
                    vistos += len(lote)
                    nuevos += await guardar_lote(db, lote)
                    if len(lote) < 100:
                        break
                    antes = discord.Object(id=lote[-1].id)
        except discord.Forbidden:
            log(f"#{canal}: el bot no tiene permiso de «Leer el historial de mensajes». Lo salto.")
            continue
        log(f"#{canal}: {nuevos} mensajes nuevos guardados ({peticiones} peticiones)")
        total += nuevos
    log(f"Barrida terminada: {total} mensajes nuevos.")
    return total


def main():
    if not comun.DISCORD_TOKEN or "AQUI" in comun.DISCORD_TOKEN:
        comun.falta("DISCORD_TOKEN", "la clave del bot que sale en el portal de desarrolladores de Discord")
    elegidos = comun.leer_canales()
    if not elegidos:
        sys.exit("canales.txt está vacío. Pon al menos un ID de canal.")
    intents = discord.Intents.default()
    intents.message_content = True
    bot = discord.Client(intents=intents)

    @bot.event
    async def on_ready():
        try:
            await barrer(bot, elegidos, comun.abrir_base())
        finally:
            await bot.close()

    try:
        bot.run(comun.DISCORD_TOKEN)
    except discord.PrivilegedIntentsRequired:
        sys.exit("Activa «Message Content Intent» en la página Bot del portal de desarrolladores.")
    except discord.LoginFailure:
        sys.exit("Discord no acepta la clave. Revisa DISCORD_TOKEN en el .env.")


if __name__ == "__main__":
    main()
