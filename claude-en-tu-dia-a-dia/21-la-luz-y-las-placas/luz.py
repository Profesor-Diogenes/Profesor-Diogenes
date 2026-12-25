# Lo que te cuesta la luz, desde tus movimientos del banco (los de "Claude en tu día a día" 2 y 3).
#
#  0. Lee ANTES tu archivo de energía (energia.md): placas, compañías y reglas.
#  1. Busca los recibos por el nombre de TODAS tus compañías (no solo la de ahora). Tapa las cuentas.
#  2. Suma por MESES, no por recibos. Pagos y cobros, en columnas distintas.
#  3. Avisa de los meses que faltan, y no los mete en las medias.
#  4. Media antes y después de las placas, y el verano aparte.
#  5. Si con placas apenas baja, avisa: ¿te están aplicando los excedentes?
#  6. Te dice qué datos de las placas te faltan (lo que produces no sale del banco).
#
# Uso:  python luz.py --ejemplo                         -> con datos inventados
#       python luz.py                                   -> datos/movimientos.csv del capítulo 2 y energia.md
#       python luz.py mis_movimientos.csv mi_energia.md -> los archivos que tú digas
# Sin claves y sin internet: no manda tus datos a ningún sitio.

import csv
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
MOVIMIENTOS = CARPETA.parent / "02-banco-en-solo-lectura" / "datos" / "movimientos.csv"
ENERGIA = CARPETA / "energia.md"
DATOS_PLACAS = {
    "potencia_kwp": "la potencia de la instalación (kWp)",
    "produccion_kwh_anio": "lo que producen en un año (kWh)",
    "precio_compensacion_kwh": "el precio al que te compensan los excedentes (€/kWh)",
    "recibo_limpio_con_excedentes": "un recibo limpio, con los excedentes ya aplicados",
}
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[0-9A-Z]{4}){3,7}(?:[ ]?[0-9A-Z]{1,3})?\b")


def salir(texto):
    print("ERROR:", texto)
    sys.exit(1)


def normal(t):
    t = unicodedata.normalize("NFKD", t.upper())
    return re.sub(r"\s+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip()


def tapa(texto):
    """Números de cuenta tapados: ES00 **** **** 5566."""
    def _t(m):
        limpio = m.group().replace(" ", "")
        return f"{limpio[:4]} **** **** {limpio[-4:]}"
    return IBAN.sub(_t, texto or "")


def leer_energia(ruta):
    if not ruta.exists():
        salir(f"no encuentro {ruta.name}. Copia energia_ejemplo.md como energia.md y pon tus datos.")
    datos, listas, actual = {}, defaultdict(list), None
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        l = linea.strip()
        if not l or l.startswith("#"):
            continue
        if l.startswith("- ") and actual:
            listas[actual].append(l[2:].strip())
        elif ":" in l:
            k, v = (x.strip() for x in l.split(":", 1))
            actual = k.lower()
            if v:
                datos[actual] = v
    companias = [re.sub(r"\s*\(.*\)\s*$", "", c).strip() for c in listas.get("companias", [])]
    if not companias:
        salir(f"en {ruta.name} falta la lista de compañías (companias:, una por línea con guion). Pon TODAS las que has tenido.")
    return datos, companias, listas


def importe(texto):
    t = texto.strip().replace("€", "").replace(" ", "")
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".")      # 1.234,56
    elif "," in t:
        t = t.replace(",", ".")                       # 58,90
    return float(t)


def leer_movimientos(ruta):
    if not ruta.exists():
        salir(f"no encuentro {ruta}. Usa el del capítulo 2 o di cuál: python luz.py tu_archivo.csv")
    texto = ruta.read_text(encoding="utf-8-sig")
    separador = ";" if texto.count(";") >= texto.count(",") else ","
    filas = list(csv.DictReader(texto.splitlines(), delimiter=separador))
    if not filas or not {"fecha", "concepto", "importe"} <= set(filas[0]):
        salir(f"{ruta.name} tiene que tener las columnas fecha, concepto e importe (como el del capítulo 2).")
    return filas


def mes_siguiente(m):
    y, mm = int(m[:4]), int(m[5:7])
    return f"{y + mm // 12}-{mm % 12 + 1:02d}"


def media(valores):
    return sum(valores) / len(valores) if valores else None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--ejemplo" in sys.argv:
        movs, energia = CARPETA / "movimientos_ejemplo.csv", CARPETA / "energia_ejemplo.md"
    else:
        movs = Path(args[0]) if args else MOVIMIENTOS
        energia = Path(args[1]) if len(args) > 1 else ENERGIA

    # 0) primero, el archivo de energía
    datos, companias, listas = leer_energia(energia)
    print(f"Leído antes: {energia.name}")
    placas = datos.get("placas_desde", "?")
    print(f"  placas desde: {placas} · compañías: {', '.join(companias)}")
    for r in listas.get("reglas", []):
        print(f"  regla: {r}")

    # 1) buscar por TODAS las compañías (el nombre entero, no un trozo)
    claves = [normal(c) for c in companias]
    recibos = [f for f in leer_movimientos(movs) if any(re.search(rf"\b{re.escape(c)}\b", normal(f["concepto"])) for c in claves)]
    if not recibos:
        salir("no hay ningún movimiento con esas compañías. Mira cómo salen escritas en tu banco y ponlas igual en el archivo de energía.")
    print(f"\n== Recibos encontrados: {len(recibos)} (de {movs.name})")
    for c, k in zip(companias, claves):
        n = sum(bool(re.search(rf"\b{re.escape(k)}\b", normal(f["concepto"]))) for f in recibos)
        print(f"  {c:24} {n:3d} movimientos" + ("   <- ¡ninguno! ¿está bien escrita?" if n == 0 else ""))
    cuentas = sorted({tapa(f.get("cuenta", "")) for f in recibos if f.get("cuenta")})
    if cuentas:
        print(f"  cuenta: {', '.join(cuentas)}")

    # 2) sumar por MES, pagos y cobros aparte
    pagos, cobros, n_rec = defaultdict(float), defaultdict(float), defaultdict(int)
    for f in recibos:
        mes, i = f["fecha"][:7], importe(f["importe"])
        if i < 0:
            pagos[mes] += -i
            n_rec[mes] += 1
        else:
            cobros[mes] += i
    meses = sorted(set(pagos) | set(cobros))
    huecos, m = [], meses[0]
    while m <= meses[-1]:
        if m not in pagos:
            huecos.append(m)
        m = mes_siguiente(m)
    print("\n== Por mes        pagos    cobros")
    for m in sorted(set(meses) | set(huecos)):
        if m in huecos and m not in cobros:
            print(f"  {m}      FALTA             <- hueco, fuera de las medias")
            continue
        nota = f"   <- {n_rec[m]} recibos" if n_rec[m] > 1 else ("   <- sin recibo: hueco" if m in huecos else "")
        print(f"  {m}  {pagos[m]:8.2f}  {cobros[m]:8.2f}{nota}")
    print(f"  total     {sum(pagos.values()):8.2f}  {sum(cobros.values()):8.2f}")
    for f in recibos:
        if importe(f["importe"]) > 0:
            print(f"  cobro: {f['fecha']} {tapa(f['concepto'])} {importe(f['importe']):+.2f}")

    # 3) los huecos, ANTES de las medias
    if huecos:
        print(f"\nOJO: faltan {len(huecos)} mes(es): {', '.join(huecos)}. Las medias de abajo NO los cuentan. "
              "Busca ese recibo en la web de tu compañía.")

    # 4) medias: antes y después de las placas, y el verano
    if re.fullmatch(r"\d{4}-\d{2}", placas):
        antes = [v for k, v in pagos.items() if k < placas]
        despues = [v for k, v in pagos.items() if k >= placas]
        ma, md = media(antes), media(despues)
        print()
        if ma:
            print(f"== Media antes de placas: {ma:7.2f} €/mes ({len(antes)} meses)")
        if md:
            print(f"== Media con placas:      {md:7.2f} €/mes ({len(despues)} meses)" + (f"  {(md / ma - 1) * 100:+.0f} %" if ma else ""))
        if len(antes) < 12 or len(despues) < 12:
            print("   (con menos de 12 meses en un lado, la comparación mezcla estaciones: tómala con cuidado)")
        if ma and md and (md / ma - 1) * 100 > -15:
            print("\nAVISO: con placas apenas baja. ¿Te aplican los excedentes? Míralo en cada factura: "
                  "tiene que salir una línea de compensación de excedentes.")
    else:
        print("\n(Sin fecha de las placas en el archivo de energía: no comparo antes y después.)")
    verano = [v for k, v in pagos.items() if k[5:7] in ("07", "08")]
    resto = [v for k, v in pagos.items() if k[5:7] not in ("07", "08")]
    if verano and resto:
        print(f"== Verano (jul-ago): {media(verano):.2f} €/mes; el resto del año, {media(resto):.2f} €/mes")

    # 5) lo que el banco no sabe: los datos de las placas
    faltan = [txt for k, txt in DATOS_PLACAS.items() if datos.get(k, "?") in ("?", "")]
    if faltan:
        print("\nDatos de las placas que te faltan (no salen del banco):")
        for t in faltan:
            print(f"  - {t}")
    else:
        print("\nTienes todos los datos de las placas en el archivo de energía.")


if __name__ == "__main__":
    main()
