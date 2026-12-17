"""
Level: Ruten-Level und Angler-Level (Spieler) aus gesammelter Erfahrung (XP) berechnen,
dazu die Boni der Ruten und was bei welchem Angler-Level freigeschaltet wird.

Die Werte (XP pro Fang, XP pro Level, Boni) stehen in shop_data.py.
Gespeichert wird nur die Gesamt-XP, das Level wird daraus berechnet.
"""

from shop_data import (ROD_MAX_LEVEL, CATCH_XP, BOSS_XP, XP_BASE, XP_PER_LEVEL,
                       ROD_LEVEL_BONUS, ZONE_PER_LEVELS, ANGLER_MAX_LEVEL, ANGLER_XP_BASE,
                       ANGLER_XP_PER_LEVEL, RODS, BAGS, BAITS)
from market_data import UNLOCK_LEVEL as MARKET_UNLOCK_LEVEL
from world_data import LOCATIONS


def xp_for_next(level, base=XP_BASE, per_level=XP_PER_LEVEL):
    """XP, die man von `level` auf `level + 1` braucht."""
    return base + per_level * level


def level_info(total_xp, base=XP_BASE, per_level=XP_PER_LEVEL, max_level=ROD_MAX_LEVEL):
    """
    Gibt (Level, XP im aktuellen Level, XP bis zum nächsten Level) zurück.
    Auf dem Höchstlevel ist der letzte Wert 0. Standard: die Werte der Ruten.
    """
    level, xp = 1, total_xp
    while level < max_level and xp >= xp_for_next(level, base, per_level):
        xp -= xp_for_next(level, base, per_level)
        level += 1
    if level >= max_level:
        return max_level, 0, 0
    return level, xp, xp_for_next(level, base, per_level)


def angler_info(total_xp):
    """Wie level_info, aber für das Angler-Level des Spielers."""
    return level_info(total_xp, ANGLER_XP_BASE, ANGLER_XP_PER_LEVEL, ANGLER_MAX_LEVEL)


def unlocks_at(level):
    """Namen aller Dinge, die genau mit diesem Angler-Level freigeschaltet werden."""
    items = RODS + BAGS + BAITS + LOCATIONS
    names = [item["name"] for item in items if item.get("level", 1) == level]
    if level == MARKET_UNLOCK_LEVEL:
        names.append("Black Market")
    return names


def catch_xp(fish):
    """XP, die ein Fang der Rute bringt."""
    return BOSS_XP if fish.get("boss") else CATCH_XP[fish["rarity"]]


def level_factor(rarity, level):
    """Multiplikator auf die Anbeiß-Chance einer Seltenheit durch das Ruten-Level."""
    return 1 + ROD_LEVEL_BONUS.get(rarity, 0.0) * (level - 1)


def leveled_rod(rod, level):
    """
    Die Rute mit allen Level-Boni: größerer grüner Bereich und höhere Chancen.
    Gibt ein neues Dictionary zurück, die Daten in shop_data bleiben unverändert.
    """
    bonus = dict(rod["rarity_bonus"])
    for rarity in ROD_LEVEL_BONUS:
        bonus[rarity] = bonus.get(rarity, 1.0) * level_factor(rarity, level)
    return {**rod, "rarity_bonus": bonus, "zone_size": rod["zone_size"] + (level - 1) // ZONE_PER_LEVELS}


def level_bonus_text(level):
    """Kurzbeschreibung der Level-Boni, z. B. „Mythic x3.7  |  Legendary x1.4“."""
    if level <= 1:
        return "No level bonus yet"
    parts = [f"{rarity} x{level_factor(rarity, level):.1f}"
             for rarity in sorted(ROD_LEVEL_BONUS, key=lambda r: -ROD_LEVEL_BONUS[r])]
    zone = (level - 1) // ZONE_PER_LEVELS
    if zone:
        parts.append(f"Bar +{zone}")
    return "   |   ".join(parts)
