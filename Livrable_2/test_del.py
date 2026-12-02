from machine import Pin, PWM
from time import sleep_ms

# D5 = GPIO8 ; entrée de commande d'un module compatible 3,3 V.
# Ne jamais alimenter une DEL 3 W directement par ce GPIO.
del_pwm = PWM(Pin(8), freq=1000, duty_u16=0)

try:
    for intensite in (0, 25, 50, 100, 0):
        del_pwm.duty_u16(intensite * 65535 // 100)
        print("Intensité :", intensite, "%")
        sleep_ms(1000)
finally:
    del_pwm.duty_u16(0)
    del_pwm.deinit()
    Pin(8, Pin.OUT, value=0)
