"""Vigilante del buzón de voz: cada mensaje del contestador que llega por correo, a tu Telegram.

Te manda quién llamó, cuándo y el audio como nota de voz (de las que se escuchan con un toque).
- Se salta el correo que solo avisa y no trae audio (el «aviso doble»).
- Apunta cada correo que ya ha tratado: si se reinicia, sigue donde lo dejó.
- La primera vez empieza desde ese momento: no te manda lo viejo del buzón.
- Si el audio no se puede convertir, lo manda como archivo; y si tampoco, un texto
  para que mires el correo. El aviso nunca se pierde.
- El correo le avisa al instante (IDLE) y, por si acaso, repasa cada cinco minutos.
  Si pierde la conexión, lo reintenta al minuto.
- Solo lee: no marca nada como leído, no borra y no mueve correos.

Uso:
    python vigila.py           vigila el buzón (déjalo encendido; Ctrl+C para pararlo)
    python vigila.py ver       enseña los últimos correos del buzón y qué haría con cada uno
    python vigila.py prueba    manda un mensaje de prueba a tu Telegram (o te dice tu número de chat)
"""
import email
import email.policy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

try:
    import requests
    from dotenv import load_dotenv
    from imapclient import IMAPClient
except ImportError:
    sys.exit("Faltan paquetes. Instálalos con:  pip install -r requirements.txt")

CARPETA = Path(__file__).resolve().parent
ESTADO = CARPETA / "tratados.json"
API = "https://api.telegram.org"
REPASO = 300     # segundos: repaso por si acaso, aunque no avise el correo
REINTENTO = 60   # segundos: si se pierde la conexión
EXTENSIONES_AUDIO = (".wav", ".mp3", ".amr", ".ogg", ".opus", ".m4a", ".aac", ".gsm", ".3gp")

load_dotenv(CARPETA / ".env")


def dato(nombre, obligatorio=True):
    valor = os.getenv(nombre, "").strip()
    if obligatorio and (not valor or valor.startswith("TU_")):
        if not (CARPETA / ".env").exists():
            sys.exit("No encuentro el archivo .env: copia .env.ejemplo como .env y rellena tus datos.")
        sys.exit(f"Falta {nombre} en el .env.")
    return valor


def log(texto):
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {texto}", flush=True)


# ---------- Telegram ----------

def telegram(metodo, datos, archivo=None):
    """Llama a la API de bots de Telegram. Devuelve True si Telegram dice que ha ido bien."""
    url = f"{API}/bot{dato('TELEGRAM_TOKEN')}/{metodo}"
    try:
        r = requests.post(url, data=datos, files=archivo, timeout=60)
        respuesta = r.json()
    except (requests.RequestException, ValueError) as e:
        log(f"Telegram no contesta ({metodo}): {e}")
        return False
    if not respuesta.get("ok"):
        log(f"Telegram dice que no ({metodo}): {respuesta.get('description')}")
        if r.status_code == 401:
            log("La clave del bot no vale: revisa TELEGRAM_TOKEN en el .env.")
    return bool(respuesta.get("ok"))


# ---------- El correo del buzón de voz ----------

def quien_llamo(msg):
    """Cada compañía lo pone en un sitio. Casi todas, en el asunto. Si la tuya no, cámbialo aquí."""
    return str(msg.get("Subject") or "(sin asunto)").strip()


def cuando(msg):
    try:
        return parsedate_to_datetime(msg["Date"]).astimezone().strftime("%d/%m/%Y %H:%M")
    except (TypeError, ValueError):
        return "(sin fecha)"


def audio_de(msg):
    """Devuelve (nombre, bytes) del primer audio adjunto, o None si el correo no trae audio."""
    for parte in msg.walk():
        nombre = parte.get_filename() or ""
        if parte.get_content_maintype() == "audio" or nombre.lower().endswith(EXTENSIONES_AUDIO):
            datos = parte.get_payload(decode=True)
            if datos:
                return nombre or "mensaje.wav", datos
    return None


def ruta_ffmpeg():
    """El ffmpeg del sistema si lo tienes; si no, el que trae el paquete imageio-ffmpeg."""
    if shutil.which("ffmpeg"):
        return shutil.which("ffmpeg")
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def a_nota_de_voz(nombre, datos):
    """Convierte el audio del contestador en .ogg opus, el formato de las notas de voz. None si falla."""
    ffmpeg = ruta_ffmpeg()
    if not ffmpeg:
        log("No encuentro ffmpeg: el audio irá como archivo.")
        return None
    with tempfile.TemporaryDirectory() as tmp:
        entrada = Path(tmp) / ("entrada" + (Path(nombre).suffix or ".wav"))
        salida = Path(tmp) / "voz.ogg"
        entrada.write_bytes(datos)
        try:
            r = subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(entrada),
                                "-ac", "1", "-c:a", "libopus", "-b:a", "32k", str(salida)],
                               capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            return None
        if r.returncode != 0 or not salida.exists():
            return None
        return salida.read_bytes()


def tratar(msg):
    """Manda un correo del buzón a Telegram. Devuelve qué ha hecho. Si Telegram no contesta, error."""
    audio = audio_de(msg)
    if not audio:
        return f"SALTADO   aviso sin audio · {quien_llamo(msg)}"
    chat = dato("TELEGRAM_CHAT_ID")
    texto = f"📞 Buzón de voz\nQuién: {quien_llamo(msg)}\nCuándo: {cuando(msg)}"[:1000]

    voz = a_nota_de_voz(*audio)
    if voz and telegram("sendVoice", {"chat_id": chat, "caption": texto},
                        {"voice": ("voz.ogg", voz, "audio/ogg")}):
        return f"ENVIADO   nota de voz · {quien_llamo(msg)} · {cuando(msg)}"
    if telegram("sendDocument", {"chat_id": chat, "caption": texto + "\n(audio sin convertir)"},
                {"document": audio}):
        return f"ENVIADO   como archivo (no se pudo convertir) · {quien_llamo(msg)}"
    if telegram("sendMessage", {"chat_id": chat, "text": texto + "\nMira el correo: el audio no se ha podido mandar."}):
        return f"ENVIADO   solo texto · {quien_llamo(msg)}"
    raise RuntimeError("Telegram no contesta: este correo se reintenta en la siguiente pasada")


# ---------- Lo ya tratado ----------

def cargar():
    if ESTADO.exists():
        return json.loads(ESTADO.read_text(encoding="utf-8"))
    return None


def guardar(estado):
    tmp = ESTADO.with_suffix(".tmp")
    tmp.write_text(json.dumps(estado, indent=1), encoding="utf-8")
    tmp.replace(ESTADO)  # se escribe entero o no se escribe: nunca a medias


def leer_correo(cliente, uid):
    datos = cliente.fetch([uid], ["BODY.PEEK[]"])[uid][b"BODY[]"]  # PEEK: no lo marca como leído
    return email.message_from_bytes(datos, policy=email.policy.default)


def repasar(cliente, uidvalidity):
    uids = sorted(cliente.search(["ALL"]))
    estado = cargar()
    if estado is None or estado.get("uidvalidity") != uidvalidity:
        guardar({"uidvalidity": uidvalidity, "tratados": uids})
        log(f"Primera vez: {len(uids)} correos viejos se dan por tratados. Empiezo desde ahora.")
        return
    ya = set(estado["tratados"])
    for uid in [u for u in uids if u not in ya]:
        resultado = tratar(leer_correo(cliente, uid))
        estado["tratados"].append(uid)
        guardar(estado)  # se apunta cada uno nada más tratarlo
        log(resultado)


# ---------- Conexión ----------

def conectar():
    cliente = IMAPClient(dato("IMAP_SERVIDOR"), ssl=True, timeout=60)
    try:
        cliente.login(dato("IMAP_USUARIO"), dato("IMAP_CONTRASENA"))
    except Exception as e:
        cliente.shutdown()
        raise RuntimeError(f"El correo no me deja entrar ({e}). ¿Has puesto la contraseña de aplicación?") from e
    info = cliente.select_folder(os.getenv("CARPETA_CORREO") or "INBOX", readonly=True)
    return cliente, int(info[b"UIDVALIDITY"])


def vigilar():
    dato("TELEGRAM_TOKEN"), dato("TELEGRAM_CHAT_ID")  # que falle ya si falta algo
    while True:
        cliente = None
        try:
            cliente, uidvalidity = conectar()
            log("Conectado al correo. Vigilando el buzón...")
            while True:
                repasar(cliente, uidvalidity)
                if cliente.has_capability("IDLE"):
                    cliente.idle()                  # el correo avisa al instante...
                    cliente.idle_check(timeout=REPASO)  # ...o a los cinco minutos se repasa igual
                    cliente.idle_done()
                else:
                    time.sleep(REPASO)
                    cliente.noop()
        except KeyboardInterrupt:
            log("Parado.")
            return
        except Exception as e:
            log(f"Sin conexión o error: {e}. Reintento en {REINTENTO} s.")
            try:
                time.sleep(REINTENTO)
            except KeyboardInterrupt:
                log("Parado.")
                return
        finally:
            if cliente is not None:
                try:
                    cliente.logout()
                except Exception:
                    pass


def ver():
    """Enseña los últimos correos del buzón y qué haría con cada uno. No manda nada."""
    try:
        cliente, _ = conectar()
    except Exception as e:
        sys.exit(f"No puedo leer el correo: {e}")
    uids = sorted(cliente.search(["ALL"]))[-10:]
    print(f"Últimos {len(uids)} correos (no se manda nada):\n")
    for uid in uids:
        msg = leer_correo(cliente, uid)
        print(f"Fecha:   {cuando(msg)}\nDe:      {msg.get('From')}\nQuién:   {quien_llamo(msg)}")
        for parte in msg.iter_attachments():
            kb = len(parte.get_payload(decode=True) or b"") // 1024
            print(f"Adjunto: {parte.get_filename()} ({parte.get_content_type()}, {kb} KB)")
        print("→ se mandaría a Telegram\n" if audio_de(msg) else "→ se salta: no trae audio\n")
    cliente.logout()


def prueba():
    chat = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not chat or chat.startswith("TU_"):
        try:
            r = requests.get(f"{API}/bot{dato('TELEGRAM_TOKEN')}/getUpdates", timeout=30).json()
        except (requests.RequestException, ValueError) as e:
            sys.exit(f"Telegram no contesta: {e}")
        chats = {m["message"]["chat"]["id"] for m in r.get("result", []) if "message" in m}
        if not chats:
            sys.exit("No sé tu número de chat. Escríbele cualquier cosa a tu bot en Telegram y vuelve a probar.")
        for c in chats:
            print(f"Si eres tú, pon TELEGRAM_CHAT_ID={c} en el .env")
        return
    ok = telegram("sendMessage", {"chat_id": chat, "text": "✅ Prueba del vigilante del buzón de voz"})
    print("Mensaje de prueba enviado: mira tu Telegram." if ok else "No se ha podido mandar: mira el mensaje de arriba.")


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden == "ver":
        ver()
    elif orden == "prueba":
        prueba()
    elif orden == "":
        vigilar()
    else:
        sys.exit(__doc__)
