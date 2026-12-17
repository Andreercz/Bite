"""
Fundstücke statt Fische: Müll, Flaschenpost und vergrabene Schätze.

Alles hier sind reine Daten – zum Anpassen einfach Werte ändern.
Beim Anbiss wird zuerst ein Schatz (nur mit Schatzkarte), dann eine Flaschenpost
und dann Müll ausgewürfelt. Erst wenn nichts davon passiert, beißt ein Fisch an.
"""

# =============================================================================
# Chancen
# =============================================================================
JUNK_CHANCE = 0.10      # Chance pro Anbiss auf Müll (10 %)
BOTTLE_CHANCE = 0.02    # Chance pro Anbiss auf eine Flaschenpost (2 %)

# Schatzkarte: so viele Anbisse lang ist am markierten Ort ein Schatz fangbar.
# Pro Anbiss gibt es TREASURE_CHANCE, beim letzten Anbiss ist er sicher.
TREASURE_MAP_CASTS = 8
TREASURE_CHANCE = 0.25

# Die Fundstücke kämpfen kaum: Faktoren auf die Werte der Seltenheit „Common“
# (siehe RARITIES in fish_data.py). Kleiner = leichter.
FIND_DIFFICULTY = {
    "stiffness": 0.5,
    "max_speed": 0.55,
    "dart_chance": 0.0,
    "drain": 0.7,
}

# =============================================================================
# Müll
# =============================================================================
# Felder:
#   id      – eindeutiger Schlüssel (wird im Spielstand gespeichert)
#   name    – Anzeigename (Englisch)
#   value   – so viel $ bringt das Teil beim Recyceln (wird sofort ausgezahlt)
#   weight  – wie oft es im Vergleich zu den anderen gefangen wird
#   color   – Grundfarbe der Zeichnung
JUNK = [
    {"id": "old_boot", "name": "Old Boot", "value": 2, "weight": 35, "color": (110, 78, 50)},
    {"id": "tin_can", "name": "Tin Can", "value": 1, "weight": 35, "color": (175, 182, 190)},
    {"id": "seaweed", "name": "Seaweed", "value": 1, "weight": 30, "color": (70, 140, 70)},
]

# Die Flaschenpost selbst (Name und Farbe für Texte und die Zeichnung)
BOTTLE = {"id": "bottle", "name": "Message in a Bottle", "color": (120, 200, 170)}

# =============================================================================
# Schätze
# =============================================================================
TREASURE = {"id": "treasure", "name": "Treasure Chest", "color": (255, 205, 80)}

# Geld im Schatz: Zufallsbetrag aus diesem Bereich, je nach Ort
TREASURE_MONEY = {
    "Pond": (150, 400),
    "River": (500, 1200),
    "Lake": (1500, 3500),
    "Ocean": (4000, 9000),
    "Swamp": (10000, 20000),
    "Glacier": (20000, 40000),
    "Volcano": (40000, 80000),
}

# Statt Geld kann auch ein Beutel seltener Köder im Schatz liegen
TREASURE_BAIT_CHANCE = 0.4
# (Köder-id, Anzahl, Gewicht)
TREASURE_BAITS = [
    ("golden_lure", 2, 50),
    ("krill", 5, 25),
    ("fire_shrimp", 5, 15),
    ("star_pearl", 1, 10),
]

# =============================================================================
# Botschaften in den Flaschen
# =============================================================================
# Welche Art von Botschaft in einer Flasche steckt (Gewichte). Ist die Geschichte
# schon zu Ende gelesen oder läuft gerade eine Schatzkarte, fällt diese Art weg.
MESSAGE_WEIGHTS = {"story": 40, "hint": 35, "map": 25}

# Hinweise auf seltene Fische. "fish" ist die id aus fish_data.py – Hinweise auf
# Fische, die man noch nicht gefangen hat, werden bevorzugt.
HINTS = [
    {"id": "hint_golden_koi", "fish": "golden_koi",
     "text": "The old pond hides a koi that shines like the sun. All it takes is patience..."},
    {"id": "hint_catfish", "fish": "catfish",
     "text": "Whiskers in the dark! The pond comes alive after sunset."},
    {"id": "hint_goldfish", "fish": "goldfish",
     "text": "When rain drums on the pond, little orange flashes come up to play."},
    {"id": "hint_sturgeon", "fish": "sturgeon",
     "text": "An ancient giant swims up the river, but only by moonlight."},
    {"id": "hint_rainbow_trout", "fish": "rainbow_trout",
     "text": "After the rain, the river is full of rainbows. Some of them have fins."},
    {"id": "hint_crystal_pike", "fish": "crystal_pike",
     "text": "Something big lurks in the lake when the fog rolls in..."},
    {"id": "hint_coelacanth", "fish": "coelacanth",
     "text": "A fish older than the dinosaurs rises from the ocean depths at night."},
    {"id": "hint_mahi_mahi", "fish": "mahi_mahi",
     "text": "Sailors say the brightest fish of the ocean only bite in the rain."},
    {"id": "hint_alligator_gar", "fish": "alligator_gar",
     "text": "The toothy king of the swamp hunts when the rain comes down."},
    {"id": "hint_snakehead", "fish": "snakehead",
     "text": "In the swamp fog, something with a snake's head is watching your bobber."},
    {"id": "hint_frost_marlin", "fish": "frost_marlin",
     "text": "Beneath the glacier ice swims a marlin made of frost. Bring a strong rod."},
    {"id": "hint_phoenix_koi", "fish": "phoenix_koi",
     "text": "When rain hisses on the volcano's lava, the Phoenix Koi is reborn."},
    {"id": "hint_old_whiskers", "fish": "old_whiskers",
     "text": "Old Whiskers has ruled the pond for a hundred years. A Golden Lure might wake him."},
    {"id": "hint_moon_koi", "fish": "moon_koi",
     "text": "Some say a koi fell from the moon into the pond. Only a well-trained rod can reach it."},
]

# Eine kleine Geschichte, die sich über mehrere Flaschen fortsetzt (in dieser Reihenfolge)
STORY = [
    {"id": "story_1", "title": "Day 1",
     "text": "To whoever finds this: my name is Marlo. My little boat sank in a storm and I washed up "
             "on a tiny island. There is sand, one palm tree and a very rude crab. Please send help!"},
    {"id": "story_2", "title": "Day 9",
     "text": "Still here. I built a fishing rod from the palm tree and my shoelace. "
             "The crab steals every fish I catch. I named him Captain Pinch."},
    {"id": "story_3", "title": "Day 23",
     "text": "Captain Pinch and I have made peace. I give him the small fish, he leaves my toes alone. "
             "At night the water around the island glows. Something lives down there..."},
    {"id": "story_4", "title": "Day 41",
     "text": "I saw it! A huge golden fish jumped over my boat-raft. It looked right at me. "
             "I think it was smiling. Nobody will ever believe me."},
    {"id": "story_5", "title": "Day 57",
     "text": "I finally caught the golden fish! It was so beautiful that I let it go. "
             "The next morning a ship appeared on the horizon. Coincidence? I don't think so."},
    {"id": "story_6", "title": "The last bottle",
     "text": "I'm home! Captain Pinch came with me and now lives in my bathtub. "
             "If you found all my bottles: thank you for reading. Keep your line wet, friend. - Marlo"},
]

# Text der Schatzkarte. {location} wird durch den Ort ersetzt, {casts} durch die Anzahl der Würfe.
MAP_TITLE = "Treasure Map"
MAP_TEXT = ("X marks the spot! A pirate's chest lies on the bottom of the {location}, right where you're "
            "fishing. Keep casting here: for your next {casts} bites it can be pulled up.")

# Schneller Zugriff über die id
JUNK_BY_ID = {junk["id"]: junk for junk in JUNK}
MESSAGE_BY_ID = {message["id"]: message for message in HINTS + STORY}
