# El resumen de tus grupos: solo lo nuevo, sin paja ni repetidos, leído por un modelo LOCAL
# (Ollama, en tu ordenador) en lotes de 25 con tu tema. Ni una línea inventada.
#
#  1. Baja lo nuevo de cada grupo de grupos.txt desde la última vez (Telegram con Telethon, SOLO LEE;
#     y si quieres, Discord desde lo que guarda el bot oficial del Curso 30).
#     Antes de leer copia tu sesión de Telegram, para no pisar la que ya usas.
#  2. Quita la paja: mensajes muy cortos sin enlace y repetidos pegados en varios grupos.
#     Primero los de anuncios y novedades, los fijados y los que llevan enlace.
#  3. Lotes de 25 al modelo local con tu tema (tema.txt). Si no hay nada, tiene que decir: NADA.
#     Cada línea se COMPRUEBA contra el mensaje del que dice salir; si no, se tira.
#  4. Si el modelo no responde, NO avanza: esos mensajes se reintentan en la siguiente pasada.
#  5. Apunta el resumen en resumen.md: una sección por pasada, con su fecha y cuántos mensajes ha mirado.
#
# Uso:  python resumen.py --entrar     -> la primera vez, si no usas la sesión del Curso 27
#       python resumen.py              -> una pasada (prográmala dos veces al día)
#       python resumen.py --ejemplo    -> con mensajes de ejemplo, sin Telegram (--ejemplo 2: llegan más)

import json
import os
import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
DATOS = CARPETA / "datos"
OLLAMA = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
MODELO = os.getenv("OLLAMA_MODELO", "qwen3:8b")
LOTE = 25
MIN_LETRAS = 40                       # más corto que esto y sin enlace: paja
PRIMERA_VEZ = 200                     # la primera vez, cuántos mensajes hacia atrás por grupo
PRIORIDAD = ("anuncio", "novedad", "news", "announcement")
ENLACE = re.compile(r"https?://[^\s<>()\"']+")

REGLAS = """Eres un filtro. Lees mensajes de grupos y te quedas SOLO con lo que es oro para mí.
MI TEMA:
{tema}

Abajo van mensajes numerados. Por cada cosa que sea oro para mí, escribe UNA línea así:
- [número del mensaje] el dato, en una frase | el enlace tal cual (si lo hay)
REGLA DE ORO: no inventes nada. Cada línea tiene que salir de un mensaje de abajo, con su número y su enlace tal cual.
No rellenes: si solo hay una cosa, una línea. Si no hay nada que sea oro, contesta exactamente: NADA

MENSAJES:
{mensajes}"""


def salir(texto):
    print("ERROR:", texto)
    sys.exit(1)


# ---------- 1. bajar lo nuevo ----------

def leer_grupos():
    ruta = CARPETA / "grupos.txt"
    grupos = [l.strip() for l in ruta.read_text(encoding="utf-8").splitlines()
              if l.strip() and not l.startswith("#")] if ruta.exists() else []
    if not grupos:
        salir("grupos.txt está vacío. Pon un grupo por línea (@nombre o enlace t.me; Discord: discord:ID_DEL_CANAL).")
    return grupos


def ruta_sesion():
    s = os.getenv("SESION_TELEGRAM", "datos/resumen.session")
    p = Path(s) if Path(s).is_absolute() else CARPETA / s
    return p if p.suffix == ".session" else p.with_suffix(".session")


def credenciales():
    api_id, api_hash = os.getenv("API_ID", ""), os.getenv("API_HASH", "")
    if not api_id.isdigit():
        salir("API_ID tiene que ser el número que te dio my.telegram.org (ver README).")
    if not api_hash or "TU_" in api_hash:
        salir("falta API_HASH en el .env (lo sacas en my.telegram.org).")
    return int(api_id), api_hash


def entrar():
    """Solo la primera vez: crea tu sesión de Telegram (te pide el código que te llega a la app)."""
    from telethon.sync import TelegramClient
    api_id, api_hash = credenciales()
    destino = ruta_sesion()
    destino.parent.mkdir(exist_ok=True)
    with TelegramClient(str(destino.with_suffix("")), api_id, api_hash) as tg:
        yo = tg.get_me()
        print(f"Sesión guardada en {destino.name} (cuenta: {yo.first_name}). No la compartas con nadie.")


def bajar_telegram(grupos, estado):
    from telethon.sync import TelegramClient
    api_id, api_hash = credenciales()
    original = ruta_sesion()
    if not original.exists():
        salir(f"no encuentro la sesión {original.name}. Primero: python resumen.py --entrar "
              "(o pon en SESION_TELEGRAM la del Curso 27).")
    DATOS.mkdir(exist_ok=True)
    copia = DATOS / "copia_lectura.session"
    shutil.copy(original, copia)              # la copia: nunca pisas la sesión que ya usas
    out = []
    tg = TelegramClient(str(copia.with_suffix("")), api_id, api_hash)
    try:
        tg.connect()
        if not tg.is_user_authorized():
            salir("la sesión no vale (¿la cerraste desde el móvil?). Repite: python resumen.py --entrar")
        for g in grupos:
            try:
                canal = tg.get_entity(g)
            except (ValueError, TypeError) as e:
                print(f"  OJO: no puedo abrir {g} ({e}). ¿Estás dentro de ese grupo? Me lo salto.")
                continue
            nombre = getattr(canal, "username", None) or getattr(canal, "title", g)
            ultimo = estado.get(g, 0)
            # solo LEE: iter_messages. En este programa no hay ninguna orden de enviar.
            if ultimo:
                lista = list(tg.iter_messages(canal, min_id=ultimo, reverse=True))
            else:                              # la primera vez, solo los últimos, en orden de fecha
                lista = list(tg.iter_messages(canal, limit=PRIMERA_VEZ))[::-1]
            for m in lista:
                out.append({"grupo": g, "canal": str(nombre), "id": m.id, "fecha": m.date.isoformat(),
                            "texto": m.message or "", "responde_a": m.reply_to_msg_id,
                            "fijado": bool(m.pinned)})
    finally:
        tg.disconnect()
        copia.unlink(missing_ok=True)
    return out


def bajar_discord(grupos, estado):
    """Discord: solo con el bot oficial del Curso 30, que ya guarda los mensajes. Aquí solo se leen."""
    if not grupos:
        return []
    ruta = os.getenv("DISCORD_DB", "")
    p = Path(ruta) if Path(ruta).is_absolute() else CARPETA / ruta
    if not ruta or not p.exists():
        salir("para leer Discord pon en DISCORD_DB la base de datos del Curso 30 (datos/discord.db).")
    db = sqlite3.connect(f"file:{p.as_posix()}?mode=ro", uri=True)     # solo lectura
    out = []
    for g in grupos:
        canal_id = int(g.split(":", 1)[1])
        for id_, canal, texto, fecha in db.execute(
                "SELECT id, canal, texto, fecha FROM mensajes WHERE canal_id=? AND id>? "
                "AND (borrado IS NULL OR borrado='') ORDER BY id", (canal_id, estado.get(g, 0))):
            out.append({"grupo": g, "canal": f"#{canal}", "id": id_, "fecha": fecha, "texto": texto or "",
                        "responde_a": None, "fijado": False})
    db.close()
    return out


def bajar_ejemplo(estado, tanda):
    archivos = ["mensajes.json"] + (["nuevos.json"] if tanda >= 2 else [])
    todos = [m for a in archivos for m in json.loads((CARPETA / "ejemplo" / a).read_text(encoding="utf-8"))]
    return [m for m in todos if m["id"] > estado.get(m["grupo"], 0)]


# ---------- 2. quitar la paja ----------

def clave(texto):
    return re.sub(r"\W+", " ", texto.lower()).strip()


def quitar_paja(mensajes):
    vistos, buenos = set(), []
    for m in mensajes:
        t = m["texto"].strip()
        if len(t) < MIN_LETRAS and not ENLACE.search(t):        # muy corto y sin enlace
            continue
        k = clave(t)
        if k in vistos:                                         # el mismo, pegado en otro grupo
            continue
        vistos.add(k)
        buenos.append(m)
    # primero anuncios y novedades, los fijados y los que llevan enlace
    return sorted(buenos, key=lambda m: (not any(p in m["canal"].lower() for p in PRIORIDAD),
                                         not m.get("fijado"), not ENLACE.search(m["texto"])))


# ---------- 3. el modelo local ----------

def preguntar(lote, tema):
    texto = "\n".join(f"[{i}] ({m['canal']}) {m['texto']}" for i, m in enumerate(lote, 1))
    datos = {"model": MODELO, "prompt": REGLAS.format(tema=tema, mensajes=texto), "stream": False,
             "options": {"temperature": 0, "num_ctx": 8192}}
    r = requests.post(f"{OLLAMA}/api/generate", json=datos, timeout=900)
    r.raise_for_status()
    return r.json()["response"].strip()


def comprobar(respuesta, lote):
    """Solo valen las líneas que salen de verdad de un mensaje del lote. Lo demás, fuera."""
    sin_pensar = re.sub(r"<think>.*?</think>", "", respuesta, flags=re.S).strip()
    if sin_pensar.upper().startswith("NADA"):
        return []
    lineas = []
    for l in sin_pensar.splitlines():
        m = re.match(r"\s*[-*•]\s*\[(\d+)\]\s*(.+)", l)
        if not m or not 1 <= int(m.group(1)) <= len(lote):
            continue                                            # sin número de mensaje: no se sabe de dónde sale
        msg = lote[int(m.group(1)) - 1]
        enlaces = [e.rstrip(".,;)") for e in ENLACE.findall(m.group(2))]
        if any(e not in msg["texto"] for e in enlaces):
            continue                                            # enlace inventado: fuera
        dato = ENLACE.sub("", m.group(2).split("|")[0]).strip(" |-")
        if not dato:
            continue
        enlace = enlaces[0] if enlaces else (ENLACE.findall(msg["texto"]) or [""])[0]
        lineas.append(f"- {dato} | {enlace or 'sin enlace'} | {msg['canal']}")
    return lineas


# ---------- la pasada ----------

def pasada(ejemplo=0):
    DATOS.mkdir(exist_ok=True)
    estado_ruta = DATOS / ("estado_ejemplo.json" if ejemplo else "estado.json")
    archivo = CARPETA / ("resumen_ejemplo.md" if ejemplo else "resumen.md")
    estado = json.loads(estado_ruta.read_text(encoding="utf-8")) if estado_ruta.exists() else {}
    tema_ruta = CARPETA / "tema.txt"
    tema = tema_ruta.read_text(encoding="utf-8").strip() if tema_ruta.exists() else ""
    if not tema:
        salir("tema.txt está vacío: escribe qué es oro para ti y qué es paja.")
    if ejemplo:
        mensajes = bajar_ejemplo(estado, ejemplo)
    else:
        grupos = leer_grupos()
        tg = [g for g in grupos if not g.startswith("discord:")]
        dc = [g for g in grupos if g.startswith("discord:")]
        mensajes = (bajar_telegram(tg, estado) if tg else []) + bajar_discord(dc, estado)
    print(f"nuevos desde la última vez: {len(mensajes)}")
    limpios = quitar_paja(mensajes)
    print(f"tras quitar paja y repetidos: {len(limpios)}")
    lineas = []
    for i in range(0, len(limpios), LOTE):
        lote = limpios[i:i + LOTE]
        try:
            lineas += comprobar(preguntar(lote, tema), lote)
        except (requests.RequestException, ValueError, KeyError) as e:
            print(f"la IA de casa no responde ({type(e).__name__}): NO avanzo, se reintenta en la próxima pasada")
            sys.exit(1)
        print(f"  lote {i // LOTE + 1}: {len(lote)} mensajes -> {len(lineas)} líneas hasta ahora")
    for m in mensajes:                       # SOLO ahora se apunta hasta dónde se ha leído
        estado[m["grupo"]] = max(estado.get(m["grupo"], 0), m["id"])
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(archivo, "a", encoding="utf-8") as f:
        f.write(f"\n## {ahora} · {len(mensajes)} mensajes mirados\n")
        f.write("\n".join(lineas) + "\n" if lineas else "nada interesante\n")
    tmp = estado_ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(estado_ruta)
    print(f"apuntado en {archivo.name}: {len(lineas) or 'nada interesante'}" + (" líneas" if lineas else ""))


if __name__ == "__main__":
    if "--ejemplo" in sys.argv:
        resto = sys.argv[sys.argv.index("--ejemplo") + 1:]
        pasada(ejemplo=int(resto[0]) if resto and resto[0].isdigit() else 1)
    else:
        if not (CARPETA / ".env").exists():
            salir("no encuentro el archivo .env. Copia .env.ejemplo como .env y rellénalo.")
        entrar() if "--entrar" in sys.argv else pasada()
