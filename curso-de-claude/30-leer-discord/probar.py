"""Prueba el lector SIN conectarse a Discord y SIN mandar nada a Telegram.

Le pasa a discord.py mensajes de EJEMPLO con el mismo formato que manda Discord
(un servidor inventado con tres canales: #anuncios y #avisos elegidos, #juegos no)
y comprueba que:
  - lo de #juegos ni se guarda,
  - cada mensaje se guarda en cuanto llega, con su archivo,
  - una edición apunta el texto de antes y el nuevo,
  - un borrado marca el mensaje, pero lo guardado se queda,
y al final enseña el resumen que te llegaría por Telegram.

Uso:  python probar.py      (usa una carpeta temporal: no toca tu datos/)
"""
import asyncio
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import discord
from discord.utils import time_snowflake

import comun
import lector

SERVIDOR = 999999999999999999
ANUNCIOS, AVISOS, JUEGOS = 111111111111111111, 222222222222222222, 333333333333333333
ELEGIDOS = {ANUNCIOS, AVISOS}
_n = 0


def nuevo_id():
    """Un ID de mensaje como los de Discord (lleva dentro la hora)."""
    global _n
    _n += 1
    return time_snowflake(datetime.now(timezone.utc)) + _n


def servidor_de_ejemplo():
    canales = [{"id": str(c), "type": 0, "name": n, "position": i, "permission_overwrites": []}
               for i, (c, n) in enumerate([(ANUNCIOS, "anuncios"), (AVISOS, "avisos"), (JUEGOS, "juegos")])]
    return {"id": str(SERVIDOR), "name": "Club de Lectura (ejemplo)", "channels": canales, "roles": [],
            "members": [], "member_count": 3, "threads": []}


def mensaje(mid, canal, autor, texto, adjuntos=(), url_base="https://cdn.ejemplo.invalid"):
    """Un mensaje con el formato JSON que manda Discord por su conexión en directo."""
    return {
        "id": str(mid), "channel_id": str(canal), "guild_id": str(SERVIDOR), "type": 0,
        "author": {"id": str(abs(hash(autor)) % 10**17 + 10**17), "username": autor, "global_name": autor,
                   "discriminator": "0", "avatar": None},
        "content": texto, "timestamp": datetime.now(timezone.utc).isoformat(), "edited_timestamp": None,
        "tts": False, "mention_everyone": False, "mentions": [], "mention_roles": [], "embeds": [],
        "pinned": False,
        "attachments": [{"id": str(mid + i + 1), "filename": f, "size": 2048, "url": f"{url_base}/{f}",
                         "proxy_url": f"{url_base}/{f}"} for i, f in enumerate(adjuntos)],
    }


async def montar(db):
    """Un lector de verdad (el de lector.py) pero sin conectar: solo le inyectamos los eventos."""
    bot = lector.crear_bot(ELEGIDOS, db)
    await bot._async_setup_hook()  # prepara discord.py por dentro sin conectarse
    bot._connection._add_guild_from_data(servidor_de_ejemplo())
    return bot


async def esperar():
    await asyncio.sleep(0.3)  # discord.py atiende cada evento en una tarea aparte


async def main():
    tmp = Path(tempfile.mkdtemp(prefix="prueba_discord_"))
    comun.DATOS, comun.ADJUNTOS = tmp, tmp / "adjuntos"
    db = comun.abrir_base(tmp / "discord.db")
    bot = await montar(db)

    async def cdn_falso(url):  # en vez de bajar el archivo de Discord
        return b"%PDF-1.4 archivo de ejemplo"
    bot.http.get_from_cdn = cdn_falso
    gw = bot._connection  # lo que recibe discord.py de Discord

    m1, m2, m3 = nuevo_id(), nuevo_id(), nuevo_id()
    gw.parse_message_create(mensaje(m1, ANUNCIOS, "ana", "Reunión el jueves a las 19:00"))
    gw.parse_message_create(mensaje(m2, AVISOS, "luis", "Os dejo el resumen", ["resumen.pdf"]))
    gw.parse_message_create(mensaje(m3, JUEGOS, "pepe", "¿Quién juega esta noche?"))
    await esperar()
    filas = db.execute("SELECT canal, texto, adjuntos FROM mensajes ORDER BY id").fetchall()
    print("Guardado al momento:", filas)
    assert [f[0] for f in filas] == ["anuncios", "avisos"], "se ha guardado un canal no elegido"
    assert filas[1][2].endswith("resumen.pdf") and (tmp / filas[1][2]).exists(), "no se bajó el adjunto"

    gw.parse_message_update(mensaje(m1, ANUNCIOS, "ana", "Reunión el jueves a las 20:00"))
    gw.parse_message_update(mensaje(m3, JUEGOS, "pepe", "¿Quién juega mañana?"))
    gw.parse_message_delete({"id": str(m2), "channel_id": str(AVISOS), "guild_id": str(SERVIDOR)})
    gw.parse_message_delete({"id": str(m3), "channel_id": str(JUEGOS), "guild_id": str(SERVIDOR)})
    await esperar()
    ed = db.execute("SELECT texto_antes, texto_nuevo FROM ediciones").fetchall()
    bo = db.execute("SELECT canal, texto, borrado IS NOT NULL FROM mensajes WHERE id=?", (m2,)).fetchone()
    print("Ediciones:", ed)
    print("Borrado (el texto se queda):", bo)
    assert ed == [("Reunión el jueves a las 19:00", "Reunión el jueves a las 20:00")]
    assert bo == ("avisos", "Os dejo el resumen", 1)
    assert db.execute("SELECT COUNT(*) FROM mensajes WHERE canal='juegos'").fetchone()[0] == 0

    print("\n--- El resumen que te llegaría por Telegram ---")
    print(comun.montar_resumen(db, ""))
    await bot.close()
    print("\nTODO BIEN")


if __name__ == "__main__":
    asyncio.run(main())
