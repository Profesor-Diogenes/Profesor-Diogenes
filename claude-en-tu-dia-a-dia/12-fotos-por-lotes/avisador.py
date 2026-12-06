"""Te manda las fotos al móvil por Telegram, por capítulos, y lee lo que contestas.

Cuando un capítulo tiene ya todas sus fotos (nada en la cola, en repetir ni en un lote
sin recoger), el bot te las manda en álbumes de diez, cada una con su número y con lo
que tenía que salir. Tú contestas:
  vale                      -> capítulo aprobado
  4 que la regadera sea azul -> la foto 4 va a repetir/ con esa corrección (solo esa)
  huerta 4 más luz          -> lo mismo, diciendo el capítulo (si tienes varios a la vez)
Solo hace caso a TU chat (TELEGRAM_CHAT_ID del .env).

Uso:  python avisador.py            -> pregunta cada minuto (Ctrl+C para pararlo)
      python avisador.py --una-vez  -> mira una vez y termina
"""
import json
import os
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
MI_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
API = f"https://api.telegram.org/bot{TOKEN}/"
CAPS, COLA, REPETIR, ENVIADAS = (CARPETA / d for d in ("capitulos", "cola", "repetir", "enviadas"))
ESTADO = CARPETA / "avisador_estado.json"
FOTOS = (".png", ".jpg", ".jpeg")


def leer(f, defecto=None):
    f = Path(f)
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else defecto


def escribir(f, datos):
    Path(f).write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")


def telegram(metodo, **kw):
    r = requests.post(API + metodo, timeout=90, **kw).json()
    if not r.get("ok"):
        raise SystemExit(f"Telegram dice que no ({metodo}): {r.get('description')}. "
                         "¿Están bien TELEGRAM_TOKEN y TELEGRAM_CHAT_ID en el .env?")
    return r["result"]


def fotos(cap):
    return sorted(f for f in (CAPS / cap).iterdir() if f.suffix.lower() in FOTOS)


def escenas_de(carpeta, cap):
    return [f for f in carpeta.glob("*.json") if (leer(f) or {}).get("capitulo") == cap]


def listo(cap):
    """Todas sus fotos han llegado: nada esperando en la cola, en repetir ni en un lote."""
    if escenas_de(COLA, cap) or escenas_de(REPETIR, cap):
        return False
    if any(leer(f).get("estado") == "enviada" for f in escenas_de(ENVIADAS, cap)):
        return False
    return bool(fotos(cap))


def mandar(cap, estado):
    fs = fotos(cap)
    claves = [f.stem for f in fs]
    for i in range(0, len(fs), 10):  # álbumes de diez
        grupo = fs[i:i + 10]
        media, adjuntos = [], {}
        for n, f in enumerate(grupo, i + 1):
            texto = (leer(ENVIADAS / f"{f.stem}.json") or {}).get("texto", "")
            media.append({"type": "photo", "media": f"attach://f{n}", "caption": f"{n} · {texto}"[:1000]})
            adjuntos[f"f{n}"] = (f.name, f.read_bytes())
        if len(media) == 1:  # Telegram no hace álbumes de una sola foto
            telegram("sendPhoto", data={"chat_id": MI_CHAT, "caption": media[0]["caption"]},
                     files={"photo": next(iter(adjuntos.values()))})
        else:
            telegram("sendMediaGroup", data={"chat_id": MI_CHAT, "media": json.dumps(media, ensure_ascii=False)},
                     files=adjuntos)
        print(f"Álbum {cap} {i + 1}-{i + len(grupo)} enviado.")
    fallos = [f.stem for f in escenas_de(ENVIADAS, cap) if leer(f).get("estado") == "fallo"]
    aviso = f"{cap}: {len(fs)} fotos. Contesta «vale» o el número de la mala y qué cambiar."
    if fallos:
        aviso += f"\nSin foto (mira fallos.txt): {', '.join(sorted(fallos))}."
    telegram("sendMessage", data={"chat_id": MI_CHAT, "text": aviso})
    escribir(CAPS / cap / ".avisado", claves)  # los números que has visto, por si luego cambia algo
    estado["ultimo"] = cap


def responder(texto):
    telegram("sendMessage", data={"chat_id": MI_CHAT, "text": texto})


def entender(texto, estado):
    partes = texto.strip().split(maxsplit=1)
    if not partes:
        return
    cap = estado.get("ultimo")
    if partes[0].lower() != "vale" and not partes[0].isdigit() and (CAPS / partes[0] / ".avisado").exists():
        cap, texto = partes[0], (partes[1] if len(partes) > 1 else "")
        partes = texto.strip().split(maxsplit=1)
    if not cap or not partes:
        return
    if partes[0].lower() == "vale":
        (CAPS / cap / ".aprobado").write_text(time.strftime("%Y-%m-%d %H:%M"), encoding="utf-8")
        print(f"{cap} aprobado.")
        responder(f"{cap} aprobado.")
        return
    if not partes[0].isdigit():
        responder("No te entiendo. Escribe «vale» o el número de la foto mala y qué cambiar, p. ej.: 4 más luz")
        return
    claves = leer(CAPS / cap / ".avisado", [])
    n = int(partes[0])
    if not 1 <= n <= len(claves):
        responder(f"En {cap} no hay foto {n}.")
        return
    clave = claves[n - 1]
    escena = leer(ENVIADAS / f"{clave}.json")
    correccion = partes[1].strip() if len(partes) > 1 else ""
    if correccion:
        escena["texto"] = f"{escena['texto']} {correccion}"
    if "mano" in correccion.lower() or "brazo" in correccion.lower():
        escena["manos"] = True  # el estudio añade: exactamente dos manos y dos brazos
    escena["estado"] = "repetir"
    escribir(REPETIR / f"{clave}.json", escena)
    print(f"Foto {n} ({clave}) -> repetir/ con: {escena['texto']}")
    responder(f"Foto {n} a repetir. Irá sola en el siguiente lote.")


def leer_respuestas(estado):
    r = requests.get(API + "getUpdates", params={"offset": estado.get("offset", 0), "timeout": 5}, timeout=30).json()
    for u in r.get("result", []):
        estado["offset"] = u["update_id"] + 1
        m = u.get("message") or {}
        chat = str(m.get("chat", {}).get("id", ""))
        if chat != MI_CHAT:
            if not MI_CHAT or MI_CHAT.startswith("TU_"):
                print(f"Si eres tú, pon TELEGRAM_CHAT_ID={chat} en el .env")
            continue  # a cualquier otro, ni caso
        entender(m.get("text") or "", estado)


def una_vuelta():
    estado = leer(ESTADO, {})
    sin_chat = not MI_CHAT or MI_CHAT.startswith("TU_")
    if sin_chat:
        print("Aún no sé tu chat: escríbele algo al bot y mira lo que sale aquí.")
    elif CAPS.exists():
        for d in sorted(p for p in CAPS.iterdir() if p.is_dir()):
            if not (d / ".avisado").exists() and listo(d.name):
                mandar(d.name, estado)
    leer_respuestas(estado)
    escribir(ESTADO, estado)


if __name__ == "__main__":
    if not TOKEN or TOKEN.startswith("TU_"):
        sys.exit("Falta TELEGRAM_TOKEN en el .env (copia .env.ejemplo a .env).")
    print("Avisador en marcha. Ctrl+C para pararlo." if "--una-vez" not in sys.argv else "Mirando una vez…")
    while True:
        una_vuelta()
        if "--una-vez" in sys.argv:
            break
        time.sleep(60)
