"""
Spieldaten für die Ruten-Skins (Tarnungen).

Jede Rute hat ihre Original-Optik, 10 Skins mit Aufgaben und einen goldenen Skin,
der frei wird, sobald alle 10 Skins dieser Rute freigeschaltet sind. Die Aufgaben
zählen nur Fänge MIT DIESER RUTE. Haben alle Ruten Gold, wird der geheime
Antimaterie-Skin frei, der auf jeder Rute benutzt werden kann.

Felder eines Skins:
  id        – eindeutiger Schlüssel (für den Spielstand)
  rod       – Ruten-id (None = auf jeder Rute benutzbar)
  name      – Anzeigename
  pattern   – "solid", "stripes", "camo", "gradient", "gold" oder "antimatter"
  colors    – Farben für das Muster
  challenge – Aufgabe (None = von Anfang an frei):
                {"type": "species", "fish_id": ..., "count": n}  – n Fische dieser Art
                {"type": "rarity", "rarity": ..., "count": n}    – n Fische dieser Seltenheit
                {"type": "total", "count": n}                    – n Fische insgesamt
                {"type": "all_skins"}                            – alle 10 Skins der Rute
                {"type": "all_gold"}                             – alle Ruten auf Gold
"""

from shop_data import RODS

GOLD_COLORS = [(255, 236, 140), (230, 180, 50), (160, 110, 20)]
ANTIMATTER_COLORS = [(40, 0, 70), (150, 40, 230), (240, 140, 255)]

# Je Rute: (gewöhnliche Fische 1-3, seltene Fische 1-2, epischer Fisch, Boss, Fänge insgesamt)
# und danach die 10 Skins als (Name, Muster, Farben) – in derselben Reihenfolge wie die Aufgaben.
ROD_SKIN_SETS = {
    "bamboo": (("carp", "perch", "bluegill"), ("koi", "goldfish"), "catfish", "old_whiskers", 100, [
        ("Moss Camo", "camo", [(70, 100, 50), (110, 130, 70), (40, 60, 30)]),
        ("Perch Stripes", "stripes", [(150, 170, 80), (60, 75, 40)]),
        ("Sunfish", "gradient", [(70, 120, 150), (235, 190, 110)]),
        ("Koi Pond", "camo", [(245, 245, 240), (235, 85, 45), (30, 30, 30)]),
        ("Goldfish Glow", "gradient", [(255, 205, 120), (245, 120, 30)]),
        ("Mud Whiskers", "stripes", [(100, 95, 85), (60, 56, 48)]),
        ("Lily Pad", "camo", [(72, 140, 72), (240, 170, 200), (50, 108, 54)]),
        ("Twilight", "gradient", [(250, 160, 120), (70, 60, 140)]),
        ("Pond Master", "stripes", [(196, 160, 82), (120, 80, 50)]),
        ("Whisker Slayer", "camo", [(70, 66, 58), (170, 160, 135), (45, 42, 36)]),
    ]),
    "fiberglass": (("trout", "chub", "grayling"), ("pike", "rainbow_trout"), "salmon", "river_king", 150, [
        ("River Stone", "camo", [(110, 112, 118), (150, 152, 158), (80, 82, 88)]),
        ("Chub Silver", "gradient", [(225, 225, 210), (110, 120, 110)]),
        ("Grayling Dots", "stripes", [(130, 135, 150), (60, 60, 75)]),
        ("Pike Hunter", "camo", [(85, 120, 60), (210, 215, 150), (50, 70, 35)]),
        ("Rainbow", "gradient", [(235, 110, 140), (95, 125, 95)]),
        ("Salmon Run", "stripes", [(250, 175, 150), (120, 140, 160)]),
        ("Rapids", "stripes", [(210, 240, 248), (70, 142, 172)]),
        ("Waterfall", "gradient", [(235, 245, 250), (44, 106, 140)]),
        ("Riverbank", "camo", [(104, 148, 90), (150, 120, 80), (70, 90, 60)]),
        ("Royal Current", "stripes", [(150, 60, 60), (255, 215, 90)]),
    ]),
    "carbon": (("bass", "crappie", "walleye"), ("lake_trout", "muskie"), "eel", "lake_phantom", 200, [
        ("Bass Green", "stripes", [(90, 130, 70), (45, 70, 35)]),
        ("Crappie Speckle", "camo", [(150, 160, 140), (50, 60, 50), (230, 235, 220)]),
        ("Walleye Night", "gradient", [(175, 155, 80), (30, 34, 80)]),
        ("Lake Trout", "camo", [(80, 95, 105), (215, 220, 210), (50, 60, 70)]),
        ("Muskie Tiger", "stripes", [(140, 150, 100), (75, 85, 55)]),
        ("Eel Shadow", "gradient", [(70, 75, 50), (20, 22, 16)]),
        ("Pine Forest", "camo", [(36, 74, 56), (48, 92, 66), (80, 58, 40)]),
        ("Mountain Snow", "gradient", [(240, 244, 250), (120, 135, 160)]),
        ("Deep Water", "stripes", [(80, 150, 205), (30, 78, 132)]),
        ("Phantom", "gradient", [(190, 215, 230), (130, 170, 210)]),
    ]),
    "pro": (("sardine", "mackerel", "sea_bass"), ("tuna", "mahi_mahi"), "moray_eel", "leviathan", 250, [
        ("Sardine School", "stripes", [(70, 105, 150), (225, 230, 240)]),
        ("Mackerel Wave", "stripes", [(50, 120, 120), (25, 55, 60)]),
        ("Sea Bass Steel", "gradient", [(200, 205, 212), (90, 100, 110)]),
        ("Tuna Fin", "gradient", [(240, 210, 70), (40, 60, 105)]),
        ("Mahi Splash", "camo", [(60, 170, 110), (245, 220, 70), (40, 110, 160)]),
        ("Moray", "camo", [(95, 110, 40), (230, 220, 120), (60, 70, 25)]),
        ("Sailor", "stripes", [(245, 245, 240), (30, 60, 120)]),
        ("Coral Reef", "camo", [(250, 120, 110), (90, 200, 200), (255, 200, 90)]),
        ("Storm", "gradient", [(112, 120, 134), (30, 36, 50)]),
        ("Leviathan Scale", "stripes", [(30, 40, 80), (90, 200, 220)]),
    ]),
    "legend": (("bullhead", "bowfin", "mudfish"), ("gar", "snakehead"), "lungfish", "bog_lord", 300, [
        ("Bullhead Mud", "camo", [(90, 80, 55), (205, 190, 140), (60, 52, 36)]),
        ("Bowfin", "stripes", [(95, 110, 70), (60, 70, 45)]),
        ("Mudfish", "gradient", [(190, 170, 130), (80, 65, 45)]),
        ("Gar Armor", "camo", [(130, 125, 85), (55, 50, 35), (225, 220, 185)]),
        ("Snakehead", "stripes", [(70, 85, 60), (40, 50, 35)]),
        ("Lungfish", "gradient", [(180, 165, 140), (65, 58, 48)]),
        ("Swamp Moss", "camo", [(146, 158, 118), (78, 70, 58), (58, 82, 54)]),
        ("Firefly", "gradient", [(250, 255, 160), (40, 60, 40)]),
        ("Cypress", "stripes", [(78, 70, 58), (66, 92, 60)]),
        ("Bog Crown", "camo", [(60, 75, 45), (150, 190, 80), (255, 215, 90)]),
    ]),
    "mythic": (("arctic_char", "ice_cod", "ash_tetra"), ("icefish", "magma_snapper"), "lava_ray", "magma_wyrm", 400, [
        ("Arctic Char", "gradient", [(245, 150, 110), (80, 100, 120)]),
        ("Ice Cod", "stripes", [(235, 240, 245), (150, 165, 180)]),
        ("Ash Cloud", "camo", [(70, 70, 75), (180, 175, 170), (40, 40, 45)]),
        ("Icefish", "gradient", [(245, 250, 255), (160, 190, 210)]),
        ("Magma Snapper", "stripes", [(210, 70, 40), (120, 30, 20)]),
        ("Lava Ray", "camo", [(150, 40, 30), (255, 210, 80), (250, 140, 60)]),
        ("Glacier", "camo", [(236, 246, 252), (184, 214, 232), (120, 180, 230)]),
        ("Obsidian", "gradient", [(150, 90, 200), (30, 28, 35)]),
        ("Fire and Ice", "gradient", [(255, 130, 40), (120, 180, 230)]),
        ("Wyrm Scale", "stripes", [(60, 25, 25), (255, 150, 40)]),
    ]),
}


def _challenges(commons, rares, epic, boss, total):
    """Die 10 Aufgaben einer Rute – vom einfachen Fang bis zum Boss."""
    return [
        {"type": "species", "fish_id": commons[0], "count": 10},
        {"type": "species", "fish_id": commons[1], "count": 15},
        {"type": "species", "fish_id": commons[2], "count": 20},
        {"type": "species", "fish_id": rares[0], "count": 5},
        {"type": "species", "fish_id": rares[1], "count": 5},
        {"type": "species", "fish_id": epic, "count": 3},
        {"type": "rarity", "rarity": "Rare", "count": 15},
        {"type": "rarity", "rarity": "Epic", "count": 5},
        {"type": "total", "count": total},
        {"type": "species", "fish_id": boss, "count": 1},
    ]


def _build():
    skins = []
    for rod in RODS:
        commons, rares, epic, boss, total, styles = ROD_SKIN_SETS[rod["id"]]
        skins.append({"id": f"{rod['id']}_original", "rod": rod["id"], "name": "Original",
                      "pattern": "solid", "colors": [rod["color"]], "challenge": None})
        for (name, pattern, colors), challenge in zip(styles, _challenges(commons, rares, epic, boss, total)):
            skin_id = f"{rod['id']}_{name.lower().replace(' ', '_')}"
            skins.append({"id": skin_id, "rod": rod["id"], "name": name, "pattern": pattern,
                          "colors": colors, "challenge": challenge})
        skins.append({"id": f"{rod['id']}_gold", "rod": rod["id"], "name": "Gold", "pattern": "gold",
                      "colors": GOLD_COLORS, "challenge": {"type": "all_skins"}})
    skins.append({"id": "antimatter", "rod": None, "name": "Antimatter", "pattern": "antimatter",
                  "colors": ANTIMATTER_COLORS, "challenge": {"type": "all_gold"}, "secret": True})
    return skins


SKINS = _build()
SKIN_BY_ID = {skin["id"]: skin for skin in SKINS}
