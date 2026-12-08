"""
src/game.py - The Game class: owns everything and runs the main loop.

Phase 7 version: the game now has STATES. It is always in exactly one:

    MENU -> LEVEL_SELECT -> PLAYING <-> PAUSED
      |                        |
    HOW_TO_PLAY            GAME_OVER -> (ENTER) PLAYING again / (ESC) MENU

Each state has its own key handling, update and draw code.

Phase 8: sound effects and music (M mutes), F12 screenshots, and short
on-screen messages.
"""

import os  # NEW: file paths (for screenshots)
import time  # NEW: the date and time (for screenshot names)

import pygame  # the game library

import settings  # our constants (window size, colors, ...)
from src.animation import Animation  # the flipbook class (for Dash running behind the menus)
from src.background import Background, draw_deadline  # the city and The Deadline cloud
from src.ground import Ground  # the road
from src.hud import HUD  # score panels and banners
from src.player import Player  # Dash
from src.powerups import Effects, draw_byte, draw_rush_aura, draw_shield  # power-up timers and drawings
from src.score import HighScores, Score  # points and saved best scores
from src.screens import GameOverScreen, HowToPlayScreen, LevelSelectScreen, MenuScreen, PauseScreen  # NEW
from src.sound import SoundManager  # NEW: sound effects and music
from src.spawner import Spawner  # makes the obstacles
from src.utils import draw_text, load_frames  # draws text, loads sprite sheets

JUMP_KEYS = (pygame.K_SPACE, pygame.K_w, pygame.K_UP)  # any of these jumps
DUCK_KEYS = (pygame.K_s, pygame.K_DOWN)  # any of these ducks
CONFIRM_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)  # ENTER (main keyboard or number pad)
RUN_STATES = ("PLAYING", "PAUSED", "GAME_OVER")  # states that show a run (the world, Dash, the HUD)


class Game:
    """The whole game. main.py creates one Game and calls run()."""

    def __init__(self):
        """Runs once: start pygame and prepare everything the game needs."""
        pygame.init()  # start all pygame modules
        self.screen = pygame.display.set_mode(  # open the window
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)  # width and height
        )
        pygame.display.set_caption(settings.TITLE)  # set the title bar text
        self.clock = pygame.time.Clock()  # the clock keeps us at 60 FPS
        self.running = True  # the loop continues while this is True
        self.time = 0  # frames since the game started (The Deadline's clock uses it)
        self.debug = False  # F1 toggles the hitbox view (it stays on between runs)
        self.highscores = HighScores()  # the saved best scores (read from data/highscore.json)
        self.hud = HUD()  # draws the panels and banners (needs the window to exist first)
        self.sound = SoundManager()  # NEW: loads every sound once (after pygame.init)
        self.sound.play_music()  # NEW: start the music loop (if there is a music file)
        self.message = ""  # NEW: a short message like "Screenshot saved"
        self.message_timer = 0  # NEW: frames left to show it

        # NEW in Phase 7: the state and the screens
        self.state = "MENU"  # the game starts on the title screen
        self.menu = MenuScreen()  # one object per screen
        self.how_to_play = HowToPlayScreen()
        self.level_select = LevelSelectScreen()
        self.pause_screen = PauseScreen()
        self.game_over_screen = GameOverScreen()
        self.background = Background()  # the city also scrolls behind the menus
        self.ground = Ground()  # and the road
        self.menu_runner = Animation(  # Dash running in place on the title screen
            load_frames("player/run.png", 48, settings.STAND_SIZE, settings.RED), 5
        )
        self.player = None  # no run yet: start_run() makes Dash
        self.level_key = "midterms"  # the last level played (ENTER on Game Over replays it)

    def start_run(self, level_key):
        """Reset everything for a fresh run of the chosen level."""
        self.level_key = level_key  # "prelims", "midterms" or "finals"
        self.level = settings.LEVELS[level_key]  # that level's dictionary of numbers
        self.player = Player()  # a new Dash (must come AFTER set_mode, so images can load)
        self.groups = {name: pygame.sprite.Group() for name in ("obstacles", "gaps", "ziplines", "coins", "drinks", "powerups")}  # sprite groups
        self.spawner = Spawner(self.level, self.groups)  # the obstacle maker
        self.background = Background()  # the city
        self.ground = Ground()  # the road
        self.distance_px = 0.0  # how far Dash has run, in pixels
        self.meters = 0.0  # the same distance in meters
        self.year = 0  # 0 = 1st Year
        self.speed = self.level["start_speed"]  # current world speed
        self.score = Score(self.level["score_multiplier"])  # points of this run
        self.energy = 0  # the energy meter (0 to 100); a full meter starts Caffeine Rush
        self.effects = Effects(self.level)  # timers of shield, magnet, Dean's List and Caffeine Rush
        self.graduated = False  # becomes True at 5,000 m
        self.last_year = None  # the year of the previous frame (to notice when it changes)
        self.new_record = False  # True if this run beat the best score
        self.hud.banner_timer = 0  # no banner left over from the last run
        self.hud.popups.clear()  # no floating texts left over either
        self.over = False  # True after Dash loses (the world freezes)
        self.over_reason = ""  # why the run ended: "obstacle" or "gap"
        self.caught_timer = 0  # NEW: frames of the frozen "caught!" moment before the Game Over screen
        self.state = "PLAYING"  # NEW: switch to the playing state

    @property
    def year_label(self):
        """The year's name for the HUD: 1st Year ... 4th Year, then Graduate School."""
        if self.graduated:  # Dash graduated
            return settings.GRADUATE_LABEL  # "Graduate School"
        return settings.YEARS[self.year][1]  # "1st Year", "2nd Year", ...

    def run(self):
        """The main game loop: events -> update -> draw, 60 times a second."""
        while self.running:  # repeat until the player quits
            self.handle_events()  # 1. read keyboard and window events
            self.update()  # 2. change the game's numbers
            self.draw()  # 3. paint the picture
            self.clock.tick(settings.FPS)  # wait so we run at 60 FPS
        pygame.quit()  # close pygame when the loop ends

    # ================================================================== input
    def handle_events(self):
        """Read everything the player did since the last frame."""
        for event in pygame.event.get():  # go through each waiting event
            if event.type == pygame.QUIT:  # the X button was clicked
                self.running = False  # stop the loop
            elif event.type == pygame.KEYDOWN:  # a key was pressed down
                self.on_key_down(event.key)  # handle it in its own function
            elif event.type == pygame.KEYUP and self.state == "PLAYING":  # a key was let go DURING a run
                if event.key in JUMP_KEYS:  # it was a jump key
                    self.player.release_jump()  # let go early = lower jump

    def on_key_down(self, key):
        """Send the key to the code of the current state."""
        if key == pygame.K_m:  # NEW: M mutes or unmutes, on every screen
            self.sound.toggle_mute()
            self.show_message("Sound off" if self.sound.muted else "Sound on")
            return  # M does nothing else
        if key == pygame.K_F12:  # NEW: F12 saves a screenshot, on every screen
            self.take_screenshot()
            return  # F12 does nothing else
        if self.state == "MENU":
            self.keys_menu(key)
        elif self.state == "HOW_TO_PLAY":
            self.keys_how_to_play(key)
        elif self.state == "LEVEL_SELECT":
            self.keys_level_select(key)
        elif self.state == "PLAYING":
            self.keys_playing(key)
        elif self.state == "PAUSED":
            self.keys_paused(key)
        elif self.state == "GAME_OVER":
            self.keys_game_over(key)

    def keys_menu(self, key):
        if key in CONFIRM_KEYS or key == pygame.K_SPACE:  # ENTER or SPACE: go choose a level
            self.sound.play("select")  # NEW: menu click
            self.state = "LEVEL_SELECT"
        elif key == pygame.K_h:  # H: the help screen
            self.sound.play("select")
            self.state = "HOW_TO_PLAY"
        elif key == pygame.K_ESCAPE:  # ESC on the title screen: quit the game
            self.running = False

    def keys_how_to_play(self, key):
        if key in (pygame.K_ESCAPE, pygame.K_h) or key in CONFIRM_KEYS:  # any of these goes back
            self.sound.play("select")
            self.state = "MENU"

    def keys_level_select(self, key):
        if key in (pygame.K_LEFT, pygame.K_a):  # one card to the left
            self.sound.play("select")
            self.level_select.move(-1)
        elif key in (pygame.K_RIGHT, pygame.K_d):  # one card to the right
            self.sound.play("select")
            self.level_select.move(1)
        elif key in (pygame.K_1, pygame.K_2, pygame.K_3):  # jump straight to a card
            self.sound.play("select")
            self.level_select.selected = key - pygame.K_1  # K_1 -> 0, K_2 -> 1, K_3 -> 2
        elif key in CONFIRM_KEYS or key == pygame.K_SPACE:  # start the chosen level
            self.sound.play("select")
            self.start_run(self.level_select.level_key)
        elif key == pygame.K_ESCAPE:  # back to the title screen
            self.sound.play("select")
            self.state = "MENU"

    def keys_playing(self, key):
        if self.over:  # Dash was just caught: ignore keys until the Game Over screen
            return
        if key in JUMP_KEYS:  # SPACE, W or UP
            if self.player.zipline is not None:  # Dash is hanging on a cable
                self.player.release_zipline()  # SPACE drops him off
            else:  # not on a cable
                was_on_ground = self.player.on_ground  # NEW: on the street = a normal jump, in the air = double jump
                if self.player.jump():  # try to jump (True if it happened)
                    self.sound.play("jump" if was_on_ground else "double_jump")  # NEW: two different sounds
        elif key == pygame.K_LSHIFT:  # left Shift
            if self.player.slide():  # try to slide (True if it happened)
                self.sound.play("slide")  # NEW
        elif key in (pygame.K_p, pygame.K_ESCAPE):  # P or ESC pauses (ESC no longer quits)
            self.sound.play("select")  # NEW
            self.sound.pause_music()  # NEW: the music waits too
            self.state = "PAUSED"
        elif key == pygame.K_F1:  # F1
            self.debug = not self.debug  # show or hide the hitboxes
        elif self.debug:  # TESTING keys (only work while F1 is on)
            self.keys_testing(key)

    def keys_testing(self, key):
        """Shortcuts for testing. They only work in a run, with F1 on."""
        if key == pygame.K_n:  # skip ahead 250 m
            self.distance_px += settings.SPEED_STEP_DISTANCE * settings.PIXELS_PER_METER
        elif key == pygame.K_b:  # skip ahead 1,000 m
            self.distance_px += 1000 * settings.PIXELS_PER_METER
        elif key == pygame.K_1:  # give a shield
            self.effects.activate("shield")
        elif key == pygame.K_2:  # start the magnet
            self.effects.activate("magnet")
        elif key == pygame.K_3:  # start Dean's List
            self.effects.activate("deans")
        elif key == pygame.K_4:  # fill the energy meter (starts Caffeine Rush)
            self.add_energy(settings.ENERGY_MAX)

    def keys_paused(self, key):
        if key in (pygame.K_p, pygame.K_ESCAPE):  # P or ESC again: continue
            self.sound.play("select")  # NEW
            self.sound.resume_music()  # NEW
            self.state = "PLAYING"

    def keys_game_over(self, key):
        if key in CONFIRM_KEYS:  # ENTER: the same level again (SPACE is NOT used, so a held jump key cannot restart by accident)
            self.sound.play("select")  # NEW
            self.start_run(self.level_key)
        elif key == pygame.K_ESCAPE:  # ESC: back to the title screen
            self.sound.play("select")  # NEW
            self.highscores.load()  # read the best scores again, for the menu
            self.state = "MENU"

    # ================================================================== update
    def update(self):
        """Change the game's numbers. Nothing is drawn here."""
        self.time += 1  # one more frame
        if self.message_timer > 0:  # NEW: a message is showing
            self.message_timer -= 1  # count it down
        if self.state in ("MENU", "HOW_TO_PLAY", "LEVEL_SELECT"):  # behind the menus...
            self.background.update(settings.MENU_SPEED, 0)  # ...the city keeps scrolling slowly (1st Year sky)
            self.ground.update(settings.MENU_SPEED)  # ...and the road
            self.menu_runner.update()  # ...and Dash keeps running in place
        elif self.state == "PLAYING":  # a run is going on
            self.update_run()
        # PAUSED and GAME_OVER: nothing moves at all

    def update_run(self):
        """One frame of a run (this was update() in Phase 6)."""
        self.hud.update()  # the banner keeps counting down
        if self.over:  # Dash was caught: freeze the world for a moment...
            self.caught_timer -= 1  # ...count the frozen frames down...
            if self.caught_timer <= 0:  # ...and then
                self.state = "GAME_OVER"  # show the Game Over screen
            return  # nothing moves any more
        keys = pygame.key.get_pressed()  # which keys are held down right now
        duck_held = any(keys[k] for k in DUCK_KEYS)  # True if S or DOWN is held
        grab_held = keys[pygame.K_e]  # True if E is held (grabs ziplines)

        self.update_effects()  # count the power-up timers down

        self.meters = self.distance_px / settings.PIXELS_PER_METER  # pixels -> meters
        self.year = self.spawner.year_index(self.meters)  # which year are we in?
        self.speed = self.spawner.current_speed(self.meters) + self.effects.speed_bonus  # level speed (+3 in a Rush)

        # 1. Move the world (it scrolls left; Dash stays at x = 150)
        self.background.update(self.speed, self.year)  # city layers and sky color
        self.ground.update(self.speed)  # road dashes
        self.spawner.update(self.speed, self.meters)  # maybe create a new obstacle
        for group in self.groups.values():  # every sprite group...
            group.update(self.speed)  # ...scrolls its sprites left

        # 2. Move Dash
        self.check_ziplines(grab_held)  # grab or let go of a cable
        self.player.update(self.speed, duck_held, self.groups["gaps"])  # gravity, jump, slide, animation

        # 3. Did Dash lose?
        self.check_collisions()  # crashed into an obstacle? fell into a gap?
        if self.over:  # Dash just lost
            return  # no points for this frame

        # 4. Pick things up, count the distance and the score
        self.attract_coins()  # the Study Buddy magnet pulls coins toward Dash
        self.check_pickups()  # coins, energy drinks and power-ups
        self.distance_px += self.speed  # we ran 'speed' pixels this frame
        self.score.add_distance(self.speed / settings.PIXELS_PER_METER)  # 1 point per meter
        self.check_progress()  # year banners and graduation

    def update_effects(self):
        """Count the effect timers down and keep the score and the energy meter in step."""
        ended = self.effects.update()  # tick every timer; learn which effects just ended
        if "rush" in ended:  # Caffeine Rush is over
            self.energy = 0  # the meter is empty again
            self.hud.add_popup("Rush over", settings.INK, self.player.rect.midtop)
        if "shield" in ended:  # the shield timed out (it was not hit)
            self.hud.add_popup("Shield gone", settings.INK, self.player.rect.midtop)
        self.score.bonus_multiplier = self.effects.score_multiplier  # x2 during Dean's List
        if self.effects.rushing:  # the meter drains while the Rush lasts
            self.energy = settings.ENERGY_MAX * self.effects.rush / settings.RUSH_TIME

    def attract_coins(self):
        """Study Buddy: coins near Dash fly to him. A coin that was grabbed keeps flying."""
        center = self.player.rect.center  # where the coins fly to
        for coin in self.groups["coins"]:  # every coin
            close = pygame.math.Vector2(coin.rect.center).distance_to(center) <= settings.MAGNET_RADIUS  # inside the circle?
            if coin.pulled or (self.effects.magnet_on and close):  # already flying, or the magnet just got it
                coin.pull_to(center)  # fly toward Dash (new target every frame)

    def check_pickups(self):
        """Dash touches a coin, a drink or a power-up: remove it and give the reward."""
        for coin in self.groups["coins"]:  # every coin on screen
            if self.player.hitbox.colliderect(coin.hitbox):  # Dash touches it
                coin.kill()  # remove it from the world
                self.score.add_coin()  # +10 points (times the multiplier)
                self.sound.play("coin")  # NEW
        for drink in self.groups["drinks"]:  # every energy drink on screen
            if self.player.hitbox.colliderect(drink.hitbox):  # Dash touches it
                drink.kill()  # remove it
                self.sound.play("drink")  # NEW
                self.add_energy(settings.DRINK_ENERGY)  # +20 energy
        for powerup in self.groups["powerups"]:  # every power-up on screen
            if self.player.hitbox.colliderect(powerup.hitbox):  # Dash touches it
                powerup.kill()  # remove it
                self.sound.play("powerup")  # NEW
                self.effects.activate(powerup.kind)  # start its effect
                info = settings.POWERUPS[powerup.kind]  # its name and color
                self.hud.add_popup(info["name"] + "!", info["color"], self.player.rect.midtop)  # "Study Buddy!"

    def add_energy(self, amount):
        """Fill the energy meter (never above 100). A full meter starts Caffeine Rush."""
        if self.effects.rushing:  # the meter is draining right now
            return  # drinks do nothing during a Rush
        self.energy = min(settings.ENERGY_MAX, self.energy + amount)  # add, but stop at the top
        if self.energy >= settings.ENERGY_MAX:  # the meter is full
            self.effects.start_rush()  # CAFFEINE RUSH!
            self.sound.play("levelup")  # NEW: a fanfare for the Rush
            self.hud.add_popup("CAFFEINE RUSH!", (200, 140, 20), self.player.rect.midtop)  # tell the player

    def check_progress(self):
        """Announce each new year and handle graduation at 5,000 m."""
        if self.year != self.last_year:  # we just entered a new year (or the run just started)
            self.last_year = self.year  # remember it
            info = settings.YEARS[self.year]  # (start, name, place, ...)
            self.hud.show_banner(info[1], info[2])  # "2nd Year" / "Midterm Rooftops"
            self.sound.play("levelup")  # NEW: a fanfare for every new year (and at the start of a run)
        if self.meters >= settings.GRADUATION_DISTANCE and not self.graduated:  # reached 5,000 m
            self.graduated = True  # only once per run
            self.score.add_bonus(settings.GRADUATION_BONUS)  # +1,000 points
            self.sound.play("levelup")  # NEW
            self.hud.show_banner("YOU GRADUATED!", f"+{settings.GRADUATION_BONUS:,} bonus! Now: {settings.GRADUATE_LABEL}")

    def check_ziplines(self, grab_held):
        """Grab a zipline handle when Dash is in the air, touches it and E is held."""
        player = self.player  # short name
        if player.zipline is not None:  # already riding
            if not grab_held:  # E was let go
                player.release_zipline()  # drop off
            return  # nothing else to check
        if not grab_held or player.on_ground or player.grab_cooldown > 0 or player.dead:  # cannot grab now
            return  # leave
        for zipline in self.groups["ziplines"]:  # look at every cable
            touching = player.hitbox.colliderect(zipline.handle_rect)  # is Dash at the handle?
            arrived = zipline.rect.left <= settings.PLAYER_X  # has the cable reached Dash's x?
            if touching and arrived:  # both true: grab it
                player.grab(zipline)  # hang on
                break  # one cable at a time

    def check_collisions(self):
        """Compare Dash's hitbox with every danger. Shield and Caffeine Rush protect from OBSTACLES only."""
        for obstacle in self.groups["obstacles"]:  # every obstacle on screen
            if not self.player.hitbox.colliderect(obstacle.hitbox):  # the boxes do not touch
                continue  # look at the next obstacle
            if self.effects.rushing:  # Caffeine Rush: smash it!
                self.smash(obstacle)
            elif self.effects.grace > 0:  # the shield just broke: Dash passes through
                continue  # nothing happens
            elif self.effects.has_shield:  # the shield takes the hit
                self.effects.break_shield()  # the shield pops
                self.sound.play("shield")  # NEW
                obstacle.kill()  # and the obstacle is gone
                self.hud.add_popup("Shield saved you!", settings.POWERUPS["shield"]["color"], self.player.rect.midtop)
            else:  # nothing protects Dash
                self.lose("obstacle")  # Dash is hit
                return  # one hit is enough
        if self.player.falling and self.player.rect.top > settings.SCREEN_HEIGHT:  # fell out of the window
            self.lose("gap")  # Dash fell into a hole

    def smash(self, obstacle):
        """Caffeine Rush: remove the obstacle and give +25 points (times the multipliers)."""
        obstacle.kill()  # gone
        self.sound.play("smash")  # NEW
        self.score.add_points(settings.RUSH_SMASH_POINTS)  # +25 x level multiplier x Dean's List
        shown = int(settings.RUSH_SMASH_POINTS * self.score.multiplier * self.score.bonus_multiplier)  # the number to show
        self.hud.add_popup(f"+{shown}", (200, 140, 20), obstacle.rect.midtop)  # floats up from the obstacle

    def lose(self, reason):
        """Dash lost. Show the hit picture and end the run."""
        self.player.die()  # Dash: hit picture, no more input
        self.sound.play("hit")  # NEW: crash!
        self.player.update_state(False)  # refresh his box and picture right now
        self.player.update_animation(self.speed)  # choose the 'hit' picture
        self.over_reason = reason  # remember why
        self.end_run()  # close the run

    def end_run(self):
        """Close the run: save the high score, then freeze for a moment before the Game Over screen."""
        if self.over:  # already ended
            return  # do it only once
        self.over = True  # the world freezes (update_run() stops early)
        self.new_record = self.highscores.submit(self.level_key, self.score.total)  # saves if it is a record
        self.caught_timer = settings.CAUGHT_TIME  # NEW: 1 second to see what hit Dash

    # ================================================================== draw
    def draw(self):
        """Paint the whole picture, back to front, depending on the state."""
        if self.state in RUN_STATES:  # a run: the world, Dash and the HUD
            self.draw_world()
        else:  # a menu: the city, the road and Dash running in place
            self.draw_menu_background()

        if self.state == "MENU":  # then the screen on top (if any)
            self.menu.draw(self.screen, self.highscores)
        elif self.state == "HOW_TO_PLAY":
            self.how_to_play.draw(self.screen)
        elif self.state == "LEVEL_SELECT":
            self.level_select.draw(self.screen, self.highscores)
        elif self.state == "PAUSED":
            self.pause_screen.draw(self.screen)
        elif self.state == "GAME_OVER":
            self.game_over_screen.draw(self.screen, self)

        self.draw_messages()  # NEW: MUTED sign and short messages, on top of everything
        pygame.display.flip()  # show the finished picture on screen

    def draw_messages(self):
        """NEW: the MUTED sign and a short message like "Screenshot saved", on every screen."""
        if self.sound.muted:  # M was pressed
            draw_text(self.screen, "MUTED (M)", 24, settings.WHITE,
                      (settings.SCREEN_WIDTH - 12, settings.SCREEN_HEIGHT - 30), "topright", shadow=True)
        if self.message_timer > 0:  # a message is showing
            box = pygame.Rect(0, 0, 520, 36)  # a dark strip behind the words, so they are easy to read
            box.center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT - 70)  # just above the power-up timers
            shade = pygame.Surface(box.size, pygame.SRCALPHA)  # see-through picture
            shade.fill((20, 16, 30, 200))  # dark purple, mostly solid
            self.screen.blit(shade, box)
            draw_text(self.screen, self.message, 28, settings.WHITE, box.center, "center", shadow=False)

    def show_message(self, text):
        """NEW: show a short message at the bottom for MESSAGE_TIME frames."""
        self.message = text
        self.message_timer = settings.MESSAGE_TIME

    def take_screenshot(self):
        """NEW: F12 saves the picture on screen as a .png file in the screenshots folder."""
        os.makedirs(settings.SCREENSHOTS_DIR, exist_ok=True)  # make the folder if needed
        name = time.strftime("deadline_dash_%Y-%m-%d_%H-%M-%S.png")  # the date and time = a new name each second
        path = os.path.join(settings.SCREENSHOTS_DIR, name)  # the full file path
        pygame.image.save(self.screen, path)  # write the file
        print("Screenshot saved:", path)  # the full path, in the terminal
        self.show_message("Screenshot saved in the screenshots folder")

    def draw_menu_background(self):
        """Behind the menus: the scrolling city, The Deadline, the road and Dash running."""
        self.background.draw(self.screen)  # sky and city
        draw_deadline(self.screen, self.time)  # The Deadline cloud on the left
        self.ground.draw(self.screen, settings.YEARS[0][4], [])  # the road, with no gaps ([] = empty list)
        image = self.menu_runner.image  # the current running frame
        self.screen.blit(image, image.get_rect(midbottom=(settings.PLAYER_X, settings.GROUND_Y)))  # feet on the road

    def draw_world(self):
        """Everything of a run (this was draw() in Phase 6, without flip and without the old Game Over panel)."""
        self.background.draw(self.screen)  # 1. sky and city
        draw_deadline(self.screen, self.time)  # 2. The Deadline cloud on the left
        self.ground.draw(self.screen, settings.YEARS[self.year][4], self.groups["gaps"])  # 3. road with holes

        for zipline in self.groups["ziplines"]:  # 4. ziplines (cable and poles)
            zipline.draw_extra(self.screen)
        for obstacle in self.groups["obstacles"]:  # 5. ropes and warnings behind the obstacles
            obstacle.draw_extra(self.screen)
        self.groups["obstacles"].draw(self.screen)  # 6. the obstacles themselves
        self.groups["coins"].draw(self.screen)  # coins
        self.groups["drinks"].draw(self.screen)  # energy drinks
        self.groups["powerups"].draw(self.screen)  # power-ups
        if self.effects.rushing and not self.over:  # Caffeine Rush: golden glow BEHIND Dash
            draw_rush_aura(self.screen, self.player.rect, self.time)
        if self.effects.magnet_on and not self.over:  # Study Buddy: Byte trots behind Dash
            draw_byte(self.screen, self.time)
        blink = self.effects.grace > 0 and (self.time // 4) % 2 == 0  # flicker while the shield-break protection lasts
        self.player.draw_puff(self.screen)  # double jump: the cloud ring, behind Dash
        if not blink:  # skip Dash on blink frames
            self.screen.blit(self.player.image, self.player.rect)  # 7. Dash, in front of everything
        if self.effects.has_shield and not self.over:  # the bubble goes IN FRONT of Dash
            draw_shield(self.screen, self.player.rect, self.effects.shield, self.time)
        if self.debug:  # F1 is on
            self.draw_debug()  # 8. show the hitboxes

        self.hud.draw(self.screen, self)  # 9. score panels and the year banner
        if self.debug:  # F1 is on: show technical info under the panel
            fps = round(self.clock.get_fps())  # the real FPS measured by the clock
            draw_text(self.screen, f"FPS: {fps}  speed {self.speed:.1f}", 24, settings.INK, (12, 122), shadow=False)

    def draw_debug(self):
        """F1 view: outlines of every collision area."""
        pygame.draw.rect(self.screen, (0, 220, 0), self.player.hitbox, 2)  # Dash: green
        for obstacle in self.groups["obstacles"]:  # obstacles: red
            pygame.draw.rect(self.screen, (255, 0, 0), obstacle.hitbox, 2)
        for gap in self.groups["gaps"]:  # gaps: orange
            pygame.draw.rect(self.screen, (255, 140, 0), gap.hitbox, 2)
        for zipline in self.groups["ziplines"]:  # zipline handle area: yellow
            pygame.draw.rect(self.screen, (255, 230, 0), zipline.handle_rect, 2)
        if self.effects.magnet_on:  # magnet area: a cyan circle
            pygame.draw.circle(self.screen, (0, 200, 255), self.player.rect.center, settings.MAGNET_RADIUS, 1)
        feet_x = settings.PLAYER_X - settings.FEET_WIDTH // 2  # left edge of the feet
        pygame.draw.rect(self.screen, (0, 200, 255), (feet_x, settings.GROUND_Y - 3, settings.FEET_WIDTH, 6), 2)  # feet: cyan
