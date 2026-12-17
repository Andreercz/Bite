"""
Zeichnet das Aquarium: Wasser, Sandboden, Glas, Dekoration und Luftblasen –
alles aus einfachen Formen, ohne Bilddateien. Die Dekorationen werden auch im
Laden als kleine Vorschau benutzt (Parameter `scale`).
"""

import math
import random

import pygame

from find_art import draw_find
from ui import gradient_surface, lerp_color

WATER_TOP = (70, 150, 200)
WATER_BOTTOM = (20, 60, 110)
SAND = (214, 190, 140)
SAND_DARK = (180, 155, 105)
GLASS = (200, 235, 250)


def draw_tank_background(surface, rect, time):
    """Wasser mit Lichtstrahlen von oben, sanft gewellter Sandboden (Höhe 46 Pixel)."""
    surface.blit(gradient_surface(rect.size, WATER_TOP, WATER_BOTTOM, 14), rect)
    # Lichtstrahlen, die langsam hin und her wandern
    rays = pygame.Surface(rect.size, pygame.SRCALPHA)
    for i in range(5):
        x = rect.width * (0.12 + i * 0.2) + math.sin(time * 0.3 + i) * 30
        points = [(x - 18, 0), (x + 18, 0), (x + 70, rect.height), (x - 10, rect.height)]
        pygame.draw.polygon(rays, (255, 255, 255, 16), points)
    surface.blit(rays, rect)
    # Sandboden mit kleinen Hügeln und Körnern
    floor = floor_y(rect)
    points = [(rect.x, rect.bottom)]
    for i in range(41):
        x = rect.x + rect.width * i / 40
        points.append((x, floor + math.sin(i * 0.7) * 4 + math.sin(i * 0.23) * 5))
    points.append((rect.right, rect.bottom))
    pygame.draw.polygon(surface, SAND, points)
    rng = random.Random(7)
    for _ in range(rect.width // 6):
        x = rect.x + rng.uniform(6, rect.width - 6)
        y = rng.uniform(floor + 8, rect.bottom - 6)
        pygame.draw.circle(surface, SAND_DARK, (x, y), rng.choice((1, 1, 2)))


def floor_y(rect):
    """y-Koordinate des Sandbodens."""
    return rect.bottom - 46


def draw_tank_glass(surface, rect, color):
    """Glasscheibe darüber: Glanzstreifen und ein Rahmen in der Farbe des Tanks."""
    shine = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.polygon(shine, (255, 255, 255, 22), [(40, 0), (110, 0), (30, rect.height), (-40, rect.height)])
    pygame.draw.polygon(shine, (255, 255, 255, 14), [(130, 0), (150, 0), (70, rect.height), (50, rect.height)])
    surface.blit(shine, rect)
    pygame.draw.rect(surface, lerp_color(color, (20, 30, 40), 0.5), rect.inflate(10, 10), 6, border_radius=18)
    pygame.draw.rect(surface, GLASS, rect, 2, border_radius=14)
    # Wasseroberfläche oben
    pygame.draw.line(surface, (190, 230, 250), (rect.x + 10, rect.y + 14), (rect.right - 10, rect.y + 14), 2)


# =============================================================================
# Dekoration
# =============================================================================

def draw_decoration(surface, decoration, base, scale=1.0, time=0.0):
    """Zeichnet eine Dekoration; `base` ist der Mittelpunkt ihrer Unterkante (am Boden)."""
    DRAWERS[decoration["kind"]](surface, base, scale, time, decoration["color"])


def _draw_seagrass(surface, base, s, time, color):
    """Büschel aus schmalen Halmen, die in der Strömung schwanken."""
    bx, by = base
    for i in range(7):
        x0 = bx - 30 * s + i * 10 * s
        height = (60 + (i * 37) % 40) * s
        shade = lerp_color(color, (20, 60, 30), (i % 3) * 0.2)
        points = []
        for j in range(9):
            t = j / 8
            sway = math.sin(time * 1.6 + i * 0.8 + t * 2) * 10 * s * t
            points.append((x0 + sway, by - height * t))
        pygame.draw.lines(surface, shade, False, points, max(2, round(4 * s)))


def _draw_kelp(surface, base, s, time, color):
    """Hoher Seetang mit breiten Blättern."""
    bx, by = base
    for k, offset in enumerate((-16, 0, 16)):
        height = (230 - k * 30) * s
        points = []
        for j in range(15):
            t = j / 14
            x = bx + offset * s + math.sin(time * 1.1 + t * 4 + k) * 14 * s * t
            points.append((x, by - height * t))
        dark = lerp_color(color, (20, 40, 10), 0.4)
        pygame.draw.lines(surface, dark, False, points, max(2, round(6 * s)))
        pygame.draw.lines(surface, color, False, points, max(1, round(4 * s)))
        for j in range(3, 14, 3):
            px, py = points[j]
            side = 1 if (j // 3 + k) % 2 else -1
            leaf = pygame.Rect(0, 0, 24 * s, 9 * s)
            leaf.center = (px + side * 11 * s, py)
            pygame.draw.ellipse(surface, color, leaf)
            pygame.draw.ellipse(surface, dark, leaf, 1)


def _draw_pebbles(surface, base, s, time, color):
    """Ein Häufchen bunter, runder Kiesel."""
    bx, by = base
    stones = [(-34, 0, 18, (200, 150, 110)), (-14, -2, 20, (150, 170, 200)), (8, 0, 16, (230, 210, 170)),
              (26, -1, 19, (170, 120, 140)), (-24, -10, 14, (120, 160, 130)), (16, -11, 15, (210, 180, 120)),
              (-4, -14, 13, (180, 190, 210))]
    for dx, dy, w, c in stones:
        rect = pygame.Rect(0, 0, w * s, w * 0.65 * s)
        rect.midbottom = (bx + dx * s, by + dy * s + 4 * s)
        pygame.draw.ellipse(surface, c, rect)
        pygame.draw.ellipse(surface, lerp_color(c, (0, 0, 0), 0.35), rect, 1)
        pygame.draw.ellipse(surface, lerp_color(c, (255, 255, 255), 0.5),
                            (rect.x + rect.width * 0.25, rect.y + rect.height * 0.2, rect.width * 0.3,
                             rect.height * 0.25))


def _draw_rock(surface, base, s, time, color):
    """Großer Stein mit Moos und einer dunklen Höhle."""
    bx, by = base
    points = [(-70, 4), (-62, -40), (-30, -78), (10, -86), (48, -60), (70, -20), (74, 4)]
    points = [(bx + x * s, by + y * s) for x, y in points]
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, lerp_color(color, (255, 255, 255), 0.25),
                        [(bx - 30 * s, by - 76 * s), (bx + 8 * s, by - 84 * s), (bx - 10 * s, by - 60 * s)])
    pygame.draw.polygon(surface, lerp_color(color, (0, 0, 0), 0.45), points, max(1, round(2 * s)))
    # Höhle
    pygame.draw.ellipse(surface, (30, 34, 44), (bx - 10 * s, by - 34 * s, 40 * s, 32 * s))
    # Moos
    for dx, dy, r in ((-40, -60, 10), (-26, -72, 8), (30, -58, 9), (-58, -30, 7)):
        pygame.draw.circle(surface, (90, 140, 70), (bx + dx * s, by + dy * s), r * s)


def _draw_coral(surface, base, s, time, color):
    """Verzweigte Koralle mit runden Spitzen."""
    bx, by = base
    dark = lerp_color(color, (80, 20, 40), 0.4)

    def branch(x, y, angle, length, depth):
        x2 = x + math.cos(angle) * length
        y2 = y - math.sin(angle) * length
        pygame.draw.line(surface, dark, (x, y), (x2, y2), max(2, round((depth + 2) * 2.4 * s)))
        pygame.draw.line(surface, color, (x, y), (x2, y2), max(1, round((depth + 2) * 1.8 * s)))
        if depth == 0:
            pygame.draw.circle(surface, lerp_color(color, (255, 255, 255), 0.35), (x2, y2), max(2, round(5 * s)))
            return
        sway = math.sin(time * 1.2 + depth) * 0.04
        branch(x2, y2, angle + 0.45 + sway, length * 0.72, depth - 1)
        branch(x2, y2, angle - 0.4 + sway, length * 0.7, depth - 1)

    branch(bx, by, math.pi / 2, 44 * s, 3)


def _draw_chest(surface, base, s, time, color):
    """Schatztruhe. Wenn sie sich öffnet (siehe chest_open), leuchtet sie golden."""
    bx, by = base
    size = 100 * s
    if chest_open(time):
        glow = pygame.Surface((int(size * 1.4), int(size)), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (*color, 70), glow.get_rect())
        surface.blit(glow, glow.get_rect(center=(bx, by - size * 0.55)))
    draw_find(surface, "treasure", (bx, by - size * 0.4), size)


def chest_open(time):
    """Die Truhe öffnet sich alle 7 Sekunden für 1,8 Sekunden."""
    return time % 7.0 < 1.8


DRAWERS = {
    "seagrass": _draw_seagrass,
    "kelp": _draw_kelp,
    "pebbles": _draw_pebbles,
    "rock": _draw_rock,
    "coral": _draw_coral,
    "chest": _draw_chest,
}


def draw_tank_icon(surface, center, color, scale=1.0):
    """Kleines Aquarium-Symbol für den Laden: Glasbecken mit Wasser, Sand und einem Fischchen."""
    x, y = center
    w, h = 64 * scale, 46 * scale
    rect = pygame.Rect(0, 0, w, h)
    rect.center = (x, y)
    surface.blit(gradient_surface(rect.size, lerp_color(color, (255, 255, 255), 0.2), color, 6), rect)
    pygame.draw.rect(surface, SAND, (rect.x + 2, rect.bottom - 9 * scale, rect.width - 4, 7 * scale))
    pygame.draw.line(surface, (60, 140, 70), (rect.x + 12 * scale, rect.bottom - 8 * scale),
                     (rect.x + 9 * scale, rect.y + 16 * scale), 2)
    pygame.draw.ellipse(surface, (255, 150, 60), (x - 4 * scale, y - 6 * scale, 16 * scale, 9 * scale))
    pygame.draw.polygon(surface, (255, 150, 60), [(x - 4 * scale, y - 1.5 * scale), (x - 11 * scale, y - 7 * scale),
                                                   (x - 11 * scale, y + 4 * scale)])
    pygame.draw.rect(surface, GLASS, rect, 2, border_radius=6)
    pygame.draw.rect(surface, (60, 70, 80), (rect.x - 3, rect.y - 4, rect.width + 6, 5), border_radius=2)


# =============================================================================
# Luftblasen
# =============================================================================

class Bubbles:
    """Aufsteigende Luftblasen, die leicht hin und her wackeln und an der Oberfläche platzen."""

    def __init__(self):
        self.items = []   # [x, y, Radius, Geschwindigkeit, Phase]

    def spawn(self, x, y, count=1, size=1.0):
        for _ in range(count):
            self.items.append([x + random.uniform(-6, 6), y, random.uniform(2, 5) * size,
                               random.uniform(40, 80), random.uniform(0, math.tau)])

    def update(self, dt, top):
        for bubble in self.items:
            bubble[1] -= bubble[3] * dt
            bubble[4] += dt * 3
        self.items = [b for b in self.items if b[1] > top]

    def draw(self, surface):
        for x, y, radius, _, phase in self.items:
            pos = (x + math.sin(phase) * 3, y)
            pygame.draw.circle(surface, (215, 240, 255), pos, radius, 1)
            pygame.draw.circle(surface, (255, 255, 255), (pos[0] - radius * 0.35, pos[1] - radius * 0.35),
                               max(1, radius * 0.3))
