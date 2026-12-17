"""
Spieldaten für die kleinen Quests (z. B. „Catch 3 Trout“).

Quests werden zufällig aus den Fischen der freigeschalteten Orte erzeugt.
"""

QUEST_SLOTS = 3   # So viele Quests sind gleichzeitig aktiv

# Quest-Arten und wie oft sie vorkommen (relative Gewichte)
QUEST_WEIGHTS = {
    "species": 5,   # „Catch 3 Trout“
    "rarity": 2,    # „Catch 2 Rare fish“
    "size": 2,      # „Catch a Carp over 60 cm“
    "sell": 1,      # „Sell fish worth $300“
}

# --- „species“: bestimmte Fischart fangen ----------------------------------------
SPECIES_RARITIES = ["Common", "Rare"]   # nur Fische dieser Seltenheiten als Ziel
SPECIES_COUNT = (2, 5)                  # Anzahl (min, max) bei Common-Fischen
SPECIES_COUNT_RARE = (1, 2)             # Anzahl bei Rare-Fischen
SPECIES_REWARD = 1.6                    # Belohnung = Grundpreis * Anzahl * Faktor

# --- „rarity“: Fische einer Seltenheit fangen --------------------------------------
RARITY_GOALS = {"Rare": (2, 3), "Epic": (1, 1)}
RARITY_REWARD = {"Rare": 45, "Epic": 160}  # Belohnung pro Fisch

# --- „size“: einen besonders großen Fisch fangen -------------------------------------
SIZE_THRESHOLD = (0.65, 0.8)   # Mindestgröße als Anteil zwischen kleinster und größter Größe
SIZE_REWARD = 3.5              # Belohnung = Grundpreis * Faktor

# --- „sell“: Fische im Wert von $X verkaufen ----------------------------------------
SELL_GOALS = [100, 150, 250, 400, 600]
SELL_REWARD = 0.25             # Belohnung = Betrag * Faktor
