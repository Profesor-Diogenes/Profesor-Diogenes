"""Dibuja el gráfico SIN PANTALLA y lo guarda en una imagen (igual que en el capítulo 23).

- Velas (verdes si sube, rojas si baja).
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

VERDE, ROJO, AZUL = "#1a9850", "#d73027", "#2c6fbb"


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
