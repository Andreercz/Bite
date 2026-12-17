"""
Herausforderer in der Szene: läuft hinten (links) auf den Steg, bleibt neben dem Spieler
stehen und zeigt eine Sprechblase „Duel?“. Fährt man mit der Maus darüber, leuchtet er auf –
ein Klick öffnet das Duell-Fenster (das Öffnen passiert in states.py).
"""

import math

import pygame

import duel_data as dd
import settings as cfg
from ui import draw_panel, draw_text, get_font, lerp_color

ARRIVING, WAITING, DUELING, LEAVING = "arriving", "waiting", "dueling", "leaving"
RIVAL_COLOR = (255, 90, 70)
RAPTOR_COLOR = (96, 142, 72)
MEDAL_COLOR = (255, 200, 60)
COMPANION_GAP = 44        # Abstand der Begleiterinnen hinter dem Herausforderer


def draw_raptor(surface, x, ground, time=0.0, walking=False, facing=1, scale=1.0):
    """Zeichnet einen Raptor zum Reiten. Gibt die Höhe (y) des Sattels zurück."""
    s, f = scale, facing
    step = math.sin(time * 9) if walking else 0.0
    bob = abs(math.sin(time * 9)) * 3 * s if walking else math.sin(time * 1.6) * 1.5 * s
    cx, cy = x, ground - 62 * s - bob
    dark = lerp_color(RAPTOR_COLOR, (0, 0, 0), 0.3)

    def P(dx, dy):
        return cx + dx * f * s, cy + dy * s

    # Beine: hinteres (dunkler) zuerst, Knie nach vorn, Fuß mit Sichelkralle
    for phase, color in ((-1, dark), (1, RAPTOR_COLOR)):
        k = step * phase
        hip = P(-6, 8)
        knee = (hip[0] + (12 + 6 * k) * f * s, ground - 36 * s)
        ankle = (hip[0] + (-4 + 12 * k) * f * s, ground - 12 * s)
        toe = (ankle[0] + 16 * f * s, ground - 1 * s)
        pygame.draw.line(surface, color, hip, knee, max(2, int(11 * s)))
        pygame.draw.line(surface, color, knee, ankle, max(2, int(7 * s)))
        pygame.draw.line(surface, color, ankle, toe, max(2, int(5 * s)))
        pygame.draw.polygon(surface, (235, 230, 210), [(ankle[0] + 5 * f * s, ankle[1] + 4 * s),
                                                       (ankle[0] + 12 * f * s, ankle[1] - 6 * s),
                                                       (ankle[0] + 9 * f * s, ankle[1] + 5 * s)])

    # Schwanz (wippt leicht), Körper mit hellem Bauch und Streifen
    sway = math.sin(time * 3) * 4
    pygame.draw.polygon(surface, RAPTOR_COLOR, [P(-22, -12), P(-92, -20 + sway), P(-22, 10)])
    body = pygame.Rect(0, 0, 74 * s, 34 * s)
    body.center = (cx, cy)
    pygame.draw.ellipse(surface, RAPTOR_COLOR, body)
    belly = pygame.Rect(0, 0, 52 * s, 14 * s)
    belly.midbottom = (cx + 4 * f * s, body.bottom - 1 * s)
    pygame.draw.ellipse(surface, (205, 196, 140), belly)
    for dx in (-26, -14, -2):
        pygame.draw.line(surface, dark, P(dx, -15), P(dx - 5, -5), max(1, int(3 * s)))

    # Hals, Kopf mit Zähnen und Auge, kleine Arme mit Krallen
    pygame.draw.polygon(surface, RAPTOR_COLOR, [P(18, -12), P(36, -38), P(48, -32), P(32, 6)])
    head = pygame.Rect(0, 0, 36 * s, 17 * s)
    head.center = P(48, -38)
    pygame.draw.ellipse(surface, RAPTOR_COLOR, head)
    pygame.draw.line(surface, dark, P(42, -33), P(64, -35), max(1, int(2 * s)))
    for dx in (48, 54, 60):
        pygame.draw.polygon(surface, (250, 250, 240), [P(dx, -35), P(dx + 3, -35), P(dx + 1.5, -31)])
    pygame.draw.circle(surface, (250, 210, 60), P(50, -42), max(2, int(3 * s)))
    pygame.draw.circle(surface, (20, 20, 20), P(51, -42), max(1, int(1.5 * s)))
    pygame.draw.line(surface, dark, P(26, 2), P(36, 12), max(2, int(4 * s)))
    pygame.draw.line(surface, (235, 230, 210), P(36, 12), P(40, 9), max(1, int(2 * s)))

    # Sattel
    saddle = pygame.Rect(0, 0, 30 * s, 9 * s)
    saddle.midbottom = (cx, body.top + 5 * s)
    pygame.draw.rect(surface, (110, 60, 30), saddle, border_radius=int(4 * s))
    pygame.draw.line(surface, (80, 44, 22), (cx, saddle.bottom), (cx, body.centery + 6 * s), max(1, int(3 * s)))
    return saddle.top + 4 * s


def draw_medal(surface, center, earned=True, radius=18):
    """Champion-Orden: Band oben, goldene Münze mit Stern (nicht verdient = grau)."""
    x, y = center
    band = (200, 50, 50) if earned else (70, 76, 86)
    gold = MEDAL_COLOR if earned else (90, 96, 106)
    pygame.draw.polygon(surface, band, [(x - radius * 0.8, y - radius * 2.1), (x - radius * 0.1, y - radius * 2.1),
                                        (x + radius * 0.35, y - radius * 0.6), (x - radius * 0.35, y - radius * 0.6)])
    pygame.draw.polygon(surface, lerp_color(band, (0, 0, 0), 0.25),
                        [(x + radius * 0.1, y - radius * 2.1), (x + radius * 0.8, y - radius * 2.1),
                         (x + radius * 0.35, y - radius * 0.6), (x - radius * 0.35, y - radius * 0.6)])
    pygame.draw.circle(surface, lerp_color(gold, (0, 0, 0), 0.35), (x, y + 2), radius)
    pygame.draw.circle(surface, gold, (x, y), radius)
    pygame.draw.circle(surface, lerp_color(gold, (255, 255, 255), 0.4), (x, y), radius, 2)
    star = []
    for i in range(10):
        r = radius * (0.62 if i % 2 == 0 else 0.27)
        angle = -math.pi / 2 + i * math.pi / 5
        star.append((x + math.cos(angle) * r, y + math.sin(angle) * r))
    pygame.draw.polygon(surface, lerp_color(gold, (120, 70, 0), 0.5), star)


def draw_person(surface, x, feet_y, look, time=0.0, walking=False, facing=1, scale=1.0, rod=False):
    """
    Zeichnet eine Figur wie den Spieler, aber mit eigenen Farben, Haaren oder Hut.
    `look` ist ein Herausforderer aus duel_data, `scale` vergrößert alles (z. B. im Duell-Fenster).
    """
    h = look["height"] * scale        # Körpergröße (senkrecht)
    s = scale                         # Breite
    shoes = look.get("shoes", (50, 36, 28))
    swing = math.sin(time * 10) * 7 * s if walking else 0
    bob = abs(math.sin(time * 10)) * 2 * s if walking else math.sin(time * 2.0) * 1.2 * s

    mounted = look.get("mount") == "raptor"
    if mounted:
        # Reiter: die Hüfte sitzt im Sattel, der Raptor übernimmt das Laufen
        base = draw_raptor(surface, x, feet_y, time, walking, facing, scale) + 46 * h
        swing = bob = 0
    else:
        base = feet_y

    def Y(v):
        return base - v * h

    if mounted:
        # Sitzend: Oberschenkel nach vorn, Unterschenkel hängt an der Flanke herunter
        for offset in (-3, 3):
            hip = (x + offset * s * 0.6, Y(46))
            knee = (x + 15 * facing * s + offset * s * 0.3, Y(42))
            foot = (knee[0] - 2 * facing * s, Y(12))
            pygame.draw.line(surface, look["pants"], hip, knee, int(10 * s))
            pygame.draw.line(surface, look["pants"], knee, foot, int(10 * s))
            pygame.draw.rect(surface, shoes, (foot[0] - 7 * s + 3 * facing * s, foot[1] - 2 * h, 14 * s, 8 * h),
                             border_radius=3)
    else:
        # Beine mit Schuhen
        for offset, phase in ((-7, 1), (7, -1)):
            foot_x = x + offset * s + swing * phase
            pygame.draw.line(surface, look["pants"], (x + offset * s * 0.6, Y(46)), (foot_x, Y(6)), int(10 * s))
            pygame.draw.rect(surface, shoes, (foot_x - 7 * s + 3 * facing * s, Y(8), 14 * s, 8 * h),
                             border_radius=3)

    # Oberkörper
    torso = pygame.Rect(0, 0, 32 * s, 50 * h)
    torso.midbottom = (x, Y(42) - bob)
    pygame.draw.rect(surface, look["shirt"], torso, border_radius=int(9 * s))
    if look.get("bikini"):
        top = pygame.Rect(0, 0, torso.width * 0.9, 9 * h)
        top.midtop = (torso.centerx, torso.y + 9 * h)
        pygame.draw.rect(surface, look["bikini"], top, border_radius=int(4 * s))
        bottom = pygame.Rect(0, 0, torso.width, 11 * h)
        bottom.midbottom = (torso.centerx, torso.bottom + 2 * h)
        pygame.draw.rect(surface, look["bikini"], bottom, border_radius=int(4 * s))
    else:
        dark = lerp_color(look["shirt"], (0, 0, 0), 0.25)
        pygame.draw.line(surface, dark, (torso.centerx, torso.y + 6 * s), (torso.centerx, torso.bottom - 4), 2)

    # Arme (schwingen beim Gehen); im Duell hält er eine Rute
    shoulder = (x + 6 * facing * s, torso.y + 8 * h)
    if rod:
        hand = (x + 22 * facing * s, torso.y + 26 * h)
        tip = (hand[0] + 95 * facing * s, hand[1] - 105 * s)
        pygame.draw.line(surface, (70, 50, 40), (hand[0] - 22 * facing * s, hand[1] + 22 * s), tip, max(2, int(3 * s)))
    elif look.get("rod_shoulder"):
        # Angel lässig auf der Schulter: Griff vorne in der Hand, Spitze hinten oben
        hand = (x + 14 * facing * s, torso.y + 16 * h)
        tip = (x - 75 * facing * s, torso.y - 50 * s)
        pygame.draw.line(surface, (70, 50, 40), (hand[0] + 6 * facing * s, hand[1] + 6 * s), tip, max(2, int(3 * s)))
        pygame.draw.circle(surface, (150, 150, 160), (hand[0] - 4 * facing * s, hand[1] - 2 * s), 4 * s)
    else:
        hand = (x + (6 - swing * 0.8) * facing * s, torso.y + 40 * h)
    pygame.draw.line(surface, look["shirt"], shoulder, hand, int(8 * s))
    pygame.draw.circle(surface, look["skin"], hand, 5 * s)

    # Kopf
    head = (x + 1 * facing * s, torso.y - 12 * h)
    radius = 13 * s
    pygame.draw.circle(surface, look["skin"], head, radius)
    if look["hat"]:
        # Haare schauen nur hinten unter dem Hut hervor
        back_x = head[0] - radius * 1.0 if facing > 0 else head[0] + radius * 0.45
        pygame.draw.rect(surface, look["hair"], (back_x, head[1] - radius * 0.55, radius * 0.55, radius * 0.95),
                         border_radius=int(3 * s))
        pygame.draw.ellipse(surface, look["hat"], (head[0] - radius * 1.5, head[1] - radius * 1.25, radius * 3, radius * 0.7))
        crown = pygame.Rect(0, 0, radius * 1.8, radius * 1.1)
        crown.midbottom = (head[0], head[1] - radius * 0.85)
        pygame.draw.rect(surface, look["hat"], crown, border_top_left_radius=int(7 * s), border_top_right_radius=int(7 * s))
    else:
        # Haare: Kappe oben, etwas länger am Hinterkopf, kleine Strähne vorne – das Gesicht bleibt frei
        hair = look["hair"]
        pygame.draw.circle(surface, hair, (head[0], head[1] - 2 * s), radius * 1.04,
                           draw_top_left=True, draw_top_right=True)
        back_x = head[0] - radius * 1.04 if facing > 0 else head[0] + radius * 0.14
        length = 2.7 if look.get("long_hair") else 1.25    # lange Haare reichen bis über die Schultern
        pygame.draw.ellipse(surface, hair, (back_x, head[1] - radius * 0.5, radius * 0.9, radius * length))
        fringe = [(head[0] + radius * 0.1 * facing, head[1] - radius * 0.9),
                  (head[0] + radius * 1.0 * facing, head[1] - radius * 0.45),
                  (head[0] + radius * 0.35 * facing, head[1] - radius * 0.3)]
        pygame.draw.polygon(surface, hair, fringe)
    pygame.draw.circle(surface, look.get("eyes", (40, 40, 40)), (head[0] + 7 * facing * s, head[1] + 1 * s),
                       max(1, int(2 * s)))


class ChallengerVisit:
    """Ein Herausforderer, der gerade am Steg ist."""

    START_X = -40
    STAND_X = 228
    SPEED = 85

    def __init__(self, challenger, state=ARRIVING):
        self.challenger = challenger
        self.state = state
        mounted = "mount" in challenger
        self.stand_x = self.STAND_X - (38 if mounted else 0)     # der Raptor braucht vorne Platz
        self.trail = 100 if mounted or challenger.get("companions") else 0   # ragt so weit hinter ihm heraus
        self.lift = 74 - 46 * challenger["height"] if mounted else 0      # so viel höher sitzt der Reiter
        self.x = self.stand_x if state == DUELING else self.START_X - self.trail
        self.feet_y = cfg.PIER_TOP
        self.time = 0.0
        self.wait = 0.0            # wie lange er schon auf eine Antwort wartet
        self.hovered = False
        self.highlight = 0.0

    @property
    def rival(self):
        return self.challenger.get("rival", False)

    @property
    def clickable(self):
        return self.state == WAITING

    @property
    def gone(self):
        return self.state == LEAVING and self.x < self.START_X - self.trail

    @property
    def rect(self):
        # Figur plus Sprechblase links daneben (nach oben nicht weiter als der Kopf, dort liegt das HUD)
        height = int(140 * self.challenger["height"] + self.lift)
        width = 168 if "mount" in self.challenger else 122
        return pygame.Rect(int(self.x) - 98, self.feet_y - height, width, height + 4)

    def leave(self):
        self.state = LEAVING
        self.hovered = False

    def update(self, dt):
        self.time += dt
        target = 1.0 if self.hovered else 0.0
        self.highlight += (target - self.highlight) * min(1.0, dt * 10)
        if self.state == ARRIVING:
            self.x = min(self.stand_x, self.x + self.SPEED * dt)
            if self.x >= self.stand_x:
                self.state = WAITING
        elif self.state == WAITING:
            self.wait += dt
        elif self.state == LEAVING:
            self.x -= self.SPEED * 1.2 * dt

    # --- auf der Welt-Ebene ------------------------------------------------------------

    def draw(self, surface):
        walking = self.state in (ARRIVING, LEAVING)
        facing = -1 if self.state == LEAVING else 1
        companions = self.challenger.get("companions", [])
        for i in reversed(range(len(companions))):   # die hinterste zuerst
            draw_person(surface, self.x - (i + 1) * COMPANION_GAP * facing, self.feet_y, companions[i],
                        self.time + 0.3 * (i + 1), walking, facing)
        draw_person(surface, self.x, self.feet_y, self.challenger, self.time, walking, facing,
                    rod=self.state == DUELING)

    # --- über der Beleuchtung --------------------------------------------------------------

    def draw_overlay(self, surface):
        if self.state != WAITING:
            return
        # Sprechblase links neben dem Kopf (darüber liegt das HUD), wippt leicht
        head_y = self.feet_y - 120 * self.challenger["height"] - self.lift
        if self.challenger.get("companions"):
            head_y -= 22     # über den Köpfen der Begleiterinnen
        bubble = pygame.Rect(0, 0, 74, 32)
        bubble.midright = (self.x - 20, head_y - 6 + math.sin(self.time * 3) * 3)
        color = RIVAL_COLOR if self.rival else (255, 255, 255)
        pygame.draw.rect(surface, (20, 30, 44), bubble.move(0, 2), border_radius=12)
        pygame.draw.rect(surface, (250, 250, 250), bubble, border_radius=12)
        pygame.draw.rect(surface, color if self.rival else (60, 80, 100), bubble, 2, border_radius=12)
        pygame.draw.polygon(surface, (250, 250, 250), [(bubble.right - 1, bubble.centery - 6),
                                                       (bubble.right - 1, bubble.centery + 6),
                                                       (bubble.right + 10, bubble.centery + 8)])
        draw_text(surface, "Duel?", 17, RIVAL_COLOR if self.rival else (30, 44, 60), bubble.center, bold=True,
                  shadow=False)

        if self.highlight > 0.02:
            box = self.rect.inflate(12, 8)
            outline = pygame.Surface(box.size, pygame.SRCALPHA)
            glow = RIVAL_COLOR if self.rival else (255, 220, 120)
            pygame.draw.rect(outline, (*glow, int(170 * self.highlight)), outline.get_rect(), 3, border_radius=12)
            surface.blit(outline, box)
            name = self.challenger["name"] + ("  (CHAMPION)" if self.rival else "")
            label = pygame.Rect(0, 0, max(190, get_font(18, bold=True).size(name)[0] + 30), 46)
            label.midtop = (self.x, self.feet_y + 26)
            label.left = max(8, label.left)
            draw_panel(surface, label, alpha=int(230 * self.highlight), radius=10,
                       border=RIVAL_COLOR if self.rival else cfg.BUTTON_BORDER)
            draw_text(surface, name, 18, RIVAL_COLOR if self.rival else cfg.TEXT_COLOR, (label.centerx, label.y + 15),
                      bold=True)
            draw_text(surface, "Click to duel", 13, (200, 214, 226), (label.centerx, label.y + 33))


def visitor_for_duel(duel):
    """Herausforderer, der schon im Duell steht (z. B. nach dem Laden eines Spielstands)."""
    return ChallengerVisit(dd.CHALLENGER_BY_ID[duel["challenger"]], DUELING)
