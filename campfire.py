"""
Das Lagerfeuer vorne auf dem Steg: flackernde Flammen, Funken und nachts ein warmer Lichtschein.
Fährt man mit der Maus darüber, leuchtet es auf – ein Klick öffnet das Lagerfeuer-Fenster
(das Öffnen passiert in states.py). Beim Braten brutzelt der Fisch sichtbar an einem Stock.
"""

import math
import random

import pygame

import settings as cfg
from fish_art import draw_fish, display_length
from ui import draw_panel, draw_text, lerp

GLOW_COLOR = (255, 150, 60)


class Campfire:
    def __init__(self):
        self.x = cfg.CAMPFIRE_X
        self.ground = cfg.PIER_TOP      # steht auf den Stegplanken
        self.time = 0.0
        self.sparks = []                # [x, y, vx, vy, Lebenszeit]
        self.hovered = False
        self.highlight = 0.0
        self.cooking = None             # Fischart, die gerade brutzelt
        self.cook_timer = 0.0
        self.glow = self._make_glow(90)

    @staticmethod
    def _make_glow(radius):
        surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -3):
            alpha = int(80 * (1 - r / radius) ** 1.8)
            pygame.draw.circle(surface, (*GLOW_COLOR, alpha), (radius, radius), r)
        return surface

    @property
    def rect(self):
        """Klickfläche in Bildschirm-Koordinaten."""
        return pygame.Rect(self.x - 32, self.ground - 64, 64, 66)

    def start_cooking(self, fish):
        """Fisch an den Stock hängen – das Feuer lodert kurz auf."""
        self.cooking = fish
        self.cook_timer = cfg.COOK_TIME
        for _ in range(14):
            self._add_spark(strong=True)

    def _add_spark(self, strong=False):
        speed = 1.8 if strong else 1.0
        self.sparks.append([self.x + random.uniform(-8, 8), self.ground - 14,
                            random.uniform(-14, 14) * speed, random.uniform(-70, -40) * speed,
                            random.uniform(0.6, 1.2)])

    def update(self, dt):
        self.time += dt
        target = 1.0 if self.hovered else 0.0
        self.highlight += (target - self.highlight) * min(1.0, dt * 10)
        if random.random() < dt * 5:
            self._add_spark()
        for spark in self.sparks:
            spark[0] += spark[2] * dt + math.sin(self.time * 5 + spark[1]) * 0.3
            spark[1] += spark[3] * dt
            spark[4] -= dt
        self.sparks = [s for s in self.sparks if s[4] > 0]
        if self.cooking is not None:
            self.cook_timer -= dt
            if self.cook_timer <= 0:
                self.cooking = None

    # --- auf der Welt-Ebene (wird mitbeleuchtet) -----------------------------------

    def draw(self, surface):
        x, y = self.x, self.ground
        # Holzscheite über Kreuz
        pygame.draw.line(surface, (92, 60, 36), (x - 20, y - 2), (x + 18, y - 10), 7)
        pygame.draw.line(surface, (110, 72, 44), (x - 18, y - 10), (x + 20, y - 2), 7)
        # Flammen: drei Schichten, die unabhängig flackern
        boost = 1.35 if self.cooking is not None else 1.0
        for color, width, height, speed in (((220, 70, 30), 30, 40, 7.0), ((250, 150, 40), 22, 30, 9.0),
                                            ((255, 230, 120), 12, 18, 12.0)):
            h = height * boost * (0.85 + 0.15 * math.sin(self.time * speed) + 0.08 * math.sin(self.time * speed * 2.3))
            lean = math.sin(self.time * speed * 0.6) * 4
            points = [(x - width / 2, y - 6), (x - width * 0.3, y - 6 - h * 0.45), (x + lean, y - 6 - h),
                      (x + width * 0.3, y - 6 - h * 0.5), (x + width / 2, y - 6)]
            pygame.draw.polygon(surface, color, points)
        # Steinring vorne
        for i, dx in enumerate((-24, -13, -1, 11, 23)):
            pygame.draw.ellipse(surface, (110, 108, 112) if i % 2 else (90, 88, 94), (x + dx - 7, y - 8, 14, 10))
        # Funken
        for sx, sy, _, _, life in self.sparks:
            pygame.draw.circle(surface, (255, 200 if life > 0.4 else 120, 80), (sx, sy), 2 if life > 0.5 else 1)
        # Fisch am Stock
        if self.cooking is not None:
            stick_end = (x + 2, y - 52)
            pygame.draw.line(surface, (100, 70, 40), (x + 40, y - 4), stick_end, 3)
            done = 1 - self.cook_timer / cfg.COOK_TIME
            wiggle = math.sin(self.time * 10) * 4 * (1 - done)
            draw_fish(surface, self.cooking, (stick_end[0], stick_end[1] + 6),
                      display_length(self.cooking, 44), wiggle)
            if done > 0.3:  # Dampf steigt auf
                for k in range(3):
                    t = (self.time * 0.8 + k / 3) % 1.0
                    pygame.draw.circle(surface, (235, 235, 235), (x - 6 + k * 8, y - 62 - t * 26), 2 + t * 4, 1)

    # --- über der Beleuchtung (leuchtet auch nachts) --------------------------------

    def draw_overlay(self, surface, darkness):
        flicker = 0.85 + 0.15 * math.sin(self.time * 11) * math.sin(self.time * 4.3)
        strength = (0.25 + 0.75 * darkness + 0.4 * self.highlight) * flicker
        self.glow.set_alpha(int(255 * min(1.0, strength)))
        surface.blit(self.glow, self.glow.get_rect(center=(self.x, self.ground - 20)))

        if self.highlight > 0.02:
            box = self.rect.inflate(14, 14)
            outline = pygame.Surface(box.size, pygame.SRCALPHA)
            pygame.draw.rect(outline, (*GLOW_COLOR, int(170 * self.highlight)), outline.get_rect(), 3,
                             border_radius=12)
            surface.blit(outline, box)
            label = pygame.Rect(0, 0, 176, 46)
            label.midbottom = (max(16 + label.width // 2, self.x), self.rect.y - 10 - lerp(6, 0, self.highlight))
            draw_panel(surface, label, (80, 44, 28), (30, 16, 10), (255, 170, 90), radius=10,
                       alpha=int(230 * self.highlight))
            draw_text(surface, "Campfire", 18, (255, 225, 180), (label.centerx, label.y + 15), bold=True)
            draw_text(surface, "Click to grill fish", 13, (230, 200, 170), (label.centerx, label.y + 33))
