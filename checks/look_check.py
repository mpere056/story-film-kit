"""How rich and how lively does a film look, next to the best-looking hits? (eight of them, see guides/LOOK_AND_MOTION.md and analyses/22_SIX_NEWEST_HITS.md)

python checks/look_check.py FILM.mp4 [MORE.mp4 ...]      about a minute or less for each film

It measures, it doesn't judge: a good number is not a good picture. LOW or HIGH only says "look here first". Pale, smooth ground (snow, sand)
will never match the hits exactly. There are two good looks, bright and busy or dark with one lit thing, so read empty, dark and middle together
(guides/LOOK_AND_MOTION.md, "Two looks"). A stronger grade alone lifts the colour number and still leaves a white picture. Put the stills side by side as well (guides/LOOK_AND_MOTION.md, "The gate").
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

HITS = {"empty": (21, 51), "colour": (47, 63), "dark": (29, 59), "middle": (23, 45), "camera": (0.8, 3.4), "action": (2.8, 7.3), "jump": (5, 11.5)}   # eight films. Camera and action: four of them. Jump: the bright ones 7.5 and up, the dark ones 5
AIM = {"empty": (0, 45), "colour": (45, 75), "dark": (22, 60), "middle": (23, 50), "camera": (1.5, 5), "action": (4.5, 10), "jump": (6, 15)}       # what we aim for, with pale ground in mind
WHAT = {"empty": "% of the picture with no detail in it", "colour": "how strong the colours are, 0 to 100", "dark": "% of the picture that is dark",
        "middle": "how bright the middle tone is, 0 to 100", "camera": "how much the whole picture moves", "action": "how much the liveliest part moves",
        "jump": "how far the overall colour moves every 0.4 s (ours stay in one colour too long)"}


def measure(path):
    c = cv2.VideoCapture(path)
    fps, n = c.get(cv2.CAP_PROP_FPS), int(c.get(cv2.CAP_PROP_FRAME_COUNT))
    step, prev, last, o = max(1, round(fps / 12)), None, None, {k: [] for k in WHAT}
    for i in range(n):
        if not c.grab():
            break
        if i % step:
            continue
        im = cv2.resize(c.retrieve()[1], (288, 512), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(g, (144, 256))
        if prev is not None:
            m = np.linalg.norm(cv2.calcOpticalFlowFarneback(prev, small, None, .5, 3, 13, 3, 5, 1.1, 0), axis=2)
            o["camera"].append(np.median(m)), o["action"].append(np.percentile(m, 90))
        prev = small
        if (i // step) % 5 == 0:
            now = im.mean((0, 1)) / 2.55
            if last is not None:
                o["jump"].append(np.linalg.norm(now - last))
            last = now
        if (i // step) % 4 == 0:
            f = g.astype(np.float32)
            sd = np.sqrt(np.maximum(0, cv2.blur(f * f, (9, 9)) - cv2.blur(f, (9, 9)) ** 2))
            o["empty"].append((sd < 3).mean() * 100), o["dark"].append((g < 64).mean() * 100), o["middle"].append(np.median(g) / 2.55)
            o["colour"].append(cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[..., 1].mean() / 2.55)
    return path, {k: float(np.mean(v)) for k, v in o.items()}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    with ProcessPoolExecutor(min(4, len(sys.argv) - 1)) as pool:
        for path, r in pool.map(measure, sys.argv[1:]):
            print("\n" + path)
            for k, v in r.items():
                a, b = AIM[k]
                print(f"  {k:7} {v:5.1f}   aim {a} to {b}   hits {HITS[k][0]} to {HITS[k][1]}   {'ok  ' if a <= v <= b else 'LOW ' if v < a else 'HIGH'}  {WHAT[k]}")
