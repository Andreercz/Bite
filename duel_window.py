"""
Das Duell-Fenster: Der Herausforderer stellt sich vor, nennt den Einsatz – annehmen oder ablehnen.
"""

import math

import pygame

import duel_data as dd
import settings as cfg
from challenger import draw_person, RIVAL_COLOR
from ui import draw_small_button, draw_text, get_font, wrap_text
from windows import Window

SUBTLE = (200, 214, 226)


class DuelWindow(Window):
    HEADER_LINE = None

    def __init__(self, player, visit, stake, on_accept, on_decline):
        rival = visit.challenger.get("rival", False)
        if rival:
            super().__init__((780, 470), (70, 24, 28), (22, 8, 10), RIVAL_COLOR)
        else:
            super().__init__((780, 470))
        self.player = player
        self.visit = visit
        self.challenger = visit.challenger
        self.stake = stake
        self.on_accept = on_accept     # werden von states.py übergeben
        self.on_decline = on_decline

    def _accept(self):
        if self.player.money < self.stake:
            self.show_message("Not enough money for this stake!", good=False)
            return
        self.on_accept()
        self.close()

    def _decline(self):
        self.on_decline()
        self.close()

    def handle_event(self, event):
        if self.click(event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_y):
                self._accept()
            elif event.key in (pygame.K_ESCAPE, pygame.K_n, pygame.K_d):
                self._decline()

    def draw_content(self, panel):
        c = self.challenger
        rival = c.get("rival", False)
        accent = RIVAL_COLOR if rival else cfg.MONEY_COLOR

        # Großes Porträt links auf einem kleinen Podest
        base = (150, 380)
        pygame.draw.ellipse(panel, (10, 14, 22), (base[0] - 70, base[1] - 10, 140, 26))
        for i, (dx, facing) in enumerate(((-88, 1), (88, -1))[:len(c.get("companions", []))]):
            draw_person(panel, base[0] + dx, base[1] - 6, c["companions"][i], self.time + i, facing=facing, scale=1.6)
        draw_person(panel, base[0], base[1], c, self.time, scale=1.5 if "mount" in c else 2.0)

        x = 300
        title = "CHAMPION CHALLENGE!" if rival else "A challenger appears!"
        draw_text(panel, title, 22, accent, (x, 40), anchor="midleft", bold=True)
        name_size = 44
        while name_size > 24 and get_font(name_size, bold=True).size(c["name"])[0] > self.rect.width - x - 30:
            name_size -= 2
        draw_text(panel, c["name"], name_size, cfg.TEXT_COLOR, (x, 88), anchor="midleft", bold=True)
        y = 132
        for line in wrap_text(f"“{c['intro']}”", 19, self.rect.width - x - 40):
            draw_text(panel, line, 19, SUBTLE, (x, y), anchor="midleft")
            y += 26
        if rival:
            draw_text(panel, "Nearly unbeatable. Win to earn a Champion Medal!", 17, RIVAL_COLOR,
                      (x, y + 6), anchor="midleft", bold=True)

        # Regeln, Einsatz und Gewinn
        draw_text(panel, f"He catches one fish first. You get {dd.DUEL_CATCHES} catches to land a bigger one (cm).",
                  16, SUBTLE, (x, 248), anchor="midleft")
        pulse = 1.0 + 0.04 * math.sin(self.time * 4)
        draw_text(panel, f"Stake: ${self.stake:,}", 26, cfg.TEXT_COLOR, (x, 292), anchor="midleft", bold=True)
        draw_text(panel, f"Win: ${self.stake * dd.WIN_FACTOR:,}", int(30 * pulse), cfg.MONEY_COLOR, (x + 230, 292),
                  anchor="midleft", bold=True)
        draw_text(panel, f"Your money: ${self.player.money:,}", 15, SUBTLE, (x, 324), anchor="midleft")

        accept = pygame.Rect(x, 352, 200, 50)
        decline = pygame.Rect(x + 220, 352, 200, 50)
        draw_small_button(panel, accept, "Accept duel", cfg.BUY_COLOR, self.player.money >= self.stake, size=21)
        draw_small_button(panel, decline, "No thanks", cfg.BUTTON_COLOR, size=21)
        self.add_hitbox(accept, self._accept)
        self.add_hitbox(decline, self._decline)

        footer_y = self.rect.height - 24
        if self.message_timer > 0:
            draw_text(panel, self.message, 19, self.message_color, (self.rect.width // 2, footer_y), bold=True)
        else:
            draw_text(panel, "Enter  Accept      ESC  Decline", 15, SUBTLE, (self.rect.width // 2, footer_y))
