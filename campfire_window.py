"""
Das Lagerfeuer-Fenster: Fische aus dem Rucksack braten und dafür Energie bekommen.
Seltenere Fische geben mehr Energie. Raster, Auswahl und Blättern kommen vom Inventar.
"""

import pygame

import market
import settings as cfg
from fish_art import draw_fish, display_length
from fish_data import RARITIES
from ui import draw_bar, draw_card, draw_small_button, draw_text
from windows import InventoryWindow, draw_catch_name

SUBTLE = (230, 205, 180)


def draw_energy_icon(surface, center, size=10, color=cfg.ENERGY_COLOR):
    """Kleiner Blitz als Energie-Symbol."""
    x, y = center
    s = size
    points = [(x + s * 0.2, y - s), (x - s * 0.6, y + s * 0.15), (x - s * 0.05, y + s * 0.15),
              (x - s * 0.25, y + s), (x + s * 0.6, y - s * 0.2), (x + s * 0.05, y - s * 0.2)]
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, (30, 60, 30), points, 1)


class CampfireWindow(InventoryWindow):
    def __init__(self, player, campfire):
        super().__init__(player)
        self.colors = ((78, 44, 30), (26, 14, 10))
        self.accent = (255, 150, 60)
        self.campfire = campfire   # für die Brat-Animation in der Szene

    # --- Aktionen ----------------------------------------------------------------

    def _cook_selected(self):
        catch = self.selected_catch
        if catch is None:
            return
        ok, message = self.player.cook(catch)
        if ok:
            self.campfire.start_cooking(catch.fish)
            self._select(self.selected)
        self.show_message(message, ok)

    def handle_event(self, event):
        if self.click(event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_c, pygame.K_ESCAPE):
                self.close()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._cook_selected()
            elif event.key not in (pygame.K_a, pygame.K_i):   # kein „Sell All“ am Feuer
                super().handle_event(event)
        else:
            super().handle_event(event)

    # --- Zeichnen ------------------------------------------------------------------

    def draw_content(self, panel):
        cx = self.rect.width // 2
        draw_text(panel, "Campfire", 40, (255, 225, 180), (cx, 44), bold=True)

        # Energie-Anzeige
        player = self.player
        bar = pygame.Rect(cx - 200, 90, 400, 18)
        draw_energy_icon(panel, (bar.x - 22, bar.centery), 11)
        draw_bar(panel, bar, player.energy / player.max_energy, cfg.ENERGY_COLOR)
        draw_text(panel, f"{int(player.energy)}/{player.max_energy} Energy", 15, cfg.TEXT_COLOR, bar.center,
                  bold=True)

        items = self.items
        if not items:
            draw_text(panel, "Your backpack is empty. Catch some fish to grill!", 26, SUBTLE, (cx, 300))
        else:
            first = self.page * self.per_page
            for slot, catch in enumerate(items[first:first + self.per_page]):
                self._draw_card(panel, self.card_rect(slot), catch, first + slot == self.selected)

        if self.page_count > 1:
            draw_text(panel, f"Page {self.page + 1}/{self.page_count}", 18, cfg.TEXT_COLOR, (cx, 584), bold=True)

        catch = self.selected_catch
        button = pygame.Rect(cx - 150, 604, 300, 44)
        if catch:
            text = f"Grill  +{player.cook_energy(catch.fish)} Energy"
        else:
            text = "Grill"
        full = player.energy >= player.max_energy
        draw_small_button(panel, button, "You're full!" if full and catch else text, (190, 100, 40),
                          catch is not None and not full)
        self.add_hitbox(button, self._cook_selected)

        footer_y = self.rect.height - 22
        if self.message_timer > 0:
            draw_text(panel, self.message, 20, self.message_color, (cx, footer_y), bold=True)
        else:
            draw_text(panel, "Arrows  Select     Enter  Grill     Rarer fish give more energy     "
                             "C / ESC  Close", 16, SUBTLE, (cx, footer_y))

    def _draw_card(self, panel, rect, catch, selected):
        fish = catch.fish
        rarity_color = RARITIES[fish["rarity"]]["color"]
        if selected:
            rect = rect.move(0, -4)
        draw_card(panel, rect, selected, accent=rarity_color, radius=14)
        pygame.draw.rect(panel, rarity_color, (rect.x + 14, rect.y + 8, rect.width - 28, 4), border_radius=2)
        draw_fish(panel, fish, (rect.centerx, rect.y + 52), display_length(fish, 120), mutation=catch.mutation)
        draw_catch_name(panel, catch, (rect.centerx, rect.y + 98))
        # Energie statt Preis; Verkaufswert klein daneben (damit man nichts Wertvolles aus Versehen isst)
        energy = self.player.cook_energy(fish)
        draw_energy_icon(panel, (rect.x + 22, rect.bottom - 18), 8)
        draw_text(panel, f"+{energy}", 18, cfg.ENERGY_COLOR, (rect.x + 34, rect.bottom - 10),
                  anchor="bottomleft", bold=True)
        draw_text(panel, f"${catch.value:,}", 16, cfg.MONEY_COLOR, (rect.right - 14, rect.bottom - 10),
                  anchor="bottomright")
        if any(catch in market.matching_catches(self.player, offer) for offer in self.player.market):
            tag = pygame.Rect(rect.right - 82, rect.y + 16, 70, 20)
            pygame.draw.rect(panel, (110, 50, 150), tag, border_radius=6)
            pygame.draw.rect(panel, cfg.MARKET_ACCENT, tag, 1, border_radius=6)
            draw_text(panel, "WANTED", 13, cfg.TEXT_COLOR, tag.center, bold=True, shadow=False)
