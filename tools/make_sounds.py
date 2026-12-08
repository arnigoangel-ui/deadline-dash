"""
tools/make_sounds.py - Makes Deadline Dash's sound effects and its music loop.

Run it once from the project folder:
    python tools/make_sounds.py

It writes .wav files into assets/sounds and assets/music. It needs only
Python itself (no extra libraries): every sound is built from simple waves,
like an old game console. Change the numbers and run it again to make your
own sounds.
"""

import math  # sin() and exp()
import os  # file paths
import random  # noise
import struct  # turns numbers into bytes for the .wav file
import wave  # writes .wav files

RATE = 22050  # samples per second (plenty for retro sounds)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the project folder (tools/..)
SOUNDS = os.path.join(ROOT, "assets", "sounds")  # where the effects go
MUSIC = os.path.join(ROOT, "assets", "music")  # where the music goes


def wave_value(shape, phase):
    """One point of a wave. phase runs from 0 to 1 during one cycle."""
    if shape == "square":  # buzzy, like an old console
        return 1.0 if phase < 0.5 else -1.0
    if shape == "pulse":  # a thinner square: brighter and softer
        return 1.0 if phase < 0.25 else -1.0
    if shape == "triangle":  # soft and round (good for bass)
        return 4 * abs(phase - 0.5) - 1
    if shape == "sine":  # the purest, softest tone
        return math.sin(2 * math.pi * phase)
    return random.uniform(-1, 1)  # "noise": random hiss (crashes, slides)


def tone(f_start, f_end, seconds, shape="square", volume=0.6):
    """A sound whose pitch slides from f_start to f_end (in Hz) and fades out."""
    count = int(RATE * seconds)  # how many samples
    samples, phase = [], 0.0
    for i in range(count):
        t = i / count  # 0 at the start, 1 at the end
        freq = f_start + (f_end - f_start) * t  # the pitch right now
        phase = (phase + freq / RATE) % 1.0  # move along the wave
        fade = min(1.0, i / 80) * (1 - t)  # quick fade-in (no click), slow fade-out
        samples.append(wave_value(shape, phase) * volume * fade)
    return samples


def mix(*sounds):
    """Play several sounds at the same time (add them together)."""
    length = max(len(s) for s in sounds)
    return [sum(s[i] for s in sounds if i < len(s)) for i in range(length)]


def save(folder, name, samples):
    """Write the samples as a 16-bit mono .wav file."""
    os.makedirs(folder, exist_ok=True)  # make the folder if needed
    with wave.open(os.path.join(folder, name), "w") as file:
        file.setnchannels(1)  # mono
        file.setsampwidth(2)  # 16-bit
        file.setframerate(RATE)
        file.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samples))
    print("made", os.path.join(os.path.basename(folder), name))


def make_effects():
    """The 11 sound effects. Each line is one sound."""
    save(SOUNDS, "jump.wav", tone(320, 720, 0.14, "square", 0.45))  # a rising boop
    save(SOUNDS, "double_jump.wav", tone(560, 1180, 0.12, "pulse", 0.45))  # higher and brighter
    save(SOUNDS, "slide.wav", tone(0, 0, 0.22, "noise", 0.25))  # a soft swish
    save(SOUNDS, "coin.wav", tone(988, 988, 0.05, "pulse", 0.4) + tone(1319, 1319, 0.16, "pulse", 0.4))  # ding-ding
    save(SOUNDS, "drink.wav", mix(tone(0, 0, 0.18, "noise", 0.2), tone(300, 900, 0.18, "sine", 0.4)))  # fizz + gulp
    save(SOUNDS, "powerup.wav", sum((tone(f, f, 0.07, "square", 0.4) for f in (523, 659, 784, 1047)), []))  # C-E-G-C
    save(SOUNDS, "shield.wav", mix(tone(900, 200, 0.3, "triangle", 0.6), tone(0, 0, 0.12, "noise", 0.2)))  # pop!
    save(SOUNDS, "smash.wav", mix(tone(0, 0, 0.15, "noise", 0.45), tone(200, 80, 0.15, "square", 0.35)))  # crunch
    save(SOUNDS, "hit.wav", mix(tone(0, 0, 0.35, "noise", 0.45), tone(160, 50, 0.35, "square", 0.5)))  # crash
    save(SOUNDS, "levelup.wav", sum((tone(f, f, 0.14, "sine", 0.6) for f in (784, 988, 1175)), []))  # ta-da
    save(SOUNDS, "select.wav", tone(1100, 1100, 0.04, "pulse", 0.35))  # a tiny click for menus


def note_freq(midi):
    """MIDI note number -> frequency in Hz (69 = A4 = 440 Hz)."""
    return 440.0 * 2 ** ((midi - 69) / 12)


def pluck(freq, seconds, shape, volume, decay):
    """One short note that starts loud and dies away (like a plucked string)."""
    count = int(RATE * seconds)
    samples, phase = [], 0.0
    for i in range(count):
        phase = (phase + freq / RATE) % 1.0
        env = math.exp(-decay * i / RATE) * min(1.0, i / 40) * min(1.0, (count - i) / 60)  # attack, decay, no click
        samples.append(wave_value(shape, phase) * volume * env)
    return samples


def make_music():
    """An 8-bar loop at 120 beats per minute: C - G - Am - F - C - G - F - G."""
    eighth = 0.25  # seconds per eighth note at 120 BPM
    chords = [  # (bass root, four chord tones for the arpeggio) as MIDI note numbers
        (48, [72, 76, 79, 84]), (43, [71, 74, 79, 83]), (45, [69, 72, 76, 81]), (41, [69, 72, 77, 81]),
        (48, [72, 76, 79, 84]), (43, [71, 74, 79, 83]), (41, [69, 72, 77, 81]), (43, [71, 74, 79, 83]),
    ]
    pattern = [0, 1, 2, 3, 2, 1, 0, 1]  # which chord tone each eighth note plays
    step = int(RATE * eighth)  # samples per eighth note
    song = [0.0] * (step * 8 * len(chords))  # silence, 16 seconds long

    def add(samples, start):  # put a note into the song at sample 'start'
        for i, s in enumerate(samples):
            if start + i < len(song):
                song[start + i] += s

    for bar, (root, tones) in enumerate(chords):
        for e in range(8):  # 8 eighth notes per bar
            start = (bar * 8 + e) * step
            add(pluck(note_freq(tones[pattern[e]]), eighth, "pulse", 0.10, 9), start)  # arpeggio
            bass = root + (12 if e % 2 else 0)  # root, octave, root, octave ...
            add(pluck(note_freq(bass), eighth, "triangle", 0.28, 5), start)  # bass
            if e % 2 == 1:  # off-beats: a tiny hi-hat
                add(pluck(0, 0.03, "noise", 0.05, 60), start)
    save(MUSIC, "theme.wav", song)


if __name__ == "__main__":
    random.seed(7)  # the same noise every time, so the files never change by accident
    make_effects()
    make_music()
