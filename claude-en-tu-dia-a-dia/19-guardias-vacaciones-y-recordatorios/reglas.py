# Las reglas del equipo, EN EL CÓDIGO: siempre igual, sin que ninguna IA decida nada.
# Lee las normas de normas.json (escritas por ti, paso 1 del vídeo).
#
# - laborables(): cuenta días laborables, sin sábados, domingos ni festivos (los de todos y los de su grupo).
# - comprobar(): ¿choca con otro de su grupo? ¿se pasa del máximo de gente fuera? ¿le quedan días?
# - guardias(): la rueda en orden fijo; si al que le toca está fuera, la hace el siguiente.
# - avisos(): a quién le cambia la guardia (solo a los afectados).

import json
from datetime import date, timedelta
from pathlib import Path

CARPETA = Path(__file__).resolve().parent


def leer_normas(ruta=CARPETA / "normas.json"):
    n = json.loads(Path(ruta).read_text(encoding="utf-8"))
    for clave in ("grupos", "rueda_guardias", "guardias_desde", "max_fuera_a_la_vez", "dias_por_persona", "festivos"):
        if clave not in n:
            raise SystemExit(f"ERROR: a normas.json le falta «{clave}».")
    personas = {p for gente in n["grupos"].values() for p in gente}
    for p in n["rueda_guardias"]:
        if p not in personas:
            raise SystemExit(f"ERROR: {p} está en la rueda de guardias pero en ningún grupo.")
    return n


def dia(x):
    return x if isinstance(x, date) else date.fromisoformat(x)


def grupo_de(n, persona):
    return next((g for g, gente in n["grupos"].items() if persona in gente), None)


def festivos_de(n, persona):
    f = n["festivos"]
    return {dia(x) for x in f.get("todos", []) + f.get(grupo_de(n, persona), [])}


def laborables(n, persona, desde, hasta):
    """Días laborables entre dos fechas (las dos incluidas), sin fines de semana ni festivos de su sitio."""
    d, hasta, fest, cuenta = dia(desde), dia(hasta), festivos_de(n, persona), 0
    while d <= hasta:
        if d.weekday() < 5 and d not in fest:
            cuenta += 1
        d += timedelta(days=1)
    return cuenta


def usados(n, persona, apuntadas, anio):
    return sum(laborables(n, persona, v["desde"], v["hasta"]) for v in apuntadas
               if v["quien"] == persona and dia(v["desde"]).year == anio)


def quedan(n, persona, apuntadas, anio):
    return n["dias_por_persona"] - usados(n, persona, apuntadas, anio)


def comprobar(n, orden, apuntadas):
    """Devuelve (días laborables que pide, lista de motivos por los que NO se puede)."""
    p, a, b = orden["quien"], dia(orden["desde"]), dia(orden["hasta"])
    fallos = []
    if grupo_de(n, p) is None:
        return 0, [f"{p} no está en ningún grupo de normas.json"]
    if b < a:
        return 0, ["la fecha de vuelta es anterior a la de salida"]
    if a.year != b.year:
        return 0, ["cruza de un año a otro: pídelo en dos trozos, uno por año"]
    dias = laborables(n, p, a, b)
    if dias == 0:
        return 0, ["en esas fechas no hay ningún día laborable"]
    pisan = [v for v in apuntadas if v["quien"] != p and dia(v["desde"]) <= b and dia(v["hasta"]) >= a]
    if any(v["quien"] == p and dia(v["desde"]) <= b and dia(v["hasta"]) >= a for v in apuntadas):
        fallos.append("ya tiene vacaciones apuntadas en esas fechas")
    choca = sorted({v["quien"] for v in pisan if grupo_de(n, v["quien"]) == grupo_de(n, p)})
    if choca:
        fallos.append(f"choca con otro de su grupo ({', '.join(choca)})")
    # el máximo se mira día a día: cuántos hay fuera cada día laborable de lo que pide
    d = a
    while d <= b:
        fuera = {v["quien"] for v in pisan if dia(v["desde"]) <= d <= dia(v["hasta"])}
        if d.weekday() < 5 and len(fuera) + 1 > n["max_fuera_a_la_vez"]:
            fallos.append(f"se pasa del máximo de gente fuera ({n['max_fuera_a_la_vez']}) el {d:%d/%m}")
            break
        d += timedelta(days=1)
    le_quedan = quedan(n, p, apuntadas, a.year)
    if dias > le_quedan:
        fallos.append(f"pide {dias} días y le quedan {le_quedan}")
    return dias, fallos


def lunes_de(d):
    d = dia(d)
    return d - timedelta(days=d.weekday())


def guardias(n, vacaciones, hasta_semana):
    """Cuadrante {lunes: persona} desde guardias_desde hasta esa semana.
    Orden fijo; si al que le toca está fuera algún día de esa semana, la hace el siguiente, y la rueda sigue."""
    rueda, i, cuadro = n["rueda_guardias"], 0, {}
    semana = lunes_de(n["guardias_desde"])
    while semana <= lunes_de(hasta_semana):
        fin = semana + timedelta(days=6)
        for k in range(len(rueda)):
            p = rueda[(i + k) % len(rueda)]
            fuera = any(v["quien"] == p and dia(v["desde"]) <= fin and dia(v["hasta"]) >= semana for v in vacaciones)
            if not fuera:
                cuadro[semana] = p
                i = (i + k + 1) % len(rueda)
                break
        else:
            cuadro[semana] = None          # todos fuera: que lo arregle un jefe
        semana += timedelta(weeks=1)
    return cuadro


def avisos(antes, despues):
    """[(semana, entra, sale)] solo de las semanas que cambian."""
    return [(s, despues.get(s), antes[s]) for s in sorted(antes) if despues.get(s) != antes[s]]
