"""
src/spawner.py - The Spawner decides WHAT appears and WHEN.

It reads the chosen level's numbers from settings.LEVELS, so the same
code makes Prelims easy and Finals hard. Every 250 m it speeds the game
up and shortens the gap between obstacles.

Phase 6 version: obstacles, gaps, ziplines, coin rows, energy drinks
and now power-ups too.
"""

import random  # for random choices and random waiting times

import settings  # our constants
from src.collectibles import Coin, EnergyDrink  # things Dash picks up
from src.ground import Gap  # holes in the road
from src.obstacles import OBSTACLE_TYPES, BrokenLaptop  # all obstacle classes
from src.powerups import PowerUp  # the three power-up items
from src.zipline import Zipline  # the cable

# How often each pattern is picked (bigger = more often)
WEIGHTS = {"homework": 3, "books": 2, "papers": 2, "clock": 2, "gap": 1.5,
           "laptop": 2, "barrier": 1.5, "zipline": 1, "quiz": 1.5}
JUMP_TYPES = ["homework", "books", "laptop"]  # obstacles beaten by jumping (for combos)
LOW_TYPES = ["papers", "barrier"]  # obstacles beaten by ducking or sliding (for combos)
COIN_SPACING = 40  # pixels between two coins in a row


class Spawner:
    """Makes new obstacles, gaps and ziplines at the right edge of the screen."""

    def __init__(self, level, groups):
        self.level = level            # one dictionary from settings.LEVELS
        self.groups = groups          # dict of sprite groups owned by Game
        self.timer = settings.START_DELAY  # frames until the first obstacle
        self.drink_timer = random.randint(10 * settings.FPS, 15 * settings.FPS)  # frames until the next energy drink
        self.powerup_timer = self.next_powerup_wait()  # frames until the next power-up

    def next_powerup_wait(self):
        """A random waiting time (in frames) taken from the level: Prelims 15-20 s, Finals 30-40 s."""
        low, high = self.level["powerup_every"]  # seconds (min, max)
        return random.randint(low * settings.FPS, high * settings.FPS)  # seconds -> frames

    # ------------------------------------------------------------ difficulty
    def steps(self, meters):
        """How many 250 m steps have passed (capped at graduation)."""
        meters = min(meters, settings.GRADUATION_DISTANCE)  # difficulty stops rising at 5,000 m
        return int(meters // settings.SPEED_STEP_DISTANCE)  # whole steps only

    def current_speed(self, meters):
        """The world speed (pixels per frame) at this distance."""
        lv = self.level  # short name for the level dictionary
        return min(lv["start_speed"] + lv["speed_step"] * self.steps(meters), lv["max_speed"])

    def min_gap_seconds(self, meters):
        """The shortest waiting time between obstacles at this distance."""
        lv = self.level  # short name for the level dictionary
        return max(lv["start_gap"] - lv["gap_step"] * self.steps(meters), lv["min_gap"])

    @staticmethod
    def year_index(meters):
        """0 = 1st Year, 1 = 2nd Year, 2 = 3rd Year, 3 = 4th Year."""
        index = 0  # start in 1st Year
        for i, year in enumerate(settings.YEARS):  # check every year
            if meters >= year[0]:  # we passed the start of this year
                index = i  # so we are in it (or a later one)
        return index  # the last year we passed

    # ------------------------------------------------------------ main update
    def update(self, speed, meters):
        """Called every frame. Counts down, then spawns the next pattern."""
        self.timer -= 1  # one frame closer to the next pattern
        self.drink_timer -= 1  # one frame closer to the next energy drink
        self.powerup_timer -= 1  # one frame closer to the next power-up
        if self.timer <= 0:  # time to spawn
            width = self.spawn_pattern(speed, meters)  # make it and learn how wide it is
            gap_frames = (self.min_gap_seconds(meters) + random.uniform(0, 0.5)) * settings.FPS  # random wait
            self.timer = int(gap_frames + width / speed)  # wait, plus time for the pattern to pass
            self.spawn_coins(width, gap_frames * speed)  # fill the empty space before the NEXT pattern

    def spawn_pattern(self, speed, meters):
        """Create one obstacle pattern just off the right edge. Returns its width."""
        year = self.year_index(meters)  # which year are we in?
        unlocked = [name for name, first_year in settings.OBSTACLE_UNLOCKS.items() if first_year <= year]  # allowed types

        combos_from = self.level["combos_from_year"]  # first year with combos (or None)
        if combos_from is not None and year >= combos_from and random.random() < 0.3:  # 30% chance
            return self.spawn_combo(speed, unlocked)  # make a two-obstacle combo

        kind = random.choices(unlocked, weights=[WEIGHTS[k] for k in unlocked])[0]  # pick by weight
        x = settings.SPAWN_X  # just past the right edge
        if kind == "gap":  # a hole in the road
            return self.spawn_gap(x, speed)
        if kind == "zipline":  # a cable
            return self.spawn_zipline(x, speed)

        obstacle = self.make_obstacle(kind, x)  # build the obstacle
        self.groups["obstacles"].add(obstacle)  # put it in the world
        return obstacle.rect.width  # tell update() how wide it is

    def make_obstacle(self, kind, x):
        """Build one obstacle from its short name."""
        if kind == "laptop":  # laptops sometimes sit on a crate
            return BrokenLaptop(x, on_crate=random.random() < 0.4)  # 40% chance
        return OBSTACLE_TYPES[kind](x)  # look up the class by name and build it

    def spawn_combo(self, speed, unlocked):
        """Two obstacles that need different moves, 0.6 s apart."""
        first = random.choice([k for k in JUMP_TYPES if k in unlocked])  # a jump obstacle
        second = random.choice([k for k in LOW_TYPES if k in unlocked])  # then a duck/slide one
        a = self.make_obstacle(first, settings.SPAWN_X)  # the first one
        b = self.make_obstacle(second, a.rect.right + 0.6 * settings.FPS * speed)  # 0.6 s of distance later
        self.groups["obstacles"].add(a, b)  # add both
        return b.rect.right - a.rect.left  # the total width of the combo

    def spawn_gap(self, x, speed):
        """A hole in the road, about 14 frames of travel wide."""
        width = int(speed * 14)  # faster game = wider gap
        self.groups["gaps"].add(Gap(x, width))  # add it
        return width  # its width

    def spawn_zipline(self, x, speed):
        """A zipline (about 2.5 s long) with a gap underneath."""
        length = int(speed * 150)  # cable length in pixels
        self.groups["ziplines"].add(Zipline(x, length))  # add the cable
        gap_width = int(speed * 14)  # the gap under it
        self.groups["gaps"].add(Gap(x + int(length * 0.4), gap_width))  # 40% along the cable
        return length + 60  # the cable plus a little extra

    # ------------------------------------------------------------ coins (NEW)
    def spawn_coins(self, pattern_width, gap_px):
        """Put a row or an arc of coins in the empty space after a pattern.

        pattern_width = how wide the pattern we just made is.
        gap_px = the empty distance between it and the NEXT pattern.
        """
        item_due = self.drink_timer <= 0 or self.powerup_timer <= 0  # a drink or a power-up is waiting to appear
        if gap_px < 260 or (not item_due and random.random() > 0.65):  # too little room, or (nothing due and) just not this time
            return  # no coins
        start_x = settings.SPAWN_X + pattern_width + 70  # keep 70 px away from the pattern
        count = min(6, int((gap_px - 140) // COIN_SPACING))  # how many fit (keeps 70 px free at the end too)
        shape = random.choice(["row", "arc"])  # a straight row, or an arc to jump through
        drink_at = count // 2 if self.drink_timer <= 0 else None  # which one becomes a drink (if it is time)
        power_at = count - 1 if self.powerup_timer <= 0 else None  # the LAST one becomes a power-up (if it is time)
        for i in range(count):  # one item at a time
            x = start_x + i * COIN_SPACING  # its x
            y = settings.GROUND_Y - 40  # a row: at running height
            if shape == "arc" and count > 1:  # an arc: a hill of coins
                t = i / (count - 1)  # 0 at the first coin, 1 at the last
                y -= 4 * 90 * t * (1 - t)  # parabola: highest (90 px) in the middle
            if i == drink_at:  # this one is an energy drink
                self.groups["drinks"].add(EnergyDrink(x, y))  # a can
                self.drink_timer = random.randint(10 * settings.FPS, 15 * settings.FPS)  # wait for the next one
            elif i == power_at:  # this one is a power-up
                self.groups["powerups"].add(PowerUp(x, y, random.choice(settings.POWERUP_ORDER)))  # a random power-up
                self.powerup_timer = self.next_powerup_wait()  # wait for the next one
            else:  # a normal coin
                self.groups["coins"].add(Coin(x, y))  # a coin
