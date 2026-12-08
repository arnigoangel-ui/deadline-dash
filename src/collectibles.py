"""
src/collectibles.py - Things Dash picks up: coins and energy drinks.

Both are WorldObjects, so they scroll left with the world (inheritance again).
When Dash touches one, Game removes it and gives the reward.
"""

import pygame  # for Vector2 (a point that can move smoothly)

import settings  # our constants
from src.animation import Animation  # the flipbook class
from src.utils import load_frames, load_image  # picture loading helpers
from src.world import WorldObject  # the parent class that scrolls left


class Coin(WorldObject):
    """A spinning coin worth COIN_POINTS."""

    def __init__(self, x, y):
        """x, y = the CENTER of the coin."""
        self.animation = Animation(  # 6 frames of 24x24, each shown for 6 game frames
            load_frames("items/coin.png", 24, (24, 24), (250, 200, 40)), 6
        )
        super().__init__(x - 12, y - 12, self.animation.image)  # WorldObject wants the top-left corner
        self.kind = "coin"  # lets Game know what this is
        self.pulled = False  # becomes True when the Study Buddy magnet grabs this coin
        self.target = (0, 0)  # where a pulled coin flies to (Dash's center)
        self.pos = pygame.math.Vector2(self.rect.center)  # exact position (decimals allowed)

    def pull_to(self, target):
        """The magnet grabs this coin: from now on it flies toward target."""
        if not self.pulled:  # first time only
            self.pulled = True  # the coin leaves the world's scrolling
            self.pos = pygame.math.Vector2(self.rect.center)  # start from where it is now
        self.target = target  # Dash moves, so Game gives the newest target every frame

    def update(self, speed):
        """Scroll with the world (or fly to Dash) and keep spinning."""
        if self.pulled:  # the magnet has it
            self.fly()  # fly toward Dash
        else:  # a normal coin
            self.scroll(speed)  # move left (from the parent class)
        self.animation.update()  # next flipbook page when it is time
        self.image = self.animation.image  # show the current frame

    def fly(self):
        """Move MAGNET_PULL pixels straight toward the target (or land on it)."""
        step = pygame.math.Vector2(self.target) - self.pos  # arrow from the coin to Dash
        if step.length() > settings.MAGNET_PULL:  # still far away
            step.scale_to_length(settings.MAGNET_PULL)  # make the arrow exactly one step long
        self.pos += step  # move along the arrow
        self.rect.center = (round(self.pos.x), round(self.pos.y))  # copy the position to the picture's box

    @property
    def hitbox(self):
        """Coins are easy to grab: the pickup area is a little BIGGER than the picture."""
        return self.rect.inflate(8, 8)  # 4 px more on every side


class EnergyDrink(WorldObject):
    """A can that gives DRINK_ENERGY energy."""

    def __init__(self, x, y):
        """x, y = the CENTER of the can."""
        image = load_image("items/energy_drink.png", (20, 32), (40, 170, 230))  # one still picture
        super().__init__(x - image.get_width() // 2, y - image.get_height() // 2, image)  # top-left corner
        self.kind = "drink"  # lets Game know what this is

    @property
    def hitbox(self):
        """Also a generous pickup area."""
        return self.rect.inflate(8, 8)  # 4 px more on every side
