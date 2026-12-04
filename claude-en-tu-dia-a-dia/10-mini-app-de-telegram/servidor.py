"""El servidor de la mini app. Comprueba la firma de Telegram en CADA petición."""
import uvicorn
from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles

from comun import CARPETA, Fuera, comprobar_firma, dato, leer_autorizados

TOKEN = dato("BOT_TOKEN")
# Sin la página automática que enseña las rutas (/docs, /redoc, /openapi.json): no des pistas.
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


def quien_es(init_data):
    try:
        usuario = comprobar_firma(init_data, TOKEN)
    except Fuera as e:
        raise HTTPException(*e.args)
    if usuario.get("id") not in leer_autorizados():
        raise HTTPException(403, "no autorizado")
    return usuario


@app.get("/api/datos")
def api_datos(x_init_data: str = Header(default="")):
    usuario = quien_es(x_init_data)
    # Aquí van TUS datos. De ejemplo, un panel inventado.
    return {"hola": usuario.get("first_name", ""), "panel": ["Tareas de hoy: 3", "Avisos: 0"]}


app.mount("/", StaticFiles(directory=CARPETA / "web", html=True))

if __name__ == "__main__":
    puerto = int(dato("PUERTO", "8000"))
    print(f"Servidor en http://127.0.0.1:{puerto} (solo dentro de tu ordenador; sale por el túnel)")
    uvicorn.run(app, host="127.0.0.1", port=puerto)
