# Prueba las reglas con el equipo de EJEMPLO (normas.json + vacaciones_ejemplo.json).
# No necesita Telegram, ni Google, ni la IA de casa: las órdenes van escritas a mano,
# que es justo lo que devolvería la IA (ella solo entiende; decide el código).
#
# Uso:  python probar.py

import json
from pathlib import Path

import reglas

CARPETA = Path(__file__).resolve().parent
n = reglas.leer_normas()
apuntadas = json.loads((CARPETA / "vacaciones_ejemplo.json").read_text(encoding="utf-8"))

print("== Vacaciones (ya apuntadas: Luis y Sara, del 21 al 24/12)")
for orden in [{"quien": "Ana",   "desde": "2026-12-21", "hasta": "2026-12-23"},
              {"quien": "Pablo", "desde": "2026-12-22", "hasta": "2026-12-23"},
              {"quien": "Jorge", "desde": "2026-01-12", "hasta": "2026-02-13"},
              {"quien": "Marta", "desde": "2026-12-07", "hasta": "2026-12-11"},
              {"quien": "Jorge", "desde": "2026-12-07", "hasta": "2026-12-11"}]:
    dias, fallos = reglas.comprobar(n, orden, apuntadas)
    print(f"{orden['quien']} pide del {orden['desde']} al {orden['hasta']}")
    print("  NO: " + "; ".join(fallos) if fallos else f"  {dias} días laborables (sin festivos). ¿Son definitivas? [Sí] [No]")

print("\n== Guardias: Marta se va del 21 al 27/12")
antes = reglas.guardias(n, apuntadas, "2027-01-04")
nuevas = apuntadas + [{"quien": "Marta", "desde": "2026-12-21", "hasta": "2026-12-27"}]
despues = reglas.guardias(n, nuevas, "2027-01-04")
for s in antes:
    print(f"  semana {s:%d/%m}: {antes[s]:6} -> {despues[s]}")
print("Avisos (a los jefes, todo; a los demás, solo si les cambia):")
for s, entra, sale in reglas.avisos(antes, despues):
    print(f"  semana {s:%d/%m}: a {entra} ahora le toca · a {sale} ya no")
