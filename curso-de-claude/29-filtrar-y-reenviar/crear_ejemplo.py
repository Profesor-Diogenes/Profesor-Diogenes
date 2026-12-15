# Crea los datos de EJEMPLO para probar sin Telegram de verdad y sin internet (Curso de Claude 29):
#   contratos_ejemplo.db -> 240 contratos INVENTADOS (EJ-001...), como los que guarda el capítulo 28
#   datos_ejemplo.json   -> su tamaño y el dinero que hay detrás, también INVENTADOS
# Nada de esto es una moneda de verdad.
#
# Uso:  python crear_ejemplo.py

import json
import random
import sqlite3

random.seed(29)  # siempre los mismos datos, para que te salgan los mismos números que en el README
GRUPOS = ["Grupo Luna (ejemplo)", "Grupo Cohete (ejemplo)", "Grupo Rana (ejemplo)", "Grupo Faro (ejemplo)"]

db = sqlite3.connect("contratos_ejemplo.db")
db.executescript("""DROP TABLE IF EXISTS contratos;
CREATE TABLE contratos (contrato TEXT PRIMARY KEY, primer_grupo TEXT, primera_hora TEXT,
                        primer_mensaje TEXT, origen TEXT, grupos INTEGER);""")
datos = {}
for i in range(1, 241):
    c = f"EJ-{i:03d}"
    hora = f"2026-11-03T{8 + i // 60:02d}:{i % 60:02d}:{random.randint(0, 59):02d}+00:00"
    db.execute("INSERT INTO contratos VALUES (?,?,?,?,?,?)",
               (c, random.choice(GRUPOS), hora, f"mensaje de ejemplo con {c}",
                random.choice(["texto", "enlace"]), random.choice([1, 1, 1, 1, 2, 2, 2, 3, 4, 5])))
    datos[c] = {"nombre": f"Moneda ejemplo {i:03d}",
                "tamano": random.choice([8, 15, 30, 60, 120, 300, 800, 2500, 9000]) * 1000,
                "dinero_detras": random.choice([1, 3, 6, 12, 25, 40, 90]) * 1000}
db.commit()
db.close()
json.dump(datos, open("datos_ejemplo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Creados 240 contratos de ejemplo en contratos_ejemplo.db y sus datos en datos_ejemplo.json")
