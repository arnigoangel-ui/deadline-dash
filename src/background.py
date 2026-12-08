"""
src/background.py - The city behind Dash, drawn in layers (parallax).

Far buildings move slowly and near buildings move faster. Because things
far away seem to move slower in real life, this makes the flat 2D scene
feel deep. The sky color changes with each year level, and The Deadline
(a storm cloud with a clock face) chases Dash from the left.
"""

import math  # for sin() and cos()
import random  # for making the buildings

import pygame  # the game library

import settings  # our constants
from src.utils import get_font  # for the billboard text

TILE = 1920  # the building pattern repeats every 1920 pixels


def mix(color_a, color_b, amount):
    """Blend two colors: amount 0 = color_a, 1 = color_b."""
    return tuple(round(a + (b - a) * amount) for a, b in zip(color_a, color_b))  # blend each of R, G, B


class Background:
    """The sky and two layers of buildings."""

    def __init__(self):
        rng = random.Random(42)  # fixed seed = the same city every time
        self.far = self.make_buildings(rng, 60, 130, 90, 210)   # far layer: (min_w, max_w, min_h, max_h)
        self.mid = self.make_buildings(rng, 90, 170, 120, 260)  # near layer: bigger buildings
        self.billboard_every = 3  # every 3rd near building carries a billboard
        self.far_offset = 0.0  # how far the far layer has scrolled
        self.mid_offset = 0.0  # how far the near layer has scrolled
        self.sky = settings.YEARS[0][3]  # current sky color (starts as 1st Year)
        self.year = 0  # current year index
        self.time = 0  # frames passed
        self._billboard_cache = {}  # saves billboard text pictures so we draw them faster

    @staticmethod
    def make_buildings(rng, min_w, max_w, min_h, max_h):
        """Make a list of (x, width, height) for one layer of buildings."""
        buildings, x = [], 0  # the list and the next building's x
        while x < TILE:  # until we fill one tile
            width = rng.randint(min_w, max_w)  # random width
            height = rng.randint(min_h, max_h)  # random height
            buildings.append((x, width, height))  # remember this building
            x += width + rng.randint(6, 26)  # next building, with a small space
        return buildings  # the finished list

    def update(self, speed, year):
        """Scroll the layers and fade the sky toward the current year's color."""
        self.time += 1  # one more frame
        self.year = year  # remember the year
        self.far_offset = (self.far_offset + speed * 0.2) % TILE  # far layer moves at 20% speed
        self.mid_offset = (self.mid_offset + speed * 0.5) % TILE  # near layer moves at 50% speed
        self.sky = mix(self.sky, settings.YEARS[year][3], 0.02)  # fade to the new sky

    def draw(self, surface):
        """Draw the sky, the sun or moon, and both building layers."""
        surface.fill(self.sky)  # the sky
        night = self.year == 3  # 4th Year happens at night
        if night:  # night sky
            for i in range(40):  # 40 stars
                sx = (i * 137) % settings.SCREEN_WIDTH  # a spread-out x
                sy = (i * 53) % 220  # a spread-out y
                surface.set_at((sx, sy), (240, 240, 255))  # one star pixel
            pygame.draw.circle(surface, (245, 245, 220), (800, 80), 28)  # moon
        else:  # day sky
            pygame.draw.circle(surface, (255, 240, 170), (800, 90), 36)  # sun

        far_color = mix(self.sky, (40, 50, 80), 0.35)  # far buildings: lightly tinted
        mid_color = mix(self.sky, (30, 34, 55), 0.6)  # near buildings: darker
        self.draw_layer(surface, self.far, self.far_offset, far_color, windows=False)  # far layer first
        self.draw_layer(surface, self.mid, self.mid_offset, mid_color, windows=True, night=night)  # near layer on top

    def draw_layer(self, surface, buildings, offset, color, windows, night=False):
        """Draw one row of buildings, scrolled by offset."""
        ground = settings.GROUND_Y  # buildings stand on the road line
        window_color = (255, 220, 120) if night else mix(color, (255, 255, 255), 0.25)  # lit or pale windows
        for index, (bx, width, height) in enumerate(buildings):  # each building
            for copy in (0, TILE):  # draw each building twice so the pattern repeats
                x = round(bx + copy - offset)  # its x on the screen
                if x + width < 0 or x > settings.SCREEN_WIDTH:  # not visible
                    continue  # skip it
                top = ground - height  # y of the roof
                pygame.draw.rect(surface, color, (x, top, width, height))  # the building
                if windows:  # the near layer has windows
                    for wy in range(top + 12, ground - 20, 22):  # rows of windows
                        for wx in range(x + 10, x + width - 14, 20):  # columns of windows
                            if (wx // 20 + wy // 22 + index) % 3:  # skip some windows
                                pygame.draw.rect(surface, window_color, (wx, wy, 8, 10))  # one window
                    if index % self.billboard_every == 0:  # every 3rd building
                        self.draw_billboard(surface, x + width // 2, top)  # a billboard on the roof

    def draw_billboard(self, surface, center_x, roof_y):
        """Prof. Syllabus's sign for the current year, standing on a roof."""
        text = settings.YEARS[self.year][5]  # the sign's message
        if text not in self._billboard_cache:  # first time we need this text
            self._billboard_cache[text] = get_font(20).render(text, True, settings.INK)  # make its picture
        label = self._billboard_cache[text]  # the saved picture
        board = pygame.Rect(0, 0, label.get_width() + 20, 30)  # the sign's box
        board.midbottom = (center_x, roof_y - 12)  # place it above the roof
        pygame.draw.line(surface, settings.INK, (board.left + 12, board.bottom), (board.left + 12, roof_y), 3)  # left leg
        pygame.draw.line(surface, settings.INK, (board.right - 12, board.bottom), (board.right - 12, roof_y), 3)  # right leg
        pygame.draw.rect(surface, settings.STICKY, board, border_radius=4)  # yellow sign
        pygame.draw.rect(surface, settings.INK, board, 2, border_radius=4)  # dark outline
        surface.blit(label, label.get_rect(center=board.center))  # the text in the middle


def draw_deadline(surface, time, closeness=0.0):
    """The Deadline: a dark storm cloud with a ticking red clock.
    closeness (0 to 1) pushes it further onto the screen, e.g. at Game Over."""
    shift = round(-20 + 140 * closeness + 6 * math.sin(time * 0.05))  # sways left and right
    cloud = (58, 48, 74)  # dark purple-gray
    for cx, cy, r in [(10, 210, 60), (50, 170, 46), (60, 250, 44), (-10, 280, 50), (20, 140, 40)]:  # 5 puffs
        pygame.draw.circle(surface, cloud, (cx + shift, cy), r)  # one puff of the cloud
    center = (40 + shift, 210)  # the clock's center
    pygame.draw.circle(surface, settings.RED, center, 28)  # red clock rim
    pygame.draw.circle(surface, settings.WHITE, center, 21)  # white clock face
    angle = time * 0.15  # the long hand turns with time
    hand = (center[0] + round(16 * math.cos(angle)), center[1] + round(16 * math.sin(angle)))  # its tip
    pygame.draw.line(surface, settings.INK, center, hand, 3)  # the long hand
    pygame.draw.line(surface, settings.INK, center, (center[0], center[1] - 11), 3)  # the short hand (points up)
