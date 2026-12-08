"""Dibuja el gráfico de la última hora SIN PANTALLA y lo guarda en una imagen.

- Velas de 1 minuto (verdes si sube, rojas si baja) de la dirección pública de Binance (sin clave).
- Una media de las últimas 20 velas.
- La zona que vigilas: un "hueco" que ha dejado el precio, verde si es a favor de subir, rojo si es de bajar.
- Si hay operación EN PAPEL, sus líneas: entrada, dónde se recoge el beneficio y dónde se corta la pérdida.
"""
import matplotlib

matplotlib.use("Agg")  # dibujar sin pantalla (vale para un servidor)

import matplotlib.pyplot as plt  # noqa: E402
import mplfinance as mpf  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
import pandas as pd  # noqa: E402
import requests  # noqa: E402

# Si en tu país la primera responde 451 o 403, se usa la oficial que SOLO da datos de mercado.
BINANCE = ["https://api.binance.com", "https://data-api.binance.vision"]
VERDE, ROJO, AZUL = "#1a9850", "#d73027", "#2c6fbb"


def velas(simbolo="BTCUSDT", intervalo="1m", cuantas=60):
    """Las últimas velas (por defecto, 60 de 1 minuto = la última hora)."""
    for base in BINANCE:
        r = requests.get(f"{base}/api/v3/klines",
                         params={"symbol": simbolo, "interval": intervalo, "limit": cuantas}, timeout=15)
        if r.status_code in (403, 451):
            continue
        r.raise_for_status()
        datos = r.json()
        df = pd.DataFrame([[float(x) for x in k[1:6]] for k in datos],
                          columns=["Open", "High", "Low", "Close", "Volume"])
        df.index = pd.to_datetime([k[0] for k in datos], unit="ms")
        return df
    raise RuntimeError("Binance no responde desde tu país. Usa otra fuente y pídele a Claude que lo adapte.")


def buscar_hueco(df, minimo_pct=0.05):
    """El hueco MÁS RECIENTE que ha dejado el precio (tres velas seguidas que no se tocan).

    A favor de subir: el mínimo de una vela queda por encima del máximo de la de dos velas antes.
    A favor de bajar: el máximo de una vela queda por debajo del mínimo de la de dos velas antes.
    Devuelve (lado, abajo, arriba, posición donde empieza) o None. Ignora huecos más pequeños que minimo_pct %.
    """
    for i in range(len(df) - 1, 1, -1):
        alto_antes, bajo_antes = df.High.iloc[i - 2], df.Low.iloc[i - 2]
        if df.Low.iloc[i] > alto_antes:
            lado, abajo, arriba = "sube", alto_antes, df.Low.iloc[i]
        elif df.High.iloc[i] < bajo_antes:
            lado, abajo, arriba = "baja", df.High.iloc[i], bajo_antes
        else:
            continue
        if (arriba - abajo) / abajo * 100 >= minimo_pct:
            return lado, abajo, arriba, i - 2
    return None


def dibujar(df, archivo, titulo, zona=None, operacion=None):
    """Guarda el gráfico en `archivo`. operacion = (entrada, beneficio, corte) o None."""
    colores = mpf.make_marketcolors(up=VERDE, down=ROJO, edge="inherit", wick="inherit")
    estilo = mpf.make_mpf_style(marketcolors=colores, gridcolor="#e6e6e6", gridstyle="-", facecolor="white")
    media = df.Close.rolling(20).mean()
    extra = dict(addplot=[mpf.make_addplot(media, color=AZUL, width=2)])
    if zona:
        lado, abajo, arriba, desde = zona
        extra["fill_between"] = dict(y1=abajo, y2=arriba, where=[j >= desde for j in range(len(df))],
                                     color=VERDE if lado == "sube" else ROJO, alpha=0.25)
    if operacion:
        extra["hlines"] = dict(hlines=list(operacion), colors=["black", VERDE, ROJO],
                               linestyle="--", linewidths=1.5)
    fig, ejes = mpf.plot(df, type="candle", style=estilo, title=titulo, ylabel="Precio ($)",
                         figsize=(9, 7), returnfig=True, **extra)
    # Leyenda debajo del gráfico: dice qué es cada línea sin tapar las velas
    leyenda = [Line2D([], [], color=AZUL, lw=2, label="media 20 velas")]
    if zona:
        leyenda.append(Patch(color=VERDE if zona[0] == "sube" else ROJO, alpha=0.25,
                             label=f"zona vigilada ({zona[1]:,.2f} – {zona[2]:,.2f})"))
    if operacion:
        for y, texto, color in zip(operacion, ("entrada (papel)", "recoger beneficio", "cortar pérdida"),
                                   ("black", VERDE, ROJO)):
            leyenda.append(Line2D([], [], color=color, lw=1.5, ls="--", label=f"{texto}: {y:,.2f}"))
    ejes[0].legend(handles=leyenda, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
    fig.savefig(archivo, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return archivo
