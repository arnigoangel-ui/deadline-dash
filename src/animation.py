"""
src/animation.py - The Animation class: the heart of 2D animation.

2D animation is a flipbook. An Animation holds a list of frames (images)
and shows each one for a few game frames before moving to the next.

Example: 6 run frames, each shown for 5 game frames
-> one full run cycle every 30 game frames = 2 cycles per second at 60 FPS.
"""


class Animation:
    """Plays a list of images in order, one after another."""

    def __init__(self, frames, frame_duration=6, loop=True):
        self.frames = frames                  # list of pygame Surfaces (the pictures)
        self.frame_duration = frame_duration  # game frames to show each image
        self.loop = loop                      # start again at the end?
        self.timer = 0                        # counts game frames
        self.index = 0                        # which image we are showing

    def reset(self):
        """Go back to the first image (used when Dash changes action)."""
        self.timer = 0                        # clear the counter
        self.index = 0                        # back to picture number 0

    def update(self, speed=1.0):
        """Move the animation forward by one game frame.

        speed > 1 plays faster (Dash's legs move faster when the game is faster).
        """
        self.timer += speed                                # count this frame
        while self.timer >= self.frame_duration:           # time to change picture?
            self.timer -= self.frame_duration              # start counting again
            if self.index < len(self.frames) - 1:          # not on the last picture yet
                self.index += 1                            # show the next picture
            elif self.loop:                                # on the last one, and looping
                self.index = 0                             # jump back to the first

    @property
    def image(self):
        """The image to draw right now."""
        return self.frames[self.index]        # pick the current picture from the list

    @property
    def finished(self):
        """True when a non-looping animation reached its last image."""
        return not self.loop and self.index == len(self.frames) - 1
