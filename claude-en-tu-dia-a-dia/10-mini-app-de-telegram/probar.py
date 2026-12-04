"""Prueba sin Telegram y sin claves: firma datos como lo haría Telegram (con una clave
INVENTADA) y comprueba que el portero y el servidor dejan pasar solo a quien deben."""
import hashlib
import hmac
import json
import os
import tempfile
import time
import warnings
from pathlib import Path
from urllib.parse import urlencode

warnings.filterwarnings("ignore")   # avisos internos de las librerías, no importan aquí
os.environ["BOT_TOKEN"] = "123456:CLAVE_INVENTADA_SOLO_PARA_PROBAR"   # nunca la tuya
import comun                                                           # noqa: E402

comun.AUTORIZADOS = Path(tempfile.mkdtemp()) / "autorizados.json"     # no toca tus datos
from fastapi.testclient import TestClient                              # noqa: E402
from servidor import app                                               # noqa: E402

print("1) Los números se dejan todos igual")
for t in ["+34 600 000 001", "600000001", "0034-600-000-001"]:
    print(f"   {t:>18} -> {comun.normaliza(t)}")

print("\n2) El portero (lista de ejemplo: 600 000 001 y 600 000 002)")
lista = {comun.normaliza(t) for t in ["600 000 001", "600 000 002"]}
print("   Ana manda SU número   :", comun.decide(1111, 1111, "+34 600 000 001", lista))
print("   Ana manda el de Luis  :", comun.decide(1111, 2222, "600 000 002", lista))
print("   Pepe manda el suyo    :", comun.decide(3333, 3333, "+34 699 999 999", lista))
comun.apuntar(1111)   # Ana ha pasado el portero


def datos_firmados(uid, nombre, hace_dias=0, token=os.environ["BOT_TOKEN"]):
    d = {"auth_date": str(int(time.time() - hace_dias * 86400)),
         "query_id": "AAA_EJEMPLO",
         "user": json.dumps({"id": uid, "first_name": nombre})}
    texto = "\n".join(f"{k}={v}" for k, v in sorted(d.items()))
    s = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    d["hash"] = hmac.new(s, texto.encode(), hashlib.sha256).hexdigest()
    return urlencode(d)


c = TestClient(app)


def pide(etiqueta, cabecera):
    r = c.get("/api/datos", headers={"X-Init-Data": cabecera} if cabecera is not None else {})
    j = r.json()
    print(f"   {etiqueta:<34} {r.status_code}  {j.get('detail', j)}")
    return r.status_code


print("\n3) El servidor, petición a petición")
res = [
    pide("Ana, firma buena", datos_firmados(1111, "Ana")) == 200,
    pide("Alguien cambia el nombre", datos_firmados(1111, "Ana").replace("Ana", "Luis")) == 401,
    pide("Firma hecha con otra clave", datos_firmados(1111, "Ana", token="999:OTRA")) == 401,
    pide("Ana, datos de hace 8 días", datos_firmados(1111, "Ana", hace_dias=8)) == 401,
    pide("Pepe, firma buena, no en lista", datos_firmados(3333, "Pepe")) == 403,
    pide("Navegador normal (sin datos)", None) == 401,
]
for ruta in ("/docs", "/redoc", "/openapi.json"):
    codigo = c.get(ruta).status_code
    print(f"   {'GET ' + ruta:<34} {codigo}")
    res.append(codigo == 404)
res.append(c.get("/").status_code == 200)

print("\nTODO BIEN" if all(res) else "\nALGO FALLA: revisa lo de arriba")
