"""Velas de 5 minutos GRATIS y sin clave: Binance (criptomonedas) y Yahoo Finanzas (lo demás).
Solo LEER: aquí no hay nada que pueda operar. Es lo mismo que el capítulo 22.
"""
import time
from datetime import datetime, timezone

import pandas as pd
import requests

# Si en tu país la primera responde 451 o 403, se usa la oficial que SOLO da datos de mercado.
BINANCE = ["https://api.binance.com", "https://data-api.binance.vision"]


def _binance(simbolo, limite, hasta_ms=None):
    params = {"symbol": simbolo, "interval": "5m", "limit": limite}
    if hasta_ms:
        params["endTime"] = hasta_ms
    for base in BINANCE:
        r = requests.get(f"{base}/api/v3/klines", params=params, timeout=15)
        if r.status_code in (403, 451):
            continue
        if r.status_code in (418, 429):
            raise RuntimeError("Binance dice que vas demasiado rápido. Espera y mira menos a menudo.")
        r.raise_for_status()
        return r.json()
    raise RuntimeError("Binance no responde desde tu país. Usa otra fuente y pídele a Claude que lo adapte.")


def velas(fuente, simbolo, dias=1):
    """Velas de 5 minutos CERRADAS de los últimos `dias` (la que está en curso se quita)."""
    if fuente == "binance":
        filas, hasta = [], None
        faltan = int(dias * 288)  # 288 velas de 5 min en un día
        while faltan > 0:
            trozo = _binance(simbolo, min(1000, faltan), hasta)
            if not trozo:
                break
            filas = trozo + filas
            faltan -= len(trozo)
            hasta = trozo[0][0] - 1
            if faltan > 0:
                time.sleep(0.5)  # sin prisa: no hace falta pedir sin parar
        df = pd.DataFrame([[float(x) for x in k[1:6]] for k in filas],
                          columns=["Open", "High", "Low", "Close", "Volume"])
        df.index = pd.to_datetime([k[0] for k in filas], unit="ms", utc=True)
    elif fuente == "yahoo":
        import yfinance as yf
        periodo = f"{min(int(dias) + 1, 60)}d"  # Yahoo da velas de 5 min de hasta 60 días
        df = yf.Ticker(simbolo).history(period=periodo, interval="5m")
        if df.empty:
            raise RuntimeError(f"Yahoo no ha devuelto nada para {simbolo}")
        df = df[["Open", "High", "Low", "Close", "Volume"]].astype(float)
        df.index = df.index.tz_convert("UTC")
    else:
        raise ValueError(f"Fuente '{fuente}' desconocida (usa binance o yahoo)")
    # Fuera la vela que aún no ha terminado
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    df = df[df.index + pd.Timedelta(minutes=5) <= ahora]
    return df[~df.index.duplicated()].sort_index()
