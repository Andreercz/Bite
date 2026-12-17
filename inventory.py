"""
Fänge und Inventar – sowie das Auswürfeln, welcher Fisch anbeißt
und wie groß er ist.
"""

import random
from collections import Counter
from dataclasses import dataclass

from fish_data import (FISH, FISH_BY_ID, RARITIES, BOSS_CHANCE,
                       SIZE_VALUE_MIN, SIZE_VALUE_MAX, SIZE_MODE)
from mutation_data import MUTATIONS, MUTATION_BY_ID, BOSS_MUTATIONS, MUTATION_DIFFICULTY
from ui import lerp


@dataclass
class Catch:
    """Ein einzelner gefangener Fisch mit seiner Größe und seinem Wert."""
    fish_id: str
    size: float   # Länge in cm
    value: int    # Verkaufswert in $
    mutation: str | None = None   # id aus mutation_data.MUTATIONS oder None

    @property
    def fish(self):
        """Die Daten der Fischart (Name, Seltenheit, Farben, ...)."""
        return FISH_BY_ID[self.fish_id]

    @property
    def mutation_data(self):
        """Daten der Mutation (Name, Farben, ...) oder None."""
        return MUTATION_BY_ID.get(self.mutation)

    @property
    def name(self):
        """Anzeigename samt Mutation, z. B. „Golden Carp“."""
        mutation = self.mutation_data
        return f"{mutation['name']} {self.fish['name']}" if mutation else self.fish["name"]

    def to_dict(self):
        data = {"fish_id": self.fish_id, "size": self.size, "value": self.value}
        if self.mutation:
            data["mutation"] = self.mutation
        return data

    @classmethod
    def from_dict(cls, data):
        # Ältere Spielstände kennen noch keine Mutationen
        mutation = data.get("mutation")
        return cls(data["fish_id"], data["size"], data["value"],
                   mutation if mutation in MUTATION_BY_ID else None)


class Inventory:
    """Liste aller Fänge, die (noch) nicht verkauft wurden."""

    def __init__(self):
        self.catches = []

    def add(self, catch):
        self.catches.append(catch)

    def remove(self, catch):
        self.catches.remove(catch)

    def __len__(self):
        return len(self.catches)

    @property
    def total_value(self):
        return sum(c.value for c in self.catches)


def fish_available(fish, is_night, weather):
    """Beißt dieser Fisch gerade? (Manche nur nachts oder nur bei bestimmtem Wetter.)"""
    if fish.get("time") == "night" and not is_night:
        return False
    if fish.get("weather") and fish["weather"] != weather:
        return False
    return True


def condition_text(fish):
    """Kurzer Hinweis auf die Bedingungen eines Fisches, z. B. „Only at night“."""
    parts = []
    if fish.get("time") == "night":
        parts.append("at night")
    if fish.get("weather") == "Rain":
        parts.append("in the rain")
    elif fish.get("weather") == "Fog":
        parts.append("in fog")
    return "Only " + " and ".join(parts) if parts else ""


def fish_weights(location, rod=None, bait=None, is_night=False, weather="Sunny"):
    """
    Anbeiß-Gewicht jeder Fischart, die gerade am Ort beißt. Grundlage ist das
    Gewicht der Seltenheit, aufgeteilt auf alle verfügbaren Fische dieser
    Seltenheit. Die Rute verstärkt ganze Seltenheitsstufen, der Köder einzelne
    Fischarten. Gibt (Fischliste, Gewichtsliste) zurück.
    """
    pool = [f for f in FISH if f["location"] == location and not f.get("boss")
            and fish_available(f, is_night, weather)]
    per_rarity = Counter(f["rarity"] for f in pool)
    weights = []
    for fish in pool:
        weight = RARITIES[fish["rarity"]]["weight"] / per_rarity[fish["rarity"]]
        if rod is not None:
            weight *= rod["rarity_bonus"].get(fish["rarity"], 1.0)
        if bait is not None:
            weight *= bait["targets"].get(fish["id"], 1.0)
        weights.append(weight)
    return pool, weights


def boss_chance(location, rod=None, bait=None):
    """Chance, dass statt eines normalen Fisches der Boss des Ortes anbeißt."""
    boss = next((f for f in FISH if f["location"] == location and f.get("boss")), None)
    if boss is None:
        return None, 0.0
    chance = BOSS_CHANCE
    if rod is not None:
        chance *= rod["rarity_bonus"].get("Legendary", 1.0)
    if bait is not None:
        chance *= bait["targets"].get(boss["id"], 1.0)
    return boss, chance


def roll_fish(location, rod=None, bait=None, is_night=False, weather="Sunny"):
    """Bestimmt zufällig, welcher Fisch anbeißt (selten auch der Boss des Ortes)."""
    boss, chance = boss_chance(location, rod, bait)
    if boss is not None and random.random() < chance:
        return boss
    pool, weights = fish_weights(location, rod, bait, is_night, weather)
    return random.choices(pool, weights)[0]


def roll_mutation(fish, is_night=False):
    """Würfelt aus, ob der Fisch mutiert ist. Gibt die Mutations-id oder None zurück."""
    if fish.get("boss") and not BOSS_MUTATIONS:
        return None
    for mutation in MUTATIONS:
        if mutation.get("time") == "night" and not is_night:
            continue
        if random.random() < mutation["chance"]:
            return mutation["id"]
    return None


def mutated_difficulty(difficulty, mutation):
    """Schwierigkeit des Minispiels – bei mutierten Fischen etwas härter."""
    if mutation is None:
        return difficulty
    harder = dict(difficulty)
    for key, factor in MUTATION_DIFFICULTY.items():
        harder[key] = harder.get(key, 1.0) * factor
    return harder


def create_catch(fish, mutation=None):
    """Würfelt die Größe aus und berechnet daraus den Wert (mutierte Fische sind mehr wert)."""
    low, high = fish["size"]
    size = round(random.triangular(low, high, lerp(low, high, SIZE_MODE)), 1)
    size_factor = (size - low) / (high - low)
    value = fish["price"] * lerp(SIZE_VALUE_MIN, SIZE_VALUE_MAX, size_factor)
    if mutation is not None:
        value *= MUTATION_BY_ID[mutation]["value"]
    return Catch(fish["id"], size, max(1, round(value)), mutation)
