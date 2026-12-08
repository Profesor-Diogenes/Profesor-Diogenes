"""La regla de regla.txt convertida en código, y el cuaderno EN PAPEL con comisiones.

Todo es ficticio: aquí no hay órdenes, ni claves de exchange, ni dinero real.
La función `paso` mira UNA vela nueva y dice qué pasa: si entra, si sale, si solo avisa
y qué habría pasado con las salidas en sombra. Sirve igual para repasar semanas
hacia atrás que para vigilar en directo.
"""
import csv
import json
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
COLUMNAS = ["mercado", "lado", "hora_entrada", "precio_entrada", "hora_salida", "precio_salida",
            "motivo_salida", "importe_usd", "bruto_usd", "comisiones_usd", "neto_usd"]


def cargar_condiciones():
    return json.loads((CARPETA / "condiciones.json").read_text(encoding="utf-8"))


def estado_nuevo():
    return {"abierta": None, "sombras": [], "usados": []}


def buscar_senal(df, k, c, usados):
    """¿La vela k vuelve por primera vez a un hueco reciente? Devuelve la señal o None."""
    for i in range(k - 1, max(2, k - c["velas_para_volver"]) - 1, -1):
        alto_1, bajo_1 = df.High.iloc[i - 2], df.Low.iloc[i - 2]
        if df.Low.iloc[i] > alto_1:
            lado, abajo, arriba = "compra", alto_1, df.Low.iloc[i]
        elif df.High.iloc[i] < bajo_1:
            lado, abajo, arriba = "venta", df.High.iloc[i], bajo_1
        else:
            continue
        ident = str(df.index[i])
        if ident in usados or (arriba - abajo) / abajo * 100 < c["hueco_minimo_pct"]:
            continue
        entre = df.iloc[i + 1:k]  # velas entre el hueco y ahora: no lo pueden haber tocado ya
        if lado == "compra":
            if len(entre) and entre.Low.min() <= arriba:
                continue
            if df.Low.iloc[k] > arriba:
                continue
            precio = min(arriba, df.Open.iloc[k])  # si abre ya dentro, entra a ese precio
        else:
            if len(entre) and entre.High.max() >= abajo:
                continue
            if df.High.iloc[k] < abajo:
                continue
            precio = max(abajo, df.Open.iloc[k])
        return {"id": ident, "lado": lado, "abajo": float(abajo), "arriba": float(arriba),
                "hora_hueco": str(df.index[i - 2]), "precio": float(precio)}
    return None


def niveles(lado, entrada, beneficio_pct, corte_pct):
    s = 1 if lado == "compra" else -1
    return entrada * (1 + s * beneficio_pct / 100), entrada * (1 - s * corte_pct / 100)


def mirar_salida(op, df, k, max_velas):
    """¿Sale en la vela k? Devuelve (precio, motivo) o None."""
    v = df.iloc[k]
    compra = op["lado"] == "compra"
    toca_corte = v.Low <= op["corte"] if compra else v.High >= op["corte"]
    toca_benef = v.High >= op["beneficio"] if compra else v.Low <= op["beneficio"]
    if toca_corte:  # primero el corte: si toca las dos en la misma vela, lo prudente
        precio = min(op["corte"], v.Open) if compra else max(op["corte"], v.Open)
        return float(precio), "corte de pérdida"
    if str(df.index[k]) == op["hora_entrada"]:
        return None  # en la vela de entrada solo se mira el corte
    if toca_benef:
        precio = max(op["beneficio"], v.Open) if compra else min(op["beneficio"], v.Open)
        return float(precio), "beneficio"
    op["velas"] = op.get("velas", 0) + 1
    if op["velas"] >= max_velas:
        return float(v.Close), "tiempo"
    return None


def resultado(lado, entrada, salida, importe, comision_pct):
    """Bruto, comisiones y neto en dólares. La comisión se paga al entrar y al salir."""
    cantidad = importe / entrada
    bruto = cantidad * (salida - entrada) * (1 if lado == "compra" else -1)
    comisiones = importe * comision_pct / 100 + cantidad * salida * comision_pct / 100
    bruto, comisiones = round(bruto, 2), round(comisiones, 2)
    return bruto, comisiones, round(bruto - comisiones, 2)


def _salida(op, hora, fuera, c, mercado):
    b, com, neto = resultado(op["lado"], op["precio_entrada"], fuera[0], op["importe_usd"], c["comision_pct"])
    return {**op, "mercado": mercado, "hora_salida": hora, "precio_salida": round(fuera[0], 6),
            "motivo_salida": fuera[1], "bruto_usd": b, "comisiones_usd": com, "neto_usd": neto}


def _sombras(df, k, estado, c, mercado, sucesos):
    """Las salidas en sombra: se apuntan en silencio, no se operan."""
    for s in list(estado["sombras"]):
        fuera = mirar_salida(s, df, k, int(c["max_horas"] * 12))
        if fuera:
            sucesos.append(("sombra", _salida(s, str(df.index[k]), fuera, c, mercado)))
            estado["sombras"].remove(s)


def paso(df, k, estado, c, mercado):
    """Procesa la vela k. Devuelve una lista de sucesos: (tipo, datos)."""
    sucesos = []
    hora = str(df.index[k])
    _sombras(df, k, estado, c, mercado, sucesos)

    # 1) La operación abierta: ¿sale?
    op = estado["abierta"]
    if op:
        fuera = mirar_salida(op, df, k, int(c["max_horas"] * 12))
        if fuera:
            sucesos.append(("salida", _salida(op, hora, fuera, c, mercado)))
            estado["abierta"] = None
        return sucesos  # en la vela en que hay una abierta no se mira si entra otra

    # 2) ¿Se cumple la regla en esta vela?
    senal = buscar_senal(df, k, c, estado["usados"])
    if not senal:
        return sucesos
    estado["usados"] = (estado["usados"] + [senal["id"]])[-500:]
    if c["nivel"] != "papel":
        sucesos.append(("aviso", {**senal, "hora": hora}))
        return sucesos
    beneficio, corte = niveles(senal["lado"], senal["precio"], c["beneficio_pct"], c["corte_pct"])
    op = {**senal, "mercado": mercado, "hora_entrada": hora, "precio_entrada": senal["precio"],
          "beneficio": beneficio, "corte": corte, "importe_usd": c["importe_por_operacion_usd"], "velas": 0}
    estado["abierta"] = op
    for pct in c["salidas_sombra_pct"]:
        b_s, _ = niveles(senal["lado"], senal["precio"], pct, c["corte_pct"])
        estado["sombras"].append({**op, "beneficio": b_s, "salida_pct": pct})
    sucesos.append(("entrada", dict(op)))
    # En la misma vela de entrada ya puede tocar el corte (la real y las de sombra)
    fuera = mirar_salida(op, df, k, int(c["max_horas"] * 12))
    if fuera:
        sucesos.append(("salida", _salida(op, hora, fuera, c, mercado)))
        estado["abierta"] = None
    _sombras(df, k, estado, c, mercado, sucesos)
    return sucesos


def apuntar(archivo, fila, columnas=COLUMNAS):
    """Añade una línea al cuaderno (CSV). Si no existe, lo crea con la cabecera."""
    archivo = Path(archivo)
    archivo.parent.mkdir(exist_ok=True)
    nuevo = not archivo.exists()
    with open(archivo, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columnas, extrasaction="ignore")
        if nuevo:
            w.writeheader()
        w.writerow(fila)


def leer(archivo):
    archivo = Path(archivo)
    if not archivo.exists():
        return []
    with open(archivo, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def informe(cuaderno, sombra, c):
    """Texto con el resultado por mercado: sin comisiones, con comisiones y las salidas en sombra."""
    lineas = []
    for m in [x["nombre"] for x in c["mercados"]]:
        ops = [r for r in cuaderno if r["mercado"] == m]
        bruto = sum(float(r["bruto_usd"]) for r in ops)
        com = sum(float(r["comisiones_usd"]) for r in ops)
        neto = sum(float(r["neto_usd"]) for r in ops)
        ganadas = sum(float(r["neto_usd"]) > 0 for r in ops)
        lineas.append(f"{m}: {len(ops)} operaciones en papel, {ganadas} ganadas")
        lineas.append(f"   sin comisiones {bruto:+,.2f} $ · comisiones -{com:,.2f} $ · CON comisiones {neto:+,.2f} $")
        lineas.append(f"   cuenta ficticia: {c['cuenta_usd']:,.0f} $ -> {c['cuenta_usd'] + neto:,.2f} $")
        filas_s = [s for s in sombra if s["mercado"] == m]
        if filas_s:
            lineas.append(f"   salida +{c['beneficio_pct']} % (la que opera): neto {neto:+,.2f} $")
            for pct in c["salidas_sombra_pct"]:
                sx = [s for s in filas_s if float(s["salida_pct"]) == float(pct)]
                n = sum(float(s["neto_usd"]) for s in sx)
                lineas.append(f"   salida +{pct} % (en sombra): {len(sx)} ops · neto {n:+,.2f} $")
    return "\n".join(lineas)
