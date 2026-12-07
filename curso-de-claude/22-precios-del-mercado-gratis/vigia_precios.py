"""Vigía de precios: lee velas del mercado GRATIS y las guarda. Solo LEER, nunca opera.

- Criptomonedas: dirección pública de velas de Binance (sin clave).
- Bolsa y oro: Yahoo Finanzas con la librería gratuita yfinance (sin clave).
Cada vela son 5 minutos con cuatro números: abre, máximo, mínimo y cierre.
Todo se guarda en datos/precios.db (SQLite) para poder mirar atrás.

Uso:  python vigia_precios.py          -> lee cada 5 minutos, día y noche (Ctrl+C para parar)
      python vigia_precios.py una      -> una sola lectura y termina
      python vigia_precios.py ver      -> enseña lo último que tienes guardado
"""
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

CARPETA = Path(__file__).resolve().parent
BASE_DATOS = CARPETA / "datos" / "precios.db"
MINUTOS = 5  # cada cuánto mira. No lo bajes de 1: si pides sin parar, te cortan el grifo.

# Binance: primero la dirección normal; si en tu país responde 451 o 403,
# prueba la dirección oficial de Binance que SOLO da datos públicos de mercado.
BINANCE = ["https://api.binance.com", "https://data-api.binance.vision"]


def leer_mercados():
    """Lee mercados.txt -> lista de (nombre, fuente, símbolo)."""
    mercados = []
    for linea in (CARPETA / "mercados.txt").read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        nombre, fuente, simbolo = [p.strip() for p in linea.split(";")]
        mercados.append((nombre, fuente.lower(), simbolo))
    return mercados


def velas_binance(simbolo, cuantas=12):
    """Últimas velas de 5 minutos de Binance. Sin clave: solo datos públicos."""
    for base in BINANCE:
        r = requests.get(f"{base}/api/v3/klines",
                         params={"symbol": simbolo, "interval": "5m", "limit": cuantas}, timeout=15)
        if r.status_code in (403, 451):
            print(f"  ({base} no responde desde tu país: código {r.status_code}; pruebo la siguiente)")
            continue
        if r.status_code in (418, 429):
            raise RuntimeError("Binance dice que vas demasiado rápido. Espera y mira menos a menudo.")
        r.raise_for_status()
        # Cada vela: [hora de apertura en ms, abre, máximo, mínimo, cierre, volumen, ...]
        return [(datetime.fromtimestamp(k[0] / 1000, timezone.utc), float(k[1]), float(k[2]),
                 float(k[3]), float(k[4]), float(k[5])) for k in r.json()]
    raise RuntimeError("Binance no responde desde tu país. Usa otra fuente y pídele a Claude que lo adapte.")


def velas_yahoo(simbolo):
    """Velas de 5 minutos de los últimos días desde Yahoo Finanzas (gratis, con retraso)."""
    import yfinance as yf  # se importa aquí para que Binance funcione aunque no esté instalada
    df = yf.Ticker(simbolo).history(period="5d", interval="5m")
    if df.empty:
        raise RuntimeError(f"Yahoo no ha devuelto nada para {simbolo} (¿símbolo mal escrito o mercado cerrado?)")
    return [(hora.to_pydatetime().astimezone(timezone.utc), float(f.Open), float(f.High),
             float(f.Low), float(f.Close), float(f.Volume)) for hora, f in df.iterrows()]


def abrir_base():
    BASE_DATOS.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(BASE_DATOS)
    con.execute("""CREATE TABLE IF NOT EXISTS velas (
        mercado TEXT, hora_utc TEXT, abre REAL, maximo REAL, minimo REAL, cierre REAL,
        volumen REAL, leido_utc TEXT, PRIMARY KEY (mercado, hora_utc))""")
    return con


def una_lectura():
    con = abrir_base()
    ahora = datetime.now(timezone.utc)
    for nombre, fuente, simbolo in leer_mercados():
        try:
            if fuente == "binance":
                velas = velas_binance(simbolo)
            elif fuente == "yahoo":
                velas = velas_yahoo(simbolo)
            else:
                print(f"{nombre}: fuente '{fuente}' desconocida (usa binance o yahoo)")
                continue
        except Exception as e:  # un mercado que falla no para a los demás
            print(f"{nombre}: no se ha podido leer ({e})")
            continue
        # INSERT OR REPLACE: la última vela aún no ha cerrado y se va actualizando
        con.executemany("INSERT OR REPLACE INTO velas VALUES (?,?,?,?,?,?,?,?)",
                        [(nombre, h.strftime("%Y-%m-%d %H:%M"), a, mx, mn, c, v, ahora.isoformat(timespec="seconds"))
                         for h, a, mx, mn, c, v in velas])
        con.commit()
        h, a, mx, mn, c, v = velas[-1]
        # Lo gratis llega con retraso: si la última vela acabó hace rato, te lo dice
        retraso = int((ahora - h).total_seconds() // 60) - MINUTOS
        aviso = "en curso" if retraso < 0 else f"terminó hace {retraso} min: dato con retraso"
        print(f"{nombre:<8} último {c:>12,.2f}  vela de las {h:%H:%M} UTC ({aviso})"
              f"  abre {a:,.2f} · máx {mx:,.2f} · mín {mn:,.2f}")
    total = con.execute("SELECT COUNT(*) FROM velas").fetchone()[0]
    print(f"Guardado. Llevas {total} velas en {BASE_DATOS.relative_to(CARPETA)}\n")
    con.close()


def ver():
    if not BASE_DATOS.exists():
        sys.exit("Aún no hay nada guardado. Haz antes: python vigia_precios.py una")
    con = abrir_base()
    for (nombre,) in con.execute("SELECT DISTINCT mercado FROM velas ORDER BY mercado").fetchall():
        filas = con.execute("SELECT hora_utc, abre, maximo, minimo, cierre FROM velas WHERE mercado=? "
                            "ORDER BY hora_utc DESC LIMIT 5", (nombre,)).fetchall()
        n, desde = con.execute("SELECT COUNT(*), MIN(hora_utc) FROM velas WHERE mercado=?", (nombre,)).fetchone()
        print(f"{nombre}: {n} velas guardadas desde {desde} UTC. Las últimas:")
        for hora, a, mx, mn, c in reversed(filas):
            print(f"   {hora}  abre {a:,.2f}  máx {mx:,.2f}  mín {mn:,.2f}  cierre {c:,.2f}")
    con.close()


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden == "ver":
        ver()
    elif orden == "una":
        una_lectura()
    else:
        print(f"Vigía en marcha: leo cada {MINUTOS} minutos. Solo leer, sin operar. Ctrl+C para parar.\n")
        try:
            while True:
                print(datetime.now().strftime("%d/%m %H:%M:%S"))
                una_lectura()
                time.sleep(MINUTOS * 60)
        except KeyboardInterrupt:
            print("\nVigía parado. Lo guardado sigue en la carpeta datos/.")
