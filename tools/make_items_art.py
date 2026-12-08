"""
tools/make_items_art.py - Draws the coin and energy-drink pictures (pixel art).

Run it once from the project folder:  python tools/make_items_art.py
It needs Pillow:  pip install pillow
Pixel art is drawn small, then enlarged 2x with no blurring (NEAREST).
"""

import os  # for folders and paths

from PIL import Image, ImageDraw  # Pillow: drawing pictures in Python

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "images", "items")
os.makedirs(OUT, exist_ok=True)  # make the items folder if it is missing

GOLD, DARK, LIGHT, INK = (250, 200, 40, 255), (200, 140, 20, 255), (255, 240, 150, 255), (34, 30, 40, 255)


def make_coin():
    """6 frames of 24x24 (drawn at 12x12): a coin that spins by getting thinner and wider."""
    widths = [12, 10, 6, 2, 6, 10]  # how wide the coin looks in each frame
    sheet = Image.new("RGBA", (12 * 6, 12), (0, 0, 0, 0))  # one strip, transparent
    for i, w in enumerate(widths):  # one frame at a time
        frame = Image.new("RGBA", (12, 12), (0, 0, 0, 0))  # empty frame
        d = ImageDraw.Draw(frame)  # the pencil
        left = (12 - w) // 2  # center the coin
        d.ellipse([left, 0, left + w - 1, 11], fill=GOLD, outline=INK)  # coin body with outline
        if w >= 6:  # wide enough to show details
            d.ellipse([left + 2, 2, left + w - 3, 9], outline=DARK)  # inner ring
            d.point((left + 2, 3), fill=LIGHT)  # shine
            d.point((left + 3, 2), fill=LIGHT)  # shine
        sheet.paste(frame, (i * 12, 0))  # put the frame into the strip
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(OUT, "coin.png"))  # 2x, save


def make_drink():
    """One picture, 20x32 (drawn at 10x16): a blue energy-drink can with a lightning bolt."""
    img = Image.new("RGBA", (10, 16), (0, 0, 0, 0))  # empty picture
    d = ImageDraw.Draw(img)  # the pencil
    d.rectangle([1, 2, 8, 14], fill=(40, 170, 230, 255), outline=INK)  # blue can
    d.rectangle([2, 0, 7, 2], fill=(200, 205, 215, 255), outline=INK)  # silver top
    d.rectangle([1, 12, 8, 14], fill=(30, 130, 190, 255))  # darker bottom
    for p in [(5, 4), (4, 6), (5, 7), (4, 9), (5, 10)]:  # a zig-zag lightning bolt
        d.point(p, fill=(255, 235, 90, 255))
    d.point((6, 4), fill=(255, 235, 90, 255))
    d.point((3, 9), fill=(255, 235, 90, 255))
    img.resize((20, 32), Image.NEAREST).save(os.path.join(OUT, "energy_drink.png"))  # 2x, save


if __name__ == "__main__":  # only when run directly
    make_coin()
    make_drink()
    print("Saved coin.png and energy_drink.png in", OUT)
