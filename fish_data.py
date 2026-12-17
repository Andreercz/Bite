"""
Spieldaten rund um die Fische: Seltenheitsstufen, Orte und alle Fischarten.

Alles hier sind reine Daten – zum Anpassen einfach Werte ändern oder
neue Einträge hinzufügen.
"""

# =============================================================================
# Seltenheitsstufen
# =============================================================================
# Bedeutung der Werte:
#   color        – Anzeigefarbe der Seltenheit
#   title        – Überschrift im Fangfenster
#   weight       – relative Häufigkeit beim Anbeißen (höher = häufiger)
#   stiffness    – wie kräftig der Fisch im Minispiel zu seinem Ziel zieht (höher = flinker)
#   max_speed    – Höchstgeschwindigkeit des Fisch-Symbols (Pixel pro Sekunde)
#   jump         – wie weit ein neues Ziel entfernt sein darf (Anteil der Balkenhöhe)
#   change_min/max – Sekunden bis der Fisch sich ein neues Ziel sucht
#   dart_chance  – Chance auf einen plötzlichen Sprint ans andere Balkenende
#   drain        – Faktor, wie schnell der Fortschritt außerhalb des grünen Bereichs sinkt
RARITIES = {
    "Common": {
        "color": (215, 220, 225),
        "title": "Nice catch!",
        "weight": 60,
        "stiffness": 7,
        "max_speed": 150,
        "jump": 0.35,
        "change_min": 0.9,
        "change_max": 1.9,
        "dart_chance": 0.0,
        "drain": 1.0,
    },
    "Rare": {
        "color": (90, 170, 255),
        "title": "Great catch!",
        "weight": 28,
        "stiffness": 13,
        "max_speed": 240,
        "jump": 0.5,
        "change_min": 0.6,
        "change_max": 1.4,
        "dart_chance": 0.1,
        "drain": 1.1,
    },
    "Epic": {
        "color": (190, 110, 250),
        "title": "Amazing catch!",
        "weight": 10,
        "stiffness": 22,
        "max_speed": 340,
        "jump": 0.65,
        "change_min": 0.45,
        "change_max": 1.1,
        "dart_chance": 0.2,
        "drain": 1.2,
    },
    "Legendary": {
        "color": (255, 175, 50),
        "title": "LEGENDARY CATCH!",
        "weight": 2,
        "stiffness": 32,
        "max_speed": 450,
        "jump": 0.8,
        "change_min": 0.3,
        "change_max": 0.8,
        "dart_chance": 0.3,
        "drain": 1.35,
    },
    # Extrem selten: ohne gelevelte Rute kaum zu bekommen (siehe ROD_LEVEL_BONUS in shop_data.py)
    "Mythic": {
        "color": (255, 95, 205),
        "title": "MYTHIC CATCH!!",
        "weight": 0.1,
        "stiffness": 36,
        "max_speed": 480,
        "jump": 0.85,
        "change_min": 0.25,
        "change_max": 0.7,
        "dart_chance": 0.35,
        "drain": 1.3,
        "fill": 0.8,
    },
}

# Optionaler Wert in jeder Stufe: "fill" – Faktor, wie schnell sich der Fortschritt
# im grünen Bereich füllt (Standard 1.0). Kleiner = längerer Kampf.

# =============================================================================
# Bossfische
# =============================================================================
# Pro Ort gibt es einen legendären Bossfisch (in FISH mit "boss": True markiert).
# Er beißt nur selten an und hat ein besonders schweres Minispiel.
BOSS_CHANCE = 0.02          # Grundchance pro Anbiss, dass der Boss des Ortes anbeißt
BOSS_DIFFICULTY = {
    "color": (255, 90, 70),
    "stiffness": 30,
    "max_speed": 430,
    "jump": 0.8,
    "change_min": 0.3,
    "change_max": 0.7,
    "dart_chance": 0.3,
    "drain": 1.2,
    "fill": 0.7,
}

# =============================================================================
# Größe und Wert
# =============================================================================
# Der Wert eines Fangs = Grundpreis * Faktor. Der Faktor wächst linear mit der
# Größe: kleinstmöglicher Fisch -> SIZE_VALUE_MIN, größtmöglicher -> SIZE_VALUE_MAX.
SIZE_VALUE_MIN = 0.75
SIZE_VALUE_MAX = 1.6

# Wo liegt die häufigste Größe? 0 = am Minimum, 1 = am Maximum.
# Kleiner Wert -> große Exemplare sind selten.
SIZE_MODE = 0.3

# =============================================================================
# Fischarten
# =============================================================================
# Felder:
#   id            – eindeutiger Schlüssel (wird später zum Speichern genutzt)
#   name          – Anzeigename (Englisch)
#   rarity        – "Common", "Rare", "Epic", "Legendary" oder "Mythic"
#   price         – Grundpreis in $
#   size          – (min, max) Länge in cm
#   location      – Name eines Ortes aus world_data.LOCATIONS (z. B. "Pond" oder "Volcano")
#   color         – Hauptfarbe (Rücken)
#   belly         – Farbe des Bauchs
#   shape         – Körperform: "normal", "round", "long" oder "eel"
#   pattern       – "plain", "stripes" (senkrecht), "spots" oder "line" (Seitenlinie)
#   pattern_color – Farbe des Musters
#   whiskers      – (optional) True zeichnet Barteln am Maul
#   time          – (optional) "night": beißt nur nachts
#   weather       – (optional) "Rain" oder "Fog": beißt nur bei diesem Wetter
#   boss          – (optional) True: Bossfisch des Ortes (siehe BOSS_CHANCE)
#   title         – (optional) eigene Überschrift im Fangfenster
FISH = [
    # ---------------------------------------------------------------- Pond
    {"id": "bluegill", "name": "Bluegill", "rarity": "Common", "price": 8, "size": (10, 25),
     "location": "Pond", "color": (70, 120, 150), "belly": (235, 190, 110),
     "shape": "round", "pattern": "stripes", "pattern_color": (45, 80, 105)},
    {"id": "perch", "name": "Perch", "rarity": "Common", "price": 9, "size": (15, 35),
     "location": "Pond", "color": (150, 170, 80), "belly": (235, 225, 170),
     "shape": "normal", "pattern": "stripes", "pattern_color": (60, 75, 40)},
    {"id": "carp", "name": "Carp", "rarity": "Common", "price": 11, "size": (30, 75),
     "location": "Pond", "color": (170, 135, 70), "belly": (230, 205, 140),
     "shape": "normal", "pattern": "plain", "pattern_color": (0, 0, 0)},
    {"id": "goldfish", "name": "Goldfish", "rarity": "Rare", "price": 28, "size": (8, 22),
     "location": "Pond", "color": (245, 140, 40), "belly": (255, 205, 120),
     "shape": "round", "pattern": "plain", "pattern_color": (0, 0, 0),
     "weather": "Rain"},
    {"id": "koi", "name": "Koi", "rarity": "Rare", "price": 38, "size": (40, 85),
     "location": "Pond", "color": (245, 245, 240), "belly": (255, 255, 255),
     "shape": "normal", "pattern": "spots", "pattern_color": (235, 85, 45)},
    {"id": "catfish", "name": "Catfish", "rarity": "Epic", "price": 75, "size": (40, 120),
     "location": "Pond", "color": (100, 95, 85), "belly": (200, 195, 175),
     "shape": "long", "pattern": "plain", "pattern_color": (0, 0, 0), "whiskers": True,
     "time": "night"},
    {"id": "golden_koi", "name": "Golden Koi", "rarity": "Legendary", "price": 260, "size": (60, 100),
     "location": "Pond", "color": (255, 200, 50), "belly": (255, 240, 170),
     "shape": "normal", "pattern": "spots", "pattern_color": (255, 250, 230)},

    # ---------------------------------------------------------------- River
    {"id": "trout", "name": "Trout", "rarity": "Common", "price": 14, "size": (20, 50),
     "location": "River", "color": (120, 110, 70), "belly": (230, 215, 175),
     "shape": "normal", "pattern": "spots", "pattern_color": (60, 45, 30)},
    {"id": "chub", "name": "Chub", "rarity": "Common", "price": 12, "size": (20, 50),
     "location": "River", "color": (110, 120, 110), "belly": (225, 225, 210),
     "shape": "normal", "pattern": "plain", "pattern_color": (0, 0, 0)},
    {"id": "grayling", "name": "Grayling", "rarity": "Common", "price": 15, "size": (25, 50),
     "location": "River", "color": (130, 135, 150), "belly": (220, 220, 230),
     "shape": "normal", "pattern": "spots", "pattern_color": (60, 60, 75)},
    {"id": "rainbow_trout", "name": "Rainbow Trout", "rarity": "Rare", "price": 42, "size": (30, 70),
     "location": "River", "color": (95, 125, 95), "belly": (240, 235, 220),
     "shape": "normal", "pattern": "line", "pattern_color": (235, 110, 140),
     "weather": "Rain"},
    {"id": "pike", "name": "Pike", "rarity": "Rare", "price": 52, "size": (50, 120),
     "location": "River", "color": (85, 120, 60), "belly": (225, 225, 170),
     "shape": "long", "pattern": "spots", "pattern_color": (210, 215, 150)},
    {"id": "salmon", "name": "Salmon", "rarity": "Epic", "price": 115, "size": (50, 110),
     "location": "River", "color": (120, 140, 160), "belly": (250, 175, 150),
     "shape": "normal", "pattern": "spots", "pattern_color": (55, 60, 75)},
    {"id": "sturgeon", "name": "Sturgeon", "rarity": "Legendary", "price": 420, "size": (100, 250),
     "location": "River", "color": (110, 105, 95), "belly": (200, 195, 185),
     "shape": "long", "pattern": "line", "pattern_color": (225, 220, 205), "whiskers": True,
     "time": "night"},

    # ---------------------------------------------------------------- Lake
    {"id": "bass", "name": "Bass", "rarity": "Common", "price": 17, "size": (25, 60),
     "location": "Lake", "color": (90, 130, 70), "belly": (230, 230, 190),
     "shape": "normal", "pattern": "line", "pattern_color": (45, 70, 35)},
    {"id": "crappie", "name": "Crappie", "rarity": "Common", "price": 15, "size": (15, 35),
     "location": "Lake", "color": (150, 160, 140), "belly": (230, 235, 220),
     "shape": "round", "pattern": "spots", "pattern_color": (50, 60, 50)},
    {"id": "walleye", "name": "Walleye", "rarity": "Common", "price": 19, "size": (30, 75),
     "location": "Lake", "color": (175, 155, 80), "belly": (240, 235, 200),
     "shape": "normal", "pattern": "stripes", "pattern_color": (100, 85, 40),
     "time": "night"},
    {"id": "lake_trout", "name": "Lake Trout", "rarity": "Rare", "price": 62, "size": (40, 100),
     "location": "Lake", "color": (80, 95, 105), "belly": (230, 225, 210),
     "shape": "normal", "pattern": "spots", "pattern_color": (215, 220, 210)},
    {"id": "muskie", "name": "Muskie", "rarity": "Rare", "price": 72, "size": (70, 140),
     "location": "Lake", "color": (140, 150, 100), "belly": (230, 230, 200),
     "shape": "long", "pattern": "stripes", "pattern_color": (75, 85, 55)},
    {"id": "eel", "name": "Eel", "rarity": "Epic", "price": 140, "size": (50, 130),
     "location": "Lake", "color": (70, 75, 50), "belly": (200, 190, 120),
     "shape": "eel", "pattern": "plain", "pattern_color": (0, 0, 0),
     "time": "night"},
    {"id": "crystal_pike", "name": "Crystal Pike", "rarity": "Legendary", "price": 560, "size": (90, 160),
     "location": "Lake", "color": (160, 220, 245), "belly": (235, 250, 255),
     "shape": "long", "pattern": "spots", "pattern_color": (255, 255, 255),
     "weather": "Fog"},

    # ---------------------------------------------------------------- Ocean
    {"id": "sardine", "name": "Sardine", "rarity": "Common", "price": 15, "size": (12, 25),
     "location": "Ocean", "color": (70, 105, 150), "belly": (225, 230, 240),
     "shape": "normal", "pattern": "spots", "pattern_color": (40, 60, 95)},
    {"id": "mackerel", "name": "Mackerel", "rarity": "Common", "price": 21, "size": (25, 50),
     "location": "Ocean", "color": (50, 120, 120), "belly": (230, 235, 235),
     "shape": "normal", "pattern": "stripes", "pattern_color": (25, 55, 60)},
    {"id": "sea_bass", "name": "Sea Bass", "rarity": "Common", "price": 25, "size": (30, 80),
     "location": "Ocean", "color": (120, 130, 140), "belly": (225, 228, 232),
     "shape": "normal", "pattern": "plain", "pattern_color": (0, 0, 0)},
    {"id": "mahi_mahi", "name": "Mahi-Mahi", "rarity": "Rare", "price": 88, "size": (60, 150),
     "location": "Ocean", "color": (60, 170, 110), "belly": (245, 220, 70),
     "shape": "normal", "pattern": "spots", "pattern_color": (40, 110, 160),
     "weather": "Rain"},
    {"id": "tuna", "name": "Tuna", "rarity": "Rare", "price": 95, "size": (80, 200),
     "location": "Ocean", "color": (40, 60, 105), "belly": (215, 220, 230),
     "shape": "normal", "pattern": "line", "pattern_color": (240, 210, 70)},
    {"id": "moray_eel", "name": "Moray Eel", "rarity": "Epic", "price": 185, "size": (80, 200),
     "location": "Ocean", "color": (95, 110, 40), "belly": (140, 150, 70),
     "shape": "eel", "pattern": "spots", "pattern_color": (230, 220, 120),
     "time": "night"},
    {"id": "coelacanth", "name": "Coelacanth", "rarity": "Legendary", "price": 820, "size": (120, 200),
     "location": "Ocean", "color": (45, 75, 125), "belly": (85, 115, 160),
     "shape": "normal", "pattern": "spots", "pattern_color": (225, 235, 245),
     "time": "night"},

    # ---------------------------------------------------------------- Swamp
    {"id": "bullhead", "name": "Bullhead", "rarity": "Common", "price": 30, "size": (15, 40),
     "location": "Swamp", "color": (90, 80, 55), "belly": (205, 190, 140),
     "shape": "normal", "pattern": "plain", "pattern_color": (0, 0, 0), "whiskers": True},
    {"id": "bowfin", "name": "Bowfin", "rarity": "Common", "price": 34, "size": (30, 75),
     "location": "Swamp", "color": (95, 110, 70), "belly": (215, 210, 160),
     "shape": "long", "pattern": "spots", "pattern_color": (60, 70, 45)},
    {"id": "mudfish", "name": "Mudfish", "rarity": "Common", "price": 38, "size": (20, 55),
     "location": "Swamp", "color": (120, 100, 70), "belly": (190, 170, 130),
     "shape": "round", "pattern": "stripes", "pattern_color": (80, 65, 45)},
    {"id": "gar", "name": "Spotted Gar", "rarity": "Rare", "price": 140, "size": (50, 110),
     "location": "Swamp", "color": (130, 125, 85), "belly": (225, 220, 185),
     "shape": "long", "pattern": "spots", "pattern_color": (55, 50, 35)},
    {"id": "snakehead", "name": "Snakehead", "rarity": "Rare", "price": 160, "size": (40, 100),
     "location": "Swamp", "color": (70, 85, 60), "belly": (185, 190, 150),
     "shape": "long", "pattern": "stripes", "pattern_color": (40, 50, 35),
     "weather": "Fog"},
    {"id": "lungfish", "name": "Lungfish", "rarity": "Epic", "price": 320, "size": (60, 150),
     "location": "Swamp", "color": (100, 90, 75), "belly": (180, 165, 140),
     "shape": "eel", "pattern": "spots", "pattern_color": (65, 58, 48),
     "time": "night"},
    {"id": "alligator_gar", "name": "Alligator Gar", "rarity": "Legendary", "price": 1350, "size": (150, 280),
     "location": "Swamp", "color": (85, 100, 75), "belly": (210, 205, 170),
     "shape": "long", "pattern": "spots", "pattern_color": (45, 55, 40),
     "weather": "Rain"},

    # ---------------------------------------------------------------- Glacier
    {"id": "arctic_char", "name": "Arctic Char", "rarity": "Common", "price": 52, "size": (30, 70),
     "location": "Glacier", "color": (80, 100, 120), "belly": (245, 150, 110),
     "shape": "normal", "pattern": "spots", "pattern_color": (240, 225, 210)},
    {"id": "ice_cod", "name": "Ice Cod", "rarity": "Common", "price": 56, "size": (25, 60),
     "location": "Glacier", "color": (150, 165, 180), "belly": (235, 240, 245),
     "shape": "normal", "pattern": "plain", "pattern_color": (0, 0, 0), "whiskers": True},
    {"id": "capelin", "name": "Capelin", "rarity": "Common", "price": 48, "size": (12, 25),
     "location": "Glacier", "color": (90, 140, 150), "belly": (230, 240, 240),
     "shape": "normal", "pattern": "line", "pattern_color": (200, 225, 230)},
    {"id": "icefish", "name": "Icefish", "rarity": "Rare", "price": 220, "size": (30, 60),
     "location": "Glacier", "color": (205, 225, 235), "belly": (245, 250, 255),
     "shape": "long", "pattern": "stripes", "pattern_color": (160, 190, 210)},
    {"id": "halibut", "name": "Halibut", "rarity": "Rare", "price": 250, "size": (60, 200),
     "location": "Glacier", "color": (110, 100, 85), "belly": (240, 238, 230),
     "shape": "round", "pattern": "spots", "pattern_color": (75, 68, 58),
     "weather": "Fog"},
    {"id": "wolffish", "name": "Wolffish", "rarity": "Epic", "price": 480, "size": (70, 150),
     "location": "Glacier", "color": (95, 105, 120), "belly": (175, 180, 190),
     "shape": "eel", "pattern": "stripes", "pattern_color": (55, 62, 75),
     "time": "night"},
    {"id": "frost_marlin", "name": "Frost Marlin", "rarity": "Legendary", "price": 2100, "size": (200, 380),
     "location": "Glacier", "color": (120, 180, 230), "belly": (230, 245, 255),
     "shape": "normal", "pattern": "stripes", "pattern_color": (210, 240, 255)},

    # ---------------------------------------------------------------- Volcano
    {"id": "ash_tetra", "name": "Ash Tetra", "rarity": "Common", "price": 82, "size": (10, 22),
     "location": "Volcano", "color": (70, 70, 75), "belly": (180, 175, 170),
     "shape": "round", "pattern": "line", "pattern_color": (240, 120, 50)},
    {"id": "cinder_bass", "name": "Cinder Bass", "rarity": "Common", "price": 90, "size": (30, 70),
     "location": "Volcano", "color": (100, 55, 45), "belly": (220, 160, 120),
     "shape": "normal", "pattern": "spots", "pattern_color": (250, 160, 60)},
    {"id": "obsidian_eel", "name": "Obsidian Eel", "rarity": "Common", "price": 95, "size": (50, 120),
     "location": "Volcano", "color": (30, 28, 35), "belly": (80, 75, 90),
     "shape": "eel", "pattern": "line", "pattern_color": (150, 90, 200)},
    {"id": "magma_snapper", "name": "Magma Snapper", "rarity": "Rare", "price": 330, "size": (40, 90),
     "location": "Volcano", "color": (210, 70, 40), "belly": (255, 190, 90),
     "shape": "normal", "pattern": "stripes", "pattern_color": (120, 30, 20)},
    {"id": "sulfur_puffer", "name": "Sulfur Puffer", "rarity": "Rare", "price": 360, "size": (20, 50),
     "location": "Volcano", "color": (215, 200, 70), "belly": (250, 240, 170),
     "shape": "round", "pattern": "spots", "pattern_color": (140, 120, 30),
     "weather": "Fog"},
    {"id": "lava_ray", "name": "Lava Ray", "rarity": "Epic", "price": 720, "size": (80, 180),
     "location": "Volcano", "color": (150, 40, 30), "belly": (250, 140, 60),
     "shape": "round", "pattern": "spots", "pattern_color": (255, 210, 80),
     "time": "night"},
    {"id": "phoenix_koi", "name": "Phoenix Koi", "rarity": "Legendary", "price": 3200, "size": (80, 140),
     "location": "Volcano", "color": (255, 110, 40), "belly": (255, 220, 120),
     "shape": "normal", "pattern": "spots", "pattern_color": (255, 240, 170),
     "weather": "Rain"},

    # ---------------------------------------------------------------- Mythische Fische
    # Einer pro Ort. Ihre Chance steigt stark mit dem Level der Rute.
    {"id": "moon_koi", "name": "Moon Koi", "rarity": "Mythic", "price": 2500, "size": (70, 120),
     "location": "Pond", "color": (225, 230, 255), "belly": (255, 255, 255),
     "shape": "normal", "pattern": "spots", "pattern_color": (150, 170, 255)},
    {"id": "aurora_trout", "name": "Aurora Trout", "rarity": "Mythic", "price": 4000, "size": (60, 110),
     "location": "River", "color": (90, 200, 170), "belly": (230, 200, 255),
     "shape": "normal", "pattern": "line", "pattern_color": (255, 120, 220)},
    {"id": "glass_sturgeon", "name": "Glass Sturgeon", "rarity": "Mythic", "price": 6000, "size": (180, 320),
     "location": "Lake", "color": (200, 240, 250), "belly": (245, 255, 255),
     "shape": "long", "pattern": "line", "pattern_color": (120, 220, 255), "whiskers": True},
    {"id": "abyssal_angler", "name": "Abyssal Angler", "rarity": "Mythic", "price": 9000, "size": (100, 180),
     "location": "Ocean", "color": (25, 20, 50), "belly": (60, 50, 100),
     "shape": "round", "pattern": "spots", "pattern_color": (90, 255, 230)},
    {"id": "will_o_wisp", "name": "Will-o'-Wisp", "rarity": "Mythic", "price": 14000, "size": (40, 80),
     "location": "Swamp", "color": (160, 255, 190), "belly": (230, 255, 235),
     "shape": "eel", "pattern": "spots", "pattern_color": (250, 255, 160)},
    {"id": "crystal_leviathan", "name": "Crystal Whale", "rarity": "Mythic", "price": 20000, "size": (400, 700),
     "location": "Glacier", "color": (170, 220, 255), "belly": (240, 250, 255),
     "shape": "normal", "pattern": "stripes", "pattern_color": (255, 255, 255)},
    {"id": "sun_dragon", "name": "Sun Dragon", "rarity": "Mythic", "price": 30000, "size": (250, 450),
     "location": "Volcano", "color": (255, 180, 40), "belly": (255, 240, 170),
     "shape": "eel", "pattern": "stripes", "pattern_color": (230, 60, 30), "whiskers": True},

    # ---------------------------------------------------------------- Bossfische
    {"id": "old_whiskers", "name": "Old Whiskers", "rarity": "Legendary", "price": 1200, "size": (150, 220),
     "location": "Pond", "color": (70, 66, 58), "belly": (170, 160, 135),
     "shape": "long", "pattern": "spots", "pattern_color": (45, 42, 36), "whiskers": True,
     "boss": True, "title": "BOSS DEFEATED!"},
    {"id": "river_king", "name": "River King", "rarity": "Legendary", "price": 2000, "size": (120, 180),
     "location": "River", "color": (150, 60, 60), "belly": (250, 210, 170),
     "shape": "normal", "pattern": "line", "pattern_color": (255, 215, 90),
     "boss": True, "title": "BOSS DEFEATED!"},
    {"id": "lake_phantom", "name": "Lake Phantom", "rarity": "Legendary", "price": 3500, "size": (200, 350),
     "location": "Lake", "color": (190, 215, 230), "belly": (240, 248, 255),
     "shape": "eel", "pattern": "spots", "pattern_color": (130, 170, 210),
     "boss": True, "title": "BOSS DEFEATED!"},
    {"id": "leviathan", "name": "Leviathan", "rarity": "Legendary", "price": 6000, "size": (300, 500),
     "location": "Ocean", "color": (30, 40, 80), "belly": (90, 110, 150),
     "shape": "normal", "pattern": "stripes", "pattern_color": (90, 200, 220),
     "boss": True, "title": "BOSS DEFEATED!"},
    {"id": "bog_lord", "name": "Bog Lord", "rarity": "Legendary", "price": 10000, "size": (250, 400),
     "location": "Swamp", "color": (60, 75, 45), "belly": (140, 150, 95),
     "shape": "round", "pattern": "spots", "pattern_color": (150, 190, 80), "whiskers": True,
     "boss": True, "title": "BOSS DEFEATED!"},
    {"id": "frost_titan", "name": "Frost Titan", "rarity": "Legendary", "price": 16000, "size": (350, 550),
     "location": "Glacier", "color": (200, 225, 240), "belly": (250, 252, 255),
     "shape": "long", "pattern": "line", "pattern_color": (90, 150, 210),
     "boss": True, "title": "BOSS DEFEATED!"},
    {"id": "magma_wyrm", "name": "Magma Wyrm", "rarity": "Legendary", "price": 25000, "size": (400, 650),
     "location": "Volcano", "color": (60, 25, 25), "belly": (230, 90, 40),
     "shape": "eel", "pattern": "stripes", "pattern_color": (255, 150, 40),
     "boss": True, "title": "BOSS DEFEATED!"},
]

# Schneller Zugriff über die id, z. B. FISH_BY_ID["trout"]
FISH_BY_ID = {fish["id"]: fish for fish in FISH}
