"""Lo que comparten el portero y el servidor: leer el .env, la lista y la firma de Telegram."""
import hashlib
import hmac
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import parse_qsl

from dotenv import load_dotenv

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")

AUTORIZADOS = CARPETA / "datos" / "autorizados.json"   # los que ya pasaron por el portero
SIETE_DIAS = 7 * 24 * 3600


def dato(nombre, por_defecto=None):
    """Lee un dato del .env. Si falta uno obligatorio, avisa claro y para."""
    valor = os.getenv(nombre, por_defecto)
    if valor is None or "TU_" in valor:
        sys.exit(f"Falta {nombre} en el archivo .env (copia .env.ejemplo a .env y rellénalo).")
    return valor


def normaliza(telefono, prefijo="34"):
    """Deja todos los números igual: sin +, espacios ni guiones, y con prefijo de país."""
    n = re.sub(r"\D", "", telefono or "")
    if n.startswith("00"):
        n = n[2:]                      # 0034... -> 34...
    if len(n) <= 9:
        n = prefijo + n                # sin prefijo -> se lo ponemos
    return n


def telefonos_autorizados():
    prefijo = dato("PREFIJO", "34")
    lista = dato("TELEFONOS_AUTORIZADOS")
    return {normaliza(t, prefijo) for t in lista.split(",") if t.strip()}


def decide(quien_envia, dueno_contacto, telefono, permitidos, prefijo="34"):
    """El portero: el contacto tiene que ser de quien lo manda y estar en tu lista."""
    if dueno_contacto != quien_envia:
        return "RECHAZADO: el contacto no es suyo"
    if normaliza(telefono, prefijo) not in permitidos:
        return "RECHAZADO: no está en la lista"
    return "DENTRO"


def leer_autorizados():
    if not AUTORIZADOS.exists():
        return set()
    return set(json.loads(AUTORIZADOS.read_text(encoding="utf-8")))


def apuntar(usuario_id):
    ids = leer_autorizados() | {usuario_id}
    AUTORIZADOS.parent.mkdir(exist_ok=True)
    AUTORIZADOS.write_text(json.dumps(sorted(ids)), encoding="utf-8")


class Fuera(Exception):
    """Petición rechazada: (código HTTP, motivo)."""


def comprobar_firma(init_data, token, ahora=None):
    """Receta oficial de Telegram (core.telegram.org/bots/webapps):
    todos los campos menos 'hash', ordenados, uno por línea; la clave secreta es
    HMAC-SHA256("WebAppData", token); y la firma, HMAC-SHA256(clave, texto)."""
    datos = dict(parse_qsl(init_data or "", keep_blank_values=True))
    firma = datos.pop("hash", "")
    if not firma:
        raise Fuera(401, "sin datos de Telegram")
    texto = "\n".join(f"{k}={v}" for k, v in sorted(datos.items()))
    secreto = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    buena = hmac.new(secreto, texto.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(buena, firma):
        raise Fuera(401, "firma mala")
    ahora = time.time() if ahora is None else ahora
    if ahora - int(datos.get("auth_date", 0)) > SIETE_DIAS:
        raise Fuera(401, "caducado: vuelve a abrir la app desde el bot")
    return json.loads(datos.get("user", "{}"))
