"""
Schwarzmarkt: Angebote erzeugen, ablaufen lassen und Fische an Händler verkaufen.

Ein Angebot ist ein einfaches Dictionary (wird direkt als JSON gespeichert), z. B.:
    {"trader": 2, "fish_id": "koi", "min_size": 60, "money": 95, "xp": 60, "time_left": 412.0}
"""

import random

import market_data as md
from fish_data import FISH, FISH_BY_ID
from rod_level import catch_xp


def slot_count(level):
    """Wie viele Händler bei diesem Angler-Level gleichzeitig da sind."""
    return sum(1 for needed in md.SLOT_LEVELS if level >= needed)


def new_offer(player):
    """Neues Angebot für einen Fisch aus den freigeschalteten Orten (keine Bosse, keine Mythics)."""
    pool = [f for f in FISH if f["location"] in player.unlocked_locations
            and f["rarity"] in md.RARITY_WEIGHTS and not f.get("boss")]
    taken = {o["fish_id"] for o in player.market}
    pool = [f for f in pool if f["id"] not in taken] or pool
    weights = [md.RARITY_WEIGHTS[f["rarity"]] for f in pool]
    fish = random.choices(pool, weights)[0]

    money = fish["price"] * random.uniform(*md.MONEY_FACTOR[fish["rarity"]])
    min_size = 0
    if random.random() < md.SIZE_CHANCE:
        low, high = fish["size"]
        min_size = round(low + (high - low) * random.uniform(*md.SIZE_THRESHOLD))
        money *= md.SIZE_BONUS
    busy = {o["trader"] for o in player.market}
    free = [i for i in range(len(md.TRADERS)) if i not in busy] or list(range(len(md.TRADERS)))
    return {"trader": random.choice(free), "fish_id": fish["id"], "min_size": min_size,
            "money": round(money), "xp": catch_xp(fish) * md.XP_FACTOR,
            "time_left": random.uniform(*md.OFFER_DURATION)}


def is_valid(offer):
    """Prüft ein geladenes Angebot (z. B. falls ein Fisch aus den Daten entfernt wurde)."""
    keys = ("trader", "fish_id", "min_size", "money", "xp", "time_left")
    return (all(k in offer for k in keys) and offer["fish_id"] in FISH_BY_ID
            and 0 <= offer["trader"] < len(md.TRADERS))


def fill_market(player):
    """Füllt freie Händlerplätze auf (z. B. nach einem Level-Aufstieg)."""
    while len(player.market) < slot_count(player.angler_level):
        player.market.append(new_offer(player))


def update(player, dt):
    """Lässt die Zeit der Angebote ablaufen und ersetzt abgelaufene. Gibt True zurück, wenn sich etwas änderte."""
    changed = False
    for i, offer in enumerate(player.market):
        offer["time_left"] -= dt
        if offer["time_left"] <= 0:
            player.market[i] = new_offer(player)
            changed = True
    return changed


def matching_catches(player, offer):
    """
    Alle Fänge im Inventar, die zum Angebot passen. Mutierte Fische nehmen die
    Händler nicht – im Laden sind sie ohnehin viel mehr wert.
    """
    return [c for c in player.inventory.catches
            if c.fish_id == offer["fish_id"] and c.size >= offer["min_size"] and c.mutation is None]


def wanted_ids(player):
    """Fisch-ids, die gerade irgendein Händler sucht (für Hinweise im Inventar)."""
    return {o["fish_id"] for o in player.market}
