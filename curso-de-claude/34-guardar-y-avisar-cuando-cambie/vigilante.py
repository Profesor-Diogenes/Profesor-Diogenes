"""El vigilante: lee la web, guarda cada pasada con su fecha, compara con la anterior
y te avisa por Telegram SOLO de lo nuevo. Si un día no puede leerla, te lo dice también.

Uso:
  python vigilante.py                 -> una pasada y termina (para lanzarlo una vez al día)
  python vigilante.py siempre 08:00   -> se queda encendido y hace una pasada cada día a esa hora
  python vigilante.py ver             -> te enseña las pasadas guardadas

De ejemplo lee la web de prácticas books.toscrape.com (libros con título y precio).
"""
import csv
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
MI_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
API = f"https://api.telegram.org/bot{TOKEN}/"

WEB = "https://books.toscrape.com/"
PAGINAS = 2                     # cuántas páginas lee en cada pasada
ESPERA = 3                      # segundos entre página y página
PASADAS = CARPETA / "datos" / "pasadas"
CABECERAS = {"User-Agent": "mi-vigilante (practicas del curso)"}

# TUS CONDICIONES: que no te avise de tonterías.
PRECIO_MAX = None               # p. ej. 20.0 -> solo avisa de lo que cueste menos de 20. None = da igual el precio
PALABRAS = []                   # p. ej. ["python", "history"] -> solo si el título lleva alguna. [] = cualquiera

# DÓNDE BUSCA (si la web cambia su diseño, es lo que hay que ajustar)
CADA_ELEMENTO = "article.product_pod"
TITULO = "h3 a"
PRECIO = "p.price_color"
SIGUIENTE = "li.next a"


def ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ---------- Telegram ----------

def comprobar_env():
    if not TOKEN or TOKEN == "TU_TOKEN_AQUI":
        sys.exit("Falta TELEGRAM_TOKEN en el archivo .env (copia .env.ejemplo a .env y pon la clave de @BotFather).")
    if not MI_CHAT.lstrip("-").isdigit():
        sys.exit("Falta TELEGRAM_CHAT_ID en el .env (tu número de chat; ver capítulos 18 y 19).")


def avisar(texto):
    """Manda el aviso. Si Telegram no lo acepta, lo dice bien alto (nada de fallar en silencio)."""
    try:
        r = requests.post(API + "sendMessage", data={"chat_id": MI_CHAT, "text": texto,
                                                     "disable_web_page_preview": "true"}, timeout=20).json()
    except (requests.RequestException, ValueError) as e:
        print(f"[{ahora()}] ❌ NO HE PODIDO AVISARTE por Telegram: {e}", file=sys.stderr)
        return False
    if not r.get("ok"):
        print(f"[{ahora()}] ❌ Telegram no acepta el aviso: {r.get('description')}. "
              "Revisa TELEGRAM_TOKEN y TELEGRAM_CHAT_ID en el .env.", file=sys.stderr)
        return False
    return True


# ---------- Leer la web ----------

class NoPuedoLeer(Exception):
    pass


def leer_web():
    """Devuelve {enlace: {"titulo", "precio", "enlace"}}. Si algo va mal, lanza NoPuedoLeer con el motivo."""
    try:
        r = requests.get(urljoin(WEB, "/robots.txt"), headers=CABECERAS, timeout=20)
        if r.status_code < 400:
            reglas = RobotFileParser()
            reglas.parse(r.text.splitlines())
            if not reglas.can_fetch(CABECERAS["User-Agent"], WEB):
                raise NoPuedoLeer("su robots.txt no deja leerla a programas")
        filas, url = {}, WEB
        for n in range(1, PAGINAS + 1):
            r = requests.get(url, headers=CABECERAS, timeout=20)
            if r.status_code != 200:
                raise NoPuedoLeer(f"la página {n} contesta con el código {r.status_code}")
            sopa = BeautifulSoup(r.text, "html.parser")
            for e in sopa.select(CADA_ELEMENTO):
                a, p = e.select_one(TITULO), e.select_one(PRECIO)
                if not (a and p):
                    continue
                enlace = urljoin(url, a.get("href", ""))
                precio = float("".join(c for c in p.get_text() if c.isdigit() or c == ".") or "nan")
                filas[enlace] = {"titulo": a.get("title") or a.get_text(strip=True), "precio": precio,
                                 "enlace": enlace}
            siguiente = sopa.select_one(SIGUIENTE)
            if not siguiente or n == PAGINAS:
                break
            url = urljoin(url, siguiente.get("href"))
            time.sleep(ESPERA)
    except requests.RequestException as e:
        raise NoPuedoLeer(f"no contesta ({e.__class__.__name__})") from e
    if not filas:
        raise NoPuedoLeer("no encuentro nada: puede que haya cambiado su diseño")
    return filas


# ---------- Guardar y comparar ----------

def guardar(filas):
    """Cada pasada en su propio archivo con la fecha y la hora: lo de ayer no se machaca."""
    PASADAS.mkdir(parents=True, exist_ok=True)
    archivo = PASADAS / (datetime.now().strftime("%Y-%m-%d_%H%M%S") + ".csv")
    with open(archivo, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["titulo", "precio", "enlace"], delimiter=";")
        w.writeheader()
        w.writerows(filas.values())
    return archivo


def ultima_pasada():
    archivos = sorted(PASADAS.glob("*.csv")) if PASADAS.exists() else []
    if not archivos:
        return None
    with open(archivos[-1], newline="", encoding="utf-8-sig") as f:
        return {x["enlace"]: {**x, "precio": float(x["precio"].replace(",", "."))} for x in csv.DictReader(f, delimiter=";")}


def cumple(fila):
    if PRECIO_MAX is not None and not fila["precio"] < PRECIO_MAX:
        return False
    if PALABRAS and not any(p.lower() in fila["titulo"].lower() for p in PALABRAS):
        return False
    return True


def comparar(antes, hoy):
    """Lo que te interesa: filas nuevas y precios que han bajado. No la lista entera."""
    cambios = []
    for enlace, f in hoy.items():
        if not cumple(f):
            continue
        if enlace not in antes:
            cambios.append(f"🆕 {f['titulo']} — {f['precio']:.2f}\n{enlace}")
        elif f["precio"] < antes[enlace]["precio"]:
            cambios.append(f"⬇️ {f['titulo']}: de {antes[enlace]['precio']:.2f} a {f['precio']:.2f}\n{enlace}")
    return cambios


# ---------- Una pasada ----------

def pasada():
    """Devuelve 0 si todo bien, 1 si no ha podido leer, 2 si no ha podido avisarte."""
    print(f"[{ahora()}] Leyendo {WEB} ({PAGINAS} páginas)...")
    try:
        hoy = leer_web()
    except NoPuedoLeer as e:
        print(f"[{ahora()}] ⚠️ No he podido leer la web: {e}")
        ok = avisar(f"⚠️ Hoy NO he podido leer {WEB}: {e}.\nNo es que no haya novedades: hay que revisarlo.")
        return 1 if ok else 2
    antes = ultima_pasada()
    archivo = guardar(hoy)
    print(f"[{ahora()}] Guardada la pasada: {len(hoy)} elementos en datos/pasadas/{archivo.name}")
    if antes is None:
        ok = avisar(f"✅ Vigilante en marcha. Primera pasada guardada: {len(hoy)} elementos de {WEB}.\n"
                    "Desde ahora solo te aviso de lo nuevo.")
        print(f"[{ahora()}] Primera pasada: no hay con qué comparar todavía.")
        return 0 if ok else 2
    cambios = comparar(antes, hoy)
    if not cambios:
        print(f"[{ahora()}] Sin novedades que cumplan tus condiciones. No te molesto.")
        return 0
    print(f"[{ahora()}] {len(cambios)} novedades. Te aviso.")
    ok = True
    for i in range(0, len(cambios), 10):        # de 10 en 10, que Telegram corta los mensajes muy largos
        ok &= avisar(f"Novedades en {WEB}:\n\n" + "\n\n".join(cambios[i:i + 10]))
    return 0 if ok else 2


def siempre(hora):
    try:
        h, m = (int(x) for x in hora.split(":"))
        datetime.now().replace(hour=h, minute=m)
    except ValueError:
        sys.exit("La hora va así: 08:00")
    print(f"Vigilante encendido: una pasada cada día a las {hora}. Ctrl+C para pararlo.")
    while True:
        cuando = datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
        if cuando <= datetime.now():
            cuando += timedelta(days=1)
        print(f"Siguiente pasada: {cuando:%Y-%m-%d %H:%M}", flush=True)
        time.sleep((cuando - datetime.now()).total_seconds())
        try:
            pasada()
        except Exception as e:                      # pase lo que pase, avisa y sigue mañana
            print(f"[{ahora()}] ❌ Error inesperado: {e!r}", file=sys.stderr)
            avisar(f"❌ El vigilante ha tenido un error inesperado: {e!r}\nMañana lo vuelve a intentar.")


def ver():
    archivos = sorted(PASADAS.glob("*.csv")) if PASADAS.exists() else []
    if not archivos:
        print("Todavía no hay ninguna pasada guardada.")
    for a in archivos:
        with open(a, encoding="utf-8-sig") as f:
            print(f"{a.name}: {sum(1 for _ in f) - 1} elementos")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["ver"]:
        ver()
    elif args[:1] == ["siempre"] and len(args) == 2:
        comprobar_env()
        siempre(args[1])
    elif not args:
        comprobar_env()
        sys.exit(pasada())
    else:
        print(__doc__)
