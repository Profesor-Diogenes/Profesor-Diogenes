# Paso 4 del vídeo: para las preguntas difíciles, le damos a Claude la carpeta y le dejamos buscar a él:
# buscar palabras, abrir páginas y cruzar dos o tres fuentes. Con las reglas de reglas_claude.txt.
#
# Dos maneras de hablar con Claude (se elige en el .env con MODO):
#   MODO=api   -> clave de API de la Consola de Claude (pago por uso, gasta saldo).
#                 Claude solo puede usar dos herramientas que le damos: buscar y leer una página.
#   MODO=plan  -> tu plan Pro/Max a través de Claude Code ("claude -p"):
#                 gasta de los límites de tu plan, no saldo. Solo puede LEER, y arranca dentro de manuales/.
#
# Pruébalo:  python claude_manuales.py "la caldera C200 pierde presión, ¿qué hago?"

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

import buscar

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
MODO = os.getenv("MODO", "api").strip().lower()
MODELO = os.getenv("MODELO", "claude-opus-5-5").strip()
MAX_VUELTAS = 12            # como mucho, tantas búsquedas/lecturas por pregunta
NO_ESTA = "Esto no lo encuentro en los manuales que tengo."


class ErrorClaude(Exception):
    """Algo ha fallado al hablar con Claude: el bot lo cuenta y sigue."""


def reglas():
    texto = (CARPETA / "reglas_claude.txt").read_text(encoding="utf-8")
    ordenadas = CARPETA / "correcciones_ordenadas.md"
    if ordenadas.exists():
        corr = ordenadas.read_text(encoding="utf-8")
    elif buscar.CORRECCIONES.exists():
        corr = buscar.CORRECCIONES.read_text(encoding="utf-8")
    else:
        corr = "(todavía no hay)"
    return f"{texto}\n\nCORRECCIONES DEL EQUIPO:\n{corr}"


# ---------- MODO=api: SDK oficial con dos herramientas nuestras ----------

HERRAMIENTAS = [
    {
        "name": "buscar_en_manuales",
        "description": ("Busca en los manuales. Pon el modelo si lo sabes (por ejemplo 'caldera C200 E05'). "
                        "Devuelve hasta 8 páginas, de mejor a peor, con su cita y sus primeras líneas."),
        "input_schema": {"type": "object", "properties": {"texto": {"type": "string"}},
                         "required": ["texto"], "additionalProperties": False},
    },
    {
        "name": "leer_pagina",
        "description": "Lee una página entera. Pásale la cita tal cual: 'marca/modelo/manual · página N'.",
        "input_schema": {"type": "object", "properties": {"cita": {"type": "string"}},
                         "required": ["cita"], "additionalProperties": False},
    },
]


def usar_herramienta(nombre, datos):
    if nombre == "buscar_en_manuales":
        res = buscar.buscar(datos.get("texto", ""))[:8]
        if not res:
            return "Ninguna página."
        return "\n\n".join(f"{buscar.cita(p)}\n" + "\n".join(p.read_text(encoding="utf-8").splitlines()[1:6])
                           for p in res)
    if nombre == "leer_pagina":
        p = buscar.de_cita("📖 " + datos.get("cita", ""))
        return p.read_text(encoding="utf-8") if p else "Esa página no existe."
    return f"No conozco la herramienta {nombre}."


def preguntar_api(pregunta):
    import anthropic

    clave = os.getenv("ANTHROPIC_API_KEY", "")
    if not clave or "TU_CLAVE" in clave:
        raise ErrorClaude("falta ANTHROPIC_API_KEY en el .env (la sacas en https://platform.claude.com/settings/keys).")
    cliente = anthropic.Anthropic()
    mensajes = [{"role": "user", "content": pregunta}]
    for _ in range(MAX_VUELTAS):
        try:
            r = cliente.messages.create(model=MODELO, max_tokens=16000, system=reglas(),
                                        tools=HERRAMIENTAS, messages=mensajes)
        except anthropic.AuthenticationError:
            raise ErrorClaude("la clave de API no vale. Revisa ANTHROPIC_API_KEY en el .env.")
        except anthropic.NotFoundError:
            raise ErrorClaude(f"no existe el modelo '{MODELO}'. Revisa MODELO en el .env.")
        except anthropic.RateLimitError:
            raise ErrorClaude("demasiadas preguntas seguidas. Espera un minuto.")
        except anthropic.APIStatusError as e:
            if "credit" in str(e).lower():
                raise ErrorClaude("no te queda saldo. Recarga en https://platform.claude.com/settings/billing")
            raise ErrorClaude(f"Claude ha contestado {e.status_code}: {e.message}")
        except anthropic.APIConnectionError:
            raise ErrorClaude("no he podido conectar con Claude. ¿Tienes internet?")
        if r.stop_reason == "refusal":
            raise ErrorClaude("Claude ha preferido no contestar a esta pregunta.")
        if r.stop_reason != "tool_use":
            return "".join(b.text for b in r.content if b.type == "text").strip()
        mensajes.append({"role": "assistant", "content": r.content})
        resultados = [{"type": "tool_result", "tool_use_id": b.id, "content": usar_herramienta(b.name, b.input)}
                      for b in r.content if b.type == "tool_use"]
        mensajes.append({"role": "user", "content": resultados})   # todas las respuestas, juntas
    raise ErrorClaude(f"ha dado más de {MAX_VUELTAS} vueltas sin contestar. Pregúntalo más concreto.")


# ---------- MODO=plan: Claude Code ("claude -p") leyendo la carpeta ----------

def preguntar_plan(pregunta):
    token = os.getenv("CLAUDE_CODE_OAUTH_TOKEN", "")
    if not token or "TU_TOKEN" in token:
        raise ErrorClaude("falta CLAUDE_CODE_OAUTH_TOKEN en el .env. Sácalo con: claude setup-token")
    claude = shutil.which("claude")
    if not claude:
        raise ErrorClaude("no encuentro Claude Code (el programa 'claude'). Instálalo y abre otra terminal.")
    entorno = dict(os.environ)
    entorno.pop("ANTHROPIC_API_KEY", None)        # si está, Claude Code la usaría antes que tu plan
    orden = [claude, "-p",
             "--model", MODELO,
             "--output-format", "json",
             "--tools", "Read,Grep,Glob",          # solo leer y buscar: ni escribir ni ejecutar nada
             "--allowedTools", "Read,Grep,Glob",
             "--max-turns", str(MAX_VUELTAS),
             "--append-system-prompt", reglas(),
             "--no-session-persistence"]
    try:   # se lanza DENTRO de manuales/: ve tus manuales y nada más (ni tu .env)
        p = subprocess.run(orden, input=pregunta, capture_output=True, text=True, encoding="utf-8",
                           cwd=buscar.MANUALES, env=entorno, timeout=600)
    except subprocess.TimeoutExpired:
        raise ErrorClaude("Claude Code ha tardado más de 10 minutos. Prueba otra vez.")
    try:
        r = json.loads(p.stdout)
    except json.JSONDecodeError:
        raise ErrorClaude(f"Claude Code no ha devuelto lo esperado: {(p.stdout + p.stderr)[:300]}")
    if r.get("is_error"):
        raise ErrorClaude(f"Claude Code dice: {r.get('result')}")
    return (r.get("result") or "").strip()


def preguntar(pregunta):
    """Devuelve (respuesta, página citada o None). Si la cita no existe, lo avisa."""
    if MODO not in ("api", "plan"):
        raise ErrorClaude("en el .env, MODO tiene que ser api o plan.")
    texto = preguntar_api(pregunta) if MODO == "api" else preguntar_plan(pregunta)
    if not texto:
        texto = NO_ESTA
    pagina = buscar.de_cita(texto)
    if pagina is None and "no lo encuentro" not in texto.lower():
        texto += "\n\n⚠️ No ha citado una página que exista. No te fíes de esta respuesta."
    return texto, pagina


def texto_simple(peticion):
    """Una pregunta suelta, sin herramientas (la usa ordenar_correcciones.py)."""
    if MODO == "plan":
        return preguntar_plan(peticion)
    import anthropic
    if not os.getenv("ANTHROPIC_API_KEY") or "TU_CLAVE" in os.getenv("ANTHROPIC_API_KEY", ""):
        raise ErrorClaude("falta ANTHROPIC_API_KEY en el .env.")
    try:
        r = anthropic.Anthropic().messages.create(model=MODELO, max_tokens=16000,
                                                  messages=[{"role": "user", "content": peticion}])
    except anthropic.APIError as e:
        raise ErrorClaude(f"Claude ha fallado: {e}")
    return "".join(b.text for b in r.content if b.type == "text").strip()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Uso: python claude_manuales.py "tu pregunta"')
    if not (CARPETA / ".env").exists():
        sys.exit("ERROR: no encuentro el archivo .env. Copia .env.ejemplo como .env y rellénalo.")
    try:
        respuesta, pagina = preguntar(" ".join(sys.argv[1:]))
    except ErrorClaude as e:
        sys.exit(f"ERROR: {e}")
    print(respuesta)
    print("\nPágina en imagen:", pagina.with_suffix(".png") if pagina else "ninguna")
