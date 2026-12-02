from machine import Pin
from time import sleep_ms

# D2 = GPIO5
pir = Pin(5, Pin.IN)

while True:
    print("Mouvement détecté" if pir.value() else "Aucun mouvement")
    sleep_ms(500)
