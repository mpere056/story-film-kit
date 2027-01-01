"""What a finished mix sounds like, in numbers, shot by shot, next to an older one. From a film's folder: python ../../checks/listen.py [folder with the older voice/effects/music/mix .wav]
For somebody who can't hear it: holes nobody meant, scenes where nothing changes, effects lost under the music, a hiss, a tune that rubs. About 20 seconds. It needs sound/mix.wav, voice.wav, effects.wav and music.wav, which sound.py writes."""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path[:0] = ["film"]
from when import SHOT, SAY, END
FS, w = 44100, 2205
def rd(p):
    x = wavfile.read(p)[1]
    return (x / {"int16": 32768, "int32": 2147483648}.get(str(x.dtype), 1)).reshape(len(x), -1).mean(1)
f = lambda x, a, b: sosfilt(butter(3, (a, b), "bandpass", fs=FS, output="sos"), x)
E = lambda x: 10 * np.log10((x[:len(x) // w * w].reshape(-1, w) ** 2).mean(1) + 1e-12)
def look(D):
    v, e, m, x = (rd(f"{D}/{k}.wav") for k in ("voice", "effects", "music", "mix"))
    n = min(map(len, (v, e, m, x)))
    v, e, m, x = v[:n], e[:n], m[:n], x[:n]
    talk = E(v) > -46
    if not talk.any():                                                         # a film without words: measured against its own average
        talk = E(x) > -60
        v = m + e
    ref = 10 * np.log10((10 ** (E(v)[talk] / 10)).mean())
    return dict(v=E(v) - ref, e=E(f(e, 150, 9000)) - ref, m=E(f(m, 150, 9000)) - ref, x=E(x), low=E(f(m + e, 30, 120)) - ref, hiss=E(f(m + e, 5000, 12000)) - ref, talk=talk)
new = look("sound")
old = look(sys.argv[1]) if len(sys.argv) > 1 else None
def sums(q, name):
    n = min(len(q["x"]), int(END * 20))
    x, t = q["x"][:n], q["talk"][:n]
    L = 10 * np.log10((10 ** (x[t] / 10)).mean())
    gap = np.array([t[max(0, i - 3):i + 4].any() for i in range(n)])
    quiet = x < L - 30
    runs, i = [], 0
    while i < n:
        j = i
        while j < n and quiet[j]:
            j += 1
        if j - i >= 5:
            runs.append((round(i / 20, 1), round((j - i) / 20, 2)))
        i = max(i + 1, j)
    s = [q["m"][int(a * 20):int(b * 20)] for a, b in SHOT.values() if b - a > .5]
    lv = [10 * np.log10((10 ** (k / 10)).mean()) for k in s if len(k)]
    print(f"{name}: between lines {np.median(x[~gap]) - L:.1f} dB under the talking. Dead holes (a quarter second or more, 30 dB down): {len(runs)} {runs}")
    print(f"   music, quiet scenes to loud scenes: {np.percentile(lv, 10):.0f} to {np.percentile(lv, 90):.0f} dB. Steady hiss in quiet places {np.percentile(q['hiss'][:n], 25):.0f} dB")
sums(new, "NEW")
if old:
    sums(old, "OLD")
print("shot   from  | music  effects  biggest effect  bass |" + ("  before: music effects biggest" if old else ""))
p = lambda k: 10 * np.log10((10 ** (k / 10)).mean()) if len(k) else -99
for n, (a, b) in SHOT.items():
    s = slice(int(a * 20), max(int(a * 20) + 1, int(b * 20)))
    r = f"{n:5}{a:7.1f}  | {p(new['m'][s]):5.0f}  {p(new['e'][s]):6.0f}  {new['e'][s].max():9.0f}  {p(new['low'][s]):9.0f} |"
    print(r + (f"  {p(old['m'][s]):10.0f} {p(old['e'][s]):7.0f} {old['e'][s].max():7.0f}" if old else ""))
