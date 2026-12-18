# ==========================================
# SmartDesk V1
# Lampe de bureau intelligente
# ==========================================

from machine import Pin, ADC, PWM, I2C
from time import ticks_ms, ticks_diff, sleep_ms

try:
    import ssd1306
except ImportError:
    ssd1306 = None


# ==========================================
# 1. CONFIGURATION
# ==========================================

PIN_BOUTON = 14
PIN_BUZZER = 25
PIN_SCL = 26
PIN_SDA = 27
PIN_PIR = 32
PIN_LED = 33
PIN_LDR = 34

DELAI_INACTIVITE = 50000
DELAI_ANTIREBOND = 50
INTERVALLE_CAPTEUR = 100
INTERVALLE_ECRAN = 250
INTERVALLE_REESSAI = 3000
PRECHAUFFAGE_PIR = 30000

# Valeurs de calibration preliminaires
# A ajuster selon les mesures reelles
LDR_SOMBRE = 500
LDR_CLAIR = 2700

SEUIL_SOMBRE = 30
SEUIL_CLAIR = 70

BUZZER_ACTIF = 1

MODE_AUTO = "AUTO"
MODE_MANUEL = "MANUEL"


# ==========================================
# 2. INITIALISATION DU MATERIEL
# ==========================================

bouton = Pin(PIN_BOUTON, Pin.IN, Pin.PULL_UP)
pir = Pin(PIN_PIR, Pin.IN)

buzzer = Pin(PIN_BUZZER, Pin.OUT)
buzzer.value(1 - BUZZER_ACTIF)

lampe = PWM(Pin(PIN_LED), freq=1000)
lampe.duty_u16(0)

ldr = ADC(Pin(PIN_LDR))
ldr.atten(ADC.ATTN_11DB)
ldr.width(ADC.WIDTH_12BIT)

i2c = I2C(
    0,
    scl=Pin(PIN_SCL),
    sda=Pin(PIN_SDA),
    freq=100000
)

ecran = None


# ==========================================
# 3. VARIABLES DU SYSTEME
# ==========================================

mode = MODE_AUTO
presence = False

luminosite = 0
valeur_ldr = 0
intensite = 0

erreur = ""
erreur_ecran = False

debut_programme = ticks_ms()
dernier_mouvement = None

dernier_capteur = ticks_ms()
dernier_affichage = ticks_ms()
dernier_reessai = ticks_ms()

etat_bouton = bouton.value()
lecture_bouton = etat_bouton
dernier_changement_bouton = ticks_ms()

bip_actif = False
debut_bip = 0
duree_bip = 0


# ==========================================
# 4. GESTION DU BUZZER
# ==========================================

def emettre_bip(duree=100):
    global bip_actif, debut_bip, duree_bip

    buzzer.value(BUZZER_ACTIF)

    bip_actif = True
    debut_bip = ticks_ms()
    duree_bip = duree


def gerer_buzzer(maintenant):
    global bip_actif

    if bip_actif:
        if ticks_diff(maintenant, debut_bip) >= duree_bip:
            buzzer.value(1 - BUZZER_ACTIF)
            bip_actif = False


# ==========================================
# 5. GESTION DE L'ECRAN OLED
# ==========================================

def initialiser_ecran():
    global ecran, erreur_ecran

    try:
        if ssd1306 is None:
            raise RuntimeError("Bibliotheque SSD1306 absente")

        adresses = i2c.scan()

        if 0x3C in adresses:
            adresse = 0x3C
        elif 0x3D in adresses:
            adresse = 0x3D
        else:
            raise RuntimeError("Ecran OLED introuvable")

        ecran = ssd1306.SSD1306_I2C(
            128, 32, i2c, addr=adresse
        )

        ecran.fill(0)
        ecran.text("SmartDesk V1", 0, 0)
        ecran.text("Demarrage...", 0, 20)
        ecran.show()

        erreur_ecran = False

        print("OLED initialise")

    except Exception as exception:
        ecran = None
        erreur_ecran = True

        print("Erreur OLED :", exception)



def actualiser_ecran(maintenant):
    global ecran, erreur_ecran

    if ecran is None:
        return

    try:
        ecran.fill(0)

        if erreur:
            ecran.text("ERREUR", 0, 0)
            ecran.text(erreur[:16], 0, 8)
            ecran.text("Lampe: OFF", 0, 16)

        else:
            # Ligne 1 : mode actuel
            ecran.text("Mode:" + mode, 0, 0)

            # Ligne 2 : luminosite
            ecran.text(
                "Lumiere:" + str(luminosite) + "%",
                0, 8
            )

            # Ligne 3 : presence
            if ticks_diff(
                maintenant, debut_programme
            ) < PRECHAUFFAGE_PIR:

                ecran.text("PIR: Chauffe", 0, 16)

            elif presence:
                ecran.text("Presence: OUI", 0, 16)

            else:
                ecran.text("Presence: NON", 0, 16)

            # Ligne 4 : intensite de la lampe
            ecran.text(
                "LED:" + str(intensite) + "%",
                0, 24
            )

            # Petite barre d'intensite
            ecran.rect(72, 25, 56, 7, 1)

            largeur = int(intensite * 54 / 100)

            if largeur > 0:
                ecran.fill_rect(
                    73, 26, largeur, 5, 1
                )

        ecran.show()

    except Exception as exception:
        print("Erreur affichage :", exception)

        erreur_ecran = True
        ecran = None

        emettre_bip(500)

# ==========================================
# 6. LECTURE DE LA LUMINOSITE
# ==========================================

def lire_luminosite():
    total = 0

    # Moyenne de 8 lectures pour reduire le bruit
    for i in range(8):
        total += ldr.read()

    valeur = total // 8

    if valeur < 0 or valeur > 4095:
        raise ValueError("Valeur ADC invalide")

    return valeur


def convertir_luminosite(valeur):
    # Conversion de la mesure brute en pourcentage
    pourcentage = (
        (valeur - LDR_SOMBRE) * 100
        / (LDR_CLAIR - LDR_SOMBRE)
    )

    # Limitation entre 0 et 100 %
    pourcentage = max(0, min(100, pourcentage))

    return int(pourcentage)


# ==========================================
# 7. DETECTION DE PRESENCE
# ==========================================

def gerer_presence(maintenant):
    global dernier_mouvement, presence

    # Le PIR doit se stabiliser au demarrage
    if ticks_diff(
        maintenant, debut_programme
    ) < PRECHAUFFAGE_PIR:

        presence = False
        return

    if pir.value() == 1:
        dernier_mouvement = maintenant

    if dernier_mouvement is None:
        presence = False

    else:
        temps_inactif = ticks_diff(
            maintenant, dernier_mouvement
        )

        presence = temps_inactif < DELAI_INACTIVITE

        if not presence:
            dernier_mouvement = None


# ==========================================
# 8. GESTION DU BOUTON
# ==========================================

def changer_mode():
    global mode

    if mode == MODE_AUTO:
        mode = MODE_MANUEL
        emettre_bip(250)

    else:
        mode = MODE_AUTO
        emettre_bip(100)

    print("Nouveau mode :", mode)


def gerer_bouton(maintenant):
    global etat_bouton
    global lecture_bouton
    global dernier_changement_bouton

    lecture = bouton.value()

    # Detection d'un changement
    if lecture != lecture_bouton:
        lecture_bouton = lecture
        dernier_changement_bouton = maintenant

    # Antirebond non bloquant
    if ticks_diff(
        maintenant, dernier_changement_bouton
    ) >= DELAI_ANTIREBOND:

        if lecture != etat_bouton:
            etat_bouton = lecture

            # Bouton actif a l'etat bas
            if etat_bouton == 0:
                changer_mode()


# ==========================================
# 9. CALCUL DE L'INTENSITE
# ==========================================

def calculer_intensite():
    if erreur:
        return 0

    if mode == MODE_MANUEL:
        return 100

    if not presence:
        return 0

    if luminosite < SEUIL_SOMBRE:
        return 100

    elif luminosite < SEUIL_CLAIR:
        return 50

    else:
        return 0


def controler_lampe(pourcentage):
    global intensite

    pourcentage = max(0, min(100, pourcentage))

    rapport_cyclique = int(
        pourcentage * 65535 / 100
    )

    lampe.duty_u16(rapport_cyclique)

    intensite = pourcentage


# ==========================================
# 10. GESTION DES ERREURS
# ==========================================

def signaler_erreur(message):
    global erreur

    if erreur != message:
        erreur = message

        controler_lampe(0)
        emettre_bip(1000)

        print("ERREUR :", message)


def lire_capteurs():
    global luminosite, valeur_ldr, erreur

    try:
        valeur_ldr = lire_luminosite()

        luminosite = convertir_luminosite(
            valeur_ldr
        )

        # Une lecture valide permet de recuperer
        if erreur:
            print("Capteur retabli")
            erreur = ""
            emettre_bip(100)

    except Exception as exception:
        signaler_erreur("Capteur LDR")
        print(exception)


# ==========================================
# 11. BOUCLE PRINCIPALE
# ==========================================

def main():
    global dernier_capteur
    global dernier_affichage
    global dernier_reessai

    initialiser_ecran()

    emettre_bip(150)

    print("SmartDesk V1 demarre")

    while True:

        maintenant = ticks_ms()

        gerer_bouton(maintenant)
        gerer_buzzer(maintenant)
        gerer_presence(maintenant)

        # Lecture periodique de la luminosite
        if ticks_diff(
            maintenant, dernier_capteur
        ) >= INTERVALLE_CAPTEUR:

            dernier_capteur = maintenant
            lire_capteurs()

        # Mise a jour de la lampe
        nouvelle_intensite = calculer_intensite()

        if nouvelle_intensite != intensite:
            controler_lampe(nouvelle_intensite)

        # Mise a jour periodique de l'OLED
        if ticks_diff(
            maintenant, dernier_affichage
        ) >= INTERVALLE_ECRAN:

            dernier_affichage = maintenant
            actualiser_ecran(maintenant)

        # Reconnexion automatique de l'OLED
        if erreur_ecran:

            if ticks_diff(
                maintenant, dernier_reessai
            ) >= INTERVALLE_REESSAI:

                dernier_reessai = maintenant
                initialiser_ecran()

        sleep_ms(10)


# ==========================================
# 12. DEMARRAGE
# ==========================================

try:
    main()

finally:
    lampe.duty_u16(0)
    buzzer.value(1 - BUZZER_ACTIF)
