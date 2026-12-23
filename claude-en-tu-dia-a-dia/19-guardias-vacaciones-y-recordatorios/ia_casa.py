# Paso 2 del vídeo: la inteligencia artificial de casa (un modelo en tu ordenador, con Ollama)
# SOLO ENTIENDE el mensaje y lo convierte en una orden. No decide nada:
# ni quién lo pide (eso lo dice el número de chat), ni si se puede (eso lo dicen las reglas).
#
# Pruébalo:  python ia_casa.py "me cojo del 7 al 11 de diciembre"

import json
import os
import re
import sys
from datetime import date

import requests
from dotenv import load_dotenv

load_dotenv()
OLLAMA = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
MODELO = os.getenv("OLLAMA_MODELO", "qwen3:8b")
ACCIONES = {"pedir_vacaciones", "ver_dias", "ver_guardias", "nada"}

PEDIDO = """Convierte el mensaje en una orden. Hoy es {hoy}.
Devuelve SOLO un JSON con estas claves:
  "accion": una de pedir_vacaciones, ver_dias, ver_guardias, nada
  "desde" y "hasta": fechas AAAA-MM-DD (solo si pide vacaciones; si no, null)
Si dice un día sin año, es el próximo que venga. "del 7 al 11" incluye el 7 y el 11.
No decidas si se puede o no. No añadas nada más.
Mensaje: {mensaje}"""


class IANoResponde(Exception):
    pass


def entender(mensaje, hoy=None):
    """Devuelve {'accion', 'desde', 'hasta'} o None si no lo ha entendido."""
    hoy = hoy or date.today()
    datos = {"model": MODELO, "prompt": PEDIDO.format(hoy=hoy.isoformat(), mensaje=mensaje),
             "format": "json", "stream": False, "options": {"temperature": 0}}
    try:
        r = requests.post(f"{OLLAMA}/api/generate", json=datos, timeout=300)
        r.raise_for_status()
        orden = json.loads(r.json()["response"])
    except (requests.RequestException, KeyError, ValueError) as e:
        raise IANoResponde(f"la IA de casa no responde ({type(e).__name__})")
    # lo que devuelve la IA se COMPRUEBA: si no encaja, no vale
    if not isinstance(orden, dict) or orden.get("accion") not in ACCIONES:
        return None
    if orden["accion"] == "pedir_vacaciones":
        for k in ("desde", "hasta"):
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(orden.get(k))):
                return None
            try:
                date.fromisoformat(orden[k])
            except ValueError:
                return None
    return {"accion": orden["accion"], "desde": orden.get("desde"), "hasta": orden.get("hasta")}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Uso: python ia_casa.py "tu mensaje"')
    try:
        print(entender(" ".join(sys.argv[1:])))
    except IANoResponde as e:
        sys.exit(f"ERROR: {e}. ¿Está Ollama encendido en {OLLAMA}?")
