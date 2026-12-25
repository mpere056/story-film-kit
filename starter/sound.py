"""Everything we hear: python sound.py OUT.wav [MUSIC.wav]
Voices, then effects from audio_kit on the film's clock, then music (from music.py), mixed to -14 LUFS.
Rules built in: the voice is loudest and is never squashed; effects step down under it, and the music is fitted round it (tuck); NO constant wind or air bed (people hear one as static)."""
import pathlib, subprocess, sys
import numpy as np
P = pathlib.Path(__file__).resolve().parent
S = next(p for p in P.parents if (p / "film_kit").is_dir())
sys.path[:0] = [str(P / "film"), str(S / "audio_kit")]
import foley as F
from core import FS, Track, band, duck, fade, level, loud, master, place, read, write
from when import *
N, V = int(END * FS), -20.0
voice, fx = np.zeros(N + 3 * FS), Track(END)
for k in SAY:
    x = read(P / "voice" / "lines" / f"{k}.wav")
    x = level(fade(x if x.ndim == 1 else x.mean(1), .005, .03), V)
    i = int(T[k] * FS)
    j = max(0, -i)
    voice[max(0, i):max(0, i) + len(x) - j] += x[j:]
voice = voice[:N]
VTOP = np.percentile(abs(voice[abs(voice) > .01]), 99)


def put(x, at, db, pan=0.0):
    """db is against the talking: 0 = as loud as the voice. Big hit +5 to +10, small one -8 to -18."""
    x = np.asarray(x, float)
    x = level(x if x.ndim == 1 else x.mean(1), V + db)
    if len(x) < .5 * FS:
        x = x * min(1, VTOP * 10 ** ((db + 4) / 20) / abs(x).max())
    if at < 0:
        x, at = x[int(-at * FS):], 0
    fx.put(x, at, None, pan)


def tuck(m, down=3.0, under=15.5):
    """Fit the music round the voice (guides/SOUND.md). A small step down while somebody talks, and a dip only where words live, only in the middle.
    Its loudness is set by the part a phone plays (over 280 Hz): `under` dB below the talking. Bass sits under the voice, so it can stay full."""
    h = FS // 100
    e = np.sqrt((voice[:N // h * h].reshape(-1, h) ** 2).mean(1))
    on, g, x = e > e.max() * .03, np.zeros(N // h), 0.0
    for i in range(len(g)):                                               # quick down, held over the gaps between words, slow up
        o = on[max(0, i - 12):i + 5].any()
        x += (o - x) * (1 - np.exp(-.01 / (.05 if o > x else .25)))
        g[i] = x
    g = np.interp(np.arange(N), np.arange(len(g)) * h, g)
    m = m + .25 * band(m, 255, None) - .20 * band(m, None, 180)
    talk = np.repeat(on, h)
    talk = np.concatenate([talk, np.zeros(N - len(talk), bool)]) & (abs(m).max(1) > 1e-4)
    db = lambda x: 10 * np.log10((x[talk] ** 2).mean() + 1e-12)
    m = m * (10 ** (-down * g / 20))[:, None] - .34 * (g * band(m.mean(1), 1050, 4200))[:, None]
    return m * 10 ** ((db(band(voice, 280, 10000)) - under - db(band(m.mean(1), 280, 10000))) / 20)


# ================================================================== EDIT: one sound for everything that touches something, just after its word
put(F.cloth(.3), .05, -14, -.2), put(F.pat(), HAND, -8), put(F.cloth(.3), HAND + .3, -16, .2)
put(F.cloth(.2), SHOT["p2"][0] + .2, -18)
put(F.whoosh(.16, 2200), BURST - .14, -12), put(F.pop(.12, 300, 900), BURST, 3), put(F.flump(.6, 1.6), BURST + .01, 6), put(F.powder(.8), BURST + .03, -4)
put(F.whistle(.28, 1500, 620), LUMP - .28, -15), put(F.flump(.4, 1.1), LUMP, -1), put(F.pat(), LUMP, -6)
put(F.flump(.3, 1.8), END - .10, -3)
QUIET = [(BURST - .10, w("a4", "again") - .03)]                           # music fully off here, ringing notes too: it stops for the big thing and comes back ON a word
# ==================================================================
mus = np.zeros((N, 2))
if len(sys.argv) > 2:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[2], "-f", "f32le", "-ac", "2", "-ar", str(FS), "-"], capture_output=True, check=True).stdout
    m = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)[:N]
    mus[:len(m)] = m
    mus = tuck(mus)
t, Q = np.arange(N) / FS, np.ones(N)
for a, b in QUIET:
    Q = np.minimum(Q, 1 - np.clip((t - a) / .05, 0, 1) * np.clip((b - t) / .03, 0, 1))
v, m, f = place(voice), mus * Q[:, None], duck(fx.x[:N], voice, 5.0, .02, .12)
mix = v + m + f
e = int(.05 * FS)
mix[-e:] *= np.linspace(1, 0, e)[:, None]
pk = 10 ** ((V + 15) / 20) * 1.35
out = sys.argv[1]
write(out + ".raw.wav", (v / pk + np.tanh((mix - v) / pk)) * .6)
print("made louder by, LUFS, peak:", master(out + ".raw.wav", out, peak=-2.0))
for n_, x_ in (("voice", v), ("effects", f), ("music", m)):               # kept apart, for music_check.py
    write(str(P / "sound" / f"{n_}.wav"), x_ / pk * .6)
