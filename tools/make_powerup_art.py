"""
tools/make_powerup_art.py - Draws the three power-up pictures (pixel art).

Run it once from the project folder:  python tools/make_powerup_art.py
It needs Pillow:  pip install pillow
Each picture is a strip of 2 frames (a pulsing glow). Every frame is drawn at
16x16 pixels, then enlarged 2x with no blurring (NEAREST) -> 32x32.
"""

import os  # for folders and paths

from PIL import Image, ImageDraw  # Pillow: drawing pictures in Python

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "images", "items")
os.makedirs(OUT, exist_ok=True)  # make the items folder if it is missing

INK = (34, 30, 40, 255)  # dark outline color


def glow(draw, color, strong):
    """The pulse: a soft ring around the item. 'strong' decides frame 1 or frame 2."""
    alpha = 110 if strong else 50  # brighter in one frame, fainter in the other
    draw.ellipse([0, 0, 15, 15], outline=(*color, alpha))  # the ring
    if strong:  # the bigger pulse also gets four sparkles
        for p in [(1, 1), (14, 1), (1, 14), (14, 14)]:
            draw.point(p, fill=(255, 255, 255, 220))


def draw_shield(d):
    """Extension Request: a blue shield with a white check mark."""
    d.polygon([(3, 2), (12, 2), (12, 8), (8, 13), (3, 8)], fill=(70, 150, 255, 255), outline=INK)  # shield body
    d.polygon([(4, 3), (7, 3), (7, 11), (4, 8)], fill=(120, 190, 255, 255))  # lighter left half
    for p in [(5, 7), (6, 8), (7, 9), (8, 8), (9, 7), (10, 6)]:  # the check mark
        d.point(p, fill=(255, 255, 255, 255))


def draw_magnet(d):
    """Study Buddy: a red horseshoe magnet with silver tips."""
    d.rectangle([3, 3, 5, 10], fill=(230, 80, 80, 255), outline=INK)  # left arm
    d.rectangle([10, 3, 12, 10], fill=(230, 80, 80, 255), outline=INK)  # right arm
    d.rectangle([3, 9, 12, 12], fill=(230, 80, 80, 255), outline=INK)  # the bend at the bottom
    d.rectangle([4, 3, 4, 8], fill=(255, 150, 150, 255))  # shine on the left arm
    d.rectangle([3, 3, 5, 5], fill=(215, 220, 230, 255), outline=INK)  # silver tip (left)
    d.rectangle([10, 3, 12, 5], fill=(215, 220, 230, 255), outline=INK)  # silver tip (right)


def draw_deans(d):
    """Dean's List: a gold star."""
    star = [(8, 1), (10, 6), (15, 6), (11, 9), (12, 14), (8, 11), (4, 14), (5, 9), (1, 6), (6, 6)]  # 10 corners
    d.polygon(star, fill=(250, 200, 40, 255), outline=INK)  # the star
    d.polygon([(8, 3), (9, 6), (7, 6)], fill=(255, 240, 150, 255))  # shine on the top point


def make(name, color, painter):
    """Make powerup_<name>.png: frame 1 (small glow) and frame 2 (big glow) side by side."""
    sheet = Image.new("RGBA", (16 * 2, 16), (0, 0, 0, 0))  # one strip, transparent
    for i in range(2):  # two frames
        frame = Image.new("RGBA", (16, 16), (0, 0, 0, 0))  # empty frame
        d = ImageDraw.Draw(frame)  # the pencil
        glow(d, color, strong=(i == 1))  # the pulse behind the item
        painter(d)  # the item itself
        sheet.paste(frame, (i * 16, 0))  # put the frame into the strip
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(OUT, f"powerup_{name}.png"))  # 2x, save


if __name__ == "__main__":  # only when run directly
    make("shield", (70, 150, 255), draw_shield)
    make("magnet", (230, 80, 80), draw_magnet)
    make("deans", (250, 200, 40), draw_deans)
    print("Saved powerup_shield.png, powerup_magnet.png and powerup_deans.png in", OUT)
