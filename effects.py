"""
Kleine visuelle Effekte: Wasserspritzer (Partikel) und aufploppende Texte.
"""

import math
import random

import pygame

import settings as cfg
from ui import get_font, lerp


class Particle:
    """Ein einzelnes Tröpfchen mit Geschwindigkeit, Schwerkraft und Lebensdauer."""

    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "size", "gravity")

    def __init__(self, x, y, vx, vy, life, color, size, gravity):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.max_life = life
        self.color, self.size, self.gravity = color, size, gravity

    def update(self, dt):
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def splash(self, x, y, color, count=14, strength=1.0):
        """Wasserspritzer: Tropfen fliegen fächerförmig nach oben und fallen zurück."""
        for _ in range(count):
            angle = math.radians(random.uniform(-150, -30))  # nach oben
            speed = random.uniform(110, 260) * strength
            self.particles.append(Particle(
                x + random.uniform(-6, 6), y,
                math.cos(angle) * speed, math.sin(angle) * speed,
                random.uniform(0.45, 0.9), color, random.uniform(2, 4.2) * min(1.6, strength), 760))

    def burst(self, x, y, color, count=18):
        """Funkelnde Teilchen in alle Richtungen (z. B. für Belohnungen)."""
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(60, 200)
            self.particles.append(Particle(
                x, y, math.cos(angle) * speed, math.sin(angle) * speed,
                random.uniform(0.5, 1.0), color, random.uniform(2, 3.5), 120))

    def update(self, dt):
        for particle in self.particles:
            particle.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]

    def draw(self, surface):
        for p in self.particles:
            # Tropfen werden zum Ende ihrer Lebenszeit kleiner
            radius = p.size * max(0.3, p.life / p.max_life)
            pygame.draw.circle(surface, p.color, (p.x, p.y), radius)


class FloatingText:
    """Text, der kurz aufploppt, nach oben schwebt und verblasst (z. B. „+$45“)."""

    def __init__(self, text, pos, color, size=26, duration=1.3, rise=45):
        font = get_font(size, True)
        main = font.render(text, True, color)
        shadow = font.render(text, True, cfg.TEXT_SHADOW)
        self.image = pygame.Surface((main.get_width() + 2, main.get_height() + 2), pygame.SRCALPHA)
        self.image.blit(shadow, (2, 2))
        self.image.blit(main, (0, 0))
        self.x, self.y = pos
        self.duration = duration
        self.rise = rise
        self.age = 0.0

    @property
    def alive(self):
        return self.age < self.duration

    def update(self, dt):
        self.age += dt

    def draw(self, surface):
        t = self.age / self.duration
        # Kurzes „Plopp“: erst etwas größer, dann normale Größe
        pop = 1.0 + 0.35 * max(0.0, 1 - self.age / 0.15)
        image = self.image if pop == 1.0 else pygame.transform.rotozoom(self.image, 0, pop)
        image.set_alpha(int(255 * min(1.0, (1 - t) * 3)))
        y = self.y - lerp(0, self.rise, 1 - (1 - t) ** 2)
        surface.blit(image, image.get_rect(center=(self.x, y)))


class FloatingTexts:
    """Verwaltet alle gerade sichtbaren aufploppenden Texte."""

    def __init__(self):
        self.items = []

    def add(self, text, pos, color=cfg.TEXT_COLOR, size=26, duration=1.3, rise=45):
        self.items.append(FloatingText(text, pos, color, size, duration, rise))

    def clear(self):
        self.items = []

    def update(self, dt):
        for item in self.items:
            item.update(dt)
        self.items = [item for item in self.items if item.alive]

    def draw(self, surface):
        for item in self.items:
            item.draw(surface)
