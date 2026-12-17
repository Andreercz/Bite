"""
Der Schwarzmarkt-Stand in der Szene: eine kleine Pfahlhütte am Horizont mit einem
Händler, lila Laterne und „$“-Schild. Fährt man mit der Maus darüber, leuchtet sie auf –
ein Klick öffnet das Schwarzmarkt-Fenster (das Öffnen passiert in states.py).
"""

import math

import pygame

import settings as cfg
from market_data import UNLOCK_LEVEL
from ui import draw_panel, draw_text, lerp

WL = cfg.WATER_LEVEL
GLOW_COLOR = (200, 120, 255)


class MarketStall:
    X = 1060           # Mitte der Hütte
    WIDTH = 124
    HEIGHT = 128

    def __init__(self):
        self.time = 0.0
        self.hovered = False   # Maus gerade über der Hütte? (wird von states.py gesetzt)
        self.locked = False    # Angler-Level noch zu niedrig? (wird von states.py gesetzt)
        self.highlight = 0.0   # weich animiertes Aufleuchten 0..1
        self.glow = self._make_glow(60)

    @staticmethod
    def _make_glow(radius):
        """Weicher, runder Lichtschein der Laterne."""
        surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -3):
            alpha = int(70 * (1 - r / radius) ** 1.6)
            pygame.draw.circle(surface, (*GLOW_COLOR, alpha), (radius, radius), r)
        return surface

    @property
    def rect(self):
        """Klickfläche in Bildschirm-Koordinaten."""
        return pygame.Rect(self.X - self.WIDTH // 2, WL - 112, self.WIDTH, self.HEIGHT)

    def update(self, dt):
        self.time += dt
        target = 1.0 if self.hovered else 0.0
        self.highlight += (target - self.highlight) * min(1.0, dt * 10)

    def lantern_pos(self):
        """Laterne schaukelt leicht am Dachvorsprung."""
        sway = math.sin(self.time * 1.8) * 0.18
        top = (self.X - 50, WL - 74)
        return top, (top[0] + math.sin(sway) * 16, top[1] + math.cos(sway) * 16)

    # --- auf der Welt-Ebene (wird mitbeleuchtet) -----------------------------------

    def draw(self, surface):
        x = self.X
        wood, wood_dark = (86, 62, 58), (58, 40, 40)

        # Pfähle (der untere Teil wird später vom Wasser verdeckt)
        for px in (x - 46, x - 16, x + 16, x + 46):
            pygame.draw.rect(surface, wood_dark, (px - 3, WL - 22, 6, 40))
        pygame.draw.rect(surface, wood, (x - 58, WL - 24, 116, 7))
        pygame.draw.rect(surface, wood_dark, (x - 58, WL - 18, 116, 2))

        # Hütte mit Brettern
        body = pygame.Rect(x - 42, WL - 74, 84, 51)
        pygame.draw.rect(surface, (70, 50, 60), body)
        for bx in range(body.x + 12, body.right, 14):
            pygame.draw.line(surface, (54, 38, 48), (bx, body.y + 2), (bx, body.bottom), 1)

        # Verkaufsfenster mit Theke und dem Händler darin
        window = pygame.Rect(x - 32, WL - 64, 42, 26)
        pygame.draw.rect(surface, (24, 14, 30), window)
        hood = (60, 40, 85)
        head = (window.centerx, window.bottom - 9)
        pygame.draw.circle(surface, hood, head, 10)
        pygame.draw.polygon(surface, hood, [(head[0] - 10, head[1]), (head[0], head[1] - 16), (head[0] + 10, head[1])])
        pygame.draw.ellipse(surface, (16, 8, 20), (head[0] - 6, head[1] - 5, 12, 11))
        if (self.time % 4) < 3.85:  # ab und zu blinzeln
            for dx in (-3, 3):
                pygame.draw.circle(surface, (255, 220, 140), (head[0] + dx, head[1]), 1)
        pygame.draw.rect(surface, (110, 80, 64), (window.x - 4, window.bottom - 2, window.width + 8, 5))

        # „$“-Schild an der Hütte
        sign = pygame.Rect(x + 15, WL - 64, 22, 20)
        pygame.draw.rect(surface, (40, 24, 50), sign, border_radius=3)
        pygame.draw.rect(surface, (150, 90, 200), sign, 1, border_radius=3)
        draw_text(surface, "$", 16, (230, 180, 255), sign.center, bold=True, shadow=False)

        # Dach mit Überstand
        roof = [(x - 56, WL - 72), (x, WL - 104), (x + 56, WL - 72)]
        pygame.draw.polygon(surface, (62, 30, 82), roof)
        pygame.draw.line(surface, (90, 50, 115), roof[0], roof[1], 3)
        pygame.draw.line(surface, (40, 18, 54), roof[1], roof[2], 3)

        # Wimpel auf der Dachspitze
        wave = math.sin(self.time * 4) * 3
        pygame.draw.line(surface, wood_dark, (x, WL - 104), (x, WL - 120), 2)
        pygame.draw.polygon(surface, (160, 70, 200), [(x, WL - 120), (x + 14, WL - 116 + wave), (x, WL - 112)])

        # Laterne
        top, lamp = self.lantern_pos()
        pygame.draw.line(surface, (40, 30, 30), top, lamp, 1)
        pygame.draw.rect(surface, (40, 30, 40), (lamp[0] - 4, lamp[1], 8, 10), border_radius=2)
        pygame.draw.rect(surface, (220, 160, 255), (lamp[0] - 2, lamp[1] + 2, 4, 6))

    # --- über der Beleuchtung (leuchtet auch nachts) --------------------------------

    def draw_overlay(self, surface, darkness):
        """Lichtschein der Laterne (nachts stärker) und beim Überfahren Rahmen und Schild."""
        _, lamp = self.lantern_pos()
        flicker = 0.85 + 0.15 * math.sin(self.time * 9) * math.sin(self.time * 3.7)
        strength = (0.35 + 0.65 * darkness + 0.5 * self.highlight) * flicker
        self.glow.set_alpha(int(255 * min(1.0, strength)))
        surface.blit(self.glow, self.glow.get_rect(center=(lamp[0], lamp[1] + 5)))

        if self.highlight > 0.02:
            # Leuchtender Rahmen um die Hütte
            outline = pygame.Surface(self.rect.inflate(16, 16).size, pygame.SRCALPHA)
            pygame.draw.rect(outline, (*GLOW_COLOR, int(150 * self.highlight)), outline.get_rect(), 3,
                             border_radius=14)
            surface.blit(outline, self.rect.inflate(16, 16))
            # Schild darunter auf dem Wasser (darüber liegt die Quest-Liste), schwebt leicht
            label = pygame.Rect(0, 0, 178, 46)
            label.midtop = (self.X, self.rect.bottom + 12 + lerp(6, 0, self.highlight))
            draw_panel(surface, label, cfg.MARKET_TOP, cfg.MARKET_BOTTOM, cfg.MARKET_ACCENT, radius=10,
                       alpha=int(230 * self.highlight))
            draw_text(surface, "Black Market", 18, (235, 210, 255), (label.centerx, label.y + 15), bold=True)
            if self.locked:
                draw_text(surface, f"Opens at Angler level {UNLOCK_LEVEL}", 13, (255, 150, 150),
                          (label.centerx, label.y + 33))
            else:
                draw_text(surface, "Click to sell fish", 13, (200, 185, 220), (label.centerx, label.y + 33))
