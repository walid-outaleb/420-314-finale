from machine import Pin
from time import sleep_ms

# D3 = GPIO6 ; bouton entre D3 et GND
bouton = Pin(6, Pin.IN, Pin.PULL_UP)

while True:
    print("Appuyé" if bouton.value() == 0 else "Relâché")
    sleep_ms(200)
