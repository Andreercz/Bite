"""
Zentrale Einstellungen und Konstanten für „Bite!“.

Hier liegen Bildschirmgröße, Layout-Werte der Szene und alle Farben,
damit man das Aussehen des Spiels an einer Stelle anpassen kann.
"""

# --- Fenster -----------------------------------------------------------------
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Bite!"

# Größter erlaubter Zeitschritt pro Frame (Sekunden). Verhindert große Sprünge,
# z. B. wenn das Fenster verschoben wird und das Spiel kurz hängt.
MAX_DT = 0.05

# --- Schriften -----------------------------------------------------------------
# Mehrere Namen, Pygame nimmt die erste vorhandene Systemschrift.
FONT_NAME = "segoeui,verdana,arial"
LOGO_FONT_NAME = "arialblack,impact,verdana,arial"

# --- Layout der Szene ----------------------------------------------------------
WATER_LEVEL = 440          # y-Koordinate der Wasseroberfläche
PIER_TOP = 400             # Oberkante der Stegplanken
PIER_LENGTH = 370          # Länge des Stegs vom linken Rand aus
PIER_THICKNESS = 18        # Dicke der Planken
PLAYER_X = 290             # x-Position der Spielfigur (Mitte der Füße)

ROD_LENGTH = 180           # Länge der Angelrute ab der Hand
ROD_REST_ANGLE = 52        # Ruhewinkel der Rute in Grad über der Horizontalen
ROD_CHARGE_ANGLE = 105     # Rute beim Ausholen (nach hinten gezogen)
ROD_CAST_ANGLE = 22        # Rute direkt nach dem Wurf (nach vorne geschnellt)

START_LOCATION = "Pond"    # Ort, an dem das Spiel beginnt
START_MONEY = 25           # Startguthaben in $
AUTOSAVE_INTERVAL = 30.0   # Alle x Sekunden (Fänge, Reisen und Käufe werden zusätzlich sofort gespeichert)
TRAVEL_FADE_TIME = 0.45    # Dauer des Aus- bzw. Einblendens beim Reisen (Sekunden)
STATE_FADE_TIME = 0.3      # Überblendung zwischen Hauptmenü und Spiel (Sekunden)

# --- Energie und Lagerfeuer -------------------------------------------------------
ENERGY_MAX = 100           # maximale Energie bei Angler-Level 1 ...
ENERGY_PER_LEVEL = 2       # ... und so viel mehr pro weiterem Angler-Level
CAST_ENERGY = 5            # Energie pro Wurf
ENERGY_REGEN_TIME = 8.0    # Sekunden, bis von selbst 1 Energie zurückkommt (Notreserve)
# Energie beim Braten eines Fisches je Seltenheit (Bosse: BOSS_COOK_ENERGY)
COOK_ENERGY = {"Common": 8, "Rare": 20, "Epic": 40, "Legendary": 70, "Mythic": 100}
BOSS_COOK_ENERGY = 120
COOK_TIME = 2.5            # so lange brutzelt der Fisch sichtbar über dem Feuer (Sekunden)
CAMPFIRE_X = 52            # Lage des Lagerfeuers vorne auf dem Steg
ENERGY_COLOR = (120, 230, 120)

# --- Angeln: Auswerfen und Anbeißen -------------------------------------------------
CHARGE_SPEED = 0.9         # Wie schnell sich die Wurfkraft-Leiste füllt (pro Sekunde)
CAST_MIN_DISTANCE = 120    # Wurfweite bei minimaler Kraft (Pixel ab Rutenspitze)
CAST_MAX_DISTANCE = 740    # Wurfweite bei voller Kraft
CAST_MIN_TIME = 0.5        # Flugdauer des Schwimmers bei minimaler Kraft (Sekunden)
CAST_MAX_TIME = 1.0        # Flugdauer bei voller Kraft
BITE_WAIT_MIN = 2.5        # Kürzeste Wartezeit bis zum Anbeißen (Sekunden)
BITE_WAIT_MAX = 8.0        # Längste Wartezeit bis zum Anbeißen
BITE_REACTION_TIME = 1.0   # So lange hat man Zeit, nach „Bite!“ zu reagieren
REEL_TIME = 0.7            # Dauer des Einholens der Schnur
PERFECT_CAST = 0.93        # Ab dieser Wurfkraft gilt ein Wurf als „Perfect cast!“
PERFECT_CAST_WAIT = 0.6    # ... und die Wartezeit auf einen Biss wird damit multipliziert

# --- Fang-Minispiel ------------------------------------------------------------------
CATCH_TRACK_HEIGHT = 440   # Höhe des senkrechten Balkens (Pixel)
ZONE_SIZE = 110            # Höhe des grünen Bereichs (bessere Ruten vergrößern ihn später)
ZONE_LIFT = 1500           # Beschleunigung nach oben, solange die Leertaste gehalten wird
ZONE_GRAVITY = 1100        # Beschleunigung nach unten beim Loslassen
ZONE_MAX_SPEED = 520       # Höchstgeschwindigkeit des grünen Bereichs
ZONE_BOUNCE = 0.35         # Wie stark der Bereich am Boden zurückprallt (0 = gar nicht)
CATCH_START_PROGRESS = 0.3 # Füllstand der Fortschrittsleiste zu Beginn (0..1)
CATCH_FILL_RATE = 0.32     # Zunahme pro Sekunde, wenn der Fisch im grünen Bereich ist
CATCH_DRAIN_RATE = 0.22    # Abnahme pro Sekunde, wenn nicht (mal Seltenheitsfaktor)

# --- Farben: Himmel ---------------------------------------------------------------
# (Himmels-, Wasser- und Landschaftsfarben je Ort und Tageszeit stehen in world_data.py)
SUN_COLOR = (255, 238, 170)
SUN_GLOW = (255, 245, 200)
CLOUD_COLOR = (255, 255, 255)
CLOUD_SHADE = (215, 228, 240)

# --- Farben: Wasser (Standard, bis ein Ort gesetzt ist) ------------------------------
WATER_COLORS = [
    (96, 178, 210),
    (78, 158, 198),
    (62, 138, 184),
    (48, 116, 164),
    (36, 94, 144),
]
WATER_SURFACE_LINE = (190, 230, 245)
WATER_SPARKLE = (235, 250, 255)

# --- Farben: Steg -------------------------------------------------------------------
WOOD = (152, 106, 66)
WOOD_LIGHT = (186, 138, 90)
WOOD_DARK = (110, 74, 44)
WOOD_POST = (92, 62, 40)

# --- Farben: Spielfigur ------------------------------------------------------------
SKIN = (240, 196, 160)
HAT = (196, 160, 82)
HAT_BAND = (120, 80, 50)
VEST = (92, 128, 74)
VEST_DARK = (70, 100, 56)
SHIRT = (214, 92, 70)
PANTS = (60, 82, 112)
BOOTS = (64, 44, 32)
ROD_COLOR = (70, 44, 28)
REEL_COLOR = (170, 176, 184)
LINE_COLOR = (235, 235, 235)
BOBBER_TOP = (226, 52, 48)
BOBBER_BOTTOM = (250, 250, 250)

# --- Farben: Wurfkraft-Leiste -------------------------------------------------------
POWER_LOW = (110, 200, 90)
POWER_MID = (250, 210, 70)
POWER_HIGH = (235, 80, 60)
MESSAGE_GOOD = (140, 235, 120)
MESSAGE_BAD = (255, 170, 150)
MONEY_COLOR = (255, 215, 90)
BUY_COLOR = (56, 140, 84)
SELL_COLOR = (186, 132, 40)
DANGER_COLOR = (190, 70, 60)

# --- Farben: Fang-Minispiel ----------------------------------------------------------
TRACK_TOP = (24, 70, 110)
TRACK_BOTTOM = (12, 34, 62)
ZONE_COLOR = (90, 200, 100)
ZONE_ACTIVE = (140, 245, 140)

# --- Farben: Benutzeroberfläche ----------------------------------------------------
TEXT_COLOR = (250, 250, 250)
TEXT_SHADOW = (20, 32, 48)
BUTTON_COLOR = (38, 70, 102)
BUTTON_HOVER = (58, 132, 172)
BUTTON_BORDER = (230, 242, 248)
BUTTON_SHADOW = (16, 28, 42)
PANEL_COLOR = (20, 36, 56)
PANEL_TOP = (32, 56, 84)          # Farbverlauf der Fenster: oben ...
PANEL_BOTTOM = (14, 26, 42)       # ... und unten
CARD_TOP = (46, 74, 106)          # Karten/Zeilen in Fenstern
CARD_BOTTOM = (30, 50, 76)
CARD_SELECTED_TOP = (70, 110, 152)
CARD_SELECTED_BOTTOM = (46, 78, 114)
ACCENT = (90, 180, 230)           # Akzentlinie unter Fenstertiteln
XP_COLOR = (150, 210, 255)        # Ruten-XP
ANGLER_COLOR = (255, 196, 84)     # Angler-Level (Spieler)
LOCK_COLOR = (230, 120, 110)      # „Requires Lv 20“
MARKET_TOP = (52, 30, 70)         # Schwarzmarkt-Fenster
MARKET_BOTTOM = (18, 10, 28)
MARKET_ACCENT = (200, 120, 255)
LOGO_COLOR = (255, 208, 76)
LOGO_OUTLINE = (34, 56, 88)
