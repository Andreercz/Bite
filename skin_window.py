"""
Das Skin-Fenster: alle Tarnungen einer Rute mit Vorschau, Aufgabe und Fortschritt.
Oben wählt man die Rute (Tab / Klick auf die Pfeile), darunter liegen die Skins im Raster.
"""

import pygame

import rod_skins
import settings as cfg
from shop_data import RODS
from ui import draw_bar, draw_card, draw_small_button, draw_text, lerp_color
from windows import Window

COLS = 5
CARD_W, CARD_H = 194, 128
GAP = 12
GRID_TOP = 136
SUBTLE = (200, 214, 226)
ANTIMATTER_COLOR = (220, 130, 255)


class SkinWindow(Window):
    def __init__(self, player):
        super().__init__((1100, 690))
        self.player = player
        self.rod_index = next(i for i, rod in enumerate(RODS) if rod["id"] == player.rod_id)
        self.selected = 0
        self.grid_left = (self.rect.width - (COLS * CARD_W + (COLS - 1) * GAP)) // 2

    @property
    def rod(self):
        return RODS[self.rod_index]

    @property
    def skins(self):
        return rod_skins.skins_for_rod(self.rod["id"])

    def card_rect(self, index):
        col, row = index % COLS, index // COLS
        return pygame.Rect(self.grid_left + col * (CARD_W + GAP), GRID_TOP + row * (CARD_H + GAP), CARD_W, CARD_H)

    # --- Aktionen ----------------------------------------------------------------

    def _switch_rod(self, step):
        self.rod_index = (self.rod_index + step) % len(RODS)
        self.selected = min(self.selected, len(self.skins) - 1)

    def _equip(self, index):
        rod_id = self.rod["id"]
        if rod_id not in self.player.owned_rods:
            self.show_message("Buy this rod in the shop first!", good=False)
            return
        ok, message = self.player.equip_skin(rod_id, self.skins[index]["id"])
        self.show_message(message, ok)

    # --- Eingaben ----------------------------------------------------------------

    def handle_event(self, event):
        if self.click(event):
            return
        count = len(self.skins)
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_k, pygame.K_ESCAPE):
                self.close()
            elif event.key == pygame.K_TAB:
                self._switch_rod(-1 if event.mod & pygame.KMOD_SHIFT else 1)
            elif event.key == pygame.K_LEFT:
                self.selected = (self.selected - 1) % count
            elif event.key == pygame.K_RIGHT:
                self.selected = (self.selected + 1) % count
            elif event.key == pygame.K_UP:
                self.selected = max(0, self.selected - COLS)
            elif event.key == pygame.K_DOWN:
                self.selected = min(count - 1, self.selected + COLS)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._equip(self.selected)
        elif event.type == pygame.MOUSEMOTION:
            pos = self.local_pos(event.pos)
            for i in range(count):
                if self.card_rect(i).collidepoint(pos):
                    self.selected = i

    # --- Zeichnen ------------------------------------------------------------------

    def draw_content(self, panel):
        cx = self.rect.width // 2
        draw_text(panel, "Rod Skins", 40, cfg.TEXT_COLOR, (cx, 42), bold=True)
        gold = sum(1 for rod in RODS if rod_skins.gold_skin(rod["id"])["id"] in self.player.skins)
        draw_text(panel, f"Gold rods: {gold}/{len(RODS)}", 20, cfg.MONEY_COLOR,
                  (self.rect.width - 40, 42), anchor="midright", bold=True)

        # Ruten-Auswahl mit Pfeilen
        owned = self.rod["id"] in self.player.owned_rods
        name = self.rod["name"] + ("" if owned else "  (not owned)")
        draw_text(panel, name, 26, cfg.TEXT_COLOR if owned else SUBTLE, (cx, 100), bold=True)
        unlocked = sum(1 for s in rod_skins.challenge_skins(self.rod["id"]) if s["id"] in self.player.skins)
        draw_text(panel, f"Skins unlocked: {unlocked}/10", 20, cfg.XP_COLOR, (40, 42), anchor="midleft", bold=True)
        for step, x in ((-1, cx - 260), (1, cx + 200)):
            arrow = pygame.Rect(x, 82, 60, 36)
            draw_small_button(panel, arrow, "<" if step < 0 else ">", cfg.BUTTON_COLOR, size=22)
            self.add_hitbox(arrow, lambda step=step: self._switch_rod(step))

        for i, skin in enumerate(self.skins):
            self._draw_card(panel, i, skin)

        self._draw_details(panel)
        footer_y = self.rect.height - 20
        if self.message_timer > 0:
            draw_text(panel, self.message, 20, self.message_color, (cx, footer_y), bold=True)
        else:
            draw_text(panel, "Tab  Switch rod      Arrows  Select      Enter  Equip      K / ESC  Close",
                      16, SUBTLE, (cx, footer_y))

    def _draw_card(self, panel, index, skin):
        rect = self.card_rect(index)
        selected = index == self.selected
        unlocked = skin["id"] in self.player.skins
        equipped = self.player.skin(self.rod["id"])["id"] == skin["id"]
        secret = skin.get("secret") and not unlocked
        if selected:
            rect = rect.move(0, -3)
        accent = None
        if equipped:
            accent = (120, 200, 130)
        elif unlocked and skin["pattern"] in ("gold", "antimatter"):
            accent = cfg.MONEY_COLOR if skin["pattern"] == "gold" else ANTIMATTER_COLOR
        draw_card(panel, rect, selected, accent=accent, dim=not unlocked)

        # Vorschau der Rute (gesperrte nur als dunkler Umriss, die geheime gar nicht)
        center = (rect.centerx, rect.y + 44)
        if secret:
            draw_text(panel, "?", 44, (120, 90, 150), center, bold=True)
        elif unlocked:
            rod_skins.draw_rod_preview(panel, center, skin, 150, self.time)
        else:
            shadow = {**skin, "pattern": "solid", "colors": [lerp_color(cfg.CARD_BOTTOM, (0, 0, 0), 0.4)]}
            rod_skins.draw_rod_preview(panel, center, shadow, 150)

        name = "???" if secret else skin["name"]
        color = ANTIMATTER_COLOR if skin["pattern"] == "antimatter" and not secret else (
            cfg.MONEY_COLOR if skin["pattern"] == "gold" else cfg.TEXT_COLOR)
        draw_text(panel, name, 17, color, (rect.centerx, rect.y + 84), bold=True)

        if equipped:
            draw_text(panel, "Equipped", 15, (140, 230, 150), (rect.centerx, rect.bottom - 16), bold=True)
        elif unlocked:
            button = pygame.Rect(0, 0, 100, 26)
            button.center = (rect.centerx, rect.bottom - 18)
            draw_small_button(panel, button, "Equip", cfg.BUTTON_HOVER, size=15)
            self.add_hitbox(button, lambda i=index: self._equip(i))
        else:
            current, goal = rod_skins.progress(self.player, skin)
            bar = pygame.Rect(rect.x + 16, rect.bottom - 22, rect.width - 70, 8)
            draw_bar(panel, bar, current / goal, cfg.XP_COLOR)
            draw_text(panel, f"{current}/{goal}", 14, SUBTLE, (rect.right - 14, bar.centery), anchor="midright")

    def _draw_details(self, panel):
        """Aufgabe des ausgewählten Skins."""
        skin = self.skins[self.selected]
        box = pygame.Rect(40, 568, self.rect.width - 80, 50)
        pygame.draw.rect(panel, (10, 20, 34), box, border_radius=10)
        unlocked = skin["id"] in self.player.skins
        if skin.get("secret") and not unlocked:
            text, color = "Secret skin. Rumour says it appears when every rod shines in gold...", ANTIMATTER_COLOR
        elif unlocked:
            text, color = f"{skin['name']}: unlocked!   ({rod_skins.challenge_text(skin)})", cfg.MESSAGE_GOOD
        else:
            current, goal = rod_skins.progress(self.player, skin)
            with_rod = "" if skin["challenge"]["type"] in ("all_skins", "all_gold") else \
                f" with the {self.rod['name']}"
            text, color = f"{skin['name']}: {rod_skins.challenge_text(skin)}{with_rod}   ({current}/{goal})", SUBTLE
        draw_text(panel, text, 19, color, box.center, bold=True)
