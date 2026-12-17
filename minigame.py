"""
Das Fang-Minispiel.

Ein senkrechter Balken, in dem sich ein Fisch-Symbol auf und ab bewegt.
Der Spieler steuert einen grünen Bereich: Leertaste halten = hoch, loslassen = sinkt.
Ist der Fisch im grünen Bereich, füllt sich die Fortschrittsleiste, sonst leert sie sich.
"""

import math
import random

import pygame

import settings as cfg
from ui import draw_text, lerp, lerp_color

# Ergebnisse des Minispiels
CAUGHT = "caught"
ESCAPED = "escaped"

# Maße des Panels (lokale Koordinaten auf der eigenen Fläche)
PANEL_WIDTH = 150
TRACK_RECT = pygame.Rect(22, 48, 58, cfg.CATCH_TRACK_HEIGHT)
PROGRESS_RECT = pygame.Rect(98, 48, 26, cfg.CATCH_TRACK_HEIGHT)
PANEL_HEIGHT = TRACK_RECT.bottom + 22


def draw_fish_icon(surface, center, color, length=34, wiggle=0.0, facing=1):
    """
    Einfaches Fisch-Symbol: ovaler Körper, dreieckige Schwanzflosse, Auge.
    `wiggle` (-1..1) lässt die Schwanzflosse schlagen, `facing` = 1 schaut nach rechts.
    """
    x, y = center
    body_w, body_h = length, length * 0.5
    dark = lerp_color(color, (0, 0, 0), 0.35)

    # Schwanzflosse auf der Rückseite
    tail_x = x - facing * body_w * 0.45
    tail_tip = x - facing * body_w * 0.8
    swing = wiggle * body_h * 0.35
    tail = [(tail_x, y), (tail_tip, y - body_h * 0.55 + swing), (tail_tip, y + body_h * 0.55 + swing)]
    pygame.draw.polygon(surface, dark, tail)

    body = pygame.Rect(0, 0, body_w, body_h)
    body.center = (x, y)
    pygame.draw.ellipse(surface, color, body)
    pygame.draw.ellipse(surface, dark, body, 2)
    # Rückenflosse
    pygame.draw.polygon(surface, dark, [(x - body_w * 0.1, y - body_h * 0.45),
                                        (x + facing * body_w * 0.15, y - body_h * 0.45),
                                        (x - facing * body_w * 0.05, y - body_h * 0.8)])
    # Auge
    eye = (x + facing * body_w * 0.26, y - body_h * 0.08)
    pygame.draw.circle(surface, (255, 255, 255), eye, max(2, length * 0.08))
    pygame.draw.circle(surface, (20, 20, 20), eye, max(1, length * 0.04))


def _make_gradient(size, top, bottom):
    surface = pygame.Surface(size)
    for y in range(size[1]):
        pygame.draw.line(surface, lerp_color(top, bottom, y / (size[1] - 1)), (0, y), (size[0], y))
    return surface


class CatchMinigame:
    """Das Minispiel selbst – wird vom FishingController gestartet und aktualisiert."""

    def __init__(self, center):
        self.center = center
        self.panel = pygame.Surface((PANEL_WIDTH, PANEL_HEIGHT), pygame.SRCALPHA)
        self.track_background = _make_gradient(TRACK_RECT.size, cfg.TRACK_TOP, cfg.TRACK_BOTTOM)
        self.active = False
        self.holding = False

    def start(self, difficulty, zone_size=cfg.ZONE_SIZE, holding=False, boss=False):
        """
        Startet eine neue Runde. `holding` gibt an, ob die Leertaste gerade
        schon gedrückt ist (sie wurde ja eben zum Anschlagen gedrückt).
        """
        # Schwierigkeit: eine Seltenheitsstufe aus RARITIES oder BOSS_DIFFICULTY
        self.params = difficulty
        self.boss = boss
        self.zone_size = zone_size
        self.track_height = TRACK_RECT.height

        # Positionen werden von UNTEN gemessen (0 = Balkenboden)
        self.zone_pos = 0.0
        self.zone_vel = 0.0
        self.fish_pos = zone_size / 2      # Fisch startet im grünen Bereich
        self.fish_vel = 0.0
        self.fish_target = self.fish_pos
        self.change_timer = 0.8            # kurze Schonfrist am Anfang

        self.progress = cfg.CATCH_START_PROGRESS
        self.holding = holding
        self.time = 0.0
        self.active = True

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.holding = True
        elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            self.holding = False

    @property
    def fish_in_zone(self):
        return self.zone_pos <= self.fish_pos <= self.zone_pos + self.zone_size

    # -------------------------------------------------------------------------
    # Logik
    # -------------------------------------------------------------------------

    def update(self, dt):
        """Aktualisiert das Minispiel. Gibt CAUGHT, ESCAPED oder None zurück."""
        if not self.active:
            return None
        self.time += dt
        self._update_zone(dt)
        self._update_fish(dt)

        # Fortschritt füllen oder leeren
        if self.fish_in_zone:
            self.progress += cfg.CATCH_FILL_RATE * self.params.get("fill", 1.0) * dt
        else:
            self.progress -= cfg.CATCH_DRAIN_RATE * self.params["drain"] * dt

        if self.progress >= 1.0:
            self.progress = 1.0
            self.active = False
            return CAUGHT
        if self.progress <= 0.0:
            self.progress = 0.0
            self.active = False
            return ESCAPED
        return None

    def _update_zone(self, dt):
        """Grüner Bereich: Leertaste beschleunigt nach oben, sonst zieht die Schwerkraft."""
        accel = cfg.ZONE_LIFT if self.holding else -cfg.ZONE_GRAVITY
        self.zone_vel += accel * dt
        self.zone_vel = max(-cfg.ZONE_MAX_SPEED, min(cfg.ZONE_MAX_SPEED, self.zone_vel))
        self.zone_pos += self.zone_vel * dt

        top_limit = self.track_height - self.zone_size
        if self.zone_pos < 0:
            # Am Boden leicht zurückprallen
            self.zone_pos = 0
            self.zone_vel = -self.zone_vel * cfg.ZONE_BOUNCE
        elif self.zone_pos > top_limit:
            self.zone_pos = top_limit
            self.zone_vel = 0

    def _update_fish(self, dt):
        """
        Der Fisch sucht sich immer wieder ein neues Ziel und schwimmt federnd
        dorthin. Seltene Fische sind schneller und sprunghafter.
        """
        r = self.params
        margin = 14
        self.change_timer -= dt
        if self.change_timer <= 0:
            self.change_timer = random.uniform(r["change_min"], r["change_max"])
            if random.random() < r["dart_chance"]:
                # Plötzlicher Sprint zum weiter entfernten Balkenende
                far_top = self.fish_pos < self.track_height / 2
                self.fish_target = self.track_height - margin if far_top else margin
                self.change_timer *= 0.6
            else:
                offset = random.uniform(-1, 1) * r["jump"] * self.track_height
                self.fish_target = self.fish_pos + offset
            self.fish_target = max(margin, min(self.track_height - margin, self.fish_target))

        # Gedämpfte Feder: zieht zum Ziel, bremst dabei die eigene Geschwindigkeit
        stiffness = r["stiffness"]
        damping = 1.6 * math.sqrt(stiffness)
        accel = (self.fish_target - self.fish_pos) * stiffness - self.fish_vel * damping
        self.fish_vel += accel * dt
        self.fish_vel = max(-r["max_speed"], min(r["max_speed"], self.fish_vel))
        self.fish_pos += self.fish_vel * dt
        self.fish_pos = max(margin, min(self.track_height - margin, self.fish_pos))

    # -------------------------------------------------------------------------
    # Zeichnen
    # -------------------------------------------------------------------------

    def draw(self, surface):
        if not self.active:
            return
        panel = self.panel
        panel.fill((0, 0, 0, 0))
        in_zone = self.fish_in_zone

        # Hintergrund des Panels
        pygame.draw.rect(panel, (*cfg.PANEL_COLOR, 235), panel.get_rect(), border_radius=18)
        if self.boss:
            # Bosskampf: pulsierender roter Rahmen und eigene Überschrift
            glow = 0.5 + 0.5 * math.sin(self.time * 8)
            border = lerp_color((150, 30, 30), (255, 120, 90), glow)
            pygame.draw.rect(panel, border, panel.get_rect(), 5, border_radius=18)
            draw_text(panel, "BOSS FIGHT!", 20, (255, 140, 110), (PANEL_WIDTH // 2, 25), bold=True)
        else:
            pygame.draw.rect(panel, cfg.BUTTON_BORDER, panel.get_rect(), 3, border_radius=18)
            draw_text(panel, "Reel it in!", 20, cfg.TEXT_COLOR, (PANEL_WIDTH // 2, 25), bold=True)

        # Balken mit Wasser-Farbverlauf
        panel.blit(self.track_background, TRACK_RECT)

        # Grüner Bereich (heller, wenn der Fisch drin ist)
        zone_color = cfg.ZONE_ACTIVE if in_zone else cfg.ZONE_COLOR
        zone = pygame.Rect(TRACK_RECT.x + 4, 0, TRACK_RECT.width - 8, int(self.zone_size))
        zone.bottom = TRACK_RECT.bottom - int(self.zone_pos)
        zone_fill = pygame.Surface(zone.size, pygame.SRCALPHA)
        zone_fill.fill((*zone_color, 150))
        panel.blit(zone_fill, zone)
        pygame.draw.rect(panel, zone_color, zone, 3, border_radius=6)

        # Fisch-Symbol in der Farbe seiner Seltenheit, Schwanz schlägt je nach Tempo
        fish_y = TRACK_RECT.bottom - self.fish_pos
        speed_factor = 6 + abs(self.fish_vel) * 0.05
        wiggle = math.sin(self.time * speed_factor)
        draw_fish_icon(panel, (TRACK_RECT.centerx, fish_y), self.params["color"], 44 if self.boss else 36, wiggle)

        pygame.draw.rect(panel, cfg.BUTTON_BORDER, TRACK_RECT, 2, border_radius=4)

        # Fortschrittsleiste: rot -> gelb -> grün
        pygame.draw.rect(panel, (12, 22, 36), PROGRESS_RECT, border_radius=6)
        p = self.progress
        if p < 0.5:
            color = lerp_color(cfg.POWER_HIGH, cfg.POWER_MID, p * 2)
        else:
            color = lerp_color(cfg.POWER_MID, cfg.POWER_LOW, (p - 0.5) * 2)
        fill_h = int(PROGRESS_RECT.height * p)
        fill = pygame.Rect(PROGRESS_RECT.x, PROGRESS_RECT.bottom - fill_h, PROGRESS_RECT.width, fill_h)
        pygame.draw.rect(panel, color, fill, border_radius=6)
        pygame.draw.rect(panel, cfg.BUTTON_BORDER, PROGRESS_RECT, 2, border_radius=6)

        # Kurzes Aufploppen beim Start, leichtes Zittern wenn der Fisch entwischt
        appear = min(1.0, self.time / 0.25)
        scale = lerp(0.6, 1.0, 1 - (1 - appear) ** 3)
        shake = 0 if in_zone else math.sin(self.time * 55) * 2
        image = panel if scale >= 1.0 else pygame.transform.smoothscale(
            panel, (int(PANEL_WIDTH * scale), int(PANEL_HEIGHT * scale)))
        if appear < 1.0:
            image.set_alpha(int(255 * appear))
        rect = image.get_rect(center=(self.center[0] + shake, self.center[1]))
        surface.blit(image, rect)
