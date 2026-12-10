"""Las cuentas EN PAPEL: una por mercado, 25.000 $ ficticios de salida. Sin dinero real.

Lee el cuaderno (un CSV con una línea por operación cerrada) y calcula, por mercado:
saldo DESPUÉS de comisiones, ganadas, perdidas y el % de acierto (que engaña).

Columnas del cuaderno (las mismas que escribe el capítulo 24):
  mercado, lado, hora_entrada, precio_entrada, hora_salida, precio_salida, motivo_salida,
  importe_usd, bruto_usd, comisiones_usd, neto_usd

Uso:  python cuentas.py   -> te enseña el resumen en la terminal (no manda nada)
"""
import csv
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

CARPETA = Path(__file__).resolve().parent
load_dotenv(CARPETA / ".env")
CUENTA_USD = float(os.getenv("CUENTA_USD", "25000"))
MADRID = ZoneInfo("Europe/Madrid")  # en Windows hace falta el paquete tzdata (va en requirements.txt)
COLUMNAS = ["mercado", "lado", "hora_entrada", "precio_entrada", "hora_salida", "precio_salida",
            "motivo_salida", "importe_usd", "bruto_usd", "comisiones_usd", "neto_usd"]


def ruta_cuaderno():
    ruta = Path(os.getenv("CUADERNO", "cuaderno_ejemplo.csv"))
    return ruta if ruta.is_absolute() else CARPETA / ruta


def resultado(lado, entrada, salida, importe, comision_pct):
    """Lo que se apunta de cada operación: bruto, comisiones (al entrar y al salir) y neto, en $."""
    cantidad = importe / entrada
    bruto = round(cantidad * (salida - entrada) * (1 if lado == "compra" else -1), 2)
    comisiones = round(importe * comision_pct / 100 + cantidad * salida * comision_pct / 100, 2)
    return bruto, comisiones, round(bruto - comisiones, 2)


def apuntar(fila, archivo=None):
    """Añade una operación cerrada al cuaderno. `fila` es un dict con las COLUMNAS."""
    archivo = Path(archivo or ruta_cuaderno())
    nuevo = not archivo.exists()
    with open(archivo, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS, extrasaction="ignore")
        if nuevo:
            w.writeheader()
        w.writerow(fila)


def leer(archivo=None):
    archivo = Path(archivo or ruta_cuaderno())
    if not archivo.exists():
        raise SystemExit(f"No encuentro el cuaderno {archivo}. Revisa CUADERNO en el .env.")
    with open(archivo, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def dolares(x, signo=False):
    """1234.5 -> '1.234,50 $' (a la española)."""
    texto = f"{x:+,.2f}" if signo else f"{x:,.2f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".") + " $"


def fecha_madrid(texto):
    """'2026-11-05 20:15:00+00:00' -> fecha en Madrid. Si no trae zona, se entiende UTC."""
    momento = datetime.fromisoformat(texto)
    if momento.tzinfo is None:
        momento = momento.replace(tzinfo=ZoneInfo("UTC"))
    return momento.astimezone(MADRID).date()


def cuentas(filas):
    """Agrupa por mercado. Devuelve {mercado: {...}} con todo calculado."""
    res = {}
    for r in filas:
        c = res.setdefault(r["mercado"], {"ops": 0, "ganadas": 0, "perdidas": 0, "bruto": 0.0,
                                          "comisiones": 0.0, "neto": 0.0, "filas": []})
        neto = float(r["neto_usd"])
        c["ops"] += 1
        c["ganadas"] += neto > 0
        c["perdidas"] += neto <= 0
        c["bruto"] += float(r["bruto_usd"])
        c["comisiones"] += float(r["comisiones_usd"])
        c["neto"] += neto
        c["filas"].append(r)
    for c in res.values():
        c["saldo"] = CUENTA_USD + c["neto"]
        c["acierto"] = 100 * c["ganadas"] / c["ops"] if c["ops"] else 0
    return res


def resumen(filas=None, ahora=None):
    """El texto que llega por Telegram."""
    filas = leer() if filas is None else filas
    ahora = ahora or datetime.now(MADRID)
    hoy = ahora.date()
    s = [f"📒 Tus cuentas en papel · {ahora:%d/%m/%Y %H:%M} (hora de Madrid)", ""]
    todas = cuentas(filas)
    if not todas:
        s.append("El cuaderno está vacío: aún no hay operaciones cerradas.")
    for mercado, c in sorted(todas.items()):
        de_hoy = [r for r in c["filas"] if fecha_madrid(r["hora_salida"]) == hoy]
        s.append(f"{mercado}: {dolares(c['saldo'])} ({dolares(c['neto'], True)} desde {dolares(CUENTA_USD)})")
        s.append(f"   {c['ops']} operaciones: {c['ganadas']} ganadas, {c['perdidas']} perdidas"
                 f" ({c['acierto']:.0f} % de acierto)")
        s.append(f"   comisiones pagadas {dolares(c['comisiones'])} · sin ellas sería {dolares(c['bruto'], True)}")
        s.append(f"   hoy: {len(de_hoy)} operaciones, {dolares(sum(float(r['neto_usd']) for r in de_hoy), True)}")
        s.append("")
    s.append("⚠️ El % de acierto engaña: puedes ganar muchas pequeñas, perder pocas grandes y acabar en negativo. "
             "Mira el saldo después de comisiones, y con semanas de datos, no con tres días.")
    return "\n".join(s)


if __name__ == "__main__":
    print(f"Cuaderno: {ruta_cuaderno().name}\n")
    print(resumen())
