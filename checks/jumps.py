"""Does anything jump, or stand still? From a film's folder: python ../../checks/jumps.py [film/frames/full]
Lists pictures that differ from the one before far more than their neighbours do, away from the cuts (a hand that jumps, a thing that pops up), and pictures that are the same twice. Fast hits are listed too: look at each."""
import pathlib, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
sys.path.insert(0, "film")
from when import FRAMES, SHOT
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "film/frames/full")
def small(i):
    p = D / f"{i:04d}.jpg"
    return cv2.imread(str(p), cv2.IMREAD_REDUCED_GRAYSCALE_8).astype(np.float32) if p.exists() else None
with ThreadPoolExecutor(6) as ex:
    g = list(ex.map(small, range(FRAMES)))
d = np.array([np.nan] + [np.nan if x is None or y is None else abs(y - x).mean() for x, y in zip(g, g[1:])])
name = [next((n for n, (a, b) in SHOT.items() if a - 1e-4 <= i / 30 < b - 1e-4), "?") for i in range(FRAMES)]
cuts = {i for i in range(1, FRAMES) if name[i] != name[i - 1]}
out = {}
for i in range(1, FRAMES):
    if i in cuts or np.isnan(d[i]):
        continue
    q = [d[j] for j in range(max(1, i - 5), min(FRAMES, i + 6)) if j != i and name[j] == name[i] and j not in cuts and not np.isnan(d[j])]
    m = np.median(q or [0])
    if d[i] > 2.2 * m + 2 or d[i] < .05:
        out.setdefault(name[i], []).append(f"{i}:{d[i]:.1f}/{m:.1f}")
print("missing", sum(x is None for x in g))
for n, v in out.items():
    print(n, " ".join(v[:12]))
