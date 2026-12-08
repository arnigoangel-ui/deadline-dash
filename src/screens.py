"""
src/screens.py - Everything shown OUTSIDE a run: Menu, How to Play,
Level Select, Pause and Game Over.

Each screen is a small class with a draw() method. Screens only DRAW.
The Game class decides which screen is showing and handles the keys.
"""

import pygame  # the game library

import settings  # our constants
from src.hud import HUD  # we borrow HUD.panel() so every screen has the same paper look
from src.utils import draw_text  # draws text

CENTER_X = settings.SCREEN_WIDTH // 2  # the middle of the window (480)


def dim(surface, alpha=150):
    """Darken everything that is already drawn, so the screen on top is easy to read."""
    shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)  # a see-through picture as big as the window
    shade.fill((20, 16, 30, alpha))  # dark purple; alpha decides how dark (0 = clear, 255 = solid)
    surface.blit(shade, (0, 0))  # lay it over the whole window


class MenuScreen:
    """The title screen: the game's name, the keys, and the best score of each level."""

    def draw(self, surface, highscores):
        draw_text(surface, "DEADLINE DASH", 96, settings.STICKY, (CENTER_X, 46), "midtop", shadow=True)  # title
        draw_text(surface, "Outrun every deadline.", 34, settings.WHITE, (CENTER_X, 130), "midtop", shadow=True)  # tagline
        panel = pygame.Rect(0, 0, 340, 150)  # the box that lists the keys
        panel.midtop = (CENTER_X, 186)  # centered under the tagline
        HUD.panel(surface, panel, 235)  # paper background, almost solid
        rows = [("ENTER", "Play"), ("H", "How to play"), ("ESC", "Quit")]  # (key, what it does)
        for i, (key, action) in enumerate(rows):  # one row at a time; i = 0, 1, 2
            y = panel.top + 20 + i * 42  # each row 42 px lower than the last
            draw_text(surface, key, 34, settings.RED, (panel.left + 120, y), "topright", shadow=False)  # the key, right-aligned
            draw_text(surface, action, 34, settings.INK, (panel.left + 140, y), shadow=False)  # its action
        bests = "     ".join(f"{settings.LEVELS[k]['name']} {highscores.get(k):,}" for k in settings.LEVEL_ORDER)
        draw_text(surface, "BEST   " + bests, 26, settings.WHITE, (CENTER_X, 360), "midtop", shadow=True)  # one line


class HowToPlayScreen:
    """The controls and a few survival tips."""

    CONTROLS = [  # (key, action)
        ("SPACE / W / UP", "Jump (again in the air = double jump)"),
        ("S / DOWN", "Duck (in the air: fall faster)"),
        ("LEFT SHIFT", "Slide under the DUE TODAY banner"),
        ("Jump + hold E", "Ride a zipline (SPACE drops off)"),
        ("P / ESC", "Pause"),
        ("M / F12", "Sound on/off / Save a screenshot"),
    ]
    TIPS = [  # one line each
        "Homework, books, laptops, quizzes: JUMP over them",
        "Flying papers: DUCK or SLIDE",
        "Alarm clock: jump when it is low, duck when it is high",
        "Gaps: jump, double jump or ride the zipline",
        "5 energy drinks = CAFFEINE RUSH (smash everything!)",
    ]

    def draw(self, surface):
        dim(surface, 120)  # darken the city behind
        panel = pygame.Rect(60, 24, settings.SCREEN_WIDTH - 120, 490)  # a big paper box
        HUD.panel(surface, panel, 245)  # almost solid paper
        draw_text(surface, "HOW TO PLAY", 56, settings.INK, (CENTER_X, panel.top + 14), "midtop", shadow=False)
        for i, (key, action) in enumerate(self.CONTROLS):  # the controls, one row each
            y = panel.top + 80 + i * 34  # row position
            draw_text(surface, key, 30, settings.RED, (panel.left + 270, y), "topright", shadow=False)  # key
            draw_text(surface, action, 30, settings.INK, (panel.left + 290, y), shadow=False)  # action
        for i, tip in enumerate(self.TIPS):  # the tips, one line each
            draw_text(surface, "- " + tip, 27, settings.INK, (panel.left + 60, panel.top + 292 + i * 30), shadow=False)
        draw_text(surface, "ESC to go back", 28, settings.RED, (CENTER_X, panel.bottom - 34), "midtop", shadow=False)


class LevelSelectScreen:
    """Three exam papers to choose from: Prelims, Midterms and Finals."""

    def __init__(self):
        self.selected = 1  # which card is chosen: 0 = Prelims, 1 = Midterms, 2 = Finals

    def move(self, step):
        """step = -1 (left) or +1 (right). % wraps around: right of Finals is Prelims."""
        self.selected = (self.selected + step) % len(settings.LEVEL_ORDER)

    @property
    def level_key(self):
        """The chosen level's key: "prelims", "midterms" or "finals"."""
        return settings.LEVEL_ORDER[self.selected]

    def draw(self, surface, highscores):
        dim(surface, 110)  # darken the city behind
        draw_text(surface, "CHOOSE YOUR EXAM SEASON", 56, settings.WHITE, (CENTER_X, 26), "midtop", shadow=True)
        for i, key in enumerate(settings.LEVEL_ORDER):  # one card per level
            self.draw_card(surface, i, key, highscores.get(key))
        hint = "LEFT / RIGHT or 1, 2, 3 to choose      ENTER to start      ESC to go back"
        draw_text(surface, hint, 26, settings.WHITE, (CENTER_X, 462), "midtop", shadow=True)  # the keys

    def draw_card(self, surface, index, key, best):
        """One exam-paper card. The chosen card is lifted and gets a thick colored border."""
        level = settings.LEVELS[key]  # this level's dictionary
        chosen = index == self.selected  # is this the chosen card?
        card = pygame.Rect(0, 0, 260, 330)  # card size
        card.midtop = (CENTER_X + (index - 1) * 290, 92 - (14 if chosen else 0))  # 3 cards side by side; chosen one higher
        HUD.panel(surface, card, 245)  # paper
        if chosen:  # highlight the chosen card
            pygame.draw.rect(surface, level["color"], card, 6, border_radius=8)
        header = pygame.Rect(card.left + 8, card.top + 8, card.width - 16, 58)  # colored strip at the top
        pygame.draw.rect(surface, level["color"], header, border_radius=6)  # filled with the level's color
        draw_text(surface, level["name"].upper(), 44, settings.WHITE, header.center, "center", shadow=False)
        if level["start_shield"]:  # Prelims
            extra = "Starts with a shield"
        elif level["combos_from_year"] is None:  # (no level like this yet, but safe)
            extra = "No obstacle combos"
        else:  # Midterms and Finals
            extra = "Combos from " + settings.YEARS[level["combos_from_year"]][1]
        lines = [
            level["difficulty"],  # Easy / Normal / Hard
            f"Speed {level['start_speed']:g} up to {level['max_speed']:g}",  # :g drops the ".0"
            f"Score x{level['score_multiplier']:g}",
            f"Power-up every {level['powerup_every'][0]}-{level['powerup_every'][1]} s",
            extra,
        ]
        for j, text in enumerate(lines):  # one line each, the first one bigger
            draw_text(surface, text, 36 if j == 0 else 26, settings.INK, (card.centerx, card.top + 80 + j * 36),
                      "midtop", shadow=False)
        draw_text(surface, f"BEST {best:,}", 32, settings.RED, (card.centerx, card.bottom - 46), "midtop", shadow=False)


class PauseScreen:
    """The world stops; a dark layer and PAUSED on top."""

    def draw(self, surface):
        dim(surface)  # darken the frozen game
        draw_text(surface, "PAUSED", 96, settings.STICKY, (CENTER_X, 180), "midtop", shadow=True)
        draw_text(surface, "P or ESC to resume", 34, settings.WHITE, (CENTER_X, 270), "midtop", shadow=True)


class GameOverScreen:
    """The results of the run. It reads its numbers from the Game object."""

    def draw(self, surface, game):
        dim(surface, 140)  # darken the frozen game
        panel = pygame.Rect(0, 0, 540, 400)  # the results box
        panel.center = (CENTER_X, settings.SCREEN_HEIGHT // 2)  # in the middle of the window
        HUD.panel(surface, panel, 245)  # almost solid paper
        draw_text(surface, "The Deadline caught you!", 50, settings.RED, (CENTER_X, panel.top + 18), "midtop", shadow=False)
        why = "You crashed into a requirement." if game.over_reason == "obstacle" else "You fell into a gap."
        draw_text(surface, why, 28, settings.INK, (CENTER_X, panel.top + 64), "midtop", shadow=False)
        rows = [  # (name, value)
            ("Score", f"{game.score.total:,}"),
            ("Distance", f"{int(game.meters):,} m"),
            ("Coins", f"{game.score.coins}"),
            ("Level", game.level["name"]),
            ("Reached", game.year_label),
            ("Best", f"{game.highscores.get(game.level_key):,}"),
        ]
        for i, (name, value) in enumerate(rows):  # two columns: names right-aligned, values left-aligned
            y = panel.top + 104 + i * 34
            draw_text(surface, name, 32, settings.INK, (panel.left + 200, y), "topright", shadow=False)
            draw_text(surface, value, 32, settings.INK, (panel.left + 220, y), shadow=False)
        if game.new_record and (game.time // 20) % 2 == 0:  # blink on and off every 20 frames
            draw_text(surface, "NEW HIGH SCORE!", 40, (60, 160, 80), (CENTER_X, panel.bottom - 84), "midtop", shadow=False)
        draw_text(surface, "ENTER retry      ESC menu", 32, settings.INK, (CENTER_X, panel.bottom - 40), "midtop",
                  shadow=False)
