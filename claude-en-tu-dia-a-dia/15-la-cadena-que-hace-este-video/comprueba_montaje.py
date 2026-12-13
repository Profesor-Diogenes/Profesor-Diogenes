"""Comprueba las anclas antes de montar, y el vídeo después. Si algo falla, no se monta ni se publica.

Antes de montar (con la transcripción de Whisper y tu plan de imágenes):
- Cada ancla, de cinco palabras o más y SIN números (la transcripción escribe
  las cifras con números y el guion en letra: no casan).
- Cada ancla aparece UNA sola vez en la transcripción.
- La primera imagen, en el segundo cero; nunca más de 40 segundos sin cambiar.
- Las imágenes, en orden: si una entra antes que la anterior, se pisan.
Si todo va bien, deja `tiempos.json` con el segundo en que entra cada imagen.

Después de montar (opcional, necesita ffprobe, que viene con ffmpeg):
- El vídeo dura lo mismo que el audio.

Uso:
    python comprueba_montaje.py transcripcion.json plan.json
    python comprueba_montaje.py transcripcion.json plan.json --video montaje.mp4 --audio voz.mp3
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

MIN_PALABRAS = 5
MAX_SIN_CAMBIAR = 40.0   # segundos
TOLERANCIA = 0.5         # segundos de diferencia entre vídeo y audio
NUMEROS = r"\d|\b(dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|veinte|treinta|cuarenta|cincuenta|cien|mil)\b"


def normaliza(texto):
    return re.findall(r"[^\W_]+", texto.lower())


def leer_json(ruta):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"No encuentro {ruta}")


def palabras_de_whisper(tr):
    """Lista de (palabra, segundo) del JSON de Whisper (hecho con --word_timestamps True)."""
    out = []
    for seg in tr.get("segments", []):
        if "words" not in seg:
            sys.exit("La transcripción no trae el segundo de cada palabra: hazla con --word_timestamps True")
        for w in seg["words"]:
            for p in normaliza(w["word"]):
                out.append((p, float(w["start"])))
    if not out:
        sys.exit("La transcripción está vacía.")
    fin = max(float(s["end"]) for s in tr["segments"])
    return out, fin


def duracion(ruta):
    if not shutil.which("ffprobe"):
        sys.exit("Para medir el vídeo y el audio hace falta ffprobe (viene con ffmpeg).")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(ruta)], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"No puedo medir {ruta}: {r.stderr.strip()}")
    return float(r.stdout)


def main():
    p = argparse.ArgumentParser(description="Comprueba anclas y montaje.")
    p.add_argument("transcripcion", help="el JSON que deja Whisper")
    p.add_argument("plan", help="tu plan de imágenes: foto + ancla")
    p.add_argument("--video", help="el vídeo montado (para comprobar que dura lo que el audio)")
    p.add_argument("--audio", help="el audio de la voz")
    a = p.parse_args()

    palabras, fin_audio = palabras_de_whisper(leer_json(a.transcripcion))
    texto = [w for w, _ in palabras]
    plan = leer_json(a.plan)["imagenes"]
    fallos, tiempos = [], []

    for img in plan:
        foto, ancla = img["foto"], img["ancla"]
        trozo = normaliza(ancla)
        if len(trozo) < MIN_PALABRAS:
            fallos.append(f"{foto}: ancla corta («{ancla}»), mínimo {MIN_PALABRAS} palabras")
        if re.search(NUMEROS, ancla.lower()):
            fallos.append(f"{foto}: ancla con número «{ancla}» → busca otra frase sin cifras")
            continue
        sitios = [i for i in range(len(texto) - len(trozo) + 1) if texto[i:i + len(trozo)] == trozo]
        if len(sitios) != 1:
            fallos.append(f"{foto}: el ancla «{ancla}» aparece {len(sitios)} veces (tiene que ser 1)")
            continue
        tiempos.append({"foto": foto, "entra": palabras[sitios[0]][1]})

    if not fallos:
        tiempos[0]["entra"] = 0.0  # la primera imagen, en el segundo cero
        marcas = [t["entra"] for t in tiempos] + [fin_audio]
        for t, (x, y) in zip(tiempos, zip(marcas, marcas[1:])):
            if y < x:
                fallos.append(f"{t['foto']}: la siguiente imagen entra antes que ella (se pisan)")
            elif y - x > MAX_SIN_CAMBIAR:
                fallos.append(f"{t['foto']}: {y - x:.0f} s sin cambiar de imagen (máximo {MAX_SIN_CAMBIAR:.0f})")

    if a.video:
        dur_audio = duracion(a.audio) if a.audio else fin_audio
        dur_video = duracion(a.video)
        print(f"vídeo {dur_video:.2f} s · audio {dur_audio:.2f} s")
        if abs(dur_video - dur_audio) > TOLERANCIA:
            fallos.append(f"el vídeo no dura lo que el audio ({dur_video:.2f} s frente a {dur_audio:.2f} s)")

    for f in fallos:
        print("FALLO", f)
    if fallos:
        print("NO se monta")
        sys.exit(1)
    for t in tiempos:
        print(f"{t['entra']:7.2f} s  {t['foto']}")
    Path("tiempos.json").write_text(json.dumps(tiempos, ensure_ascii=False, indent=1), encoding="utf-8")
    print("TODO OK: el montaje dura lo que el audio" if a.video else "TODO OK: se puede montar (tiempos en tiempos.json)")


if __name__ == "__main__":
    main()
