# SmartDesk - Livrable 2

## Objectif

Tester séparément les entrées et les sorties du prototype avant de les intégrer. Les codes utilisent MicroPython et les numéros GPIO de l'Arduino Nano ESP32.

## Essais à effectuer

| Fichier | Broche Nano | Résultat attendu |
|---|---|---|
| `test_photocellule.py` | A0 | La valeur varie quand on couvre ou éclaire le capteur. |
| `test_pir.py` | D2 | La sortie passe à 1 lors d'un mouvement. |
| `test_bouton.py` | D3 | La valeur est 0 lorsqu'on appuie. |
| `test_del.py` | D5 | La DEL varie entre 0, 25, 50 et 100 %. |
| `test_buzzer.py` | D4 | Le buzzer émet un bip, puis s'arrête. |

Exécuter un fichier à la fois avec l'éditeur MicroPython du cours. Arrêter les boucles avec Ctrl+C avant de changer de test. Attendre la stabilisation du PIR avant de vérifier son comportement.

Brancher la masse de chaque module au GND. Confirmer le modèle, la tension d'alimentation et la compatibilité des signaux avec la logique 3,3 V du Nano ESP32 avant de connecter les modules. Ne jamais alimenter une DEL 3 W directement par une broche GPIO : utiliser un module de commande compatible, alimenté selon sa fiche technique. Pour le buzzer, vérifier également la polarité et le courant de commande. Le bouton simple est relié entre D3 et GND.

## Nouveau composant : écran LCD 16 x 2

Un écran LCD à contrôleur compatible HD44780, en mode parallèle 4 bits, est envisagé. Il affiche deux lignes de texte de 16 caractères. Le signal RS distingue les commandes des caractères; E valide le transfert. Les quatre lignes D4 à D7 transportent les données en deux groupes de quatre bits.

| Signal LCD | Broche Nano | GPIO |
|---|---|---|
| RS | D7 | 10 |
| E | D8 | 17 |
| D4 | D9 | 18 |
| D5 | D10 | 21 |
| D6 | D11 | 38 |
| D7 | D12 | 47 |

Le modèle exact doit être confirmé avant le câblage : le module pourrait avoir une interface différente. Pour une interface parallèle compatible, R/W sera relié à GND; vérifier les niveaux de commande, l'alimentation, le contraste et le rétroéclairage avant de brancher. L'intégration sera réalisée au livrable 3.

Documentation consultée :

- [Brochage Nano ESP32 (Arduino)](https://docs.arduino.cc/tutorials/nano-esp32/cheat-sheet/)
- [Référence MicroPython ESP32](https://docs.micropython.org/en/latest/esp32/quickref.html)
- [LCD 1602 et interface parallèle (Keyestudio)](https://wiki.keyestudio.com/Ks0069%2872%2C_73%29_keyestudio_Basic_Starter_Kit_for_Arduino_Starters)
- [Module DEL 3 W Keyestudio (référence à comparer au matériel remis)](https://wiki.keyestudio.com/Ks0010_keyestudio_3W_LED_Module)

## Résultats à relever en classe

- [ ] Photocellule : variation constatée.
- [ ] PIR : mouvement détecté.
- [ ] Bouton : appui détecté.
- [ ] DEL : variation d'intensité constatée.
- [ ] Buzzer : bip entendu.
- [ ] Modèle exact du LCD confirmé.

Les scripts sont préparés; aucun essai sur le montage physique n'a encore été effectué.

## Utilisation de l'IA

ChatGPT a aidé à préparer les scripts de test et la documentation.
