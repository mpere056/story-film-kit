"""What covers the words? For every word less than LIM dB clear: how loud the voice, music and effects are there. python ../../checks/covered.py [6]"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0, "film")
from when import SAY
LIM = float(sys.argv[1]) if len(sys.argv) > 1 else 7
V = {}
for n in ("voice", "music", "effects"):
    w = wave.open(f"sound/{n}.wav"); s = w.getframerate(); W = w.getsampwidth()
    d = np.frombuffer(w.readframes(w.getnframes()), {2: np.int16, 4: np.int32}[W]).astype(float) / 2 ** (8 * W - 1)
    V[n] = sosfilt(butter(4, [300, 4000], "band", fs=s, output="sos"), d.reshape(-1, w.getnchannels()).mean(1))
db = lambda x: 10 * np.log10((x * x).mean() + 1e-12)
for k, ws in SAY.items():
    for x, a, b in ws:
        q = {n: db(d[int(a * s):max(int(b * s), int(a * s) + 400)]) for n, d in V.items()}
        clear = q["voice"] - 10 * np.log10(10 ** (q["music"] / 10) + 10 ** (q["effects"] / 10))
        if clear < LIM: print(f"{k:4} {a:6.2f} {x:12} clear {clear:4.0f}   " + "  ".join(f"{n} {v:.0f}" for n, v in q.items()))
