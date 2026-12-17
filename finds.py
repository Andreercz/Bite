"""
Fundstücke beim Angeln: Auswürfeln von Müll, Flaschenpost und Schätzen,
die Botschaften in den Flaschen und die Belohnung in der Schatztruhe.
"""

import random

from find_data import (JUNK, JUNK_BY_ID, BOTTLE, TREASURE, JUNK_CHANCE, BOTTLE_CHANCE, TREASURE_CHANCE,
                       TREASURE_MONEY, TREASURE_BAIT_CHANCE, TREASURE_BAITS, FIND_DIFFICULTY,
                       MESSAGE_WEIGHTS, HINTS, STORY, MESSAGE_BY_ID, MAP_TITLE, MAP_TEXT, TREASURE_MAP_CASTS)
from fish_data import RARITIES, FISH_BY_ID

FIND_COLOR = (190, 175, 150)   # Farbe des Symbols im Minispiel bei Müll


def find_name(find_id):
    """Anzeigename eines Fundstücks."""
    if find_id == BOTTLE["id"]:
        return BOTTLE["name"]
    if find_id == TREASURE["id"]:
        return TREASURE["name"]
    return JUNK_BY_ID[find_id]["name"]


def find_color(find_id):
    if find_id == BOTTLE["id"]:
        return BOTTLE["color"]
    if find_id == TREASURE["id"]:
        return TREASURE["color"]
    return FIND_COLOR


def roll_find(treasure_here=False, treasure_last=False):
    """
    Würfelt aus, ob statt eines Fisches etwas anderes anbeißt.
    `treasure_here`: am aktuellen Ort liegt ein Schatz (Schatzkarte), `treasure_last`: letzte Chance darauf.
    Gibt die id des Fundstücks oder None (= ein Fisch beißt) zurück.
    """
    if treasure_here and (treasure_last or random.random() < TREASURE_CHANCE):
        return TREASURE["id"]
    if random.random() < BOTTLE_CHANCE:
        return BOTTLE["id"]
    if random.random() < JUNK_CHANCE:
        return random.choices(JUNK, [j["weight"] for j in JUNK])[0]["id"]
    return None


def find_difficulty(find_id):
    """Fundstücke wehren sich kaum – leichter als ein gewöhnlicher Fisch."""
    difficulty = dict(RARITIES["Common"])
    for key, factor in FIND_DIFFICULTY.items():
        difficulty[key] = difficulty.get(key, 1.0) * factor
    difficulty["color"] = find_color(find_id)
    return difficulty


# =============================================================================
# Botschaften
# =============================================================================

def map_id(location):
    """Schatzkarten werden als „map:<Ort>“ im Spielstand gemerkt."""
    return f"map:{location}"


def pick_message(player):
    """Sucht die Botschaft für eine frisch gefundene Flasche aus. Gibt ihre id zurück."""
    read = set(player.messages)
    story_left = [s for s in STORY if s["id"] not in read]
    kinds = {"hint": MESSAGE_WEIGHTS["hint"]}
    if story_left:
        kinds["story"] = MESSAGE_WEIGHTS["story"]
    if player.treasure_map is None:
        kinds["map"] = MESSAGE_WEIGHTS["map"]
    kind = random.choices(list(kinds), list(kinds.values()))[0]
    if kind == "story":
        return story_left[0]["id"]   # die Geschichte geht der Reihe nach weiter
    if kind == "map":
        return map_id(player.location)
    # Hinweise: am liebsten ungelesene über Fische, die man noch nicht gefangen hat
    unread = [h for h in HINTS if h["id"] not in read]
    fresh = [h for h in unread if h["fish"] not in player.fishdex]
    return random.choice(fresh or unread or HINTS)["id"]


def message_view(message_id):
    """
    Titel, Text und Art einer Botschaft zum Anzeigen.
    Gibt (Titel, Text, Art) zurück, Art ist "story", "hint" oder "map".
    """
    if message_id.startswith("map:"):
        location = message_id[4:]
        return MAP_TITLE, MAP_TEXT.format(location=location, casts=TREASURE_MAP_CASTS), "map"
    message = MESSAGE_BY_ID[message_id]
    if message in STORY:
        number = STORY.index(message) + 1
        return f"Marlo's Story {number}/{len(STORY)}: {message['title']}", message["text"], "story"
    return "A Fishing Tip", message["text"], "hint"


def is_valid_message(message_id, locations):
    """Gehört die gespeicherte id zu einer bekannten Botschaft (für ältere oder angepasste Spielstände)?"""
    if not isinstance(message_id, str):
        return False
    if message_id.startswith("map:"):
        return message_id[4:] in locations
    return message_id in MESSAGE_BY_ID


def hint_fish(message_id):
    """Die Fischart, auf die ein Hinweis zeigt (oder None)."""
    message = MESSAGE_BY_ID.get(message_id)
    return FISH_BY_ID.get(message["fish"]) if message and "fish" in message else None


# =============================================================================
# Schätze
# =============================================================================

def roll_treasure(location):
    """Was liegt in der Truhe? Gibt ("money", Betrag) oder ("bait", Köder-id, Anzahl) zurück."""
    if random.random() < TREASURE_BAIT_CHANCE:
        bait_id, amount, _ = random.choices(TREASURE_BAITS, [b[2] for b in TREASURE_BAITS])[0]
        return "bait", bait_id, amount
    low, high = TREASURE_MONEY.get(location, (100, 300))
    return "money", round(random.randint(low, high), -1)
