"""
Fenster für Fundstücke: das Fundfenster nach dem Einholen (Müll, Schatz oder
Flaschenpost zum Öffnen) und die Übersicht „Finds & Letters“ (Taste N) mit der
Müll-Sammlung und allen gelesenen Botschaften.
"""

import math

import pygame

import finds
import settings as cfg
from find_art import draw_find, draw_letter, draw_coin
from find_data import JUNK, BOTTLE, TREASURE, STORY
from shop_data import BAIT_BY_ID
from ui import draw_card, draw_text, lerp_color
from windows import Window

SUBTLE = (200, 214, 226)
KIND_COLORS = {"story": (200, 170, 255), "hint": (130, 210, 255), "map": TREASURE["color"]}


def blink_color(time):
    """Blinkende Farbe für Hinweise wie „SPACE  Continue“."""
    alpha = 0.55 + 0.45 * math.sin(time * 4)
    return lerp_color(cfg.PANEL_COLOR, (215, 228, 238), alpha)


# =============================================================================
# Fundfenster
# =============================================================================

class FindWindow(Window):
    """
    Zeigt ein frisch eingeholtes Fundstück. Eine Flaschenpost wird mit SPACE geöffnet,
    dann rollt sich der Zettel mit der Botschaft auf.
    """

    MIN_TIME = 0.6     # so lange mindestens zeigen (gegen versehentliches Wegdrücken)
    UNFOLD_TIME = 0.7  # so lange rollt sich der Zettel auf
    HEADER_LINE = None

    def __init__(self, result):
        super().__init__((620, 450))
        self.result = result
        self.find_id = result["find"]
        self.is_bottle = self.find_id == BOTTLE["id"]
        self.is_treasure = self.find_id == TREASURE["id"]
        self.opened_at = None   # Zeitpunkt, an dem die Flasche geöffnet wurde

    @property
    def opened(self):
        return self.opened_at is not None

    def _press(self):
        if self.is_bottle and not self.opened:
            self.opened_at = self.time
        elif not self.is_bottle or self.time - self.opened_at >= self.MIN_TIME:
            self.close()

    def handle_event(self, event):
        if self.time < self.MIN_TIME:
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.close()   # die Botschaft steht trotzdem im Logbuch (N)
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
            self._press()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._press()

    def draw_content(self, panel):
        cx = self.rect.width // 2
        name = finds.find_name(self.find_id)
        if self.is_bottle and self.opened:
            self._draw_letter(panel)
        elif self.is_bottle:
            self._draw_item(panel, "A Message in a Bottle!", BOTTLE["color"])
            draw_text(panel, "There's a rolled-up note inside...", 22, SUBTLE, (cx, 330))
        elif self.is_treasure:
            self._draw_item(panel, "TREASURE!", TREASURE["color"], pulse=True)
            if self.result["bait"] is not None:
                bait_id, amount = self.result["bait"]
                reward = f"Found {amount}x {BAIT_BY_ID[bait_id]['name']}!"
            else:
                reward = f"Found ${self.result['money']:,}!"
            draw_text(panel, reward, 34, cfg.MONEY_COLOR, (cx, 330), bold=True)
            draw_text(panel, f"Treasures found: {self.result['count']}", 20, SUBTLE, (cx, 372))
        else:
            self._draw_item(panel, "Just junk...", SUBTLE)
            draw_text(panel, name, 38, cfg.TEXT_COLOR, (cx, 290), bold=True)
            draw_text(panel, f"Recycled for ${self.result['money']}", 24, cfg.MONEY_COLOR, (cx, 336), bold=True)
            draw_text(panel, f"In your collection: {self.result['count']}x {name}   (N)", 19, SUBTLE, (cx, 374))

        if self.time >= self.MIN_TIME:
            if self.is_bottle and not self.opened:
                hint = "SPACE  Open the bottle"
            elif self.is_bottle and self.time - self.opened_at < self.MIN_TIME:
                hint = ""
            else:
                hint = "SPACE  Continue"
            draw_text(panel, hint, 18, blink_color(self.time), (cx, 423), shadow=False)

    def _draw_item(self, panel, title, color, pulse=False):
        """Überschrift und das schwebende Fundstück (beim Schatz mit Lichtschein und Münzen)."""
        cx = self.rect.width // 2
        scale = 1.0 + 0.08 * math.sin(self.time * 7) if pulse else 1.0
        draw_text(panel, title, int(36 * scale), color, (cx, 40), bold=True)
        center = (cx, 165 + math.sin(self.time * 2.2) * 6)
        if self.is_treasure:
            glow = pygame.Surface((300, 300), pygame.SRCALPHA)
            for radius in range(140, 0, -20):
                pygame.draw.circle(glow, (*TREASURE["color"], 18), (150, 150), radius)
            panel.blit(glow, glow.get_rect(center=center))
            # Münzen kreisen um die Truhe
            for i in range(8):
                a = self.time * 1.3 + math.tau * i / 8
                draw_coin(panel, (int(center[0] + math.cos(a) * 150), int(center[1] + math.sin(a) * 70)), 9)
        draw_find(panel, self.find_id, center, 170, math.sin(self.time * 1.7) * 4)

    def _draw_letter(self, panel):
        title, text, kind = finds.message_view(self.result["message"])
        unfold = min(1.0, (self.time - self.opened_at) / self.UNFOLD_TIME)
        draw_text(panel, "Message in a Bottle", 26, KIND_COLORS[kind], (self.rect.width // 2, 34), bold=True)
        draw_letter(panel, pygame.Rect(46, 64, self.rect.width - 92, 330), title, text, 1 - (1 - unfold) ** 3)


# =============================================================================
# Übersicht: Sammlung und Logbuch
# =============================================================================

def list_label(message_id):
    """Kurzer Eintrag für die Liste, z. B. „Story: Day 23“ oder „Map: Lake“."""
    title, _, kind = finds.message_view(message_id)
    if kind == "map":
        return f"Map: {message_id[4:]}"
    if kind == "story":
        return f"Story: {title.split(': ', 1)[1]}"
    fish = finds.hint_fish(message_id)
    return f"Tip: {fish['name']}" if fish else "Tip"


class FindsWindow(Window):
    """Sammlung (Müll, Flaschen, Schätze) links, gelesene Botschaften rechts – zum nochmal Lesen."""

    ROW_H = 44
    VISIBLE_ROWS = 10
    LIST_RECT = pygame.Rect(360, 112, 240, 10 * 44)

    def __init__(self, player):
        super().__init__((1000, 690))
        self.player = player
        self.selected = 0
        self.scroll = 0

    @property
    def items(self):
        """Botschaften, die neueste zuerst."""
        return list(reversed(self.player.messages))

    def _select(self, index):
        count = len(self.items)
        self.selected = max(0, min(count - 1, index)) if count else 0
        # Liste so verschieben, dass die Auswahl sichtbar bleibt
        if self.selected < self.scroll:
            self.scroll = self.selected
        elif self.selected >= self.scroll + self.VISIBLE_ROWS:
            self.scroll = self.selected - self.VISIBLE_ROWS + 1

    def row_rect(self, slot):
        return pygame.Rect(self.LIST_RECT.x, self.LIST_RECT.y + slot * self.ROW_H, self.LIST_RECT.width,
                           self.ROW_H - 6)

    def handle_event(self, event):
        if self.click(event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_n, pygame.K_ESCAPE):
                self.close()
            elif event.key == pygame.K_UP:
                self._select(self.selected - 1)
            elif event.key == pygame.K_DOWN:
                self._select(self.selected + 1)
        elif event.type == pygame.MOUSEWHEEL:
            self._select(self.selected - event.y)

    # --- Zeichnen -------------------------------------------------------------------

    def draw_content(self, panel):
        cx = self.rect.width // 2
        draw_text(panel, "Finds & Letters", 40, cfg.TEXT_COLOR, (cx, 44), bold=True)
        self._draw_collection(panel)
        self._draw_messages(panel)
        draw_text(panel, "Up / Down  Select letter     Mouse Wheel  Scroll     N / ESC  Close", 16, SUBTLE,
                  (cx, self.rect.height - 22))

    def _draw_collection(self, panel):
        draw_text(panel, "Collection", 24, cfg.TEXT_COLOR, (40, 96), anchor="midleft", bold=True)
        player = self.player
        entries = [(j["id"], j["name"], player.junk.get(j["id"], 0), f"${j['value']} each") for j in JUNK]
        entries.append((BOTTLE["id"], "Bottles", player.bottles, "Letters inside!"))
        entries.append((TREASURE["id"], "Treasures", player.treasures, "Follow the maps"))
        for i, (find_id, name, count, note) in enumerate(entries):
            rect = pygame.Rect(30, 118 + i * 78, 300, 68)
            draw_card(panel, rect, dim=count == 0, radius=12)
            draw_find(panel, find_id, (rect.x + 40, rect.centery), 56)
            color = cfg.TEXT_COLOR if count else (140, 150, 162)
            draw_text(panel, name if count else "???", 20, color, (rect.x + 80, rect.y + 22), anchor="midleft",
                      bold=True)
            draw_text(panel, note if count else "Not found yet", 15, SUBTLE, (rect.x + 80, rect.y + 46),
                      anchor="midleft")
            draw_text(panel, f"x{count}", 22, cfg.MONEY_COLOR if count else (140, 150, 162),
                      (rect.right - 16, rect.centery), anchor="midright", bold=True)

        # Fortschritt der Geschichte und laufende Schatzkarte
        story_read = sum(1 for s in STORY if s["id"] in player.messages)
        draw_text(panel, f"Marlo's story: {story_read}/{len(STORY)} letters", 17, KIND_COLORS["story"],
                  (40, 520), anchor="midleft", bold=True)
        treasure = player.treasure_map
        if treasure is not None:
            text = f"Treasure map: {treasure['location']}, {treasure['casts']} bites left"
            draw_text(panel, text, 17, TREASURE["color"], (40, 548), anchor="midleft", bold=True)

    def _draw_messages(self, panel):
        draw_text(panel, "Letters", 24, cfg.TEXT_COLOR, (self.LIST_RECT.x + 10, 96), anchor="midleft", bold=True)
        items = self.items
        letter_rect = pygame.Rect(620, 82, 350, 520)
        if not items:
            draw_text(panel, "No letters yet.", 22, SUBTLE, letter_rect.center)
            draw_text(panel, "Bottles drift into every water...", 17, SUBTLE,
                      (letter_rect.centerx, letter_rect.centery + 32))
            return

        visible = items[self.scroll:self.scroll + self.VISIBLE_ROWS]
        for slot, message_id in enumerate(visible):
            index = self.scroll + slot
            rect = self.row_rect(slot)
            selected = index == self.selected
            draw_card(panel, rect, selected, radius=10)
            kind = finds.message_view(message_id)[2]
            pygame.draw.circle(panel, KIND_COLORS[kind], (rect.x + 18, rect.centery), 6)
            draw_text(panel, list_label(message_id), 16, cfg.TEXT_COLOR, (rect.x + 34, rect.centery),
                      anchor="midleft", bold=selected)
            self.add_hitbox(rect, lambda i=index: self._select(i))
        if self.scroll > 0:
            draw_text(panel, "...", 18, SUBTLE, (self.LIST_RECT.centerx, self.LIST_RECT.y - 6))
        if self.scroll + self.VISIBLE_ROWS < len(items):
            draw_text(panel, f"+{len(items) - self.scroll - self.VISIBLE_ROWS} more", 15, SUBTLE,
                      (self.LIST_RECT.centerx, self.LIST_RECT.bottom + 6))

        title, text, _ = finds.message_view(items[self.selected])
        draw_letter(panel, letter_rect, title, text, size=17)
