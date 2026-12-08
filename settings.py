"""
settings.py - Every constant of Deadline Dash lives here.

Change numbers in this file instead of inside the classes.
Speeds are in pixels per FRAME, and the game runs at 60 frames per second.
"""

import os  # lets us build file paths that work on any computer

# --- Paths --------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # the folder that holds this file
IMAGES_DIR = os.path.join(BASE_DIR, "assets", "images")  # DeadlineDash/assets/images

# --- Window -------------------------------------------------------------
TITLE = "Deadline Dash"      # text shown in the window's title bar
SCREEN_WIDTH = 960           # window width in pixels
SCREEN_HEIGHT = 540          # window height in pixels
FPS = 60                     # frames per second the game aims for

# --- World --------------------------------------------------------------
GROUND_Y = 460               # y of the top of the ground (0 is the top of the window)
PIXELS_PER_METER = 40        # 40 pixels travelled = 1 meter
SPEED_STEP_DISTANCE = 250    # the game speeds up every 250 m
GRADUATION_DISTANCE = 5000   # meters (the speed stops rising here)
GRADUATION_BONUS = 1000      # points added when Dash graduates
SPAWN_X = SCREEN_WIDTH + 40  # new things appear just past the right edge
START_DELAY = 3 * FPS        # nothing spawns in the first 3 seconds

# --- Player -------------------------------------------------------------
PLAYER_X = 150               # Dash always stays at this x
STAND_SIZE = (48, 64)        # width, height while running or jumping
DUCK_SIZE = (48, 38)         # width, height while ducking
SLIDE_SIZE = (64, 24)        # width, height while sliding
GRAVITY = 0.8                # speed added to the fall every frame
JUMP_SPEED = -16             # starting jump speed (negative = up)
JUMP_CUT = 0.5               # releasing jump early keeps only half the upward speed
FAST_FALL = 2.5              # ducking in the air multiplies gravity
SLIDE_TIME = 36              # frames a slide lasts (0.6 s)
SLIDE_COOLDOWN = 60          # frames to wait before sliding again (1 s)

# --- Collisions (Phase 4) -----------------------------------------------
HITBOX_SHRINK = (16, 10)     # Dash's hitbox is this much smaller than his picture (width, height)
FEET_WIDTH = 16              # only the middle 16 px of Dash's feet decide if he falls into a gap
GAP_SINK_LIMIT = 6           # sinking this many px below the road = Dash is really falling
ZIPLINE_HANG = 56            # how far Dash's feet hang below the cable (pixels)
ZIPLINE_COOLDOWN = 30        # frames before Dash may grab a zipline again after letting go

# --- Scoring and items (Phase 5) ----------------------------------------
COIN_POINTS = 10             # points for one coin (before the multiplier)
DRINK_ENERGY = 20            # energy from one energy drink
ENERGY_MAX = 100             # the energy meter holds this much
GRADUATE_LABEL = "Graduate School"  # the year name shown after graduating
BANNER_TIME = 150            # frames a year banner stays on screen (2.5 s)
DATA_DIR = os.path.join(BASE_DIR, "data")  # folder for save files
HIGHSCORE_FILE = os.path.join(DATA_DIR, "highscore.json")  # best score of each level

# --- Power-ups (Phase 6) --------------------------------------------------
SHIELD_TIME = 10 * FPS       # Extension Request: the shield lasts 10 s (or until it is hit)
MAGNET_TIME = 8 * FPS        # Study Buddy: the coin magnet lasts 8 s
MAGNET_RADIUS = 200          # coins closer than this (pixels) to Dash fly toward him
MAGNET_PULL = 14             # how fast a pulled coin flies (pixels per frame)
DEANS_TIME = 10 * FPS        # Dean's List: double points for 10 s
DEANS_MULTIPLIER = 2.0       # the extra multiplier during Dean's List
RUSH_TIME = 5 * FPS          # Caffeine Rush lasts 5 s
RUSH_SPEED_BONUS = 3         # extra world speed (px per frame) during Caffeine Rush
RUSH_SMASH_POINTS = 25       # points for each obstacle smashed during Caffeine Rush
SHIELD_GRACE = 45            # frames Dash cannot be hurt right after a shield breaks (0.75 s)
POPUP_TIME = 50              # frames a floating "+25" text stays on screen
POWERUP_ORDER = ["shield", "magnet", "deans"]  # the three power-ups that appear on the road
POWERUPS = {  # name, short HUD label, color (used if the picture file is missing)
    "shield": {"name": "Extension Request", "label": "SHIELD", "color": (70, 150, 255)},
    "magnet": {"name": "Study Buddy", "label": "MAGNET", "color": (230, 80, 80)},
    "deans": {"name": "Dean's List", "label": "x2 POINTS", "color": (250, 200, 40)},
}

# --- Levels (difficulty modes) ---------------------------------------------
# Each level is just a dictionary of numbers. Add a new one here to add a level.
LEVEL_ORDER = ["prelims", "midterms", "finals"]  # the order they appear in the menu
LEVELS = {
    "prelims": {  # EASY
        "name": "Prelims", "difficulty": "Easy", "color": (70, 170, 90),
        "start_speed": 5.0, "speed_step": 0.3, "max_speed": 11.0,  # px per frame
        "start_gap": 1.9, "gap_step": 0.04, "min_gap": 1.1,        # seconds between obstacles
        "combos_from_year": None,       # None = no combos
        "powerup_every": (15, 20),      # seconds (min, max) between power-ups
        "start_shield": True,           # Dash begins the run with a shield
        "score_multiplier": 1.0,        # score is multiplied by this
    },
    "midterms": {  # NORMAL
        "name": "Midterms", "difficulty": "Normal", "color": (230, 170, 40),
        "start_speed": 6.0, "speed_step": 0.4, "max_speed": 14.0,
        "start_gap": 1.6, "gap_step": 0.04, "min_gap": 0.8,
        "combos_from_year": 3,          # year index 3 = 4th Year
        "powerup_every": (20, 30),
        "start_shield": False,
        "score_multiplier": 1.5,
    },
    "finals": {  # HARD
        "name": "Finals", "difficulty": "Hard", "color": (220, 60, 60),
        "start_speed": 7.0, "speed_step": 0.45, "max_speed": 16.0,
        "start_gap": 1.4, "gap_step": 0.035, "min_gap": 0.7,
        "combos_from_year": 2,          # year index 2 = 3rd Year
        "powerup_every": (30, 40),
        "start_shield": False,
        "score_multiplier": 2.0,
    },
}

# --- Year levels (zones inside every run) -----------------------------------
# (starts at meter, short name, place, sky color, ground color, billboard text)
YEARS = [
    (0, "1st Year", "Monday Morning Streets", (120, 200, 255), (95, 95, 105),
     "WELCOME FRESHIES! HOMEWORK STARTS TODAY"),
    (1000, "2nd Year", "Midterm Rooftops", (255, 214, 140), (120, 100, 90),
     "MIDTERMS ARE HERE. NO LATE SUBMISSIONS!"),
    (2000, "3rd Year", "Construction Crunch", (250, 150, 110), (110, 95, 80),
     "CAPSTONE SEASON: DEADLINES UNDER CONSTRUCTION"),
    (3500, "4th Year", "Skybridge of Finals", (40, 48, 90), (70, 75, 95),
     "FINALS WEEK. EVERY REQUIREMENT, ALL AT ONCE."),
]

# Which obstacles can appear from each year index onwards (0 = 1st Year)
OBSTACLE_UNLOCKS = {
    "homework": 0, "books": 0,
    "papers": 1, "clock": 1, "gap": 1,
    "laptop": 2, "barrier": 2, "zipline": 2,
    "quiz": 3,
}

# --- Colors (Red, Green, Blue) -------------------------------------------
SKY = (120, 200, 255)        # light blue sky of the 1st Year zone
ROAD = (95, 95, 105)         # dark gray road
WHITE = (255, 255, 255)      # pure white
BLACK = (0, 0, 0)            # pure black
INK = (34, 30, 40)           # almost-black for text
PAPER = (250, 248, 238)      # off-white paper color
STICKY = (255, 236, 130)     # yellow sticky-note color (billboards)
RED = (220, 60, 60)          # red
PIT = (25, 22, 35)           # dark color inside a gap


# --- Screens (Phase 7) ------------------------------------------------------
MENU_SPEED = 3               # how fast the city scrolls behind the menus (px per frame)
CAUGHT_TIME = 60             # frames the world stays frozen after Dash is caught, before Game Over (1 s)

# --- Double jump (Phase 7) ----------------------------------------------------
AIR_JUMPS = 1                # extra jumps Dash may do in the air (1 = double jump, 0 = turned off)
DOUBLE_JUMP_SPEED = -13      # the second jump is a bit weaker than the first one (-16)
PUFF_TIME = 15               # frames the little cloud ring shows after a double jump

# --- Final polish (Phase 8) ---------------------------------------------------
import sys  # lets us ask "are we running as a .exe?"

if getattr(sys, "frozen", False):  # True only inside the .exe that PyInstaller builds
    BASE_DIR = sys._MEIPASS  # the .exe unpacks its assets folder into this hidden folder
    SAVE_DIR = os.path.dirname(sys.executable)  # the folder the .exe itself sits in
else:  # a normal run: python main.py
    SAVE_DIR = BASE_DIR  # save files next to main.py, as before
IMAGES_DIR = os.path.join(BASE_DIR, "assets", "images")  # pictures (the same folder as before)
SOUNDS_DIR = os.path.join(BASE_DIR, "assets", "sounds")  # sound effects (.wav)
MUSIC_DIR = os.path.join(BASE_DIR, "assets", "music")  # background music
DATA_DIR = os.path.join(SAVE_DIR, "data")  # high scores live OUTSIDE the .exe, or they would vanish
HIGHSCORE_FILE = os.path.join(DATA_DIR, "highscore.json")  # best score of each level
SCREENSHOTS_DIR = os.path.join(SAVE_DIR, "screenshots")  # F12 saves pictures here

SOUND_VOLUME = 0.5           # sound effects: 0.0 (silent) to 1.0 (loudest)
MUSIC_VOLUME = 0.3           # background music: quieter, so the effects stand out
MESSAGE_TIME = 120           # frames a message like "Screenshot saved" stays on screen (2 s)
SHIELD_GRACE = 60            # (review fix) 1 s of safety after the shield breaks, as the GDD says
# --- Final polish (Phase 8) ---------------------------------------------------
import sys  # lets us ask "are we running as a .exe?"

if getattr(sys, "frozen", False):  # True only inside the .exe that PyInstaller builds
    BASE_DIR = sys._MEIPASS  # the .exe unpacks its assets folder into this hidden folder
    SAVE_DIR = os.path.dirname(sys.executable)  # the folder the .exe itself sits in
else:  # a normal run: python main.py
    SAVE_DIR = BASE_DIR  # save files next to main.py, as before
IMAGES_DIR = os.path.join(BASE_DIR, "assets", "images")  # pictures (the same folder as before)
SOUNDS_DIR = os.path.join(BASE_DIR, "assets", "sounds")  # sound effects (.wav)
MUSIC_DIR = os.path.join(BASE_DIR, "assets", "music")  # background music
DATA_DIR = os.path.join(SAVE_DIR, "data")  # high scores live OUTSIDE the .exe, or they would vanish
HIGHSCORE_FILE = os.path.join(DATA_DIR, "highscore.json")  # best score of each level
SCREENSHOTS_DIR = os.path.join(SAVE_DIR, "screenshots")  # F12 saves pictures here

SOUND_VOLUME = 0.5           # sound effects: 0.0 (silent) to 1.0 (loudest)
MUSIC_VOLUME = 0.3           # background music: quieter, so the effects stand out
MESSAGE_TIME = 120           # frames a message like "Screenshot saved" stays on screen (2 s)
SHIELD_GRACE = 60            # (review fix) 1 s of safety after the shield breaks, as the GDD says
