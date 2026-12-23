# Paso 6 del vídeo: el recordatorio que te salva.
# Cada mañana mira cuántos días le quedan al permiso del banco (el de "Claude en tu día a día 2").
# Si quedan 20 o menos, te avisa por Telegram y te dice qué pedirle a Claude.
# Si ya ha caducado, el aviso es otro, en rojo.
#
# Uso:  python aviso_banco.py           -> avisa solo si toca
#       python aviso_banco.py --prueba  -> lo manda aunque falten meses (para ver que llega)

import json
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
UMBRAL = int(os.getenv("AVISO_DIAS", "20"))
API = os.getenv("TELEGRAM_API", "https://api.telegram.org").rstrip("/")
PIDE = "Renueva el permiso del banco del capítulo 2 antes de que caduque"


def caducidad():
    """La fecha en que caduca el permiso: de la sesión del capítulo 2 o, si no, de PERMISO_CADUCA en el .env."""
    ruta = os.getenv("SESION_BANCO", "")
    if ruta:
        p = Path(ruta) if Path(ruta).is_absolute() else CARPETA / ruta
        if not p.exists():
            sys.exit(f"ERROR: no encuentro la sesión del banco en {p}. Revisa SESION_BANCO en el .env.")
        hasta = json.loads(p.read_text(encoding="utf-8")).get("valid_until", "")
        if not hasta:
            return None
        return datetime.fromisoformat(re.sub(r"\.\d+", "", hasta).replace("Z", "+00:00")).date()
    fecha = os.getenv("PERMISO_CADUCA", "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        sys.exit("ERROR: pon en el .env SESION_BANCO (la sesión del capítulo 2) o PERMISO_CADUCA=AAAA-MM-DD.")
    return date.fromisoformat(fecha)


def mensaje(caduca, hoy, prueba):
    if caduca is None:
        return "⚠️ Banco: no sé cuándo caduca el permiso. Míralo en el portal de tu proveedor."
    quedan = (caduca - hoy).days
    if quedan < 0:
        return (f"🔴 CADUCADO hace {-quedan} días ({caduca:%d/%m/%Y}): el programa del banco ya no puede leer "
                f"tus movimientos.\nPídele a Claude: «Renueva el permiso del banco del capítulo 2, que ha caducado»")
    if quedan <= UMBRAL or prueba:
        return (f"🟠 Al permiso del banco le quedan {quedan} días (caduca el {caduca:%d/%m/%Y}).\n"
                f"Pídele a Claude: «{PIDE}»" + ("\n(modo prueba)" if prueba else ""))
    return None


def main():
    prueba = "--prueba" in sys.argv
    caduca = caducidad()
    if caduca:
        q = (caduca - date.today()).days
        print(f"El permiso caduca el {caduca:%d/%m/%Y}: " + (f"quedan {q} días." if q >= 0 else f"caducó hace {-q} días."))
    texto = mensaje(caduca, date.today(), prueba)
    if not texto:
        print(f"Quedan más de {UMBRAL} días: nada que avisar.")
        return
    token, chat = os.getenv("TELEGRAM_TOKEN", ""), os.getenv("TELEGRAM_CHAT_ID", "")
    if not token or "TU_" in token or not chat.lstrip("-").isdigit():
        print("(Sin Telegram en el .env: el aviso sale solo aquí)\n" + texto)
        return
    try:
        r = requests.post(f"{API}/bot{token}/sendMessage", data={"chat_id": chat, "text": texto}, timeout=30)
        r.raise_for_status()
    except requests.RequestException as e:
        sys.exit(f"ERROR: no he podido mandar el aviso por Telegram ({str(e).replace(token, '***')}).\n{texto}")
    print("ENVIADO por Telegram:\n" + texto)


if __name__ == "__main__":
    main()
