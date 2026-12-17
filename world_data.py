"""
Spieldaten der Welt: Orte, Tageszeiten und Wetter.
"""

# =============================================================================
# Orte
# =============================================================================
# Felder:
#   name        – Anzeigename (muss zu "location" in fish_data.FISH passen)
#   price       – Preis zum Freischalten in $ (0 = von Anfang an offen)
#   level       – benötigtes Angler-Level zum Freischalten
#   description – kurzer Text auf der Karte
#   sky         – (oben, unten) Himmelsfarben am Mittag
#   water       – 5 Wasserfarben von der Oberfläche bis in die Tiefe
#   surface     – Farbe der hellen Wasserlinie
#   hills       – Hügelreihen von hinten nach vorne:
#                 (Grundhöhe, Amplitude 1, Amplitude 2, Frequenz 1, Frequenz 2, Phase, Farbe)
#   mountains   – Farbe ferner Berge oder None
#   decor       – Deko: "lilypads", "rocks", "pines", "boat", "swamp", "ice" oder "volcano"
#   wave_scale  – Faktor für die Wellenhöhe (Meer = höhere Wellen)
#   flow        – Strömung: Faktor für das Tempo von Wellen und Glitzern (Fluss)
LOCATIONS = [
    {
        "name": "Pond", "price": 0, "level": 1,
        "description": "A quiet pond with lily pads. Perfect for beginners.",
        "sky": ((110, 175, 225), (220, 238, 240)),
        "water": [(92, 170, 168), (76, 152, 152), (62, 134, 138), (50, 116, 124), (40, 98, 108)],
        "surface": (185, 228, 215),
        "hills": [(70, 30, 12, 0.004, 0.013, 0.5, (140, 182, 170)),
                  (34, 18, 8, 0.007, 0.021, 2.0, (98, 150, 112))],
        "mountains": None, "decor": "lilypads", "wave_scale": 0.7, "flow": 1.0,
    },
    {
        "name": "River", "price": 2000, "level": 5,
        "description": "A lively river with strong currents and smooth rocks.",
        "sky": ((100, 170, 232), (210, 236, 248)),
        "water": [(104, 178, 198), (86, 160, 186), (70, 142, 172), (56, 124, 156), (44, 106, 140)],
        "surface": (210, 240, 248),
        "hills": [(95, 40, 15, 0.005, 0.017, 1.2, (150, 178, 150)),
                  (50, 26, 10, 0.009, 0.025, 3.1, (104, 148, 90))],
        "mountains": None, "decor": "rocks", "wave_scale": 1.0, "flow": 3.0,
    },
    {
        "name": "Lake", "price": 8000, "level": 12,
        "description": "A deep mountain lake surrounded by pine forests.",
        "sky": ((90, 150, 215), (200, 225, 245)),
        "water": [(80, 150, 205), (64, 130, 190), (50, 112, 172), (40, 94, 152), (30, 78, 132)],
        "surface": (190, 225, 250),
        "hills": [(40, 16, 8, 0.006, 0.02, 0.8, (70, 112, 92))],
        "mountains": (120, 135, 160), "decor": "pines", "wave_scale": 0.9, "flow": 1.0,
    },
    {
        "name": "Ocean", "price": 30000, "level": 20,
        "description": "The open sea. Big waves, big fish, big money.",
        "sky": ((80, 165, 235), (205, 238, 252)),
        "water": [(70, 170, 210), (50, 140, 195), (36, 112, 175), (26, 88, 150), (18, 66, 122)],
        "surface": (225, 245, 255),
        "hills": [],
        "mountains": None, "decor": "boat", "wave_scale": 1.6, "flow": 1.4,
    },
    {
        "name": "Swamp", "price": 80000, "level": 30,
        "description": "A misty swamp full of old cypress trees. Strange things live in the mud.",
        "sky": ((120, 160, 150), (215, 225, 195)),
        "water": [(88, 112, 72), (74, 96, 60), (62, 82, 52), (52, 68, 44), (42, 56, 36)],
        "surface": (160, 185, 130),
        "hills": [(55, 18, 10, 0.005, 0.016, 2.4, (92, 120, 84)),
                  (26, 12, 6, 0.008, 0.023, 0.7, (70, 98, 62))],
        "mountains": None, "decor": "swamp", "wave_scale": 0.5, "flow": 0.6,
    },
    {
        "name": "Glacier", "price": 200000, "level": 42,
        "description": "Icy water between glaciers. Bring a warm hat.",
        "sky": ((130, 180, 230), (225, 240, 252)),
        "water": [(110, 170, 200), (88, 148, 186), (70, 126, 170), (54, 104, 150), (40, 84, 130)],
        "surface": (230, 248, 255),
        "hills": [(60, 24, 10, 0.004, 0.015, 1.7, (225, 236, 245))],
        "mountains": (175, 195, 215), "decor": "ice", "wave_scale": 0.8, "flow": 0.8,
    },
    {
        "name": "Volcano", "price": 500000, "level": 55,
        "description": "A hot lagoon at the foot of an active volcano. Only for true masters.",
        "sky": ((150, 110, 120), (250, 180, 120)),
        "water": [(60, 110, 120), (48, 92, 104), (38, 76, 90), (30, 60, 76), (22, 46, 62)],
        "surface": (200, 220, 215),
        "hills": [(30, 14, 8, 0.006, 0.02, 1.1, (62, 50, 50))],
        "mountains": None, "decor": "volcano", "wave_scale": 1.1, "flow": 1.2,
    },
]

LOCATION_BY_NAME = {loc["name"]: loc for loc in LOCATIONS}

# =============================================================================
# Tageszeit
# =============================================================================
DAY_LENGTH = 480        # Echtzeit-Sekunden für einen ganzen Tag (24 Spielstunden)
START_HOUR = 8.0        # Uhrzeit beim allerersten Spielstart
NIGHT_START = 20.5      # ab dieser Uhrzeit gilt es als Nacht (für Nacht-Fische)
NIGHT_END = 5.5         # bis zu dieser Uhrzeit

# Himmels- und Lichtfarben über den Tag. Dazwischen wird fließend überblendet.
# (Uhrzeit, Himmel oben, Himmel unten, Licht)
# „Licht“ färbt Wasser, Landschaft und Figur ein: (255, 255, 255) = unverändert.
SKY_KEYFRAMES = [
    (0.0, (8, 12, 34), (26, 34, 70), (88, 100, 160)),
    (4.5, (12, 16, 42), (34, 40, 80), (92, 104, 160)),
    (6.0, (70, 90, 160), (250, 160, 120), (220, 180, 180)),
    (8.0, (105, 165, 225), (240, 220, 190), (250, 245, 235)),
    (12.0, (96, 165, 228), (214, 236, 245), (255, 255, 255)),
    (17.0, (100, 160, 220), (240, 220, 190), (255, 245, 230)),
    (19.0, (80, 90, 160), (252, 150, 90), (250, 190, 160)),
    (20.5, (30, 34, 80), (90, 70, 120), (140, 130, 180)),
    (22.0, (10, 14, 38), (30, 38, 76), (90, 102, 160)),
    (24.0, (8, 12, 34), (26, 34, 70), (88, 100, 160)),
]

# =============================================================================
# Wetter
# =============================================================================
# Name -> Wahrscheinlichkeit beim Wetterwechsel
WEATHER_CHANCES = {"Sunny": 0.55, "Rain": 0.25, "Fog": 0.20}
WEATHER_MIN_DURATION = 90    # Sekunden, die ein Wetter mindestens anhält
WEATHER_MAX_DURATION = 180   # ... und höchstens
WEATHER_FADE_TIME = 4.0      # Sekunden für das Ein- bzw. Ausblenden
RAIN_DROPS = 260             # Anzahl Regentropfen bei vollem Regen
