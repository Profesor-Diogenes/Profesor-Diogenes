"""Lo que comparten lector.py y barrida.py: leer el .env y canales.txt, guardar en SQLite
y montar el resumen que te llega por Telegram.

Todo se guarda en la carpeta datos/ (se crea sola):
  datos/discord.db   la base de datos (un archivo SQLite)
  datos/adjuntos/    las fotos y archivos de los mensajes
"""
import os
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")  # que ✔ y ✗ no rompan nada en una consola antigua de Windows

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
HORA_RESUMEN = os.getenv("HORA_RESUMEN", "22:00").strip()
ZONA_HORARIA = os.getenv("ZONA_HORARIA", "Europe/Madrid").strip()
BAJAR_ADJUNTOS = os.getenv("BAJAR_ADJUNTOS", "si").strip().lower() in ("si", "sí", "1", "true", "yes")
MAX_MB_ADJUNTO = float(os.getenv("MAX_MB_ADJUNTO", "25") or 25)
ESPERA_SEGUNDOS = float(os.getenv("ESPERA_SEGUNDOS", "5") or 5)
MAX_BARRIDA = int(os.getenv("MAX_BARRIDA", "300") or 300)

DATOS = CARPETA / "datos"
ADJUNTOS = DATOS / "adjuntos"
BASE = DATOS / "discord.db"
TELEGRAM_API = "https://api.telegram.org"
MAX_POR_CANAL = 10  # mensajes que se enseñan de cada canal en el resumen (el resto, "y N más")


def ahora():
    """Hora actual en UTC, en texto (así se ordena bien en la base de datos)."""
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def log(texto):
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {texto}", flush=True)


def falta(clave, como):
    sys.exit(f"Falta {clave} en el archivo .env ({como}). Copia .env.ejemplo a .env y rellénalo.")


# ---------------------------------------------------------------- canales elegidos
def leer_canales(archivo=CARPETA / "canales.txt"):
    """Los IDs de canal de canales.txt: uno por línea; lo que va detrás de # es un comentario."""
    if not Path(archivo).exists():
        sys.exit(f"No encuentro {Path(archivo).name}. Crea ese archivo con un ID de canal por línea.")
    ids = set()
    for n, linea in enumerate(Path(archivo).read_text(encoding="utf-8").splitlines(), 1):
        linea = linea.split("#", 1)[0].strip()
        if not linea:
            continue
        if not linea.isdigit():
            sys.exit(f"{Path(archivo).name}, línea {n}: «{linea}» no es un ID de canal (solo números).")
        ids.add(int(linea))
    return ids


# ---------------------------------------------------------------- base de datos
def abrir_base(ruta=None):
    ruta = Path(ruta or BASE)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(ruta)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS mensajes (
            id INTEGER PRIMARY KEY,       -- el ID del mensaje en Discord
            servidor TEXT, canal_id INTEGER, canal TEXT,
            autor TEXT, texto TEXT,
            fecha TEXT,                   -- cuándo se escribió (UTC)
            guardado TEXT,                -- cuándo lo guardamos nosotros (UTC)
            adjuntos TEXT DEFAULT '',     -- archivos bajados, separados por |
            editado TEXT, borrado TEXT    -- cuándo se editó / se borró (vacío si no)
        );
        CREATE TABLE IF NOT EXISTS ediciones (
            mensaje_id INTEGER, fecha TEXT, texto_antes TEXT, texto_nuevo TEXT
        );
        CREATE TABLE IF NOT EXISTS estado (clave TEXT PRIMARY KEY, valor TEXT);
    """)
    return db


def es_elegido(canal, elegidos):
    """Vale el canal elegido y también los hilos que cuelgan de él."""
    return canal.id in elegidos or getattr(canal, "parent_id", None) in elegidos


def guardar_mensaje(db, m):
    """Guarda un mensaje de Discord EN CUANTO LLEGA (commit al momento). Devuelve True si es nuevo."""
    cur = db.execute(
        "INSERT OR IGNORE INTO mensajes (id, servidor, canal_id, canal, autor, texto, fecha, guardado)"
        " VALUES (?,?,?,?,?,?,?,?)",
        (m.id, m.guild.name if m.guild else "", m.channel.id, getattr(m.channel, "name", "") or "",
         m.author.display_name, m.content, m.created_at.isoformat(timespec="seconds"), ahora()))
    db.commit()
    return cur.rowcount == 1


def nombre_seguro(nombre):
    return re.sub(r"[^\w.\-]", "_", nombre)[:100] or "archivo"


async def bajar_adjuntos(db, m):
    """Baja las fotos y archivos del mensaje a datos/adjuntos/<canal>/ y lo apunta en la base."""
    if not BAJAR_ADJUNTOS or not m.attachments:
        return []
    carpeta = ADJUNTOS / str(m.channel.id)
    carpeta.mkdir(parents=True, exist_ok=True)
    bajados = []
    for a in m.attachments:
        if a.size > MAX_MB_ADJUNTO * 1024 * 1024:
            log(f"  adjunto {a.filename} demasiado grande ({a.size / 1048576:.0f} MB), no lo bajo")
            continue
        destino = carpeta / f"{m.id}_{nombre_seguro(a.filename)}"
        try:
            await a.save(destino)
            bajados.append(destino.relative_to(DATOS).as_posix())
        except Exception as e:  # noqa: BLE001 — un adjunto que falla no para el programa
            log(f"  no pude bajar {a.filename}: {e}")
    if bajados:
        db.execute("UPDATE mensajes SET adjuntos=? WHERE id=?", ("|".join(bajados), m.id))
        db.commit()
    return bajados


def apuntar_edicion(db, mensaje_id, texto_nuevo):
    """Apunta una edición sin perder el texto de antes. Devuelve True si había cambio."""
    fila = db.execute("SELECT texto FROM mensajes WHERE id=?", (mensaje_id,)).fetchone()
    if fila is None or fila[0] == texto_nuevo:
        return False  # no lo tenemos, o no cambió el texto (p. ej. Discord añadió la vista previa de un enlace)
    db.execute("INSERT INTO ediciones VALUES (?,?,?,?)", (mensaje_id, ahora(), fila[0], texto_nuevo))
    db.execute("UPDATE mensajes SET texto=?, editado=? WHERE id=?", (texto_nuevo, ahora(), mensaje_id))
    db.commit()
    return True


def apuntar_borrado(db, mensaje_id):
    """Marca el mensaje como borrado. El texto y los adjuntos se quedan: eso es lo que salvamos."""
    cur = db.execute("UPDATE mensajes SET borrado=? WHERE id=? AND borrado IS NULL", (ahora(), mensaje_id))
    db.commit()
    return cur.rowcount == 1


# ---------------------------------------------------------------- resumen por Telegram
def corto(texto, n=150):
    texto = " ".join((texto or "").split())
    return texto if len(texto) <= n else texto[: n - 1] + "…"


def montar_resumen(db, desde):
    """El resumen de todo lo que ha pasado desde 'desde' (UTC), canal por canal."""
    canales = {}
    for cid, servidor, canal in db.execute(
            "SELECT DISTINCT canal_id, servidor, canal FROM mensajes WHERE guardado>? OR editado>? OR borrado>?",
            (desde, desde, desde)):
        canales[cid] = (servidor, canal)
    if not canales:
        return "Discord: hoy no hay nada nuevo en tus canales."
    partes = ["Discord: lo nuevo desde el último resumen"]
    for cid, (servidor, canal) in sorted(canales.items(), key=lambda x: (x[1][0], x[1][1])):
        nuevos = db.execute("SELECT autor, texto, adjuntos FROM mensajes WHERE canal_id=? AND guardado>?"
                            " ORDER BY id", (cid, desde)).fetchall()
        editados = db.execute("SELECT COUNT(*) FROM mensajes WHERE canal_id=? AND editado>?", (cid, desde)).fetchone()[0]
        borrados = db.execute("SELECT autor, texto FROM mensajes WHERE canal_id=? AND borrado>? ORDER BY id",
                              (cid, desde)).fetchall()
        partes.append(f"\n#{canal} ({servidor}): {len(nuevos)} nuevos, {editados} editados, {len(borrados)} borrados")
        for autor, texto, adj in nuevos[:MAX_POR_CANAL]:
            clip = f" [+{len(adj.split('|'))} archivo(s)]" if adj else ""
            partes.append(f"• {autor}: {corto(texto)}{clip}")
        if len(nuevos) > MAX_POR_CANAL:
            partes.append(f"• … y {len(nuevos) - MAX_POR_CANAL} más")
        for autor, texto in borrados[:MAX_POR_CANAL]:
            partes.append(f"✗ borrado ({autor}): {corto(texto, 80)}")
    return "\n".join(partes)


def trozos(texto, maximo=4000):
    """Telegram no admite mensajes de más de 4096 letras: se parte por líneas."""
    salida, actual = [], ""
    for linea in texto.split("\n"):
        while len(linea) > maximo:  # una sola línea larguísima
            if actual:
                salida.append(actual)
                actual = ""
            salida.append(linea[:maximo])
            linea = linea[maximo:]
        if actual and len(actual) + len(linea) + 1 > maximo:
            salida.append(actual)
            actual = ""
        actual = f"{actual}\n{linea}" if actual else linea
    if actual:
        salida.append(actual)
    return salida


def mandar_telegram(texto):
    """Manda el texto SOLO a tu chat (TELEGRAM_CHAT_ID), con la Bot API de Telegram."""
    if not TELEGRAM_TOKEN or "AQUI" in TELEGRAM_TOKEN:
        falta("TELEGRAM_TOKEN", "la clave que te da @BotFather")
    if not TELEGRAM_CHAT_ID.lstrip("-").isdigit():
        falta("TELEGRAM_CHAT_ID", "tu número de chat de Telegram")
    for trozo in trozos(texto):
        r = requests.post(f"{TELEGRAM_API}/bot{TELEGRAM_TOKEN}/sendMessage",
                          data={"chat_id": TELEGRAM_CHAT_ID, "text": trozo}, timeout=30).json()
        if not r.get("ok"):
            raise RuntimeError(f"Telegram dice que no: {r.get('description')}. "
                               "¿Están bien TELEGRAM_TOKEN y TELEGRAM_CHAT_ID? ¿Le has escrito antes a tu bot?")


def resumen_y_enviar(db):
    """Monta el resumen desde el último que se mandó, lo envía y apunta la hora. Devuelve el texto."""
    fila = db.execute("SELECT valor FROM estado WHERE clave='ultimo_resumen'").fetchone()
    desde = fila[0] if fila else ""
    hasta = ahora()
    texto = montar_resumen(db, desde)
    mandar_telegram(texto)
    # Solo si se ha mandado bien se apunta la hora (si falla, mañana sale todo junto)
    db.execute("INSERT OR REPLACE INTO estado VALUES ('ultimo_resumen', ?)", (hasta,))
    db.commit()
    return texto
