"""
src/score.py - Two small classes:
  Score      - counts the points of ONE run.
  HighScores - remembers the best score of each level in data/highscore.json.
"""

import json  # reads and writes .json files
import os  # for making folders

import settings  # our constants


class Score:
    """Points, coins and the multiplier of one run."""

    def __init__(self, multiplier):
        """multiplier comes from the level (Prelims x1, Midterms x1.5, Finals x2)."""
        self.multiplier = multiplier  # level multiplier
        self.bonus_multiplier = 1.0  # extra multiplier (Dean's List sets this to 2 in Phase 6)
        self.points = 0.0  # a decimal, because distance adds tiny amounts every frame
        self.coins = 0  # how many coins were collected

    def add_distance(self, meters):
        """1 point per meter, times the multipliers."""
        self.points += meters * self.multiplier * self.bonus_multiplier  # tiny amount each frame

    def add_points(self, amount):
        """Add points that the multipliers apply to."""
        self.points += amount * self.multiplier * self.bonus_multiplier  # multiplied

    def add_coin(self):
        """One coin: +10 points (times the multipliers)."""
        self.coins += 1  # count the coin
        self.add_points(settings.COIN_POINTS)  # and give the points

    def add_bonus(self, amount):
        """A flat bonus (graduation). The multipliers do NOT apply."""
        self.points += amount  # added as it is

    @property
    def total(self):
        """The score as a whole number."""
        return int(self.points)  # drop the decimals


class HighScores:
    """Best score for each level, saved in a file so it survives closing the game."""

    def __init__(self):
        self.scores = {key: 0 for key in settings.LEVEL_ORDER}  # start every level at 0
        self.load()  # then read the file (if there is one)

    def load(self):
        """Read data/highscore.json. A missing or broken file is fine: we keep zeros."""
        try:  # something may go wrong while reading
            with open(settings.HIGHSCORE_FILE, "r", encoding="utf-8") as file:  # open the file
                data = json.load(file)  # turn the text into a dictionary
            for key in self.scores:  # check each level
                value = data.get(key, 0)  # the saved number (or 0)
                if isinstance(value, int) and value >= 0:  # only accept sensible numbers
                    self.scores[key] = value  # keep it
        except (OSError, ValueError):  # no file, or the text is not valid JSON
            pass  # ignore it and keep the zeros

    def save(self):
        """Write all best scores to data/highscore.json."""
        try:  # saving can fail (read-only folder...)
            os.makedirs(settings.DATA_DIR, exist_ok=True)  # make the data folder if needed
            with open(settings.HIGHSCORE_FILE, "w", encoding="utf-8") as file:  # open for writing
                json.dump(self.scores, file, indent=2)  # write the dictionary as text
        except OSError:  # could not save
            print("[warning] could not save the high score")  # the game keeps running

    def get(self, level_key):
        """The best score of one level."""
        return self.scores.get(level_key, 0)  # 0 if unknown

    def submit(self, level_key, score):
        """Offer a new score. Returns True (and saves) if it is a new record."""
        if score > self.get(level_key):  # better than the old best
            self.scores[level_key] = score  # remember it
            self.save()  # write it to the file
            return True  # new record!
        return False  # not a record
