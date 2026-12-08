"""
src/player.py - The Player class: Dash, the running student.

Dash stays at the same x on the screen. The player only changes Dash's
height (jumping, falling) and shape (standing, ducking, sliding).
Each action has its own Animation, chosen every frame by update_state().

Phase 4 version: movement and animation, plus a hitbox, falling into gaps,
riding ziplines and a "hit" pose. Power-ups are added in Phase 6.
Phase 7: the double jump (press jump again in the air) and its cloud ring.
"""

import pygame  # the game library

import settings  # our constants
from src.animation import Animation  # the flipbook class
from src.utils import load_frames  # cuts sprite sheets into frames


class Player(pygame.sprite.Sprite):
    """Dash: physics, actions, animations and collision areas."""

    def __init__(self):
        """Runs once: load the pictures and set the starting values."""
        super().__init__()  # set up the Sprite parent class
        # --- 2D animations: one per action (sprite sheet, frame width, speed) ---
        self.animations = {
            "run": Animation(load_frames("player/run.png", 48, settings.STAND_SIZE, settings.RED), 5),
            "jump": Animation(load_frames("player/jump.png", 48, settings.STAND_SIZE, settings.RED), 1, loop=False),
            "duck": Animation(load_frames("player/duck.png", 48, settings.DUCK_SIZE, settings.RED), 6),
            "slide": Animation(load_frames("player/slide.png", 64, settings.SLIDE_SIZE, settings.RED), 6),
            "zipline": Animation(load_frames("player/zipline.png", 48, settings.STAND_SIZE, settings.RED), 10),  # NEW
            "hit": Animation(load_frames("player/hit.png", 48, settings.STAND_SIZE, settings.RED), 1),  # NEW
        }
        self.state = "run"  # what Dash is doing right now
        self.image = self.animations["run"].image  # the picture to draw
        self.rect = self.image.get_rect(midbottom=(settings.PLAYER_X, settings.GROUND_Y))  # box around Dash

        # --- Physics ---
        self.y = float(settings.GROUND_Y)  # where Dash's feet are (a decimal, for smooth motion)
        self.vel_y = 0.0                   # vertical speed (negative = going up)
        self.on_ground = True              # True while Dash stands on the road

        # --- Actions ---
        self.slide_timer = 0     # frames left in the current slide (0 = not sliding)
        self.slide_cooldown = 0  # frames left before Dash may slide again

        # --- NEW in Phase 4 ---
        self.falling = False        # True once Dash has dropped into a gap (no way back)
        self.zipline = None         # the Zipline Dash is riding (None = not riding)
        self.grab_cooldown = 0      # frames before Dash may grab a zipline again
        self.dead = False           # True after Dash loses

        # --- NEW in Phase 7: double jump ---
        self.air_jumps = 0           # extra jumps left while in the air
        self.puff_timer = 0          # frames left to show the cloud ring
        self.puff_x = 0              # where the cloud ring is (x)
        self.puff_y = 0              # where the cloud ring is (y)

    # ------------------------------------------------------------------ hitbox
    @property
    def hitbox(self):
        """The area that counts for collisions: smaller than the picture, so
        near-misses feel fair. (inflate with negative numbers shrinks the box.)"""
        return self.rect.inflate(-settings.HITBOX_SHRINK[0], -settings.HITBOX_SHRINK[1])  # shrink around the center

    # ------------------------------------------------------------------ actions
    def jump(self):
        """Start a jump. Returns True if Dash actually jumped."""
        if self.double_jump():  # NEW: already in the air? try the double jump first
            return True
        if self.on_ground:  # NEW: a jump from the street...
            self.air_jumps = settings.AIR_JUMPS  # ...comes with one double jump
        if self.on_ground and self.slide_timer == 0 and not self.dead:  # only from the ground, not mid-slide
            self.vel_y = settings.JUMP_SPEED  # shoot upward
            self.on_ground = False  # Dash has left the ground
            return True  # the jump happened
        return False  # the jump was not allowed

    def double_jump(self):
        """NEW in Phase 7: jump again while in the air. Returns True if it happened."""
        if self.on_ground or self.dead or self.zipline is not None:
            return False  # on the street (normal jump), caught, or hanging on a cable
        if self.rect.bottom > settings.GROUND_Y:
            return False  # feet already below the street = inside a gap, too late
        if self.air_jumps <= 0:
            return False  # the double jump is used up
        self.air_jumps -= 1  # use it up
        self.vel_y = settings.DOUBLE_JUMP_SPEED  # a fresh push upward
        self.puff_timer = settings.PUFF_TIME  # show the cloud ring...
        self.puff_x, self.puff_y = self.rect.midbottom  # ...where Dash's feet are now
        return True

    def release_jump(self):
        """Letting go of jump early cuts the upward speed: tap = small hop."""
        if self.vel_y < 0:  # only while still going up
            self.vel_y *= settings.JUMP_CUT  # keep half of the upward speed

    def slide(self):
        """Start a slide if Dash is running and the cooldown is over."""
        if self.on_ground and self.slide_timer == 0 and self.slide_cooldown == 0 and not self.dead:
            self.slide_timer = settings.SLIDE_TIME  # start the slide countdown
            return True  # the slide happened
        return False  # the slide was not allowed

    # ------------------------------------------------------------------ zipline (NEW)
    def grab(self, zipline):
        """Hang on a zipline's handle."""
        self.zipline = zipline  # remember which cable we are riding
        self.vel_y = 0.0  # stop falling or rising
        self.on_ground = False  # we are in the air
        self.air_jumps = settings.AIR_JUMPS  # NEW: after a cable, Dash gets the double jump back

    def release_zipline(self):
        """Let go of the cable. Gravity takes over again."""
        self.zipline = None  # not riding anymore
        self.vel_y = 0.0  # start the fall gently
        self.grab_cooldown = settings.ZIPLINE_COOLDOWN  # wait a moment before grabbing again

    def ride_zipline(self):
        """Follow the cable's height. The cable scrolls left; Dash stays at x = 150."""
        cable_y = self.zipline.cable_y_at(settings.PLAYER_X)  # cable height right above Dash
        if cable_y is None:  # the cable ended
            self.release_zipline()  # let go
            return  # nothing more to do this frame
        self.y = cable_y + settings.ZIPLINE_HANG  # feet hang below the cable

    # ------------------------------------------------------------------ dying (NEW)
    def die(self):
        """Dash lost: show the 'hit' picture and stop reacting to keys."""
        self.dead = True  # jump() and slide() now refuse
        self.zipline = None  # let go of any cable

    # ------------------------------------------------------------------ update
    def update(self, speed, duck_held, gaps=()):
        """Move Dash for one frame. duck_held is True while the duck key is down.
        gaps is the sprite group of holes in the road (new in Phase 4)."""
        if self.puff_timer > 0:  # NEW: the double jump cloud ring is showing
            self.puff_timer -= 1  # count down
            self.puff_x -= speed  # the ring stays behind while the world scrolls left

        if self.zipline is not None:  # riding a cable
            self.ride_zipline()  # the cable decides Dash's height
        else:  # normal movement
            self.apply_gravity(duck_held)  # pull Dash down and move him
            self.check_ground(gaps)  # stop him at the road (unless there is a hole)

        if self.grab_cooldown > 0:  # still waiting to grab again
            self.grab_cooldown -= 1  # one frame less

        # Slide timer and cooldown
        if self.slide_timer > 0:  # a slide is running
            self.slide_timer -= 1  # one frame less
            if self.slide_timer == 0 or not self.on_ground:  # the slide ended
                self.slide_timer = 0  # make sure it is zero
                self.slide_cooldown = settings.SLIDE_COOLDOWN  # start the wait
        elif self.slide_cooldown > 0:  # waiting to slide again
            self.slide_cooldown -= 1  # one frame less

        self.update_state(duck_held)  # choose the action and the box size
        self.update_animation(speed)  # choose the picture

    def apply_gravity(self, duck_held):
        """Gravity changes the speed; the speed changes the height."""
        gravity = settings.GRAVITY  # normal gravity
        if duck_held and not self.on_ground:  # ducking in the air
            gravity *= settings.FAST_FALL  # fall faster
        self.vel_y += gravity  # gravity makes the speed point more downward
        self.y += self.vel_y  # move Dash by his speed

    def is_over_gap(self, gaps):
        """True if a hole is under Dash's feet (only the middle of his feet counts)."""
        feet_left = settings.PLAYER_X - settings.FEET_WIDTH // 2  # left edge of the feet
        feet_right = settings.PLAYER_X + settings.FEET_WIDTH // 2  # right edge of the feet
        for gap in gaps:  # check every hole on screen
            if gap.hitbox.left < feet_right and gap.hitbox.right > feet_left:  # the hole overlaps the feet
                return True  # yes, there is a hole under Dash
        return False  # solid road

    def check_ground(self, gaps):
        """Land on the road when Dash falls to it - unless there is a hole."""
        if self.falling:  # already dropping into a hole: no landing, no way back
            self.on_ground = False  # not standing on anything
            return  # skip the rest
        if self.y >= settings.GROUND_Y and self.vel_y >= 0:  # feet reached the road level
            if self.is_over_gap(gaps):  # but the road is missing here!
                self.on_ground = False  # nothing to stand on
                if self.y > settings.GROUND_Y + settings.GAP_SINK_LIMIT:  # sunk far enough
                    self.falling = True  # Dash is falling for good
            else:  # solid road below
                self.y = settings.GROUND_Y  # put the feet exactly on the road
                self.vel_y = 0  # stop falling
                self.on_ground = True  # Dash is standing again
        else:  # above the road
            self.on_ground = False  # still in the air

    def update_state(self, duck_held):
        """Pick the action (and its size) for this frame."""
        if self.dead:  # lost
            new_state, size = "hit", settings.STAND_SIZE
        elif self.zipline is not None:  # hanging on a cable
            new_state, size = "zipline", settings.STAND_SIZE
        elif not self.on_ground:  # in the air
            new_state, size = "jump", settings.STAND_SIZE
        elif self.slide_timer > 0:  # sliding
            new_state, size = "slide", settings.SLIDE_SIZE
        elif duck_held:  # ducking on the ground
            new_state, size = "duck", settings.DUCK_SIZE
        else:  # nothing special: run
            new_state, size = "run", settings.STAND_SIZE

        if new_state != self.state:  # the action changed
            self.state = new_state  # remember the new action
            self.animations[new_state].reset()  # start its flipbook from page 1

        self.rect = pygame.Rect(0, 0, size[0], size[1])  # a box of the right size
        self.rect.midbottom = (settings.PLAYER_X, round(self.y))  # feet at (x, y)

    def update_animation(self, speed):
        """Choose which picture of the current animation to show."""
        animation = self.animations[self.state]  # the flipbook for this action
        if self.state == "jump":  # the jump picture depends on direction, not time
            animation.index = 0 if self.vel_y < 0 else 1  # going up / coming down
        elif self.state == "hit":  # the hit picture never changes
            animation.index = 0  # always the first (only) picture
        else:  # other actions play like a normal flipbook
            animation.update(speed / 6)  # legs move faster when the world is faster
        self.image = animation.image  # remember the picture to draw

    # ------------------------------------------------------------------ double jump ring (NEW in Phase 7)
    def draw_puff(self, surface):
        """A small white ring that grows where Dash pushed off the air."""
        if self.puff_timer <= 0:
            return  # nothing to draw
        age = settings.PUFF_TIME - self.puff_timer  # frames since the double jump: 1, 2, 3 ...
        ring = pygame.Rect(0, 0, 26 + age * 3, 8 + age)  # wider and taller every frame
        ring.center = (round(self.puff_x), self.puff_y)  # where Dash's feet were
        pygame.draw.ellipse(surface, settings.WHITE, ring, 3 if age < 8 else 2)  # thinner at the end