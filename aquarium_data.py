"""
Das Aquarium: Tanks (Anzahl der Plätze), Dekoration und das Eintrittsgeld der Besucher.

Alles hier sind reine Daten – zum Anpassen einfach Werte ändern.
"""

# =============================================================================
# Tanks
# =============================================================================
# Bestimmen, wie viele Fische ins Aquarium passen. Es zählt immer der größte gekaufte.
# Felder: id, name, price, level (Angler-Level), capacity (Plätze), color, description
TANKS = [
    {"id": "fishbowl", "name": "Fishbowl", "price": 0, "level": 1, "capacity": 3,
     "color": (150, 200, 230), "description": "A round glass bowl. Cozy, but small."},
    {"id": "small_tank", "name": "Small Tank", "price": 2500, "level": 5, "capacity": 6,
     "color": (110, 180, 220), "description": "A proper tank with a filter and a little lamp."},
    {"id": "big_tank", "name": "Big Tank", "price": 12000, "level": 12, "capacity": 10,
     "color": (80, 160, 210), "description": "Room for a whole school of fish."},
    {"id": "reef_tank", "name": "Reef Tank", "price": 50000, "level": 22, "capacity": 16,
     "color": (60, 190, 190), "description": "Warm water and bright lights. Visitors love it."},
    {"id": "public_aquarium", "name": "Public Aquarium", "price": 180000, "level": 35, "capacity": 24,
     "color": (70, 120, 200), "description": "A huge glass wall. School classes come by bus."},
    {"id": "ocean_dome", "name": "Ocean Dome", "price": 600000, "level": 50, "capacity": 32,
     "color": (40, 90, 170), "description": "A giant glass dome. The most famous aquarium in the land."},
]

# =============================================================================
# Dekoration
# =============================================================================
# Jede Dekoration kann einmal gekauft werden und steht dann fest im Aquarium.
# Felder:
#   id, name, price, level (Angler-Level), description
#   bonus  – zusätzliches Eintrittsgeld (0.05 = +5 %), alle Boni werden addiert
#   kind   – wie sie gezeichnet wird (siehe aquarium_art.py)
#   x      – Position am Boden des Aquariums (0 = links, 1 = rechts)
#   color  – Grundfarbe
DECORATIONS = [
    {"id": "seagrass", "name": "Seagrass", "price": 300, "level": 1, "bonus": 0.05,
     "kind": "seagrass", "x": 0.08, "color": (80, 170, 90),
     "description": "Soft green grass that sways in the current."},
    {"id": "pebbles", "name": "Colorful Pebbles", "price": 600, "level": 2, "bonus": 0.05,
     "kind": "pebbles", "x": 0.42, "color": (200, 150, 110),
     "description": "A handful of smooth, colorful stones."},
    {"id": "kelp", "name": "Tall Kelp", "price": 1500, "level": 6, "bonus": 0.08,
     "kind": "kelp", "x": 0.92, "color": (110, 150, 60),
     "description": "Long kelp leaves that reach for the surface."},
    {"id": "rock", "name": "Big Rock", "price": 3500, "level": 10, "bonus": 0.08,
     "kind": "rock", "x": 0.22, "color": (120, 120, 130),
     "description": "A mossy rock with a cave for shy fish."},
    {"id": "coral", "name": "Pink Coral", "price": 9000, "level": 18, "bonus": 0.12,
     "kind": "coral", "x": 0.75, "color": (240, 120, 160),
     "description": "Bright coral branches. A real eye-catcher."},
    {"id": "chest", "name": "Treasure Chest", "price": 25000, "level": 25, "bonus": 0.20,
     "kind": "chest", "x": 0.58, "color": (240, 195, 70),
     "description": "Its lid pops open now and then and lets out a stream of bubbles."},
]

# =============================================================================
# Besucher und Eintritt
# =============================================================================
VISIT_INTERVAL = 120.0   # alle x Sekunden (Spielzeit im Spiel, nicht in Menüs) zahlen Besucher Eintritt

# Eintritt pro ausgestelltem Fisch: fester Betrag je Seltenheit ...
VISIT_RARITY = {"Common": 2, "Rare": 6, "Epic": 15, "Legendary": 40, "Mythic": 120}
VISIT_BOSS = 60          # ... (Bossfische zählen extra) ...
VISIT_VALUE_SHARE = 0.04  # ... plus dieser Anteil vom Verkaufswert (mutierte Fische sind also viel wert)

# Wie schnell die Fische im Aquarium schwimmen (Pixel pro Sekunde, je Seltenheit etwas flotter)
SWIM_SPEED = {"Common": 38, "Rare": 46, "Epic": 54, "Legendary": 60, "Mythic": 66}

# Schneller Zugriff über die id
TANK_BY_ID = {tank["id"]: tank for tank in TANKS}
DECORATION_BY_ID = {decoration["id"]: decoration for decoration in DECORATIONS}
