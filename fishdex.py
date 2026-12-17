"""
Das Fischlexikon („Fishdex“): alle Fischarten, sortiert nach Ort (eine Zeile pro Ort,
bei vielen Orten wird zeilenweise gescrollt).
Gefangene Fische mit Bild, Anzahl und Rekordgröße, unbekannte als
dunkle Silhouette mit „???“. Kleine Punkte zeigen, welche Mutationen
einer Art schon gefangen wurden.
"""

import pygame

import settings as cfg
from fish_art import draw_fish, display_length
from fish_data import FISH, RARITIES, BOSS_DIFFICULTY
from inventory import condition_text
from mutation_data import MUTATIONS
from ui import draw_card, draw_condition_icon, draw_text, get_font, lerp_color
from windows import Window

SUBTLE = (200, 214, 226)
SILHOUETTE = (14, 24, 38)
BOSS_COLOR = BOSS_DIFFICULTY["color"]
MYTHIC_COLOR = RARITIES["Mythic"]["color"]
LOCATIONS = list(dict.fromkeys(fish["location"] for fish in FISH))  # Reihenfolge wie in fish_data


class FishdexWindow(Window):
    CARD_W, CARD_H = 108, 106
    GAP_X, GAP_Y = 8, 10
    LABEL_W = 96          # Breite der Spalte mit den Ortsnamen
    GRID_TOP = 126
    VISIBLE_ROWS = 4

    def __init__(self, player):
        super().__init__((1200, 700))
        self.player = player
        # Fische als Tabelle: eine Zeile pro Ort
        self.rows = [[f for f in FISH if f["location"] == loc] for loc in LOCATIONS]
        self.cols = max(len(row) for row in self.rows)
        self.sel_row, self.sel_col = 0, 0
        self.first_row = 0    # oberste sichtbare Zeile
        grid_width = self.LABEL_W + self.cols * self.CARD_W + (self.cols - 1) * self.GAP_X
        self.grid_left = (self.rect.width - grid_width) // 2

    def card_rect(self, row, col):
        x = self.grid_left + self.LABEL_W + col * (self.CARD_W + self.GAP_X)
        y = self.GRID_TOP + (row - self.first_row) * (self.CARD_H + self.GAP_Y)
        return pygame.Rect(x, y, self.CARD_W, self.CARD_H)

    @property
    def visible_rows(self):
        return range(self.first_row, min(len(self.rows), self.first_row + self.VISIBLE_ROWS))

    @property
    def selected_fish(self):
        return self.rows[self.sel_row][self.sel_col]

    def _move(self, d_row, d_col):
        self.sel_row = (self.sel_row + d_row) % len(self.rows)
        self.sel_col = min(len(self.rows[self.sel_row]) - 1, (self.sel_col + d_col) % self.cols)
        # Ausgewählte Zeile sichtbar halten
        if self.sel_row < self.first_row:
            self.first_row = self.sel_row
        elif self.sel_row >= self.first_row + self.VISIBLE_ROWS:
            self.first_row = self.sel_row - self.VISIBLE_ROWS + 1

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_f, pygame.K_ESCAPE):
                self.close()
            elif event.key == pygame.K_LEFT:
                self._move(0, -1)
            elif event.key == pygame.K_RIGHT:
                self._move(0, 1)
            elif event.key == pygame.K_UP:
                self._move(-1, 0)
            elif event.key == pygame.K_DOWN:
                self._move(1, 0)
        elif event.type == pygame.MOUSEWHEEL:
            top = max(0, len(self.rows) - self.VISIBLE_ROWS)
            self.first_row = max(0, min(top, self.first_row - event.y))
        elif event.type == pygame.MOUSEMOTION:
            pos = self.local_pos(event.pos)
            for r in self.visible_rows:
                for c in range(len(self.rows[r])):
                    if self.card_rect(r, c).collidepoint(pos):
                        self.sel_row, self.sel_col = r, c

    # --- Zeichnen ------------------------------------------------------------------

    def draw_content(self, panel):
        cx = self.rect.width // 2
        draw_text(panel, "Fishdex", 40, cfg.TEXT_COLOR, (cx, 42), bold=True)
        self._draw_progress(panel, cx)

        for r in self.visible_rows:
            label_y = self.card_rect(r, 0).centery
            draw_text(panel, LOCATIONS[r], 20, cfg.TEXT_COLOR, (self.grid_left, label_y),
                      anchor="midleft", bold=True)
            for c, fish in enumerate(self.rows[r]):
                selected = (r, c) == (self.sel_row, self.sel_col)
                self._draw_card(panel, self.card_rect(r, c), fish, selected)
        self._draw_scroll_arrows(panel)

        self._draw_details(panel)
        draw_text(panel, "Arrow Keys / Mouse  Select      Mouse Wheel  Scroll      F / ESC  Close", 16, SUBTLE,
                  (cx, self.rect.height - 18))

    def _draw_scroll_arrows(self, panel):
        """Pfeile links neben dem Raster, wenn oben bzw. unten weitere Orte liegen."""
        x = self.grid_left + 30
        if self.first_row > 0:
            y = self.GRID_TOP - 10
            pygame.draw.polygon(panel, SUBTLE, [(x - 10, y + 4), (x + 10, y + 4), (x, y - 6)])
        if self.first_row + self.VISIBLE_ROWS < len(self.rows):
            y = self.GRID_TOP + self.VISIBLE_ROWS * (self.CARD_H + self.GAP_Y) - 2
            pygame.draw.polygon(panel, SUBTLE, [(x - 10, y - 4), (x + 10, y - 4), (x, y + 6)])

    def _draw_progress(self, panel, cx):
        """Fortschrittsbalken „7/28 discovered“."""
        found, total = self.player.discovered, len(FISH)
        bar = pygame.Rect(cx - 200, 80, 400, 22)
        pygame.draw.rect(panel, (12, 22, 36), bar, border_radius=11)
        fill = bar.copy()
        fill.width = int(bar.width * found / total)
        if fill.width > 0:
            pygame.draw.rect(panel, cfg.ZONE_COLOR, fill, border_radius=11)
        pygame.draw.rect(panel, cfg.BUTTON_BORDER, bar, 2, border_radius=11)
        draw_text(panel, f"{found}/{total} discovered", 17, cfg.TEXT_COLOR, bar.center, bold=True)

    def _draw_card(self, panel, rect, fish, selected):
        entry = self.player.fishdex.get(fish["id"])
        rarity_color = RARITIES[fish["rarity"]]["color"]
        if selected:
            rect = rect.move(0, -3)
        accent = (BOSS_COLOR if fish.get("boss") else rarity_color) if entry else None
        draw_card(panel, rect, selected, accent=accent, dim=entry is None)
        # Farbe oben in der Karte (für den ausgeschnittenen Teil der Mondsichel)
        background = cfg.CARD_SELECTED_TOP if selected else cfg.CARD_TOP
        if entry is None:
            background = lerp_color(background, (16, 24, 36), 0.45)

        # Symbol oben rechts, falls der Fisch nur nachts / bei Regen / bei Nebel beißt
        if fish.get("time") == "night":
            draw_condition_icon(panel, "moon", (rect.right - 14, rect.y + 14), 7, background)
        if fish.get("weather"):
            offset = 32 if fish.get("time") else 14
            draw_condition_icon(panel, fish["weather"], (rect.right - offset, rect.y + 14), 7)

        fish_center = (rect.centerx, rect.y + 36)
        length = display_length(fish, 76)
        if entry is None:
            # Unbekannt: nur dunkle Silhouette und Fragezeichen
            draw_fish(panel, fish, fish_center, length, silhouette=SILHOUETTE)
        else:
            draw_fish(panel, fish, fish_center, length)

        # Kennzeichnung oben links (nach dem Fisch, damit sie nicht verdeckt wird)
        if fish.get("boss"):
            draw_text(panel, "BOSS", 13, BOSS_COLOR, (rect.x + 8, rect.y + 5), anchor="topleft", bold=True)
        elif fish["rarity"] == "Mythic":
            draw_text(panel, "MYTHIC", 13, MYTHIC_COLOR, (rect.x + 8, rect.y + 5), anchor="topleft", bold=True)

        if entry is None:
            draw_text(panel, "???", 20, (150, 165, 180), (rect.centerx, rect.y + 80), bold=True)
            return
        draw_text(panel, fish["name"], 15, cfg.TEXT_COLOR, (rect.centerx, rect.y + 72), bold=True)
        draw_text(panel, f"x{entry['count']}", 14, cfg.MONEY_COLOR, (rect.x + 9, rect.bottom - 6),
                  anchor="bottomleft", bold=True)
        draw_text(panel, f"{entry['record']:.1f} cm", 14, SUBTLE, (rect.right - 9, rect.bottom - 6),
                  anchor="bottomright")
        self._draw_mutation_dots(panel, rect, entry)

    @staticmethod
    def _draw_mutation_dots(panel, rect, entry):
        """Ein Punkt pro gefangener Mutation am linken Kartenrand (unter einer BOSS/MYTHIC-Marke)."""
        caught = [m for m in MUTATIONS if m["id"] in entry.get("mutations", [])]
        for i, mutation in enumerate(caught):
            pos = (rect.x + 11, rect.y + 30 + i * 11)
            pygame.draw.circle(panel, (20, 28, 40), pos, 5)
            pygame.draw.circle(panel, mutation["color"], pos, 4)

    def _draw_details(self, panel):
        """Infozeile zum ausgewählten Fisch."""
        fish = self.selected_fish
        entry = self.player.fishdex.get(fish["id"])
        rarity = fish["rarity"]
        box = pygame.Rect(40, self.rect.height - 98, self.rect.width - 80, 62)
        pygame.draw.rect(panel, (14, 26, 42), box, border_radius=10)

        if entry is None and fish.get("boss"):
            text = f"???   |   A legendary boss lurks in the {fish['location']}. It rarely bites..."
            draw_text(panel, text, 19, SUBTLE, box.center)
            return
        if entry is None and rarity == "Mythic":
            text = f"???   |   A Mythic fish hides in the {fish['location']}. Level up your rod to find it!"
            draw_text(panel, text, 19, SUBTLE, box.center)
            return
        if entry is None:
            article = "An" if rarity[0] in "AEIOU" else "A"
            condition = condition_text(fish)
            hint = f"{condition}!" if condition else "Go find it!"
            text = f"???   |   {article} {rarity} fish lives in the {fish['location']}. {hint}"
            draw_text(panel, text, 19, SUBTLE, box.center)
            return
        low, high = fish["size"]
        parts = [
            (fish["name"], cfg.TEXT_COLOR),
            ("Boss" if fish.get("boss") else rarity, BOSS_COLOR if fish.get("boss") else RARITIES[rarity]["color"]),
            (f"Caught: {entry['count']}", SUBTLE),
            (f"Record: {entry['record']:.1f} cm", SUBTLE),
            (f"Size: {low}-{high} cm", SUBTLE),
            (condition_text(fish), (170, 200, 255)),
            (f"Base price: ${fish['price']}", cfg.MONEY_COLOR),
        ]
        self._draw_parts(panel, parts, box.centerx, box.y + 19, 19, 30)

        # Zweite Zeile: welche Mutationen schon gefangen wurden (grau = noch nicht)
        caught = entry.get("mutations", [])
        mutation_parts = [("Mutations:", SUBTLE)]
        for mutation in MUTATIONS:
            name = mutation["name"] + (" (night)" if mutation.get("time") == "night" else "")
            mutation_parts.append((name, mutation["color"] if mutation["id"] in caught else (95, 108, 122)))
        mutation_parts.append((f"{len(caught)}/{len(MUTATIONS)} found", SUBTLE))
        self._draw_parts(panel, mutation_parts, box.centerx, box.bottom - 17, 16, 22)

    @staticmethod
    def _draw_parts(panel, parts, center_x, y, font_size, gap):
        """Textteile nebeneinander, mittig ausgerichtet."""
        parts = [(text, color) for text, color in parts if text]
        widths = [get_font(font_size, True).size(text)[0] for text, _ in parts]
        x = center_x - (sum(widths) + gap * (len(parts) - 1)) / 2
        for (text, color), width in zip(parts, widths):
            draw_text(panel, text, font_size, color, (x, y), anchor="midleft", bold=True)
            x += width + gap
