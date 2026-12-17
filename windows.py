"""
Fenster, die im Spiel über der Szene erscheinen:
das Fangfenster nach einem Fang und das Inventar.
"""

import math

import pygame

import market
import settings as cfg
from fish_art import draw_fish, display_length
from fish_data import RARITIES, BOSS_DIFFICULTY
from ui import draw_card, draw_shadow, draw_text, draw_small_button, gradient_surface, lerp, lerp_color

W, H = cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT
MONEY_COLOR = cfg.MONEY_COLOR


def draw_catch_name(panel, catch, center):
    """Name eines Fangs auf einer Karte – mutierte Fische in der Farbe ihrer Mutation."""
    mutation = catch.mutation_data
    color = mutation["color"] if mutation else cfg.TEXT_COLOR
    draw_text(panel, catch.name, 19 if len(catch.name) <= 16 else 16, color, center, bold=True)


class Window:
    """
    Basisklasse: ein Panel in der Bildschirmmitte, das kurz aufploppt.
    Unterklassen zeichnen ihren Inhalt in draw_content() in lokalen Koordinaten.
    """

    APPEAR_TIME = 0.22
    HEADER_LINE = 72   # y der Akzentlinie unter dem Titel (None = keine)

    def __init__(self, size, top=cfg.PANEL_TOP, bottom=cfg.PANEL_BOTTOM, accent=cfg.ACCENT):
        self.colors = (top, bottom)
        self.accent = accent
        self.rect = pygame.Rect((0, 0), size)
        self.rect.center = (W // 2, H // 2)
        self.panel = pygame.Surface(size, pygame.SRCALPHA)
        self.dim = pygame.Surface((W, H), pygame.SRCALPHA)
        self.dim.fill((5, 12, 24, 120))
        self.time = 0.0
        self.closed = False
        # Klickbare Flächen (Rechteck, Funktion) – werden beim Zeichnen neu gefüllt
        self.hitboxes = []
        # Kurze Meldung im Fenster (z. B. „Not enough money!“)
        self.message = ""
        self.message_color = cfg.TEXT_COLOR
        self.message_timer = 0.0

    def close(self):
        self.closed = True

    def local_pos(self, pos):
        """Bildschirm-Koordinaten -> Koordinaten innerhalb des Panels."""
        return pos[0] - self.rect.x, pos[1] - self.rect.y

    def show_message(self, text, good=True):
        self.message = text
        self.message_color = cfg.MESSAGE_GOOD if good else cfg.MESSAGE_BAD
        self.message_timer = 2.0

    def add_hitbox(self, rect, action):
        self.hitboxes.append((rect, action))

    def click(self, event):
        """Löst die Aktion unter dem Mauszeiger aus. Gibt True zurück, wenn etwas getroffen wurde."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = self.local_pos(event.pos)
            for rect, action in self.hitboxes:
                if rect.collidepoint(pos):
                    action()
                    return True
        return False

    def handle_event(self, event):
        pass

    def update(self, dt):
        self.time += dt
        self.message_timer = max(0.0, self.message_timer - dt)

    def draw_content(self, panel):
        pass

    def draw(self, surface):
        appear = min(1.0, self.time / self.APPEAR_TIME)
        self.dim.set_alpha(int(255 * appear))
        surface.blit(self.dim, (0, 0))

        panel = self.panel
        panel.fill((0, 0, 0, 0))
        self.hitboxes = []
        local = panel.get_rect()
        top, bottom = self.colors
        panel.blit(gradient_surface(local.size, top, bottom, 22, 248), (0, 0))
        if self.HEADER_LINE:
            # Akzentlinie unter dem Titel, an den Enden ausgeblendet
            line = gradient_surface((local.width - 80, 1), self.accent, self.accent)
            panel.blit(line, (40, self.HEADER_LINE))
            for i in range(30):
                fade = lerp_color(self.accent, top, 1 - i / 30)
                panel.set_at((40 + i, self.HEADER_LINE), fade)
                panel.set_at((local.width - 41 - i, self.HEADER_LINE), fade)
        pygame.draw.rect(panel, lerp_color(self.accent, cfg.BUTTON_BORDER, 0.6), local, 3, border_radius=22)
        self.draw_content(panel)

        # Aufploppen: von 85 % auf 100 % Größe und dabei einblenden
        if appear < 1.0:
            scale = lerp(0.85, 1.0, 1 - (1 - appear) ** 3)
            size = (int(self.rect.width * scale), int(self.rect.height * scale))
            image = pygame.transform.smoothscale(panel, size)
            image.set_alpha(int(255 * appear))
        else:
            image = panel
            draw_shadow(surface, self.rect, 22, spread=18, strength=150, offset=(0, 10))
        surface.blit(image, image.get_rect(center=self.rect.center))


# =============================================================================
# Fangfenster
# =============================================================================

class CatchWindow(Window):
    """Zeigt den frisch gefangenen Fisch mit Name, Größe, Seltenheit und Wert."""

    MIN_TIME = 0.6  # So lange wird das Fenster mindestens gezeigt (gegen versehentliches Wegdrücken)
    HEADER_LINE = None

    def __init__(self, catch, is_new=False, is_record=False):
        super().__init__((620, 450))
        self.catch = catch
        self.is_new = is_new          # erste Fang dieser Art -> „NEW!“
        self.is_record = is_record    # größer als der bisherige Rekord
        self.fish = catch.fish
        self.rarity = RARITIES[self.fish["rarity"]]
        self.mutation = catch.mutation_data
        # Überschrift und Farbe: Bossfische und Mutationen haben eigene
        self.title = self.fish.get("title", self.rarity["title"])
        self.color = BOSS_DIFFICULTY["color"] if self.fish.get("boss") else self.rarity["color"]
        if self.mutation is not None:
            self.title, self.color = self.mutation["title"], self.mutation["color"]
        self.rays = self._make_rays() if self.fish["rarity"] != "Common" or self.mutation else None

    def _make_rays(self):
        """Lichtstrahlen in der Farbe der Seltenheit hinter dem Fisch."""
        size = 440
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size / 2
        count = 14
        for i in range(count):
            a1 = math.tau * i / count
            a2 = a1 + math.tau / count * 0.45
            points = [(c, c),
                      (c + math.cos(a1) * c, c + math.sin(a1) * c),
                      (c + math.cos(a2) * c, c + math.sin(a2) * c)]
            pygame.draw.polygon(surface, (*self.color, 55), points)
        return surface

    def handle_event(self, event):
        if self.time < self.MIN_TIME:
            return
        if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE):
            self.close()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.close()

    def draw_content(self, panel):
        cx = self.rect.width // 2
        color = self.color
        fish_center = (cx, 170)

        if self.mutation is not None:
            # Mutation: die Überschrift pulsiert
            pulse = 1.0 + 0.08 * math.sin(self.time * 7)
            draw_text(panel, self.title, int(40 * pulse), color, (cx, 38), bold=True)
        else:
            draw_text(panel, self.title, 34, color, (cx, 38), bold=True)

        if self.rays is not None:
            rays = pygame.transform.rotozoom(self.rays, self.time * 18, 1.0)
            panel.blit(rays, rays.get_rect(center=fish_center))

        # Der Fisch schwebt und schaukelt sanft
        bob = math.sin(self.time * 2.2) * 6
        angle = math.sin(self.time * 1.7) * 4
        length = display_length(self.fish, 250)
        draw_fish(panel, self.fish, (fish_center[0], fish_center[1] + bob), length, angle,
                  mutation=self.catch.mutation)
        if self.mutation is not None:
            # Funkelnde Punkte kreisen um den Fisch
            for i in range(10):
                a = self.time * 1.4 + math.tau * i / 10
                radius = 3 + 2 * math.sin(self.time * 5 + i)
                pos = (fish_center[0] + math.cos(a) * 170, fish_center[1] + math.sin(a) * 85)
                pygame.draw.circle(panel, self.mutation["color"], pos, radius)

        draw_text(panel, self.catch.name, 42 if len(self.catch.name) < 20 else 36, cfg.TEXT_COLOR,
                  (cx, 290), bold=True)
        label = "Legendary Boss" if self.fish.get("boss") else self.fish["rarity"]
        if self.mutation is not None:
            label = f"{label}   |   {self.mutation['name']}: {self.mutation['value']}x value"
        draw_text(panel, label, 24, color, (cx, 330), bold=True)

        # Größe und Wert nebeneinander
        draw_text(panel, f"Size: {self.catch.size:.1f} cm", 24, cfg.TEXT_COLOR, (cx - 130, 375))
        draw_text(panel, f"Value: ${self.catch.value}", 24, MONEY_COLOR, (cx + 130, 375), bold=True)

        # Abzeichen oben links: neue Art oder neuer Größenrekord (pulsiert leicht)
        if self.is_new or self.is_record:
            text, color = ("NEW!", (235, 80, 70)) if self.is_new else ("New record!", (60, 160, 90))
            pulse = 1.0 + 0.06 * math.sin(self.time * 6)
            badge = pygame.Surface((150, 40), pygame.SRCALPHA)
            pygame.draw.rect(badge, color, badge.get_rect(), border_radius=12)
            pygame.draw.rect(badge, cfg.BUTTON_BORDER, badge.get_rect(), 2, border_radius=12)
            draw_text(badge, text, 21, cfg.TEXT_COLOR, (75, 20), bold=True)
            badge = pygame.transform.rotozoom(badge, 12, pulse)
            panel.blit(badge, badge.get_rect(center=(95, 92)))

        if self.time >= self.MIN_TIME:
            # Blinkender Hinweis
            alpha = 0.55 + 0.45 * math.sin(self.time * 4)
            hint_color = lerp_color(cfg.PANEL_COLOR, (215, 228, 238), alpha)
            draw_text(panel, "SPACE  Continue", 18, hint_color, (cx, 423), shadow=False)


# =============================================================================
# Inventar
# =============================================================================


class InventoryWindow(Window):
    """
    Raster mit allen Fängen (neueste zuerst), seitenweise, mit Auswahl.
    Fische können einzeln oder alle auf einmal verkauft oder ins Aquarium gesetzt werden.
    """

    COLS, ROWS = 4, 3
    CARD_W, CARD_H = 222, 140
    GAP = 16
    GRID_TOP = 112
    CONFIRM_TIME = 3.0  # So lange wartet „Sell All“ auf die Bestätigung

    def __init__(self, player):
        super().__init__((1000, 690))
        self.player = player
        self.inventory = player.inventory
        self.selected = 0
        self.confirm_timer = 0.0  # > 0: „Sell All“ wartet auf zweiten Druck
        grid_width = self.COLS * self.CARD_W + (self.COLS - 1) * self.GAP
        self.grid_left = (self.rect.width - grid_width) // 2

    @property
    def per_page(self):
        return self.COLS * self.ROWS

    @property
    def items(self):
        """Fänge in Anzeigereihenfolge: der neueste zuerst."""
        return list(reversed(self.inventory.catches))

    @property
    def page(self):
        return self.selected // self.per_page

    @property
    def page_count(self):
        return max(1, math.ceil(len(self.inventory) / self.per_page))

    @property
    def selected_catch(self):
        items = self.items
        return items[self.selected] if items else None

    def card_rect(self, slot):
        """Rechteck der Karte an Position `slot` (0..11) auf der aktuellen Seite."""
        col, row = slot % self.COLS, slot // self.COLS
        x = self.grid_left + col * (self.CARD_W + self.GAP)
        y = self.GRID_TOP + row * (self.CARD_H + self.GAP)
        return pygame.Rect(x, y, self.CARD_W, self.CARD_H)

    def _select(self, index):
        count = len(self.inventory)
        self.selected = max(0, min(count - 1, index)) if count else 0

    # --- Verkaufen ---------------------------------------------------------------

    def _sell_selected(self):
        catch = self.selected_catch
        if catch is None:
            return
        value = self.player.sell(catch)
        self.show_message(f"Sold {catch.name} for ${value}!")
        self._select(self.selected)  # Auswahl bleibt in gültigem Bereich

    def _to_aquarium(self):
        catch = self.selected_catch
        if catch is None:
            return
        ok, message = self.player.to_aquarium(catch)
        self.show_message(message, ok)
        self._select(self.selected)

    def _sell_all(self):
        if not self.inventory.catches:
            return
        if self.confirm_timer <= 0:
            # Erster Druck: nur nachfragen, damit man nicht versehentlich alles verkauft
            self.confirm_timer = self.CONFIRM_TIME
            return
        count = len(self.inventory)
        total = self.player.sell_all()
        self.confirm_timer = 0.0
        self.selected = 0
        self.show_message(f"Sold {count} fish for ${total}!")

    # --- Eingaben -----------------------------------------------------------------

    def handle_event(self, event):
        if self.click(event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_i, pygame.K_ESCAPE):
                self.close()
            elif event.key == pygame.K_LEFT:
                self._select(self.selected - 1)
            elif event.key == pygame.K_RIGHT:
                self._select(self.selected + 1)
            elif event.key == pygame.K_UP:
                self._select(self.selected - self.COLS)
            elif event.key == pygame.K_DOWN:
                self._select(self.selected + self.COLS)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._sell_selected()
            elif event.key == pygame.K_a:
                self._sell_all()
            elif event.key == pygame.K_t:
                self._to_aquarium()
        elif event.type == pygame.MOUSEWHEEL:
            # Mausrad blättert seitenweise
            self._select(self.selected - event.y * self.per_page)
        elif event.type == pygame.MOUSEMOTION:
            pos = self.local_pos(event.pos)
            first = self.page * self.per_page
            for slot in range(min(self.per_page, len(self.inventory) - first)):
                if self.card_rect(slot).collidepoint(pos):
                    self.selected = first + slot

    def update(self, dt):
        super().update(dt)
        self.confirm_timer = max(0.0, self.confirm_timer - dt)

    # --- Zeichnen -------------------------------------------------------------------

    def draw_content(self, panel):
        cx = self.rect.width // 2
        draw_text(panel, "Inventory", 40, cfg.TEXT_COLOR, (cx, 44), bold=True)
        full = self.player.bag_full
        draw_text(panel, f"Backpack: {len(self.inventory)}/{self.player.capacity}" + ("  (full!)" if full else ""),
                  20, cfg.MESSAGE_BAD if full else (200, 214, 226), (cx - 150, 90), bold=True)
        draw_text(panel, f"Total value: ${self.inventory.total_value:,}", 20, MONEY_COLOR, (cx + 150, 90), bold=True)

        items = self.items
        if not items:
            draw_text(panel, "No fish yet. Go catch some!", 28, (200, 214, 226), (cx, 300))
        else:
            first = self.page * self.per_page
            for slot, catch in enumerate(items[first:first + self.per_page]):
                self._draw_card(panel, self.card_rect(slot), catch, first + slot == self.selected)

        if self.page_count > 1:
            draw_text(panel, f"Page {self.page + 1}/{self.page_count}", 18, cfg.TEXT_COLOR,
                      (cx, 584), bold=True)

        # Verkaufen-Buttons
        catch = self.selected_catch
        sell_rect = pygame.Rect(cx - 380, 604, 240, 44)
        sell_text = f"Sell  ${catch.value}" if catch else "Sell"
        draw_small_button(panel, sell_rect, sell_text, cfg.SELL_COLOR, catch is not None)
        self.add_hitbox(sell_rect, self._sell_selected)

        tank_rect = pygame.Rect(cx - 120, 604, 240, 44)
        tank_text = f"To Aquarium  {len(self.player.aquarium)}/{self.player.tank_capacity}"
        draw_small_button(panel, tank_rect, tank_text, cfg.BUTTON_HOVER,
                          catch is not None and not self.player.aquarium_full)
        self.add_hitbox(tank_rect, self._to_aquarium)

        all_rect = pygame.Rect(cx + 140, 604, 240, 44)
        if self.confirm_timer > 0:
            draw_small_button(panel, all_rect, "Sure? Press again", cfg.DANGER_COLOR)
        else:
            all_text = f"Sell All  ${self.inventory.total_value}"
            draw_small_button(panel, all_rect, all_text, cfg.SELL_COLOR, bool(items))
        self.add_hitbox(all_rect, self._sell_all)

        footer_y = self.rect.height - 22
        if self.message_timer > 0:
            draw_text(panel, self.message, 20, self.message_color, (cx, footer_y), bold=True)
        else:
            draw_text(panel, "Arrows  Select     Enter  Sell     A  Sell All     T  To Aquarium     Wheel  Page     "
                             "WANTED = Black Market buyer pays more (B)     I / ESC  Close", 16, (200, 214, 226),
                      (cx, footer_y))

    def _draw_card(self, panel, rect, catch, selected):
        fish = catch.fish
        rarity_color = RARITIES[fish["rarity"]]["color"]
        if selected:
            rect = rect.move(0, -4)
        draw_card(panel, rect, selected, accent=rarity_color, radius=14)
        # Kleiner farbiger Streifen oben zeigt die Seltenheit
        pygame.draw.rect(panel, rarity_color, (rect.x + 14, rect.y + 8, rect.width - 28, 4), border_radius=2)

        draw_fish(panel, fish, (rect.centerx, rect.y + 52), display_length(fish, 120), mutation=catch.mutation)
        # Sucht ein Schwarzmarkt-Händler genau diesen Fang?
        if any(catch in market.matching_catches(self.player, offer) for offer in self.player.market):
            tag = pygame.Rect(rect.right - 82, rect.y + 16, 70, 20)
            pygame.draw.rect(panel, (110, 50, 150), tag, border_radius=6)
            pygame.draw.rect(panel, cfg.MARKET_ACCENT, tag, 1, border_radius=6)
            draw_text(panel, "WANTED", 13, cfg.TEXT_COLOR, tag.center, bold=True, shadow=False)
        draw_catch_name(panel, catch, (rect.centerx, rect.y + 98))
        draw_text(panel, f"{catch.size:.1f} cm", 17, (200, 214, 226), (rect.x + 14, rect.bottom - 10),
                  anchor="bottomleft")
        draw_text(panel, f"${catch.value}", 18, MONEY_COLOR, (rect.right - 14, rect.bottom - 10),
                  anchor="bottomright", bold=True)
