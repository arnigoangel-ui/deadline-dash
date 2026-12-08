"""
src/hud.py - The HUD (heads-up display): the score panels and the year banner.

HUD only DRAWS. It reads its numbers from the Game object, so it never
changes the game by itself.
"""

import pygame  # the game library

import settings  # our constants
from src.utils import draw_text, load_frames  # text and picture helpers


class HUD:
    """Draws the score, distance, coins, best score, level, energy and year banners."""

    def __init__(self):
        """Runs once: load the coin icon and start with no banner."""
        self.coin_icon = load_frames("items/coin.png", 24, (24, 24), (250, 200, 40))[0]  # first coin frame
        self.power_icons = {  # one small picture per power-up (its first frame)
            kind: load_frames(f"items/powerup_{kind}.png", 32, (32, 32), info["color"])[0]
            for kind, info in settings.POWERUPS.items()
        }
        self.popups = []  # floating texts like "+25": each is [text, color, x, y, frames_left]
        self.banner_title = ""  # big text of the banner
        self.banner_sub = ""  # small text of the banner
        self.banner_timer = 0  # frames left (0 = no banner)

    # ------------------------------------------------------------ banner
    def show_banner(self, title, subtitle=""):
        """Prof. Syllabus announces something: start a new banner."""
        self.banner_title = title  # big text
        self.banner_sub = subtitle  # small text
        self.banner_timer = settings.BANNER_TIME  # show it for 2.5 s

    def add_popup(self, text, color, pos):
        """Start a floating text at pos = (x, y). It rises and disappears by itself."""
        self.popups.append([text, color, pos[0], pos[1], settings.POPUP_TIME])  # remember it

    def update(self):
        """Count the banner down and move the floating texts."""
        if self.banner_timer > 0:  # a banner is showing
            self.banner_timer -= 1  # one frame less
        for popup in self.popups:  # every floating text
            popup[3] -= 1  # rise 1 pixel
            popup[4] -= 1  # one frame less to live
        self.popups = [p for p in self.popups if p[4] > 0]  # throw away the finished ones

    # ------------------------------------------------------------ drawing
    def draw(self, surface, game):
        """Draw everything. game gives us the numbers."""
        self.draw_left_panel(surface, game)  # score, distance, coins
        self.draw_right_panel(surface, game)  # best, level, year, energy
        self.draw_effects(surface, game)  # active power-ups and their timers
        self.draw_banner(surface)  # year announcement (if any)
        for text, color, x, y, _ in self.popups:  # floating texts
            draw_text(surface, text, 30, color, (x, y), "midtop")  # draw each one

    @staticmethod
    def panel(surface, rect, alpha=215):
        """A paper panel with a dark border (so text is readable on any sky).
        alpha: 0 = invisible, 255 = solid."""
        box = pygame.Surface(rect.size, pygame.SRCALPHA)  # a see-through picture
        box.fill((*settings.PAPER, alpha))  # paper color, mostly solid
        surface.blit(box, rect.topleft)  # stamp it
        pygame.draw.rect(surface, settings.INK, rect, 3, border_radius=8)  # dark border

    def draw_left_panel(self, surface, game):
        """Top-left: SCORE, meters and coins."""
        rect = pygame.Rect(10, 10, 230, 104)  # position and size
        self.panel(surface, rect)  # the background
        draw_text(surface, "SCORE", 22, (110, 105, 120), (22, 17))  # small label
        draw_text(surface, f"{game.score.total:,}", 50, settings.INK, (22, 34))  # big number
        draw_text(surface, f"{int(game.meters)} m", 30, settings.INK, (22, 80))  # distance
        surface.blit(self.coin_icon, (128, 78))  # coin picture
        draw_text(surface, f"x {game.score.coins}", 30, settings.INK, (158, 80))  # coin count

    def draw_right_panel(self, surface, game):
        """Top-right: best score, level, year and the energy bar."""
        rect = pygame.Rect(settings.SCREEN_WIDTH - 240, 10, 230, 104)  # position and size
        self.panel(surface, rect)  # the background
        left = rect.x + 12  # text starts here
        best = max(game.highscores.get(game.level_key), game.score.total)  # best, live
        draw_text(surface, f"BEST {best:,}", 28, settings.INK, (left, rect.y + 8))  # best score
        level = game.level  # this run's level dictionary
        draw_text(surface, f"{level['name']}  x{level['score_multiplier']:g}", 24, level["color"], (left, rect.y + 34))
        draw_text(surface, game.year_label, 24, settings.INK, (left, rect.y + 56))  # 1st Year ... Graduate School
        # Energy bar
        bar = pygame.Rect(left, rect.y + 82, rect.width - 24, 12)  # the empty bar
        pygame.draw.rect(surface, (200, 200, 210), bar, border_radius=6)  # grey background
        fill_width = int(bar.width * game.energy / settings.ENERGY_MAX)  # how much is filled
        if fill_width > 0:  # something to draw
            color = (255, 200, 40) if game.effects.rushing or game.energy >= settings.ENERGY_MAX else (40, 170, 230)  # gold when full or in a Rush
            pygame.draw.rect(surface, color, (bar.x, bar.y, fill_width, bar.height), border_radius=6)  # the fill
        pygame.draw.rect(surface, settings.INK, bar, 2, border_radius=6)  # outline

    def draw_effects(self, surface, game):
        """Bottom-left: one small panel for each running effect, with a bar that shrinks."""
        fx = game.effects  # the timers
        entries = []  # (picture name or None, label, fraction left, bar color)
        if fx.rushing:  # Caffeine Rush
            entries.append((None, "RUSH!", fx.rush / settings.RUSH_TIME, (255, 200, 40)))
        if fx.has_shield:  # Extension Request
            entries.append(("shield", "SHIELD", fx.shield / settings.SHIELD_TIME, settings.POWERUPS["shield"]["color"]))
        if fx.magnet_on:  # Study Buddy
            entries.append(("magnet", "MAGNET", fx.magnet / settings.MAGNET_TIME, settings.POWERUPS["magnet"]["color"]))
        if fx.deans_on:  # Dean's List
            entries.append(("deans", "x2 POINTS", fx.deans / settings.DEANS_TIME, settings.POWERUPS["deans"]["color"]))
        for i, (kind, label, fraction, color) in enumerate(entries):  # one panel each
            rect = pygame.Rect(10 + i * 168, settings.SCREEN_HEIGHT - 46, 158, 36)  # side by side
            self.panel(surface, rect, 235)  # paper background
            if kind is None:  # Caffeine Rush has no picture: draw a lightning bolt
                x, y = rect.x, rect.y  # short names
                bolt = [(x + 18, y + 3), (x + 8, y + 20), (x + 16, y + 20), (x + 12, y + 33), (x + 28, y + 14), (x + 19, y + 14)]
                pygame.draw.polygon(surface, (255, 200, 40), bolt)  # gold bolt
                pygame.draw.polygon(surface, settings.INK, bolt, 2)  # outline
            else:  # a power-up picture
                surface.blit(self.power_icons[kind], (rect.x + 2, rect.y + 2))  # the icon
            draw_text(surface, label, 20, settings.INK, (rect.x + 40, rect.y + 3), shadow=False)  # name
            bar = pygame.Rect(rect.x + 40, rect.y + 23, 108, 8)  # the empty bar
            pygame.draw.rect(surface, (200, 200, 210), bar, border_radius=4)  # grey background
            pygame.draw.rect(surface, color, (bar.x, bar.y, int(bar.width * fraction), bar.height), border_radius=4)  # time left
            pygame.draw.rect(surface, settings.INK, bar, 1, border_radius=4)  # thin outline

    def draw_banner(self, surface):
        """Prof. Syllabus's banner slides down from the top, waits, then slides back up."""
        if self.banner_timer <= 0:  # no banner
            return  # nothing to draw
        elapsed = settings.BANNER_TIME - self.banner_timer  # frames since it started
        k = min(1.0, elapsed / 20, self.banner_timer / 20)  # 0 -> 1 sliding in, 1 -> 0 sliding out
        k = 1 - (1 - k) ** 2  # ease: fast at first, slow at the end
        rect = pygame.Rect(0, 0, 460, 92)  # the banner's size
        rect.midtop = (settings.SCREEN_WIDTH // 2, int(-100 + 114 * k))  # slides from y=-100 to y=14
        pygame.draw.rect(surface, settings.STICKY, rect, border_radius=10)  # yellow sticky-note
        pygame.draw.rect(surface, settings.INK, rect, 3, border_radius=10)  # dark border
        draw_text(surface, "PROF. SYLLABUS ANNOUNCES", 20, (120, 100, 40), (rect.centerx, rect.y + 8), "midtop")
        draw_text(surface, self.banner_title, 44, settings.INK, (rect.centerx, rect.y + 28), "midtop")
        draw_text(surface, self.banner_sub, 24, settings.INK, (rect.centerx, rect.y + 66), "midtop")
