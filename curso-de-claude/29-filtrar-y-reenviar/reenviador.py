# Reenviador de avisos (Curso de Claude 29).
#
# Con los contratos que guarda el capítulo 28 (contratos.db), te manda por Telegram, con un BOT
# (nunca con la cuenta que lee los grupos), solo los que cumplen las condiciones de
# condiciones.json. Ese archivo se vuelve a leer en cada repaso: cambias un número y el
# siguiente repaso ya lo usa, sin reiniciar nada.
# Lo que ya te avisó no vuelve a llegar: cada aviso queda apuntado con su hora en avisados.csv.
#
# Uso:  python reenviador.py            (repasa cada REPASO_MINUTOS; Ctrl+C para parar)
#       python reenviador.py --una-vez  (un repaso y termina)

import csv
import json
import os
import sqlite3
import sys
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

API = "https://api.telegram.org/bot{token}/"
CONDICIONES = "condiciones.json"
AVISADOS = "avisados.csv"


def salir(texto):
    print("ERROR:", texto)
    sys.exit(1)


# ---------------------------------------------------------------------------------------------
# DE DÓNDE SALEN EL TAMAÑO Y EL DINERO DETRÁS. Es la única función que cambias si usas otra fuente.
# Tiene que devolver {"nombre", "tamano", "dinero_detras", "enlace"} o None si no hay datos.
# ---------------------------------------------------------------------------------------------
def datos_de(contrato, fuente):
    if fuente == "ejemplo":
        # Datos INVENTADOS de datos_ejemplo.json (los crea crear_ejemplo.py). Sin internet.
        datos = json.load(open("datos_ejemplo.json", encoding="utf-8")).get(contrato)
        if datos:
            datos["enlace"] = f"https://example.com/token/{contrato}"  # dominio reservado para ejemplos
        return datos

    if fuente == "dexscreener":
        # Si usas DexScreener (API pública, gratis y sin clave: https://docs.dexscreener.com/api/reference),
        # "tamaño" es su capitalización (marketCap, o fdv si no la hay) y "dinero detrás" la suma
        # de la liquidez en dólares de sus pares.
        r = requests.get(f"https://api.dexscreener.com/tokens/v1/solana/{contrato}", timeout=20)
        if r.status_code == 429:
            time.sleep(5)
            return None
        r.raise_for_status()
        pares = [p for p in r.json() if p.get("baseToken", {}).get("address") == contrato]
        if not pares:
            return None
        return {
            "nombre": pares[0]["baseToken"].get("name") or contrato,
            "tamano": max((p.get("marketCap") or p.get("fdv") or 0) for p in pares),
            "dinero_detras": sum((p.get("liquidity") or {}).get("usd") or 0 for p in pares),
            "enlace": f"https://dexscreener.com/solana/{contrato}",
        }

    salir(f"FUENTE '{fuente}' no la conozco. Pon ejemplo o dexscreener en el .env.")


def leer_condiciones():
    """Se lee en CADA repaso: así los cambios valen sin reiniciar."""
    try:
        c = json.load(open(CONDICIONES, encoding="utf-8"))
        r = {k: c[k] for k in ("tamano_min", "tamano_max", "dinero_detras_min", "grupos_min")}
        if not all(isinstance(v, (int, float)) for v in r.values()):
            raise ValueError("todos los valores tienen que ser números")
        return r
    except (OSError, ValueError, KeyError) as e:
        print(f"Ojo: {CONDICIONES} no se puede leer ({e}). Este repaso no manda nada.")
        return None


def cumple(c, datos, r):
    return (r["tamano_min"] <= datos["tamano"] <= r["tamano_max"]
            and datos["dinero_detras"] >= r["dinero_detras_min"]
            and c["grupos"] >= r["grupos_min"])


def ya_avisados():
    if not os.path.exists(AVISADOS):
        return set()
    with open(AVISADOS, encoding="utf-8", newline="") as f:
        return {fila[0] for fila in csv.reader(f) if fila and fila[0] != "contrato"}


def apuntar(c, datos):
    nuevo = not os.path.exists(AVISADOS)
    with open(AVISADOS, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["contrato", "hora_aviso", "nombre", "tamano", "dinero_detras", "grupos"])
        w.writerow([c["contrato"], datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    datos["nombre"], round(datos["tamano"]), round(datos["dinero_detras"]), c["grupos"]])


def cifra(n):
    return f"{n:,.0f}".replace(",", ".")


def mandar(token, chat_id, c, datos, ejemplo):
    texto = (f"🔔 {datos['nombre']}{' (EJEMPLO)' if ejemplo else ''}\n"
             f"Tamaño: {cifra(datos['tamano'])} $\n"
             f"Dinero detrás: {cifra(datos['dinero_detras'])} $\n"
             f"Grupos donde ha salido: {c['grupos']}\n"
             f"Primera vez: {c['primer_grupo']}, {c['primera_hora'][:16].replace('T', ' ')}\n"
             f"Míralo: {datos['enlace']}")
    try:
        r = requests.post(API.format(token=token) + "sendMessage", timeout=15,
                          data={"chat_id": chat_id, "text": texto, "disable_web_page_preview": True})
        if not r.ok:
            print("  Telegram no lo ha aceptado:", r.text[:200])
        return r.ok
    except requests.RequestException as e:
        print("  No he podido hablar con Telegram:", e)
        return False


def repaso(token, chat_id, ruta_db, fuente):
    r = leer_condiciones()
    if r is None:
        return
    db = sqlite3.connect(ruta_db)
    db.row_factory = sqlite3.Row
    todos = [dict(x) for x in db.execute("SELECT * FROM contratos ORDER BY primera_hora")]
    db.close()
    hechos = ya_avisados()
    print(f"[{datetime.now():%H:%M:%S}] Condiciones: {r}")
    candidatos = [c for c in todos if c["grupos"] >= r["grupos_min"]]  # lo barato primero
    enviados = pasan = saltados = 0
    for c in candidatos:
        if c["contrato"] in hechos:
            print(f"  {c['contrato']} ya avisado, lo salto")
            saltados += 1
            continue
        try:
            datos = datos_de(c["contrato"], fuente)
        except requests.RequestException as e:
            print(f"  {c['contrato']}: la fuente de datos no contesta ({e})")
            continue
        if not datos or not cumple(c, datos, r):
            continue
        pasan += 1
        if mandar(token, chat_id, c, datos, fuente == "ejemplo"):
            apuntar(c, datos)
            enviados += 1
            print(f"  Enviado: {c['contrato']} ({datos['nombre']})")
    print(f"  Leídos: {len(todos)} · ya avisados: {saltados} · nuevos que pasan el filtro: {pasan}"
          f" · enviados ahora: {enviados}")


def main():
    if not os.path.exists(".env"):
        salir("no encuentro el archivo .env. Copia .env.ejemplo como .env y rellénalo.")
    load_dotenv()
    token = os.getenv("TELEGRAM_TOKEN", "")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
    if not token or "TU_" in token:
        salir("falta TELEGRAM_TOKEN en el .env (la clave de tu bot, de @BotFather).")
    if not chat_id or "TU_" in chat_id:
        salir("falta TELEGRAM_CHAT_ID en el .env (tu chat o el de tu grupo).")
    ruta_db = os.getenv("CONTRATOS_DB", "contratos_ejemplo.db")
    fuente = os.getenv("FUENTE", "ejemplo").strip().lower()
    if not os.path.exists(ruta_db):
        salir(f"no encuentro {ruta_db}. Para probar: python crear_ejemplo.py")
    if fuente == "ejemplo" and not os.path.exists("datos_ejemplo.json"):
        salir("no encuentro datos_ejemplo.json. Créalo con: python crear_ejemplo.py")
    cada = float(os.getenv("REPASO_MINUTOS", "10")) * 60

    while True:
        repaso(token, chat_id, ruta_db, fuente)
        if "--una-vez" in sys.argv:
            break
        time.sleep(cada)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nParado.")
