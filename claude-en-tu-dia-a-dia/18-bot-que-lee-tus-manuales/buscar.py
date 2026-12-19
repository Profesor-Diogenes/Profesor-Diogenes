# La búsqueda, sin inteligencia artificial: rápida, gratis y siempre igual.
#
# 1. Primero saca la marca y el modelo de la pregunta y busca SOLO en esa carpeta.
#    (C200 y C2000 son modelos distintos: se compara el modelo entero, no un trozo.)
# 2. Si la pregunta lleva un código (E05, F21...), lo busca TAL CUAL.
# 3. Si no, busca por palabras y ordena las páginas por cuántas veces salen.
#
# Pruébalo:  python buscar.py "caldera C200 E05"

import json
import re
import sys
import unicodedata
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
MANUALES = CARPETA / "manuales"
CORRECCIONES = CARPETA / "correcciones.jsonl"

VACIAS = set("""el la los las lo un una unos unas de del al que qué con por para como cómo
cuando cuándo donde dónde cual cuál sale salir pone esto esta este eso mi mis tu tus su sus
hay hace hacer tengo tiene puedo puede quiere significa error codigo código manual pagina página
cada cuanto cuánto""".split())
CODIGO = re.compile(r"^[a-z]{1,4}\d{1,5}$")      # E05, F21, AB123... (ya pasados por normal())


def normal(texto):
    """Minúsculas, sin tildes, sin guiones dentro de códigos, y la O que el OCR confunde con un 0."""
    t = unicodedata.normalize("NFKD", texto.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"\b([a-z]{1,3})-(\d)", r"\1\2", t)           # C-200 -> c200
    return re.sub(r"\b([a-z]{1,4})(\d{1,5})\b", _codigo, t)


def _codigo(m):
    """Los códigos, siempre igual: E05, E5, EO5 y EO05 (el OCR confunde el 0 con la O) -> e5."""
    letras = m.group(1).rstrip("o") or m.group(1)
    return letras + str(int(m.group(2)))


def palabras(texto):
    return re.findall(r"[a-z0-9]+", normal(texto))


def modelos():
    """Todas las carpetas marca/modelo que hay en manuales/."""
    return sorted(p for p in MANUALES.glob("*/*") if p.is_dir())


def elegir_modelos(pregunta):
    """Los modelos de los que habla la pregunta. Si no nombra ninguno, todos."""
    dichas = set(palabras(pregunta))
    por_codigo, por_nombre = [], []
    for m in modelos():
        trozos = palabras(m.name.replace("_", " "))
        if any(t in dichas for t in trozos if any(c.isdigit() for c in t)):
            por_codigo.append(m)                      # nombra el modelo exacto (c200)
        elif any(t in dichas for t in trozos if not any(c.isdigit() for c in t)):
            por_nombre.append(m)                      # solo dice "caldera"
    return por_codigo or por_nombre or modelos()


def trozos_de_modelo():
    return {t for m in modelos() for t in palabras(m.parent.name + " " + m.name.replace("_", " "))}


def buscar(pregunta):
    """Devuelve las páginas (rutas de los .txt) de mejor a peor."""
    paginas = [p for m in elegir_modelos(pregunta) for p in sorted(m.glob("*/p*.txt"))]
    dichas = palabras(pregunta)
    del_modelo = trozos_de_modelo()
    codigos = [w for w in dichas if CODIGO.match(w) and w not in del_modelo]
    if codigos:                                       # código exacto: tal cual, palabra entera
        return [p for p in paginas
                if all(re.search(rf"\b{c}\b", normal(p.read_text(encoding="utf-8"))) for c in codigos)]
    buenas = [w for w in dichas if len(w) >= 3 and w not in VACIAS and w not in del_modelo]
    if not buenas:
        return []
    notas = []
    for p in paginas:
        texto = normal(p.read_text(encoding="utf-8"))
        # raíz de la palabra: "filtros" encuentra "filtro", "limpio" encuentra "limpie"
        veces = [len(re.findall(rf"\b{w[:max(5, len(w) - 2)]}\w*", texto)) for w in buenas]
        if sum(1 for v in veces if v) * 2 >= len(buenas):    # que salgan al menos la mitad de las palabras
            notas.append((-sum(veces), str(p), p))
    return [p for _, _, p in sorted(notas)]


def cita(pagina):
    """manuales/marca/modelo/manual/p003.txt -> 'marca/modelo/manual · página 3'"""
    p = Path(pagina)
    return f"{p.parent.parent.parent.name}/{p.parent.parent.name}/{p.parent.name} · página {int(p.stem[1:])}"


def de_cita(texto):
    """Al revés: busca en un texto la línea '📖 marca/modelo/manual · página N' y devuelve la página, si existe."""
    m = re.search(r"([\w.-]+)/([\w.-]+)/([\w.-]+)\s*·\s*p[áa]gina\s*(\d+)", texto or "")
    if not m:
        return None
    p = MANUALES / m.group(1) / m.group(2) / m.group(3) / f"p{int(m.group(4)):03d}.txt"
    return p if p.exists() else None


def correccion(pregunta):
    """Lo que el equipo ya corrigió para esta misma pregunta (la última vez), si lo hay."""
    if not CORRECCIONES.exists():
        return None
    ultima = None
    for linea in CORRECCIONES.read_text(encoding="utf-8").splitlines():
        if linea.strip():
            c = json.loads(linea)
            if palabras(c["pregunta"]) == palabras(pregunta):
                ultima = c["buscaba"]
    return ultima


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Uso: python buscar.py "tu pregunta"')
    q = " ".join(sys.argv[1:])
    res = buscar(q)
    print(f"«{q}»: {len(res)} página(s)")
    for p in res[:5]:
        print("  📖", cita(p))
    if not res:
        print("  Esto no lo encuentro en los manuales que tengo.")
