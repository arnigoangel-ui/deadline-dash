"""
tools/make_uniform_art.py - Redraws Dash wearing the school uniform.

Uniform: light-blue polo with dark navy collar and sleeve trim, an ID lace
with an ID card, navy pants and black shoes.

HOW TO USE (from the DeadlineDash folder):
    python -m pip install pillow          (only once)
    python tools/make_uniform_art.py

It REPLACES the pictures in assets/images/player/ (same file names, same
frame sizes), so the game code does not change. Back up that folder first.

Change CHARACTER below to "girl" or "boy".
"""

import os

from PIL import Image, ImageDraw

CHARACTER = "girl"   # "girl" or "boy"
SCALE = 2            # every dot becomes 2x2 pixels (the chunky pixel-art look)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "player")

# --- Uniform colors (Red, Green, Blue, Alpha) ---------------------------------
CLEAR = (0, 0, 0, 0)
SKIN = (236, 190, 150, 255)
HAIR = (30, 24, 26, 255)
SHIRT = (150, 205, 240, 255)        # light-blue polo
SHIRT_SHADE = (112, 170, 215, 255)  # its shadow side
TRIM = (32, 52, 104, 255)           # dark navy collar and sleeve trim
LACE = (32, 52, 104, 255)           # navy ID lace
ID_CARD = (250, 250, 250, 255)      # white ID card
ID_TOP = (60, 110, 200, 255)        # blue band on the ID card
PATCH = (250, 210, 80, 255)         # small patch on the chest (no logo)
PANTS = (36, 48, 92, 255)           # navy pants
PANTS_BACK = (26, 34, 66, 255)      # back leg, a little darker
SHOE = (28, 28, 34, 255)            # black shoes
SOLE = (110, 110, 120, 255)
BAG = (88, 92, 104, 255)            # gray backpack, so the blue uniform stands out
BAG_LIGHT = (128, 132, 146, 255)
PAPER = (250, 250, 245, 255)
EYE = (20, 20, 24, 255)


def new(w, h):
    img = Image.new("RGBA", (w, h), CLEAR)
    return img, ImageDraw.Draw(img)


def box(d, x, y, w, h, color):
    """Fill a w x h block whose top-left dot is (x, y)."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=color)


OUTLINE = (34, 30, 40, 255)          # dark outline so Dash stands out on blue skies


def add_outline(img):
    """Paint a 1-dot dark border around everything that is not see-through."""
    w, h = img.size
    src = img.load()
    out = img.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:  # an empty dot...
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0:  # ...next to a drawn dot
                        dst[x, y] = OUTLINE
                        break
    return out


def save(frames, name):
    """Outline each frame, put them side by side (a sprite sheet), enlarge 2x and save."""
    frames = [add_outline(frame) for frame in frames]
    w, h = frames[0].size
    sheet = Image.new("RGBA", (w * len(frames), h), CLEAR)
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * w, 0))
    sheet = sheet.resize((sheet.width * SCALE, sheet.height * SCALE), Image.NEAREST)
    os.makedirs(OUT, exist_ok=True)
    sheet.save(os.path.join(OUT, name))
    print(f"  saved player/{name}: {len(frames)} frame(s) of {w * SCALE}x{h * SCALE}")


# --- Body parts ---------------------------------------------------------------
def leg(d, hip, knee, foot, color):
    d.line([hip, knee], fill=color, width=3)
    d.line([knee, foot], fill=color, width=3)
    fx, fy = foot
    box(d, fx - 1, fy + 1, 5, 2, SHOE)
    box(d, fx - 1, fy + 3, 5, 1, SOLE)


def arm(d, shoulder, hand, sleeve_color):
    """Short sleeve near the shoulder (with a navy cuff), then a bare forearm."""
    sx, sy = shoulder
    hx, hy = hand
    elbow = (round(sx + (hx - sx) * 0.45), round(sy + (hy - sy) * 0.45))
    d.line([elbow, hand], fill=SKIN, width=2)
    d.line([shoulder, elbow], fill=sleeve_color, width=3)
    box(d, elbow[0] - 1, elbow[1], 2, 1, TRIM)  # sleeve trim
    box(d, hx - 1, hy - 1, 2, 2, SKIN)          # hand


def head(d, x, y, face="normal"):
    """x, y = top-left of the face. Hair depends on CHARACTER."""
    box(d, x, y, 7, 7, SKIN)
    if CHARACTER == "girl":
        box(d, x - 1, y - 2, 8, 3, HAIR)        # top of the head
        box(d, x + 4, y + 1, 3, 1, HAIR)        # bangs
        box(d, x - 2, y, 3, 8, HAIR)            # hair down to the shoulders
        box(d, x - 1, y + 1, 2, 3, HAIR)
    else:
        box(d, x - 1, y - 1, 8, 3, HAIR)        # short hair
        box(d, x - 1, y + 2, 2, 2, HAIR)
        box(d, x + 5, y - 1, 2, 1, HAIR)        # a little spike in front
    if face == "hit":
        d.point([(x + 4, y + 3), (x + 6, y + 3), (x + 5, y + 4), (x + 4, y + 5), (x + 6, y + 5)], fill=EYE)
    else:
        box(d, x + 5, y + 3, 1, 2, EYE)
        if CHARACTER == "girl":
            d.point((x + 6, y + 2), fill=EYE)    # eyelash


def torso(d, x=9, y=11):
    """Backpack, polo shirt, navy collar, ID lace and ID card."""
    box(d, x - 4, y, 4, 8, BAG)                  # backpack
    box(d, x - 4, y, 4, 2, BAG_LIGHT)
    box(d, x - 4, y - 2, 2, 2, PAPER)            # papers sticking out
    box(d, x - 2, y - 3, 1, 3, PAPER)
    box(d, x, y, 7, 9, SHIRT)                    # polo shirt
    box(d, x, y + 1, 2, 8, SHIRT_SHADE)          # shadow on the back side
    box(d, x + 1, y, 5, 1, TRIM)                 # navy collar
    d.point((x + 3, y + 1), fill=TRIM)           # collar V
    box(d, x + 3, y - 1, 3, 1, SKIN)             # neck
    d.line([(x + 2, y + 1), (x + 3, y + 4)], fill=LACE)  # ID lace, left side
    d.line([(x + 4, y + 1), (x + 3, y + 4)], fill=LACE)  # ID lace, right side
    box(d, x + 2, y + 5, 3, 3, ID_CARD)          # ID card
    box(d, x + 2, y + 5, 3, 1, ID_TOP)
    d.point((x + 6, y + 2), fill=PATCH)          # small chest patch
    box(d, x, y + 8, 7, 1, SHIRT_SHADE)          # shirt hem


def runner(front_leg, back_leg, front_hand, back_hand, face="normal", arms_up=False):
    """One standing/running/jumping frame (24 x 32)."""
    img, d = new(24, 32)
    hip = (12, 20)
    leg(d, hip, back_leg[0], back_leg[1], PANTS_BACK)
    if arms_up:
        arm(d, (11, 12), back_hand, SHIRT_SHADE)
        arm(d, (14, 12), front_hand, SHIRT)
    else:
        arm(d, (12, 12), back_hand, SHIRT_SHADE)
    torso(d)
    head(d, 10, 3, face)
    leg(d, hip, front_leg[0], front_leg[1], PANTS)
    if not arms_up:
        arm(d, (12, 12), front_hand, SHIRT)
    return img


def make_player():
    run = [
        runner(((15, 23), (18, 27)), ((10, 24), (7, 26)), (8, 17), (16, 16)),
        runner(((14, 23), (15, 28)), ((10, 24), (8, 27)), (9, 17), (15, 17)),
        runner(((13, 23), (12, 28)), ((12, 22), (10, 25)), (12, 18), (12, 18)),
        runner(((10, 24), (7, 26)), ((15, 23), (18, 27)), (16, 16), (8, 17)),
        runner(((10, 24), (8, 27)), ((14, 23), (15, 28)), (15, 17), (9, 17)),
        runner(((12, 22), (10, 25)), ((13, 23), (12, 28)), (12, 18), (12, 18)),
    ]
    save(run, "run.png")
    save([runner(((15, 21), (14, 26)), ((11, 23), (8, 27)), (16, 8), (8, 14)),
          runner(((14, 23), (16, 28)), ((11, 24), (9, 28)), (16, 14), (8, 12))], "jump.png")
    save([runner(((13, 24), (14, 28)), ((11, 24), (10, 28)), (14, 1), (11, 1), arms_up=True),
          runner(((15, 24), (17, 27)), ((12, 24), (12, 28)), (14, 1), (11, 1), arms_up=True)], "zipline.png")
    save([runner(((16, 23), (19, 27)), ((9, 24), (6, 27)), (19, 10), (5, 10), face="hit")], "hit.png")

    # Ducking: 24 x 19 (48 x 38 in the game)
    duck = []
    for front, back in [(((16, 14), (17, 16)), ((9, 15), (7, 16))),
                        (((15, 15), (13, 16)), ((10, 14), (11, 16)))]:
        img, d = new(24, 19)
        hip = (12, 13)
        leg(d, hip, back[0], back[1], PANTS_BACK)
        box(d, 4, 7, 5, 6, BAG)
        box(d, 4, 7, 5, 2, BAG_LIGHT)
        box(d, 8, 8, 9, 6, SHIRT)
        box(d, 8, 9, 2, 5, SHIRT_SHADE)
        box(d, 12, 8, 4, 1, TRIM)                # collar
        box(d, 13, 10, 3, 3, ID_CARD)            # ID card swinging forward
        box(d, 13, 10, 3, 1, ID_TOP)
        head(d, 12, 2)
        leg(d, hip, front[0], front[1], PANTS)
        arm(d, (12, 9), (17, 12), SHIRT)
        duck.append(img)
    save(duck, "duck.png")

    # Sliding: 32 x 12 (64 x 24 in the game), feet first
    img, d = new(32, 12)
    box(d, 0, 10, 2, 1, SOLE)                    # dust
    box(d, 2, 9, 1, 1, SOLE)
    box(d, 1, 6, 6, 4, BAG)
    box(d, 6, 5, 9, 5, SHIRT)
    box(d, 6, 8, 9, 2, SHIRT_SHADE)
    box(d, 7, 5, 3, 1, TRIM)                     # collar
    box(d, 11, 6, 3, 2, ID_CARD)
    d.line([(8, 5), (4, 1)], fill=SKIN, width=2)  # arm up behind
    box(d, 7, 4, 2, 1, SHIRT)                    # sleeve
    box(d, 3, 1, 6, 6, SKIN)                     # head
    box(d, 2, 0, 7, 2, HAIR)
    if CHARACTER == "girl":
        box(d, 1, 1, 2, 6, HAIR)
    box(d, 7, 3, 1, 2, EYE)
    box(d, 14, 8, 11, 3, PANTS)                  # legs forward
    box(d, 25, 7, 4, 3, SHOE)
    box(d, 25, 10, 4, 1, SOLE)
    save([img], "slide.png")


if __name__ == "__main__":
    print(f"Drawing Dash in uniform ({CHARACTER})...")
    make_player()
    print("Done. Run the game to see the new look: python main.py")
