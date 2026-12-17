"""
Der Angel-Ablauf: Ausholen, Auswerfen, Warten, Anbeißen und Einholen.

Der FishingController hat eine eigene kleine State-Machine:

    IDLE ──(Leertaste halten)──> CHARGING ──(loslassen)──> CASTING
      ^                                                       │
      │                                                       v
    REELING <──(Fisch weg)──────────── BITE <──(Zeit)──── WAITING
      ^                                 │
      └──(gefangen / entkommen)── FIGHTING (Fang-Minispiel)
"""

import math
import random

import pygame

import settings as cfg
from effects import ParticleSystem
from find_art import draw_find
from find_data import BOTTLE, TREASURE
from finds import find_difficulty
from fish_art import draw_fish, display_length
from fish_data import RARITIES, BOSS_DIFFICULTY
from inventory import roll_fish, roll_mutation, mutated_difficulty, create_catch
from mutation_data import MUTATION_BY_ID
from minigame import CatchMinigame, CAUGHT, ESCAPED
from ui import Logo, lerp, lerp_color, draw_text

# Zustände des Angel-Ablaufs
IDLE = "idle"
CHARGING = "charging"
CASTING = "casting"
WAITING = "waiting"
BITE = "bite"
FIGHTING = "fighting"
REELING = "reeling"


def ease_out(t):
    """Sanftes Abbremsen gegen Ende einer Bewegung (t von 0 bis 1)."""
    return 1 - (1 - t) ** 3


class Ripple:
    """Ein sich ausbreitender, verblassender Wasserring."""

    def __init__(self, x, max_radius=36, duration=1.2):
        self.x = x
        self.max_radius = max_radius
        self.duration = duration
        self.age = 0.0

    @property
    def alive(self):
        return self.age < self.duration

    def update(self, dt):
        self.age += dt

    def draw(self, surface, water):
        t = self.age / self.duration
        radius = lerp(4, self.max_radius, ease_out(t))
        alpha = int((1 - t) * 190)
        # Flache Ellipse, weil wir schräg von der Seite aufs Wasser schauen
        w, h = int(radius * 2), max(2, int(radius * 0.45))
        ring = pygame.Surface((w + 4, h + 4), pygame.SRCALPHA)
        pygame.draw.ellipse(ring, (*water.surface_color, alpha), (2, 2, w, h), 2)
        y = water.surface_y(self.x)
        surface.blit(ring, ring.get_rect(center=(self.x, y + 2)))


class FishingController:
    """Steuert alles rund um Rute, Schnur und Schwimmer."""

    def __init__(self, scene, player_data, toast, popups, on_catch, on_find):
        self.scene = scene
        self.player = scene.player      # die gezeichnete Spielfigur
        self.player_data = player_data  # Spielstand mit Ort, Rute und Köder
        self.water = scene.water
        self.toast = toast
        self.popups = popups      # aufploppende Texte (z. B. „Perfect cast!“)
        self.on_catch = on_catch  # wird mit dem neuen Catch aufgerufen
        self.on_find = on_find    # wird mit der id eines gefangenen Fundstücks aufgerufen (Müll, Flasche, Schatz)
        self.particles = ParticleSystem()
        self.bite_logo = Logo("Bite!", 64)
        self.boss_logo = Logo("BOSS!", 64, color=(255, 90, 70), outline=(70, 10, 10))
        self.minigame = CatchMinigame((cfg.SCREEN_WIDTH // 2, 330))
        self.reset()

    def reset(self):
        """Alles auf Anfang: Schnur eingeholt, Rute in Ruhestellung."""
        self.state = IDLE
        self.timer = 0.0           # Zeit im aktuellen Zustand
        self.power = 0.0           # Wurfkraft 0..1
        self.charge_direction = 1  # Leiste läuft hoch (+1) oder runter (-1)
        self.cast_start = (0, 0)
        self.cast_target_x = 0
        self.cast_duration = 1.0
        self.cast_height = 100
        self.wait_time = 0.0
        self.bobber = (0, 0)       # aktuelle Position des Schwimmers
        self.reel_start = (0, 0)
        self.ripples = []
        self.particles.particles = []
        self.perfect_cast = False
        self.time = 0.0
        self.minigame.active = False
        self.hooked_fish = None    # Fischart, die gerade am Haken hängt
        self.hooked_mutation = None  # Mutation des Fisches am Haken (id) oder None
        self.caught_fish = None    # gefangener Fisch, der beim Einholen an der Schnur zappelt
        self.caught_mutation = None
        self.hooked_find = None    # Fundstück am Haken (id) statt eines Fisches, sonst None
        self.caught_find = None
        self.player.show_hanging_line = True
        self.player.rod_angle = cfg.ROD_REST_ANGLE

    def _set_state(self, state):
        self.state = state
        self.timer = 0.0

    # -------------------------------------------------------------------------
    # Eingaben
    # -------------------------------------------------------------------------

    def handle_event(self, event):
        if self.state == FIGHTING:
            self.minigame.handle_event(event)
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if self.state == IDLE:
                self._start_charging()
            elif self.state == WAITING:
                # Vorzeitig einholen (z. B. um neu auszuwerfen)
                self._start_reeling()
            elif self.state == BITE:
                self._hook_fish()
        elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if self.state == CHARGING:
                self._cast()

    def on_pause(self):
        """
        Beim Pausieren geht das Loslassen der Leertaste verloren:
        Ausholen abbrechen und im Minispiel die Taste als losgelassen werten.
        """
        if self.state == CHARGING:
            self._set_state(IDLE)
        self.minigame.holding = False

    # -------------------------------------------------------------------------
    # Übergänge zwischen den Zuständen
    # -------------------------------------------------------------------------

    def _start_charging(self):
        self.power = 0.0
        self.charge_direction = 1
        self._set_state(CHARGING)

    def _cast(self):
        """Schwimmer fliegt los – Weite und Flugdauer hängen von der Kraft ab. Kostet Energie."""
        self.player_data.use_cast_energy()
        self.popups.add(f"-{cfg.CAST_ENERGY} Energy", (150, 252), cfg.ENERGY_COLOR, size=18, rise=26)
        tip_x, tip_y = self.player.rod_tip
        self.cast_start = (tip_x, tip_y)
        distance = lerp(cfg.CAST_MIN_DISTANCE, cfg.CAST_MAX_DISTANCE, self.power)
        self.cast_target_x = min(tip_x + distance, cfg.SCREEN_WIDTH - 30)
        self.cast_duration = lerp(cfg.CAST_MIN_TIME, cfg.CAST_MAX_TIME, self.power)
        self.cast_height = lerp(60, 200, self.power)
        self.bobber = self.cast_start
        self.player.show_hanging_line = False
        self.player.rod_angle = cfg.ROD_CAST_ANGLE  # Rute schnellt nach vorne
        # Perfekter Wurf (Leiste fast voll): Fische beißen schneller an
        self.perfect_cast = self.power >= cfg.PERFECT_CAST
        if self.perfect_cast:
            self.popups.add("Perfect cast!", (self.player.x, self.player.feet_y - 160), cfg.MONEY_COLOR)
        self._set_state(CASTING)

    def _land(self):
        """Schwimmer landet im Wasser, jetzt heißt es warten."""
        x = self.cast_target_x
        self.ripples.append(Ripple(x, max_radius=44))
        self._splash(x, 12, 0.8)
        self.wait_time = random.uniform(cfg.BITE_WAIT_MIN, cfg.BITE_WAIT_MAX)
        if self.perfect_cast:
            self.wait_time *= cfg.PERFECT_CAST_WAIT
        self._set_state(WAITING)

    def _start_bite(self):
        """
        Etwas beißt an! Jetzt wird bestimmt, welcher Fisch es ist (Ort, Tageszeit,
        Wetter, Rute samt Level und Köder beeinflussen die Chancen) und ein Köder verbraucht.
        """
        data = self.player_data
        scene = self.scene
        # Manchmal hängt statt eines Fisches Müll, eine Flaschenpost oder ein Schatz am Haken
        self.hooked_find = data.roll_find()
        if self.hooked_find is None:
            self.hooked_fish = roll_fish(data.location, data.fishing_rod, data.bait,
                                         scene.clock.is_night, scene.weather.kind)
            self.hooked_mutation = roll_mutation(self.hooked_fish, scene.clock.is_night)
        else:
            self.hooked_fish = self.hooked_mutation = None
        used_up = data.use_bait()
        if self.hooked_find == TREASURE["id"]:
            self.toast.show("Something heavy is on the line...", TREASURE["color"], duration=1.6)
        elif self.is_boss:
            self.toast.show("Something huge is on the line!", (255, 140, 110), duration=1.6)
        elif self.hooked_fish is not None and self.hooked_fish["rarity"] == "Mythic":
            self.toast.show("The water starts to glow...", RARITIES["Mythic"]["color"], duration=1.6)
        elif used_up:
            self.toast.show(f"Out of {used_up}!", cfg.MESSAGE_BAD, duration=1.8, size=28)
        self.ripples.append(Ripple(self.cast_target_x, max_radius=50, duration=0.8))
        self._splash(self.cast_target_x, 8, 0.6)
        self._set_state(BITE)

    @property
    def is_boss(self):
        return self.hooked_fish is not None and self.hooked_fish.get("boss", False)

    def _hook_fish(self):
        """Angeschlagen! Das Fang-Minispiel beginnt (bei Bossen besonders schwer, bei Mutationen etwas)."""
        if self.hooked_find is not None:
            # Fundstücke wehren sich kaum
            self.minigame.start(find_difficulty(self.hooked_find), self.player_data.fishing_rod["zone_size"],
                                holding=True)
            self._set_state(FIGHTING)
            return
        difficulty = BOSS_DIFFICULTY if self.is_boss else RARITIES[self.hooked_fish["rarity"]]
        difficulty = mutated_difficulty(difficulty, self.hooked_mutation)
        if self.hooked_mutation is not None:
            # Kleiner Hinweis: das Fisch-Symbol im Minispiel hat die Farbe der Mutation
            difficulty["color"] = MUTATION_BY_ID[self.hooked_mutation]["color"]
        self.minigame.start(difficulty, self.player_data.fishing_rod["zone_size"], holding=True,
                            boss=self.is_boss)
        self._set_state(FIGHTING)

    def _fish_caught(self):
        if self.hooked_find is not None:
            self._find_caught()
            return
        catch = create_catch(self.hooked_fish, self.hooked_mutation)
        self.caught_fish = self.hooked_fish
        self.caught_mutation = self.hooked_mutation
        self.ripples.append(Ripple(self.bobber[0], max_radius=60))
        # Großer Spritzer, wenn der Fisch aus dem Wasser gezogen wird
        self._splash(self.bobber[0], 34 if self.is_boss else 24, 1.4 if self.is_boss else 1.15)
        if self.caught_mutation is not None:
            self._mutation_effect(MUTATION_BY_ID[self.caught_mutation])
        self._start_reeling()
        self.on_catch(catch)

    def _find_caught(self):
        """Ein Fundstück statt eines Fisches eingeholt – Flasche und Schatz funkeln."""
        find_id = self.caught_find = self.hooked_find
        self.hooked_find = None
        x, y = self.bobber
        self.ripples.append(Ripple(x, max_radius=50))
        self._splash(x, 18, 1.0)
        if find_id == TREASURE["id"]:
            self.particles.burst(x, y - 10, TREASURE["color"], 50)
            self.popups.add("TREASURE!", (x, y - 90), TREASURE["color"], size=54, duration=1.8, rise=60)
        elif find_id == BOTTLE["id"]:
            self.particles.burst(x, y - 10, BOTTLE["color"], 24)
            self.popups.add("A message!", (x, y - 80), BOTTLE["color"], size=36, duration=1.6, rise=50)
        self._start_reeling()
        self.on_find(find_id)

    def _mutation_effect(self, mutation):
        """Mutation gefangen: Funkenregen in ihrer Farbe und großer Schriftzug wie „GOLDEN!“."""
        x, y = self.bobber
        self.particles.burst(x, y - 10, mutation["color"], 46)
        self.particles.burst(x, y - 10, (255, 255, 255), 18)
        self.popups.add(mutation["title"], (x, y - 90), mutation["color"], size=54, duration=1.8, rise=60)

    def _splash(self, x, count, strength):
        """Wasserspritzer an der Oberfläche in der hellen Farbe des Wassers."""
        y = self.water.surface_y(x)
        self.particles.splash(x, y, self.water.surface_color, count, strength)

    def _fish_escaped(self):
        if self.hooked_find == TREASURE["id"] and self.player_data.treasure_escaped():
            self.toast.show("The treasure sank back into the mud...", cfg.MESSAGE_BAD, duration=2.2, size=30)
        else:
            self.toast.show("It got away...", cfg.MESSAGE_BAD)
        self.hooked_find = None
        self._start_reeling()

    def _start_reeling(self):
        self.reel_start = self.bobber
        self.ripples.append(Ripple(self.bobber[0], max_radius=26, duration=0.7))
        self._set_state(REELING)

    # -------------------------------------------------------------------------
    # Logik
    # -------------------------------------------------------------------------

    def update(self, dt):
        self.time += dt
        self.timer += dt
        self.bite_logo.update(dt)
        self.boss_logo.update(dt)

        if self.state == CHARGING:
            # Die Leiste läuft hoch und wieder runter – den richtigen Moment treffen!
            self.power += self.charge_direction * cfg.CHARGE_SPEED * dt
            if self.power >= 1.0:
                self.power, self.charge_direction = 1.0, -1
            elif self.power <= 0.0:
                self.power, self.charge_direction = 0.0, 1

        elif self.state == CASTING:
            t = min(1.0, self.timer / self.cast_duration)
            sx, sy = self.cast_start
            tx = self.cast_target_x
            ty = self.water.surface_y(tx)
            # Flugbahn: geradlinig zum Ziel plus Bogen nach oben
            x = lerp(sx, tx, t)
            y = lerp(sy, ty, t) - math.sin(math.pi * t) * self.cast_height
            self.bobber = (x, y)
            if t >= 1.0:
                self._land()

        elif self.state == WAITING:
            self.bobber = self._floating_position()
            if self.timer >= self.wait_time:
                self._start_bite()

        elif self.state == BITE:
            # Schwimmer wird ruckartig unter Wasser gezogen und zittert
            x, y = self._floating_position()
            shake_x = math.sin(self.time * 42) * 2.5
            dip = 5 + abs(math.sin(self.time * 13)) * 6
            self.bobber = (x + shake_x, y + dip)
            if int(self.timer * 4) != int((self.timer - dt) * 4):
                self.ripples.append(Ripple(x, max_radius=30, duration=0.8))
            if self.timer >= cfg.BITE_REACTION_TIME:
                self._fish_escaped()

        elif self.state == FIGHTING:
            # Schwimmer ist unter Wasser und zuckt, je nachdem wie wild der Fisch ist
            x, y = self._floating_position()
            fury = min(1.0, abs(self.minigame.fish_vel) / 200)
            self.bobber = (x + math.sin(self.time * 30) * (1 + 2 * fury), y + 8)
            if int(self.timer * 2.5) != int((self.timer - dt) * 2.5):
                self.ripples.append(Ripple(x, max_radius=28, duration=0.9))
                self._splash(x, 4 + int(5 * fury), 0.4 + 0.4 * fury)
            result = self.minigame.update(dt)
            if result == CAUGHT:
                self._fish_caught()
            elif result == ESCAPED:
                self._fish_escaped()

        elif self.state == REELING:
            t = min(1.0, self.timer / cfg.REEL_TIME)
            sx, sy = self.reel_start
            tip_x, tip_y = self.player.rod_tip
            # Schwimmer wird zur Rutenspitze gezogen und dabei kurz angehoben
            x = lerp(sx, tip_x, ease_out(t))
            y = lerp(sy, tip_y + 40, ease_out(t)) - math.sin(math.pi * t) * 30
            self.bobber = (x, y)
            if t >= 1.0:
                self.player.show_hanging_line = True
                self.caught_fish = None
                self.caught_mutation = None
                self.caught_find = None
                self._set_state(IDLE)

        self._update_rod(dt)

        for ripple in self.ripples:
            ripple.update(dt)
        self.ripples = [r for r in self.ripples if r.alive]
        self.particles.update(dt)

    def _floating_position(self):
        """Schwimmer treibt auf der Welle und wippt sanft."""
        x = self.cast_target_x
        y = self.water.surface_y(x) - 3 + math.sin(self.time * 2.4) * 1.5
        return x, y

    def _update_rod(self, dt):
        """Rute weich in die passende Stellung bewegen."""
        if self.state == CHARGING:
            target, speed = cfg.ROD_CHARGE_ANGLE, 6
        elif self.state == CASTING:
            target, speed = cfg.ROD_REST_ANGLE - 12, 3
        elif self.state == BITE:
            # Rute wird vom Fisch heruntergezogen und zuckt
            target, speed = cfg.ROD_REST_ANGLE - 14 + math.sin(self.time * 30) * 4, 14
        elif self.state == FIGHTING:
            # Hält der Spieler dagegen, richtet sich die Rute auf, sonst zieht der Fisch sie runter
            pull = 10 if self.minigame.holding else -12
            target, speed = cfg.ROD_REST_ANGLE + pull + math.sin(self.time * 24) * 3, 8
        else:
            target, speed = cfg.ROD_REST_ANGLE, 4
        self.player.rod_angle += (target - self.player.rod_angle) * min(1.0, dt * speed)

    # -------------------------------------------------------------------------
    # Zeichnen
    # -------------------------------------------------------------------------

    @property
    def shake(self):
        """Stärke des Bildwackelns in Pixeln (nur beim Boss)."""
        if not self.is_boss:
            return 0
        if self.state == BITE:
            return 5
        if self.state == FIGHTING:
            return 2 + 3 * min(1.0, abs(self.minigame.fish_vel) / 400)
        return 0

    @property
    def line_out(self):
        """Ist die Schnur gerade ausgeworfen (Schwimmer sichtbar)?"""
        return self.state in (CASTING, WAITING, BITE, FIGHTING, REELING)

    def draw_world(self, surface):
        """Alles, was zur Szene gehört und mitbeleuchtet wird: Ringe, Schnur, Schwimmer, Fisch."""
        for ripple in self.ripples:
            ripple.draw(surface, self.water)

        if self.line_out:
            # Beim Warten hängt die Schnur etwas durch, beim Biss und Drill ist sie straff
            sag = {WAITING: 40, BITE: 6, FIGHTING: 2}.get(self.state, 12)
            self._draw_line(surface, self.player.rod_tip, self.bobber, sag)
            self._draw_bobber(surface, self.bobber)

        if self.state == REELING and self.caught_fish is not None:
            # Gefangener Fisch hängt mit dem Kopf nach oben unter dem Schwimmer und zappelt
            x, y = self.bobber
            length = display_length(self.caught_fish, 46)
            wiggle = math.sin(self.time * 18) * 14
            draw_fish(surface, self.caught_fish, (x, y + 10 + length / 2), length, 90 + wiggle,
                      mutation=self.caught_mutation)
        elif self.state == REELING and self.caught_find is not None:
            # Fundstück baumelt am Haken
            x, y = self.bobber
            draw_find(surface, self.caught_find, (x, y + 30), 48, math.sin(self.time * 6) * 10)

        self.particles.draw(surface)

    def draw_ui(self, surface):
        """Anzeigen über der Szene (nicht beleuchtet): „Bite!“, Wurfkraft, Minispiel."""
        if self.state == BITE:
            # „Bite!“ pulsiert über dem Schwimmer
            pulse = 0.85 + abs(math.sin(self.timer * 9)) * 0.25
            x, y = self.bobber
            logo = self.boss_logo if self.is_boss else self.bite_logo
            logo.draw(surface, (x, y - 70), pulse * (0.95 if self.is_boss else 0.75))

        if self.state == CHARGING:
            self._draw_power_bar(surface)

        if self.state == FIGHTING:
            self.minigame.draw(surface)

    @staticmethod
    def _draw_line(surface, start, end, sag):
        """Angelschnur als Bézierkurve, die in der Mitte durchhängt."""
        sx, sy = start
        ex, ey = end
        cx, cy = (sx + ex) / 2, max(sy, ey) + sag
        points = []
        for i in range(21):
            t = i / 20
            x = (1 - t) ** 2 * sx + 2 * (1 - t) * t * cx + t ** 2 * ex
            y = (1 - t) ** 2 * sy + 2 * (1 - t) * t * cy + t ** 2 * ey
            points.append((x, y))
        pygame.draw.lines(surface, cfg.LINE_COLOR, False, points, 1)

    def _draw_bobber(self, surface, pos):
        """Klassischer rot-weißer Schwimmer mit kleiner Antenne."""
        x, y = int(pos[0]), int(pos[1])
        pygame.draw.line(surface, (40, 40, 40), (x, y - 7), (x, y - 15), 2)
        pygame.draw.circle(surface, cfg.BOBBER_BOTTOM, (x, y), 7)
        pygame.draw.circle(surface, cfg.BOBBER_TOP, (x, y), 7, draw_top_left=True, draw_top_right=True)
        pygame.draw.circle(surface, (60, 30, 30), (x, y), 7, 1)
        if self.state in (WAITING, BITE):
            # Kleiner heller Ring dort, wo der Schwimmer das Wasser berührt
            water_y = self.water.surface_y(x)
            pygame.draw.ellipse(surface, self.water.surface_color, (x - 11, water_y - 1, 22, 5), 1)

    def _draw_power_bar(self, surface):
        """Senkrechte Wurfkraft-Leiste neben dem Angler."""
        frame = pygame.Rect(cfg.PLAYER_X - 80, cfg.PIER_TOP - 170, 22, 140)
        pygame.draw.rect(surface, cfg.PANEL_COLOR, frame.inflate(8, 8), border_radius=8)

        fill_height = int(frame.height * self.power)
        if self.power < 0.5:
            color = lerp_color(cfg.POWER_LOW, cfg.POWER_MID, self.power * 2)
        else:
            color = lerp_color(cfg.POWER_MID, cfg.POWER_HIGH, (self.power - 0.5) * 2)
        fill = pygame.Rect(frame.x, frame.bottom - fill_height, frame.width, fill_height)
        pygame.draw.rect(surface, color, fill, border_radius=4)
        pygame.draw.rect(surface, cfg.BUTTON_BORDER, frame.inflate(8, 8), 2, border_radius=8)
        draw_text(surface, "Power", 16, cfg.TEXT_COLOR, (frame.centerx, frame.top - 18), bold=True)

    @property
    def hint(self):
        """Steuerungshinweis passend zum aktuellen Zustand."""
        return {
            IDLE: "Hold SPACE to cast",
            CHARGING: "Release SPACE to cast",
            CASTING: "",
            WAITING: "Wait for a bite...   SPACE  Reel in",
            BITE: "Press SPACE now!",
            FIGHTING: "Hold SPACE: green bar up   |   Release: down",
            REELING: "",
        }[self.state]
