"""
src/obstacles.py - The Requirements: every obstacle Dash must avoid.

Obstacle is the base class. Each obstacle type is a small subclass that
only says what is different: its picture, its height and how it moves.
"""

import math  # for sin(), used to bob and hop

import pygame  # the game library

import settings  # our constants
from src.animation import Animation  # the flipbook class
from src.utils import draw_text, load_frames, load_image  # picture and text helpers
from src.world import WorldObject  # the parent class


class Obstacle(WorldObject):
    """Base class: an animated object that scrolls left and hurts Dash."""

    move = "jump"  # the move that beats it: "jump", "duck", "slide" or "timing"

    def __init__(self, x, frames, frame_duration=8, bottom=settings.GROUND_Y):
        """x = where it appears. frames = its pictures. bottom = y of its bottom edge."""
        self.animation = Animation(frames, frame_duration)  # its flipbook
        super().__init__(x, 0, self.animation.image)  # WorldObject sets image, rect and x
        self.rect.bottom = bottom  # stand it on the ground (or wherever bottom says)
        self.age = 0  # frames since this obstacle appeared (used for movement)

    def update(self, speed):
        """Called once per frame."""
        self.scroll(speed)  # move left with the world (from WorldObject)
        self.age += 1  # one more frame of life
        self.animation.update()  # turn the flipbook
        self.image = self.animation.image  # use the current picture
        self.move_extra()  # let the child class add its own movement

    def move_extra(self):
        """Subclasses override this to bob, hop or fall. Default: stand still."""

    def draw_extra(self, surface):
        """Subclasses can draw extra things (ropes, warnings). Default: nothing."""


class HomeworkPile(Obstacle):
    """A pile of papers on the ground: jump over it."""

    move = "jump"  # beaten by jumping

    def __init__(self, x):
        super().__init__(x, [load_image("obstacles/homework_pile.png", (44, 40), settings.PAPER)])


class BookTower(Obstacle):
    """A tall tower of books: jump over it."""

    move = "jump"  # beaten by jumping

    def __init__(self, x):
        super().__init__(x, [load_image("obstacles/book_tower.png", (40, 96), (60, 110, 200))])


class FlyingPapers(Obstacle):
    """Floats at head height and drifts up and down: duck or slide under it."""

    move = "duck"  # beaten by ducking or sliding
    BASE_BOTTOM = settings.GROUND_Y - 46  # its bottom edge floats 46 px above the road

    def __init__(self, x):
        super().__init__(x, load_frames("obstacles/flying_papers.png", 48, (48, 36), settings.PAPER), 8,
                         bottom=self.BASE_BOTTOM)

    def move_extra(self):
        """Drift up and down with a sine wave."""
        self.rect.bottom = self.BASE_BOTTOM + round(5 * math.sin(self.age * 0.12))  # +-5 px


class AlarmClock(Obstacle):
    """Hops along the ground: jump when it is low, duck when it is high."""

    move = "timing"  # you must read its rhythm
    HOP_HEIGHT = 64  # how high it hops, in pixels

    def __init__(self, x):
        super().__init__(x, load_frames("obstacles/alarm_clock.png", 36, (36, 36), settings.RED), 4)

    def move_extra(self):
        """Hop: abs(sin) goes 0 -> 1 -> 0, so the clock bounces off the ground."""
        hop = abs(math.sin(self.age * math.pi / 50)) * self.HOP_HEIGHT  # current hop height
        self.rect.bottom = settings.GROUND_Y - round(hop)  # lift it above the road


class BrokenLaptop(Obstacle):
    """A sparking laptop; sometimes it sits on a crate, so it is taller."""

    move = "jump"  # beaten by jumping

    def __init__(self, x, on_crate=False):
        frames = load_frames("obstacles/broken_laptop.png", 48, (48, 32), (90, 90, 100))  # laptop frames
        if on_crate:  # put the laptop on a crate
            crate = load_image("obstacles/crate.png", (48, 24), (150, 100, 55))  # the crate picture
            stacked = []  # the new frames
            for frame in frames:  # build new frames: laptop on top of the crate
                combo = pygame.Surface((48, 32 + crate.get_height()), pygame.SRCALPHA)  # taller picture
                combo.blit(crate, (0, 32))  # crate at the bottom
                combo.blit(frame, (0, 0))  # laptop on top
                stacked.append(combo)  # keep it
            frames = stacked  # use the stacked frames instead
        super().__init__(x, frames, 6)


class DeadlineBarrier(Obstacle):
    """A 'DUE TODAY' banner hanging too low to duck under: slide!"""

    move = "slide"  # only a slide fits under it
    BOTTOM = settings.GROUND_Y - 24  # leaves a 24 px gap: just enough for the slide (24 px tall)

    def __init__(self, x):
        super().__init__(x, [load_image("obstacles/deadline_barrier.png", (60, 186), settings.RED)],
                         bottom=self.BOTTOM)

    def draw_extra(self, surface):
        """Two ropes from the top of the screen hold the banner up."""
        for rope_x in (self.rect.left + 8, self.rect.right - 8):  # left rope, right rope
            pygame.draw.line(surface, settings.INK, (rope_x, 0), (rope_x, self.rect.top), 2)


class PopQuiz(Obstacle):
    """Warns with a '!' and drops from the sky. After it lands, jump over it."""

    move = "jump"  # beaten by jumping (after it lands)

    def __init__(self, x):
        super().__init__(x, [load_image("obstacles/pop_quiz.png", (56, 44), settings.PAPER)], bottom=-40)
        self.fall_speed = 0.0  # how fast it is falling
        self.landed = False  # has it reached the ground?

    def move_extra(self):
        """Fall with gravity until it lands."""
        if not self.landed:  # still falling
            self.fall_speed += 0.5  # gravity
            self.rect.y += round(self.fall_speed)  # move down
            if self.rect.bottom >= settings.GROUND_Y:  # reached the road
                self.rect.bottom = settings.GROUND_Y  # sit exactly on it
                self.landed = True  # stop falling

    def draw_extra(self, surface):
        """Show a red '!' at the top while the quiz is still high up."""
        if self.rect.bottom < 80 and self.rect.left < settings.SCREEN_WIDTH:  # high and on screen
            draw_text(surface, "!", 64, settings.RED, (self.rect.centerx, 10), "midtop", shadow=True)


# The spawner asks for obstacles by these short names
OBSTACLE_TYPES = {
    "homework": HomeworkPile,
    "books": BookTower,
    "papers": FlyingPapers,
    "clock": AlarmClock,
    "laptop": BrokenLaptop,
    "barrier": DeadlineBarrier,
    "quiz": PopQuiz,
}