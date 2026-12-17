"""
Zeichnet Fische nur mit Pygame-Formen – anhand der Daten aus fish_data.py
(Form, Muster, Farben). Fertige Bilder werden zwischengespeichert.
Mutierte Fische (siehe mutation_data.py) bekommen andere Farben und
zusätzlich animierte Effekte (Glitzern, Leuchten, Partikel).
"""

import math
import random

import pygame

from mutation_data import MUTATION_BY_ID
from ui import lerp_color

# Körperformen: Höhe im Verhältnis zur Länge, Art und Spreizung der Schwanzflosse
SHAPES = {
    "normal": {"height": 0.40, "tail": "fork", "spread": 1.0},
    "round": {"height": 0.62, "tail": "fan", "spread": 0.7},
    "long": {"height": 0.24, "tail": "fan", "spread": 1.0},
    "eel": {"height": 0.15, "tail": None, "spread": 0},
}

# Anzeigelänge je Form, damit runde und lange Fische optisch gleich groß wirken
DISPLAY_FACTOR = {"normal": 1.0, "round": 0.8, "long": 1.15, "eel": 1.25}

_cache = {}
_glow_cache = {}


def display_length(fish, base):
    """Passende Zeichenlänge für einen Fisch, ausgehend von einer Grundlänge."""
    return int(base * DISPLAY_FACTOR[fish["shape"]])


def render_fish(fish, length, silhouette=None, mutation=None):
    """
    Liefert eine Fläche mit dem Fisch (Blickrichtung rechts).
    `length` ist die Länge in Pixeln. Mit `silhouette` (Farbe) wird nur der
    einfarbige Umriss gezeichnet, z. B. für unentdeckte Fische im Lexikon.
    `mutation` (id oder None) färbt den Fisch um – ohne die animierten Effekte.
    """
    key = (fish["id"], int(length), silhouette, mutation)
    if key not in _cache:
        image = _draw(fish, int(length), MUTATION_BY_ID.get(mutation))
        if silhouette is not None:
            mask = pygame.mask.from_surface(image)
            image = mask.to_surface(setcolor=(*silhouette, 255), unsetcolor=(0, 0, 0, 0))
        _cache[key] = image
    return _cache[key]


def draw_fish(surface, fish, center, length, angle=0.0, silhouette=None, mutation=None):
    """
    Zeichnet den Fisch zentriert auf `center`, optional gedreht (Grad, gegen den Uhrzeigersinn).
    Mutierte Fische werden mit ihren animierten Effekten gezeichnet.
    """
    if mutation in MUTATION_BY_ID and silhouette is None:
        image = fish_image(fish, length, mutation)
    else:
        image = render_fish(fish, length, silhouette)
    if angle:
        image = pygame.transform.rotozoom(image, angle, 1.0)
    surface.blit(image, image.get_rect(center=center))


def fish_image(fish, length, mutation=None):
    """Bild eines Fisches (Blickrichtung rechts) – mutierte Fische samt animierter Effekte."""
    if mutation in MUTATION_BY_ID:
        return _mutation_frame(fish, int(length), mutation, pygame.time.get_ticks() / 1000)
    return render_fish(fish, length)


def _draw(fish, length, mutation=None):
    """Baut das Bild eines Fisches Schicht für Schicht auf (`mutation`: Daten der Mutation oder None)."""
    if mutation is not None:
        # Mutation: gleiche Form und gleiches Muster, aber eigene Farben
        fish = {**fish, "color": mutation["body"], "belly": mutation["belly"], "pattern_color": mutation["pattern"]}
    shape = SHAPES[fish["shape"]]
    has_tail = shape["tail"] is not None
    color = fish["color"]
    fin_color = lerp_color(color, (0, 0, 0), 0.3)
    outline = lerp_color(color, (0, 0, 0), 0.55)

    body_len = length * (0.8 if has_tail else 1.0)
    body_h = max(6, length * shape["height"])
    pad = 4
    width = int(length + pad * 2)
    height = int(body_h * 1.8 + pad * 2)
    cy = height / 2

    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    body = pygame.Rect(0, 0, int(body_len), int(body_h))
    body.midright = (width - pad, int(cy))

    # --- Flossen (hinter dem Körper) ---------------------------------------
    if has_tail:
        base_x = body.left + body_len * 0.1
        tip_x = pad
        spread = body_h * shape["spread"]
        if shape["tail"] == "fork":
            tail = [(base_x, cy), (tip_x, cy - spread * 0.62),
                    (tip_x + (base_x - tip_x) * 0.45, cy), (tip_x, cy + spread * 0.62)]
        else:
            tail = [(base_x, cy - spread * 0.12), (tip_x, cy - spread * 0.5),
                    (tip_x, cy + spread * 0.5), (base_x, cy + spread * 0.12)]
        pygame.draw.polygon(surface, fin_color, tail)
        pygame.draw.polygon(surface, outline, tail, 1)

    is_eel = fish["shape"] == "eel"
    if is_eel:
        # Durchgehender Flossensaum am Rücken und Bauch
        pygame.draw.polygon(surface, fin_color, _eel_outline(body, body_h, 1.45))
    else:
        # Rückenflosse und Bauchflosse
        top, bottom, cx = body.top, body.bottom, body.centerx
        dorsal = [(cx - body_len * 0.22, top + body_h * 0.12), (cx + body_len * 0.12, top + body_h * 0.08),
                  (cx - body_len * 0.12, top - body_h * 0.38)]
        pelvic = [(cx - body_len * 0.02, bottom - body_h * 0.1), (cx + body_len * 0.14, bottom - body_h * 0.1),
                  (cx + body_len * 0.0, bottom + body_h * 0.22)]
        for fin in (dorsal, pelvic):
            pygame.draw.polygon(surface, fin_color, fin)
            pygame.draw.polygon(surface, outline, fin, 1)

    # --- Körper ---------------------------------------------------------------
    # Normale Fische sind Ellipsen, Aale ein sich zum Schwanz verjüngendes Polygon
    def draw_body(target, body_color, width_px=0):
        if is_eel:
            pygame.draw.polygon(target, body_color, _eel_outline(body, body_h), width_px)
        else:
            pygame.draw.ellipse(target, body_color, body, width_px)

    draw_body(surface, color)

    # Bauch und Muster auf eigener Ebene, die anschließend auf die Körperform
    # zugeschnitten wird (Multiplikation mit einer Körper-Maske)
    detail = pygame.Surface((width, height), pygame.SRCALPHA)
    belly = pygame.Rect(body.left, body.centery + body_h * 0.05, body.width, body_h * 0.6)
    pygame.draw.ellipse(detail, fish["belly"], belly)
    _draw_pattern(detail, fish, body, body_h)

    body_mask = pygame.Surface((width, height), pygame.SRCALPHA)
    draw_body(body_mask, (255, 255, 255, 255))
    if mutation is not None and mutation["id"] == "golden":
        # Goldener Glanz: heller Schimmer oben auf dem Rücken und ein schräger Lichtstreif
        shine = pygame.Rect(body.left + body.width * 0.25, body.top + body_h * 0.08, body.width * 0.6, body_h * 0.3)
        pygame.draw.ellipse(detail, (255, 250, 215), shine)
        streak_x = body.left + body.width * 0.62
        pygame.draw.polygon(detail, (255, 245, 200), [
            (streak_x, body.top), (streak_x + body_len * 0.07, body.top),
            (streak_x - body_len * 0.05, body.bottom), (streak_x - body_len * 0.12, body.bottom)])
    detail.blit(body_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    surface.blit(detail, (0, 0))

    draw_body(surface, outline, 2 if length >= 60 else 1)

    # Barteln (Bartfäden) für Welse und Störe
    if fish.get("whiskers"):
        root = (body.right - body_len * 0.04, cy + body_h * 0.15)
        for forward, down in ((0.06, 0.55), (0.0, 0.75)):
            end = (root[0] + body_len * forward, root[1] + body_h * down)
            pygame.draw.line(surface, outline, root, end, max(1, int(length / 80)))

    # --- Kopf: Kiemenbogen, Auge, Maul ---------------------------------------------
    head_x = body.right - body_len * 0.27
    if fish["shape"] != "eel":
        gill = pygame.Rect(0, 0, body_h * 0.5, body_h * 0.75)
        gill.center = (head_x, cy)
        pygame.draw.arc(surface, outline, gill, -1.2, 1.2, max(1, int(length / 90)))
    eye_r = max(2, body_h * (0.1 if fish["shape"] != "eel" else 0.18))
    eye = (body.right - body_len * (0.12 if fish["shape"] != "eel" else 0.06), cy - body_h * 0.12)
    eye_color = (mutation or {}).get("eye", (20, 20, 25))
    pygame.draw.circle(surface, (255, 255, 255), eye, eye_r)
    pygame.draw.circle(surface, eye_color, eye, eye_r * 0.55)
    mouth_y = cy + body_h * 0.12
    pygame.draw.line(surface, outline, (body.right - 2, mouth_y), (body.right - body_len * 0.06, mouth_y),
                     max(1, int(length / 100)))
    return surface


def _eel_outline(body, body_h, scale=1.0):
    """
    Umriss eines Aals: vorne runder Kopf, nach hinten spitz zulaufend,
    mit einer leichten Schlängelung.
    """
    steps = 24
    top, bottom = [], []
    for i in range(steps + 1):
        t = i / steps                      # 0 = Schwanzspitze, 1 = Kopf
        x = body.left + body.width * t
        # Dicke: hinten dünn, vorne voll, am Kopf wieder abgerundet
        thickness = math.sin(math.pi / 2 * min(1.0, t * 1.4)) * (0.15 + 0.85 * t ** 0.4)
        if t > 0.92:
            thickness *= math.sqrt(max(0.0, 1 - ((t - 0.92) / 0.08) ** 2))
        half = body_h / 2 * thickness * scale
        wave = math.sin(t * math.pi * 3) * body_h * 0.18 * (1 - t)
        top.append((x, body.centery + wave - half))
        bottom.append((x, body.centery + wave + half))
    return top + bottom[::-1]


def _draw_pattern(layer, fish, body, body_h):
    """Zeichnet das Muster (Streifen, Punkte, Seitenlinie) auf die Detail-Ebene."""
    pattern = fish["pattern"]
    color = fish["pattern_color"]
    # Fester Zufall pro Fischart, damit die Punkte immer gleich aussehen
    rng = random.Random(fish["id"])

    if pattern == "stripes":
        count = 5
        for i in range(count):
            x = body.left + body.width * (0.2 + 0.6 * i / (count - 1))
            w = max(2, body.width * 0.06)
            pygame.draw.rect(layer, color, (x - w / 2, body.top, w, body_h * 0.75), border_radius=int(w / 2))
    elif pattern == "spots":
        for _ in range(14):
            x = body.left + body.width * rng.uniform(0.15, 0.85)
            y = body.top + body_h * rng.uniform(0.1, 0.7)
            r = max(1.5, body_h * rng.uniform(0.06, 0.13))
            pygame.draw.circle(layer, color, (x, y), r)
    elif pattern == "line":
        line = pygame.Rect(body.left, body.centery - body_h * 0.1, body.width, max(2, body_h * 0.16))
        pygame.draw.ellipse(layer, color, line)


# =============================================================================
# Animierte Effekte für mutierte Fische
# =============================================================================

def _margin(length):
    """Rand um das Fischbild, damit Leuchten und Partikel Platz haben."""
    return int(length * 0.14) + 6


def _glow(fish, length, mutation):
    """Weicher Schein in der Farbe der Mutation rund um den Fisch (zwischengespeichert)."""
    key = (fish["id"], length, mutation["id"])
    if key not in _glow_cache:
        base = render_fish(fish, length, mutation=mutation["id"])
        margin = _margin(length)
        size = (base.get_width() + margin * 2, base.get_height() + margin * 2)
        shape = pygame.mask.from_surface(base).to_surface(setcolor=(*mutation["color"], 255),
                                                           unsetcolor=(0, 0, 0, 0))
        glow = pygame.Surface(size, pygame.SRCALPHA)
        glow.blit(shape, (margin, margin))
        # Weichzeichnen: stark verkleinern und wieder vergrößern
        small = (max(1, size[0] // 8), max(1, size[1] // 8))
        glow = pygame.transform.smoothscale(pygame.transform.smoothscale(glow, small), size)
        _glow_cache[key] = glow
    return _glow_cache[key]


def _draw_star(surface, center, radius, color):
    """Kleines vierzackiges Funkeln."""
    x, y = center
    thin = max(1.0, radius * 0.28)
    pygame.draw.polygon(surface, color, [(x, y - radius), (x + thin, y), (x, y + radius), (x - thin, y)])
    pygame.draw.polygon(surface, color, [(x - radius, y), (x, y - thin), (x + radius, y), (x, y + thin)])


def _mutation_frame(fish, length, mutation_id, t):
    """Fischbild samt animierten Effekten der Mutation für den Zeitpunkt `t` (Sekunden)."""
    mutation = MUTATION_BY_ID[mutation_id]
    base = render_fish(fish, length, mutation=mutation_id)
    margin = _margin(length)
    w, h = base.get_width(), base.get_height()
    frame = pygame.Surface((w + margin * 2, h + margin * 2), pygame.SRCALPHA)
    # Fester Zufall pro Fischart, damit die Effekte an denselben Stellen bleiben
    rng = random.Random(f"{fish['id']}-{mutation_id}")
    scale = max(1.0, length / 60)

    if mutation_id == "glowing":
        # Pulsierender Schein hinter dem Fisch
        glow = _glow(fish, length, mutation)
        glow.set_alpha(int(170 + 85 * math.sin(t * 3)))
        for _ in range(3):
            frame.blit(glow, (0, 0))
    frame.blit(base, (margin, margin))

    if mutation_id == "golden":
        # Funkelnde Sterne, die nacheinander aufblitzen
        for _ in range(5):
            x = margin + w * rng.uniform(0.15, 0.95)
            y = margin + h * rng.uniform(0.15, 0.6)
            phase = rng.uniform(0, math.tau)
            sparkle = max(0.0, math.sin(t * 2.6 + phase)) ** 4
            if sparkle > 0.05:
                _draw_star(frame, (x, y), (2 + 5 * sparkle) * scale, (255, 252, 225))
    elif mutation_id == "glowing":
        # Leuchtende Teilchen steigen vom Fisch auf und werden dabei kleiner
        for _ in range(7):
            x = margin + w * rng.uniform(0.1, 0.9)
            speed = rng.uniform(0.35, 0.6)
            age = (t * speed + rng.random()) % 1.0
            y = margin + h * 0.5 - age * (h * 0.5 + margin * 0.9)
            x += math.sin(t * 2 + x) * 3 * scale
            radius = (1 - age) * 2.6 * scale
            if radius >= 0.8:
                color = lerp_color(mutation["pattern"], mutation["color"], age)
                pygame.draw.circle(frame, color, (x, y), radius)
    return frame
