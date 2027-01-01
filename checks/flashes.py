"""Does the picture flash too fast? python checks/flashes.py FILM.mp4 [...]     or a folder of pictures: film/frames/full
Flashing that covers a quarter of the picture more than three times a second can make some viewers ill (photosensitive epilepsy), and YouTube and TikTok limit it.
One flash = up and down again, so 6 changes in one second is the limit. Aim for 3.
This is a warning light, not the official test. (A spinning sky of ours changed from day to night 29 times a second, and nobody had noticed.)"""
import glob, os, sys
import cv2, numpy as np


def pictures(p):
    if os.path.isdir(p):
        for f in sorted(glob.glob(p + "/*.jpg")):
            yield cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_8)
        return
    c = cv2.VideoCapture(p)
    while True:
        ok, x = c.read()
        if not ok:
            return
        yield cv2.resize(x, (135, 240), interpolation=cv2.INTER_AREA)


def swings(p):
    """When the picture goes from light to dark or back, in seconds."""
    fps = 30 if os.path.isdir(p) else cv2.VideoCapture(p).get(cv2.CAP_PROP_FPS) or 30
    ref, last, T = None, 0, []
    for i, x in enumerate(pictures(p)):
        g = (cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (27, 48), interpolation=cv2.INTER_AREA) / 255.0) ** 2.2
        if ref is None:
            ref = g
            continue
        up, dn = (g - ref > .1).mean(), (g - ref < -.1).mean()
        if max(up, dn) > .25:
            s = 1 if up > dn else -1
            if s != last:
                T.append(i / fps)
            last, ref = s, g
    return np.array(T)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        T = swings(p)
        W = [(int(((T >= t) & (T < t + 1)).sum()), round(t, 1)) for t in T]
        n, at = max(W, default=(0, 0))
        print(f"{'TOO FAST' if n > 6 else 'look' if n > 4 else 'ok'}: at most {n} changes in one second (limit 6), at {at} s, {p}", *(["\n   seconds to fix:", sorted({int(t) for k, t in W if k > 6})] if n > 6 else []))
