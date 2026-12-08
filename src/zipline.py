"""
src/zipline.py - A cable between two poles that Dash can ride.

In Phase 3 the zipline only scrolls and is drawn. In Phase 4, Dash will be
able to jump up to the handle and hold E to ride it.
"""

import pygame  # the game library

import settings  # our constants
from src.utils import draw_text  # for the hint text
from src.world import WorldObject  # the parent class

CABLE = (40, 40, 48)   # color of the cable
POLE = (90, 90, 100)   # color of the two poles
HANDLE = (250, 200, 40)  # color of the handle


class Zipline(WorldObject):
    """A sloped cable with a pole at each end."""

    def __init__(self, x, length):
        self.start_y = settings.GROUND_Y - 170  # cable height at the start
        self.end_y = settings.GROUND_Y - 100    # lower at the end, so Dash slides down
        self.length = length  # how long the cable is, in pixels
        super().__init__(x, self.start_y - 20, size=(length, settings.GROUND_Y - self.start_y + 20))
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)  # drawn by draw_extra instead

    def cable_y_at(self, x):
        """Height of the cable at screen position x, or None past its ends."""
        if not (self.rect.left <= x <= self.rect.right):  # x is outside the cable
            return None  # no cable there
        progress = (x - self.rect.left) / self.length  # 0 at the start, 1 at the end
        return self.start_y + (self.end_y - self.start_y) * progress  # slide between the two heights

    @property
    def handle_rect(self):
        """The area Dash must touch to grab the zipline (used in Phase 4)."""
        return pygame.Rect(self.rect.left - 30, self.start_y - 10, 80, 80)

    @property
    def hitbox(self):
        """Touching the handle area counts."""
        return self.handle_rect

    def draw_extra(self, surface):
        """Draw the poles, the cable, the handle and a hint."""
        left, right = self.rect.left, self.rect.right  # the two ends
        pygame.draw.rect(surface, POLE, (left - 6, self.start_y - 20, 8, settings.GROUND_Y - self.start_y + 20))  # start pole
        pygame.draw.rect(surface, POLE, (right - 2, self.end_y - 20, 8, settings.GROUND_Y - self.end_y + 20))  # end pole
        pygame.draw.line(surface, CABLE, (left, self.start_y), (right, self.end_y), 3)  # the cable
        pygame.draw.rect(surface, HANDLE, (left + 4, self.start_y, 22, 10), border_radius=3)  # the handle
        if left > settings.PLAYER_X:  # a hint while it is still ahead of Dash
            draw_text(surface, "jump + hold E", 22, settings.INK, (left + 14, self.start_y - 42), "midtop")