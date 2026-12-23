# Paso 5 del vídeo: guardias y vacaciones a un calendario COMPARTIDO de Google.
# Crea lo nuevo, cambia lo cambiado y quita lo que ya no está... pero SOLO en sus citas:
# cada cita que crea lleva una señal propia (MARCA). Lo que puso otra persona no se toca nunca.
#
# Uso:  python calendario.py --seco       -> dice lo que haría, sin tocar nada (pruébalo SIEMPRE antes)
#       python calendario.py              -> lo hace, una vez
#       python calendario.py --bucle      -> lo hace cada 5 minutos (Ctrl+C para parar)
#       python calendario.py --ejemplo    -> en seco, con datos de ejemplo y sin Google (para probar)

import json
import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path

from dotenv import load_dotenv

import reglas

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
MARCA = "equipo-bot"               # la señal propia: solo se tocan citas con esta marca
SEMANAS = 12                       # hacia delante
ATRAS = 60                         # días hacia atrás que se miran (lo más viejo no se toca)
API = os.getenv("CALENDAR_API", "https://www.googleapis.com/calendar/v3").rstrip("/")
PERMISOS = ["https://www.googleapis.com/auth/calendar.events"]
CREDENCIALES = CARPETA / "datos" / "credenciales_google.json"   # el ID de cliente que bajas de Google Cloud
TOKEN = CARPETA / "datos" / "token_google.json"          # se crea solo la primera vez


def deseadas(n, vacaciones, desde=None):
    """Las citas que TIENEN que estar: {clave: (título, desde, hasta sin incluir)}.
    Solo las que acaban dentro de la ventana que se mira (si no, se crearían repetidas)."""
    desde = desde or date.today() - timedelta(days=ATRAS)
    out = {}
    for semana, p in reglas.guardias(n, vacaciones, date.today() + timedelta(weeks=SEMANAS)).items():
        if p:
            out[f"guardia-{semana}"] = (f"Guardia: {p}", semana, semana + timedelta(days=7))
    for v in vacaciones:
        a, b = reglas.dia(v["desde"]), reglas.dia(v["hasta"])
        out[f"vac-{v['quien']}-{a}"] = (f"Vacaciones: {v['quien']}", a, b + timedelta(days=1))
    return {k: v for k, v in out.items() if v[2] > desde}


def plan(actuales, quiero):
    """Compara lo que hay con lo que tiene que haber. Devuelve la lista de acciones."""
    acciones = []
    mias = {}
    for e in actuales:
        if e.get("marca") != MARCA:
            acciones.append(("NO TOCO  ", e, None))            # no es mía
        else:
            mias[e["clave"]] = e
    for clave, (titulo, a, b) in sorted(quiero.items()):
        e = mias.get(clave)
        if not e:
            acciones.append(("CREARÍA  ", None, (clave, titulo, a, b)))
        elif (e["titulo"], e["desde"], e["hasta"]) != (titulo, a.isoformat(), b.isoformat()):
            acciones.append(("CAMBIARÍA", e, (clave, titulo, a, b)))
    for clave, e in sorted(mias.items()):
        if clave not in quiero:
            acciones.append(("QUITARÍA ", e, None))
    return acciones


def contar(acciones, seco=True):
    for que, antes, nuevo in acciones:
        if not seco:                                              # en real: CREO, CAMBIO, QUITO
            que = {"CREARÍA  ": "CREO     ", "CAMBIARÍA": "CAMBIO   ", "QUITARÍA ": "QUITO    "}.get(que, que)
        if que.startswith("NO TOCO"):
            print(f"  NO TOCO   {antes['titulo']} (no es mía)")
        elif que.startswith("CRE"):
            print(f"  {que} {nuevo[1]} ({nuevo[2]:%d/%m})")
        elif que.startswith("CAMBI"):
            print(f"  {que} {antes['titulo']} -> {nuevo[1]} ({nuevo[2]:%d/%m})")
        else:
            print(f"  {que} {antes['titulo']} ({reglas.dia(antes['desde']):%d/%m}, ya no está)")
    if all(a[0].startswith("NO TOCO") for a in acciones):
        print("  Nada que cambiar.")


# ---------- Google Calendar ----------

def sesion():
    from google.auth.transport.requests import AuthorizedSession, Request
    from google.oauth2.credentials import Credentials
    cred = None
    if TOKEN.exists():
        cred = Credentials.from_authorized_user_file(str(TOKEN), PERMISOS)
    if cred and cred.expired and cred.refresh_token:
        try:
            cred.refresh(Request())
        except Exception:
            cred = None                    # caducado (en modo «Prueba» de Google, a los 7 días): otra vez
    if not cred or not cred.valid:
        if not CREDENCIALES.exists():
            sys.exit("ERROR: falta datos/credenciales_google.json (el ID de cliente de Google Cloud). Mira el README.")
        from google_auth_oauthlib.flow import InstalledAppFlow
        cred = InstalledAppFlow.from_client_secrets_file(str(CREDENCIALES), PERMISOS).run_local_server(port=0)
        TOKEN.parent.mkdir(exist_ok=True)
        TOKEN.write_text(cred.to_json(), encoding="utf-8")
    return AuthorizedSession(cred)


def calendario_id():
    c = os.getenv("CALENDARIO_ID", "")
    if not c or "TU_" in c:
        sys.exit("ERROR: falta CALENDARIO_ID en el .env (Google Calendar -> Configuración del calendario -> ID de calendario).")
    return c


def leer_google(s, cal):
    """Todas las citas de la ventana: las mías (con MARCA) y las de los demás."""
    desde = date.today() - timedelta(days=ATRAS)
    hasta = date.today() + timedelta(weeks=SEMANAS + 2)
    out, pagina = [], None
    while True:
        params = {"timeMin": f"{desde}T00:00:00Z", "timeMax": f"{hasta}T00:00:00Z",
                  "singleEvents": "true", "maxResults": 250}
        if pagina:
            params["pageToken"] = pagina
        r = s.get(f"{API}/calendars/{cal}/events", params=params, timeout=30)
        r.raise_for_status()
        j = r.json()
        for e in j.get("items", []):
            priv = e.get("extendedProperties", {}).get("private", {})
            out.append({"id": e["id"], "titulo": e.get("summary", ""),
                        "desde": e.get("start", {}).get("date") or e.get("start", {}).get("dateTime", "")[:10],
                        "hasta": e.get("end", {}).get("date") or e.get("end", {}).get("dateTime", "")[:10],
                        "clave": priv.get("clave"), "marca": priv.get("creado_por")})
        pagina = j.get("nextPageToken")
        if not pagina:
            return out


def cuerpo(clave, titulo, a, b):
    return {"summary": titulo, "start": {"date": a.isoformat()}, "end": {"date": b.isoformat()},
            "transparency": "transparent",
            "extendedProperties": {"private": {"creado_por": MARCA, "clave": clave}}}


def aplicar(s, cal, acciones):
    for que, antes, nuevo in acciones:
        if que.startswith("CREAR"):
            r = s.post(f"{API}/calendars/{cal}/events", json=cuerpo(*nuevo), timeout=30)
        elif que.startswith("CAMBIAR"):
            r = s.patch(f"{API}/calendars/{cal}/events/{antes['id']}", json=cuerpo(*nuevo), timeout=30)
        elif que.startswith("QUITAR"):
            if antes.get("marca") != MARCA:                       # doble seguro
                continue
            r = s.delete(f"{API}/calendars/{cal}/events/{antes['id']}", timeout=30)
        else:
            continue
        r.raise_for_status()


def pasada(seco):
    n = reglas.leer_normas()
    ruta = CARPETA / "datos" / "vacaciones.json"
    vacaciones = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else []
    s, cal = sesion(), calendario_id()
    acciones = plan(leer_google(s, cal), deseadas(n, vacaciones))
    print(time.strftime("%H:%M"), "MODO EN SECO: dice lo que haría, sin tocar nada" if seco else "MODO REAL")
    contar(acciones, seco)
    if not seco:
        aplicar(s, cal, acciones)
        print(f"  Hecho: {sum(1 for a in acciones if not a[0].startswith('NO TOCO'))} cambios.")


def main():
    if "--ejemplo" in sys.argv:
        n = reglas.leer_normas()
        vac = json.loads((CARPETA / "vacaciones_ejemplo.json").read_text(encoding="utf-8"))
        vac.append({"quien": "Marta", "desde": "2026-12-21", "hasta": "2026-12-27"})
        hay = json.loads((CARPETA / "calendario_ejemplo.json").read_text(encoding="utf-8"))
        print("EJEMPLO, MODO EN SECO: dice lo que haría, sin tocar nada")
        quiero = {k: v for k, v in deseadas(n, vac, date(2026, 10, 1)).items() if v[1] < date(2027, 1, 1)}   # solo diciembre, para leerlo bien
        contar(plan(hay, quiero))
        return
    if not (CARPETA / ".env").exists():
        sys.exit("ERROR: no encuentro el archivo .env. Copia .env.ejemplo como .env y rellénalo.")
    seco = "--seco" in sys.argv
    while True:
        try:
            pasada(seco)
        except Exception as e:
            if "--bucle" not in sys.argv:
                raise
            print(f"Ha fallado esta pasada ({e}). Reintento en 5 minutos.")
        if "--bucle" not in sys.argv:
            return
        time.sleep(300)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nParado.")
