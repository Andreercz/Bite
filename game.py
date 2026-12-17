"""
Die Hauptklasse des Spiels: Fenster, Spielschleife, State-Machine und Autosave.
"""

import os

# Vollbild nicht automatisch minimieren, wenn das Fenster den Fokus verliert (z. B. Klick auf einen
# zweiten Monitor) – sonst verschwindet das Spiel sofort in der Taskleiste. Muss vor pygame.init() stehen.
os.environ.setdefault("SDL_VIDEO_MINIMIZE_ON_FOCUS_LOSS", "0")

import pygame  # noqa: E402

import settings as cfg
from save import load_game, save_game
from scene import Scene
from states import MenuState, PlayState, PauseState


class Game:
    def __init__(self, save_path=None):
        pygame.init()
        # Spielstand laden (oder neu beginnen): Geld, Inventar, Ausrüstung, Lexikon, Ort, Uhrzeit
        self.save_kwargs = {"path": save_path} if save_path else {}
        self.player_data = load_game(**self.save_kwargs)

        # Fenster oder Vollbild (je nach Einstellung im Spielstand). SCALED: Das Spiel rechnet immer
        # in 1280x720 und wird auf den Bildschirm hochskaliert – Mausklicks werden automatisch umgerechnet.
        self.screen = self._create_display()
        pygame.display.set_caption(cfg.TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        # Die Szene wird von Menü und Spiel gemeinsam genutzt
        self.scene = Scene(self.player_data.location, self.player_data.clock)
        self.last_saved = None     # zuletzt gespeicherter JSON-Text
        self.autosave_timer = 0.0
        self.save()

        # Alle Zustände werden einmal angelegt und bei Bedarf gewechselt
        self.states = {
            "menu": MenuState(self),
            "play": PlayState(self),
            "pause": PauseState(self),
        }
        self.state = None
        # Übergang zwischen Zuständen: Bild wird schwarz aus- und wieder eingeblendet
        self.transition_target = None
        self.transition = 0.0          # 0 = klar, 1 = schwarz
        self.transition_direction = 0
        self.transition_overlay = pygame.Surface((cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT))
        self.change_state("menu")

    def change_state(self, name, fade=False):
        """
        Wechselt in einen anderen Zustand (z. B. "menu", "play", "pause").
        Mit `fade=True` wird sanft über Schwarz überblendet.
        """
        if fade:
            self.transition_target = name
            self.transition_direction = 1
            return
        if self.state is not None:
            self.state.exit()
        self.state = self.states[name]
        self.state.enter()

    def _update_transition(self, dt):
        if self.transition_direction == 0:
            return
        self.transition += self.transition_direction * dt / cfg.STATE_FADE_TIME
        if self.transition >= 1.0:
            # Mitte der Überblendung: jetzt wirklich wechseln
            self.transition, self.transition_direction = 1.0, -1
            self.change_state(self.transition_target)
            self.transition_target = None
        elif self.transition <= 0.0:
            self.transition, self.transition_direction = 0.0, 0

    def save(self):
        """Speichert den Spielstand, falls er sich seit dem letzten Speichern geändert hat."""
        # Uhrzeit auf ganze Spielstunden runden, damit nicht bei jedem Check neu geschrieben wird
        self.player_data.clock = float(round(self.scene.clock.time))
        self.last_saved = save_game(self.player_data, last_text=self.last_saved, **self.save_kwargs)

    def quit(self):
        self.running = False

    def _display_flags(self):
        return pygame.SCALED | (pygame.FULLSCREEN if self.player_data.fullscreen else 0)

    def _create_display(self):
        """
        Legt das Fenster an. Klappt der gewünschte Modus auf einem System nicht,
        wird es mit einfacheren Modi versucht (skaliertes Fenster, dann normales Fenster).
        """
        size = (cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT)
        for flags in (self._display_flags(), pygame.SCALED, 0):
            try:
                return pygame.display.set_mode(size, flags)
            except pygame.error:
                continue
        return pygame.display.set_mode(size)

    def toggle_fullscreen(self):
        """Zwischen Vollbild und Fenster wechseln (F11) und die Wahl speichern."""
        self.player_data.fullscreen = not self.player_data.fullscreen
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            # Manche Systeme können nicht direkt umschalten – dann das Fenster neu anlegen
            self.screen = self._create_display()
        self.save()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN and (event.key == pygame.K_F11 or (
                    event.key == pygame.K_RETURN and event.mod & pygame.KMOD_ALT)):
                self.toggle_fullscreen()
            elif self.transition_direction == 0:  # während einer Überblendung keine Eingaben
                self.state.handle_event(event)

    def update(self, dt):
        self.state.update(dt)
        self._update_transition(dt)
        # Autosave: in regelmäßigen Abständen prüfen, ob sich etwas geändert hat
        self.autosave_timer += dt
        if self.autosave_timer >= cfg.AUTOSAVE_INTERVAL:
            self.autosave_timer = 0.0
            self.save()

    def draw(self):
        self.state.draw(self.screen)
        if self.transition > 0:
            self.transition_overlay.set_alpha(int(255 * self.transition))
            self.screen.blit(self.transition_overlay, (0, 0))
        pygame.display.flip()

    def run(self):
        """Die Spielschleife: Eingaben -> Logik -> Zeichnen, 60 Mal pro Sekunde."""
        while self.running:
            # Delta-Time in Sekunden, damit Bewegungen unabhängig von den FPS sind
            dt = min(self.clock.tick(cfg.FPS) / 1000.0, cfg.MAX_DT)
            self.handle_events()
            self.update(dt)
            self.draw()
        self.save()  # beim Beenden immer speichern
        pygame.quit()
