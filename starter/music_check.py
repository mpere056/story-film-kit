"""Does the music fit the voice? python music_check.py [FOLDER with voice.wav, effects.wav, music.wav]. About 5 seconds.
The aims come from soundtracks we compared by ear and by number (guides/SOUND.md). Numbers can't hear a tune: somebody still has to listen."""
import pathlib, subprocess, sys
import numpy as np
from scipy import signal
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent / "sound")
F = 44100


def load(k):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(D / f"{k}.wav"), "-f", "f32le", "-ac", "1", "-ar", str(F), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(float)


v, e, m = (load(k) for k in ("voice", "effects", "music"))
N = min(map(len, (v, e, m)))
v, e, m = v[:N], e[:N], m[:N]
w = F // 20
env = lambda x: np.sqrt((x[:N // w * w].reshape(-1, w) ** 2).mean(1)) + 1e-9
g = lambda x, a, b: signal.sosfilt(signal.butter(4, (a, b), "bandpass", fs=F, output="sos"), x)
plays = env(m) > 1e-3                                                     # the music is on
talk = np.convolve(env(v) > env(v).max() * .03, np.ones(5), "same") > 0
on = talk & plays
db = lambda x, q: 10 * np.log10((env(x)[q] ** 2).mean() + 1e-12)
if not on.any():
    sys.exit("no music under any talking")
base = db(v, talk)


def say(name, x, lo, hi, why):
    print(f"  {'ok  ' if lo <= x <= hi else 'LOOK'} {name:44}{x:6.1f}   aim {lo:g} to {hi:g}   {why}")


p = lambda a, b: db(g(m, a, b), on) - db(g(v, a, b), talk)
print(f"{N / F:.1f} s, music on for {100 * plays.mean():.0f}% of it")
say("on a phone, music against the voice (dB)", p(280, 10000), -17, -13, "lower: thin. higher: fights the words")
say("where words live, 1 to 4.2 kHz (dB)", p(1050, 4200), -26, -18, "the clear lane for the voice")
say("bass, 40 to 160 Hz (dB)", p(40, 160), -9, 0, "warmth: the voice isn't down there")
say("steps down under talking (dB)", db(m, plays & ~talk) - db(m, on) if (plays & ~talk).any() else 0, -1.5, 4, "more: the music pumps up and down")
off, runs, i = ~plays, [], 0
while i < len(off):
    j = i
    while j < len(off) and off[j]:
        j += 1
    if j - i >= 8:
        runs.append(f"{i / 20:.1f}-{j / 20:.1f}")
    i = max(i + 1, j)
print("  music is fully off at:", ", ".join(runs) or "never", "  (each one should be a big moment, and it should come back ON a word)")
