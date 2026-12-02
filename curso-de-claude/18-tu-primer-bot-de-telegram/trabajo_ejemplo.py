"""Un trabajo de ejemplo que tarda unos segundos (en tu caso: montar un vídeo, una copia, un informe...)."""
import time

for i in range(1, 6):
    print(f"Trabajando... {i}/5")
    time.sleep(1)
print("Trabajo terminado.")
