# Prueba el patrón y el filtro con casos de EJEMPLO creados al momento (Curso de Claude 28).
# Uso:  python probar.py
import random

from crear_ejemplo import base58
from sacar_contratos import clasificar, contratos

c = base58(random.randbytes(32))
casos = [
    ("contrato suelto", f"nuevo lanzamiento {c} ojo", [(c, "texto")]),
    ("dentro de un enlace", f"mirad https://graficos.example.com/solana/{c}?x=1", [(c, "enlace")]),
    ("firma de 88 (no es contrato)", f"mira el movimiento {base58(random.randbytes(64))}", []),
    ("dirección 0x de otra cadena", f"en otra cadena 0x{random.randbytes(20).hex()}", []),
    ("repetido en el mismo mensaje", f"{c} y otra vez {c}", [(c, "texto")]),
    ("texto normal", "buenos días a todos, qué tal el mercado", []),
]
fallos = 0
for nombre, texto, esperado in casos:
    sale = contratos(texto)
    ok = sale == esperado
    fallos += not ok
    print(f"{'OK   ' if ok else 'FALLO'} {nombre:<30} -> {[(x[:6] + '…', d) for x, d in sale] or 'nada'}")

moneda = {"data": {"program": "spl-token", "parsed": {"type": "mint"}}}
token22 = {"data": {"program": "spl-token-2022", "parsed": {"type": "mint"}}}
cartera = {"data": ["", "base64"]}
for nombre, valor, esperado in [("moneda", moneda, "moneda"), ("moneda (token-2022)", token22, "moneda"),
                                ("cartera", cartera, "no es moneda"), ("no existe", None, "no existe")]:
    ok = clasificar(valor) == esperado
    fallos += not ok
    print(f"{'OK   ' if ok else 'FALLO'} respuesta de Solana: {nombre:<20} -> {clasificar(valor)}")
print("\nTODO BIEN" if not fallos else f"\n{fallos} FALLO(S)")
