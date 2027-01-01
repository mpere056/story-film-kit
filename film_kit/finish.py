"""The last polish on every picture, after Blender: light spills softly round bright things, the colour gets richer, pale ground keeps its shape, the corners go a little deeper.
    python film_kit/finish.py IN_DIR OUT_DIR LOOK          a folder of pictures, to compare looks on two or three stills
    python cut.py film/frames/full sound/mix.wav OUT.mp4 LOOK        in a film folder: polishes while it joins, so no second set of pictures fills the disk
LOOKS: day, gold, night, fire, room. Each has a _rich version: twice the glow, more contrast, brighter whites. We sent a film out in the rich ones and it was "too bright and glossy".
Take away much more shine than these do and the whites of the eyes go grey."""
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
# glow: how much light spills. sat, con: colour and contrast. hi, lo: the tint of light and dark parts (red, green, blue). vig: dark corners
RICH = {"day": dict(glow=.24, sat=1.14, con=1.12, hi=(1.02, 1.0, .98), lo=(.94, .99, 1.09), vig=.16, mid=.42),
        "gold": dict(glow=.32, sat=1.18, con=1.15, hi=(1.02, 1.0, .98), lo=(.93, .98, 1.10), vig=.16, mid=.42),
        "night": dict(glow=.40, sat=1.24, con=1.13, hi=(1.0, 1.0, 1.02), lo=(.92, .98, 1.10), vig=.16, mid=.40),
        "fire": dict(glow=.38, sat=1.17, con=1.14, hi=(1.03, 1.0, .98), lo=(.96, .97, 1.10), vig=.16, mid=.40),
        "room": dict(glow=.30, sat=1.18, con=1.12, hi=(1.02, 1.0, .97), lo=(.96, .99, 1.05), vig=.24, mid=.42)}
LOOKS = {n + "_rich": q for n, q in RICH.items()}
LOOKS.update({n: {**q, "glow": q["glow"] * .45, "sat": 1 + (q["sat"] - 1) * .6, "con": 1 + (q["con"] - 1) * .6, "top": .92, "shine": .38, "gam": 1.09} for n, q in RICH.items()})


def polish(im, glow=.3, sat=1.1, con=1.1, hi=(1, 1, 1), lo=(1, 1, 1), vig=.3, mid=.42, knee=.72, lift=0, top=0, shine=0, gam=1):
    # top: the brightest a picture gets (0: white), bright things roll off softly towards it. shine: 0..1, how much of the small wet-looking highlights goes. gam: over 1 is a little darker in the middle
    x = (im.astype(np.float32) / 255) ** 2.2
    h, w = x.shape[:2]
    lum = x @ np.array([.07, .72, .21], np.float32)
    b = x * np.clip((lum - knee ** 2.2) / (1 - knee ** 2.2), 0, 1)[..., None]      # only what is bright spills
    s = cv2.resize(b, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    sp = sum(k * cv2.GaussianBlur(s, (0, 0), w / 4 * r) for k, r in ((.50, .006), (.30, .022), (.20, .075)))
    sp = cv2.resize(sp, (w, h), interpolation=cv2.INTER_LINEAR)
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(sp * glow * 2.2, 0, 1))
    x = x ** (1 / 2.2)
    if lift:                                                                 # dark faces come up, bright things stay as they are
        x = x * (1 + lift * 4 * (1 - np.clip(x @ np.array([.11, .59, .30], np.float32), 0, 1)) ** 4)[..., None]
    W3 = np.array([.11, .59, .30], np.float32)
    if shine:                                                                # a highlight is brighter than what is around it: bring only that part down
        l0 = x @ W3
        near = cv2.resize(cv2.GaussianBlur(cv2.resize(l0, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), w / 4 * .012), (w, h), interpolation=cv2.INTER_LINEAR)
        over = np.maximum(l0 - near - .03, 0) * np.clip((l0 - .45) / .25, 0, 1)
        x = x * ((l0 - shine * over + 1e-4) / (l0 + 1e-4))[..., None]
    L = (x @ W3)[..., None]
    x = L + (x - L) * sat
    u = np.clip(L, 0, 1)
    x = x * (np.array(lo[::-1], np.float32) * (1 - u) + np.array(hi[::-1], np.float32) * u)
    x = mid + (x - mid) * con                                                # contrast with soft ends
    x = np.where(x > .92, .92 + .08 * np.tanh((x - .92) / .08), x)
    x = np.where(x < .05, .05 * np.exp(np.minimum(0, (x - .05) / .05)), x)
    if gam != 1:
        x = np.clip(x, 0, 1) ** gam
    if top:                                                                  # snow with a shape in it, not a white lamp
        l1 = np.clip(x @ W3, 1e-4, None); k = top - .34
        l2 = np.where(l1 > k, k + (top - k) * np.tanh((l1 - k) / (top - k) * .92), l1)
        x = x * (l2 / l1)[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx / w - .5) / .62) ** 2 + ((yy / h - .48) / .62) ** 2
    x = x * (1 - vig * np.clip(r2 - .25, 0, 1.4) ** 1.2 * .6)[..., None]
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)


def main(a, b, look):
    os.makedirs(b, exist_ok=True)
    def one(p):
        cv2.imwrite(os.path.join(b, os.path.basename(p)), polish(cv2.imread(p), **LOOKS[look]), [cv2.IMWRITE_JPEG_QUALITY, 95])
    F = sorted(glob.glob(os.path.join(a, "*.jpg")))
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(one, F))
    print("polished", len(F), "->", b)


if __name__ == "__main__":
    main(*sys.argv[1:4])
