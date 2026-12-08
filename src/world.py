"""
src/world.py - WorldObject: the parent class of everything that scrolls.

Dash never really moves to the right. Instead, every obstacle, gap and
zipline moves LEFT by the game speed each frame. Putting that code in one
parent class means every child gets it for free (this is inheritance).
"""

import pygame  # the game library


class WorldObject(pygame.sprite.Sprite):
    """A sprite that moves left with the world and removes itself off-screen."""

    def __init__(self, x, y, image=None, size=(32, 32)):
        """x, y = top-left corner. Give an image, or a size for an empty one."""
        super().__init__()  # set up the Sprite parent class
        if image is None:  # no picture given
            image = pygame.Surface(size, pygame.SRCALPHA)  # make an empty see-through one
        self.image = image  # the picture to draw
        self.rect = self.image.get_rect(topleft=(round(x), round(y)))  # its box on the screen
        self.x = float(x)  # exact position; rect.x can only hold whole pixels

    def scroll(self, speed):
        """Move left by the game speed; delete this object once it is off-screen."""
        self.x -= speed  # move the exact position left
        self.rect.x = round(self.x)  # copy it to the box (rounded)
        if self.rect.right < -100:  # completely past the left edge
            self.kill()  # removes it from every sprite group

    def update(self, speed):
        """Called once per frame by the sprite group."""
        self.scroll(speed)  # a plain WorldObject only scrolls

    @property
    def hitbox(self):
        """The area that counts for collisions: a little smaller than the picture,
        so near-misses feel fair. (Used in Phase 4.)"""
        return self.rect.inflate(-6, -6)  # shrink 3 px on every side