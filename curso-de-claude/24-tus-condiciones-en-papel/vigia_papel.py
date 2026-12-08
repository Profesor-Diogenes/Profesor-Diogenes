"""Prueba TU regla en papel, descontando comisiones reales, y te avisa por Telegram con el gráfico
cada vez que entra o sale. Todo ficticio: ni órdenes, ni claves de exchange, ni dinero real.

Uso:  python vigia_papel.py repaso     -> pasa la regla por los últimos días de velas reales y te enseña
                                          qué habría pasado (con y sin comisiones, y las salidas en sombra).
                                          No manda nada ni necesita .env.
      python vigia_papel.py una        -> mira una vez las velas nuevas y apunta / avisa
      python vigia_papel.py            -> mira cada 5 minutos (Ctrl+C para parar)
      python vigia_papel.py cuaderno   -> cómo va tu cuaderno en papel
"""
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

import grafico
import mercado
import papel

CARPETA = Path(__file__).resolve().parent
DATOS = CARPETA / "datos"
CUADERNO, SOMBRA, ESTADO = DATOS / "cuaderno.csv", DATOS / "sombra.csv", DATOS / "estado.json"
IMAGEN = CARPETA / "grafico.png"
MINUTOS = 5
load_dotenv(CARPETA / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
MI_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
API = f"https://api.telegram.org/bot{TOKEN}/"


def mandar_foto(foto, texto):
    with open(foto, "rb") as f:
        r = requests.post(API + "sendPhoto", data={"chat_id": MI_CHAT, "caption": texto[:1024]},
                          files={"photo": f}, timeout=30)
    if not r.ok:
        print(f"Telegram dice que no ({r.status_code}): {r.text[:200]}. Revisa TELEGRAM_TOKEN y TELEGRAM_CHAT_ID.")


def dibujar(df, nombre, s, con_lineas):
    """Gráfico de las últimas 60 velas con la zona y, si toca, las líneas de la operación."""
    trozo = df.iloc[-60:]
    desde = max(0, int((trozo.index < pd.Timestamp(s["hora_hueco"])).sum()))
    zona = ("sube" if s["lado"] == "compra" else "baja", s["abajo"], s["arriba"], desde)
    lineas = (s["precio_entrada"], s["beneficio"], s["corte"]) if con_lineas else None
    grafico.dibujar(trozo, IMAGEN, f"{nombre} · velas de 5 min · EN PAPEL", zona, lineas)


def contar(tipo, s, nombre, c):
    lado = "subir" if s["lado"] == "compra" else "bajar"
    hueco = f"Hueco a favor de {lado} ({s['abajo']:,.2f} – {s['arriba']:,.2f}) y el precio ha vuelto a él."
    if tipo == "aviso":
        return f"🔔 {nombre}: se cumple tu regla.\n{hueco}\nPrecio: {s['precio']:,.2f}\nSolo aviso: decides tú."
    if tipo == "entrada":
        return (f"📝 {nombre}: ENTRA EN PAPEL ({s['lado']})\n{hueco}\n"
                f"Entrada {s['precio_entrada']:,.2f} · beneficio {s['beneficio']:,.2f} · corte {s['corte']:,.2f}\n"
                f"Importe ficticio: {s['importe_usd']:,.0f} $")
    neto = float(s["neto_usd"])
    saldo = c["cuenta_usd"] + sum(float(r["neto_usd"]) for r in papel.leer(CUADERNO) if r["mercado"] == nombre)
    return (f"{'✅' if neto > 0 else '❌'} {nombre}: SALE EN PAPEL por {s['motivo_salida']}\n"
            f"Entrada {s['precio_entrada']:,.2f} → salida {float(s['precio_salida']):,.2f}\n"
            f"Bruto {s['bruto_usd']:+,.2f} $ · comisiones -{s['comisiones_usd']:,.2f} $ · NETO {neto:+,.2f} $\n"
            f"Cuenta ficticia de {nombre}: {saldo:,.2f} $")


def repaso():
    c = papel.cargar_condiciones()
    cuaderno, sombra = [], []
    for m in c["mercados"]:
        print(f"Bajando {c['dias_repaso']} días de velas de 5 min de {m['nombre']}...")
        try:
            df = mercado.velas(m["fuente"], m["simbolo"], c["dias_repaso"])
        except Exception as e:
            print(f"   no se ha podido: {e}")
            continue
        estado = papel.estado_nuevo()
        for k in range(len(df)):
            for tipo, s in papel.paso(df, k, estado, c, m["nombre"]):
                if tipo == "salida":
                    cuaderno.append(s)
                elif tipo == "sombra":
                    sombra.append(s)
        print(f"   {len(df)} velas, desde {df.index[0]:%d/%m %H:%M} hasta {df.index[-1]:%d/%m %H:%M} UTC")
    DATOS.mkdir(exist_ok=True)
    for archivo, filas, cols in ((DATOS / "repaso_cuaderno.csv", cuaderno, papel.COLUMNAS),
                                 (DATOS / "repaso_sombra.csv", sombra, papel.COLUMNAS + ["salida_pct"])):
        archivo.unlink(missing_ok=True)
        for f in filas:
            papel.apuntar(archivo, f, cols)
    print(f"\nREPASO EN PAPEL (regla de condiciones.json, comisión {c['comision_pct']} % al entrar y al salir)")
    print(papel.informe(cuaderno, sombra, c))
    print("\nCada operación está en datos/repaso_cuaderno.csv. Ojo: unos días no dicen nada; se juzga con semanas.")


def una_vuelta(c, estados):
    for m in c["mercados"]:
        nombre = m["nombre"]
        try:
            df = mercado.velas(m["fuente"], m["simbolo"], 1)
        except Exception as e:
            print(f"{nombre}: no se ha podido leer ({e})")
            continue
        if df.empty:
            continue
        estado = estados.setdefault(nombre, {**papel.estado_nuevo(), "visto_hasta": str(df.index[-1])})
        nuevas = [k for k in range(len(df)) if df.index[k] > pd.Timestamp(estado["visto_hasta"])]
        for k in nuevas:
            for tipo, s in papel.paso(df, k, estado, c, nombre):
                if tipo == "sombra":  # en silencio: se apunta y ya
                    papel.apuntar(SOMBRA, s, papel.COLUMNAS + ["salida_pct"])
                    continue
                if tipo == "salida":
                    papel.apuntar(CUADERNO, s)
                texto = contar(tipo, s, nombre, c)
                dibujar(df.iloc[:k + 1], nombre, s, con_lineas=(tipo != "aviso"))
                print(texto + "\n")
                mandar_foto(IMAGEN, texto)
            estado["visto_hasta"] = str(df.index[k])
        print(f"{time.strftime('%H:%M')} {nombre}: {len(nuevas)} velas nuevas miradas"
              + (" · operación en papel abierta" if estado["abierta"] else ""))
    DATOS.mkdir(exist_ok=True)
    ESTADO.write_text(json.dumps(estados, indent=1), encoding="utf-8")


def ver_cuaderno():
    c = papel.cargar_condiciones()
    filas = papel.leer(CUADERNO)
    if not filas:
        print("El cuaderno está vacío: aún no ha entrado ninguna operación en papel.")
    for r in filas[-10:]:
        print(f"{r['mercado']:<8} {r['lado']:<7} {r['hora_entrada'][:16]} {float(r['precio_entrada']):>12,.2f} → "
              f"{float(r['precio_salida']):>12,.2f} {r['motivo_salida']:<17} neto {float(r['neto_usd']):+9,.2f} $")
    print(papel.informe(filas, papel.leer(SOMBRA), c))


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden == "repaso":
        repaso()
        sys.exit()
    if orden == "cuaderno":
        ver_cuaderno()
        sys.exit()
    if not TOKEN or TOKEN.startswith("TU_") or not MI_CHAT or MI_CHAT.startswith("TU_"):
        sys.exit("Falta TELEGRAM_TOKEN o TELEGRAM_CHAT_ID en el archivo .env (copia .env.ejemplo a .env y rellénalo).")
    condiciones = papel.cargar_condiciones()
    estados = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    if not estados:
        print("Primera vez: empiezo a vigilar desde ahora (lo de antes no cuenta).")
    print(f"Nivel: {condiciones['nivel']}. Todo en papel, sin dinero real.")
    if orden == "una":
        una_vuelta(condiciones, estados)
    else:
        print(f"Vigía en marcha: miro cada {MINUTOS} minutos. Ctrl+C para parar.")
        try:
            while True:
                una_vuelta(condiciones, estados)
                time.sleep(MINUTOS * 60)
        except KeyboardInterrupt:
            print("\nVigía parado. Tu cuaderno sigue en datos/cuaderno.csv.")
