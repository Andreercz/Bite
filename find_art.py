"""
Zeichnet die Fundstücke (Müll, Flaschenpost, Schatztruhe) und den Zettel aus der Flasche –
alles aus einfachen Formen, ohne Bilddateien.
"""

import math
from functools import lru_cache

import pygame

from ui import draw_text, get_font, lerp_color, wrap_text

PAPER = (238, 222, 184)
PAPER_DARK = (196, 170, 120)
INK = (70, 48, 30)


def draw_find(surface, find_id, center, size, angle=0.0):
    """Zeichnet ein Fundstück zentriert auf `center`, `size` ist die Kantenlänge in Pixeln."""
    image = render_find(find_id, int(size))
    if angle:
        image = pygame.transform.rotozoom(image, angle, 1.0)
    surface.blit(image, image.get_rect(center=center))


@lru_cache(maxsize=64)
def render_find(find_id, size):
    """Bild eines Fundstücks (wird zwischengespeichert, weil es sich nie ändert)."""
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    s = size / 100   # alle Maße unten sind für eine Größe von 100 Pixeln angegeben
    DRAWERS.get(find_id, _draw_seaweed)(surface, s)
    return surface


def _p(s, *points):
    """Punkte von der 100er-Vorlage auf die echte Größe umrechnen."""
    return [(x * s, y * s) for x, y in points]


def _r(s, x, y, w, h):
    return pygame.Rect(round(x * s), round(y * s), max(1, round(w * s)), max(1, round(h * s)))


def _draw_boot(surface, s):
    """Alter Stiefel mit Schaft, Sohle, Schnürsenkeln und einem Loch."""
    leather, dark, sole = (120, 84, 52), (78, 52, 32), (48, 36, 28)
    # Schaft und Fuß als ein Umriss
    outline = _p(s, (30, 12), (58, 12), (60, 58), (86, 64), (92, 74), (90, 84), (24, 84), (26, 50))
    pygame.draw.polygon(surface, leather, outline)
    pygame.draw.polygon(surface, dark, outline, max(1, round(2 * s)))
    # Umgeschlagener Rand oben
    pygame.draw.rect(surface, dark, _r(s, 28, 10, 32, 8), border_radius=max(1, round(3 * s)))
    # Sohle mit Absatz
    pygame.draw.rect(surface, sole, _r(s, 22, 82, 70, 8), border_radius=max(1, round(3 * s)))
    pygame.draw.rect(surface, sole, _r(s, 24, 76, 14, 10))
    # Schnürsenkel kreuz und quer
    for i in range(4):
        y = 26 + i * 9
        pygame.draw.line(surface, (220, 205, 170), (52 * s, y * s), (60 * s, (y + 6) * s), max(1, round(2 * s)))
        pygame.draw.circle(surface, (40, 30, 22), (52 * s, y * s), max(1, round(1.6 * s)))
    # Loch in der Spitze und Flicken
    pygame.draw.ellipse(surface, (40, 28, 20), _r(s, 74, 68, 9, 6))
    pygame.draw.rect(surface, (150, 112, 70), _r(s, 34, 56, 12, 10))
    pygame.draw.rect(surface, dark, _r(s, 34, 56, 12, 10), 1)


def _draw_can(surface, s):
    """Verbeulte Blechdose mit rotem Etikett und offenem Deckel."""
    metal, dark = (180, 188, 196), (110, 118, 128)
    body = _r(s, 28, 22, 44, 62)
    pygame.draw.rect(surface, metal, body)
    # Glanzstreifen
    pygame.draw.rect(surface, (225, 230, 236), _r(s, 34, 24, 6, 58))
    # Etikett
    pygame.draw.rect(surface, (200, 60, 50), _r(s, 28, 38, 44, 26))
    pygame.draw.rect(surface, (240, 210, 90), _r(s, 28, 48, 44, 5))
    # Riffel oben und unten
    for y in (28, 74, 79):
        pygame.draw.line(surface, dark, (28 * s, y * s), (72 * s, y * s), 1)
    # Ober- und Unterseite als Ellipsen (offen, man sieht hinein)
    pygame.draw.ellipse(surface, (70, 76, 84), _r(s, 28, 16, 44, 12))
    pygame.draw.ellipse(surface, dark, _r(s, 28, 16, 44, 12), max(1, round(2 * s)))
    pygame.draw.ellipse(surface, dark, _r(s, 28, 78, 44, 12))
    # Aufgebogener Deckel
    pygame.draw.ellipse(surface, (200, 206, 212), _r(s, 56, 4, 30, 14))
    pygame.draw.ellipse(surface, dark, _r(s, 56, 4, 30, 14), 1)
    # Delle
    pygame.draw.arc(surface, dark, _r(s, 50, 58, 16, 14), 0.3, 2.6, max(1, round(2 * s)))


def _draw_seaweed(surface, s):
    """Ein Büschel Seetang aus mehreren gewellten Strängen."""
    strands = [(30, (60, 130, 60)), (44, (80, 160, 70)), (56, (50, 115, 55)), (68, (90, 170, 80))]
    for i, (x0, color) in enumerate(strands):
        points = []
        for j in range(13):
            t = j / 12
            y = 92 - t * (70 + 8 * (i % 2))
            x = x0 + math.sin(t * 5 + i * 1.3) * 7 * t
            points.append((x * s, y * s))
        pygame.draw.lines(surface, lerp_color(color, (0, 0, 0), 0.35), False, points, max(2, round(7 * s)))
        pygame.draw.lines(surface, color, False, points, max(1, round(5 * s)))
        # kleine Blättchen
        for j in (4, 7, 10):
            px, py = points[j]
            side = 1 if (i + j) % 2 else -1
            pygame.draw.ellipse(surface, color, pygame.Rect(px - (12 * s if side < 0 else 0), py - 3 * s,
                                                            12 * s, 6 * s))
    # Dreck und ein Blasenhaufen unten
    pygame.draw.ellipse(surface, (90, 80, 60), _r(s, 22, 86, 56, 10))


def _draw_bottle(surface, s):
    """Glasflasche mit Korken und einem eingerollten Zettel darin, schräg liegend."""
    image = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    glass = (120, 200, 170)
    # Bauch und Hals
    pygame.draw.rect(image, (*glass, 150), _r(s, 34, 34, 32, 58), border_radius=max(2, round(10 * s)))
    pygame.draw.rect(image, (*glass, 150), _r(s, 43, 14, 14, 24))
    pygame.draw.polygon(image, (*glass, 150), _p(s, (34, 42), (43, 30), (57, 30), (66, 42)))
    # Zettel im Inneren
    pygame.draw.rect(image, PAPER, _r(s, 41, 46, 18, 36), border_radius=max(1, round(4 * s)))
    pygame.draw.line(image, PAPER_DARK, (44 * s, 50 * s), (44 * s, 78 * s), 1)
    pygame.draw.rect(image, (180, 60, 50), _r(s, 41, 60, 18, 4))   # Schleife um den Zettel
    # Glanz und Umriss
    pygame.draw.rect(image, (230, 255, 245, 160), _r(s, 38, 40, 5, 44), border_radius=max(1, round(2 * s)))
    pygame.draw.rect(image, (60, 120, 100), _r(s, 34, 34, 32, 58), max(1, round(2 * s)),
                     border_radius=max(2, round(10 * s)))
    pygame.draw.rect(image, (60, 120, 100), _r(s, 43, 14, 14, 22), max(1, round(2 * s)))
    # Korken
    pygame.draw.rect(image, (170, 120, 70), _r(s, 42, 6, 16, 12), border_radius=max(1, round(3 * s)))
    pygame.draw.rect(image, (120, 80, 45), _r(s, 42, 6, 16, 12), 1, border_radius=max(1, round(3 * s)))
    rotated = pygame.transform.rotozoom(image, -25, 1.0)
    surface.blit(rotated, rotated.get_rect(center=surface.get_rect().center))


def _draw_chest(surface, s):
    """Schatztruhe mit gewölbtem Deckel, goldenen Beschlägen und Schloss."""
    wood, dark, gold = (130, 82, 44), (82, 50, 26), (240, 195, 70)
    # Kasten
    pygame.draw.rect(surface, wood, _r(s, 14, 46, 72, 40), border_radius=max(1, round(3 * s)))
    # Deckel (Halbellipse)
    pygame.draw.ellipse(surface, wood, _r(s, 14, 22, 72, 50))
    pygame.draw.rect(surface, wood, _r(s, 14, 46, 72, 6))
    pygame.draw.line(surface, dark, (14 * s, 48 * s), (86 * s, 48 * s), max(1, round(3 * s)))
    # Holzmaserung
    for y in (60, 72):
        pygame.draw.line(surface, dark, (16 * s, y * s), (84 * s, y * s), 1)
    # Goldbeschläge
    for x in (22, 72):
        pygame.draw.rect(surface, gold, _r(s, x, 26, 6, 60))
    pygame.draw.rect(surface, gold, _r(s, 14, 82, 72, 5))
    pygame.draw.arc(surface, gold, _r(s, 14, 22, 72, 50), 0, math.pi, max(1, round(3 * s)))
    # Schloss
    pygame.draw.rect(surface, gold, _r(s, 43, 44, 14, 16), border_radius=max(1, round(3 * s)))
    pygame.draw.circle(surface, dark, (50 * s, 51 * s), max(1, round(2.5 * s)))
    pygame.draw.line(surface, dark, (50 * s, 51 * s), (50 * s, 56 * s), max(1, round(2 * s)))
    pygame.draw.rect(surface, dark, _r(s, 14, 46, 72, 40), max(1, round(2 * s)), border_radius=max(1, round(3 * s)))


DRAWERS = {
    "old_boot": _draw_boot,
    "tin_can": _draw_can,
    "seaweed": _draw_seaweed,
    "bottle": _draw_bottle,
    "treasure": _draw_chest,
}


def draw_coin(surface, center, radius):
    """Goldmünze mit Rand und Glanzpunkt (für den Schatz)."""
    x, y = center
    pygame.draw.circle(surface, (150, 105, 20), (x, y + 1), radius)
    pygame.draw.circle(surface, (255, 210, 70), (x, y), radius)
    pygame.draw.circle(surface, (255, 240, 170), (x, y), radius, max(1, radius // 4))
    pygame.draw.circle(surface, (255, 255, 230), (x - radius * 0.35, y - radius * 0.35), max(1, radius // 4))


def draw_letter(surface, rect, title, text, unfold=1.0, size=19):
    """
    Zettel aus der Flasche: altes Papier mit Titel und umgebrochenem Text.
    `unfold` (0..1) rollt den Zettel von oben nach unten auf.
    """
    height = max(16, int(rect.height * unfold))
    paper = pygame.Surface(rect.size, pygame.SRCALPHA)
    local = paper.get_rect()
    pygame.draw.rect(paper, PAPER, local, border_radius=10)
    # Verfärbte Ränder und ein paar Flecken
    pygame.draw.rect(paper, PAPER_DARK, local, 3, border_radius=10)
    pygame.draw.circle(paper, (226, 206, 160), (local.width - 40, 36), 18)
    pygame.draw.circle(paper, (230, 212, 170), (34, local.height - 30), 12)
    # Linien wie auf Briefpapier, jeweils knapp unter einer Textzeile
    for y in range(78, local.height - 30, size + 9):
        pygame.draw.line(paper, (222, 204, 160), (24, y + size + 8), (local.width - 24, y + size + 8), 1)
    # Lange Titel werden kleiner, damit sie auf den Zettel passen
    title_size = size + 7
    while title_size > 12 and get_font(title_size, True).size(title)[0] > local.width - 40:
        title_size -= 1
    draw_text(paper, title, title_size, INK, (local.centerx, 36), bold=True, shadow=False)
    y = 78
    for line in wrap_text(text, size, local.width - 56):
        draw_text(paper, line, size, INK, (28, y), anchor="topleft", shadow=False)
        y += size + 9
    surface.blit(paper, rect.topleft, pygame.Rect(0, 0, rect.width, height))
    # Die eingerollte Kante am unteren Ende, solange der Zettel noch aufgeht
    if unfold < 1.0:
        roll = pygame.Rect(rect.x - 4, rect.y + height - 10, rect.width + 8, 20)
        pygame.draw.rect(surface, PAPER_DARK, roll, border_radius=10)
        pygame.draw.rect(surface, PAPER, roll.inflate(-6, -8), border_radius=8)
