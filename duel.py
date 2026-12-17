"""
Duelle: Herausforderer auswählen, Einsatz bestimmen und den Fang des Herausforderers auswürfeln.
Die Werte stehen in duel_data.py, Annehmen und Auswerten in player_data.py.
"""

import random

import duel_data as dd
from fish_data import FISH, RARITIES, SIZE_MODE
from inventory import fish_available
from ui import lerp


def pick_challenger():
    """Meistens ein normaler Herausforderer – ganz selten einer der Angelchampions."""
    rivals = [c for c in dd.CHALLENGERS if c.get("rival")]
    normal = [c for c in dd.CHALLENGERS if not c.get("rival")]
    return random.choice(rivals if random.random() < dd.RIVAL_CHANCE else normal)


def make_stake(challenger, location):
    stake = dd.STAKE_BY_LOCATION.get(location, 40) * random.uniform(0.5, 1.5) * challenger["stake"]
    return max(challenger.get("min_stake", 5), int(round(stake / 5) * 5))


def roll_challenger_fish(challenger, location, is_night=False, weather="Sunny"):
    """
    Der Herausforderer fängt `skill` Fische am aktuellen Ort und zeigt den größten (in cm).
    Gibt (Fischart, Größe) zurück.
    """
    pool = [f for f in FISH if f["location"] == location and not f.get("boss")
            and f["rarity"] != "Mythic" and (challenger.get("any_time") or fish_available(f, is_night, weather))]
    weights = [RARITIES[f["rarity"]]["weight"] * (challenger["big_fish"] if f["rarity"] in ("Epic", "Legendary")
                                                  else 1.0) for f in pool]
    best = None
    boss = next((f for f in FISH if f["location"] == location and f.get("boss")), None)
    for _ in range(challenger["skill"]):
        if boss is not None and random.random() < challenger.get("boss_chance", 0.0):
            fish = boss
        else:
            fish = random.choices(pool, weights)[0]
        low, high = fish["size"]
        size = round(random.triangular(low, high, lerp(low, high, challenger.get("size_mode", SIZE_MODE))), 1)
        if best is None or size > best[1]:
            best = (fish, size)
    return best
