from machine import Pin, ADC
from time import sleep_ms

# A0 = GPIO1 sur le Nano ESP32
capteur = ADC(Pin(1))
capteur.atten(ADC.ATTN_11DB)

while True:
    print("Luminosité brute :", capteur.read_u16())
    sleep_ms(500)
