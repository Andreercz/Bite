"""
Die Spielzustände (State-Machine): Hauptmenü, Spielen und Pause.

Jeder Zustand hat dieselben Methoden (enter, exit, handle_event, update, draw).
Die Klasse Game in game.py ruft immer nur den aktuell aktiven Zustand auf.
"""

import random

import pygame

import duel
import duel_data
import market
import quests
import rod_level
import settings as cfg
from aquarium_window import AquariumWindow
from effects import FloatingTexts
from find_art import draw_find
from find_data import TREASURE
from find_window import FindWindow, FindsWindow
from fish_data import FISH
from fishdex import FishdexWindow
from fishing import FishingController, IDLE
from campfire_window import CampfireWindow, draw_energy_icon
from challenger import ChallengerVisit, visitor_for_duel, WAITING, RIVAL_COLOR, MEDAL_COLOR, draw_medal
from duel_window import DuelWindow
from fish_data import FISH_BY_ID
from market_data import UNLOCK_LEVEL as MARKET_UNLOCK_LEVEL
from market_window import MarketWindow
from skin_window import SkinWindow
from ui import (ButtonList, Button, Logo, Toast, draw_bar, draw_condition_icon, draw_key_hints, draw_panel,
                draw_text, gradient_surface, lerp_color)
from shop import ShopWindow
from travel import TravelWindow
from windows import CatchWindow, InventoryWindow

W, H = cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT


def set_cursor(cursor):
    """Mauszeiger ändern (geht nicht mit jedem Video-Treiber, dann einfach weiter)."""
    try:
        pygame.mouse.set_system_cursor(cursor)
    except pygame.error:
        pass


class State:
    """Basisklasse für alle Zustände."""

    def __init__(self, game):
        self.game = game

    def enter(self):
        """Wird aufgerufen, wenn der Zustand aktiv wird."""

    def exit(self):
        """Wird aufgerufen, wenn der Zustand verlassen wird."""

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass


class MenuState(State):
    """Hauptmenü mit Logo und den Buttons „Play“ und „Quit“."""

    def __init__(self, game):
        super().__init__(game)
        self.logo = Logo(cfg.TITLE, 150)
        self.buttons = ButtonList([
            Button("Play", (W // 2, 440), self._play),
            Button("Quit", (W // 2, 530), game.quit),
        ])
        # Leicht abgedunkelte Szene, damit Logo und Buttons besser lesbar sind
        self.overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        self.overlay.fill((10, 24, 44, 80))

    def _play(self):
        self.game.change_state("play", fade=True)

    def enter(self):
        self.buttons.selected = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.quit()
            return
        self.buttons.handle_event(event)

    def update(self, dt):
        # Die Szene läuft im Hintergrund weiter (Wellen, Wolken)
        self.game.scene.update(dt)
        self.logo.update(dt)
        self.buttons.update(dt)

    def draw(self, surface):
        self.game.scene.draw(surface)
        surface.blit(self.overlay, (0, 0))
        self.logo.draw(surface, (W // 2, 210))
        draw_text(surface, "a relaxing fishing game", 26, cfg.TEXT_COLOR, (W // 2, 320))
        self.buttons.draw(surface)
        draw_text(surface, "Mouse or Arrow Keys + Enter      |      F11  Fullscreen      |      "
                           "Your progress is saved automatically",
                  18, (215, 228, 238), (W // 2, H - 24))


class PlayState(State):
    """Das eigentliche Spiel: Szene, Angeln und HUD."""

    def __init__(self, game):
        super().__init__(game)
        self.data = game.player_data
        self.toast = Toast((W // 2, 110))
        self.popups = FloatingTexts()   # aufploppende Texte wie „+$45“
        self.fishing = FishingController(game.scene, self.data, self.toast, self.popups, self._on_catch,
                                         self._on_find)
        # Gerade geöffnetes Fenster (Fang, Inventar, Laden) oder None.
        # Solange ein Fenster offen ist, bekommt es alle Eingaben.
        self.window = None
        # Fang, dessen Fenster erst nach dem Einholen gezeigt wird
        self.pending_catch = None
        # Ebenso für Fundstücke (Müll, Flaschenpost, Schatz): Ergebnis von PlayerData.collect_find
        self.pending_find = None
        # Angezeigter Geldbetrag – zählt sanft zum echten Kontostand hoch/runter
        self.shown_money = float(self.data.money)
        # Reisen: Bild wird schwarz ausgeblendet, Ort gewechselt, wieder eingeblendet
        self.fade = 0.0            # 0 = klar, 1 = komplett schwarz
        self.fade_direction = 0    # +1 ausblenden, -1 einblenden, 0 nichts
        self.travel_target = None
        self.fade_overlay = pygame.Surface((W, H))
        # Für Meldungen bei Wetterwechsel und Einbruch der Nacht
        self.last_weather = game.scene.weather.kind
        self.last_night = game.scene.clock.is_night
        # Quest-Anzeige rechts (mit Q ein-/ausblendbar)
        self.show_quests = True
        self.quest_flash = {}           # id(Quest) -> Restzeit des Aufleuchtens
        self.last_money = self.data.money
        # Meldungen (Level-Aufstiege, Quests), die nacheinander gezeigt werden: (Text, Farbe, Größe)
        self.messages = []
        # Sekunden bis der nächste Herausforderer über den Steg kommt
        self.challenger_timer = random.uniform(*duel_data.SPAWN_TIME)
        # Dunkler Verlauf hinter den Steuerungshinweisen unten
        self.bottom_shade = gradient_surface((W, 56), (8, 16, 28), (8, 16, 28), 0, 0).copy()
        for y in range(56):
            pygame.draw.line(self.bottom_shade, (8, 16, 28, int(170 * y / 55)), (0, y), (W, y))

    def reset(self):
        """Angeln abbrechen, z. B. beim Zurückkehren ins Hauptmenü."""
        self.fishing.reset()
        self.data.treasure_escaped()   # hing der Schatz am letzten Anbiss, ist die Karte verbraucht
        self.toast.image = None
        self.window = None
        self.pending_catch = None
        self.pending_find = None
        self.messages = []
        self.popups.clear()

    def _on_catch(self, catch):
        """
        Ein Fisch wurde gefangen: sofort ins Inventar legen (damit nichts verloren
        geht), das Fangfenster aber erst zeigen, wenn er eingeholt ist.
        """
        self.data.inventory.add(catch)
        is_new, is_record = self.data.register_catch(catch)
        self.data.quest_log += quests.on_catch(self.data, catch)
        self._resolve_duel(catch)
        # XP für die Rute und für das Angler-Level
        xp, new_level = self.data.add_rod_xp(catch.fish)
        self.data.add_angler_xp(xp)
        self.popups.add(f"+{xp} XP", (140, 250), cfg.XP_COLOR, size=22, rise=36)
        for skin in self.data.count_rod_catch(catch.fish):
            if skin["pattern"] == "antimatter":
                self.messages.append(("SECRET SKIN UNLOCKED: Antimatter! (K)", (220, 130, 255), 34))
            elif skin["pattern"] == "gold":
                self.messages.append((f"GOLD {self.data.rod['name']} unlocked! (K)", cfg.MONEY_COLOR, 34))
            else:
                self.messages.append((f"New rod skin: {skin['name']}  (K to equip)", cfg.XP_COLOR, 28))
        if new_level is not None:
            max_text = "MAX " if new_level >= rod_level.ROD_MAX_LEVEL else ""
            self.messages.append((f"{self.data.rod['name']} reached {max_text}level {new_level}!",
                                  cfg.XP_COLOR, 30))
        self.pending_catch = (catch, is_new, is_record)
        self.game.save()

    def _on_find(self, find_id):
        """Fundstück eingeholt: sofort verbuchen, das Fenster kommt nach dem Einholen."""
        self.pending_find = self.data.collect_find(find_id)
        self.game.save()

    def _pause(self):
        # Das Loslassen der Leertaste würde in der Pause verloren gehen
        self.fishing.on_pause()
        self.game.save()
        self.game.change_state("pause")

    def _start_travel(self, name):
        """Reise beginnen: erst ausblenden, der Ortswechsel passiert in update()."""
        self.travel_target = name
        self.fade_direction = 1

    def _arrive(self):
        """Mitten in der Überblendung: Ort wechseln."""
        name = self.travel_target
        self.data.location = name
        self.game.scene.set_location(name)
        self.fishing.reset()
        self.travel_target = None
        self.fade_direction = -1
        self.game.save()
        self.toast.show(f"Welcome to the {name}!", cfg.MESSAGE_GOOD)

    def _open_window(self, window_class):
        """Inventar, Laden oder Lexikon öffnen – aber nur, wenn die Schnur eingeholt ist."""
        if self.fishing.state == IDLE:
            self.window = window_class(self.data)
        else:
            self.toast.show("Reel in your line first!", cfg.MESSAGE_BAD, duration=1.5, size=28)

    def handle_event(self, event):
        if event.type == pygame.WINDOWFOCUSLOST:
            # Fenster verliert den Fokus -> automatisch pausieren
            self._pause()
        elif self.fade_direction != 0:
            return  # während der Reise-Überblendung keine Eingaben
        elif self.window is not None:
            self.window.handle_event(event)
            if self.window.closed:
                self.window = None
                self.game.save()  # Käufe/Verkäufe sofort sichern
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            self._pause()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_i:
            self._open_window(InventoryWindow)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_s:
            self._open_window(ShopWindow)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_f:
            self._open_window(FishdexWindow)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_n:
            self._open_window(FindsWindow)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_a:
            self._open_window(AquariumWindow)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
            self._open_window(lambda data: TravelWindow(data, self._start_travel))
        elif (event.type == pygame.KEYDOWN and event.key == pygame.K_b) or \
                (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                 and self.game.scene.stall.rect.collidepoint(event.pos)):
            # Taste B oder Klick auf die Schwarzmarkt-Hütte im Hintergrund
            if self.data.market_unlocked:
                self._open_window(MarketWindow)
            else:
                self.toast.show(f"The Black Market opens at Angler level {MARKET_UNLOCK_LEVEL}!",
                                cfg.MESSAGE_BAD, duration=2.0, size=28)
        elif self._visitor_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_d
                                               and self.game.scene.visitor is not None
                                               and self.game.scene.visitor.clickable):
            self._open_window(self._duel_window)
        elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
              and self.game.scene.campfire.rect.collidepoint(event.pos)) or \
                (event.type == pygame.KEYDOWN and event.key == pygame.K_c):
            # Lagerfeuer: Fische braten
            self._open_window(lambda data: CampfireWindow(data, self.game.scene.campfire))
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_k:
            self._open_window(SkinWindow)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_q:
            self.show_quests = not self.show_quests
        elif (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE
              and self.fishing.state == IDLE and self.data.bag_full):
            # Kein Platz mehr: erst verkaufen
            text = "Backpack full! Sell fish (I) or visit the Black Market (B)." if self.data.market_unlocked \
                else "Backpack full! Sell fish in your bag (I)."
            self.toast.show(text, cfg.MESSAGE_BAD, duration=2.2, size=26)
        elif (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE
              and self.fishing.state == IDLE and not self.data.can_cast):
            # Keine Energie mehr: am Lagerfeuer Fisch braten
            self.toast.show("Too tired to cast! Grill a fish at the campfire (C).",
                            cfg.MESSAGE_BAD, duration=2.2, size=26)
        else:
            self.fishing.handle_event(event)

    def update(self, dt):
        # Szene und Angeln laufen auch bei offenem Fenster weiter (z. B. das Einholen)
        self.game.scene.player.rod_color = self.data.rod["color"]
        self.game.scene.player.rod_skin = self.data.skin()
        self.game.scene.stall.locked = not self.data.market_unlocked
        self._update_hover()
        self.data.regen_energy(dt)
        self.data.update_aquarium(dt)
        self._update_challenger(dt)
        self.game.scene.update(dt)
        self.fishing.update(dt)
        self.toast.update(dt)
        if self.pending_catch is not None and self.fishing.state == IDLE:
            self.window = CatchWindow(*self.pending_catch)
            self.pending_catch = None
        elif self.pending_find is not None and self.fishing.state == IDLE:
            self.window = FindWindow(self.pending_find)
            self.pending_find = None
        if self.window is not None:
            self.window.update(dt)

        self._update_fade(dt)
        self._announce_changes()
        self._update_rewards(dt)
        market.update(self.data, dt)

        # Geldanzeige nähert sich dem echten Betrag (schnell bei großen Sprüngen)
        diff = self.data.money - self.shown_money
        self.shown_money += diff * min(1.0, dt * 6)
        if abs(diff) < 0.5:
            self.shown_money = float(self.data.money)

    def _update_hover(self):
        """Hütte und Lagerfeuer leuchten auf, wenn die Maus darüber ist (und kein Fenster offen ist)."""
        scene = self.game.scene
        active = self.window is None and self.fade_direction == 0 and pygame.mouse.get_focused()
        pos = pygame.mouse.get_pos()
        was_hovering = scene.stall.hovered or scene.campfire.hovered or bool(scene.visitor and scene.visitor.hovered)
        things = [scene.stall, scene.campfire]
        if scene.visitor is not None and scene.visitor.clickable:
            things.insert(0, scene.visitor)
        elif scene.visitor is not None:
            scene.visitor.hovered = False
        hit = False
        for thing in things:   # Herausforderer zuerst, falls er vor etwas anderem steht
            thing.hovered = bool(active and not hit and thing.rect.collidepoint(pos))
            hit = hit or thing.hovered
        hovering = hit
        if hovering != was_hovering:
            set_cursor(pygame.SYSTEM_CURSOR_HAND if hovering else pygame.SYSTEM_CURSOR_ARROW)

    # --- Herausforderer und Duelle ---------------------------------------------------------

    def enter(self):
        # Läuft (z. B. nach dem Laden) ein Duell, steht der Herausforderer schon am Steg
        if self.data.duel is not None and self.game.scene.visitor is None:
            self.game.scene.visitor = visitor_for_duel(self.data.duel)

    def _visitor_clicked(self, event):
        visitor = self.game.scene.visitor
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and visitor is not None
                and visitor.clickable and visitor.rect.collidepoint(event.pos))

    def _duel_window(self, data):
        visitor = self.game.scene.visitor
        return DuelWindow(data, visitor, visitor.stake, self._accept_duel, self._decline_duel)

    def _accept_duel(self):
        scene = self.game.scene
        visitor = scene.visitor
        ok, message = self.data.start_duel(visitor.challenger, visitor.stake, scene.clock.is_night,
                                           scene.weather.kind)
        if ok:
            visitor.state = "dueling"
            self.messages.append((message, RIVAL_COLOR if visitor.rival else cfg.MONEY_COLOR, 28))
            self.game.save()

    def _decline_duel(self):
        visitor = self.game.scene.visitor
        if visitor is not None:
            visitor.leave()

    def _update_challenger(self, dt):
        """Ab und zu kommt ein Herausforderer; wer zu lange wartet, geht wieder."""
        scene = self.game.scene
        visitor = scene.visitor
        if visitor is None:
            if self.data.duel is None and self.fade_direction == 0:
                self.challenger_timer -= dt
                if self.challenger_timer <= 0:
                    self.challenger_timer = random.uniform(*duel_data.SPAWN_TIME)
                    self._spawn_challenger()
            return
        if visitor.state == WAITING and visitor.wait > duel_data.WAIT_TIME and self.window is None:
            visitor.leave()
            self.messages.append((f"{visitor.challenger['name']} got tired of waiting and left.", (200, 214, 226), 26))
        if visitor.gone:
            scene.visitor = None

    def _spawn_challenger(self, challenger=None):
        challenger = challenger or duel.pick_challenger()
        visitor = ChallengerVisit(challenger)
        visitor.stake = duel.make_stake(challenger, self.data.location)
        self.game.scene.visitor = visitor
        if visitor.rival:
            self.messages.append((f"{challenger['name'].upper()} is coming down the pier!", RIVAL_COLOR, 34))
        else:
            self.messages.append((f"{challenger['name']} wants to duel you! (click or D)", (255, 220, 120), 28))

    def _resolve_duel(self, catch):
        """Fang im Duell auswerten und das Ergebnis melden."""
        duel_state = self.data.duel
        had_medal = duel_state is not None and duel_state["challenger"] in self.data.champions_beaten
        result = self.data.duel_catch(catch)
        if result in (None, "continue"):
            if result == "continue":
                left = duel_state["catches_left"]
                self.messages.append((f"Not big enough! {left} catch{'es' if left > 1 else ''} left.",
                                      cfg.MESSAGE_BAD, 26))
            return
        challenger = duel_data.CHALLENGER_BY_ID[duel_state["challenger"]]
        name = challenger["name"]
        if result == "win":
            prize = duel_state["stake"] * duel_data.WIN_FACTOR
            text = f"YOU BEAT {name.upper()}! +${prize:,}" if challenger.get("rival") else \
                f"You won the duel against {name}! +${prize:,}"
            self.messages.append((text, cfg.MONEY_COLOR, 34 if challenger.get("rival") else 30))
            self.messages.append((f"{name}: \u201c{challenger['lose']}\u201d", (200, 214, 226), 24))
            if challenger.get("rival") and not had_medal:
                self.messages.append(("CHAMPION MEDAL earned! (see Statistics in the pause menu)", MEDAL_COLOR, 30))
        else:
            self.messages.append((f"{name} wins the duel... (-${duel_state['stake']:,})", cfg.MESSAGE_BAD, 30))
            self.messages.append((f"{name}: \u201c{challenger['win']}\u201d", (200, 214, 226), 24))
        self.data.duel = None
        if self.game.scene.visitor is not None:
            self.game.scene.visitor.leave()

    def exit(self):
        # Beim Verlassen (Pause, Menü) nicht mit Hand-Mauszeiger und leuchtenden Dingen stehen bleiben
        self.game.scene.stall.hovered = False
        self.game.scene.campfire.hovered = False
        set_cursor(pygame.SYSTEM_CURSOR_ARROW)

    def _update_rewards(self, dt):
        """Geldänderungen als „+$12“ anzeigen und abgeschlossene Quests melden."""
        self.popups.update(dt)
        change = self.data.money - self.last_money
        if change:
            text, color = (f"+${change}", cfg.MONEY_COLOR) if change > 0 else (f"-${-change}", cfg.MESSAGE_BAD)
            self.popups.add(text, (W - 100 + random.randint(-12, 12), 70), color, size=24, rise=40)
            self.last_money = self.data.money

        # Neue Angler-Level und erledigte Quests in die Warteschlange
        for level in self.data.level_log:
            self.messages.append((f"Angler level {level}!", cfg.ANGLER_COLOR, 34))
            unlocked = rod_level.unlocks_at(level)
            if unlocked:
                self.messages.append(("New unlocks: " + ", ".join(unlocked), cfg.ANGLER_COLOR, 26))
        self.data.level_log.clear()
        for quest in self.data.quest_log:
            self.messages.append((f"Quest complete: {quests.quest_text(quest)}  (+${quest['reward']})",
                                  cfg.MESSAGE_GOOD, 28))
        self.data.quest_log.clear()
        for income in self.data.visit_log:
            self.messages.append((f"Aquarium visitors paid ${income:,}!", cfg.MONEY_COLOR, 28))
        self.data.visit_log.clear()

        # Meldungen nacheinander zeigen – erst, wenn kein Fenster mehr offen ist
        if self.messages and self.toast.image is None and self.window is None and self.pending_catch is None                 and self.pending_find is None:
            text, color, size = self.messages.pop(0)
            self.toast.show(text, color, duration=2.6, size=size)

        for key in list(self.quest_flash):
            self.quest_flash[key] -= dt
            if self.quest_flash[key] <= 0:
                del self.quest_flash[key]

    def _update_fade(self, dt):
        if self.fade_direction == 0:
            return
        self.fade += self.fade_direction * dt / cfg.TRAVEL_FADE_TIME
        if self.fade >= 1.0 and self.travel_target is not None:
            self.fade = 1.0
            self._arrive()
        elif self.fade <= 0.0:
            self.fade, self.fade_direction = 0.0, 0

    def _announce_changes(self):
        """Kurze Meldung, wenn das Wetter umschlägt oder die Nacht beginnt."""
        scene = self.game.scene
        weather, night = scene.weather.kind, scene.clock.is_night
        if weather != self.last_weather:
            text = {"Rain": "It's starting to rain...", "Fog": "A thick fog rolls in...",
                    "Sunny": "The sky clears up."}[weather]
            self.toast.show(text, (200, 220, 240), duration=2.5, size=30)
        elif night != self.last_night:
            text = "Night falls. Night fish are biting!" if night else "A new day begins."
            self.toast.show(text, (200, 220, 240), duration=2.5, size=30)
        self.last_weather, self.last_night = weather, night

    def draw(self, surface):
        # Schnur, Schwimmer usw. gehören zur Welt und werden mitbeleuchtet
        self.game.scene.draw(surface, self.fishing.draw_world)
        shake = self.fishing.shake
        if shake:
            # Bosskampf: die Szene wackelt (HUD und Minispiel bleiben ruhig)
            amount = int(shake)
            surface.scroll(random.randint(-amount, amount), random.randint(-amount, amount))
        self._draw_hud(surface)
        self.toast.draw(surface)
        # Minispiel und „Bite!“ über Meldungen und HUD, damit nichts davon verdeckt wird
        self.fishing.draw_ui(surface)
        if self.window is not None:
            self.window.draw(surface)
        self.popups.draw(surface)
        if self.fade > 0:
            self.fade_overlay.set_alpha(int(255 * self.fade))
            surface.blit(self.fade_overlay, (0, 0))

    @staticmethod
    def _hud_panel(surface, rect):
        draw_panel(surface, rect, alpha=215, radius=12, border=(150, 180, 205))

    def _draw_hud(self, surface):
        data = self.data
        subtle = (200, 214, 226)

        # Oben links: Angler-Level als Abzeichen, Ort und XP-Balken
        top = pygame.Rect(16, 16, 254, 60)
        self._hud_panel(surface, top)
        level, xp, needed = rod_level.angler_info(data.angler_xp)
        badge = (top.x + 32, top.centery)
        pygame.draw.circle(surface, (90, 60, 20), (badge[0], badge[1] + 2), 22)
        pygame.draw.circle(surface, cfg.ANGLER_COLOR, badge, 22)
        pygame.draw.circle(surface, (255, 236, 170), badge, 22, 2)
        draw_text(surface, str(level), 20 if level < 100 else 16, (70, 44, 10), badge, bold=True, shadow=False)
        draw_text(surface, data.location, 22, cfg.TEXT_COLOR, (top.x + 64, top.y + 6), anchor="topleft", bold=True)
        draw_text(surface, "Angler", 14, cfg.ANGLER_COLOR, (top.right - 12, top.y + 12), anchor="topright",
                  bold=True)
        draw_bar(surface, pygame.Rect(top.x + 64, top.y + 40, top.width - 78, 8),
                 1.0 if not needed else xp / needed, cfg.ANGLER_COLOR)

        # Darunter: Rute mit Level und XP-Balken, Köder, Rucksack
        gear = pygame.Rect(16, 86, 254, 92)
        self._hud_panel(surface, gear)
        draw_text(surface, data.rod["name"], 17, cfg.TEXT_COLOR, (gear.x + 14, gear.y + 7),
                  anchor="topleft", bold=True)
        level, xp, needed = rod_level.level_info(data.rod_xp.get(data.rod_id, 0))
        draw_text(surface, f"Lv {level}", 17, cfg.XP_COLOR, (gear.right - 14, gear.y + 7),
                  anchor="topright", bold=True)
        draw_bar(surface, pygame.Rect(gear.x + 14, gear.y + 32, gear.width - 28, 6),
                 1.0 if not needed else xp / needed, cfg.XP_COLOR)
        bait = data.bait
        bait_text = f"Bait: {bait['name']} x{data.baits[bait['id']]}" if bait else "Bait: none"
        draw_text(surface, bait_text, 16, subtle, (gear.x + 14, gear.y + 44), anchor="topleft")
        bag_color = cfg.MESSAGE_BAD if data.bag_full else subtle
        draw_text(surface, f"Backpack: {len(data.inventory)}/{data.capacity}" + ("  FULL" if data.bag_full else ""),
                  16, bag_color, (gear.x + 14, gear.y + 66), anchor="topleft", bold=data.bag_full)

        # Energie darunter
        energy = pygame.Rect(16, 186, 254, 38)
        self._hud_panel(surface, energy)
        low = not data.can_cast
        draw_energy_icon(surface, (energy.x + 20, energy.centery), 10,
                         cfg.MESSAGE_BAD if low else cfg.ENERGY_COLOR)
        bar = pygame.Rect(energy.x + 36, energy.centery - 7, energy.width - 50, 14)
        draw_bar(surface, bar, data.energy / data.max_energy, cfg.MESSAGE_BAD if low else cfg.ENERGY_COLOR)
        draw_text(surface, f"{int(data.energy)}/{data.max_energy}", 13, cfg.TEXT_COLOR, bar.center, bold=True)

        self._draw_treasure_map(surface)
        self._draw_duel(surface)

        # Geld oben rechts, mit kleiner Münze
        money = pygame.Rect(W - 196, 16, 180, 44)
        self._hud_panel(surface, money)
        coin = (money.x + 24, money.centery)
        pygame.draw.circle(surface, (150, 105, 20), (coin[0], coin[1] + 2), 12)
        pygame.draw.circle(surface, cfg.MONEY_COLOR, coin, 12)
        pygame.draw.circle(surface, (255, 240, 170), coin, 12, 2)
        draw_text(surface, "$", 16, (150, 105, 20), coin, bold=True, shadow=False)
        draw_text(surface, f"{round(self.shown_money):,}", 24, cfg.MONEY_COLOR,
                  (money.right - 16, money.centery), anchor="midright", bold=True)

        # Uhrzeit und Wetter darunter
        scene = self.game.scene
        clock = pygame.Rect(W - 196, 68, 180, 54)
        self._hud_panel(surface, clock)
        draw_condition_icon(surface, "moon" if scene.clock.is_night else "sun", (clock.x + 24, clock.y + 16), 8)
        draw_text(surface, f"Day {scene.clock.day}   {scene.clock.text}", 17, cfg.TEXT_COLOR,
                  (clock.x + 42, clock.y + 16), anchor="midleft", bold=True)
        weather = scene.weather.kind
        if weather != "Sunny":
            draw_condition_icon(surface, weather, (clock.x + 24, clock.y + 39), 8)
        draw_text(surface, weather, 16, subtle, (clock.x + 42, clock.y + 39), anchor="midleft")

        self._draw_quests(surface)

        # Steuerungshinweise unten auf dunklem Verlauf
        surface.blit(self.bottom_shade, (0, H - 56))
        hint = self.fishing.hint
        if hint:
            draw_text(surface, hint, 21, cfg.TEXT_COLOR, (20, H - 18), anchor="midleft", bold=True)
        if self.fishing.state != IDLE:
            return   # Fenster gehen nur mit eingeholter Schnur auf – und die langen Hinweise hätten keinen Platz
        draw_key_hints(surface, [("I", f"Bag {len(data.inventory)}/{data.capacity}"), ("S", "Shop"),
                                 ("B", "Market"), ("K", "Skins"), ("F", f"Fishdex {data.discovered}/{len(FISH)}"),
                                 ("N", "Finds"), ("A", "Aquarium"), ("M", "Travel"), ("C", "Campfire"), ("ESC", "Pause")],
                       W - 18, H - 18, size=15)

    def _draw_treasure_map(self, surface):
        """Kleines Panel unter der Energie, solange eine Schatzkarte läuft."""
        treasure = self.data.treasure_map
        if treasure is None:
            return
        rect = pygame.Rect(16, 232, 254, 38)
        here = treasure["location"] == self.data.location
        self._hud_panel(surface, rect)
        draw_find(surface, TREASURE["id"], (rect.x + 20, rect.centery), 26)
        text = f"Treasure here! {treasure['casts']} bites left" if here else f"Treasure map: {treasure['location']}"
        draw_text(surface, text, 16, TREASURE["color"] if here else (200, 214, 226), (rect.x + 40, rect.centery),
                  anchor="midleft", bold=True)

    def _draw_duel(self, surface):
        """Panel oben in der Mitte, solange ein Duell läuft."""
        duel_state = self.data.duel
        if duel_state is None:
            return
        challenger = duel_data.CHALLENGER_BY_ID[duel_state["challenger"]]
        rival = challenger.get("rival", False)
        rect = pygame.Rect(0, 0, 380, 74)
        rect.midtop = (W // 2, 16)
        if rival:
            draw_panel(surface, rect, (80, 26, 30), (26, 8, 10), RIVAL_COLOR, radius=12, alpha=225)
        else:
            self._hud_panel(surface, rect)
        title_color = RIVAL_COLOR if rival else (255, 220, 120)
        draw_text(surface, f"DUEL vs {challenger['name']}", 18, title_color, (rect.x + 14, rect.y + 8),
                  anchor="topleft", bold=True)
        draw_text(surface, f"Win ${duel_state['stake'] * duel_data.WIN_FACTOR:,}", 18, cfg.MONEY_COLOR,
                  (rect.right - 14, rect.y + 8), anchor="topright", bold=True)
        fish = FISH_BY_ID[duel_state["fish_id"]]
        draw_text(surface, f"Beat his {fish['name']}: {duel_state['size']:.1f} cm", 16, cfg.TEXT_COLOR,
                  (rect.x + 14, rect.y + 32), anchor="topleft")
        left = duel_state["catches_left"]
        draw_text(surface, f"Catches left: {left}", 15, (200, 214, 226), (rect.x + 14, rect.y + 52), anchor="topleft")
        for i in range(duel_data.DUEL_CATCHES):   # kleine Punkte für die verbleibenden Fänge
            color = title_color if i < left else (50, 60, 76)
            pygame.draw.circle(surface, color, (rect.right - 20 - i * 18, rect.y + 60), 6)

    def _draw_quests(self, surface):
        """Quest-Liste rechts oben mit Fortschrittsbalken."""
        if not self.show_quests:
            tab = pygame.Rect(W - 196, 130, 180, 32)
            self._hud_panel(surface, tab)
            draw_text(surface, "Q  Show quests", 16, cfg.TEXT_COLOR, tab.center, bold=True)
            return

        quest_list = self.data.quests
        rect = pygame.Rect(W - 336, 130, 320, 36 + len(quest_list) * 44)
        self._hud_panel(surface, rect)
        draw_text(surface, "Quests", 18, cfg.TEXT_COLOR, (rect.x + 14, rect.y + 8), anchor="topleft", bold=True)
        draw_text(surface, "Q  Hide", 14, (170, 186, 200), (rect.right - 14, rect.y + 11), anchor="topright")

        for i, quest in enumerate(quest_list):
            # Neue Quests leuchten kurz auf
            if quest.pop("new", False):
                self.quest_flash[id(quest)] = 1.6
            row = pygame.Rect(rect.x + 8, rect.y + 34 + i * 44, rect.width - 16, 40)
            flash = self.quest_flash.get(id(quest), 0)
            if flash > 0:
                glow = lerp_color(cfg.PANEL_COLOR, (70, 140, 90), min(1.0, flash))
                pygame.draw.rect(surface, glow, row, border_radius=8)

            draw_text(surface, quests.quest_text(quest), 16, cfg.TEXT_COLOR, (row.x + 6, row.y + 3),
                      anchor="topleft")
            draw_text(surface, f"${quest['reward']}", 16, cfg.MONEY_COLOR, (row.right - 6, row.y + 3),
                      anchor="topright", bold=True)

            # Fortschrittsbalken mit Zahl
            bar = pygame.Rect(row.x + 6, row.y + 26, row.width - 70, 7)
            draw_bar(surface, bar, quest["progress"] / quest["goal"], cfg.ZONE_COLOR)
            if quest["type"] == "sell":
                label = f"${quest['progress']}/{quest['goal']}"
            else:
                label = f"{quest['progress']}/{quest['goal']}"
            draw_text(surface, label, 14, (190, 204, 216), (row.right - 6, bar.centery), anchor="midright")


class PauseState(State):
    """Pausenmenü über dem eingefrorenen Spielbild."""

    def __init__(self, game):
        super().__init__(game)
        self.buttons = ButtonList([
            Button("Resume", (W // 2, 290), self._resume),
            Button("Aquarium", (W // 2, 364), self._aquarium),
            Button("Fullscreen", (W // 2, 438), game.toggle_fullscreen),
            Button("Main Menu", (W // 2, 512), self._to_menu),
            Button("Quit", (W // 2, 586), game.quit),
        ])
        self.overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        self.overlay.fill((8, 16, 30, 150))
        self.time = 0.0

    def _resume(self):
        self.game.change_state("play")

    def _aquarium(self):
        """Zurück ins Spiel und gleich das Aquarium öffnen."""
        self.game.change_state("play")
        play = self.game.states["play"]
        if play.window is None:
            play._open_window(AquariumWindow)

    def _to_menu(self):
        self.game.save()
        self.game.states["play"].reset()
        self.game.change_state("menu", fade=True)

    def enter(self):
        self.buttons.selected = 0
        self.time = 0.0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            self._resume()
            return
        self.buttons.handle_event(event)

    def update(self, dt):
        # Die Szene wird NICHT aktualisiert – das Spiel steht still
        self.time += dt
        self.buttons.update(dt)

    def draw(self, surface):
        # Zuerst das Spielbild darunter, dann die Abdunkelung und das Menü
        self.game.states["play"].draw(surface)
        # Abdunkelung blendet in 0,15 s ein
        self.overlay.set_alpha(int(255 * min(1.0, self.time / 0.15)))
        surface.blit(self.overlay, (0, 0))
        draw_text(surface, "Paused", 64, cfg.TEXT_COLOR, (W // 2, 200), bold=True)
        mode = "Fullscreen" if self.game.player_data.fullscreen else "Window"
        draw_text(surface, f"Display: {mode}   (F11 to switch)", 18, (200, 214, 226), (W // 2, 640))
        self.buttons.draw(surface)
        self._draw_statistics(surface)

    def _draw_statistics(self, surface):
        """Statistik rechts neben dem Menü, mit einem Orden pro besiegtem Angelchampion."""
        data = self.game.player_data
        champions = [c for c in duel_data.CHALLENGERS if c.get("rival")]
        rect = pygame.Rect(0, 0, 300, 120 + 70 * len(champions))
        rect.midleft = (W // 2 + 210, 430)
        draw_panel(surface, rect, radius=14)
        draw_text(surface, "Statistics", 26, cfg.TEXT_COLOR, (rect.centerx, rect.y + 28), bold=True)
        draw_text(surface, f"Fish discovered: {data.discovered}/{len(FISH)}", 17, (200, 214, 226),
                  (rect.x + 20, rect.y + 62), anchor="midleft")
        beaten = len(data.champions_beaten)
        draw_text(surface, f"Champions defeated: {beaten}/{len(champions)}", 17,
                  MEDAL_COLOR if beaten else (200, 214, 226), (rect.x + 20, rect.y + 90), anchor="midleft", bold=True)
        for i, champion in enumerate(champions):
            earned = champion["id"] in data.champions_beaten
            y = rect.y + 150 + 70 * i
            draw_medal(surface, (rect.x + 44, y), earned)
            draw_text(surface, champion["name"], 17, cfg.TEXT_COLOR if earned else (130, 140, 152),
                      (rect.x + 78, y - 9), anchor="midleft", bold=True)
            draw_text(surface, "Defeated!" if earned else "Not yet defeated", 14,
                      MEDAL_COLOR if earned else (130, 140, 152), (rect.x + 78, y + 12), anchor="midleft")
