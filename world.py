"""
Tageszeit und Wetter.

DayClock zählt die Spielzeit in Stunden und liefert die passenden Himmels- und
Lichtfarben. Weather wechselt zufällig zwischen Sonne, Regen und Nebel und
zeichnet Regentropfen und Nebelschwaden.
"""

import random

import pygame

import settings as cfg
import world_data as wd
from ui import lerp_color

W, H = cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT
RAIN_COLOR = (178, 194, 214)


def _brightness(color):
    return sum(color) / 3


# Hellstes und dunkelstes Licht aus den Keyframes (für den Dunkelheitswert 0..1)
_DARKEST = min(_brightness(k[3]) for k in wd.SKY_KEYFRAMES)


class DayClock:
    """Spieluhr. `time` sind Spielstunden seit Spielbeginn (Tag 1, 0:00 Uhr)."""

    def __init__(self, time=wd.START_HOUR):
        self.time = time

    def update(self, dt):
        self.time += dt * 24 / wd.DAY_LENGTH

    @property
    def hour(self):
        return self.time % 24

    @property
    def day(self):
        return int(self.time // 24) + 1

    @property
    def is_night(self):
        return self.hour >= wd.NIGHT_START or self.hour < wd.NIGHT_END

    @property
    def text(self):
        """Uhrzeit wie „14:30“ (in 10-Minuten-Schritten)."""
        minutes = int(self.hour * 60) // 10 * 10
        return f"{minutes // 60:02d}:{minutes % 60:02d}"

    def colors(self):
        """Himmel oben, Himmel unten und Licht zur aktuellen Uhrzeit (fließend überblendet)."""
        hour = self.hour
        frames = wd.SKY_KEYFRAMES
        for (h1, *c1), (h2, *c2) in zip(frames, frames[1:]):
            if h1 <= hour <= h2:
                t = (hour - h1) / (h2 - h1)
                return tuple(lerp_color(a, b, t) for a, b in zip(c1, c2))
        return tuple(frames[0][1:])

    @property
    def darkness(self):
        """0 = heller Tag, 1 = tiefe Nacht (aus der Lichtfarbe abgeleitet)."""
        light = self.colors()[2]
        return max(0.0, min(1.0, (255 - _brightness(light)) / (255 - _DARKEST)))


class Weather:
    """Zufälliges Wetter mit weichen Übergängen."""

    def __init__(self, kind=None):
        self.kind = kind or self._roll()
        self.next_kind = None
        self.intensity = 1.0                 # Stärke des aktuellen Wetters (0..1)
        self.timer = self._duration()
        self.drops = [self._new_drop(random.uniform(-H, H)) for _ in range(wd.RAIN_DROPS)]
        self.splashes = []                   # [x, y, Alter]
        self.haze = self._make_haze()
        self.banks = [self._make_bank() for _ in range(4)]
        self.time = 0.0

    # --- Wetterwechsel ---------------------------------------------------------------

    @staticmethod
    def _roll():
        kinds = list(wd.WEATHER_CHANCES)
        return random.choices(kinds, [wd.WEATHER_CHANCES[k] for k in kinds])[0]

    @staticmethod
    def _duration():
        return random.uniform(wd.WEATHER_MIN_DURATION, wd.WEATHER_MAX_DURATION)

    def set(self, kind):
        """Wetter sofort setzen (ohne Übergang)."""
        self.kind, self.next_kind, self.intensity = kind, None, 1.0
        self.timer = self._duration()

    @property
    def rain(self):
        """Regenstärke 0..1."""
        return self.intensity if self.kind == "Rain" else 0.0

    @property
    def fog(self):
        """Nebelstärke 0..1."""
        return self.intensity if self.kind == "Fog" else 0.0

    def update(self, dt, water):
        self.time += dt
        fade = dt / wd.WEATHER_FADE_TIME
        if self.next_kind is not None:
            # Altes Wetter ausblenden, dann umschalten
            self.intensity -= fade
            if self.intensity <= 0:
                self.kind, self.next_kind, self.intensity = self.next_kind, None, 0.0
        else:
            self.intensity = min(1.0, self.intensity + fade)
            self.timer -= dt
            if self.timer <= 0:
                self.timer = self._duration()
                new_kind = self._roll()
                if new_kind != self.kind:
                    self.next_kind = new_kind
        self._update_rain(dt, water)
        for bank in self.banks:
            bank["x"] += bank["speed"] * dt
            if bank["x"] > W:
                bank["x"] = -bank["surface"].get_width()

    # --- Regen ---------------------------------------------------------------------

    @staticmethod
    def _new_drop(y=None):
        return {
            "x": random.uniform(-100, W),
            "y": random.uniform(-H * 0.3, 0) if y is None else y,
            "speed": random.uniform(700, 950),
            "length": random.uniform(12, 22),
            # Wo der Tropfen endet: entweder an der Wasseroberfläche (mit Spritzer)
            # oder irgendwo davor (wirkt wie Regen im Vordergrund)
            "end": random.uniform(cfg.WATER_LEVEL - 10, H + 20),
        }

    def _update_rain(self, dt, water):
        active = int(len(self.drops) * self.rain)
        for drop in self.drops[:active]:
            drop["y"] += drop["speed"] * dt
            drop["x"] += drop["speed"] * 0.22 * dt   # leichter Wind von links
            if drop["y"] >= drop["end"]:
                if drop["end"] < cfg.WATER_LEVEL + 40 and 0 <= drop["x"] <= W:
                    self.splashes.append([drop["x"], water.surface_y(drop["x"]), 0.0])
                drop.update(self._new_drop())
        for splash in self.splashes:
            splash[2] += dt
        self.splashes = [s for s in self.splashes if s[2] < 0.35]

    # --- Nebel ---------------------------------------------------------------------

    @staticmethod
    def _make_haze():
        """Dunst über dem ganzen Bild, über dem Wasser am dichtesten."""
        surface = pygame.Surface((W, H), pygame.SRCALPHA)
        for y in range(H):
            distance = abs(y - cfg.WATER_LEVEL) / H
            alpha = int(150 * max(0.0, 1 - distance * 2.2))
            pygame.draw.line(surface, (220, 226, 232, alpha), (0, y), (W, y))
        return surface

    @staticmethod
    def _make_bank():
        """Eine weiche Nebelschwade aus übereinanderliegenden Ellipsen."""
        width, height = random.randint(500, 800), random.randint(90, 150)
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        for i in range(10):
            shrink = i / 10
            rect = pygame.Rect(0, 0, width * (1 - shrink * 0.8), height * (1 - shrink * 0.8))
            rect.center = (width / 2, height / 2)
            pygame.draw.ellipse(surface, (230, 235, 240, 14), rect)
        return {"surface": surface, "x": random.uniform(-width, W),
                "y": random.uniform(cfg.WATER_LEVEL - 160, cfg.WATER_LEVEL + 120),
                "speed": random.uniform(10, 25)}

    # --- Zeichnen ------------------------------------------------------------------

    def draw(self, surface):
        """Regen und Nebel auf die Welt-Ebene zeichnen (vor der Beleuchtung)."""
        if self.rain > 0:
            # Tropfen werden deckend (ohne Transparenz) gezeichnet – das spart eine
            # bildschirmgroße Zwischenebene und fällt bei 1 Pixel breiten Strichen nicht auf
            for drop in self.drops[:int(len(self.drops) * self.rain)]:
                x, y, length = drop["x"], drop["y"], drop["length"]
                pygame.draw.line(surface, RAIN_COLOR, (x, y), (x - length * 0.22, y - length), 1)
            for x, y, age in self.splashes:
                w = 4 + age / 0.35 * 14
                pygame.draw.ellipse(surface, RAIN_COLOR, (x - w / 2, y - 2, w, 4), 1)

        if self.fog > 0:
            self.haze.set_alpha(int(255 * self.fog))
            surface.blit(self.haze, (0, 0))
            for bank in self.banks:
                image = bank["surface"]
                image.set_alpha(int(255 * self.fog))
                surface.blit(image, (bank["x"], bank["y"]))
