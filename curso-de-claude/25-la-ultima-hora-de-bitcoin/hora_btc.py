# La última hora de Bitcoin contada por Claude (Curso de Claude 25).
#
# 1. Baja de la dirección pública de Binance (gratis y sin clave) las 60 velas
#    de 1 minuto de BTC: apertura, máximo, mínimo, cierre y volumen.
# 2. Se las pasa a Claude con la pregunta del vídeo.
# 3. Te enseña la respuesta y lo que ha costado (trozos de texto de entrada y salida).
#
# Dos maneras de hablar con Claude (se elige en el .env con MODO):
#   MODO=api   -> clave de API de la Consola de Claude (pago por uso, gasta saldo).
#   MODO=plan  -> tu plan Pro/Max a través de Claude Code ("claude -p"):
#                 gasta de los límites de tu plan, no saldo.
#
# Uso:  python hora_btc.py

import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

load_dotenv()

# Dirección pública de Binance para velas. Si en tu país no responde, prueba en el .env
# BINANCE_URL=https://data-api.binance.vision (la de solo datos públicos de mercado).
BINANCE_URL = os.getenv("BINANCE_URL", "https://api.binance.com").rstrip("/")
PAR = os.getenv("PAR", "BTCUSDT")
MODO = os.getenv("MODO", "api").strip().lower()
MODELO = os.getenv("MODELO", "claude-opus-5-5").strip()

PREGUNTA = (
    "Coge de Binance la última hora de Bitcoin en velas de un minuto y cuéntame en seis "
    "líneas cómo ha ido: precio de inicio y final, máximo y mínimo, si hubo algún "
    "movimiento brusco y cómo va el volumen. Sin consejos de compra o venta. "
    "Responde en español de España."
)

# Precio en dólares por millón de trozos (entrada, salida). Consultado el 9-nov-2026 en
# https://platform.claude.com/docs/en/about-claude/pricing (puede cambiar).
PRECIOS = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}


def salir(texto):
    print("ERROR:", texto)
    sys.exit(1)


def velas():
    """Las últimas 60 velas de 1 minuto, como líneas de texto."""
    url = f"{BINANCE_URL}/api/v3/klines"
    try:
        r = requests.get(url, params={"symbol": PAR, "interval": "1m", "limit": 60}, timeout=15)
    except requests.RequestException as e:
        salir(f"no he podido hablar con Binance ({e}). ¿Tienes internet?")
    if r.status_code == 451:
        salir("Binance no deja usar esa dirección desde tu país. "
              "Pon en el .env BINANCE_URL=https://data-api.binance.vision y vuelve a probar.")
    if r.status_code != 200:
        salir(f"Binance ha contestado {r.status_code}: {r.text[:200]}")
    filas = []
    for v in r.json():  # [hora_apertura, apertura, máximo, mínimo, cierre, volumen, ...]
        hora = datetime.fromtimestamp(v[0] / 1000, timezone.utc).strftime("%H:%M")
        a, mx, mn, c, vol = (float(x) for x in v[1:6])
        filas.append(f"{hora} {a:.2f} {mx:.2f} {mn:.2f} {c:.2f} {vol:.3f}")
    return filas


def preguntar_api(texto):
    """MODO=api: SDK oficial de Anthropic con tu clave de la Consola."""
    import anthropic

    if not os.getenv("ANTHROPIC_API_KEY") or "TU_CLAVE" in os.getenv("ANTHROPIC_API_KEY", ""):
        salir("falta ANTHROPIC_API_KEY en el .env (la sacas en https://platform.claude.com/settings/keys).")
    cliente = anthropic.Anthropic()  # lee ANTHROPIC_API_KEY del entorno
    try:
        r = cliente.messages.create(
            model=MODELO,
            max_tokens=16000,
            messages=[{"role": "user", "content": texto}],
        )
    except anthropic.AuthenticationError:
        salir("la clave de API no vale. Revisa ANTHROPIC_API_KEY en el .env.")
    except anthropic.NotFoundError:
        salir(f"no existe el modelo '{MODELO}'. Revisa MODELO en el .env.")
    except anthropic.RateLimitError:
        salir("demasiadas peticiones seguidas. Espera un minuto.")
    except anthropic.APIStatusError as e:
        if "credit" in str(e).lower():
            salir("no te queda saldo. Recarga en https://platform.claude.com/settings/billing")
        salir(f"Claude ha contestado {e.status_code}: {e.message}")
    except anthropic.APIConnectionError:
        salir("no he podido conectar con Claude. ¿Tienes internet?")
    if r.stop_reason == "refusal":
        salir("Claude ha preferido no contestar a esta pregunta.")
    respuesta = "".join(b.text for b in r.content if b.type == "text").strip()
    entrada, salida = r.usage.input_tokens, r.usage.output_tokens
    coste = None
    if r.model in PRECIOS or MODELO in PRECIOS:
        pe, ps = PRECIOS.get(r.model) or PRECIOS[MODELO]
        coste = (entrada * pe + salida * ps) / 1_000_000
    return respuesta, entrada, salida, coste, r.model


def preguntar_plan(texto):
    """MODO=plan: "claude -p" de Claude Code con tu plan mensual (CLAUDE_CODE_OAUTH_TOKEN)."""
    token = os.getenv("CLAUDE_CODE_OAUTH_TOKEN", "")
    if not token or "TU_TOKEN" in token:
        salir("falta CLAUDE_CODE_OAUTH_TOKEN en el .env. Sácalo con: claude setup-token")
    claude = shutil.which("claude")
    if not claude:
        salir("no encuentro Claude Code (el programa 'claude'). Instálalo y abre otra terminal.")
    entorno = dict(os.environ)
    entorno.pop("ANTHROPIC_API_KEY", None)  # si está, Claude Code la usaría antes que tu plan
    orden = [claude, "-p",
             "--model", MODELO,             # modelo bueno, no el pequeño
             "--output-format", "json",     # así sabemos lo que ha gastado
             "--tools", "",                 # sin herramientas: solo leer y contestar
             "--no-session-persistence"]
    # Se lanza desde una carpeta vacía para que no lea archivos tuyos.
    with tempfile.TemporaryDirectory() as vacia:
        try:
            p = subprocess.run(orden, input=texto, capture_output=True, text=True,
                               encoding="utf-8", cwd=vacia, env=entorno, timeout=300)
        except subprocess.TimeoutExpired:
            salir("Claude Code ha tardado más de 5 minutos. Prueba otra vez.")
    try:
        r = json.loads(p.stdout)
    except json.JSONDecodeError:
        salir(f"Claude Code no ha devuelto lo esperado:\n{p.stdout[:300]}{p.stderr[:300]}")
    if r.get("is_error"):
        salir(f"Claude Code dice: {r.get('result')}")
    u = r.get("usage", {})
    entrada = (u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
               + u.get("cache_read_input_tokens", 0))
    modelo = next(iter(r.get("modelUsage", {})), MODELO)
    return r.get("result", "").strip(), entrada, u.get("output_tokens", 0), r.get("total_cost_usd"), modelo


def main():
    if not os.path.exists(".env"):
        salir("no encuentro el archivo .env. Copia .env.ejemplo como .env y rellénalo.")
    if MODO not in ("api", "plan"):
        salir("en el .env, MODO tiene que ser api o plan.")

    filas = velas()
    print(f"{len(filas)} velas de 1 minuto de {PAR} (hora UTC, apertura, máx, mín, cierre, volumen)")
    for f in filas[:3]:
        print("  " + f)
    print("  ...")
    print("  " + filas[-1])

    texto = (PREGUNTA + "\n\nDatos (hora UTC, apertura, máximo, mínimo, cierre, volumen en BTC):\n"
             + "\n".join(filas))
    print(f"\nPreguntando a Claude ({MODELO}, modo {MODO})...\n")
    if MODO == "api":
        respuesta, entrada, salida, coste, modelo = preguntar_api(texto)
    else:
        respuesta, entrada, salida, coste, modelo = preguntar_plan(texto)

    print("--- Claude ---")
    print(respuesta)
    print("\n--- Lo que ha costado ---")
    print(f"Modelo: {modelo}")
    print(f"Trozos de entrada: {entrada}   Trozos de salida: {salida}")
    if MODO == "api":
        if coste is not None:
            print(f"Coste aproximado: {coste:.4f} $ (de tu saldo de la Consola)")
    else:
        if coste is not None:
            print(f"Equivale a unos {coste:.4f} $ de API, pero no te lo cobran: sale de los límites de tu plan.")
    print("Una pregunta así cuesta poco. Pedirla cada minuto, sí se nota.")


if __name__ == "__main__":
    main()
