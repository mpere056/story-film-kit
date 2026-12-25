"""The music, written against the film's clock: python music.py sound/music.wav
One steady pulse (112 beats a minute), a warm bass, light drums, a small tune, all made by audio_kit. No singing. It stops dead for the big thing and comes back on a word.
Each stretch starts its bar exactly on its own start time, so it can only be moved where there is a silence before it. Why it's built like this: guides/SOUND.md.
Any other music works too: write a WAV as long as the film and give that to sound.py instead."""
import pathlib, sys
import numpy as np
P = pathlib.Path(__file__).resolve().parent
S = next(p for p in P.parents if (p / "film_kit").is_dir())
sys.path[:0] = [str(P / "film"), str(S / "audio_kit")]
import instruments as I
from core import FS, Track, band, fade, noise, room, seconds, write
from when import *
BPM = 112
B = 60 / BPM
DRY, WET = Track(END + 2), Track(END + 2)
CH = dict(C=(60, 64, 67), Am=(57, 60, 64), F=(57, 60, 65), G=(59, 62, 67))
ROOT = dict(C=36, Am=33, F=41, G=43)


def kick(v):
    t = seconds(.22)
    return v * fade(np.sin(2 * np.pi * (48 * t + 2.6 * (1 - np.exp(-t * 34)))) * np.exp(-t * 17), .001, .03)


def snare(v):
    t = seconds(.16)
    return v * fade(.45 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 34) + .30 * band(noise(.16), 1400, 7000) * np.exp(-t * 26), .001, .02)


def hat(v):
    t = seconds(.05)
    return v * fade(band(noise(.05), 7000) * np.exp(-t * 90), .001, .01)


def bass(note, dur, v):
    t, f = seconds(dur + .06), I.hz(note)
    x = np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) + .22 * np.sin(6 * np.pi * f * t) + .10 * np.sin(8 * np.pi * f * t)
    return v * fade(x * np.exp(-t * 2.2), .006, .06)


def groove(a, b, chords, drums=1.0, v=.72):
    """From second a to second b, one chord a bar. drums=0: the same music with the drums out (for a soft scene). Nothing new starts in the last .1 s."""
    def n(layer, beat, x, db, pan=0.0):
        if beat * B < b - a - .10:
            k = int((b - a - beat * B) * FS)                              # and nothing rings on past the stop
            layer.put(fade(x[:k], .001, .02) * 10 ** (db / 20), a + beat * B, None, pan)
    for bar in range(int((b - a) / (4 * B)) + 1):
        c, r, o = CH[chords[bar % len(chords)]], ROOT[chords[bar % len(chords)]], 4 * bar
        for k, d in ((0, 1.2), (1.5, .4), (2.5, .9)):
            n(DRY, o + k, bass(r, d * B, v if not k else v * .8), -9)
        for k in range(8):                                                # the pluck answers the drums: it is what a phone speaker plays
            n(WET, o + k / 2, I.pizz((*c, c[0] + 12)[(0, 2, 1, 3, 2, 1, 3, 2)[k]] + 12, .4, v * (1 if k % 4 == 0 else .74)), -4, -.25)
        for q in c:
            n(WET, o + 1, I.guitar(q, .5, v * .7), -11, .3), n(WET, o + 3, I.guitar(q, .5, v * .7), -11, .3)
        n(WET, o + 3.5, I.glock(c[2] + 12, .9, v * .6), -14, .15)
        if drums:
            for k in (0, 2.5):
                n(DRY, o + k, kick(.85 * drums), -8)
            for k in (1, 3):
                n(DRY, o + k, snare(.7 * drums), -12)
            for k in range(8):
                n(DRY, o + k / 2, hat((.55 if k % 2 else .35) * drums), -16, .2)


# ================================================================== EDIT: a few long stretches (about one every 10 to 15 s), each for one feeling
groove(0, BURST - .14, ["C", "Am"])                                       # stops dead just before the bang
groove(w("a4", "again") - .02, END + .4, ["F"])                           # and comes back ON the word that brings the trouble back
x = DRY.x + room(WET.x, "cosy", .16)[:len(DRY.x)]
write(sys.argv[1], x / abs(x).max() * .7)
print(f"{sys.argv[1]}: {len(x) / FS:.1f} s")
