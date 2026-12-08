"""
src/utils.py - Small helpers used everywhere: loading images safely
and cutting sprite sheets into frames.
(Later phases add text-drawing helpers to this file.)
"""

import os  # for building file paths

import pygame  # the game library

import settings  # our constants (IMAGES_DIR)


def load_image(relative_path, fallback_size=(32, 32), fallback_color=(255, 0, 255)):
    """Load an image from assets/images. If it is missing, return a colored box
    instead of crashing, so the game still runs while art is unfinished."""
    path = os.path.join(settings.IMAGES_DIR, relative_path)  # full path to the file
    try:
        return pygame.image.load(path).convert_alpha()  # load it, keep transparency
    except (pygame.error, FileNotFoundError):  # the file is missing or broken
        print(f"[warning] missing image: {relative_path} - using a placeholder box")
        surface = pygame.Surface(fallback_size, pygame.SRCALPHA)  # empty see-through picture
        surface.fill(fallback_color)  # paint it with a solid color
        return surface  # give back the box


def load_frames(relative_path, frame_width, fallback_size=(32, 32), fallback_color=(255, 0, 255)):
    """Cut a horizontal sprite sheet into a list of frames.

    A sheet 288 px wide with frame_width 48 holds 288 // 48 = 6 frames.
    """
    sheet = load_image(relative_path, fallback_size, fallback_color)  # the whole strip
    count = max(1, sheet.get_width() // frame_width)  # how many frames fit in it
    height = sheet.get_height()  # every frame is as tall as the strip
    frames = []  # the list we will fill
    for i in range(count):  # once for each frame
        frame = pygame.Surface((frame_width, height), pygame.SRCALPHA)  # empty see-through frame
        frame.blit(  # copy one slice of the strip into it
            sheet, (0, 0),  # draw the strip at the top-left of the frame
            pygame.Rect(i * frame_width, 0, frame_width, height),  # only this slice
        )
        frames.append(frame)  # add the finished frame to the list
    return frames  # the list of pictures


_font_cache = {}  # Fonts are slow to create, so we keep each size we make


def get_font(size):
    """Return Pygame's built-in font at this size (created once, then reused)."""
    if size not in _font_cache:  # we have not made this size yet
        _font_cache[size] = pygame.font.Font(None, size)  # make it and remember it
    return _font_cache[size]  # give back the saved font


def draw_text(surface, text, size, color, pos, anchor="topleft", shadow=False):
    """Draw text and return its rectangle.

    anchor says which point of the text sits at pos: "topleft", "center",
    "midtop", "topright"... (any pygame.Rect position name).
    """
    font = get_font(size)  # the font of this size
    if shadow:  # a dark copy behind the text makes it easy to read
        shadow_image = font.render(str(text), True, settings.INK)  # text picture in dark color
        shadow_rect = shadow_image.get_rect(**{anchor: (pos[0] + 2, pos[1] + 2)})  # 2 px down-right
        surface.blit(shadow_image, shadow_rect)  # stamp the shadow first
    image = font.render(str(text), True, color)  # the real text picture
    rect = image.get_rect(**{anchor: pos})  # place it using the chosen anchor
    surface.blit(image, rect)  # stamp the text
    return rect  # tell the caller where the text ended up