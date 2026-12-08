"""Cuando pasa algo, te manda por Telegram el gráfico de la última hora con tus líneas y un texto corto.

"Pasa algo" = el precio deja un hueco NUEVO (la zona que vigilas). Si no hay nada nuevo, no manda nada.
Todo en papel: las líneas de entrada y salida son un EJEMPLO, no hay órdenes ni dinero.

Uso:  python vigia_grafico.py prueba   -> dibuja grafico.png y NO manda nada (no necesita .env)
      python vigia_grafico.py una      -> mira una vez y te avisa solo si hay algo nuevo
      python vigia_grafico.py          -> mira cada 5 minutos (Ctrl+C para parar)
"""
import os
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

import grafico

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
MI_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
SIMBOLO = os.getenv("SIMBOLO", "BTCUSDT").strip()
HUECO_MINIMO_PCT = float(os.getenv("HUECO_MINIMO_PCT", "0.05"))  # huecos más pequeños no cuentan
BENEFICIO_PCT = float(os.getenv("BENEFICIO_PCT", "0.6"))  # ejemplo de salida con beneficio
CORTE_PCT = float(os.getenv("CORTE_PCT", "0.3"))  # ejemplo de corte de pérdida
MINUTOS = 5
API = f"https://api.telegram.org/bot{TOKEN}/"
IMAGEN = CARPETA / "grafico.png"
ULTIMO = CARPETA / "ultimo_aviso.txt"  # aquí se apunta el último hueco avisado, para no repetir


def mirar():
    """Baja la última hora, busca el hueco y dibuja. Devuelve (zona, operación, texto)."""
    df = grafico.velas(SIMBOLO)
    zona = grafico.buscar_hueco(df, HUECO_MINIMO_PCT)
    precio = df.Close.iloc[-1]
    if not zona:
        grafico.dibujar(df, IMAGEN, f"{SIMBOLO} · 1 min · última hora")
        return None, None, f"{SIMBOLO} a {precio:,.2f} $. Ningún hueco a la vista."
    lado, abajo, arriba, desde = zona
    # Ejemplo en papel: entra en el borde del hueco; corta y recoge con los % del .env
    if lado == "sube":
        entrada = arriba
        operacion = (entrada, entrada * (1 + BENEFICIO_PCT / 100), entrada * (1 - CORTE_PCT / 100))
    else:
        entrada = abajo
        operacion = (entrada, entrada * (1 - BENEFICIO_PCT / 100), entrada * (1 + CORTE_PCT / 100))
    grafico.dibujar(df, IMAGEN, f"{SIMBOLO} · 1 min · última hora · EJEMPLO EN PAPEL", zona, operacion)
    texto = (f"👀 Visto: hueco a favor de {'subir' if lado == 'sube' else 'bajar'} "
             f"({abajo:,.2f} – {arriba:,.2f} $) a las {df.index[desde + 2]:%H:%M} UTC\n"
             f"Precio ahora: {precio:,.2f} $\n"
             f"Hecho: entrada EN PAPEL de ejemplo en {operacion[0]:,.2f} $ · "
             f"beneficio {operacion[1]:,.2f} $ · corte {operacion[2]:,.2f} $")
    return zona, operacion, texto


def mandar_foto(foto, texto):
    with open(foto, "rb") as f:
        r = requests.post(API + "sendPhoto", data={"chat_id": MI_CHAT, "caption": texto[:1024]},
                          files={"photo": f}, timeout=30)
    if not r.ok:
        sys.exit(f"Telegram dice que no ({r.status_code}): {r.text[:200]}. Revisa TELEGRAM_TOKEN y TELEGRAM_CHAT_ID.")


def una_vuelta():
    zona, _, texto = mirar()
    # La posición cambia cada minuto; la identidad del hueco es su lado y su borde
    clave = f"{SIMBOLO} {zona[0]} {zona[1]:.8f} {zona[2]:.8f}" if zona else ""
    ultimo = ULTIMO.read_text(encoding="utf-8").strip() if ULTIMO.exists() else ""
    if not zona or clave == ultimo:
        print(time.strftime("%H:%M"), "Nada nuevo: no mando nada.")
        return False
    mandar_foto(IMAGEN, texto)
    ULTIMO.write_text(clave, encoding="utf-8")
    print(time.strftime("%H:%M"), "Aviso enviado al móvil:\n" + texto)
    return True


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden == "prueba":
        _, _, texto = mirar()
        print(f"Gráfico guardado en {IMAGEN.name}. Ábrelo y míralo. El texto que mandaría:\n{texto}")
        sys.exit()
    if not TOKEN or TOKEN.startswith("TU_") or not MI_CHAT or MI_CHAT.startswith("TU_"):
        sys.exit("Falta TELEGRAM_TOKEN o TELEGRAM_CHAT_ID en el archivo .env (copia .env.ejemplo a .env y rellénalo).")
    if orden == "una":
        una_vuelta()
    else:
        print(f"Vigía en marcha: miro {SIMBOLO} cada {MINUTOS} minutos y solo aviso si pasa algo. Ctrl+C para parar.")
        try:
            while True:
                try:
                    una_vuelta()
                except requests.RequestException as e:
                    print("Fallo de red, lo intento en la siguiente vuelta:", e)
                time.sleep(MINUTOS * 60)
        except KeyboardInterrupt:
            print("\nVigía parado.")
