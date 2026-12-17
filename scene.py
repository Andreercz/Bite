"""
Die Spielszene: Himmel mit Sonne, Mond, Sternen und Wolken, Landschaft je Ort,
animiertes Wasser, der Steg und die Spielfigur mit Angel – dazu Tageszeit und Wetter.
Alles wird mit Pygame-Formen gezeichnet.

Beleuchtung: Alles außer dem Himmel wird auf eine eigene „Welt-Ebene“ gezeichnet,
die anschließend mit der Lichtfarbe der Tageszeit multipliziert wird. So wird
nachts automatisch alles dunkler und blauer, ohne jede Farbe einzeln anzupassen.
"""

import math
import random

import pygame

import settings as cfg
from campfire import Campfire
from market_stall import MarketStall
from rod_skins import draw_rod
from ui import lerp, lerp_color
from world import DayClock, Weather
from world_data import LOCATION_BY_NAME

W, H = cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT


# =============================================================================
# Himmel
# =============================================================================

class Cloud:
    """Eine Wolke aus mehreren Kreisen, die langsam nach rechts treibt."""

    def __init__(self, x=None):
        self.scale = random.uniform(0.6, 1.3)
        # Größere (nähere) Wolken ziehen schneller vorbei
        self.speed = random.uniform(8, 16) * self.scale
        self.surface = self._render()
        self.x = random.uniform(0, W) if x is None else x
        self.y = random.uniform(30, 230)

    def _render(self):
        """Zeichnet die Wolke einmalig auf eine eigene, transparente Fläche."""
        s = self.scale
        width, height = int(240 * s), int(110 * s)
        surface = pygame.Surface((width, height), pygame.SRCALPHA)

        puffs = []
        count = random.randint(5, 7)
        for i in range(count):
            px = width * (0.18 + 0.64 * i / (count - 1))
            radius = random.uniform(24, 40) * s
            # Mittlere Kreise etwas höher, damit die Wolke rund wirkt
            py = height * 0.62 - math.sin(math.pi * i / (count - 1)) * 22 * s
            puffs.append((px, py, radius))

        # Erst ein leicht dunklerer, nach unten versetzter Schatten, dann Weiß
        for px, py, r in puffs:
            pygame.draw.circle(surface, cfg.CLOUD_SHADE, (px, py + 6 * s), r)
        for px, py, r in puffs:
            pygame.draw.circle(surface, cfg.CLOUD_COLOR, (px, py), r)
        self.alpha = random.randint(200, 240)
        return surface

    def update(self, dt):
        self.x += self.speed * dt
        # Rechts hinausgewandert? Dann links neu erscheinen
        if self.x > W:
            self.x = -self.surface.get_width()
            self.y = random.uniform(30, 230)

    def draw(self, surface, visibility=1.0):
        """`visibility` < 1 lässt die Wolke durchsichtiger werden (z. B. nachts)."""
        self.surface.set_alpha(int(self.alpha * visibility))
        surface.blit(self.surface, (self.x, self.y))


class Sky:
    """Himmel mit Farbverlauf, Sternen, Sonne und Mond (wird nicht beleuchtet)."""

    SUN_RADIUS = 46
    MOON_RADIUS = 30
    HEIGHT = cfg.WATER_LEVEL + 20

    def __init__(self):
        self.time = 0.0
        self.sun = self._make_body(self.SUN_RADIUS, cfg.SUN_COLOR, cfg.SUN_GLOW, 12)
        self.moon = self._make_moon()
        self.stars = self._make_stars()
        self._gradient_key = None
        self.gradient = None

    # --- einmalig vorbereitete Bilder ------------------------------------------------

    @staticmethod
    def _make_body(radius, color, glow_color, rings):
        """Himmelskörper mit weichem Lichtschein aus halbtransparenten Kreisen."""
        size = (radius + rings * 10) * 2 + 4
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        for i in range(rings, 0, -1):
            alpha = int(36 * (1 - i / (rings + 1)))
            pygame.draw.circle(surface, (*glow_color, alpha), (center, center), radius + i * 10)
        pygame.draw.circle(surface, color, (center, center), radius)
        return surface

    def _make_moon(self):
        surface = self._make_body(self.MOON_RADIUS, (236, 236, 222), (200, 210, 240), 8)
        c = surface.get_width() // 2
        for dx, dy, r in ((-9, -6, 6), (8, 7, 5), (5, -11, 3), (-4, 12, 3)):
            pygame.draw.circle(surface, (205, 205, 195), (c + dx, c + dy), r)
        return surface

    def _make_stars(self):
        surface = pygame.Surface((W, self.HEIGHT), pygame.SRCALPHA)
        rng = random.Random(7)
        for _ in range(160):
            x, y = rng.uniform(0, W), rng.uniform(0, cfg.WATER_LEVEL - 60)
            brightness = rng.randint(150, 255)
            size = 2 if rng.random() < 0.15 else 1
            pygame.draw.circle(surface, (brightness, brightness, 255, brightness), (x, y), size)
        return surface

    def _make_gradient(self, top, bottom):
        """Senkrechter Farbverlauf: kleine Spalte berechnen und auf volle Breite strecken."""
        steps = 56
        column = pygame.Surface((1, steps))
        for i in range(steps):
            column.set_at((0, i), lerp_color(top, bottom, i / (steps - 1)))
        return pygame.transform.smoothscale(column, (W, self.HEIGHT))

    # --- Logik und Zeichnen ------------------------------------------------------------

    def update(self, dt):
        self.time += dt

    @staticmethod
    def _arc_position(t):
        """Position auf dem Himmelsbogen: t=0 links am Horizont, t=1 rechts."""
        x = lerp(60, W - 60, t)
        y = cfg.WATER_LEVEL + 30 - math.sin(math.pi * t) * (cfg.WATER_LEVEL - 70)
        return x, y

    def draw(self, surface, top, bottom, hour, darkness, cover):
        """
        `cover` (0..1) ist die Bewölkung durch Regen/Nebel: Sonne, Mond und
        Sterne werden dann schwächer.
        """
        key = (top, bottom)
        if key != self._gradient_key:
            self.gradient = self._make_gradient(top, bottom)
            self._gradient_key = key
        surface.blit(self.gradient, (0, 0))

        visibility = 1.0 - cover * 0.85
        if darkness > 0.05:
            self.stars.set_alpha(int(255 * darkness * visibility))
            surface.blit(self.stars, (0, 0))

        # Sonne: 5:30 bis 20:30 Uhr, Mond: 19:30 bis 6:30 Uhr
        if 5.5 <= hour <= 20.5:
            self._draw_body(surface, self.sun, (hour - 5.5) / 15, visibility)
        moon_t = ((hour - 19.5) % 24) / 11
        if moon_t <= 1:
            self._draw_body(surface, self.moon, moon_t, visibility)

    def _draw_body(self, surface, image, t, visibility):
        image.set_alpha(int(255 * visibility))
        surface.blit(image, image.get_rect(center=self._arc_position(t)))


# =============================================================================
# Landschaft (je Ort verschieden)
# =============================================================================

def hill_height(x, base, amp1, amp2, freq1, freq2, phase):
    """Hügelhöhe an Stelle x aus zwei überlagerten Sinuswellen."""
    return base + amp1 * math.sin(x * freq1 + phase) + amp2 * math.sin(x * freq2 + phase * 2)


class Landscape:
    """Hügel, Berge und Deko eines Ortes."""

    def __init__(self, location):
        self.location = location
        self.decor = location["decor"]
        self.time = 0.0
        rng = random.Random(location["name"])  # gleiche Landschaft bei jedem Besuch

        self.hills = []
        for *params, color in location["hills"]:
            points = [(0, cfg.WATER_LEVEL)]
            points += [(x, cfg.WATER_LEVEL - hill_height(x, *params)) for x in range(0, W + 16, 16)]
            points.append((W, cfg.WATER_LEVEL))
            self.hills.append((points, color, params))

        self.mountains = self._make_mountains(rng) if location["mountains"] else None
        self.pines = []
        if self.decor == "pines" and self.hills:
            params = self.hills[-1][2]
            for x in range(10, W, 34):
                x += rng.randint(-10, 10)
                self.pines.append((x, cfg.WATER_LEVEL - hill_height(x, *params) + 6, rng.randint(26, 44)))
        self.boat_x = rng.uniform(500, 1000)

        # Sumpf: Zypressen (x, Höhe, Neigung) und Entengrütze auf dem Wasser
        self.trees = []
        self.duckweed = []
        if self.decor == "swamp":
            for x in range(470, W + 40, 150):
                self.trees.append((x + rng.randint(-40, 40), rng.randint(150, 230), rng.randint(-10, 10)))
            self.duckweed = [(rng.uniform(400, W), rng.randint(3, 7)) for _ in range(40)]

        # Gletscher: Eisberge am Horizont (x, Breite, Höhe) und treibende Eisschollen (x, Breite)
        self.icebergs = []
        self.floes = []
        if self.decor == "ice":
            for x in (520, 760, 1010, 1210):
                self.icebergs.append((x + rng.randint(-30, 30), rng.randint(90, 160), rng.randint(40, 90)))
            self.floes = [[rng.uniform(400, W), rng.randint(40, 90)] for _ in range(5)]

        # Vulkan: aufsteigende Rauchwolken [x, y, Radius, Alter]
        self.smoke = []
        self.smoke_timer = 0.0
        self.puff = None
        if self.decor == "volcano":
            self.puff = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.circle(self.puff, (95, 88, 90), (40, 40), 40)
            pygame.draw.circle(self.puff, (125, 118, 120), (34, 32), 28)
            for _ in range(14):  # Rauch ist schon da, wenn man ankommt
                self._add_smoke(rng.uniform(0, 12))

    @staticmethod
    def _make_mountains(rng):
        """Zickzack-Bergkette mit Schneekappen."""
        points, peaks = [(-50, cfg.WATER_LEVEL)], []
        x = -60
        while x < W + 120:
            peak = (x, cfg.WATER_LEVEL - rng.randint(170, 250))
            peaks.append(peak)
            points.append(peak)
            x += rng.randint(70, 110)
            points.append((x, cfg.WATER_LEVEL - rng.randint(80, 130)))
            x += rng.randint(70, 110)
        points.append((W + 50, cfg.WATER_LEVEL))
        return points, peaks

    # Lage des Vulkans: Gipfelmitte (x) und Höhe des Kraters über dem Wasser
    VOLCANO_X = 930
    VOLCANO_HEIGHT = 270

    def _add_smoke(self, age=0.0):
        """Neue Rauchwolke am Krater (mit `age` > 0 schon ein Stück aufgestiegen)."""
        x = self.VOLCANO_X + random.uniform(-14, 14) + age * 9
        y = cfg.WATER_LEVEL - self.VOLCANO_HEIGHT - age * 16
        self.smoke.append([x, y, random.uniform(14, 22), age])

    def update(self, dt):
        self.time += dt
        if self.decor == "boat":
            self.boat_x += 10 * dt
            if self.boat_x > W + 60:
                self.boat_x = -60
        elif self.decor == "ice":
            for floe in self.floes:
                floe[0] += 6 * dt
                if floe[0] > W + floe[1]:
                    floe[0] = 380 - floe[1]
        elif self.decor == "volcano":
            self.smoke_timer -= dt
            if self.smoke_timer <= 0:
                self.smoke_timer = random.uniform(0.6, 1.1)
                self._add_smoke()
            for puff in self.smoke:
                puff[0] += 9 * dt     # Wind treibt den Rauch nach rechts
                puff[1] -= 16 * dt
                puff[3] += dt
            self.smoke = [puff for puff in self.smoke if puff[3] < 13]

    # --- hinter dem Wasser ---------------------------------------------------------

    def draw_back(self, surface):
        if self.mountains:
            points, peaks = self.mountains
            color = self.location["mountains"]
            pygame.draw.polygon(surface, color, points)
            for px, py in peaks:
                cap = [(px - 22, py + 30), (px, py), (px + 22, py + 30), (px + 8, py + 24), (px - 6, py + 32)]
                pygame.draw.polygon(surface, (240, 244, 250), cap)
        if self.decor == "volcano":
            self._draw_volcano(surface)
        for points, color, _ in self.hills:
            pygame.draw.polygon(surface, color, points)
        for x, y, height in self.pines:
            self._draw_pine(surface, x, y, height)
        for tree in self.trees:
            self._draw_swamp_tree(surface, *tree)
        for iceberg in self.icebergs:
            self._draw_iceberg(surface, *iceberg)
        if self.decor == "boat":
            self._draw_boat(surface)

    @staticmethod
    def _draw_pine(surface, x, y, height):
        dark, light = (36, 74, 56), (48, 92, 66)
        pygame.draw.rect(surface, (80, 58, 40), (x - 2, y - 6, 4, 8))
        for i, color in enumerate((dark, light, dark)):
            top = y - height + i * height * 0.22
            width = height * (0.55 - i * 0.12)
            pygame.draw.polygon(surface, color, [(x, top), (x - width / 2, top + height * 0.5),
                                                 (x + width / 2, top + height * 0.5)])

    def _draw_boat(self, surface):
        """Segelboot weit draußen am Horizont."""
        x = self.boat_x
        y = cfg.WATER_LEVEL - 1 + math.sin(self.time * 1.5) * 1.5
        pygame.draw.polygon(surface, (70, 60, 56), [(x - 22, y - 6), (x + 22, y - 6), (x + 15, y + 2), (x - 15, y + 2)])
        pygame.draw.line(surface, (70, 60, 56), (x, y - 6), (x, y - 40), 2)
        pygame.draw.polygon(surface, (245, 245, 240), [(x + 2, y - 38), (x + 2, y - 9), (x + 20, y - 9)])
        pygame.draw.polygon(surface, (225, 225, 220), [(x - 2, y - 32), (x - 2, y - 9), (x - 15, y - 9)])

    def _draw_swamp_tree(self, surface, x, height, lean):
        """Alte Sumpfzypresse mit breitem Stammfuß und herabhängendem Moos."""
        base = cfg.WATER_LEVEL + 4
        top = base - height
        trunk = [(x - 16, base), (x - 5, base - height * 0.3), (x - 3 + lean, top + 20),
                 (x + 3 + lean, top + 20), (x + 5, base - height * 0.3), (x + 16, base)]
        pygame.draw.polygon(surface, (78, 70, 58), trunk)
        pygame.draw.line(surface, (62, 56, 46), (x + 4, base), (x + 2 + lean, top + 24), 3)
        # Äste und flache Kronen
        for side, dy, length in ((-1, 0.45, 46), (1, 0.6, 40), (-1, 0.8, 30)):
            bx, by = x + lean * dy, top + height * (1 - dy) + 10
            end = (bx + side * length, by - 18)
            pygame.draw.line(surface, (78, 70, 58), (bx, by), end, 4)
            pygame.draw.ellipse(surface, (58, 82, 54), (end[0] - 26, end[1] - 12, 52, 20))
        pygame.draw.ellipse(surface, (66, 92, 60), (x + lean - 40, top - 4, 80, 30))
        # Moos hängt von der Krone und schwingt leicht
        for i in range(7):
            mx = x + lean - 34 + i * 11
            length = 18 + (i * 13) % 22
            sway = math.sin(self.time * 1.1 + i + x) * 3
            pygame.draw.line(surface, (146, 158, 118), (mx, top + 18), (mx + sway, top + 18 + length), 2)

    @staticmethod
    def _draw_iceberg(surface, x, width, height):
        """Eisberg am Horizont mit hellem und schattigem Teil."""
        y = cfg.WATER_LEVEL + 2
        points = [(x - width / 2, y), (x - width * 0.3, y - height * 0.6), (x - width * 0.1, y - height),
                  (x + width * 0.15, y - height * 0.75), (x + width * 0.35, y - height * 0.8), (x + width / 2, y)]
        pygame.draw.polygon(surface, (236, 246, 252), points)
        shade = [(x - width * 0.1, y - height), (x + width * 0.15, y - height * 0.75),
                 (x + width * 0.35, y - height * 0.8), (x + width / 2, y), (x + width * 0.05, y)]
        pygame.draw.polygon(surface, (184, 214, 232), shade)

    def _draw_volcano(self, surface):
        """Vulkankegel mit glühendem Krater, Lavaströmen und Rauch."""
        cx, base = self.VOLCANO_X, cfg.WATER_LEVEL
        top = base - self.VOLCANO_HEIGHT
        cone = [(cx - 300, base), (cx - 40, top), (cx + 40, top), (cx + 320, base)]
        pygame.draw.polygon(surface, (78, 62, 62), cone)
        pygame.draw.polygon(surface, (62, 48, 50), [(cx + 10, top), (cx + 40, top), (cx + 320, base), (cx + 90, base)])
        # Lavaströme pulsieren leicht
        glow = 0.75 + 0.25 * math.sin(self.time * 2)
        lava = lerp_color((150, 50, 20), (255, 130, 40), glow)
        for points in (((cx - 18, top), (cx - 40, top + 70), (cx - 30, top + 130), (cx - 70, top + 200)),
                       ((cx + 14, top), (cx + 30, top + 60), (cx + 70, top + 120))):
            pygame.draw.lines(surface, lava, False, points, 5)
        pygame.draw.ellipse(surface, lerp_color((200, 70, 20), (255, 190, 70), glow), (cx - 40, top - 8, 80, 16))
        for x, y, radius, age in self.smoke:
            size = int(radius * 2 * (1 + age * 0.25))
            image = pygame.transform.smoothscale(self.puff, (size, size))
            image.set_alpha(int(170 * (1 - age / 13)))
            surface.blit(image, image.get_rect(center=(x, y)))

    # --- vor dem Wasser ------------------------------------------------------------

    def draw_front(self, surface, water):
        if self.decor == "lilypads":
            self._draw_lilypads(surface, water)
            self._draw_reeds(surface)
        elif self.decor == "rocks":
            self._draw_rocks(surface, water)
        elif self.decor == "swamp":
            self._draw_duckweed(surface, water)
            self._draw_reeds(surface)
        elif self.decor == "ice":
            self._draw_floes(surface, water)
        elif self.decor == "volcano":
            self._draw_lava_rocks(surface, water)

    def _draw_duckweed(self, surface, water):
        """Kleine grüne Blättchen, die auf dem trüben Wasser treiben."""
        for x, size in self.duckweed:
            y = water.surface_y(x) + 1
            pygame.draw.ellipse(surface, (110, 150, 70), (x - size, y - 2, size * 2, 4))

    def _draw_floes(self, surface, water):
        """Flache Eisschollen, die langsam vorbeitreiben und auf den Wellen schaukeln."""
        for x, width in self.floes:
            y = water.surface_y(x)
            floe = [(x - width / 2, y + 2), (x - width / 2 + 8, y - 5), (x + width / 2 - 6, y - 6),
                    (x + width / 2, y + 2), (x + width / 2 - 10, y + 6), (x - width / 2 + 6, y + 6)]
            pygame.draw.polygon(surface, (240, 248, 252), floe)
            pygame.draw.polygon(surface, (170, 205, 225), floe, 2)

    def _draw_lava_rocks(self, surface, water):
        """Dunkle Lavasteine mit glühenden Rissen und kleinen Dampfwölkchen."""
        glow = 0.6 + 0.4 * math.sin(self.time * 3)
        for i, (x, width) in enumerate(((640, 74), (900, 96), (1150, 70))):
            y = water.surface_y(x) + 6
            rock = pygame.Rect(0, 0, width, 34)
            rock.center = (x, y)
            pygame.draw.ellipse(surface, (48, 40, 42), rock)
            pygame.draw.ellipse(surface, (70, 60, 62), rock.inflate(-width * 0.5, -20).move(-6, -6))
            crack = lerp_color((140, 40, 20), (255, 150, 50), glow)
            pygame.draw.lines(surface, crack, False, [(x - width * 0.3, y), (x - 6, y - 6), (x + 4, y + 2),
                                                      (x + width * 0.3, y - 4)], 2)
            # Dampf steigt auf
            for j in range(2):
                t = (self.time * 0.5 + j * 0.5 + i * 0.3) % 1.0
                pygame.draw.circle(surface, (220, 220, 220), (x + j * 10 - 5, y - 14 - t * 30), 3 + t * 4, 1)

    def _draw_lilypads(self, surface, water):
        for i, x in enumerate((640, 790, 950, 1100, 1215)):
            y = water.surface_y(x) + 1
            pad = pygame.Rect(0, 0, 44 - i % 2 * 8, 10)
            pad.center = (x, y)
            pygame.draw.ellipse(surface, (72, 140, 72), pad)
            pygame.draw.ellipse(surface, (50, 108, 54), pad, 1)
            pygame.draw.line(surface, (50, 108, 54), pad.center, (pad.right - 4, pad.centery - 2), 2)
            if i == 2:  # eine Seerosenblüte
                for dx in (-5, 0, 5):
                    pygame.draw.circle(surface, (240, 170, 200), (x + dx, y - 5), 4)
                pygame.draw.circle(surface, (250, 220, 120), (x, y - 6), 3)

    def _draw_reeds(self, surface):
        """Schilf am rechten Ufer, wiegt sich im Wind."""
        for i, x in enumerate(range(1196, W + 10, 11)):
            height = 50 + (i * 17) % 30
            sway = math.sin(self.time * 1.3 + i) * 4
            top = (x + sway, cfg.WATER_LEVEL - height)
            pygame.draw.line(surface, (90, 130, 70), (x, cfg.WATER_LEVEL + 8), top, 3)
            if i % 2 == 0:
                pygame.draw.ellipse(surface, (110, 74, 44), (top[0] - 3, top[1] + 4, 7, 18))

    def _draw_rocks(self, surface, water):
        """Felsen im Fluss mit Schaum, der vorbeiströmt."""
        for i, (x, width) in enumerate(((610, 70), (880, 90), (1120, 64), (1250, 80))):
            y = water.surface_y(x) + 6
            rock = pygame.Rect(0, 0, width, 34)
            rock.center = (x, y)
            pygame.draw.ellipse(surface, (110, 112, 118), rock)
            pygame.draw.ellipse(surface, (140, 142, 148), rock.inflate(-width * 0.5, -20).move(-6, -6))
            # Schaumstreifen an der Strömungsseite
            for j in range(3):
                offset = (self.time * 40 + j * 14 + i * 7) % 42
                fx = rock.right + offset - 6
                alpha_len = max(2, 12 - offset * 0.25)
                pygame.draw.line(surface, (235, 245, 250), (fx, y - 4 + j * 3), (fx + alpha_len, y - 4 + j * 3), 2)


# =============================================================================
# Wasser
# =============================================================================

class Water:
    """Wasser aus mehreren übereinanderliegenden Wellenschichten mit Glitzern."""

    # Jede Schicht: (Abstand unter der Wasserlinie, Amplitude, Wellenlänge,
    #                Geschwindigkeit in rad/s) – Farben kommen vom Ort
    LAYERS = [
        (0, 3.0, 170, 1.6),
        (28, 4.0, 230, -1.2),
        (75, 5.5, 300, 1.0),
        (145, 7.0, 380, -0.8),
        (220, 9.0, 470, 0.6),
    ]
    STEP = 16  # Abstand der Stützpunkte der Wellenlinien in Pixeln

    def __init__(self):
        self.time = 0.0
        self.colors = cfg.WATER_COLORS
        self.surface_color = cfg.WATER_SURFACE_LINE
        self.wave_scale = 1.0
        self.flow = 1.0
        self.sparkle_layer = pygame.Surface((W, H - cfg.WATER_LEVEL + 20), pygame.SRCALPHA)
        # Glitzerpunkte: (Start-x, Tiefe, Phase, Blinkgeschwindigkeit, Länge)
        self.sparkles = [
            (random.uniform(0, W), random.uniform(8, 270), random.uniform(0, math.tau),
             random.uniform(0.8, 2.0), random.uniform(6, 18))
            for _ in range(45)
        ]

    def set_style(self, location):
        """Farben und Wellenverhalten des Ortes übernehmen."""
        self.colors = location["water"]
        self.surface_color = location["surface"]
        self.wave_scale = location["wave_scale"]
        self.flow = location["flow"]

    def update(self, dt):
        self.time += dt

    def wave_y(self, x, base, amp, wavelength, speed):
        """Höhe einer Welle an Stelle x (zwei Sinuswellen überlagert)."""
        k = math.tau / wavelength
        amp *= self.wave_scale
        # Bei Strömung laufen die Wellen schneller
        t = self.time * (1 + (self.flow - 1) * 0.35)
        return (base
                + amp * math.sin(x * k + t * speed)
                + amp * 0.35 * math.sin(x * k * 2.3 - t * speed * 1.4))

    def surface_y(self, x):
        """Höhe der Wasseroberfläche an Stelle x (z. B. für den Schwimmer)."""
        _, amp, wavelength, speed = self.LAYERS[0]
        return self.wave_y(x, cfg.WATER_LEVEL, amp, wavelength, speed)

    def _layer_points(self, offset, amp, wavelength, speed):
        base = cfg.WATER_LEVEL + offset
        points = [(0, H)]
        for x in range(0, W + self.STEP, self.STEP):
            points.append((x, self.wave_y(x, base, amp, wavelength, speed)))
        points.append((W, H))
        return points

    def draw(self, surface):
        top_points = None
        for (offset, amp, wavelength, speed), color in zip(self.LAYERS, self.colors):
            points = self._layer_points(offset, amp, wavelength, speed)
            pygame.draw.polygon(surface, color, points)
            if top_points is None:
                top_points = points[1:-1]

        # Heller Rand an der Oberfläche
        pygame.draw.lines(surface, self.surface_color, False, top_points, 2)
        self._draw_sparkles(surface)

    def _draw_sparkles(self, surface):
        """Kurze, aufblinkende Lichtstreifen, die über das Wasser ziehen (im Fluss schneller)."""
        layer = self.sparkle_layer
        layer.fill((0, 0, 0, 0))
        for x0, depth, phase, rate, length in self.sparkles:
            brightness = math.sin(self.time * rate + phase)
            if brightness <= 0:
                continue
            # Weiter unten (näher am Betrachter) ziehen sie etwas schneller
            x = (x0 + self.time * (6 + depth * 0.05) * self.flow ** 2) % W
            alpha = int(brightness * 150)
            y = depth + 20
            pygame.draw.line(layer, (*cfg.WATER_SPARKLE, alpha), (x, y), (x + length, y), 2)
        surface.blit(layer, (0, cfg.WATER_LEVEL - 20))


# =============================================================================
# Steg
# =============================================================================

class Pier:
    """Holzsteg vom linken Bildrand ins Wasser."""

    POST_XS = [34, 136, 238, 340]

    def __init__(self):
        self.deck = pygame.Rect(0, cfg.PIER_TOP, cfg.PIER_LENGTH, cfg.PIER_THICKNESS)

    def draw_posts(self, surface):
        """Pfähle – werden VOR dem Wasser gezeichnet, damit sie eintauchen."""
        for x in self.POST_XS:
            post = pygame.Rect(x - 8, self.deck.bottom - 2, 16, H - self.deck.bottom)
            pygame.draw.rect(surface, cfg.WOOD_POST, post)
            pygame.draw.rect(surface, cfg.WOOD_DARK, (post.right - 5, post.top, 5, post.height))

    def draw_deck(self, surface):
        """Planken, Pfosten am Stegende und etwas Deko."""
        deck = self.deck
        # Schatten unter den Planken
        pygame.draw.rect(surface, cfg.WOOD_DARK, deck.move(0, 4))
        pygame.draw.rect(surface, cfg.WOOD, deck)
        pygame.draw.line(surface, cfg.WOOD_LIGHT, deck.topleft, (deck.right - 1, deck.top), 3)
        # Fugen zwischen den einzelnen Brettern
        for x in range(40, deck.right, 42):
            pygame.draw.line(surface, cfg.WOOD_DARK, (x, deck.top + 3), (x, deck.bottom), 2)

        # Kurzer Poller am Stegende
        bollard = pygame.Rect(deck.right - 22, deck.top - 26, 14, 26)
        pygame.draw.rect(surface, cfg.WOOD_POST, bollard, border_radius=3)
        pygame.draw.rect(surface, cfg.WOOD_LIGHT, (bollard.x, bollard.y, bollard.w, 4), border_radius=2)

        self._draw_bucket(surface, 130, deck.top)
        self._draw_tackle_box(surface, 198, deck.top)

    @staticmethod
    def _draw_bucket(surface, x, ground):
        """Kleiner Eimer (später vielleicht für die Fänge)."""
        body = [(x - 16, ground - 30), (x + 16, ground - 30), (x + 12, ground), (x - 12, ground)]
        pygame.draw.polygon(surface, (120, 140, 160), body)
        pygame.draw.polygon(surface, (90, 106, 124), body, 2)
        pygame.draw.rect(surface, (150, 170, 188), (x - 17, ground - 32, 34, 5), border_radius=2)
        pygame.draw.arc(surface, (70, 80, 92), (x - 15, ground - 46, 30, 30), 0, math.pi, 2)

    @staticmethod
    def _draw_tackle_box(surface, x, ground):
        """Angelkiste mit Griff."""
        box = pygame.Rect(x - 20, ground - 18, 40, 18)
        pygame.draw.rect(surface, (180, 70, 60), box, border_radius=3)
        pygame.draw.rect(surface, (140, 50, 44), (box.x, box.y, box.w, 6), border_radius=3)
        pygame.draw.rect(surface, (60, 60, 60), (x - 7, ground - 23, 14, 5), 2)


# =============================================================================
# Spielfigur
# =============================================================================

class Player:
    """Der Angler auf dem Steg, mit Rute und herabhängender Schnur."""

    def __init__(self, x, feet_y):
        self.x = x
        self.feet_y = feet_y
        self.time = 0.0
        self.rod_angle = cfg.ROD_REST_ANGLE  # Grad über der Horizontalen
        # Kurze herabhängende Schnur zeigen? (aus, sobald ausgeworfen ist)
        self.show_hanging_line = True
        self.rod_color = cfg.ROD_COLOR  # ändert sich mit der ausgerüsteten Rute
        self.rod_skin = None            # Skin der Rute (None = einfarbig in rod_color)

    def update(self, dt):
        self.time += dt

    @property
    def bob(self):
        """Leichtes Auf und Ab des Oberkörpers (Atmen)."""
        return math.sin(self.time * 2.0) * 1.5

    @property
    def hand_pos(self):
        return self.x + 24, self.feet_y - 62 + self.bob

    def _rod_direction(self):
        # Die Rute wippt minimal im Wind
        angle = math.radians(self.rod_angle + math.sin(self.time * 1.3) * 1.2)
        return math.cos(angle), -math.sin(angle)

    @property
    def rod_tip(self):
        """Position der Rutenspitze (dort beginnt die Schnur)."""
        hx, hy = self.hand_pos
        dx, dy = self._rod_direction()
        return hx + dx * cfg.ROD_LENGTH, hy + dy * cfg.ROD_LENGTH

    def draw(self, surface):
        x, y, bob = self.x, self.feet_y, self.bob

        # Stiefel und Beine
        pygame.draw.rect(surface, cfg.BOOTS, (x - 15, y - 10, 14, 10), border_radius=3)
        pygame.draw.rect(surface, cfg.BOOTS, (x + 1, y - 10, 16, 10), border_radius=3)
        pygame.draw.rect(surface, cfg.PANTS, (x - 13, y - 48, 11, 40))
        pygame.draw.rect(surface, cfg.PANTS, (x + 2, y - 48, 11, 40))

        # Oberkörper: Hemd mit Weste darüber
        torso = pygame.Rect(x - 17, y - 94 + bob, 34, 50)
        pygame.draw.rect(surface, cfg.SHIRT, torso, border_radius=9)
        vest = torso.inflate(-6, -4).move(0, 2)
        pygame.draw.rect(surface, cfg.VEST, vest, border_radius=7)
        pygame.draw.rect(surface, cfg.VEST_DARK, (vest.x + 4, vest.y + 14, 9, 8), border_radius=2)

        # Angelrute (hinter der Hand), Rollen-Griff etwas unterhalb der Hand
        hx, hy = self.hand_pos
        dx, dy = self._rod_direction()
        butt = (hx - dx * 34, hy - dy * 34)
        mid = (hx + dx * cfg.ROD_LENGTH * 0.45, hy + dy * cfg.ROD_LENGTH * 0.45)
        tip = self.rod_tip
        if self.rod_skin is None:
            pygame.draw.line(surface, self.rod_color, butt, mid, 5)
            pygame.draw.line(surface, self.rod_color, mid, tip, 3)
        else:
            draw_rod(surface, butt, mid, 5, self.rod_skin, self.time)
            draw_rod(surface, mid, tip, 3, self.rod_skin, self.time)
        pygame.draw.circle(surface, cfg.REEL_COLOR, (hx - dx * 14 + 4, hy - dy * 14 + 6), 6)

        # Herabhängende Schnur mit kleinem Gewicht und Haken, schwingt leicht
        if self.show_hanging_line:
            sway = math.sin(self.time * 1.7) * 4
            line_end = (tip[0] + sway, tip[1] + 46)
            pygame.draw.line(surface, cfg.LINE_COLOR, tip, line_end, 1)
            pygame.draw.circle(surface, (90, 90, 96), line_end, 3)
            pygame.draw.arc(surface, (150, 150, 156),
                            (line_end[0] - 5, line_end[1] + 1, 9, 10), math.pi, math.tau, 2)

        # Arm von der Schulter zur Hand
        shoulder = (x + 8, y - 86 + bob)
        pygame.draw.line(surface, cfg.SHIRT, shoulder, (hx, hy), 8)
        pygame.draw.circle(surface, cfg.SKIN, (hx, hy), 5)

        # Kopf mit Auge
        head = (x + 1, y - 106 + bob)
        pygame.draw.circle(surface, cfg.SKIN, head, 13)
        pygame.draw.circle(surface, (40, 40, 40), (head[0] + 7, head[1] - 1), 2)

        # Anglerhut: Krempe und Krone mit Band
        pygame.draw.ellipse(surface, cfg.HAT, (x - 20, y - 122 + bob, 44, 9))
        crown = pygame.Rect(x - 11, y - 134 + bob, 24, 15)
        pygame.draw.rect(surface, cfg.HAT, crown, border_top_left_radius=8, border_top_right_radius=8)
        pygame.draw.rect(surface, cfg.HAT_BAND, (crown.x, crown.bottom - 5, crown.w, 4))


# =============================================================================
# Gesamte Szene
# =============================================================================

def _scale(color, factor_color):
    """Farbe mit einer Lichtfarbe multiplizieren (wie BLEND_RGB_MULT)."""
    return tuple(int(c * f / 255) for c, f in zip(color, factor_color))


class Scene:
    """Fasst alle Teile der Szene zusammen und zeichnet sie in der richtigen Reihenfolge."""

    STORM_SKY = (112, 120, 134)
    FOG_SKY = (205, 210, 215)

    def __init__(self, location_name=cfg.START_LOCATION, time=None):
        self.clock = DayClock() if time is None else DayClock(time)
        self.weather = Weather()
        self.sky = Sky()
        self.clouds = [Cloud() for _ in range(6)]
        self.water = Water()
        self.pier = Pier()
        self.player = Player(cfg.PLAYER_X, cfg.PIER_TOP)
        self.stall = MarketStall()   # Schwarzmarkt-Hütte am Horizont (anklickbar)
        self.campfire = Campfire()   # Lagerfeuer vorne auf dem Steg (anklickbar)
        self.visitor = None          # Herausforderer auf dem Steg (challenger.ChallengerVisit) oder None
        self.layer = pygame.Surface((W, H), pygame.SRCALPHA)  # Welt-Ebene (wird beleuchtet)
        self.tint = pygame.Surface((W, H))                     # einfarbige Fläche mit der Lichtfarbe
        self.set_location(location_name)

    def set_location(self, name):
        """Wechselt zu einem anderen Ort: neue Landschaft und Wasserfarben."""
        self.location = LOCATION_BY_NAME[name]
        self.landscape = Landscape(self.location)
        self.water.set_style(self.location)

    def update(self, dt):
        self.clock.update(dt)
        self.sky.update(dt)
        for cloud in self.clouds:
            cloud.update(dt)
        self.landscape.update(dt)
        self.water.update(dt)
        self.weather.update(dt, self.water)
        self.player.update(dt)
        self.stall.update(dt)
        self.campfire.update(dt)
        if self.visitor is not None:
            self.visitor.update(dt)

    def colors(self):
        """Himmel oben, Himmel unten und Licht – aus Tageszeit, Ort und Wetter gemischt."""
        top, bottom, light = self.clock.colors()
        # Tagsüber bekommt der Himmel die Farben des Ortes
        daylight = 1.0 - self.clock.darkness
        loc_top, loc_bottom = self.location["sky"]
        top = lerp_color(top, loc_top, 0.5 * daylight)
        bottom = lerp_color(bottom, loc_bottom, 0.5 * daylight)

        rain, fog = self.weather.rain, self.weather.fog
        if rain > 0:
            # Grauer Himmel und etwas trüberes Licht
            storm = _scale(self.STORM_SKY, light)
            top = lerp_color(top, storm, 0.65 * rain)
            bottom = lerp_color(bottom, storm, 0.55 * rain)
            light = lerp_color(light, _scale(light, (190, 195, 205)), rain)
        if fog > 0:
            mist = _scale(self.FOG_SKY, light)
            top = lerp_color(top, mist, 0.35 * fog)
            bottom = lerp_color(bottom, mist, 0.7 * fog)
        return top, bottom, light

    def draw(self, surface, draw_extra=None):
        """
        Zeichnet die Szene. `draw_extra(layer)` kann zusätzliche Dinge auf die
        Welt-Ebene zeichnen, die mitbeleuchtet werden sollen (Schnur, Schwimmer, ...).
        """
        top, bottom, light = self.colors()
        cover = max(self.weather.rain, self.weather.fog)
        self.sky.draw(surface, top, bottom, self.clock.hour, self.clock.darkness, cover)

        # Welt-Ebene: hinten nach vorne
        layer = self.layer
        layer.fill((0, 0, 0, 0))
        cloud_visibility = 1.0 - 0.7 * self.clock.darkness  # nachts kaum sichtbar
        for cloud in self.clouds:
            cloud.draw(layer, cloud_visibility)
        self.landscape.draw_back(layer)
        self.stall.draw(layer)
        self.pier.draw_posts(layer)
        self.water.draw(layer)
        self.landscape.draw_front(layer, self.water)
        self.pier.draw_deck(layer)
        self.campfire.draw(layer)
        if self.visitor is not None:
            self.visitor.draw(layer)
        self.player.draw(layer)
        if draw_extra is not None:
            draw_extra(layer)
        self.weather.draw(layer)

        # Beleuchtung: alle Farben mit dem Licht der Tageszeit multiplizieren
        # (Ein Blit mit BLEND_RGB_MULT ist um ein Vielfaches schneller als fill() mit demselben Flag.)
        if light != (255, 255, 255):
            self.tint.fill(light)
            layer.blit(self.tint, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        surface.blit(layer, (0, 0))
        # Laternenlicht und Hervorhebung der Schwarzmarkt-Hütte leuchten unabhängig von der Tageszeit
        self.stall.draw_overlay(surface, self.clock.darkness)
        self.campfire.draw_overlay(surface, self.clock.darkness)
        if self.visitor is not None:
            self.visitor.draw_overlay(surface)
