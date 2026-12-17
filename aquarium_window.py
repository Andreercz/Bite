"""
Das Aquarium-Fenster (Taste A oder über das Pausenmenü): Die ausgestellten Fische
schwimmen zwischen der Dekoration herum. Unten stehen Plätze, Eintrittsgeld und
Buttons, um einen Fisch zurück in den Rucksack zu holen oder zu verkaufen.
"""

import math
import random

import pygame

import settings as cfg
from aquarium_art import Bubbles, chest_open, draw_decoration, draw_tank_background, draw_tank_glass, floor_y
from aquarium_data import DECORATIONS, SWIM_SPEED, VISIT_INTERVAL
from fish_art import display_length, fish_image
from fish_data import RARITIES, BOSS_DIFFICULTY
from ui import draw_small_button, draw_text, lerp_color
from windows import Window, draw_catch_name

SUBTLE = (200, 214, 226)
TANK_RECT = pygame.Rect(40, 86, 920, 400)
# Zeichenlänge der Fische im Aquarium je Seltenheit (Bossfische noch größer)
FISH_LENGTH = {"Common": 50, "Rare": 56, "Epic": 62, "Legendary": 70, "Mythic": 76}
BOSS_LENGTH = 92


class Swimmer:
    """Ein Fisch, der gemächlich hin und her schwimmt und am Rand sanft umdreht."""

    def __init__(self, catch, area):
        self.catch = catch
        fish = catch.fish
        self.length = display_length(fish, BOSS_LENGTH if fish.get("boss") else FISH_LENGTH[fish["rarity"]])
        self.speed = SWIM_SPEED[fish["rarity"]] * random.uniform(0.75, 1.2)
        margin = self.length / 2 + 8
        self.x = random.uniform(area.left + margin, area.right - margin)
        self.y = random.uniform(area.top, area.bottom)
        self.target_y = self.y
        self.direction = random.choice((-1, 1))   # wohin er schwimmt
        self.facing = float(self.direction)       # wohin er gerade schaut (-1..1, dazwischen dreht er sich)
        self.turn_timer = random.uniform(4, 12)   # ab und zu dreht er auch mitten im Becken um
        self.depth_timer = random.uniform(1, 4)   # ab und zu sucht er sich eine neue Tiefe
        self.phase = random.uniform(0, math.tau)

    def update(self, dt, area):
        # Beim Umdrehen langsamer werden, dann wieder Fahrt aufnehmen
        self.x += self.direction * self.speed * dt * (0.25 + 0.75 * abs(self.facing))
        margin = self.length / 2 + 8
        if self.x > area.right - margin and self.direction > 0:
            self.direction = -1
        elif self.x < area.left + margin and self.direction < 0:
            self.direction = 1
        self.turn_timer -= dt
        if self.turn_timer <= 0:
            self.turn_timer = random.uniform(5, 14)
            self.direction *= -1
        # Blickrichtung dreht sich weich mit (sieht aus wie eine Drehung um die Hochachse)
        step = dt * 2.5
        self.facing = max(-1.0, min(1.0, self.facing + max(-step, min(step, self.direction - self.facing))))

        self.depth_timer -= dt
        if self.depth_timer <= 0:
            self.depth_timer = random.uniform(2, 6)
            self.target_y = random.uniform(area.top, area.bottom)
        self.y += (self.target_y - self.y) * min(1.0, dt * 0.6)
        self.phase += dt

    @property
    def pos(self):
        return self.x, self.y + math.sin(self.phase * 1.8) * 3

    def draw(self, surface):
        image = fish_image(self.catch.fish, self.length, self.catch.mutation)
        width = max(2, int(image.get_width() * abs(self.facing)))
        if width != image.get_width():
            image = pygame.transform.smoothscale(image, (width, image.get_height()))
        if self.facing < 0:
            image = pygame.transform.flip(image, True, False)
        # Leicht nach oben/unten geneigt, wenn er die Tiefe wechselt
        tilt = max(-12, min(12, (self.target_y - self.y) * 0.4)) * (1 if self.facing >= 0 else -1)
        if abs(tilt) > 1:
            image = pygame.transform.rotozoom(image, tilt, 1.0)
        rect = image.get_rect(center=self.pos)
        surface.blit(image, rect)
        return rect


class AquariumWindow(Window):
    """Das Aquarium mit animierten Fischen, Dekoration und den Einnahmen durch Besucher."""

    def __init__(self, player):
        super().__init__((1000, 690))
        self.player = player
        self.swimmers = []
        self.selected = 0
        self.bubbles = Bubbles()
        self.bubble_timer = 0.0
        self.fish_rects = []    # (Rechteck, Index) der zuletzt gezeichneten Fische – für Mausklicks
        self._sync()
        # Ein paar Sekunden vorspulen, damit die Fische nicht alle gleichzeitig losschwimmen
        for _ in range(30):
            self._update_scene(0.1)

    @property
    def swim_area(self):
        """Bereich, in dem die Mittelpunkte der Fische liegen dürfen (in Fenster-Koordinaten)."""
        return pygame.Rect(TANK_RECT.x + 10, TANK_RECT.y + 50, TANK_RECT.width - 20,
                           floor_y(TANK_RECT) - TANK_RECT.y - 80)

    def _sync(self):
        """Schwimmer an die Fische im Aquarium anpassen (nach Hinzufügen oder Entfernen)."""
        known = {id(s.catch): s for s in self.swimmers}
        self.swimmers = [known.get(id(c)) or Swimmer(c, self.swim_area) for c in self.player.aquarium]
        self.selected = max(0, min(self.selected, len(self.swimmers) - 1))

    @property
    def selected_catch(self):
        return self.swimmers[self.selected].catch if self.swimmers else None

    # --- Aktionen -----------------------------------------------------------------

    def _take_back(self):
        catch = self.selected_catch
        if catch is None:
            return
        ok, message = self.player.from_aquarium(catch)
        self.show_message(message, ok)
        self._sync()

    def _sell(self):
        catch = self.selected_catch
        if catch is None:
            return
        value = self.player.sell_from_aquarium(catch)
        self.show_message(f"Sold {catch.name} for ${value}!")
        self._sync()

    def _select(self, index):
        if self.swimmers:
            self.selected = index % len(self.swimmers)

    # --- Eingaben -------------------------------------------------------------------

    def handle_event(self, event):
        if self.click(event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_a, pygame.K_ESCAPE):
                self.close()
            elif event.key in (pygame.K_LEFT, pygame.K_UP):
                self._select(self.selected - 1)
            elif event.key in (pygame.K_RIGHT, pygame.K_DOWN):
                self._select(self.selected + 1)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._take_back()
            elif event.key == pygame.K_x:
                self._sell()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Klick auf einen Fisch wählt ihn aus (der vorderste gewinnt)
            pos = self.local_pos(event.pos)
            for rect, index in reversed(self.fish_rects):
                if rect.collidepoint(pos):
                    self.selected = index
                    break

    # --- Logik -----------------------------------------------------------------------

    def update(self, dt):
        super().update(dt)
        self._update_scene(dt)

    def _update_scene(self, dt):
        area = self.swim_area
        for swimmer in self.swimmers:
            swimmer.update(dt, area)
        # Luftblasen aus zwei Sprudelsteinen am Boden und aus der offenen Schatztruhe
        self.bubble_timer -= dt
        floor = floor_y(TANK_RECT)
        if self.bubble_timer <= 0:
            self.bubble_timer = 0.18
            self.bubbles.spawn(TANK_RECT.x + 30, floor)
            self.bubbles.spawn(TANK_RECT.right - 30, floor)
            if "chest" in self.player.decorations and chest_open(self.time):
                chest = next(d for d in DECORATIONS if d["id"] == "chest")
                self.bubbles.spawn(TANK_RECT.x + TANK_RECT.width * chest["x"], floor - 50, 2, 1.3)
        self.bubbles.update(dt, TANK_RECT.y + 16)

    # --- Zeichnen ----------------------------------------------------------------------

    def draw_content(self, panel):
        cx = self.rect.width // 2
        tank = self.player.tank
        draw_text(panel, "Aquarium", 40, cfg.TEXT_COLOR, (cx, 40), bold=True)
        draw_text(panel, tank["name"], 20, lerp_color(tank["color"], (255, 255, 255), 0.45), (44, 40),
                  anchor="midleft", bold=True)
        draw_text(panel, f"${self.player.money:,}", 26, cfg.MONEY_COLOR, (self.rect.width - 44, 40),
                  anchor="midright", bold=True)

        self._draw_tank(panel, tank)
        self._draw_info(panel, cx)

        footer_y = self.rect.height - 22
        if self.message_timer > 0:
            draw_text(panel, self.message, 20, self.message_color, (cx, footer_y), bold=True)
        else:
            draw_text(panel, "Arrows / Click  Select fish     Enter  Back to bag     X  Sell     "
                             "Add fish: Inventory (I), then T     A / ESC  Close", 16, SUBTLE, (cx, footer_y))

    def _draw_tank(self, panel, tank):
        draw_tank_background(panel, TANK_RECT, self.time)
        floor = floor_y(TANK_RECT)
        # Dekoration steht im Sand
        for decoration in DECORATIONS:
            if decoration["id"] in self.player.decorations:
                base = (TANK_RECT.x + TANK_RECT.width * decoration["x"], floor + 14)
                draw_decoration(panel, decoration, base, 1.0, self.time)
        self.bubbles.draw(panel)

        self.fish_rects = []
        for index, swimmer in enumerate(self.swimmers):
            rect = swimmer.draw(panel)
            self.fish_rects.append((rect, index))
        if self.swimmers:
            # Ausgewählter Fisch: pulsierender Ring und Name darüber
            swimmer = self.swimmers[self.selected]
            x, y = swimmer.pos
            pulse = 1 + 0.06 * math.sin(self.time * 5)
            ring = pygame.Rect(0, 0, swimmer.length * 1.35 * pulse, swimmer.length * 0.8 * pulse)
            ring.center = (x, y)
            pygame.draw.ellipse(panel, (255, 255, 255), ring, 2)
            draw_catch_name(panel, swimmer.catch, (x, y - swimmer.length * 0.55 - 12))
        else:
            draw_text(panel, "Your aquarium is empty.", 28, cfg.TEXT_COLOR, (TANK_RECT.centerx, TANK_RECT.centery - 30),
                      bold=True)
            draw_text(panel, "Open your inventory (I), pick a fish and press T to put it in here.", 19,
                      SUBTLE, (TANK_RECT.centerx, TANK_RECT.centery + 6))
        draw_tank_glass(panel, TANK_RECT, tank["color"])

    def _draw_info(self, panel, cx):
        """Plätze, Eintritt und Countdown links, der ausgewählte Fisch mit Buttons rechts."""
        player = self.player
        top = TANK_RECT.bottom + 18
        draw_text(panel, f"Fish: {len(player.aquarium)}/{player.tank_capacity}", 20,
                  cfg.MESSAGE_BAD if player.aquarium_full else cfg.TEXT_COLOR, (44, top + 10), anchor="midleft",
                  bold=True)
        bonus = round(player.decoration_bonus * 100)
        draw_text(panel, f"Decoration: +{bonus}% entry" if bonus else "Decoration: none (buy some in the shop)",
                  17, SUBTLE, (44, top + 40), anchor="midleft")
        income = player.visit_income
        minutes, seconds = divmod(int(VISIT_INTERVAL), 60)
        draw_text(panel, f"Visitors pay ${income:,} every {minutes}:{seconds:02d}", 20, cfg.MONEY_COLOR,
                  (44, top + 72), anchor="midleft", bold=True)
        if player.aquarium:
            left = max(0, int(math.ceil(player.visit_timer)))
            text = f"Next visitors in {left // 60}:{left % 60:02d}"
            # kleiner Balken, der sich bis zum nächsten Besuch füllt
            bar = pygame.Rect(44, top + 100, 260, 8)
            pygame.draw.rect(panel, (10, 18, 30), bar, border_radius=4)
            fill = bar.copy()
            fill.width = int(bar.width * (1 - player.visit_timer / VISIT_INTERVAL))
            if fill.width > 0:
                pygame.draw.rect(panel, cfg.MONEY_COLOR, fill, border_radius=4)
        else:
            text = "No fish, no visitors!"
        draw_text(panel, text, 16, SUBTLE, (316, top + 104), anchor="midleft")

        catch = self.selected_catch
        if catch is not None:
            fish = catch.fish
            color = BOSS_DIFFICULTY["color"] if fish.get("boss") else RARITIES[fish["rarity"]]["color"]
            label = "Boss" if fish.get("boss") else fish["rarity"]
            x = cx + 90
            draw_catch_name(panel, catch, (x + 180, top + 10))
            draw_text(panel, f"{label}   |   {catch.size:.1f} cm", 17, color, (x + 180, top + 36), bold=True)
            share = round(player.visit_value(catch) * (1 + player.decoration_bonus))
            draw_text(panel, f"Brings ${share} per visit", 16, SUBTLE, (x + 180, top + 60))
            back = pygame.Rect(x, top + 80, 170, 40)
            draw_small_button(panel, back, "Back to bag", cfg.BUTTON_HOVER, not player.bag_full, size=18)
            self.add_hitbox(back, self._take_back)
            sell = pygame.Rect(x + 190, top + 80, 170, 40)
            draw_small_button(panel, sell, f"Sell  ${catch.value}", cfg.SELL_COLOR, size=18)
            self.add_hitbox(sell, self._sell)
