"""
Der Laden: Angelruten und Köder kaufen und ausrüsten, dazu Tanks und Dekoration fürs Aquarium.

Fünf Reiter („Rods“, „Bags“, „Baits“, „Tanks“, „Decor“), jeweils eine scrollbare Liste mit Zeilen.
Manche Einträge sind erst ab einem bestimmten Angler-Level kaufbar.
Die Regeln fürs Kaufen stehen in player_data.py, hier ist nur die Oberfläche.
"""

import math

import pygame

import rod_level
import rod_skins
import settings as cfg
from aquarium_art import draw_decoration, draw_tank_icon
from aquarium_data import TANKS, DECORATIONS
from fish_data import FISH_BY_ID
from minigame import draw_fish_icon
from shop_data import RODS, BAITS, BAGS
from ui import draw_bar, draw_card, draw_text, draw_small_button, get_font, lerp_color
from windows import Window

TABS = ["Rods", "Bags", "Baits", "Tanks", "Decor"]
ROD_TAB, BAG_TAB, BAIT_TAB, TANK_TAB, DECOR_TAB = range(5)
ROW_TOP, ROW_HEIGHT, ROW_GAP = 150, 66, 8
VISIBLE_ROWS = 6   # so viele Zeilen passen untereinander, der Rest wird gescrollt
SUBTLE = (200, 214, 226)
LEVEL_COLOR = cfg.XP_COLOR
# Maßstab der Dekorations-Vorschau im Laden, damit alle etwa gleich hoch wirken
DECOR_PREVIEW = {"seagrass": 0.5, "kelp": 0.22, "pebbles": 0.9, "rock": 0.6, "coral": 0.45, "chest": 0.5}


def rod_stats(rod):
    """Kurzbeschreibung der Werte einer Rute, z. B. „Catch bar 125 | Rare +20%“."""
    parts = [f"Catch bar {rod['zone_size']}"]
    for rarity, factor in rod["rarity_bonus"].items():
        parts.append(f"{rarity} +{round((factor - 1) * 100)}%")
    return "   |   ".join(parts)


def bait_targets(bait, max_width=None, size=16):
    """Liste der Fische, die der Köder anlockt – bei Bedarf gekürzt auf „... +3 more“."""
    names = [FISH_BY_ID[fish_id]["name"] for fish_id in bait["targets"]]
    text = "Attracts: " + ", ".join(names)
    shown = len(names)
    while max_width and shown > 1 and get_font(size).size(text)[0] > max_width:
        shown -= 1
        text = "Attracts: " + ", ".join(names[:shown]) + f"  +{len(names) - shown} more"
    return text


def draw_rod_icon(surface, center, color):
    """Kleine schräge Angelrute mit Rolle."""
    x, y = center
    pygame.draw.line(surface, color, (x - 22, y + 20), (x + 24, y - 22), 4)
    pygame.draw.line(surface, cfg.LINE_COLOR, (x + 24, y - 22), (x + 26, y + 6), 1)
    pygame.draw.circle(surface, cfg.REEL_COLOR, (x - 12, y + 14), 6)
    pygame.draw.circle(surface, (90, 96, 104), (x - 12, y + 14), 6, 1)


def draw_bag_icon(surface, center, color):
    """Rucksack mit Klappe und Riemen."""
    x, y = center
    dark = lerp_color(color, (0, 0, 0), 0.35)
    pygame.draw.arc(surface, dark, (x - 9, y - 28, 18, 16), 0, math.pi, 3)
    body = pygame.Rect(x - 18, y - 20, 36, 42)
    pygame.draw.rect(surface, color, body, border_radius=9)
    pygame.draw.rect(surface, dark, (x - 18, y - 20, 36, 16), border_radius=9)
    pygame.draw.rect(surface, lerp_color(color, (255, 255, 255), 0.3), (x - 10, y + 4, 20, 12), border_radius=3)
    pygame.draw.circle(surface, (230, 210, 120), (x, y - 5), 3)


def draw_bait_icon(surface, center, bait, time=0.0):
    """Symbol eines Köders, je nach `icon` aus shop_data."""
    x, y = center
    color = bait["color"]
    dark = lerp_color(color, (0, 0, 0), 0.35)
    icon = bait["icon"]
    if icon == "worm":
        points = [(x - 22 + i * 4, y + math.sin(i * 0.9 + time * 4) * 6) for i in range(12)]
        pygame.draw.lines(surface, color, False, points, 6)
        pygame.draw.circle(surface, dark, points[-1], 3)
    elif icon == "dough":
        pygame.draw.circle(surface, color, (x, y), 16)
        pygame.draw.circle(surface, dark, (x, y), 16, 2)
        pygame.draw.circle(surface, lerp_color(color, (255, 255, 255), 0.5), (x - 5, y - 5), 4)
    elif icon == "minnow":
        draw_fish_icon(surface, (x, y), color, 40, math.sin(time * 6))
    elif icon == "blob":
        for dx, dy, r in ((-6, 2, 11), (6, 4, 10), (0, -6, 10)):
            pygame.draw.circle(surface, color, (x + dx, y + dy), r)
        for i in range(3):  # „Gestankwolken“
            pygame.draw.arc(surface, (150, 170, 90), (x - 12 + i * 8, y - 26, 8, 10), 0, math.pi, 2)
    elif icon == "squid":
        for i in range(5):
            tx = x - 8 + i * 4
            pygame.draw.line(surface, dark, (tx, y + 4), (tx + math.sin(time * 5 + i) * 3, y + 20), 2)
        pygame.draw.ellipse(surface, color, (x - 11, y - 20, 22, 28))
        pygame.draw.circle(surface, (30, 30, 30), (x - 4, y - 2), 2)
        pygame.draw.circle(surface, (30, 30, 30), (x + 4, y - 2), 2)
    elif icon == "lure":
        glow = 0.5 + 0.5 * math.sin(time * 3)
        pygame.draw.circle(surface, lerp_color((60, 60, 40), color, glow), (x, y), 20, 2)
        pygame.draw.ellipse(surface, color, (x - 9, y - 16, 18, 30))
        pygame.draw.ellipse(surface, dark, (x - 9, y - 16, 18, 30), 2)
        pygame.draw.arc(surface, (200, 200, 205), (x - 6, y + 10, 12, 12), math.pi, math.tau, 2)
    elif icon == "cricket":
        pygame.draw.ellipse(surface, color, (x - 16, y - 7, 28, 14))
        pygame.draw.circle(surface, dark, (x + 13, y - 2), 6)
        for dx in (-8, 0):  # Beine
            pygame.draw.line(surface, dark, (x + dx, y + 4), (x + dx - 5, y + 14), 2)
        pygame.draw.lines(surface, dark, False, [(x - 6, y - 4), (x - 16, y - 16), (x - 22, y + 6)], 2)
        pygame.draw.line(surface, dark, (x + 16, y - 6), (x + 24, y - 18 + math.sin(time * 6) * 2), 1)
    elif icon == "krill":
        points = [(x - 18 + i * 6, y + 6 - math.sin(i / 6 * math.pi) * 14) for i in range(7)]
        for i, point in enumerate(points):
            pygame.draw.circle(surface, color if i % 2 else dark, point, 6 - abs(i - 3) * 0.6)
        for i in range(4):
            pygame.draw.line(surface, dark, (x - 8 + i * 5, y + 2), (x - 10 + i * 5, y + 12), 1)
        pygame.draw.circle(surface, (30, 30, 30), (int(points[-1][0]), int(points[-1][1]) - 1), 2)
    elif icon == "pearl":
        glow = 0.5 + 0.5 * math.sin(time * 2.5)
        for r in (22, 18):
            pygame.draw.circle(surface, lerp_color((40, 30, 60), color, glow * (24 - r) / 6), (x, y), r, 2)
        pygame.draw.circle(surface, color, (x, y), 13)
        pygame.draw.circle(surface, lerp_color(color, (255, 255, 255), 0.7), (x - 4, y - 4), 5)


class ShopWindow(Window):
    def __init__(self, player):
        super().__init__((1000, 690))
        self.player = player
        self.tab = 0
        self.selected = [0] * len(TABS)  # Auswahl je Reiter
        self.scroll = [0] * len(TABS)    # erste sichtbare Zeile je Reiter

    @property
    def items(self):
        return (RODS, BAGS, BAITS, TANKS, DECORATIONS)[self.tab]

    def row_rect(self, index):
        """Rechteck der Zeile `index` (Position in der ganzen Liste, nicht nur der sichtbaren)."""
        slot = index - self.scroll[self.tab]
        return pygame.Rect(40, ROW_TOP + slot * (ROW_HEIGHT + ROW_GAP), self.rect.width - 80, ROW_HEIGHT)

    @property
    def visible(self):
        """Indizes der gerade sichtbaren Zeilen."""
        first = self.scroll[self.tab]
        return range(first, min(len(self.items), first + VISIBLE_ROWS))

    def _select(self, index):
        """Zeile auswählen und so scrollen, dass sie sichtbar ist."""
        index %= len(self.items)
        self.selected[self.tab] = index
        first = self.scroll[self.tab]
        if index < first:
            self.scroll[self.tab] = index
        elif index >= first + VISIBLE_ROWS:
            self.scroll[self.tab] = index - VISIBLE_ROWS + 1

    def _scroll(self, amount):
        top = max(0, len(self.items) - VISIBLE_ROWS)
        self.scroll[self.tab] = max(0, min(top, self.scroll[self.tab] + amount))

    # --- Aktionen ----------------------------------------------------------------

    def _switch_tab(self, tab=None):
        self.tab = (self.tab + 1) % len(TABS) if tab is None else tab

    def _primary(self, index):
        """Hauptaktion einer Zeile: Rute kaufen/ausrüsten, Rucksack kaufen bzw. Köder-Packung kaufen."""
        if self.tab == ROD_TAB:
            rod = RODS[index]
            if rod["id"] == self.player.rod_id:
                return
            if rod["id"] in self.player.owned_rods:
                ok, message = self.player.equip_rod(rod["id"])
            else:
                ok, message = self.player.buy_rod(rod["id"])
        elif self.tab == BAG_TAB:
            ok, message = self.player.buy_bag(BAGS[index]["id"])
        elif self.tab == TANK_TAB:
            ok, message = self.player.buy_tank(TANKS[index]["id"])
        elif self.tab == DECOR_TAB:
            ok, message = self.player.buy_decoration(DECORATIONS[index]["id"])
        else:
            ok, message = self.player.buy_bait(BAITS[index]["id"])
        self.show_message(message, ok)

    def _toggle_bait(self, index):
        ok, message = self.player.toggle_bait(BAITS[index]["id"])
        self.show_message(message, ok)

    # --- Eingaben ----------------------------------------------------------------

    def handle_event(self, event):
        if self.click(event):
            return
        index = self.selected[self.tab]
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_s, pygame.K_ESCAPE):
                self.close()
            elif event.key in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT):
                self._switch_tab()
            elif event.key == pygame.K_UP:
                self._select(index - 1)
            elif event.key == pygame.K_DOWN:
                self._select(index + 1)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._primary(index)
            elif event.key == pygame.K_e and self.tab == BAIT_TAB:
                self._toggle_bait(index)
        elif event.type == pygame.MOUSEWHEEL:
            self._scroll(-event.y)
        elif event.type == pygame.MOUSEMOTION:
            pos = self.local_pos(event.pos)
            for i in self.visible:
                if self.row_rect(i).collidepoint(pos):
                    self.selected[self.tab] = i

    # --- Zeichnen ------------------------------------------------------------------

    def draw_content(self, panel):
        cx = self.rect.width // 2
        draw_text(panel, "Shop", 40, cfg.TEXT_COLOR, (cx, 44), bold=True)
        draw_text(panel, f"${self.player.money:,}", 30, cfg.MONEY_COLOR,
                  (self.rect.width - 40, 44), anchor="midright", bold=True)

        # Reiter
        draw_text(panel, f"Angler Lv {self.player.angler_level}", 20, cfg.ANGLER_COLOR, (40, 44),
                  anchor="midleft", bold=True)
        for i, name in enumerate(TABS):
            rect = pygame.Rect(cx - 415 + i * 170, 82, 150, 40)
            color = cfg.BUTTON_HOVER if i == self.tab else cfg.BUTTON_COLOR
            draw_small_button(panel, rect, name, color, size=21)
            self.add_hitbox(rect, lambda i=i: self._switch_tab(i))

        for i in self.visible:
            item = self.items[i]
            selected = i == self.selected[self.tab]
            if self.tab == ROD_TAB:
                self._draw_rod_row(panel, i, item, selected)
            elif self.tab == BAG_TAB:
                self._draw_bag_row(panel, i, item, selected)
            elif self.tab == TANK_TAB:
                self._draw_tank_row(panel, i, item, selected)
            elif self.tab == DECOR_TAB:
                self._draw_decor_row(panel, i, item, selected)
            else:
                self._draw_bait_row(panel, i, item, selected)
        self._draw_scroll_arrows(panel, cx)

        # Beschreibung des ausgewählten Eintrags (bei gelevelten Ruten die Boni) oder eine Meldung
        box = pygame.Rect(40, 602, self.rect.width - 80, 46)
        pygame.draw.rect(panel, (10, 20, 34), box, border_radius=10)
        item = self.items[self.selected[self.tab]]
        level = self.player.rod_level(item["id"]) if self.tab == ROD_TAB else 1
        if self.message_timer > 0:
            draw_text(panel, self.message, 21, self.message_color, box.center, bold=True)
        elif not self.player.has_level(item):
            draw_text(panel, f"Locked: reach Angler level {item['level']} to buy this.   {item['description']}",
                      18, cfg.LOCK_COLOR, box.center, bold=True)
        elif level > 1:
            draw_text(panel, f"Level {level} bonus:   " + rod_level.level_bonus_text(level), 19,
                      LEVEL_COLOR, box.center, bold=True)
        else:
            draw_text(panel, item["description"], 19, SUBTLE, box.center)

        hint = "Tab  Switch     Up/Down/Wheel  Select     Enter  Buy / Equip"
        if self.tab == BAIT_TAB:
            hint += "     E  Equip bait"
        draw_text(panel, hint + "     S / ESC  Close", 16, SUBTLE, (cx, self.rect.height - 20))

    def _draw_scroll_arrows(self, panel, cx):
        """Kleine Pfeile, wenn oberhalb bzw. unterhalb noch weitere Zeilen liegen."""
        first = self.scroll[self.tab]
        if first > 0:
            y = ROW_TOP - 12
            pygame.draw.polygon(panel, SUBTLE, [(cx - 10, y + 4), (cx + 10, y + 4), (cx, y - 5)])
        if first + VISIBLE_ROWS < len(self.items):
            y = ROW_TOP + VISIBLE_ROWS * (ROW_HEIGHT + ROW_GAP) - 2
            pygame.draw.polygon(panel, SUBTLE, [(cx - 10, y - 4), (cx + 10, y - 4), (cx, y + 5)])

    def _draw_row_background(self, panel, rect, selected, highlight=False, locked=False):
        draw_card(panel, rect, selected, accent=(120, 200, 130) if highlight else None, dim=locked)

    def _buy_button(self, panel, rect, index, item, text):
        """Kauf-Button – oder „Requires Lv X“, solange das Angler-Level zu niedrig ist."""
        if not self.player.has_level(item):
            draw_small_button(panel, rect, f"Requires Lv {item['level']}", cfg.DANGER_COLOR, False, size=17)
            pygame.draw.rect(panel, cfg.LOCK_COLOR, rect, 2, border_radius=10)
        else:
            draw_small_button(panel, rect, text, cfg.BUY_COLOR, self.player.money >= item["price"])
        self.add_hitbox(rect, lambda i=index: self._primary(i))

    def _draw_rod_row(self, panel, index, rod, selected):
        rect = self.row_rect(index)
        owned = rod["id"] in self.player.owned_rods
        equipped = rod["id"] == self.player.rod_id
        self._draw_row_background(panel, rect, selected, equipped, not owned and not self.player.has_level(rod))

        rod_skins.draw_rod_preview(panel, (rect.x + 46, rect.centery), self.player.skin(rod["id"]), 62, self.time)
        name_rect = draw_text(panel, rod["name"], 22, cfg.TEXT_COLOR, (rect.x + 96, rect.y + 8),
                              anchor="topleft", bold=True)
        if owned:
            self._draw_level(panel, rod["id"], name_rect)
        draw_text(panel, rod_stats(rod), 16, SUBTLE, (rect.x + 96, rect.y + 38), anchor="topleft")

        button = pygame.Rect(rect.right - 180, rect.y + 12, 164, 42)
        if equipped:
            draw_text(panel, "Equipped", 20, (140, 230, 150), button.center, bold=True)
        elif owned:
            draw_small_button(panel, button, "Equip", cfg.BUTTON_HOVER)
            self.add_hitbox(button, lambda i=index: self._primary(i))
        else:
            self._buy_button(panel, button, index, rod, f"Buy  ${rod['price']:,}")

    def _draw_level(self, panel, rod_id, name_rect):
        """„Lv 12“ und ein kleiner XP-Balken neben dem Namen einer Rute."""
        level, xp, needed = rod_level.level_info(self.player.rod_xp.get(rod_id, 0))
        text = "Lv MAX" if not needed else f"Lv {level}"
        label = draw_text(panel, text, 19, LEVEL_COLOR, (name_rect.right + 14, name_rect.centery),
                          anchor="midleft", bold=True)
        bar = pygame.Rect(label.right + 10, name_rect.centery - 3, 110, 7)
        draw_bar(panel, bar, 1.0 if not needed else xp / needed, LEVEL_COLOR)
        if needed:
            draw_text(panel, f"{xp}/{needed} XP", 14, SUBTLE, (bar.right + 8, bar.centery), anchor="midleft")

    def _draw_bag_row(self, panel, index, bag, selected):
        rect = self.row_rect(index)
        owned = bag["id"] in self.player.owned_bags
        in_use = owned and bag["capacity"] == self.player.capacity
        self._draw_row_background(panel, rect, selected, in_use, not owned and not self.player.has_level(bag))

        draw_bag_icon(panel, (rect.x + 46, rect.centery + 3), bag["color"])
        draw_text(panel, bag["name"], 22, cfg.TEXT_COLOR, (rect.x + 96, rect.y + 8), anchor="topleft", bold=True)
        draw_text(panel, f"Carries {bag['capacity']} fish", 16, SUBTLE, (rect.x + 96, rect.y + 38), anchor="topleft")

        button = pygame.Rect(rect.right - 180, rect.y + 12, 164, 42)
        if in_use:
            draw_text(panel, "In use", 20, (140, 230, 150), button.center, bold=True)
        elif owned:
            draw_text(panel, "Owned", 20, SUBTLE, button.center, bold=True)
        else:
            self._buy_button(panel, button, index, bag, f"Buy  ${bag['price']:,}")

    def _draw_tank_row(self, panel, index, tank, selected):
        rect = self.row_rect(index)
        owned = tank["id"] in self.player.owned_tanks
        in_use = owned and tank["id"] == self.player.tank["id"]
        self._draw_row_background(panel, rect, selected, in_use, not owned and not self.player.has_level(tank))

        draw_tank_icon(panel, (rect.x + 46, rect.centery + 2), tank["color"], 0.9)
        draw_text(panel, tank["name"], 22, cfg.TEXT_COLOR, (rect.x + 96, rect.y + 8), anchor="topleft", bold=True)
        draw_text(panel, f"Aquarium with {tank['capacity']} spots", 16, SUBTLE, (rect.x + 96, rect.y + 38),
                  anchor="topleft")

        button = pygame.Rect(rect.right - 180, rect.y + 12, 164, 42)
        if in_use:
            draw_text(panel, "In use", 20, (140, 230, 150), button.center, bold=True)
        elif owned:
            draw_text(panel, "Owned", 20, SUBTLE, button.center, bold=True)
        else:
            self._buy_button(panel, button, index, tank, f"Buy  ${tank['price']:,}")

    def _draw_decor_row(self, panel, index, decoration, selected):
        rect = self.row_rect(index)
        owned = decoration["id"] in self.player.decorations
        self._draw_row_background(panel, rect, selected, owned, not owned and not self.player.has_level(decoration))

        # Kleine Vorschau, unten bündig in der Zeile
        draw_decoration(panel, decoration, (rect.x + 46, rect.bottom - 8), DECOR_PREVIEW[decoration["kind"]],
                        self.time)
        draw_text(panel, decoration["name"], 22, cfg.TEXT_COLOR, (rect.x + 96, rect.y + 8), anchor="topleft",
                  bold=True)
        draw_text(panel, f"Visitors pay +{round(decoration['bonus'] * 100)}% entry", 16, SUBTLE,
                  (rect.x + 96, rect.y + 38), anchor="topleft")

        button = pygame.Rect(rect.right - 180, rect.y + 12, 164, 42)
        if owned:
            draw_text(panel, "In aquarium", 20, (140, 230, 150), button.center, bold=True)
        else:
            self._buy_button(panel, button, index, decoration, f"Buy  ${decoration['price']:,}")

    def _draw_bait_row(self, panel, index, bait, selected):
        rect = self.row_rect(index)
        count = self.player.baits.get(bait["id"], 0)
        equipped = bait["id"] == self.player.bait_id
        self._draw_row_background(panel, rect, selected, equipped, not self.player.has_level(bait))

        draw_bait_icon(panel, (rect.x + 46, rect.centery), bait, self.time)
        name_rect = draw_text(panel, bait["name"], 22, cfg.TEXT_COLOR, (rect.x + 96, rect.y + 8),
                              anchor="topleft", bold=True)
        if count:
            draw_text(panel, f"x{count}", 20, cfg.MONEY_COLOR, (name_rect.right + 12, name_rect.centery),
                      anchor="midleft", bold=True)
        draw_text(panel, bait_targets(bait, rect.width - 440), 16, SUBTLE, (rect.x + 96, rect.y + 38), anchor="topleft")

        buy = pygame.Rect(rect.right - 180, rect.y + 12, 164, 42)
        self._buy_button(panel, buy, index, bait, f"Buy {bait['amount']}  ${bait['price']:,}")

        equip = pygame.Rect(rect.right - 330, rect.y + 12, 136, 42)
        if equipped:
            draw_small_button(panel, equip, "Unequip", cfg.BUTTON_COLOR)
            self.add_hitbox(equip, lambda i=index: self._toggle_bait(i))
        elif count:
            draw_small_button(panel, equip, "Equip", cfg.BUTTON_HOVER)
            self.add_hitbox(equip, lambda i=index: self._toggle_bait(i))
