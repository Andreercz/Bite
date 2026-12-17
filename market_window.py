"""
Das Schwarzmarkt-Fenster: Händler suchen bestimmte Fische und zahlen dafür mehr Geld und Extra-XP.
Die Regeln stehen in market.py und player_data.py, hier ist nur die Oberfläche.
"""

import math

import pygame

import market
import market_data as md
import settings as cfg
from fish_art import draw_fish, display_length
from fish_data import FISH_BY_ID, RARITIES
from ui import draw_card, draw_small_button, draw_text, lerp_color
from windows import Window

ROW_TOP, ROW_HEIGHT, ROW_GAP = 96, 92, 8
SUBTLE = (205, 195, 220)


def draw_trader(surface, center, trader, time=0.0):
    """Händler mit Kapuze, nur das Gesicht und leuchtende Augen sind zu sehen."""
    x, y = center
    hood = trader["hood"]
    dark = lerp_color(hood, (0, 0, 0), 0.45)
    # Umhang und Kapuze
    pygame.draw.polygon(surface, dark, [(x - 30, y + 38), (x - 20, y + 4), (x + 20, y + 4), (x + 30, y + 38)])
    pygame.draw.circle(surface, hood, (x, y - 4), 26)
    pygame.draw.polygon(surface, hood, [(x - 26, y - 4), (x, y - 40), (x + 26, y - 4)])
    # Gesicht im Schatten der Kapuze
    pygame.draw.ellipse(surface, (20, 14, 24), (x - 17, y - 18, 34, 36))
    pygame.draw.ellipse(surface, lerp_color(trader["skin"], (0, 0, 0), 0.35), (x - 12, y - 8, 24, 26))
    blink = (time * 0.7 + x * 0.01) % 4 > 3.85
    if not blink:
        for dx in (-5, 5):
            pygame.draw.circle(surface, (255, 230, 150), (x + dx, y + 1), 2)


class MarketWindow(Window):
    def __init__(self, player):
        super().__init__((1000, 690), cfg.MARKET_TOP, cfg.MARKET_BOTTOM, cfg.MARKET_ACCENT)
        self.player = player
        self.selected = 0

    def row_rect(self, index):
        return pygame.Rect(36, ROW_TOP + index * (ROW_HEIGHT + ROW_GAP), self.rect.width - 72, ROW_HEIGHT)

    @property
    def rows(self):
        """Anzahl Zeilen: aktive Händler plus gesperrte Plätze."""
        return len(md.SLOT_LEVELS)

    # --- Aktionen ----------------------------------------------------------------

    def _sell(self, index):
        if index >= len(self.player.market):
            return
        ok, message, _ = self.player.sell_to_trader(index)
        self.show_message(message, ok)

    # --- Eingaben ----------------------------------------------------------------

    def handle_event(self, event):
        if self.click(event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_b, pygame.K_ESCAPE):
                self.close()
            elif event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % max(1, len(self.player.market))
            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % max(1, len(self.player.market))
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._sell(self.selected)
        elif event.type == pygame.MOUSEMOTION:
            pos = self.local_pos(event.pos)
            for i in range(len(self.player.market)):
                if self.row_rect(i).collidepoint(pos):
                    self.selected = i

    # --- Zeichnen ------------------------------------------------------------------

    def draw_content(self, panel):
        cx = self.rect.width // 2
        draw_text(panel, "Black Market", 40, (235, 210, 255), (cx, 40), bold=True)
        draw_text(panel, f"${self.player.money:,}", 30, cfg.MONEY_COLOR,
                  (self.rect.width - 40, 40), anchor="midright", bold=True)
        draw_text(panel, "Psst... they pay extra.", 16, SUBTLE, (40, 40), anchor="midleft")

        for i in range(self.rows):
            if i < len(self.player.market):
                self._draw_offer(panel, i, self.player.market[i])
            else:
                self._draw_locked(panel, i, md.SLOT_LEVELS[i])

        footer_y = self.rect.height - 22
        if self.message_timer > 0:
            draw_text(panel, self.message, 20, self.message_color, (cx, footer_y), bold=True)
        else:
            draw_text(panel, "Up/Down  Select      Enter  Sell      Offers change over time      B / ESC  Close",
                      16, SUBTLE, (cx, footer_y))

    def _draw_offer(self, panel, index, offer):
        rect = self.row_rect(index)
        selected = index == self.selected
        fish = FISH_BY_ID[offer["fish_id"]]
        matches = market.matching_catches(self.player, offer)
        if selected:
            rect = rect.move(0, -3)
        draw_card(panel, rect, selected, accent=cfg.MARKET_ACCENT if matches else None)

        trader = md.TRADERS[offer["trader"]]
        draw_trader(panel, (rect.x + 50, rect.centery + 4), trader, self.time)
        draw_text(panel, trader["name"], 20, cfg.TEXT_COLOR, (rect.x + 96, rect.y + 10), anchor="topleft", bold=True)
        draw_text(panel, f"“{trader['quote']}”", 14, SUBTLE, (rect.x + 96, rect.y + 36), anchor="topleft")
        # Restzeit
        seconds = max(0, int(offer["time_left"]))
        draw_text(panel, f"Leaves in {seconds // 60}:{seconds % 60:02d}", 14, (170, 160, 190),
                  (rect.x + 96, rect.y + 62), anchor="topleft")

        # Gesuchter Fisch
        fish_x = rect.x + 410
        wiggle = math.sin(self.time * 2 + index) * 3
        draw_fish(panel, fish, (fish_x, rect.centery - 8), display_length(fish, 70), wiggle)
        rarity_color = RARITIES[fish["rarity"]]["color"]
        draw_text(panel, fish["name"], 17, rarity_color, (fish_x, rect.y + 64), bold=True)
        want = f"min. {offer['min_size']} cm" if offer["min_size"] else "any size"
        draw_text(panel, want, 14, SUBTLE, (fish_x, rect.y + 82))

        # Belohnung
        draw_text(panel, f"${offer['money']:,}", 24, cfg.MONEY_COLOR, (rect.x + 600, rect.y + 28), bold=True)
        draw_text(panel, f"+{offer['xp']} XP", 17, cfg.ANGLER_COLOR, (rect.x + 600, rect.y + 58), bold=True)

        # Verkaufen
        button = pygame.Rect(rect.right - 196, rect.y + 16, 180, 42)
        draw_small_button(panel, button, "Sell", (130, 70, 170), bool(matches), size=20)
        self.add_hitbox(button, lambda i=index: self._sell(i))
        have = f"You have {len(matches)}" if matches else "Not in your backpack"
        draw_text(panel, have, 14, cfg.MESSAGE_GOOD if matches else (170, 160, 190),
                  (button.centerx, button.bottom + 14))

    def _draw_locked(self, panel, index, level):
        rect = self.row_rect(index)
        draw_card(panel, rect, dim=True)
        draw_text(panel, f"Another buyer shows up at Angler level {level}", 19, (150, 140, 165),
                  rect.center, bold=True)
