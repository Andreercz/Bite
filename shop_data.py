"""
Spieldaten für den Laden: Angelruten und Köder.
"""

# =============================================================================
# Angelruten
# =============================================================================
# Felder:
#   id           – eindeutiger Schlüssel (für den Spielstand)
#   name         – Anzeigename
#   price        – Kaufpreis in $ (0 = Startausrüstung)
#   level        – benötigtes Angler-Level, ab dem man sie kaufen kann
#   zone_size    – Höhe des grünen Bereichs im Fang-Minispiel (Pixel)
#   rarity_bonus – Multiplikator auf die Anbeiß-Chance je Seltenheit
#   color        – Farbe der Rute (wird auch an der Spielfigur gezeichnet)
#   description  – kurzer Text im Laden
RODS = [
    {"id": "bamboo", "name": "Bamboo Rod", "price": 0, "level": 1, "zone_size": 110,
     "rarity_bonus": {},
     "color": (150, 120, 60),
     "description": "A trusty old rod. It gets the job done."},
    {"id": "fiberglass", "name": "Fiberglass Rod", "price": 800, "level": 3, "zone_size": 125,
     "rarity_bonus": {"Rare": 1.2, "Epic": 1.1},
     "color": (60, 110, 170),
     "description": "Light and flexible. A bigger catch bar and slightly better luck."},
    {"id": "carbon", "name": "Carbon Rod", "price": 4000, "level": 10, "zone_size": 140,
     "rarity_bonus": {"Rare": 1.4, "Epic": 1.3, "Legendary": 1.2},
     "color": (45, 45, 50),
     "description": "Stiff and strong. Rare fish seem to like it."},
    {"id": "pro", "name": "Pro Angler Rod", "price": 15000, "level": 18, "zone_size": 155,
     "rarity_bonus": {"Rare": 1.6, "Epic": 1.6, "Legendary": 1.5},
     "color": (170, 40, 40),
     "description": "Used by tournament champions."},
    {"id": "legend", "name": "Legend Rod", "price": 60000, "level": 32, "zone_size": 170,
     "rarity_bonus": {"Rare": 1.8, "Epic": 2.0, "Legendary": 2.0, "Mythic": 1.5},
     "color": (230, 180, 50),
     "description": "Forged for anglers who chase the impossible."},
    {"id": "mythic", "name": "Mythic Rod", "price": 300000, "level": 50, "zone_size": 185,
     "rarity_bonus": {"Rare": 2.0, "Epic": 2.4, "Legendary": 2.5, "Mythic": 2.0},
     "color": (255, 95, 205),
     "description": "Woven from starlight. Even mythic fish can't escape it."},
]

# =============================================================================
# Ruten-Level
# =============================================================================
# Jede Rute sammelt eigene Erfahrung (XP) mit jedem Fang und steigt bis Level 100.
# Höhere Level verbessern die Chancen auf sehr seltene Fische.
ROD_MAX_LEVEL = 100

# XP für einen Fang je Seltenheit (Bosse bekommen BOSS_XP)
CATCH_XP = {"Common": 8, "Rare": 20, "Epic": 50, "Legendary": 120, "Mythic": 400}
BOSS_XP = 300

# XP für den Schritt von Level n auf n + 1: XP_BASE + XP_PER_LEVEL * n
# (Level 1 -> 2 braucht 26 XP, Level 99 -> 100 braucht 614 XP)
XP_BASE = 20
XP_PER_LEVEL = 6

# Bonus pro Level oberhalb von Level 1, als Multiplikator auf die Anbeiß-Chance:
# Faktor = 1 + Wert * (Level - 1). Bei Level 100 also z. B. Mythic x10.
ROD_LEVEL_BONUS = {"Epic": 0.005, "Legendary": 0.012, "Mythic": 0.09}
# Alle x Level wird der grüne Bereich im Minispiel um 1 Pixel größer
ZONE_PER_LEVELS = 5

# =============================================================================
# Köder
# =============================================================================
# Felder:
#   id          – eindeutiger Schlüssel
#   name        – Anzeigename
#   price       – Preis für eine Packung in $
#   level       – benötigtes Angler-Level
#   amount      – Anzahl Köder pro Packung (ein Köder wird pro Anbiss verbraucht)
#   targets     – {Fisch-id: Multiplikator auf die Anbeiß-Chance}
#   color       – Farbe des Symbols im Laden
#   icon        – Form des Symbols: "worm", "dough", "minnow", "blob", "squid", "lure",
#                 "cricket", "krill" oder "pearl"
#   description – kurzer Text im Laden
BAITS = [
    {"id": "worms", "name": "Worms", "price": 15, "level": 1, "amount": 5,
     "targets": {"bluegill": 2.5, "perch": 2.5, "trout": 2.5, "bass": 2.0, "crappie": 2.0},
     "color": (210, 120, 120), "icon": "worm",
     "description": "Wriggly classics. Small fish can't resist them."},
    {"id": "dough", "name": "Bread Dough", "price": 20, "level": 1, "amount": 5,
     "targets": {"carp": 2.5, "goldfish": 2.5, "koi": 2.5, "chub": 2.5, "golden_koi": 2.5},
     "color": (235, 215, 160), "icon": "dough",
     "description": "Soft and sweet. Carp and koi love it."},
    {"id": "minnows", "name": "Minnows", "price": 60, "level": 8, "amount": 5,
     "targets": {"pike": 3.0, "muskie": 3.0, "walleye": 2.5, "salmon": 2.0, "crystal_pike": 1.5},
     "color": (170, 190, 200), "icon": "minnow",
     "description": "Live bait for hungry predators."},
    {"id": "stink", "name": "Stink Bait", "price": 70, "level": 10, "amount": 5,
     "targets": {"catfish": 4.0, "eel": 3.0, "sturgeon": 2.0},
     "color": (130, 110, 70), "icon": "blob",
     "description": "Smells awful. Bottom feeders follow their nose."},
    {"id": "squid", "name": "Squid", "price": 120, "level": 18, "amount": 5,
     "targets": {"tuna": 3.0, "mahi_mahi": 3.0, "moray_eel": 2.5, "sea_bass": 2.0, "coelacanth": 1.5},
     "color": (235, 170, 190), "icon": "squid",
     "description": "Fresh from the sea. Big ocean fish bite on it."},
    {"id": "crickets", "name": "Crickets", "price": 250, "level": 28, "amount": 5,
     "targets": {"bullhead": 2.5, "bowfin": 2.5, "mudfish": 2.5, "gar": 2.5, "snakehead": 2.5,
                 "lungfish": 2.0},
     "color": (120, 100, 50), "icon": "cricket",
     "description": "Chirping snacks for the creatures of the swamp."},
    {"id": "krill", "name": "Krill", "price": 500, "level": 40, "amount": 5,
     "targets": {"arctic_char": 2.5, "ice_cod": 2.5, "capelin": 2.5, "icefish": 3.0, "halibut": 3.0,
                 "wolffish": 2.0},
     "color": (250, 140, 120), "icon": "krill",
     "description": "Tiny shrimp from icy waters. Cold-water fish go crazy for it."},
    {"id": "fire_shrimp", "name": "Fire Shrimp", "price": 800, "level": 52, "amount": 5,
     "targets": {"ash_tetra": 2.5, "cinder_bass": 2.5, "obsidian_eel": 2.5, "magma_snapper": 3.0,
                 "sulfur_puffer": 3.0, "lava_ray": 2.0},
     "color": (240, 90, 40), "icon": "krill",
     "description": "Glowing hot shrimp. Only fish from the volcano can stand the heat."},
    {"id": "golden_lure", "name": "Golden Lure", "price": 1500, "level": 25, "amount": 3,
     "targets": {"golden_koi": 3.0, "sturgeon": 3.0, "crystal_pike": 3.0, "coelacanth": 3.0,
                 "alligator_gar": 3.0, "frost_marlin": 3.0, "phoenix_koi": 3.0,
                 "old_whiskers": 3.0, "river_king": 3.0, "lake_phantom": 3.0, "leviathan": 3.0,
                 "bog_lord": 3.0, "frost_titan": 3.0, "magma_wyrm": 3.0},
     "color": (255, 200, 60), "icon": "lure",
     "description": "Shiny and mysterious. Legends and bosses are drawn to its glow."},
    {"id": "star_pearl", "name": "Star Pearl", "price": 10000, "level": 45, "amount": 3,
     "targets": {"moon_koi": 3.0, "aurora_trout": 3.0, "glass_sturgeon": 3.0, "abyssal_angler": 3.0,
                 "will_o_wisp": 3.0, "crystal_leviathan": 3.0, "sun_dragon": 3.0},
     "color": (255, 150, 230), "icon": "pearl",
     "description": "A pearl that fell from the night sky. Mythic fish can sense it."},
]

# =============================================================================
# Rucksäcke
# =============================================================================
# Bestimmen, wie viele Fische man tragen kann. Es zählt immer der größte gekaufte.
# Felder: id, name, price, level (Angler-Level), capacity (Anzahl Fische), color, description
BAGS = [
    {"id": "pouch", "name": "Fishing Pouch", "price": 0, "level": 1, "capacity": 20,
     "color": (150, 120, 80), "description": "A small pouch. Room for a handful of fish."},
    {"id": "basket", "name": "Wicker Basket", "price": 1000, "level": 4, "capacity": 35,
     "color": (196, 160, 96), "description": "A sturdy woven basket."},
    {"id": "backpack", "name": "Backpack", "price": 6000, "level": 12, "capacity": 50,
     "color": (80, 130, 90), "description": "Lots of pockets for lots of fish."},
    {"id": "big_backpack", "name": "Big Backpack", "price": 25000, "level": 22, "capacity": 75,
     "color": (70, 100, 160), "description": "Heavy, but you won't have to walk to the market as often."},
    {"id": "expedition", "name": "Expedition Pack", "price": 90000, "level": 35, "capacity": 110,
     "color": (170, 80, 60), "description": "Made for long trips into the wild."},
    {"id": "cargo", "name": "Cargo Bag", "price": 300000, "level": 50, "capacity": 160,
     "color": (60, 60, 70), "description": "Basically a small boat you carry on your back."},
]

# =============================================================================
# Angler-Level (Spieler)
# =============================================================================
# Jeder Fang gibt dem Spieler dieselben XP wie der Rute (CATCH_XP), der Schwarzmarkt extra XP.
# Mit dem Angler-Level werden Ruten, Rucksäcke, Köder und Orte freigeschaltet (Feld "level").
ANGLER_MAX_LEVEL = 100
# XP von Level n auf n + 1: ANGLER_XP_BASE + ANGLER_XP_PER_LEVEL * n  (Level 20 ≈ 15.600 XP insgesamt)
ANGLER_XP_BASE = 20
ANGLER_XP_PER_LEVEL = 80

ROD_BY_ID = {rod["id"]: rod for rod in RODS}
BAG_BY_ID = {bag["id"]: bag for bag in BAGS}
BAIT_BY_ID = {bait["id"]: bait for bait in BAITS}
