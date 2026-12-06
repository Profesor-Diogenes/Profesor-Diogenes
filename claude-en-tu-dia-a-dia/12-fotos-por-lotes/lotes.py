"""Fotos por lotes con el modo por lotes de Google (Batch API): a mitad de precio.

Tres órdenes:
  python lotes.py preparar   -> lee las escenas que esperan y arma el lote. No gasta nada.
  python lotes.py enviar     -> sube el lote y saca esas escenas de la cola (no se piden dos veces).
  python lotes.py recoger    -> pregunta si el lote ha terminado y, si sí, deja cada foto
                                en la carpeta de su capítulo: capitulos/<capítulo>/

Opcional: --tarea NOMBRE (por defecto "fotos"). Cada tarea pide solo sus escenas.

Carpetas:
  cola/       escenas que esperan (un .json por escena)
  repetir/    las que has marcado como malas: si hay alguna, el siguiente lote lleva SOLO esas
  enviadas/   escenas ya pedidas
  lotes/      lotes preparados y enviados
  capitulos/  las fotos, cada una en la carpeta de su capítulo
  antiguas/   la foto vieja cuando una se repite (y cambios.txt apunta qué se cambió)
  fallos.txt  peticiones que volvieron sin imagen: decides tú si se vuelven a pedir
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

import estudio

CARPETA = Path(__file__).resolve().parent
COLA, REPETIR, ENVIADAS, LOTES, CAPS, ANTIGUAS = (
    CARPETA / d for d in ("cola", "repetir", "enviadas", "lotes", "capitulos", "antiguas")
)
FALLOS, CAMBIOS = CARPETA / "fallos.txt", CARPETA / "cambios.txt"
TERMINADOS = {"JOB_STATE_SUCCEEDED", "JOB_STATE_PARTIALLY_SUCCEEDED"}
FALLIDOS = {"JOB_STATE_FAILED", "JOB_STATE_CANCELLED", "JOB_STATE_EXPIRED"}
LIMITE_EN_LINEA = 19 * 1024 * 1024  # Google admite hasta 20 MB por lote "en línea"


def leer(f):
    return json.loads(Path(f).read_text(encoding="utf-8"))


def escribir(f, datos):
    Path(f).write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")


def apunta(fichero, linea):
    with open(fichero, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M ") + linea + "\n")


def pendientes(tarea):
    """Las de repetir van primero y, si las hay, van SOLO esas. Cada tarea, solo lo suyo."""
    def de_la_tarea(carpeta):
        return [f for f in sorted(carpeta.glob("*.json")) if leer(f).get("tarea", "fotos") == tarea]

    return de_la_tarea(REPETIR) or de_la_tarea(COLA)


def preparar(tarea):
    fs = pendientes(tarea)
    if not fs:
        print(f"No hay escenas de la tarea '{tarea}' en cola/ ni en repetir/.")
        return
    for f in fs:
        for a in estudio.revisar(leer(f)["texto"]):
            print(f"  AVISO {f.name}: {a}")
    escribir(LOTES / f"{tarea}.preparado", {"tarea": tarea, "ficheros": [str(f.relative_to(CARPETA)) for f in fs]})
    print(f"Lote preparado ({tarea}): {len(fs)} escenas. Coste 0: no se ha enviado nada.")
    for f in fs:
        print("  ", f.relative_to(CARPETA).as_posix())


def peticion(clave, escena):
    from google.genai import types

    return types.InlinedRequest(
        contents=[types.Content(role="user", parts=estudio.contenido(escena["texto"], escena.get("manos", False)))],
        config=estudio.configuracion(),
        metadata={"key": clave},
    )


def enviar(tarea):
    prep = LOTES / f"{tarea}.preparado"
    if not prep.exists():
        sys.exit(f"Primero: python lotes.py preparar --tarea {tarea}")
    ficheros = [CARPETA / f for f in leer(prep)["ficheros"]]
    faltan = [f for f in ficheros if not f.exists()]
    if faltan:
        sys.exit(f"Han cambiado las escenas desde que preparaste ({faltan[0].name}). Vuelve a preparar.")
    peticiones = [peticion(f.stem, leer(f)) for f in ficheros]
    tamano = sum(len(p.model_dump_json(exclude_none=True)) for p in peticiones)
    if tamano > LIMITE_EN_LINEA:
        sys.exit(f"El lote pesa {tamano / 1e6:.1f} MB y el límite es 20 MB: deja menos escenas en la cola "
                 "o usa fotos de referencia más pequeñas.")
    google = estudio.cliente()  # guárdalo en una variable: si no, se cierra antes de usarlo
    lote = google.batches.create(
        model=estudio.MODELO, src=peticiones, config={"display_name": f"{tarea}-{time.strftime('%Y%m%d-%H%M%S')}"}
    )
    # Ya está en Google: fuera de la cola, para no pedirlas dos veces.
    claves = []
    for f in ficheros:
        escena = leer(f)
        escena.update(estado="enviada", lote=lote.name)
        escribir(ENVIADAS / f.name, escena)
        f.unlink()
        claves.append(f.stem)
    nombre = lote.name.replace("/", "_")
    escribir(LOTES / f"{nombre}.enviado", {"id": lote.name, "tarea": tarea, "claves": claves})
    prep.unlink()
    origen = ficheros[0].parent.name
    print(f"Enviado {lote.name}: {len(ficheros)} escenas movidas de {origen}/ a enviadas/.")
    print("Google da hasta 24 horas, aunque casi siempre tarda mucho menos. Luego: python lotes.py recoger")


CANDADO = LOTES / ".candado"


def poner_candado():
    """Para que dos tareas no recojan a la vez. Vale en Windows, Mac y Linux."""
    if CANDADO.exists() and time.time() - CANDADO.stat().st_mtime > 3600:
        CANDADO.unlink()  # se quedó puesto por un corte de luz o similar
    try:
        os.close(os.open(CANDADO, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        return True
    except FileExistsError:
        return False


def extension(mime):
    return ".jpg" if "jpeg" in (mime or "") else ".png"


def guardar_foto(clave, escena, datos, mime):
    carpeta = CAPS / escena["capitulo"]
    carpeta.mkdir(parents=True, exist_ok=True)
    viejas = list(carpeta.glob(clave + ".*"))
    destino = carpeta / (clave + extension(mime))
    for vieja in viejas:  # una repetida: la vieja se guarda aparte y se apunta el cambio
        aparte = ANTIGUAS / f"{clave}_{time.strftime('%Y%m%d-%H%M%S')}{vieja.suffix}"
        shutil.move(vieja, aparte)
        apunta(CAMBIOS, f"{destino.relative_to(CARPETA).as_posix()} cambiada (la vieja está en "
                        f"{aparte.relative_to(CARPETA).as_posix()})")
        (carpeta / ".avisado").unlink(missing_ok=True)  # que te mande otra vez el álbum
    destino.write_bytes(datos)
    estudio.quitar_bandas(destino)
    rel = destino.relative_to(CARPETA).as_posix()
    print(f"  {'CAMBIADA' if viejas else 'ok'} {rel}" + (" (la vieja, en antiguas/)" if viejas else ""))


def fallo(clave, escena, motivo):
    escena["estado"] = "fallo"
    escribir(ENVIADAS / f"{clave}.json", escena)
    apunta(FALLOS, f"{clave} ({escena['capitulo']}): {motivo}. Decides tú si se vuelve a pedir.")
    print(f"  FALLO {clave} -> apuntada en fallos.txt")


def recoger_lote(cliente, fichero):
    info = leer(fichero)
    lote = cliente.batches.get(name=info["id"])
    estado = lote.state.name if lote.state else "DESCONOCIDO"
    if estado in FALLIDOS:
        print(f"[{info['tarea']}] {info['id']}: {estado}. Ninguna foto; todas a fallos.txt.")
        for clave in info["claves"]:
            fallo(clave, leer(ENVIADAS / f"{clave}.json"), f"el lote acabó en {estado}")
        fichero.rename(fichero.with_suffix(".recogido"))
        return
    if estado not in TERMINADOS:  # nunca dar fotos por perdidas: esperar a que diga terminado
        print(f"[{info['tarea']}] {info['id']}: {estado}. Aún no ha terminado; vuelve a recoger luego.")
        return
    print(f"[{info['tarea']}] {info['id']}: terminado.")
    respuestas = (lote.dest.inlined_responses if lote.dest else None) or []
    vistas = set()
    for i, r in enumerate(respuestas):
        # Cada respuesta trae su clave; si tu versión de google-genai no la lee, vale el orden (es el mismo).
        clave = (getattr(r, "metadata", None) or {}).get("key") or (info["claves"][i] if i < len(info["claves"]) else None)
        if clave not in info["claves"]:
            continue
        vistas.add(clave)
        escena = leer(ENVIADAS / f"{clave}.json")
        imagen = None
        if r.response:
            for cand in r.response.candidates or []:
                for parte in (cand.content.parts if cand.content else None) or []:
                    if parte.inline_data and parte.inline_data.data:
                        imagen = parte.inline_data
                        break
                if imagen:
                    break
        if not imagen:  # sin imagen: a la lista de fallos, NO se repite sola
            motivo = f"error {r.error.message}" if r.error and r.error.message else "volvió sin imagen"
            fallo(clave, escena, motivo)
            continue
        guardar_foto(clave, escena, imagen.data, imagen.mime_type)
        escena["estado"] = "hecha"
        escribir(ENVIADAS / f"{clave}.json", escena)
    for clave in info["claves"]:
        if clave not in vistas:
            fallo(clave, leer(ENVIADAS / f"{clave}.json"), "no vino en la respuesta")
    fichero.rename(fichero.with_suffix(".recogido"))


def recoger(tarea):
    if not poner_candado():
        print(f"[{tarea}] Candado puesto: otra tarea está recogiendo. No toco nada; prueba en un rato.")
        return
    try:
        enviados = [f for f in sorted(LOTES.glob("*.enviado")) if leer(f)["tarea"] == tarea]
        if not enviados:
            print(f"[{tarea}] No hay lotes enviados pendientes de recoger.")
            return
        cliente = estudio.cliente()
        for f in enviados:
            recoger_lote(cliente, f)
    finally:
        CANDADO.unlink(missing_ok=True)


if __name__ == "__main__":
    for d in (COLA, REPETIR, ENVIADAS, LOTES, CAPS, ANTIGUAS):
        d.mkdir(exist_ok=True)
    args = sys.argv[1:]
    tarea = args[args.index("--tarea") + 1] if "--tarea" in args else "fotos"
    ordenes = {"preparar": preparar, "enviar": enviar, "recoger": recoger}
    if not args or args[0] not in ordenes:
        sys.exit(__doc__)
    from google.genai import errors

    try:
        ordenes[args[0]](tarea)
    except errors.APIError as e:
        estudio.explicar_error(e)
