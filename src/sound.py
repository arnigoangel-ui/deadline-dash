"""
src/sound.py - SoundManager: loads and plays the sound effects and the music.

If the computer has no sound device, or a sound file is missing, the game
simply stays quiet instead of crashing.
"""

import os  # file paths

import pygame  # pygame.mixer plays the sounds

import settings  # SOUNDS_DIR, MUSIC_DIR and the volumes

EFFECTS = ["jump", "double_jump", "slide", "coin", "drink", "powerup",
           "shield", "smash", "hit", "levelup", "select"]  # one .wav file each, in assets/sounds
MUSIC_FILES = ["theme.ogg", "theme.mp3", "theme.wav"]  # the first one found in assets/music is played


class SoundManager:
    """Plays a sound by its name, e.g. sound.play("coin"). M mutes everything."""

    def __init__(self):
        self.enabled = True  # False if the computer has no sound device
        self.muted = False  # True after the player presses M
        self.sounds = {}  # name -> pygame.mixer.Sound
        try:
            if not pygame.mixer.get_init():  # pygame.init() usually starts the mixer already
                pygame.mixer.init()  # if not, start it now
        except pygame.error:  # no speakers, no sound card, no driver...
            print("[warning] no sound device found - playing without sound")
            self.enabled = False  # every play() will quietly do nothing
            return  # nothing to load
        for name in EFFECTS:  # load every effect once, at the start
            path = os.path.join(settings.SOUNDS_DIR, name + ".wav")  # e.g. assets/sounds/coin.wav
            try:
                sound = pygame.mixer.Sound(path)  # read the file into memory
            except (pygame.error, FileNotFoundError):  # missing or broken file
                print(f"[warning] missing sound: {name}.wav - that sound stays quiet")
                continue  # skip it, load the others
            sound.set_volume(settings.SOUND_VOLUME)  # 0.0 to 1.0
            self.sounds[name] = sound  # remember it

    def play(self, name):
        """Play one effect. Several can play at the same time (pygame mixes them)."""
        if self.enabled and not self.muted and name in self.sounds:
            self.sounds[name].play()

    def play_music(self):
        """Loop the music forever, if there is a music file in assets/music."""
        if not self.enabled:
            return
        for filename in MUSIC_FILES:  # theme.ogg, theme.mp3, theme.wav
            path = os.path.join(settings.MUSIC_DIR, filename)
            if os.path.exists(path):  # found one
                try:
                    pygame.mixer.music.load(path)  # music is streamed from the file, not loaded whole
                    pygame.mixer.music.set_volume(0.0 if self.muted else settings.MUSIC_VOLUME)
                    pygame.mixer.music.play(-1)  # -1 = loop forever
                except pygame.error:
                    print(f"[warning] could not play {filename}")
                return  # only one music file

    def pause_music(self):
        """The game is paused: the music waits too."""
        if self.enabled:
            pygame.mixer.music.pause()

    def resume_music(self):
        """Back to the game: the music continues where it stopped."""
        if self.enabled:
            pygame.mixer.music.unpause()

    def toggle_mute(self):
        """M: sound off, M again: sound on."""
        self.muted = not self.muted  # flip True <-> False
        if self.enabled:
            pygame.mixer.music.set_volume(0.0 if self.muted else settings.MUSIC_VOLUME)  # silence or restore the music
