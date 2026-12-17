"""
Ruten-Skins: Fortschritt der Aufgaben berechnen und Ruten mit ihrem Muster zeichnen.
Die Skins selbst (Namen, Muster, Farben, Aufgaben) stehen in skin_data.py.
"""

import math

import pygame

from fish_data import FISH_BY_ID
from shop_data import RODS
from skin_data import SKINS, SKIN_BY_ID
from ui import lerp, lerp_color


# =============================================================================
# Daten und Fortschritt
# =============================================================================

def skins_for_rod(rod_id):
    """Alle Skins, die man auf dieser Rute benutzen kann (inkl. Antimaterie)."""
    return [s for s in SKINS if s["rod"] in (rod_id, None)]


def challenge_skins(rod_id):
    """Die 10 Skins einer Rute mit normalen Aufgaben (ohne Original, Gold und Antimaterie)."""
    return [s for s in SKINS if s["rod"] == rod_id and s["challenge"]
            and s["challenge"]["type"] not in ("all_skins", "all_gold")]


def gold_skin(rod_id):
    return SKIN_BY_ID[f"{rod_id}_gold"]


def progress(player, skin):
    """Fortschritt einer Aufgabe als (aktuell, Ziel)."""
    challenge = skin["challenge"]
    if challenge is None:
        return 1, 1
    kind = challenge["type"]
    if kind == "all_skins":
        skins = challenge_skins(skin["rod"])
        return sum(1 for s in skins if s["id"] in player.skins), len(skins)
    if kind == "all_gold":
        return sum(1 for rod in RODS if gold_skin(rod["id"])["id"] in player.skins), len(RODS)
    caught = player.rod_catches.get(skin["rod"], {})
    if kind == "species":
        current = caught.get(challenge["fish_id"], 0)
    elif kind == "rarity":
        current = sum(n for fish_id, n in caught.items() if fish_id in FISH_BY_ID
                      and FISH_BY_ID[fish_id]["rarity"] == challenge["rarity"]
                      and not FISH_BY_ID[fish_id].get("boss"))
    else:  # "total"
        current = sum(caught.values())
    return min(current, challenge["count"]), challenge["count"]


def challenge_text(skin):
    """Beschreibung der Aufgabe, z. B. „Catch 10 Carp“."""
    challenge = skin["challenge"]
    if challenge is None:
        return "Always unlocked"
    kind = challenge["type"]
    if kind == "all_skins":
        return "Unlock all 10 skins of this rod"
    if kind == "all_gold":
        return "Get the Gold skin on every rod"
    count = challenge["count"]
    if kind == "species":
        fish = FISH_BY_ID[challenge["fish_id"]]
        if fish.get("boss"):
            return f"Defeat the boss {fish['name']}"
        return f"Catch {count} {fish['name']}"
    if kind == "rarity":
        return f"Catch {count} {challenge['rarity']} fish"
    return f"Catch {count} fish"


# =============================================================================
# Zeichnen
# =============================================================================

def _segment_color(skin, t, i, time):
    """Farbe eines kurzen Rutenstücks an Position t (0 = Griff, 1 = Spitze)."""
    colors = skin["colors"]
    pattern = skin["pattern"]
    if pattern == "solid":
        return colors[0]
    if pattern == "stripes":
        return colors[(i // 2) % len(colors)]
    if pattern == "gradient":
        return lerp_color(colors[0], colors[-1], t)
    if pattern == "camo":
        # Unregelmäßige Flecken aus überlagerten Sinuswellen (bei jedem Bild gleich)
        noise = math.sin(i * 1.7 + 0.5) + math.sin(i * 0.63 + 2.0) * 0.8
        return colors[int((noise + 1.8) / 3.6 * len(colors)) % len(colors)]
    if pattern == "gold":
        base = lerp_color(colors[1], colors[2], abs(math.sin(t * 6)) * 0.5)
        # Glanz, der über die Rute wandert
        shine = (time * 0.6) % 1.6 - 0.3
        return lerp_color(base, colors[0], max(0.0, 1 - abs(t - shine) * 9))
    # "antimatter": pulsierende Wellen in Lila und Magenta
    wave = 0.5 + 0.5 * math.sin(t * 14 - time * 6)
    return lerp_color(colors[0], colors[1] if wave < 0.75 else colors[2], wave)


def draw_rod(surface, start, end, width, skin, time=0.0):
    """Zeichnet ein gerades Rutenstück von `start` nach `end` im Muster des Skins."""
    sx, sy = start
    ex, ey = end
    length = math.hypot(ex - sx, ey - sy)
    if skin["pattern"] == "antimatter":
        # Dunkle Aura unter der Rute
        pygame.draw.line(surface, (60, 10, 90), start, end, width + 4)
    count = max(2, int(length / 5))
    for i in range(count):
        t0, t1 = i / count, (i + 1) / count
        color = _segment_color(skin, (t0 + t1) / 2, i, time)
        pygame.draw.line(surface, color, (lerp(sx, ex, t0), lerp(sy, ey, t0)),
                         (lerp(sx, ex, t1), lerp(sy, ey, t1)), width)
    if skin["pattern"] == "antimatter":
        # Funken, die an der Rute entlang flackern
        for k in range(3):
            t = (time * 0.35 + k / 3) % 1.0
            px, py = lerp(sx, ex, t), lerp(sy, ey, t)
            radius = 1.5 + 1.5 * abs(math.sin(time * 7 + k * 2))
            pygame.draw.circle(surface, (250, 200, 255), (px, py - width), radius)


def draw_rod_preview(surface, center, skin, length=150, time=0.0):
    """Schräge Rute mit Rolle und Schnur, z. B. für den Laden oder das Skin-Fenster."""
    x, y = center
    half = length / 2
    start = (x - half * 0.85, y + half * 0.35)
    end = (x + half * 0.85, y - half * 0.35)
    mid = (lerp(start[0], end[0], 0.45), lerp(start[1], end[1], 0.45))
    draw_rod(surface, start, mid, 6, skin, time)
    draw_rod(surface, mid, end, 4, skin, time)
    pygame.draw.line(surface, (235, 235, 235), end, (end[0] + 2, end[1] + length * 0.18), 1)
    reel = (lerp(start[0], end[0], 0.14), lerp(start[1], end[1], 0.14) + 7)
    pygame.draw.circle(surface, (170, 176, 184), reel, 6)
    pygame.draw.circle(surface, (90, 96, 104), reel, 6, 1)
