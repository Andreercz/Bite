"""
Bausteine für die Benutzeroberfläche: Schriften, Text, Buttons und das Logo.
"""

import math
from functools import lru_cache

import pygame

import settings as cfg


def lerp(a, b, t):
    """Lineare Interpolation zwischen zwei Zahlen."""
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    """Mischt zwei Farben; t=0 ergibt c1, t=1 ergibt c2."""
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))


@lru_cache(maxsize=None)
def get_font(size, bold=False, name=cfg.FONT_NAME):
    """Liefert eine Schrift. Wird gecacht, damit sie nur einmal geladen wird."""
    return pygame.font.SysFont(name, size, bold=bold)


def draw_text(surface, text, size, color, pos, anchor="center", bold=False, shadow=True):
    """
    Zeichnet einen Text. `anchor` bestimmt, welcher Punkt des Textrechtecks
    auf `pos` liegt (z. B. "center", "topleft", "midbottom").
    Gibt das Rechteck des Textes zurück.
    """
    font = get_font(size, bold)
    image = font.render(text, True, color)
    rect = image.get_rect(**{anchor: pos})
    if shadow:
        shadow_image = font.render(text, True, cfg.TEXT_SHADOW)
        surface.blit(shadow_image, rect.move(2, 2))
    surface.blit(image, rect)
    return rect


def draw_condition_icon(surface, kind, center, size=10, background=cfg.PANEL_COLOR):
    """
    Kleine Symbole für Tageszeit und Wetter:
    "sun", "moon", "Rain" (Tropfen), "Fog" (Nebelstreifen).
    `background` wird für die Mondsichel gebraucht (ausgeschnittener Teil).
    """
    x, y = center
    if kind == "sun":
        for i in range(8):
            angle = i * math.pi / 4
            start = (x + math.cos(angle) * size * 0.9, y + math.sin(angle) * size * 0.9)
            end = (x + math.cos(angle) * size * 1.35, y + math.sin(angle) * size * 1.35)
            pygame.draw.line(surface, (255, 210, 80), start, end, 2)
        pygame.draw.circle(surface, (255, 220, 100), center, size * 0.7)
    elif kind == "moon":
        pygame.draw.circle(surface, (235, 235, 210), center, size)
        pygame.draw.circle(surface, background, (x + size * 0.45, y - size * 0.3), size * 0.85)
    elif kind == "Rain":
        pygame.draw.circle(surface, (120, 180, 250), (x, y + size * 0.3), size * 0.6)
        pygame.draw.polygon(surface, (120, 180, 250),
                            [(x - size * 0.55, y + size * 0.15), (x + size * 0.55, y + size * 0.15), (x, y - size)])
    elif kind == "Fog":
        for i, width in enumerate((1.0, 0.7, 0.9)):
            yy = y - size * 0.6 + i * size * 0.6
            pygame.draw.line(surface, (200, 210, 220), (x - size * width, yy), (x + size * width, yy), 3)


def wrap_text(text, size, max_width, bold=False):
    """Bricht einen Text in Zeilen um, die höchstens `max_width` Pixel breit sind."""
    font = get_font(size, bold)
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if font.size(candidate)[0] <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# =============================================================================
# Panels, Karten und Schatten
# =============================================================================

@lru_cache(maxsize=256)
def gradient_surface(size, top, bottom, radius=0, alpha=255):
    """
    Abgerundetes Rechteck mit senkrechtem Farbverlauf (wird gecacht).
    `alpha` macht die ganze Fläche halbtransparent.
    """
    w, h = max(1, size[0]), max(1, size[1])
    column = pygame.Surface((1, 32), pygame.SRCALPHA)
    for i in range(32):
        column.set_at((0, i), (*lerp_color(top, bottom, i / 31), alpha))
    surface = pygame.transform.smoothscale(column, (w, h))
    if radius:
        # Ecken abschneiden: Maske ist innen weiß, außen durchsichtig
        mask = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius)
        surface.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return surface


@lru_cache(maxsize=64)
def _shadow_surface(size, radius, spread, strength):
    """Weicher Schatten aus mehreren übereinanderliegenden, halbtransparenten Rechtecken."""
    w, h = size[0] + spread * 2, size[1] + spread * 2
    surface = pygame.Surface((w, h), pygame.SRCALPHA)
    for i in range(spread, 0, -2):
        layer = pygame.Surface((w, h), pygame.SRCALPHA)
        alpha = int(strength * (1 - i / (spread + 1)) / (spread / 2))
        pygame.draw.rect(layer, (0, 0, 0, alpha), pygame.Rect(spread - i, spread - i, size[0] + i * 2,
                                                                size[1] + i * 2), border_radius=radius + i)
        surface.blit(layer, (0, 0))
    return surface


def draw_shadow(surface, rect, radius=12, spread=10, strength=120, offset=(0, 5)):
    """Weicher Schatten unter einem Rechteck."""
    shadow = _shadow_surface(rect.size, radius, spread, strength)
    surface.blit(shadow, (rect.x - spread + offset[0], rect.y - spread + offset[1]))


def draw_panel(surface, rect, top=cfg.PANEL_TOP, bottom=cfg.PANEL_BOTTOM, border=cfg.BUTTON_BORDER,
               radius=14, alpha=235, shadow=True, border_width=2):
    """Panel mit Schatten, Farbverlauf, heller Oberkante und Rahmen (z. B. für das HUD)."""
    if shadow:
        draw_shadow(surface, rect, radius, spread=8, strength=90, offset=(0, 4))
    surface.blit(gradient_surface(rect.size, top, bottom, radius, alpha), rect)
    # Feine helle Linie oben innen, wirkt wie Lichtkante
    highlight = lerp_color(top, (255, 255, 255), 0.25)
    pygame.draw.line(surface, highlight, (rect.x + radius, rect.y + 2), (rect.right - radius, rect.y + 2), 1)
    if border:
        pygame.draw.rect(surface, border, rect, border_width, border_radius=radius)


def draw_card(surface, rect, selected=False, accent=None, dim=False, radius=12):
    """
    Karte/Zeile in Fenstern. `accent` färbt den Rahmen (z. B. Seltenheit oder „ausgerüstet“),
    `dim` dunkelt sie ab (gesperrt / unbekannt).
    """
    if selected:
        top, bottom = cfg.CARD_SELECTED_TOP, cfg.CARD_SELECTED_BOTTOM
    else:
        top, bottom = cfg.CARD_TOP, cfg.CARD_BOTTOM
    if dim:
        top, bottom = lerp_color(top, (16, 24, 36), 0.45), lerp_color(bottom, (16, 24, 36), 0.45)
    if selected:
        draw_shadow(surface, rect, radius, spread=8, strength=110, offset=(0, 5))
    surface.blit(gradient_surface(rect.size, top, bottom, radius), rect)
    pygame.draw.line(surface, lerp_color(top, (255, 255, 255), 0.18),
                     (rect.x + radius, rect.y + 1), (rect.right - radius, rect.y + 1), 1)
    if selected:
        border, width = cfg.BUTTON_BORDER, 3
    elif accent:
        border, width = accent, 2
    else:
        border, width = lerp_color(top, (120, 150, 180), 0.5), 1
    pygame.draw.rect(surface, border, rect, width, border_radius=radius)


def draw_bar(surface, rect, fraction, color, background=(10, 18, 30)):
    """Schmaler Fortschrittsbalken mit glänzender Füllung."""
    radius = rect.height // 2
    pygame.draw.rect(surface, background, rect, border_radius=radius)
    width = int(rect.width * max(0.0, min(1.0, fraction)))
    if width > 0:
        fill = pygame.Rect(rect.x, rect.y, max(width, rect.height), rect.height)
        surface.blit(gradient_surface(fill.size, lerp_color(color, (255, 255, 255), 0.35), color, radius), fill)


def draw_key_hints(surface, hints, right, y, size=16):
    """
    Steuerungshinweise als kleine Tasten, rechtsbündig bis `right`:
    hints = [("I", "Inventory"), ("S", "Shop"), ...]
    """
    font = get_font(size, True)
    key_font = get_font(size - 2, True)
    parts = []
    for key, label in hints:
        key_w = max(22, key_font.size(key)[0] + 12)
        parts.append((key, label, key_w, font.size(label)[0]))
    total = sum(kw + 6 + lw for _, _, kw, lw in parts) + 18 * (len(parts) - 1)
    x = right - total
    for key, label, key_w, label_w in parts:
        cap = pygame.Rect(x, y - 11, key_w, 22)
        pygame.draw.rect(surface, (12, 20, 32), cap.move(0, 2), border_radius=6)
        surface.blit(gradient_surface(cap.size, (236, 242, 248), (178, 192, 206), 6), cap)
        draw_text(surface, key, size - 2, (30, 44, 60), cap.center, bold=True, shadow=False)
        draw_text(surface, label, size, cfg.TEXT_COLOR, (cap.right + 6, y), anchor="midleft", bold=True)
        x += key_w + 6 + label_w + 18


def draw_small_button(surface, rect, text, color, enabled=True, size=19):
    """
    Button für Fenster (Laden, Inventar) mit Farbverlauf und Lichtkante.
    Nicht verfügbare Buttons werden ausgegraut.
    """
    if not enabled:
        color = lerp_color(color, (70, 78, 88), 0.75)
    pygame.draw.rect(surface, cfg.BUTTON_SHADOW, rect.move(0, 3), border_radius=10)
    top = lerp_color(color, (255, 255, 255), 0.2 if enabled else 0.05)
    bottom = lerp_color(color, (0, 0, 0), 0.18)
    surface.blit(gradient_surface(rect.size, top, bottom, 10), rect)
    if enabled:
        pygame.draw.line(surface, lerp_color(top, (255, 255, 255), 0.4),
                         (rect.x + 10, rect.y + 2), (rect.right - 10, rect.y + 2), 1)
    border = cfg.BUTTON_BORDER if enabled else (120, 130, 140)
    pygame.draw.rect(surface, border, rect, 2, border_radius=10)
    text_color = cfg.TEXT_COLOR if enabled else (170, 178, 186)
    draw_text(surface, text, size, text_color, rect.center, bold=True)


class Button:
    """Ein klickbarer Button mit weich animiertem Hover-Effekt."""

    def __init__(self, text, center, callback, size=(280, 64)):
        self.text = text
        self.callback = callback
        self.rect = pygame.Rect((0, 0), size)
        self.rect.center = center
        # 0 = normal, 1 = voll hervorgehoben; wird sanft angeglichen
        self.highlight = 0.0

    def update(self, dt, selected):
        target = 1.0 if selected else 0.0
        self.highlight += (target - self.highlight) * min(1.0, dt * 12)

    def draw(self, surface):
        # Der Button wird beim Hervorheben leicht größer
        grow = int(self.highlight * 10)
        rect = self.rect.inflate(grow * 2, grow)
        # Farbe in wenigen Stufen, damit der Verlauf-Cache klein bleibt
        color = lerp_color(cfg.BUTTON_COLOR, cfg.BUTTON_HOVER, round(self.highlight * 8) / 8)

        draw_shadow(surface, rect, 16, spread=10, strength=130, offset=(0, 7))
        surface.blit(gradient_surface(rect.size, lerp_color(color, (255, 255, 255), 0.22),
                                      lerp_color(color, (0, 0, 0), 0.2), 16), rect)
        pygame.draw.line(surface, lerp_color(color, (255, 255, 255), 0.5),
                         (rect.x + 16, rect.y + 3), (rect.right - 16, rect.y + 3), 2)
        pygame.draw.rect(surface, cfg.BUTTON_BORDER, rect, 3, border_radius=16)
        draw_text(surface, self.text, 32, cfg.TEXT_COLOR, rect.center, bold=True)


class ButtonList:
    """
    Eine Gruppe von Buttons, die man mit Maus oder Tastatur
    (Pfeiltasten/W/S + Enter/Leertaste) bedienen kann.
    """

    def __init__(self, buttons):
        self.buttons = buttons
        self.selected = 0

    def handle_event(self, event):
        """Verarbeitet ein Event. Gibt True zurück, wenn ein Button ausgelöst wurde."""
        if event.type == pygame.MOUSEMOTION:
            for i, button in enumerate(self.buttons):
                if button.rect.collidepoint(event.pos):
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                if button.rect.collidepoint(event.pos):
                    button.callback()
                    return True
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.buttons)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.buttons[self.selected].callback()
                return True
        return False

    def update(self, dt):
        for i, button in enumerate(self.buttons):
            button.update(dt, i == self.selected)

    def draw(self, surface):
        for button in self.buttons:
            button.draw(surface)


class Logo:
    """Das große, sanft schaukelnde „Bite!“-Logo für das Hauptmenü."""

    def __init__(self, text, size, color=cfg.LOGO_COLOR, outline=cfg.LOGO_OUTLINE):
        font = get_font(size, True, cfg.LOGO_FONT_NAME)
        main = font.render(text, True, color)
        outline = font.render(text, True, outline)
        shadow = font.render(text, True, (0, 0, 0))
        shadow.set_alpha(90)

        pad = 16
        w, h = main.get_size()
        self.surface = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
        # Weicher Schatten nach unten rechts
        self.surface.blit(shadow, (pad + 7, pad + 9))
        # Kontur: den Text ringsherum versetzt in der Konturfarbe zeichnen
        for angle in range(0, 360, 30):
            dx = round(math.cos(math.radians(angle)) * 5)
            dy = round(math.sin(math.radians(angle)) * 5)
            self.surface.blit(outline, (pad + dx, pad + dy))
        self.surface.blit(main, (pad, pad))
        self.time = 0.0

    def update(self, dt):
        self.time += dt

    def draw(self, surface, center, scale=1.0):
        # Leichtes Auf-und-ab-Wippen und Schaukeln, wie ein Schwimmer im Wasser
        bob = math.sin(self.time * 1.6) * 6 * scale
        angle = math.sin(self.time * 1.1) * 2.5
        image = pygame.transform.rotozoom(self.surface, angle, scale)
        rect = image.get_rect(center=(center[0], center[1] + bob))
        surface.blit(image, rect)


class Toast:
    """
    Kurze Meldung in der Bildschirmmitte oben (z. B. „It got away...“),
    die sanft erscheint, leicht nach oben schwebt und wieder ausblendet.
    """

    FADE = 0.4  # Sekunden für Ein- und Ausblenden

    def __init__(self, center):
        self.center = center
        self.image = None
        self.timer = 0.0
        self.duration = 0.0

    def show(self, text, color=cfg.TEXT_COLOR, duration=2.2, size=40):
        font = get_font(size, True)
        main = font.render(text, True, color)
        shadow = font.render(text, True, cfg.TEXT_SHADOW)
        # Halbtransparenter dunkler Hintergrund, damit der Text auf hellem Himmel lesbar bleibt
        pad_x, pad_y = 28, 10
        self.image = pygame.Surface((main.get_width() + pad_x * 2, main.get_height() + pad_y * 2),
                                    pygame.SRCALPHA)
        self.image.blit(gradient_surface(self.image.get_size(), cfg.PANEL_TOP, cfg.PANEL_BOTTOM, 16, 200), (0, 0))
        pygame.draw.rect(self.image, (*color, 160), self.image.get_rect(), 2, border_radius=16)
        self.image.blit(shadow, (pad_x + 2, pad_y + 2))
        self.image.blit(main, (pad_x, pad_y))
        self.timer = 0.0
        self.duration = duration

    def update(self, dt):
        if self.image is not None:
            self.timer += dt
            if self.timer >= self.duration:
                self.image = None

    def draw(self, surface):
        if self.image is None:
            return
        # Deckkraft: am Anfang einblenden, am Ende ausblenden
        fade_in = min(1.0, self.timer / self.FADE)
        fade_out = min(1.0, (self.duration - self.timer) / self.FADE)
        self.image.set_alpha(int(255 * min(fade_in, fade_out)))
        rise = self.timer * 10
        rect = self.image.get_rect(center=(self.center[0], self.center[1] - rise))
        surface.blit(self.image, rect)
