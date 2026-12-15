# Saca los contratos de Solana de los mensajes guardados (Curso de Claude 28).
#
# - Lee los mensajes que guarda el lector del capítulo 27 (mensajes.db) o un JSON de ejemplo.
# - Busca contratos de Solana: 32 a 44 letras y números, sin 0, O, I ni l.
#   También los que vienen dentro de enlaces a webs de gráficos.
# - Quita los falsos: firmas de movimientos (88 caracteres), direcciones 0x de otras cadenas,
#   y lo que no es una moneda (carteras, etc.). Para saberlo pregunta al RPC público de Solana.
# - Guarda en contratos.db una fila por contrato: grupo, hora exacta y mensaje de la PRIMERA vez,
#   y en cuántos grupos ha salido. Sin repetidos.
#
# Uso:
#   python sacar_contratos.py                                   (lee mensajes_ejemplo.json, pregunta a Solana)
#   python sacar_contratos.py --sin-internet                    (usa respuestas_ejemplo.json, no pregunta a nadie)
#   python sacar_contratos.py --entrada ../27-leer-grupos-de-telegram-telethon/mensajes.db

import argparse
import json
import os
import re
import sqlite3
import sys
import time

import requests

B58 = "1-9A-HJ-NP-Za-km-z"  # base58: sin 0, O, I ni l
PATRON = re.compile(rf"(?<![{B58}])[{B58}]{{32,44}}(?![{B58}])")
OTRA_CADENA = re.compile(r"\b0x[0-9a-fA-F]{40,64}\b")  # direcciones y movimientos de otras cadenas
ENLACE = re.compile(r"https?://\S+")
RPC_OFICIAL = "https://api.mainnet-beta.solana.com"


def contratos(texto):
    """[(contrato, 'enlace' o 'texto')] que aparecen en un mensaje."""
    texto = OTRA_CADENA.sub(" ", texto)
    en_enlaces = set()
    for enlace in ENLACE.findall(texto):
        en_enlaces.update(PATRON.findall(enlace))
    vistos, salida = set(), []
    for c in PATRON.findall(texto):
        if c not in vistos:
            vistos.add(c)
            salida.append((c, "enlace" if c in en_enlaces else "texto"))
    return salida


def clasificar(valor):
    """Lee la respuesta de getAccountInfo (con encoding jsonParsed) y dice qué es."""
    if valor is None:
        return "no existe"
    datos = valor.get("data")
    if (isinstance(datos, dict) and datos.get("program") in ("spl-token", "spl-token-2022")
            and datos.get("parsed", {}).get("type") == "mint"):
        return "moneda"
    return "no es moneda"  # una cartera, una cuenta de un programa, etc.


def preguntar_a_solana(contrato, rpc):
    peticion = {"jsonrpc": "2.0", "id": 1, "method": "getAccountInfo",
                "params": [contrato, {"encoding": "jsonParsed"}]}
    error = "demasiadas peticiones seguidas"
    for intento in range(3):
        try:
            r = requests.post(rpc, json=peticion, timeout=20)
            if r.status_code == 429:  # el RPC público pide calma
                time.sleep(5 * (intento + 1))
                continue
            r.raise_for_status()
            return r.json()["result"]["value"]
        except (requests.RequestException, KeyError, ValueError) as e:
            error = e
            time.sleep(2)
    raise RuntimeError(f"Solana no contesta ({error}). Prueba más tarde o usa --sin-internet.")


def leer_mensajes(ruta):
    """Lista de {grupo, fecha, texto} ordenada por fecha."""
    if not os.path.exists(ruta):
        if ruta == "mensajes_ejemplo.json":
            sys.exit("ERROR: no hay mensajes de ejemplo. Créalos antes con: python crear_ejemplo.py")
        sys.exit(f"ERROR: no encuentro {ruta}.")
    if ruta.endswith(".json"):
        mensajes = json.load(open(ruta, encoding="utf-8"))
    else:  # la base de datos del lector del capítulo 27
        db = sqlite3.connect(ruta)
        mensajes = [dict(grupo=g, fecha=f, texto=t or "")
                    for g, f, t in db.execute("SELECT grupo, fecha, texto FROM mensajes")]
        db.close()
    return sorted(mensajes, key=lambda m: m["fecha"])


def abrir_db(ruta):
    db = sqlite3.connect(ruta)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS contratos (
        contrato TEXT PRIMARY KEY, primer_grupo TEXT, primera_hora TEXT,
        primer_mensaje TEXT, origen TEXT, grupos INTEGER);
    CREATE TABLE IF NOT EXISTS vistos (contrato TEXT, grupo TEXT, UNIQUE (contrato, grupo));
    CREATE TABLE IF NOT EXISTS comprobados (contrato TEXT PRIMARY KEY, resultado TEXT);""")
    return db


def corto(c):
    return c[:6] + "…" + c[-4:]


def main():
    p = argparse.ArgumentParser(description="Saca los contratos de Solana de los mensajes.")
    p.add_argument("--entrada", default="mensajes_ejemplo.json",
                   help="mensajes.db del lector del capítulo 27 o un .json (por defecto, el de ejemplo)")
    p.add_argument("--salida", default="contratos.db", help="dónde se guardan los contratos")
    p.add_argument("--sin-internet", action="store_true",
                   help="no pregunta a Solana: usa las respuestas de ejemplo de respuestas_ejemplo.json")
    p.add_argument("--rpc", default=os.getenv("SOLANA_RPC", RPC_OFICIAL), help="dirección RPC de Solana")
    a = p.parse_args()

    ejemplo = {}
    if a.sin_internet:
        if not os.path.exists("respuestas_ejemplo.json"):
            sys.exit("ERROR: no hay respuestas de ejemplo. Créalas antes con: python crear_ejemplo.py")
        ejemplo = json.load(open("respuestas_ejemplo.json", encoding="utf-8"))

    mensajes = leer_mensajes(a.entrada)
    db = abrir_db(a.salida)

    def que_es(c):
        fila = db.execute("SELECT resultado FROM comprobados WHERE contrato=?", (c,)).fetchone()
        if fila:  # ya se preguntó otro día: no se pregunta de nuevo
            return fila[0]
        if a.sin_internet:
            resultado = clasificar(ejemplo.get(c))
        else:
            resultado = clasificar(preguntar_a_solana(c, a.rpc))
            time.sleep(0.3)  # sin agobiar al RPC público
        db.execute("INSERT INTO comprobados VALUES (?,?)", (c, resultado))
        return resultado

    descartados = {}
    for m in mensajes:
        for c, origen in contratos(m["texto"]):
            resultado = que_es(c)
            if resultado != "moneda":
                if c not in descartados:
                    print(f"  descartado {corto(c)}  ({resultado})")
                descartados[c] = resultado
                continue
            nuevo = db.execute("INSERT OR IGNORE INTO contratos VALUES (?,?,?,?,?,0)",
                               (c, m["grupo"], m["fecha"], m["texto"], origen)).rowcount
            db.execute("INSERT OR IGNORE INTO vistos VALUES (?,?)", (c, m["grupo"]))
            print(f"  {'NUEVO   ' if nuevo else 'repetido'} {corto(c)}  {m['fecha'][:19]}  {m['grupo']}  ({origen})")
    db.execute("UPDATE contratos SET grupos = (SELECT COUNT(*) FROM vistos v WHERE v.contrato = contratos.contrato)")
    db.commit()

    filas = db.execute("SELECT contrato, primer_grupo, primera_hora, grupos FROM contratos "
                       "ORDER BY grupos DESC, primera_hora").fetchall()
    print(f"\n{len(mensajes)} mensajes leídos -> {len(filas)} contratos guardados, "
          f"{len(descartados)} descartados. Todo en {a.salida}\n")
    print(f"{'CONTRATO':<12} {'PRIMER GRUPO':<26} {'PRIMERA HORA':<20} GRUPOS")
    for c, g, h, n in filas:
        print(f"{corto(c):<12} {g[:26]:<26} {h[:19]:<20} {n:>4}")
    db.close()


if __name__ == "__main__":
    main()
