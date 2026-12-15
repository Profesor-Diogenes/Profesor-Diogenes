# Crea los datos de EJEMPLO para probar sin Telegram y sin internet (Curso de Claude 28):
#   mensajes_ejemplo.json   -> 300 mensajes INVENTADOS de 4 grupos INVENTADOS
#   respuestas_ejemplo.json -> lo que "contestaría" Solana a cada dirección (respuesta de EJEMPLO)
# Las direcciones son 32 bytes al azar escritos en base58: tienen la forma de un contrato
# de Solana, pero NO son ninguna moneda de verdad.
#
# Uso:  python crear_ejemplo.py

import json
import random
import string

random.seed(28)  # siempre los mismos datos, para que te salgan los mismos números que en el README
# Alfabeto base58: números, mayúsculas y minúsculas, sin 0, O, I ni l
ALFABETO = "".join(c for c in string.digits + string.ascii_uppercase + string.ascii_lowercase if c not in "0OIl")


def base58(datos):
    n = int.from_bytes(datos, "big")
    s = ""
    while n:
        n, r = divmod(n, 58)
        s = ALFABETO[r] + s
    return "1" * (len(datos) - len(datos.lstrip(b"\0"))) + s


def direccion():
    return base58(random.randbytes(32))

def main():
    M1, M2, M3 = direccion(), direccion(), direccion()   # "monedas"
    CARTERA = direccion()                                # una cartera de alguien: no es moneda
    PAR = direccion()                                    # la cuenta de un par de una web de gráficos
    INVENTADA = direccion()                              # no existe en la cadena
    FIRMA = base58(random.randbytes(64))                 # firma de un movimiento: 87-88 caracteres
    OTRA = "0x" + random.randbytes(20).hex()             # dirección de otra cadena

    G = ["Grupo Luna (ejemplo)", "Grupo Cohete (ejemplo)", "Grupo Rana (ejemplo)", "Grupo Faro (ejemplo)"]
    CON_ALGO = [  # (minuto, grupo, texto)
        (2, 0, f"nuevo lanzamiento {M1} ojo"),
        (5, 1, f"mirad este gráfico https://graficos.example.com/solana/{M1}"),
        (9, 2, f"mi cartera para propinas: {CARTERA}"),
        (14, 3, f"{M1} entrando ahora"),
        (17, 1, f"otro: https://otra-web.example.org/token/{M2}?chain=solana"),
        (21, 2, f"mira el movimiento: {FIRMA}"),
        (26, 0, f"en otra cadena: {OTRA}"),
        (31, 3, f"https://graficos.example.com/solana/{M2}"),
        (35, 2, f"el par: https://graficos.example.com/solana/{PAR}"),
        (38, 0, f"{M3}"),
        (41, 3, f"este no existe {INVENTADA}"),
        (44, 1, f"repito {M1}"),
    ]
    RELLENO = ["gm", "buenos días", "jajaja", "alguien está?", "qué tal el día", "a la luna 🚀",
               "eso ya lo dijiste", "me voy a comer", "ni idea", "ojo con las prisas", "paciencia",
               "cuidado con los enlaces raros", "👀", "alguien despierto?", "gracias!"]


    def hora(minuto):
        return f"2026-11-03T10:{minuto:02d}:{random.randint(0, 59):02d}+00:00"


    mensajes = [dict(grupo=G[g], fecha=hora(m), texto=t) for m, g, t in CON_ALGO]
    while len(mensajes) < 300:
        mensajes.append(dict(grupo=random.choice(G), fecha=hora(random.randint(0, 59)), texto=random.choice(RELLENO)))
    mensajes.sort(key=lambda m: m["fecha"])
    json.dump(mensajes, open("mensajes_ejemplo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # Respuestas de EJEMPLO con la misma forma que getAccountInfo (encoding jsonParsed).
    moneda = {"data": {"program": "spl-token", "parsed": {"type": "mint", "info": {"decimals": 6}}, "space": 82}}
    cartera = {"data": ["", "base64"], "executable": False, "space": 0}
    par = {"data": ["(datos de un programa)", "base64"], "executable": False, "space": 600}
    respuestas = {M1: moneda, M2: moneda, M3: moneda, CARTERA: cartera, PAR: par}  # INVENTADA: no está = no existe
    json.dump(respuestas, open("respuestas_ejemplo.json", "w", encoding="utf-8"), indent=1)

    print(f"Creados {len(mensajes)} mensajes de ejemplo en mensajes_ejemplo.json "
          f"y {len(respuestas)} respuestas de ejemplo en respuestas_ejemplo.json")


if __name__ == "__main__":
    main()
