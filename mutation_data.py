"""
Mutierte Fische: seltene Farbvarianten, die deutlich mehr wert sind.

Alles hier sind reine Daten – zum Anpassen einfach Werte ändern.
Beim Fang wird pro Anbiss höchstens eine Mutation ausgewürfelt (in der
Reihenfolge dieser Liste). Die Chancen addieren sich also nicht gegenseitig.
"""

# =============================================================================
# Mutationen
# =============================================================================
# Felder:
#   id          – eindeutiger Schlüssel (wird im Spielstand gespeichert)
#   name        – Anzeigename (Englisch), steht vor dem Fischnamen: „Golden Carp“
#   title       – großer Text beim Fang
#   chance      – Wahrscheinlichkeit pro Fang (0.02 = 2 %)
#   value       – Faktor auf den Verkaufswert
#   time        – (optional) "night": kann nur nachts auftreten
#   color       – Anzeigefarbe (Texte, Effekte, Fishdex)
#   body        – neue Rückenfarbe des Fisches
#   belly       – neue Bauchfarbe
#   pattern     – neue Farbe des Musters
#   eye         – (optional) Farbe der Pupille (Standard: fast schwarz)
MUTATIONS = [
    {"id": "glowing", "name": "Glowing", "title": "GLOWING!", "chance": 0.01, "value": 8,
     "time": "night", "color": (120, 255, 210),
     "body": (70, 230, 190), "belly": (190, 255, 235), "pattern": (230, 255, 140)},
    {"id": "golden", "name": "Golden", "title": "GOLDEN!", "chance": 0.02, "value": 5,
     "color": (255, 210, 60),
     "body": (240, 185, 40), "belly": (255, 230, 120), "pattern": (200, 140, 20)},
    {"id": "albino", "name": "Albino", "title": "ALBINO!", "chance": 0.03, "value": 3,
     "color": (245, 225, 230),
     "body": (245, 240, 238), "belly": (255, 252, 250), "pattern": (240, 215, 215),
     "eye": (215, 30, 45)},
]

# Können auch Bossfische mutiert sein?
BOSS_MUTATIONS = True

# Mutierte Fische kämpfen etwas härter. Die Werte der Seltenheit (siehe RARITIES in
# fish_data.py) werden mit diesen Faktoren multipliziert.
MUTATION_DIFFICULTY = {
    "stiffness": 1.15,
    "max_speed": 1.12,
    "dart_chance": 1.3,
    "drain": 1.12,
    "fill": 0.9,
}

# Schneller Zugriff über die id, z. B. MUTATION_BY_ID["golden"]
MUTATION_BY_ID = {m["id"]: m for m in MUTATIONS}
