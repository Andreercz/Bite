"""
Spieldaten für den Schwarzmarkt: zwielichtige Händler, die bestimmte Fische suchen
und dafür mehr Geld und Extra-XP zahlen als der normale Verkauf.
"""

# Händler: Name, Farbe der Kapuze, Hautfarbe und ein Spruch
TRADERS = [
    {"name": "Shady Sam", "hood": (60, 50, 80), "skin": (230, 190, 150),
     "quote": "Don't ask where it goes. Just bring it."},
    {"name": "One-Eyed Olga", "hood": (110, 40, 50), "skin": (240, 200, 170),
     "quote": "My customers pay well. Very well."},
    {"name": "Mister Fin", "hood": (40, 80, 90), "skin": (200, 160, 120),
     "quote": "A collector never asks twice."},
    {"name": "Madame Scales", "hood": (120, 90, 30), "skin": (250, 215, 185),
     "quote": "Fresh, big and shiny, darling."},
    {"name": "Silent Bob", "hood": (45, 45, 50), "skin": (170, 125, 95),
     "quote": "..."},
    {"name": "Captain Barnacle", "hood": (30, 60, 120), "skin": (220, 170, 130),
     "quote": "Arr, the sea owes me one of these."},
    {"name": "Old Greta", "hood": (90, 110, 60), "skin": (235, 205, 180),
     "quote": "For my soup. A very special soup."},
]

# Ab diesem Angler-Level öffnet der Schwarzmarkt
UNLOCK_LEVEL = 5

# Ab welchem Angler-Level wie viele Händler gleichzeitig da sind (ein Eintrag pro Platz)
SLOT_LEVELS = [UNLOCK_LEVEL, UNLOCK_LEVEL, UNLOCK_LEVEL, 15, 30]

# Wie lange ein Angebot bleibt (Sekunden Spielzeit, min, max)
OFFER_DURATION = (300, 600)

# Wie oft welche Seltenheit gesucht wird (relative Gewichte)
RARITY_WEIGHTS = {"Common": 50, "Rare": 35, "Epic": 12, "Legendary": 3}

# Bezahlung: Grundpreis * zufälliger Faktor (min, max) je Seltenheit
MONEY_FACTOR = {"Common": (2.0, 2.6), "Rare": (1.8, 2.4), "Epic": (1.7, 2.2), "Legendary": (1.6, 2.0)}

# Extra-XP fürs Angler-Level: XP des Fangs * Faktor
XP_FACTOR = 3

# Manche Händler wollen ein großes Exemplar: Chance und Mindestgröße
# (Anteil zwischen kleinster und größter Größe) – dafür zahlen sie SIZE_BONUS mehr
SIZE_CHANCE = 0.35
SIZE_THRESHOLD = (0.4, 0.7)
SIZE_BONUS = 1.4
