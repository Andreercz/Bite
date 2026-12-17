"""
Spieldaten für die Duelle: Herausforderer, die ab und zu über den Steg kommen und
um die Größe des Fisches wetten. Der Herausforderer fängt zuerst einen Fisch – der
Spieler muss innerhalb von DUEL_CATCHES Fängen einen größeren fangen (in cm).
Gewinn: der doppelte Einsatz.

Felder eines Herausforderers:
  id, name   – Schlüssel und Anzeigename
  hair       – Haarfarbe;  hat – Hutfarbe oder None (dann sieht man die Haare)
  shirt, pants, skin – Farben der Figur;  eyes – (optional) Augenfarbe
  height     – Körpergröße (1.0 = so groß wie der Spieler)
  skill      – wie viele Fische er „fängt“, bevor er den größten davon zeigt (höher = schwerer)
  big_fish   – Faktor auf die Chance für Epic- und Legendary-Fische (große Arten)
  any_time   – (optional) True: fängt auch Fische, die gerade nur nachts / bei anderem Wetter beißen
  boss_chance – (optional) Chance pro gefangenem Fisch, dass es der Boss des Ortes ist
  size_mode  – (optional) häufigste Größe seiner Fische, 0 = klein … 1 = riesig (Standard wie beim Spieler)
  stake      – Faktor auf den Einsatz
  min_stake  – (optional) Mindesteinsatz in $
  rival      – True: einer der zwei sehr seltenen, sehr schweren Angelchampions (besiegt = Orden)
  mount      – (optional) "raptor": reitet auf einem Raptor
  rod_shoulder – (optional) True: trägt die Angel lässig auf der Schulter
  companions – (optional) Figuren, die hinter ihm herlaufen (gleiche Felder wie oben, dazu bikini / long_hair)
  intro / win / lose – Sprüche (win = er gewinnt, lose = er verliert)
"""

# Die zwei Begleiterinnen von Angelchampion Andre
BLONDE = {"hair": (245, 215, 110), "hat": None, "shirt": (240, 196, 160), "pants": (240, 196, 160),
          "skin": (240, 196, 160), "shoes": (235, 80, 140), "height": 0.92, "bikini": (230, 60, 120),
          "long_hair": True}
BRUNETTE = {"hair": (100, 62, 36), "hat": None, "shirt": (222, 176, 138), "pants": (222, 176, 138),
            "skin": (222, 176, 138), "shoes": (40, 160, 200), "height": 0.9, "bikini": (40, 170, 210),
            "long_hair": True}

CHALLENGERS = [
    {"id": "tom", "name": "Tom", "hair": (70, 46, 30), "hat": (60, 110, 170), "shirt": (60, 110, 170),
     "pants": (70, 70, 80), "skin": (240, 200, 165), "height": 0.97, "skill": 4, "big_fish": 1.0, "stake": 0.8,
     "intro": "Hey! Bet I can catch a bigger one than you.",
     "win": "Ha! Better luck next time.", "lose": "Wow, nice fish! You got me."},
    {"id": "lisa", "name": "Lisa", "hair": (150, 60, 40), "hat": None, "shirt": (200, 90, 140),
     "pants": (60, 70, 110), "skin": (245, 210, 180), "height": 0.93, "skill": 5, "big_fish": 1.0, "stake": 1.0,
     "intro": "Fancy a little contest? Biggest fish wins.",
     "win": "Mine's bigger. Pay up!", "lose": "Okay, okay... that one's huge."},
    {"id": "mike", "name": "Big Mike", "hair": (40, 30, 25), "hat": (150, 40, 40), "shirt": (90, 90, 95),
     "pants": (50, 60, 80), "skin": (200, 150, 110), "height": 1.05, "skill": 5, "big_fish": 1.6, "stake": 1.3,
     "intro": "They call me Big Mike. Guess why.",
     "win": "Told ya. Big Mike, big fish.", "lose": "Huh. Didn't see that coming."},
    {"id": "joe", "name": "Grandpa Joe", "hair": (225, 225, 220), "hat": (120, 100, 70), "shirt": (110, 130, 90),
     "pants": (90, 80, 70), "skin": (235, 195, 160), "height": 0.92, "skill": 8, "big_fish": 1.3, "stake": 1.1,
     "intro": "Back in my day we caught fish THIS big. Wanna see?",
     "win": "Experience wins, kiddo.", "lose": "Well I'll be! You're a natural."},
    {"id": "sara", "name": "Sara", "hair": (30, 25, 25), "hat": (240, 200, 70), "shirt": (60, 150, 130),
     "pants": (70, 60, 90), "skin": (190, 140, 105), "height": 0.95, "skill": 8, "big_fish": 1.0, "stake": 1.2,
     "intro": "I've been watching you. Let's see what you've got.",
     "win": "Not today!", "lose": "Respect. That was a good catch."},
    {"id": "kevin", "name": "Kevin", "hair": (200, 150, 70), "hat": None, "shirt": (230, 120, 40),
     "pants": (50, 50, 60), "skin": (245, 205, 175), "height": 1.0, "skill": 3, "big_fish": 0.8, "stake": 0.6,
     "intro": "Uh, hi. Wanna... duel? I'm new at this.",
     "win": "I won?! No way!", "lose": "Yeah, I figured."},

    # --- Die zwei Angelchampions: sehr selten, sehr schwer, sehr teuer -----------------
    {"id": "andre", "name": "Angelchampion Andre", "hair": (24, 22, 26), "hat": None, "shirt": (35, 35, 45),
     "pants": (30, 40, 70), "skin": (236, 200, 152), "height": 1.04, "skill": 20, "big_fish": 12.0, "stake": 25.0,
     "min_stake": 10000, "rival": True, "rod_shoulder": True, "companions": [BLONDE, BRUNETTE],
     "size_mode": 0.75, "any_time": True, "boss_chance": 0.03,
     "intro": "So you're the one everyone talks about. Let's settle this.",
     "win": "As expected. Come back when you're ready.", "lose": "...Impossible. You actually beat me."},
    {"id": "nico", "name": "Angelchampion Nico", "hair": (245, 215, 120), "hat": None, "shirt": (240, 240, 245),
     "pants": (40, 45, 60), "skin": (248, 216, 194), "eyes": (60, 120, 200), "height": 1.13, "skill": 22,
     "big_fish": 12.0, "stake": 25.0,
     "min_stake": 10000, "rival": True, "mount": "raptor",
     "size_mode": 0.75, "any_time": True, "boss_chance": 0.03,
     "intro": "I've never lost a duel. Want to be the first to try and fail?",
     "win": "Still undefeated.", "lose": "No way... you're the real deal."},
]

CHALLENGER_BY_ID = {c["id"]: c for c in CHALLENGERS}

RIVAL_CHANCE = 0.04          # Chance, dass statt eines normalen Herausforderers ein Angelchampion kommt
SPAWN_TIME = (120, 300)      # Sekunden Spielzeit bis zum nächsten Herausforderer (min, max)
WAIT_TIME = 70               # so lange wartet ein Herausforderer auf eine Antwort
DUEL_CATCHES = 3             # so viele Fänge hat der Spieler, um einen größeren Fisch zu fangen
WIN_FACTOR = 2               # Gewinn = Einsatz * WIN_FACTOR

# Grundeinsatz je Ort (wird zufällig zwischen 50 % und 150 % gewählt und mit "stake" multipliziert)
STAKE_BY_LOCATION = {"Pond": 40, "River": 120, "Lake": 300, "Ocean": 800,
                     "Swamp": 2000, "Glacier": 5000, "Volcano": 12000}
