"""
Die Reisekarte: Orte freischalten und zwischen ihnen reisen.
Es sind immer VISIBLE_CARDS Orte zu sehen, mit Links/Rechts oder dem Mausrad wird geblättert.
"""

import pygame

import settings as cfg
from fish_data import FISH
from scene import Landscape, Water
from ui import draw_card, draw_text, draw_small_button, lerp_color, wrap_text
from windows import Window
from world_data import LOCATIONS

SUBTLE = (200, 214, 226)
PREVIEW_SIZE = (204, 116)
VISIBLE_CARDS = 4


def render_preview(location):
    """
    Kleines Vorschaubild eines Ortes: Die echte Landschaft wird in voller
    Größe gezeichnet und dann verkleinert.
    """
    full = pygame.Surface((cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT))
    top, bottom = location["sky"]
    column = pygame.Surface((1, 32))
    for i in range(32):
        column.set_at((0, i), lerp_color(top, bottom, i / 31))
    full.blit(pygame.transform.smoothscale(column, (cfg.SCREEN_WIDTH, cfg.WATER_LEVEL + 20)), (0, 0))

    landscape = Landscape(location)
    water = Water()
    water.set_style(location)
    landscape.draw_back(full)
    water.draw(full)
    landscape.draw_front(full, water)

    # Ausschnitt um den Horizont (rechts, wo die Deko liegt), im Seitenverhältnis der Vorschau
    crop_h = 320
    crop_w = int(crop_h * PREVIEW_SIZE[0] / PREVIEW_SIZE[1])
    crop = pygame.Rect(cfg.SCREEN_WIDTH - crop_w - 30, cfg.WATER_LEVEL - 210, crop_w, crop_h)
    return pygame.transform.smoothscale(full.subsurface(crop), PREVIEW_SIZE)


class TravelWindow(Window):
    CARD_W, CARD_H = 228, 452
    GAP = 18
    CARD_TOP = 92

    def __init__(self, player, on_travel):
        super().__init__((1040, 630))
        self.player = player
        self.on_travel = on_travel   # wird mit dem Ortsnamen aufgerufen
        names = [loc["name"] for loc in LOCATIONS]
        self.selected = names.index(player.location)
        self.first = 0             # erste sichtbare Karte
        self._scroll_to(self.selected)
        self.previews = [render_preview(loc) for loc in LOCATIONS]
        # Gesperrte Orte als abgedunkelte Vorschau
        self.locked_previews = []
        for preview in self.previews:
            dark = preview.copy()
            dark.fill((90, 95, 110), special_flags=pygame.BLEND_RGB_MULT)
            self.locked_previews.append(dark)
        count = min(VISIBLE_CARDS, len(LOCATIONS))
        total = count * self.CARD_W + (count - 1) * self.GAP
        self.left = (self.rect.width - total) // 2

    def card_rect(self, index):
        slot = index - self.first
        return pygame.Rect(self.left + slot * (self.CARD_W + self.GAP), self.CARD_TOP, self.CARD_W, self.CARD_H)

    @property
    def visible(self):
        return range(self.first, min(len(LOCATIONS), self.first + VISIBLE_CARDS))

    def _scroll_to(self, index):
        """So blättern, dass die Karte `index` sichtbar ist."""
        if index < self.first:
            self.first = index
        elif index >= self.first + VISIBLE_CARDS:
            self.first = index - VISIBLE_CARDS + 1

    def _select(self, index):
        self.selected = index % len(LOCATIONS)
        self._scroll_to(self.selected)

    # --- Aktionen ----------------------------------------------------------------

    def _primary(self, index):
        """Freischalten oder hinreisen."""
        name = LOCATIONS[index]["name"]
        if name == self.player.location:
            self.show_message(f"You are already at the {name}.", good=False)
        elif name in self.player.unlocked_locations:
            if self.player.duel is not None:
                # Sonst könnte man den Fisch des Gegners an einem Ort mit größeren Arten überbieten
                self.show_message("Finish your duel first!", good=False)
                return
            self.on_travel(name)
            self.close()
        else:
            ok, message = self.player.unlock_location(name)
            if ok:
                message += " Press Enter to travel there."
            self.show_message(message, ok)

    # --- Eingaben ----------------------------------------------------------------

    def handle_event(self, event):
        if self.click(event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_m, pygame.K_ESCAPE):
                self.close()
            elif event.key == pygame.K_LEFT:
                self._select(self.selected - 1)
            elif event.key == pygame.K_RIGHT:
                self._select(self.selected + 1)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._primary(self.selected)
        elif event.type == pygame.MOUSEWHEEL:
            top = max(0, len(LOCATIONS) - VISIBLE_CARDS)
            self.first = max(0, min(top, self.first - event.y))
        elif event.type == pygame.MOUSEMOTION:
            pos = self.local_pos(event.pos)
            for i in self.visible:
                if self.card_rect(i).collidepoint(pos):
                    self.selected = i

    # --- Zeichnen ------------------------------------------------------------------

    def draw_content(self, panel):
        cx = self.rect.width // 2
        draw_text(panel, "Travel", 40, cfg.TEXT_COLOR, (cx, 44), bold=True)
        draw_text(panel, f"${self.player.money:,}", 30, cfg.MONEY_COLOR,
                  (self.rect.width - 40, 44), anchor="midright", bold=True)

        for i in self.visible:
            self._draw_card(panel, i, LOCATIONS[i])
        self._draw_page_arrows(panel)

        footer_y = self.rect.height - 22
        if self.message_timer > 0:
            draw_text(panel, self.message, 20, self.message_color, (cx, footer_y), bold=True)
        else:
            draw_text(panel, f"Left/Right  Select      Enter  Unlock / Travel      M / ESC  Close"
                             f"      ({self.selected + 1}/{len(LOCATIONS)})", 16, SUBTLE, (cx, footer_y))

    def _draw_page_arrows(self, panel):
        """Pfeile links und rechts, wenn es dort noch weitere Orte gibt."""
        y = self.CARD_TOP + self.CARD_H // 2
        if self.first > 0:
            x = self.left - 22
            pygame.draw.polygon(panel, cfg.BUTTON_BORDER, [(x + 8, y - 16), (x + 8, y + 16), (x - 8, y)])
        if self.first + VISIBLE_CARDS < len(LOCATIONS):
            x = self.left + VISIBLE_CARDS * (self.CARD_W + self.GAP) - self.GAP + 22
            pygame.draw.polygon(panel, cfg.BUTTON_BORDER, [(x - 8, y - 16), (x - 8, y + 16), (x + 8, y)])

    def _draw_card(self, panel, index, location):
        name = location["name"]
        unlocked = name in self.player.unlocked_locations
        current = name == self.player.location
        selected = index == self.selected

        rect = self.card_rect(index)
        if selected:
            rect = rect.move(0, -4)
        draw_card(panel, rect, selected, accent=(120, 200, 130) if current else None,
                  dim=not unlocked and self.player.angler_level < location["level"], radius=16)

        # Vorschaubild
        preview_rect = pygame.Rect(0, 0, *PREVIEW_SIZE)
        preview_rect.midtop = (rect.centerx, rect.y + 12)
        panel.blit(self.previews[index] if unlocked else self.locked_previews[index], preview_rect)
        pygame.draw.rect(panel, (20, 32, 48), preview_rect, 2)
        if not unlocked:
            self._draw_lock(panel, preview_rect.center)

        draw_text(panel, name, 28, cfg.TEXT_COLOR, (rect.centerx, rect.y + 156), bold=True)

        y = rect.y + 186
        for line in wrap_text(location["description"], 16, rect.width - 30):
            draw_text(panel, line, 16, SUBTLE, (rect.centerx, y))
            y += 21

        # Wie viele Fische dieses Ortes sind schon entdeckt?
        species = [f for f in FISH if f["location"] == name]
        found = sum(1 for f in species if f["id"] in self.player.fishdex)
        draw_text(panel, f"Fish discovered: {found}/{len(species)}", 17, cfg.TEXT_COLOR,
                  (rect.centerx, rect.y + 290), bold=True)
        specials = sorted({("Night" if f.get("time") else f.get("weather")) for f in species
                           if f.get("time") or f.get("weather")})
        if specials:
            draw_text(panel, "Special fish: " + ", ".join(specials), 15, SUBTLE, (rect.centerx, rect.y + 316))

        # Button unten
        button = pygame.Rect(0, 0, rect.width - 36, 46)
        button.midbottom = (rect.centerx, rect.bottom - 18)
        if current:
            draw_text(panel, "You are here", 21, (140, 230, 150), button.center, bold=True)
        elif unlocked:
            draw_small_button(panel, button, "Travel", cfg.BUTTON_HOVER, size=21)
            self.add_hitbox(button, lambda i=index: self._primary(i))
        elif self.player.angler_level < location["level"]:
            draw_small_button(panel, button, f"Requires Lv {location['level']}", cfg.DANGER_COLOR, False, size=19)
            pygame.draw.rect(panel, cfg.LOCK_COLOR, button, 2, border_radius=10)
            draw_text(panel, f"Unlock price: ${location['price']:,}", 15, cfg.LOCK_COLOR,
                      (button.centerx, button.top - 16))
            self.add_hitbox(button, lambda i=index: self._primary(i))
        else:
            affordable = self.player.money >= location["price"]
            draw_small_button(panel, button, f"Unlock  ${location['price']:,}", cfg.BUY_COLOR, affordable, size=20)
            self.add_hitbox(button, lambda i=index: self._primary(i))

    @staticmethod
    def _draw_lock(panel, center):
        """Vorhängeschloss-Symbol."""
        x, y = center
        pygame.draw.arc(panel, (220, 225, 232), (x - 13, y - 26, 26, 30), 0, 3.1416, 5)
        body = pygame.Rect(0, 0, 38, 30)
        body.midtop = (x, y - 10)
        pygame.draw.rect(panel, (220, 225, 232), body, border_radius=5)
        pygame.draw.circle(panel, (60, 66, 78), (x, y + 3), 4)
        pygame.draw.line(panel, (60, 66, 78), (x, y + 3), (x, y + 11), 3)
