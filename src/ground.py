"""
src/ground.py - The road Dash runs on, and the gaps (holes) in it.
"""

import pygame  # the game library

import settings  # our constants
from src.world import WorldObject  # the parent class (scrolls left)


class Gap(WorldObject):
    """A hole between two rooftops. It has no picture: Ground draws it."""

    def __init__(self, x, width):
        height = settings.SCREEN_HEIGHT - settings.GROUND_Y  # from the road down to the bottom
        super().__init__(x, settings.GROUND_Y, size=(width, height))  # an empty box at road level

    @property
    def hitbox(self):
        """For a gap, the whole box counts (used in Phase 4)."""
        return self.rect  # no shrinking


class Ground:
    """Draws the scrolling ground band and cuts the gaps out of it."""

    STRIPE_GAP = 48  # distance between two road dashes

    def __init__(self):
        self.offset = 0.0  # how far the dashes have scrolled

    def update(self, speed):
        """Slide the dashes left; % wraps the number so it never grows forever."""
        self.offset = (self.offset + speed) % self.STRIPE_GAP

    def draw(self, surface, color, gaps):
        """Draw the road in the given color, then the holes on top."""
        top = settings.GROUND_Y  # y where the road starts
        height = settings.SCREEN_HEIGHT - top  # road height down to the bottom
        dark = tuple(max(0, c - 35) for c in color)  # a darker shade of the road color
        light = tuple(min(255, c + 25) for c in color)  # a lighter shade

        pygame.draw.rect(surface, color, (0, top, settings.SCREEN_WIDTH, height))  # the road
        pygame.draw.rect(surface, light, (0, top, settings.SCREEN_WIDTH, 6))  # light edge on top
        pygame.draw.line(surface, dark, (0, top + 6), (settings.SCREEN_WIDTH, top + 6), 2)  # dark line below it
        x = -self.offset  # first dash starts a little left of the window
        while x < settings.SCREEN_WIDTH:  # keep going until the right edge
            pygame.draw.rect(surface, dark, (round(x), top + 32, self.STRIPE_GAP // 2, 4))  # one road dash
            x += self.STRIPE_GAP  # next dash

        for gap in gaps:  # holes: dark pit with building walls on both sides
            pygame.draw.rect(surface, settings.PIT, gap.rect)  # the dark pit
            pygame.draw.rect(surface, dark, (gap.rect.left - 6, top, 6, height))  # left wall
            pygame.draw.rect(surface, dark, (gap.rect.right, top, 6, height))  # right wall