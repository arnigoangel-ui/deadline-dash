"""
src/powerups.py - Everything about power-ups.

  PowerUp          - the item lying on the road (a WorldObject, like a coin).
  Effects          - the timers of every effect that is active right now
                     (shield, magnet, Dean's List and Caffeine Rush).
  draw_shield, draw_rush_aura, draw_byte
                   - functions that draw the effects around Dash.

Effects has NO drawing and NO pygame code inside: it only counts frames.
That keeps it simple, and easy to test.
"""

import math  # sin() makes smooth pulsing and bouncing

import pygame  # the game library (only the drawing functions and PowerUp need it)

import settings  # our constants
from src.animation import Animation  # the flipbook class
from src.utils import load_frames  # picture loading helper
from src.world import WorldObject  # the parent class that scrolls left


class PowerUp(WorldObject):
    """A glowing item on the road. Touch it to start its effect."""

    def __init__(self, x, y, kind):
        """x, y = the CENTER of the item. kind = "shield", "magnet" or "deans"."""
        info = settings.POWERUPS[kind]  # name, label and color of this power-up
        self.animation = Animation(  # 2 frames of 32x32 (a pulsing glow), each shown for 12 game frames
            load_frames(f"items/powerup_{kind}.png", 32, (32, 32), info["color"]), 12
        )
        super().__init__(x - 16, y - 16, self.animation.image)  # WorldObject wants the top-left corner
        self.kind = kind  # Game reads this to know WHICH effect to start

    def update(self, speed):
        """Scroll with the world and keep pulsing."""
        self.scroll(speed)  # move left (from the parent class)
        self.animation.update()  # next flipbook page when it is time
        self.image = self.animation.image  # show the current frame

    @property
    def hitbox(self):
        """A generous pickup area, a little bigger than the picture."""
        return self.rect.inflate(8, 8)  # 4 px more on every side


class Effects:
    """The timers of all effects. Every number is 'frames left' (0 = off)."""

    def __init__(self, level):
        """level = one dictionary from settings.LEVELS."""
        self.shield = settings.SHIELD_TIME if level["start_shield"] else 0  # Prelims starts with a shield
        self.magnet = 0  # Study Buddy
        self.deans = 0  # Dean's List
        self.rush = 0  # Caffeine Rush
        self.grace = 0  # short protection right after a shield breaks

    # ------------------------------------------------------------ starting effects
    def activate(self, kind):
        """Start (or restart) a power-up. Picking the same one again refills its timer."""
        if kind == "shield":  # Extension Request
            self.shield = settings.SHIELD_TIME
        elif kind == "magnet":  # Study Buddy
            self.magnet = settings.MAGNET_TIME
        elif kind == "deans":  # Dean's List
            self.deans = settings.DEANS_TIME

    def start_rush(self):
        """The energy meter is full: start Caffeine Rush."""
        self.rush = settings.RUSH_TIME

    def break_shield(self):
        """An obstacle hit the shield: the shield pops and Dash is safe for a moment."""
        self.shield = 0  # the shield is gone
        self.grace = settings.SHIELD_GRACE  # a short moment where nothing can hurt Dash

    # ------------------------------------------------------------ every frame
    def update(self):
        """Count every timer down by one frame. Returns the names of effects that just ran out."""
        ended = []  # effects that ended on this frame
        for name in ("shield", "magnet", "deans", "rush"):  # check each timer
            frames_left = getattr(self, name)  # read self.shield, self.magnet, ...
            if frames_left > 0:  # it is running
                setattr(self, name, frames_left - 1)  # one frame less
                if frames_left - 1 == 0:  # it just reached zero
                    ended.append(name)  # tell Game
        if self.grace > 0:  # the little protection after a broken shield
            self.grace -= 1  # one frame less
        return ended  # e.g. ["magnet"]

    # ------------------------------------------------------------ questions Game asks
    @property
    def has_shield(self):
        """True while the shield is up."""
        return self.shield > 0

    @property
    def magnet_on(self):
        """True while Study Buddy is helping."""
        return self.magnet > 0

    @property
    def deans_on(self):
        """True while points are doubled."""
        return self.deans > 0

    @property
    def rushing(self):
        """True during Caffeine Rush."""
        return self.rush > 0

    @property
    def score_multiplier(self):
        """The extra score multiplier right now: x2 in Dean's List, otherwise x1."""
        return settings.DEANS_MULTIPLIER if self.deans_on else 1.0

    @property
    def speed_bonus(self):
        """Extra world speed right now: +3 in Caffeine Rush, otherwise 0."""
        return settings.RUSH_SPEED_BONUS if self.rushing else 0


# ----------------------------------------------------------------------------
# Drawing functions (Game.draw calls them, in this order: aura, Byte, Dash, shield)
# ----------------------------------------------------------------------------

def draw_shield(surface, rect, frames_left, time):
    """A see-through blue bubble around Dash. It blinks during its last 2 seconds."""
    if frames_left < 2 * settings.FPS and (time // 6) % 2 == 0:  # about to run out: blink off every 6 frames
        return  # skip drawing this frame
    radius = max(rect.width, rect.height) // 2 + 14  # a bit bigger than Dash
    size = radius * 2 + 6  # the picture must be a little bigger than the circle
    bubble = pygame.Surface((size, size), pygame.SRCALPHA)  # a see-through picture
    center = (size // 2, size // 2)  # the middle of it
    pygame.draw.circle(bubble, (90, 170, 255, 70), center, radius)  # the soft blue inside
    pygame.draw.circle(bubble, (160, 215, 255, 210), center, radius, 3)  # the brighter edge
    shine = pygame.Rect(0, 0, radius * 2 - 14, radius * 2 - 14)  # a rectangle that holds the shine arc
    shine.center = center  # centered in the bubble
    pygame.draw.arc(bubble, (255, 255, 255, 230), shine, 2.3, 3.0, 3)  # a white shine, top-left
    surface.blit(bubble, bubble.get_rect(center=rect.center))  # stamp it on Dash


def draw_rush_aura(surface, rect, time):
    """Caffeine Rush: a pulsing golden glow behind Dash and speed lines trailing from him."""
    pulse = 6 * math.sin(time * 0.4)  # grows and shrinks, -6 to +6 pixels
    glow = pygame.Surface((160, 170), pygame.SRCALPHA)  # a see-through picture
    for grow, alpha in ((40, 40), (26, 60), (12, 90)):  # three ellipses: big and faint -> small and strong
        ellipse = pygame.Rect(0, 0, 70 + grow + pulse, 100 + grow + pulse)  # its size
        ellipse.center = (80, 85)  # in the middle of the picture
        pygame.draw.ellipse(glow, (255, 200, 40, alpha), ellipse)  # draw it
    surface.blit(glow, glow.get_rect(center=rect.center))  # stamp it behind Dash
    for i in range(4):  # four speed lines
        length = 30 + (time * 7 + i * 13) % 40  # lengths keep changing
        y = rect.top + 8 + i * 16  # one under the other
        pygame.draw.line(surface, (255, 240, 150), (rect.left - 8, y), (rect.left - 8 - length, y), 3)  # the line


def draw_byte(surface, time):
    """Byte, the Study Buddy cat, trots on the road behind Dash while the magnet is on."""
    bounce = abs(math.sin(time * 0.25)) * 6  # little hops
    x = settings.PLAYER_X - 62  # behind Dash
    feet_y = settings.GROUND_Y - 2 - bounce  # where the paws are
    fur, ink = (235, 150, 60), settings.INK  # orange fur, dark outline
    wiggle = math.sin(time * 0.3) * 6  # the tail swings
    pygame.draw.line(surface, ink, (x - 14, feet_y - 14), (x - 26, feet_y - 28 + wiggle), 6)  # tail outline
    pygame.draw.line(surface, fur, (x - 14, feet_y - 14), (x - 26, feet_y - 28 + wiggle), 3)  # tail fur
    body = pygame.Rect(x - 16, feet_y - 24, 34, 18)  # the body
    pygame.draw.ellipse(surface, fur, body)  # fur
    pygame.draw.ellipse(surface, ink, body, 2)  # outline
    head = (x + 18, feet_y - 28)  # center of the head
    pygame.draw.polygon(surface, fur, [(head[0] - 9, head[1] - 4), (head[0] - 7, head[1] - 17), (head[0] - 1, head[1] - 8)])  # left ear
    pygame.draw.polygon(surface, fur, [(head[0] + 9, head[1] - 4), (head[0] + 7, head[1] - 17), (head[0] + 1, head[1] - 8)])  # right ear
    pygame.draw.circle(surface, fur, head, 10)  # the head
    pygame.draw.circle(surface, ink, head, 10, 2)  # head outline
    pygame.draw.circle(surface, ink, (head[0] + 3, head[1] - 2), 2)  # an eye
    step = int(math.sin(time * 0.5) * 4)  # paws move back and forth
    pygame.draw.line(surface, ink, (x - 8, feet_y - 8), (x - 8 + step, feet_y), 3)  # back paw
    pygame.draw.line(surface, ink, (x + 10, feet_y - 8), (x + 10 - step, feet_y), 3)  # front paw
