"""
Quests: zufällig erzeugen, Fortschritt zählen und Belohnungen auszahlen.

Eine Quest ist ein einfaches Dictionary (damit sie direkt als JSON gespeichert
werden kann), z. B.:
    {"type": "species", "fish_id": "trout", "goal": 3, "progress": 1, "reward": 67}
"""

import random

import quest_data as qd
from fish_data import FISH, FISH_BY_ID


def _fish_pool(player, rarities=None):
    """Normale Fische (keine Bosse) aus allen freigeschalteten Orten."""
    return [f for f in FISH if f["location"] in player.unlocked_locations and not f.get("boss")
            and (rarities is None or f["rarity"] in rarities)]


def _same_target(a, b):
    """Zwei Quests mit gleichem Ziel sollen nicht gleichzeitig aktiv sein."""
    keys = ("type", "fish_id", "rarity")
    return all(a.get(k) == b.get(k) for k in keys)


def new_quest(player):
    """Erzeugt eine neue zufällige Quest, die sich von den aktiven unterscheidet."""
    for _ in range(30):
        kinds = list(qd.QUEST_WEIGHTS)
        kind = random.choices(kinds, [qd.QUEST_WEIGHTS[k] for k in kinds])[0]
        quest = _make(kind, player)
        if quest and not any(_same_target(quest, q) for q in player.quests):
            return quest
    return _make("sell", player)  # Notlösung, falls sich nichts Neues findet


def _make(kind, player):
    if kind == "species":
        fish = random.choice(_fish_pool(player, qd.SPECIES_RARITIES))
        low, high = qd.SPECIES_COUNT if fish["rarity"] == "Common" else qd.SPECIES_COUNT_RARE
        goal = random.randint(low, high)
        return {"type": "species", "fish_id": fish["id"], "goal": goal, "progress": 0,
                "reward": round(fish["price"] * goal * qd.SPECIES_REWARD)}
    if kind == "rarity":
        available = {f["rarity"] for f in _fish_pool(player)}
        options = [r for r in qd.RARITY_GOALS if r in available]
        if not options:
            return None
        rarity = random.choice(options)
        goal = random.randint(*qd.RARITY_GOALS[rarity])
        return {"type": "rarity", "rarity": rarity, "goal": goal, "progress": 0,
                "reward": qd.RARITY_REWARD[rarity] * goal}
    if kind == "size":
        fish = random.choice(_fish_pool(player, qd.SPECIES_RARITIES))
        low, high = fish["size"]
        min_size = round(low + (high - low) * random.uniform(*qd.SIZE_THRESHOLD))
        return {"type": "size", "fish_id": fish["id"], "min_size": min_size, "goal": 1, "progress": 0,
                "reward": round(fish["price"] * qd.SIZE_REWARD)}
    if kind == "sell":
        goal = random.choice(qd.SELL_GOALS)
        return {"type": "sell", "goal": goal, "progress": 0, "reward": round(goal * qd.SELL_REWARD)}
    return None


def quest_text(quest):
    """Beschreibung für die Anzeige, z. B. „Catch 3 Trout“."""
    kind = quest["type"]
    if kind == "species":
        name = FISH_BY_ID[quest["fish_id"]]["name"]
        return f"Catch {quest['goal']} {name}" if quest["goal"] > 1 else f"Catch {_article(name)} {name}"
    if kind == "rarity":
        rarity = quest["rarity"]
        return f"Catch {quest['goal']} {rarity} fish" if quest["goal"] > 1 else f"Catch {_article(rarity)} {rarity} fish"
    if kind == "size":
        name = FISH_BY_ID[quest["fish_id"]]["name"]
        return f"Catch {_article(name)} {name} over {quest['min_size']} cm"
    return f"Sell fish worth ${quest['goal']}"


def _article(word):
    return "an" if word[0].lower() in "aeiou" else "a"


def is_valid(quest):
    """Prüft eine geladene Quest (z. B. falls ein Fisch aus den Daten entfernt wurde)."""
    if quest.get("type") not in qd.QUEST_WEIGHTS:
        return False
    if quest["type"] in ("species", "size") and quest.get("fish_id") not in FISH_BY_ID:
        return False
    return all(k in quest for k in ("goal", "progress", "reward"))


def fill_quests(player):
    """Füllt freie Quest-Plätze mit neuen Quests auf."""
    while len(player.quests) < qd.QUEST_SLOTS:
        player.quests.append(new_quest(player))


def _advance(player, matches, amount=1):
    """
    Erhöht den Fortschritt aller passenden Quests. Fertige Quests werden
    ausgezahlt, durch neue ersetzt und zurückgegeben.
    """
    completed = []
    for i, quest in enumerate(player.quests):
        if matches(quest):
            quest["progress"] = min(quest["goal"], quest["progress"] + amount)
            if quest["progress"] >= quest["goal"]:
                completed.append(quest)
    for quest in completed:
        player.money += quest["reward"]
        index = player.quests.index(quest)
        player.quests[index] = new_quest(player)
        player.quests[index]["new"] = True   # zum kurzen Hervorheben in der Anzeige
    return completed


def on_catch(player, catch):
    fish = catch.fish

    def matches(quest):
        kind = quest["type"]
        if kind == "species":
            return quest["fish_id"] == fish["id"]
        if kind == "rarity":
            return quest["rarity"] == fish["rarity"] and not fish.get("boss")
        if kind == "size":
            return quest["fish_id"] == fish["id"] and catch.size >= quest["min_size"]
        return False

    return _advance(player, matches)


def on_sell(player, amount):
    return _advance(player, lambda quest: quest["type"] == "sell", amount)
