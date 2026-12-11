"""Pide la voz a ElevenLabs por trozos: corta entre párrafos, encadena cada trozo con los
anteriores, usa siempre los mismos ajustes y no vuelve a pedir (ni a pagar) un trozo ya hecho.

Uso:
  python voz.py guion_ejemplo.txt --prueba     # no llama a nadie: enseña lo que pediría
  python voz.py guion_ejemplo.txt              # de verdad (gasta créditos de ElevenLabs)
  python voz.py guion_ejemplo.txt --rehacer 3  # borra el trozo 3 y lo pide otra vez
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import requests
from dotenv import dotenv_values

CARPETA = Path(__file__).resolve().parent
AUDIO = CARPETA / "audio"
API = "https://api.elevenlabs.io/v1/"
MAXIMO_LETRAS = 600          # tamaño de cada trozo; nunca se corta a media frase


def cargar_clave(servicio):
    """Cada servicio, su archivo aparte: claves/elevenlabs.env, claves/leonardo.env..."""
    archivo = CARPETA / "claves" / f"{servicio}.env"
    if not archivo.exists():
        sys.exit(f"Falta {archivo.relative_to(CARPETA)}: copia {archivo.name}.ejemplo a {archivo.name} y pon tu clave.")
    clave = next(iter(dotenv_values(archivo).values()), "") or ""
    if not clave or "TU_CLAVE" in clave:
        sys.exit(f"La clave de {archivo.relative_to(CARPETA)} está sin rellenar.")
    return clave


# Los ajustes de la voz, en un solo archivo. No se tocan de un vídeo a otro.
AJUSTES = json.loads((CARPETA / "ajustes_voz.json").read_text(encoding="utf-8"))


def trocear(texto, maximo=MAXIMO_LETRAS):
    """Junta párrafos enteros hasta 'maximo' letras. Un párrafo nunca se parte."""
    parrafos = [p.strip() for p in texto.replace("\r\n", "\n").split("\n\n") if p.strip()]
    trozos, actual = [], ""
    for p in parrafos:
        if actual and len(actual) + 2 + len(p) > maximo:
            trozos.append(actual)
            actual = p
        else:
            actual = f"{actual}\n\n{p}" if actual else p
    return trozos + ([actual] if actual else [])


def huella(texto):
    """Cambia si cambia el texto o los ajustes: entonces, y solo entonces, se vuelve a pedir."""
    return hashlib.sha256((texto + json.dumps(AJUSTES, sort_keys=True)).encode()).hexdigest()[:8]


def pedir(texto, anteriores, clave):
    a = AJUSTES
    r = requests.post(
        f"{API}text-to-speech/{a['voice_id']}",
        headers={"xi-api-key": clave},
        json={"text": texto, "model_id": a["model_id"], "seed": a["seed"],
              "voice_settings": {"stability": a["stability"], "similarity_boost": a["similarity_boost"]},
              "previous_request_ids": anteriores[-3:]},      # encadenado: como mucho los 3 últimos
        timeout=120)
    if r.status_code == 401:
        sys.exit("ElevenLabs dice que la clave no vale (401). Revisa claves/elevenlabs.env.")
    if r.status_code in (402, 429) or "quota" in r.text.lower():
        sys.exit(f"ElevenLabs no lo hace ({r.status_code}): ¿te has quedado sin créditos? {r.text[:200]}")
    if not r.ok:
        sys.exit(f"ElevenLabs ha fallado ({r.status_code}): {r.text[:300]}")
    return r.content, r.headers.get("request-id", "")


def main():
    p = argparse.ArgumentParser(description="La voz por trozos, encadenada y sin pagar dos veces.")
    p.add_argument("guion")
    p.add_argument("--prueba", action="store_true", help="no llama a ElevenLabs, solo enseña lo que haría")
    p.add_argument("--rehacer", type=int, metavar="N", help="borra el trozo N y lo vuelve a pedir")
    args = p.parse_args()

    if AJUSTES["voice_id"].startswith("ID_DE_TU_VOZ") and not args.prueba:
        sys.exit("Pon el ID de tu voz en ajustes_voz.json (o prueba antes con --prueba).")
    clave = None if args.prueba else cargar_clave("elevenlabs")
    trozos = trocear(Path(args.guion).read_text(encoding="utf-8"))
    AUDIO.mkdir(exist_ok=True)
    ext = ".prueba" if args.prueba else ".mp3"
    ids, archivos, letras_pedidas = [], [], 0

    for i, texto in enumerate(trozos, 1):
        f = AUDIO / f"trozo_{i:02d}_{huella(texto)}{ext}"
        if args.rehacer == i:
            f.unlink(missing_ok=True)
            print(f"trozo {i}: lo borro para rehacerlo")
        if f.exists():
            print(f"trozo {i}: ya hecho y sin cambios -> no se pide (0 créditos)")
        else:
            for viejo in AUDIO.glob(f"trozo_{i:02d}_*{ext}*"):   # versiones viejas de este trozo
                viejo.unlink()
            antes = ", ".join(f"trozo {n}" for n in range(max(1, i - 3), i)) or "nada"
            if args.prueba:
                print(f"trozo {i}: se pediría ({len(texto)} letras), encadenado a: {antes}")
                audio, rid = texto.encode("utf-8"), f"prueba-{i}"
            else:
                print(f"trozo {i}: pidiendo ({len(texto)} letras), encadenado a: {antes}")
                audio, rid = pedir(texto, ids, clave)
            f.write_bytes(audio)
            f.with_name(f.name + ".id").write_text(rid, encoding="utf-8")
            letras_pedidas += len(texto)
        ids.append(f.with_name(f.name + ".id").read_text(encoding="utf-8"))
        archivos.append(f)

    if not args.prueba:
        completo = AUDIO / "completo.mp3"
        completo.write_bytes(b"".join(a.read_bytes() for a in archivos))
        print(f"Listo: {completo.relative_to(CARPETA)} ({len(archivos)} trozos).")
    print(f"Letras pedidas esta vez: {letras_pedidas}. Escúchalo entero: si un trozo suena distinto, --rehacer N.")


if __name__ == "__main__":
    main()
