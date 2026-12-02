from machine import Pin
from time import sleep_ms

# D4 = GPIO7 ; commande active à l'état haut, à confirmer sur le module.
buzzer = Pin(7, Pin.OUT, value=0)

try:
    buzzer.on()
    print("Buzzer activé")
    sleep_ms(250)
    buzzer.off()
    print("Buzzer désactivé")
finally:
    buzzer.off()
